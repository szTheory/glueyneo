#!/usr/bin/env python3
"""Contract regression for the pinned libfuturo provider handoff."""

from __future__ import annotations

import os
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

import private_paths  # noqa: E402

HANDOFF = ROOT / "docs/libfuturo-handoff.md"
INTEGRATION = ROOT / "docs/libfuturo-integration.md"
README = ROOT / "README.md"
TESTING = ROOT / "docs/testing.md"
PIN = "3986194fecd41c8e45f7cf0e6d9f2b618898d567"
LF_SYMBOLS = (
    "lf_get_profile", "lf_get_capability", "lf_get_snapshot_size",
    "lf_capture_snapshot", "lf_restore_snapshot", "lf_create", "lf_destroy",
    "lf_set_input", "lf_load", "lf_advance", "lf_copy_media", "lf_import_media",
)
REQUIRED_EXTENSIONS = (
    "BIOS slot", "multi-region", "input ports", "cadence", "save topology",
    "XRGB8888", "error detail", "lifecycle",
)
CADENCE_AND_LIMITS = (
    "15625/264", "12000000", "202752", "320x224", "48000", "812", "65536",
)
FORBIDDEN_URL_FORMS = ("http://", "https://", "git@", "ssh://", "git://")


class LibfuturoHandoffTests(unittest.TestCase):
    def setUp(self) -> None:
        self.text = HANDOFF.read_text(encoding="utf-8")
        self.integration = INTEGRATION.read_text(encoding="utf-8")

    def test_pins_exact_libfuturo_revision(self) -> None:
        self.assertIn(PIN, self.text)
        self.assertIn(f"libfuturo@{PIN}:", self.text)
        self.assertIn("include/libfuturo/libfuturo.h", self.text)

    def test_maps_all_twelve_lf_symbols(self) -> None:
        for symbol in LF_SYMBOLS:
            with self.subTest(symbol=symbol):
                self.assertIn(symbol, self.text)

    def test_names_all_required_extensions(self) -> None:
        lowered = self.text.lower()
        for label in REQUIRED_EXTENSIONS:
            with self.subTest(label=label):
                self.assertIn(label.lower(), lowered)

    def test_records_mvs_cadence_and_limits(self) -> None:
        for value in CADENCE_AND_LIMITS:
            with self.subTest(value=value):
                self.assertIn(value, self.text)
        self.assertIn("96-byte header", self.text)

    def test_records_sram_modes_and_gnsv_lifecycle(self) -> None:
        self.assertIn("block_sram_overwrite=false", self.text)
        self.assertIn("block_sram_overwrite=true", self.text)
        lowered = self.text.lower()
        self.assertIn("historical sram", lowered)
        self.assertIn("preserve-current sram", lowered)
        self.assertIn("GNSV", self.text)
        self.assertIn("gn_mvs_save_export_v1", self.text)
        self.assertIn("gn_mvs_save_ack_v1", self.text)
        self.assertIn("receipt", self.text.lower())
        self.assertIn("unconsumed", self.text.lower())

    def test_has_no_private_repository_url(self) -> None:
        for form in FORBIDDEN_URL_FORMS:
            with self.subTest(form=form):
                self.assertNotIn(form, self.text)

    def test_handoff_has_no_private_paths(self) -> None:
        private_paths.scan_public(self.text, (ROOT,))
        with self.assertRaises(private_paths.PrivatePathError):
            private_paths.scan_public("owner path " + str(ROOT) + "/private.zip",
                                      (ROOT,))

    def test_readme_and_testing_link_handoff(self) -> None:
        self.assertIn("libfuturo-handoff", README.read_text(encoding="utf-8"))
        self.assertIn("libfuturo-handoff", TESTING.read_text(encoding="utf-8"))

    def test_handoff_and_testing_point_to_the_integration_guide(self) -> None:
        self.assertIn("libfuturo-integration.md", self.text)
        self.assertIn("libfuturo-integration.md", TESTING.read_text(encoding="utf-8"))

    def test_integration_guide_has_no_private_url_or_path(self) -> None:
        for form in FORBIDDEN_URL_FORMS:
            with self.subTest(form=form):
                self.assertNotIn(form, self.integration)
        private_paths.scan_public(self.integration, (ROOT,))

    def test_optional_libfuturo_checkout_matches_pin(self) -> None:
        root = os.environ.get("LIBFUTURO_ROOT")
        if not root:
            self.skipTest("LIBFUTURO_ROOT is not set")
        head = subprocess.run(
            ["git", "-C", root, "rev-parse", "HEAD"],
            check=True, capture_output=True, text=True,
        ).stdout.strip()
        self.assertEqual(head, PIN)
        status = subprocess.run(
            ["git", "-C", root, "status", "--short"],
            check=True, capture_output=True, text=True,
        ).stdout
        self.assertEqual(status.strip(), "")


if __name__ == "__main__":
    unittest.main()
