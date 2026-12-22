#!/usr/bin/env python3
"""Predicate, projection and privacy controls for the five-rung breadth ladder.

The fixtures are synthetic receipts derived from the receipt contract helper.
They prove that boot, attract and start observation never reach the playable
rung, that the denominator chain is the previous observed count, and that no
private value or partial run can enter the path-free breadth record.
Standard library only.
"""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for _path in (ROOT, ROOT / "tools", ROOT / "tools/mvs"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

import breadth_ladder as breadth  # noqa: E402
import corpus_run as corpus  # noqa: E402
import private_paths  # noqa: E402
import qualify_runner as runner  # noqa: E402
from tests.mvs.test_corpus_receipt import _fault, _plan, _receipt  # noqa: E402


def _active_plan(frames: int = 600) -> dict[str, object]:
    return _plan(active_frames=frames, frame_inputs="0:0x20,1:0x0",
                 capture_frames=[0, 1])


def _attract_plan() -> dict[str, object]:
    return _plan(active_frames=None, frame_inputs=None, capture_frames=None)


def _title_receipt(plan: dict[str, object], **overrides: object) -> dict[str, object]:
    receipt = _receipt(plan, **overrides)
    receipt["classification"] = runner.classify(receipt, plan)
    return receipt


def _record(opaque: str, public_set_id: str | None, plan: dict[str, object],
            **overrides: object) -> dict[str, object]:
    return {
        "opaque_id": opaque,
        "public_set_id": public_set_id,
        "plan": plan,
        "plan_sha256": runner.plan_sha256(plan),
        "receipt": _title_receipt(plan, **overrides),
    }


def _inventory(titles: list[tuple[str, str | None]]) -> dict[str, object]:
    rows = [{"opaque_id": opaque, "public_set_id": public}
            for opaque, public in titles]
    return {
        "schema": corpus.INVENTORY_SCHEMA,
        "inventory_id": corpus.inventory_digest(rows),
        "frozen_at": "2026-12-20",
        "denominator": len(rows),
        "titles": rows,
    }


def _import_failure(**overrides: object) -> dict[str, object]:
    options: dict[str, object] = {
        "import_status": "transform_unsupported", "exit_code": 15,
        "load_status": None, "run_status": None, "frames_completed": None,
        "guest_executed": None, "start_observed": None, "video_frames": 0,
        "video_nonzero": None,
    }
    options.update(overrides)
    return options


def _fixture() -> tuple[dict[str, object], dict[str, dict[str, object]]]:
    """One playable public title, one import rejection, one budget exhaustion."""
    plan = _active_plan()
    inventory = _inventory([("t-0001", "mslugx"), ("t-0002", None),
                            ("t-0003", None)])
    records = {
        "t-0001": _record("t-0001", "mslugx", plan, frames_completed=600,
                          video_frames=2, video_nonzero=True),
        "t-0002": _record("t-0002", None, plan, **_import_failure()),
        "t-0003": _record("t-0003", None, plan,
                          run_status="guest_instruction_budget_exhausted",
                          frames_completed=100, guest_executed=True,
                          start_observed=False, video_frames=2,
                          video_nonzero=True),
    }
    return inventory, records


class PredicateTests(unittest.TestCase):
    """Each rung is a separate bounded predicate; observation never widens it."""

    def test_boot_only_receipt_is_never_playable(self) -> None:
        plan = _active_plan()
        receipt = _title_receipt(plan, run_status="guest_stopped",
                                 frames_completed=100, guest_executed=True,
                                 start_observed=False)
        states = breadth.evaluate_rungs(receipt, plan)
        self.assertEqual(states["media_admitted"], "observed")
        self.assertEqual(states["boots"], "observed")
        self.assertNotEqual(states["input_driven_playable"], "observed")

    def test_start_observed_without_an_input_schedule_is_not_playable(self) -> None:
        plan = _plan(active_frames=600, frame_inputs=None, capture_frames=[0, 1])
        receipt = _title_receipt(plan, frames_completed=600, guest_executed=True,
                                 start_observed=True, video_frames=2,
                                 video_nonzero=True)
        states = breadth.evaluate_rungs(receipt, plan)
        self.assertEqual(states["start_observed"], "observed")
        self.assertEqual(states["input_driven_playable"], "not_observed")

    def test_a_599_frame_run_is_not_playable(self) -> None:
        plan = _active_plan(599)
        receipt = _title_receipt(plan, frames_completed=599, guest_executed=True,
                                 start_observed=True, video_frames=2,
                                 video_nonzero=True)
        states = breadth.evaluate_rungs(receipt, plan)
        self.assertEqual(states["input_driven_playable"], "not_observed")

    def test_an_attract_receipt_observes_attract_but_not_start(self) -> None:
        plan = _attract_plan()
        receipt = _title_receipt(plan, run_status="attract_start",
                                 frames_completed=None, guest_executed=True,
                                 start_observed=None, video_frames=1,
                                 video_nonzero=True)
        states = breadth.evaluate_rungs(receipt, plan)
        self.assertEqual(states["attract"], "observed")
        self.assertEqual(states["start_observed"], "not_observed")
        self.assertEqual(states["input_driven_playable"], "not_observed")

    def test_a_fault_before_the_handoff_leaves_attract_unknown(self) -> None:
        plan = _active_plan()
        receipt = _title_receipt(plan, run_status="unsupported_guest_event",
                                 fault=_fault(), guest_executed=True,
                                 start_observed=True)
        states = breadth.evaluate_rungs(receipt, plan)
        self.assertEqual(states["boots"], "observed")
        self.assertEqual(states["attract"], "unknown")
        self.assertEqual(states["input_driven_playable"], "not_observed")


class ProjectionTests(unittest.TestCase):
    """The full receipt set projects into one schema-valid, path-free record."""

    def test_ladder_projects_end_to_end(self) -> None:
        inventory, records = _fixture()
        artifact = breadth.build_breadth(inventory, records)
        breadth.validate_breadth(artifact)
        self.assertEqual(artifact["schema"], breadth.BREADTH_SCHEMA)
        self.assertEqual(artifact["denominator"], 3)
        self.assertEqual(artifact["covered"], 3)
        self.assertEqual(artifact["missing"], 0)
        rungs = artifact["rungs"]
        self.assertEqual([rung["name"] for rung in rungs], list(breadth.RUNGS))
        self.assertEqual([rung["denominator"] for rung in rungs], [3, 2, 2, 1, 1])
        self.assertEqual([rung["observed"] for rung in rungs], [2, 2, 1, 1, 1])
        self.assertEqual(rungs[0]["not_observed"], 1)
        self.assertEqual(rungs[2]["unknown"], 1)
        self.assertEqual(rungs[0]["anonymous_observed"], 1)
        self.assertEqual(rungs[4]["public_titles"],
                         [{"set_id": "mslugx", "state": "observed"}])

    def test_record_binds_the_five_identities(self) -> None:
        inventory, records = _fixture()
        artifact = breadth.build_breadth(inventory, records)
        self.assertEqual(artifact["inventory_id"], inventory["inventory_id"])
        self.assertEqual(artifact["core_sha256"], "1" * 64)
        self.assertEqual(artifact["catalog_sha256"], "2" * 64)
        self.assertEqual(artifact["source_revision"], "0" * 40)
        self.assertEqual(artifact["run_id"],
                         corpus.run_identity(inventory["inventory_id"], "2" * 64))
        self.assertEqual(
            artifact["plan_sha256"],
            corpus.plan_identity([record["plan_sha256"]
                                  for record in records.values()]))

    def test_schema_is_an_explicit_allow_list(self) -> None:
        schema = json.loads(breadth.SCHEMA_PATH.read_text(encoding="utf-8"))
        self.assertFalse(schema["additionalProperties"])
        self.assertEqual(set(schema["required"]), set(schema["properties"]))
        self.assertEqual(schema["properties"]["schema"]["const"],
                         breadth.BREADTH_SCHEMA)
        self.assertEqual(schema["$defs"]["rung"]["properties"]["name"]["enum"],
                         list(breadth.RUNGS))
        self.assertEqual(
            set(schema["$defs"]["deferred_class"]["properties"]["outcome"]["enum"]),
            {"unsupported", "unknown"})

    def test_serialized_artifact_is_path_free(self) -> None:
        artifact = breadth.build_breadth(*_fixture())
        data = runner.canonical_json_bytes(artifact)
        private_paths.scan_public_value(artifact)
        self.assertNotIn(b"/Users/", data)
        self.assertNotIn(b"t-0001", data)

    def test_a_partial_run_is_rejected(self) -> None:
        inventory, records = _fixture()
        del records["t-0003"]
        with self.assertRaises(breadth.BreadthError):
            breadth.build_breadth(inventory, records)

    def test_a_non_public_set_id_contributes_only_anonymously(self) -> None:
        plan = _active_plan()
        inventory = _inventory([("t-0001", None), ("t-0002", None)])
        records = {
            "t-0001": _record("t-0001", "private_set", plan, frames_completed=600),
            "t-0002": _record("t-0002", None, plan, frames_completed=600),
        }
        artifact = breadth.build_breadth(inventory, records)
        data = runner.canonical_json_bytes(artifact)
        self.assertNotIn(b"private_set", data)
        self.assertEqual(artifact["rungs"][0]["public_titles"], [])
        self.assertEqual(artifact["rungs"][0]["anonymous_observed"], 2)

    def test_an_eligible_public_title_appears_when_not_observed(self) -> None:
        plan = _active_plan()
        inventory = _inventory([("t-0001", "mslugx"), ("t-0002", None)])
        records = {
            "t-0001": _record("t-0001", "mslugx", plan, **_import_failure()),
            "t-0002": _record("t-0002", None, plan, frames_completed=600),
        }
        artifact = breadth.build_breadth(inventory, records)
        self.assertEqual(artifact["rungs"][0]["public_titles"],
                         [{"set_id": "mslugx", "state": "not_observed"}])
        self.assertEqual(artifact["rungs"][0]["anonymous_observed"], 1)

    def test_records_must_share_one_identity(self) -> None:
        plan = _active_plan()
        inventory = _inventory([("t-0001", None), ("t-0002", None)])
        first = _record("t-0001", None, plan, frames_completed=600)
        second = _record("t-0002", None, plan, frames_completed=600)
        second["receipt"]["identities"]["core_sha256"] = "9" * 64
        with self.assertRaises(breadth.BreadthError):
            breadth.build_breadth(inventory, {"t-0001": first, "t-0002": second})

    def test_a_path_shaped_public_set_id_is_rejected(self) -> None:
        artifact = breadth.build_breadth(*_fixture())
        artifact["rungs"][0]["public_titles"][0]["set_id"] = \
            "/Users/private/game.zip"
        with self.assertRaises(breadth.BreadthError):
            breadth.validate_breadth(artifact)

    def test_path_shaped_evidence_is_rejected_by_the_scan(self) -> None:
        artifact = breadth.build_breadth(*_fixture())
        artifact["deferred_classes"][0]["evidence"] = "/Users/private/note"
        with self.assertRaises(breadth.BreadthError):
            breadth.validate_breadth(artifact)

    def test_unknown_key_and_broken_chain_are_rejected(self) -> None:
        artifact = breadth.build_breadth(*_fixture())
        artifact["extra"] = 1
        with self.assertRaises(breadth.BreadthError):
            breadth.validate_breadth(artifact)

        artifact = breadth.build_breadth(*_fixture())
        artifact["rungs"][1]["denominator"] += 1
        with self.assertRaises(breadth.BreadthError):
            breadth.validate_breadth(artifact)

    def test_write_breadth_emits_canonical_json_with_a_trailing_newline(self) -> None:
        import tempfile

        artifact = breadth.build_breadth(*_fixture())
        with tempfile.TemporaryDirectory(prefix="breadth-") as temp:
            path = Path(temp) / "breadth.json"
            breadth.write_breadth(artifact, path)
            data = path.read_bytes()
        self.assertTrue(data.endswith(b"\n"))
        self.assertEqual(data, runner.canonical_json_bytes(artifact))


if __name__ == "__main__":
    unittest.main()
