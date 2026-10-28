#!/usr/bin/env python3
"""Protected delivery evidence contract and fail-closed receipt checks."""

from __future__ import annotations

from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
WORKFLOW = ROOT / ".github/workflows/release.yml"


def workflow_job(name: str) -> str:
    workflow = WORKFLOW.read_text(encoding="utf-8")
    match = re.search(rf"\n  {re.escape(name)}:\n", workflow)
    if match is None:
        raise AssertionError(f"release workflow is missing job {name}")
    following = re.search(r"\n  [a-z][\w-]*:\n", workflow[match.end():])
    end = match.end() + following.start() if following else len(workflow)
    return workflow[match.end():end]


class DeliveryWorkflowContractTests(unittest.TestCase):
    def test_downloaded_examples_are_preserved_as_per_platform_evidence(self) -> None:
        verify = workflow_job("verify-downloaded-release")
        self.assertIn("build/delivery-evidence/consumer-result.json", verify)
        self.assertIn("actions/upload-artifact@", verify)
        self.assertIn("delivery-evidence-${{ matrix.name }}-attempt-${{ github.run_attempt }}", verify)

    def test_build_and_consumers_use_the_selected_public_source(self) -> None:
        workflow = WORKFLOW.read_text(encoding="utf-8")
        for job in ("build-release", "verify-downloaded-release"):
            section = workflow_job(job)
            self.assertIn("ref: ${{ needs.release-control.outputs.commit }}", section)

    def test_consumer_job_is_read_only_and_has_no_publisher_secret(self) -> None:
        verify = workflow_job("verify-downloaded-release")
        self.assertIn("permissions:\n      contents: read", verify)
        self.assertNotIn("secrets.", verify)
        self.assertNotIn("RELEASE_APP_PRIVATE_KEY", verify)
        self.assertNotIn("permission-contents: write", verify)

    def test_public_history_scan_names_the_selected_source_revision(self) -> None:
        verify = workflow_job("verify-downloaded-release")
        self.assertIn('--history-revision "$RELEASE_COMMIT"', verify)


if __name__ == "__main__":
    if sys.argv[1:] != ["--mode", "unit"]:
        raise SystemExit("usage: test_delivery_contract.py --mode unit")
    unittest.main(argv=[sys.argv[0]], verbosity=2)
