#!/usr/bin/env python3
"""Phase 10 DEL-08 report completeness and privacy regressions."""

from __future__ import annotations

import re
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[2]
REPORT = (ROOT / ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/"
          "10-downloaded-player-proof-and-libfuturo-handoff/10-DEL08-REPORT.md")
BINDING_MANIFEST_SHA256 = (
    "80a5bf2fe4706ecf2528bfdddcc8334f33f946c9da7fe78ee932272b53575e9f"
)
PHASE08_RECEIPT_SHA256 = (
    "16ca937169dd94fef6b483c2b7ab262abaf2231a5e560506d79d8fa84e66deed"
)
PHASE08_CORE_SHA256 = (
    "c066cf233756eee1ab5cfaea1f14a9a10acef2725f964eb2cc008264a009fb9b"
)
PHASE09_RECEIPT_SHA256 = (
    "6edfd1f5d162ff4a48cf0cfb04df6584e30c6f4c759b87d45106ec7adec01fe8",
    "38ead26be2e27af6d37bf535a742df10911cc865768129028cff21ae00adc0dc",
    "4edeac8e50d79a168e662f96fec770e619963d9b3a2713d480b39e8a23365a3c",
    "654e5634c5b20af5d0cabfaacf0f028b62e88485918c61b4a4059026306d1655",
    "59ae2f037acbdd58ff11e6146904c4e61a7560ce6261ba11f3dcb83de15e5624",
)
SETTLED_SOURCE = "ce73ed6d8a2506806e2fab0758ce29a7c95e7e7a"
EARLIER_CAMPAIGN = "af8ad9be1b3c02ad0750795ca8409b1bcd13bed2"


class Phase10ReportTests(unittest.TestCase):
    def setUp(self) -> None:
        self.text = REPORT.read_text(encoding="utf-8")

    def test_report_contains_required_evidence_classes_and_receipt_hashes(self) -> None:
        for label in (
                "public-fixture delivered-artifact route",
                "private commercial-scope evidence",
                "unverified"):
            self.assertIn(label, self.text)
        self.assertIn("v0.4.1-player.1", self.text)
        self.assertIn("v0.4.0-player.1", self.text)
        self.assertIn(PHASE08_RECEIPT_SHA256, self.text)
        for digest in PHASE09_RECEIPT_SHA256:
            self.assertIn(digest, self.text)

    def test_report_contains_no_absolute_paths_or_capture_files(self) -> None:
        forbidden = (
            r"/Users/", r"/home/", r"[A-Za-z]:[\\/]Users",
            r"\.png\b", r"\.wav\b", r"\.rastate\b", r"captures/",
        )
        for pattern in forbidden:
            self.assertIsNone(re.search(pattern, self.text), pattern)

    def test_report_cites_ignored_binding_manifest_sha256(self) -> None:
        self.assertIn(
            "local/qualification/phase10/private-evidence-binding.json", self.text)
        self.assertIn(BINDING_MANIFEST_SHA256, self.text)
        self.assertIn("ignored manifest", self.text)

    def test_report_states_unverified_outcomes(self) -> None:
        self.assertIn("`unavailable`", self.text)
        self.assertIn("not a pass", self.text)
        for fragment in (
                "_frontend_core_build_is_fresh",
                "GLOB mismatch!",
                "13 configure inputs",
                "experiments/owned_cpu/cpu.c",
                "15 object dependency edges",
                PHASE08_CORE_SHA256):
            self.assertIn(fragment, self.text)
        self.assertIn("No private commercial scope was re-run", self.text)
        self.assertIn("Linux x86_64 gameplay", self.text)
        self.assertIn("no Linux asset exists", self.text)

    def test_report_distinguishes_settled_source_from_earlier_campaign(self) -> None:
        settled = re.search(
            r"settled acceptance source is `" + re.escape(SETTLED_SOURCE) + r"`",
            self.text)
        self.assertIsNotNone(settled)
        self.assertEqual(self.text.count(EARLIER_CAMPAIGN), 1)
        window_start = self.text.index(EARLIER_CAMPAIGN) - 120
        window_end = self.text.index(EARLIER_CAMPAIGN) + 260
        window = self.text[max(0, window_start):window_end]
        self.assertIn("earlier campaign provenance", window)
        self.assertIn("never the binding", window)

    def test_report_records_source_archive_handoff_exclusion(self) -> None:
        self.assertIn("`v0.4.1-player.1` source archive excludes", self.text)
        self.assertIn("docs/libfuturo-handoff.md", self.text)
        self.assertIn("official v0.3 release source archive includes", self.text)
        self.assertIn("does not claim the prerelease", self.text)


if __name__ == "__main__":
    unittest.main()
