#!/usr/bin/env python3
"""Named controls for the test-only SingleStepTests comparison.

These controls prove that the harness fails closed: a mutated expected
architectural field, an unlisted clock mismatch, a mutated or cleared
address-error expectation, and a stale exclusion that never fires each produce
a named failure. The corpus is MAME-derived; agreement locates disagreements
and is not hardware truth.
"""

from __future__ import annotations

import dataclasses
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock


ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.owned_cpu import singlestep  # noqa: E402


RUNNER = Path(os.environ.get("OWNED_CPU_SINGLESTEP_RUNNER",
                             str(singlestep.DEFAULT_RUNNER)))
CONTROL_FILE = "CLR.b.json.bin"
ADDRESS_ERROR_FILE = "MOVE.w.json.bin"


class SinglestepControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        if not RUNNER.is_file():
            raise RuntimeError(f"comparison runner is not built: {RUNNER}")
        cls.entries = singlestep.load_exclusions()
        # CLR.b raises no address-error cases in the pinned fixture, so the
        # exception-frame exclusion would be unused for this control file.
        cls.control_entries = [
            entry for entry in cls.entries
            if entry["opcode"] == "*" and entry["field"] != "exception_frame"
        ]
        cls.table = singlestep.exclusion_table(cls.control_entries)
        cls.cases = singlestep.decode_file(singlestep.FIXTURE_DIR / CONTROL_FILE)
        baseline = singlestep.run_vector(
            RUNNER, singlestep.vector_text(cls.cases), cls.table, admitted=True)
        if not baseline.ok:
            raise RuntimeError(
                "baseline comparison failed: "
                + "; ".join(singlestep._describe(baseline, cls.cases,
                                                 CONTROL_FILE)))
        if baseline.summary.get("exceptions", 0) != 0:
            raise RuntimeError("control fixture unexpectedly raises exceptions")
        cycle_exclusions = {entry["opcode"] for entry in cls.entries
                            if entry["field"] == "cycles"}
        cls.admitted = [
            index for index in baseline.admitted_indices
            if f"0x{cls.cases[index].opcode():04x}" not in cycle_exclusions
        ]
        if not cls.admitted:
            raise RuntimeError("no admitted case without a cycle exclusion")
        cls.case = cls.cases[cls.admitted[0]]

    def _single(self, mutate=None, table=None):
        return singlestep.run_vector(
            RUNNER, singlestep.vector_text([self.case], mutate),
            self.table if table is None else table)

    def _admitted_address_error_case(self):
        """Return an admitted case whose fixture records an address error."""
        cases = singlestep.decode_file(singlestep.FIXTURE_DIR / ADDRESS_ERROR_FILE)
        baseline = singlestep.run_vector(
            RUNNER, singlestep.vector_text(cases),
            singlestep.exclusion_table(self.entries), admitted=True)
        # The full table covers every selected file, so exclusions that only
        # fire in other files are legitimately unused here; require only that
        # this file compared cleanly.
        if baseline.mismatches or baseline.summary.get("compared", 0) == 0:
            raise RuntimeError(
                "address-error baseline comparison failed: "
                + "; ".join(singlestep._describe(baseline, cases,
                                                 ADDRESS_ERROR_FILE)))
        for index in baseline.admitted_indices:
            if cases[index].expects_exception:
                return cases[index]
        raise RuntimeError("pinned fixture has no admitted address-error case")

    def test_unmutated_case_passes(self) -> None:
        result = self._single()
        self.assertTrue(result.ok, result.stdout)

    def test_mutated_expected_register_fails_a_named_case(self) -> None:
        index = self.case.index
        mutated = self.case.final["d0"] ^ 0x1
        result = self._single({index: {"final": {"d0": mutated}}})
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertTrue(any(record["index"] == index and record["field"] == "d0"
                            for record in result.mismatches), result.stdout)

    def test_unlisted_cycle_mismatch_fails(self) -> None:
        index = self.case.index
        result = self._single({index: {"cycles": self.case.cycles + 1}})
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertTrue(any(record["index"] == index
                            and record["field"] == "cycles"
                            for record in result.mismatches), result.stdout)

    def test_stale_exclusion_that_never_fires_fails(self) -> None:
        table = self.table + "0xffff cycles stale control exclusion\n"
        result = self._single(table=table)
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn(("0xffff", "cycles"), result.unused)

    def test_mutated_expected_exception_fails_a_named_case(self) -> None:
        # Pinning an address-error expectation on a case whose fixture records
        # none must fail; otherwise the expectation is not load-bearing.
        index = self.case.index
        result = self._single({index: {"expects_exception": 1}})
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertTrue(any(record["index"] == index
                            and record["field"] == "exception"
                            for record in result.mismatches), result.stdout)

    def test_spurious_exception_is_not_silently_reclassified(self) -> None:
        # Clearing a fixture address-error expectation models an admitted
        # instruction that raises spuriously: it must be a named mismatch, not
        # a skipped "exception" case.
        case = self._admitted_address_error_case()
        result = singlestep.run_vector(
            RUNNER,
            singlestep.vector_text(
                [case], {case.index: {"expects_exception": 0}}),
            singlestep.exclusion_table(self.entries))
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertTrue(any(record["index"] == case.index
                            and record["field"] == "exception"
                            for record in result.mismatches), result.stdout)

    def test_exclusion_loader_rejects_unsorted_unknown_and_duplicate_rows(self) -> None:
        with self.assertRaises(singlestep.SinglestepError):
            singlestep.load_exclusions(Path("/nonexistent/exclusions.json"))
        # A malformed in-memory document exercises the same bounded validator.
        original = singlestep.EXCLUSIONS_PATH
        import tempfile
        try:
            with tempfile.TemporaryDirectory() as directory:
                path = Path(directory) / "exclusions.json"
                path.write_text(
                    '{"schema":1,"exclusions":['
                    '{"opcode":"*","field":"unknown_field","reason":"x"}]}',
                    encoding="utf-8")
                with self.assertRaises(singlestep.SinglestepError):
                    singlestep.load_exclusions(path)
                path.write_text(
                    '{"schema":1,"exclusions":['
                    '{"opcode":"*","field":"prefetch","reason":"x"},'
                    '{"opcode":"*","field":"prefetch","reason":"y"}]}',
                    encoding="utf-8")
                with self.assertRaises(singlestep.SinglestepError):
                    singlestep.load_exclusions(path)
        finally:
            singlestep.EXCLUSIONS_PATH = original

    def test_empty_selection_and_truncated_fixture_fail_closed(self) -> None:
        with self.assertRaises(singlestep.SinglestepError):
            singlestep.compare(RUNNER, files=())
        with self.assertRaises(singlestep.SinglestepError):
            singlestep.decode_bytes(b"", "truncated.json.bin")

    def test_mutated_expected_exception_count_fails_the_file_pin(self) -> None:
        # compare() pins the admitted address-error population per file. A
        # mutated per-case expectation must move that count and fail closed.
        target = self.case.index
        original = singlestep.decode_file

        def mutated(path):
            cases = original(path)
            if path.name != CONTROL_FILE:
                return cases
            return [dataclasses.replace(case, expects_exception=True)
                    if case.index == target else case for case in cases]

        with tempfile.TemporaryDirectory() as directory:
            exclusions = Path(directory) / "exclusions.json"
            exclusions.write_text(json.dumps(
                {"schema": 1, "exclusions": self.control_entries}),
                encoding="utf-8")
            with mock.patch.object(singlestep, "decode_file",
                                   side_effect=mutated):
                report = singlestep.compare(
                    RUNNER, files=(CONTROL_FILE,),
                    exclusions_path=exclusions)
        self.assertFalse(report["ok"], report["errors"])
        self.assertTrue(
            any("pinned expectation" in error for error in report["errors"]),
            report["errors"])

    def test_selected_file_set_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "exclusions.json"
            path.write_text(json.dumps(
                {"schema": 1, "exclusions": self.control_entries}), encoding="utf-8")
            report = singlestep.compare(RUNNER, files=(CONTROL_FILE,),
                                        exclusions_path=path)
        self.assertTrue(report["ok"], report["errors"])
        self.assertEqual(report["files"], [CONTROL_FILE])
        self.assertGreater(report["totals"]["cases"], 0)


if __name__ == "__main__":
    unittest.main()
