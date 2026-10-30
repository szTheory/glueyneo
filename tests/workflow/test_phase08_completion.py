#!/usr/bin/env python3
"""Scoped mutation controls for Phase 08 completion bookkeeping."""
from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
HELPER = PROJECT_ROOT / "tools" / "workflow" / "phase08_completion.py"
WORKSTREAM = "cpu-bus-diagnostic-sdk-alpha"
PHASE_REQUIREMENTS = ("LOAD-01", "LOAD-03", "LOAD-04", "PLAY-01", "DEL-07", "DOC-04")


def make_project(root: Path, *, summary: bool = True) -> None:
    phase = (root / ".planning" / "workstreams" / WORKSTREAM / "phases"
             / "08-zip-and-bios-first-play")
    phase.mkdir(parents=True)
    requirements = root / ".planning" / "workstreams" / WORKSTREAM / "REQUIREMENTS.md"
    requirements.parent.mkdir(parents=True, exist_ok=True)
    checkboxes = "\n".join(f"- [x] **{req}**: covered by the plan" for req in PHASE_REQUIREMENTS)
    checkboxes += "\n- [ ] **LOAD-02**: unrelated requirement\n"
    traceability = "\n".join(f"| {req} | Phase 08 | Complete |" for req in PHASE_REQUIREMENTS)
    traceability += "\n| LOAD-02 | Phase 09 | Pending |\n"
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
            self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == "__main__":
    unittest.main()
