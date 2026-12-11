#!/usr/bin/env python3
"""Unit and integration checks for the private route replay tool."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import struct
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests" / "libretro"))

import retroarch_smoke as smoke  # noqa: E402
from tools.mvs import replay_route  # noqa: E402


class BsvParseTests(unittest.TestCase):
    def test_round_trip_preserves_every_frame_mask(self) -> None:
        masks = [0, 0, 64, 64, 128, 128, 0, 0, 64, 0]
        data = smoke.mvs_input_replay_bytes(
            masks, dense_from=1, dense_until=len(masks), force_two_ports=True)
        self.assertEqual(replay_route.parse_bsv(data), masks[1:])

    def test_two_port_masks_are_preserved(self) -> None:
        masks = [0, 64, 64 | (128 << 10), 0]
        data = smoke.mvs_input_replay_bytes(
            masks, dense_from=1, dense_until=len(masks), force_two_ports=True)
        self.assertEqual(replay_route.parse_bsv(data), masks[1:])

    def test_bad_magic_is_rejected(self) -> None:
        with self.assertRaises(replay_route.ReplayRouteError):
            replay_route.parse_bsv(b"nope" + b"\0" * 36)

    def test_truncated_frame_is_rejected(self) -> None:
        data = smoke.mvs_input_replay_bytes(
            [0, 64], dense_from=1, dense_until=2, force_two_ports=True)
        with self.assertRaises(replay_route.ReplayRouteError):
            replay_route.parse_bsv(data[:-1])

    def test_keyboard_events_are_rejected(self) -> None:
        header = struct.pack("<10I", 0x42535632, 1, 0, 0, 0, 0, 0, 0, 0, 0)
        with self.assertRaises(replay_route.ReplayRouteError):
            replay_route.parse_bsv(header + struct.pack("<BH", 1, 0) + b"f")


class ScheduleTests(unittest.TestCase):
    def test_round_trip(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "schedule.json"
            masks = [0, 64, 64, 128]
            digest = replay_route.write_schedule(path, masks)
            self.assertEqual(replay_route.read_schedule(path), masks)
            self.assertEqual(len(digest), 64)

    def test_invalid_schema_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "schedule.json"
            path.write_text(json.dumps({"schema": 2, "masks": [0]}))
            with self.assertRaises(replay_route.ReplayRouteError):
                replay_route.read_schedule(path)

    def test_out_of_range_mask_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "schedule.json"
            path.write_text(json.dumps({"schema": 1, "masks": [0x100000]}))
            with self.assertRaises(replay_route.ReplayRouteError):
                replay_route.read_schedule(path)


class ReplayTests(unittest.TestCase):
    def test_public_fixture_replays_to_schedule_end(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            schedule = root / "schedule.json"
            receipt = root / "receipt.json"
            masks = [0, 0, 64, 64, 128, 128, 0, 0]
            replay_route.write_schedule(schedule, masks)
            result = replay_route.replay(
                self.core, self.content, masks, max_frames=len(masks))
            receipt.write_text(json.dumps(result))
            self.assertEqual(result["stop_reason"], "schedule-end")
            self.assertEqual(result["frames_executed"], len(masks))
            self.assertIsNone(result["fault_line"])
            self.assertEqual(result["checkpoint"]["status"], "not-requested")

    def test_missing_content_fails_closed(self) -> None:
        with self.assertRaises(replay_route.ReplayRouteError):
            replay_route.replay(self.core, Path("/nonexistent/content.bin"), [0, 64])

    def test_checkpoint_unsupported_content_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            state = Path(temporary) / "state.bin"
            with self.assertRaises(replay_route.ReplayRouteError):
                replay_route.replay(
                    self.core, self.content, [0, 64, 64, 128],
                    checkpoint_save=state, checkpoint_frame=2)

    @classmethod
    def setUpClass(cls) -> None:
        parser = argparse.ArgumentParser(add_help=False)
        parser.add_argument("--core", type=Path)
        parser.add_argument("--content", type=Path)
        args, _ = parser.parse_known_args()
        cls.core = args.core or Path("build/owned-release/glueyneo_libretro.dylib")
        cls.content = args.content or Path("build/owned-debug-isolated/public-playable.bin")
        if not cls.core.is_file() or not cls.content.is_file():
            raise unittest.SkipTest("replay core or public fixture is unavailable")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--core", type=Path)
    parser.add_argument("--content", type=Path)
    args, remaining = parser.parse_known_args()
    unittest.main(argv=[sys.argv[0], *remaining])


if __name__ == "__main__":
    raise SystemExit(main())
