#!/usr/bin/env python3
"""Scoped mutation controls for Phase 08 completion bookkeeping."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest import mock

from tools.workflow import phase08_completion as completion


PROJECT_ROOT = Path(__file__).resolve().parents[2]
HELPER = PROJECT_ROOT / "tools" / "workflow" / "phase08_completion.py"
WORKSTREAM = "cpu-bus-diagnostic-sdk-alpha"
PHASE_DIR = "08-zip-and-bios-first-play"
PHASE_REQUIREMENTS = ("LOAD-01", "LOAD-03", "LOAD-04", "PLAY-01", "DEL-07", "DOC-04")


def make_project(root: Path, *, summary: bool = True) -> None:
    phase = (root / ".planning" / "workstreams" / WORKSTREAM / "phases"
             / "08-zip-and-bios-first-play")
    phase.mkdir(parents=True)
    requirements = root / ".planning" / "workstreams" / WORKSTREAM / "REQUIREMENTS.md"
    requirements.parent.mkdir(parents=True, exist_ok=True)
    checkboxes = "\n".join(f"- [x] **{req}**: covered by the plan" for req in PHASE_REQUIREMENTS)
    checkboxes += "\n- [x] **LOAD-02**: unrelated completed requirement\n"
    traceability = "\n".join(f"| {req} | Phase 08 | Complete |" for req in PHASE_REQUIREMENTS)
    traceability += "\n| LOAD-02 | Phase 09 | Complete |\n"
    requirements.write_text(
        "# Requirements\n\n## v1 Requirements\n\n" + checkboxes
        + "\n## Traceability\n\n" + traceability,
        encoding="utf-8",
    )
    plan = phase / "08-01-PLAN.md"
    plan.write_text(
        "---\nphase: 08-zip-and-bios-first-play\nplan: \"01\"\n"
        "requirements: [LOAD-01, LOAD-04, DEL-07]\n---\n",
        encoding="utf-8",
    )
    if summary:
        (phase / "08-01-SUMMARY.md").write_text(
            "---\nphase: 08-zip-and-bios-first-play\nplan: \"01\"\n"
            "requirements-covered: [LOAD-01]\n"
            "requirements-completed: [LOAD-01, LOAD-04]\n"
            "status: complete\n---\n\n## Task status\nblocked private acceptance\n",
            encoding="utf-8",
        )


def read_requirement_rows(path: Path) -> tuple[dict[str, str], dict[str, str]]:
    checkboxes: dict[str, str] = {}
    traceability: dict[str, str] = {}
    in_traceability = False
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip() == "## Traceability":
            in_traceability = True
            continue
        if not in_traceability:
            for req in PHASE_REQUIREMENTS:
                if f"**{req}**" in line and line.lstrip().startswith("- ["):
                    checkboxes[req] = "Complete" if line.lstrip().startswith("- [x]") else "Pending"
        elif line.startswith("|"):
            cells = [cell.strip() for cell in line.strip("|").split("|")]
            if len(cells) >= 3 and cells[0] in PHASE_REQUIREMENTS:
                traceability[cells[0]] = cells[2]
    return checkboxes, traceability


class Phase08CompletionTests(unittest.TestCase):
    def test_execute_reconcile_demotes_stale_generic_completion(self) -> None:
        with tempfile.TemporaryDirectory(prefix="phase08-completion-") as directory:
            root = Path(directory)
            make_project(root)
            requirements_path = (root / ".planning" / "workstreams" / WORKSTREAM
                                 / "REQUIREMENTS.md")
            summary_path = (root / ".planning" / "workstreams" / WORKSTREAM / "phases"
                            / "08-zip-and-bios-first-play" / "08-01-SUMMARY.md")

            result = subprocess.run(
                [sys.executable, str(HELPER), "reconcile", "--ws", WORKSTREAM,
                 "--stage", "execute", "--plan", "08-01", "--project-root", str(root)],
                cwd=PROJECT_ROOT, capture_output=True, text=True, check=False,
            )

            checkbox_rows, trace_rows = read_requirement_rows(requirements_path)
            self.assertEqual(checkbox_rows, {req: "Pending" for req in PHASE_REQUIREMENTS})
            self.assertEqual(trace_rows, {req: "Pending" for req in PHASE_REQUIREMENTS})
            summary = summary_path.read_text(encoding="utf-8")
            self.assertIn("requirements-covered: [LOAD-01, LOAD-04, DEL-07]", summary)
            self.assertIn("requirements-completed: []", summary)
            self.assertIn("status: complete", summary)
            self.assertIn("blocked private acceptance", summary)
            self.assertIn("- [x] **LOAD-02**: unrelated completed requirement",
                          requirements_path.read_text(encoding="utf-8"))
            self.assertIn("| LOAD-02 | Phase 09 | Complete |",
                          requirements_path.read_text(encoding="utf-8"))
            self.assertEqual(result.returncode, 0, result.stderr)

            requirements_after_first = requirements_path.read_bytes()
            summary_after_first = summary_path.read_bytes()
            again = subprocess.run(
                [sys.executable, str(HELPER), "reconcile", "--ws", WORKSTREAM,
                 "--stage", "execute", "--plan", "08-01", "--project-root", str(root)],
                cwd=PROJECT_ROOT, capture_output=True, text=True, check=False,
            )
            self.assertEqual(again.returncode, 0, again.stderr)
            self.assertEqual(requirements_path.read_bytes(), requirements_after_first)
            self.assertEqual(summary_path.read_bytes(), summary_after_first)

    def test_check_is_read_only_and_rejects_stale_generic_completion(self) -> None:
        with tempfile.TemporaryDirectory(prefix="phase08-check-") as directory:
            root = Path(directory)
            make_project(root)
            requirements_path = root / ".planning/workstreams" / WORKSTREAM / "REQUIREMENTS.md"
            summary_path = (root / ".planning/workstreams" / WORKSTREAM / "phases"
                            / PHASE_DIR / "08-01-SUMMARY.md")
            before = requirements_path.read_bytes(), summary_path.read_bytes()
            result = subprocess.run(
                [sys.executable, str(HELPER), "check", "--ws", WORKSTREAM,
                 "--stage", "execute", "--plan", "08-01", "--project-root", str(root)],
                cwd=PROJECT_ROOT, capture_output=True, text=True, check=False,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual((requirements_path.read_bytes(), summary_path.read_bytes()), before)

    def test_missing_summary_requires_explicit_mode_and_is_never_fabricated(self) -> None:
        with tempfile.TemporaryDirectory(prefix="phase08-no-summary-") as directory:
            root = Path(directory)
            make_project(root, summary=False)
            phase = root / ".planning/workstreams" / WORKSTREAM / "phases" / PHASE_DIR
            summary_path = phase / "08-01-SUMMARY.md"
            base = [sys.executable, str(HELPER), "reconcile", "--ws", WORKSTREAM,
                    "--stage", "execute", "--plan", "08-01", "--project-root", str(root)]
            refused = subprocess.run(base, cwd=PROJECT_ROOT, capture_output=True,
                                     text=True, check=False)
            self.assertNotEqual(refused.returncode, 0)
            self.assertFalse(summary_path.exists())

            allowed = subprocess.run([*base, "--allow-missing-summary"], cwd=PROJECT_ROOT,
                                     capture_output=True, text=True, check=False)
            self.assertEqual(allowed.returncode, 0, allowed.stderr)
            checked = subprocess.run(
                [sys.executable, str(HELPER), "check", "--ws", WORKSTREAM,
                 "--stage", "execute", "--plan", "08-01", "--allow-missing-summary",
                 "--project-root", str(root)],
                cwd=PROJECT_ROOT, capture_output=True, text=True, check=False,
            )
            self.assertEqual(checked.returncode, 0, checked.stderr)
            self.assertFalse(summary_path.exists())

    def test_wrong_workstream_and_unknown_plan_are_refused(self) -> None:
        with tempfile.TemporaryDirectory(prefix="phase08-unsafe-") as directory:
            root = Path(directory)
            make_project(root)
            base = [sys.executable, str(HELPER), "reconcile", "--stage", "execute",
                    "--plan", "08-01", "--project-root", str(root)]
            wrong_ws = subprocess.run([*base, "--ws", "another-workstream"],
                                      cwd=PROJECT_ROOT, capture_output=True, check=False)
            self.assertNotEqual(wrong_ws.returncode, 0)
            unknown_plan = subprocess.run(
                [sys.executable, str(HELPER), "reconcile", "--ws", WORKSTREAM,
                 "--stage", "execute", "--plan", "09-01", "--project-root", str(root)],
                cwd=PROJECT_ROOT, capture_output=True, check=False,
            )
            self.assertNotEqual(unknown_plan.returncode, 0)
            phase = root / ".planning/workstreams" / WORKSTREAM / "phases" / PHASE_DIR
            (phase / "08-99-PLAN.md").write_text(
                "---\nphase: 08-zip-and-bios-first-play\nplan: \"99\"\n"
                "requirements: [LOAD-01]\n---\n", encoding="utf-8")
            unregistered_plan = subprocess.run(
                [sys.executable, str(HELPER), "reconcile", "--ws", WORKSTREAM,
                 "--stage", "execute", "--plan", "08-99", "--allow-missing-summary",
                 "--project-root", str(root)],
                cwd=PROJECT_ROOT, capture_output=True, check=False,
            )
            self.assertNotEqual(unregistered_plan.returncode, 0)

    @unittest.skipIf(sys.platform == "win32", "symlink creation requires extra privileges on Windows")
    def test_symlink_requirement_target_is_refused(self) -> None:
        with tempfile.TemporaryDirectory(prefix="phase08-symlink-") as directory:
            root = Path(directory)
            make_project(root)
            req_path = root / ".planning/workstreams" / WORKSTREAM / "REQUIREMENTS.md"
            outside = root / "outside.md"
            outside.write_bytes(req_path.read_bytes())
            req_path.unlink()
            req_path.symlink_to(outside)
            with self.assertRaises(completion.CompletionError):
                completion.reconcile(root, ws=WORKSTREAM, stage="execute", plan="08-01")

    def test_atomic_replace_failure_rolls_back_the_first_document(self) -> None:
        with tempfile.TemporaryDirectory(prefix="phase08-atomic-") as directory:
            root = Path(directory)
            make_project(root)
            req_path = root / ".planning/workstreams" / WORKSTREAM / "REQUIREMENTS.md"
            summary_path = (root / ".planning/workstreams" / WORKSTREAM / "phases"
                            / PHASE_DIR / "08-01-SUMMARY.md")
            before = req_path.read_bytes(), summary_path.read_bytes()
            replace = completion.os.replace
            calls = 0

            def fail_second(source: str | Path, destination: str | Path) -> None:
                nonlocal calls
                calls += 1
                if calls == 2:
                    raise OSError("injected replacement failure")
                replace(source, destination)

            with mock.patch.object(completion.os, "replace", side_effect=fail_second):
                with self.assertRaises(completion.CompletionError):
                    completion.reconcile(root, ws=WORKSTREAM, stage="execute", plan="08-01")
            self.assertGreaterEqual(calls, 3)
            self.assertEqual((req_path.read_bytes(), summary_path.read_bytes()), before)

    def test_concurrent_reconciles_serialize_and_leave_consistent_documents(self) -> None:
        with tempfile.TemporaryDirectory(prefix="phase08-concurrent-") as directory:
            root = Path(directory)
            make_project(root)
            with ThreadPoolExecutor(max_workers=4) as pool:
                results = list(pool.map(
                    lambda _index: completion.reconcile(
                        root, ws=WORKSTREAM, stage="execute", plan="08-01"),
                    range(4),
                ))
            self.assertTrue(all(result["status"] == "pass" for result in results))
            completion.check(root, ws=WORKSTREAM, stage="execute", plan="08-01")

    def test_shipping_requires_exact_source_and_live_anonymous_asset_proof(self) -> None:
        commit = "a" * 40
        with tempfile.TemporaryDirectory(prefix="phase08-shipping-") as directory:
            root = Path(directory)
            make_project(root)
            receipt = root / "receipt.json"
            receipt.write_text(json.dumps({"status": "published",
                                           "source": {"commit": commit}}), encoding="utf-8")
            req_path = root / ".planning/workstreams" / WORKSTREAM / "REQUIREMENTS.md"
            original = req_path.read_bytes()
            command_expected = [sys.executable,
                                str(root.resolve() / "tests/consumers/test_delivery_contract.py"),
                                "--mode", "verify", "--receipt", str(receipt.resolve())]
            evidence = {"status": "pass", "source_commit": commit,
                        "live_status": "pass", "verified_public_assets": 9}
            with mock.patch.object(
                completion.subprocess, "run",
                return_value=subprocess.CompletedProcess(command_expected, 0,
                                                         json.dumps(evidence), ""),
            ) as run:
                completion.reconcile(root, ws=WORKSTREAM, stage="shipping", plan="08-01",
                                     delivery_receipt=receipt, source_commit=commit)
            self.assertEqual(run.call_args.args[0], command_expected)
            checkbox_rows, trace_rows = read_requirement_rows(req_path)
            for requirement in set(PHASE_REQUIREMENTS) - {"DEL-07"}:
                self.assertEqual(checkbox_rows[requirement], "Pending")
                self.assertEqual(trace_rows[requirement], "Pending")
            self.assertEqual(checkbox_rows["DEL-07"], "Complete")
            self.assertEqual(trace_rows["DEL-07"], "Complete")
            summary = (root / ".planning/workstreams" / WORKSTREAM / "phases"
                       / PHASE_DIR / "08-01-SUMMARY.md").read_text(encoding="utf-8")
            self.assertIn("requirements-completed: []", summary)
            self.assertNotEqual(req_path.read_bytes(), original)

    def test_shipping_refuses_staged_wrong_source_failed_live_and_no_public_assets(self) -> None:
        commit = "b" * 40
        with tempfile.TemporaryDirectory(prefix="phase08-shipping-refusal-") as directory:
            root = Path(directory)
            make_project(root)
            receipt = root / "receipt.json"
            req_path = root / ".planning/workstreams" / WORKSTREAM / "REQUIREMENTS.md"
            original = req_path.read_bytes()
            receipt.write_text(json.dumps({"status": "staged", "source": {"commit": commit}}),
                               encoding="utf-8")
            with mock.patch.object(completion.subprocess, "run") as run:
                with self.assertRaises(completion.CompletionError):
                    completion.reconcile(root, ws=WORKSTREAM, stage="shipping", plan="08-01",
                                         delivery_receipt=receipt, source_commit=commit)
                run.assert_not_called()
                receipt.write_text(json.dumps({"status": "published",
                                               "source": {"commit": "c" * 40}}), encoding="utf-8")
                with self.assertRaises(completion.CompletionError):
                    completion.reconcile(root, ws=WORKSTREAM, stage="shipping", plan="08-01",
                                         delivery_receipt=receipt, source_commit=commit)
                run.assert_not_called()
                receipt.write_text(json.dumps({"status": "published", "source": {"commit": commit}}),
                                   encoding="utf-8")
                run.return_value = subprocess.CompletedProcess([], 1, "", "failed")
                with self.assertRaises(completion.CompletionError):
                    completion.reconcile(root, ws=WORKSTREAM, stage="shipping", plan="08-01",
                                         delivery_receipt=receipt, source_commit=commit)
                run.return_value = subprocess.CompletedProcess(
                    [], 0, json.dumps({"status": "pass", "source_commit": commit,
                                       "live_status": "pass", "verified_public_assets": 0}), "")
                with self.assertRaises(completion.CompletionError):
                    completion.reconcile(root, ws=WORKSTREAM, stage="shipping", plan="08-01",
                                         delivery_receipt=receipt, source_commit=commit)
            self.assertEqual(req_path.read_bytes(), original)


if __name__ == "__main__":
    unittest.main()
