#!/usr/bin/env python3
"""Require the deliberately wrong MOVE PC-indexed family cycle expectation to fail exactly once."""

import re
import subprocess
import sys
import unittest
from unittest.mock import patch

MUTATION = "--mutate-family-move-pc-indexed"
EXACT = ("move_pc_indexed_to_displacement_wrong_cycle_expectation:"
         "FAIL: Expected 21 Was 22")
DENOMINATOR = "Unity denominator: expected=1 observed=1"


def self_test():
    class Controls(unittest.TestCase):
        def test_exact_single_failure_is_required(self):
            output = (f"test_families.c:639:{EXACT}\n"
                      "1 Tests 1 Failures 0 Ignored\n"
                      f"{DENOMINATOR}\n")
            child = subprocess.CompletedProcess([], 1, output, "")
            with patch.object(subprocess, "run", return_value=child):
                self.assertEqual(0, main(["wrapper", "binary"]))
            for broken in (output + "2 Tests 0 Failures 0 Ignored\n",
                           output + DENOMINATOR + "\n",
                           output.replace("Was 22", "Was 23"),
                           output.replace("move_pc_indexed_to_displacement",
                                          "not_move_pc_indexed_to_displacement"),
                           output.replace("1 Tests", "2 Tests"),
                           output.replace("0 Ignored", "1 Ignored"),
                           output.replace("expected=1 observed=1",
                                          "expected=1 observed=0"),
                           output + output):
                with self.subTest(broken=broken), patch.object(
                        subprocess, "run",
                        return_value=subprocess.CompletedProcess([], 1, broken, "")):
                    self.assertEqual(1, main(["wrapper", "binary"]))

        def test_unrelated_failures_crashes_timeouts_and_empty_pass_cannot_qualify(self):
            for code, output in ((-11, "crash"), (0, "PASS"),
                                 (1, "unrelated:FAIL:"),
                                 (1, "0 Tests 0 Failures 0 Ignored")):
                with self.subTest(code=code, output=output):
                    with patch.object(
                            subprocess, "run",
                            return_value=subprocess.CompletedProcess([], code, output, "")):
                        self.assertEqual(1, main(["wrapper", "binary"]))
            with patch.object(subprocess, "run",
                              side_effect=subprocess.TimeoutExpired("binary", 20)):
                self.assertEqual(1, main(["wrapper", "binary"]))

    suite = unittest.defaultTestLoader.loadTestsFromTestCase(Controls)
    return 0 if unittest.TextTestRunner().run(suite).wasSuccessful() else 1


def main(arguments: list[str]) -> int:
    if len(arguments) != 2:
        print("FAIL: usage: negative_families.py PATH_TO_OWNED_FAMILIES",
              file=sys.stderr)
        return 1
    try:
        child = subprocess.run(
            [arguments[-1], MUTATION],
            capture_output=True,
            text=True,
            errors="replace",
            timeout=20,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        print(f"FAIL: mutated family case did not finish normally: {error}",
              file=sys.stderr)
        return 1
    output = child.stdout + child.stderr
    if (child.returncode != 1 or
            len(re.findall(r"(?m)(?:^|:)" + re.escape(EXACT) + r"(?:\s*$|:)",
                           output)) != 1 or
            re.findall(r"(?m)^(\d+) Tests (\d+) Failures (\d+) Ignored\s*$",
                       output) != [("1", "1", "0")] or
            output.count(":FAIL:") != 1 or
            re.findall(r"(?m)^Unity denominator: expected=(\d+) observed=(\d+)\s*$",
                       output) != [("1", "1")]):
        print("FAIL: family mutation was not the one exact expected assertion",
              file=sys.stderr)
        print(output, file=sys.stderr)
        return 1
    print("PASS: wrong MOVE PC-indexed family cycle expectation produced one exact assertion")
    return 0


if __name__ == "__main__":
    raise SystemExit(self_test() if sys.argv[1:] == ["--self-test"] else main(sys.argv))
