#!/usr/bin/env python3
"""Fail-closed registration and measurement checks for the recurring save suite."""

from __future__ import annotations

import importlib.util
from pathlib import Path
import sys
import unittest


ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("verify_sdk", ROOT / "tools/verify_sdk.py")
assert SPEC is not None and SPEC.loader is not None
VERIFY = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = VERIFY
SPEC.loader.exec_module(VERIFY)


class SaveRegistrationTests(unittest.TestCase):
    def test_save_suite_exposes_fail_closed_case_and_measurement_contract(self) -> None:
        required = (
            "SAVE_NATIVE_REQUIRED_CASES",
            "SAVE_DARWIN_REQUIRED_CASES",
            "validate_save_ctest_output",
            "suite_save",
        )
        missing = [name for name in required if not hasattr(VERIFY, name)]
        self.assertEqual(missing, [], f"save suite is missing required contract: {missing}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
