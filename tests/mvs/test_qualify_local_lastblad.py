#!/usr/bin/env python3
"""Unit checks for the bounded The Last Blade coverage driver."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from tools.mvs import qualify_local_lastblad as qlb  # noqa: E402

ABSOLUTE_PATH = re.compile(r"/(Users|home|private|tmp|var|etc|opt|Volumes)/")
NATIVE_FAILURE = {
    "component": "main_cpu",
    "stage": "execute",
    "reason": "internal_failure",
    "site": "main_execution",
    "site_valid": True,
    "device_cause": "owned_cpu",
    "device_cause_valid": True,
    "underlying_status": "owned_cpu_unsupported_opcode",
    "underlying_status_valid": True,
    "emulated_cycle": 57422936,
    "emulated_cycle_valid": True,
    "completed_main_instructions": 6810709,
    "instruction_boundary_valid": True,
    "pc": 11550,
    "pc_valid": True,
    "opcode": 13307,
    "opcode_valid": True,
    "operation": "unknown",
    "address": 0,
    "width": 0,
    "bus_access_valid": False,
}


def _temporary_build_directory() -> tempfile.TemporaryDirectory[str]:
    build_root = ROOT / "build"
    build_root.mkdir(parents=True, exist_ok=True)
    return tempfile.TemporaryDirectory(dir=build_root)


def _receipt(**overrides) -> dict[str, object]:
    receipt: dict[str, object] = {
        "status": "unsupported_guest_event",
        "guest_executed": True,
        "start_observed": False,
        "active_frames_requested": 3600,
        "active_frames_completed": 0,
        "first_unsupported_event": {
            "pc": 11550, "opcode": 13307,
            "mame_unmapped_write_count": 0,
            "mame_watchdog_pet_count": 1146417,
            "mame_watchdog_reset_count": 0,
        },
        "native_failure": dict(NATIVE_FAILURE),
    }
    receipt.update(overrides)
    return receipt


class RouteMaskTests(unittest.TestCase):
    def test_positions_and_bounds(self) -> None:
        masks = qlb.build_route_masks(3600)
        self.assertEqual(len(masks), 3601)
        self.assertEqual(masks[0], 0)
        self.assertEqual(masks[1:9], [qlb.COIN_MASK] * 8)
        self.assertEqual(masks[599:607], [qlb.START_MASK] * 8)
        self.assertTrue(all(mask == 0 for mask in masks[9:599]))
        self.assertTrue(all(mask == 0 for mask in masks[607:]))

    def test_invalid_frame_count_is_rejected(self) -> None:
        for value in (0, -1, qlb.MAX_ACTIVE_FRAMES + 1, True, "1800"):
            with self.assertRaises(qlb.LastBladeError):
                qlb.build_route_masks(value)

    def test_small_schedule_is_clipped(self) -> None:
        masks = qlb.build_route_masks(10)
        self.assertEqual(len(masks), 11)
        self.assertEqual(masks[1:9], [qlb.COIN_MASK] * 8)
        self.assertEqual(masks[9], 0)
        partial = qlb.build_route_masks(600)
        self.assertEqual(len(partial), 601)
        self.assertEqual(partial[599], qlb.START_MASK)


class PrepareTests(unittest.TestCase):
    def test_prepare_writes_no_launch_path_free_plan(self) -> None:
        with _temporary_build_directory() as tmp:
            root = Path(tmp)
            bundle = root / "bundle.gnmv"
            bundle.write_bytes(b"GNMV" + b"\0" * 16)
            core = root / "core.dylib"
            core.write_bytes(b"core")
            output = root / "out"
            plan = qlb.prepare(bundle, 3600, output, core)
            self.assertFalse(plan["launch_authorized"])
            self.assertEqual(plan["schema"], 1)
            self.assertEqual(plan["active_frames"], 3600)
            self.assertIn("schedule_sha256", plan)
            self.assertIn("content_sha256", plan)
            self.assertIn("core_sha256", plan)
            schedule = json.loads(
                (output / "lastblad-schedule.json").read_text(encoding="utf-8"))
            self.assertEqual(schedule["schema"], 1)
            self.assertEqual(len(schedule["masks"]), 3601)
            plan_text = (output / "lastblad-plan.json").read_text(encoding="utf-8")
            self.assertNotIn(str(bundle), plan_text)
            self.assertNotIn(str(root), plan_text)
            self.assertIsNone(ABSOLUTE_PATH.search(plan_text))

    def test_prepare_omits_core_hash_without_core(self) -> None:
        with _temporary_build_directory() as tmp:
            bundle = Path(tmp) / "bundle.gnmv"
            bundle.write_bytes(b"GNMV" + b"\0" * 8)
            plan = qlb.prepare(bundle, 100, Path(tmp) / "out")
            self.assertNotIn("core_sha256", plan)


class RecordNativeFaultTests(unittest.TestCase):
    def _write(self, root: Path, name: str, document: object) -> Path:
        path = root / name
        path.write_text(json.dumps(document), encoding="utf-8")
        return path

    def test_maps_native_failure_into_ledger(self) -> None:
        with _temporary_build_directory() as tmp:
            root = Path(tmp)
            receipt_path = self._write(root, "receipt.json", _receipt())
            ledger_path = root / "ledger.json"
            result = qlb.record_native_fault(
                receipt_path, ledger_path, "fixed",
                "MOVE.W (d8,PC,Xn),(xxx).L",
                "lastblad_move_word_pc_indexed_admitted_14_01")
            self.assertTrue(result["recorded"])
            site = result["site"]
            self.assertEqual(site["component"], "main_cpu")
            self.assertEqual(site["stage"], "execute")
            self.assertEqual(site["reason"], "internal_failure")
            self.assertEqual(site["pc"], 11550)
            self.assertEqual(site["opcode"], 13307)
            self.assertEqual(site["active_frames"], 0)
            self.assertEqual(site["status"], "owned_cpu_unsupported_opcode")
            self.assertEqual(site["disposition"], "fixed")
            self.assertTrue(site["fixed_here"])
            self.assertEqual(site["source"], "native")
            self.assertIn("fix", site)
            self.assertNotIn("deferred_reason", site)
            expected_digest = hashlib.sha256(receipt_path.read_bytes()).hexdigest()
            self.assertEqual(site["receipt_sha256"], expected_digest)

            ledger_text = ledger_path.read_text(encoding="utf-8")
            ledger = json.loads(ledger_text)
            self.assertEqual(ledger["sites"][0]["pc"], 11550)
            self.assertEqual(ledger["sites"][0]["opcode"], 13307)
            self.assertTrue(ledger["sites"][0]["fixed_here"])
            self.assertIsNone(ABSOLUTE_PATH.search(ledger_text))

    def test_open_disposition_uses_deferred_reason(self) -> None:
        with _temporary_build_directory() as tmp:
            root = Path(tmp)
            receipt_path = self._write(root, "receipt.json", _receipt())
            ledger_path = root / "ledger.json"
            result = qlb.record_native_fault(
                receipt_path, ledger_path, "open", "pending",
                "observed_after_14_01")
            site = result["site"]
            self.assertFalse(site["fixed_here"])
            self.assertIn("deferred_reason", site)
            self.assertNotIn("fix", site)

    def test_clean_success_records_nothing(self) -> None:
        with _temporary_build_directory() as tmp:
            root = Path(tmp)
            receipt_path = self._write(root, "receipt.json", {
                "status": "active_frames_completed",
                "start_observed": True,
                "active_frames_requested": 3600,
                "active_frames_completed": 3600,
            })
            ledger_path = root / "ledger.json"
            result = qlb.record_native_fault(
                receipt_path, ledger_path, "fixed", "none", "no_fault")
            self.assertEqual(result, {"recorded": False})
            self.assertFalse(ledger_path.exists())

    def test_append_preserves_existing_sites_and_keys(self) -> None:
        with _temporary_build_directory() as tmp:
            root = Path(tmp)
            receipt_path = self._write(root, "receipt.json", _receipt())
            ledger_path = root / "ledger.json"
            ledger_path.write_text(json.dumps({
                "schema": 1,
                "sites": [{"pc": 1, "opcode": 2, "component": "board"}],
                "note": "keep",
            }), encoding="utf-8")
            qlb.record_native_fault(
                receipt_path, ledger_path, "fixed", "MOVE.W", "admitted")
            ledger = json.loads(ledger_path.read_text(encoding="utf-8"))
            self.assertEqual(ledger["schema"], 1)
            self.assertEqual(ledger["note"], "keep")
            self.assertEqual(len(ledger["sites"]), 2)
            self.assertEqual(ledger["sites"][0]["pc"], 1)
            self.assertEqual(ledger["sites"][1]["pc"], 11550)

    def test_refuses_malformed_schema(self) -> None:
        with _temporary_build_directory() as tmp:
            root = Path(tmp)
            broken = dict(NATIVE_FAILURE)
            del broken["site_valid"]
            receipt_path = self._write(
                root, "receipt.json", _receipt(native_failure=broken))
            with self.assertRaises(qlb.LastBladeError):
                qlb.record_native_fault(
                    receipt_path, root / "ledger.json", "fixed", "x", "y")

    def test_refuses_valid_flag_mismatch(self) -> None:
        with _temporary_build_directory() as tmp:
            root = Path(tmp)
            broken = dict(NATIVE_FAILURE)
            broken["site_valid"] = False  # site is not "unknown"
            receipt_path = self._write(
                root, "receipt.json", _receipt(native_failure=broken))
            with self.assertRaises(qlb.LastBladeError):
                qlb.record_native_fault(
                    receipt_path, root / "ledger.json", "fixed", "x", "y")

    def test_refuses_unknown_tokens(self) -> None:
        with _temporary_build_directory() as tmp:
            root = Path(tmp)
            broken = dict(NATIVE_FAILURE)
            broken["component"] = "bogus"
            receipt_path = self._write(
                root, "receipt.json", _receipt(native_failure=broken))
            with self.assertRaises(qlb.LastBladeError):
                qlb.record_native_fault(
                    receipt_path, root / "ledger.json", "fixed", "x", "y")

    def test_refuses_bad_disposition(self) -> None:
        with _temporary_build_directory() as tmp:
            root = Path(tmp)
            receipt_path = self._write(root, "receipt.json", _receipt())
            with self.assertRaises(qlb.LastBladeError):
                qlb.record_native_fault(
                    receipt_path, root / "ledger.json", "maybe", "x", "y")

    def test_refuses_absolute_path_in_note(self) -> None:
        with _temporary_build_directory() as tmp:
            root = Path(tmp)
            receipt_path = self._write(root, "receipt.json", _receipt())
            with self.assertRaises(qlb.LastBladeError):
                qlb.record_native_fault(
                    receipt_path, root / "ledger.json", "fixed", "x",
                    "/Users/someone/private")

    def test_refuses_missing_receipt(self) -> None:
        with _temporary_build_directory() as tmp:
            root = Path(tmp)
            with self.assertRaises(qlb.LastBladeError):
                qlb.record_native_fault(
                    root / "missing.json", root / "ledger.json", "fixed",
                    "x", "y")


if __name__ == "__main__":
    unittest.main()
