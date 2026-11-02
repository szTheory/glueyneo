from __future__ import annotations

import base64
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import struct
import time
import unittest
import wave
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
TOOLS = ROOT / "tools" / "mvs"
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

import qualify_local_lb2 as route


class LB2FrontendContractTests(unittest.TestCase):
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
        for directory in (self.repo_root / "local", self.private_inputs,
                          self.baseline_bios_directory,
                          self.repo_root / "local" / "qualification",
                          self.repo_root / "local" / "qualification" / "phase09", self.output):
            directory.chmod(0o700)
        self.build = self.repo_root / "build" / "owned-debug"
        self.build.mkdir(parents=True)
        self.witness = self.repo_root / "tests" / "libretro" / "retroarch_smoke.py"
        self.witness.parent.mkdir(parents=True)
        self.witness.write_bytes(b"synthetic public witness")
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
                      "startup_ready_policy": route.STARTUP_READY_POLICY,
                      "selector_sample_ack_policy": route.SELECTOR_SAMPLE_ACK_POLICY,
                      "selector_inputs": list(route.SELECTOR_MASKS),
                      "active_inputs": list(route.ROUTE_MASKS)},
            "output_dir": str(self.output),
        }

    def write_manifest(self, value=None) -> Path:
        path = self.repo_root / "local" / "qualification" / "phase09" / "input.json"
        path.write_text(json.dumps(value or self.make_manifest_value()), encoding="utf-8")
        path.chmod(0o600)
        return path

    def make_receipt(self, manifest):
        invocation = "a" * 32
        work = self.output / ("work-" + invocation) / "captures"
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
                           "binding": {
                               "sample_sequence_interval": [
                                   (11, 12), (18, 19), (22, 23), (29, 30),
                                   (35, 36), (40, 41), (82, 82)
                               ][index],
                               "successful_video_interval": [
                                   (111, 112), (118, 119), (122, 123), (129, 130),
                                   (135, 136), (140, 141), (183, 183)
                               ][index],
                           }}
            if stage == "active-match-after-exchange":
                capture_row["binding"]["guest_frame_sequence"] = 82
                capture_row["binding"]["exact_frame"] = (
                    "paused-after-fixed-active-input")
            if stage in {"two-player-character-selection",
                         "p2-confirmed-character-selection"}:
                capture_row["selector_cursor_evidence"] = route.selector_cursor_evidence(
                    capture_row["sha256"])
            if token == "active_match":
                capture_row["active_match_evidence"] = route.active_match_capture_evidence(
                    capture_row["sha256"])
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
                             "startup_ready_policy": route.STARTUP_READY_POLICY,
                             "selector_sample_ack_policy": route.SELECTOR_SAMPLE_ACK_POLICY,
                             "selector_inputs": list(route.SELECTOR_MASKS),
                             "active_inputs": list(route.ROUTE_MASKS)},
            "identity": {"game_sha256": manifest["game_zip"]["sha256"],
                         "bios_sha256": manifest["bios_zip"]["sha256"],
                         "ordinary_core_sha256": manifest["core"]["sha256"],
                         "observed_core_sha256": manifest["observed_core"]["sha256"],
                         "witness_sha256": manifest["witness"]["sha256"],
                         "route_tool_sha256": manifest["route_tool"]["sha256"],
                         "core_sha256": "1" * 64, "info_sha256": "2" * 64,
                         "comparison_sha256": "3" * 64, "config_sha256": "4" * 64},
            "startup_ready": {"event_kind": "R", "sample_sequence": 8,
                               "sampled_mask": 0, "successful_video_sequence": 108,
                               "executed_cycles": 1_620_000, "invocation_id": invocation},
            "ordered_checkpoints": ["bios_title_demo_ready", "title",
                                    "how_to_play_interstitial", "character_select",
                                    "two_player_character_select", "p2_moriya_confirmed",
                                    "p1_kaede_confirmed", "first_match_moriya",
                                    "movement_attack_release"],
            "captures": capture_rows,
            "selector_inputs": [{"phase": phase, "mask": mask, "frames": 1,
                                 "guest_frame_start": frame,
                                 "guest_frame_end": frame}
                                for phase, mask, frame in zip(
                                    route.SELECTOR_PHASES, route.SELECTOR_MASKS,
                                    (9, 10, 15, 16, 20, 21, 24, 25, 27, 28,
                                     33, 34, 37, 38))],
            "selection_target": {"player1": "Kaede",
                                 "player2": "Moriya",
                                 "evidence": "fresh-two-player-selection-before-confirmation",
                                 "capture_sha256": capture_rows[3]["sha256"]},
            "active_input_rows": list(route.ROUTE_MASKS),
            "active_input_start_frame": 43,
            "active_input_frames": list(range(43, 43 + len(route.ROUTE_MASKS))),
            "active_input_events": route.active_input_event_evidence(43),
            "active_input_control": {
                "transport": "private-stdin", "pause_command": "PAUSE_TOGGLE",
                "pause_confirmed_guest_frame": 42,
                "frame_advance_command": "FRAMEADVANCE",
                "frame_advance_count": len(route.ROUTE_MASKS),
                "capture_command": "SCREENSHOT",
                "paused_capture_video_sequence": 183,
                "paused_capture_guest_frame_sequence": 82,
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
            "guest_frames": 200,
        }
        receipt_path = self.output / route.RECEIPT_NAME
        receipt_path.write_text(json.dumps(receipt), encoding="utf-8")
        receipt_path.chmod(0o600)
        return receipt_path, receipt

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

    def test_fixed_target_and_masks_are_immutable_plan_values(self):
        self.assertEqual(route.MAX_GUEST_FRAMES, 3600)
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
                         "lb2-kaede-vs-moriya-right8-a1-neutral30-p2-join-v7")
        self.assertEqual(route.CONFIGURATION_POLICY,
                         "lb2-system-first-stdin-frame-step-v2")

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

        class Process:
            _glueyneo_stdin_commands = True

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
                        "sampled_mask": 0}]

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
        with mock.patch.object(route, "read_route_rows", return_value=rows):
            stored, binding = route.request_paused_frame_screenshot(
                Smoke, Collector(), Path("captures"), Process(),
                route.time.monotonic() + 5.0, 51, 90)
        self.assertEqual(stored, Path("paused-capture.png"))
        self.assertEqual(binding, {
            "capture_sha256": "a" * 64, "invocation_id": "d" * 32,
            "sampled_mask": 0, "guest_frame_sequence": 90,
            "sample_sequence_interval": [90, 90],
            "successful_video_interval": [51, 51],
            "exact_frame": "paused-after-fixed-active-input",
        })

        with mock.patch.object(route, "read_route_rows",
                                side_effect=[rows, rows + [{"sequence": 91,
                                                           "sampled_mask": 0}]]):
            with self.assertRaises(route.QualificationError) as raised:
                route.request_paused_frame_screenshot(
                    Smoke, Collector(), Path("captures"), Process(),
                    route.time.monotonic() + 5.0, 51, 90)
        self.assertEqual(raised.exception.reason,
                         "guest-frame-advanced-during-paused-screenshot")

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

    def test_route_receipt_keeps_guest_sample_and_video_sequence_domains_separate(self):
        manifest = route.load_manifest(self.write_manifest(), self.output)
        receipt_path, receipt = self.make_receipt(manifest)
        self.assertEqual(route.validate_receipt(manifest, self.output)["status"], "pass")
        self.assertEqual(route.validate_receipt_record(
            manifest, self.output,
            json.loads(receipt_path.read_text(encoding="utf-8")))["status"], "pass")

        # A screenshot requested after a one-frame release can begin on that
        # same guest sample while its video interval stays in the other domain.
        receipt["captures"][3]["binding"]["sample_sequence_interval"] = [
            receipt["selector_inputs"][9]["guest_frame_end"]] * 2
        receipt["captures"][4]["binding"]["sample_sequence_interval"] = [
            receipt["selector_inputs"][11]["guest_frame_end"]] * 2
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
                Smoke, object(), Keys(), captures, 0, "startup-title", 11.5)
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
                        Smoke, object(), Keys(), captures, 0, "startup-title", 30.0)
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
                                   "startup-title", 30.0)
        self.assertEqual(raised.exception.stage, "video")
        self.assertEqual(raised.exception.reason, "capture-copy-verification-failed")
        self.assertEqual(original.read_bytes(), b"complete original")
        self.assertEqual(stored.read_bytes(), b"truncated copy")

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
                                   "startup-title", 30.0)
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
        self.assertEqual(swift_source.count("VNRecognizeTextRequest()"), 1)
        self.assertIn("width: imageWidth * 0.45", swift_source)
        self.assertIn("width: imageWidth * 0.20", swift_source)
        self.assertIn("resized(leftCrop, 6)", swift_source)
        self.assertIn("resized(rightCrop, 6)", swift_source)
        self.assertIn("resized(timerCrop, 8)", swift_source)
        self.assertNotIn("regionOfInterest", swift_source)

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

        def observer_result(sample, ocr="O|1|1|1"):
            observer = object.__new__(route.ActiveHUDObserver)
            observer.process = None
            replies = ["S|" + base64.b64encode(sample).decode("ascii")]
            if ocr is not None:
                replies.append(ocr)
            with mock.patch.object(observer, "_exchange", side_effect=replies) as exchange:
                result = observer.classify(self.game, 20.0)
            return result, exchange

        positive, exchange = observer_result(bytes(hud))
        self.assertEqual(positive[0], "active_match")
        self.assertIsNotNone(positive[2])
        self.assertEqual(exchange.call_count, 2)

        no_timer = bytearray(hud)
        for y in range(height):
            for x in range(50, 78):
                offset = (y * width + x) * 3
                no_timer[offset:offset + 3] = b"\x08\x08\x08"
        negative, exchange = observer_result(bytes(no_timer), ocr=None)
        self.assertEqual(negative[0], "unknown")
        self.assertEqual(exchange.call_count, 1)

        wrong_name, exchange = observer_result(bytes(hud), ocr="O|1|0|1")
        self.assertEqual(wrong_name[0], "unknown")
        self.assertEqual(exchange.call_count, 2)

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

    def _run_startup_title_poll_failure(self, *, clock_values, frontend_exited):
        manifest = route.load_manifest(self.write_manifest(), self.output)
        work = self.output / "work-startup-poll"
        captures = work / "captures"
        captures.mkdir(parents=True, mode=0o700)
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
        with mock.patch.object(route, "prepare_invocation", return_value=prepared), \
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

        def run(mask_rows, is_action):
            pcm = bytearray()
            for frame in range(frame_count):
                value = 300 if is_action and 10 <= frame < 40 else 100
                for _ in range(2):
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
                         "audio_frames": 2}
                        for index, mask in enumerate(mask_rows)],
                    "format": "pcm_s16le_interleaved_stereo",
                    "sample_rate_hz": 48000,
                    "channels": 2,
                    "sample_width_bytes": 2,
                    "sample_frames": frame_count * 2,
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
        receipt["captures"].insert(4, {
            "stage": "p2-confirmed-character-selection",
            "token": "ability_prompt_interstitial",
            "recognized_text": "select speed or power mode",
            "relative_path": "captures/ability-prompt.png",
            "sha256": self.digest(image),
            "binding": {"successful_video_interval": (34, 35)},
        })
        receipt["ordered_checkpoints"].insert(5, "ability_prompt_interstitial")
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

        def accept_output(path):
            observed["output"] = path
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


def main() -> int:
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(LB2FrontendContractTests)
    if suite.countTestCases() == 0:
        print("ERROR: no LB2 frontend contract tests were discovered", file=sys.stderr)
        return 2
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(main())
