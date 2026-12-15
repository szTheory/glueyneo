#!/usr/bin/env python3
"""Unit checks for the bounded Neo Bomberman actual-route driver."""

from __future__ import annotations

import argparse
import datetime as dt
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests" / "libretro"))

import retroarch_smoke as smoke  # noqa: E402
from tools.mvs import qualify_local_neobomberman as qnb  # noqa: E402

RETROARCH_BUNDLE = Path("/Applications/RetroArch.app")
GENERIC_SIZES = {
    1: 0x80000, 2: 0x80000, 3: 0x20000, 4: 0x20000,
    5: 0x200000, 6: 0x300000, 7: 0x20000, 8: 0x20000,
}


def generic_bundle(sizes: dict[int, int] | None = None) -> bytes:
    table = dict(GENERIC_SIZES) if sizes is None else {**GENERIC_SIZES, **sizes}
    header = (b"GNMV" + (3).to_bytes(4, "big") +
              (smoke.GNMV_PROFILE_GENERIC).to_bytes(4, "big") +
              (8).to_bytes(4, "big"))
    body = bytearray()
    for role in range(1, 9):
        size = table[role]
        body += role.to_bytes(4, "big") + size.to_bytes(8, "big") + b"\0" * size
    return header + bytes(body)


class RouteMaskTests(unittest.TestCase):
    def test_positions_and_bounds(self) -> None:
        masks = qnb.build_route_masks(1800)
        self.assertEqual(len(masks), 1801)
        self.assertEqual(masks[0], 0)
        self.assertEqual(masks[1:9], [qnb.COIN_MASK] * 8)
        self.assertEqual(masks[599:607], [qnb.START_MASK] * 8)
        self.assertEqual(masks[900:940], [qnb.RIGHT_BOMB_MASK] * 40)
        self.assertEqual(masks[1150:1190], [qnb.LEFT_BOMB_MASK] * 40)
        self.assertEqual(masks[1400:1440], [qnb.RIGHT_BOMB_MASK] * 40)
        self.assertTrue(all(mask == 0 for mask in masks[607:900]))
        self.assertTrue(all(mask == 0 for mask in masks[1440:]))

    def test_invalid_frame_count_is_rejected(self) -> None:
        for value in (0, -1, qnb.MAX_ACTIVE_FRAMES + 1, True, "1800"):
            with self.assertRaises(qnb.NeoBombermanError):
                qnb.build_route_masks(value)

    def test_small_schedule_is_clipped(self) -> None:
        masks = qnb.build_route_masks(10)
        self.assertEqual(len(masks), 11)
        self.assertEqual(masks[1:9], [qnb.COIN_MASK] * 8)

    def test_route_events_skip_startup_and_keep_movement(self) -> None:
        masks = qnb.build_route_masks(1800)
        self.assertEqual(qnb.route_events(masks), [
            (900, qnb.RIGHT_BOMB_MASK), (940, 0),
            (1150, qnb.LEFT_BOMB_MASK), (1190, 0),
            (1400, qnb.RIGHT_BOMB_MASK), (1440, 0)])

    def test_route_events_never_target_the_horizon(self) -> None:
        expected = {
            900: [],
            940: [(900, qnb.RIGHT_BOMB_MASK)],
            1150: [(900, qnb.RIGHT_BOMB_MASK), (940, 0)],
            1190: [(900, qnb.RIGHT_BOMB_MASK), (940, 0),
                   (1150, qnb.LEFT_BOMB_MASK)],
            1400: [(900, qnb.RIGHT_BOMB_MASK), (940, 0),
                   (1150, qnb.LEFT_BOMB_MASK), (1190, 0)],
            1440: [(900, qnb.RIGHT_BOMB_MASK), (940, 0),
                   (1150, qnb.LEFT_BOMB_MASK), (1190, 0),
                   (1400, qnb.RIGHT_BOMB_MASK)],
        }
        for active_frames, wanted in expected.items():
            events = qnb.route_events(qnb.build_route_masks(active_frames))
            self.assertEqual(events, wanted, f"active_frames {active_frames}")
            self.assertTrue(all(frame < active_frames
                                for frame, _mask in events),
                            f"active_frames {active_frames}: {events}")

    def test_route_events_reject_empty_masks(self) -> None:
        for value in ([], None, "masks"):
            with self.assertRaises(qnb.NeoBombermanError):
                qnb.route_events(value)


class CapturePredicateTests(unittest.TestCase):
    def _image(self, fill: int = 0) -> tuple[int, int, int, bytes]:
        size = qnb.CAPTURE_WIDTH * qnb.CAPTURE_HEIGHT * 3
        return (qnb.CAPTURE_WIDTH, qnb.CAPTURE_HEIGHT, 3, bytes([fill]) * size)

    def test_capture_pixels_keep_the_decoded_channel_count(self) -> None:
        image = self._image()
        fake = mock.Mock()
        fake.decode_png = mock.Mock(return_value=image)
        pixels = qnb._capture_pixels(
            fake, [{"path": "ignored.png", "target_frame": 120}])
        self.assertEqual(pixels[120], image)

    def test_three_channel_black_capture_is_recognized(self) -> None:
        self.assertTrue(smoke.capture_is_black(self._image()))

    def test_invalid_pixel_buffer_is_rejected(self) -> None:
        fake = mock.Mock()
        fake.decode_png = mock.Mock(return_value=(
            qnb.CAPTURE_WIDTH, qnb.CAPTURE_HEIGHT, 3, b"short"))
        with self.assertRaises(qnb.NeoBombermanError):
            qnb._capture_pixels(
                fake, [{"path": "ignored.png", "target_frame": 1}])

    def _moved(self, image: tuple[int, int, int, bytes],
               start: int, count: int) -> tuple[int, int, int, bytes]:
        changed = bytearray(image[3])
        for offset in range(start, start + count):
            changed[offset] = 255
        return (image[0], image[1], image[2], bytes(changed))

    def test_movement_ignores_changes_outside_the_playfield(self) -> None:
        image = self._image(0)
        stride = qnb.CAPTURE_WIDTH * image[2]
        # A full status row changes far more than the old 64-byte floor.
        status = self._moved(image, 0, stride)
        self.assertFalse(qnb._movement_changed(
            {1000: image, 1400: status}, [1000, 1400]))

    def test_movement_rejects_a_tiny_playfield_change(self) -> None:
        image = self._image(0)
        stride = qnb.CAPTURE_WIDTH * image[2]
        start = stride * qnb.MOVEMENT_PLAYFIELD_TOP
        tiny = self._moved(image, start, qnb.MOVEMENT_MIN_DIFFERING_BYTES)
        self.assertFalse(qnb._movement_changed(
            {1000: image, 1400: tiny}, [1000, 1400]))

    def test_movement_accepts_a_substantial_playfield_change(self) -> None:
        image = self._image(0)
        stride = qnb.CAPTURE_WIDTH * image[2]
        start = stride * qnb.MOVEMENT_PLAYFIELD_TOP
        region = (qnb.MOVEMENT_PLAYFIELD_BOTTOM -
                  qnb.MOVEMENT_PLAYFIELD_TOP) * stride
        threshold = region * qnb.MOVEMENT_MIN_DIFFERING_PERCENT // 100
        moved = self._moved(image, start, threshold)
        self.assertTrue(qnb._movement_changed(
            {1000: image, 1400: moved}, [1000, 1400]))


class ManifestTests(unittest.TestCase):
    def setUp(self) -> None:
        self.directory = tempfile.TemporaryDirectory(dir=ROOT / "build")
        self.root = Path(self.directory.name)
        (self.root / "bundle.bin").write_bytes(b"GNMV")
        (self.root / "core.dylib").write_bytes(b"core")
        (self.root / "schedule.json").write_bytes(b"{}")
        self.retroarch = self.root / "RetroArch.app"
        self.retroarch.mkdir()
        self._retroarch_patch = mock.patch.object(
            qnb, "RETROARCH_BUNDLE", self.retroarch)
        self._retroarch_patch.start()

    def tearDown(self) -> None:
        self._retroarch_patch.stop()
        self.directory.cleanup()

    def _document(self, **overrides) -> dict[str, object]:
        relative = self.root.relative_to(ROOT)
        document = {
            "schema": 1,
            "content_route": "gnmv",
            "bundle": str(relative / "bundle.bin"),
            "core": str(relative / "core.dylib"),
            "retroarch": str(self.retroarch),
            "schedule": str(relative / "schedule.json"),
            "active_frames": 1800,
            "capture_frames": [120, 400, 900, 1000, 1400],
            "sound_window": [900, 1500],
        }
        document.update(overrides)
        return document

    def _write(self, document: dict[str, object]) -> Path:
        path = self.root / "manifest.json"
        path.write_text(json.dumps(document))
        return path

    def test_valid_manifest_resolves_paths(self) -> None:
        manifest = qnb.load_manifest(self._write(self._document()))
        self.assertEqual(manifest["active_frames"], 1800)
        self.assertEqual(manifest["bundle"].name, "bundle.bin")
        self.assertTrue(manifest["bundle"].is_relative_to(ROOT))

    def test_absolute_outside_path_is_rejected(self) -> None:
        with self.assertRaises(qnb.NeoBombermanError):
            qnb.load_manifest(self._write(self._document(bundle="/etc/hosts")))

    def test_symlink_is_rejected(self) -> None:
        link = self.root / "link.bin"
        link.symlink_to(self.root / "bundle.bin")
        relative = self.root.relative_to(ROOT)
        with self.assertRaises(qnb.NeoBombermanError):
            qnb.load_manifest(self._write(self._document(bundle=str(relative / "link.bin"))))

    def test_missing_path_is_rejected(self) -> None:
        relative = self.root.relative_to(ROOT)
        with self.assertRaises(qnb.NeoBombermanError):
            qnb.load_manifest(self._write(
                self._document(bundle=str(relative / "absent.bin"))))

    def test_invalid_bounds_are_rejected(self) -> None:
        for overrides in (
                {"active_frames": 0},
                {"active_frames": qnb.MAX_ACTIVE_FRAMES + 1},
                {"capture_frames": [400, 120]},
                {"capture_frames": [1, 2, 3, 4, 5, 6, 7]},
                {"sound_window": [1500, 900]},
                {"sound_window": [900]}):
            with self.assertRaises(qnb.NeoBombermanError):
                qnb.load_manifest(self._write(self._document(**overrides)))

    def test_unknown_key_is_rejected(self) -> None:
        document = self._document()
        document["extra"] = True
        with self.assertRaises(qnb.NeoBombermanError):
            qnb.load_manifest(self._write(document))


class ReadinessTests(unittest.TestCase):
    def _write(self, document: dict[str, object]) -> Path:
        directory = tempfile.TemporaryDirectory(dir=ROOT / "build")
        self.addCleanup(directory.cleanup)
        path = Path(directory.name) / "host-readiness.json"
        path.write_text(json.dumps(document))
        return path

    def _valid(self, *, age_seconds: int = 0) -> dict[str, object]:
        recorded = dt.datetime.now(dt.timezone.utc) - dt.timedelta(seconds=age_seconds)
        return {"unlocked": True, "available": True, "confirmed_by_user": True,
                "recorded_at": recorded.isoformat().replace("+00:00", "Z")}

    def test_fresh_ready_document_is_accepted(self) -> None:
        self.assertTrue(qnb._load_readiness(self._write(self._valid())))

    def test_stale_document_is_rejected(self) -> None:
        with self.assertRaises(qnb.NeoBombermanError):
            qnb._load_readiness(self._write(self._valid(age_seconds=900)))

    def test_unconfirmed_document_is_rejected(self) -> None:
        document = self._valid()
        document["confirmed_by_user"] = False
        with self.assertRaises(qnb.NeoBombermanError):
            qnb._load_readiness(self._write(document))

    def test_non_utc_timestamp_is_rejected(self) -> None:
        document = self._valid()
        document["recorded_at"] = "2026-12-14T19:00:00+02:00"
        with self.assertRaises(qnb.NeoBombermanError):
            qnb._load_readiness(self._write(document))

    def test_missing_file_is_rejected(self) -> None:
        with self.assertRaises(qnb.NeoBombermanError):
            qnb._load_readiness(ROOT / "build" / "absent-readiness.json")


class ChipWindowTests(unittest.TestCase):
    NAMES = ("chip_clocks", "fm_key_on_writes", "ssg_register_writes",
             "adpcm_a_register_writes", "native_nonzero_frames")

    def _smoke(self, rows):
        fake = mock.Mock()
        fake.parse_frontend_audio_frames = mock.Mock(return_value=rows)
        return fake

    def _row(self, sequence: int, **chip) -> dict[str, object]:
        values = {name: 0 for name in self.NAMES}
        values.update(chip)
        return {"sequence": sequence, "chip": values}

    def test_per_frame_deltas_are_summed_within_origin_window(self) -> None:
        rows = [self._row(1, chip_clocks=135168, native_nonzero_frames=811),
                self._row(2, chip_clocks=135168, native_nonzero_frames=811),
                self._row(100, chip_clocks=135168),
                self._row(101, chip_clocks=135168, fm_key_on_writes=1),
                self._row(102, chip_clocks=135168,
                          adpcm_a_register_writes=13, native_nonzero_frames=812)]
        advanced, totals, count = qnb._chip_window_totals(
            self._smoke(rows), Path("ignored"), [0, 2], 100)
        self.assertTrue(advanced)
        self.assertEqual(count, 3)
        self.assertEqual(totals["chip_clocks"], 405504)
        self.assertEqual(totals["adpcm_a_register_writes"], 13)
        self.assertEqual(totals["native_nonzero_frames"], 812)

    def test_silent_window_is_rejected(self) -> None:
        rows = [self._row(100, chip_clocks=135168),
                self._row(101, chip_clocks=135168)]
        advanced, _totals, _count = qnb._chip_window_totals(
            self._smoke(rows), Path("ignored"), [0, 1], 100)
        self.assertFalse(advanced)

    def test_empty_window_is_rejected(self) -> None:
        advanced, _totals, count = qnb._chip_window_totals(
            self._smoke([]), Path("ignored"), [0, 1], 100)
        self.assertFalse(advanced)
        self.assertEqual(count, 0)


class ScheduleVerificationTests(unittest.TestCase):
    def _write(self, document: dict[str, object]) -> Path:
        directory = tempfile.TemporaryDirectory(dir=ROOT / "build")
        self.addCleanup(directory.cleanup)
        path = Path(directory.name) / "schedule.json"
        path.write_text(json.dumps(document))
        return path

    def test_matching_schedule_is_accepted(self) -> None:
        masks = qnb.build_route_masks(10)
        qnb._verify_schedule(self._write({"schema": 1, "masks": masks}), masks)

    def test_mismatched_schedule_is_rejected(self) -> None:
        masks = qnb.build_route_masks(10)
        with self.assertRaises(qnb.NeoBombermanError):
            qnb._verify_schedule(self._write({"schema": 1, "masks": masks[:-1]}), masks)

    def test_malformed_schedule_is_rejected(self) -> None:
        path = self._write({})
        path.write_text("{not json")
        with self.assertRaises(qnb.NeoBombermanError):
            qnb._verify_schedule(path, qnb.build_route_masks(10))

    def test_oversized_schedule_is_rejected(self) -> None:
        directory = tempfile.TemporaryDirectory(dir=ROOT / "build")
        self.addCleanup(directory.cleanup)
        path = Path(directory.name) / "schedule.json"
        path.write_bytes(b"{" + b" " * qnb.MAX_SCHEDULE_BYTES)
        with self.assertRaises(qnb.NeoBombermanError):
            qnb._verify_schedule(path, qnb.build_route_masks(10))

    def test_symlinked_schedule_is_rejected(self) -> None:
        directory = tempfile.TemporaryDirectory(dir=ROOT / "build")
        self.addCleanup(directory.cleanup)
        target = Path(directory.name) / "schedule.json"
        target.write_text(json.dumps({"schema": 1, "masks": qnb.build_route_masks(10)}))
        link = Path(directory.name) / "link.json"
        link.symlink_to(target)
        with self.assertRaises(qnb.NeoBombermanError):
            qnb._verify_schedule(link, qnb.build_route_masks(10))


class RunRefusalTests(unittest.TestCase):
    def setUp(self) -> None:
        self.fake_manifest = {
            "schema": 1, "content_route": "gnmv",
            "bundle": ROOT / "build" / "phase11" / "neobombe.gnmv",
            "core": qnb.OBSERVATION_CORE,
            "retroarch": RETROARCH_BUNDLE,
            "schedule": Path("schedule.json"),
            "active_frames": 1800,
            "capture_frames": [120, 400, 900, 1000, 1400],
            "sound_window": [900, 1500],
        }
        self.fake_smoke = mock.Mock()
        self.fake_smoke.SmokeBlocked = smoke.SmokeBlocked
        self.fake_smoke.run_mvs_active_scene = mock.Mock(
            side_effect=AssertionError("launch must not happen"))
        self.output = Path(tempfile.mkdtemp(dir=ROOT / "build"))
        self.addCleanup(lambda: __import__("shutil").rmtree(self.output))

    def test_requires_ready_flag(self) -> None:
        with mock.patch.object(qnb, "load_manifest", return_value=self.fake_manifest):
            with self.assertRaises(qnb.NeoBombermanError):
                qnb.run(Path("manifest.json"), self.output, ready=False)
        self.fake_smoke.run_mvs_active_scene.assert_not_called()

    def test_requires_readiness_file(self) -> None:
        with mock.patch.object(qnb, "load_manifest", return_value=self.fake_manifest), \
                mock.patch.object(qnb, "_load_readiness",
                                  side_effect=qnb.NeoBombermanError("missing")):
            with self.assertRaises(qnb.NeoBombermanError):
                qnb.run(Path("manifest.json"), self.output, ready=True)
        self.fake_smoke.run_mvs_active_scene.assert_not_called()

    def test_refuses_locked_or_unknown_session(self) -> None:
        for state in (True, None):
            with mock.patch.object(qnb, "load_manifest", return_value=self.fake_manifest), \
                    mock.patch.object(qnb, "_load_readiness", return_value={}), \
                    mock.patch.object(qnb, "_session_screen_locked", return_value=state), \
                    mock.patch.object(qnb, "_load_smoke", return_value=self.fake_smoke):
                with self.assertRaises(qnb.NeoBombermanError):
                    qnb.run(Path("manifest.json"), self.output, ready=True)
        self.fake_smoke.run_mvs_active_scene.assert_not_called()

    def test_smoke_blocked_becomes_a_finite_token(self) -> None:
        self.fake_smoke.refuse_stacked_launch = mock.Mock(
            side_effect=smoke.SmokeBlocked(
                "input", "process-local event has no post-target sample"))
        with mock.patch.object(qnb, "load_manifest", return_value=self.fake_manifest), \
                mock.patch.object(qnb, "_load_readiness", return_value={}), \
                mock.patch.object(qnb, "_session_screen_locked", return_value=False), \
                mock.patch.object(qnb, "_load_smoke", return_value=self.fake_smoke), \
                mock.patch.object(qnb, "_verify_schedule"):
            with self.assertRaises(qnb.NeoBombermanError) as context:
                qnb.run(Path("manifest.json"), self.output, ready=True)
        message = str(context.exception)
        self.assertIn("input", message)
        self.assertNotIn("/", message)


class MainErrorTests(unittest.TestCase):
    def test_oserror_is_reported_without_its_path(self) -> None:
        stderr = io.StringIO()
        with mock.patch.object(
                qnb, "_prepare_command",
                side_effect=OSError("/Users/private/secret")), \
                mock.patch("sys.stderr", stderr):
            code = qnb.main(["prepare", "--manifest", "m", "--output", "o"])
        self.assertEqual(code, 1)
        text = stderr.getvalue()
        self.assertIn("OSError", text)
        self.assertNotIn("/Users", text)

    def test_neo_bomberman_error_keeps_its_finite_token(self) -> None:
        stderr = io.StringIO()
        with mock.patch.object(
                qnb, "_prepare_command",
                side_effect=qnb.NeoBombermanError("manifest file is missing")), \
                mock.patch("sys.stderr", stderr):
            code = qnb.main(["prepare", "--manifest", "m", "--output", "o"])
        self.assertEqual(code, 1)
        self.assertIn("manifest file is missing", stderr.getvalue())


class PrepareTests(unittest.TestCase):
    def setUp(self) -> None:
        self.directory = tempfile.TemporaryDirectory(dir=ROOT / "build")
        self.root = Path(self.directory.name)
        self.bundle = self.root / "bundle.bin"
        self.bundle.write_bytes(b"GNMV")
        self.core = self.root / "core.dylib"
        self.core.write_bytes(b"core")
        self.retroarch = self.root / "RetroArch.app"
        self.retroarch.mkdir()
        self._retroarch_patch = mock.patch.object(
            qnb, "RETROARCH_BUNDLE", self.retroarch)
        self._retroarch_patch.start()
        relative = self.root.relative_to(ROOT)
        self.manifest = self.root / "manifest.json"
        self.manifest.write_text(json.dumps({
            "schema": 1, "content_route": "gnmv",
            "bundle": str(relative / "bundle.bin"),
            "core": str(relative / "core.dylib"),
            "retroarch": str(self.retroarch),
            "schedule": str(relative / "schedule.json"),
            "active_frames": 1800,
            "capture_frames": [120, 400, 900, 1000, 1400],
            "sound_window": [900, 1500],
        }))

    def tearDown(self) -> None:
        self._retroarch_patch.stop()
        self.directory.cleanup()

    def test_prepare_writes_path_free_plan_without_launch(self) -> None:
        plan = qnb.prepare(self.manifest, self.root)
        self.assertFalse(plan["launch_authorized"])
        self.assertFalse((self.root / "neobombe-actual").exists())
        self.assertEqual(plan["active_frames"], 1800)
        self.assertEqual(plan["readiness_path"], "build/phase13/host-readiness.json")
        schedule = json.loads((self.root / "neobombe-schedule.json").read_text())
        self.assertEqual(schedule["schema"], 1)
        self.assertEqual(len(schedule["masks"]), 1801)
        self.assertEqual(schedule["masks"][0], 0)
        text = json.dumps(plan)
        self.assertNotRegex(text, r"/(Users|home|private|tmp)/")


class RouteGuardTests(unittest.TestCase):
    def test_supported_routes(self) -> None:
        self.assertTrue(smoke._process_local_route_supported("gnmv", True))
        self.assertTrue(smoke._process_local_route_supported("zip", True))
        self.assertFalse(smoke._process_local_route_supported("gnmv", False))
        self.assertFalse(smoke._process_local_route_supported("zip", False))
        self.assertFalse(smoke._process_local_route_supported("other", True))
        self.assertFalse(smoke._process_local_route_supported(None, True))


class SelectedBundleTests(unittest.TestCase):
    def test_generic_bundle_is_accepted(self) -> None:
        self.assertTrue(smoke.is_normalized_mvs_bundle(generic_bundle()))
        self.assertEqual(smoke.normalized_mvs_bundle_limit(smoke.GNMV_PROFILE_GENERIC),
                         smoke.GNMV_GENERIC_MAX_BYTES)

    def test_invalid_generic_sizes_are_rejected(self) -> None:
        for sizes in ({2: 0x80001}, {2: 0x500002}, {6: 0x3000001}, {5: 0}, {1: 0x80002}):
            self.assertFalse(smoke.is_normalized_mvs_bundle(generic_bundle(sizes)),
                             f"sizes {sizes} should be rejected")

    def test_validate_inputs_accepts_generic_bundle(self) -> None:
        if not (RETROARCH_BUNDLE / "Contents" / "Info.plist").is_file():
            self.skipTest("pinned RetroArch bundle is unavailable")
        directory = tempfile.TemporaryDirectory(dir=ROOT / "build")
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        content = root / "selected.gnmv"
        content.write_bytes(generic_bundle())
        core = root / "glueyneo_libretro.dylib"
        core.write_bytes(b"core")
        args = argparse.Namespace(
            retroarch=RETROARCH_BUNDLE, core=core, content=content,
            content_route="gnmv", system_bios=None, comparison_bundle=content)
        _executable, _core, _content, identity = smoke.validate_inputs(args)
        self.assertEqual(identity["content_kind"], "selected-mvs")
        self.assertEqual(identity["content_route"], "gnmv")


if __name__ == "__main__":
    unittest.main()
