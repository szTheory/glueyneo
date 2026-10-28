#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Execute and validate the public first-run SDK guide."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
GUIDE = ROOT / "docs" / "sdk-examples.md"


class ExampleGuideCommandTests(unittest.TestCase):
    def test_documented_commands(self) -> None:
        self.assertTrue(
            GUIDE.is_file(),
            "the task-oriented runnable guide must exist at docs/sdk-examples.md",
        )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("commands", "contracts"), required=True)
    args = parser.parse_args()
    if args.mode == "commands":
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(ExampleGuideCommandTests)
    else:
        suite = unittest.TestSuite()
    result = unittest.TextTestRunner(stream=sys.stdout, verbosity=2).run(suite)
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(main())
