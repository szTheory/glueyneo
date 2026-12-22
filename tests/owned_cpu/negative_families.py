#!/usr/bin/env python3
"""Require each deliberately wrong measured-family cycle expectation to fail exactly once."""

import re
import subprocess
import sys
import unittest
from unittest.mock import patch

# One row per named mutation control: the CLI mode, the exact single assertion
# that must fail, and the human description used in the pass line.
MUTATIONS = (
    ("--mutate-family-move-pc-indexed",
     "move_pc_indexed_to_displacement_wrong_cycle_expectation:"
     "FAIL: Expected 21 Was 22",
     "wrong MOVE PC-indexed family cycle expectation"),
    ("--mutate-family-test-byte",
     "tst_byte_data_alterable_memory_wrong_postincrement_cycle_expectation:"
     "FAIL: Expected 9 Was 8",
     "wrong TST.B postincrement family cycle expectation"),
    ("--mutate-family-clear-byte",
     "clr_byte_data_alterable_memory_wrong_postincrement_cycle_expectation:"
     "FAIL: Expected 13 Was 12",
     "wrong CLR.B postincrement family cycle expectation"),
    ("--mutate-family-bit-static",
     "static_bit_to_data_register_wrong_bchg_cycle_expectation:"
     "FAIL: Expected 13 Was 12",
     "wrong static BCHG family cycle expectation"),
    ("--mutate-family-move-word-an-memory",
     "move_word_address_register_to_memory_wrong_absolute_long_cycle_expectation:"
     "FAIL: Expected 17 Was 16",
     "wrong MOVE.W An absolute-long family cycle expectation"),
)
DENOMINATOR = "Unity denominator: expected=1 observed=1"


def exact_pattern(exact: str) -> re.Pattern[str]:
    return re.compile(r"(?m)(?:^|:)" + re.escape(exact) + r"(?:\s*$|:)")


def single_failure_output(exact: str) -> str:
    return (f"test_families.c:639:{exact}\n"
            "1 Tests 1 Failures 0 Ignored\n"
            f"{DENOMINATOR}\n")


def mode_aware_run(override: dict[str, str] | None = None, code: int = 1):
    """Fake ``subprocess.run`` returning one mutation's own output per mode."""
    exact_by_mode = {mode: exact for mode, exact, _ in MUTATIONS}

    def run(command, **_kwargs):
        mode = command[-1]
        output = (override or {}).get(mode, single_failure_output(exact_by_mode[mode]))
        return subprocess.CompletedProcess([], code, output, "")

    return run


def self_test():
    class Controls(unittest.TestCase):
        def test_exact_single_failure_is_required(self):
            with patch.object(subprocess, "run", side_effect=mode_aware_run()):
                self.assertEqual(0, main(["wrapper", "binary"]))
            for mode, exact, _description in MUTATIONS:
                good = single_failure_output(exact)
                for broken in (good + "2 Tests 0 Failures 0 Ignored\n",
                               good + DENOMINATOR + "\n",
                               good.replace("Expected 9", "Expected 10")
                                   .replace("Expected 21", "Expected 22")
                                   .replace("Expected 13", "Expected 14")
                                   .replace("Expected 17", "Expected 18"),
                               good.replace("tst_byte_data_alterable_memory",
                                            "not_tst_byte_data_alterable_memory")
                                   .replace("move_pc_indexed_to_displacement",
                                            "not_move_pc_indexed_to_displacement")
                                   .replace("clr_byte_data_alterable_memory",
                                            "not_clr_byte_data_alterable_memory")
                                   .replace("static_bit_to_data_register",
                                            "not_static_bit_to_data_register")
                                   .replace("move_word_address_register_to_memory",
                                            "not_move_word_address_register_to_memory"),
                               good.replace("1 Tests", "2 Tests"),
                               good.replace("0 Ignored", "1 Ignored"),
                               good.replace("expected=1 observed=1",
                                            "expected=1 observed=0"),
                               good + good):
                    with self.subTest(mode=mode, broken=broken), patch.object(
                            subprocess, "run",
                            side_effect=mode_aware_run({mode: broken})):
                        self.assertEqual(1, main(["wrapper", "binary"]))

        def test_unrelated_failures_crashes_timeouts_and_empty_pass_cannot_qualify(self):
            for code, output in ((-11, "crash"), (0, "PASS"),
                                 (1, "unrelated:FAIL:"),
                                 (1, "0 Tests 0 Failures 0 Ignored")):
                with self.subTest(code=code, output=output):
                    with patch.object(
                            subprocess, "run",
                            side_effect=mode_aware_run(
                                {mode: output for mode, _e, _d in MUTATIONS},
                                code=code)):
                        self.assertEqual(1, main(["wrapper", "binary"]))
            with patch.object(subprocess, "run",
                              side_effect=subprocess.TimeoutExpired("binary", 20)):
                self.assertEqual(1, main(["wrapper", "binary"]))

    suite = unittest.defaultTestLoader.loadTestsFromTestCase(Controls)
    return 0 if unittest.TextTestRunner().run(suite).wasSuccessful() else 1


def check_mutation(executable: str, mode: str, exact: str, description: str) -> int:
    try:
        child = subprocess.run(
            [executable, mode],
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
            len(exact_pattern(exact).findall(output)) != 1 or
            re.findall(r"(?m)^(\d+) Tests (\d+) Failures (\d+) Ignored\s*$",
                       output) != [("1", "1", "0")] or
            output.count(":FAIL:") != 1 or
            re.findall(r"(?m)^Unity denominator: expected=(\d+) observed=(\d+)\s*$",
                       output) != [("1", "1")]):
        print(f"FAIL: family mutation was not the one exact expected assertion: {description}",
              file=sys.stderr)
        print(output, file=sys.stderr)
        return 1
    print(f"PASS: {description} produced one exact assertion")
    return 0


def main(arguments: list[str]) -> int:
    if len(arguments) != 2:
        print("FAIL: usage: negative_families.py PATH_TO_OWNED_FAMILIES",
              file=sys.stderr)
        return 1
    executable = arguments[-1]
    failed = 0
    for mode, exact, description in MUTATIONS:
        failed |= check_mutation(executable, mode, exact, description)
    return failed


if __name__ == "__main__":
    raise SystemExit(self_test() if sys.argv[1:] == ["--self-test"] else main(sys.argv))
