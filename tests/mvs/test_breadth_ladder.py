#!/usr/bin/env python3
"""Predicate, projection and privacy controls for the five-rung breadth ladder.

The fixtures are synthetic receipts derived from the receipt contract helper.
They prove that boot, attract and start observation never reach the playable
rung, that the denominator chain is the previous observed count, and that no
private value or partial run can enter the path-free breadth record.
Standard library only.
"""

from __future__ import annotations

import copy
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
        self.assertNotIn(b"/" + b"Users/", data)
        self.assertNotIn(b"t-0001", data)

    def test_a_partial_run_is_rejected(self) -> None:
        inventory, records = _fixture()
        del records["t-0003"]
        with self.assertRaises(breadth.BreadthError):
            breadth.build_breadth(inventory, records)

    def test_a_record_public_id_must_match_the_frozen_inventory(self) -> None:
        # The inventory says t-0001 is anonymous; a record that claims a public
        # id must be rejected rather than projected past the privacy boundary.
        plan = _active_plan()
        inventory = _inventory([("t-0001", None), ("t-0002", None)])
        records = {
            "t-0001": _record("t-0001", "mslugx", plan, frames_completed=600),
            "t-0002": _record("t-0002", None, plan, frames_completed=600),
        }
        with self.assertRaises(breadth.BreadthError):
            breadth.build_breadth(inventory, records)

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

    def test_a_record_key_must_match_its_opaque_id(self) -> None:
        # A key/opaque_id swap would otherwise project the receipt under the
        # other title's public id instead of failing closed.
        inventory, records = _fixture()
        records["t-0001"]["opaque_id"] = "t-0002"
        records["t-0002"]["opaque_id"] = "t-0001"
        with self.assertRaises(breadth.BreadthError):
            breadth.build_breadth(inventory, records)

    def test_an_opaque_id_outside_the_inventory_raises_breadth_error(self) -> None:
        inventory, records = _fixture()
        records["t-0001"]["opaque_id"] = "t-9999"
        with self.assertRaises(breadth.BreadthError):
            breadth.build_breadth(inventory, records)

    def test_a_path_shaped_public_set_id_is_rejected(self) -> None:
        artifact = breadth.build_breadth(*_fixture())
        artifact["rungs"][0]["public_titles"][0]["set_id"] = \
            "/" + "Users" + "/private/game.zip"
        with self.assertRaises(breadth.BreadthError):
            breadth.validate_breadth(artifact)

    def test_path_shaped_evidence_is_rejected_by_the_scan(self) -> None:
        artifact = breadth.build_breadth(*_fixture())
        artifact["deferred_classes"][0]["evidence"] = "/" + "Users" + "/private/note"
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


class TrackedBreadthTests(unittest.TestCase):
    """The tracked Phase 28 breadth record is measured, reconciled and path-free."""

    BREADTH = ROOT / "corpus/coverage/corpus-28-breadth.json"
    INVENTORY = ROOT / "corpus/inventory/corpus-v1.json"

    def setUp(self) -> None:
        self.artifact = json.loads(self.BREADTH.read_text(encoding="utf-8"))
        self.inventory = corpus.load_inventory(self.INVENTORY)
        breadth.validate_breadth(self.artifact, self.inventory)

    def test_the_tracked_record_binds_the_tracked_inventory(self) -> None:
        self.assertEqual(self.artifact["inventory_id"],
                         self.inventory["inventory_id"])
        self.assertEqual(self.artifact["denominator"], 19)
        self.assertEqual(self.artifact["denominator"],
                         self.inventory["denominator"])
        self.assertEqual(self.artifact["covered"], self.artifact["denominator"])
        self.assertEqual(self.artifact["missing"], 0)

    def test_the_five_rungs_are_ordered_with_a_consistent_chain(self) -> None:
        rungs = self.artifact["rungs"]
        self.assertEqual([rung["name"] for rung in rungs], list(breadth.RUNGS))
        self.assertEqual(rungs[0]["denominator"], self.artifact["denominator"])
        for previous, current in zip(rungs, rungs[1:]):
            self.assertEqual(current["denominator"], previous["observed"])

    def test_every_rung_count_is_an_integer_that_reconciles(self) -> None:
        for rung in self.artifact["rungs"]:
            with self.subTest(rung=rung["name"]):
                for key in ("denominator", "observed", "not_observed",
                            "unknown", "anonymous_observed"):
                    self.assertIs(type(rung[key]), int)
                self.assertEqual(
                    rung["observed"] + rung["not_observed"] + rung["unknown"],
                    rung["denominator"])
                public_observed = sum(
                    1 for row in rung["public_titles"]
                    if row["state"] == breadth.OBSERVED)
                self.assertEqual(rung["anonymous_observed"],
                                 rung["observed"] - public_observed)

    def test_the_eight_deferred_classes_are_named_with_outcomes(self) -> None:
        deferred = self.artifact["deferred_classes"]
        self.assertEqual(len(deferred), 8)
        self.assertEqual([entry["class"] for entry in deferred],
                         [entry["class"] for entry in breadth.DEFERRED_CLASSES])
        self.assertEqual([entry["outcome"] for entry in deferred],
                         [entry["outcome"] for entry in breadth.DEFERRED_CLASSES])
        for entry in deferred:
            with self.subTest(name=entry["class"]):
                self.assertIn(entry["outcome"], breadth.DEFERRED_OUTCOMES)

    def test_the_tracked_record_is_path_free(self) -> None:
        data = self.BREADTH.read_bytes()
        self.assertNotIn(b"/" + b"Users/", data)
        self.assertNotIn(b".zip", data)
        self.assertNotIn(b"t-0001", data)
        private_paths.scan_public_value(self.artifact)

    def test_a_changed_rung_count_is_rejected(self) -> None:
        tampered = copy.deepcopy(self.artifact)
        tampered["rungs"][0]["observed"] += 1
        with self.assertRaises(breadth.BreadthError):
            breadth.validate_breadth(tampered)

    def test_a_reordered_rung_is_rejected(self) -> None:
        tampered = copy.deepcopy(self.artifact)
        tampered["rungs"][0], tampered["rungs"][1] = (
            tampered["rungs"][1], tampered["rungs"][0])
        with self.assertRaises(breadth.BreadthError):
            breadth.validate_breadth(tampered)

    def test_a_public_title_outside_the_observed_chain_is_rejected(self) -> None:
        # lastbld2 is a public set id that never appears in this corpus; adding
        # it at the playable rung must not widen the ladder past the start rung.
        tampered = copy.deepcopy(self.artifact)
        rung = tampered["rungs"][4]
        rung["public_titles"].append(
            {"set_id": "lastbld2", "state": breadth.OBSERVED})
        rung["public_titles"].sort(key=lambda row: row["set_id"])
        rung["anonymous_observed"] -= 1
        with self.assertRaises(breadth.BreadthError):
            breadth.validate_breadth(tampered)

    def test_a_public_row_state_contradicting_the_counts_is_rejected(self) -> None:
        # The boots rung reports not_observed: 0; a public not_observed row is
        # inconsistent even though the row set still matches the observed chain.
        tampered = copy.deepcopy(self.artifact)
        rung = tampered["rungs"][1]
        self.assertEqual(rung["not_observed"], 0)
        rung["public_titles"][0]["state"] = breadth.NOT_OBSERVED
        rung["anonymous_observed"] += 1
        with self.assertRaises(breadth.BreadthError):
            breadth.validate_breadth(tampered)

    def test_a_fake_public_row_at_the_first_rung_is_rejected(self) -> None:
        # lastbld2 is allow-listed but absent from this corpus. A not_observed
        # row at the first rung stays within the row bound and the rung's
        # counts, so only the inventory binding rejects it.
        tampered = copy.deepcopy(self.artifact)
        rung = tampered["rungs"][0]
        rung["public_titles"].append(
            {"set_id": "lastbld2", "state": breadth.NOT_OBSERVED})
        rung["public_titles"].sort(key=lambda row: row["set_id"])
        with self.assertRaises(breadth.BreadthError):
            breadth.validate_breadth(tampered, self.inventory)

    def test_a_denominator_smaller_than_the_public_rows_is_rejected(self) -> None:
        tampered = copy.deepcopy(self.artifact)
        tampered["denominator"] = 1
        tampered["covered"] = 1
        rung = tampered["rungs"][0]
        rung["denominator"] = 1
        rung["observed"] = 1
        rung["not_observed"] = 0
        rung["unknown"] = 0
        rung["anonymous_observed"] = 0
        rung["public_titles"].append(
            {"set_id": "lastbld2", "state": breadth.OBSERVED})
        rung["public_titles"].sort(key=lambda row: row["set_id"])
        self.assertEqual(len(rung["public_titles"]), 5)
        with self.assertRaises(breadth.BreadthError):
            breadth.validate_breadth(tampered)

    def test_a_flipped_deferred_outcome_is_rejected(self) -> None:
        tampered = copy.deepcopy(self.artifact)
        tampered["deferred_classes"][0]["outcome"] = "unknown"
        with self.assertRaises(breadth.BreadthError):
            breadth.validate_breadth(tampered)

    def test_altered_deferred_evidence_is_rejected(self) -> None:
        # Path-free prose passes the privacy scan but must still match the
        # declared class evidence exactly.
        tampered = copy.deepcopy(self.artifact)
        tampered["deferred_classes"][0]["evidence"] = "Some plausible prose."
        with self.assertRaises(breadth.BreadthError):
            breadth.validate_breadth(tampered)

    def test_a_run_id_that_does_not_bind_the_identities_is_rejected(self) -> None:
        tampered = copy.deepcopy(self.artifact)
        tampered["run_id"] = "0" * 64
        with self.assertRaises(breadth.BreadthError):
            breadth.validate_breadth(tampered)

    def test_the_tracked_record_reconciles_with_aggregate_and_baseline(
            self) -> None:
        aggregate = json.loads(
            (ROOT / "corpus/coverage/corpus-28-aggregate.json")
            .read_text(encoding="utf-8"))
        baseline = json.loads(
            (ROOT / "corpus/baseline/corpus-28.json")
            .read_text(encoding="utf-8"))
        rungs = self.artifact["rungs"]
        for label, other in (("aggregate", aggregate), ("baseline", baseline)):
            with self.subTest(source=label):
                for key in ("inventory_id", "catalog_sha256", "source_revision",
                            "plan_sha256", "denominator", "covered"):
                    self.assertEqual(self.artifact[key], other[key])
                self.assertEqual(
                    rungs[0]["observed"],
                    other["covered"] - other["counts"]["media_rejected"])
                self.assertEqual(rungs[4]["observed"],
                                 other["by_classification"].get("pass", 0))
                self.assertEqual(
                    [row["set_id"] for row in rungs[4]["public_titles"]],
                    [row["set_id"] for row in other["public_titles"]])

    def test_the_coverage_readme_states_the_ladder(self) -> None:
        text = (ROOT / "corpus/coverage/README.md").read_text(encoding="utf-8")
        normalized = " ".join(text.split())
        for name in ("corpus-28-breadth.json", "media-admitted", "boots",
                     "attract", "start-observed", "input-driven playable"):
            with self.subTest(name=name):
                self.assertIn(name, normalized)


RUNG_HEADER = "| Rung | Denominator | Observed | Not observed | Unknown |"
DELTA_HEADER = "| Baseline class | Before | After |"
DEFERRED_HEADER = "| Deferred class | Requirement | Outcome | Evidence |"


def _report_table(text: str, header: str) -> list[str]:
    """Return one table's body rows under its exact header, separator excluded."""
    lines = text.splitlines()
    start = lines.index(header)
    rows: list[str] = []
    for line in lines[start + 1:]:
        if not line.startswith("|"):
            break
        if set(line) <= {"|", "-", " "}:
            continue
        rows.append(line)
    return rows


def _identity_lines(record: dict[str, object]) -> list[str]:
    return [f"- {name}: {record[name]}" for name in
            ("source_revision", "core_sha256", "catalog_sha256",
             "inventory_id", "plan_sha256", "run_id")]


def _report_identities(text: str) -> list[str]:
    """Return the identity lines under the report's Identities heading, in order."""
    lines = text.splitlines()
    start = lines.index("## Identities")
    rows: list[str] = []
    for line in lines[start + 1:]:
        if line.startswith("## "):
            break
        if line.startswith("- "):
            rows.append(line)
    return rows


def _rung_rows(record: dict[str, object]) -> list[str]:
    return [f"| {rung['name']} | {rung['denominator']} | {rung['observed']} | "
            f"{rung['not_observed']} | {rung['unknown']} |"
            for rung in record["rungs"]]


def _delta_rows(delta: dict[str, object]) -> list[str]:
    return [f"| {name} | {counts['before']} | {counts['after']} |"
            for name, counts in delta["counts"].items()]


def _deferred_rows(record: dict[str, object]) -> list[str]:
    return [f"| {entry['class']} | {entry['requirement']} | {entry['outcome']} | "
            f"{entry['evidence']} |"
            for entry in record["deferred_classes"]]


class ReportTests(unittest.TestCase):
    """The milestone close report is exactly reconstructable from the measurement."""

    BREADTH = ROOT / "corpus/coverage/corpus-28-breadth.json"
    DELTA = ROOT / "corpus/coverage/corpus-delta-v1-28.json"
    REPORT = ROOT / "docs/breadth-coverage.md"

    @classmethod
    def setUpClass(cls) -> None:
        cls.record = json.loads(cls.BREADTH.read_text(encoding="utf-8"))
        cls.delta = json.loads(cls.DELTA.read_text(encoding="utf-8"))
        cls.text = cls.REPORT.read_text(encoding="utf-8")
        cls.normalized = " ".join(cls.text.split())

    def test_every_identity_line_is_reconstructed_from_the_record(self) -> None:
        self.assertEqual(_report_identities(self.text),
                         _identity_lines(self.record))
        for line in _identity_lines(self.record):
            with self.subTest(line=line.split(":")[0]):
                self.assertIn(line, self.text)

    def test_the_rung_table_is_reconstructed_in_record_order(self) -> None:
        self.assertEqual(_report_table(self.text, RUNG_HEADER),
                         _rung_rows(self.record))

    def test_the_delta_table_is_reconstructed_from_the_tracked_delta(self) -> None:
        self.assertEqual(_report_table(self.text, DELTA_HEADER),
                         _delta_rows(self.delta))

    def test_the_deferred_table_is_reconstructed_in_record_order(self) -> None:
        self.assertEqual(_report_table(self.text, DEFERRED_HEADER),
                         _deferred_rows(self.record))

    def test_the_report_states_the_ladder_rules_and_bounds(self) -> None:
        for name in [rung["name"] for rung in self.record["rungs"]]:
            with self.subTest(rung=name):
                self.assertIn(name, self.text)
        for phrase in ("media-admitted", "boots", "attract", "start-observed",
                       "input-driven playable"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, self.normalized)
        for phrase in ("600-frame active run", "non-empty input schedule",
                       "cannot distinguish a fault before the BIOS-to-cartridge "
                       "handoff from one after it"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, self.normalized)

    def test_the_report_publishes_no_private_value(self) -> None:
        private_paths.scan_public(self.text)
        self.assertNotIn("/" + "Users/", self.text)
        self.assertNotIn(".zip", self.text)

    def test_the_non_claims_section_names_every_exclusion(self) -> None:
        start = self.text.index("## What this does not claim")
        end = self.text.index("\n## ", start + 1)
        section = " ".join(self.text[start:end].split())
        for exclusion in ("reference emulator", "full-ISA", "AES",
                          "Universe BIOS", "ADPCM-B", "raster IRQ2", "KOF98",
                          "SMA", "K2K2", "512 KiB", "per-title", "input-driven"):
            with self.subTest(exclusion=exclusion):
                self.assertIn(exclusion, section)

    def test_a_changed_observed_count_no_longer_matches(self) -> None:
        tampered = copy.deepcopy(self.record)
        tampered["rungs"][0]["observed"] += 1
        self.assertNotEqual(_rung_rows(tampered),
                            _report_table(self.text, RUNG_HEADER))

    def test_a_reordered_rung_no_longer_matches(self) -> None:
        tampered = copy.deepcopy(self.record)
        tampered["rungs"][0], tampered["rungs"][1] = (
            tampered["rungs"][1], tampered["rungs"][0])
        self.assertNotEqual(_rung_rows(tampered),
                            _report_table(self.text, RUNG_HEADER))

    def test_a_changed_deferred_outcome_no_longer_matches(self) -> None:
        tampered = copy.deepcopy(self.record)
        tampered["deferred_classes"][0]["outcome"] = "unknown"
        self.assertNotEqual(_deferred_rows(tampered),
                            _report_table(self.text, DEFERRED_HEADER))

    def test_an_identity_shortened_by_one_character_no_longer_matches(self) -> None:
        tampered = copy.deepcopy(self.record)
        tampered["core_sha256"] = tampered["core_sha256"][:-1]
        self.assertNotEqual(_report_identities(self.text),
                            _identity_lines(tampered))


if __name__ == "__main__":
    unittest.main()
