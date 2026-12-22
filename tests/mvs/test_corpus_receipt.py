#!/usr/bin/env python3
"""End-to-end, canonicalization and classifier checks for the generic runner.

The test drives the real ``mvs_importer`` (through the existing synthetic
identity seam) and ``mvs_qualify`` processes over public synthetic archives,
validates the canonical receipt, and exercises the one total classifier with
an exhaustive token matrix and mutation controls. Standard library only.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools/mvs"))

import qualify_runner as runner  # noqa: E402
from tests.mvs.test_mvs_qualification import (  # noqa: E402
    AUDIO_BIOS_SIZE, make_split_archives, test_identity_importer,
)

GENERIC_PROFILE = 0x47454E4D

BUILD_NAMES = ("owned-debug-isolated", "owned-debug")
CORE_NAMES = ("libglueyneo.a", "libglueyneo_runtime_static.a",
              "glueyneo.lib", "glueyneo_runtime_static.lib")
EXPLICIT = {"importer": None, "qualifier": None, "core": None}


def _binary(directory: Path, name: str) -> Path | None:
    for candidate in (directory / name, directory / (name + ".exe")):
        if candidate.is_file():
            return candidate
    return None


def _discover_build() -> tuple[Path, Path, Path] | None:
    for name in BUILD_NAMES:
        directory = ROOT / "build" / name
        importer = _binary(directory, "mvs_importer")
        qualifier = _binary(directory, "mvs_qualify")
        core = next((directory / candidate for candidate in CORE_NAMES
                     if (directory / candidate).is_file()), None)
        if importer and qualifier and core:
            return importer, qualifier, core
    return None


def _plan(**overrides: object) -> dict[str, object]:
    plan: dict[str, object] = {
        "schema": runner.PLAN_SCHEMA,
        "active_frames": 2,
        "frame_inputs": "0:0x20,1:0x0",
        "capture_frames": [0, 1],
        "sound_windows": None,
        "video_advance_frames": 0,
        "video_required": True,
        "audio_required": False,
    }
    plan.update(overrides)
    return plan


def _fault(**overrides: object) -> dict[str, object]:
    fault: dict[str, object] = {
        "component": "main_cpu", "stage": "execute", "reason": "internal_failure",
        "site": "main_execution", "site_valid": True,
        "device_cause": "owned_cpu", "device_cause_valid": True,
        "underlying_status": "owned_cpu_unsupported_opcode",
        "underlying_status_valid": True,
        "emulated_cycle": 12, "emulated_cycle_valid": True,
        "completed_main_instructions": 3, "instruction_boundary_valid": True,
        "pc": 0x100, "pc_valid": True, "opcode": 0x4E71, "opcode_valid": True,
        "operation": "unknown", "address": 0, "width": 0,
        "bus_access_valid": False,
    }
    fault.update(overrides)
    return fault


def _receipt(plan: dict[str, object], *, import_status: str = "ok",
             exit_code: int = 0, load_status: str | None = "ok",
             run_status: str | None = "active_frames_completed",
             fault: dict[str, object] | None = None,
             frames_completed: int | None = 2,
             guest_executed: bool | None = True,
             start_observed: bool | None = True,
             video_frames: int = 2, video_nonzero: bool | None = True,
             audio_generated: int | None = None,
             audio_delivered: int | None = None) -> dict[str, object]:
    active = plan["active_frames"]
    return {
        "schema": runner.RECEIPT_SCHEMA,
        "plan_sha256": runner.plan_sha256(plan),
        "set_ref": {"kind": "public", "id": "mslugx"},
        "identities": {
            "source_revision": "0" * 40,
            "core_sha256": "1" * 64,
            "catalog_sha256": "2" * 64,
            "importer_sha256": "3" * 64,
            "qualifier_sha256": "4" * 64,
        },
        "import": {"status": import_status, "exit_code": exit_code},
        "load": {"status": load_status},
        "run": {
            "status": run_status,
            "frames_requested": active if run_status is not None else None,
            "frames_completed": (frames_completed
                                 if run_status is not None else None),
            "guest_executed": guest_executed if run_status is not None else None,
            "start_observed": start_observed if run_status is not None else None,
        },
        "fault": fault,
        "observations": {
            "frames_completed": frames_completed if run_status is not None else None,
            "video_frames": video_frames,
            "video_nonzero": video_nonzero,
            "audio_frames_generated": audio_generated,
            "audio_frames_delivered": audio_delivered,
            "start_observed": start_observed if run_status is not None else None,
        },
        "classification": "unknown",
    }


class ClassifierTests(unittest.TestCase):
    """One table-driven function, exhaustive over every known token."""

    def test_every_import_token_has_a_specific_class(self) -> None:
        plan = _plan()
        for token in sorted(runner.IMPORT_STATUSES - {"ok"}):
            with self.subTest(token=token):
                receipt = _receipt(plan, import_status=token, exit_code=1,
                                   load_status=None, run_status=None,
                                   frames_completed=None, guest_executed=None,
                                   start_observed=None, video_frames=0,
                                   video_nonzero=None)
                self.assertNotEqual(runner.classify(receipt, plan), "unknown")

    def test_every_load_token_has_a_specific_class(self) -> None:
        plan = _plan()
        for token in sorted(runner.LOAD_STATUSES):
            with self.subTest(token=token):
                receipt = _receipt(plan, load_status=token, run_status=None,
                                   frames_completed=None, guest_executed=None,
                                   start_observed=None, video_frames=0,
                                   video_nonzero=None)
                self.assertNotEqual(runner.classify(receipt, plan), "unknown")

    def test_every_run_token_has_a_specific_class(self) -> None:
        plan = _plan()
        for token in sorted(runner.RUN_STATUSES):
            with self.subTest(token=token):
                fault = _fault() if token == "unsupported_guest_event" else None
                receipt = _receipt(plan, run_status=token, fault=fault)
                self.assertNotEqual(runner.classify(receipt, plan), "unknown")

    def test_fault_field_rules(self) -> None:
        plan = _plan()
        cases = (
            (_fault(), "unsupported_cpu_encoding"),
            (_fault(component="board", stage="watchdog_reset",
                    reason="internal_failure", site="board_watchdog_reset",
                    device_cause="board_reset", underlying_status="unknown",
                    underlying_status_valid=False, bus_access_valid=False,
                    operation="unknown"), "board_fault"),
            (_fault(reason="bus_failure", stage="bus_access", site="main_bus_read",
                    device_cause="main_bus_callback", underlying_status="unknown",
                    underlying_status_valid=False, operation="read", address=0x3C0000,
                    width=2, bus_access_valid=True), "board_fault"),
            (_fault(underlying_status="owned_cpu_host_fault"),
             "host_fault"),
            (_fault(underlying_status="owned_cpu_counter_overflow"),
             "host_fault"),
            (_fault(underlying_status="owned_cpu_address_error"),
             "unknown"),
        )
        for fault, expected in cases:
            with self.subTest(fault=fault["underlying_status"],
                              reason=fault["reason"]):
                receipt = _receipt(plan, run_status="unsupported_guest_event",
                                   fault=fault)
                self.assertEqual(runner.classify(receipt, plan), expected)

    def test_video_and_audio_predicates(self) -> None:
        video_plan = _plan(video_required=True)
        audio_plan = _plan(video_required=False, capture_frames=None,
                           audio_required=True, sound_windows="music:0-1")
        cases = (
            (_receipt(video_plan, video_nonzero=True), video_plan, "pass"),
            (_receipt(video_plan, video_nonzero=False), video_plan, "video_gap"),
            (_receipt(audio_plan, video_frames=0, video_nonzero=None,
                      audio_generated=10, audio_delivered=10),
             audio_plan, "pass"),
            (_receipt(audio_plan, video_frames=0, video_nonzero=None,
                      audio_generated=10, audio_delivered=0),
             audio_plan, "audio_gap"),
        )
        for receipt, plan, expected in cases:
            with self.subTest(expected=expected):
                self.assertEqual(runner.classify(receipt, plan), expected)

    def test_profile_video_limitation_is_a_video_gap(self) -> None:
        plan = _plan()
        receipt = _receipt(plan, run_status="native_video_unsupported",
                           frames_completed=0, video_frames=0,
                           video_nonzero=None)
        receipt["classification"] = runner.classify(receipt, plan)
        runner.validate_receipt(receipt, plan)
        self.assertEqual(receipt["classification"], "video_gap")

    def test_non_profile_render_failure_stays_a_host_fault(self) -> None:
        plan = _plan()
        receipt = _receipt(plan, run_status="native_video_unavailable",
                           frames_completed=0, video_frames=0,
                           video_nonzero=None)
        receipt["classification"] = runner.classify(receipt, plan)
        runner.validate_receipt(receipt, plan)
        self.assertEqual(receipt["classification"], "host_fault")

    def test_mutating_one_token_changes_the_class(self) -> None:
        plan = _plan()
        base = _receipt(plan, import_status="malformed", exit_code=1,
                        load_status=None, run_status=None, frames_completed=None,
                        guest_executed=None, start_observed=None,
                        video_frames=0, video_nonzero=None)
        self.assertEqual(runner.classify(base, plan), "media_set_mismatch")
        base["import"]["status"] = "bios_missing"
        self.assertEqual(runner.classify(base, plan), "bios_mismatch")
        base["import"]["status"] = "memory"
        self.assertEqual(runner.classify(base, plan), "host_fault")

        run = _receipt(plan, run_status="mvs_bus_access_fault")
        self.assertEqual(runner.classify(run, plan), "board_fault")
        run["run"]["status"] = "native_execution_error"
        self.assertEqual(runner.classify(run, plan), "host_fault")
        run["run"]["status"] = "guest_instruction_budget_exhausted"
        self.assertEqual(runner.classify(run, plan), "budget_exhausted")

    def test_unimplemented_transform_is_its_own_class(self) -> None:
        plan = _plan()
        receipt = _receipt(plan, import_status="transform_unsupported",
                           exit_code=15, load_status=None, run_status=None,
                           frames_completed=None, guest_executed=None,
                           start_observed=None, video_frames=0,
                           video_nonzero=None)
        receipt["classification"] = runner.classify(receipt, plan)
        runner.validate_receipt(receipt, plan)
        self.assertEqual(receipt["classification"], "transform_unsupported")
        # A stored class that disagrees with the recomputation is rejected.
        tampered = json.loads(json.dumps(receipt))
        tampered["classification"] = "media_set_mismatch"
        with self.assertRaises(runner.ReceiptError):
            runner.validate_receipt(tampered, plan)

    def test_mutating_one_fault_field_changes_the_class(self) -> None:
        plan = _plan()
        receipt = _receipt(plan, run_status="unsupported_guest_event",
                           fault=_fault())
        self.assertEqual(runner.classify(receipt, plan),
                         "unsupported_cpu_encoding")
        receipt["fault"]["underlying_status"] = "owned_cpu_host_fault"
        self.assertEqual(runner.classify(receipt, plan), "host_fault")
        receipt["fault"] = _fault(component="board")
        self.assertEqual(runner.classify(receipt, plan), "board_fault")
        receipt["fault"] = _fault(reason="bus_failure",
                                  underlying_status="unknown",
                                  underlying_status_valid=False)
        self.assertEqual(runner.classify(receipt, plan), "board_fault")


class PlanValidationTests(unittest.TestCase):
    def test_valid_plan_and_canonical_digest(self) -> None:
        plan = _plan()
        runner.validate_plan(plan)
        self.assertEqual(runner.plan_sha256(plan),
                         runner.plan_sha256(json.loads(json.dumps(plan))))
        runner.validate_plan(_plan(
            sound_windows="music:0-1", audio_required=True,
            video_required=False, capture_frames=None))

    def test_unknown_and_missing_fields_are_rejected(self) -> None:
        plan = _plan()
        plan["local_path"] = "game.zip"
        with self.assertRaises(runner.PlanError):
            runner.validate_plan(plan)
        plan = _plan()
        del plan["active_frames"]
        with self.assertRaises(runner.PlanError):
            runner.validate_plan(plan)

    def test_bounds_and_exclusive_modes(self) -> None:
        for override in (
            {"active_frames": 0}, {"active_frames": 3601},
            {"active_frames": None, "video_advance_frames": 601},
            {"active_frames": 2, "video_advance_frames": 10},
            {"active_frames": 2, "capture_frames": [2]},
            {"active_frames": 2, "capture_frames": [1, 0]},
            {"active_frames": 2, "capture_frames": [0] * 7},
            {"active_frames": None, "frame_inputs": "0:0x20"},
            {"video_required": True, "capture_frames": None},
            {"video_required": False, "audio_required": True,
             "sound_windows": None, "capture_frames": None},
            {"frame_inputs": "0:0x"},
            {"sound_windows": "music:0"},
            {"sound_windows": "music:2-3"},
            {"sound_windows": "music:1-0"},
        ):
            with self.subTest(override=override):
                with self.assertRaises(runner.PlanError):
                    runner.validate_plan(_plan(**override))

    def test_plan_rejects_qualifier_only_grammar(self) -> None:
        """WR-04: validate_plan applies the qualifier's window-name allowlist,
        span cap, strictly-increasing in-range frame_inputs and input mask."""
        for override in (
            {"sound_windows": "effects:0-1"},
            {"active_frames": 200, "capture_frames": [0],
             "sound_windows": "music:0-120"},
            {"frame_inputs": "1:0x0,0:0x0"},
            {"frame_inputs": "0:0x0,2:0x0"},
            {"frame_inputs": "0:0x100000"},
        ):
            with self.subTest(override=override):
                with self.assertRaises(runner.PlanError):
                    runner.validate_plan(_plan(**override))

    def test_attract_plan_is_valid(self) -> None:
        runner.validate_plan(_plan(
            active_frames=None, frame_inputs=None, capture_frames=None,
            sound_windows=None, video_advance_frames=30, video_required=False))


class ReceiptValidationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.plan = _plan()
        self.receipt = _receipt(self.plan)
        self.receipt["classification"] = runner.classify(self.receipt, self.plan)
        runner.validate_receipt(self.receipt, self.plan)

    def test_receipt_is_canonical_and_path_free(self) -> None:
        data = runner.canonical_json_bytes(self.receipt)
        self.assertTrue(data.endswith(b"\n"))
        self.assertEqual(data, runner.canonical_json_bytes(
            json.loads(data.decode("utf-8"))))
        self.assertNotIn(b"/" + b"Users/", data)
        self.assertNotIn(b"local/", data)

    def test_tampered_classification_is_rejected(self) -> None:
        for wrong in ("host_fault", "unknown", "budget_exhausted"):
            with self.subTest(wrong=wrong):
                tampered = json.loads(json.dumps(self.receipt))
                tampered["classification"] = wrong
                with self.assertRaises(runner.ReceiptError):
                    runner.validate_receipt(tampered, self.plan)

    def test_timestamp_path_and_private_hash_are_rejected(self) -> None:
        cases = (
            lambda value: value.__setitem__("generated_at", "2026-12-20T00:00:00Z"),
            lambda value: value["set_ref"].__setitem__(
                "id", "/" + "Users" + "/owner/game.zip"),
            lambda value: value["set_ref"].__setitem__("id", "game/zip"),
            lambda value: value["set_ref"].__setitem__(
                "opaque_id", "a" * 64),
            lambda value: value["identities"].__setitem__(
                "media_sha256", "5" * 64),
            lambda value: value["observations"].__setitem__(
                "local_path", "local/roms/game.zip"),
            lambda value: value.__setitem__("zip_sha256", "6" * 64),
        )
        for mutate in cases:
            with self.subTest(case=mutate):
                tampered = json.loads(json.dumps(self.receipt))
                mutate(tampered)
                with self.assertRaises(runner.ReceiptError):
                    runner.validate_receipt(tampered, self.plan)

    def test_local_set_ref_requires_an_opaque_id(self) -> None:
        local = json.loads(json.dumps(self.receipt))
        local["set_ref"] = {"kind": "local", "opaque_id": "t-0007"}
        runner.validate_receipt(local, self.plan)
        for bad in ("t-7", "game", "a" * 64, "t-0007 "):
            with self.subTest(bad=bad):
                tampered = json.loads(json.dumps(local))
                tampered["set_ref"]["opaque_id"] = bad
                with self.assertRaises(runner.ReceiptError):
                    runner.validate_receipt(tampered, self.plan)

    def test_plan_digest_and_identity_shapes_are_enforced(self) -> None:
        tampered = json.loads(json.dumps(self.receipt))
        tampered["plan_sha256"] = "0" * 64
        with self.assertRaises(runner.ReceiptError):
            runner.validate_receipt(tampered, self.plan)
        tampered = json.loads(json.dumps(self.receipt))
        tampered["identities"]["source_revision"] = "A" * 40
        with self.assertRaises(runner.ReceiptError):
            runner.validate_receipt(tampered, self.plan)

    def test_import_load_run_consistency(self) -> None:
        cases = (
            lambda value: value["import"].__setitem__("status", "malformed"),
            lambda value: value["load"].__setitem__("status", None),
            lambda value: value["run"].__setitem__("status", "not_a_token"),
            lambda value: value["run"].__setitem__("frames_requested", 3),
            lambda value: value["observations"].__setitem__("video_frames", 3),
        )
        for mutate in cases:
            with self.subTest(case=mutate):
                tampered = json.loads(json.dumps(self.receipt))
                mutate(tampered)
                with self.assertRaises(runner.ReceiptError):
                    runner.validate_receipt(tampered, self.plan)


class HardeningTests(unittest.TestCase):
    """Strict types, duplicate keys and the private report boundary."""

    def setUp(self) -> None:
        self.plan = _plan()
        self.receipt = _receipt(self.plan)
        self.receipt["classification"] = runner.classify(self.receipt, self.plan)
        runner.validate_receipt(self.receipt, self.plan)

    def test_duplicate_json_keys_are_rejected(self) -> None:
        with self.assertRaises(runner.RunnerError):
            runner.load_json_object(
                '{"schema":"a","schema":"b"}', label="receipt")
        with self.assertRaises(runner.RunnerError):
            runner.load_json_object("[]", label="receipt")
        with self.assertRaises(runner.RunnerError):
            runner.load_json_object("{", label="receipt")

    def test_non_string_statuses_and_wrong_types_are_rejected(self) -> None:
        cases = (
            lambda value: value["import"].__setitem__("status", 0),
            lambda value: value["load"].__setitem__("status", True),
            lambda value: value["run"].__setitem__("status", 1),
            lambda value: value["run"].__setitem__("guest_executed", "true"),
            lambda value: value["observations"].__setitem__("video_nonzero", 1),
            lambda value: value["import"].__setitem__("exit_code", "0"),
        )
        for mutate in cases:
            with self.subTest(case=mutate):
                tampered = json.loads(json.dumps(self.receipt))
                mutate(tampered)
                with self.assertRaises(runner.ReceiptError):
                    runner.validate_receipt(tampered, self.plan)

    def test_import_exit_code_must_agree_with_status(self) -> None:
        tampered = json.loads(json.dumps(self.receipt))
        tampered["import"]["exit_code"] = 1
        with self.assertRaises(runner.ReceiptError):
            runner.validate_receipt(tampered, self.plan)
        tampered = json.loads(json.dumps(self.receipt))
        tampered["import"] = {"status": "malformed", "exit_code": 0}
        tampered["load"] = {"status": None}
        tampered["run"] = {"status": None, "frames_requested": None,
                           "frames_completed": None, "guest_executed": None,
                           "start_observed": None}
        tampered["observations"] = {"frames_completed": None, "video_frames": 0,
                                    "video_nonzero": None,
                                    "audio_frames_generated": None,
                                    "audio_frames_delivered": None,
                                    "start_observed": None}
        tampered["classification"] = "media_set_mismatch"
        with self.assertRaises(runner.ReceiptError):
            runner.validate_receipt(tampered, self.plan)

    def test_fault_only_on_a_run_failure(self) -> None:
        tampered = json.loads(json.dumps(self.receipt))
        tampered["fault"] = _fault()
        with self.assertRaises(runner.ReceiptError):
            runner.validate_receipt(tampered, self.plan)

    def test_video_witness_consistency(self) -> None:
        tampered = json.loads(json.dumps(self.receipt))
        tampered["observations"]["video_frames"] = 0
        with self.assertRaises(runner.ReceiptError):
            runner.validate_receipt(tampered, self.plan)
        tampered = json.loads(json.dumps(self.receipt))
        tampered["observations"]["video_nonzero"] = None
        with self.assertRaises(runner.ReceiptError):
            runner.validate_receipt(tampered, self.plan)

    def test_audio_counters_are_paired(self) -> None:
        tampered = json.loads(json.dumps(self.receipt))
        tampered["observations"]["audio_frames_generated"] = 3
        with self.assertRaises(runner.ReceiptError):
            runner.validate_receipt(tampered, self.plan)

    def test_audio_delivery_cannot_exceed_generation(self) -> None:
        audio_plan = _plan(video_required=False, capture_frames=None,
                           audio_required=True, sound_windows="music:0-1")
        receipt = _receipt(audio_plan, video_frames=0, video_nonzero=None,
                           audio_generated=0, audio_delivered=5)
        receipt["classification"] = runner.classify(receipt, audio_plan)
        with self.assertRaises(runner.ReceiptError):
            runner.validate_receipt(receipt, audio_plan)

    def test_unknown_set_kind_is_rejected(self) -> None:
        tampered = json.loads(json.dumps(self.receipt))
        tampered["set_ref"] = {"kind": "private", "id": "mslugx"}
        with self.assertRaises(runner.ReceiptError):
            runner.validate_receipt(tampered, self.plan)

    def test_private_rich_report_never_enters_the_receipt(self) -> None:
        data = runner.canonical_json_bytes(self.receipt)
        for forbidden in (b"native_stderr", b"native_stdout", b"native_report",
                          b"private_video_activity", b"capture_directory",
                          b"pcm", b".ppm", b"local/"):
            with self.subTest(forbidden=forbidden):
                self.assertNotIn(forbidden, data)
        self.assertEqual(set(self.receipt), {
            "schema", "plan_sha256", "set_ref", "identities", "import",
            "load", "run", "fault", "observations", "classification"})

    def test_plan_digest_ignores_file_formatting(self) -> None:
        plan = _plan()
        with tempfile.TemporaryDirectory(prefix="corpus-plan-") as temp:
            compact = Path(temp) / "compact.json"
            pretty = Path(temp) / "pretty.json"
            compact.write_bytes(runner.canonical_json_bytes(plan))
            pretty.write_text(json.dumps(plan, indent=4), encoding="utf-8")
            _, first = runner.load_plan(compact)
            _, second = runner.load_plan(pretty)
        self.assertEqual(first, second)
        self.assertEqual(first, runner.plan_sha256(plan))


class SchemaAgreementTests(unittest.TestCase):
    def test_receipt_schema_matches_the_validator(self) -> None:
        schema = json.loads(runner.RECEIPT_SCHEMA_PATH.read_text(encoding="utf-8"))
        self.assertFalse(schema["additionalProperties"])
        self.assertEqual(set(schema["required"]), set(schema["properties"]))
        definitions = schema["$defs"]
        self.assertEqual(set(definitions["import"]["properties"]["status"]["enum"]),
                         runner.IMPORT_STATUSES)
        self.assertEqual(
            set(definitions["load"]["properties"]["status"]["enum"]),
            runner.LOAD_STATUSES | {"ok", None})
        self.assertEqual(
            set(definitions["run"]["properties"]["status"]["enum"]),
            runner.RUN_STATUSES | {None})
        self.assertEqual(set(definitions["classification"]["enum"]),
                         runner.CLASSES)
        self.assertEqual(set(definitions["fault"]["required"]), runner.FAULT_KEYS)
        self.assertEqual(
            set(definitions["identities"]["required"]),
            {"source_revision", "core_sha256", "catalog_sha256",
             "importer_sha256", "qualifier_sha256"})

    def test_plan_schema_matches_the_validator(self) -> None:
        schema = json.loads(runner.PLAN_SCHEMA_PATH.read_text(encoding="utf-8"))
        self.assertFalse(schema["additionalProperties"])
        self.assertEqual(set(schema["required"]),
                         {"schema", "active_frames", "frame_inputs",
                          "capture_frames", "sound_windows",
                          "video_advance_frames", "video_required",
                          "audio_required"})
        self.assertEqual(schema["properties"]["schema"]["const"],
                         runner.PLAN_SCHEMA)


class DocsTests(unittest.TestCase):
    """The receipt, taxonomy and lane contract stay documented."""

    def test_evidence_schema_documents_every_class_and_token(self) -> None:
        text = (ROOT / "docs/evidence-schema.md").read_text(encoding="utf-8")
        for name in ("mvs-qualification-receipt/v1",
                     "mvs-qualification-plan/v1", "MVS qualification receipt",
                     "Total classification"):
            with self.subTest(name=name):
                self.assertIn(name, text)
        for class_name in sorted(runner.CLASSES):
            with self.subTest(class_name=class_name):
                self.assertIn(f"`{class_name}`", text)
        for token in sorted(runner.KNOWN_IMPORT_STATUSES | runner.LOAD_STATUSES
                            | runner.RUN_STATUSES):
            with self.subTest(token=token):
                self.assertIn(f"`{token}`", text)

    def test_runner_and_lane_are_documented(self) -> None:
        testing = (ROOT / "docs/testing.md").read_text(encoding="utf-8")
        media = (ROOT / "docs/mvs-media.md").read_text(encoding="utf-8")
        self.assertIn("`corpus_receipt`", testing)
        self.assertIn("tools/mvs/qualify_runner.py", testing)
        self.assertIn("### Generic qualification runner", media)
        self.assertIn("tools/mvs/qualify_runner.py", media)

    def test_lane_inventory_names_the_case(self) -> None:
        sys.path.insert(0, str(ROOT / "tools"))
        import verify_sdk  # noqa: E402

        self.assertIn("corpus_receipt", verify_sdk.CTEST_CASES["mvs"])


class EndToEndReceiptTests(unittest.TestCase):
    """The one runner over the existing importer and qualifier processes."""

    importer = None
    qualifier = None
    core = None

    @classmethod
    def setUpClass(cls) -> None:
        super().setUpClass()
        importer, qualifier, core = (EXPLICIT["importer"], EXPLICIT["qualifier"],
                                     EXPLICIT["core"])
        if importer is None or qualifier is None or core is None:
            discovered = _discover_build()
            if discovered is None:
                raise unittest.SkipTest("no owned build with mvs_importer, "
                                        "mvs_qualify and the core library")
            importer, qualifier, core = discovered
        synthetic, owner = test_identity_importer(str(importer))
        cls.addClassCleanup(owner.cleanup)
        cls.importer = Path(synthetic)
        cls.qualifier = Path(qualifier)
        cls.core = Path(core)

    def _archives(self, directory: Path) -> tuple[Path, Path]:
        game, bios = make_split_archives(
            attract_guest=True, attract_loop=True, active_input_guest=True)
        game_path, bios_path = directory / "game.zip", directory / "bios.zip"
        game_path.write_bytes(game)
        bios_path.write_bytes(bios)
        return game_path, bios_path

    def _run(self, plan: dict[str, object], directory: Path,
             set_ref: dict[str, str] | None = None) -> dict[str, object]:
        game, bios = self._archives(directory)
        plan_path = directory / "plan.json"
        plan_path.write_bytes(runner.canonical_json_bytes(plan))
        loaded, digest = runner.load_plan(plan_path)
        receipt = runner.run_qualification(
            loaded, plan_digest=digest, importer=self.importer,
            qualifier=self.qualifier, game=game, bios=bios,
            set_ref=set_ref or {"kind": "public", "id": "mslugx"},
            core=self.core)
        runner.validate_receipt(receipt, loaded)
        return receipt

    # -- Plan 24-04: a media-admitted 512 KiB-fixed set is a video gap -----

    def _import_bundle(self, directory: Path, *,
                       attract_guest: bool, attract_loop: bool,
                       active_input_guest: bool) -> bytes:
        game, bios = make_split_archives(
            attract_guest=attract_guest, attract_loop=attract_loop,
            active_input_guest=active_input_guest,
            bios_extras=(("sm1.sm1", bytes(AUDIO_BIOS_SIZE)),))
        game_path, bios_path = directory / "game.zip", directory / "bios.zip"
        game_path.write_bytes(game)
        bios_path.write_bytes(bios)
        bundle_path = directory / "selected.gnmv"
        imported = subprocess.run(
            [str(self.importer), "--selected", str(game_path), str(bios_path),
             str(bundle_path)], capture_output=True, text=True, check=False)
        self.assertEqual(imported.returncode, 0, imported.stderr)
        return bundle_path.read_bytes()

    @staticmethod
    def _rebind_generic_fixed(bundle: bytes, fixed_bytes: int) -> bytes:
        """Re-emit the importer's v3 payload with the generic profile and a
        512 KiB fixed region, keeping every role payload byte-identical."""
        if bundle[:4] != b"GNMV":
            raise AssertionError("importer output is not a GNMV bundle")
        version, _profile, count = struct.unpack_from(">III", bundle, 4)
        if version != 3:
            raise AssertionError("importer output is not a v3 bundle")
        cursor = 16
        regions: dict[int, bytes] = {}
        for _ in range(count):
            role, size = struct.unpack_from(">IQ", bundle, cursor)
            cursor += 12
            regions[role] = bundle[cursor:cursor + size]
            cursor += size
        if cursor != len(bundle) or 3 not in regions:
            raise AssertionError("importer bundle layout is unexpected")
        out = bytearray(b"GNMV" + struct.pack(">III", 3, GENERIC_PROFILE, count))
        for role in sorted(regions):
            payload = regions[role]
            if role == 3:
                if fixed_bytes < len(payload):
                    raise AssertionError("fixed region does not fit the target size")
                payload = payload + bytes(fixed_bytes - len(payload))
            out.extend(struct.pack(">IQ", role, len(payload)))
            out.extend(payload)
        return bytes(out)

    def _generic_fixed_bundle(self, directory: Path) -> bytes:
        return self._rebind_generic_fixed(
            self._import_bundle(directory, attract_guest=True,
                                attract_loop=True, active_input_guest=True),
            0x80000)

    def _run_qualifier(self, bundle: Path, directory: Path,
                       arguments: list[str]) -> tuple[int, dict[str, object]]:
        result = subprocess.run(
            [str(self.qualifier), str(bundle), *arguments], cwd=directory,
            capture_output=True, text=True, check=False)
        return result.returncode, json.loads(result.stdout)

    @staticmethod
    def _capture_directory(directory: Path, marker: str) -> str:
        capture = directory / "local/qualification/phase06" / ("run-" + marker)
        capture.mkdir(parents=True)
        return capture.relative_to(directory).as_posix()

    def _assert_video_gap_receipt(self, run_status: str) -> None:
        plan = _plan()
        receipt = _receipt(plan, run_status=run_status, frames_completed=0,
                           video_frames=0, video_nonzero=None)
        receipt["classification"] = runner.classify(receipt, plan)
        runner.validate_receipt(receipt, plan)
        self.assertEqual(receipt["classification"], "video_gap")

    def test_512k_fixed_profile_reports_video_gap_on_attract_path(self) -> None:
        with tempfile.TemporaryDirectory(prefix="corpus-unsupported-") as temp:
            directory = Path(temp)
            bundle = self._generic_fixed_bundle(directory)
            bundle_path = directory / "generic-fixed.gnmv"
            bundle_path.write_bytes(bundle)
            (directory / "local/qualification").mkdir(parents=True)
            frame_output = "local/qualification/phase05-" + "0" * 32 + ".ppm"
            code, report = self._run_qualifier(
                bundle_path, directory, ["--frame-output", frame_output])
        self.assertEqual(report, {"status": "native_video_unsupported"})
        self.assertEqual(code, 1)
        self._assert_video_gap_receipt("native_video_unsupported")

    def test_512k_fixed_profile_reports_video_gap_on_active_capture_path(self) -> None:
        with tempfile.TemporaryDirectory(prefix="corpus-unsupported-active-") as temp:
            directory = Path(temp)
            bundle_path = directory / "generic-fixed.gnmv"
            bundle_path.write_bytes(self._generic_fixed_bundle(directory))
            capture = self._capture_directory(directory, "a" * 32)
            code, report = self._run_qualifier(bundle_path, directory, [
                "--input-script", "coin@1,start@2", "--active-frames", "2",
                "--frame-inputs", "0:0x20,1:0x0", "--capture-frames", "0,1",
                "--capture-directory", capture])
        self.assertEqual(code, 1)
        self.assertEqual(report["status"], "native_video_unsupported")
        self.assertEqual(report["active_frames_requested"], 2)
        self.assertEqual(report["active_frames_completed"], 1)
        self.assertEqual(report["capture_frames_requested"], [0, 1])
        self.assertEqual(report["capture_frames"], [])
        self._assert_video_gap_receipt("native_video_unsupported")

    def test_512k_fixed_profile_reports_video_gap_on_sound_window_path(self) -> None:
        with tempfile.TemporaryDirectory(prefix="corpus-unsupported-sound-") as temp:
            directory = Path(temp)
            bundle_path = directory / "generic-fixed.gnmv"
            bundle_path.write_bytes(self._generic_fixed_bundle(directory))
            capture = self._capture_directory(directory, "b" * 32)
            code, report = self._run_qualifier(bundle_path, directory, [
                "--input-script", "coin@1,start@2",
                "--sound-windows", "music:0-2", "--active-frames", "3",
                "--capture-directory", capture])
        self.assertEqual(code, 1)
        self.assertEqual(report["status"], "native_video_unsupported")
        self.assertEqual(report["active_frames_requested"], 3)
        self.assertEqual(report["active_frames_completed"], 0)
        self.assertEqual(report["capture_frames_requested"], [])
        self.assertEqual(report["capture_frames"], [])
        self._assert_video_gap_receipt("native_video_unsupported")

    def test_active_capture_outside_a_sound_window_renders_the_live_frame(self) -> None:
        """CR-01: a capture frame outside every sound window renders the live
        frame instead of reusing the sound-window pixel buffer (stale before the
        first window, uninitialized otherwise).

        The synthetic active guest draws a fixed tile while P1 RIGHT is held and
        clears it on release, so frame 0 (inside ``music:0-0``) and frame 1
        (the capture, outside the window) render differently. The capture must
        equal the no-window run's frame 1; the pre-fix code re-wrote frame 0's
        pixel buffer and differed."""
        with tempfile.TemporaryDirectory(
                prefix="corpus-capture-outside-window-") as temp:
            directory = Path(temp)
            bundle_path = directory / "selected.gnmv"
            bundle_path.write_bytes(self._import_bundle(
                directory, attract_guest=True, attract_loop=True,
                active_input_guest=True))
            windowed_capture = self._capture_directory(directory, "d" * 32)
            plain_capture = self._capture_directory(directory, "e" * 32)
            common = ["--input-script", "coin@1,start@2", "--active-frames", "2",
                      "--frame-inputs", "0:0x20,1:0x0", "--capture-frames", "1"]
            windowed_code, windowed_report = self._run_qualifier(
                bundle_path, directory,
                [*common, "--sound-windows", "music:0-0",
                 "--capture-directory", windowed_capture])
            plain_code, plain_report = self._run_qualifier(
                bundle_path, directory,
                [*common, "--capture-directory", plain_capture])
            windowed_frame = (directory / windowed_capture /
                              "frame-0001.ppm").read_bytes()
            plain_frame = (directory / plain_capture /
                           "frame-0001.ppm").read_bytes()
        self.assertEqual(windowed_code, 0, windowed_report)
        self.assertEqual(plain_code, 0, plain_report)
        self.assertEqual(windowed_report["status"], "active_frames_completed")
        self.assertEqual(windowed_report["capture_frames"], [1])
        self.assertEqual(windowed_frame, plain_frame)

    def test_non_profile_render_failure_keeps_native_video_unavailable(self) -> None:
        with tempfile.TemporaryDirectory(prefix="corpus-video-control-") as temp:
            directory = Path(temp)
            bundle = self._import_bundle(directory, attract_guest=True,
                                         attract_loop=True,
                                         active_input_guest=False)
            bundle_path = directory / "selected.gnmv"
            bundle_path.write_bytes(bundle)
            (directory / "local/qualification").mkdir(parents=True)
            frame_output = "local/qualification/phase05-" + "c" * 32 + ".ppm"
            # The render succeeds; the exclusive PPM create fails because the
            # path is already occupied. That is not a profile limitation.
            (directory / frame_output).write_bytes(b"occupied")
            code, report = self._run_qualifier(
                bundle_path, directory, ["--frame-output", frame_output])
        self.assertEqual(code, 1)
        self.assertEqual(report, {"status": "native_video_unavailable"})
        plan = _plan()
        receipt = _receipt(plan, run_status="native_video_unavailable",
                           frames_completed=0, video_frames=0,
                           video_nonzero=None)
        receipt["classification"] = runner.classify(receipt, plan)
        runner.validate_receipt(receipt, plan)
        self.assertEqual(receipt["classification"], "host_fault")

    def test_import_load_bounded_run_produces_a_valid_receipt(self) -> None:
        plan = _plan()
        with tempfile.TemporaryDirectory(prefix="corpus-receipt-") as temp:
            receipt = self._run(plan, Path(temp))
        self.assertEqual(receipt["schema"], runner.RECEIPT_SCHEMA)
        self.assertEqual(receipt["import"], {"status": "ok", "exit_code": 0})
        self.assertEqual(receipt["load"], {"status": "ok"})
        self.assertEqual(receipt["run"]["status"], "active_frames_completed")
        self.assertEqual(receipt["run"]["frames_requested"], 2)
        self.assertEqual(receipt["run"]["frames_completed"], 2)
        self.assertIs(receipt["run"]["guest_executed"], True)
        self.assertIs(receipt["run"]["start_observed"], True)
        self.assertEqual(receipt["observations"]["video_frames"], 2)
        self.assertIs(receipt["observations"]["video_nonzero"], True)
        self.assertEqual(receipt["classification"], "pass")
        self.assertIsNone(receipt["fault"])
        self.assertEqual(receipt["set_ref"], {"kind": "public", "id": "mslugx"})

    def test_two_identical_runs_produce_byte_identical_receipts(self) -> None:
        plan = _plan()
        with tempfile.TemporaryDirectory(prefix="corpus-receipt-") as temp:
            directory = Path(temp)
            first = self._run(plan, directory)
            second = self._run(plan, directory)
        self.assertEqual(runner.canonical_json_bytes(first),
                         runner.canonical_json_bytes(second))
        self.assertEqual(first["identities"], second["identities"])
        self.assertEqual(len(first["plan_sha256"]), 64)

    def test_local_set_ref_stays_opaque(self) -> None:
        plan = _plan()
        with tempfile.TemporaryDirectory(prefix="corpus-receipt-") as temp:
            receipt = self._run(plan, Path(temp),
                                set_ref={"kind": "local", "opaque_id": "t-0007"})
        self.assertEqual(receipt["set_ref"],
                         {"kind": "local", "opaque_id": "t-0007"})
        self.assertEqual(receipt["classification"], "pass")

    def test_import_failure_emits_a_classified_receipt(self) -> None:
        plan = _plan()
        with tempfile.TemporaryDirectory(prefix="corpus-receipt-") as temp:
            directory = Path(temp)
            game, bios = self._archives(directory)
            broken = directory / "broken-game.zip"
            broken.write_bytes(b"not a zip archive")
            plan_path = directory / "plan.json"
            plan_path.write_bytes(runner.canonical_json_bytes(plan))
            loaded, digest = runner.load_plan(plan_path)
            receipt = runner.run_qualification(
                loaded, plan_digest=digest, importer=self.importer,
                qualifier=self.qualifier, game=broken, bios=bios,
                set_ref={"kind": "public", "id": "mslugx"}, core=self.core)
        runner.validate_receipt(receipt, loaded)
        self.assertNotEqual(receipt["import"]["status"], "ok")
        self.assertIsNone(receipt["load"]["status"])
        self.assertIsNone(receipt["run"]["status"])
        self.assertEqual(receipt["classification"], "media_set_mismatch")

    def test_cli_writes_the_canonical_receipt(self) -> None:
        plan = _plan()
        with tempfile.TemporaryDirectory(prefix="corpus-receipt-") as temp:
            directory = Path(temp)
            game, bios = self._archives(directory)
            plan_path, out = directory / "plan.json", directory / "receipt.json"
            plan_path.write_bytes(runner.canonical_json_bytes(plan))
            status = runner.main([
                "--plan", str(plan_path), "--game", str(game),
                "--bios", str(bios), "--importer", str(self.importer),
                "--qualifier", str(self.qualifier), "--core", str(self.core),
                "--set-id", "mslugx", "--out", str(out)])
            self.assertEqual(status, 0)
            data = out.read_bytes()
            self.assertEqual(data, runner.canonical_json_bytes(
                json.loads(data.decode("utf-8"))))
            receipt = json.loads(data.decode("utf-8"))
            self.assertEqual(receipt["classification"], "pass")


@unittest.skipIf(os.name == "nt", "POSIX executable child contract")
class BoundedChildOutcomeTests(unittest.TestCase):
    """A fake qualifier drives the documented status/exit pairs through the
    real ``run_qualification()`` process boundary."""

    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory(prefix="corpus-child-")
        self.addCleanup(temporary.cleanup)
        self.directory = Path(temporary.name)
        self.importer = self.directory / "fake-importer"
        self.importer.write_text(
            "#!/usr/bin/env python3\nraise SystemExit(0)\n", encoding="utf-8")
        self.importer.chmod(0o755)
        self.core = self.directory / "libglueyneo.a"
        self.core.write_bytes(b"synthetic core")
        self.game = self.directory / "game.zip"
        self.game.write_bytes(b"synthetic game")
        self.bios = self.directory / "bios.zip"
        self.bios.write_bytes(b"synthetic bios")

    def _qualifier(self, payload: dict[str, object], exit_code: int) -> Path:
        path = self.directory / f"fake-qualifier-{len(list(self.directory.iterdir()))}"
        path.write_text(
            "#!/usr/bin/env python3\n"
            "import json\n"
            f"print(json.dumps({payload!r}))\n"
            f"raise SystemExit({exit_code})\n", encoding="utf-8")
        path.chmod(0o755)
        return path

    def _run(self, plan: dict[str, object], payload: dict[str, object],
             exit_code: int, qualifier: Path | None = None) -> dict[str, object]:
        loaded = json.loads(json.dumps(plan))
        runner.validate_plan(loaded)
        return runner.run_qualification(
            loaded, plan_digest=runner.plan_sha256(loaded),
            importer=self.importer,
            qualifier=(qualifier if qualifier is not None
                       else self._qualifier(payload, exit_code)),
            game=self.game, bios=self.bios,
            set_ref={"kind": "public", "id": "mslugx"}, core=self.core)

    def test_every_load_rejection_records_its_class(self) -> None:
        plan = _plan()
        for token in sorted(runner.LOAD_STATUSES):
            with self.subTest(token=token):
                receipt = self._run(plan, {"status": token}, 1)
                self.assertEqual(receipt["load"], {"status": token})
                self.assertIsNone(receipt["run"]["status"])
                self.assertEqual(receipt["classification"],
                                 runner.LOAD_CLASS_TABLE[token])

    def test_host_fault_run_statuses_are_classified_not_raised(self) -> None:
        plan = _plan(active_frames=None, frame_inputs=None, capture_frames=None,
                     sound_windows=None, video_advance_frames=0,
                     video_required=False)
        for token in ("native_video_unavailable",
                      "native_audio_capture_unavailable",
                      "native_sound_observation_unavailable",
                      "native_audio_capture_inconsistent",
                      "native_execution_error"):
            with self.subTest(token=token):
                receipt = self._run(
                    plan, {"status": token, "guest_executed": False}, 1)
                self.assertEqual(receipt["run"]["status"], token)
                self.assertEqual(receipt["classification"], "host_fault")

    def test_unknown_nonzero_status_is_still_a_runner_error(self) -> None:
        with self.assertRaises(runner.RunnerError):
            self._run(_plan(), {"status": "not_a_run_token"}, 1)

    def test_attract_budget_exhaustion_records_a_receipt(self) -> None:
        plan = _plan(active_frames=None, frame_inputs=None, capture_frames=None,
                     sound_windows=None, video_advance_frames=30,
                     video_required=True)
        receipt = self._run(
            plan, {"status": "guest_instruction_budget_exhausted",
                   "guest_executed": True}, 0)
        self.assertEqual(receipt["run"]["status"],
                         "guest_instruction_budget_exhausted")
        self.assertEqual(receipt["observations"]["video_frames"], 0)
        self.assertIsNone(receipt["observations"]["video_nonzero"])
        self.assertEqual(receipt["classification"], "budget_exhausted")

    def test_active_budget_exhaustion_records_zero_completed_frames(self) -> None:
        plan = _plan()
        receipt = self._run(
            plan, {"status": "guest_instruction_budget_exhausted",
                   "guest_executed": True}, 0)
        self.assertEqual(receipt["run"]["status"],
                         "guest_instruction_budget_exhausted")
        self.assertEqual(receipt["run"]["frames_requested"],
                         plan["active_frames"])
        self.assertEqual(receipt["run"]["frames_completed"], 0)
        self.assertEqual(receipt["observations"]["frames_completed"], 0)
        self.assertEqual(receipt["classification"], "budget_exhausted")

    def test_attract_success_still_requires_the_frame_witness(self) -> None:
        plan = _plan(active_frames=None, frame_inputs=None, capture_frames=None,
                     sound_windows=None, video_advance_frames=30,
                     video_required=True)
        with self.assertRaises(runner.RunnerError):
            self._run(plan, {"status": "attract_start",
                             "guest_executed": True}, 0)

    def test_attract_success_witnesses_the_written_frame(self) -> None:
        plan = _plan(active_frames=None, frame_inputs=None, capture_frames=None,
                     sound_windows=None, video_advance_frames=30,
                     video_required=True)
        qualifier = self.directory / "fake-qualifier-frame"
        qualifier.write_text(
            "#!/usr/bin/env python3\n"
            "import json, sys\n"
            "target = sys.argv[sys.argv.index('--frame-output') + 1]\n"
            "header = b'P6\\n320 224\\n255\\n'\n"
            "with open(target, 'wb') as stream:\n"
            "    stream.write(header + b'\\x01' + b'\\x00' * (320 * 224 * 3 - 1))\n"
            "print(json.dumps({'status': 'attract_start', 'guest_executed': True, "
            "'frame_output_written': True}))\n"
            "raise SystemExit(0)\n", encoding="utf-8")
        qualifier.chmod(0o755)
        receipt = self._run(plan, {}, 0, qualifier=qualifier)
        self.assertEqual(receipt["observations"]["video_frames"], 1)
        self.assertIs(receipt["observations"]["video_nonzero"], True)
        self.assertEqual(receipt["classification"], "budget_exhausted")

    def _audio_plan(self) -> dict[str, object]:
        return _plan(video_required=False, capture_frames=None,
                     audio_required=True, sound_windows="music:0-1")

    def _audio_report(self, **overrides: object) -> dict[str, object]:
        window: dict[str, object] = {
            "name": "music", "first_frame": 0, "last_frame": 1,
            "completed_frames": 2, "audio_frames_generated": 10,
            "audio_frames_delivered": 10,
        }
        window.update(overrides)
        return {"status": "active_frames_completed", "guest_executed": True,
                "start_observed": True, "active_frames_requested": 2,
                "active_frames_completed": 2, "sound_windows": [window]}

    def test_bound_audio_window_records_the_delivery(self) -> None:
        receipt = self._run(self._audio_plan(), self._audio_report(), 0)
        self.assertEqual(receipt["observations"]["audio_frames_generated"], 10)
        self.assertEqual(receipt["observations"]["audio_frames_delivered"], 10)
        self.assertEqual(receipt["classification"], "pass")

    def test_delivery_above_generation_is_rejected(self) -> None:
        with self.assertRaises(runner.RunnerError):
            self._run(self._audio_plan(),
                      self._audio_report(audio_frames_generated=0,
                                         audio_frames_delivered=5), 0)

    def test_misattributed_or_truncated_windows_are_rejected(self) -> None:
        cases = (
            self._audio_report(name="effects"),
            self._audio_report(first_frame=1),
            self._audio_report(completed_frames=1),
            {"status": "active_frames_completed", "guest_executed": True,
             "start_observed": True, "active_frames_requested": 2,
             "active_frames_completed": 2, "sound_windows": []},
            {"status": "active_frames_completed", "guest_executed": True,
             "start_observed": True, "active_frames_requested": 2,
             "active_frames_completed": 2},
        )
        for report in cases:
            with self.subTest(report=report):
                with self.assertRaises(runner.RunnerError):
                    self._run(self._audio_plan(), report, 0)

    def test_early_stop_without_sound_windows_records_a_receipt(self) -> None:
        report = {"status": "start_input_not_observed", "guest_executed": True,
                  "start_observed": False, "active_frames_requested": 2,
                  "active_frames_completed": 0}
        receipt = self._run(self._audio_plan(), report, 0)
        self.assertIsNone(receipt["observations"]["audio_frames_generated"])
        self.assertIsNone(receipt["observations"]["audio_frames_delivered"])
        self.assertEqual(receipt["classification"], "budget_exhausted")

    def test_unrequested_sound_windows_are_rejected(self) -> None:
        plan = _plan(video_required=False, capture_frames=None,
                     audio_required=False, sound_windows=None)
        report = {"status": "active_frames_completed", "guest_executed": True,
                  "start_observed": True, "active_frames_requested": 2,
                  "active_frames_completed": 2,
                  "sound_windows": [{"name": "music", "first_frame": 0,
                                     "last_frame": 1, "completed_frames": 2,
                                     "audio_frames_generated": 10,
                                     "audio_frames_delivered": 10}]}
        with self.assertRaises(runner.RunnerError):
            self._run(plan, report, 0)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--importer")
    parser.add_argument("--qualifier")
    parser.add_argument("--core")
    arguments, remaining = parser.parse_known_args()
    if arguments.importer:
        EXPLICIT["importer"] = Path(arguments.importer)
    if arguments.qualifier:
        EXPLICIT["qualifier"] = Path(arguments.qualifier)
    if arguments.core:
        EXPLICIT["core"] = Path(arguments.core)
    program = unittest.main(argv=[sys.argv[0], *remaining], exit=False)
    return 0 if program.result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main())
