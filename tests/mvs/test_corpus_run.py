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
                     corpus.AGGREGATE_SCHEMA_PATH):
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
