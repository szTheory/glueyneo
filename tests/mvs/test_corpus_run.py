#!/usr/bin/env python3
"""End-to-end, dedup, cleanup and privacy checks for the corpus orchestrator.

The test drives the real synthetic identity importer and the built
``mvs_qualify`` through ``tools/mvs/corpus_run.py``, validates the private
matrix and the path-free aggregate, and exercises the frozen-index/overlay
binding, bounded workers, decode-cell dedup and the privacy negative controls.
Standard library only.
"""

from __future__ import annotations

import argparse
import inspect
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for _path in (ROOT, ROOT / "tools", ROOT / "tools/mvs"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

import breadth_ladder  # noqa: E402
import corpus_run as corpus  # noqa: E402
import private_paths  # noqa: E402
import public_content  # noqa: E402
import qualify_runner as runner  # noqa: E402
from tests.mvs.test_corpus_receipt import (  # noqa: E402
    _discover_build, _fault, _plan, _receipt,
)
from tests.mvs.test_mvs_qualification import (  # noqa: E402
    make_split_archives, test_identity_importer,
)

FIXTURES = ROOT / "tests/mvs/fixtures"
INVENTORY_FIXTURE = FIXTURES / "corpus-inventory-synthetic.json"
OVERLAY_FIXTURE = FIXTURES / "corpus-overlay-synthetic.json"
EXPLICIT = {"importer": None, "qualifier": None, "core": None}


def _load_fixture(path: Path) -> dict[str, object]:
    return json.loads(path.read_text(encoding="utf-8"))


def _fault_receipt(plan: dict[str, object], *, opcode: int,
                   set_ref: dict[str, str]) -> dict[str, object]:
    receipt = _receipt(plan, run_status="unsupported_guest_event",
                       fault=_fault(opcode=opcode))
    receipt["set_ref"] = set_ref
    receipt["classification"] = runner.classify(receipt, plan)
    return receipt


class ContractTests(unittest.TestCase):
    """The tracked fixture and the three schemas agree with the validator."""

    def test_synthetic_inventory_and_overlay_validate(self) -> None:
        inventory = corpus.load_inventory(INVENTORY_FIXTURE)
        overlay = corpus.load_overlay(OVERLAY_FIXTURE)
        corpus.validate_overlay(overlay, inventory)
        self.assertEqual(inventory["denominator"], len(inventory["titles"]))

    def test_schemas_are_explicit_allow_lists(self) -> None:
        for path in (corpus.INVENTORY_SCHEMA_PATH, corpus.OVERLAY_SCHEMA_PATH,
                     corpus.AGGREGATE_SCHEMA_PATH, corpus.AGGREGATE_V2_SCHEMA_PATH,
                     corpus.FAMILY_DELTA_SCHEMA_PATH):
            with self.subTest(path=path.name):
                schema = json.loads(path.read_text(encoding="utf-8"))
                self.assertFalse(schema["additionalProperties"])
                self.assertEqual(set(schema["required"]),
                                 set(schema["properties"]))


class EndToEndCorpusTests(unittest.TestCase):
    """One indexed title runs end to end into a path-free aggregate."""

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

    def _workspace(self, directory: Path) -> tuple[dict, dict]:
        game, bios = make_split_archives(
            attract_guest=True, attract_loop=True, active_input_guest=True)
        (directory / "game.zip").write_bytes(game)
        (directory / "bios.zip").write_bytes(bios)
        (directory / "plan.json").write_bytes(
            runner.canonical_json_bytes(_plan()))
        return (_load_fixture(INVENTORY_FIXTURE),
                _load_fixture(OVERLAY_FIXTURE))

    def _run(self, directory: Path, *, workers: int | None = None):
        inventory, overlay = self._workspace(directory)
        scratch = directory / "scratch"
        scratch.mkdir()
        result = corpus.run_corpus(
            inventory, overlay, directory, importer=self.importer,
            qualifier=self.qualifier, core=self.core, catalog=None,
            repo_root=ROOT, workers=workers, scratch_parent=scratch,
            matrix_dir=directory / "matrix",
            aggregate_path=directory / "aggregate.json")
        return inventory, overlay, scratch, result

    def test_indexed_titles_run_end_to_end(self) -> None:
        with tempfile.TemporaryDirectory(prefix="corpus-run-") as temp:
            directory = Path(temp)
            inventory, _overlay, scratch, result = self._run(directory)
            aggregate = result.aggregate
            corpus.validate_aggregate(aggregate)
            self.assertEqual(aggregate["schema"], corpus.AGGREGATE_SCHEMA)
            self.assertEqual(aggregate["denominator"], len(inventory["titles"]))
            self.assertEqual(aggregate["covered"], aggregate["denominator"])
            self.assertEqual(aggregate["missing"], 0)
            self.assertEqual(aggregate["counts"]["run_outcome"],
                             aggregate["denominator"])
            self.assertEqual(aggregate["by_classification"],
                             {"pass": aggregate["denominator"]})
            self.assertEqual([row["set_id"] for row in aggregate["public_titles"]],
                             ["mslugx"])
            self.assertEqual(aggregate["anonymous_count"],
                             aggregate["denominator"] - 1)
            self.assertEqual(aggregate["decode_cells"], [])
            self.assertEqual(len(aggregate["run_id"]), 64)

            written = (directory / "aggregate.json").read_bytes()
            self.assertEqual(written, corpus.canonical_json_bytes(aggregate))
            self.assertNotIn(b"/" + b"Users/", written)
            self.assertNotIn(b"local/", written)
            self.assertNotIn(b"t-0001", written)
            self.assertEqual(public_content.scan_bytes(
                written, "corpus/coverage/synthetic.json")["findings"], [])
            private_paths.scan_public_value(aggregate)

            matrix = json.loads(
                (directory / "matrix" / "matrix.json").read_text(encoding="utf-8"))
            self.assertEqual(matrix["schema"], corpus.MATRIX_SCHEMA)
            self.assertEqual(matrix["errors"], [])
            self.assertEqual(len(matrix["titles"]), aggregate["covered"])
            self.assertTrue(all(title["receipt"]["classification"] == "pass"
                                for title in matrix["titles"]))
            self.assertEqual(
                {title["opaque_id"] for title in matrix["titles"]},
                {title["opaque_id"] for title in inventory["titles"]})

            self.assertEqual(len(result.scratch_paths), aggregate["covered"])
            for path in result.scratch_paths:
                self.assertFalse(path.exists())
            self.assertEqual(list(scratch.iterdir()), [])

    def test_identical_inputs_produce_an_identical_aggregate(self) -> None:
        with tempfile.TemporaryDirectory(prefix="corpus-run-a-") as first, \
                tempfile.TemporaryDirectory(prefix="corpus-run-b-") as second:
            first_result = self._run(Path(first))[3]
            second_result = self._run(Path(second))[3]
        self.assertEqual(corpus.canonical_json_bytes(first_result.aggregate),
                         corpus.canonical_json_bytes(second_result.aggregate))

    def test_cli_writes_a_v2_baseline_and_delta_from_one_run(self) -> None:
        with tempfile.TemporaryDirectory(prefix="corpus-v2-") as temp:
            directory = Path(temp)
            inventory, overlay = self._workspace(directory)
            (directory / "inventory.json").write_bytes(
                runner.canonical_json_bytes(inventory))
            (directory / "overlay.json").write_bytes(
                runner.canonical_json_bytes(overlay))
            scratch = directory / "scratch"
            scratch.mkdir()
            code = corpus.main([
                "--inventory", str(directory / "inventory.json"),
                "--overlay", str(directory / "overlay.json"),
                "--importer", str(self.importer),
                "--qualifier", str(self.qualifier),
                "--core", str(self.core),
                "--matrix-dir", str(directory / "matrix"),
                "--aggregate", str(directory / "aggregate.json"),
                "--baseline", str(directory / "baseline-v1.json"),
                "--baseline-v2", str(directory / "baseline-v2.json"),
                "--delta", str(directory / "delta.json"),
                "--delta-before", str(directory / "baseline-v1.json"),
                "--breadth", str(directory / "breadth.json"),
                "--scratch-parent", str(scratch),
                "--workers", "1",
            ])
            self.assertEqual(code, 0)
            self.assertEqual(list(scratch.iterdir()), [])

            v1 = json.loads(
                (directory / "baseline-v1.json").read_text(encoding="utf-8"))
            v2 = json.loads(
                (directory / "baseline-v2.json").read_text(encoding="utf-8"))
            delta = json.loads(
                (directory / "delta.json").read_text(encoding="utf-8"))
            corpus.validate_baseline(v1)
            corpus.validate_baseline_v2(v2)
            corpus.validate_delta(delta)
            self.assertEqual(v1["schema"], corpus.BASELINE_SCHEMA)
            self.assertEqual(v2["schema"], corpus.BASELINE_V2_SCHEMA)
            self.assertEqual(v2["media_caps"], corpus.current_media_caps())
            self.assertEqual(v2["generic_media_caps"],
                             corpus.current_generic_media_caps())
            self.assertEqual(delta["before"],
                             {key: v1[key]
                              for key in corpus.DELTA_IDENTITY_KEYS})
            self.assertEqual(delta["after"],
                             {key: v2[key]
                              for key in corpus.DELTA_IDENTITY_KEYS})
            self.assertEqual(
                delta["counts"]["run_outcome"],
                {"before": v1["counts"]["run_outcome"],
                 "after": v2["counts"]["run_outcome"]})
            for path in (directory / "baseline-v1.json",
                         directory / "baseline-v2.json",
                         directory / "delta.json",
                         directory / "breadth.json"):
                data = path.read_bytes()
                self.assertEqual(public_content.scan_bytes(
                    data, f"corpus/coverage/{path.name}")["findings"], [])
                private_paths.scan_public_value(
                    json.loads(data.decode("utf-8")))
            corpus.validate_baseline(json.loads(
                (ROOT / "corpus/baseline/corpus-v1.json").read_text(
                    encoding="utf-8")))

            aggregate = json.loads(
                (directory / "aggregate.json").read_text(encoding="utf-8"))
            breadth_record = json.loads(
                (directory / "breadth.json").read_text(encoding="utf-8"))
            breadth_ladder.validate_breadth(breadth_record)
            self.assertEqual(breadth_record["schema"], breadth_ladder.BREADTH_SCHEMA)
            self.assertEqual(breadth_record["inventory_id"], aggregate["inventory_id"])
            self.assertEqual(breadth_record["run_id"], aggregate["run_id"])
            self.assertEqual(breadth_record["missing"], 0)
            self.assertEqual(breadth_record["covered"], aggregate["covered"])
            self.assertEqual([rung["name"] for rung in breadth_record["rungs"]],
                             list(breadth_ladder.RUNGS))

    def _cli_base(self, directory: Path) -> list[str]:
        inventory, overlay = self._workspace(directory)
        (directory / "inventory.json").write_bytes(
            runner.canonical_json_bytes(inventory))
        (directory / "overlay.json").write_bytes(
            runner.canonical_json_bytes(overlay))
        return [
            "--inventory", str(directory / "inventory.json"),
            "--overlay", str(directory / "overlay.json"),
            "--importer", str(self.importer),
            "--qualifier", str(self.qualifier),
            "--core", str(self.core),
            "--matrix-dir", str(directory / "matrix"),
            "--workers", "1",
        ]

    def test_cli_requires_exactly_one_aggregate_flag(self) -> None:
        with tempfile.TemporaryDirectory(prefix="corpus-cli-") as temp:
            directory = Path(temp)
            base = self._cli_base(directory)
            self.assertEqual(corpus.main(base), 1)
            self.assertEqual(corpus.main(base + [
                "--aggregate", str(directory / "aggregate.json"),
                "--aggregate-v2", str(directory / "aggregate-v2.json"),
                "--family-map", str(directory / "map.json")]), 1)

    def test_cli_v2_path_writes_only_the_v2_aggregate(self) -> None:
        with tempfile.TemporaryDirectory(prefix="corpus-v2-only-") as temp:
            directory = Path(temp)
            base = self._cli_base(directory)
            map_path = directory / "map.json"
            map_path.write_bytes(runner.canonical_json_bytes(_synthetic_family_map()))
            v2_path = directory / "aggregate-v2.json"
            code = corpus.main(base + [
                "--family-map", str(map_path),
                "--aggregate-v2", str(v2_path)])
            self.assertEqual(code, 0)
            self.assertTrue(v2_path.is_file())
            self.assertFalse((directory / "aggregate.json").exists())
            aggregate = json.loads(v2_path.read_text(encoding="utf-8"))
            corpus.validate_aggregate_v2(
                aggregate, corpus.FamilyMap.load(map_path))
            self.assertEqual(aggregate["schema"], corpus.AGGREGATE_SCHEMA_V2)


class BindingTests(unittest.TestCase):
    """The overlay must bind exactly to the frozen index."""

    def setUp(self) -> None:
        self.inventory = corpus.load_inventory(INVENTORY_FIXTURE)
        self.overlay = corpus.load_overlay(OVERLAY_FIXTURE)

    @staticmethod
    def _copy(value: dict) -> dict:
        return json.loads(json.dumps(value))

    def test_missing_and_extra_overlay_entries_are_rejected(self) -> None:
        missing = self._copy(self.overlay)
        del missing["titles"]["t-0001"]
        with self.assertRaises(corpus.OverlayError):
            corpus.validate_overlay(missing, self.inventory)
        extra = self._copy(self.overlay)
        extra["titles"]["t-9999"] = {"game": "game.zip", "bios": "bios.zip",
                                     "plan": None}
        with self.assertRaises(corpus.OverlayError):
            corpus.validate_overlay(extra, self.inventory)

    def test_overlay_inventory_id_must_match(self) -> None:
        mismatch = self._copy(self.overlay)
        mismatch["inventory_id"] = "0" * 64
        with self.assertRaises(corpus.OverlayError):
            corpus.validate_overlay(mismatch, self.inventory)

    def test_overlay_entry_fields_are_exact(self) -> None:
        broken = self._copy(self.overlay)
        del broken["titles"]["t-0001"]["bios"]
        with self.assertRaises(corpus.OverlayError):
            corpus.validate_overlay(broken, self.inventory)

    def test_duplicate_opaque_ids_and_changed_denominator_are_rejected(self) -> None:
        duplicate = self._copy(self.inventory)
        duplicate["titles"].append(dict(duplicate["titles"][0]))
        duplicate["inventory_id"] = corpus.inventory_digest(duplicate["titles"])
        with self.assertRaises(corpus.InventoryError):
            corpus.validate_inventory(duplicate)
        changed = self._copy(self.inventory)
        changed["denominator"] += 1
        with self.assertRaises(corpus.InventoryError):
            corpus.validate_inventory(changed)
        digest = self._copy(self.inventory)
        digest["inventory_id"] = "0" * 64
        with self.assertRaises(corpus.InventoryError):
            corpus.validate_inventory(digest)


class WorkerTests(unittest.TestCase):
    """Two workers by default, a bounded override, never the CPU count."""

    def test_worker_count_defaults_to_two_and_accepts_a_bounded_override(self) -> None:
        self.assertEqual(corpus.resolve_workers(None), 2)
        self.assertEqual(corpus.resolve_workers(1), 1)
        self.assertEqual(corpus.resolve_workers(3), 3)
        for bad in (0, -1, corpus.MAX_WORKERS + 1, True, 2.0, "2"):
            with self.subTest(bad=bad):
                with self.assertRaises(corpus.CorpusError):
                    corpus.resolve_workers(bad)

    def test_concurrency_is_never_inferred_from_the_cpu_count(self) -> None:
        self.assertNotIn("cpu_count", inspect.getsource(corpus))


class DecodeCellTests(unittest.TestCase):
    def test_decode_cell_is_one_pure_function_of_the_opcode(self) -> None:
        self.assertEqual(corpus.decode_cell(0x4E71), "4:1:6")
        self.assertEqual(corpus.decode_cell(0x7000), "7:0:0")
        self.assertEqual(corpus.decode_cell(0x4E71), corpus.decode_cell(0x4E71))
        for opcode in (0x0000, 0xFFFF):
            with self.subTest(opcode=opcode):
                self.assertRegex(corpus.decode_cell(opcode),
                                 r"^[0-9]{1,2}:[0-9]:[0-9]$")
        for bad in (-1, 0x10000, True, 1.0):
            with self.subTest(bad=bad):
                with self.assertRaises(corpus.CorpusError):
                    corpus.decode_cell(bad)


class DedupTests(unittest.TestCase):
    """Faults collapse by the full key and stay deterministic."""

    def _workspace(self, directory: Path) -> tuple[dict, dict]:
        (directory / "game.zip").write_bytes(b"")
        (directory / "bios.zip").write_bytes(b"")
        (directory / "plan.json").write_bytes(
            runner.canonical_json_bytes(_plan()))
        return (_load_fixture(INVENTORY_FIXTURE),
                _load_fixture(OVERLAY_FIXTURE))

    def _run(self, directory: Path, opcodes: dict[str, int], *,
             workers: int = 1):
        inventory, overlay = self._workspace(directory)
        scratch = directory / "scratch"
        scratch.mkdir()

        def qualify(plan, *, plan_digest, game, bios, set_ref):
            kind = "public" if set_ref["kind"] == "public" else "local"
            return _fault_receipt(plan, opcode=opcodes[kind], set_ref=set_ref)

        return corpus.run_corpus(
            inventory, overlay, directory, importer=Path("unused"),
            qualifier=Path("unused"), core=Path("unused"), catalog=None,
            repo_root=ROOT, workers=workers, scratch_parent=scratch,
            matrix_dir=directory / "matrix", qualify=qualify)

    def test_same_fault_collapses_to_one_cell_row_with_a_count(self) -> None:
        with tempfile.TemporaryDirectory(prefix="corpus-dedup-") as temp:
            result = self._run(Path(temp), {"public": 0x4E71, "local": 0x4E71})
        rows = result.aggregate["decode_cells"]
        self.assertEqual(len(rows), 1)
        row = rows[0]
        self.assertEqual(row["classification"], "unsupported_cpu_encoding")
        self.assertEqual(row["cell"], "4:1:6")
        self.assertEqual(row["ea_class"], 6)
        self.assertEqual(row["family"], "unknown")
        self.assertEqual(row["width"], 0)
        self.assertEqual(row["count"], 2)
        self.assertEqual(row["public_set_ids"], ["mslugx"])
        self.assertEqual(row["anonymous_count"], 1)

    def test_distinct_cells_stay_separate_and_sorted(self) -> None:
        with tempfile.TemporaryDirectory(prefix="corpus-dedup-") as temp:
            result = self._run(Path(temp), {"public": 0x4E71, "local": 0x7000})
        rows = result.aggregate["decode_cells"]
        self.assertEqual([row["cell"] for row in rows], ["4:1:6", "7:0:0"])
        self.assertEqual([row["count"] for row in rows], [1, 1])
        self.assertEqual([row["public_set_ids"] for row in rows],
                         [["mslugx"], []])

    def test_ordering_is_deterministic_across_completion_order(self) -> None:
        with tempfile.TemporaryDirectory(prefix="corpus-dedup-a-") as first, \
                tempfile.TemporaryDirectory(prefix="corpus-dedup-b-") as second:
            first_result = self._run(
                Path(first), {"public": 0x4E71, "local": 0x7000}, workers=2)
            second_result = self._run(
                Path(second), {"public": 0x4E71, "local": 0x7000}, workers=2)
        self.assertEqual(corpus.canonical_json_bytes(first_result.aggregate),
                         corpus.canonical_json_bytes(second_result.aggregate))

    def test_worker_failure_cancels_and_cleans_up(self) -> None:
        calls: list[dict] = []

        def failing(plan, *, plan_digest, game, bios, set_ref):
            calls.append(set_ref)
            raise corpus.CorpusError("simulated child failure")

        with tempfile.TemporaryDirectory(prefix="corpus-failure-") as temp:
            directory = Path(temp)
            inventory, overlay = self._workspace(directory)
            scratch = directory / "scratch"
            scratch.mkdir()
            with self.assertRaises(corpus.CorpusError):
                corpus.run_corpus(
                    inventory, overlay, directory, importer=Path("unused"),
                    qualifier=Path("unused"), core=Path("unused"),
                    catalog=None, repo_root=ROOT, workers=1,
                    scratch_parent=scratch,
                    matrix_dir=directory / "matrix", qualify=failing)
            self.assertEqual(len(calls), 1)
            self.assertEqual(list(scratch.iterdir()), [])
            matrix = json.loads((directory / "matrix" / "matrix.json").read_text(
                encoding="utf-8"))
            self.assertEqual(matrix["titles"], [])
            self.assertEqual(len(matrix["errors"]), 1)
            self.assertEqual(matrix["errors"][0]["opaque_id"], "t-0001")


class PartialRunTests(unittest.TestCase):
    """An allowed partial run records the missing title instead of aborting."""

    def test_a_missing_title_is_missing_not_covered(self) -> None:
        def qualify(plan, *, plan_digest, game, bios, set_ref):
            receipt = _receipt(plan)
            receipt["set_ref"] = set_ref
            receipt["classification"] = runner.classify(receipt, plan)
            return receipt

        with tempfile.TemporaryDirectory(prefix="corpus-partial-") as temp:
            directory = Path(temp)
            (directory / "game.zip").write_bytes(b"")
            (directory / "bios.zip").write_bytes(b"")
            (directory / "plan.json").write_bytes(
                runner.canonical_json_bytes(_plan()))
            inventory = _load_fixture(INVENTORY_FIXTURE)
            overlay = _load_fixture(OVERLAY_FIXTURE)
            overlay["titles"]["t-0002"]["game"] = "missing.zip"
            scratch = directory / "scratch"
            scratch.mkdir()
            result = corpus.run_corpus(
                inventory, overlay, directory, importer=Path("unused"),
                qualifier=Path("unused"), core=Path("unused"), catalog=None,
                repo_root=ROOT, workers=1, scratch_parent=scratch,
                matrix_dir=directory / "matrix",
                aggregate_path=directory / "aggregate.json",
                qualify=qualify, allow_partial=True)
            self.assertEqual(list(scratch.iterdir()), [])
        self.assertEqual(result.aggregate["denominator"],
                         inventory["denominator"])
        self.assertEqual(result.aggregate["covered"], 1)
        self.assertEqual(result.aggregate["missing"], 1)
        self.assertEqual(sum(result.aggregate["counts"].values()), 1)
        self.assertEqual(len(result.matrix["errors"]), 1)
        self.assertEqual(result.matrix["errors"][0]["opaque_id"], "t-0002")


def _synthetic_breadth() -> dict:
    """A minimal valid breadth record from synthetic receipts."""
    plan = _plan(active_frames=600, frame_inputs="0:0x20,1:0x0",
                 capture_frames=[0, 1])
    titles = [{"opaque_id": "t-0001", "public_set_id": "mslugx"},
              {"opaque_id": "t-0002", "public_set_id": None}]
    inventory = {
        "schema": corpus.INVENTORY_SCHEMA,
        "inventory_id": corpus.inventory_digest(titles),
        "frozen_at": "2026-12-20",
        "denominator": len(titles),
        "titles": titles,
    }
    records = {}
    for title in titles:
        receipt = _receipt(plan, frames_completed=600, video_frames=2,
                           video_nonzero=True)
        receipt["classification"] = runner.classify(receipt, plan)
        records[title["opaque_id"]] = {
            "opaque_id": title["opaque_id"],
            "public_set_id": title["public_set_id"],
            "plan": plan,
            "plan_sha256": runner.plan_sha256(plan),
            "receipt": receipt,
        }
    return breadth_ladder.build_breadth(inventory, records)


class BreadthPrivacyTests(unittest.TestCase):
    """The breadth record is an allow-list proven by mutation controls."""

    def test_private_path_in_a_public_set_id_is_rejected(self) -> None:
        artifact = _synthetic_breadth()
        artifact["rungs"][0]["public_titles"][0]["set_id"] = \
            "/" + "Users" + "/private/game.zip"
        with self.assertRaises(breadth_ladder.BreadthError):
            breadth_ladder.validate_breadth(artifact)

    def test_hash_shaped_evidence_is_rejected(self) -> None:
        artifact = _synthetic_breadth()
        artifact["deferred_classes"][0]["evidence"] = "a" * 64
        with self.assertRaises(breadth_ladder.BreadthError):
            breadth_ladder.validate_breadth(artifact)

    def test_anonymous_row_keyed_by_an_opaque_id_is_rejected(self) -> None:
        artifact = _synthetic_breadth()
        artifact["rungs"][0]["anonymous_titles"] = [{"opaque_id": "t-0001"}]
        with self.assertRaises(breadth_ladder.BreadthError):
            breadth_ladder.validate_breadth(artifact)

    def test_unknown_key_is_rejected(self) -> None:
        artifact = _synthetic_breadth()
        artifact["extra"] = 1
        with self.assertRaises(breadth_ladder.BreadthError):
            breadth_ladder.validate_breadth(artifact)

    def test_broken_denominator_chain_is_rejected(self) -> None:
        artifact = _synthetic_breadth()
        artifact["rungs"][1]["denominator"] += 1
        with self.assertRaises(breadth_ladder.BreadthError):
            breadth_ladder.validate_breadth(artifact)

    def test_non_zero_missing_is_rejected(self) -> None:
        artifact = _synthetic_breadth()
        artifact["missing"] = 1
        with self.assertRaises(breadth_ladder.BreadthError):
            breadth_ladder.validate_breadth(artifact)


class BreadthPartialRunTests(unittest.TestCase):
    """A partial run never writes a short breadth record."""

    def test_a_partial_run_with_breadth_fails_instead_of_writing(self) -> None:
        def qualify(plan, *, plan_digest, game, bios, set_ref):
            receipt = _receipt(plan)
            receipt["set_ref"] = set_ref
            receipt["classification"] = runner.classify(receipt, plan)
            return receipt

        with tempfile.TemporaryDirectory(prefix="corpus-breadth-partial-") as temp:
            directory = Path(temp)
            (directory / "game.zip").write_bytes(b"")
            (directory / "bios.zip").write_bytes(b"")
            (directory / "plan.json").write_bytes(
                runner.canonical_json_bytes(_plan()))
            inventory = _load_fixture(INVENTORY_FIXTURE)
            overlay = _load_fixture(OVERLAY_FIXTURE)
            overlay["titles"]["t-0002"]["game"] = "missing.zip"
            scratch = directory / "scratch"
            scratch.mkdir()
            with self.assertRaises(breadth_ladder.BreadthError):
                corpus.run_corpus(
                    inventory, overlay, directory, importer=Path("unused"),
                    qualifier=Path("unused"), core=Path("unused"), catalog=None,
                    repo_root=ROOT, workers=1, scratch_parent=scratch,
                    matrix_dir=directory / "matrix",
                    aggregate_path=directory / "aggregate.json",
                    breadth_path=directory / "breadth.json",
                    qualify=qualify, allow_partial=True)
            self.assertFalse((directory / "breadth.json").exists())


def _valid_aggregate() -> dict:
    return {
        "schema": corpus.AGGREGATE_SCHEMA,
        "inventory_id": "1" * 64,
        "source_revision": "2" * 40,
        "catalog_sha256": "3" * 64,
        "plan_sha256": "4" * 64,
        "run_id": "5" * 64,
        "denominator": 2,
        "covered": 2,
        "missing": 0,
        "counts": {"load_rejected": 0, "media_rejected": 0, "run_outcome": 2},
        "by_classification": {"pass": 1, "unsupported_cpu_encoding": 1},
        "decode_cells": [{
            "classification": "unsupported_cpu_encoding",
            "component": "main_cpu", "stage": "execute",
            "reason": "internal_failure", "site": "main_execution",
            "device_cause": "owned_cpu",
            "underlying_status": "owned_cpu_unsupported_opcode",
            "operation": "unknown", "width": 0, "cell": "4:1:6",
            "ea_class": 6, "family": "unknown", "count": 1,
            "public_set_ids": ["mslugx"], "anonymous_count": 0,
        }],
        "public_titles": [{
            "set_id": "mslugx", "classification": "pass",
            "frames_completed": 2,
        }],
        "anonymous_count": 1,
    }


class AggregatePrivacyTests(unittest.TestCase):
    """The tracked aggregate is an allow-list proven by negative controls."""

    @staticmethod
    def _mutated(mutate) -> dict:
        value = json.loads(json.dumps(_valid_aggregate()))
        mutate(value)
        return value

    def test_valid_synthetic_aggregate_passes_both_scanners(self) -> None:
        aggregate = _valid_aggregate()
        corpus.validate_aggregate(aggregate)
        private_paths.scan_public_value(aggregate)
        data = corpus.canonical_json_bytes(aggregate)
        self.assertEqual(public_content.scan_bytes(
            data, "corpus/coverage/synthetic.json")["findings"], [])

    def test_negative_canaries_are_rejected(self) -> None:
        cases = (
            ("local path", lambda value: value["public_titles"][0].__setitem__(
                "set_id", "/" + "Users" + "/private/game.zip")),
            ("private set name", lambda value: value["public_titles"][0].__setitem__(
                "set_id", "private-title")),
            ("archive sha256", lambda value: value["decode_cells"][0].__setitem__(
                "zip_sha256", "a" * 64)),
            ("anonymous title row", lambda value: value["public_titles"].append(
                {"set_id": "t-0002", "classification": "pass",
                 "frames_completed": 2})),
        )
        for label, mutate in cases:
            with self.subTest(label=label):
                with self.assertRaises(corpus.AggregateError):
                    corpus.validate_aggregate(self._mutated(mutate))

    def test_private_fields_are_rejected_at_every_level(self) -> None:
        fields = ("local_path", "archive", "zip_sha256",
                  "media_identity_sha256", "per_title", "pc", "opcode")
        for field in fields:
            with self.subTest(field=field, level="top"):
                with self.assertRaises(corpus.AggregateError):
                    corpus.validate_aggregate(self._mutated(
                        lambda value, name=field: value.__setitem__(name, "x")))
            with self.subTest(field=field, level="cell"):
                with self.assertRaises(corpus.AggregateError):
                    corpus.validate_aggregate(self._mutated(
                        lambda value, name=field:
                        value["decode_cells"][0].__setitem__(name, 0x100)))

    def test_bare_digest_and_unknown_fields_are_rejected(self) -> None:
        with self.assertRaises(corpus.AggregateError):
            corpus.validate_aggregate(self._mutated(
                lambda value: value["public_titles"][0].__setitem__(
                    "set_id", "a" * 64)))
        with self.assertRaises(corpus.AggregateError):
            corpus.validate_aggregate(self._mutated(
                lambda value: value.__setitem__("extra", 1)))
        with self.assertRaises(corpus.AggregateError):
            corpus.validate_aggregate(self._mutated(
                lambda value: value["decode_cells"][0].__setitem__("extra", 1)))


def _synthetic_family_map() -> dict:
    """A tiny registry projection: one exact pattern over a coarse range."""
    return {
        "schema": "mvs-opcode-families/v1",
        "families": [
            {"id": 1, "name": "measured_a"},
            {"id": 2, "name": "coarse"},
        ],
        "patterns": [
            {"mask": 0xFFFF, "value": 0x4A18, "family": "measured_a"},
        ],
        "ranges": [
            {"first": 0, "last": 0xFFFF, "family": "coarse"},
        ],
    }


def _v2_aggregate(family: str = "measured_a") -> dict:
    aggregate = json.loads(json.dumps(_valid_aggregate()))
    aggregate["schema"] = corpus.AGGREGATE_SCHEMA_V2
    aggregate["decode_cells"][0]["family"] = family
    return aggregate


class FamilyProjectionTests(unittest.TestCase):
    """The aggregate projects registry families pattern-first into the v2 schema."""

    def test_pattern_first_lookup_beats_the_coarse_range(self) -> None:
        family_map = corpus.FamilyMap(_synthetic_family_map())
        self.assertEqual(family_map.resolve(0x4A18), "measured_a")
        self.assertEqual(family_map.resolve(0x4A19), "coarse")
        self.assertEqual(family_map.resolve(0x0000), "coarse")

    def test_family_map_rejects_an_incomplete_partition(self) -> None:
        document = _synthetic_family_map()
        document["ranges"] = [{"first": 0, "last": 0xFFFE, "family": "coarse"}]
        with self.assertRaises(corpus.AggregateError):
            corpus.FamilyMap(document)

    def test_v2_aggregate_validates_against_the_map(self) -> None:
        family_map = corpus.FamilyMap(_synthetic_family_map())
        corpus.validate_aggregate_v2(_v2_aggregate(), family_map)
        corpus.validate_aggregate_v2(_v2_aggregate(), None)
        bad = _v2_aggregate()
        bad["decode_cells"][0]["family"] = "not_in_map"
        with self.assertRaises(corpus.AggregateError):
            corpus.validate_aggregate_v2(bad, family_map)
        # v1 and v2 validators are not interchangeable.
        with self.assertRaises(corpus.AggregateError):
            corpus.validate_aggregate(_v2_aggregate())
        with self.assertRaises(corpus.AggregateError):
            corpus.validate_aggregate_v2(_valid_aggregate())

    def test_family_delta_pins_the_cross_plan_shape(self) -> None:
        family_map = corpus.FamilyMap(_synthetic_family_map())
        before = _v2_aggregate("measured_a")
        after = _v2_aggregate("coarse")
        delta = corpus.build_family_delta(
            before, after, batch="25-03", family_map=family_map)
        self.assertEqual(set(delta), corpus.FAMILY_DELTA_KEYS)
        self.assertEqual(delta["batch"], "25-03")
        self.assertEqual(delta["denominator"], before["denominator"])
        self.assertEqual(delta["after"]["run_id"], after["run_id"])
        self.assertEqual(delta["by_family_delta"]["measured_a"],
                         {"before": 1, "after": 0})
        self.assertEqual(delta["by_family_delta"]["coarse"],
                         {"before": 0, "after": 1})
        self.assertEqual(delta["closed_families"], ["measured_a"])
        self.assertEqual(delta["new_families"], ["coarse"])
        self.assertEqual(delta["by_classification"],
                         after["by_classification"])
        for entry in delta["by_family_delta"].values():
            self.assertEqual(set(entry), {"before", "after"})
            self.assertIsInstance(entry["before"], int)
            self.assertIsInstance(entry["after"], int)
        corpus.validate_family_delta(delta)

    def test_family_delta_is_path_free_and_scanned(self) -> None:
        family_map = corpus.FamilyMap(_synthetic_family_map())
        delta = corpus.build_family_delta(
            _v2_aggregate(), _v2_aggregate(), batch="25-04", family_map=family_map)
        data = corpus.canonical_json_bytes(delta)
        self.assertEqual(public_content.scan_bytes(
            data, "corpus/coverage/delta.json")["findings"], [])
        private_paths.scan_public_value(delta)


class InventoryPrivacyTests(unittest.TestCase):
    """The tracked index rejects path-like strings and private hashes."""

    @staticmethod
    def _mutated(mutate) -> dict:
        inventory = json.loads(INVENTORY_FIXTURE.read_text(encoding="utf-8"))
        mutate(inventory)
        inventory["inventory_id"] = corpus.inventory_digest(inventory["titles"])
        return inventory

    def test_tracked_index_rejects_paths_and_private_hashes(self) -> None:
        path_like = "/" + "Users" + "/private/game.zip"
        cases = (
            lambda value: value["titles"][0].__setitem__("opaque_id", path_like),
            lambda value: value["titles"][0].__setitem__(
                "public_set_id", "a" * 64),
            lambda value: value["titles"][0].__setitem__(
                "public_set_id", "private-title"),
            lambda value: value["titles"][0].__setitem__(
                "local_path", "local/game.zip"),
        )
        for mutate in cases:
            with self.subTest(case=mutate):
                with self.assertRaises(corpus.InventoryError):
                    corpus.validate_inventory(self._mutated(mutate))


class DocsTests(unittest.TestCase):
    """The corpus contract, lane case and privacy controls stay documented."""

    def test_media_doc_documents_the_contract(self) -> None:
        text = (ROOT / "docs/mvs-media.md").read_text(encoding="utf-8")
        for name in ("mvs-corpus-inventory/v1", "mvs-corpus-overlay/v1",
                     "mvs-corpus-aggregate/v1", "tools/mvs/corpus_run.py",
                     "decode cell"):
            with self.subTest(name=name):
                self.assertIn(name, text)

    def test_testing_doc_documents_the_lane_and_controls(self) -> None:
        text = (ROOT / "docs/testing.md").read_text(encoding="utf-8")
        for name in ("`corpus_run`", "tools/mvs/corpus_run.py",
                     "scan_public_value"):
            with self.subTest(name=name):
                self.assertIn(name, text)

    def test_lane_inventory_names_the_case(self) -> None:
        sys.path.insert(0, str(ROOT / "tools"))
        import verify_sdk  # noqa: E402

        self.assertIn("corpus_run", verify_sdk.CTEST_CASES["mvs"])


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
