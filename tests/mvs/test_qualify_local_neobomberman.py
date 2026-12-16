#!/usr/bin/env python3
"""Unit checks for the bounded Neo Bomberman actual-route driver."""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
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


def _temporary_build_directory() -> tempfile.TemporaryDirectory[str]:
    """Create a temp dir under build/, creating build/ for clean checkouts."""
    build_root = ROOT / "build"
    build_root.mkdir(parents=True, exist_ok=True)
    return tempfile.TemporaryDirectory(dir=build_root)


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
        masks = qnb.build_route_masks(3600)
        self.assertEqual(len(masks), 3601)
        self.assertEqual(masks[0], 0)
        self.assertEqual(masks[1:9], [qnb.COIN_MASK] * 8)
        self.assertEqual(masks[599:607], [qnb.START_MASK] * 8)
        self.assertEqual(masks[900:940], [qnb.RIGHT_BOMB_MASK] * 40)
        self.assertEqual(masks[1150:1190], [qnb.LEFT_BOMB_MASK] * 40)
        self.assertEqual(masks[1400:1440], [qnb.RIGHT_BOMB_MASK] * 40)
        self.assertEqual(masks[2400:2440], [qnb.RIGHT_BOMB_MASK] * 40)
        self.assertEqual(masks[2700:2740], [qnb.LEFT_BOMB_MASK] * 40)
        self.assertEqual(masks[3000:3040], [qnb.RIGHT_BOMB_MASK] * 40)
        self.assertTrue(all(mask == 0 for mask in masks[607:900]))
        self.assertEqual(masks[2000:2008], [0x40] * 8)
        self.assertTrue(all(mask == 0 for mask in masks[1440:2000]))
        self.assertTrue(all(mask == 0 for mask in masks[2008:2400]))
        self.assertTrue(all(mask == 0 for mask in masks[2440:2700]))
        self.assertTrue(all(mask == 0 for mask in masks[2740:3000]))
        self.assertTrue(all(mask == 0 for mask in masks[3040:]))

    def test_invalid_frame_count_is_rejected(self) -> None:
        for value in (0, -1, qnb.MAX_ACTIVE_FRAMES + 1, True, "1800"):
            with self.assertRaises(qnb.NeoBombermanError):
                qnb.build_route_masks(value)

    def test_small_schedule_is_clipped(self) -> None:
        masks = qnb.build_route_masks(10)
        self.assertEqual(len(masks), 11)
        self.assertEqual(masks[1:9], [qnb.COIN_MASK] * 8)

    def test_route_events_skip_startup_and_keep_movement(self) -> None:
        masks = qnb.build_route_masks(3600)
        self.assertEqual(qnb.route_events(masks), [
            (900, qnb.RIGHT_BOMB_MASK), (940, 0),
            (1150, qnb.LEFT_BOMB_MASK), (1190, 0),
            (1400, qnb.RIGHT_BOMB_MASK), (1440, 0),
            (2000, 0x40), (2008, 0),
            (2400, qnb.RIGHT_BOMB_MASK), (2440, 0),
            (2700, qnb.LEFT_BOMB_MASK), (2740, 0),
            (3000, qnb.RIGHT_BOMB_MASK), (3040, 0)])

    def test_route_events_never_target_the_horizon(self) -> None:
        for active_frames in (900, 940, 1150, 1190, 1400, 1440, 2000, 2008,
                              2400, 2440, 2700, 2740, 3000, 3040):
            events = qnb.route_events(qnb.build_route_masks(active_frames))
            self.assertTrue(all(frame < active_frames
                                for frame, _mask in events),
                            f"active_frames {active_frames}: {events}")
            self.assertNotIn(active_frames, [frame for frame, _mask in events])
        full = qnb.route_events(qnb.build_route_masks(3600))
        self.assertEqual(full[-1], (3040, 0))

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
        self.directory = _temporary_build_directory()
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
                {"capture_frames": [120, 400]},
                {"capture_frames": [1, 2, 3, 4, 5, 6, 7]},
                {"sound_window": [1500, 900]},
                {"sound_window": [900]}):
            with self.assertRaises(qnb.NeoBombermanError):
                qnb.load_manifest(self._write(self._document(**overrides)))

    def test_boolean_schema_is_rejected(self) -> None:
        with self.assertRaises(qnb.NeoBombermanError):
            qnb.load_manifest(self._write(self._document(schema=True)))

    def test_unknown_key_is_rejected(self) -> None:
        document = self._document()
        document["extra"] = True
        with self.assertRaises(qnb.NeoBombermanError):
            qnb.load_manifest(self._write(document))


class ReadinessTests(unittest.TestCase):
    def _write(self, document: dict[str, object]) -> Path:
        directory = _temporary_build_directory()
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
        directory = _temporary_build_directory()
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

    def test_boolean_schedule_schema_is_rejected(self) -> None:
        masks = qnb.build_route_masks(10)
        with self.assertRaises(qnb.NeoBombermanError):
            qnb._verify_schedule(
                self._write({"schema": True, "masks": masks}), masks)

    def test_malformed_schedule_is_rejected(self) -> None:
        path = self._write({})
        path.write_text("{not json")
        with self.assertRaises(qnb.NeoBombermanError):
            qnb._verify_schedule(path, qnb.build_route_masks(10))

    def test_oversized_schedule_is_rejected(self) -> None:
        directory = _temporary_build_directory()
        self.addCleanup(directory.cleanup)
        path = Path(directory.name) / "schedule.json"
        path.write_bytes(b"{" + b" " * qnb.MAX_SCHEDULE_BYTES)
        with self.assertRaises(qnb.NeoBombermanError):
            qnb._verify_schedule(path, qnb.build_route_masks(10))

    def test_symlinked_schedule_is_rejected(self) -> None:
        directory = _temporary_build_directory()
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
        (ROOT / "build").mkdir(parents=True, exist_ok=True)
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
                side_effect=OSError("/" + "Users" + "/private/secret")), \
                mock.patch("sys.stderr", stderr):
            code = qnb.main(["prepare", "--manifest", "m", "--output", "o"])
        self.assertEqual(code, 1)
        text = stderr.getvalue()
        self.assertIn("OSError", text)
        self.assertNotIn("/Users", text)

    def test_unexpected_exception_is_reported_without_a_traceback(self) -> None:
        for error in (KeyError("/" + "Users" + "/private/secret"),
                      RuntimeError("/" + "Users" + "/private/secret")):
            stderr = io.StringIO()
            with mock.patch.object(
                    qnb, "_prepare_command", side_effect=error), \
                    mock.patch("sys.stderr", stderr):
                code = qnb.main(["prepare", "--manifest", "m", "--output", "o"])
            self.assertEqual(code, 1)
            text = stderr.getvalue()
            self.assertIn(type(error).__name__, text)
            self.assertNotIn("/Users", text)
            self.assertNotIn("Traceback", text)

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
        self.directory = _temporary_build_directory()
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

    def test_prepare_never_loads_or_launches_a_frontend(self) -> None:
        with mock.patch.object(qnb, "_load_smoke") as loader:
            qnb.prepare(self.manifest, self.root)
        loader.assert_not_called()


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
        directory = _temporary_build_directory()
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


def first_fault_line(*, valid: int = 1, component: int = 1, stage: int = 3,
                     reason: int = 1, pc_valid: int = 1, pc: int = 0x2222,
                     opcode_valid: int = 1, opcode: int = 0x81) -> str:
    return (
        "glueyneo: MVS first fault: valid=%d component=%d stage=%d reason=%d "
        "site=3 cause=2 status=0 pc_valid=%d pc=%08x opcode_valid=%d "
        "opcode=%04x bus_valid=0 bus_operation=0 bus_width=0 "
        "bus_address=00000000"
        % (valid, component, stage, reason, pc_valid, pc, opcode_valid, opcode))


class FirstFaultParsingTests(unittest.TestCase):
    def test_valid_line_parses_every_ledger_field(self) -> None:
        site = qnb.parse_first_fault_line(first_fault_line(), 432)
        self.assertEqual(site["component"], "main_cpu")
        self.assertEqual(site["stage"], "execute")
        self.assertEqual(site["reason"], "internal_failure")
        self.assertEqual(site["pc"], 0x2222)
        self.assertEqual(site["opcode"], 0x81)
        self.assertEqual(site["active_frames"], 432)

    def test_frontend_log_prefix_is_tolerated(self) -> None:
        line = "[INFO] [frontend] " + first_fault_line(component=2, stage=5, reason=3)
        site = qnb.parse_first_fault_line(line, 10)
        self.assertEqual(site["component"], "sound_cpu")
        self.assertEqual(site["stage"], "sound_catchup")
        self.assertEqual(site["reason"], "cycle_limit")

    def test_invalid_pc_and_opcode_are_null(self) -> None:
        site = qnb.parse_first_fault_line(
            first_fault_line(pc_valid=0, pc=0, opcode_valid=0, opcode=0), 1)
        self.assertIsNone(site["pc"])
        self.assertIsNone(site["opcode"])

    def test_numeric_codes_map_to_native_tokens(self) -> None:
        components = {1: "main_cpu", 2: "sound_cpu", 3: "board", 4: "internal"}
        stages = {1: "observe", 2: "irq_update", 3: "execute", 4: "bus_access",
                  5: "sound_catchup", 6: "watchdog_reset", 7: "timing_accounting"}
        reasons = {1: "internal_failure", 2: "bus_failure", 3: "cycle_limit",
                   4: "invalid_state", 5: "clock_overflow",
                   6: "accounting_mismatch"}
        for code, token in components.items():
            site = qnb.parse_first_fault_line(first_fault_line(component=code), 1)
            self.assertEqual(site["component"], token)
        for code, token in stages.items():
            site = qnb.parse_first_fault_line(first_fault_line(stage=code), 1)
            self.assertEqual(site["stage"], token)
        for code, token in reasons.items():
            site = qnb.parse_first_fault_line(first_fault_line(reason=code), 1)
            self.assertEqual(site["reason"], token)

    def test_malformed_lines_are_rejected(self) -> None:
        bad = [
            "no marker here",
            "glueyneo: MVS first fault: valid=1 component=1",
            first_fault_line(valid=0),
            first_fault_line(component=0),
            first_fault_line(component=9),
            first_fault_line(stage=0),
            first_fault_line(reason=7),
            first_fault_line(pc_valid=2),
            first_fault_line(opcode_valid=2),
            first_fault_line(pc=0x1FFFFFFFF),
            "glueyneo: MVS first fault: " + "x" * qnb.MAX_FAULT_LINE_BYTES,
            None,
            b"glueyneo: MVS first fault: valid=1",
        ]
        for line in bad:
            with self.assertRaises(qnb.NeoBombermanError):
                qnb.parse_first_fault_line(line, 1)

    def test_unicode_digit_field_is_rejected(self) -> None:
        line = first_fault_line().replace("valid=1", "valid=²")
        with self.assertRaises(qnb.NeoBombermanError):
            qnb.parse_first_fault_line(line, 1)

    def test_lone_surrogate_line_is_rejected(self) -> None:
        with self.assertRaises(qnb.NeoBombermanError):
            qnb.parse_first_fault_line("\ud800" + first_fault_line(), 1)

    def test_invalid_active_frame_count_is_rejected(self) -> None:
        for value in (-1, qnb.MAX_ACTIVE_FRAMES + 1, True, "432"):
            with self.assertRaises(qnb.NeoBombermanError):
                qnb.parse_first_fault_line(first_fault_line(), value)


class RecordReplayFaultTests(unittest.TestCase):
    def setUp(self) -> None:
        self.directory = _temporary_build_directory()
        self.root = Path(self.directory.name)

    def tearDown(self) -> None:
        self.directory.cleanup()

    def _receipt(self, **overrides) -> Path:
        document = {"stop_reason": "fault",
                    "fault_line": first_fault_line(),
                    "frames_executed": 432}
        document.update(overrides)
        path = self.root / "replay.json"
        path.write_text(json.dumps(document))
        return path

    def test_creates_ledger_with_all_six_fields(self) -> None:
        ledger = self.root / "ledger.json"
        site = qnb.record_replay_fault(self._receipt(), ledger)
        for name in ("component", "stage", "reason", "pc", "opcode",
                     "active_frames"):
            self.assertIn(name, site)
        self.assertEqual(site["component"], "main_cpu")
        self.assertEqual(site["active_frames"], 432)
        self.assertEqual(site["source"], "replay")
        self.assertEqual(site["fault_line_sha256"],
                         hashlib.sha256(first_fault_line().encode()).hexdigest())
        document = json.loads(ledger.read_text())
        self.assertEqual(document["sites"], [site])
        self.assertNotRegex(ledger.read_text(), r"/(Users|home|private|tmp)/")

    def test_appends_to_existing_ledger_and_preserves_other_keys(self) -> None:
        ledger = self.root / "ledger.json"
        ledger.write_text(json.dumps({
            "sites": [{"component": "board", "stage": "watchdog_reset"}],
            "final_route": {"status": "active_frames_completed"}}))
        qnb.record_replay_fault(self._receipt(), ledger)
        document = json.loads(ledger.read_text())
        self.assertEqual(len(document["sites"]), 2)
        self.assertEqual(document["sites"][0]["component"], "board")
        self.assertEqual(document["sites"][1]["source"], "replay")
        self.assertEqual(document["final_route"],
                         {"status": "active_frames_completed"})

    def test_non_fault_receipt_is_rejected(self) -> None:
        with self.assertRaises(qnb.NeoBombermanError):
            qnb.record_replay_fault(
                self._receipt(stop_reason="schedule-end"), self.root / "ledger.json")

    def test_missing_fault_line_is_rejected(self) -> None:
        for value in (None, "", "   "):
            with self.assertRaises(qnb.NeoBombermanError):
                qnb.record_replay_fault(
                    self._receipt(fault_line=value), self.root / "ledger.json")

    def test_missing_receipt_is_rejected(self) -> None:
        with self.assertRaises(qnb.NeoBombermanError):
            qnb.record_replay_fault(
                self.root / "absent.json", self.root / "ledger.json")

    def test_record_fault_subcommand_round_trip(self) -> None:
        ledger = self.root / "ledger.json"
        stdout = io.StringIO()
        with mock.patch("sys.stdout", stdout):
            code = qnb.main(["record-fault", "--replay",
                             str(self._receipt()), "--ledger", str(ledger)])
        self.assertEqual(code, 0)
        printed = json.loads(stdout.getvalue())
        self.assertEqual(printed["status"], "recorded")
        self.assertEqual(printed["component"], "main_cpu")
        self.assertEqual(len(json.loads(ledger.read_text())["sites"]), 1)


class RunReceiptTests(unittest.TestCase):
    """Exercise the successful run path with a mocked frontend."""

    def setUp(self) -> None:
        self.directory = _temporary_build_directory()
        self.root = Path(self.directory.name)
        self.bundle = self.root / "bundle.gnmv"
        self.bundle.write_bytes(b"GNMV")
        self.core = self.root / "core.dylib"
        self.core.write_bytes(b"core")
        self.output = self.root / "out"
        self.manifest = {
            "schema": 1, "content_route": "gnmv", "bundle": self.bundle,
            "core": self.core, "retroarch": RETROARCH_BUNDLE,
            "schedule": self.root / "schedule.json", "active_frames": 10,
            "capture_frames": [1, 2, 3], "sound_window": [0, 1],
        }
        self.images = {1: self._image(), 2: self._image(),
                       3: self._moved(self._image())}
        captures = [
            {"path": f"capture-{frame}.png", "target_frame": frame,
             "sha256": f"{frame:064x}"}
            for frame in (1, 2, 3)
        ]
        rows = [
            {"sequence": 1, "chip": self._chip(native_nonzero_frames=1)},
            {"sequence": 2, "chip": self._chip(fm_key_on_writes=1,
                                              native_nonzero_frames=1)},
        ]
        actual = {
            "captures": captures,
            "audio_evidence": {"capture": {}, "route": {}, "delivery": "normal"},
            "active_origin_sample_sequence": 1,
            "active_origin_video_sequence": 5,
            "configuration_work_directory": str(self.root / "work"),
            "frontend_exit_code": 0,
        }
        self.fake_smoke = mock.Mock()
        self.fake_smoke.SmokeBlocked = smoke.SmokeBlocked
        self.fake_smoke.refuse_stacked_launch = mock.Mock()
        self.fake_smoke.run_mvs_active_scene = mock.Mock(return_value=actual)
        self.fake_smoke.decode_png = mock.Mock(
            side_effect=lambda path: self.images[
                int(Path(str(path)).stem.rsplit("-", 1)[1])])
        self.fake_smoke.capture_is_black = mock.Mock(return_value=False)
        self.fake_smoke.frontend_audio_evidence_is_valid = mock.Mock(
            return_value=True)
        self.fake_smoke.parse_frontend_audio_frames = mock.Mock(return_value=rows)
        self.fake_smoke.running_retroarch_pids = mock.Mock(return_value=set())

    def tearDown(self) -> None:
        self.directory.cleanup()

    def _chip(self, **overrides) -> dict[str, int]:
        values = {"chip_clocks": 135168, "fm_key_on_writes": 0,
                  "ssg_register_writes": 0, "adpcm_a_register_writes": 0,
                  "native_nonzero_frames": 0}
        values.update(overrides)
        return values

    def _image(self) -> tuple[int, int, int, bytes]:
        size = qnb.CAPTURE_WIDTH * qnb.CAPTURE_HEIGHT * 3
        return (qnb.CAPTURE_WIDTH, qnb.CAPTURE_HEIGHT, 3, bytes(size))

    def _moved(self, image: tuple[int, int, int, bytes]
               ) -> tuple[int, int, int, bytes]:
        stride = qnb.CAPTURE_WIDTH * image[2]
        start = stride * qnb.MOVEMENT_PLAYFIELD_TOP
        region = (qnb.MOVEMENT_PLAYFIELD_BOTTOM -
                  qnb.MOVEMENT_PLAYFIELD_TOP) * stride
        threshold = region * qnb.MOVEMENT_MIN_DIFFERING_PERCENT // 100
        changed = bytearray(image[3])
        for offset in range(start, start + threshold):
            changed[offset] = 255
        return (image[0], image[1], image[2], bytes(changed))

    def test_run_writes_a_passing_receipt_without_a_real_frontend(self) -> None:
        with mock.patch.object(qnb, "load_manifest", return_value=self.manifest), \
                mock.patch.object(qnb, "_load_readiness", return_value={}), \
                mock.patch.object(qnb, "_session_screen_locked", return_value=False), \
                mock.patch.object(qnb, "_load_smoke", return_value=self.fake_smoke), \
                mock.patch.object(qnb, "_verify_schedule"):
            receipt = qnb.run(Path("manifest.json"), self.output, ready=True)
        self.assertEqual(receipt["status"], "pass")
        self.assertTrue(receipt["video"]["movement_changed"])
        self.assertTrue(receipt["audio"]["chip_counters_advanced"])
        self.assertTrue((self.output / "neobombe-actual-receipt.json").is_file())
        self.fake_smoke.run_mvs_active_scene.assert_called_once()


if __name__ == "__main__":
    unittest.main()
