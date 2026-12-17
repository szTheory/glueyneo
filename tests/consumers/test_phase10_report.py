#!/usr/bin/env python3
"""Phase 10 report completeness and privacy regressions."""

from __future__ import annotations

import re
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[2]
PHASE_DIR = (ROOT / ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/"
             "10-downloaded-player-proof-and-libfuturo-handoff")
REPORT = PHASE_DIR / "10-DEL08-REPORT.md"
PHASE_REPORT = ROOT / "10-PHASE-REPORT.md"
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
LIBFUTURO_PIN = "3986194fecd41c8e45f7cf0e6d9f2b618898d567"
FORBIDDEN_PATTERNS = (
    r"/Users/", r"/home/", r"[A-Za-z]:[\\/]Users",
    r"\.png\b", r"\.wav\b", r"\.rastate\b", r"captures/",
    r"local/qualification/", r"private-evidence-binding\.json",
)


class Phase10ReportTests(unittest.TestCase):
    def setUp(self) -> None:
        if not REPORT.is_file():
            self.skipTest("planning tree is not in the public checkout")
        self.text = REPORT.read_text(encoding="utf-8")
        self.phase_text = PHASE_REPORT.read_text(encoding="utf-8")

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
        for text in (self.text, self.phase_text):
            for pattern in FORBIDDEN_PATTERNS:
                self.assertIsNone(re.search(pattern, text), pattern)

    def test_report_cites_ignored_binding_manifest_sha256(self) -> None:
        self.assertIn(BINDING_MANIFEST_SHA256, self.text)
        self.assertIn("ignored private-evidence", self.text)
        self.assertIn("binding manifest", self.text)
        self.assertNotIn("local/qualification/", self.text)
        self.assertNotIn("private-evidence-binding.json", self.text)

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
        for fragment in (
                "DEL-08", "HOST-01", "v0.4.1-player.1", LIBFUTURO_PIN,
                "macOS arm64 only", "No Linux gameplay",
                "No commercial-media re-run", "No libfuturo adapter implementation",
                "No stable package publication"):
            self.assertIn(fragment, self.phase_text)
        self.assertIn("unavailable", self.phase_text)
        self.assertIn("_frontend_core_build_is_fresh", self.phase_text)

    def test_report_distinguishes_settled_source_from_earlier_campaign(self) -> None:
        for text in (self.text, self.phase_text):
            settled = re.search(
                r"settled acceptance source is `" + re.escape(SETTLED_SOURCE) + r"`",
                text)
            self.assertIsNotNone(settled)
            self.assertEqual(text.count(EARLIER_CAMPAIGN), 1)
            window_start = text.index(EARLIER_CAMPAIGN) - 120
            window_end = text.index(EARLIER_CAMPAIGN) + 260
            window = text[max(0, window_start):window_end]
            self.assertIn("earlier campaign provenance", window)
            self.assertIn("never the binding", window)

    def test_report_records_source_archive_handoff_exclusion(self) -> None:
        for text in (self.text, self.phase_text):
            self.assertIn("`v0.4.1-player.1` source archive excludes", text)
            self.assertIn("docs/libfuturo-handoff.md", text)
            self.assertIn("official v0.3 release source archive includes", text)
            self.assertIn("does not claim the prerelease", text)


if __name__ == "__main__":
    unittest.main()
