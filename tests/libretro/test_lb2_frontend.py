from __future__ import annotations

import argparse
import base64
from contextlib import ExitStack
import hashlib
import copy
import importlib.util
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import struct
import time
from types import SimpleNamespace
import unittest
import wave
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
TOOLS = ROOT / "tools" / "mvs"
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

import qualify_local_lb2 as route
import bind_lb2_audio_route as audio_binding


class LB2FrontendContractTests(unittest.TestCase):
    @staticmethod
    def selector_fixture_inputs():
        frames = (9, 10, 77, 79, 331, 332, 401, 402, 403, 404,
                  668, 669, 672, 673)
        return [{"phase": phase, "mask": mask, "frames": 1,
                 "guest_frame_start": frame, "guest_frame_end": frame}
                for phase, mask, frame in zip(
                    route.SELECTOR_PHASES, route.SELECTOR_MASKS, frames)]

    @staticmethod
    def production_checkpoint_fixture(*, checkpoint=480, seconds=120,
                                      runtime_failure=False):
        class FakeClock:
            now = 100.0

            def monotonic(self):
                return self.now

            def sleep(self, duration):
                self.now += duration

        clock = FakeClock()

        class BlockedError(RuntimeError):
            def __init__(self, stage, detail):
                super().__init__(detail)
                self.stage = stage

        class FakeSmoke:
            SmokeBlocked = BlockedError

            def __init__(self):
                self.clock = clock
                self.read_count = 0

            @staticmethod
            def frontend_exited(_process):
                return False

            @staticmethod
            def mvs_frontend_log_outcome(log_text):
                return "fail" if "runtime failure" in log_text else "pass"

            def read_frontend_log(self, _log):
                self.read_count += 1
                if checkpoint is None:
                    return b""
                return (
                    f"glueyneo: MVS video checkpoint: {checkpoint} frames\n" +
                    ("glueyneo: runtime failure\n" if runtime_failure else "")
                ).encode()

        class FakeOwner:
            process = object()
            log = Path("ordinary-core.log")

            def __init__(self, smoke):
                self.deadline = clock.now + seconds
                self.command_trace = ["VERSION"]

            def send(self, command):
                self.command_trace.append(command)

        smoke = FakeSmoke()
        return clock, smoke, FakeOwner(smoke)

    def test_route_config_disables_savestate_path_sorting(self):
        with tempfile.TemporaryDirectory() as temporary:
            savestates = Path(temporary) / "savestates"
            savestates.mkdir()
            config = "\n".join((
                f'savestate_directory = "{savestates.resolve(strict=True)}"',
                'sort_savestates_enable = "false"',
                'sort_savestates_by_content_enable = "false"',
                'savestates_in_content_dir = "false"',
            ))
            self.assertTrue(route.route_savestate_config_valid(config, savestates))
            self.assertFalse(route.route_savestate_config_valid(
                config.replace('sort_savestates_enable = "false"',
                               'sort_savestates_enable = "true"'), savestates))
            nested = savestates / "Glueyneo"
            self.assertFalse(route.route_savestate_config_valid(
                config.replace(
                    f'savestate_directory = "{savestates.resolve(strict=True)}"',
                    f'savestate_directory = "{nested}"'),
                savestates))

    def test_runtime_savestate_path_is_checked_before_route_replay(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve(strict=True)
            work = root / ("work-" + "a" * 32)
            savestates = work / "savestates"
            savestates.mkdir(parents=True)
            prepared = {"savestates": savestates,
                        "game": root / "lastbld2.zip",
                        "output_root": root}

            class Smoke:
                class SmokeBlocked(RuntimeError):
                    stage = "observations"

                @staticmethod
                def read_frontend_log(_log):
                    return b"runtime log"

                @staticmethod
                def frontend_savestate_redirect_path(_log):
                    return savestates / "lastbld2.state"

            expected = route.route_frontend_savestate_target(
                Smoke, root / "process.log", prepared)
            self.assertEqual(expected, savestates / "lastbld2.state")

            Smoke.frontend_savestate_redirect_path = staticmethod(
                lambda _log: savestates / "Glueyneo" / "lastbld2.state")
            with self.assertRaises(route.QualificationError) as raised:
                route.route_frontend_savestate_target(
                    Smoke, root / "process.log", prepared)
        self.assertEqual(raised.exception.reason,
                         "frontend-replay-slot-directory-mismatch")

    def test_input_compatibility_schedule_uses_selector_rows_and_neutral_capture(self):
        build = getattr(route, "input_compatibility_schedule", None)
        self.assertTrue(callable(build), "compatibility needs a source-bound selector schedule")
        events = self.selector_fixture_inputs()
        schedule = build(events)
        self.assertEqual(schedule["capture_frame"], 674)
        self.assertEqual(schedule["prefix_masks"][8], 1)
        self.assertEqual(schedule["prefix_masks"][400], 0x400)
        self.assertEqual(schedule["prefix_masks"][671], 0x40)
        self.assertEqual(schedule["prefix_masks"][673], 0)
        self.assertEqual(schedule["suffix_masks"], [0x20, 0, 0x40, 0])
        self.assertEqual(schedule["masks"],
                         [0, *schedule["prefix_masks"], 0x20, 0, 0x40, 0])
        broken = copy.deepcopy(events)
        broken[6]["mask"] = 0x200
        with self.assertRaises(route.QualificationError):
            build(broken)

    def test_selector_route_replay_ends_at_parent_match_readiness(self):
        events = self.selector_fixture_inputs()
        captures = [
            {"stage": "first-match", "token": "active_match",
             "binding": {"guest_frame_sequence": 800}},
            {"stage": "active-match-after-exchange", "token": "active_match",
             "binding": {"guest_frame_sequence": 845}},
        ]
        end_frame = route.route_selector_replay_end_frame(events, captures)
        masks = route.route_selector_replay_masks(events, end_frame=end_frame)
        self.assertEqual(end_frame, 800 + route.ACTIVE_ROUND_READINESS_POLL_GUEST_ROWS)
        self.assertEqual(len(masks), end_frame)
        self.assertEqual(masks[0], 0)
        for event in events:
            start = event["guest_frame_start"]
            self.assertEqual(event["guest_frame_end"], start)
            self.assertEqual(masks[start - 1], event["mask"])
        self.assertEqual(masks[8], route.SELECTOR_MASKS[0])
        self.assertEqual(masks[9], route.SELECTOR_MASKS[1])
        self.assertTrue(all(mask == 0 for mask in masks[674:]))

    def test_selector_route_replay_rejects_end_before_last_frozen_event(self):
        with self.assertRaises(route.QualificationError):
            route.route_selector_replay_masks(
                self.selector_fixture_inputs(), end_frame=673)

    def test_selector_route_replay_bounds_dense_observations_to_events_and_captures(self):
        spec = importlib.util.spec_from_file_location(
            "lb2_dense_observation_test_smoke", ROOT / "tests/libretro/retroarch_smoke.py")
        self.assertIsNotNone(spec)
        smoke = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(smoke)
        events = self.selector_fixture_inputs()
        capture_frames = [300, 700, 1300, 3032, 3392]
        ranges = route.route_selector_replay_observation_ranges(
            smoke, events, capture_frames)
        masks = route.route_selector_replay_masks(events, end_frame=max(capture_frames))
        self.assertTrue(all(any(first <= event["guest_frame_start"] <= last
                                for first, last in ranges) for event in events))
        self.assertTrue(all(any(first <= frame <= last for first, last in ranges)
                            for frame in capture_frames))
        upper_bound = route.route_selector_replay_observation_record_upper_bound(
            masks, ranges)
        self.assertIsNotNone(upper_bound)
        self.assertLessEqual(upper_bound, route.ROUTE_OBSERVATION_RECORD_LIMIT)
        self.assertGreater(
            route.route_selector_replay_observation_record_upper_bound(
                masks, [(2, route.MAX_GUEST_FRAMES)]),
            route.ROUTE_OBSERVATION_RECORD_LIMIT)
        digest = route.route_input_replay_schedule_sha256(
            kind="selector", masks=masks, observation_ranges=ranges)
        changed_ranges = list(ranges)
        changed_ranges[-1] = (changed_ranges[-1][0], changed_ranges[-1][1] - 1)
        self.assertNotEqual(digest, route.route_input_replay_schedule_sha256(
            kind="selector", masks=masks, observation_ranges=changed_ranges))

    def test_active_route_slot_is_queued_while_paused_after_selector_eof(self):
        trace = []
        class Smoke:
            class SmokeBlocked(RuntimeError):
                stage = "input"

            @staticmethod
            def mvs_input_replay_bytes(*_args, **_kwargs):
                return b"B" * 40

            @staticmethod
            def write_private_bytes(_path, _data, _limit):
                trace.append("write-active-bsv")

            @staticmethod
            def wait_for_frontend_replay_eof(_log, _process, _deadline):
                trace.append("selector-eof")
                return {"status": "observed", "eof_marker_count": 1,
                        "completion_marker_count": 1}

            @staticmethod
            def read_frontend_log(_log):
                return b"prior output\n"

            @staticmethod
            def frontend_savestate_redirect_path(_log):
                return savestates / "lastbld2.state"

            @staticmethod
            def send_frontend_stdin_command(_process, command):
                trace.append(command)
                return {"command": command}

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            work = root / ("work-" + "a" * 32)
            savestates = work / "savestates"
            savestates.mkdir(parents=True)
            prepared = {"invocation": "a" * 32, "work": work,
                        "savestates": savestates,
                        "stdout_reply_log": work / "frontend-stdout-protocol.log",
                        "game": root / "lastbld2.zip",
                        "output_root": root.resolve(strict=True)}
            with mock.patch.object(route, "read_route_rows", return_value=[
                    {"sequence": 3392, "sampled_mask": 0}]), \
                    mock.patch.object(route.time, "monotonic", return_value=1.0):
                identity, reply_log_offset = route.start_active_route_replay(
                    Smoke, object(), root / "process.log", prepared,
                    route.ROUTE_MASKS, 3393, selector_replay_end_frame=3392,
                    variant=None, deadline=10.0)
        self.assertLess(trace.index("selector-eof"), trace.index("PLAY_REPLAY_SLOT 0"))
        self.assertNotIn("slot-ack", trace)
        self.assertNotIn("HALT_REPLAY", trace)
        self.assertEqual(reply_log_offset, len(b"prior output\n"))
        self.assertTrue(identity["selector_replay_eof_observed"])
        self.assertIsNone(identity["active_replay_reply"])
        self.assertEqual(identity["resolved_savestate_relative_path"],
                         f"work-{'a' * 32}/savestates/lastbld2.state")
        self.assertEqual(identity["active_replay_reply_log_relative_path"],
                         f"work-{'a' * 32}/frontend-stdout-protocol.log")
        self.assertIsNone(identity["active_replay_halt_command"])

    def test_bsv_route_input_adapter_never_posts_host_keys(self):
        class Smoke:
            @staticmethod
            def frontend_exited(_process):
                return False

        process = object()
        adapter = route.BSVRouteInputs(Smoke, process)
        with adapter as keys:
            keys.set_mask(0xFFFFF)
            keys.set_observation_burst(True)
            keys.set_observation_burst(False)
            keys.release_all()
            with self.assertRaises(route.QualificationError) as raised:
                keys.post_key(53, True)
        self.assertEqual(raised.exception.reason,
                         "host-keyboard-forbidden-on-bsv-route")

    def test_input_compatibility_compares_matching_native_trace_formats(self):
        witness = {
            "trace_sha256": "a" * 64,
            "comparison": {"elapsed_cycles": 1000, "nonzero_audio_samples": 20,
                           "nonzero_video_bytes": 40, "trace_bytes": 2000},
        }
        self.assertTrue(route.input_compatibility_native_witnesses_match(
            witness, copy.deepcopy(witness)))
        different_trace = copy.deepcopy(witness)
        different_trace["trace_sha256"] = "b" * 64
        self.assertFalse(route.input_compatibility_native_witnesses_match(
            witness, different_trace))
        missing_output = copy.deepcopy(witness)
        missing_output["comparison"]["nonzero_audio_samples"] = 0
        self.assertFalse(route.input_compatibility_native_witnesses_match(
            witness, missing_output))

    def test_input_compatibility_observation_budget_covers_frozen_selector_run(self):
        # The frozen run uses bounded dense ranges around the pause checkpoint
        # and the capture/sentinel window (47 frames total). The bound counts
        # one V row per dense-requested frame, matching 9e5ab6ad.
        bound = route.input_compatibility_observation_record_upper_bound(
            frame_count=1215, mask_change_count=15, dense_frames=47)
        self.assertEqual(bound, 159)
        self.assertLessEqual(
            bound, route.INPUT_COMPATIBILITY_OBSERVATION_RECORD_LIMIT)
        self.assertIsNone(route.input_compatibility_observation_record_upper_bound(
            frame_count=True, mask_change_count=15))
        self.assertIsNone(route.input_compatibility_observation_record_upper_bound(
            frame_count=route.MAX_GUEST_FRAMES + 1, mask_change_count=15))
        self.assertIsNone(route.input_compatibility_observation_record_upper_bound(
            frame_count=1215, mask_change_count=15, dense_frames=1216))

    def test_input_compatibility_observation_budget_tracks_dense_video_cadence(self):
        # One additional dense-requested frame must add exactly one V row.
        # A regression to the old every-other-frame model fails this check.
        baseline = route.input_compatibility_observation_record_upper_bound(
            frame_count=1000, mask_change_count=10, dense_frames=100)
        next_dense = route.input_compatibility_observation_record_upper_bound(
            frame_count=1001, mask_change_count=10, dense_frames=101)
        self.assertEqual(next_dense - baseline, 1)
        self.assertGreater(next_dense, baseline)
        self.assertGreater(
            route.input_compatibility_observation_record_upper_bound(
                frame_count=1215, mask_change_count=15, dense_frames=47),
            route.input_compatibility_observation_record_upper_bound(
                frame_count=1215, mask_change_count=15, dense_frames=0))

    def test_input_compatibility_child_artifacts_are_private_before_receipting(self):
        path = self.repo_root / "local" / "child-created.log"
        path.write_bytes(b"bounded child output")
        path.chmod(0o644)
        route.secure_private_compatibility_artifact(path)
        if route.POSIX_PERMISSION_BITS:
            self.assertEqual(path.stat().st_mode & 0o777, 0o600)

        link = self.repo_root / "local" / "child-created-link.log"
        link.symlink_to(path)
        with self.assertRaises(route.QualificationError):
            route.secure_private_compatibility_artifact(link)
        self.assertEqual(path.read_bytes(), b"bounded child output")

    def test_phase09_reset_witness_uses_isolated_native_state_runner(self):
        path = self.repo_root / "build" / "owned-debug-isolated" / "sdk_state_process"
        path.parent.mkdir(parents=True)
        path.write_bytes(b"private test executable")
        path.chmod(0o700)
        self.assertEqual(route.phase09_independent_state_runner_path(), path.resolve())
        path.unlink()
        with self.assertRaisesRegex(
                route.QualificationError,
                "phase09-independent-state-runner-unavailable"):
            route.phase09_independent_state_runner_path()

    def test_input_compatibility_source_identity_binds_importer_and_native_runner(self):
        witness = self.repo_root / "tests/libretro/retroarch_smoke.py"
        route_tool = self.repo_root / "tools/mvs/qualify_local_lb2.py"
        importer = self.repo_root / "build/owned-debug/mvs_importer"
        runner = self.repo_root / "build/owned-debug-isolated/sdk_state_process"
        for path in (witness, route_tool, importer, runner):
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b"synthetic pinned executable or source")
        importer.chmod(0o700)
        runner.chmod(0o700)
        identity = route.input_compatibility_source_identity({
            "_manifest_sha256": "f" * 64,
            "_current_code_hashes": {
                "witness": route.sha256_file(witness, 4 * 1024 * 1024)[0],
                "route_tool": route.sha256_file(route_tool, 4 * 1024 * 1024)[0],
            },
            "frontend": {"executable_sha256": "a" * 64},
            "core": {"sha256": "b" * 64},
            "observed_core": {"sha256": "c" * 64},
            "game_zip": {"sha256": "d" * 64},
            "bios_zip": {"sha256": "e" * 64},
        })
        self.assertEqual(identity["importer_sha256"],
                         route.sha256_file(importer, 64 * 1024 * 1024)[0])
        self.assertEqual(identity["independent_state_runner_sha256"],
                         route.sha256_file(runner, 64 * 1024 * 1024)[0])

    def test_input_compatibility_pause_waits_for_stable_per_frame_rows(self):
        class FakeClock:
            now = 10.0

            def monotonic(self):
                return self.now

            def sleep(self, duration):
                self.now += duration

        class FakeCollector:
            @staticmethod
            def drain():
                return []

        clock = FakeClock()
        read_count = 0

        def moving_rows(_smoke, _log, _reader):
            nonlocal read_count
            read_count += 1
            # The count advances while PAUSE_TOGGLE takes effect, then settles.
            return [{"sequence": sequence} for sequence in
                    range(1, 2 if read_count <= 5 else 3)]

        smoke = type("Smoke", (), {"frontend_exited": staticmethod(lambda _process: False)})
        audio_log = type("AudioLog", (), {"pending": b""})()
        with mock.patch.object(route, "read_route_rows", side_effect=moving_rows), \
                mock.patch.object(route.time, "monotonic", side_effect=clock.monotonic), \
                mock.patch.object(route.time, "sleep", side_effect=clock.sleep):
            rows = route.wait_for_input_compatibility_pause(
                smoke, object(), FakeCollector(), self.temp_root / "frontend.log",
                audio_log, deadline=clock.now + 3.0)

        self.assertEqual(len(rows), 2)
        self.assertGreaterEqual(read_count, 50)

    def test_input_compatibility_pause_fails_when_guest_keeps_advancing(self):
        class FakeClock:
            now = 20.0

            def monotonic(self):
                return self.now

            def sleep(self, duration):
                self.now += duration

        class FakeCollector:
            @staticmethod
            def drain():
                return []

        clock = FakeClock()
        read_count = 0

        def advancing_rows(_smoke, _log, _reader):
            nonlocal read_count
            read_count += 1
            return [{"sequence": sequence} for sequence in range(1, read_count + 1)]

        class SmokeBlocked(RuntimeError):
            pass

        smoke = type("Smoke", (), {
            "SmokeBlocked": SmokeBlocked,
            "frontend_exited": staticmethod(lambda _process: False),
        })
        audio_log = type("AudioLog", (), {"pending": b""})()
        with mock.patch.object(route, "INPUT_COMPATIBILITY_PAUSE_TIMEOUT_SECONDS", 0.03), \
                mock.patch.object(route, "read_route_rows", side_effect=advancing_rows), \
                mock.patch.object(route.time, "monotonic", side_effect=clock.monotonic), \
                mock.patch.object(route.time, "sleep", side_effect=clock.sleep):
            with self.assertRaisesRegex(
                    SmokeBlocked,
                    "process-local pause did not stop per-frame guest progress"):
                route.wait_for_input_compatibility_pause(
                    smoke, object(), FakeCollector(), self.temp_root / "frontend.log",
                    audio_log, deadline=clock.now + 1.0)

    def test_ordinary_production_control_stops_at_a_real_video_checkpoint(self):
        _clock, smoke, owner = self.production_checkpoint_fixture(checkpoint=480)
        production_control = {}
        checkpoint = route.wait_for_input_compatibility_production_checkpoint(
            owner, smoke, production_control)

        self.assertEqual(checkpoint, 480)
        self.assertEqual(smoke.read_count, 1)
        self.assertEqual(owner.command_trace, ["VERSION"])
        self.assertEqual(production_control["video_checkpoint_guest_frame"], 480)

    def test_ordinary_production_control_fails_closed_without_video(self):
        clock, smoke, owner = self.production_checkpoint_fixture(
            checkpoint=None, seconds=0.1)
        production_control = {}
        with mock.patch.object(route.time, "monotonic", side_effect=clock.monotonic), \
                mock.patch.object(route.time, "sleep", side_effect=clock.sleep):
            with self.assertRaisesRegex(
                    smoke.SmokeBlocked, "ordinary production core video checkpoint timed out"):
                route.wait_for_input_compatibility_production_checkpoint(
                    owner, smoke, production_control)

        self.assertNotIn("video_checkpoint_guest_frame", production_control)
        self.assertEqual(owner.command_trace, ["VERSION"])

    def test_ordinary_checkpoint_is_rejected_when_later_log_reports_runtime_failure(self):
        _clock, smoke, owner = self.production_checkpoint_fixture(
            checkpoint=480, runtime_failure=True)
        with self.assertRaisesRegex(
                smoke.SmokeBlocked,
                "ordinary production core reported a runtime failure"):
            route.wait_for_input_compatibility_production_checkpoint(
                owner, smoke, {})

    def test_production_checkpoint_receipt_matches_fault_free_raw_log(self):
        _clock, smoke, _owner = self.production_checkpoint_fixture(checkpoint=480)
        production_control = {"video_checkpoint_guest_frame": 480}
        self.assertTrue(route.input_compatibility_production_checkpoint_valid(
            production_control,
            b"glueyneo: MVS video checkpoint: 480 frames\n", smoke))
        self.assertFalse(route.input_compatibility_production_checkpoint_valid(
            production_control,
            b"glueyneo: MVS video checkpoint: 360 frames\n", smoke))
        self.assertFalse(route.input_compatibility_production_checkpoint_valid(
            production_control,
            b"glueyneo: MVS video checkpoint: 480 frames\n"
            b"glueyneo: runtime failure\n", smoke))

    def observed_video_fixture(self, *, target=3, frame_masks=(0, 2, 0),
                               acknowledge=True, resumed=False, wrong_mask=False,
                               transient_then_stall=False,
                               reach_target_during_repause=False):
        class FakeClock:
            now = 100.0

            def monotonic(self):
                return self.now

            def sleep(self, duration):
                self.now += duration

        clock = FakeClock()

        class FakeSmoke:
            class SmokeBlocked(RuntimeError):
                def __init__(self, stage, detail):
                    super().__init__(detail)
                    self.stage = stage

            @staticmethod
            def frontend_exited(_process):
                return False

        class FakeCollector:
            def __init__(self):
                self.records = [{"event_kind": "V", "successful_video_sequence": 1,
                                 "sample_sequence": 1, "sampled_mask": frame_masks[0]}]
                self.expected_mask = None

            def drain(self):
                return []

            def expect_mask(self, mask):
                self.expected_mask = mask

        collector = FakeCollector()

        class FakeOwner:
            process = object()

            def __init__(self):
                self.deadline = clock.now + 0.3
                self.command_trace = []

            def send(self, command):
                self.command_trace.append(command)
                if (command == "PAUSE_TOGGLE" and (resumed or transient_then_stall) and
                        len(self.command_trace) == 1):
                    self.append_video(2, frame_masks[1])
                if (command == "PAUSE_TOGGLE" and reach_target_during_repause and
                        len(self.command_trace) == 2):
                    self.append_video(3, frame_masks[2])
                if command == "FRAMEADVANCE" and acknowledge:
                    sequence = max(row["successful_video_sequence"]
                                   for row in collector.records) + 1
                    mask = 99 if wrong_mask else collector.expected_mask
                    self.append_video(sequence, mask)

            @staticmethod
            def append_video(sequence, mask):
                collector.records.append({
                    "event_kind": "V", "successful_video_sequence": sequence,
                    "sample_sequence": sequence, "sampled_mask": mask,
                })

        return clock, FakeSmoke(), FakeOwner(), collector

    def test_observed_video_recovery_acknowledges_each_exact_bsv_frame(self):
        clock, smoke, owner, collector = self.observed_video_fixture()
        recovery = {"status": "not-needed", "frame_advance_count": 0,
                    "acknowledged_frame_count": 0}
        with mock.patch.object(route, "INPUT_COMPATIBILITY_FRAMEADVANCE_RESERVE_SECONDS", 0.01), \
                mock.patch.object(route, "INPUT_COMPATIBILITY_RECOVERY_PAUSE_STABILITY_SECONDS", 0.01), \
                mock.patch.object(route, "INPUT_COMPATIBILITY_RECOVERY_CONFIRMATION_SECONDS", 0.05), \
                mock.patch.object(route, "INPUT_COMPATIBILITY_RECOVERY_QUIT_RESERVE_SECONDS", 0.05), \
                mock.patch.object(route, "INPUT_COMPATIBILITY_RECOVERY_STEP_TIMEOUT_SECONDS", 0.01), \
                mock.patch.object(route.time, "monotonic", side_effect=clock.monotonic), \
                mock.patch.object(route.time, "sleep", side_effect=clock.sleep):
            result = route.wait_for_input_compatibility_observed_video(
                owner, collector, smoke, 3, [0, 2, 0], recovery)

        self.assertEqual(result["successful_video_sequence"], 3)
        self.assertEqual(owner.command_trace,
                         ["PAUSE_TOGGLE", "FRAMEADVANCE", "FRAMEADVANCE", "PAUSE_TOGGLE"])
        self.assertEqual(recovery["status"], "recovered")
        self.assertEqual(recovery["frame_advance_count"], 2)
        self.assertEqual(recovery["acknowledged_frame_count"], 2)
        self.assertTrue(recovery["all_frame_advances_acknowledged"])
        self.assertTrue(recovery["all_sampled_masks_matched"])

    def test_observed_video_recovery_does_not_accept_command_writes_without_frames(self):
        clock, smoke, owner, collector = self.observed_video_fixture(acknowledge=False)
        recovery = {"status": "not-needed", "frame_advance_count": 0,
                    "acknowledged_frame_count": 0}
        with mock.patch.object(route, "INPUT_COMPATIBILITY_FRAMEADVANCE_RESERVE_SECONDS", 0.01), \
                mock.patch.object(route, "INPUT_COMPATIBILITY_RECOVERY_PAUSE_STABILITY_SECONDS", 0.01), \
                mock.patch.object(route, "INPUT_COMPATIBILITY_RECOVERY_CONFIRMATION_SECONDS", 0.05), \
                mock.patch.object(route, "INPUT_COMPATIBILITY_RECOVERY_QUIT_RESERVE_SECONDS", 0.05), \
                mock.patch.object(route, "INPUT_COMPATIBILITY_RECOVERY_STEP_TIMEOUT_SECONDS", 0.01), \
                mock.patch.object(route.time, "monotonic", side_effect=clock.monotonic), \
                mock.patch.object(route.time, "sleep", side_effect=clock.sleep):
            with self.assertRaisesRegex(
                    smoke.SmokeBlocked, "FRAMEADVANCE had no matching video acknowledgment"):
                route.wait_for_input_compatibility_observed_video(
                    owner, collector, smoke, 3, [0, 2, 0], recovery)

        self.assertEqual(owner.command_trace, ["PAUSE_TOGGLE", "FRAMEADVANCE"])
        self.assertEqual(recovery["status"], "failed")
        self.assertEqual(recovery["frame_advance_count"], 1)
        self.assertEqual(recovery["acknowledged_frame_count"], 0)

    def test_observed_video_recovery_rejects_wrong_sampled_mask(self):
        clock, smoke, owner, collector = self.observed_video_fixture(wrong_mask=True)
        recovery = {"status": "not-needed", "frame_advance_count": 0,
                    "acknowledged_frame_count": 0}
        with mock.patch.object(route, "INPUT_COMPATIBILITY_FRAMEADVANCE_RESERVE_SECONDS", 0.01), \
                mock.patch.object(route, "INPUT_COMPATIBILITY_RECOVERY_PAUSE_STABILITY_SECONDS", 0.01), \
                mock.patch.object(route, "INPUT_COMPATIBILITY_RECOVERY_CONFIRMATION_SECONDS", 0.05), \
                mock.patch.object(route, "INPUT_COMPATIBILITY_RECOVERY_QUIT_RESERVE_SECONDS", 0.05), \
                mock.patch.object(route, "INPUT_COMPATIBILITY_RECOVERY_STEP_TIMEOUT_SECONDS", 0.01), \
                mock.patch.object(route.time, "monotonic", side_effect=clock.monotonic), \
                mock.patch.object(route.time, "sleep", side_effect=clock.sleep):
            with self.assertRaisesRegex(
                    smoke.SmokeBlocked, "sampled an unexpected BSV mask"):
                route.wait_for_input_compatibility_observed_video(
                    owner, collector, smoke, 3, [0, 2, 0], recovery)

        self.assertEqual(recovery["status"], "failed")
        self.assertEqual(recovery["acknowledged_frame_count"], 0)

    def test_observed_video_recovery_uses_natural_progress_after_toggle(self):
        clock, smoke, owner, collector = self.observed_video_fixture(resumed=True)
        recovery = {"status": "not-needed", "frame_advance_count": 0,
                    "acknowledged_frame_count": 0}
        with mock.patch.object(route, "INPUT_COMPATIBILITY_FRAMEADVANCE_RESERVE_SECONDS", 0.01), \
                mock.patch.object(route, "INPUT_COMPATIBILITY_RECOVERY_PAUSE_STABILITY_SECONDS", 0.01), \
                mock.patch.object(route, "INPUT_COMPATIBILITY_RECOVERY_CONFIRMATION_SECONDS", 0.05), \
                mock.patch.object(route, "INPUT_COMPATIBILITY_RECOVERY_QUIT_RESERVE_SECONDS", 0.05), \
                mock.patch.object(route, "INPUT_COMPATIBILITY_RECOVERY_STEP_TIMEOUT_SECONDS", 0.01), \
                mock.patch.object(route.time, "monotonic", side_effect=clock.monotonic), \
                mock.patch.object(route.time, "sleep", side_effect=clock.sleep):
            result = route.wait_for_input_compatibility_observed_video(
                owner, collector, smoke, 2, [0, 2, 0], recovery)

        self.assertEqual(result["successful_video_sequence"], 2)
        self.assertEqual(owner.command_trace, ["PAUSE_TOGGLE"])
        self.assertEqual(recovery["status"], "resumed")
        self.assertEqual(recovery["frame_advance_count"], 0)

    def test_observed_video_recovery_repauses_after_transient_progress_then_stall(self):
        clock, smoke, owner, collector = self.observed_video_fixture(
            transient_then_stall=True)
        recovery = {"status": "not-needed", "frame_advance_count": 0,
                    "acknowledged_frame_count": 0}
        with mock.patch.object(route, "INPUT_COMPATIBILITY_FRAMEADVANCE_RESERVE_SECONDS", 0.01), \
                mock.patch.object(route, "INPUT_COMPATIBILITY_RECOVERY_PAUSE_STABILITY_SECONDS", 0.01), \
                mock.patch.object(route, "INPUT_COMPATIBILITY_RECOVERY_CONFIRMATION_SECONDS", 0.05), \
                mock.patch.object(route, "INPUT_COMPATIBILITY_RECOVERY_QUIT_RESERVE_SECONDS", 0.05), \
                mock.patch.object(route, "INPUT_COMPATIBILITY_RECOVERY_STEP_TIMEOUT_SECONDS", 0.01), \
                mock.patch.object(route.time, "monotonic", side_effect=clock.monotonic), \
                mock.patch.object(route.time, "sleep", side_effect=clock.sleep):
            result = route.wait_for_input_compatibility_observed_video(
                owner, collector, smoke, 3, [0, 2, 0], recovery)

        self.assertEqual(result["successful_video_sequence"], 3)
        self.assertEqual(owner.command_trace,
                         ["PAUSE_TOGGLE", "PAUSE_TOGGLE", "FRAMEADVANCE", "PAUSE_TOGGLE"])
        self.assertEqual(recovery["status"], "recovered")
        self.assertEqual(recovery["checkpoint_before_guest_frame"], 2)
        self.assertEqual(recovery["frame_advance_count"], 1)
        self.assertEqual(recovery["acknowledged_frame_count"], 1)
        self.assertTrue(route.input_compatibility_progression_recovery_valid(
            recovery, 3))

    def test_observed_video_recovery_returns_paused_if_target_arrives_during_repause(self):
        clock, smoke, owner, collector = self.observed_video_fixture(
            transient_then_stall=True, reach_target_during_repause=True)
        recovery = {"status": "not-needed", "frame_advance_count": 0,
                    "acknowledged_frame_count": 0}
        with mock.patch.object(route, "INPUT_COMPATIBILITY_FRAMEADVANCE_RESERVE_SECONDS", 0.01), \
                mock.patch.object(route, "INPUT_COMPATIBILITY_RECOVERY_PAUSE_STABILITY_SECONDS", 0.01), \
                mock.patch.object(route, "INPUT_COMPATIBILITY_RECOVERY_CONFIRMATION_SECONDS", 0.05), \
                mock.patch.object(route, "INPUT_COMPATIBILITY_RECOVERY_QUIT_RESERVE_SECONDS", 0.05), \
                mock.patch.object(route, "INPUT_COMPATIBILITY_RECOVERY_STEP_TIMEOUT_SECONDS", 0.01), \
                mock.patch.object(route.time, "monotonic", side_effect=clock.monotonic), \
                mock.patch.object(route.time, "sleep", side_effect=clock.sleep):
            result = route.wait_for_input_compatibility_observed_video(
                owner, collector, smoke, 3, [0, 2, 0], recovery)

        self.assertEqual(result["successful_video_sequence"], 3)
        self.assertEqual(owner.command_trace, ["PAUSE_TOGGLE", "PAUSE_TOGGLE"])
        self.assertEqual(recovery["status"], "paused")
        self.assertTrue(recovery["frontend_paused_at_return"])
        self.assertTrue(route.input_compatibility_progression_recovery_valid(
            recovery, 3))

    def test_capture_handoff_toggles_only_when_recovery_returns_running(self):
        class FakeOwner:
            def __init__(self):
                self.commands = []

            def send(self, command):
                self.commands.append(command)

        paused_owner = FakeOwner()
        self.assertFalse(route.send_input_compatibility_capture_pause_toggle(
            paused_owner, {"frontend_paused_at_return": True}))
        self.assertEqual(paused_owner.commands, [])

        running_owner = FakeOwner()
        self.assertTrue(route.send_input_compatibility_capture_pause_toggle(
            running_owner, {"frontend_paused_at_return": False}))
        self.assertEqual(running_owner.commands, ["PAUSE_TOGGLE"])
        with self.assertRaisesRegex(
                route.QualificationError, "input-compatibility-recovery-state-is-unknown"):
            route.send_input_compatibility_capture_pause_toggle(FakeOwner(), {})

    def test_progression_recovery_receipt_requires_matching_acknowledgments(self):
        self.assertFalse(route.input_compatibility_progression_recovery_valid(
            None, 100))
        recovered = {
            "status": "recovered", "target_guest_frame": 100,
            "checkpoint_before_guest_frame": 80,
            "checkpoint_after_guest_frame": 100,
            "frontend_paused_at_return": False,
            "frame_advance_count": 20, "acknowledged_frame_count": 20,
            "all_frame_advances_acknowledged": True,
            "all_sampled_masks_matched": True,
            "command_order": ["PAUSE_TOGGLE", "FRAMEADVANCE x N", "PAUSE_TOGGLE"],
        }
        self.assertTrue(route.input_compatibility_progression_recovery_valid(
            recovered, 100))
        recovered["acknowledged_frame_count"] = 19
        self.assertFalse(route.input_compatibility_progression_recovery_valid(
            recovered, 100))

    def test_progression_receipt_requires_observed_video_through_recovery_target(self):
        recovery = {
            "status": "confirmed", "target_guest_frame": 100,
            "checkpoint_after_guest_frame": 100,
            "frontend_paused_at_return": False,
            "frame_advance_count": 0, "acknowledged_frame_count": 0,
            "command_order": [],
        }
        self.assertTrue(route.input_compatibility_progression_video_valid(
            recovery, 100, [10, 60, 100, 120]))
        self.assertFalse(route.input_compatibility_progression_video_valid(
            recovery, 100, [10, 60, 99]))
        self.assertFalse(route.input_compatibility_progression_video_valid(
            recovery, 100, [10, 60, 120]))
        self.assertFalse(route.input_compatibility_progression_video_valid(
            {**recovery, "status": "not-needed"}, 100, [10, 100]))

    def test_input_compatibility_pass_rejects_missing_receipt_records(self):
        selector_inputs = self.selector_fixture_inputs()
        parent = {"selector_inputs": selector_inputs}
        manifest = {"_selector_parent_binding": {"receipt": parent}}
        schedule = route.input_compatibility_schedule(selector_inputs)
        source_identity = {"frontend_sha256": "e" * 64}
        selector_provenance = {
            "parent_receipt_sha256": route._canonical_private_digest(parent),
            "selector_inputs": selector_inputs,
        }
        details = {
            "frontend_build": {}, "production_control": {}, "prefix": None,
            "exporter": {}, "importer": {}, "suffix": {}, "failure": None,
        }
        report = {
            "schema": route.INPUT_COMPAT_RECEIPT_SCHEMA,
            "mode": "input-compatibility-report", "status": "pass",
            "invocation_id": "1" * 32, "source_identity": source_identity,
            "selector_provenance": selector_provenance, "schedule": schedule,
            **details, "raw_files": [],
        }
        encoded = json.dumps(report, sort_keys=True, separators=(",", ":")).encode()
        receipt = {
            "schema": route.INPUT_COMPAT_RECEIPT_SCHEMA,
            "mode": "input-compatibility", "status": "pass",
            "invocation_id": "1" * 32, "source_identity": source_identity,
            "selector_provenance": selector_provenance, "schedule": schedule,
            **details, "raw_files": [],
            "raw_report_path": "input-compatibility-report.json",
            "raw_report_bytes": len(encoded),
            "raw_report_sha256": hashlib.sha256(encoded).hexdigest(),
            "completed_at_ns": 1,
        }
        with mock.patch.object(route, "input_compatibility_source_identity",
                               return_value=source_identity), \
                mock.patch.object(route, "_read_fresh_private_file", return_value=encoded), \
                mock.patch.object(route, "_strict_private_json", return_value=report):
            with self.assertRaises(route.QualificationError):
                route.validate_input_compatibility_receipt(
                    manifest, self.output, object(), receipt)

    def setUp(self):
        temp_parent = Path(tempfile.gettempdir()).resolve(strict=True)
        self.temporary = tempfile.TemporaryDirectory(
            prefix="lb2-route-contract-", dir=temp_parent)
        self.temp_root = Path(self.temporary.name)
        self.repo_root = self.temp_root / "repo"
        self.repo_root.mkdir()
        self.root_patch = mock.patch.object(route, "ROOT", self.repo_root)
        self.ignore_patch = mock.patch.object(route, "ignored_path", return_value=True)
        self.root_patch.start()
        self.ignore_patch.start()
        self.private_inputs = self.repo_root / "local" / "retained-inputs"
        self.private_inputs.mkdir(parents=True, mode=0o700)
        self.baseline_bios_directory = self.repo_root / "local" / "roms"
        self.baseline_bios_directory.mkdir(mode=0o700)
        self.baseline_bios = self.baseline_bios_directory / "selected-bios-input.zip"
        self.baseline_bios.write_bytes(b"synthetic admitted baseline BIOS")
        self.baseline_bios.chmod(0o600)
        self.output = self.repo_root / "local" / "qualification" / "phase09" / "receipts"
        self.output.mkdir(parents=True, mode=0o700)
        self.visual_reference = self.output.parent / "tutorial-reference.png"
        self.visual_reference.write_bytes(b"synthetic private visual reference")
        self.visual_reference.chmod(0o600)
        self.shared_screenshot_directory = self.output / "shared-screenshots"
        self.shared_screenshot_directory.mkdir(mode=0o700)
        for directory in (self.repo_root / "local", self.private_inputs,
                          self.baseline_bios_directory,
                          self.repo_root / "local" / "qualification",
                          self.repo_root / "local" / "qualification" / "phase09", self.output,
                          self.shared_screenshot_directory):
            directory.chmod(0o700)
        self.build = self.repo_root / "build" / "owned-debug"
        self.build.mkdir(parents=True)
        self.preflight_manifest = {
            "core": {"resolved_path": self.build / "glueyneo_libretro.dylib"},
            "observed_core": {
                "resolved_path": self.build / "glueyneo_libretro_observed.dylib"},
        }
        (self.repo_root / "CMakePresets.json").write_text(json.dumps({
            "configurePresets": [{"name": "owned-debug-isolated",
                                  "binaryDir": "${sourceDir}/build/owned-debug-isolated"}],
            "buildPresets": [{"name": "owned-debug-isolated",
                              "configurePreset": "owned-debug-isolated"}],
        }), encoding="utf-8")
        self.witness = self.repo_root / "tests" / "libretro" / "retroarch_smoke.py"
        self.witness.parent.mkdir(parents=True)
        self.witness.write_text(
            "from pathlib import Path\n"
            "def parse_frontend_audio_frames(log_path):\n"
            "    marker = 'glueyneo: MVS audio frame:'\n"
            "    rows = []\n"
            "    for line in Path(log_path).read_text(encoding='utf-8').splitlines():\n"
            "        if marker in line:\n"
            "            values = [int(value) for value in line.split(marker, 1)[1].split()]\n"
            "            rows.append({'sequence': values[0], 'sampled_mask': values[1]})\n"
            "    return rows\n", encoding="utf-8")
        self.witness.write_text(
            self.witness.read_text(encoding="utf-8") +
            "def decode_png(path):\n"
            "    return (64, 64, 3, bytes([40, 80, 120]) * (64 * 64))\n"
            "def frontend_savestate_redirect_path(log):\n"
            "    marker = '[Override] Redirecting savestate to \\\"'\n"
            "    found = []\n"
            "    for line in log.decode('utf-8', errors='replace').splitlines():\n"
            "        if marker in line:\n"
            "            value = line.split(marker, 1)[1].split('\\\"', 1)[0]\n"
            "            if value.endswith('.state') and Path(value).is_absolute():\n"
            "                found.append(Path(value))\n"
            "    return found[0] if len(found) == 1 else None\n",
            encoding="utf-8")
        self.route_tool = self.repo_root / "tools" / "mvs" / "qualify_local_lb2.py"
        self.route_tool.parent.mkdir(parents=True)
        self.route_tool.write_bytes(b"synthetic public route tool")
        self.game = self.private_inputs / "game.zip"
        self.bios = self.private_inputs / "bios.zip"
        self.game.write_bytes(b"synthetic selected game")
        self.bios.write_bytes(b"synthetic selected BIOS")
        self.core = self.build / "glueyneo_libretro.dylib"
        self.observed = self.build / "glueyneo_libretro_observed.dylib"
        self.core.write_bytes(b"ordinary core")
        self.observed.write_bytes(b"observed core")
        for path in (self.game, self.bios, self.core, self.observed,
                     self.witness, self.route_tool):
            path.chmod(0o600)

    def tearDown(self):
        self.ignore_patch.stop()
        self.root_patch.stop()
        self.temporary.cleanup()

    @staticmethod
    def digest(path: Path) -> str:
        return hashlib.sha256(path.read_bytes()).hexdigest()

    def make_manifest_value(self):
        return {
            "schema": route.MANIFEST_SCHEMA,
            "selected_media": route.MEDIA_ID,
            "game_zip": {"path": str(self.game), "size_bytes": self.game.stat().st_size,
                         "sha256": self.digest(self.game)},
            "bios_zip": {"path": str(self.bios), "size_bytes": self.bios.stat().st_size,
                         "sha256": self.digest(self.bios)},
            "bios_source": "explicit-private",
            "core": {"path": str(self.core), "sha256": self.digest(self.core)},
            "observed_core": {"path": str(self.observed), "sha256": self.digest(self.observed)},
            "witness": {"path": str(self.witness), "sha256": self.digest(self.witness)},
            "route_tool": {"path": str(self.route_tool), "sha256": self.digest(self.route_tool)},
            "visual_reference": {"purpose": "how-to-play",
                                 "path": str(self.visual_reference),
                                 "sha256": self.digest(self.visual_reference)},
            "frontend": {"bundle_identifier": route.EXPECTED_FRONTEND_ID,
                         "version": route.EXPECTED_FRONTEND_VERSION,
                         "executable_sha256": "e" * 64},
            "configuration": {
                "policy": route.CONFIGURATION_POLICY,
                "frame_control_sha256": route.FRAME_CONTROL_CONFIG_SHA256,
            },
            "route": {"id": route.ROUTE_ID, "player1": "Kaede", "opponent": "Moriya",
                      "stage_policy": "ordinary-default",
                      "guest_frame_ceiling": route.MAX_GUEST_FRAMES,
                      "frontend_frame_ceiling": route.MAX_FRONTEND_FRAMES,
                      "startup_ready_policy": route.STARTUP_READY_POLICY,
                      "selector_sample_ack_policy": route.SELECTOR_SAMPLE_ACK_POLICY,
                      "first_match_capture_policy": route.FIRST_MATCH_CAPTURE_POLICY,
                      "active_round_readiness_policy": route.ACTIVE_ROUND_READINESS_POLICY,
                      "selector_inputs": list(route.SELECTOR_MASKS),
                      "active_inputs": list(route.ROUTE_MASKS)},
            "output_dir": str(self.output),
            "shared_screenshot_directory": str(self.shared_screenshot_directory),
            "selector_parent_reference": None,
        }

    def write_manifest(self, value=None) -> Path:
        path = self.repo_root / "local" / "qualification" / "phase09" / "input.json"
        path.write_text(json.dumps(value or self.make_manifest_value()), encoding="utf-8")
        path.chmod(0o600)
        return path

    def write_audio_binding_start(self, manifest, active_start_frame):
        task01_output = self.output.parent / "task01-source"
        task01_output.mkdir(mode=0o700)
        (task01_output / "shared-screenshots").mkdir(mode=0o700)
        task01_manifest_path = self.output.parent / "task01-input.json"
        task01_manifest_value = self.make_manifest_value()
        task01_manifest_value["output_dir"] = str(task01_output)
        task01_manifest_value["shared_screenshot_directory"] = str(
            task01_output / "shared-screenshots")
        task01_manifest_path.write_text(json.dumps(task01_manifest_value),
                                        encoding="utf-8")
        task01_manifest_path.chmod(0o600)
        task01_manifest = route.load_manifest(task01_manifest_path, task01_output)
        if active_start_frame != 2853:
            raise AssertionError("fixture Task-01 baseline uses the ready-row start")
        self.make_receipt(task01_manifest, task01_output)
        identity = audio_binding._binding_identity(
            task01_manifest_path, task01_output,
            Path(manifest["_manifest_path"]), self.output,
            task01_manifest, route.validate_receipt(task01_manifest, task01_output),
            manifest)
        record = {
            "schema": route.BINDING_SCHEMA,
            "status": "ready",
            "identity": identity,
            "created_at_ns": time.time_ns(),
        }
        path = self.output / route.BINDING_START_NAME
        path.write_text(json.dumps(record), encoding="utf-8")
        path.chmod(0o600)
        return path

    def write_selector_parent(self, current_manifest_value):
        parent_output = self.output.parent / "selector-parent"
        parent_output.mkdir(mode=0o700)
        shared = parent_output / "shared-screenshots"
        shared.mkdir(mode=0o700)
        parent_manifest_value = self.make_manifest_value()
        parent_manifest_value["schema"] = "glueyneo.phase09.input-manifest.v11"
        parent_manifest_value.pop("selector_parent_reference")
        parent_manifest_value["output_dir"] = str(parent_output)
        parent_manifest_value["shared_screenshot_directory"] = str(shared)
        parent_manifest_path = self.output.parent / "selector-parent-input.json"
        parent_manifest_bytes = json.dumps(parent_manifest_value).encode("utf-8")
        parent_manifest_path.write_bytes(parent_manifest_bytes)
        parent_manifest_path.chmod(0o600)
        parent_manifest = dict(parent_manifest_value)
        _parent_receipt_path, parent_receipt = self.make_receipt(
            parent_manifest, parent_output)
        parent_receipt["schema"] = "glueyneo.phase09.lb2-route-receipt.v16"
        parent_receipt_bytes = json.dumps(parent_receipt).encode("utf-8")
        (parent_output / route.RECEIPT_NAME).write_bytes(parent_receipt_bytes)
        (parent_output / route.RECEIPT_NAME).chmod(0o600)
        reference = {
            "schema": route.SELECTOR_PARENT_REFERENCE_SCHEMA,
            "manifest_path": str(parent_manifest_path),
            "manifest_sha256": hashlib.sha256(parent_manifest_bytes).hexdigest(),
            "receipt_sha256": hashlib.sha256(parent_receipt_bytes).hexdigest(),
        }
        current_manifest_value["selector_parent_reference"] = reference
        return parent_manifest_value, parent_receipt, reference

    def synthetic_timer_roi_samples(self):
        width, height = (route.LB2_ACTIVE_SAMPLE_WIDTH,
                         route.LB2_ACTIVE_SAMPLE_HEIGHT)

        def sample_for(right_digit):
            rgb = bytearray((8, 8, 8) * (width * height))

            for y in (0, 1):
                for x in list(range(4, 58)) + list(range(70, 124)):
                    offset = (y * width + x) * 3
                    rgb[offset:offset + 3] = b"\xf0\xf0\x20"

            def segment(x0, y0, x1, y1):
                for y in range(y0, y1):
                    for x in range(x0, x1):
                        offset = (y * width + x) * 3
                        rgb[offset:offset + 3] = b"\xf0\xf0\xf0"

            def paint_digit(x, enabled):
                parts = {
                    "a": (x + 3, 3, x + 8, 5),
                    "b": (x + 8, 4, x + 10, 10),
                    "c": (x + 8, 11, x + 10, 17),
                    "d": (x + 3, 16, x + 8, 18),
                    "e": (x + 1, 11, x + 3, 17),
                    "f": (x + 1, 4, x + 3, 10),
                    "g": (x + 3, 9, x + 8, 11),
                }
                for name in enabled:
                    segment(*parts[name])

            paint_digit(51, "acdfg")
            paint_digit(66, "abcdef" if right_digit == "0" else "abcdfg")
            return bytes(rgb)

        return sample_for("0"), sample_for("9")

    def synthetic_timer_roi_masks(self):
        return tuple(route.active_timer_roi_mask_from_rgb(sample)
                     for sample in self.synthetic_timer_roi_samples())

    @staticmethod
    def synthetic_round_intro_frame(kind="clear"):
        width, height, channels = 320, 224, 3
        pixels = bytearray((32, 32, 32) * (width * height))
        active_hud = kind.startswith("active-")
        if active_hud:
            kind = kind.removeprefix("active-")

        def paint(x0, y0, x1, y1, predicate=None):
            for y in range(y0, y1):
                for x in range(x0, x1):
                    if predicate is None or predicate(x - x0, y - y0):
                        offset = (y * width + x) * channels
                        pixels[offset:offset + 3] = b"\xe8\xe8\xe8"

        if kind == "glyph":
            paint(154, 106, 166, 122,
                  lambda x, y: x < 2 or x >= 10 or y < 2 or y >= 14 or
                  7 <= y <= 8)
        elif kind in {"ready-word", "title-word", "vs-word", "selector-word"}:
            paint(144, 100, 176, 138,
                  lambda x, y: x < 3 or x >= 29 or y < 3 or y >= 35)
        elif kind == "broad-effect":
            paint(135, 101, 185, 136)
        elif kind == "outside-region":
            paint(32, 106, 44, 122,
                  lambda x, y: x < 2 or x >= 10 or y < 2 or y >= 14 or
                  7 <= y <= 8)
        if active_hud:
            for y in (0, 1):
                for x in list(range(4, 58)) + list(range(70, 124)):
                    offset = (y * width + x) * channels
                    pixels[offset:offset + 3] = b"\xf0\xf0\x20"
            for y in range(8, 11):
                for x in range(60, 68):
                    offset = (y * width + x) * channels
                    pixels[offset:offset + 3] = b"\xf0\xf0\xf0"
        return width, height, channels, bytes(pixels)

    def active_match_evidence(self, capture_sha256, *, ready=False):
        masks = self.synthetic_timer_roi_masks()
        return route.active_match_capture_evidence(
            capture_sha256, masks[1 if ready else 0], not ready, not ready)

    @staticmethod
    def held_readiness_step(origin=2492, pause_confirmed=2843):
        target = origin + route.ACTIVE_ROUND_READINESS_POLL_GUEST_ROWS
        return {
            "origin_guest_frame_sequence": origin,
            "pause_target_guest_frame_sequence": (
                target - route.MAX_ROUTE_CAPTURE_PAUSE_TRANSITION_ROWS),
            "pause_confirmed_guest_frame_sequence": pause_confirmed,
            "guest_frame_sequence": target,
            "frame_advance_command": "FRAMEADVANCE",
            "frame_advance_count": target - pause_confirmed,
            "first_guest_frame_sequence": pause_confirmed + 1,
            "last_guest_frame_sequence": target,
        }

    def make_receipt(self, manifest, output=None):
        output = self.output if output is None else output
        invocation = "a" * 32
        work = output / ("work-" + invocation) / "captures"
        work.mkdir(parents=True, mode=0o700)
        capture_rows = []
        expected = [("startup-title", "title", "last blade ii"),
                    ("how-to-play", "how_to_play", "how to play"),
                    ("character-selection", "character_select", "select character kaede"),
                    ("two-player-character-selection", "two_player_character_select",
                     "player select p1 kaede p2 moriya"),
                    ("p2-confirmed-character-selection", "two_player_character_select",
                     "player select p1 kaede p2 moriya"),
                    ("first-match", "active_match", "kaede moriya time 99 default stage"),
                    ("active-readiness", "active_match",
                     "kaede moriya time 99 default stage"),
                    ("active-match-after-exchange", "active_match",
                     "kaede moriya time 99 default stage")]
        for index, (stage, token, recognized_text) in enumerate(expected):
            image = work / f"capture-{index}.png"
            image.write_bytes(f"synthetic image {index}".encode())
            image.chmod(0o600)
            capture_row = {"stage": stage, "token": token,
                           "recognized_text": recognized_text,
                           "relative_path": f"captures/{image.name}",
                           "sha256": self.digest(image),
                           "capture_frontend_elapsed_ms": 526,
                           "capture_frontend_observer_warm": index > 0,
                           "binding": {
                               "sample_sequence_interval": [
                                   [75, 75], [330, 330], [399, 399], [666, 666],
                                   [670, 670], [2492, 2492], [2852, 2852],
                                   [2892, 2892]
                               ][index],
                               "successful_video_interval": [
                                   [75, 75], [330, 330], [399, 399], [666, 666],
                                   [670, 670], [2492, 2492], [2852, 2852],
                                   [2892, 2892]
                               ][index],
                           }}
            if stage == "how-to-play":
                capture_row["binding"].update(
                    sampled_mask=0, guest_frame_sequence=330,
                    exact_frame="paused-before-first-how-to-play-confirm",
                    capture_sha256=capture_row["sha256"])
            if stage in {"startup-title", "character-selection",
                         "two-player-character-selection",
                         "p2-confirmed-character-selection", "first-match",
                         "active-readiness"}:
                sample_sequence = capture_row["binding"][
                    "sample_sequence_interval"][1]
                video_sequence = capture_row["binding"][
                    "successful_video_interval"][1]
                capture_row["binding"].update(
                    sampled_mask=0, guest_frame_sequence=sample_sequence,
                    exact_frame="paused-during-route-capture",
                    capture_sha256=capture_row["sha256"])
                accepted = stage in {"first-match", "active-readiness"}
                held_step = (self.held_readiness_step()
                             if stage == "active-readiness" else None)
                capture_row["capture_pause"] = {
                    "status": ("accepted-active-match" if accepted else
                               "resumed-after-capture"),
                    "pause_command": ("FRAMEADVANCE_HELD" if held_step else
                                      "PAUSE_TOGGLE"),
                    "pause_guest_frame_sequence": sample_sequence,
                    "pause_video_sequence": video_sequence,
                    "guest_row_count_at_capture": sample_sequence,
                    "guest_rows_stable_during_capture": True,
                    "frame_advance_command": None if accepted else "FRAMEADVANCE",
                    "resume_ack_guest_frame_sequence": (None if accepted else
                                                         sample_sequence + 1),
                    "resume_ack_sampled_mask": None if accepted else 0,
                    "resume_command": None if accepted else "PAUSE_TOGGLE",
                }
                if held_step is not None:
                    capture_row["capture_pause"][
                        "held_neutral_frame_step"] = held_step
                if accepted:
                    capture_row["classification_pause"] = {
                        "status": "accepted",
                        "pause_command": ("FRAMEADVANCE_HELD" if held_step else
                                          "PAUSE_TOGGLE"),
                        "pause_confirmed_guest_frame_sequence": sample_sequence,
                        "pause_confirmed_video_sequence": video_sequence,
                        "ocr_completed_guest_frame_sequence": sample_sequence,
                        "ocr_completed_video_sequence": video_sequence,
                        "guest_rows_stable_during_ocr": True,
                        "resume_command": None,
                        "resume_ack_guest_frame_sequence": None,
                        "resume_ack_sampled_mask": None,
                    }
                    if held_step is not None:
                        capture_row["classification_pause"][
                            "held_neutral_frame_step"] = held_step
            if stage == "active-match-after-exchange":
                capture_row["binding"]["guest_frame_sequence"] = 2892
                capture_row["binding"]["exact_frame"] = (
                    "paused-after-fixed-active-input")
            if stage in {"first-match", "active-readiness"}:
                capture_row["round_readiness"] = (
                    {"timer_roi_mask": self.synthetic_timer_roi_masks()[0],
                     "round_intro_present": True,
                     "round_intro_graphic_present": False}
                    if stage == "first-match" else
                    {"timer_roi_mask": self.synthetic_timer_roi_masks()[1],
                     "round_intro_present": False,
                     "round_intro_graphic_present": False})
            if stage in {"two-player-character-selection",
                         "p2-confirmed-character-selection"}:
                capture_row["selector_cursor_evidence"] = route.selector_cursor_evidence(
                    capture_row["sha256"])
            if token == "active_match":
                if "round_readiness" not in capture_row:
                    capture_row["round_readiness"] = {
                        "timer_roi_mask": self.synthetic_timer_roi_masks()[1],
                        "round_intro_present": False,
                        "round_intro_graphic_present": False}
                capture_row["active_match_evidence"] = route.active_match_capture_evidence(
                    capture_row["sha256"],
                    capture_row["round_readiness"]["timer_roi_mask"],
                    capture_row["round_readiness"]["round_intro_present"],
                    capture_row["round_readiness"][
                        "round_intro_graphic_present"])
            capture_rows.append(capture_row)
        manifest["game_zip"]["sha256"]
        active_text = "kaede moriya time 99 default stage"
        receipt = {
            "schema": route.RECEIPT_SCHEMA,
            "status": "pass",
            "mode": "route",
            "invocation_id": invocation,
            "collector_identity": invocation,
            "fixed_target": {"player1": "Kaede", "opponent": "Moriya",
                             "stage_policy": "ordinary-default",
                             "guest_frame_ceiling": route.MAX_GUEST_FRAMES,
                             "frontend_frame_ceiling": route.MAX_FRONTEND_FRAMES,
                             "startup_ready_policy": route.STARTUP_READY_POLICY,
                             "selector_sample_ack_policy": route.SELECTOR_SAMPLE_ACK_POLICY,
                             "first_match_capture_policy": route.FIRST_MATCH_CAPTURE_POLICY,
                             "active_round_readiness_policy": route.ACTIVE_ROUND_READINESS_POLICY,
                             "selector_inputs": list(route.SELECTOR_MASKS),
                             "active_inputs": list(route.ROUTE_MASKS)},
            "identity": {"game_sha256": manifest["game_zip"]["sha256"],
                         "bios_sha256": manifest["bios_zip"]["sha256"],
                         "ordinary_core_sha256": manifest["core"]["sha256"],
                         "observed_core_sha256": manifest["observed_core"]["sha256"],
                         "witness_sha256": manifest["witness"]["sha256"],
                         "route_tool_sha256": manifest["route_tool"]["sha256"],
                         "visual_reference_sha256":
                             manifest["visual_reference"]["sha256"],
                         "core_sha256": "1" * 64, "info_sha256": "2" * 64,
                         "comparison_sha256": "3" * 64, "config_sha256": "4" * 64},
            "startup_ready": {"event_kind": "R", "sample_sequence": 8,
                               "sampled_mask": 0, "successful_video_sequence": 108,
                               "executed_cycles": 1_620_000, "invocation_id": invocation},
            "ordered_checkpoints": ["bios_title_demo_ready", "title",
                                    "how_to_play_interstitial", "character_select",
                                    "two_player_character_select", "p2_moriya_confirmed",
                                    "p1_kaede_confirmed", "first_match_moriya",
                                    "active_round_ready",
                                    "movement_attack_release"],
            "captures": capture_rows,
            "selector_inputs": self.selector_fixture_inputs(),
            "tutorial_confirm_gate": route.tutorial_confirm_gate_evidence(
                77, 79, capture_rows[1], 330, 333),
            "selection_target": {"player1": "Kaede",
                                 "player2": "Moriya",
                                 "evidence": "fresh-two-player-selection-before-confirmation",
                                 "capture_sha256": capture_rows[3]["sha256"]},
            "first_match_capture_schedule": {
                "policy": route.FIRST_MATCH_CAPTURE_POLICY,
                "p2_confirmation_guest_sequence": 670,
                "first_capture_target_guest_sequence": 2492,
                "fallback_neutral_guest_rows": 60,
                "max_capture_attempts": 2,
                "audio_window_frames": len(route.ROUTE_MASKS),
                "first_required_guest_rows": route.first_match_capture_plan(
                    670, 670, audio_window=False)["first_required_guest_rows"],
                "required_guest_rows": route.first_match_capture_plan(
                    670, 670, audio_window=False)["required_guest_rows"],
                "frontend_budget": route.first_match_frontend_budgets(
                    route.first_match_capture_plan(670, 670, audio_window=False),
                    capture_rows[:5]),
                "capture_attempts": [{
                    "guest_sequence": 2492, "token": "active_match",
                }],
                "runtime_frontend_budget_checks": [{
                    "after_capture_guest_sequence": 2492,
                    "purpose": "window-and-final-capture",
                    "budget": route.first_match_window_frontend_budget(
                        2492, capture_rows[:6], audio_window=False),
                }],
            },
            "active_round_readiness": {
                "policy": route.ACTIVE_ROUND_READINESS_POLICY,
                "status": "ready",
                "baseline_capture_sha256": capture_rows[5]["sha256"],
                "baseline_guest_frame_sequence": 2492,
                "baseline_video_sequence": 2492,
                "baseline_observation": {
                    "timer_roi_mask": capture_rows[5]["round_readiness"][
                        "timer_roi_mask"], "round_intro_present": True,
                    "round_intro_graphic_present": False},
                "poll_interval_guest_rows":
                    route.ACTIVE_ROUND_READINESS_POLL_GUEST_ROWS,
                "max_poll_count": route.MAX_ACTIVE_ROUND_READINESS_POLLS,
                "max_guest_rows_per_poll":
                    route.MAX_ACTIVE_ROUND_READINESS_PAUSE_ROWS,
                "polls": [{
                    "guest_frame_sequence": 2852,
                    "video_sequence": 2852,
                    "capture_sha256": capture_rows[6]["sha256"],
                    "observation": {
                        "timer_roi_mask": capture_rows[6]["round_readiness"][
                            "timer_roi_mask"], "round_intro_present": False,
                        "round_intro_graphic_present": False},
                    "neutral_guest_rows": 360,
                    "budget": route.active_round_readiness_budget(
                        2492, capture_rows[:6], audio_window=False,
                        polls_remaining=1,
                        future_capture_elapsed_overrides_ms=[
                            route.ACTIVE_READINESS_CAPTURE_RESERVE_MS,
                            route.ACTIVE_POST_EXCHANGE_CAPTURE_RESERVE_MS]),
                }],
                "budget_before_poll": route.active_round_readiness_budget(
                    2492, capture_rows[:6], audio_window=False,
                    polls_remaining=1,
                    future_capture_elapsed_overrides_ms=[
                        route.ACTIVE_READINESS_CAPTURE_RESERVE_MS,
                        route.ACTIVE_POST_EXCHANGE_CAPTURE_RESERVE_MS]),
                "budget_after_poll": route.active_round_readiness_budget(
                    2852, capture_rows[:7], audio_window=False,
                    polls_remaining=0,
                    future_capture_elapsed_overrides_ms=[
                        route.ACTIVE_POST_EXCHANGE_CAPTURE_RESERVE_MS]),
                "earliest_active_input_start_frame": 2853,
                "active_input_start_frame": 2853,
                "ready_guest_frame_sequence": 2852,
            },
            "active_input_rows": list(route.ROUTE_MASKS),
            "frame_budget_observation": route.route_frame_budget_observation(
                2892, capture_rows),
            "active_input_start_frame": 2853,
            "active_input_frames": list(range(2853, 2853 + len(route.ROUTE_MASKS))),
            "active_input_events": route.active_input_event_evidence(2853),
            "active_input_control": {
                "transport": "private-stdin", "pause_command": "PAUSE_TOGGLE",
                "pause_confirmed_guest_frame": 2852,
                "frame_advance_command": "FRAMEADVANCE",
                "frame_advance_count": len(route.ROUTE_MASKS),
                "capture_command": "SCREENSHOT",
                "paused_capture_video_sequence": 2892,
                "paused_capture_guest_frame_sequence": 2892,
                "network_control_enabled": False,
            },
            "visible_effect": {"changed_pixels": 120, "sampled_pixels": 1000,
                               "changed_fraction": 0.12},
            "stage_evidence": {"selection_policy": "two-player-ordinary-default",
                               "active_match_frame_sha256": capture_rows[5]["sha256"],
                               "recognized_hud_text": active_text,
                               "active_match_evidence": capture_rows[5][
                                   "active_match_evidence"]},
            "frontend_identity": {"bundle_identifier": route.EXPECTED_FRONTEND_ID,
                                  "version": route.EXPECTED_FRONTEND_VERSION,
                                  "executable_sha256": manifest["frontend"]["executable_sha256"]},
            "process_start": "synthetic-owned-child-start",
            "guest_frames": 2892,
        }
        selector_masks = {item["guest_frame_start"]: item["mask"]
                          for item in receipt["selector_inputs"]}
        active_masks = {frame: mask for frame, mask in zip(
            receipt["active_input_frames"], receipt["active_input_rows"])}
        log_rows = []
        for sequence in range(1, receipt["guest_frames"] + 1):
            mask = active_masks.get(sequence, selector_masks.get(sequence, 0))
            log_rows.append(
                "glueyneo: MVS audio frame: " +
                f"{sequence} {mask} 202752 2 0 " + "0 " * 13 + "\n")
        log_path = work.parent / "process-output.log"
        log_path.write_text("".join(log_rows), encoding="utf-8", newline="\n")
        log_path.chmod(0o600)
        receipt_path = output / route.RECEIPT_NAME
        receipt_path.write_text(json.dumps(receipt), encoding="utf-8")
        receipt_path.chmod(0o600)
        return receipt_path, receipt

    @staticmethod
    def add_speculative_how_to_play_page_retry(receipt):
        selector = receipt["selector_inputs"]
        selector[6:6] = [
            {"phase": "advance-how-to-play-page-2", "mask": 0x40,
             "frames": 1, "guest_frame_start": 271, "guest_frame_end": 271},
            {"phase": "advance-how-to-play-page-2-release", "mask": 0,
             "frames": 1, "guest_frame_start": 272, "guest_frame_end": 272},
        ]
        return receipt

    def make_audio_pair_receipt(self, manifest):
        spec = importlib.util.spec_from_file_location(
            "glueyneo_lb2_audio_receipt_smoke",
            ROOT / "tests/libretro/retroarch_smoke.py")
        smoke = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = smoke
        spec.loader.exec_module(smoke)
        self.write_audio_binding_start(manifest, 2853)
        binding = route.task01_audio_start_binding(manifest, self.output)
        base = binding["_task01_receipt"]
        pcm_runs = {}
        child_receipts = {}
        for variant in ("action", "omission"):
            invocation = "b" * 31 + ("1" if variant == "action" else "2")
            child_output = self.output / variant
            child_output.mkdir(mode=0o700)
            child_work = child_output / ("work-" + invocation)
            child_work.mkdir(mode=0o700)
            captures = child_work / "captures"
            captures.mkdir(mode=0o700)
            child_savestates = child_work / "savestates"
            child_savestates.mkdir(mode=0o700)
            override_path = child_work / "audio-savestate-override.cfg"
            override_bytes = (
                f'savestate_directory = "{child_savestates.resolve()}"\n').encode()
            override_path.write_bytes(override_bytes)
            override_path.chmod(0o600)
            state_name = Path(manifest["game_zip"]["resolved_path"]).stem + ".state"
            child = copy.deepcopy(base)
            child.update(invocation_id=invocation, collector_identity=invocation,
                         audio_variant=variant,
                         audio_savestate_runtime_path=(
                             f"work-{invocation}/savestates/{state_name}"),
                         audio_savestate_override={
                             "schema": route.AUDIO_SAVESTATE_OVERRIDE_SCHEMA,
                             "config_relative_path":
                                 f"work-{invocation}/audio-savestate-override.cfg",
                             "config_sha256": hashlib.sha256(override_bytes).hexdigest(),
                             "savestate_directory_relative_path":
                                 f"work-{invocation}/savestates"})
            child["identity"]["shared_screenshot_directory"] = str(
                manifest["resolved_shared_screenshot_directory"])
            child["startup_ready"]["invocation_id"] = invocation
            child["task01_route_reference"] = route.task01_audio_route_reference(binding)
            reused = route.materialize_task01_reused_captures(binding, captures)
            reused_pre = [item for item in reused if item.get("stage") !=
                          "active-match-after-exchange"]
            reused_after = next(item for item in reused if item.get("stage") ==
                                "active-match-after-exchange")
            child["captures"] = reused_pre
            active_capture = next(item for item in child["captures"]
                                  if item.get("stage") == "first-match" and
                                  item.get("token") == "active_match")
            fresh_digest = active_capture["sha256"]

            source_ready = next(item for item in base["captures"]
                                if item.get("stage") == "active-readiness" and
                                item.get("token") == "active_match")
            ready_capture = copy.deepcopy(source_ready)
            ready_image = captures / "audio-fresh-ready.png"
            ready_image.write_bytes(b"synthetic fresh ready HUD image")
            ready_image.chmod(0o600)
            ready_digest = self.digest(ready_image)
            ready_capture["relative_path"] = "captures/" + ready_image.name
            ready_capture["sha256"] = ready_digest
            ready_capture["capture_frontend_elapsed_ms"] = 81
            ready_capture["active_match_evidence"] = route.active_match_capture_evidence(
                ready_digest, self.synthetic_timer_roi_masks()[1], False)
            ready_capture["binding"].update(
                sample_sequence_interval=[2852, 2852],
                successful_video_interval=[2852, 2852],
                guest_frame_sequence=2852, capture_sha256=ready_digest)
            ready_capture["capture_pause"].update(
                pause_guest_frame_sequence=2852,
                guest_row_count_at_capture=2852,
                pause_video_sequence=2852)
            ready_capture["classification_pause"].update(
                pause_confirmed_guest_frame_sequence=2852,
                pause_confirmed_video_sequence=2852,
                ocr_completed_guest_frame_sequence=2852,
                ocr_completed_video_sequence=2852)
            held_step = self.held_readiness_step(origin=2492, pause_confirmed=2843)
            for pause_key in ("capture_pause", "classification_pause"):
                ready_capture[pause_key]["pause_command"] = "FRAMEADVANCE_HELD"
                ready_capture[pause_key]["held_neutral_frame_step"] = held_step
            ready_capture["round_readiness"] = {
                "timer_roi_mask": self.synthetic_timer_roi_masks()[1],
                "round_intro_present": False,
                "round_intro_graphic_present": False}
            child["captures"].append(ready_capture)
            child["captures"].append(reused_after)
            child["selection_target"] = base["selection_target"]
            child["ordered_checkpoints"] = base["ordered_checkpoints"]
            child["visible_effect"] = base["visible_effect"]
            child["stage_evidence"] = {
                "selection_policy": "two-player-ordinary-default",
                "active_match_frame_sha256": active_capture["sha256"],
                "recognized_hud_text": active_capture["recognized_text"],
                "active_match_evidence": active_capture["active_match_evidence"],
            }
            child["active_round_readiness"] = copy.deepcopy(
                base["active_round_readiness"])
            readiness = child["active_round_readiness"]
            readiness.update(
                baseline_capture_sha256=active_capture["sha256"],
                baseline_guest_frame_sequence=2492,
                baseline_video_sequence=2492,
                ready_guest_frame_sequence=2852,
                earliest_active_input_start_frame=2853,
                active_input_start_frame=2853,
                polls=[{
                    "guest_frame_sequence": 2852,
                    "video_sequence": 2852,
                    "capture_sha256": ready_digest,
                    "observation": {
                        "timer_roi_mask": self.synthetic_timer_roi_masks()[1],
                        "round_intro_present": False,
                        "round_intro_graphic_present": False},
                    "neutral_guest_rows": 360,
                    "budget": None,
                }])
            active_index = child["captures"].index(active_capture)
            ready_index = child["captures"].index(ready_capture)
            readiness_budget = route.active_round_readiness_budget(
                2492, child["captures"][:active_index + 1], audio_window=True,
                polls_remaining=route.MAX_ACTIVE_ROUND_READINESS_POLLS,
                future_capture_elapsed_overrides_ms=[
                    route.ACTIVE_HUD_COLD_CAPTURE_RESERVE_MS])
            readiness["budget_before_poll"] = readiness_budget
            readiness["polls"][0]["budget"] = readiness_budget
            readiness["budget_after_poll"] = route.active_round_readiness_budget(
                2852, child["captures"][:ready_index + 1], audio_window=True,
                polls_remaining=0,
                future_capture_elapsed_overrides_ms=[])
            child["first_match_capture_schedule"] = {
                "policy": route.TASK01_PARENT_BASELINE_READINESS_POLICY,
                "p2_confirmation_guest_sequence": 670,
                "first_capture_target_guest_sequence": 2492,
                "fallback_neutral_guest_rows": 0,
                "max_capture_attempts": 0,
                "audio_window_frames": route.AUDIO_WINDOW_FRAMES,
                "first_required_guest_rows": 2982,
                "required_guest_rows": 2982,
                "frontend_budget": readiness_budget,
                "capture_attempts": [],
                "runtime_frontend_budget_checks": [{
                    "after_capture_guest_sequence": 2852,
                    "purpose": "task01-readiness-and-audio-window",
                    "budget": readiness["budget_after_poll"],
                }],
            }
            child["task01_baseline_alignment"] = {
                "policy": route.TASK01_PARENT_BASELINE_READINESS_POLICY,
                "p2_confirmation_guest_sequence": 670,
                "alignment_start_guest_sequence": 674,
                "parent_baseline_guest_sequence": 2492,
                "pause_target_guest_sequence": 2482,
                "pause_confirmed_guest_sequence": 2484,
                "pause_confirmed_video_sequence": 2483,
                "frame_advance_command": "FRAMEADVANCE",
                "frame_advance_count": 8,
                "first_frame_advance_guest_sequence": 2485,
                "last_frame_advance_guest_sequence": 2492,
                "neutral_guest_rows": 2492 - 674 + 1,
                "guest_rows_neutral": True,
                "paused_at_parent_baseline": True,
            }
            child["active_input_start_frame"] = 2853
            child["active_start_alignment"] = route.audio_start_alignment_plan(2852, 2853)
            child["active_input_frames"] = list(
                range(2853, 2853 + len(route.ROUTE_MASKS)))
            masks = route.audio_active_input_masks(variant)
            active_masks = masks[:len(route.ROUTE_MASKS)]
            child["active_input_rows"] = list(active_masks)
            child["active_input_events"] = route.active_input_event_evidence(
                2853, masks=active_masks,
                audio_variant=variant)
            child["guest_frames"] = 2852 + route.AUDIO_WINDOW_FRAMES
            child["frame_budget_observation"] = (
                route.route_frame_budget_observation(
                    child["guest_frames"], child["captures"]))
            child["frontend_exit_code"] = 0
            child["audio_recording_finalization"] = {
                "guest_frame_sequence": child["guest_frames"],
                "guest_row_count": child["guest_frames"],
                "frontend_exit_code": 0, "shutdown_command": "QUIT",
                "guest_rows_unchanged": True,
            }
            child["active_input_control"]["pause_confirmed_guest_frame"] = 2852
            child["active_input_control"]["capture_command"] = "TASK01_REFERENCE"
            child["active_input_control"]["paused_capture_guest_frame_sequence"] = 2892
            child["active_input_control"]["paused_capture_video_sequence"] = 2892
            child["first_match_capture_schedule"]["runtime_frontend_budget_checks"] = [{
                "after_capture_guest_sequence": 2852,
                "purpose": "task01-readiness-and-audio-window",
                "budget": readiness["budget_after_poll"],
            }]

            start_frame = child["active_input_start_frame"]
            input_rows = [
                {"sequence": start_frame + offset,
                 "sampled_mask": masks[offset], "audio_frames": 2}
                for offset in range(route.AUDIO_WINDOW_FRAMES)]
            pcm_values = []
            for frame in range(1, child["guest_frames"] + 1):
                for sample in range(2):
                    base_value = 500 + frame + sample
                    if variant == "action" and frame >= start_frame + 9:
                        base_value += 800
                    pcm_values.extend((base_value, -base_value))
            complete_pcm = struct.pack("<" + "h" * len(pcm_values), *pcm_values)
            sample_offset = (start_frame - 1) * 2
            window_pcm = complete_pcm[sample_offset * 4:
                                      (sample_offset + route.AUDIO_WINDOW_FRAMES * 2) * 4]
            pcm_runs[variant] = window_pcm
            pcm_path = child_work / "audio-window.pcm"
            pcm_path.write_bytes(window_pcm)
            pcm_path.chmod(0o600)
            child["audio_window"] = {
                "start_guest_frame": start_frame,
                "frames": route.AUDIO_WINDOW_FRAMES,
                "input_rows": input_rows,
                "format": route.AUDIO_PCM_FORMAT,
                "sample_rate_hz": route.AUDIO_SAMPLE_RATE_HZ,
                "channels": 2,
                "sample_width_bytes": 2,
                "sample_offset_frames": sample_offset,
                "frame_advance_count": route.AUDIO_WINDOW_FRAMES,
                "paused_capture_guest_frame_sequence":
                    start_frame + len(route.ROUTE_MASKS) - 1,
                "sample_frames": route.AUDIO_WINDOW_FRAMES * 2,
                "pcm_bytes": len(window_pcm),
                "pcm_sha256": hashlib.sha256(window_pcm).hexdigest(),
                "pcm_relative_path": f"work-{invocation}/audio-window.pcm",
            }

            selector_masks = {item["guest_frame_start"]: item["mask"]
                              for item in child["selector_inputs"]}
            active_start = start_frame
            log_rows = [
                "[INFO] [Override] Redirecting savestate to "
                f'"{child_savestates / state_name}".\n']
            for sequence in range(1, child["guest_frames"] + 1):
                mask = (masks[sequence - active_start]
                        if active_start <= sequence < active_start + len(masks)
                        else selector_masks.get(sequence, 0))
                log_rows.append(
                    "glueyneo: MVS audio frame: " +
                    f"{sequence} {mask} 202752 2 0 " + "0 " * 13 + "\n")
            log_path = child_work / "process-output.log"
            log_path.write_text("".join(log_rows), encoding="utf-8", newline="\n")
            log_path.chmod(0o600)

            recording_path = captures / "frontend-audio-callback.wav"
            # Windows updates the file timestamp on a coarser clock tick than
            # time.time_ns(), so keep a one-second synthetic window around the
            # write; the parser's freshness contract is unchanged.
            start_ns = time.time_ns() - 1_000_000_000
            with wave.open(str(recording_path), "wb") as target:
                target.setnchannels(2)
                target.setsampwidth(2)
                target.setframerate(48_000)
                target.writeframes(complete_pcm)
            recording_path.chmod(0o600)
            finish_ns = time.time_ns() + 1_000_000_000
            parsed = smoke.parse_frontend_audio_capture(
                recording_path, owned_directory=captures,
                started_ns=start_ns, finished_ns=finish_ns)
            child["audio_recording"] = {
                key: parsed[key] for key in (
                    "container", "stage", "format", "sample_rate_hz", "channels",
                    "sample_width_bytes", "sample_frames", "pcm_bytes", "pcm_sha256",
                    "recording_sha256", "capture_bytes", "capture_started_ns",
                    "capture_finished_ns", "capture_mtime_ns", "nonzero_samples",
                    "peak_sample")}
            child["audio_recording"].update(
                startup_empty_recordings=0,
                source_recording_owner="capture_directory",
                source_recording_sha256=parsed["recording_sha256"],
                relative_path=(recording_path.relative_to(self.output).as_posix()))
            child_receipt_path = child_output / route.RECEIPT_NAME
            child_receipt_path.write_text(json.dumps(child), encoding="utf-8")
            child_receipt_path.chmod(0o600)
            child_receipts[variant] = child

        def envelope(label):
            return {"status": "pass", "route_id": route.ROUTE_ID,
                    "identity": child_receipts[label]["identity"],
                    "window": {**child_receipts[label]["audio_window"],
                               "pcm": pcm_runs[label]}}

        comparison = route.compare_callback_pcm_windows(
            envelope("action"), envelope("omission"))
        receipt = {"schema": route.AUDIO_RECEIPT_SCHEMA, "status": "pass",
                   "mode": "audio", "route_id": route.ROUTE_ID,
                   "task01_active_input_start_frame": 2853,
                   "task01_selector_inputs": self.selector_fixture_inputs(),
                   "identity": child_receipts["action"]["identity"],
                   "runs": child_receipts, "comparison": comparison,
                   "completed_at_ns": time.time_ns()}
        return smoke, json.loads(json.dumps(receipt)), child_receipts

    def test_bios_title_demo_readiness_uses_the_bounded_in_memory_event(self):
        invocation = "a" * 32
        video = {"event_kind": "V", "sample_sequence": 533,
                 "sampled_mask": 0, "successful_video_sequence": 533,
                 "executed_cycles": 108_000_000, "invocation_id": invocation}
        ready = {"event_kind": "R", "sample_sequence": 533,
                 "sampled_mask": 0, "successful_video_sequence": 533,
                 "executed_cycles": 108_000_000, "invocation_id": invocation}
        player_start = {**ready, "event_kind": "P"}

        recognize = getattr(route, "mvs_startup_ready", lambda *_args: None)
        self.assertEqual(recognize([video, player_start, ready], invocation), {
            "event_kind": "R", "sample_sequence": 533, "sampled_mask": 0,
            "successful_video_sequence": 533, "executed_cycles": 108_000_000,
            "invocation_id": invocation,
        })
        self.assertIsNone(recognize([video, player_start], invocation))
        with self.assertRaises(route.QualificationError):
            recognize([{**ready, "sampled_mask": 1}], invocation)
        with self.assertRaises(route.QualificationError):
            recognize([{**ready, "invocation_id": "b" * 32}], invocation)

    def test_selector_input_evidence_binds_the_exact_observed_guest_frame(self):
        before = [{"sequence": 120, "sampled_mask": 0}]
        after = before + [{"sequence": 121, "sampled_mask": 1}]
        record = getattr(route, "selector_input_evidence", lambda *_args: None)(
            "credit", 1, before, after)
        self.assertEqual(record, {
            "phase": "credit", "mask": 1, "frames": 1,
            "guest_frame_start": 121, "guest_frame_end": 121,
        })
        with self.assertRaises(route.QualificationError):
            route.selector_input_evidence("credit", 1, before,
                                          before + [{"sequence": 121,
                                                     "sampled_mask": 0}])

    def test_how_to_play_confirmation_gate_is_fixed_to_the_successful_p1_start_delta(self):
        due = getattr(route, "how_to_play_confirm_due_frame", lambda *_args: None)
        capture = getattr(route, "how_to_play_confirm_capture_frame", lambda *_args: None)
        neutral_steps = getattr(route, "how_to_play_neutral_step_count", lambda *_args: None)
        self.assertEqual(due(908), 1162)
        self.assertEqual(capture(908), 1161)
        self.assertEqual(neutral_steps(908, 910), 251)
        with self.assertRaises(route.QualificationError):
            neutral_steps(908, 1162)
        with self.assertRaises(route.QualificationError):
            due(route.MAX_GUEST_FRAMES - 200)

    def test_selector_input_evidence_rejects_speculative_tutorial_page_retry(self):
        before = [{"sequence": 120, "sampled_mask": 0}]
        with self.assertRaises(route.QualificationError):
            route.selector_input_evidence(
                "advance-how-to-play-page-2", 0x40, before,
                before + [{"sequence": 121, "sampled_mask": 0x40}])

    def test_route_receipt_rejects_speculative_tutorial_page_retry(self):
        manifest = route.load_manifest(self.write_manifest(), self.output)
        _path, receipt = self.make_receipt(manifest)
        self.assertIsNotNone(route.validate_receipt_record(manifest, self.output, receipt))
        retry = self.add_speculative_how_to_play_page_retry(copy.deepcopy(receipt))
        with self.assertRaises(route.QualificationError):
            route.validate_receipt_record(manifest, self.output, retry)

    def test_route_receipt_requires_due_frame_tutorial_capture_and_neutral_gate(self):
        manifest = route.load_manifest(self.write_manifest(), self.output)
        _path, receipt = self.make_receipt(manifest)
        self.assertIsNotNone(route.validate_receipt_record(manifest, self.output, receipt))

        early_capture = copy.deepcopy(receipt)
        capture = next(item for item in early_capture["captures"]
                       if item.get("stage") == "how-to-play")
        capture["binding"]["sample_sequence_interval"] = [267, 267]
        capture["binding"]["guest_frame_sequence"] = 267
        with self.assertRaises(route.QualificationError):
            route.validate_receipt_record(manifest, self.output, early_capture)

        early_confirm = copy.deepcopy(receipt)
        early_confirm["selector_inputs"][4]["guest_frame_start"] = 268
        early_confirm["selector_inputs"][4]["guest_frame_end"] = 268
        with self.assertRaises(route.QualificationError):
            route.validate_receipt_record(manifest, self.output, early_confirm)

        log = self.output / ("work-" + receipt["invocation_id"]) / "process-output.log"
        lines = log.read_text(encoding="utf-8").splitlines()
        fields = lines[199].split()
        fields[5] = str(0x40)
        lines[199] = " ".join(fields)
        log.write_text("\n".join(lines) + "\n", encoding="utf-8")
        log.chmod(0o600)
        with self.assertRaises(route.QualificationError):
            route.validate_receipt_record(manifest, self.output, receipt)

    def test_selector_discovery_receipt_requires_join_capture_and_no_confirm(self):
        capture = {"stage": "two-player-character-selection",
                   "sha256": "a" * 64, "token": "two_player_character_select",
                   "recognized_text": "player select p2",
                   "selector_cursor_evidence": route.selector_cursor_evidence("a" * 64)}
        rows = [{"phase": phase, "mask": mask, "frames": 1,
                 "guest_frame_start": frame, "guest_frame_end": frame}
                for frame, (phase, mask) in enumerate(
                    zip(route.DISCOVERY_SELECTOR_PHASES,
                        route.DISCOVERY_SELECTOR_MASKS), 1)]
        receipt = {
            "schema": route.DISCOVERY_RECEIPT_SCHEMA,
            "mode": "selector-discovery", "status": "discovered",
            "selector_inputs": rows, "captures": [capture],
            "discovery": {"status": "awaiting-private-cursor-review",
                          "selector_capture_sha256": capture["sha256"]},
            "guest_frames": len(rows),
            "ordered_checkpoints": ["two_player_selector_capture"],
        }
        route.validate_selector_discovery_contract(receipt)

        for evidence in (None,
                         {**capture["selector_cursor_evidence"],
                          "p1_slot": "first-row-right"},
                         {**capture["selector_cursor_evidence"],
                          "p2_slot": "first-row-left"}):
            selector_capture = dict(capture)
            if evidence is None:
                selector_capture.pop("selector_cursor_evidence")
            else:
                selector_capture["selector_cursor_evidence"] = evidence
            receipt["captures"] = [selector_capture]
            with self.assertRaises(route.QualificationError):
                route.validate_selector_discovery_contract(receipt)
        receipt["captures"] = [capture]

        receipt["selector_inputs"] = rows + [{
            "phase": "confirm-moriya", "mask": 0x10000, "frames": 1,
            "guest_frame_start": 11, "guest_frame_end": 11}]
        with self.assertRaises(route.QualificationError):
            route.validate_selector_discovery_contract(receipt)

        receipt["selector_inputs"] = rows
        receipt["captures"] = []
        with self.assertRaises(route.QualificationError):
            route.validate_selector_discovery_contract(receipt)

    def test_selector_input_evidence_skips_neutral_frame_before_sampled_press(self):
        before = [{"sequence": 120, "sampled_mask": 0}]
        after = before + [{"sequence": 121, "sampled_mask": 0},
                          {"sequence": 122, "sampled_mask": 1}]
        self.assertEqual(route.selector_input_evidence("credit", 1, before, after), {
            "phase": "credit", "mask": 1, "frames": 1,
            "guest_frame_start": 122, "guest_frame_end": 122,
        })

    def test_task01_selector_input_target_alignment_is_exact_and_fails_closed(self):
        log = Path("private-route-log")
        on_time = [{"sequence": sequence, "sampled_mask": 1}
                   for sequence in range(1, 10)]
        with mock.patch.object(route, "read_route_rows",
                               return_value=on_time), \
                mock.patch.object(route, "wait_rows") as wait:
            rows = route.wait_for_selector_input_target(
                object(), log, object(), object(), 10,
                route.time.monotonic() + 5, 1)
        self.assertEqual(rows, on_time)
        wait.assert_not_called()

        early = [{"sequence": sequence, "sampled_mask": 0}
                 for sequence in range(1, 8)]
        aligned = early + [{"sequence": 8, "sampled_mask": 0},
                           {"sequence": 9, "sampled_mask": 0}]
        with mock.patch.object(route, "read_route_rows",
                               return_value=early), \
                mock.patch.object(route, "wait_rows",
                                  return_value=aligned) as wait:
            rows = route.wait_for_selector_input_target(
                object(), log, object(), object(), 10,
                route.time.monotonic() + 5, 0)
        self.assertEqual(rows, aligned)
        wait.assert_called_once()

        late = on_time + [{"sequence": 10, "sampled_mask": 0}]
        with mock.patch.object(route, "read_route_rows",
                               return_value=late), \
                mock.patch.object(route, "wait_rows") as wait:
            with self.assertRaises(route.QualificationError):
                route.wait_for_selector_input_target(
                    object(), log, object(), object(), 10,
                    route.time.monotonic() + 5, 0)
        wait.assert_not_called()

        non_neutral_gap = [{"sequence": sequence, "sampled_mask": 1}
                           for sequence in range(1, 8)]
        with mock.patch.object(route, "read_route_rows",
                               return_value=non_neutral_gap), \
                mock.patch.object(route, "wait_rows") as wait:
            with self.assertRaises(route.QualificationError):
                route.wait_for_selector_input_target(
                    object(), log, object(), object(), 10,
                    route.time.monotonic() + 5, 0)
        wait.assert_not_called()

        wrong_immediate_predecessor = [{"sequence": sequence, "sampled_mask": 0}
                                       for sequence in range(1, 9)] + [
                                           {"sequence": 9, "sampled_mask": 2}]
        with mock.patch.object(route, "read_route_rows",
                               return_value=wrong_immediate_predecessor), \
                mock.patch.object(route, "wait_rows") as wait:
            with self.assertRaises(route.QualificationError):
                route.wait_for_selector_input_target(
                    object(), log, object(), object(), 10,
                    route.time.monotonic() + 5, 1)
        wait.assert_not_called()

    def test_paused_selector_input_steps_neutral_then_exact_event_and_release_ack(self):
        log = Path("private-route-log")
        rows = [{"sequence": sequence, "sampled_mask": 0}
                for sequence in range(1, 11)]
        trace = []

        class Keys:
            def set_mask(self, mask):
                trace.append(("key-mask", mask))

        class Collector:
            def expect_mask(self, mask):
                trace.append(("expected-mask", mask))

        class Smoke:
            class SmokeBlocked(RuntimeError):
                stage = "input"

        def read_rows(_smoke, _log, _reader):
            return list(rows)

        def step(_smoke, _keys, _collector, _log, _process, mask,
                 _deadline, _reader):
            trace.append(("FRAMEADVANCE", mask))
            rows.append({"sequence": rows[-1]["sequence"] + 1,
                         "sampled_mask": mask})
            return list(rows)

        evidence = []
        with mock.patch.object(route, "read_route_rows", side_effect=read_rows), \
             mock.patch.object(route, "frame_step_mask_for_one_guest_frame",
                               side_effect=step):
            result = route.frame_step_selector_mask_at_target(
                Smoke, Keys(), Collector(), log, object(), 15, 1,
                route.time.monotonic() + 5, evidence, "credit", 0, 17)

        self.assertEqual([(item["sequence"], item["sampled_mask"])
                          for item in result[-6:]], [
                              (11, 0), (12, 0), (13, 0), (14, 0), (15, 1), (16, 0)])
        self.assertEqual(evidence, [{
            "phase": "credit", "mask": 1, "frames": 1,
            "guest_frame_start": 15, "guest_frame_end": 15,
        }])
        self.assertEqual(trace[-3:], [
            ("expected-mask", 0), ("key-mask", 0), ("FRAMEADVANCE", 0)])
        self.assertEqual(sum(event[0] == "FRAMEADVANCE" for event in trace), 6)

    def test_paused_selector_input_refuses_late_or_wrong_preceding_row(self):
        log = Path("private-route-log")
        rows = [{"sequence": sequence, "sampled_mask": 0}
                for sequence in range(1, 16)]
        evidence = []
        with mock.patch.object(route, "read_route_rows", return_value=rows), \
             mock.patch.object(route, "frame_step_mask_for_one_guest_frame") as step:
            with self.assertRaises(route.QualificationError) as raised:
                route.frame_step_selector_mask_at_target(
                    object(), object(), object(), log, object(), 15, 1,
                    route.time.monotonic() + 5, evidence, "credit", 0, 17)
        self.assertEqual(raised.exception.reason,
                         "task01-selector-input-target-missed")
        step.assert_not_called()
        self.assertEqual(evidence, [])

    def test_paused_selector_release_is_sampled_at_its_own_exact_target(self):
        log = Path("private-route-log")
        rows = [{"sequence": sequence, "sampled_mask": 0}
                for sequence in range(1, 16)]
        rows[-1] = {"sequence": 15, "sampled_mask": 1}
        trace = []

        class Keys:
            def set_mask(self, mask):
                trace.append(("key-mask", mask))

        class Collector:
            def expect_mask(self, mask):
                trace.append(("expected-mask", mask))

        class Smoke:
            class SmokeBlocked(RuntimeError):
                stage = "input"

        def step(_smoke, _keys, _collector, _log, _process, mask,
                 _deadline, _reader):
            trace.append(("FRAMEADVANCE", len(rows) + 1, mask))
            rows.append({"sequence": len(rows) + 1,
                         "sampled_mask": mask})
            return list(rows)

        evidence = []
        with mock.patch.object(route, "read_route_rows",
                               side_effect=lambda *_args: list(rows)), \
             mock.patch.object(route, "frame_step_mask_for_one_guest_frame",
                               side_effect=step):
            result = route.frame_step_selector_mask_at_target(
                Smoke, Keys(), Collector(), log, object(), 17, 0,
                route.time.monotonic() + 5, evidence, "credit-release", 0, 19)

        self.assertEqual(result[-2:], [
            {"sequence": 16, "sampled_mask": 0},
            {"sequence": 17, "sampled_mask": 0},
        ])
        self.assertEqual(evidence, [{
            "phase": "credit-release", "mask": 0, "frames": 1,
            "guest_frame_start": 17, "guest_frame_end": 17,
        }])
        self.assertEqual(trace[-4:], [
            ("FRAMEADVANCE", 16, 0), ("FRAMEADVANCE", 17, 0),
            ("expected-mask", 0), ("key-mask", 0),
        ])

    def test_selector_input_pause_lead_frame_steps_to_exact_task01_row(self):
        log = Path("private-route-log")
        rows = [{"sequence": sequence, "sampled_mask": 0}
                for sequence in range(1, 6)]
        trace = []

        class Keys:
            def set_mask(self, mask):
                trace.append(("key-mask", mask))

        class Collector:
            def expect_mask(self, mask):
                trace.append(("expected-mask", mask))

        class Process:
            _glueyneo_stdin_commands = True

        class Smoke:
            class SmokeBlocked(RuntimeError):
                stage = "input"

            @staticmethod
            def send_frontend_stdin_command(_process, command):
                trace.append(("command", command))
                return {"command": command,
                        "bytes_written": len((command + "\n").encode("ascii"))}

        def read_rows(_smoke, _log, _reader):
            return list(rows)

        def wait_to_target(_smoke, _log, _process, _collector, target,
                           _deadline, _reader):
            while len(rows) < target:
                rows.append({"sequence": len(rows) + 1, "sampled_mask": 0})
            trace.append(("wait", target))
            return list(rows)

        def pause_ack(_smoke, _collector, _log, _process, _deadline,
                      initial_video, initial_rows, _reader):
            rows.append({"sequence": len(rows) + 1, "sampled_mask": 0})
            rows.append({"sequence": len(rows) + 1, "sampled_mask": 0})
            trace.append(("pause-stable", initial_rows))
            return initial_video + 1, list(rows)

        def step(_smoke, _keys, _collector, _log, _process, mask,
                 _deadline, _reader):
            trace.append(("FRAMEADVANCE", len(rows) + 1, mask))
            rows.append({"sequence": len(rows) + 1, "sampled_mask": mask})
            return list(rows)

        evidence = []
        with mock.patch.object(route, "read_route_rows", side_effect=read_rows), \
             mock.patch.object(route, "wait_rows", side_effect=wait_to_target), \
             mock.patch.object(route, "latest_successful_video_sequence",
                               return_value=80), \
             mock.patch.object(route, "wait_for_route_capture_pause",
                               side_effect=pause_ack), \
             mock.patch.object(route, "frame_step_mask_for_one_guest_frame",
                               side_effect=step):
            observed, pause = route.pause_then_frame_step_selector_mask_at_target(
                Smoke, Keys(), Collector(), log, Process(), 30, 1,
                route.time.monotonic() + 5, evidence, "credit", 0, 32)

        self.assertEqual(observed[-3:], [
            {"sequence": 29, "sampled_mask": 0},
            {"sequence": 30, "sampled_mask": 1},
            {"sequence": 31, "sampled_mask": 0},
        ])
        self.assertEqual(evidence[-1]["guest_frame_start"], 30)
        self.assertEqual(pause["pause_confirmed_guest_frame_sequence"], 22)
        self.assertLess(trace.index(("command", "PAUSE_TOGGLE")),
                        next(index for index, item in enumerate(trace)
                             if item[0] == "FRAMEADVANCE"))

    def test_audio_tutorial_gap_uses_bounded_pause_lead_and_exact_event_rows(self):
        p1_start = 100
        p1_release = p1_start + 2
        due = route.how_to_play_confirm_due_frame(p1_start)
        release_due = due + 1
        log = Path("private-route-log")
        rows = [{"sequence": sequence,
                 "sampled_mask": (route.SELECTOR_MASKS[2]
                                  if sequence == p1_start else 0)}
                for sequence in range(1, p1_release + 1)]
        trace = []

        class Keys:
            def set_mask(self, mask):
                trace.append(("key-mask", mask))

        class Collector:
            def expect_mask(self, mask):
                trace.append(("expected-mask", mask))

        class Process:
            _glueyneo_stdin_commands = True

        class Smoke:
            class SmokeBlocked(RuntimeError):
                stage = "input"

            @staticmethod
            def send_frontend_stdin_command(_process, command):
                trace.append(("command", command))
                return {"command": command,
                        "bytes_written": len((command + "\n").encode("ascii"))}

        def read_rows(_smoke, _log, _reader):
            return list(rows)

        def wait_to_target(_smoke, _log, _process, _collector, target,
                           _deadline, _reader):
            self.assertEqual(target, due -
                             route.MAX_ROUTE_CAPTURE_PAUSE_TRANSITION_ROWS - 1)
            while len(rows) < target:
                rows.append({"sequence": len(rows) + 1, "sampled_mask": 0})
            trace.append(("normal-neutral-through", target))
            return list(rows)

        def pause_ack(_smoke, _collector, _log, _process, _deadline,
                      initial_video, initial_rows, _reader):
            self.assertEqual(initial_rows, due -
                             route.MAX_ROUTE_CAPTURE_PAUSE_TRANSITION_ROWS - 1)
            # Two guest rows complete while PAUSE_TOGGLE settles.
            for _ in range(2):
                rows.append({"sequence": len(rows) + 1, "sampled_mask": 0})
            trace.append(("pause-stable", rows[-1]["sequence"]))
            return initial_video + 1, list(rows)

        def frame_step(_smoke, _keys, _collector, _log, _process, mask,
                       _deadline, _reader):
            sequence = len(rows) + 1
            trace.append(("FRAMEADVANCE", sequence, mask))
            rows.append({"sequence": sequence, "sampled_mask": mask})
            return list(rows)

        evidence = []
        with mock.patch.object(route, "read_route_rows", side_effect=read_rows), \
             mock.patch.object(route, "wait_rows", side_effect=wait_to_target), \
             mock.patch.object(route, "latest_successful_video_sequence",
                               return_value=80), \
             mock.patch.object(route, "wait_for_route_capture_pause",
                               side_effect=pause_ack), \
             mock.patch.object(route, "frame_step_mask_for_one_guest_frame",
                               side_effect=frame_step):
            pressed, pause = route.pause_then_frame_step_selector_mask_at_target(
                Smoke, Keys(), Collector(), log, Process(), due,
                route.SELECTOR_MASKS[4], route.time.monotonic() + 5,
                evidence, route.SELECTOR_PHASES[4], 0, release_due)
            released, release_pause = route.pause_then_frame_step_selector_mask_at_target(
                Smoke, Keys(), Collector(), log, Process(), release_due,
                route.SELECTOR_MASKS[5], route.time.monotonic() + 5,
                evidence, route.SELECTOR_PHASES[5], route.SELECTOR_MASKS[4], None,
                already_paused=True)

        self.assertEqual(pressed[due - 1], {
            "sequence": due, "sampled_mask": route.SELECTOR_MASKS[4]})
        self.assertEqual(released[release_due - 1], {
            "sequence": release_due, "sampled_mask": 0})
        self.assertEqual([item["guest_frame_start"] for item in evidence],
                         [p1_start + 254, p1_start + 255])
        self.assertEqual(pause["pause_confirmed_guest_frame_sequence"],
                         due - route.MAX_ROUTE_CAPTURE_PAUSE_TRANSITION_ROWS + 1)
        self.assertTrue(release_pause["already_paused"])
        stepped = [item for item in trace if item[0] == "FRAMEADVANCE"]
        neutral_steps = [item for item in stepped if item[2] == 0]
        self.assertLessEqual(len(neutral_steps),
                             route.MAX_ROUTE_CAPTURE_PAUSE_TRANSITION_ROWS)
        self.assertLessEqual(len(stepped),
                             route.MAX_ROUTE_CAPTURE_PAUSE_TRANSITION_ROWS + 2)
        self.assertEqual([item for item in stepped if item[2] != 0], [
            ("FRAMEADVANCE", due, route.SELECTOR_MASKS[4])])
        self.assertEqual(route.MAX_GUEST_FRAMES, 3600)
        self.assertEqual(route.MAX_FRONTEND_FRAMES, 3660)
        self.assertEqual(route.MAX_ROUTE_SECONDS, 180.0)

    def test_audio_selector_release_pause_policy_keeps_only_short_event_gaps(self):
        keeps_pause = route.selector_release_keeps_pause
        self.assertTrue(keeps_pause(200, 202))
        self.assertTrue(keeps_pause(300, 300 +
                                    route.MAX_ROUTE_CAPTURE_PAUSE_TRANSITION_ROWS + 1))
        self.assertFalse(keeps_pause(400, 401 +
                                     route.MAX_ROUTE_CAPTURE_PAUSE_TRANSITION_ROWS + 1))
        self.assertFalse(keeps_pause(500, 500 + 254))
        self.assertFalse(keeps_pause(600, None))
        self.assertFalse(keeps_pause(True, 601))

    def test_audio_coin2_release_to_p2_start_steps_the_exact_two_row_gap_paused(self):
        log = Path("private-route-log")
        release_target = 202
        p2_start_target = release_target + 2
        rows = [{"sequence": sequence,
                 "sampled_mask": (route.SELECTOR_MASKS[6]
                                  if sequence == release_target - 2 else 0)}
                for sequence in range(1, release_target)]
        trace = []

        class Keys:
            def set_mask(self, mask):
                trace.append(("key-mask", mask))

        class Collector:
            def expect_mask(self, mask):
                trace.append(("expected-mask", mask))

        class Process:
            pass

        class Smoke:
            class SmokeBlocked(RuntimeError):
                stage = "input"

        def read_rows(_smoke, _log, _reader):
            return list(rows)

        def step(_smoke, _keys, _collector, _log, _process, mask,
                 _deadline, _reader):
            sequence = len(rows) + 1
            trace.append(("FRAMEADVANCE", sequence, mask))
            rows.append({"sequence": sequence, "sampled_mask": mask})
            return list(rows)

        evidence = []
        with mock.patch.object(route, "read_route_rows", side_effect=read_rows), \
             mock.patch.object(route, "latest_successful_video_sequence",
                               return_value=80), \
             mock.patch.object(route, "frame_step_mask_for_one_guest_frame",
                               side_effect=step):
            released, _release_pause = route.pause_then_frame_step_selector_mask_at_target(
                Smoke, Keys(), Collector(), log, Process(), release_target,
                route.SELECTOR_MASKS[7], route.time.monotonic() + 5,
                evidence, route.SELECTOR_PHASES[7], 0, p2_start_target,
                already_paused=True)
            keep_paused = route.selector_release_keeps_pause(
                release_target, p2_start_target)
            started, start_pause = route.pause_then_frame_step_selector_mask_at_target(
                Smoke, Keys(), Collector(), log, Process(), p2_start_target,
                route.SELECTOR_MASKS[8], route.time.monotonic() + 5,
                evidence, route.SELECTOR_PHASES[8], 0, p2_start_target + 2,
                already_paused=keep_paused)

        self.assertTrue(keep_paused)
        self.assertEqual(released[release_target - 1], {
            "sequence": release_target, "sampled_mask": 0})
        self.assertEqual(started[p2_start_target - 1], {
            "sequence": p2_start_target,
            "sampled_mask": route.SELECTOR_MASKS[8]})
        self.assertEqual(started[p2_start_target], {
            "sequence": p2_start_target + 1, "sampled_mask": 0})
        self.assertTrue(start_pause["already_paused"])
        self.assertEqual([event["guest_frame_start"] for event in evidence],
                         [release_target, p2_start_target])
        self.assertEqual([item for item in trace if item[0] == "FRAMEADVANCE"], [
            ("FRAMEADVANCE", release_target, 0),
            ("FRAMEADVANCE", release_target + 1, 0),
            ("FRAMEADVANCE", p2_start_target, route.SELECTOR_MASKS[8]),
            ("FRAMEADVANCE", p2_start_target + 1, 0),
        ])

    def test_selector_parent_and_audio_replay_align_to_reused_p2_image_row(self):
        self.assertTrue(route.reused_p2_confirmation_requires_alignment(None, True))
        self.assertTrue(route.reused_p2_confirmation_requires_alignment("action", False))
        self.assertFalse(route.reused_p2_confirmation_requires_alignment(None, False))

    def test_selector_parent_replay_requires_fresh_active_hud_observer(self):
        self.assertTrue(route.current_active_hud_observer_required(None, True))
        self.assertTrue(route.current_active_hud_observer_required("action", False))
        self.assertFalse(route.current_active_hud_observer_required(None, False))

    def test_reused_p2_capture_alignment_steps_exact_neutral_gap_and_refuses_late(self):
        log = Path("private-route-log")
        target = 52
        rows = [{"sequence": sequence, "sampled_mask": 0}
                for sequence in range(1, target - 1)]
        trace = []

        class Keys:
            def set_mask(self, mask):
                trace.append(("key-mask", mask))

        class Collector:
            def expect_mask(self, mask):
                trace.append(("expected-mask", mask))

        class Process:
            pass

        class Smoke:
            class SmokeBlocked(RuntimeError):
                stage = "input"

        def read_rows(_smoke, _log, _reader):
            return list(rows)

        def step(_smoke, _keys, _collector, _log, _process, mask,
                 _deadline, _reader):
            sequence = len(rows) + 1
            trace.append(("FRAMEADVANCE", sequence, mask))
            rows.append({"sequence": sequence, "sampled_mask": mask})
            return list(rows)

        with mock.patch.object(route, "read_route_rows", side_effect=read_rows), \
             mock.patch.object(route, "frame_step_mask_for_one_guest_frame",
                               side_effect=step):
            aligned = route.align_reused_p2_confirmation_row(
                Smoke, Keys(), Collector(), log, Process(), target, True,
                route.time.monotonic() + 5)
        self.assertEqual(len(aligned), target)
        self.assertEqual(aligned[-1], {"sequence": target, "sampled_mask": 0})
        self.assertEqual(trace, [
            ("FRAMEADVANCE", target - 1, 0),
            ("FRAMEADVANCE", target, 0),
        ])

        late_rows = rows + [{"sequence": target + 1, "sampled_mask": 0}]
        with mock.patch.object(route, "read_route_rows", return_value=late_rows), \
             mock.patch.object(route, "frame_step_mask_for_one_guest_frame") as step:
            with self.assertRaises(route.QualificationError) as raised:
                route.align_reused_p2_confirmation_row(
                    Smoke, Keys(), Collector(), log, Process(), target, True,
                    route.time.monotonic() + 5)
        self.assertEqual(raised.exception.reason,
                         "task01-p2-confirmation-row-missed")
        step.assert_not_called()

    def test_initial_route_pause_uses_current_neutral_row_as_event_origin(self):
        log = Path("private-route-log")
        rows = [{"sequence": sequence, "sampled_mask": 0}
                for sequence in range(1, 6)]
        trace = []

        class Process:
            _glueyneo_stdin_commands = True

        class Smoke:
            class SmokeBlocked(RuntimeError):
                stage = "input"

            @staticmethod
            def send_frontend_stdin_command(_process, command):
                trace.append(("command", command))
                return {"command": command,
                        "bytes_written": len((command + "\n").encode("ascii"))}

        class Collector:
            pass

        def pause_ack(_smoke, _collector, _log, _process, _deadline,
                      initial_video, initial_rows, _reader):
            trace.append(("pause-ack", initial_rows))
            rows.append({"sequence": 6, "sampled_mask": 0})
            return initial_video + 1, list(rows)

        with mock.patch.object(route, "read_route_rows",
                               side_effect=lambda *_args: list(rows)), \
             mock.patch.object(route, "latest_successful_video_sequence",
                               return_value=40), \
             mock.patch.object(route, "wait_for_route_capture_pause",
                               side_effect=pause_ack):
            paused = route.pause_route_at_neutral_boundary(
                Smoke, Collector(), log, Process(), route.time.monotonic() + 5)

        self.assertEqual(paused[-1], {"sequence": 6, "sampled_mask": 0})
        self.assertEqual(trace, [("command", "PAUSE_TOGGLE"), ("pause-ack", 5)])

    def test_initial_route_pause_refuses_non_neutral_origin(self):
        rows = [{"sequence": 1, "sampled_mask": 1}]
        with mock.patch.object(route, "read_route_rows", return_value=rows), \
             mock.patch.object(route, "send_frame_control_command") as send:
            with self.assertRaises(route.QualificationError) as raised:
                route.pause_route_at_neutral_boundary(
                    object(), object(), Path("private-route-log"), object(),
                    route.time.monotonic() + 5)
        self.assertEqual(raised.exception.reason,
                         "selector-pause-requires-neutral-boundary")
        send.assert_not_called()

    def test_bsv_startup_pauses_with_headroom_and_steps_to_first_input(self):
        first_target = route.ROUTE_STARTUP_PAUSE_LEAD_ROWS + 20
        safe_target = first_target - route.ROUTE_STARTUP_PAUSE_LEAD_ROWS
        rows = []
        trace = []

        class Collector:
            invocation_id = "startup-bsv-test"
            records = []

        collector = Collector()

        class Smoke:
            class SmokeBlocked(RuntimeError):
                stage = "input"

        def wait_before_pause(_smoke, _log, _process, _collector, target,
                              _deadline, _reader):
            self.assertEqual(target, safe_target)
            rows.extend({"sequence": sequence, "sampled_mask": 0}
                        for sequence in range(1, target + 1))
            trace.append(("wait", len(rows)))
            return list(rows)

        def pause_ack(_smoke, _collector, _log, _process, _deadline,
                      initial_video, initial_rows, _reader):
            self.assertEqual(initial_rows, safe_target)
            trace.append(("pause", initial_rows))
            rows.extend(({"sequence": len(rows) + 1, "sampled_mask": 0},
                         {"sequence": len(rows) + 2, "sampled_mask": 0}))
            return initial_video + 1, list(rows)

        def step(_smoke, _keys, _collector, _log, _process, mask,
                 _deadline, _reader):
            self.assertEqual(mask, 0)
            rows.append({"sequence": len(rows) + 1, "sampled_mask": 0})
            trace.append(("step", len(rows)))
            if len(rows) == first_target - 3:
                collector.records.append({
                    "event_kind": "R", "sample_sequence": len(rows),
                    "sampled_mask": 0,
                    "successful_video_sequence": len(rows),
                    "executed_cycles": len(rows) * 100,
                    "invocation_id": collector.invocation_id,
                })
            return list(rows)

        with mock.patch.object(route, "wait_rows", side_effect=wait_before_pause), \
             mock.patch.object(route, "latest_successful_video_sequence",
                               return_value=100), \
             mock.patch.object(route, "send_frame_control_command",
                               side_effect=lambda *_args: trace.append(("pause-command",))), \
             mock.patch.object(route, "wait_for_route_capture_pause",
                               side_effect=pause_ack), \
             mock.patch.object(route, "frame_step_mask_for_one_guest_frame",
                               side_effect=step):
            ready, paused_rows = route.pause_bsv_selector_replay_before_startup_input(
                Smoke, object(), collector, Path("private-route-log"), object(),
                first_target, route.time.monotonic() + 30)

        self.assertEqual(ready["sample_sequence"], first_target - 3)
        self.assertEqual(paused_rows[-1], {
            "sequence": first_target - 1, "sampled_mask": 0})
        self.assertEqual(trace[:3], [("wait", safe_target),
                                     ("pause-command",),
                                     ("pause", safe_target)])
        self.assertTrue(all(row["sampled_mask"] == 0 for row in paused_rows))

    def test_bsv_startup_pause_refuses_insufficient_first_input_headroom(self):
        with mock.patch.object(route, "wait_rows") as wait:
            with self.assertRaises(route.QualificationError) as raised:
                route.pause_bsv_selector_replay_before_startup_input(
                    object(), object(), object(), Path("private-route-log"), object(),
                    route.ROUTE_STARTUP_PAUSE_LEAD_ROWS + 1,
                    route.time.monotonic() + 5)
        self.assertEqual(raised.exception.reason,
                         "startup-selector-pause-headroom-unavailable")
        wait.assert_not_called()

    def test_bsv_startup_pause_refuses_non_neutral_prefix_before_command(self):
        first_target = route.ROUTE_STARTUP_PAUSE_LEAD_ROWS + 20
        safe_target = first_target - route.ROUTE_STARTUP_PAUSE_LEAD_ROWS
        rows = []

        class Smoke:
            class SmokeBlocked(RuntimeError):
                stage = "input"

        def non_neutral_prefix(_smoke, _log, _process, _collector, target,
                               _deadline, _reader):
            rows.extend({"sequence": sequence, "sampled_mask": 0}
                        for sequence in range(1, target + 1))
            rows[-1]["sampled_mask"] = route.SELECTOR_MASKS[0]
            return list(rows)

        with mock.patch.object(route, "wait_rows",
                               side_effect=non_neutral_prefix), \
             mock.patch.object(route, "send_frame_control_command") as command:
            with self.assertRaises(route.QualificationError) as raised:
                route.pause_bsv_selector_replay_before_startup_input(
                    Smoke, object(), object(), Path("private-route-log"), object(),
                    first_target, route.time.monotonic() + 5)

        self.assertEqual(raised.exception.reason,
                         "startup-selector-neutral-prefix-invalid")
        command.assert_not_called()

    def test_audio_selector_replay_pauses_immediately_at_startup_ready(self):
        log = Path("private-route-log")
        rows = [{"sequence": sequence, "sampled_mask": 0}
                for sequence in range(1, 4)]
        trace = []

        class Process:
            _glueyneo_stdin_commands = True

        class Smoke:
            class SmokeBlocked(RuntimeError):
                stage = "input"

            @staticmethod
            def send_frontend_stdin_command(_process, command):
                trace.append(("command", command))
                return {"command": command,
                        "bytes_written": len((command + "\n").encode("ascii"))}

        class Collector:
            pass

        def pause_ack(_smoke, _collector, _log, _process, _deadline,
                      initial_video, initial_rows, _reader):
            trace.append(("pause-ack", initial_rows))
            rows.append({"sequence": 4, "sampled_mask": 0})
            return initial_video + 1, list(rows)

        with mock.patch.object(route, "latest_successful_video_sequence",
                               return_value=40), \
             mock.patch.object(route, "wait_for_route_capture_pause",
                               side_effect=pause_ack):
            paused = route.pause_audio_selector_replay_at_startup_ready(
                Smoke, Collector(), log, Process(), rows, 5,
                route.time.monotonic() + 5)

        self.assertEqual(paused[-1], {"sequence": 4, "sampled_mask": 0})
        self.assertEqual(trace, [("command", "PAUSE_TOGGLE"), ("pause-ack", 3)])

    def test_audio_selector_startup_pause_fails_closed_after_first_target(self):
        rows = [{"sequence": sequence, "sampled_mask": 0}
                for sequence in range(1, 4)]

        class Process:
            _glueyneo_stdin_commands = True

        class Smoke:
            class SmokeBlocked(RuntimeError):
                stage = "input"

            @staticmethod
            def send_frontend_stdin_command(_process, command):
                return {"command": command,
                        "bytes_written": len((command + "\n").encode("ascii"))}

        def pause_ack(_smoke, _collector, _log, _process, _deadline,
                      initial_video, initial_rows, _reader):
            rows.extend(({"sequence": 4, "sampled_mask": 0},
                         {"sequence": 5, "sampled_mask": 0}))
            return initial_video + 2, list(rows)

        with mock.patch.object(route, "latest_successful_video_sequence",
                               return_value=40), \
             mock.patch.object(route, "wait_for_route_capture_pause",
                               side_effect=pause_ack):
            with self.assertRaises(route.QualificationError) as raised:
                route.pause_audio_selector_replay_at_startup_ready(
                    Smoke, object(), Path("private-route-log"), Process(),
                    rows[:3], 5, route.time.monotonic() + 5)
        self.assertEqual(raised.exception.reason,
                         "task01-selector-pause-target-missed")

    def test_selector_input_pause_that_settles_past_target_refuses_event(self):
        log = Path("private-route-log")
        rows = [{"sequence": sequence, "sampled_mask": 0}
                for sequence in range(1, 6)]
        trace = []

        class Keys:
            def set_mask(self, mask):
                trace.append(("key-mask", mask))

        class Collector:
            def expect_mask(self, _mask):
                pass

        class Process:
            _glueyneo_stdin_commands = True

        class Smoke:
            class SmokeBlocked(RuntimeError):
                stage = "input"

            @staticmethod
            def send_frontend_stdin_command(_process, command):
                trace.append(("command", command))
                return {"command": command,
                        "bytes_written": len((command + "\n").encode("ascii"))}

        def read_rows(_smoke, _log, _reader):
            return list(rows)

        def wait_to_target(_smoke, _log, _process, _collector, target,
                           _deadline, _reader):
            while len(rows) < target:
                rows.append({"sequence": len(rows) + 1, "sampled_mask": 0})
            return list(rows)

        def pause_ack(_smoke, _collector, _log, _process, _deadline,
                      initial_video, _initial_rows, _reader):
            while len(rows) < 30:
                rows.append({"sequence": len(rows) + 1, "sampled_mask": 0})
            return initial_video, list(rows)

        evidence = []
        with mock.patch.object(route, "read_route_rows", side_effect=read_rows), \
             mock.patch.object(route, "wait_rows", side_effect=wait_to_target), \
             mock.patch.object(route, "latest_successful_video_sequence",
                               return_value=80), \
             mock.patch.object(route, "wait_for_route_capture_pause",
                               side_effect=pause_ack), \
             mock.patch.object(route, "frame_step_mask_for_one_guest_frame") as step:
            with self.assertRaises(route.QualificationError) as raised:
                route.pause_then_frame_step_selector_mask_at_target(
                    Smoke, Keys(), Collector(), log, Process(), 30, 1,
                    route.time.monotonic() + 5, evidence, "credit", 0, 32)
        self.assertEqual(raised.exception.reason,
                         "task01-selector-pause-target-missed")
        self.assertNotIn(("key-mask", 1), trace)
        step.assert_not_called()
        self.assertEqual(evidence, [])

    def test_paused_selector_replay_samples_every_task01_event_on_its_exact_row(self):
        log = Path("private-route-log")
        targets = [20, 22, 40, 42, 70, 71, 90, 92, 94, 96, 100, 102, 104, 105]
        rows = [{"sequence": sequence, "sampled_mask": 0}
                for sequence in range(1, 16)]
        trace = []

        class Keys:
            def set_mask(self, mask):
                trace.append(("key-mask", mask))

        class Collector:
            def expect_mask(self, mask):
                trace.append(("expected-mask", mask))

        class Process:
            _glueyneo_stdin_commands = True

        class Smoke:
            class SmokeBlocked(RuntimeError):
                stage = "input"

            @staticmethod
            def send_frontend_stdin_command(_process, command):
                trace.append(("command", command))
                return {"command": command,
                        "bytes_written": len((command + "\n").encode("ascii"))}

        def read_rows(_smoke, _log, _reader):
            return list(rows)

        def wait_to_target(_smoke, _log, _process, _collector, target,
                           _deadline, _reader):
            while len(rows) < target:
                rows.append({"sequence": len(rows) + 1, "sampled_mask": 0})
            return list(rows)

        def pause_ack(_smoke, _collector, _log, _process, _deadline,
                      initial_video, _initial_rows, _reader):
            rows.append({"sequence": len(rows) + 1, "sampled_mask": 0})
            return initial_video + 1, list(rows)

        def step(_smoke, _keys, _collector, _log, _process, mask,
                 _deadline, _reader):
            trace.append(("FRAMEADVANCE", len(rows) + 1, mask))
            rows.append({"sequence": len(rows) + 1,
                         "sampled_mask": mask})
            return list(rows)

        phase_rows = []
        evidence = []
        paused = False
        video = 50
        with mock.patch.object(route, "read_route_rows", side_effect=read_rows), \
             mock.patch.object(route, "wait_rows", side_effect=wait_to_target), \
             mock.patch.object(route, "latest_successful_video_sequence",
                               side_effect=lambda *_args: video), \
             mock.patch.object(route, "wait_for_route_capture_pause",
                               side_effect=pause_ack), \
             mock.patch.object(route, "frame_step_mask_for_one_guest_frame",
                               side_effect=step):
            for index, (phase, mask, target) in enumerate(zip(
                    route.SELECTOR_PHASES, route.SELECTOR_MASKS, targets)):
                previous_mask = (route.SELECTOR_MASKS[index - 1]
                                 if index > 0 and target == targets[index - 1] + 1
                                 else 0)
                next_target = targets[index + 1] if index + 1 < len(targets) else None
                observed, _pause = route.pause_then_frame_step_selector_mask_at_target(
                    Smoke, Keys(), Collector(), log, Process(), target, mask,
                    route.time.monotonic() + 30, evidence, phase, previous_mask,
                    next_target, already_paused=paused)
                self.assertEqual(observed[target - 1]["sequence"], target)
                self.assertEqual(observed[target - 1]["sampled_mask"], mask)
                phase_rows.append((phase, observed[target - 1]["sequence"],
                                   observed[target - 1]["sampled_mask"]))
                paused = True
                if mask == 0:
                    trace.append(("command", "PAUSE_TOGGLE"))
                    paused = False

        self.assertEqual(phase_rows, list(zip(route.SELECTOR_PHASES, targets,
                                             route.SELECTOR_MASKS)))
        self.assertEqual([(event["phase"], event["guest_frame_start"])
                          for event in evidence], list(zip(route.SELECTOR_PHASES, targets)))
        stepped_event_rows = [item for item in trace
                              if item[0] == "FRAMEADVANCE" and
                              len(item) == 3]
        for target, mask in zip(targets, route.SELECTOR_MASKS):
            self.assertIn(("FRAMEADVANCE", target, mask), stepped_event_rows)
        self.assertGreaterEqual(len(stepped_event_rows), len(targets))

        rows = [{"sequence": sequence, "sampled_mask": 0}
                for sequence in range(1, 17)]
        rows[-1] = {"sequence": 16, "sampled_mask": 1}
        rejected_evidence = []
        with mock.patch.object(route, "read_route_rows", return_value=rows), \
             mock.patch.object(route, "frame_step_mask_for_one_guest_frame") as step:
            with self.assertRaises(route.QualificationError) as raised:
                route.frame_step_selector_mask_at_target(
                    object(), object(), object(), log, object(), 17, 0,
                    route.time.monotonic() + 5, rejected_evidence,
                    "credit-release", 0, 20)
        self.assertEqual(raised.exception.reason,
                         "task01-selector-input-preceding-row-mismatch")
        step.assert_not_called()
        self.assertEqual(rejected_evidence, [])

    def test_selector_input_evidence_rejects_a_press_held_for_two_guest_frames(self):
        before = [{"sequence": 120, "sampled_mask": 0}]
        after = before + [{"sequence": 121, "sampled_mask": 1},
                          {"sequence": 122, "sampled_mask": 1}]
        with self.assertRaises(route.QualificationError):
            route.selector_input_evidence("credit", 1, before, after)

    def test_selector_input_evidence_bounds_neutral_sampling_lag(self):
        before = [{"sequence": 120, "sampled_mask": 0}]
        at_limit = before + [
            {"sequence": 121 + index, "sampled_mask": 0} for index in range(8)
        ] + [{"sequence": 129, "sampled_mask": 1}]
        self.assertEqual(route.selector_input_evidence("credit", 1, before, at_limit), {
            "phase": "credit", "mask": 1, "frames": 1,
            "guest_frame_start": 129, "guest_frame_end": 129,
        })
        over_limit = before + [
            {"sequence": 121 + index, "sampled_mask": 0} for index in range(9)
        ] + [{"sequence": 130, "sampled_mask": 1}]
        with self.assertRaises(route.QualificationError):
            route.selector_input_evidence("credit", 1, before, over_limit)

    def test_selector_input_waits_for_the_sampled_frame_after_neutral_lag(self):
        class Collector:
            def drain(self):
                return []

            def expect_mask(self, _mask):
                return None

        class Keys:
            def set_mask(self, _mask):
                return None

        class Smoke:
            class SmokeBlocked(RuntimeError):
                stage = "input"

        before = [{"sequence": 120, "sampled_mask": 0}]
        neutral = before + [{"sequence": 121 + index, "sampled_mask": 0}
                            for index in range(4)]
        sampled = neutral + [{"sequence": 125, "sampled_mask": 1}]
        evidence = []
        with mock.patch.object(route, "read_route_rows", return_value=before), \
             mock.patch.object(route, "wait_rows", side_effect=[
                 before + neutral[1:2], neutral, sampled]):
            rows = route.set_mask_for_frames(
                Smoke, Keys(), Collector(), Path("unused"), object(), 1, 1, 10.0,
                evidence=evidence, phase="credit")
        self.assertEqual([row["sequence"] for row in rows], [120, 121, 122, 123, 124, 125])
        self.assertEqual(evidence, [{
            "phase": "credit", "mask": 1, "frames": 1,
            "guest_frame_start": 125, "guest_frame_end": 125,
        }])

    def test_initial_credit_pair_targets_follow_confirmed_neutral_pause_row(self):
        target = route.paused_selector_pair_event_targets(100)
        self.assertEqual(target, (101, 102))
        self.assertEqual(target[1], target[0] + 1)
        self.assertIsNone(route.paused_selector_pair_event_targets(
            route.MAX_GUEST_FRAMES - 1))
        self.assertIsNone(route.paused_selector_pair_event_targets(
            route.MAX_GUEST_FRAMES))
        self.assertIsNone(route.paused_selector_pair_event_targets(True))

    def test_fixed_target_and_masks_are_immutable_plan_values(self):
        self.assertEqual(route.MAX_GUEST_FRAMES, 3600)
        self.assertEqual(route.MAX_FRONTEND_FRAMES, 3660)
        self.assertEqual(route.FRONTEND_FRAME_ALLOWANCE, 60)
        self.assertEqual(route.frontend_max_frames_argument(), "--max-frames=3660")
        self.assertEqual(route.ROUTE_MASKS, tuple([0x20] * 8 + [0, 0x40] + [0] * 30))
        self.assertEqual(route.SELECTOR_MASKS,
                         (1, 0, 2, 0, 0x40, 0, 0x400, 0, 0x800, 0,
                          0x10000, 0, 0x40, 0))
        self.assertEqual(route.SELECTOR_PHASES,
                         ("credit", "credit-release", "p1-start", "p1-start-release",
                          "advance-how-to-play", "advance-how-to-play-release",
                          "coin2", "coin2-release", "p2-start", "p2-start-release",
                          "confirm-moriya", "confirm-moriya-release",
                          "confirm-kaede", "confirm-kaede-release"))
        self.assertEqual(route.ROUTE_ID,
                         "lb2-kaede-vs-moriya-right8-a1-neutral30-p2-join-round-ready-v12")
        self.assertEqual(route.CONFIGURATION_POLICY,
                         "lb2-system-first-stdin-frame-step-v2")

    def test_frontend_allowance_cannot_expand_guest_row_ceiling(self):
        with mock.patch.object(route, "MAX_FRONTEND_FRAMES", 3661):
            with self.assertRaises(route.QualificationError) as raised:
                route.frontend_max_frames_argument()
        self.assertEqual(raised.exception.reason,
                         "frontend-frame-allowance-contract-invalid")

        rows = [{"sequence": frame, "sampled_mask": 0}
                for frame in range(1, route.MAX_GUEST_FRAMES + 1)]

        class Collector:
            @staticmethod
            def drain():
                return []

        class Keys:
            def set_mask(self, _mask):
                raise AssertionError("guest-row watchdog must refuse before input posting")

        class Smoke:
            class SmokeBlocked(RuntimeError):
                stage = "input"

        with mock.patch.object(route, "read_route_rows", return_value=rows), \
             mock.patch.object(route, "send_frame_control_command") as command:
            with self.assertRaises(route.QualificationError) as raised:
                route.frame_step_mask_for_one_guest_frame(
                    Smoke, Keys(), Collector(), Path("unused"), object(), 0x20,
                    route.time.monotonic() + 5.0)
        self.assertEqual(raised.exception.stage, "frames")
        self.assertEqual(raised.exception.reason, "guest-frame-ceiling-exceeded")
        command.assert_not_called()

    def test_frontend_environment_uses_private_storage_and_no_inherited_credentials(self):
        work = self.output / "isolated-work"
        work.mkdir(mode=0o700)
        with mock.patch.dict(os.environ, {"AWS_SECRET_ACCESS_KEY": "synthetic-secret",
                                          "OPENAI_API_KEY": "synthetic-secret"}):
            environment = route.isolated_frontend_environment(work)
        self.assertEqual(environment["HOME"], str(work))
        self.assertEqual(environment["TMPDIR"], str(work))
        self.assertEqual(environment["XDG_CONFIG_HOME"], str(work))
        self.assertNotIn("AWS_SECRET_ACCESS_KEY", environment)
        self.assertNotIn("OPENAI_API_KEY", environment)

    def test_private_main_cpu_fault_record_is_one_shot_bounded_and_redacted(self):
        log = self.output / "synthetic-fault.log"
        prefix = "glueyneo: MVS private first fault: "
        fields = ("valid=1 component=1 stage=3 reason=1 site=3 cause=7 status=16 "
                  "pc_valid=1 pc=00000100 opcode_valid=1 opcode=21bc "
                  "bus_valid=0 bus_operation=0 bus_width=0 bus_address=00000000")
        later = ("valid=1 component=1 stage=3 reason=1 site=3 cause=7 status=14 "
                 "pc_valid=1 pc=00000200 opcode_valid=1 opcode=1234 "
                 "bus_valid=0 bus_operation=0 bus_width=0 bus_address=00000000")
        log.write_text(
            "private ROM bytes: 41424344; private path: /owner/private/game.zip\n" +
            "[ERROR] " + prefix + fields + "\n[ERROR] " + prefix + later +
            "\nscreenshot: /owner/private/capture.png\n", encoding="utf-8")
        log.chmod(0o600)

        receipt = {"status": "fail", "failure": {"stage": "guest"}}
        route.record_private_main_cpu_fault(receipt, log)
        diagnostic = receipt["private_fault_diagnostic"]
        self.assertEqual({
            "schema": "glueyneo.phase09.private-main-cpu-fault.v1",
            "status": "captured", "component": "main_cpu", "stage": 3,
            "fault_class": "unsupported_opcode", "pc_valid": True,
            "opcode_valid": True, "logical_pc": 0x100, "opcode": 0x21bc,
        }, diagnostic)
        encoded = json.dumps(diagnostic)
        self.assertLess(len(encoded), 256)
        for private_value in ("41424344", "/owner/private", "game.zip", "capture.png"):
            self.assertNotIn(private_value, encoded)

        production_log = self.output / "synthetic-production-fault.log"
        production_log.write_text(
            "[ERROR] glueyneo: MVS first fault: " + fields + "\n",
            encoding="utf-8")
        production = route.private_main_cpu_fault_diagnostic(production_log)
        self.assertEqual("captured", production["status"])
        self.assertEqual(0x100, production["logical_pc"])
        self.assertEqual(0x21bc, production["opcode"])

        log.write_text(prefix + fields + " path=/owner/private/game.zip\n",
                       encoding="utf-8")
        invalid = route.private_main_cpu_fault_diagnostic(log)
        self.assertEqual("invalid-record", invalid["status"])
        self.assertNotIn("path", json.dumps(invalid))

        log.write_bytes(b"x" * 33)
        with mock.patch.object(route, "MAX_LOG_BYTES", 32):
            oversized = route.private_main_cpu_fault_diagnostic(log)
        self.assertEqual("unavailable", oversized["status"])
        self.assertNotIn("logical_pc", oversized)
        self.assertNotIn("opcode", oversized)

    def test_manifest_accepts_only_private_local_inputs_and_fixed_route(self):
        manifest_path = self.write_manifest()
        manifest = route.load_manifest(manifest_path, self.output)
        self.assertEqual(manifest["resolved_output_dir"], self.output)
        value = self.make_manifest_value()
        value["route"]["active_inputs"] = [0x20] * 7 + [0] + [0x40] + [0] * 31
        with self.assertRaises(route.QualificationError):
            route.load_manifest(self.write_manifest(value), self.output)

    def test_manifest_accepts_cores_from_private_content_addressed_pin_store(self):
        pin_directory = (self.repo_root / "local" / "qualification" / "phase09" /
                         "pinned-cores" / "test-identity")
        pin_directory.mkdir(parents=True, mode=0o700)
        (self.repo_root / "local" / "qualification" / "phase09" /
         "pinned-cores").chmod(0o700)
        pinned_core = pin_directory / "glueyneo_libretro.dylib"
        pinned_observed = pin_directory / "glueyneo_libretro_observed.dylib"
        pinned_core.write_bytes(self.core.read_bytes())
        pinned_observed.write_bytes(self.observed.read_bytes())
        pinned_core.chmod(0o400)
        pinned_observed.chmod(0o400)
        value = self.make_manifest_value()
        value["core"] = {"path": str(pinned_core), "sha256": self.digest(pinned_core)}
        value["observed_core"] = {
            "path": str(pinned_observed), "sha256": self.digest(pinned_observed)}

        pin_directory.chmod(0o500)
        try:
            manifest = route.load_manifest(self.write_manifest(value), self.output)
            self.assertEqual(manifest["core"]["resolved_path"], pinned_core)
            self.assertEqual(manifest["observed_core"]["resolved_path"], pinned_observed)
        finally:
            pin_directory.chmod(0o700)

        pin_directory.chmod(0o500)
        other_pin_directory = (self.repo_root / "local" / "qualification" / "phase09" /
                               "pinned-cores" / "other-identity")
        other_pin_directory.mkdir(mode=0o700)
        other_observed = other_pin_directory / "glueyneo_libretro_observed.dylib"
        other_observed.write_bytes(pinned_observed.read_bytes())
        other_observed.chmod(0o400)
        other_pin_directory.chmod(0o500)
        mixed_value = self.make_manifest_value()
        mixed_value["core"] = {"path": str(pinned_core), "sha256": self.digest(pinned_core)}
        mixed_value["observed_core"] = {
            "path": str(other_observed), "sha256": self.digest(other_observed)}
        try:
            with self.assertRaises(route.QualificationError) as raised:
                route.load_manifest(self.write_manifest(mixed_value), self.output)
            self.assertEqual(raised.exception.reason, "build-artifact-path-rejected")
        finally:
            pin_directory.chmod(0o700)
            other_pin_directory.chmod(0o700)

        if route.POSIX_PERMISSION_BITS:
            pin_directory.chmod(0o700)
            try:
                with self.assertRaises(route.QualificationError) as raised:
                    route.load_manifest(self.write_manifest(value), self.output)
                self.assertEqual(
                    raised.exception.reason, "private-core-pin-permissions-rejected")
            finally:
                pin_directory.chmod(0o700)

    def test_manifest_rejects_core_from_unapproved_private_directory(self):
        unapproved = self.output / "glueyneo_libretro.dylib"
        unapproved.write_bytes(self.core.read_bytes())
        unapproved.chmod(0o600)
        value = self.make_manifest_value()
        value["core"] = {"path": str(unapproved), "sha256": self.digest(unapproved)}

        with self.assertRaises(route.QualificationError) as raised:
            route.load_manifest(self.write_manifest(value), self.output)

        self.assertEqual(raised.exception.reason, "build-artifact-path-rejected")

    def test_prohibition_p09_01_manifest_has_no_download_or_distribution_input(self):
        clean_path = self.write_manifest()
        self.assertEqual(route.load_manifest(clean_path, self.output)["selected_media"],
                         route.MEDIA_ID)
        forbidden = self.make_manifest_value()
        forbidden["download_url"] = "https://example.invalid/game.zip"
        with self.assertRaises(route.QualificationError):
            route.load_manifest(self.write_manifest(forbidden), self.output)

    def test_selector_parent_schedule_can_seed_replacement_core_qualification(self):
        value = self.make_manifest_value()
        parent_manifest, parent_receipt, _reference = self.write_selector_parent(value)
        manifest = route.load_manifest(self.write_manifest(value), self.output)
        binding = manifest["_selector_parent_binding"]
        self.assertTrue(route.selector_parent_receipt_compatible(
            parent_manifest, parent_receipt, manifest))
        self.assertEqual(len(binding["source_captures"]), 5)
        self.assertEqual(
            route.selector_input_frame_map(parent_receipt["selector_inputs"]),
            route.selector_parent_route_reference(binding)["selector_input_rows"])
        destination = self.output / "parent-copy-test"
        destination.mkdir(mode=0o700)
        copies = route.materialize_selector_parent_captures(binding, destination)
        self.assertEqual([(item["stage"], item["token"]) for item in copies],
                         list(route.PARENT_SELECTOR_CAPTURE_STAGES))
        self.assertTrue(route.selector_parent_capture_records_valid(copies, binding))
        self.assertTrue(all(item["capture_frontend_elapsed_ms"] == 0
                            for item in copies))
        layered_copies = copy.deepcopy(copies)
        for index, item in enumerate(layered_copies):
            item["task01_reused_capture"] = {
                "receipt_sha256": "e" * 64,
                "capture_index": index,
                "capture_sha256": item["sha256"],
            }
        self.assertTrue(route.selector_parent_capture_records_valid(
            layered_copies, binding))

        # The accepted parent still validates against its own old core and
        # witness identities. The current run separately records the
        # replacement pair and source tools; only the frozen schedule crosses
        # that identity boundary.
        migrated = copy.deepcopy(manifest)
        migrated["core"]["sha256"] = "1" * 64
        migrated["observed_core"]["sha256"] = "2" * 64
        migrated["witness"]["sha256"] = "3" * 64
        migrated["route_tool"]["sha256"] = "4" * 64
        self.assertTrue(route.selector_parent_manifest_compatible(
            parent_manifest, migrated))
        self.assertTrue(route.selector_parent_receipt_compatible(
            parent_manifest, parent_receipt, migrated))

        for key in ("game_zip", "bios_zip", "visual_reference"):
            incompatible = copy.deepcopy(migrated)
            incompatible[key]["sha256"] = "5" * 64
            self.assertFalse(route.selector_parent_manifest_compatible(
                parent_manifest, incompatible))
        incompatible_frontend = copy.deepcopy(migrated)
        incompatible_frontend["frontend"]["version"] += ".different"
        self.assertFalse(route.selector_parent_manifest_compatible(
            parent_manifest, incompatible_frontend))
        incompatible_config = copy.deepcopy(migrated)
        incompatible_config["configuration"]["policy"] += "-different"
        self.assertFalse(route.selector_parent_manifest_compatible(
            parent_manifest, incompatible_config))

    def test_selector_parent_can_precede_current_round_readiness_policy(self):
        value = self.make_manifest_value()
        parent_manifest, parent_receipt, reference = self.write_selector_parent(value)
        self.assertIn("active_round_readiness_policy", value["route"])
        parent_active_policy = parent_manifest["route"].pop(
            "active_round_readiness_policy")
        parent_receipt["fixed_target"].pop("active_round_readiness_policy", None)
        parent_path = Path(reference["manifest_path"])
        parent_bytes = json.dumps(parent_manifest).encode("utf-8")
        parent_path.write_bytes(parent_bytes)
        parent_path.chmod(0o600)
        parent_output = Path(parent_manifest["output_dir"])
        receipt_path = parent_output / route.RECEIPT_NAME
        receipt_bytes = json.dumps(parent_receipt).encode("utf-8")
        receipt_path.write_bytes(receipt_bytes)
        receipt_path.chmod(0o600)
        value["selector_parent_reference"].update(
            manifest_sha256=hashlib.sha256(parent_bytes).hexdigest(),
            receipt_sha256=hashlib.sha256(receipt_bytes).hexdigest())

        manifest = route.load_manifest(self.write_manifest(value), self.output)
        self.assertTrue(route.selector_parent_receipt_compatible(
            parent_manifest, parent_receipt, manifest))
        self.assertEqual(parent_manifest["route"].get(
            "active_round_readiness_policy"), None)

        conflicting = copy.deepcopy(parent_manifest)
        conflicting["route"]["active_round_readiness_policy"] = (
            parent_active_policy + "-conflict")
        self.assertFalse(route.selector_parent_manifest_compatible(
            conflicting, manifest))

    def test_parent_revalidation_keeps_tutorial_confirmation_on_bound_event_rows(self):
        self.assertFalse(route.selector_replay_uses_bound_timeline(None, False))
        self.assertTrue(route.selector_replay_uses_bound_timeline(None, True))
        self.assertTrue(route.selector_replay_uses_bound_timeline("action", False))
        self.assertTrue(route.selector_replay_uses_bound_timeline("omission", True))

    def test_selector_parent_binding_rejects_stale_foreign_tampered_and_wrong_schedule(self):
        value = self.make_manifest_value()
        parent_manifest, parent_receipt, reference = self.write_selector_parent(value)
        manifest_path = self.write_manifest(value)

        stale = copy.deepcopy(value)
        stale["selector_parent_reference"]["receipt_sha256"] = "0" * 64
        with self.assertRaises(route.QualificationError) as raised:
            route.load_manifest(self.write_manifest(stale), self.output)
        self.assertEqual(raised.exception.reason,
                         "selector-parent-receipt-identity-mismatch")

        foreign = copy.deepcopy(manifest_path and value)
        foreign["route"]["opponent"] = "Hibiki"
        self.assertFalse(route.selector_parent_manifest_compatible(
            parent_manifest, foreign))

        bad_schedule = copy.deepcopy(parent_receipt)
        bad_schedule["selector_inputs"][0]["mask"] = 2
        parent_output = Path(parent_manifest["output_dir"])
        receipt_path = parent_output / route.RECEIPT_NAME
        tampered_bytes = json.dumps(bad_schedule).encode("utf-8")
        receipt_path.write_bytes(tampered_bytes)
        receipt_path.chmod(0o600)
        tampered = copy.deepcopy(value)
        tampered["selector_parent_reference"]["receipt_sha256"] = hashlib.sha256(
            tampered_bytes).hexdigest()
        with self.assertRaises(route.QualificationError) as raised:
            route.load_manifest(self.write_manifest(tampered), self.output)
        self.assertEqual(raised.exception.reason, "selector-parent-evidence-mismatch")

        self.assertFalse(route.selector_parent_receipt_compatible(
            parent_manifest, None, self.make_manifest_value()))
        self.assertIsNone(route.selector_parent_route_reference(None))
        self.assertEqual(reference["schema"], route.SELECTOR_PARENT_REFERENCE_SCHEMA)

    def test_manifest_rejects_media_outside_private_retained_inputs(self):
        outside = self.repo_root / "outside.zip"
        outside.write_bytes(b"untrusted path")
        value = self.make_manifest_value()
        value["game_zip"] = {"path": str(outside), "size_bytes": outside.stat().st_size,
                             "sha256": self.digest(outside)}
        with self.assertRaises(route.QualificationError) as raised:
            route.load_manifest(self.write_manifest(value), self.output)
        self.assertEqual(raised.exception.reason, "private-media-path-rejected")

    def test_manifest_accepts_only_the_explicit_admitted_baseline_bios_path(self):
        value = self.make_manifest_value()
        value["bios_source"] = "phase08-admitted-baseline"
        value["bios_zip"] = {"path": str(self.baseline_bios),
                             "size_bytes": self.baseline_bios.stat().st_size,
                             "sha256": self.digest(self.baseline_bios)}
        manifest = route.load_manifest(self.write_manifest(value), self.output)
        self.assertEqual(manifest["bios_zip"]["resolved_path"],
                         self.baseline_bios.resolve(strict=True))
        other = self.private_inputs / "not-admitted.zip"
        other.write_bytes(b"synthetic unadmitted BIOS")
        value["bios_zip"] = {"path": str(other), "size_bytes": other.stat().st_size,
                             "sha256": self.digest(other)}
        with self.assertRaises(route.QualificationError) as raised:
            route.load_manifest(self.write_manifest(value), self.output)
        self.assertEqual(raised.exception.reason, "private-media-path-rejected")

    def test_manifest_binds_exact_output_directory(self):
        other = self.repo_root / "local" / "qualification" / "phase09" / "other"
        value = self.make_manifest_value()
        value["output_dir"] = str(other)
        with self.assertRaises(route.QualificationError) as raised:
            route.load_manifest(self.write_manifest(value), self.output)
        self.assertEqual(raised.exception.reason, "output-directory-contract-mismatch")

    def test_manifest_binds_private_tutorial_reference_identity(self):
        value = self.make_manifest_value()
        manifest = route.load_manifest(self.write_manifest(value), self.output)
        self.assertEqual(manifest["_visual_reference_sha256"],
                         value["visual_reference"]["sha256"])
        self.assertEqual(
            len(manifest["_tutorial_reference_feature"]),
            route.TUTORIAL_REFERENCE_GRID_WIDTH *
            route.TUTORIAL_REFERENCE_GRID_HEIGHT * 3)

        self.visual_reference.write_bytes(b"changed private visual reference")
        with self.assertRaises(route.QualificationError) as raised:
            route.load_manifest(self.write_manifest(value), self.output)
        self.assertEqual(raised.exception.reason, "visual-reference-identity-mismatch")

    def test_manifest_rejects_tutorial_reference_outside_private_qualification_tree(self):
        foreign = self.private_inputs / "tutorial-reference.png"
        foreign.write_bytes(b"synthetic private visual reference")
        foreign.chmod(0o600)
        value = self.make_manifest_value()
        value["visual_reference"]["path"] = str(foreign)
        with self.assertRaises(route.QualificationError) as raised:
            route.load_manifest(self.write_manifest(value), self.output)
        self.assertEqual(raised.exception.reason, "visual-reference-path-rejected")

    def test_manifest_binds_one_fresh_shared_screenshot_directory(self):
        manifest = route.load_manifest(self.write_manifest(), self.output)
        self.assertEqual(manifest["resolved_shared_screenshot_directory"],
                         self.shared_screenshot_directory.resolve())
        outside = self.repo_root / "local" / "qualification" / "phase09" / "other-shots"
        value = self.make_manifest_value()
        value["shared_screenshot_directory"] = str(outside)
        with self.assertRaises(route.QualificationError) as raised:
            route.load_manifest(self.write_manifest(value), self.output)
        self.assertEqual(
            raised.exception.reason, "shared-screenshot-directory-contract-invalid")

    @unittest.skipUnless(route.POSIX_PERMISSION_BITS,
                         "POSIX group/other permission bits are not modelled here")
    def test_manifest_rejects_group_or_world_readable_private_directory(self):
        manifest_path = self.write_manifest()
        (self.repo_root / "local" / "qualification").chmod(0o755)
        with self.assertRaises(route.QualificationError) as raised:
            route.load_manifest(manifest_path, self.output)
        self.assertEqual(raised.exception.reason, "private-directory-permissions-rejected")

    def test_manifest_binds_stdin_frame_control_configuration_digest(self):
        value = self.make_manifest_value()
        self.assertEqual(value["configuration"], {
            "policy": route.CONFIGURATION_POLICY,
            "frame_control_sha256": route.FRAME_CONTROL_CONFIG_SHA256,
        })
        value["configuration"]["frame_control_sha256"] = "0" * 64
        with self.assertRaises(route.QualificationError) as raised:
            route.load_manifest(self.write_manifest(value), self.output)
        self.assertEqual(raised.exception.reason, "configuration-policy-mismatch")

    def test_no_replace_receipt_preserves_prior_result(self):
        receipt = self.output / route.RECEIPT_NAME
        receipt.write_bytes(b"existing")
        with self.assertRaises(route.QualificationError):
            route.write_receipt(receipt, {"status": "pass"})
        self.assertEqual(receipt.read_bytes(), b"existing")

    def test_exact_mask_scheduler_rejects_a_dropped_or_wrong_guest_frame(self):
        class Collector:
            def expect_mask(self, mask):
                self.mask = mask

            def drain(self):
                return []

        class Keys:
            def set_mask(self, mask):
                self.mask = mask

        class Smoke:
            class SmokeBlocked(RuntimeError):
                stage = "input"

        before = [{"sampled_mask": 0}]
        good = before + [{"sampled_mask": 0x20}, {"sampled_mask": 0x20}]
        with mock.patch.object(route, "read_route_rows", return_value=before), \
             mock.patch.object(route, "wait_rows", return_value=good):
            result = route.set_mask_for_frames(Smoke, Keys(), Collector(), Path("unused"),
                                               object(), 0x20, 2, 10.0)
        self.assertEqual([row["sampled_mask"] for row in result[1:]], [0x20, 0x20])
        bad = before + [{"sampled_mask": 0x20}, {"sampled_mask": 0}]
        with mock.patch.object(route, "read_route_rows", return_value=before), \
             mock.patch.object(route, "wait_rows", return_value=bad):
            with self.assertRaises(route.QualificationError):
                route.set_mask_for_frames(Smoke, Keys(), Collector(), Path("unused"),
                                          object(), 0x20, 2, 10.0)
        overrun = good + [{"sampled_mask": 0x20}]
        with mock.patch.object(route, "read_route_rows", return_value=before), \
             mock.patch.object(route, "wait_rows", return_value=overrun):
            with self.assertRaises(route.QualificationError):
                route.set_mask_for_frames(Smoke, Keys(), Collector(), Path("unused"),
                                          object(), 0x20, 2, 10.0)

    def test_frame_step_config_enables_only_private_stdin_commands(self):
        accepted = ('stdin_cmd_enable = "true"\n'
                    'network_cmd_enable = "false"\n')
        self.assertTrue(route.frame_step_config_valid(accepted))
        self.assertFalse(route.frame_step_config_valid(
            'stdin_cmd_enable = "false"\nnetwork_cmd_enable = "false"\n'))
        self.assertFalse(route.frame_step_config_valid(
            'stdin_cmd_enable = "true"\nnetwork_cmd_enable = "true"\n'))
        self.assertFalse(route.frame_step_config_valid(
            'stdin_cmd_enable = "true"\nstdin_cmd_enable = "true"\n'
            'network_cmd_enable = "false"\n'))

    def test_frame_step_config_upserts_existing_keys_and_rejects_bad_source(self):
        source = (
            'video_driver = "gl"\n'
            'savefile_directory = "/tmp/old saves"\n'
            'savestate_directory = "/tmp/old states"\n'
            'stdin_cmd_enable = "false"\n'
            'network_cmd_enable = "true"\n'
            'audio_driver = "null"\n'
        )
        updated = route.upsert_frontend_config_settings(source, {
            "savefile_directory": "/tmp/private route/save files",
            "savestate_directory": "/tmp/private route/save states",
            "stdin_cmd_enable": "true",
            "network_cmd_enable": "false",
        })
        self.assertIsNotNone(updated)
        self.assertEqual(updated.splitlines(), [
            'video_driver = "gl"',
            'savefile_directory = "/tmp/private route/save files"',
            'savestate_directory = "/tmp/private route/save states"',
            'stdin_cmd_enable = "true"',
            'network_cmd_enable = "false"',
            'audio_driver = "null"',
        ])
        self.assertEqual(updated.count("savefile_directory ="), 1)
        self.assertEqual(updated.count("savestate_directory ="), 1)
        self.assertTrue(route.frame_step_config_valid(updated))
        self.assertIsNone(route.upsert_frontend_config_settings(
            source + 'video_driver = "duplicate"\n', {"stdin_cmd_enable": "true"}))
        self.assertIsNone(route.upsert_frontend_config_settings(
            source + "not a config setting\n", {"stdin_cmd_enable": "true"}))

    def test_frame_control_requires_the_private_stdin_channel_and_fixed_commands(self):
        class Smoke:
            class SmokeBlocked(RuntimeError):
                stage = "input"

            @staticmethod
            def send_frontend_stdin_command(_process, command):
                return {"command": command,
                        "bytes_written": len((command + "\n").encode("ascii"))}

        class Process:
            _glueyneo_stdin_commands = False

        with self.assertRaises(route.QualificationError):
            route.send_frame_control_command(Smoke, Process(), "FRAMEADVANCE")
        Process._glueyneo_stdin_commands = True
        with self.assertRaises(route.QualificationError):
            route.send_frame_control_command(Smoke, Process(), "QUIT")
        route.send_frame_control_command(Smoke, Process(), "PAUSE_TOGGLE")
        route.send_frame_control_command(Smoke, Process(), "FRAMEADVANCE")

    def test_active_input_frame_steps_pause_then_sample_the_exact_40_rows(self):
        trace = []
        rows = [{"sequence": 10, "sampled_mask": 0}]

        class Collector:
            def __init__(self):
                self.records = [{"event_kind": "V",
                                 "successful_video_sequence": 10,
                                 "sampled_mask": 0}]

            def expect_mask(self, mask):
                self.expected = mask

            def drain(self):
                return []

        class Keys:
            def set_mask(self, mask):
                trace.append(("mask", mask))

        class Smoke:
            class SmokeBlocked(RuntimeError):
                stage = "input"

            @staticmethod
            def send_frontend_stdin_command(_process, command):
                trace.append(("command", command))
                return {"command": command,
                        "bytes_written": len((command + "\n").encode("ascii"))}

            @staticmethod
            def _wait_for_paused_mvs_frontend(_collector, _process, _deadline):
                trace.append(("paused-stable",))
                return 10

            @staticmethod
            def frontend_exited(_process):
                return False

        def read_rows(_smoke, _log, _reader):
            return list(rows)

        def wait_for_one(_smoke, _log, _process, _collector, target,
                         _deadline, _reader):
            if target != len(rows) + 1:
                raise AssertionError("FRAMEADVANCE must wait for exactly one row")
            rows.append({"sequence": rows[-1]["sequence"] + 1,
                         "sampled_mask": trace[-2][1]})
            # The production observer emits V records sparsely. Exercise the
            # every-fourth-frame transition path while retaining one row per step.
            if (rows[-1]["sequence"] - 10) % 4 == 0:
                _collector.records.append({
                    "event_kind": "V", "successful_video_sequence": rows[-1]["sequence"],
                    "sampled_mask": rows[-1]["sampled_mask"]})
            return list(rows)

        collector = Collector()

        class Process:
            _glueyneo_stdin_commands = True

        process = Process()
        with mock.patch.object(route, "read_route_rows", side_effect=read_rows), \
             mock.patch.object(route, "wait_rows", side_effect=wait_for_one):
            observed, start_index, paused_sequence, paused_video = route.run_frame_stepped_active_schedule(
                Smoke, Keys(), collector, Path("unused"), Process(),
                route.time.monotonic() + 20.0)

        self.assertEqual(observed[start_index:], [
            {"sequence": 11 + index, "sampled_mask": mask}
            for index, mask in enumerate(route.ROUTE_MASKS)])
        self.assertEqual(paused_sequence, 10)
        self.assertEqual(paused_video, 50)
        self.assertEqual(trace[:3], [
            ("mask", 0), ("command", "PAUSE_TOGGLE"), ("paused-stable",)])
        frame_commands = [item for item in trace if item == ("command", "FRAMEADVANCE")]
        self.assertEqual(len(frame_commands), len(route.ROUTE_MASKS))
        self.assertEqual(trace.count(("command", "PAUSE_TOGGLE")), 1)
        self.assertEqual(len(observed), start_index + len(route.ROUTE_MASKS))

    def test_frame_step_accepts_sparse_video_events_and_rejects_mismatched_event(self):
        class Process:
            _glueyneo_stdin_commands = True

        class Collector:
            def __init__(self):
                self.records = [{"event_kind": "V",
                                 "successful_video_sequence": 20,
                                 "sampled_mask": 0}]

            def expect_mask(self, _mask):
                pass

            def drain(self):
                return []

        class Keys:
            def set_mask(self, _mask):
                pass

        class Smoke:
            class SmokeBlocked(RuntimeError):
                stage = "input"

            @staticmethod
            def send_frontend_stdin_command(_process, command):
                return {"command": command,
                        "bytes_written": len((command + "\n").encode("ascii"))}

        before = [{"sequence": 20, "sampled_mask": 0}]
        after = before + [{"sequence": 21, "sampled_mask": 0x20}]
        collector = Collector()
        with mock.patch.object(route, "read_route_rows", return_value=before), \
             mock.patch.object(route, "wait_rows", return_value=after):
            result = route.frame_step_mask_for_one_guest_frame(
                Smoke, Keys(), collector, Path("unused"), Process(), 0x20,
                route.time.monotonic() + 5.0)
        self.assertEqual(result, after)
        self.assertEqual(len(collector.records), 1)

        collector = Collector()
        def add_wrong_video(*_args):
            collector.records.append({"event_kind": "V",
                                      "successful_video_sequence": 22,
                                      "sampled_mask": 0x20})
            return after

        with mock.patch.object(route, "read_route_rows", return_value=before), \
             mock.patch.object(route, "wait_rows", side_effect=add_wrong_video):
            with self.assertRaises(route.QualificationError):
                route.frame_step_mask_for_one_guest_frame(
                    Smoke, Keys(), collector, Path("unused"), Process(), 0x20,
                    route.time.monotonic() + 5.0)

    def test_frame_step_rejects_missing_extra_or_wrong_sampled_frame(self):
        class Process:
            _glueyneo_stdin_commands = True

        class Collector:
            def expect_mask(self, _mask):
                pass

            def drain(self):
                return []

        class Keys:
            def set_mask(self, _mask):
                pass

        class Smoke:
            class SmokeBlocked(RuntimeError):
                stage = "input"

            @staticmethod
            def send_frontend_stdin_command(_process, command):
                return {"command": command,
                        "bytes_written": len((command + "\n").encode("ascii"))}

            @staticmethod
            def frontend_exited(_process):
                return False

        before = [{"sequence": 10, "sampled_mask": 0}]
        for observed in (
                before,
                before + [{"sequence": 11, "sampled_mask": 0x20},
                          {"sequence": 12, "sampled_mask": 0x20}],
                before + [{"sequence": 11, "sampled_mask": 0}]):
            with self.subTest(observed=observed), \
                 mock.patch.object(route, "read_route_rows", return_value=before), \
                 mock.patch.object(route, "wait_rows", return_value=observed):
                with self.assertRaises(route.QualificationError):
                    route.frame_step_mask_for_one_guest_frame(
                        Smoke, Keys(), Collector(), Path("unused"), Process(),
                        0x20, route.time.monotonic() + 20.0)

    def test_paused_capture_records_cached_frame_without_an_extra_guest_row(self):
        class Process:
            _glueyneo_stdin_commands = True

        class Collector:
            invocation_id = "d" * 32
            log = Path("unused")
            records = [{"event_kind": "V", "successful_video_sequence": 51,
                        "sample_sequence": 90, "sampled_mask": 0},
                       {"event_kind": "V", "successful_video_sequence": 52,
                        "sample_sequence": 90, "sampled_mask": 0}]

            def drain(self):
                return []

        class Smoke:
            class SmokeBlocked(RuntimeError):
                stage = "input"

            @staticmethod
            def send_frontend_stdin_command(_process, command):
                self.assertEqual(command, "SCREENSHOT")
                return {"command": command, "bytes_written": 11}

            @staticmethod
            def screenshot_snapshot(_captures):
                return {}

            @staticmethod
            def select_active_scene_png(_captures, _prior):
                return Path("paused-capture.png"), "a" * 64

            @staticmethod
            def frontend_exited(_process):
                return False

        rows = [{"sequence": 90, "sampled_mask": 0}]
        expected_video = route.paused_capture_video_sequence(Collector, 51)
        self.assertEqual(expected_video, 52)
        with mock.patch.object(route, "read_route_rows", return_value=rows):
            stored, binding = route.request_paused_frame_screenshot(
                Smoke, Collector(), Path("captures"), Process(),
                route.time.monotonic() + 5.0, expected_video, 90)
        self.assertEqual(stored, Path("paused-capture.png"))
        self.assertEqual(binding, {
            "capture_sha256": "a" * 64, "invocation_id": "d" * 32,
            "sampled_mask": 0, "guest_frame_sequence": 90,
            "sample_sequence_interval": [90, 90],
            "successful_video_interval": [52, 52],
            "exact_frame": "paused-after-fixed-active-input",
        })

        with mock.patch.object(route, "read_route_rows", return_value=rows):
            with self.assertRaises(route.QualificationError) as raised:
                route.request_paused_frame_screenshot(
                    Smoke, Collector(), Path("captures"), Process(),
                    route.time.monotonic() + 5.0, 53, 90)
        self.assertEqual(raised.exception.reason, "paused-frame-identity-changed")

        with mock.patch.object(route, "read_route_rows",
                                side_effect=[rows, rows + [{"sequence": 91,
                                                           "sampled_mask": 0}]]):
            with self.assertRaises(route.QualificationError) as raised:
                route.request_paused_frame_screenshot(
                    Smoke, Collector(), Path("captures"), Process(),
                    route.time.monotonic() + 5.0, expected_video, 90)
        self.assertEqual(raised.exception.reason,
                         "guest-frame-advanced-during-paused-screenshot")
        self.assertEqual(raised.exception.diagnostic, {
            "schema": "glueyneo.phase09.paused-screenshot-progress.v1",
            "expected_guest_frame": 90, "before_guest_frame": 90,
            "observed_guest_frame": 91, "expected_video_sequence": 52,
            "observed_video_sequence": 52, "guest_rows_changed": True,
            "video_sequence_changed": False,
        })

    def test_paused_capture_drains_delayed_video_and_binds_it_to_frozen_guest_row(self):
        events = []

        class Process:
            _glueyneo_stdin_commands = True

        class Collector:
            invocation_id = "e" * 32
            log = Path("unused")

            def __init__(self):
                self.records = [{"event_kind": "V", "successful_video_sequence": 51,
                                 "sample_sequence": 89, "sampled_mask": 0}]
                self.drains = 0

            def drain(self):
                self.drains += 1
                events.append(("drain", self.drains))
                if self.drains == 2:
                    self.records.append({
                        "event_kind": "V", "successful_video_sequence": 52,
                        "sample_sequence": 90, "sampled_mask": 0})
                return []

        class Smoke:
            class SmokeBlocked(RuntimeError):
                stage = "input"

            @staticmethod
            def send_frontend_stdin_command(_process, command):
                events.append(command)
                self.assertEqual(command, "SCREENSHOT")
                return {"command": command, "bytes_written": 11}

            @staticmethod
            def screenshot_snapshot(_captures):
                return {}

            @staticmethod
            def select_active_scene_png(_captures, _prior):
                return Path("delayed-video-capture.png"), "b" * 64

            @staticmethod
            def frontend_exited(_process):
                return False

        collector = Collector()
        rows = [{"sequence": 90, "sampled_mask": 0}]
        with mock.patch.object(route, "read_route_rows", return_value=rows):
            stored, binding = route.request_paused_frame_screenshot(
                Smoke, collector, Path("captures"), Process(),
                route.time.monotonic() + 5.0, 51, 90)
        self.assertEqual(stored, Path("delayed-video-capture.png"))
        self.assertLess(events.index(("drain", 2)), events.index("SCREENSHOT"))
        self.assertEqual(binding["successful_video_interval"], [52, 52])

    def test_paused_capture_rejects_video_observation_for_another_guest_sample(self):
        class Process:
            _glueyneo_stdin_commands = True

        class Collector:
            invocation_id = "f" * 32
            log = Path("unused")
            records = [{"event_kind": "V", "successful_video_sequence": 53,
                        "sample_sequence": 91, "sampled_mask": 0}]

            @staticmethod
            def drain():
                return []

        class Smoke:
            class SmokeBlocked(RuntimeError):
                stage = "input"

            @staticmethod
            def frontend_exited(_process):
                return False

            @staticmethod
            def send_frontend_stdin_command(_process, _command):
                self.fail("mismatched video observation must fail before screenshot")

        with mock.patch.object(route, "read_route_rows",
                                return_value=[{"sequence": 90, "sampled_mask": 0}]):
            with self.assertRaises(route.QualificationError) as raised:
                route.request_paused_frame_screenshot(
                    Smoke, Collector(), Path("captures"), Process(),
                    route.time.monotonic() + 5.0, 52, 90)
        self.assertEqual(raised.exception.reason,
                         "guest-frame-advanced-during-paused-screenshot")
        self.assertTrue(raised.exception.diagnostic["video_sequence_changed"])

    def test_low_level_capture_refuses_unpaused_route_stage(self):
        captures = self.output / "low-level-route-capture"
        captures.mkdir(mode=0o700)

        class Smoke:
            class SmokeBlocked(RuntimeError):
                stage = "video"

        with self.assertRaises(route.QualificationError) as raised:
            route.take_capture(
                Smoke, object(), object(), captures, 0, "startup-title",
                route.time.monotonic() + 5.0)
        self.assertEqual(raised.exception.reason,
                         "route-capture-requires-paused-identity")

    def test_first_match_route_plan_is_relative_to_p2_and_audio_uses_parent_baseline(self):
        for stage in ("character-selection", "two-player-character-selection",
                      "p2-confirmed-character-selection", "startup-title"):
            self.assertEqual(route.route_capture_poll_interval(stage), 1.0)
        with self.assertRaises(ValueError):
            route.route_capture_poll_interval("first-match")
        with self.assertRaises(ValueError):
            route.route_capture_poll_interval("active-match-before-exchange")

        plan = route.first_match_capture_plan(1206, 1208, audio_window=False)
        self.assertEqual(plan, {
            "first_capture_target_guest_sequence": 3028,
            "latest_first_capture_guest_sequence": 3046,
            "latest_fallback_capture_guest_sequence": 3124,
            "first_required_guest_rows": 3456,
            "required_guest_rows": 3534,
        })
        other = route.first_match_capture_plan(1000, 1002, audio_window=False)
        self.assertEqual(other["first_capture_target_guest_sequence"], 2822)
        self.assertNotEqual(other["first_capture_target_guest_sequence"], 3028)
        # The former audio fallback planner cannot guarantee +360 readiness,
        # the 120-row window and headroom near the observed selector timing.
        self.assertIsNone(route.first_match_capture_plan(1206, 1208,
                                                         audio_window=True))

    def test_first_match_budget_uses_rows_after_p2_capture_resume_ack(self):
        # The screenshot may bind to row 1204 and its neutral resume ack to
        # row 1205. A pre-capture snapshot at 1203 must not reject the plan.
        self.assertIsNone(route.first_match_capture_plan(
            1204, 1203, audio_window=True))
        rows = [{"sequence": sequence, "sampled_mask": 0}
                for sequence in range(1, 1206)]
        fake_smoke = object()
        with mock.patch.object(route, "read_route_rows", return_value=rows) as read:
            refreshed, plan = route.first_match_capture_plan_from_rows(
                fake_smoke, Path("private-log"), None, 1204, audio_window=False)
        read.assert_called_once_with(fake_smoke, Path("private-log"), None)
        self.assertEqual(len(refreshed), 1205)
        self.assertEqual(plan["first_capture_target_guest_sequence"], 3026)
        self.assertEqual(plan["first_required_guest_rows"], 3454)
        self.assertEqual(plan["required_guest_rows"], 3532)

    def test_selector_first_capture_offsets_are_guest_row_bound_and_fail_closed(self):
        self.assertEqual(route.selector_first_capture_target("startup-title", 10), 75)
        self.assertEqual(route.selector_first_capture_target("character-selection", 332), 399)
        self.assertEqual(route.selector_first_capture_target(
            "two-player-character-selection", 404), 666)
        self.assertIsNone(route.selector_first_capture_target("first-match", 10))
        self.assertIsNone(route.selector_first_capture_target("startup-title", True))
        self.assertTrue(route.selector_capture_retry_allowed("unknown"))
        for known in ("title", "attract", "character_select", "active_match"):
            self.assertFalse(route.selector_capture_retry_allowed(known))
        self.assertEqual(route.route_capture_poll_interval("startup-title"), 1.0)

        rows = [{"sequence": sequence, "sampled_mask": 0}
                for sequence in range(1, 80)]
        capture = {"binding": {"guest_frame_sequence": 75}}
        self.assertTrue(route.selector_capture_gate_valid(capture, "startup-title", 10))
        self.assertTrue(route.selector_capture_neutral_rows_valid(rows, capture, 10))
        rows[50]["sampled_mask"] = route.SELECTOR_MASKS[2]
        self.assertFalse(route.selector_capture_neutral_rows_valid(rows, capture, 10))
        self.assertFalse(route.selector_capture_gate_valid(
            {"binding": {"guest_frame_sequence": 74}}, "startup-title", 10))

    def test_first_match_frontend_budget_reserves_capture_cost_and_active_window(self):
        plan = route.first_match_capture_plan(1206, 1208, audio_window=False)
        pre_match_captures = [{"capture_frontend_elapsed_ms": 250,
                               "capture_frontend_observer_warm": True}
                              for _ in range(5)]
        budgets = route.first_match_frontend_budgets(
            plan, pre_match_captures, audio_window=False)
        self.assertTrue(budgets["first_capture"]["fits"])
        self.assertEqual(budgets["first_capture"]["future_capture_count"], 3)
        self.assertEqual(budgets["fallback"]["future_capture_count"], 4)
        self.assertGreater(
            budgets["fallback"]["estimated_total_frontend_frames"],
            route.MAX_FRONTEND_FRAMES)
        self.assertFalse(budgets["fallback"]["fits"])

        slow_captures = [{"capture_frontend_elapsed_ms": 1200}
                         for _ in range(5)]
        slow_budgets = route.first_match_frontend_budgets(
            plan, slow_captures, audio_window=False)
        self.assertFalse(slow_budgets["first_capture"]["fits"])
        self.assertFalse(slow_budgets["fallback"]["fits"])
        self.assertIsNone(route.first_match_window_frontend_budget(
            3600, pre_match_captures, audio_window=False))

        accepted_capture = {"capture_frontend_elapsed_ms": 250,
                            "capture_frontend_observer_warm": True}
        active_budget = route.first_match_window_frontend_budget(
            3028, pre_match_captures + [accepted_capture], audio_window=False)
        self.assertTrue(active_budget["fits"])
        self.assertEqual(active_budget["future_capture_count"], 2)
        expensive_candidate = {"capture_frontend_elapsed_ms": 1200}
        refused_active = route.first_match_window_frontend_budget(
            3440, slow_captures + [expensive_candidate], audio_window=False)
        self.assertFalse(refused_active["fits"])

        fallback_budget = route.first_match_fallback_frontend_budget(
            3028, pre_match_captures + [accepted_capture], audio_window=False)
        self.assertTrue(fallback_budget["fits"])
        self.assertEqual(fallback_budget["future_capture_count"], 3)
        self.assertFalse(route.first_match_fallback_frontend_budget(
            3028, slow_captures + [expensive_candidate], audio_window=False)["fits"])

    def test_first_match_budget_uses_warm_observer_for_future_capture_reserve(self):
        captures = [
            {"capture_frontend_elapsed_ms": 2032,
             "capture_frontend_observer_warm": False},
            {"capture_frontend_elapsed_ms": 300,
             "capture_frontend_observer_warm": True},
        ]
        budget = route.capture_frontend_budget(
            3101, captures, future_capture_count=2)
        self.assertIsNotNone(budget)
        self.assertEqual(budget["estimated_frontend_frames_for_measured_captures"], 140)
        expected_future_frames = 2 * (
            18 + route.MAX_ROUTE_CAPTURE_PAUSE_TRANSITION_ROWS)
        self.assertEqual(budget["future_capture_frames_reserved"], expected_future_frames)
        self.assertLessEqual(budget["estimated_total_frontend_frames"],
                             route.MAX_FRONTEND_FRAMES)

        cold_only = [{"capture_frontend_elapsed_ms": 2032,
                      "capture_frontend_observer_warm": False}]
        self.assertIsNone(route.capture_frontend_budget(
            3101, cold_only, future_capture_count=2))

    def test_first_match_has_at_most_one_60_neutral_row_fallback(self):
        fallback = route.first_match_fallback_target_guest_sequence(
            3030, 3031, audio_window=True, capture_attempts=1)
        self.assertEqual(fallback, 3090)
        self.assertIsNone(route.first_match_fallback_target_guest_sequence(
            3030, 3031, audio_window=True, capture_attempts=2))
        self.assertIsNone(route.first_match_fallback_target_guest_sequence(
            3030, 3031, audio_window=True, capture_attempts=1,
            active_match_accepted=True))
        self.assertIsNone(route.first_match_fallback_target_guest_sequence(
            3030, 3031, audio_window=True, capture_attempts=True))
        self.assertIsNone(route.first_match_fallback_target_guest_sequence(
            3030, 3031, audio_window=True, capture_attempts=1,
            active_match_accepted=1))

    def test_first_match_plan_fails_closed_if_fallback_cannot_reserve_audio_headroom(self):
        latest_confirm = (route.MAX_GUEST_FRAMES -
                          route.FIRST_MATCH_CAPTURE_AFTER_P2_CONFIRM_GUEST_ROWS -
                          route.MAX_FIRST_MATCH_CAPTURE_BOUNDARY_DRIFT_ROWS -
                          route.FIRST_MATCH_FALLBACK_NEUTRAL_GUEST_ROWS -
                          route.MAX_FIRST_MATCH_CAPTURE_BOUNDARY_DRIFT_ROWS -
                          route.MAX_ACTIVE_ROUND_READINESS_GUEST_ROWS -
                          route.AUDIO_WINDOW_FRAMES -
                          route.MAX_ROUTE_CAPTURE_MINIMUM_HEADROOM)
        self.assertEqual(latest_confirm, 1192)
        exact = route.first_match_capture_plan(
            latest_confirm, latest_confirm, audio_window=True)
        self.assertEqual(exact["required_guest_rows"], route.MAX_GUEST_FRAMES)
        self.assertIsNone(route.first_match_capture_plan(
            latest_confirm + 1, latest_confirm + 1, audio_window=True))
        self.assertIsNone(route.first_match_capture_plan(
            1206, 3029, audio_window=True))

    def test_active_round_readiness_requires_binarized_timer_roi_delta_and_no_intro(self):
        before, tick = self.synthetic_timer_roi_samples()
        baseline = {
            "timer_roi_mask": route.active_timer_roi_mask_from_rgb(before),
            "round_intro_present": True,
            "round_intro_graphic_present": False,
        }
        tick_mask = route.active_timer_roi_mask_from_rgb(tick)
        self.assertEqual(route.active_round_readiness_decision(
            baseline, {"timer_roi_mask": baseline["timer_roi_mask"],
                       "round_intro_present": False,
                       "round_intro_graphic_present": False}), "wait")
        self.assertEqual(route.active_round_readiness_decision(
            baseline, {"timer_roi_mask": tick_mask,
                       "round_intro_present": True,
                       "round_intro_graphic_present": False}), "wait")
        self.assertEqual(route.active_round_readiness_decision(
            baseline, {"timer_roi_mask": tick_mask,
                       "round_intro_present": False,
                       "round_intro_graphic_present": False}), "ready")
        self.assertEqual(route.active_round_readiness_decision(
            baseline, {"timer_roi_mask": tick_mask,
                       "round_intro_present": False,
                       "round_intro_graphic_present": True}), "wait")

        outside_animation = bytearray(before)
        width = route.LB2_ACTIVE_SAMPLE_WIDTH
        for y in range(8, 15):
            for x in range(10, 18):
                offset = (y * width + x) * 3
                outside_animation[offset:offset + 3] = b"\xf0\x40\x20"
        outside_mask = route.active_timer_roi_mask_from_rgb(
            bytes(outside_animation))
        self.assertEqual(outside_mask, baseline["timer_roi_mask"])
        self.assertEqual(route.active_round_readiness_decision(
            baseline, {"timer_roi_mask": outside_mask,
                       "round_intro_present": False,
                       "round_intro_graphic_present": False}), "wait")

        one_pixel_flicker = bytearray(before)
        offset = (7 * width + 66) * 3
        one_pixel_flicker[offset:offset + 3] = b"\xf0\xf0\xf0"
        flicker_mask = route.active_timer_roi_mask_from_rgb(bytes(one_pixel_flicker))
        self.assertEqual(route.active_timer_roi_mask_delta(
            baseline["timer_roi_mask"], flicker_mask), 1)
        self.assertEqual(route.active_round_readiness_decision(
            baseline, {"timer_roi_mask": flicker_mask,
                       "round_intro_present": False,
                       "round_intro_graphic_present": False}), "wait")
        self.assertEqual(route.active_round_readiness_decision(
            baseline, {"timer_roi_mask": "invalid-mask",
                       "round_intro_present": False,
                       "round_intro_graphic_present": False}), "invalid")

    def test_round_intro_graphic_marker_is_pixel_bound_and_rejects_unrelated_shapes(self):
        self.assertFalse(route.round_intro_graphic_pixel_marker(
            self.synthetic_round_intro_frame("clear")))
        self.assertTrue(route.round_intro_graphic_pixel_marker(
            self.synthetic_round_intro_frame("glyph")))
        self.assertTrue(route.round_intro_graphic_pixel_marker(
            self.synthetic_round_intro_frame("ready-word")))
        # Title/selector art can contain similar centered lettering. The route
        # only applies this marker after its independent active-HUD candidate.
        self.assertTrue(route.round_intro_graphic_pixel_marker(
            self.synthetic_round_intro_frame("active-glyph")))
        self.assertTrue(route.round_intro_graphic_pixel_marker(
            self.synthetic_round_intro_frame("active-ready-word")))
        self.assertFalse(route.round_intro_graphic_pixel_marker(
            self.synthetic_round_intro_frame("active-broad-effect")))
        self.assertFalse(route.round_intro_graphic_pixel_marker(
            self.synthetic_round_intro_frame("outside-region")))
        self.assertFalse(route.round_intro_graphic_pixel_marker(
            self.synthetic_round_intro_frame("active-outside-region")))
        for stage_art in ("ready-word", "title-word", "vs-word", "selector-word"):
            self.assertFalse(route.active_round_intro_graphic_pixel_marker(
                self.synthetic_round_intro_frame(stage_art),
                active_hud_candidate=False))
        self.assertTrue(route.active_round_intro_graphic_pixel_marker(
            self.synthetic_round_intro_frame("glyph"),
            active_hud_candidate=True))
        self.assertIsNone(route.active_round_intro_graphic_pixel_marker(
            self.synthetic_round_intro_frame("glyph"),
            active_hud_candidate="unverified"))
        self.assertIsNone(route.round_intro_graphic_pixel_marker(
            (640, 448, 3, bytes(640 * 448 * 3))))

        before, tick = self.synthetic_timer_roi_samples()
        before_mask, tick_mask = (route.active_timer_roi_mask_from_rgb(before),
                                  route.active_timer_roi_mask_from_rgb(tick))
        baseline = {"timer_roi_mask": before_mask,
                    "round_intro_present": False,
                    "round_intro_graphic_present": False}
        ready = {"timer_roi_mask": tick_mask,
                 "round_intro_present": False,
                 "round_intro_graphic_present": False}
        self.assertEqual(route.active_round_readiness_decision(baseline, ready),
                         "ready")
        self.assertEqual(route.active_round_readiness_decision(
            baseline, {**ready, "round_intro_graphic_present": True}), "wait")

    def test_active_readiness_pause_steps_only_bounded_neutral_suffix_and_binds_capture(self):
        step = self.held_readiness_step(origin=2492, pause_confirmed=2843)
        self.assertTrue(route.active_round_held_frame_step_valid(step))
        self.assertEqual(step["frame_advance_count"], 9)
        self.assertEqual(step["first_guest_frame_sequence"], 2844)
        self.assertEqual(step["last_guest_frame_sequence"], 2852)
        self.assertTrue(route.active_round_held_frame_step_matches_capture(step, 2852))

        late = copy.deepcopy(step)
        late["pause_confirmed_guest_frame_sequence"] = 2852
        late["frame_advance_count"] = 0
        late["first_guest_frame_sequence"] = 2853
        late["last_guest_frame_sequence"] = 2852
        self.assertFalse(route.active_round_held_frame_step_valid(late))
        too_many = copy.deepcopy(step)
        too_many["frame_advance_count"] = 10
        self.assertFalse(route.active_round_held_frame_step_valid(too_many))
        wrong_target = copy.deepcopy(step)
        wrong_target["guest_frame_sequence"] += 1
        self.assertFalse(route.active_round_held_frame_step_valid(wrong_target))

        digest = "d" * 64
        binding = {
            "exact_frame": "paused-during-route-capture",
            "sample_sequence_interval": [2852, 2852],
            "successful_video_interval": [2852, 2852],
            "sampled_mask": 0,
            "guest_frame_sequence": 2852,
        }
        capture = {
            "stage": "active-readiness", "token": "active_match",
            "sha256": digest, "binding": binding,
            "active_match_evidence": self.active_match_evidence(digest, ready=True),
            "capture_pause": {
                "status": "accepted-active-match",
                "pause_command": "FRAMEADVANCE_HELD",
                "pause_guest_frame_sequence": 2852,
                "pause_video_sequence": 2852,
                "guest_row_count_at_capture": 2852,
                "guest_rows_stable_during_capture": True,
                "frame_advance_command": None,
                "resume_ack_guest_frame_sequence": None,
                "resume_ack_sampled_mask": None,
                "resume_command": None,
                "held_neutral_frame_step": step,
            },
            "classification_pause": {
                "status": "accepted", "pause_command": "FRAMEADVANCE_HELD",
                "pause_confirmed_guest_frame_sequence": 2852,
                "pause_confirmed_video_sequence": 2852,
                "ocr_completed_guest_frame_sequence": 2852,
                "ocr_completed_video_sequence": 2852,
                "guest_rows_stable_during_ocr": True,
                "resume_command": None,
                "resume_ack_guest_frame_sequence": None,
                "resume_ack_sampled_mask": None,
                "held_neutral_frame_step": step,
            },
        }
        self.assertTrue(route.route_capture_pause_evidence_valid(capture, required=True))
        self.assertTrue(route.active_candidate_pause_evidence_valid(capture, required=True))
        capture["classification_pause"][
            "held_neutral_frame_step"]["guest_frame_sequence"] = 2853
        self.assertFalse(route.active_candidate_pause_evidence_valid(capture, required=True))

    def test_active_readiness_runtime_resumes_to_pause_lead_then_steps_only_remaining_rows(self):
        class Smoke:
            class SmokeBlocked(RuntimeError):
                stage = "input"

            @staticmethod
            def frontend_exited(_process):
                return False

        class Process:
            pass

        class Collector:
            process = Process()

        before, tick = self.synthetic_timer_roi_samples()
        before_mask, tick_mask = (route.active_timer_roi_mask_from_rgb(before),
                                  route.active_timer_roi_mask_from_rgb(tick))

        def run(pause_confirmed):
            origin = 100
            target = origin + route.ACTIVE_ROUND_READINESS_POLL_GUEST_ROWS
            pause_target = target - route.MAX_ROUTE_CAPTURE_PAUSE_TRANSITION_ROWS
            state = {"rows": [{"sequence": row, "sampled_mask": 0}
                              for row in range(1, origin + 1)],
                     "video": origin}
            frame_steps = []
            capture_calls = []
            baseline_digest = "1" * 64
            baseline = {
                "stage": "first-match", "token": "active_match",
                "capture_frontend_elapsed_ms": 100,
                "binding": {"guest_frame_sequence": origin,
                            "successful_video_interval": [origin, origin]},
                "classification_pause": {
                    "status": "accepted",
                    "pause_confirmed_guest_frame_sequence": origin},
                "round_readiness": {"timer_roi_mask": before_mask,
                                    "round_intro_present": True,
                                    "round_intro_graphic_present": False},
                "sha256": baseline_digest,
            }
            baseline["active_match_evidence"] = self.active_match_evidence(
                baseline_digest, ready=False)
            ready_digest = "2" * 64
            ready_capture = {
                "stage": "active-readiness", "token": "active_match",
                "capture_frontend_elapsed_ms": 95,
                "binding": {"guest_frame_sequence": target,
                            "successful_video_interval": [target, target]},
                "round_readiness": {"timer_roi_mask": tick_mask,
                                    "round_intro_present": False,
                                    "round_intro_graphic_present": False},
                "sha256": ready_digest,
            }
            ready_capture["active_match_evidence"] = self.active_match_evidence(
                ready_digest, ready=True)
            attempt = {"captures": [baseline], "ordered_checkpoints": []}

            def wait_rows(_smoke, _log, _process, _collector, requested, _deadline,
                          _audio_frame_log):
                self.assertEqual(requested, pause_target)
                state["rows"] = [{"sequence": row, "sampled_mask": 0}
                                  for row in range(1, requested + 1)]
                state["video"] = requested
                return state["rows"]

            def wait_pause(*_args):
                state["rows"] = [{"sequence": row, "sampled_mask": 0}
                                  for row in range(1, pause_confirmed + 1)]
                state["video"] = pause_confirmed
                return 500 + pause_confirmed, state["rows"]

            def step_one(_smoke, _keys, _collector, _log, _process, mask,
                         _deadline, _audio_frame_log):
                self.assertEqual(mask, 0)
                sequence = state["rows"][-1]["sequence"] + 1
                frame_steps.append(sequence)
                state["rows"].append({"sequence": sequence, "sampled_mask": 0})
                state["video"] += 1
                return state["rows"]

            def capture(*_args, **kwargs):
                capture_calls.append(kwargs.get("held_neutral_frame_step"))
                return ready_capture

            with mock.patch.object(route, "read_route_rows",
                                   side_effect=lambda *_args: state["rows"]), \
                 mock.patch.object(route, "send_frame_control_command") as send, \
                 mock.patch.object(route, "wait_rows", side_effect=wait_rows), \
                 mock.patch.object(route, "latest_successful_video_sequence",
                                   side_effect=lambda _collector: state["video"]), \
                 mock.patch.object(route, "wait_for_route_capture_pause",
                                   side_effect=wait_pause), \
                 mock.patch.object(route, "frame_step_mask_for_one_guest_frame",
                                   side_effect=step_one), \
                 mock.patch.object(route, "active_round_readiness_budget",
                                   return_value={"fits": True,
                                                 "required_guest_rows":
                                                     origin +
                                                     route.ACTIVE_ROUND_READINESS_POLL_GUEST_ROWS +
                                                     route.AUDIO_WINDOW_FRAMES +
                                                     route.MAX_ROUTE_CAPTURE_MINIMUM_HEADROOM}), \
                 mock.patch.object(route, "route_time_remaining", return_value=30.0):
                result = route.wait_for_active_round_readiness(
                    Smoke, object(), Collector(), Path("private-log"),
                    Path("captures"), Collector.process,
                    route.time.monotonic() + 60.0, None, baseline, object(),
                    capture, Path("screens"), attempt, audio_window=True)
            return result, attempt, frame_steps, capture_calls, send.call_count

        result, attempt, steps, captures, sends = run(451)
        self.assertEqual(result[1]["status"], "ready")
        self.assertEqual(result[1]["earliest_active_input_start_frame"],
                         result[1]["ready_guest_frame_sequence"] + 1)
        self.assertEqual(len(steps), 9)
        self.assertEqual(steps[0], 452)
        self.assertEqual(steps[-1], 460)
        self.assertTrue(route.active_round_held_frame_step_valid(captures[0]))
        self.assertEqual(attempt["ordered_checkpoints"], ["active_round_ready"])
        self.assertEqual(sends, 2)

        _result, _attempt, steps, captures, _sends = run(459)
        self.assertEqual(steps, [460])
        self.assertEqual(captures[0]["frame_advance_count"], 1)

        with self.assertRaises(route.QualificationError) as raised:
            run(460)
        self.assertEqual(raised.exception.reason,
                         "active-round-readiness-pause-late")

    def test_active_round_readiness_budget_fails_closed_with_guest_and_frontend_caps(self):
        captures = [{"capture_frontend_elapsed_ms": 599,
                     "capture_frontend_observer_warm": True}]
        budget = route.active_round_readiness_budget(
            3032, captures, audio_window=True,
            polls_remaining=route.MAX_ACTIVE_ROUND_READINESS_POLLS)
        self.assertEqual(budget["poll_guest_rows_reserved"], 360)
        self.assertEqual(budget["active_window_frames"], 120)
        self.assertEqual(budget["required_guest_rows"], 3522)
        self.assertEqual(budget["estimated_total_frontend_frames"], 3635)
        self.assertTrue(budget["fits"])
        self.assertLessEqual(budget["required_guest_rows"], route.MAX_GUEST_FRAMES)
        self.assertLessEqual(budget["estimated_total_frontend_frames"],
                             route.MAX_FRONTEND_FRAMES)
        self.assertIsNone(route.active_round_readiness_budget(
            3032, captures, audio_window=True,
            polls_remaining=route.MAX_ACTIVE_ROUND_READINESS_POLLS + 1))
        late = route.active_round_readiness_budget(
            3300, captures, audio_window=True,
            polls_remaining=route.MAX_ACTIVE_ROUND_READINESS_POLLS)
        self.assertIsNone(late)

    def test_active_round_readiness_poll_and_capture_bounds_are_fixed(self):
        self.assertEqual(route.ACTIVE_ROUND_READINESS_POLICY,
                         "active-hud-pixel-tick-no-intro-v5-360")
        self.assertEqual(route.ACTIVE_ROUND_READINESS_POLL_GUEST_ROWS, 360)
        self.assertEqual(route.MAX_ACTIVE_ROUND_READINESS_POLLS, 1)
        self.assertEqual(route.MAX_ACTIVE_ROUND_READINESS_GUEST_ROWS, 360)
        self.assertEqual(route.MAX_ROUTE_CAPTURES, 32)
        self.assertEqual(route.MAX_GUEST_FRAMES, 3600)
        self.assertEqual(route.MAX_FRONTEND_FRAMES, 3660)
        self.assertEqual(route.MAX_ROUTE_SECONDS, 180.0)

    def test_active_first_match_capture_skips_fallback_immediately(self):
        self.assertIsNone(route.first_match_fallback_target_guest_sequence(
            3030, 3030, audio_window=True, capture_attempts=1,
            active_match_accepted=True))

    def test_legacy_audio_first_match_fallback_schedule_is_rejected(self):
        p2 = {"stage": "p2-confirmed-character-selection",
              "token": "two_player_character_select",
              "binding": {"guest_frame_sequence": 1206}}
        immediate = {"stage": "first-match", "token": "active_match",
                     "binding": {"guest_frame_sequence": 3028}}
        self.assertIsNone(route.first_match_capture_plan(
            1206, 1206, audio_window=True))
        legacy_schedule = {
            "policy": route.FIRST_MATCH_CAPTURE_POLICY,
            "p2_confirmation_guest_sequence": 1206,
            "first_capture_target_guest_sequence": 3028,
            "fallback_neutral_guest_rows": 60,
            "max_capture_attempts": 2,
            "audio_window_frames": route.AUDIO_WINDOW_FRAMES,
            "first_required_guest_rows": 3416,
            "required_guest_rows": 3494,
            "frontend_budget": {}, "capture_attempts": [],
            "runtime_frontend_budget_checks": [],
        }
        self.assertFalse(route.first_match_capture_schedule_valid(
            legacy_schedule, [p2, immediate], audio_window=True))

    def test_frame_budget_observation_reports_guest_to_frontend_gap(self):
        self.assertEqual(route.route_frame_budget_observation(2803), {
            "guest_rows_completed": 2803,
            "frontend_frame_ceiling": 3660,
            "frontend_ceiling_minus_guest_rows": 857,
            "capture_frontend_elapsed_ms": None,
            "estimated_frontend_capture_frames": None,
        })
        self.assertEqual(route.route_frame_budget_observation(-1), {
            "guest_rows_completed": None,
            "frontend_frame_ceiling": 3660,
            "frontend_ceiling_minus_guest_rows": None,
            "capture_frontend_elapsed_ms": None,
            "estimated_frontend_capture_frames": None,
        })
        self.assertEqual(route.route_frame_budget_observation(
            2803, [{"capture_frontend_elapsed_ms": 526}]), {
                "guest_rows_completed": 2803,
                "frontend_frame_ceiling": 3660,
                "frontend_ceiling_minus_guest_rows": 857,
                "capture_frontend_elapsed_ms": 526,
                "estimated_frontend_capture_frames": 32,
            })

    def test_first_match_capture_policy_preserves_all_fixed_caps_and_inputs(self):
        self.assertEqual(route.FIRST_MATCH_CAPTURE_AFTER_P2_CONFIRM_GUEST_ROWS, 1822)
        self.assertEqual(route.FIRST_MATCH_FALLBACK_NEUTRAL_GUEST_ROWS, 60)
        self.assertEqual(route.MAX_FIRST_MATCH_CAPTURE_ATTEMPTS, 2)
        self.assertEqual(route.MAX_ROUTE_CAPTURES, 32)
        self.assertEqual(route.MAX_GUEST_FRAMES, 3600)
        self.assertEqual(route.MAX_FRONTEND_FRAMES, 3660)
        self.assertEqual(route.MAX_ROUTE_SECONDS, 180.0)
        self.assertEqual(route.ROUTE_MASKS,
                         tuple([0x20] * 8 + [0] + [0x40] + [0] * 30))

    def test_route_capture_pauses_before_fresh_screenshot_and_bounds_resume_ack(self):
        events = []
        rows = [{"sequence": frame, "sampled_mask": 0}
                for frame in range(1, 101)]

        class Process:
            _glueyneo_stdin_commands = True

        class Collector:
            log = Path("unused-log")
            process = Process()
            records = [{"event_kind": "V", "successful_video_sequence": 50}]

            @staticmethod
            def drain():
                events.append("drain")
                return []

            @staticmethod
            def expect_mask(mask):
                events.append(("expect", mask))

        class Keys:
            @staticmethod
            def set_mask(mask):
                events.append(("mask", mask))

        class Smoke:
            class SmokeBlocked(RuntimeError):
                stage = "input"

            @staticmethod
            def frontend_exited(_process):
                return False

            @staticmethod
            def _wait_for_paused_mvs_frontend(_collector, _process, _deadline):
                events.append("pause-ack")
                return 50

            @staticmethod
            def send_frontend_stdin_command(_process, command):
                events.append(command)
                return {"command": command,
                        "bytes_written": len((command + "\n").encode("ascii"))}

        def fake_capture(*_args, **kwargs):
            events.append("fresh-capture-and-classify")
            self.assertEqual(kwargs["paused_frame_video_sequence"], 50)
            self.assertEqual(kwargs["paused_frame_guest_sequence"], 100)
            return {
                "stage": "character-selection", "token": "unknown",
                "sha256": "a" * 64,
                "binding": {"sample_sequence_interval": [100, 100],
                            "successful_video_interval": [50, 50],
                            "sampled_mask": 0, "guest_frame_sequence": 100,
                            "exact_frame": "paused-during-route-capture"},
            }

        def fake_step(*args, **kwargs):
            events.append("neutral-frame-ack")
            events.append("FRAMEADVANCE")
            self.assertEqual(args[5], 0)
            return rows + [{"sequence": 101, "sampled_mask": 0}]

        with mock.patch.object(route, "read_route_rows", return_value=rows), \
             mock.patch.object(route, "take_capture", side_effect=fake_capture), \
             mock.patch.object(route, "wait_for_route_capture_pause",
                               return_value=(50, rows)) as pause_wait, \
             mock.patch.object(route, "frame_step_mask_for_one_guest_frame",
                               side_effect=fake_step), \
             mock.patch.object(route.time, "monotonic", return_value=10.0):
            capture = route.take_route_capture(
                Smoke, Collector(), Keys(), Path("unused-log"), Path("captures"),
                Collector.process, 0, "character-selection", 30.0)

        self.assertLess(events.index("PAUSE_TOGGLE"),
                        events.index("fresh-capture-and-classify"))
        self.assertLess(events.index("fresh-capture-and-classify"),
                        events.index("neutral-frame-ack"))
        self.assertEqual(events.count("FRAMEADVANCE"), 1)
        self.assertEqual(events.count("PAUSE_TOGGLE"), 2)
        pause_wait.assert_called_once()
        self.assertTrue(route.route_capture_pause_evidence_valid(
            capture, required=True))
        self.assertEqual(capture["capture_pause"], {
            "status": "resumed-after-capture", "pause_command": "PAUSE_TOGGLE",
            "pause_guest_frame_sequence": 100,
            "pause_video_sequence": 50,
            "guest_row_count_at_capture": 100,
            "guest_rows_stable_during_capture": True,
            "frame_advance_command": "FRAMEADVANCE",
            "resume_ack_guest_frame_sequence": 101,
            "resume_ack_sampled_mask": 0,
            "resume_command": "PAUSE_TOGGLE",
        })

    def test_route_capture_uses_reconciled_video_sequence_in_pause_evidence(self):
        rows = [{"sequence": frame, "sampled_mask": 0}
                for frame in range(1, 101)]

        class Process:
            _glueyneo_stdin_commands = True

        class Collector:
            log = Path("unused-log")
            process = Process()

            @staticmethod
            def drain():
                return []

            @staticmethod
            def expect_mask(_mask):
                return None

        class Smoke:
            class SmokeBlocked(RuntimeError):
                stage = "input"

            @staticmethod
            def frontend_exited(_process):
                return False

            @staticmethod
            def send_frontend_stdin_command(_process, command):
                return {"command": command,
                        "bytes_written": len((command + "\n").encode("ascii"))}

        class Keys:
            @staticmethod
            def set_mask(_mask):
                return None

        capture_binding = {
            "sample_sequence_interval": [100, 100],
            "successful_video_interval": [52, 52],
            "sampled_mask": 0, "guest_frame_sequence": 100,
            "exact_frame": "paused-during-route-capture",
        }
        with mock.patch.object(route, "read_route_rows", return_value=rows), \
             mock.patch.object(route, "latest_successful_video_sequence",
                               side_effect=[50, 52]), \
             mock.patch.object(route, "wait_for_route_capture_pause",
                               return_value=(50, rows)), \
             mock.patch.object(route, "take_capture", return_value={
                 "stage": "character-selection", "token": "unknown",
                 "binding": capture_binding}), \
             mock.patch.object(route, "frame_step_mask_for_one_guest_frame",
                               return_value=rows + [{
                                   "sequence": 101, "sampled_mask": 0}]) as step:
            capture = route.take_route_capture(
                Smoke, Collector(), Keys(), Path("unused-log"), Path("captures"),
                Collector.process, 0, "character-selection",
                route.time.monotonic() + 5.0)

        self.assertEqual(capture["capture_pause"]["pause_video_sequence"], 52)
        self.assertTrue(route.route_capture_pause_evidence_valid(
            capture, required=True))
        step.assert_called_once()

    def test_route_capture_can_ack_neutral_and_remain_paused_for_exact_input(self):
        events = []
        rows = [{"sequence": frame, "sampled_mask": 0}
                for frame in range(1, 101)]

        class Process:
            _glueyneo_stdin_commands = True

        class Collector:
            log = Path("unused-log")
            process = Process()
            records = [{"event_kind": "V", "successful_video_sequence": 50}]

            def drain(self):
                return []

            def expect_mask(self, _mask):
                pass

        class Keys:
            def set_mask(self, mask):
                events.append(("mask", mask))

        class Smoke:
            class SmokeBlocked(RuntimeError):
                stage = "input"

            @staticmethod
            def frontend_exited(_process):
                return False

            @staticmethod
            def send_frontend_stdin_command(_process, command):
                events.append(command)
                return {"command": command,
                        "bytes_written": len((command + "\n").encode("ascii"))}

        def step(*args, **_kwargs):
            self.assertEqual(args[5], 0)
            events.append("FRAMEADVANCE")
            events.append("neutral-frame-ack")
            return rows + [{"sequence": 101, "sampled_mask": 0}]

        with mock.patch.object(route, "read_route_rows", return_value=rows), \
             mock.patch.object(route, "take_capture", return_value={
                 "stage": "character-selection", "token": "character_select",
                 "sha256": "a" * 64,
                 "binding": {"sample_sequence_interval": [100, 100],
                             "successful_video_interval": [50, 50],
                             "sampled_mask": 0, "guest_frame_sequence": 100,
                             "exact_frame": "paused-during-route-capture"}}), \
             mock.patch.object(route, "wait_for_route_capture_pause",
                               return_value=(50, rows)), \
             mock.patch.object(route, "frame_step_mask_for_one_guest_frame",
                               side_effect=step):
            capture = route.take_route_capture(
                Smoke, Collector(), Keys(), Path("unused-log"), Path("captures"),
                Collector.process, 0, "character-selection",
                route.time.monotonic() + 5,
                keep_paused_after_capture=True)

        self.assertEqual(events.count("PAUSE_TOGGLE"), 1)
        self.assertEqual(events.count("FRAMEADVANCE"), 1)
        self.assertEqual(events.count("neutral-frame-ack"), 1)
        self.assertEqual(capture["capture_pause"]["status"],
                         "paused-after-capture-ack")
        self.assertIsNone(capture["capture_pause"]["resume_command"])
        self.assertTrue(route.route_capture_pause_evidence_valid(
            capture, required=True))

    def test_route_capture_fails_closed_if_guest_advances_during_capture_or_classification(self):
        rows = [{"sequence": frame, "sampled_mask": 0}
                for frame in range(1, 101)]
        advanced = rows + [{"sequence": 101, "sampled_mask": 0}]
        commands = []

        class Process:
            _glueyneo_stdin_commands = True

        class Collector:
            log = Path("unused-log")
            process = Process()
            records = [{"event_kind": "V", "successful_video_sequence": 50}]

            @staticmethod
            def drain():
                return []

            @staticmethod
            def expect_mask(_mask):
                return None

        class Keys:
            @staticmethod
            def set_mask(_mask):
                return None

        class Smoke:
            class SmokeBlocked(RuntimeError):
                stage = "input"

            @staticmethod
            def frontend_exited(_process):
                return False

            @staticmethod
            def send_frontend_stdin_command(_process, command):
                commands.append(command)
                return {"command": command,
                        "bytes_written": len((command + "\n").encode("ascii"))}

        capture = {
            "stage": "character-selection", "token": "unknown",
            "sha256": "c" * 64,
            "binding": {
                "sample_sequence_interval": [100, 100],
                "successful_video_interval": [50, 50],
                "sampled_mask": 0, "guest_frame_sequence": 100,
                "exact_frame": "paused-during-route-capture",
            },
        }
        with mock.patch.object(route, "read_route_rows",
                               side_effect=[rows, advanced]), \
             mock.patch.object(route, "take_capture", return_value=capture), \
             mock.patch.object(route, "wait_for_route_capture_pause",
                               return_value=(50, rows)), \
             mock.patch.object(route, "frame_step_mask_for_one_guest_frame") as step:
            with self.assertRaises(route.QualificationError) as raised:
                route.take_route_capture(
                    Smoke, Collector(), Keys(), Path("unused-log"), Path("captures"),
                    Collector.process, 0, "character-selection",
                    route.time.monotonic() + 30.0)

        self.assertEqual(raised.exception.stage, "schedule")
        self.assertEqual(raised.exception.reason,
                         "guest-frame-advanced-during-route-capture")
        self.assertEqual(commands, ["PAUSE_TOGGLE"])
        step.assert_not_called()

    def test_route_capture_reserves_pause_and_neutral_ack_headroom(self):
        rows = [{"sequence": frame, "sampled_mask": 0}
                for frame in range(1, route.MAX_GUEST_FRAMES - 8)]
        deadline = route.time.monotonic() + 30.0

        class Smoke:
            class SmokeBlocked(RuntimeError):
                stage = "input"

            @staticmethod
            def frontend_exited(_process):
                return False

        class Collector:
            log = Path("unused-log")
            process = object()
            records = [{"event_kind": "V", "successful_video_sequence": 50}]

            @staticmethod
            def drain():
                return []

        class Keys:
            def set_mask(self, _mask):
                raise AssertionError("must refuse before input posting")

        with mock.patch.object(route, "read_route_rows", return_value=rows), \
             mock.patch.object(route, "send_frame_control_command") as command, \
             mock.patch.object(route, "take_capture") as screenshot:
            with self.assertRaises(route.QualificationError) as raised:
                route.take_route_capture(
                    Smoke, Collector(), Keys(), Path("unused-log"), Path("captures"),
                    Collector.process, 0, "character-selection", deadline)
        self.assertEqual(raised.exception.stage, "frames")
        self.assertEqual(raised.exception.reason, "guest-frame-ceiling-exceeded")
        command.assert_not_called()
        screenshot.assert_not_called()

    def test_accepted_active_match_capture_remains_paused_for_fixed_schedule(self):
        rows = [{"sequence": frame, "sampled_mask": 0}
                for frame in range(1, 101)]
        commands = []

        class Process:
            _glueyneo_stdin_commands = True

        class Collector:
            log = Path("unused-log")
            process = Process()
            records = [{"event_kind": "V", "successful_video_sequence": 50}]

            @staticmethod
            def drain():
                return []

            @staticmethod
            def expect_mask(_mask):
                return None

        class Keys:
            @staticmethod
            def set_mask(_mask):
                return None

        class Smoke:
            class SmokeBlocked(RuntimeError):
                stage = "input"

            @staticmethod
            def frontend_exited(_process):
                return False

            @staticmethod
            def send_frontend_stdin_command(_process, command):
                commands.append(command)
                return {"command": command,
                        "bytes_written": len((command + "\n").encode("ascii"))}

        image_digest = "b" * 64
        active = {
            "stage": "first-match", "token": "active_match",
            "sha256": image_digest,
            "binding": {
                "sample_sequence_interval": [100, 100],
                "successful_video_interval": [50, 50],
                "sampled_mask": 0, "guest_frame_sequence": 100,
                "exact_frame": "paused-during-route-capture",
            },
            "active_match_evidence": route.active_match_capture_evidence(
                image_digest, self.synthetic_timer_roi_masks()[0], True),
        }
        with mock.patch.object(route, "read_route_rows", return_value=rows), \
             mock.patch.object(route, "take_capture", return_value=active), \
             mock.patch.object(route, "wait_for_route_capture_pause",
                               return_value=(50, rows)), \
             mock.patch.object(route, "frame_step_mask_for_one_guest_frame") as step, \
             mock.patch.object(route.time, "monotonic", return_value=10.0):
            capture = route.take_route_capture(
                Smoke, Collector(), Keys(), Path("unused-log"), Path("captures"),
                Collector.process, 0, "first-match", 30.0,
                active_observer=object())
        self.assertEqual(commands, ["PAUSE_TOGGLE"])
        step.assert_not_called()
        self.assertEqual(capture["capture_pause"]["status"],
                         "accepted-active-match")
        self.assertEqual(capture["classification_pause"]["status"], "accepted")
        self.assertTrue(route.route_capture_pause_evidence_valid(
            capture, required=True))
        self.assertTrue(route.active_candidate_pause_evidence_valid(
            capture, required=True))

    def test_route_pause_wait_stops_before_capture_when_guest_watchdog_overruns(self):
        rows = [{"sequence": frame, "sampled_mask": 0}
                for frame in range(1, route.MAX_GUEST_FRAMES + 2)]

        class Smoke:
            class SmokeBlocked(RuntimeError):
                stage = "input"

            @staticmethod
            def frontend_exited(_process):
                return False

        class Collector:
            @staticmethod
            def drain():
                return []

            records = [{"event_kind": "V", "successful_video_sequence": 50}]

        with mock.patch.object(route, "read_route_rows", return_value=rows):
            with self.assertRaises(route.QualificationError) as raised:
                route.wait_for_route_capture_pause(
                    Smoke, Collector(), Path("unused-log"), object(),
                    route.time.monotonic() + 5.0, 50,
                    route.MAX_GUEST_FRAMES - 9)
        self.assertEqual(raised.exception.stage, "frames")
        self.assertEqual(raised.exception.reason, "guest-frame-ceiling-exceeded")

    def test_route_pause_wait_requires_both_video_and_guest_rows_to_stabilize(self):
        clock = [0.0]

        class Smoke:
            class SmokeBlocked(RuntimeError):
                stage = "input"

            @staticmethod
            def frontend_exited(_process):
                return False

        class Collector:
            records = [{"event_kind": "V", "successful_video_sequence": 50}]

            @staticmethod
            def drain():
                return []

        def observed_rows(_smoke, _log, _audio_frame_log):
            progressed = min(int(clock[0] / 0.04), 3)
            count = 100 + progressed
            return [{"sequence": frame, "sampled_mask": 0}
                    for frame in range(1, count + 1)]

        def advance_clock(_seconds):
            clock[0] += 0.02

        with mock.patch.object(route, "read_route_rows", side_effect=observed_rows), \
             mock.patch.object(route.time, "monotonic", side_effect=lambda: clock[0]), \
             mock.patch.object(route.time, "sleep", side_effect=advance_clock):
            video_sequence, rows = route.wait_for_route_capture_pause(
                Smoke, Collector(), Path("unused-log"), object(), 5.0, 50, 100)
        self.assertEqual(video_sequence, 50)
        self.assertEqual(rows[-1]["sequence"], 103)
        self.assertGreaterEqual(clock[0], 0.35)

    def test_active_right_ack_counts_sampled_rows_after_initial_neutral_gap(self):
        class Collector:
            def expect_mask(self, mask):
                self.mask = mask

            def drain(self):
                return []

        class Keys:
            def set_mask(self, mask):
                self.mask = mask

        class Smoke:
            class SmokeBlocked(RuntimeError):
                stage = "input"

        before = [{"sequence": 100, "sampled_mask": 0}]
        rows = before + [{"sequence": 101, "sampled_mask": 0}] + [
            {"sequence": frame, "sampled_mask": 0x20}
            for frame in range(102, 110)]

        def observe_until(_smoke, _log, _process, _collector, target, _deadline,
                          _audio_frame_log):
            return rows[:target]

        with mock.patch.object(route, "read_route_rows", return_value=before), \
             mock.patch.object(route, "wait_rows", side_effect=observe_until):
            result = route.set_mask_for_frames(
                Smoke, Keys(), Collector(), Path("unused"), object(), 0x20, 8, 10.0,
                acknowledge_first_sample=True)
        self.assertEqual([row["sampled_mask"] for row in result[1:]],
                         [0] + [0x20] * 8)
        first_right = next(index for index, row in enumerate(result)
                           if row["sampled_mask"] == 0x20)
        self.assertEqual([row["sequence"] for row in
                          result[first_right:first_right + 8]],
                         list(range(102, 110)))

        overrun = rows + [{"sequence": 110, "sampled_mask": 0x20}]

        def observe_with_extra_right(_smoke, _log, _process, _collector, target,
                                     _deadline, _audio_frame_log):
            if target == len(rows):
                return overrun
            return overrun[:target]

        with mock.patch.object(route, "read_route_rows", return_value=before), \
             mock.patch.object(route, "wait_rows", side_effect=observe_with_extra_right):
            with self.assertRaises(route.QualificationError):
                route.set_mask_for_frames(
                    Smoke, Keys(), Collector(), Path("unused"), object(), 0x20, 8,
                    10.0, acknowledge_first_sample=True)

        all_neutral = before + [
            {"sequence": frame, "sampled_mask": 0}
            for frame in range(101, 101 + route.MAX_SELECTOR_NEUTRAL_LAG_FRAMES + 1)]

        def observe_neutral_only(_smoke, _log, _process, _collector, target,
                                 _deadline, _audio_frame_log):
            return all_neutral[:target]

        with mock.patch.object(route, "read_route_rows", return_value=before), \
             mock.patch.object(route, "wait_rows", side_effect=observe_neutral_only):
            with self.assertRaises(route.QualificationError) as raised:
                route.set_mask_for_frames(
                    Smoke, Keys(), Collector(), Path("unused"), object(), 0x20, 8,
                    10.0, acknowledge_first_sample=True)
        self.assertEqual(raised.exception.reason, "active-input-mask-not-sampled")

    def test_active_input_event_contract_binds_exact_sampled_press_and_release_frames(self):
        events = route.active_input_event_evidence(700)
        self.assertEqual(events, [
            {"event": "right_hold", "mask": 0x20, "frames": 8,
             "guest_frame_start": 700, "guest_frame_end": 707},
            {"event": "neutral_after_right", "mask": 0, "frames": 1,
             "guest_frame_start": 708, "guest_frame_end": 708},
            {"event": "a_press", "mask": 0x40, "frames": 1,
             "guest_frame_start": 709, "guest_frame_end": 709},
            {"event": "neutral_release", "mask": 0, "frames": 30,
             "guest_frame_start": 710, "guest_frame_end": 739},
        ])

        manifest = route.load_manifest(self.write_manifest(), self.output)
        receipt_path, receipt = self.make_receipt(manifest)
        receipt["active_input_events"][2]["guest_frame_start"] += 1
        receipt_path.write_text(json.dumps(receipt), encoding="utf-8")
        receipt_path.chmod(0o600)
        with self.assertRaises(route.QualificationError):
            route.validate_receipt(manifest, self.output)

    def test_active_input_control_uses_reconciled_capture_video_sequence(self):
        after_capture = {
            "stage": "active-match-after-exchange", "token": "active_match",
            "binding": {
                "exact_frame": "paused-after-fixed-active-input",
                "guest_frame_sequence": 3432,
                "sample_sequence_interval": [3432, 3432],
                "successful_video_interval": [3432, 3432],
            },
        }

        evidence = route.active_input_control_evidence(
            pause_guest_frame=3392,
            pause_video_sequence=3430,
            frame_count=40,
            capture_guest_frame=3432,
            after_capture=after_capture,
            audio_variant=None,
        )

        self.assertEqual(evidence["paused_capture_video_sequence"], 3432)
        self.assertEqual(evidence["paused_capture_guest_frame_sequence"], 3432)
        self.assertEqual(evidence["capture_command"], "SCREENSHOT")

        after_capture["binding"]["successful_video_interval"] = [3431, 3432]
        with self.assertRaises(route.QualificationError) as raised:
            route.active_input_control_evidence(
                pause_guest_frame=3392,
                pause_video_sequence=3430,
                frame_count=40,
                capture_guest_frame=3432,
                after_capture=after_capture,
                audio_variant=None,
            )
        self.assertEqual(raised.exception.reason,
                         "active-capture-binding-invalid")

    def test_live_route_downgrades_invalid_receipt_before_reporting_success(self):
        attempt = {"status": "pass"}
        validator_error = route.QualificationError(
            "receipt", "private-route-receipt-did-not-pass-contract")
        with mock.patch.object(route, "validate_receipt_record",
                               side_effect=validator_error) as validate:
            route.self_validate_route_attempt({}, self.output, attempt)

        validate.assert_called_once_with({}, self.output, attempt)
        self.assertEqual(attempt, {
            "status": "fail",
            "failure": {
                "stage": "receipt",
                "reason": "private-route-receipt-did-not-pass-contract",
            },
        })

        failed_attempt = {"status": "fail"}
        with mock.patch.object(route, "validate_receipt_record") as validate:
            route.self_validate_route_attempt({}, self.output, failed_attempt)
        validate.assert_not_called()

    def test_route_receipt_keeps_guest_sample_and_video_sequence_domains_separate(self):
        manifest = route.load_manifest(self.write_manifest(), self.output)
        receipt_path, receipt = self.make_receipt(manifest)
        self.assertEqual(route.validate_receipt(manifest, self.output)["status"], "pass")
        self.assertEqual(route.validate_receipt_record(
            manifest, self.output,
            json.loads(receipt_path.read_text(encoding="utf-8")))["status"], "pass")

        # A screenshot requested after a one-frame release can begin on that
        # same guest sample while its video interval stays in the other domain.
        receipt["captures"][4]["binding"]["sample_sequence_interval"] = [
            receipt["selector_inputs"][11]["guest_frame_end"]] * 2
        receipt["captures"][4]["binding"]["guest_frame_sequence"] = (
            receipt["selector_inputs"][11]["guest_frame_end"])
        receipt["captures"][4]["capture_pause"]["pause_guest_frame_sequence"] = (
            receipt["selector_inputs"][11]["guest_frame_end"])
        receipt["captures"][4]["capture_pause"]["guest_row_count_at_capture"] = (
            receipt["selector_inputs"][11]["guest_frame_end"])
        receipt["captures"][4]["capture_pause"][
            "resume_ack_guest_frame_sequence"] = (
                receipt["selector_inputs"][11]["guest_frame_end"] + 1)
        p2_sequence = receipt["captures"][4]["binding"]["guest_frame_sequence"]
        first_match_plan = route.first_match_capture_plan(
            p2_sequence, p2_sequence, audio_window=False)
        receipt["first_match_capture_schedule"][
            "p2_confirmation_guest_sequence"] = p2_sequence
        receipt["first_match_capture_schedule"][
            "first_capture_target_guest_sequence"] = (
                first_match_plan["first_capture_target_guest_sequence"])
        receipt["first_match_capture_schedule"]["first_required_guest_rows"] = (
            first_match_plan["first_required_guest_rows"])
        receipt["first_match_capture_schedule"]["required_guest_rows"] = (
            first_match_plan["required_guest_rows"])
        receipt["first_match_capture_schedule"]["frontend_budget"] = (
            route.first_match_frontend_budgets(
                first_match_plan, receipt["captures"][:5]))
        receipt_path.write_text(json.dumps(receipt), encoding="utf-8")
        receipt_path.chmod(0o600)
        self.assertEqual(route.validate_receipt(manifest, self.output)["status"], "pass")

        receipt["captures"][5]["binding"]["sample_sequence_interval"] = [140, 141]
        receipt_path.write_text(json.dumps(receipt), encoding="utf-8")
        receipt_path.chmod(0o600)
        with self.assertRaises(route.QualificationError):
            route.validate_receipt(manifest, self.output)

        receipt["captures"][5]["binding"]["sample_sequence_interval"] = [40, 41]
        receipt["startup_ready"]["sample_sequence"] = 108
        receipt_path.write_text(json.dumps(receipt), encoding="utf-8")
        receipt_path.chmod(0o600)
        with self.assertRaises(route.QualificationError):
            route.validate_receipt(manifest, self.output)

        receipt["active_input_events"] = route.active_input_event_evidence(43)
        receipt["active_input_events"][3]["frames"] = 29
        receipt_path.write_text(json.dumps(receipt), encoding="utf-8")
        receipt_path.chmod(0o600)
        with self.assertRaises(route.QualificationError):
            route.validate_receipt(manifest, self.output)

        receipt["active_input_events"] = route.active_input_event_evidence(43)
        receipt["active_input_control"]["frame_advance_count"] = 39
        receipt_path.write_text(json.dumps(receipt), encoding="utf-8")
        receipt_path.chmod(0o600)
        with self.assertRaises(route.QualificationError):
            route.validate_receipt(manifest, self.output)

        receipt["active_input_control"]["frame_advance_count"] = len(route.ROUTE_MASKS)
        receipt["active_input_control"]["pause_confirmed_guest_frame"] = 41
        receipt_path.write_text(json.dumps(receipt), encoding="utf-8")
        receipt_path.chmod(0o600)
        with self.assertRaises(route.QualificationError):
            route.validate_receipt(manifest, self.output)

        receipt["active_input_control"]["pause_confirmed_guest_frame"] = 42
        receipt["active_input_control"]["paused_capture_video_sequence"] = 82
        receipt_path.write_text(json.dumps(receipt), encoding="utf-8")
        receipt_path.chmod(0o600)
        with self.assertRaises(route.QualificationError):
            route.validate_receipt(manifest, self.output)

        receipt["active_input_control"]["paused_capture_video_sequence"] = 83
        receipt["active_input_control"]["paused_capture_guest_frame_sequence"] = 81
        receipt_path.write_text(json.dumps(receipt), encoding="utf-8")
        receipt_path.chmod(0o600)
        with self.assertRaises(route.QualificationError):
            route.validate_receipt(manifest, self.output)

        # A video sequence that only sorts after the guest-sample interval
        # must still fail if it precedes the active-match video interval.
        receipt["active_input_control"]["paused_capture_video_sequence"] = 82
        receipt["active_input_control"]["paused_capture_guest_frame_sequence"] = 82
        receipt["captures"][6]["binding"]["guest_frame_sequence"] = 82
        receipt["captures"][6]["binding"]["sample_sequence_interval"] = [82, 82]
        receipt["captures"][6]["binding"]["successful_video_interval"] = [82, 82]
        receipt_path.write_text(json.dumps(receipt), encoding="utf-8")
        receipt_path.chmod(0o600)
        with self.assertRaises(route.QualificationError):
            route.validate_receipt(manifest, self.output)

    def test_route_receipt_requires_pause_guard_for_each_running_capture(self):
        manifest = route.load_manifest(self.write_manifest(), self.output)
        _path, receipt = self.make_receipt(manifest)
        self.assertEqual(route.validate_receipt_record(
            manifest, self.output, receipt)["status"], "pass")

        without_guard = copy.deepcopy(receipt)
        del without_guard["captures"][0]["capture_pause"]
        with self.assertRaises(route.QualificationError):
            route.validate_receipt_record(manifest, self.output, without_guard)

        unacknowledged = copy.deepcopy(receipt)
        unacknowledged["captures"][2]["capture_pause"][
            "resume_ack_guest_frame_sequence"] += 1
        with self.assertRaises(route.QualificationError):
            route.validate_receipt_record(manifest, self.output, unacknowledged)

    def test_startup_ready_wait_uses_the_in_memory_bios_event_only(self):
        invocation = "d" * 32
        event = {"event_kind": "R", "sample_sequence": 533,
                 "sampled_mask": 0, "successful_video_sequence": 533,
                 "executed_cycles": 108_000_000, "invocation_id": invocation}

        class Process:
            returncode = None

        class Collector:
            invocation_id = invocation

            def drain(self):
                return [event]

        class Smoke:
            class SmokeBlocked(RuntimeError):
                stage = "observations"

            @staticmethod
            def frontend_exited(_process):
                return False

        rows = [{"sequence": 533, "sampled_mask": 0}]
        with mock.patch.object(route, "read_route_rows", return_value=rows), \
             mock.patch.object(route.time, "monotonic", return_value=10.0):
            ready, observed_rows = route.wait_for_mvs_startup_ready(
                Smoke, Path("unused"), Process(), Collector(), 20.0)
        self.assertEqual(ready["successful_video_sequence"], 533)
        self.assertEqual(observed_rows, rows)

        class ExitedSmoke(Smoke):
            @staticmethod
            def frontend_exited(_process):
                return True

        with mock.patch.object(route.time, "monotonic", return_value=10.0), \
             self.assertRaises(route.QualificationError) as raised:
            route.wait_for_mvs_startup_ready(
                ExitedSmoke, Path("unused"), Process(), Collector(), 20.0)
        self.assertEqual(raised.exception.reason, "startup-ready-state-not-reached")

    def test_capture_uses_only_remaining_global_route_time(self):
        work = self.temp_root / "capture-timeout-work"
        captures = work / "captures"
        captures.mkdir(parents=True, mode=0o700)
        stored = captures / "frame.png"
        stored.write_bytes(b"synthetic frame")
        observed = {}

        class Smoke:
            class SmokeBlocked(RuntimeError):
                stage = "video"

            @staticmethod
            def request_active_scene_screenshot(
                    collector, directory, mask, timeout, post_transition):
                observed["timeout"] = timeout
                return stored, {"sequence": 1,
                                "capture_sha256": hashlib.sha256(
                                    b"synthetic frame").hexdigest()}

        class Keys:
            @staticmethod
            def post_key(key, down):
                return None

        with mock.patch.object(route.time, "monotonic", return_value=10.0), \
             mock.patch.object(route, "classify_capture",
                               return_value=("title", "synthetic")):
            capture = route.take_capture(
                Smoke, object(), Keys(), captures, 0, "synthetic-capture", 11.5)
        self.assertEqual(observed["timeout"], 1.5)
        self.assertEqual(capture["token"], "title")

    def test_capture_pairs_fit_32_file_budget_by_removing_verified_originals(self):
        work = self.temp_root / "capture-pair-budget-work"
        captures = work / "captures"
        captures.mkdir(parents=True, mode=0o700)
        prior = self.temp_root / "prior-receipt" / "capture.png"
        prior.parent.mkdir(mode=0o700)
        prior.write_bytes(b"preserved prior evidence")
        observed = {"index": 0}

        class Smoke:
            class SmokeBlocked(RuntimeError):
                stage = "video"

            @staticmethod
            def request_active_scene_screenshot(
                    collector, directory, mask, timeout, post_transition):
                index = observed["index"]
                observed["index"] += 1
                payload = f"complete synthetic PNG {index}".encode()
                original = directory / f"frontend-{index}.png"
                stored = directory / f"active-capture-{index}.png"
                original.write_bytes(payload)
                stored.write_bytes(payload)
                return stored, {"capture_sha256": hashlib.sha256(payload).hexdigest()}

        class Keys:
            @staticmethod
            def post_key(key, down):
                return None

        with mock.patch.object(route.time, "monotonic", return_value=10.0), \
             mock.patch.object(route, "classify_capture", return_value=("unknown", "")):
            for index in range(route.MAX_ROUTE_CAPTURES):
                try:
                    capture = route.take_capture(
                        Smoke, object(), Keys(), captures, 0, "synthetic-capture", 30.0)
                except route.QualificationError as error:
                    self.fail(f"verified capture pair consumed two budget files: {error.reason}")
                self.assertEqual(capture["token"], "unknown")
                self.assertTrue((captures / f"active-capture-{index}.png").is_file())
                self.assertFalse((captures / f"frontend-{index}.png").exists())
                self.assertEqual(len(list(captures.iterdir())), index + 1)
        self.assertEqual(prior.read_bytes(), b"preserved prior evidence")

    def test_capture_copy_mismatch_retains_both_files_and_fails_safely(self):
        work = self.temp_root / "capture-copy-mismatch-work"
        captures = work / "captures"
        captures.mkdir(parents=True, mode=0o700)
        original = captures / "frontend-original.png"
        stored = captures / "active-capture-copy.png"

        class Smoke:
            class SmokeBlocked(RuntimeError):
                stage = "video"

            @staticmethod
            def request_active_scene_screenshot(
                    collector, directory, mask, timeout, post_transition):
                original.write_bytes(b"complete original")
                stored.write_bytes(b"truncated copy")
                return stored, {"capture_sha256": hashlib.sha256(
                    b"truncated copy").hexdigest()}

        with mock.patch.object(route.time, "monotonic", return_value=10.0):
            with self.assertRaises(route.QualificationError) as raised:
                route.take_capture(Smoke, object(), object(), captures, 0,
                                   "synthetic-capture", 30.0)
        self.assertEqual(raised.exception.stage, "video")
        self.assertEqual(raised.exception.reason, "capture-copy-verification-failed")
        self.assertEqual(original.read_bytes(), b"complete original")
        self.assertEqual(stored.read_bytes(), b"truncated copy")

    def _take_shared_capture(self, captures, shared, smoke):
        class Keys:
            @staticmethod
            def post_key(key, down):
                return None

        try:
            with mock.patch.object(route.time, "monotonic", return_value=10.0), \
                 mock.patch.object(route, "classify_capture",
                                   return_value=("unknown", "")):
                return route.take_capture(
                    smoke, object(), Keys(), captures, 0, "synthetic-capture", 30.0,
                    screenshot_directory=shared), None
        except (TypeError, route.QualificationError) as error:
            return None, error

    def test_take_capture_uses_shared_screenshot_directory_and_preserves_unrelated_files(self):
        work = self.temp_root / "shared-screenshot-copy-work"
        captures = work / "captures"
        shared = self.shared_screenshot_directory
        captures.mkdir(parents=True, mode=0o700)
        unrelated = shared / "owner-note.txt"
        unrelated.write_bytes(b"preserve unrelated file")
        payload = b"complete synthetic PNG bytes"

        class Smoke:
            class SmokeBlocked(RuntimeError):
                stage = "video"

            @staticmethod
            def request_active_scene_screenshot(
                    collector, directory, mask, timeout, post_transition):
                if directory != shared:
                    raise AssertionError("screenshot helper must receive the configured shared directory")
                original = directory / "retroarch-capture.png"
                stored = directory / "active-capture-snapshot.png"
                original.write_bytes(payload)
                stored.write_bytes(payload)
                return stored, {"capture_sha256": hashlib.sha256(payload).hexdigest()}

        capture, error = self._take_shared_capture(captures, shared, Smoke)
        self.assertIsNone(error, "capture must support the manifest-bound shared directory")
        self.assertEqual(capture["token"], "unknown")
        child_files = list(captures.glob("*.png"))
        self.assertEqual(len(child_files), 1)
        self.assertEqual(child_files[0].read_bytes(), payload)
        self.assertEqual(list(shared.glob("*.png")), [])
        self.assertEqual(unrelated.read_bytes(), b"preserve unrelated file")

    def test_shared_screenshot_rejects_stale_png_without_deleting_it(self):
        work = self.temp_root / "shared-screenshot-stale-work"
        captures = work / "captures"
        shared = self.output / "shared-screenshots-stale"
        captures.mkdir(parents=True, mode=0o700)
        shared.mkdir(parents=True, mode=0o700)
        stale = shared / "stale.png"
        stale.write_bytes(b"prior private evidence")

        class Smoke:
            class SmokeBlocked(RuntimeError):
                stage = "video"

            request_active_scene_screenshot = mock.Mock(
                side_effect=SmokeBlocked("video", "must not request a new capture"))

        capture, error = self._take_shared_capture(captures, shared, Smoke)
        self.assertIsNone(capture)
        self.assertIsInstance(error, route.QualificationError)
        self.assertEqual(error.reason, "shared-screenshot-directory-not-fresh")
        self.assertEqual(stale.read_bytes(), b"prior private evidence")
        Smoke.request_active_scene_screenshot.assert_not_called()

    def test_shared_screenshot_requires_one_new_capture(self):
        work = self.temp_root / "shared-screenshot-duplicate-work"
        captures = work / "captures"
        shared = self.output / "shared-screenshots-duplicate"
        captures.mkdir(parents=True, mode=0o700)
        shared.mkdir(parents=True, mode=0o700)

        class Smoke:
            class SmokeBlocked(RuntimeError):
                stage = "video"

            @staticmethod
            def request_active_scene_screenshot(
                    collector, directory, mask, timeout, post_transition):
                payload = b"duplicate screenshot"
                (directory / "first.png").write_bytes(payload)
                (directory / "second.png").write_bytes(payload)
                stored = directory / "active-capture-snapshot.png"
                stored.write_bytes(payload)
                return stored, {"capture_sha256": hashlib.sha256(payload).hexdigest()}

        capture, error = self._take_shared_capture(captures, shared, Smoke)
        self.assertIsNone(capture)
        self.assertIsInstance(error, route.QualificationError)
        self.assertEqual(error.reason, "shared-screenshot-capture-count-invalid")
        self.assertEqual(len(list(shared.glob("*.png"))), 3)
        self.assertEqual(list(captures.iterdir()), [])

    def test_shared_screenshot_fails_when_no_producer_capture_appears(self):
        work = self.temp_root / "shared-screenshot-missing-work"
        captures = work / "captures"
        shared = self.output / "shared-screenshots-missing"
        captures.mkdir(parents=True, mode=0o700)
        shared.mkdir(parents=True, mode=0o700)

        class Smoke:
            class SmokeBlocked(RuntimeError):
                stage = "video"

            @staticmethod
            def request_active_scene_screenshot(
                    collector, directory, mask, timeout, post_transition):
                stored = directory / "active-capture-snapshot.png"
                stored.write_bytes(b"helper snapshot without a producer capture")
                return stored, {"capture_sha256": hashlib.sha256(
                    stored.read_bytes()).hexdigest()}

        capture, error = self._take_shared_capture(captures, shared, Smoke)
        self.assertIsNone(capture)
        self.assertIsInstance(error, route.QualificationError)
        self.assertEqual(error.reason, "shared-screenshot-capture-count-invalid")
        self.assertTrue((shared / "active-capture-snapshot.png").is_file())
        self.assertEqual(list(captures.iterdir()), [])

    def test_shared_screenshot_copy_mismatch_retains_source_and_copy(self):
        work = self.temp_root / "shared-screenshot-mismatch-work"
        captures = work / "captures"
        shared = self.output / "shared-screenshots-mismatch"
        captures.mkdir(parents=True, mode=0o700)
        shared.mkdir(parents=True, mode=0o700)
        payload = b"complete source screenshot"

        class Smoke:
            class SmokeBlocked(RuntimeError):
                stage = "video"

            @staticmethod
            def request_active_scene_screenshot(
                    collector, directory, mask, timeout, post_transition):
                original = directory / "retroarch-capture.png"
                stored = directory / "active-capture-snapshot.png"
                original.write_bytes(payload)
                stored.write_bytes(payload)
                return stored, {"capture_sha256": hashlib.sha256(payload).hexdigest()}

        def bad_copy(path, _payload):
            path.write_bytes(b"truncated destination copy")

        with mock.patch.object(route, "write_private_bytes_noreplace", side_effect=bad_copy):
            capture, error = self._take_shared_capture(captures, shared, Smoke)
        self.assertIsNone(capture)
        self.assertIsInstance(error, route.QualificationError)
        self.assertEqual(error.reason, "shared-screenshot-copy-verification-failed")
        self.assertEqual((shared / "retroarch-capture.png").read_bytes(), payload)
        self.assertEqual((shared / "active-capture-snapshot.png").read_bytes(), payload)
        self.assertEqual(len(list(captures.glob("*.png"))), 1)

    def test_capture_failure_retains_private_frontend_cause(self):
        work = self.temp_root / "capture-failure-work"
        captures = work / "captures"
        captures.mkdir(parents=True, mode=0o700)

        class SmokeBlocked(RuntimeError):
            def __init__(self, stage, detail):
                super().__init__(detail)
                self.stage = stage

        class Smoke:
            pass

        Smoke.SmokeBlocked = SmokeBlocked
        Smoke.request_active_scene_screenshot = mock.Mock(
            side_effect=SmokeBlocked("video", "synthetic screenshot timeout"))
        with mock.patch.object(route.time, "monotonic", return_value=10.0):
            with self.assertRaises(route.QualificationError) as raised:
                route.take_capture(Smoke, object(), object(), captures, 0,
                                   "synthetic-capture", 30.0)
        self.assertEqual(raised.exception.stage, "video")
        self.assertEqual(raised.exception.reason,
                         "frontend-capture-failed: synthetic screenshot timeout")

    def test_capture_ocr_timeout_is_capped_to_remaining_global_route_time(self):
        result = mock.Mock(returncode=0, stdout="title|synthetic title")
        with mock.patch.object(route.time, "monotonic", return_value=1.0), \
             mock.patch.object(route.subprocess, "run", return_value=result) as run:
            token, _recognized = route.classify_capture(self.game, 4.0)
        self.assertEqual(token, "title")
        self.assertEqual(run.call_args.kwargs["timeout"], 3.0)

    def test_capture_classifier_uses_the_live_persistent_observer_when_supplied(self):
        sample = bytes(route.LB2_TITLE_SAMPLE_WIDTH *
                       route.LB2_TITLE_SAMPLE_HEIGHT * 3)
        reply = "sample|" + base64.b64encode(sample).decode("ascii") + "|last blade ii"
        observer = mock.Mock()
        observer.classify_scene_capture.return_value = reply
        with mock.patch.object(route.subprocess, "run") as one_shot:
            token, text = route.classify_capture(
                self.game, 20.0, "startup-title", observer=observer)
        self.assertEqual((token, text), ("title", "last blade ii"))
        observer.classify_scene_capture.assert_called_once_with(
            self.game, 20.0, "startup-title")
        one_shot.assert_not_called()

    def test_persistent_observer_scene_operation_is_bounded_and_returns_classifier_input(self):
        observer = object.__new__(route.ActiveHUDObserver)
        observer.process = None
        observer.warm = False
        sample = bytes(route.LB2_TITLE_SAMPLE_WIDTH *
                       route.LB2_TITLE_SAMPLE_HEIGHT * 3)
        reply = "sample|" + base64.b64encode(sample).decode("ascii") + "|last blade ii"
        with mock.patch.object(observer, "_exchange", return_value=reply) as exchange:
            returned = observer.classify_scene_capture(
                self.game, 20.0, "startup-title")
        self.assertEqual(returned, reply)
        command, deadline = exchange.call_args.args
        self.assertTrue(command.startswith("C\t"))
        self.assertTrue(command.endswith(str(self.game.resolve())))
        self.assertEqual(deadline, 20.0)

        observer_source = route.ACTIVE_HUD_OBSERVER_SWIFT
        self.assertIn('operation == "C"', observer_source)
        self.assertIn("classifyScene(image)", observer_source)

    def test_persistent_observer_rejects_unbounded_or_unknown_scene_reply(self):
        observer = object.__new__(route.ActiveHUDObserver)
        observer.process = None
        observer.warm = False
        with mock.patch.object(observer, "_exchange", return_value="E"):
            with self.assertRaises(route.QualificationError) as raised:
                observer.classify_scene_capture(self.game, 20.0, "startup-title")
        self.assertEqual(raised.exception.reason,
                         "active-hud-observer-response-invalid")

    def test_tutorial_reference_binds_how_to_play_token_to_pixels(self):
        width = height = 64

        def frame(color, pattern=False):
            pixels = bytearray(width * height * 3)
            for y in range(height):
                for x in range(width):
                    if pattern and (x + y) % 2:
                        value = (245, 35, 210)
                    else:
                        value = color
                    offset = (y * width + x) * 3
                    pixels[offset:offset + 3] = bytes(value)
            return (width, height, 3, bytes(pixels))

        reference = route.tutorial_visual_reference_feature(
            frame((80, 120, 160)))
        self.assertIsNotNone(reference)
        scene_sample = bytes(route.LB2_TITLE_SAMPLE_WIDTH *
                             route.LB2_TITLE_SAMPLE_HEIGHT * 3)
        line = "sample|" + base64.b64encode(scene_sample).decode("ascii") + "|"

        positive = route.tutorial_visual_reference_feature(
            frame((90, 130, 170)))
        self.assertTrue(route.tutorial_visual_reference_matches(positive, reference))
        self.assertEqual(
            route.classify_capture_reply(
                line, "how-to-play", self.game, reference, positive)[0],
            "how_to_play")

        controls = {
            "title": frame((230, 130, 30)),
            "selector": frame((20, 210, 80)),
            "attract": frame((30, 30, 210), pattern=True),
            "blank": frame((0, 0, 0)),
        }
        for label, image in controls.items():
            with self.subTest(label=label):
                feature = route.tutorial_visual_reference_feature(image)
                self.assertFalse(route.tutorial_visual_reference_matches(
                    feature, reference))
                self.assertEqual(route.classify_capture_reply(
                    line, "how-to-play", self.game, reference, feature)[0],
                    "unknown")

        attract_line = ("sample|" + base64.b64encode(scene_sample).decode("ascii") +
                        "|attract mode")
        self.assertEqual(route.classify_capture_reply(
            attract_line, "how-to-play", self.game, reference, reference)[0],
            "unknown")

    def test_title_visual_classifier_accepts_lb2_logo_and_rejects_attract_and_black(self):
        width, height = route.LB2_TITLE_SAMPLE_WIDTH, route.LB2_TITLE_SAMPLE_HEIGHT

        def frame(color):
            return bytearray(color * (width * height))

        def paint(image, left, top, right, bottom, color):
            for y in range(top, bottom):
                for x in range(left, right):
                    offset = (y * width + x) * 3
                    image[offset:offset + 3] = bytes(color)

        def paint_cursor_markers(image, *, p1=True, p2=True, swapped=False, y_shift=0):
            p1_box = (42, 10 + y_shift, 47, 14 + y_shift) if swapped else (
                17, 8 + y_shift, 22, 13 + y_shift)
            p2_box = (17, 8 + y_shift, 22, 13 + y_shift) if swapped else (
                42, 10 + y_shift, 47, 14 + y_shift)
            if p1:
                paint(image, *p1_box, (25, 70, 230))
            if p2:
                paint(image, *p2_box, (230, 35, 35))

        def classify_result(image, recognized_text="", stage=None):
            encoded = base64.b64encode(image).decode("ascii")
            result = mock.Mock(returncode=0,
                               stdout="sample|" + encoded + "|" + recognized_text)
            with mock.patch.object(route.time, "monotonic", return_value=1.0), \
                 mock.patch.object(route.subprocess, "run", return_value=result):
                return route.classify_capture(self.game, 20.0, stage)

        def classify(image, recognized_text="", stage=None):
            return classify_result(image, recognized_text, stage)[0]

        title = frame((80, 80, 80))
        paint(title, 4, 3, 19, 27, (240, 150, 40))
        paint(title, 23, 2, 38, 28, (40, 80, 240))
        paint(title, 42, 4, 60, 26, (240, 200, 40))
        paint(title, 27, 0, 34, 3, (160, 40, 240))
        paint(title, 5, 35, 30, 40, (25, 70, 230))
        paint(title, 34, 42, 58, 48, (25, 190, 220))

        # The title-like colors are deliberately present in this demo control:
        # recognized attract text must veto a logo-color match.
        attract = frame((72, 72, 72))
        paint(attract, 4, 3, 19, 27, (240, 150, 40))
        paint(attract, 23, 2, 38, 28, (40, 80, 240))
        paint(attract, 42, 4, 60, 26, (240, 200, 40))
        paint(attract, 27, 0, 34, 3, (160, 40, 240))
        paint_cursor_markers(attract)
        paint(attract, 8, 37, 22, 51, (240, 240, 240))
        black = frame((0, 0, 0))
        selection = frame((70, 70, 70))
        paint(selection, 4, 3, 19, 27, (240, 150, 40))
        paint(selection, 23, 2, 38, 28, (40, 80, 240))
        paint(selection, 42, 4, 60, 26, (240, 200, 40))
        paint(selection, 27, 0, 34, 3, (160, 40, 240))
        paint(selection, 8, 37, 22, 51, (240, 240, 240))
        paint_cursor_markers(selection)
        p1_only = frame((70, 70, 70))
        paint(p1_only, 8, 37, 22, 51, (240, 240, 240))
        paint_cursor_markers(p1_only, p2=False)
        p2_only = frame((70, 70, 70))
        paint(p2_only, 8, 37, 22, 51, (240, 240, 240))
        paint_cursor_markers(p2_only, p1=False)
        swapped = frame((70, 70, 70))
        paint(swapped, 8, 37, 22, 51, (240, 240, 240))
        paint_cursor_markers(swapped, swapped=True)
        shifted = frame((70, 70, 70))
        paint(shifted, 8, 37, 22, 51, (240, 240, 240))
        paint_cursor_markers(shifted, y_shift=15)
        scattered = frame((70, 70, 70))
        paint(scattered, 8, 37, 22, 51, (240, 240, 240))
        for x, y in ((15, 5), (18, 10), (21, 15)):
            paint(scattered, x, y, x + 1, y + 1, (25, 70, 230))
        for x, y in ((41, 4), (44, 9), (47, 14), (49, 19)):
            paint(scattered, x, y, x + 1, y + 1, (230, 35, 35))
        tutorial = frame((70, 70, 70))
        paint(tutorial, 4, 3, 19, 27, (240, 150, 40))
        paint(tutorial, 23, 2, 38, 28, (40, 80, 240))
        paint(tutorial, 42, 4, 60, 26, (240, 200, 40))
        paint(tutorial, 27, 0, 34, 3, (160, 40, 240))
        paint(tutorial, 8, 36, 22, 41, (240, 240, 240))
        paint_cursor_markers(tutorial)

        self.assertEqual(classify(title, stage="startup-title"), "title")
        self.assertEqual(classify(attract, "attract demo", "how-to-play"),
                         "unknown")
        self.assertEqual(classify(black), "unknown")
        self.assertEqual(classify(selection, "select", "character-selection"),
                         "character_select")
        self.assertEqual(classify(selection,
                                  "n history shadow plaver select p2 player start",
                                  "two-player-character-selection"),
                         "two_player_character_select")
        self.assertEqual(classify_result(
            selection, "n history shadow plaver select p2 player start",
            "two-player-character-selection")[2],
            route.selector_cursor_evidence(self.digest(self.game)))
        self.assertEqual(classify(shifted,
                                  "n history shadow plaver select p2 player start",
                                  "two-player-character-selection"),
                         "two_player_character_select")
        self.assertEqual(classify(scattered,
                                  "n history shadow plaver select p2 player start",
                                  "two-player-character-selection"), "unknown")
        self.assertEqual(classify(p1_only, "player select p1 kaede",
                                  "two-player-character-selection"),
                         "unknown")
        self.assertEqual(classify(p2_only, "player select p2",
                                  "two-player-character-selection"), "unknown")
        self.assertEqual(classify(swapped, "player select p2",
                                  "two-player-character-selection"), "unknown")
        self.assertEqual(classify(selection,
                                  "attract player select p2",
                                  "two-player-character-selection"), "unknown")
        self.assertEqual(classify(selection, "select speed or power mode",
                                  "p2-confirmed-character-selection"),
                         "ability_prompt_interstitial")
        self.assertEqual(classify(selection, "select speed or power mode", "first-match"),
                         "ability_prompt_interstitial")
        self.assertEqual(classify(tutorial,
                                  "how to play player select p2",
                                  "two-player-character-selection"), "how_to_play")
        self.assertEqual(classify(selection, stage="character-selection"),
                         "character_select")
        self.assertEqual(classify(selection), "unknown")
        self.assertEqual(classify(selection, "how to play", "character-selection"),
                         "how_to_play")
        self.assertEqual(classify(tutorial, stage="how-to-play"), "how_to_play")
        self.assertEqual(classify(tutorial, stage="character-selection"), "unknown")
        self.assertEqual(classify(tutorial, stage="active-match"), "unknown")
        self.assertEqual(route.classify_capture_text("How To Play Select"), "how_to_play")
        self.assertEqual(route.classify_capture_text("Player Select"), "character_select")
        self.assertEqual(route.classify_capture_text("Select your fighter"), "unknown")
        self.assertEqual(route.classify_capture_text("Select Speed or Power Mode"),
                         "ability_prompt_interstitial")

    def test_active_match_classifier_requires_both_name_crops_timer_and_hud_bars(self):
        width, height = route.LB2_ACTIVE_SAMPLE_WIDTH, route.LB2_ACTIVE_SAMPLE_HEIGHT
        hud = bytearray((8, 8, 8) * (width * height))

        def paint(left, top, right, bottom, color):
            for y in range(top, bottom):
                for x in range(left, right):
                    offset = (y * width + x) * 3
                    hud[offset:offset + 3] = bytes(color)

        paint(4, 12, 58, 15, (220, 210, 35))
        paint(70, 12, 124, 15, (220, 210, 35))
        paint(56, 9, 60, 13, (235, 235, 235))
        self.assertTrue(route.active_hud_pixel_signature_match(bytes(hud)))
        self.assertTrue(route.active_match_texts_match("kaede", "moriya", "60"))
        self.assertFalse(route.active_match_texts_match("kaede", "", "60"))
        self.assertFalse(route.active_match_texts_match("kaede", "moriya", ""))

        no_bars = bytearray((8, 8, 8) * (width * height))
        for y in range(9, 13):
            for x in range(56, 60):
                offset = (y * width + x) * 3
                no_bars[offset:offset + 3] = b"\xeb\xeb\xeb"
        self.assertFalse(route.active_hud_pixel_signature_match(bytes(no_bars)))

        no_timer = bytearray(hud)
        for y in range(height):
            for x in range(50, 78):
                offset = (y * width + x) * 3
                no_timer[offset:offset + 3] = b"\x08\x08\x08"
        self.assertTrue(route.active_health_bars_match(bytes(no_timer)))
        self.assertFalse(route.active_timer_marker_match(bytes(no_timer)))
        self.assertFalse(route.active_hud_pixel_signature_match(bytes(no_timer)))

        left_only_bars = bytearray(hud)
        for y in range(height):
            for x in range(68, width):
                offset = (y * width + x) * 3
                left_only_bars[offset:offset + 3] = b"\x08\x08\x08"
        self.assertFalse(route.active_hud_pixel_signature_match(bytes(left_only_bars)))

    def test_active_match_ocr_uses_upscaled_in_memory_name_and_timer_crops(self):
        swift_source = route.ACTIVE_HUD_OBSERVER_SWIFT
        self.assertEqual(swift_source.count("VNRecognizeTextRequest()"), 2)
        self.assertIn("width: imageWidth * 0.45", swift_source)
        self.assertIn("width: imageWidth * 0.20", swift_source)
        self.assertIn("resized(leftCrop, 6)", swift_source)
        self.assertIn("resized(rightCrop, 6)", swift_source)
        self.assertIn("resized(timerCrop, 8)", swift_source)
        self.assertIn("resized(introCrop, 2)", swift_source)
        self.assertIn('value.contains("fight")', swift_source)
        self.assertIn('(roundIntroPresent ? "1" : "0")', swift_source)
        self.assertNotIn('operation == "R"', swift_source)
        self.assertNotIn("regionOfInterest", swift_source)
        self.assertIn('operation == "C"', swift_source)

    def test_active_observer_binds_intro_token_and_timer_pixels_in_single_ocr_pass(self):
        observer = object.__new__(route.ActiveHUDObserver)
        observer.process = None
        observer.warm = False
        sample, _tick = self.synthetic_timer_roi_samples()
        sample_reply = "S|" + base64.b64encode(sample).decode("ascii")
        with mock.patch.object(
                observer, "_exchange",
                side_effect=[sample_reply, "O|1|1|1|0"]) as exchange:
            result = observer.classify(self.game, 20.0)
        self.assertEqual(result[0], "active_match")
        self.assertEqual(result[2], route.active_match_capture_evidence(
            route.sha256_file(self.game, route.MAX_CAPTURE_BYTES)[0],
            route.active_timer_roi_mask_from_rgb(sample), False))
        commands = [call.args[0] for call in exchange.call_args_list]
        self.assertTrue(commands[0].startswith("S\t"))
        self.assertTrue(commands[1].startswith("O\t"))
        self.assertTrue(commands[0].endswith(str(self.game.resolve())))
        self.assertTrue(commands[1].endswith(str(self.game.resolve())))
        self.assertEqual([call.args[1] for call in exchange.call_args_list],
                         [20.0, 20.0])
        for intro_token, expected_intro in (("O|1|1|1|1", True),
                                             ("O|1|1|1|0", False)):
            with mock.patch.object(observer, "_exchange",
                                   side_effect=[sample_reply, intro_token]):
                result = observer.classify(self.game, 20.0)
            self.assertEqual(result[2]["round_intro_present"], expected_intro)
        for malformed in ("O|1|1|1|maybe", "O|1|1|1|0|private"):
            with self.subTest(reply=malformed), \
                 mock.patch.object(observer, "_exchange",
                                   side_effect=[sample_reply, malformed]):
                self.assertEqual(observer.classify(self.game, 20.0)[0], "unknown")

    def test_active_hud_observer_runs_ocr_only_after_pixel_candidate(self):
        width, height = route.LB2_ACTIVE_SAMPLE_WIDTH, route.LB2_ACTIVE_SAMPLE_HEIGHT
        hud = bytearray((8, 8, 8) * (width * height))
        for y in range(12, 15):
            for x in list(range(4, 58)) + list(range(70, 124)):
                offset = (y * width + x) * 3
                hud[offset:offset + 3] = b"\xdc\xd2\x23"
        for y in range(9, 13):
            for x in range(56, 60):
                offset = (y * width + x) * 3
                hud[offset:offset + 3] = b"\xeb\xeb\xeb"
        payload = base64.b64encode(hud).decode("ascii")

        def observer_result(sample, ocr="O|1|1|1|0", on_candidate=None):
            observer = object.__new__(route.ActiveHUDObserver)
            observer.process = None
            replies = ["S|" + base64.b64encode(sample).decode("ascii")]
            if ocr is not None:
                replies.append(ocr)
            events = []

            def exchange(command, _deadline):
                if command.startswith("O\t"):
                    events.append("ocr")
                return replies.pop(0)

            callback = None
            if on_candidate is not None:
                def callback():
                    events.append("pause")
                    on_candidate()

            with mock.patch.object(observer, "_exchange", side_effect=exchange) as exchanged:
                result = observer.classify(
                    self.game, 20.0, on_pixel_candidate=callback)
            exchanged.events = events
            return result, exchanged

        paused_state = {"guest_rows": 9}
        positive, exchange = observer_result(
            bytes(hud), on_candidate=lambda: paused_state.update(paused=True))
        self.assertEqual(positive[0], "active_match")
        self.assertIsNotNone(positive[2])
        self.assertEqual(exchange.call_count, 2)
        self.assertEqual(exchange.events, ["pause", "ocr"])
        self.assertTrue(paused_state["paused"])

        no_timer = bytearray(hud)
        for y in range(height):
            for x in range(50, 78):
                offset = (y * width + x) * 3
                no_timer[offset:offset + 3] = b"\x08\x08\x08"
        negative, exchange = observer_result(bytes(no_timer), ocr=None)
        self.assertEqual(negative[0], "unknown")
        self.assertEqual(exchange.call_count, 1)
        self.assertEqual(exchange.events, [])

        wrong_name, exchange = observer_result(bytes(hud), ocr="O|1|0|1|0")
        self.assertEqual(wrong_name[0], "unknown")
        self.assertEqual(exchange.call_count, 2)

    def test_active_candidate_pause_freezes_ocr_and_resumes_rejection_with_one_neutral_row(self):
        state = {"guest_frame_sequence": 120, "successful_video_sequence": 220,
                 "sampled_mask": 0, "paused": False}
        order = []

        class Observer:
            def classify(_self, _path, _deadline, *, on_pixel_candidate=None):
                order.append("pixel-candidate")
                on_pixel_candidate()
                order.append("ocr-start")
                frozen = (state["guest_frame_sequence"],
                         state["successful_video_sequence"])
                order.append("ocr-rejected")
                self.assertEqual(frozen, (state["guest_frame_sequence"],
                                          state["successful_video_sequence"]))
                return "unknown", ""

        def pause_candidate():
            state["paused"] = True
            order.append("paused")
            return {"guest_frame_sequence": state["guest_frame_sequence"],
                    "successful_video_sequence": state["successful_video_sequence"],
                    "guest_row_count": state["guest_frame_sequence"]}

        def current_position():
            return {"guest_frame_sequence": state["guest_frame_sequence"],
                    "successful_video_sequence": state["successful_video_sequence"]}

        def resume_after_rejection(_pause_state):
            self.assertTrue(state["paused"])
            state["paused"] = False
            state["guest_frame_sequence"] += 1
            state["successful_video_sequence"] += 1
            order.append("neutral-resume-row")
            return {"guest_frame_sequence": state["guest_frame_sequence"],
                    "sampled_mask": state["sampled_mask"]}

        classification, evidence = route.classify_active_capture_with_pause(
            Observer(), self.game, 20.0, pause_candidate=pause_candidate,
            current_position=current_position,
            resume_after_rejection=resume_after_rejection)
        self.assertEqual(classification[0], "unknown")
        self.assertEqual(evidence["status"], "rejected")
        self.assertTrue(evidence["guest_rows_stable_during_ocr"])
        self.assertEqual(evidence["resume_ack_guest_frame_sequence"], 121)
        self.assertEqual(evidence["resume_ack_sampled_mask"], 0)
        self.assertEqual(order, ["pixel-candidate", "paused", "ocr-start",
                                 "ocr-rejected", "neutral-resume-row"])

        accepted_state = {"guest_frame_sequence": 200,
                          "successful_video_sequence": 300, "paused": False}

        class AcceptedObserver:
            def classify(_self, _path, _deadline, *, on_pixel_candidate=None):
                on_pixel_candidate()
                return "active_match", "Kaede Moriya", {}

        def accept_pause():
            accepted_state["paused"] = True
            return {"guest_frame_sequence": accepted_state["guest_frame_sequence"],
                    "successful_video_sequence": accepted_state[
                        "successful_video_sequence"],
                    "guest_row_count": accepted_state["guest_frame_sequence"]}

        def accepted_position():
            return {"guest_frame_sequence": accepted_state["guest_frame_sequence"],
                    "successful_video_sequence": accepted_state[
                        "successful_video_sequence"]}

        def unexpected_resume(_pause_state):
            self.fail("accepted active candidate must stay paused")

        accepted, accepted_evidence = route.classify_active_capture_with_pause(
            AcceptedObserver(), self.game, 20.0, pause_candidate=accept_pause,
            current_position=accepted_position,
            resume_after_rejection=unexpected_resume)
        self.assertEqual(accepted[0], "active_match")
        self.assertEqual(accepted_evidence["status"], "accepted")
        self.assertTrue(accepted_state["paused"])
        self.assertIsNone(accepted_evidence["resume_command"])

    def test_audio_window_steps_exactly_120_rows_and_never_issues_a_121st(self):
        masks = route.audio_active_input_masks("action")
        initial_count = route.MAX_GUEST_FRAMES - route.AUDIO_WINDOW_FRAMES
        rows = [{"sequence": index, "sampled_mask": 0}
                for index in range(1, initial_count + 1)]
        trace = []

        class Process:
            _glueyneo_stdin_commands = True

        class Collector:
            def __init__(self):
                self.records = [{"event_kind": "V",
                                 "successful_video_sequence": initial_count,
                                 "sampled_mask": 0}]

            def expect_mask(self, mask):
                self.expected = mask

            def drain(self):
                return []

        class Keys:
            def set_mask(self, mask):
                trace.append(("mask", mask))

        class Smoke:
            class SmokeBlocked(RuntimeError):
                stage = "input"

            @staticmethod
            def frontend_exited(_process):
                return False

            @staticmethod
            def send_frontend_stdin_command(_process, command):
                trace.append(("command", command))
                return {"command": command,
                        "bytes_written": len((command + "\n").encode("ascii"))}

            @staticmethod
            def _wait_for_paused_mvs_frontend(_collector, _process, _deadline):
                raise AssertionError("accepted active candidate must remain paused")

            @staticmethod
            def frontend_exited(_process):
                return False

        def read_rows(_smoke, _log, _reader):
            return list(rows)

        def wait_for_one(_smoke, _log, _process, collector, target,
                         _deadline, _reader):
            if target != len(rows) + 1:
                raise AssertionError("each frame advance must wait for one row")
            if trace[-2] != ("mask", masks[len(rows) - initial_count]):
                raise AssertionError("mask sequence drifted from the 120-frame contract")
            rows.append({"sequence": rows[-1]["sequence"] + 1,
                         "sampled_mask": trace[-2][1]})
            if rows[-1]["sequence"] % 4 == 0:
                collector.records.append({
                    "event_kind": "V",
                    "successful_video_sequence": rows[-1]["sequence"],
                    "sampled_mask": rows[-1]["sampled_mask"]})
            return list(rows)

        collector = Collector()
        held_step = {
            "origin_guest_frame_sequence": initial_count -
                route.ACTIVE_ROUND_READINESS_POLL_GUEST_ROWS,
            "pause_target_guest_frame_sequence": initial_count -
                route.MAX_ROUTE_CAPTURE_PAUSE_TRANSITION_ROWS,
            "pause_confirmed_guest_frame_sequence": initial_count - 2,
            "guest_frame_sequence": initial_count,
            "frame_advance_command": "FRAMEADVANCE",
            "frame_advance_count": 2,
            "first_guest_frame_sequence": initial_count - 1,
            "last_guest_frame_sequence": initial_count,
        }
        pause = {"status": "accepted", "pause_command": "FRAMEADVANCE_HELD",
                 "pause_confirmed_guest_frame_sequence": initial_count,
                 "pause_confirmed_video_sequence": initial_count,
                 "guest_rows_stable_during_ocr": True,
                 "held_neutral_frame_step": held_step}
        with mock.patch.object(route, "read_route_rows", side_effect=read_rows), \
             mock.patch.object(route, "wait_rows", side_effect=wait_for_one):
            observed, start_index, paused_sequence, _paused_video = (
                route.run_frame_stepped_active_schedule(
                    Smoke, Keys(), collector, Path("unused"), Process(),
                    route.time.monotonic() + 20.0,
                    masks=masks[:len(route.ROUTE_MASKS)],
                    initial_pause_evidence=pause))

            self.assertEqual(len(observed), initial_count + len(route.ROUTE_MASKS))
            self.assertEqual(paused_sequence, initial_count)
            # The paused frame-40 screenshot is a host-side observation.
            screenshot_guest_count = len(rows)
            self.assertEqual(len(rows), screenshot_guest_count)
            for mask in masks[len(route.ROUTE_MASKS):]:
                route.frame_step_mask_for_one_guest_frame(
                    Smoke, Keys(), collector, Path("unused"), Process(), mask,
                    route.time.monotonic() + 20.0)
            self.assertEqual(rows[-1]["sequence"], route.MAX_GUEST_FRAMES)
            self.assertEqual([row["sampled_mask"]
                              for row in rows[initial_count:]], list(masks))
            self.assertEqual(sum(item == ("command", "FRAMEADVANCE")
                                 for item in trace), 120)
            self.assertEqual(sum(item == ("command", "PAUSE_TOGGLE")
                                 for item in trace), 0)
            with self.assertRaises(route.QualificationError) as raised:
                route.frame_step_mask_for_one_guest_frame(
                    Smoke, Keys(), collector, Path("unused"), Process(), 0,
                    route.time.monotonic() + 20.0)
            self.assertEqual(raised.exception.stage, "frames")
            self.assertEqual(sum(item == ("command", "FRAMEADVANCE")
                                 for item in trace), 120)

    def test_audio_recording_finalizes_at_row_120_without_advancing_the_guest(self):
        finalize = getattr(route, "finalize_paused_audio_recording", None)
        self.assertTrue(callable(finalize),
                        "paused callback recording must be finalized before WAV parsing")
        rows = [{"sequence": sequence, "sampled_mask": 0, "audio_frames": 812}
                for sequence in range(1, 121)]
        trace = []

        class Process:
            returncode = None

            def poll(self):
                return self.returncode

        process = Process()

        class Keys:
            def set_mask(self, mask):
                trace.append(("mask", mask))

        class Collector:
            records = [{"event_kind": "V", "successful_video_sequence": 120,
                        "sampled_mask": 0}]

        class Smoke:
            class SmokeBlocked(RuntimeError):
                stage = "audio-capture"

            @staticmethod
            def send_frontend_stdin_command(child, command):
                trace.append(("command", command))
                child.returncode = 0
                return {"bytes_written": len((command + "\n").encode("ascii"))}

            @staticmethod
            def reap_frontend(child, timeout):
                trace.append(("reap", timeout <= 8.0))
                return child.returncode

            @staticmethod
            def frontend_exited(child):
                return child.poll() is not None

        with mock.patch.object(route, "read_route_rows", return_value=list(rows)):
            evidence = finalize(
                Smoke, Keys(), Collector(), Path("private-log"), process,
                None, 120, route.time.monotonic() + 20.0)
        self.assertEqual(trace, [("mask", 0), ("command", "QUIT"),
                                 ("reap", True)])
        self.assertEqual(evidence, {
            "guest_frame_sequence": 120, "guest_row_count": 120,
            "frontend_exit_code": 0, "shutdown_command": "QUIT",
            "guest_rows_unchanged": True,
        })

        bad_rows = list(rows)
        bad_rows[-1] = dict(bad_rows[-1], sampled_mask=0x20)
        with mock.patch.object(route, "read_route_rows", return_value=bad_rows):
            with self.assertRaises(route.QualificationError):
                finalize(Smoke, Keys(), Collector(), Path("private-log"),
                         Process(), None, 120, route.time.monotonic() + 20.0)

        changed_process = Process()
        with mock.patch.object(route, "read_route_rows",
                                side_effect=[list(rows), list(rows) + [{
                                    "sequence": 121, "sampled_mask": 0,
                                    "audio_frames": 812}]]):
            with self.assertRaises(route.QualificationError) as raised:
                finalize(Smoke, Keys(), Collector(), Path("private-log"),
                         changed_process, None, 120,
                         route.time.monotonic() + 20.0)
        self.assertEqual(raised.exception.reason,
                         "guest-frame-advanced-during-recording-finalization")

    def test_route_receipt_requires_capture_bound_active_hud_evidence(self):
        manifest = route.load_manifest(self.write_manifest(), self.output)
        receipt_path, receipt = self.make_receipt(manifest)
        receipt["captures"][5]["active_match_evidence"]["right_player_name"] = "Kaede"
        receipt_path.write_text(json.dumps(receipt), encoding="utf-8")
        receipt_path.chmod(0o600)
        with self.assertRaises(route.QualificationError):
            route.validate_receipt(manifest, self.output)

    def test_selection_footer_distinguishes_player_select_from_tutorial_palette(self):
        width, height = route.LB2_TITLE_SAMPLE_WIDTH, route.LB2_TITLE_SAMPLE_HEIGHT
        image = bytearray((80, 80, 80) * (width * height))

        def paint(left, top, right, bottom, color):
            for y in range(top, bottom):
                for x in range(left, right):
                    offset = (y * width + x) * 3
                    image[offset:offset + 3] = bytes(color)

        paint(4, 3, 19, 27, (240, 150, 40))
        paint(23, 2, 38, 28, (40, 80, 240))
        paint(42, 4, 60, 26, (240, 200, 40))
        paint(27, 0, 34, 3, (160, 40, 240))
        paint(8, 37, 22, 51, (240, 240, 240))
        encoded = base64.b64encode(image).decode("ascii")
        result = mock.Mock(returncode=0,
                           stdout="sample|" + encoded + "|select")
        with mock.patch.object(route.time, "monotonic", return_value=1.0), \
             mock.patch.object(route.subprocess, "run", return_value=result):
            token, _recognized = route.classify_capture(
                self.game, 20.0, "character-selection")
        self.assertEqual(token, "character_select")

    def test_frame_poll_stops_at_global_route_deadline(self):
        class Smoke:
            @staticmethod
            def frontend_exited(_process):
                return False

        collector = mock.Mock()
        with mock.patch.object(route.time, "monotonic", return_value=5.0):
            with self.assertRaises(route.QualificationError) as raised:
                route.wait_rows(Smoke, Path("unused"), object(), collector, 1, 5.0)
        self.assertEqual(raised.exception.stage, "timeout")
        collector.drain.assert_not_called()

    def _run_startup_title_poll_failure(self, *, clock_values, frontend_exited,
                                        startup_exception=None):
        manifest = route.load_manifest(self.write_manifest(), self.output)
        work = self.output / "work-startup-poll"
        captures = work / "captures"
        captures.mkdir(parents=True, mode=0o700)
        work.chmod(0o700)
        prepared = {
            "invocation": "c" * 32, "work": work, "captures": captures,
            "executable": self.temp_root / "RetroArch",
            "core": self.core, "game": self.game,
            "config": self.temp_root / "frontend.cfg",
            "game_sha256": manifest["game_zip"]["sha256"],
            "bios_sha256": manifest["bios_zip"]["sha256"],
            "ordinary_core_sha256": manifest["core"]["sha256"],
            "core_sha256": manifest["observed_core"]["sha256"],
            "witness_sha256": manifest["witness"]["sha256"],
            "route_tool_sha256": manifest["route_tool"]["sha256"],
            "visual_reference_sha256": manifest["visual_reference"]["sha256"],
            "info_sha256": "a" * 64, "comparison_sha256": "b" * 64,
            "config_sha256": "c" * 64,
        }

        class Process:
            pid = 4321
            returncode = 23 if frontend_exited else None

            def poll(self):
                return self.returncode

        class Sink:
            def __init__(self, _stream):
                self.writer = object()

            def __enter__(self):
                return self

            def __exit__(self, *_args):
                return False

            def close_writer(self):
                return None

            def check(self):
                return None

        class Collector:
            def __init__(self, *_args):
                self.log_guard = None
                self.invocation_id = "c" * 32

            def expect_mask(self, _mask):
                return None

            def drain(self):
                return []

        class Keys:
            def __init__(self, _process):
                pass

            def __enter__(self):
                return self

            def __exit__(self, *_args):
                return False

            def release_all(self):
                return None

        exit_check = mock.Mock(return_value=frontend_exited)
        class Smoke:
            class SmokeBlocked(RuntimeError):
                stage = "preflight"

            BoundedFrontendLog = Sink
            BoundedFrontendStdout = Sink
            MVSObservationCollector = Collector
            HeldMVSKeys = Keys
            preflight_keyboard_posting = staticmethod(lambda *_args, **_kwargs: None)
            refuse_stacked_launch = staticmethod(lambda: None)
            running_retroarch_pids = staticmethod(lambda: {4321})
            _read_owned_process_start = staticmethod(lambda _pid: "synthetic-start")
            focus_owned_frontend = staticmethod(lambda _process: None)
            frontend_exited = staticmethod(exit_check)
            kill_launched_group = staticmethod(lambda _process: None)
            reap_frontend = staticmethod(lambda _process, _timeout: None)
            parse_frontend_audio_frames = staticmethod(
                lambda _log: [{"sampled_mask": 0}])

        process = Process()
        capture = mock.Mock(return_value={"token": "unknown"})
        sleep = mock.Mock(side_effect=AssertionError(
            "startup title loop did not check its bound before sleeping"))
        startup_wait = (mock.patch.object(
            route, "wait_for_mvs_startup_ready", side_effect=startup_exception)
            if startup_exception is not None else mock.patch.object(
                route, "wait_for_mvs_startup_ready",
                wraps=route.wait_for_mvs_startup_ready))
        with startup_wait, \
             mock.patch.object(route.sys, "platform", "darwin"), \
             mock.patch.object(route, "prepare_invocation", return_value=prepared), \
             mock.patch.object(route.subprocess, "Popen", return_value=process), \
             mock.patch.object(route, "wait_rows", return_value=[{"sampled_mask": 0}]), \
             mock.patch.object(route, "take_capture", capture), \
             mock.patch.object(route.time, "monotonic", side_effect=clock_values), \
             mock.patch.object(route.time, "sleep", sleep):
            outcome = route.run_route(manifest, self.output, Smoke)

        receipt_path = self.output / route.RECEIPT_NAME
        self.assertTrue(receipt_path.is_file())
        receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
        return outcome, receipt, capture, sleep, exit_check

    def test_startup_title_poll_honors_global_deadline_and_writes_terminal_receipt(self):
        outcome, receipt, capture, sleep, _exit_check = self._run_startup_title_poll_failure(
            clock_values=[100.0, 281.0], frontend_exited=False)

        self.assertEqual(outcome["status"], "fail")
        self.assertEqual(outcome["failure"]["stage"], "timeout")
        self.assertEqual(receipt["failure"]["reason"], "fixed-route-deadline-exceeded")
        self.assertEqual(receipt["fixed_target"]["guest_frame_ceiling"], 3600)
        capture.assert_not_called()
        sleep.assert_not_called()

    def test_startup_title_poll_stops_when_frontend_exits_and_writes_terminal_receipt(self):
        outcome, receipt, capture, sleep, exit_check = self._run_startup_title_poll_failure(
            clock_values=[100.0, 101.0], frontend_exited=True)

        self.assertEqual(outcome["status"], "fail")
        self.assertEqual(outcome["failure"], {
            "stage": "selector", "reason": "startup-ready-state-not-reached",
            "frontend_exit_code": 23,
        })
        self.assertEqual(receipt["failure"]["stage"], "selector")
        self.assertEqual(receipt["fixed_target"]["guest_frame_ceiling"], 3600)
        capture.assert_not_called()
        sleep.assert_not_called()
        self.assertGreaterEqual(exit_check.call_count, 1)

    def test_unexpected_route_exception_keeps_bounded_private_traceback(self):
        unexpected = ValueError("synthetic-private-detail-" + "x" * 100_000)
        outcome, receipt, _capture, _sleep, _exit_check = \
            self._run_startup_title_poll_failure(
                clock_values=[100.0], frontend_exited=True,
                startup_exception=unexpected)

        self.assertEqual(outcome["failure"]["reason"],
                         "route-execution-error-ValueError")
        diagnostic = receipt["failure"]["diagnostic"]
        self.assertEqual(diagnostic["schema"],
                         route.ROUTE_INTERNAL_TRACEBACK_SCHEMA)
        self.assertEqual(diagnostic["bytes"],
                         route.MAX_ROUTE_INTERNAL_TRACEBACK_BYTES)
        self.assertTrue(diagnostic["truncated"])
        traceback_path = self.output / diagnostic["relative_path"]
        traceback_bytes = traceback_path.read_bytes()
        self.assertEqual(len(traceback_bytes), diagnostic["bytes"])
        self.assertEqual(hashlib.sha256(traceback_bytes).hexdigest(),
                         diagnostic["sha256"])
        self.assertIn(b"ValueError: synthetic-private-detail-", traceback_bytes)
        self.assertTrue(traceback_bytes.endswith(
            b"\n[traceback truncated at 65536 bytes]\n"))
        if route.POSIX_PERMISSION_BITS:
            self.assertEqual(os.stat(traceback_path).st_mode & 0o777, 0o600)

        try:
            raise ValueError("second write must not replace the retained traceback")
        except ValueError as error:
            duplicate = route.retain_route_internal_traceback(
                self.output / "work-startup-poll", self.output, error)
        self.assertIsNone(duplicate)
        self.assertEqual(traceback_path.read_bytes(), traceback_bytes)

    def test_parent_replay_route_skips_keyboard_preflight_and_foreground_activation(self):
        manifest = route.load_manifest(self.write_manifest(), self.output)
        _parent_path, parent_receipt = self.make_receipt(manifest)
        manifest["_selector_parent_binding"] = {
            "receipt": parent_receipt,
            "manifest": manifest,
            "manifest_sha256": "a" * 64,
            "receipt_sha256": "b" * 64,
            "source_captures": [b"parent-capture"] * 5,
        }
        child_output = self.output / "bsv-route-child"
        child_output.mkdir(mode=0o700)
        work = child_output / ("work-" + "c" * 32)
        captures = work / "captures"
        captures.mkdir(mode=0o700, parents=True)
        prepared = {
            "invocation": "c" * 32, "work": work, "captures": captures,
            "executable": self.temp_root / "RetroArch",
            "core": self.core, "game": self.game,
            "config": self.temp_root / "frontend.cfg",
            "game_sha256": manifest["game_zip"]["sha256"],
            "bios_sha256": manifest["bios_zip"]["sha256"],
            "ordinary_core_sha256": manifest["core"]["sha256"],
            "core_sha256": manifest["observed_core"]["sha256"],
            "witness_sha256": manifest["witness"]["sha256"],
            "route_tool_sha256": manifest["route_tool"]["sha256"],
            "visual_reference_sha256": manifest["visual_reference"]["sha256"],
            "info_sha256": "a" * 64, "comparison_sha256": "b" * 64,
            "config_sha256": "c" * 64,
        }

        class Process:
            pid = 4321
            returncode = None
            stdin = None

        class Sink:
            def __init__(self, _stream):
                self.writer = object()

            def __enter__(self):
                return self

            def __exit__(self, *_args):
                return False

            def close_writer(self):
                return None

            def check(self):
                return None

        collectors = []

        class Collector:
            def __init__(self, *_args):
                self.log_guard = None
                self.schedule = None
                collectors.append(self)

            def expect_mask(self, _mask):
                return None

            def expect_mask_schedule(self, schedule):
                self.schedule = dict(schedule)

        keyboard_preflight = mock.Mock(side_effect=AssertionError(
            "input-only replay must not require Accessibility/key posting"))
        focus_frontend = mock.Mock(side_effect=AssertionError(
            "input-only replay must not activate the frontend UI"))
        startup_failure = route.QualificationError(
            "selector", "synthetic-stop-after-owned-launch")
        startup_failure.diagnostic = {"sample_sequence": 536}

        class Smoke:
            class SmokeBlocked(RuntimeError):
                stage = "preflight"

            BoundedFrontendLog = Sink
            BoundedFrontendStdout = Sink
            MVSObservationCollector = Collector
            preflight_keyboard_posting = staticmethod(keyboard_preflight)
            refuse_stacked_launch = staticmethod(lambda: None)
            running_retroarch_pids = staticmethod(lambda: {4321})
            _read_owned_process_start = staticmethod(lambda _pid: "synthetic-start")
            focus_owned_frontend = staticmethod(focus_frontend)
            frontend_exited = staticmethod(lambda _process: False)
            kill_launched_group = staticmethod(lambda _process: None)
            reap_frontend = staticmethod(lambda _process, _timeout: 9)

        process = Process()
        popen = mock.Mock(return_value=process)
        with mock.patch.object(route.sys, "platform", "darwin"), \
             mock.patch.object(route, "prepare_invocation", return_value=prepared), \
             mock.patch.object(route, "prepare_selector_route_replay", return_value={
                 "schema": route.INPUT_REPLAY_TRANSPORT_SCHEMA}), \
             mock.patch.object(route, "materialize_selector_parent_captures",
                               return_value=[]), \
             mock.patch.object(route,
                               "pause_bsv_selector_replay_before_startup_input",
                               side_effect=startup_failure), \
             mock.patch.object(route, "read_route_rows", return_value=[]), \
             mock.patch.object(route.subprocess, "Popen", popen):
            outcome = route.run_route(manifest, child_output, Smoke)

        self.assertEqual(outcome["failure"]["reason"],
                         "synthetic-stop-after-owned-launch")
        self.assertEqual(outcome["failure"]["diagnostic"],
                         {"sample_sequence": 536})
        expected_schedule = route.selector_input_mask_schedule(
            manifest["_selector_parent_binding"]["receipt"]["selector_inputs"])
        self.assertEqual(collectors[0].schedule, expected_schedule)
        keyboard_preflight.assert_not_called()
        focus_frontend.assert_not_called()
        command = popen.call_args.args[0]
        replay_index = command.index("--play-replay")
        self.assertEqual(command[replay_index + 1],
                         str(work / "selector-prefix.bsv"))
        self.assertIsNot(popen.call_args.kwargs["stdout"], route.subprocess.DEVNULL,
                         "stdin command replies are sent on stdout and need a bounded reader")
        self.assertIsNot(popen.call_args.kwargs["stderr"], route.subprocess.DEVNULL)

    def test_expired_capture_deadline_writes_terminal_no_replace_receipt(self):
        manifest = route.load_manifest(self.write_manifest(), self.output)
        work = self.output / "work-timeout"
        captures = work / "captures"
        captures.mkdir(parents=True, mode=0o700)
        prepared = {
            "invocation": "b" * 32, "work": work, "captures": captures,
            "executable": self.temp_root / "RetroArch",
            "core": self.core, "game": self.game,
            "config": self.temp_root / "frontend.cfg",
            "game_sha256": manifest["game_zip"]["sha256"],
            "bios_sha256": manifest["bios_zip"]["sha256"],
            "ordinary_core_sha256": manifest["core"]["sha256"],
            "core_sha256": manifest["observed_core"]["sha256"],
            "witness_sha256": manifest["witness"]["sha256"],
            "route_tool_sha256": manifest["route_tool"]["sha256"],
            "visual_reference_sha256": manifest["visual_reference"]["sha256"],
            "info_sha256": "a" * 64, "comparison_sha256": "b" * 64,
            "config_sha256": "c" * 64,
        }

        class Process:
            pid = 4321
            returncode = None

        class Sink:
            def __init__(self, stream):
                self.writer = None

            def __enter__(self):
                return self

            def __exit__(self, *_args):
                return False

            def close_writer(self):
                return None

            def check(self):
                return None

        class Collector:
            def __init__(self, *_args):
                self.log_guard = None

            def expect_mask(self, _mask):
                return None

            def drain(self):
                return []

        class Keys:
            def __init__(self, _process):
                pass

            def __enter__(self):
                return self

            def __exit__(self, *_args):
                return False

        class Smoke:
            class SmokeBlocked(RuntimeError):
                stage = "preflight"

            BoundedFrontendLog = Sink
            BoundedFrontendStdout = Sink
            MVSObservationCollector = Collector
            HeldMVSKeys = Keys
            request_active_scene_screenshot = mock.Mock(
                side_effect=AssertionError("expired deadline reached capture"))
            preflight_keyboard_posting = staticmethod(lambda *_args, **_kwargs: None)
            refuse_stacked_launch = staticmethod(lambda: None)
            running_retroarch_pids = staticmethod(lambda: {4321})
            _read_owned_process_start = staticmethod(lambda _pid: "synthetic-start")
            focus_owned_frontend = staticmethod(lambda _process: None)
            frontend_exited = staticmethod(lambda _process: True)

        process = Process()
        with mock.patch.object(route.sys, "platform", "darwin"), \
             mock.patch.object(route, "prepare_invocation", return_value=prepared), \
             mock.patch.object(route.subprocess, "Popen", return_value=process), \
             mock.patch.object(route, "wait_rows",
                               return_value=[{"sampled_mask": 0}]), \
             mock.patch.object(route.time, "monotonic", side_effect=[100.0, 281.0]):
            outcome = route.run_route(manifest, self.output, Smoke)

        self.assertEqual(outcome["status"], "fail")
        self.assertEqual(outcome["failure"], {
            "stage": "timeout", "reason": "fixed-route-deadline-exceeded",
            "frontend_exit_code": None,
        })
        Smoke.request_active_scene_screenshot.assert_not_called()
        receipt_path = self.output / route.RECEIPT_NAME
        receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
        self.assertEqual(receipt["status"], "fail")
        self.assertEqual(receipt["failure"]["stage"], "timeout")
        self.assertEqual(receipt["fixed_target"]["guest_frame_ceiling"], 3600)
        self.assertEqual(receipt["active_input_rows"], [])
        original = receipt_path.read_bytes()
        with self.assertRaises(route.QualificationError):
            route.write_receipt(receipt_path, {"status": "pass"})
        self.assertEqual(receipt_path.read_bytes(), original)

    def test_empty_startup_frame_log_waits_for_the_first_guest_frame(self):
        class SmokeBlocked(RuntimeError):
            def __init__(self, stage, detail):
                super().__init__(detail)
                self.stage = stage

        class Smoke:
            pass

        Smoke.SmokeBlocked = SmokeBlocked

        def parse_frontend_audio_frames(log):
            if not log.read_bytes():
                raise SmokeBlocked("audio-frames", "audio frame records are missing")
            raise SmokeBlocked("audio-frames", "malformed chip frame record")

        Smoke.parse_frontend_audio_frames = staticmethod(parse_frontend_audio_frames)

        log = self.temp_root / "empty-startup.log"
        log.write_bytes(b"")
        self.assertEqual(route.read_route_rows(Smoke, log), [])
        log.write_bytes(b"glueyneo: MVS audio frame: malformed\n")
        with self.assertRaises(route.QualificationError) as raised:
            route.read_route_rows(Smoke, log)
        self.assertEqual(raised.exception.reason, "per-frame-input-observation-invalid")

    def test_route_audio_frame_reader_consumes_only_new_complete_records(self):
        reader_type = getattr(route, "RouteAudioFrameLog", None)
        self.assertIsNotNone(reader_type, "route needs an incremental audio-frame reader")
        spec = importlib.util.spec_from_file_location(
            "glueyneo_lb2_audio_frame_smoke", ROOT / "tests/libretro/retroarch_smoke.py")
        self.assertIsNotNone(spec)
        smoke = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = smoke
        spec.loader.exec_module(smoke)

        def line(sequence, mask):
            fields = [sequence, mask, 202752, 1, 0] + [0] * 13
            return ("glueyneo: MVS audio frame: " +
                    " ".join(str(value) for value in fields) + "\n").encode("ascii")

        class ReaderSmoke:
            parse_frontend_audio_frame_records = staticmethod(
                smoke.parse_frontend_audio_frame_records)

        log = self.temp_root / "incremental-audio-frame.log"
        log.write_bytes(line(1, 0))
        reader = reader_type()
        rows = route.read_route_rows(ReaderSmoke, log, reader)
        self.assertEqual([(row["sequence"], row["sampled_mask"]) for row in rows], [(1, 0)])
        self.assertEqual(route.read_route_rows(ReaderSmoke, log, reader), rows)

        second = line(2, 1)
        log.write_bytes(log.read_bytes() + second[:24])
        self.assertEqual(len(route.read_route_rows(ReaderSmoke, log, reader)), 1)
        with log.open("ab") as stream:
            stream.write(second[24:])
        rows = route.read_route_rows(ReaderSmoke, log, reader)
        self.assertEqual([(row["sequence"], row["sampled_mask"]) for row in rows],
                         [(1, 0), (2, 1)])

    def test_audio_window_comparison_checks_prefix_music_and_action_omission(self):
        compare = getattr(route, "compare_callback_pcm_windows", None)
        self.assertTrue(callable(compare),
                        "route needs a callback-PCM normal/omission comparator")

        frame_count = 120
        normal_masks = [0x20] * 8 + [0, 0x40] + [0] * 110
        control_masks = [0x20] * 8 + [0, 0] + [0] * 110

        def run(mask_rows, is_action, audio_counts=None):
            audio_counts = audio_counts or [2] * frame_count
            pcm = bytearray()
            for frame in range(frame_count):
                value = 300 if is_action and 10 <= frame < 40 else 100
                for _ in range(audio_counts[frame]):
                    pcm.extend(struct.pack("<hh", value, -value))
            return {
                "status": "pass",
                "route_id": route.ROUTE_ID,
                "identity": {"game": "a" * 64, "bios": "b" * 64,
                             "core": "c" * 64, "config": "d" * 64},
                "window": {
                    "start_guest_frame": 300,
                    "frames": frame_count,
                    "input_rows": [
                        {"sequence": 300 + index, "sampled_mask": mask,
                         "audio_frames": audio_counts[index]}
                        for index, mask in enumerate(mask_rows)],
                    "format": "pcm_s16le_interleaved_stereo",
                    "sample_rate_hz": 48000,
                    "channels": 2,
                    "sample_width_bytes": 2,
                    "sample_frames": sum(audio_counts),
                    "pcm": bytes(pcm),
                },
            }

        normal = run(normal_masks, True)
        control = run(control_masks, False)
        result = compare(normal, control)
        self.assertEqual(result["status"], "pass")
        self.assertTrue(result["pre_action_prefix_equal"])
        self.assertTrue(result["post_action_suffix_differs"])
        self.assertEqual(result["window_guest_frames"], 120)
        self.assertEqual(result["post_action_guest_frames"], 30)
        self.assertEqual(result["prefix_guest_frames"], 9)
        self.assertEqual(len(result["music_blocks"]), 4)
        self.assertTrue(all(block["nonzero_samples"] > 0
                            for run_result in result["runs"].values()
                            for block in run_result["music_blocks"]))
        self.assertEqual(result["runs"]["action"]["sample_frames"],
                         result["runs"]["omission"]["sample_frames"])
        self.assertTrue(result["sample_count_alignment"]["per_row_counts_equal"])

        prefix_phase_counts = [2] * frame_count
        prefix_phase_counts[4] = 3
        prefix_phase_counts[5] = 1
        prefix_redistributed = compare(
            normal, run(control_masks, False, prefix_phase_counts))
        self.assertEqual(prefix_redistributed["status"], "pass")
        self.assertFalse(
            prefix_redistributed["sample_count_alignment"]["per_row_counts_equal"])
        self.assertEqual(
            prefix_redistributed["sample_count_alignment"]["different_guest_rows"],
            [5, 6])

        fractional_phase_counts = [2] * frame_count
        fractional_phase_counts[32] = 3
        fractional_phase_counts[34] = 1
        redistributed = compare(
            normal, run(control_masks, False, fractional_phase_counts))
        self.assertEqual(redistributed["status"], "pass")
        self.assertFalse(redistributed["sample_count_alignment"]["per_row_counts_equal"])
        self.assertEqual(
            redistributed["sample_count_alignment"]["different_guest_rows"],
            [33, 35])
        self.assertEqual(
            redistributed["runs"]["action"]["sample_frames"],
            redistributed["runs"]["omission"]["sample_frames"])

        cross_block_counts = [2] * frame_count
        cross_block_counts[29] = 3
        cross_block_counts[30] = 1
        with self.assertRaises(route.QualificationError):
            compare(normal, run(control_masks, False, cross_block_counts))

        cross_block_phase_counts = [2] * frame_count
        cross_block_phase_counts[29] = 3
        cross_block_phase_counts[60] = 1
        with self.assertRaises(route.QualificationError):
            compare(normal, run(control_masks, False, cross_block_phase_counts))

        bad_cases = []
        bad_prefix = dict(normal)
        bad_prefix["window"] = dict(normal["window"])
        changed_prefix = bytearray(normal["window"]["pcm"])
        changed_prefix[0] ^= 1
        bad_prefix["window"]["pcm"] = bytes(changed_prefix)
        bad_cases.append(("changed-prefix", bad_prefix, control))

        silent_block = dict(normal)
        silent_block["window"] = dict(normal["window"])
        silent_pcm = bytearray(normal["window"]["pcm"])
        silent_pcm[:30 * 2 * 4] = b"\0" * (30 * 2 * 4)
        silent_block["window"]["pcm"] = bytes(silent_pcm)
        bad_cases.append(("silent-music-block", silent_block, control))

        identical_suffix = dict(normal)
        identical_suffix["window"] = dict(normal["window"])
        identical_suffix["window"]["pcm"] = control["window"]["pcm"]
        bad_cases.append(("identical-action-suffix", identical_suffix, control))

        wrong_count = dict(normal)
        wrong_count["window"] = dict(normal["window"])
        wrong_count["window"]["sample_frames"] -= 1
        bad_cases.append(("wrong-sample-count", wrong_count, control))

        wrong_encoding = dict(normal)
        wrong_encoding["window"] = dict(normal["window"])
        wrong_encoding["window"]["format"] = "float32_interleaved_stereo"
        bad_cases.append(("wrong-encoding", wrong_encoding, control))

        wrong_alignment = dict(normal)
        wrong_alignment["window"] = dict(normal["window"])
        wrong_alignment["window"]["input_rows"] = list(
            normal["window"]["input_rows"])
        wrong_alignment["window"]["input_rows"][20] = dict(
            wrong_alignment["window"]["input_rows"][20], sequence=999)
        bad_cases.append(("wrong-frame-alignment", wrong_alignment, control))

        for label, action_run, control_run in bad_cases:
            with self.subTest(case=label), self.assertRaises(route.QualificationError):
                compare(action_run, control_run)

    def test_audio_pair_receipt_binds_both_runs_logs_wavs_and_windows(self):
        manifest = route.load_manifest(self.write_manifest(), self.output)
        smoke, receipt, children = self.make_audio_pair_receipt(manifest)
        accepted = route.validate_audio_receipt_record(
            manifest, self.output, receipt, smoke)
        self.assertEqual(accepted["status"], "pass")

        for variant in ("action", "omission"):
            bad = copy.deepcopy(receipt)
            bad["runs"][variant]["active_input_rows"][9] = (
                0 if variant == "action" else 0x40)
            with self.subTest(variant=variant), self.assertRaises(route.QualificationError):
                route.validate_audio_receipt_record(manifest, self.output, bad, smoke)

        bad_identity = copy.deepcopy(receipt)
        bad_identity["runs"]["omission"]["identity"]["config_sha256"] = "0" * 64
        with self.assertRaises(route.QualificationError):
            route.validate_audio_receipt_record(manifest, self.output, bad_identity, smoke)

        bad_window_count = copy.deepcopy(receipt)
        bad_window_count["runs"]["action"]["audio_window"]["frame_advance_count"] = 121
        with self.assertRaises(route.QualificationError):
            route.validate_audio_receipt_record(manifest, self.output, bad_window_count, smoke)
        bad_capture_boundary = copy.deepcopy(receipt)
        bad_capture_boundary["runs"]["omission"]["audio_window"][
            "paused_capture_guest_frame_sequence"] += 1
        with self.assertRaises(route.QualificationError):
            route.validate_audio_receipt_record(
                manifest, self.output, bad_capture_boundary, smoke)
        bad_task01_selector_timeline = copy.deepcopy(receipt)
        for event in bad_task01_selector_timeline["task01_selector_inputs"][6:]:
            event["guest_frame_start"] += 1
            event["guest_frame_end"] += 1
        with self.assertRaises(route.QualificationError):
            route.validate_audio_receipt_record(
                manifest, self.output, bad_task01_selector_timeline, smoke)

        bad_classification_pause = copy.deepcopy(children["action"])
        active_index = next(index for index, item in enumerate(
            bad_classification_pause["captures"])
                            if item.get("stage") == "first-match")
        binding = route.task01_audio_start_binding(manifest, self.output)
        no_parent_manifest = dict(manifest)
        no_parent_manifest["_selector_parent_binding"] = None
        missing_audio_transport = copy.deepcopy(children["action"])
        missing_audio_transport["input_replay_transport"] = None
        missing_audio_transport.pop("selector_parent_provenance", None)
        action_work = self.output / "action" / (
            "work-" + missing_audio_transport["invocation_id"])
        action_log = action_work / "process-output.log"
        original_log = action_log.read_bytes()
        state_basename = Path(
            missing_audio_transport["audio_savestate_runtime_path"]).name.encode()
        action_log.write_bytes(original_log.replace(
            state_basename, b"another.state", 1))
        action_log.chmod(0o600)
        try:
            with self.assertRaises(route.QualificationError):
                route.validate_receipt_record(
                    no_parent_manifest, self.output / "action",
                    missing_audio_transport, audio_variant="action",
                    task01_binding=binding)
        finally:
            action_log.write_bytes(original_log)
            action_log.chmod(0o600)

        bad_classification_pause["captures"][active_index]["classification_pause"][
            "guest_rows_stable_during_ocr"] = False
        with self.assertRaises(route.QualificationError):
            route.validate_receipt_record(
                manifest, self.output / "action", bad_classification_pause,
                audio_variant="action", task01_binding=binding)

        missing_active_hud = copy.deepcopy(children["action"])
        missing_active_hud["captures"].pop(active_index)
        with self.assertRaises(route.QualificationError):
            route.validate_receipt_record(
                manifest, self.output / "action", missing_active_hud,
                audio_variant="action", task01_binding=binding)

        foreign_active_hud = copy.deepcopy(children["action"])
        foreign_active_hud["captures"][active_index]["active_match_evidence"][
            "right_player_name"] = "Hibiki"
        with self.assertRaises(route.QualificationError):
            route.validate_receipt_record(
                manifest, self.output / "action", foreign_active_hud,
                audio_variant="action", task01_binding=binding)

        extra_guest_row = copy.deepcopy(children["action"])
        extra_guest_row["guest_frames"] += 1
        with self.assertRaises(route.QualificationError):
            route.validate_receipt_record(
                manifest, self.output / "action", extra_guest_row,
                audio_variant="action", task01_binding=binding)

        for variant in ("action", "omission"):
            child = children[variant]
            pcm_file = (self.output / variant / child["audio_window"]["pcm_relative_path"])
            original = pcm_file.read_bytes()
            pcm_file.write_bytes(original[:-4] + b"\0\0\0\0")
            pcm_file.chmod(0o600)
            with self.subTest(corrupt_pcm=variant), self.assertRaises(route.QualificationError):
                route.validate_audio_receipt_record(manifest, self.output, receipt, smoke)
            pcm_file.write_bytes(original)
            pcm_file.chmod(0o600)

    def _async_bsv_audio_setup(self, manifest, smoke, binding, variant, pause_rows):
        """Run production startup/selectors/alignment with a queued pause command.

        Only the process and its observation transport are simulated. Decode
        the actual CLI BSV file so a HALT, omitted replay argument or changed
        bootstrap/input release changes the observed guest history.
        """
        output = self.output / ("async-" + variant)
        output.mkdir(mode=0o700)
        invocation = ("c" if variant == "action" else "d") * 32
        work = output / ("work-" + invocation)
        work.mkdir(mode=0o700)
        captures = work / "captures"
        captures.mkdir(mode=0o700)
        states = work / "savestates"
        states.mkdir(mode=0o700)
        override = work / "audio-savestate-override.cfg"
        override.write_text(f'savestate_directory = "{states.resolve()}"\n')
        override.chmod(0o600)
        parent = binding["_task01_receipt"]
        selector_parent = {**parent, "captures": parent["captures"][:6]}
        run_manifest = {**manifest, "_selector_parent_binding": {
            "receipt": selector_parent, "manifest": manifest,
            "manifest_sha256": "a" * 64, "receipt_sha256": "b" * 64,
            "source_captures": [b"unused"] * 5}}
        prepared = {
            "invocation": invocation, "work": work, "captures": captures,
            "output_root": output, "savestates": states,
            "executable": Path("synthetic-RetroArch"), "game": self.game,
            "core": self.core, "config": self.temp_root / "config",
            "screenshot_directory": manifest["resolved_shared_screenshot_directory"],
            "audio_recording": True, "audio_restart_dir": work,
            "audio_savestate_override_config": override,
            "audio_savestate_override_sha256": self.digest(override),
            "game_sha256": manifest["game_zip"]["sha256"],
            "bios_sha256": manifest["bios_zip"]["sha256"],
            "ordinary_core_sha256": manifest["core"]["sha256"],
            "core_sha256": manifest["observed_core"]["sha256"],
            "witness_sha256": manifest["witness"]["sha256"],
            "route_tool_sha256": manifest["route_tool"]["sha256"],
            "visual_reference_sha256": manifest["visual_reference"]["sha256"],
            "info_sha256": "a" * 64, "comparison_sha256": "b" * 64,
            "config_sha256": "c" * 64}
        rows, records, commands, masks, command_rows = [], [], [], [], []
        clock = [100.0]
        process = SimpleNamespace(pid=4321, stdin=io.BytesIO(), returncode=None,
                                  paused=False, pause_pending=None, replay=True)

        def emit():
            sequence = len(rows) + 1
            mask = masks[sequence - 1] if process.replay else 0
            encoded = ("glueyneo: MVS audio frame: " +
                       f"{sequence} {mask} 202752 2 0 " + "0 " * 13 + "\n").encode()
            rows.extend(smoke.parse_frontend_audio_frame_records(
                encoded, start_sequence=sequence))
            video = {"event_kind": "V", "invocation_id": invocation,
                     "sample_sequence": sequence, "sampled_mask": mask,
                     "successful_video_sequence": sequence,
                     "executed_cycles": sequence * 202752}
            records.append(video)
            if sequence == 3:
                records.append({**video, "event_kind": "R"})

        def sleep(seconds):
            clock[0] += seconds
            if not process.paused:
                emit()
                if process.pause_pending is not None:
                    process.pause_pending -= 1
                    if process.pause_pending == 0:
                        process.paused = True
                        process.pause_pending = None

        def launch(command, **_kwargs):
            replay = Path(command[command.index("--play-replay") + 1]).read_bytes()
            self.assertEqual(struct.unpack("<10I", replay[:40]),
                             (0x42535632, 1, 0, 0, 0, 0, 0, 0, 0, 0))
            masks.append(0)  # The source-qualified CLI bootstrap frame.
            bits = {2: 1, 3: 2, 4: 4, 5: 8, 6: 16, 7: 32,
                    0: 64, 8: 128, 1: 256, 9: 512}
            for offset in range(40, len(replay), 260):
                block = replay[offset:offset + 260]
                self.assertEqual((block[:3], block[-1:]), (b"\0\x20\0", b"f"))
                mask = 0
                for event_offset in range(3, 259, 8):
                    port, device, index, padding, key, value = struct.unpack_from(
                        "<BBBBHh", block, event_offset)
                    self.assertEqual((device, index, padding), (1, 0, 0))
                    if value and key in bits:
                        mask |= bits[key] << (port * 10)
                masks.append(mask)
            emit()
            return process

        def send(_process, command):
            commands.append(command)
            command_rows.append((command, len(rows), process.paused))
            if command == "PAUSE_TOGGLE":
                if process.paused:
                    process.paused = False
                else:
                    # The small historical selector fixture has only one row
                    # of headroom before P1 Start. Vary startup and the long
                    # parent-baseline pause, keeping that unrelated gate fixed.
                    process.pause_pending = (pause_rows if len(rows) < 9 or
                                            len(rows) >= 2482 else 1)
            elif command == "FRAMEADVANCE":
                self.assertTrue(process.paused)
                emit()
            elif command == "HALT_REPLAY":
                process.replay = False
            else:
                self.fail("unexpected setup command: " + command)
            return {"command": command,
                    "bytes_written": len((command + "\n").encode())}

        class Sink:
            def __init__(self, _stream): self.writer = object()
            def __enter__(self): return self
            def __exit__(self, *_args): return False
            def close_writer(self): pass
            def check(self): pass

        class Collector:
            def __init__(self, *_args):
                self.records = records
                self.invocation_id = invocation
            def drain(self): return records
            def expect_mask(self, _mask): pass
            def expect_mask_schedule(self, schedule):
                self.schedule = dict(schedule)

        fake_smoke = SimpleNamespace(**vars(smoke))
        fake_smoke.BoundedFrontendLog = fake_smoke.BoundedFrontendStdout = Sink
        fake_smoke.MVSObservationCollector = Collector
        fake_smoke.preflight_keyboard_posting = mock.Mock(side_effect=AssertionError(
            "BSV setup may not post keyboard events"))
        fake_smoke.focus_owned_frontend = fake_smoke.preflight_keyboard_posting
        fake_smoke.refuse_stacked_launch = lambda: None
        fake_smoke.running_retroarch_pids = lambda: {process.pid}
        fake_smoke._read_owned_process_start = lambda _pid: "synthetic-start"
        fake_smoke.frontend_exited = lambda _process: False
        fake_smoke.send_frontend_stdin_command = send
        fake_smoke.kill_launched_group = lambda _process: None
        fake_smoke.reap_frontend = lambda *_args: 0
        alignment = []
        real_align = route.align_audio_reused_parent_baseline

        def stop_after_alignment(*args, **kwargs):
            aligned, evidence = real_align(*args, **kwargs)
            alignment.append(evidence)
            raise route.QualificationError("test", "stop-after-real-parent-alignment")

        with ExitStack() as stack:
            for name, value in {
                    "time": SimpleNamespace(monotonic=lambda: clock[0], sleep=sleep,
                                            time_ns=time.time_ns),
                    "read_route_rows": lambda *_args: list(rows),
                    "materialize_selector_parent_captures": lambda *_args: [],
                    "route_frontend_savestate_target": lambda *_args: states / "game.state",
                    "ActiveHUDObserver": lambda *_args: SimpleNamespace(close=lambda: None),
                    "align_audio_reused_parent_baseline": stop_after_alignment}.items():
                stack.enter_context(mock.patch.object(route, name, value))
            stack.enter_context(mock.patch.object(route.sys, "platform", "darwin"))
            stack.enter_context(mock.patch.object(route.subprocess, "Popen", launch))
            outcome = route.run_route(
                run_manifest, output, fake_smoke, audio_variant=variant,
                task01_start_guest_frame=2853,
                task01_selector_inputs=parent["selector_inputs"],
                task01_binding=binding, prepared_override=prepared)
        self.assertEqual(outcome["failure"]["reason"],
                         "stop-after-real-parent-alignment",
                         (len(rows), command_rows[-12:], rows[-1]))
        self.assertEqual(outcome["selector_inputs"], parent["selector_inputs"])
        self.assertNotIn("HALT_REPLAY", commands)
        self.assertEqual(len(alignment), 1)
        return rows, alignment[0]

    def test_async_bsv_startup_pause_latency_preserves_complete_paired_setup(self):
        manifest = route.load_manifest(self.write_manifest(), self.output)
        smoke, receipt, children = self.make_audio_pair_receipt(manifest)
        binding = route.task01_audio_start_binding(manifest, self.output)
        histories = []
        for variant, latency in (("action", 1), ("omission", 2)):
            rows, evidence = self._async_bsv_audio_setup(
                manifest, smoke, binding, variant, latency)
            histories.append(rows)
            child = children[variant]
            child["task01_baseline_alignment"] = evidence
            log = self.output / variant / ("work-" + child["invocation_id"]) / "process-output.log"
            observed = smoke.parse_frontend_audio_frame_records(log.read_bytes())
            self.assertEqual(rows, observed[:len(rows)])
            path = self.output / variant / route.RECEIPT_NAME
            path.write_text(json.dumps(child))
            receipt["runs"][variant] = child
        self.assertEqual(histories[0], histories[1])
        self.assertNotEqual(children["action"]["task01_baseline_alignment"],
                            children["omission"]["task01_baseline_alignment"])
        self.assertEqual(route.validate_audio_receipt_record(
            manifest, self.output, receipt, smoke)["status"], "pass")

    def test_paired_setup_comparison_rejects_input_cycle_chip_and_count_drift(self):
        manifest = route.load_manifest(self.write_manifest(), self.output)
        smoke, receipt, children = self.make_audio_pair_receipt(manifest)
        child = children["omission"]
        log = self.output / "omission" / ("work-" + child["invocation_id"]) / "process-output.log"
        original = log.read_bytes()
        marker = b"glueyneo: MVS audio frame: "
        first = marker + b"1 0 202752 2 0 " + b"0 " * 13 + b"\n"
        cases = {
            "early-START": first.replace(b"1 0 202752", b"1 2 202752"),
            "cycles": first.replace(b"202752", b"202753"),
            "chip-clock": marker + b"1 0 202752 2 0 1 " + b"0 " * 12 + b"\n",
            "callback-count": first.replace(b"202752 2", b"202752 3"),
        }
        for label, replacement in cases.items():
            changed = original.replace(first, replacement, 1)
            if label == "callback-count":
                # Preserve the cumulative prefix count and WAV identity. The
                # only difference is the distribution between setup rows1/2.
                changed = changed.replace(marker + b"2 0 202752 2 ",
                                          marker + b"2 0 202752 1 ", 1)
            self.assertNotEqual(changed, original)
            log.write_bytes(changed)
            with self.subTest(case=label), self.assertRaises(route.QualificationError) as raised:
                route.validate_audio_receipt_record(manifest, self.output, receipt, smoke)
            self.assertEqual(raised.exception.reason, "matched-route-setup-history-differs")
        log.write_bytes(original)
        self.assertEqual(route.validate_audio_receipt_record(
            manifest, self.output, receipt, smoke)["status"], "pass")

    def test_paired_setup_pcm_checks_first_and_last_setup_samples(self):
        manifest = route.load_manifest(self.write_manifest(), self.output)
        smoke, receipt, children = self.make_audio_pair_receipt(manifest)
        original_child = copy.deepcopy(children["omission"])
        wav_path = self.output / original_child["audio_recording"]["relative_path"]
        original_wav = wav_path.read_bytes()
        with wave.open(str(wav_path), "rb") as source:
            original_pcm = source.readframes(source.getnframes())
        setup_bytes = original_child["audio_window"]["sample_offset_frames"] * 4
        for offset in (0, setup_bytes - 1):
            child = copy.deepcopy(original_child)
            pcm = bytearray(original_pcm)
            pcm[offset] ^= 1
            with wave.open(str(wav_path), "wb") as target:
                target.setnchannels(2)
                target.setsampwidth(2)
                target.setframerate(48_000)
                target.writeframes(pcm)
            recording = child["audio_recording"]
            parsed = smoke.parse_frontend_audio_capture(
                wav_path, owned_directory=wav_path.parent,
                started_ns=recording["capture_started_ns"],
                finished_ns=time.time_ns() + 1_000_000_000)
            recording.update({key: parsed[key] for key in recording if key in parsed})
            recording["source_recording_sha256"] = parsed["recording_sha256"]
            receipt["runs"]["omission"] = child
            (self.output / "omission" / route.RECEIPT_NAME).write_text(json.dumps(child))
            with self.subTest(offset=offset), self.assertRaises(route.QualificationError) as raised:
                route.validate_audio_receipt_record(manifest, self.output, receipt, smoke)
            self.assertEqual(raised.exception.reason, "matched-route-setup-pcm-differs")
        wav_path.write_bytes(original_wav)

    def test_paired_alignment_retains_strict_schema_arithmetic_and_baseline(self):
        manifest = route.load_manifest(self.write_manifest(), self.output)
        smoke, receipt, children = self.make_audio_pair_receipt(manifest)
        for field in ("frame_advance_count", "first_frame_advance_guest_sequence",
                      "parent_baseline_guest_sequence", "pause_confirmed_guest_sequence"):
            child = copy.deepcopy(children["omission"])
            child["task01_baseline_alignment"][field] += 1
            receipt["runs"]["omission"] = child
            (self.output / "omission" / route.RECEIPT_NAME).write_text(json.dumps(child))
            with self.subTest(field=field), self.assertRaises(route.QualificationError):
                route.validate_audio_receipt_record(manifest, self.output, receipt, smoke)
        child = copy.deepcopy(children["omission"])
        child["task01_baseline_alignment"].pop("pause_confirmed_video_sequence")
        receipt["runs"]["omission"] = child
        (self.output / "omission" / route.RECEIPT_NAME).write_text(json.dumps(child))
        with self.assertRaises(route.QualificationError):
            route.validate_audio_receipt_record(manifest, self.output, receipt, smoke)

    def test_paired_audio_receipts_require_the_same_pre_match_input_phases(self):
        base = self.selector_fixture_inputs()

        def with_offset(events, offset):
            result = copy.deepcopy(events)
            for event in result:
                event["guest_frame_start"] += offset
                event["guest_frame_end"] += offset
            return result

        action = {"selector_inputs": with_offset(base, 0)}
        omission = {"selector_inputs": with_offset(base, 50)}
        self.assertTrue(route.paired_selector_input_sequences_match(action, omission))
        self.assertFalse(route.paired_selector_input_timelines_match(action, omission))
        self.assertTrue(route.paired_selector_input_timelines_match(action, action))
        self.assertFalse(route.paired_selector_input_sequences_match(
            action, {"selector_inputs": base[:-1]}))

        speculative = copy.deepcopy(action)
        speculative["selector_inputs"][6:6] = [
            {"phase": "advance-how-to-play-page-2", "mask": 0x40,
             "frames": 1, "guest_frame_start": 20, "guest_frame_end": 20},
            {"phase": "advance-how-to-play-page-2-release", "mask": 0,
             "frames": 1, "guest_frame_start": 21, "guest_frame_end": 21},
        ]
        self.assertFalse(route.paired_selector_input_sequences_match(
            speculative, speculative))

        wrong_mask = copy.deepcopy(omission)
        wrong_mask["selector_inputs"][4]["mask"] = 0x800
        self.assertFalse(route.paired_selector_input_sequences_match(action, wrong_mask))
        missing_release = copy.deepcopy(omission)
        missing_release["selector_inputs"].pop(7)
        self.assertFalse(route.paired_selector_input_sequences_match(action, missing_release))

    def test_task01_route_binding_requires_matching_target_selectors_and_active_prefix(self):
        target = {
            "player1": "Kaede", "opponent": "Moriya",
            "stage_policy": "ordinary-default",
            "guest_frame_ceiling": route.MAX_GUEST_FRAMES,
            "frontend_frame_ceiling": route.MAX_FRONTEND_FRAMES,
            "startup_ready_policy": route.STARTUP_READY_POLICY,
            "selector_sample_ack_policy": route.SELECTOR_SAMPLE_ACK_POLICY,
            "first_match_capture_policy": route.FIRST_MATCH_CAPTURE_POLICY,
            "active_round_readiness_policy": route.ACTIVE_ROUND_READINESS_POLICY,
            "selector_inputs": list(route.SELECTOR_MASKS),
            "active_inputs": list(route.ROUTE_MASKS),
        }
        selectors = self.selector_fixture_inputs()
        baseline = {
            "schema": route.RECEIPT_SCHEMA, "status": "pass", "mode": "route",
            "fixed_target": target, "selector_inputs": selectors,
            "active_round_readiness": {
                "status": "ready", "ready_guest_frame_sequence": 2852,
                "active_input_start_frame": 2853},
            "active_input_start_frame": 2853,
            "active_input_rows": list(route.ROUTE_MASKS),
        }
        action = {
            "schema": route.RECEIPT_SCHEMA, "status": "pass", "mode": "route",
            "audio_variant": "action", "fixed_target": target,
            "selector_inputs": copy.deepcopy(selectors),
            "active_input_start_frame": 2853,
            "active_start_alignment": route.audio_start_alignment_plan(2852, 2853),
            "active_round_readiness": {
                "status": "ready", "ready_guest_frame_sequence": 2852,
                "active_input_start_frame": 2853},
            "captures": [
                {"stage": "first-match", "token": "active_match",
                 "binding": {"guest_frame_sequence": 2492}},
                {"stage": "active-readiness", "token": "active_match",
                 "binding": {"guest_frame_sequence": 2852}}],
            "active_input_rows": list(
                route.audio_active_input_masks("action")[:len(route.ROUTE_MASKS)]),
        }
        omission = {
            "schema": route.RECEIPT_SCHEMA, "status": "pass", "mode": "route",
            "audio_variant": "omission", "fixed_target": target,
            "selector_inputs": copy.deepcopy(selectors),
            "active_input_start_frame": 2853,
            "active_start_alignment": route.audio_start_alignment_plan(2852, 2853),
            "active_round_readiness": {
                "status": "ready", "ready_guest_frame_sequence": 2852,
                "active_input_start_frame": 2853},
            "captures": [
                {"stage": "first-match", "token": "active_match",
                 "binding": {"guest_frame_sequence": 2492}},
                {"stage": "active-readiness", "token": "active_match",
                 "binding": {"guest_frame_sequence": 2852}}],
            "active_input_rows": list(
                route.audio_active_input_masks("omission")[:len(route.ROUTE_MASKS)]),
        }
        self.assertTrue(audio_binding.task01_route_matches_audio_pair(
            baseline, action, omission))
        self.assertEqual(action["active_input_rows"][:9],
                         omission["active_input_rows"][:9])
        self.assertEqual([index for index, (left, right) in enumerate(zip(
            action["active_input_rows"], omission["active_input_rows"]))
                          if left != right], [9])

        bad_cases = []
        wrong_target = copy.deepcopy(baseline)
        wrong_target["fixed_target"]["opponent"] = "Hibiki"
        bad_cases.append(("target", wrong_target, action, omission))
        wrong_selector = copy.deepcopy(action)
        wrong_selector["selector_inputs"][6]["mask"] = 0
        bad_cases.append(("selector", baseline, wrong_selector, omission))
        wrong_selector_row = copy.deepcopy(omission)
        for event in wrong_selector_row["selector_inputs"][6:]:
            event["guest_frame_start"] += 1
            event["guest_frame_end"] += 1
        bad_cases.append(("selector-frame-drift", baseline, action,
                          wrong_selector_row))
        wrong_action = copy.deepcopy(action)
        wrong_action["active_input_rows"][3] = 0
        bad_cases.append(("action-prefix", baseline, wrong_action, omission))
        wrong_control = copy.deepcopy(omission)
        wrong_control["active_input_rows"][12] = 0x40
        bad_cases.append(("control-prefix", baseline, action, wrong_control))
        wrong_start = copy.deepcopy(omission)
        wrong_start["active_input_start_frame"] += 1
        bad_cases.append(("active-start-drift", baseline, action, wrong_start))
        wrong_alignment = copy.deepcopy(action)
        wrong_alignment["active_start_alignment"]["neutral_guest_frames"] = 1
        bad_cases.append(("alignment-drift", baseline, wrong_alignment, omission))
        for label, baseline_case, action_case, omission_case in bad_cases:
            with self.subTest(case=label):
                self.assertFalse(audio_binding.task01_route_matches_audio_pair(
                    baseline_case, action_case, omission_case))

    def test_audio_window_alignment_steps_neutral_to_exact_task01_start_and_fails_closed(self):
        plan = route.audio_start_alignment_plan(3033, 3036)
        self.assertEqual(plan, {
            "task01_active_input_start_frame": 3036,
            "active_hud_capture_guest_frame": 3033,
            "neutral_guest_frames": 2,
            "neutral_guest_frame_start": 3034,
            "neutral_guest_frame_end": 3035,
            "active_input_start_frame": 3036,
        })
        self.assertEqual(route.audio_start_alignment_plan(3035, 3036), {
            "task01_active_input_start_frame": 3036,
            "active_hud_capture_guest_frame": 3035,
            "neutral_guest_frames": 0,
            "neutral_guest_frame_start": None,
            "neutral_guest_frame_end": None,
            "active_input_start_frame": 3036,
        })
        self.assertIsNone(route.audio_start_alignment_plan(3036, 3036))
        self.assertIsNone(route.audio_start_alignment_plan(3037, 3036))

        rows = [{"sequence": sequence, "sampled_mask": 0}
                for sequence in range(1, 3034)]

        class Collector:
            records = [{"event_kind": "V", "successful_video_sequence": 3033}]

        collector = Collector()
        calls = []

        def step(_smoke, _keys, _collector, _log, _process, mask,
                 _deadline, _audio_log=None):
            calls.append(mask)
            rows.append({"sequence": rows[-1]["sequence"] + 1,
                         "sampled_mask": mask})
            return list(rows)

        capture = {
            "binding": {"guest_frame_sequence": 3033},
            "classification_pause": {
                "status": "accepted",
                "pause_confirmed_guest_frame_sequence": 3033,
            },
        }
        with mock.patch.object(route, "read_route_rows", side_effect=lambda *_a: list(rows)), \
                mock.patch.object(route, "frame_step_mask_for_one_guest_frame",
                                  side_effect=step):
            evidence, pause = route.align_audio_active_start(
                object(), object(), collector, Path("unused"), object(),
                route.time.monotonic() + 10.0, None, capture, 3036)
        self.assertEqual(evidence, plan)
        self.assertEqual(calls, [0, 0])
        self.assertEqual([row["sequence"] for row in rows[-2:]], [3034, 3035])
        self.assertEqual([row["sampled_mask"] for row in rows[-2:]], [0, 0])
        self.assertEqual(pause["pause_confirmed_guest_frame_sequence"], 3035)

        on_time_rows = [{"sequence": sequence, "sampled_mask": 0}
                        for sequence in range(1, 3036)]
        with mock.patch.object(route, "read_route_rows",
                               side_effect=lambda *_a: list(on_time_rows)), \
                mock.patch.object(route, "frame_step_mask_for_one_guest_frame") as on_time_step:
            on_time_plan, on_time_pause = route.align_audio_active_start(
                object(), object(), collector, Path("unused"), object(),
                route.time.monotonic() + 10.0, None,
                {"binding": {"guest_frame_sequence": 3035},
                 "classification_pause": {
                     "status": "accepted",
                     "pause_confirmed_guest_frame_sequence": 3035}},
                3036)
            self.assertEqual(on_time_plan["neutral_guest_frames"], 0)
            self.assertEqual(on_time_pause["pause_confirmed_guest_frame_sequence"], 3035)
            on_time_step.assert_not_called()

        late_rows = [{"sequence": sequence, "sampled_mask": 0}
                     for sequence in range(1, 3037)]
        with mock.patch.object(route, "read_route_rows",
                               side_effect=lambda *_a: list(late_rows)), \
                mock.patch.object(route, "frame_step_mask_for_one_guest_frame") as step_late:
            with self.assertRaises(route.QualificationError):
                route.align_audio_active_start(
                    object(), object(), collector, Path("unused"), object(),
                    route.time.monotonic() + 10.0, None,
                    {**capture, "binding": {"guest_frame_sequence": 3036},
                     "classification_pause": {
                         "status": "accepted",
                         "pause_confirmed_guest_frame_sequence": 3036}},
                    3036)
            step_late.assert_not_called()

    def test_task01_audio_start_binding_is_current_private_and_bounded(self):
        manifest_path = self.write_manifest()
        manifest = route.load_manifest(manifest_path, self.output)
        self.write_audio_binding_start(manifest, 2853)
        self.assertEqual(route.task01_audio_start_frame(manifest, self.output), 2853)

        path = self.output / route.BINDING_START_NAME
        original = json.loads(path.read_text(encoding="utf-8"))
        changed = copy.deepcopy(original)
        changed["identity"]["audio_manifest_sha256"] = "0" * 64
        path.write_text(json.dumps(changed), encoding="utf-8")
        path.chmod(0o600)
        with self.assertRaises(route.QualificationError):
            route.task01_audio_start_frame(manifest, self.output)

        changed = copy.deepcopy(original)
        changed["identity"]["task01_active_input_start_frame"] = (
            route.MAX_GUEST_FRAMES - route.AUDIO_WINDOW_FRAMES + 2)
        path.write_text(json.dumps(changed), encoding="utf-8")
        path.chmod(0o600)
        with self.assertRaises(route.QualificationError):
            route.task01_audio_start_frame(manifest, self.output)

        changed = copy.deepcopy(original)
        changed["identity"]["task01_selector_inputs"] = [
            dict(event) for event in self.selector_fixture_inputs()]
        changed["identity"]["task01_selector_inputs"][6]["guest_frame_start"] += 1
        changed["identity"]["task01_selector_inputs"][6]["guest_frame_end"] += 1
        path.write_text(json.dumps(changed), encoding="utf-8")
        path.chmod(0o600)
        with self.assertRaises(route.QualificationError):
            route.task01_audio_start_binding(manifest, self.output)

        changed = copy.deepcopy(original)
        changed["identity"]["task01_manifest_path"] = str(
            self.output.parent / "missing-task01-manifest.json")
        path.write_text(json.dumps(changed), encoding="utf-8")
        path.chmod(0o600)
        with self.assertRaises(route.QualificationError):
            route.task01_audio_start_binding(manifest, self.output)

        path.write_text(json.dumps(original), encoding="utf-8")
        path.chmod(0o600)
        task01_output = Path(original["identity"]["task01_output_dir"])
        task01_receipt_path = task01_output / route.RECEIPT_NAME
        saved_task01_receipt = task01_receipt_path.read_bytes()
        try:
            task01_receipt_path.write_bytes(saved_task01_receipt + b" ")
            task01_receipt_path.chmod(0o600)
            with self.assertRaises(route.QualificationError):
                route.task01_audio_start_binding(manifest, self.output)
        finally:
            task01_receipt_path.write_bytes(saved_task01_receipt)
            task01_receipt_path.chmod(0o600)

    def test_audio_reused_capture_references_are_complete_current_and_two_huds_are_fresh(self):
        manifest = route.load_manifest(self.write_manifest(), self.output)
        self.write_audio_binding_start(manifest, 2853)
        binding = route.task01_audio_start_binding(manifest, self.output)
        child_captures = self.output / "reuse-child" / ("work-" + "c" * 32) / "captures"
        child_captures.mkdir(mode=0o700, parents=True)
        reused = route.materialize_task01_reused_captures(binding, child_captures)
        pre = [item for item in reused if item.get("stage") !=
               "active-match-after-exchange"]
        after = next(item for item in reused if item.get("stage") ==
                     "active-match-after-exchange")
        ready = {"stage": "active-readiness", "token": "active_match"}
        evidence = pre + [ready, after]
        baseline = next(item for item in pre if item.get("stage") == "first-match")
        immutable_baseline = copy.deepcopy(baseline)
        view = route.capture_with_private_path(baseline, child_captures.parent)
        self.assertIn("_path", view)
        self.assertEqual(baseline, immutable_baseline)
        self.assertTrue(route.task01_reused_capture_records_valid(evidence, binding))
        self.assertEqual(sum(item.get("stage") == "first-match" for item in evidence), 1)

        missing = [item for item in evidence if item.get("stage") != "first-match"]
        self.assertFalse(route.task01_reused_capture_records_valid(missing, binding))
        stale = copy.deepcopy(evidence)
        baseline = next(item for item in stale if item.get("stage") == "first-match")
        baseline["task01_reused_capture"]["receipt_sha256"] = "0" * 64
        self.assertFalse(route.task01_reused_capture_records_valid(stale, binding))
        foreign = copy.deepcopy(evidence)
        foreign_baseline = next(item for item in foreign
                                if item.get("stage") == "first-match")
        foreign_baseline["token"] = "how_to_play"
        self.assertFalse(route.task01_reused_capture_records_valid(foreign, binding))
        missing_hud = [item for item in evidence if item is not ready]
        self.assertFalse(route.task01_reused_capture_records_valid(missing_hud, binding))
        duplicate_hud = pre + [ready, dict(ready), after]
        self.assertFalse(route.task01_reused_capture_records_valid(
            duplicate_hud, binding))

    def test_audio_parent_baseline_plan_reuses_task01_and_reserves_360_plus_120(self):
        manifest = route.load_manifest(self.write_manifest(), self.output)
        self.write_audio_binding_start(manifest, 2853)
        binding = route.task01_audio_start_binding(manifest, self.output)
        copied_dir = self.output / "parent-baseline-plan" / "captures"
        copied_dir.mkdir(mode=0o700, parents=True)
        captures = route.materialize_task01_reused_captures(binding, copied_dir)
        plan = route.task01_audio_parent_baseline_plan(
            binding, captures, 670, 673)
        self.assertEqual(plan["p2_confirmation_guest_sequence"], 670)
        self.assertEqual(plan["parent_baseline_guest_sequence"], 2492)
        self.assertEqual(plan["ready_guest_frame_sequence"], 2852)
        self.assertEqual(plan["active_input_start_frame"], 2853)
        self.assertEqual(plan["required_guest_rows"], 2982)
        self.assertTrue(plan["frontend_budget"]["fits"])
        self.assertEqual(plan["frontend_budget"]["safety_margin_frames"], 32)
        self.assertEqual(plan["frontend_budget"]["required_guest_rows"], 2982)
        self.assertEqual(plan["frontend_budget"]["future_capture_count"], 1)
        self.assertEqual(plan["frontend_budget"]["frontend_frame_ceiling"], 3660)

        for current, p2 in ((2492, 670), (673, 669), (673, 671)):
            self.assertIsNone(route.task01_audio_parent_baseline_plan(
                binding, captures, p2, current))

    def test_audio_parent_baseline_alignment_is_exact_and_rejects_late_pause(self):
        target = 2492
        rows = [{"sequence": sequence, "sampled_mask": 0}
                for sequence in range(1, 674)]
        for event in self.selector_fixture_inputs():
            rows[event["guest_frame_start"] - 1]["sampled_mask"] = event["mask"]
        rows[-1]["sampled_mask"] = 0
        calls = []

        class Collector:
            records = [{"event_kind": "V", "successful_video_sequence": 673}]

        collector = Collector()

        class Process:
            _glueyneo_stdin_commands = True

        process = Process()

        class Smoke:
            class SmokeBlocked(RuntimeError):
                stage = "input"

            @staticmethod
            def send_frontend_stdin_command(_process, command):
                calls.append(("command", command))
                return {"command": command,
                        "bytes_written": len((command + "\n").encode("ascii"))}

        def wait_to_target(_smoke, _log, _process, _collector, requested,
                           _deadline, _reader):
            while len(rows) < requested:
                rows.append({"sequence": len(rows) + 1, "sampled_mask": 0})
            return list(rows)

        def pause_ack(_smoke, _collector, _log, _process, _deadline,
                      initial_video, _initial_count, _reader):
            for _ in range(2):
                rows.append({"sequence": len(rows) + 1, "sampled_mask": 0})
            return initial_video + 1, list(rows)

        def step(_smoke, _keys, _collector, _log, _process, mask,
                 _deadline, _reader):
            calls.append(("FRAMEADVANCE", mask))
            rows.append({"sequence": len(rows) + 1, "sampled_mask": mask})
            return list(rows)

        with mock.patch.object(route, "read_route_rows",
                               side_effect=lambda *_args: list(rows)), \
             mock.patch.object(route, "wait_rows", side_effect=wait_to_target), \
             mock.patch.object(route, "latest_successful_video_sequence",
                               return_value=673), \
             mock.patch.object(route, "wait_for_route_capture_pause",
                               side_effect=pause_ack), \
             mock.patch.object(route, "frame_step_mask_for_one_guest_frame",
                               side_effect=step):
            aligned, evidence = route.align_audio_reused_parent_baseline(
                Smoke, object(), collector, Path("private-log"), process,
                670, target, False, route.time.monotonic() + 10)

        self.assertEqual(len(aligned), target)
        self.assertEqual(aligned[-1], {"sequence": target, "sampled_mask": 0})
        self.assertEqual(evidence["frame_advance_count"], 8)
        self.assertEqual([item for item in calls if item[0] == "FRAMEADVANCE"],
                         [("FRAMEADVANCE", 0)] * 8)
        captures = [
            {"stage": "p2-confirmed-character-selection",
             "token": "two_player_character_select",
             "task01_reused_capture": {},
             "binding": {"guest_frame_sequence": 670}},
            {"stage": "first-match", "token": "active_match",
             "task01_reused_capture": {},
             "binding": {"guest_frame_sequence": target}},
            {"stage": "active-readiness", "token": "active_match",
             "binding": {"guest_frame_sequence": target + 360}},
        ]
        self.assertTrue(route.task01_parent_baseline_alignment_valid(
            evidence, captures, aligned, self.selector_fixture_inputs(), 2853))

        late_rows = [{"sequence": sequence, "sampled_mask": 0}
                     for sequence in range(1, 674)]
        for event in self.selector_fixture_inputs():
            late_rows[event["guest_frame_start"] - 1]["sampled_mask"] = event["mask"]
        late_rows[-1]["sampled_mask"] = 0
        late_steps = []

        def late_pause(_smoke, _collector, _log, _process, _deadline,
                       initial_video, _initial_count, _reader):
            while len(late_rows) < target:
                late_rows.append({"sequence": len(late_rows) + 1,
                                  "sampled_mask": 0})
            return initial_video + 1, list(late_rows)

        def wait_late_to_target(_smoke, _log, _process, _collector, requested,
                                _deadline, _reader):
            while len(late_rows) < requested:
                late_rows.append({"sequence": len(late_rows) + 1,
                                  "sampled_mask": 0})
            return list(late_rows)

        with mock.patch.object(route, "read_route_rows",
                               side_effect=lambda *_args: list(late_rows)), \
             mock.patch.object(route, "wait_rows", side_effect=wait_late_to_target), \
             mock.patch.object(route, "latest_successful_video_sequence",
                               return_value=673), \
             mock.patch.object(route, "wait_for_route_capture_pause",
                               side_effect=late_pause), \
             mock.patch.object(route, "frame_step_mask_for_one_guest_frame",
                               side_effect=lambda *args: late_steps.append(args)):
            with self.assertRaises(route.QualificationError):
                route.align_audio_reused_parent_baseline(
                    Smoke, object(), collector, Path("private-log"), process,
                    670, target, False, route.time.monotonic() + 10)
        self.assertEqual(late_steps, [])

    def test_task01_audio_binding_requires_same_media_tool_core_and_policy(self):
        baseline = self.make_manifest_value()
        audio = copy.deepcopy(baseline)
        audio["output_dir"] = str(self.repo_root / "local" / "qualification" /
                                  "phase09" / "audio-output")
        self.assertTrue(audio_binding.stable_manifest_identity_matches(baseline, audio))

        for field in ("game_zip", "bios_zip", "core", "observed_core", "witness",
                      "route_tool", "visual_reference"):
            changed = copy.deepcopy(audio)
            changed[field]["sha256"] = "0" * 64
            with self.subTest(field=field):
                self.assertFalse(audio_binding.stable_manifest_identity_matches(
                    baseline, changed))
        changed = copy.deepcopy(audio)
        changed["configuration"]["policy"] = "other-policy"
        self.assertFalse(audio_binding.stable_manifest_identity_matches(baseline, changed))

    def test_task01_binding_cli_passes_the_bound_manifest_and_output_arguments(self):
        environment = {
            "PHASE09_TASK01_MANIFEST": str(self.temp_root / "task01 manifest.json"),
            "PHASE09_TASK01_OUTPUT_DIR": str(self.temp_root / "task01 output"),
            "PHASE09_INPUT_MANIFEST": str(self.temp_root / "audio manifest.json"),
            "PHASE09_OUTPUT_DIR": str(self.temp_root / "audio output"),
        }
        with mock.patch.dict(os.environ, environment), \
             mock.patch.object(audio_binding, "prepare_binding") as prepare, \
             mock.patch.object(audio_binding, "finalize_binding") as finalize, \
             mock.patch("builtins.print"):
            self.assertEqual(audio_binding.main(["--mode", "prepare"]), 0)
            self.assertEqual(audio_binding.main(["--mode", "finalize"]), 0)
        expected = {
            "task01_manifest_path": Path(environment["PHASE09_TASK01_MANIFEST"]),
            "task01_output": Path(environment["PHASE09_TASK01_OUTPUT_DIR"]),
            "audio_manifest_path": Path(environment["PHASE09_INPUT_MANIFEST"]),
            "audio_output": Path(environment["PHASE09_OUTPUT_DIR"]),
        }
        prepare.assert_called_once_with(**expected)
        finalize.assert_called_once_with(**expected)

    def test_audio_recording_config_keeps_one_shared_stdin_only_identity(self):
        shared_work = self.temp_root / "shared audio config"
        restart_dir = shared_work / "audio restarts"
        restart_dir.mkdir(parents=True)
        screenshot_dir = shared_work / "shared screenshots"
        screenshot_dir.mkdir(mode=0o700)
        config = (f'record_driver = "wav"\n'
                  f'recording_output_directory = "{restart_dir}"\n'
                  f'recording_config_directory = "{shared_work}"\n'
                  f'screenshot_directory = "{screenshot_dir}"\n'
                  'audio_enable = "true"\n'
                  'audio_mute_enable = "false"\n'
                  'stdin_cmd_enable = "true"\n'
                  'network_cmd_enable = "false"\n')
        self.assertTrue(route.audio_recording_config_valid(
            config, restart_dir, shared_work, screenshot_dir))
        self.assertFalse(route.audio_recording_config_valid(
            config.replace('audio_mute_enable = "false"',
                           'audio_mute_enable = "true"'), restart_dir, shared_work,
            screenshot_dir))
        self.assertFalse(route.audio_recording_config_valid(
            config + 'network_cmd_enable = "true"\n', restart_dir, shared_work,
            screenshot_dir))
        self.assertFalse(route.audio_recording_config_valid(
            config.replace(str(screenshot_dir), str(self.output)),
            restart_dir, shared_work, screenshot_dir))

    def test_audio_pair_runner_prepares_once_and_binds_both_children_to_same_config(self):
        manifest = route.load_manifest(self.write_manifest(), self.output)
        shared_work = self.output / "shared prepared work"
        shared_work.mkdir(mode=0o700)
        restart_dir = shared_work / "audio restarts"
        restart_dir.mkdir(mode=0o700)
        screenshot_dir = manifest["resolved_shared_screenshot_directory"]
        config = shared_work / "retroarch.cfg"
        config.write_text(
            f'record_driver = "wav"\n'
            f'recording_output_directory = "{restart_dir}"\n'
            f'recording_config_directory = "{shared_work}"\n'
            f'screenshot_directory = "{screenshot_dir}"\n'
            'audio_enable = "true"\n'
            'audio_mute_enable = "false"\n'
            'stdin_cmd_enable = "true"\n'
            'network_cmd_enable = "false"\n', encoding="utf-8")
        config.chmod(0o600)
        identity = {
            "game_sha256": manifest["game_zip"]["sha256"],
            "bios_sha256": manifest["bios_zip"]["sha256"],
            "ordinary_core_sha256": manifest["core"]["sha256"],
            "observed_core_sha256": manifest["observed_core"]["sha256"],
            "witness_sha256": manifest["witness"]["sha256"],
            "route_tool_sha256": manifest["route_tool"]["sha256"],
            "core_sha256": "1" * 64,
            "info_sha256": "2" * 64,
            "comparison_sha256": "3" * 64,
            "config_sha256": route.sha256_file(config, 64 * 1024)[0],
            "shared_screenshot_directory": str(screenshot_dir.resolve()),
        }
        prepared = {"audio_recording": True, "audio_restart_dir": restart_dir,
                    "work": shared_work, "config": config,
                    "screenshot_directory": screenshot_dir,
                    "config_sha256": identity["config_sha256"], **identity}
        calls = []

        selector_inputs = self.selector_fixture_inputs()

        def fake_run_route(got_manifest, run_output, smoke, *, audio_variant,
                           task01_start_guest_frame, task01_selector_inputs,
                           task01_binding, prepared_override):
            self.assertEqual(prepared_override.get("output_root"),
                             run_output.resolve())
            calls.append((audio_variant, task01_start_guest_frame,
                          task01_selector_inputs, task01_binding,
                          prepared_override))
            invocation = prepared_override["invocation"]
            work = prepared_override["work"]
            savestates = prepared_override["savestates"]
            override = prepared_override["audio_savestate_override_config"]
            self.assertEqual(savestates, work / "savestates")
            if route.POSIX_PERMISSION_BITS:
                self.assertEqual(savestates.stat().st_mode & 0o077, 0)
            self.assertEqual(override, work / "audio-savestate-override.cfg")
            self.assertEqual(
                override.read_text(encoding="utf-8"),
                f'savestate_directory = "{savestates.resolve(strict=True)}"\n')
            self.assertEqual(route.sha256_file(override, 4096)[0],
                             prepared_override["audio_savestate_override_sha256"])
            masks = route.audio_active_input_masks(audio_variant)
            pcm_values = []
            for index in range(route.AUDIO_WINDOW_FRAMES * 2):
                value = 120 + index
                if audio_variant == "action" and 18 <= index < 80:
                    value += 700
                pcm_values.extend((value, -value))
            pcm = struct.pack("<" + "h" * len(pcm_values), *pcm_values)
            pcm_path = work / "audio-window.pcm"
            pcm_path.write_bytes(pcm)
            pcm_path.chmod(0o600)
            window = {
                "start_guest_frame": 100, "frames": route.AUDIO_WINDOW_FRAMES,
                "input_rows": [{"sequence": 100 + index, "sampled_mask": mask,
                                "audio_frames": 2}
                               for index, mask in enumerate(masks)],
                "format": route.AUDIO_PCM_FORMAT,
                "sample_rate_hz": route.AUDIO_SAMPLE_RATE_HZ,
                "channels": 2, "sample_width_bytes": 2,
                "sample_offset_frames": 0,
                "frame_advance_count": route.AUDIO_WINDOW_FRAMES,
                "paused_capture_guest_frame_sequence":
                    100 + len(route.ROUTE_MASKS) - 1,
                "sample_frames": route.AUDIO_WINDOW_FRAMES * 2,
                "pcm_bytes": len(pcm),
                "pcm_sha256": hashlib.sha256(pcm).hexdigest(),
                "pcm_relative_path": f"work-{invocation}/audio-window.pcm",
            }
            return {"status": "pass", "identity": dict(identity),
                    "invocation_id": invocation, "audio_variant": audio_variant,
                    "audio_window": window}

        smoke = object()
        with mock.patch.object(route, "task01_audio_start_binding", return_value={
                    "task01_active_input_start_frame": 100,
                    "task01_selector_inputs": selector_inputs}) as binding_loader, \
                mock.patch.object(route, "task01_audio_route_reference",
                                  return_value={"receipt": "current"}), \
                mock.patch.object(route, "prepare_invocation", return_value=prepared) as prepare, \
                mock.patch.object(route, "run_route", side_effect=fake_run_route), \
                mock.patch.object(route, "validate_receipt_record", side_effect=lambda *_a, **_k: None), \
                mock.patch.object(route, "validate_audio_receipt_record", side_effect=lambda *_a, **_k: None):
            receipt = route.run_audio_qualification(manifest, self.output, smoke)

        self.assertEqual(receipt["status"], "pass", receipt.get("failure"))
        prepare.assert_called_once_with(manifest, self.output, smoke, audio_recording=True)
        self.assertEqual(binding_loader.call_count, 3)
        self.assertEqual([variant for variant, _start, _selectors, _binding, _prepared in calls],
                         ["action", "omission"])
        self.assertEqual([start for _variant, start, _selectors, _binding, _prepared in calls],
                         [100, 100])
        self.assertTrue(all(selectors == selector_inputs for
                            _variant, _start, selectors, _binding, _prepared in calls))
        self.assertTrue(all(item["config"] == config and
                            item["config_sha256"] == identity["config_sha256"] and
                            item["environment_root"] == shared_work and
                            item["audio_restart_dir"] == restart_dir and
                            item["screenshot_directory"] == screenshot_dir
                            for _variant, _start, _selectors, _binding, item in calls))
        self.assertNotEqual(calls[0][4]["audio_savestate_override_config"],
                            calls[1][4]["audio_savestate_override_config"])
        self.assertIs(calls[0][3], calls[1][3])
        self.assertNotEqual(calls[0][4]["work"], calls[1][4]["work"])
        for _variant, _start, _selectors, _binding, child in calls:
            if route.POSIX_PERMISSION_BITS:
                self.assertEqual(child["work"].stat().st_mode & 0o077, 0)
                self.assertEqual(child["captures"].stat().st_mode & 0o077, 0)
        self.assertTrue((self.output / route.AUDIO_RECEIPT_NAME).is_file())

    def test_audio_savestate_override_receipt_binds_private_child_directory(self):
        invocation = "a" * 32
        work = self.output / f"work-{invocation}"
        work.mkdir(mode=0o700)
        savestates = work / "savestates"
        savestates.mkdir(mode=0o700)
        config = work / "audio-savestate-override.cfg"
        payload = f'savestate_directory = "{savestates.resolve()}"\n'.encode()
        config.write_bytes(payload)
        config.chmod(0o600)
        record = {
            "schema": route.AUDIO_SAVESTATE_OVERRIDE_SCHEMA,
            "config_relative_path": f"work-{invocation}/audio-savestate-override.cfg",
            "config_sha256": hashlib.sha256(payload).hexdigest(),
            "savestate_directory_relative_path": f"work-{invocation}/savestates",
        }

        self.assertTrue(route.audio_savestate_override_valid(
            self.output, invocation, record))
        config.write_text('savestate_directory = "/tmp/another-run"\n',
                          encoding="utf-8")
        config.chmod(0o600)
        self.assertFalse(route.audio_savestate_override_valid(
            self.output, invocation, record))

    def test_audio_frontend_command_loads_the_child_append_config(self):
        invocation = "b" * 32
        work = self.output / f"work-{invocation}"
        work.mkdir(mode=0o700)
        savestates = work / "savestates"
        savestates.mkdir(mode=0o700)
        config = work / "audio-savestate-override.cfg"
        payload = f'savestate_directory = "{savestates.resolve()}"\n'.encode()
        config.write_bytes(payload)
        config.chmod(0o600)
        record = {
            "schema": route.AUDIO_SAVESTATE_OVERRIDE_SCHEMA,
            "config_relative_path": f"work-{invocation}/audio-savestate-override.cfg",
            "config_sha256": hashlib.sha256(payload).hexdigest(),
            "savestate_directory_relative_path": f"work-{invocation}/savestates",
        }
        prepared = {"invocation": invocation,
                    "executable": Path("RetroArch"),
                    "config": Path("base.cfg"), "core": Path("core"),
                    "game": Path("game.zip")}
        command = route.frontend_route_command(
            prepared, self.output, audio_variant="action",
            selector_replay_path=work / "selector-prefix.bsv",
            audio_savestate_override=record)

        self.assertIn("--appendconfig=" + str(config), command)
        self.assertIn("--play-replay", command)
        self.assertEqual(command[command.index("--config") + 1], "base.cfg")

    def test_bsv_route_startup_validates_the_fixed_selector_mask_schedule(self):
        selectors = self.selector_fixture_inputs()
        expected = {event["guest_frame_start"]: event["mask"]
                    for event in selectors}
        collector = mock.Mock()

        route.configure_startup_input_expectation(
            collector, uses_bsv_inputs=True, selector_inputs=selectors)
        collector.expect_mask_schedule.assert_called_once_with(expected)
        collector.expect_mask.assert_not_called()

        collector.reset_mock()
        route.configure_startup_input_expectation(
            collector, uses_bsv_inputs=False, selector_inputs=None)
        collector.expect_mask.assert_called_once_with(0)
        collector.expect_mask_schedule.assert_not_called()

    def test_task01_binding_reload_rejects_a_changed_baseline_before_child(self):
        manifest = self.make_manifest_value()
        first = {"generation": 1}
        changed = {"generation": 2}
        with mock.patch.object(route, "task01_audio_start_binding",
                               return_value=first), \
                mock.patch.object(route, "task01_audio_route_reference",
                                  side_effect=lambda binding: {
                                      "generation": binding["generation"]}):
            current = route.reload_task01_audio_binding(
                manifest, self.output, {"generation": 1})
            self.assertIs(current, first)
            route.task01_audio_start_binding.return_value = changed
            with self.assertRaises(route.QualificationError) as raised:
                route.reload_task01_audio_binding(
                    manifest, self.output, {"generation": 1})
        self.assertEqual(raised.exception.reason,
                         "task01-route-reference-changed-between-audio-children")

    def test_shared_audio_restart_directory_selects_only_current_child(self):
        spec = importlib.util.spec_from_file_location(
            "glueyneo_lb2_shared_restart_smoke",
            ROOT / "tests/libretro/retroarch_smoke.py")
        smoke = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = smoke
        spec.loader.exec_module(smoke)
        restart_dir = self.temp_root / "shared restart directory"
        restart_dir.mkdir(mode=0o700)

        def write_wave(path, values):
            with wave.open(str(path), "wb") as target:
                target.setnchannels(2)
                target.setsampwidth(2)
                target.setframerate(48000)
                target.writeframes(struct.pack("<" + "h" * len(values), *values))
            path.chmod(0o600)

        first_capture_dir = self.temp_root / "first child captures"
        first_capture_dir.mkdir(mode=0o700)
        first_initial = first_capture_dir / "frontend-audio-callback.wav"
        write_wave(first_initial, [])
        # Derive the window from the file's own timestamp so a coarse Windows
        # clock tick cannot make a just-written recording look stale.
        first_start = first_initial.stat().st_mtime_ns
        first_restart = restart_dir / "first-restart.wav"
        write_wave(first_restart, [11, -11, 13, -13])
        os.utime(first_restart, ns=(first_start + 10, first_start + 10))
        first_finished = max(first_initial.stat().st_mtime_ns,
                             first_restart.stat().st_mtime_ns) + 1
        first = smoke.select_frontend_audio_recording(
            first_capture_dir, started_ns=first_start,
            finished_ns=first_finished, restart_directory=restart_dir,
            include_internal_path=True)
        self.assertEqual(first["recording_path"], first_restart)

        second_capture_dir = self.temp_root / "second child captures"
        second_capture_dir.mkdir(mode=0o700)
        second_initial = second_capture_dir / "frontend-audio-callback.wav"
        write_wave(second_initial, [])
        second_start = second_initial.stat().st_mtime_ns
        os.utime(first_restart, ns=(second_start - 1, second_start - 1))
        second_restart = restart_dir / "second-restart.wav"
        write_wave(second_restart, [17, -17, 19, -19])
        second_finished = max(second_initial.stat().st_mtime_ns,
                              second_restart.stat().st_mtime_ns) + 1
        second = smoke.select_frontend_audio_recording(
            second_capture_dir, started_ns=second_start,
            finished_ns=second_finished, restart_directory=restart_dir,
            include_internal_path=True)
        self.assertEqual(second["recording_path"], second_restart)
        self.assertNotEqual(first["recording_sha256"], second["recording_sha256"])

    def test_audio_window_preserves_restart_recording_before_shared_directory_reuse(self):
        spec = importlib.util.spec_from_file_location(
            "glueyneo_lb2_audio_window_smoke",
            ROOT / "tests/libretro/retroarch_smoke.py")
        smoke = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = smoke
        spec.loader.exec_module(smoke)
        captures = self.temp_root / "audio-child" / "captures"
        restart_dir = self.temp_root / "shared-audio-restarts"
        work = self.temp_root / "audio-child" / "work-0123456789abcdef"
        captures.mkdir(parents=True, mode=0o700)
        restart_dir.mkdir(mode=0o700)
        work.mkdir(parents=True, mode=0o700)
        initial = captures / "frontend-audio-callback.wav"
        with wave.open(str(initial), "wb") as target:
            target.setnchannels(2)
            target.setsampwidth(2)
            target.setframerate(48000)
            target.writeframes(b"")
        initial.chmod(0o600)
        # Derive the window from the written file so a coarse Windows clock
        # tick cannot make the fresh recording look stale.
        start_ns = initial.stat().st_mtime_ns
        samples = []
        for index in range(120):
            samples.extend((index + 10, -(index + 10)))
        source_pcm = struct.pack("<" + "h" * len(samples), *samples)
        source = restart_dir / "restart.wav"
        with wave.open(str(source), "wb") as target:
            target.setnchannels(2)
            target.setsampwidth(2)
            target.setframerate(48000)
            target.writeframes(source_pcm)
        source.chmod(0o600)
        rows = [{"sequence": index + 1, "sampled_mask": 0,
                 "audio_frames": 1} for index in range(120)]
        window, recording = route.capture_audio_window(
            smoke, captures, restart_dir, self.temp_root, self.temp_root,
            work, start_ns, rows, 1)
        preserved = captures / "frontend-audio-restart-preserved.wav"
        self.assertTrue(preserved.is_file())
        self.assertEqual(preserved.read_bytes(), source.read_bytes())
        self.assertEqual(recording["source_recording_owner"], "restart_directory")
        self.assertEqual(recording["source_recording_sha256"],
                         recording["recording_sha256"])
        self.assertEqual(recording["relative_path"],
                         "audio-child/captures/frontend-audio-restart-preserved.wav")
        self.assertEqual(window["frames"], route.AUDIO_WINDOW_FRAMES)
        self.assertEqual(window["sample_offset_frames"], 0)
        self.assertEqual(window["sample_frames"], 120)
        self.assertEqual((work / "audio-window.pcm").read_bytes(), source_pcm)

    def test_frontend_pcm_extractor_binds_wav_bytes_and_exact_frame_count(self):
        spec = importlib.util.spec_from_file_location(
            "glueyneo_lb2_pcm_extraction_smoke", ROOT / "tests/libretro/retroarch_smoke.py")
        self.assertIsNotNone(spec)
        smoke = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = smoke
        spec.loader.exec_module(smoke)
        extract = getattr(smoke, "extract_frontend_audio_pcm", None)
        self.assertTrue(callable(extract),
                        "frontend witness needs exact bounded callback PCM extraction")

        path = self.temp_root / "callback-audio.wav"
        pcm = struct.pack("<hhhhhhhh", 101, -103, 107, -109,
                          113, -127, 131, -137)
        with wave.open(str(path), "wb") as target:
            target.setnchannels(2)
            target.setsampwidth(2)
            target.setframerate(48000)
            target.writeframes(pcm)
        info = path.stat()
        started_ns, finished_ns = info.st_mtime_ns - 1, info.st_mtime_ns + 1
        capture = smoke.parse_frontend_audio_capture(
            path, owned_directory=self.temp_root, started_ns=started_ns,
            finished_ns=finished_ns)
        self.assertEqual(extract(
            path, owned_directory=self.temp_root, started_ns=started_ns,
            finished_ns=finished_ns, expected_capture=capture), pcm)

        wrong_count = dict(capture, sample_frames=capture["sample_frames"] + 1)
        with self.assertRaises(smoke.SmokeBlocked):
            extract(path, owned_directory=self.temp_root, started_ns=started_ns,
                    finished_ns=finished_ns, expected_capture=wrong_count)
        wrong_digest = dict(capture, recording_sha256="0" * 64)
        with self.assertRaises(smoke.SmokeBlocked):
            extract(path, owned_directory=self.temp_root, started_ns=started_ns,
                    finished_ns=finished_ns, expected_capture=wrong_digest)
        path.write_bytes(path.read_bytes()[:-2])
        with self.assertRaises(smoke.SmokeBlocked):
            extract(path, owned_directory=self.temp_root, started_ns=started_ns,
                    finished_ns=time.time_ns() + 1_000_000_000,
                    expected_capture=capture)

    def test_route_receipt_requires_real_capture_files_and_ordered_evidence(self):
        manifest = route.load_manifest(self.write_manifest(), self.output)
        receipt_path, receipt = self.make_receipt(manifest)
        try:
            accepted = route.validate_receipt(manifest, self.output)["status"] == "pass"
        except route.QualificationError:
            accepted = False
        self.assertTrue(accepted, "complete P1 Kaede/P2 Moriya evidence must pass")
        receipt["active_input_frames"][1] += 1
        receipt_path.write_text(json.dumps(receipt), encoding="utf-8")
        receipt_path.chmod(0o600)
        with self.assertRaises(route.QualificationError):
            route.validate_receipt(manifest, self.output)

        receipt["active_input_frames"] = list(range(
            receipt["active_input_start_frame"],
            receipt["active_input_start_frame"] + len(route.ROUTE_MASKS)))
        receipt["active_input_rows"][9] = 0
        receipt_path.write_text(json.dumps(receipt), encoding="utf-8")
        receipt_path.chmod(0o600)
        with self.assertRaises(route.QualificationError):
            route.validate_receipt(manifest, self.output)

    def test_route_receipt_records_mode_prompt_as_nonpassing_interstitial(self):
        manifest = route.load_manifest(self.write_manifest(), self.output)
        receipt_path, receipt = self.make_receipt(manifest)
        work = self.output / ("work-" + receipt["invocation_id"]) / "captures"
        image = work / "ability-prompt.png"
        image.write_bytes(b"synthetic ability prompt frame")
        image.chmod(0o600)
        receipt["captures"].insert(5, {
            "stage": "p2-confirmed-character-selection",
            "token": "ability_prompt_interstitial",
            "recognized_text": "select speed or power mode",
            "relative_path": "captures/ability-prompt.png",
            "sha256": self.digest(image),
            "capture_frontend_elapsed_ms": 526,
            "capture_frontend_observer_warm": True,
            "binding": {
                "sample_sequence_interval": [671, 671],
                "successful_video_interval": [671, 671],
                "sampled_mask": 0, "guest_frame_sequence": 671,
                "exact_frame": "paused-during-route-capture",
            },
            "capture_pause": {
                "status": "resumed-after-capture",
                "pause_command": "PAUSE_TOGGLE",
                "pause_guest_frame_sequence": 671,
                "pause_video_sequence": 671,
                "guest_row_count_at_capture": 671,
                "guest_rows_stable_during_capture": True,
                "frame_advance_command": "FRAMEADVANCE",
                "resume_ack_guest_frame_sequence": 672,
                "resume_ack_sampled_mask": 0,
                "resume_command": "PAUSE_TOGGLE",
            },
        })
        receipt["ordered_checkpoints"].insert(6, "ability_prompt_interstitial")
        plan = route.first_match_capture_plan(670, 670, audio_window=False)
        pre_match_captures = [capture for capture in receipt["captures"]
                              if capture["stage"] not in {
                                  "first-match", "active-readiness",
                                  "active-match-before-exchange",
                                  "active-match-after-exchange"}]
        receipt["first_match_capture_schedule"]["frontend_budget"] = (
            route.first_match_frontend_budgets(plan, pre_match_captures))
        receipt["first_match_capture_schedule"]["runtime_frontend_budget_checks"][0][
            "budget"] = route.first_match_window_frontend_budget(
                2492, receipt["captures"][:7], audio_window=False)
        readiness = receipt["active_round_readiness"]
        baseline = receipt["captures"][6]
        ready_capture = receipt["captures"][7]
        before_poll = route.active_round_readiness_budget(
            2492, receipt["captures"][:7], audio_window=False,
            polls_remaining=route.MAX_ACTIVE_ROUND_READINESS_POLLS,
            future_capture_elapsed_overrides_ms=[
                route.ACTIVE_READINESS_CAPTURE_RESERVE_MS,
                route.ACTIVE_POST_EXCHANGE_CAPTURE_RESERVE_MS])
        readiness["budget_before_poll"] = before_poll
        readiness["polls"][0]["budget"] = before_poll
        readiness["budget_after_poll"] = route.active_round_readiness_budget(
            2852, receipt["captures"][:8], audio_window=False,
            polls_remaining=0,
            future_capture_elapsed_overrides_ms=[
                route.ACTIVE_POST_EXCHANGE_CAPTURE_RESERVE_MS])
        receipt["frame_budget_observation"] = route.route_frame_budget_observation(
            receipt["guest_frames"], receipt["captures"])
        receipt_path.write_text(json.dumps(receipt), encoding="utf-8")
        receipt_path.chmod(0o600)
        self.assertEqual(route.validate_receipt(manifest, self.output)["status"], "pass")

    def test_route_receipt_rejects_how_to_play_as_selection_and_requires_second_confirm(self):
        manifest = route.load_manifest(self.write_manifest(), self.output)
        receipt_path, receipt = self.make_receipt(manifest)
        receipt["captures"][1]["token"] = "character_select"
        receipt_path.write_text(json.dumps(receipt), encoding="utf-8")
        with self.assertRaises(route.QualificationError):
            route.validate_receipt(manifest, self.output)

        receipt["captures"][1]["token"] = "how_to_play"
        receipt["captures"][3]["token"] = "how_to_play"
        receipt_path.write_text(json.dumps(receipt), encoding="utf-8")
        with self.assertRaises(route.QualificationError):
            route.validate_receipt(manifest, self.output)

        receipt["captures"][3]["token"] = "active_match"
        receipt["selector_inputs"] = receipt["selector_inputs"][:6]
        receipt_path.write_text(json.dumps(receipt), encoding="utf-8")
        with self.assertRaises(route.QualificationError):
            route.validate_receipt(manifest, self.output)

    def test_route_receipt_binds_fresh_selection_to_kaede_before_confirm(self):
        manifest = route.load_manifest(self.write_manifest(), self.output)
        receipt_path, receipt = self.make_receipt(manifest)
        receipt["selector_inputs"][12]["guest_frame_start"] = 35
        receipt["selector_inputs"][12]["guest_frame_end"] = 35
        receipt_path.write_text(json.dumps(receipt), encoding="utf-8")
        with self.assertRaises(route.QualificationError):
            route.validate_receipt(manifest, self.output)

        receipt["selector_inputs"][12]["guest_frame_start"] = 37
        receipt["selector_inputs"][12]["guest_frame_end"] = 37
        receipt["selection_target"]["player2"] = "Hibiki"
        receipt_path.write_text(json.dumps(receipt), encoding="utf-8")
        with self.assertRaises(route.QualificationError):
            route.validate_receipt(manifest, self.output)

        receipt["selection_target"]["player2"] = "Moriya"
        receipt["captures"][3]["selector_cursor_evidence"]["p1_slot"] = \
            "first-row-right"
        receipt_path.write_text(json.dumps(receipt), encoding="utf-8")
        with self.assertRaises(route.QualificationError):
            route.validate_receipt(manifest, self.output)

    def test_route_receipt_rejects_p1_confirmation_before_p2(self):
        manifest = route.load_manifest(self.write_manifest(), self.output)
        receipt_path, receipt = self.make_receipt(manifest)
        receipt["selector_inputs"][10]["guest_frame_start"] = 39
        receipt["selector_inputs"][10]["guest_frame_end"] = 39
        receipt["selector_inputs"][12]["guest_frame_start"] = 37
        receipt["selector_inputs"][12]["guest_frame_end"] = 37
        receipt_path.write_text(json.dumps(receipt), encoding="utf-8")
        with self.assertRaises(route.QualificationError):
            route.validate_receipt(manifest, self.output)

    def test_route_receipt_requires_startup_witness_and_frame_indexed_selector_inputs(self):
        manifest = route.load_manifest(self.write_manifest(), self.output)
        receipt_path, receipt = self.make_receipt(manifest)
        receipt["selector_inputs"][2]["guest_frame_start"] = \
            receipt["selector_inputs"][1]["guest_frame_start"]
        receipt_path.write_text(json.dumps(receipt), encoding="utf-8")
        with self.assertRaises(route.QualificationError):
            route.validate_receipt(manifest, self.output)

        receipt["selector_inputs"][2]["guest_frame_start"] = 15
        del receipt["startup_ready"]
        receipt_path.write_text(json.dumps(receipt), encoding="utf-8")
        with self.assertRaises(route.QualificationError):
            route.validate_receipt(manifest, self.output)

    def test_route_receipt_rejects_changed_capture_bytes(self):
        manifest = route.load_manifest(self.write_manifest(), self.output)
        _receipt_path, receipt = self.make_receipt(manifest)
        target = self.output / ("work-" + receipt["invocation_id"]) / \
            receipt["captures"][0]["relative_path"]
        target.write_bytes(b"changed after capture")
        with self.assertRaises(route.QualificationError):
            route.validate_receipt(manifest, self.output)

    def test_visual_effect_requires_change_in_the_bound_p1_region(self):
        width, height, channels = 320, 224, 3
        empty = bytes(width * height * channels)
        changed = bytearray(empty)
        for y in range(height * 2 // 5, height * 19 // 20, 2):
            for x in range(width // 8, width * 5 // 8, 2):
                offset = (y * width + x) * channels
                changed[offset:offset + channels] = b"\xff\xff\xff"
        decoded = (width, height, channels, empty)
        later = (width, height, channels, bytes(changed))
        class Smoke:
            class SmokeBlocked(RuntimeError):
                stage = "video"
        with mock.patch.object(route, "load_smoke", return_value=Smoke):
            with mock.patch.object(Smoke, "decode_png", side_effect=[decoded, later], create=True):
                result = route.visual_effect({"_path": "a"}, {"_path": "b"}, Smoke)
        self.assertGreaterEqual(result["changed_fraction"], 0.01)
        with mock.patch.object(Smoke, "decode_png", side_effect=[decoded, decoded], create=True):
            with self.assertRaises(route.QualificationError):
                route.visual_effect({"_path": "a"}, {"_path": "b"}, Smoke)

    def test_public_outcome_is_a_fixed_three_value_contract(self):
        self.assertEqual(route.public_outcome("pass"), 'LB2_LOCAL_ROUTE {"outcome":"pass"}')
        self.assertEqual(route.public_outcome("blocked_or_unknown"),
                         'LB2_LOCAL_ROUTE {"outcome":"blocked_or_unknown"}')
        self.assertEqual(route.public_outcome("anything-else"),
                         'LB2_LOCAL_ROUTE {"outcome":"fail"}')

    def test_no_launch_route_receipt_cli_revalidates_generated_evidence_read_only(self):
        manifest_path = self.write_manifest()
        manifest = route.load_manifest(manifest_path, self.output)
        receipt_path, receipt = self.make_receipt(manifest)
        public = io.StringIO()
        diagnostic = io.StringIO()
        process_listing_queries = []
        real_run = route.subprocess.run

        def run_without_host_process_listing(command, *args, **kwargs):
            argv = [str(item) for item in command] if isinstance(command, (list, tuple)) else [str(command)]
            if argv and (argv[0] in {"/bin/ps", "ps", "pgrep"} or
                         Path(argv[0]).name in {"ps", "pgrep"}):
                process_listing_queries.append(argv)
                raise AssertionError("no-launch receipt validation queried host process state")
            return real_run(command, *args, **kwargs)

        argv = ["--mode", "route", "--input-manifest", str(manifest_path),
                "--output-dir", str(self.output), "--validate-receipt"]
        with mock.patch.object(route, "run_route",
                               side_effect=AssertionError("validator launched route")), \
             mock.patch.object(route, "run_audio_qualification",
                               side_effect=AssertionError("validator launched audio")), \
             mock.patch.object(route, "run_fresh_state_qualification",
                               side_effect=AssertionError("validator launched state")), \
             mock.patch.object(route.subprocess, "run",
                               side_effect=run_without_host_process_listing), \
             mock.patch("sys.stdout", public), mock.patch("sys.stderr", diagnostic):
            self.assertEqual(route.main(argv), 0)
        self.assertEqual(public.getvalue(), 'LB2_LOCAL_ROUTE {"outcome":"pass"}\n')
        self.assertEqual(diagnostic.getvalue(), "")
        self.assertEqual(process_listing_queries, [])

        duplicate = json.dumps(receipt, separators=(",", ":"))[:-1] + \
            ',"status":"pass"}'
        receipt_path.write_text(duplicate, encoding="utf-8")
        receipt_path.chmod(0o600)
        public = io.StringIO()
        with mock.patch("sys.stdout", public), mock.patch("sys.stderr", diagnostic):
            self.assertEqual(route.main(argv), 1)
        self.assertEqual(public.getvalue(), 'LB2_LOCAL_ROUTE {"outcome":"fail"}\n')
        self.assertEqual(diagnostic.getvalue(), "")
        self.assertNotIn(str(self.game), public.getvalue() + diagnostic.getvalue())

        receipt_path.unlink()
        public = io.StringIO()
        with mock.patch("sys.stdout", public), mock.patch("sys.stderr", diagnostic):
            self.assertEqual(route.main(argv), 1)
        self.assertEqual(public.getvalue(), 'LB2_LOCAL_ROUTE {"outcome":"fail"}\n')
        self.assertFalse(receipt_path.exists(), "validation must not create failure receipts")

    def test_validate_receipt_cli_dispatches_each_required_channel_without_running(self):
        manifest_path = self.repo_root / "local" / "generated manifest.json"
        modes = (
            ("route", "validate_receipt"),
            ("audio", "validate_audio_receipt"),
            ("continuation", "validate_fresh_state_receipt"),
            ("policies", "validate_fresh_state_receipt"),
            ("input-compatibility", "validate_input_compatibility_receipt"),
        )
        for mode, validator_name in modes:
            with self.subTest(mode=mode):
                public = io.StringIO()
                diagnostic = io.StringIO()
                manifest = {"synthetic": "generated-only"}
                validators = ["validate_receipt", "validate_audio_receipt",
                              "validate_fresh_state_receipt",
                              "validate_input_compatibility_receipt"]
                patches = [mock.patch.object(route, name, return_value={"status": "pass"})
                           for name in validators]
                with mock.patch.object(route, "require_private_output",
                                       return_value=self.output), \
                     mock.patch.object(route, "load_manifest", return_value=manifest), \
                     mock.patch.object(route, "load_smoke", return_value=object()) as smoke, \
                     mock.patch.object(route, "run_route",
                                       side_effect=AssertionError("receipt check ran route")), \
                     mock.patch.object(route, "run_audio_qualification",
                                       side_effect=AssertionError("receipt check ran audio")), \
                     mock.patch.object(route, "run_fresh_state_qualification",
                                       side_effect=AssertionError("receipt check ran state")), \
                     mock.patch.object(route, "run_input_compatibility",
                                       side_effect=AssertionError("receipt check ran tracer")), \
                     mock.patch("sys.stdout", public), mock.patch("sys.stderr", diagnostic):
                    with patches[0] as route_validator, patches[1] as audio_validator, \
                         patches[2] as state_validator, patches[3] as input_compat_validator:
                        result = route.main(["--mode", mode, "--input-manifest",
                                             str(manifest_path), "--output-dir",
                                             str(self.output), "--validate-receipt"])
                self.assertEqual(result, 0)
                self.assertEqual(diagnostic.getvalue(), "")
                expected_label = {"route": "LB2_LOCAL_ROUTE", "audio": "LB2_LOCAL_AUDIO",
                                  "continuation": "LB2_LOCAL_CONTINUATION",
                                  "policies": "LB2_LOCAL_POLICIES",
                                  "input-compatibility": "LB2_INPUT_COMPATIBILITY"}[mode]
                self.assertEqual(public.getvalue(),
                                 f'{expected_label} {{"outcome":"pass"}}\n')
                called = {"validate_receipt": route_validator,
                          "validate_audio_receipt": audio_validator,
                          "validate_fresh_state_receipt": state_validator,
                          "validate_input_compatibility_receipt": input_compat_validator}
                self.assertEqual([name for name, validator in called.items()
                                  if validator.called], [validator_name])
                if mode in {"continuation", "policies"}:
                    state_validator.assert_called_once_with(
                        manifest, self.output, mode, smoke.return_value)
                if mode == "input-compatibility":
                    input_compat_validator.assert_called_once_with(
                        manifest, self.output, smoke.return_value)

    def test_input_compatibility_identity_failure_writes_typed_receipt(self):
        manifest_path = self.repo_root / "local" / "stale compatibility manifest.json"
        public = io.StringIO()
        diagnostic = io.StringIO()
        with mock.patch.object(route, "require_private_output",
                               return_value=self.output), \
             mock.patch.object(route, "load_manifest",
                               side_effect=route.QualificationError(
                                   "identity", "build-identity-mismatch")) as load_manifest, \
             mock.patch.object(route, "run_input_compatibility",
                               side_effect=AssertionError("identity failure launched tracer")), \
             mock.patch("sys.stdout", public), mock.patch("sys.stderr", diagnostic):
            result = route.main(["--mode", "input-compatibility", "--input-manifest",
                                 str(manifest_path), "--output-dir", str(self.output)])

        self.assertEqual(result, 1)
        self.assertEqual(public.getvalue(),
                         'LB2_INPUT_COMPATIBILITY {"outcome":"fail"}\n')
        self.assertEqual(diagnostic.getvalue(), "")
        load_manifest.assert_called_once_with(manifest_path, None, allow_current_code=True)
        receipt_path = self.output / route.INPUT_COMPAT_RECEIPT_NAME
        receipt = route._strict_private_json(receipt_path.read_bytes(), 64 * 1024)
        self.assertEqual(receipt["schema"], route.INPUT_COMPAT_RECEIPT_SCHEMA)
        self.assertEqual(receipt["mode"], "input-compatibility")
        self.assertEqual(receipt["status"], "fail")
        self.assertEqual(receipt["failure"], {
            "stage": "identity", "reason": "build-identity-mismatch"})
        self.assertEqual(receipt["identity"], {"game_sha256": None, "bios_sha256": None})

    def test_input_compatibility_preflight_is_read_only_and_reports_identity_failure(self):
        manifest_path = self.repo_root / "local" / "stale compatibility manifest.json"
        public = io.StringIO()
        diagnostic = io.StringIO()
        with mock.patch.object(route, "require_private_output",
                               side_effect=AssertionError("preflight touched output")), \
             mock.patch.object(route, "load_manifest",
                               side_effect=route.QualificationError(
                                   "identity", "build-identity-mismatch")) as load_manifest, \
             mock.patch.object(route, "run_input_compatibility",
                               side_effect=AssertionError("preflight launched tracer")), \
             mock.patch("sys.stdout", public), mock.patch("sys.stderr", diagnostic):
            result = route.main(["--mode", "input-compatibility", "--input-manifest",
                                 str(manifest_path), "--preflight-only", "--build-preset",
                                 "owned-debug-isolated"])

        self.assertEqual(result, 1)
        self.assertEqual(public.getvalue(),
                         'LB2_INPUT_COMPATIBILITY_PREFLIGHT '
                         '{"outcome":"fail","reason":"core-identity-mismatch"}\n')
        self.assertEqual(diagnostic.getvalue(), "")
        load_manifest.assert_called_once_with(manifest_path, None, allow_current_code=True)
        self.assertFalse((self.output / route.INPUT_COMPAT_RECEIPT_NAME).exists())

    def test_input_compatibility_preflight_passes_without_creating_outputs(self):
        manifest_path = self.repo_root / "local" / "compatibility manifest.json"
        public = io.StringIO()
        with mock.patch.object(route, "require_private_output",
                               side_effect=AssertionError("preflight touched output")), \
             mock.patch.object(route, "load_manifest",
                               return_value=self.preflight_manifest) as load_manifest, \
             mock.patch.object(route, "run_input_compatibility",
                               side_effect=AssertionError("preflight launched tracer")), \
             mock.patch("sys.stdout", public):
            result = route.main(["--mode", "input-compatibility", "--input-manifest",
                                 str(manifest_path), "--preflight-only", "--build-preset",
                                 "owned-debug-isolated"])

        self.assertEqual(result, 0)
        self.assertEqual(public.getvalue(),
                         'LB2_INPUT_COMPATIBILITY_PREFLIGHT {"outcome":"pass"}\n')
        load_manifest.assert_called_once_with(manifest_path, None, allow_current_code=True)
        self.assertFalse((self.output / route.INPUT_COMPAT_RECEIPT_NAME).exists())

    def test_input_compatibility_preflight_rejects_build_preset_over_pinned_cores(self):
        manifest_path = self.repo_root / "local" / "compatibility manifest.json"
        presets = self.repo_root / "CMakePresets.json"
        public = io.StringIO()
        unsafe_directories = ("${sourceDir}/build/owned-debug",
                              "${sourceDir}/build/owned-debug/nested")
        for binary_dir in unsafe_directories:
            with self.subTest(binary_dir=binary_dir):
                presets.write_text(json.dumps({
                    "configurePresets": [{"name": "owned-debug-isolated",
                                          "binaryDir": binary_dir}],
                    "buildPresets": [{"name": "owned-debug-isolated",
                                      "configurePreset": "owned-debug-isolated"}],
                }), encoding="utf-8")
                public.seek(0)
                public.truncate(0)
                with mock.patch.object(route, "require_private_output",
                                       side_effect=AssertionError("preflight touched output")), \
                     mock.patch.object(route, "load_manifest",
                                       return_value=self.preflight_manifest), \
                     mock.patch.object(route, "run_input_compatibility",
                                       side_effect=AssertionError("preflight launched tracer")), \
                     mock.patch("sys.stdout", public):
                    result = route.main(["--mode", "input-compatibility", "--input-manifest",
                                         str(manifest_path), "--preflight-only", "--build-preset",
                                         "owned-debug-isolated"])

                self.assertEqual(result, 1)
                self.assertEqual(public.getvalue(),
                                 'LB2_INPUT_COMPATIBILITY_PREFLIGHT '
                                 '{"outcome":"fail","reason":"unsafe-build-directory"}\n')
                self.assertFalse((self.output / route.INPUT_COMPAT_RECEIPT_NAME).exists())

    def test_input_compatibility_preflight_rejects_inherited_output_redirect(self):
        manifest_path = self.repo_root / "local" / "compatibility manifest.json"
        public = io.StringIO()
        redirects = (
            ("cacheVariables", "CMAKE_LIBRARY_OUTPUT_DIRECTORY"),
            ("cacheVariables", "CMAKE_PROJECT_TOP_LEVEL_INCLUDES"),
            ("cacheVariables", "CMAKE_USER_MAKE_RULES_OVERRIDE_C"),
            ("environment", "CMAKE_PROJECT_GLUEYNEO_INCLUDE"),
        )
        for section, variable in redirects:
            with self.subTest(section=section, variable=variable):
                (self.repo_root / "CMakePresets.json").write_text(json.dumps({
                    "configurePresets": [
                        {"name": "owned-debug",
                         "binaryDir": "${sourceDir}/build/owned-debug",
                         section: {variable: "${sourceDir}/build/owned-debug"}},
                        {"name": "owned-debug-isolated", "inherits": "owned-debug",
                         "binaryDir": "${sourceDir}/build/owned-debug-isolated"},
                    ],
                    "buildPresets": [{"name": "owned-debug-isolated",
                                      "configurePreset": "owned-debug-isolated"}],
                }), encoding="utf-8")
                public.seek(0)
                public.truncate(0)
                with mock.patch.object(route, "require_private_output",
                                       side_effect=AssertionError("preflight touched output")), \
                     mock.patch.object(route, "load_manifest",
                                       return_value=self.preflight_manifest), \
                     mock.patch.object(route, "run_input_compatibility",
                                       side_effect=AssertionError("preflight launched tracer")), \
                     mock.patch("sys.stdout", public):
                    result = route.main(["--mode", "input-compatibility", "--input-manifest",
                                         str(manifest_path), "--preflight-only", "--build-preset",
                                         "owned-debug-isolated"])

                self.assertEqual(result, 1)
                self.assertEqual(
                    public.getvalue(),
                    'LB2_INPUT_COMPATIBILITY_PREFLIGHT '
                    '{"outcome":"fail","reason":"unsafe-build-directory"}\n')
                self.assertFalse((self.output / route.INPUT_COMPAT_RECEIPT_NAME).exists())

    def test_input_compatibility_preflight_rejects_unresolved_cmake_environment_path(self):
        manifest_path = self.repo_root / "local" / "compatibility manifest.json"
        (self.repo_root / "CMakePresets.json").write_text(json.dumps({
            "configurePresets": [{"name": "owned-debug-isolated",
                                  "binaryDir": "${sourceDir}/build/$env{SUBDIR}"}],
            "buildPresets": [{"name": "owned-debug-isolated",
                              "configurePreset": "owned-debug-isolated"}],
        }), encoding="utf-8")
        public = io.StringIO()
        with mock.patch.object(route, "require_private_output",
                               side_effect=AssertionError("preflight touched output")), \
             mock.patch.object(route, "load_manifest",
                               return_value=self.preflight_manifest), \
             mock.patch.object(route, "run_input_compatibility",
                               side_effect=AssertionError("preflight launched tracer")), \
             mock.patch("sys.stdout", public):
            result = route.main(["--mode", "input-compatibility", "--input-manifest",
                                 str(manifest_path), "--preflight-only", "--build-preset",
                                 "owned-debug-isolated"])

        self.assertEqual(result, 1)
        self.assertEqual(public.getvalue(),
                         'LB2_INPUT_COMPATIBILITY_PREFLIGHT '
                         '{"outcome":"fail","reason":"invalid-build-preset"}\n')
        self.assertFalse((self.output / route.INPUT_COMPAT_RECEIPT_NAME).exists())

    def test_input_compatibility_preflight_suppresses_unexpected_error_details(self):
        manifest_path = self.repo_root / "local" / "compatibility manifest.json"
        public = io.StringIO()
        diagnostic = io.StringIO()
        with mock.patch.object(route, "require_private_output",
                               side_effect=AssertionError("preflight touched output")), \
             mock.patch.object(route, "load_manifest",
                               side_effect=OSError("unexpected private path detail")), \
             mock.patch("sys.stdout", public), mock.patch("sys.stderr", diagnostic):
            result = route.main(["--mode", "input-compatibility", "--input-manifest",
                                 str(manifest_path), "--preflight-only", "--build-preset",
                                 "owned-debug-isolated"])

        self.assertEqual(result, 1)
        self.assertEqual(public.getvalue(),
                         'LB2_INPUT_COMPATIBILITY_PREFLIGHT '
                         '{"outcome":"fail","reason":"unexpected-preflight-error"}\n')
        self.assertEqual(diagnostic.getvalue(), "")
        self.assertNotIn("unexpected private path detail", public.getvalue())
        self.assertNotIn("unexpected private path detail", diagnostic.getvalue())
        self.assertFalse((self.output / route.INPUT_COMPAT_RECEIPT_NAME).exists())

    def test_cli_requires_output_dir_for_non_preflight_execution(self):
        with self.assertRaises(SystemExit) as raised:
            route.main(["--mode", "input-compatibility", "--input-manifest",
                        str(self.repo_root / "local" / "manifest.json")])
        self.assertEqual(raised.exception.code, 2)

    def test_cli_rejects_empty_paths_and_preserves_paths_with_spaces(self):
        for option in ("--input-manifest", "--output-dir"):
            argv = ["--input-manifest", str(self.repo_root / "manifest.json"),
                    "--output-dir", str(self.output)]
            argv[argv.index(option) + 1] = ""
            with self.subTest(option=option), \
                 mock.patch.object(route, "run_route") as run_route:
                with self.assertRaises(SystemExit) as raised:
                    route.main(argv)
                self.assertEqual(raised.exception.code, 2)
                run_route.assert_not_called()

        manifest_path = self.repo_root / "local" / "manifest with spaces.json"
        output_path = self.repo_root / "local" / "qualification" / "phase09" / \
            "receipts with spaces"
        observed = {}

        def accept_output(path, *, create=True):
            observed["output"] = path
            observed["create_output"] = create
            return self.output

        def accept_manifest(path, output):
            observed["manifest"] = path
            observed["loaded_output"] = output
            return {"game_zip": {}, "bios_zip": {}}

        with mock.patch.object(route, "require_private_output", side_effect=accept_output), \
             mock.patch.object(route, "load_manifest", side_effect=accept_manifest), \
             mock.patch.object(route, "load_smoke", return_value=object()), \
             mock.patch.object(route, "run_route", return_value={"status": "pass"}), \
             mock.patch("sys.stdout", new_callable=io.StringIO):
            result = route.main(["--mode", "route", "--input-manifest", str(manifest_path),
                                 "--output-dir", str(output_path)])

        self.assertEqual(result, 0)
        self.assertEqual(observed["manifest"], manifest_path)
        self.assertEqual(observed["output"], output_path)
        self.assertTrue(observed["create_output"])
        self.assertEqual(observed["loaded_output"], self.output)

    def test_audio_mode_dispatches_to_pair_runner_and_emits_fixed_outcome(self):
        manifest_path = self.repo_root / "local" / "audio manifest with spaces.json"
        output_path = self.repo_root / "local" / "qualification" / "phase09" / \
            "audio output with spaces"
        manifest = {"synthetic": "manifest"}
        smoke = object()
        public = io.StringIO()
        diagnostic = io.StringIO()
        with mock.patch.object(route, "require_private_output", return_value=self.output), \
             mock.patch.object(route, "load_manifest", return_value=manifest), \
             mock.patch.object(route, "load_smoke", return_value=smoke), \
             mock.patch.object(route, "run_route") as single_route, \
             mock.patch.object(route, "run_audio_qualification",
                               return_value={"status": "pass"}, create=True) as audio_pair, \
             mock.patch("sys.stdout", public), mock.patch("sys.stderr", diagnostic):
            try:
                result = route.main(["--mode", "audio", "--input-manifest",
                                     str(manifest_path), "--output-dir",
                                     str(output_path)])
            except SystemExit as error:
                result = error.code

        self.assertEqual(result, 0, "audio mode must accept its bounded CLI invocation")
        self.assertEqual(public.getvalue(), 'LB2_LOCAL_AUDIO {"outcome":"pass"}\n')
        audio_pair.assert_called_once_with(manifest, self.output, smoke)
        single_route.assert_not_called()

    def generated_fresh_state_scene_evidence(self, task01_receipt_digest="b" * 64):
        manifest = self.make_manifest_value()
        manifest["_manifest_sha256"] = "f" * 64
        task01_output = self.output.parent / "fresh-scene-task01"
        task01_output.mkdir(mode=0o700, exist_ok=True)
        task01_manifest_digest = "a" * 64
        audio_manifest_digest = "c" * 64
        stable = {key: digest * 64 for key, digest in zip(
            route.TASK01_STABLE_IDENTITY_FIELDS, "defabc8")}
        binding_tool = self.repo_root / "tools" / "mvs" / "bind_lb2_audio_route.py"
        binding_tool.parent.mkdir(parents=True, exist_ok=True)
        binding_tool.write_bytes(b"synthetic current audio binding tool")
        binding_tool.chmod(0o600)
        identity = {
            "route_id": route.ROUTE_ID,
            "task01_manifest_sha256": task01_manifest_digest,
            "task01_receipt_sha256": task01_receipt_digest,
            "audio_manifest_sha256": audio_manifest_digest,
            "binding_tool_sha256": self.digest(binding_tool),
            "task01_runtime_config_sha256": "1" * 64,
            "stable_identity_sha256": stable,
            "task01_active_input_start_frame": 11,
        }
        receipt = {
            "invocation_id": "a" * 32,
            "guest_frames": 50,
            "active_input_start_frame": 11,
            "active_input_rows": list(route.ROUTE_MASKS),
            "active_input_frames": list(range(11, 51)),
        }
        binding = {
            **identity,
            "_task01_receipt": receipt,
            "_task01_output": task01_output,
        }
        start_path = self.output / route.BINDING_START_NAME
        start_path.write_text(json.dumps({
            "schema": route.BINDING_SCHEMA, "status": "ready",
            "identity": identity, "created_at_ns": 1,
        }), encoding="utf-8")
        start_path.chmod(0o600)
        action_receipt_path = self.output / "action" / route.RECEIPT_NAME
        omission_receipt_path = self.output / "omission" / route.RECEIPT_NAME
        action_receipt_path.parent.mkdir(mode=0o700, exist_ok=True)
        omission_receipt_path.parent.mkdir(mode=0o700, exist_ok=True)
        action_receipt_path.write_bytes(b"synthetic current action receipt")
        omission_receipt_path.write_bytes(b"synthetic current omission receipt")
        action_receipt_path.chmod(0o600)
        omission_receipt_path.chmod(0o600)
        audio_receipt_path = self.output / route.AUDIO_RECEIPT_NAME
        audio_receipt_path.write_bytes(b"synthetic current audio receipt")
        audio_receipt_path.chmod(0o600)
        audio_receipt = {"runs": {
            "action": {"active_start_alignment": {"neutral_guest_frames": []}},
            "omission": {"active_start_alignment": {"neutral_guest_frames": []}},
        }}
        result = {
            "schema": route.BINDING_SCHEMA, "status": "pass", "identity": identity,
            "task01_active_input_start_frame": 11,
            "action_active_input_start_frame": 11,
            "omission_active_input_start_frame": 11,
            "action_neutral_alignment_rows": [], "omission_neutral_alignment_rows": [],
            "audio_receipt_sha256": self.digest(audio_receipt_path),
            "action_receipt_sha256": self.digest(action_receipt_path),
            "omission_receipt_sha256": self.digest(omission_receipt_path),
            "task01_selector_sequence_matches": True,
            "action_prefix_matches_task01": True,
            "omission_differs_only_at_a_frame": True,
            "fresh_active_hud_per_audio_child": True,
            "completed_at_ns": 2,
        }
        result_path = self.output / route.BINDING_RESULT_NAME
        result_path.write_text(json.dumps(result), encoding="utf-8")
        result_path.chmod(0o600)
        route_rows = ([{"sequence": sequence, "sampled_mask": 0}
                       for sequence in range(1, 11)] +
                      [{"sequence": 11 + index, "sampled_mask": mask}
                       for index, mask in enumerate(route.ROUTE_MASKS)])
        task01_work = task01_output / ("work-" + receipt["invocation_id"])
        task01_work.mkdir(mode=0o700, exist_ok=True)
        route_log = task01_work / "process-output.log"
        route_log.write_text("".join(
            "glueyneo: MVS audio frame: " +
            f"{row['sequence']} {row['sampled_mask']} 202752 2 0 " + "0 " * 13 + "\n"
            for row in route_rows), encoding="utf-8")
        route_log.chmod(0o600)
        importer = self.repo_root / "build" / "owned-debug" / "mvs_importer"
        importer.parent.mkdir(parents=True, exist_ok=True)
        importer.write_bytes(b"synthetic current importer")
        importer.chmod(0o700)
        return manifest, binding, audio_receipt, route_rows, identity, route_log

    def build_generated_fresh_state_scene(self, **kwargs):
        evidence = self.generated_fresh_state_scene_evidence(**kwargs)
        manifest, binding, audio_receipt, _route_rows, _identity, _route_log = evidence
        smoke = mock.Mock()
        smoke.SmokeBlocked = RuntimeError
        smoke.parse_frontend_audio_frame_records.return_value = _route_rows
        with mock.patch.object(route, "task01_audio_start_binding", return_value=binding), \
             mock.patch.object(route, "validate_audio_receipt", return_value=audio_receipt):
            scene = route.phase09_fresh_state_scene(manifest, self.output, smoke)
        return scene

    def test_phase09_fresh_scene_uses_current_route_boundary_and_suffix(self):
        scene = self.build_generated_fresh_state_scene()
        self.assertEqual(scene["capture_policy"], route.FRESH_STATE_CAPTURE_POLICY)
        self.assertEqual(scene["suffix_policy"], route.FRESH_STATE_SUFFIX_POLICY)
        self.assertEqual(scene["capture_frame"], 50)
        self.assertEqual(scene["masks"][50], 0)
        self.assertEqual(scene["masks"][47:51], [0, 0, 0, 0])
        self.assertEqual(scene["suffix_masks"], [0x20, 0, 0x40, 0])
        self.assertNotEqual(scene["suffix_masks"], scene["masks"][47:51])
        self.assertEqual(scene["masks"][51:55], scene["suffix_masks"])
        self.assertEqual(set(scene["parent_receipts"]),
                         set(route.FRESH_STATE_PARENT_RECEIPT_FIELDS))

    def test_phase09_fresh_scene_binds_current_parent_receipt_identity(self):
        baseline = self.build_generated_fresh_state_scene()
        changed = self.build_generated_fresh_state_scene(
            task01_receipt_digest="9" * 64)
        self.assertNotEqual(baseline["scene_sha256"], changed["scene_sha256"])
        self.assertNotEqual(baseline["route_audio_binding_sha256"],
                            changed["route_audio_binding_sha256"])

    def test_phase09_fresh_scene_binds_current_importer_identity(self):
        evidence = self.generated_fresh_state_scene_evidence()
        manifest, binding, audio_receipt, route_rows, _identity, _route_log = evidence
        smoke = mock.Mock()
        smoke.SmokeBlocked = RuntimeError
        smoke.parse_frontend_audio_frame_records.return_value = route_rows
        importer = self.repo_root / "build" / "owned-debug" / "mvs_importer"
        with mock.patch.object(route, "task01_audio_start_binding", return_value=binding), \
             mock.patch.object(route, "validate_audio_receipt", return_value=audio_receipt):
            baseline = route.phase09_fresh_state_scene(manifest, self.output, smoke)
            importer.write_bytes(b"synthetic changed importer")
            importer.chmod(0o700)
            changed = route.phase09_fresh_state_scene(manifest, self.output, smoke)
        self.assertNotEqual(baseline["importer_sha256"], changed["importer_sha256"])
        self.assertNotEqual(baseline["scene_sha256"], changed["scene_sha256"])

    def test_fresh_state_receipt_rejects_report_from_old_importer(self):
        evidence = self.generated_fresh_state_scene_evidence()
        manifest, binding, audio_receipt, route_rows, _identity, _route_log = evidence
        smoke = mock.Mock()
        smoke.SmokeBlocked = RuntimeError
        smoke.parse_frontend_audio_frame_records.return_value = route_rows
        importer = self.repo_root / "build" / "owned-debug" / "mvs_importer"
        with mock.patch.object(route, "task01_audio_start_binding", return_value=binding), \
             mock.patch.object(route, "validate_audio_receipt", return_value=audio_receipt):
            old_scene = route.phase09_fresh_state_scene(manifest, self.output, smoke)
            importer.write_bytes(b"synthetic current importer after rebuild")
            importer.chmod(0o700)
            current_scene = route.phase09_fresh_state_scene(manifest, self.output, smoke)

        invocation_id = "a" * 24
        current_identity = route._fresh_state_source_identity(
            manifest, self.output, smoke, current_scene)
        report_identity = {key: current_identity.get(key, "1" * 64)
                           for key in route.FRESH_STATE_REPORT_IDENTITY_FIELDS}
        report_identity["importer_sha256"] = old_scene["importer_sha256"]
        report_result = {
            "identity": report_identity,
            "private_continuation": {
                "phase09_scene": route._fresh_state_scene_report(current_scene),
            },
        }
        report = {"status": "pass", "mode": "private-state",
                  "invocation_id": invocation_id, "result": report_result}
        report_bytes = json.dumps(report, separators=(",", ":")).encode("utf-8")
        workspace = route.fresh_state_workspace_root(self.output)
        relative_report = f"phase09-continuation-{invocation_id}/report.json"
        attempt = workspace / f"phase09-continuation-{invocation_id}"
        attempt.mkdir(mode=0o700)
        report_path = attempt / "report.json"
        report_path.write_bytes(report_bytes)
        report_path.chmod(0o600)
        receipt = {
            "schema": route.FRESH_STATE_RECEIPT_SCHEMA,
            "mode": "continuation", "status": "pass",
            "invocation_id": invocation_id,
            "source_identity": current_identity,
            "private_report": relative_report,
            "private_report_sha256": hashlib.sha256(report_bytes).hexdigest(),
            "private_report_bytes": len(report_bytes), "completed_at_ns": 1,
        }
        with mock.patch.object(route, "phase09_fresh_state_scene",
                               return_value=current_scene), \
             mock.patch.object(route, "_fresh_state_result_contract", return_value=True):
            with self.assertRaises(route.QualificationError) as stale:
                route.validate_fresh_state_receipt(
                    manifest, self.output, "continuation", smoke, receipt)
        self.assertEqual(stale.exception.reason,
                         "fresh-state-report-scene-identity-stale")

    def test_policy_source_identity_separately_binds_public_writer_and_native_runner(self):
        evidence = self.generated_fresh_state_scene_evidence()
        manifest, _binding, _audio, _rows, _identity, _log = evidence
        runner = self.repo_root / "sdk_state_process"
        generator = self.repo_root / "sdk_save_process"
        for path in (runner, generator):
            path.write_bytes(path.name.encode())
            path.chmod(0o700)
        smoke = mock.Mock(PUBLIC_SAVE_GUEST_SHA256="9cefb11420e190f5902e8861f5becda1c63c7ccd988118d7d93dc814a1b36690")
        scene = self.build_generated_fresh_state_scene()
        with mock.patch.object(route, "phase09_independent_state_runner_path", return_value=runner):
            first = route._fresh_state_source_identity(manifest, self.output, smoke, scene, mode="policies")
            generator.write_bytes(b"updated auxiliary public generator")
            second = route._fresh_state_source_identity(manifest, self.output, smoke, scene, mode="policies")
            runner.write_bytes(b"updated independent state runner")
            third = route._fresh_state_source_identity(manifest, self.output, smoke, scene, mode="policies")
            generator.unlink()
            with self.assertRaises(route.QualificationError):
                route._fresh_state_source_identity(manifest, self.output, smoke, scene, mode="policies")
        self.assertNotEqual(first["public_writer_generator_sha256"], second["public_writer_generator_sha256"])
        self.assertNotEqual(second["independent_state_runner_sha256"], third["independent_state_runner_sha256"])
        self.assertEqual(first["content_sha256"], manifest["game_zip"]["sha256"])
        self.assertNotEqual(first["content_sha256"], first["public_writer_content_sha256"])

    def test_phase09_fresh_scene_rejects_missing_or_stale_audio_binding_result(self):
        evidence = self.generated_fresh_state_scene_evidence()
        smoke = mock.Mock()
        smoke.SmokeBlocked = RuntimeError
        smoke.parse_frontend_audio_frame_records.return_value = evidence[3]
        (self.output / route.BINDING_RESULT_NAME).unlink()
        with mock.patch.object(route, "task01_audio_start_binding", return_value=evidence[1]), \
             mock.patch.object(route, "validate_audio_receipt", return_value=evidence[2]):
            with self.assertRaises(route.QualificationError) as missing:
                route.phase09_fresh_state_scene(evidence[0], self.output, smoke)
        self.assertEqual(missing.exception.stage, "receipt")
        evidence = self.generated_fresh_state_scene_evidence()
        stale_result = json.loads((self.output / route.BINDING_RESULT_NAME).read_text())
        stale_result["action_receipt_sha256"] = "0" * 64
        (self.output / route.BINDING_RESULT_NAME).write_text(json.dumps(stale_result))
        (self.output / route.BINDING_RESULT_NAME).chmod(0o600)
        with mock.patch.object(route, "task01_audio_start_binding", return_value=evidence[1]), \
             mock.patch.object(route, "validate_audio_receipt", return_value=evidence[2]):
            with self.assertRaises(route.QualificationError) as stale:
                route.phase09_fresh_state_scene(evidence[0], self.output, smoke)
        self.assertEqual(stale.exception.reason, "task01-audio-binding-result-invalid")

    def test_phase09_fresh_scene_rejects_observed_route_mask_mismatch(self):
        manifest, binding, audio_receipt, route_rows, _identity, route_log = \
            self.generated_fresh_state_scene_evidence()
        route_rows[10 + 9]["sampled_mask"] = 0
        route_log.write_text("".join(
            "glueyneo: MVS audio frame: " +
            f"{row['sequence']} {row['sampled_mask']} 202752 2 0 " + "0 " * 13 + "\n"
            for row in route_rows), encoding="utf-8")
        route_log.chmod(0o600)
        smoke = mock.Mock()
        smoke.SmokeBlocked = RuntimeError
        smoke.parse_frontend_audio_frame_records.return_value = route_rows
        with mock.patch.object(route, "task01_audio_start_binding", return_value=binding), \
             mock.patch.object(route, "validate_audio_receipt", return_value=audio_receipt):
            with self.assertRaises(route.QualificationError) as mismatch:
                route.phase09_fresh_state_scene(manifest, self.output, smoke)
        self.assertEqual(mismatch.exception.reason,
                         "task01-active-schedule-observation-differs")

    def test_phase09_fresh_scene_rejects_route_rows_after_capture_boundary(self):
        manifest, binding, audio_receipt, route_rows, _identity, route_log = \
            self.generated_fresh_state_scene_evidence()
        route_rows.append({"sequence": 51, "sampled_mask": 0})
        binding["_task01_receipt"]["guest_frames"] = 51
        route_log.write_text("".join(
            "glueyneo: MVS audio frame: " +
            f"{row['sequence']} {row['sampled_mask']} 202752 2 0 " + "0 " * 13 + "\n"
            for row in route_rows), encoding="utf-8")
        route_log.chmod(0o600)
        smoke = mock.Mock()
        smoke.SmokeBlocked = RuntimeError
        smoke.parse_frontend_audio_frame_records.return_value = route_rows
        with mock.patch.object(route, "task01_audio_start_binding", return_value=binding), \
             mock.patch.object(route, "validate_audio_receipt", return_value=audio_receipt):
            with self.assertRaises(route.QualificationError) as trailing_row:
                route.phase09_fresh_state_scene(manifest, self.output, smoke)
        self.assertEqual(trailing_row.exception.reason,
                         "phase09-neutral-capture-boundary-invalid")

    def test_fresh_state_modes_dispatch_to_current_manifest_runner(self):
        manifest_path = self.repo_root / "local" / "fresh manifest with spaces.json"
        output_path = self.repo_root / "local" / "qualification" / "phase09" / \
            "fresh output with spaces"
        manifest = {"synthetic": "manifest"}
        for mode, expected in (
                ("continuation", 'LB2_LOCAL_CONTINUATION {"outcome":"pass"}'),
                ("policies", 'LB2_LOCAL_POLICIES {"outcome":"pass"}')):
            with self.subTest(mode=mode):
                public = io.StringIO()
                with mock.patch.object(route, "require_private_output", return_value=self.output), \
                     mock.patch.object(route, "load_manifest", return_value=manifest), \
                     mock.patch.object(route, "load_smoke", return_value=object()), \
                     mock.patch.object(route, "run_fresh_state_qualification",
                                       return_value={"status": "pass"}) as runner, \
                     mock.patch("sys.stdout", public):
                    result = route.main(["--mode", mode, "--input-manifest",
                                         str(manifest_path), "--output-dir",
                                         str(output_path)])
                self.assertEqual(result, 0)
                self.assertEqual(public.getvalue(), expected + "\n")
                runner.assert_called_once_with(manifest, self.output, mock.ANY, mode)

    def test_fresh_state_early_failure_writes_current_receipt_schema(self):
        manifest_path = self.repo_root / "local" / "fresh manifest.json"
        output_path = self.repo_root / "local" / "qualification" / "phase09" / "output"
        public = io.StringIO()
        with mock.patch.object(route, "require_private_output", return_value=self.output), \
             mock.patch.object(route, "load_manifest", return_value={"synthetic": "manifest"}), \
             mock.patch.object(route, "load_smoke", return_value=object()), \
             mock.patch.object(route, "run_fresh_state_qualification",
                               side_effect=route.QualificationError(
                                   "preflight", "task01-audio-start-binding-unavailable")), \
             mock.patch("sys.stdout", public):
            result = route.main(["--mode", "continuation", "--input-manifest",
                                 str(manifest_path), "--output-dir", str(output_path)])
        self.assertEqual(result, 1)
        self.assertEqual(public.getvalue(),
                         'LB2_LOCAL_CONTINUATION {"outcome":"blocked_or_unknown"}\n')
        receipt = route._strict_private_json(
            (self.output / route.FRESH_CONTINUATION_RECEIPT_NAME).read_bytes(), 64 * 1024)
        self.assertEqual(receipt["schema"], route.FRESH_STATE_RECEIPT_SCHEMA)
        self.assertEqual(receipt["mode"], "continuation")
        self.assertEqual(receipt["status"], "blocked_or_unknown")

    def test_fresh_state_result_contract_requires_actual_process_evidence(self):
        identity = {key: digest * 64 for key, digest in zip((
            "retroarch_sha256", "core_sha256", "observed_core_sha256",
            "content_sha256", "bios_sha256", "route_sha256", "witness_sha256",
            "effective_config_sha256"), ("a", "b", "9", "c", "d", "e", "f", "1"))}
        lifecycle = {"status": "pass", "invocation_id": "a" * 24,
                     "exporter_process_start": "synthetic-export-start",
                     "importer_process_start": "synthetic-import-start",
                     "state_container_sha256": "2" * 64,
                     "imported_container_matches_capture": True,
                     "exporter_exited_before_importer": True,
                     "restored_payload_matches_capture": True,
                     "autosave_interval_seconds": 0, "exporter_pid": 101,
                     "importer_pid": 202, "identity": identity}
        prefix = {"started_from_reset": True, "prefix_replayed": True,
                  "independent_processes": True, "assertions": 10,
                  "checkpoint_mem_sha256": "a" * 64,
                  "reset_prefix_trace_sha256": "f" * 64,
                  "suffix_guest_state_sha256": "1" * 64,
                  "reset_prefix_suffix_state_sha256": "1" * 64,
                  "future_outputs": {name: True for name in route.FRESH_OUTPUT_CHANNELS}}
        masks = [0, 64, 128, 0]
        frames = [{"input_mask": mask, "cycle_delta": (index + 1) * 100,
                   "audio_frames": 800, "video_sha256": "b" * 64,
                   "audio_sha256": "c" * 64}
                  for index, mask in enumerate(masks)]
        scene_report = {
            "schema": "glueyneo.phase09.lb2-fresh-state-scene-evidence.v1",
            "scene_sha256": "f" * 64,
            "capture_policy": route.FRESH_STATE_CAPTURE_POLICY,
            "capture_guest_frame": 50, "capture_mask": 0,
            "suffix_policy": route.FRESH_STATE_SUFFIX_POLICY,
            "suffix_masks": list(route.FRESH_STATE_SUFFIX_MASKS),
            "schedule_identity": "e" * 64,
            "route_audio_binding_sha256": "d" * 64,
            "importer_sha256": "b" * 64,
            "parent_receipts": {key: "c" * 64
                                for key in route.FRESH_STATE_PARENT_RECEIPT_FIELDS},
        }
        continuation = {
            "status": "pass", "mode": "fresh-process-continuation",
            "fresh_process_lifecycle": lifecycle,
            "private_continuation": {
                "saved_mem_sha256": "a" * 64,
                "restored_mem_sha256": "a" * 64,
                "saved_and_restored_mem_equal": True,
                "capture_video_sequence": 20,
                "future_masks": masks,
                "alignment": {"policy": "post_restore_sample_alignment_v1",
                              "sampled_masks": masks, "video_interval": [30, 33]},
                "frames": frames,
                "phase09_scene": scene_report,
                "native_witness": {
                    "result": {"outcome": "pass", "frames": 4, "state_bytes": 100},
                    "comparison": {"elapsed_cycles": 400,
                                   "nonzero_audio_samples": 32,
                                   "nonzero_video_bytes": 120,
                                   "trace_bytes": 1000}},
                "independent_reset_prefix_witness": prefix,
                "exporter_exit_code": 0, "importer_exit_code": 0,
                "autosave_interval_seconds": 0, "block_sram_overwrite": False,
            },
        }
        self.assertTrue(route._fresh_state_result_contract("continuation", continuation))
        self.assertFalse(route._fresh_state_result_contract(
            "continuation", {"status": "pass", "mode": "private-state"}))
        minimal = {"status": "pass", "mode": "fresh-process-continuation",
                   "fresh_process_lifecycle": lifecycle}
        self.assertFalse(route._fresh_state_result_contract("continuation", minimal))
        missing_pcm = copy.deepcopy(continuation)
        missing_pcm["private_continuation"]["independent_reset_prefix_witness"][
            "future_outputs"].pop("pcm_bytes")
        self.assertFalse(route._fresh_state_result_contract("continuation", missing_pcm))
        policy_results = []
        phase09_identity = {key: "f" * 64
                            for key in route.FRESH_STATE_REPORT_IDENTITY_FIELDS}
        for index, (name, outcome, hybrid) in enumerate((
                ("restore-history", "historical", False),
                ("preserve-current", "current", True))):
            policy_lifecycle = copy.deepcopy(lifecycle)
            policy_lifecycle["invocation_id"] = f"{index + 1:024x}"
            policy_lifecycle["identity"]["effective_config_sha256"] = (
                "1" if index == 0 else "2") * 64
            evidence = {"status": "pass", "policy": name,
                        "sram_outcome": outcome, "hybrid_state": hybrid,
                        "autosave_interval_seconds": 0,
                        "historical_sram_sha256": "d" * 64,
                        "current_sram_sha256": "e" * 64,
                        "effective_state_sha256": "a" * 64,
                        "independent_reset_prefix_witness": prefix}
            writer = {
                "content_role": "first-party-public-save-diagnostic",
                "content_sha256": "9cefb11420e190f5902e8861f5becda1c63c7ccd988118d7d93dc814a1b36690",
                "generator_sha256": "3" * 64,
                "core_sha256": policy_lifecycle["identity"]["core_sha256"],
                "observed_core_sha256": policy_lifecycle["identity"]["observed_core_sha256"],
                "configuration_sha256": "4" * 64,
                "input_transport": "pinned-two-port-bsv-plus-stdin",
                "incoming_sram_sha256": hashlib.sha256(bytes(0x10000)).hexdigest(),
                "updated_sram_sha256": "5" * 64,
            }
            writers = {"historical": writer,
                       "current": {**writer, "incoming_sram_sha256": "6" * 64,
                                   "updated_sram_sha256": "7" * 64}}
            history = {
                "initial_installed_before_first_frame": True,
                "historical_initial_sha256": "5" * 64,
                "historical_checkpoint_sha256": "a" * 64,
                "exporter_exit_sram_sha256": "6" * 64,
                "current_initial_sha256": "7" * 64,
                "startup_neutral_frames": 3,
                "startup_state_sha256": "8" * 64,
                "expected_restore_boundary_sha256": "a" * 64,
                "sram_policy_applied_before_suffix": True,
                "expected_suffix_state_sha256": prefix["reset_prefix_suffix_state_sha256"],
                "exit_sram_sha256": "9" * 64,
            }
            policy_results.append({"status": "pass",
                                   "case_invocation_id": f"{index + 1:024x}",
                                   "policy": name,
                                   "sram_outcome": outcome, "hybrid_state": hybrid,
                                   "autosave_interval_seconds": 0,
                                   "effective_config_sha256": (
                                       "1" if index == 0 else "2") * 64,
                                   "fresh_process_lifecycle": policy_lifecycle,
                                   "policy_evidence": evidence,
                                   "public_writer_evidence": writers,
                                   "sram_history": history,
                                   "phase09_identity": phase09_identity,
                                   "phase09_scene": scene_report})
        policies = {"status": "pass", "mode": "sram-policies",
                    "policies": policy_results}
        self.assertTrue(route._fresh_state_result_contract("policies", policies))
        for container, key, replacement in (
                ("public_writer_evidence", "historical", {}),
                ("sram_history", "initial_installed_before_first_frame", False),
                ("sram_history", "sram_policy_applied_before_suffix", False),
                ("sram_history", "exporter_exit_sram_sha256", "0" * 64),
                ("sram_history", "current_initial_sha256", "0" * 64),
                ("sram_history", "expected_restore_boundary_sha256", "0" * 64),
                ("sram_history", "expected_suffix_state_sha256", "0" * 64)):
            stale = copy.deepcopy(policies)
            stale["policies"][0][container][key] = replacement
            self.assertFalse(route._fresh_state_result_contract("policies", stale), key)
        self.assertFalse(route._fresh_state_result_contract(
            "policies", {**policies, "policies": policies["policies"][:1]}))
        mismatched_invocation = copy.deepcopy(policies)
        mismatched_invocation["policies"][1]["case_invocation_id"] = "f" * 24
        self.assertFalse(route._fresh_state_result_contract(
            "policies", mismatched_invocation))
        duplicate_invocation = copy.deepcopy(policies)
        first_invocation = duplicate_invocation["policies"][0]["case_invocation_id"]
        duplicate_invocation["policies"][1]["case_invocation_id"] = first_invocation
        duplicate_invocation["policies"][1]["fresh_process_lifecycle"][
            "invocation_id"] = first_invocation
        self.assertFalse(route._fresh_state_result_contract(
            "policies", duplicate_invocation))
        duplicate_policy = copy.deepcopy(policies)
        duplicate_policy["policies"][1]["policy"] = "restore-history"
        self.assertFalse(route._fresh_state_result_contract("policies", duplicate_policy))
        shared_configuration = copy.deepcopy(policies)
        shared_configuration["policies"][1]["effective_config_sha256"] = "1" * 64
        shared_configuration["policies"][1]["fresh_process_lifecycle"]["identity"][
            "effective_config_sha256"] = "1" * 64
        self.assertFalse(route._fresh_state_result_contract("policies", shared_configuration))

    def test_fresh_state_private_json_rejects_duplicate_and_nonfinite_values(self):
        with self.assertRaises(route.QualificationError):
            route._strict_private_json(b'{"status":"pass","status":"fail"}', 1024)
        with self.assertRaises(route.QualificationError):
            route._strict_private_json(b'{"score":NaN}', 1024)
        self.assertEqual(route._strict_private_json(b'{"status":"pass"}', 1024),
                         {"status": "pass"})

    def test_fresh_private_file_reader_requires_stable_owner_only_regular_file(self):
        path = self.output / "fresh-private-report.json"
        path.write_bytes(b'{"status":"pass"}')
        path.chmod(0o600)
        self.assertEqual(route._read_fresh_private_file(path, 1024, exact_size=17),
                         b'{"status":"pass"}')
        with self.assertRaises(route.QualificationError):
            route._read_fresh_private_file(path, 1024, exact_size=16)
        if route.POSIX_PERMISSION_BITS:
            path.chmod(0o644)
            with self.assertRaises(route.QualificationError):
                route._read_fresh_private_file(path, 1024)
            path.chmod(0o600)
        link = self.output / "fresh-private-report-link.json"
        link.symlink_to(path.name)
        with self.assertRaises(route.QualificationError):
            route._read_fresh_private_file(link, 1024)

    def test_fresh_state_workspace_ownership_is_atomic_and_released_only_when_empty(self):
        ownership = route.acquire_fresh_state_ownership(self.output)
        self.assertTrue(ownership.is_dir())
        with self.assertRaises(route.QualificationError):
            route.acquire_fresh_state_ownership(self.output)
        retained = ownership / "unexpected"
        retained.write_text("keep")
        route.release_fresh_state_ownership(ownership)
        self.assertTrue(ownership.is_dir())
        retained.unlink()
        route.release_fresh_state_ownership(ownership)
        self.assertFalse(ownership.exists())

    def test_fresh_state_workspace_rejects_symlinked_output_child(self):
        target = self.output / "other-private-workspace"
        target.mkdir(mode=0o700)
        (self.output / "fresh-state-private").symlink_to(target)
        with self.assertRaises(route.QualificationError):
            route.fresh_state_workspace_root(self.output)

    def test_fresh_state_setup_failure_releases_workspace_ownership(self):
        ownership = self.output / "fresh-state-private" / ".phase09-fresh-state-owner"
        with mock.patch.dict(os.environ, {"GLUEYNEO_FRONTEND_WORK": str(self.output)}), \
             mock.patch.object(route, "phase09_fresh_state_scene",
                               side_effect=route.QualificationError(
                                   "preflight", "synthetic source identity failure")):
            result = route.run_fresh_state_qualification(
                {}, self.output, object(), "continuation")
        self.assertEqual(result["status"], "blocked_or_unknown")
        self.assertFalse(ownership.exists())

    def test_fresh_state_runner_workspace_passes_the_child_smoke_preflight(self):
        phase_root = ROOT / "local" / "qualification" / "phase09"
        # A clean checkout (including hosted CI) has no ignored private tree yet.
        # Create the whole owner-only chain the qualification tools require.
        for directory in (ROOT / "local", ROOT / "local" / "qualification", phase_root):
            directory.mkdir(mode=0o700, parents=True, exist_ok=True)
            directory.chmod(0o700)
        smoke_spec = importlib.util.spec_from_file_location(
            "lb2_workspace_handoff_smoke", ROOT / "tests/libretro/retroarch_smoke.py")
        smoke = importlib.util.module_from_spec(smoke_spec)
        smoke_spec.loader.exec_module(smoke)
        observed = {}
        with tempfile.TemporaryDirectory(
                prefix="workspace-handoff-", dir=phase_root) as temporary:
            output = Path(temporary)
            output.chmod(0o700)
            manifest = {
                key: {"resolved_path": output / key}
                for key in ("core", "game_zip", "observed_core", "witness")
            }

            def child_preflight(args):
                root, report = smoke.private_public_state_workspace(args.report)
                observed["root"] = root
                observed["report"] = report
                raise smoke.SmokeBlocked("pre-launch", "synthetic stop after handoff check")

            with mock.patch.object(route, "ROOT", ROOT), \
                 mock.patch.object(route, "phase09_fresh_state_scene",
                                   return_value={"scene_sha256": "a" * 64}), \
                 mock.patch.object(route, "_fresh_state_source_identity",
                                   return_value={}), \
                 mock.patch.object(route, "prepare_invocation", return_value={
                     "game": output / "synthetic-game.zip",
                     "bios": output / "synthetic-bios.zip",
                     "comparison": output / "synthetic-comparison.gnmv"}), \
                 mock.patch.object(route, "find_retroarch_bundle",
                                   return_value=output / "synthetic-retroarch"), \
                 mock.patch.object(route, "phase09_independent_state_runner_path",
                                   return_value=output / "synthetic-runner"), \
                 mock.patch.object(smoke, "run_private_state", side_effect=child_preflight):
                result = route.run_fresh_state_qualification(
                    manifest, output, smoke, "continuation")

            self.assertEqual(result["status"], "blocked_or_unknown", result)
            self.assertEqual(result["failure"]["stage"], "pre-launch", result)
            self.assertEqual(observed["root"], output / "fresh-state-private" /
                             observed["root"].name)
            self.assertTrue(observed["report"].is_relative_to(observed["root"]))

    def test_fresh_state_workspace_is_derived_from_run_output(self):
        workspace = self.output / "fresh-state-private"
        with mock.patch.dict(os.environ, {}, clear=True), \
                mock.patch.object(route, "phase09_fresh_state_scene",
                                  side_effect=route.QualificationError(
                                      "preflight", "synthetic source identity failure")):
            result = route.run_fresh_state_qualification(
                {}, self.output, object(), "continuation")
        self.assertEqual(result["status"], "blocked_or_unknown")
        self.assertTrue(workspace.is_dir())
        self.assertFalse((workspace / ".phase09-fresh-state-owner").exists())

    def test_fresh_state_without_contract_environment_reaches_current_receipt_validation(self):
        with mock.patch.dict(os.environ, {}, clear=True):
            with mock.patch.object(route, "phase09_fresh_state_scene",
                                   side_effect=route.QualificationError(
                                       "preflight", "synthetic-current-parent-receipt-unavailable")) as derive:
                result = route.run_fresh_state_qualification(
                    {}, self.output, object(), "policies")
        self.assertEqual(result["status"], "blocked_or_unknown")
        self.assertEqual(result["failure"]["reason"],
                         "synthetic-current-parent-receipt-unavailable")
        derive.assert_called_once()
        self.assertFalse((self.output / "fresh-state-private" /
                          ".phase09-fresh-state-owner").exists())


class FreshProcessContractTests(unittest.TestCase):
    @staticmethod
    def synthetic_gnst(profile, machine_byte=0, sram_byte=0):
        smoke = route.load_smoke()
        header = bytearray(72)
        header[:4] = b"GNST"
        header[8:12] = (72).to_bytes(4, "big")
        header[24:28] = profile.to_bytes(4, "big")
        header[64:68] = (5).to_bytes(4, "big")
        state = bytearray(header)
        for section in range(1, 6):
            size = smoke.MVS_GNST_MEMORY_BYTES if section == 2 else 0
            state.extend(section.to_bytes(4, "big"))
            state.extend(size.to_bytes(4, "big"))
            if section == 2:
                memory = bytearray([machine_byte]) * size
                start = smoke.MVS_GNST_BACKUP_RAM_OFFSET
                end = start + smoke.MVS_GNST_BACKUP_RAM_BYTES
                memory[start:end] = bytes([sram_byte]) * smoke.MVS_GNST_BACKUP_RAM_BYTES
                state.extend(memory)
            else:
                state.extend(bytes(size))
        state[12:16] = len(state).to_bytes(4, "big")
        return bytes(state)

    @staticmethod
    def identity():
        return {
            "retroarch_sha256": "a" * 64,
            "core_sha256": "b" * 64,
            "observed_core_sha256": "9" * 64,
            "content_sha256": "c" * 64,
            "bios_sha256": "d" * 64,
            "route_sha256": "e" * 64,
            "witness_sha256": "f" * 64,
            "effective_config_sha256": "1" * 64,
        }

    def process_pair(self):
        identity = self.identity()
        invocation_id = "a" * 24
        exporter = {
            "invocation_id": invocation_id,
            "pid": 101, "process_start": "synthetic-export-start",
            "started_at_ns": 10, "exited_at_ns": 20, "exited": True,
            "exit_code": 0, "save_event": True,
            "state_container_sha256": "2" * 64,
            "native_mem_sha256": "3" * 64, "native_mem_bytes": 4096,
            "autosave_interval_seconds": 0, "identity": dict(identity),
        }
        importer = {
            "invocation_id": invocation_id,
            "pid": 202, "process_start": "synthetic-import-start",
            "started_at_ns": 21, "exited_at_ns": 30, "exited": True,
            "exit_code": 0, "restore_event": True,
            "loaded_state_container_sha256": "2" * 64,
            "restored_mem_sha256": "3" * 64, "restored_mem_bytes": 4096,
            "completed_frame_witness": True, "autosave_interval_seconds": 0,
            "identity": dict(identity),
        }
        return identity, exporter, importer

    @staticmethod
    def validator(test):
        smoke = route.load_smoke()
        validator = getattr(smoke, "validate_fresh_process_lifecycle", None)
        test.assertTrue(callable(validator),
                        "fresh-process lifecycle evidence validator is required")
        return smoke, validator

    def test_fresh_process_accepts_distinct_owned_importer_after_exporter_exit(self):
        identity, exporter, importer = self.process_pair()
        _smoke, validator = self.validator(self)
        evidence = validator(exporter, importer, identity, "a" * 24)
        self.assertEqual(evidence["status"], "pass")
        self.assertEqual(evidence["invocation_id"], "a" * 24)
        self.assertEqual(evidence["state_container_sha256"], "2" * 64)
        self.assertEqual(evidence["exporter_pid"], 101)
        self.assertEqual(evidence["importer_pid"], 202)
        self.assertTrue(evidence["exporter_exited_before_importer"])
        self.assertTrue(evidence["restored_payload_matches_capture"])
        # `ps lstart` is second-resolution; two distinct PIDs can share its
        # text while ordered monotonic lifecycle timestamps prove separation.
        same_second = copy.deepcopy((exporter, importer))
        same_second[1]["process_start"] = same_second[0]["process_start"]
        self.assertEqual(validator(*same_second, identity, "a" * 24)["status"], "pass")

    def test_fresh_process_rejects_reused_or_unordered_process_identity(self):
        mutations = (
            ("same_pid", lambda e, i: i.update(pid=e["pid"])),
            ("exporter_alive", lambda e, i: e.update(exited=False)),
            ("nonzero_export_exit", lambda e, i: e.update(exit_code=1)),
            ("import_started_early", lambda e, i: i.update(started_at_ns=20)),
            ("missing_save_event", lambda e, i: e.update(save_event=False)),
            ("missing_restore_event", lambda e, i: i.update(restore_event=False)),
            ("mismatched_nonce", lambda e, i: i.update(invocation_id="b" * 24)),
            ("stale_identity", lambda e, i: i["identity"].update(core_sha256="9" * 64)),
        )
        smoke, validator = self.validator(self)
        for name, mutate in mutations:
            with self.subTest(control=name):
                identity, exporter, importer = self.process_pair()
                mutate(exporter, importer)
                with self.assertRaises(smoke.SmokeBlocked):
                    validator(exporter, importer, identity, "a" * 24)

    def test_fresh_process_rejects_output_and_operation_mismatches(self):
        mutations = (
            ("payload_mismatch", lambda e, i: i.update(restored_mem_sha256="8" * 64)),
            ("payload_size_mismatch", lambda e, i: i.update(restored_mem_bytes=0)),
            ("autosave_enabled", lambda e, i: e.update(autosave_interval_seconds=1)),
            ("no_completed_frame", lambda e, i: i.update(completed_frame_witness=False)),
        )
        smoke, validator = self.validator(self)
        for name, mutate in mutations:
            with self.subTest(control=name):
                identity, exporter, importer = self.process_pair()
                mutate(exporter, importer)
                with self.assertRaises(smoke.SmokeBlocked):
                    validator(exporter, importer, identity, "a" * 24)

    def test_reset_prefix_witness_uses_bounded_independent_process_result(self):
        smoke = route.load_smoke()
        work = Path(tempfile.mkdtemp(prefix="fresh-reset-prefix-",
                                     dir=Path(tempfile.gettempdir())))
        context = {"capture_frame": 2, "masks": [0, 64, 0, 128, 0, 0, 0]}
        state = self.synthetic_gnst(smoke.GNMV_PROFILE_LB2, machine_byte=0x33)
        trace = b"GNSL" + struct.pack(">II", 1, 4) + b"synthetic trace"

        def successful_child(command, **_kwargs):
            self.assertEqual(
                Path(command[command.index("--runner") + 1]).resolve(),
                Path("/synthetic/sdk_state_process").resolve())
            output = Path(command[-1])
            schedule_path = Path(command[command.index("--schedule") + 1])
            schedule = schedule_path.read_bytes()
            self.assertEqual(schedule[:4], b"GNSL")
            self.assertEqual(struct.unpack(">5I", schedule[4:24]), (1, 2, 4, 2, 7))
            self.assertEqual([struct.unpack(">I", schedule[offset:offset + 4])[0]
                              for offset in range(24, len(schedule), 4)],
                             context["masks"])
            (output / "continuation.bin").write_bytes(state)
            (output / "uninterrupted.trace").write_bytes(trace)
            (output / "historical-sram.bin").write_bytes(bytes(0x10000))
            result = {"schema_version": 1, "outcome": "pass", "cases": 1,
                      "assertions": 11, "future_frames": 4,
                      "state_bytes": len(state), "independent_processes": True,
                      "full_trace_equal": True}
            return mock.Mock(returncode=0,
                             stdout=b"STATE_LOCAL_RESULT " +
                             json.dumps(result).encode("utf-8") + b"\n",
                             stderr=b"")

        with mock.patch.object(smoke.subprocess, "run", side_effect=successful_child):
            evidence = smoke.invoke_independent_reset_prefix_state(
                Path("/synthetic/sdk_state_process"), Path("/synthetic/bundle.gnmv"),
                context, work)
        self.assertTrue(evidence["started_from_reset"])
        self.assertTrue(evidence["prefix_replayed"])
        self.assertEqual(evidence["state"], state)
        self.assertEqual(evidence["trace_sha256"], hashlib.sha256(trace).hexdigest())
        native_root = work / "independent-reset-prefix"
        self.assertIn(b"STATE_LOCAL_RESULT",
                      (native_root / "native-state-supervisor.stdout").read_bytes())
        self.assertEqual((native_root / "native-state-supervisor.stderr").read_bytes(),
                         b"")

    def test_reset_prefix_witness_rejects_incomplete_synthetic_process_result(self):
        smoke = route.load_smoke()
        work = Path(tempfile.mkdtemp(prefix="fresh-reset-prefix-invalid-",
                                     dir=Path(tempfile.gettempdir())))
        context = {"capture_frame": 2, "masks": [0, 64, 0, 128, 0, 0, 0]}
        state = self.synthetic_gnst(smoke.GNMV_PROFILE_LB2)
        trace = b"GNSL" + struct.pack(">II", 1, 4) + b"synthetic trace"

        def incomplete_child(command, **_kwargs):
            output = Path(command[-1])
            (output / "continuation.bin").write_bytes(state)
            (output / "uninterrupted.trace").write_bytes(trace)
            (output / "historical-sram.bin").write_bytes(bytes(0x10000))
            result = {"schema_version": 1, "outcome": "pass", "cases": 1,
                      "assertions": 11, "future_frames": 4,
                      "state_bytes": len(state), "independent_processes": True,
                      "full_trace_equal": False}
            return mock.Mock(returncode=1,
                             stdout=b"STATE_LOCAL_RESULT " +
                             json.dumps(result).encode("utf-8") + b"\n",
                             stderr=b"ASSERTION FAILED sdk.state.local.test\n")

        with mock.patch.object(smoke.subprocess, "run", side_effect=incomplete_child):
            with self.assertRaises(smoke.SmokeBlocked):
                smoke.invoke_independent_reset_prefix_state(
                    Path("/synthetic/sdk_state_process"), Path("/synthetic/bundle.gnmv"),
                    context, work)
        native_root = work / "independent-reset-prefix"
        self.assertEqual((native_root / "native-state-supervisor.stderr").read_bytes(),
                         b"ASSERTION FAILED sdk.state.local.test\n")

    def test_reset_prefix_witness_requires_an_existing_work_parent(self):
        smoke = route.load_smoke()
        with tempfile.TemporaryDirectory(prefix="fresh-reset-prefix-parent-") as temporary:
            missing_parent = Path(temporary) / "not-created"
            context = {"capture_frame": 2, "masks": [0, 64, 0, 128, 0, 0, 0]}
            with self.assertRaisesRegex(
                    smoke.SmokeBlocked, "independent reset-prefix workspace is not fresh"):
                smoke.invoke_independent_reset_prefix_state(
                    Path("/synthetic/sdk_state_process"),
                    Path("/synthetic/bundle.gnmv"), context, missing_parent)

    def test_frontend_native_witness_executes_native_runner_argument(self):
        smoke = route.load_smoke()
        with tempfile.TemporaryDirectory(prefix="fresh-native-witness-runner-") as temporary:
            root = Path(temporary)
            runner = root / "sdk_state_process"
            runner.write_bytes(b"synthetic executable")
            runner.chmod(0o700)
            work = root / "work"
            work.mkdir(mode=0o700)
            observations = {"frames": [
                {"input_mask": index, "cycle_delta": (index + 1) * 100}
                for index in range(smoke.CONTINUATION_WINDOW_FRAMES)]}
            child = mock.Mock(returncode=1, stdout=b"", stderr=b"")

            with mock.patch.object(smoke.subprocess, "run", return_value=child) as run:
                with self.assertRaisesRegex(
                        smoke.SmokeBlocked,
                        "fresh native witness rejected the actual frontend state"):
                    smoke.invoke_frontend_native_witness(
                        runner, Path("/synthetic/bundle.gnmv"), b"synthetic state",
                        observations, work, "runner-argument")

            command = run.call_args.args[0]
            self.assertEqual(command[0], str(runner))
            self.assertEqual(command[1], "frontend-import")

            with mock.patch.object(smoke.subprocess, "run") as forbidden_run:
                with self.assertRaisesRegex(
                        smoke.SmokeBlocked,
                        "native state witness must be the executable SDK process runner"):
                    smoke.invoke_frontend_native_witness(
                        Path(smoke.__file__),
                        Path("/synthetic/bundle.gnmv"), b"synthetic state",
                        observations, work, "wrong-artifact")
            forbidden_run.assert_not_called()

    def test_continuation_log_requires_one_measured_post_suffix_state(self):
        smoke = route.load_smoke()
        state = self.synthetic_gnst(smoke.GNMV_PROFILE_LB2)
        prefix = b"glueyneo: continuation "
        records = [prefix + f"S {len(state)} 2 200".encode(),
                   prefix + f"R {len(state)} 3 300".encode()]
        for offset in range(0, len(state), smoke.CONTINUATION_CHUNK_BYTES):
            chunk = state[offset:offset + smoke.CONTINUATION_CHUNK_BYTES]
            records.append(prefix + f"M 0 {offset} ".encode() + chunk.hex().encode())
        paused_index = len(records)
        paused_record = prefix + f"S {len(state)} 3 300".encode()
        records.append(paused_record)
        for frame in range(smoke.CONTINUATION_WINDOW_FRAMES):
            records.append(prefix + f"F {frame} {frame} {(frame + 1) * 100} 2".encode())
            for kind, data in (("V", bytes(smoke.CONTINUATION_VIDEO_BYTES)),
                               ("A", bytes(8))):
                for offset in range(0, len(data), smoke.CONTINUATION_CHUNK_BYTES):
                    chunk = data[offset:offset + smoke.CONTINUATION_CHUNK_BYTES]
                    records.append(prefix + f"{kind} {frame} {offset} ".encode() +
                                   chunk.hex().encode())
        records.append(prefix + b"E 4")
        records.append(prefix + f"S {len(state)} 7 700".encode())
        parsed = smoke.parse_continuation_observations(b"\n".join(records) + b"\n")
        self.assertEqual(len(parsed["paused_states"]), 1)
        self.assertEqual(parsed["post_suffix_state"], {
            "state_bytes": len(state), "completed_frames": 7,
            "executed_cycles": 700})
        missing_terminal_state = smoke.parse_continuation_observations(
            b"\n".join(records[:-1]) + b"\n")
        self.assertIsNone(missing_terminal_state["post_suffix_state"])
        with self.assertRaises(smoke.SmokeBlocked):
            smoke.parse_continuation_observations(
                b"\n".join(records[:-1]) + b"\n",
                require_post_suffix_state=True)
        without_paused_snapshot = records[:paused_index] + records[paused_index + 1:]
        self.assertEqual(smoke.parse_continuation_observations(
            b"\n".join(without_paused_snapshot) + b"\n")["paused_states"], [])
        duplicate_paused_snapshot = records[:paused_index] + [paused_record] + records[paused_index:]
        with self.assertRaises(smoke.SmokeBlocked):
            smoke.parse_continuation_observations(
                b"\n".join(duplicate_paused_snapshot) + b"\n")
        with self.assertRaises(smoke.SmokeBlocked):
            smoke.parse_continuation_observations(
                b"\n".join(records[:-1] + [prefix + f"S {len(state)} 6 700".encode()]) + b"\n")
        with self.assertRaises(smoke.SmokeBlocked):
            smoke.parse_continuation_observations(
                b"\n".join(records + [prefix + f"S {len(state)} 8 800".encode()]) + b"\n")

    def test_fresh_lb2_state_memory_parser_accepts_lb2_and_rejects_foreign_profiles(self):
        smoke = route.load_smoke()
        lb2 = self.synthetic_gnst(smoke.GNMV_PROFILE_LB2)
        msx = self.synthetic_gnst(smoke.GNMV_PROFILE_MSX)
        self.assertEqual(len(smoke.extract_mvs_memory(lb2)), smoke.MVS_GNST_MEMORY_BYTES)
        self.assertEqual(len(smoke.extract_mvs_memory(msx)), smoke.MVS_GNST_MEMORY_BYTES)
        with self.assertRaises(smoke.SmokeBlocked):
            smoke.extract_mvs_memory(self.synthetic_gnst(0x12345678))


class PrivateStateContentBindingTests(unittest.TestCase):
    def test_transaction_keeps_game_zip_and_normalized_comparison_bundle_distinct(self):
        smoke = route.load_smoke()
        with tempfile.TemporaryDirectory(prefix="private-content-binding-") as temporary:
            root = Path(temporary)
            bundle = root / "normalized.gnmv"
            bundle.write_bytes(b"normalized comparison bundle")
            game = root / "selected-game.zip"
            game.write_bytes(b"selected game archive")
            context = {
                "content": bundle.resolve(),
                "content_digest": hashlib.sha256(bundle.read_bytes()).hexdigest(),
                "capture_frame": 1,
                "masks": [0, 0, 0x20, 0, 0x40, 0],
            }
            identity = {"core_sha256": "c" * 64}
            continuation_identity = (
                Path("retroarch"), Path("production-core"), game.resolve(),
                Path("observed-core"), identity, "d" * 64, "e" * 64,
                hashlib.sha256(game.read_bytes()).hexdigest())
            args = argparse.Namespace(
                comparison_bundle=bundle, witness=Path("native-witness"), timeout=1.0)
            attempt = {"invocation_id": "a" * 24}
            production_control_gate = smoke.SmokeBlocked(
                "test", "reached process-local production-control helper")

            with mock.patch.object(smoke, "_private_state_scene", return_value=context), \
                    mock.patch.object(smoke, "_continuation_identity",
                                      return_value=continuation_identity), \
                    mock.patch.object(smoke, "is_normalized_mvs_bundle",
                                      return_value=True), \
                    mock.patch.object(smoke, "validate_continuation_operation_matrix"), \
                    mock.patch.object(smoke, "refuse_stacked_launch"), \
                    mock.patch.object(
                        smoke, "preflight_keyboard_posting",
                        side_effect=AssertionError("private transaction must be process-local")) as keyboard_preflight, \
                    mock.patch.object(
                        smoke, "HeldMVSKeys",
                        side_effect=AssertionError("private transaction must not post host keys")), \
                    mock.patch.object(
                        smoke, "_run_private_state_production_control",
                        side_effect=production_control_gate) as production_control, \
                    mock.patch.object(smoke, "run_smoke") as legacy_smoke:
                with self.assertRaisesRegex(
                        smoke.SmokeBlocked,
                        "reached process-local production-control helper"):
                    smoke._run_private_state_transaction(args, root, attempt)

            production_control.assert_called_once_with(
                args, root, executable=Path("retroarch"), core=Path("production-core"),
                content=game.resolve(), identity=identity,
                content_digest=hashlib.sha256(game.read_bytes()).hexdigest(),
                attempt=attempt)
            keyboard_preflight.assert_not_called()
            legacy_smoke.assert_not_called()

    def test_content_binding_rejects_changed_bundle_path_or_bytes(self):
        smoke = route.load_smoke()
        validator = getattr(smoke, "_validate_private_state_content_binding", None)
        self.assertTrue(callable(validator),
                        "fresh continuation must revalidate its normalized bundle binding")
        with tempfile.TemporaryDirectory(prefix="private-content-binding-stale-") as temporary:
            root = Path(temporary)
            bundle = root / "normalized.gnmv"
            bundle.write_bytes(b"normalized comparison bundle")
            args = argparse.Namespace(comparison_bundle=bundle)
            context = {"content": bundle.resolve(),
                       "content_digest": hashlib.sha256(bundle.read_bytes()).hexdigest()}

            with mock.patch.object(smoke, "is_normalized_mvs_bundle", return_value=True):
                validator(args, context)

            alternate = root / "same-bytes-different-path.gnmv"
            alternate.write_bytes(bundle.read_bytes())
            args.comparison_bundle = alternate
            with mock.patch.object(smoke, "is_normalized_mvs_bundle", return_value=True):
                with self.assertRaises(smoke.SmokeBlocked):
                    validator(args, context)

            args.comparison_bundle = bundle
            bundle.write_bytes(b"changed normalized bundle")
            with mock.patch.object(smoke, "is_normalized_mvs_bundle", return_value=True):
                with self.assertRaises(smoke.SmokeBlocked):
                    validator(args, context)


class PrivateStateProductionControlTests(unittest.TestCase):
    def test_production_control_uses_process_local_frontend_and_copied_bios(self):
        smoke = route.load_smoke()
        with tempfile.TemporaryDirectory(prefix="private-production-control-") as temporary:
            root = Path(temporary)
            content = root / "selected-game.zip"
            content.write_bytes(b"selected game archive")
            core = root / "production-core.dylib"
            core.write_bytes(b"pinned production core")
            witness = root / "retroarch-smoke.py"
            witness.write_bytes(b"current witness")
            bios = root / "neogeo.zip"
            bios.write_bytes(b"pinned system BIOS")
            system = root / "system"
            system.mkdir(mode=0o700)
            bios_copy = system / "neogeo.zip"
            bios_copy.write_bytes(b"pinned system BIOS")
            config = root / "control.cfg"
            config.write_text("isolated production-control config\n")
            captures = root / "captures"
            identity = {
                "core_sha256": hashlib.sha256(core.read_bytes()).hexdigest(),
                "witness_sha256": hashlib.sha256(witness.read_bytes()).hexdigest(),
                "retroarch_executable_sha256": "a" * 64,
                "bundle_id": smoke.EXPECTED_BUNDLE_IDENTIFIER,
            }
            executable = Path("RetroArch")
            args = argparse.Namespace(content_route="zip", system_bios=bios,
                                      witness=witness, timeout=30.0)
            owner = mock.MagicMock()
            owner.__enter__.return_value = owner
            owner.process = object()
            owner.log = root / "retroarch.log"
            owner.deadline = time.monotonic() + 5.0
            owner.exit_code = 0

            with mock.patch.object(smoke, "prepare_zip_frontend_inputs",
                                   return_value=(system, bios_copy,
                                                 hashlib.sha256(bios.read_bytes()).hexdigest())) as prepare_bios, \
                    mock.patch.object(smoke, "_continuation_work_tree",
                                      return_value=(config, captures)) as make_tree, \
                    mock.patch.object(smoke, "validate_inputs",
                                      return_value=(executable, core.resolve(),
                                                    content.resolve(), identity)), \
                    mock.patch.object(smoke, "OwnedContinuationFrontend",
                                      return_value=owner) as owner_factory, \
                    mock.patch.object(smoke, "wait_for_mvs_video_checkpoint") as checkpoint, \
                    mock.patch.object(smoke, "preflight_keyboard_posting") as keyboard_preflight:
                result = smoke._run_private_state_production_control(
                    args, root, executable=executable, core=core, content=content,
                    identity=identity, content_digest=hashlib.sha256(
                        content.read_bytes()).hexdigest(),
                    attempt={"invocation_id": "b" * 24})

            prepare_bios.assert_called_once()
            self.assertEqual(make_tree.call_args.kwargs["system_directory"], system)
            self.assertTrue(owner_factory.call_args.kwargs["process_local"])
            self.assertFalse(owner_factory.call_args.kwargs["require_guest_ready"])
            checkpoint.assert_called_once_with(
                owner.process, owner_factory.call_args.kwargs["log"], mock.ANY)
            self.assertGreater(checkpoint.call_args.args[2], 0)
            keyboard_preflight.assert_not_called()
            self.assertTrue(result["frontend_unloaded"])
            self.assertEqual(result["identity"], identity)


class PrivateStateFailureDiagnosticTests(unittest.TestCase):
    def test_private_state_failure_report_keeps_safe_launch_diagnostics(self):
        smoke = route.load_smoke()
        with tempfile.TemporaryDirectory(prefix="private-state-error-report-") as temporary:
            root = Path(temporary)
            report_path = root / "result.json"
            diagnostic = {
                "schema": "glueyneo.frontend.continuation-launch-diagnostic.v1",
                "frontend_exit_code": 0,
                "frontend_log_bytes": 128,
                "process_output_bytes": 256,
                "output": f"core load failed at {ROOT / 'local/private/game.zip'}",
                "private_log_path": str(ROOT / "local/private/frontend.log"),
            }
            failure = smoke.SmokeBlocked(
                "first-screenshot", "frontend exited before its first screenshot",
                diagnostic=diagnostic)
            args = argparse.Namespace(report=report_path)

            with mock.patch.object(smoke, "validate_continuation_operation_matrix"), \
                    mock.patch.object(smoke, "private_public_state_workspace",
                                      return_value=(root, report_path)), \
                    mock.patch.object(smoke, "_run_private_state_transaction",
                                      side_effect=failure):
                with self.assertRaises(smoke.SmokeBlocked):
                    smoke.run_private_state(args)

            stored = json.loads(report_path.read_text(encoding="utf-8"))
            self.assertEqual(stored["diagnostic"]["frontend_exit_code"], 0)
            self.assertEqual(stored["diagnostic"]["frontend_log_bytes"], 128)
            self.assertNotIn("private_log_path", stored["diagnostic"])
            self.assertNotIn(str(ROOT), stored["diagnostic"]["output"])


class FreshSramPolicyTests(unittest.TestCase):
    def policy_states(self):
        smoke = route.load_smoke()
        historical = FreshProcessContractTests.synthetic_gnst(
            smoke.GNMV_PROFILE_LB2, machine_byte=0x11, sram_byte=0xA1)
        current = FreshProcessContractTests.synthetic_gnst(
            smoke.GNMV_PROFILE_LB2, machine_byte=0x22, sram_byte=0xB2)
        hybrid = smoke.native_state_with_save_ram(historical, current)
        return smoke, historical, current, hybrid

    @staticmethod
    def witness(state, *, channel_failure=None):
        channels = {"guest_state": True, "video_bytes": True,
                    "pcm_bytes": True, "emulated_cycles": True}
        if channel_failure is not None:
            channels[channel_failure] = False
        return {
            "started_from_reset": True,
            "prefix_replayed": True,
            "independent_processes": True,
            "assertions": 12,
            "checkpoint_mem_sha256": hashlib.sha256(state).hexdigest(),
            "reset_prefix_trace_sha256": "f" * 64,
            "suffix_guest_state_sha256": hashlib.sha256(state).hexdigest(),
            "reset_prefix_suffix_state_sha256": hashlib.sha256(state).hexdigest(),
            "future_outputs": channels,
        }

    @staticmethod
    def validator(test):
        smoke = route.load_smoke()
        validator = getattr(smoke, "validate_sram_policy_outcome", None)
        test.assertTrue(callable(validator),
                        "fresh-process SRAM policy validator is required")
        return smoke, validator

    def test_policy_runner_uses_two_fresh_process_lifecycles(self):
        smoke = route.load_smoke()
        base = Path(__file__).resolve().parent
        args = argparse.Namespace(witness=Path("synthetic-witness"), timeout=1.0)
        identity = {"core_sha256": "c" * 64}
        common = (Path("retroarch"), Path("core"), Path("content"),
                  Path("observed-core"), identity, "d" * 64, "e" * 64, "f" * 64)
        production = {"status": "pass", "frontend_unloaded": True,
                      "identity": {"core_sha256": "c" * 64}}
        lifecycles = [
            {"status": "pass", "policy": policy,
             "fresh_process_lifecycle": {"exporter": {}, "importer": {}},
             "effective_config_sha256": digest}
            for policy, digest in (("restore-history", "1" * 64),
                                   ("preserve-current", "2" * 64))
        ]
        legacy = {"status": "pass", "policy": "legacy-same-process"}
        with mock.patch.object(smoke, "validate_continuation_operation_matrix"), \
                mock.patch.object(smoke, "private_public_state_workspace",
                                  return_value=(base, base / "report.json")), \
                mock.patch.object(smoke, "_continuation_identity", return_value=common), \
                mock.patch.object(smoke, "refuse_stacked_launch"), \
                mock.patch.object(
                    smoke, "preflight_keyboard_posting",
                    side_effect=AssertionError("SRAM policies must be process-local")) as keyboard_preflight, \
                mock.patch.object(smoke, "_run_private_state_production_control",
                                  return_value=production) as production_control, \
                mock.patch.object(smoke, "run_smoke") as legacy_smoke, \
                mock.patch.object(smoke, "_run_sram_policy_case",
                                  return_value=legacy) as legacy_case, \
                mock.patch.object(smoke, "_run_fresh_sram_policy_case",
                                  side_effect=lifecycles, create=True) as fresh_case, \
                mock.patch.object(smoke, "write_private_public_state_report"):
            result = smoke.run_sram_policies(args)

        self.assertEqual([call.kwargs.get("policy") for call in fresh_case.call_args_list],
                         ["restore-history", "preserve-current"])
        self.assertEqual([item["policy"] for item in result["policies"]],
                         ["restore-history", "preserve-current"])
        self.assertNotIn("legacy-same-process",
                         [item["policy"] for item in result["policies"]])
        production_control.assert_called_once()
        keyboard_preflight.assert_not_called()
        legacy_smoke.assert_not_called()
        legacy_case.assert_not_called()

    def test_policy_case_requires_a_fresh_lifecycle_result(self):
        smoke = route.load_smoke()
        base = Path(tempfile.gettempdir()) / "synthetic-policy-root-unused"
        args = argparse.Namespace()
        production = {"status": "pass"}
        with mock.patch.object(smoke, "_run_private_state_transaction",
                               return_value={"status": "pass", "policy": "preserve-current",
                                             "fresh_process_lifecycle": {}}) as transaction:
            result = smoke._run_fresh_sram_policy_case(
                args, base=base, policy="preserve-current",
                production_control=production)
        self.assertEqual(result["policy"], "preserve-current")
        self.assertRegex(result["case_invocation_id"], r"^[0-9a-f]{24}$")
        transaction.assert_called_once_with(
            args, base, mock.ANY, sram_policy="preserve-current",
            production_control=production)
        with mock.patch.object(smoke, "_run_private_state_transaction") as transaction:
            with self.assertRaises(smoke.SmokeBlocked):
                smoke._run_fresh_sram_policy_case(
                    args, base=base, policy="unknown",
                    production_control=production)
        transaction.assert_not_called()

    def test_seed_rejects_stale_current_sram_before_frontend_start(self):
        smoke = route.load_smoke()
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            savefiles = base / "savefiles"
            savefiles.mkdir(mode=0o700)
            (savefiles / "selected.srm").write_bytes(bytes(0x10000))
            with mock.patch.object(smoke, "OwnedContinuationFrontend") as frontend:
                with self.assertRaises(smoke.SmokeBlocked):
                    smoke._run_sram_seed_frontend(
                        argparse.Namespace(), base=base, run_id="stale-seed",
                        executable=Path("retroarch"), core=Path("core"),
                        content=Path("content"), observed_core=Path("observed"),
                        identity={}, observed_digest="d" * 64,
                        witness=Path("witness"), witness_digest="e" * 64,
                        content_digest="f" * 64, savefiles=savefiles,
                        input_mask=128, expected_outcome="B",
                        starting_sram_sha256="0" * 64)
            frontend.assert_not_called()

    def test_state_capture_destination_rejects_reused_private_file(self):
        smoke = route.load_smoke()
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "capture.gnst"
            path.write_bytes(b"preserved old capture")
            with self.assertRaises(smoke.SmokeBlocked):
                smoke.write_private_bytes(path, b"new capture", 1024)
            self.assertEqual(path.read_bytes(), b"preserved old capture")

    def test_seed_frontend_cleans_up_after_child_start_exception(self):
        smoke = route.load_smoke()
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            savefiles = base / "savefiles"
            savefiles.mkdir(mode=0o700)
            owner = mock.Mock()
            owner.process = mock.Mock(pid=501)
            owner.deadline = time.monotonic() + 30
            owner.config_digest = None
            owner.exit_code = 1

            def fake_work_tree(work, _savefiles, **_kwargs):
                captures = work / "captures"
                savestates = work / "savestates"
                captures.mkdir(mode=0o700)
                savestates.mkdir(mode=0o700)
                config = work / "retroarch.cfg"
                config.write_text("synthetic private configuration")
                return config, captures

            def create_owner(_args, *, config, **_kwargs):
                owner.config_digest = smoke.sha256(config)
                owner.ready.side_effect = smoke.SmokeBlocked(
                    "observations", "synthetic child-start failure")
                return owner

            with mock.patch.object(smoke, "_continuation_work_tree",
                                   side_effect=fake_work_tree), \
                    mock.patch.object(smoke, "OwnedContinuationFrontend",
                                      side_effect=create_owner):
                with self.assertRaises(smoke.SmokeBlocked) as raised:
                    smoke._run_sram_seed_frontend(
                        argparse.Namespace(), base=base, run_id="exception-cleanup",
                        executable=Path("retroarch"), core=Path("core"),
                        content=Path("content"), observed_core=Path("observed"),
                        identity={}, observed_digest="d" * 64,
                        witness=Path("witness"), witness_digest="e" * 64,
                        content_digest="f" * 64, savefiles=savefiles)
            self.assertEqual(str(raised.exception), "synthetic child-start failure")
            owner.start.assert_called_once()
            owner.ready.assert_called_once()
            owner.cleanup.assert_called_once()

    def test_seed_writeback_must_match_exact_guest_sram_bytes(self):
        smoke = route.load_smoke()
        offsets = (0, 1, 0x1234, 0x1235, 0xFFFE, 0xFFFF)
        patterns = {
            "A": bytes((0x12, 0x34, 0x56, 0x78, 0x9A, 0xBC)),
            "B": bytes((0xA1, 0xB2, 0xC3, 0xD4, 0xE5, 0xF6)),
        }
        for outcome, pattern in patterns.items():
            with self.subTest(outcome=outcome):
                state = bytearray(FreshProcessContractTests.synthetic_gnst(
                    smoke.GNMV_PROFILE_LB2))
                memory_start, _memory_size = smoke._mvs_state_memory_bounds(bytes(state))
                state[memory_start:memory_start + 6] = pattern
                sram_start = memory_start + smoke.MVS_GNST_BACKUP_RAM_OFFSET
                for offset, value in zip(offsets, pattern):
                    state[sram_start + offset] = value
                state_bytes = bytes(state)
                sram = smoke.extract_mvs_save_ram(state_bytes)
                snapshot = {"bytes": len(sram),
                            "sha256": hashlib.sha256(sram).hexdigest(),
                            "sram_outcome": outcome}
                evidence = smoke.validate_final_policy_sram(
                    state_bytes, snapshot, outcome)
                self.assertTrue(evidence["live_disk_bytes_match"])
                with self.assertRaises(smoke.SmokeBlocked):
                    smoke.validate_final_policy_sram(
                        state_bytes, {**snapshot, "sha256": "0" * 64}, outcome)

    def test_policy_validator_accepts_historical_and_preserve_current_independently(self):
        _fixture_smoke, historical, current, hybrid = self.policy_states()
        _smoke, validator = self.validator(self)
        historical_result = validator(
            "restore-history", historical, current, historical, 0,
            self.witness(historical))
        preserve_result = validator(
            "preserve-current", historical, current, hybrid, 0,
            self.witness(hybrid))
        self.assertEqual(historical_result["sram_outcome"], "historical")
        self.assertEqual(preserve_result["sram_outcome"], "current")
        self.assertTrue(preserve_result["hybrid_state"])

    def test_policy_validator_rejects_same_sram_autosave_and_wrong_hybrid(self):
        _fixture_smoke, historical, current, hybrid = self.policy_states()
        smoke, validator = self.validator(self)
        invalid = (
            ("sram-not-distinct", historical, historical, historical, 0,
             self.witness(historical)),
            ("autosave-enabled", historical, current, historical, 1,
             self.witness(historical)),
            ("wrong-hybrid", historical, current, current, 0,
             self.witness(current)),
            ("no-reset-prefix", historical, current, historical, 0,
             {**self.witness(historical), "started_from_reset": False}),
            ("missing-terminal-suffix-state", historical, current, hybrid, 0,
             {key: value for key, value in self.witness(hybrid).items()
              if key != "suffix_guest_state_sha256"}),
        )
        for name, old, live, effective, autosave, witness in invalid:
            with self.subTest(control=name), self.assertRaises(smoke.SmokeBlocked):
                validator("preserve-current", old, live, effective, autosave, witness)

    def test_policy_validator_rejects_each_independent_output_channel_mismatch(self):
        _fixture_smoke, historical, current, hybrid = self.policy_states()
        smoke, validator = self.validator(self)
        for channel in ("guest_state", "video_bytes", "pcm_bytes", "emulated_cycles"):
            with self.subTest(channel=channel), self.assertRaises(smoke.SmokeBlocked):
                validator("preserve-current", historical, current, hybrid, 0,
                          self.witness(hybrid, channel_failure=channel))


def main(argv: list[str] | None = None) -> int:
    if argv is None:
        argv = sys.argv[1:]
    if argv == ["--fresh-process"]:
        suite = unittest.TestSuite([
            unittest.defaultTestLoader.loadTestsFromTestCase(FreshProcessContractTests),
            unittest.defaultTestLoader.loadTestsFromTestCase(FreshSramPolicyTests),
        ])
    elif argv == ["--fresh-process-red"]:
        suite = unittest.TestSuite([FreshProcessContractTests(
            "test_fresh_process_accepts_distinct_owned_importer_after_exporter_exit")])
    elif argv == ["--sram-policy-red"]:
        suite = unittest.TestSuite([FreshSramPolicyTests(
            "test_policy_validator_accepts_historical_and_preserve_current_independently")])
    elif argv == ["--sram-policy-runner-red"]:
        suite = unittest.TestSuite([FreshSramPolicyTests(
            "test_policy_runner_uses_two_fresh_process_lifecycles")])
    elif argv:
        print("ERROR: unsupported test selector", file=sys.stderr)
        return 2
    else:
        suite = unittest.TestSuite([
            unittest.defaultTestLoader.loadTestsFromTestCase(LB2FrontendContractTests),
            unittest.defaultTestLoader.loadTestsFromTestCase(FreshProcessContractTests),
            unittest.defaultTestLoader.loadTestsFromTestCase(FreshSramPolicyTests),
        ])
    if suite.countTestCases() == 0:
        print("ERROR: no LB2 frontend contract tests were discovered", file=sys.stderr)
        return 2
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(main())
