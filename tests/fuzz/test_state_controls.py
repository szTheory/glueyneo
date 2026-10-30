#!/usr/bin/env python3
"""Reporter-backed regression for the native YM IRQ bypass control."""

from __future__ import annotations

import json
import subprocess
import unittest
from pathlib import Path

from tests.fuzz import verify_state_controls


ROOT = Path(__file__).resolve().parents[2]
EXECUTABLE = ROOT / "build" / "sdk-debug" / "sdk_state_mutation"
EXPECTED_REJECTION = verify_state_controls.EXPECTED_NEGATIVE_ASSERTION


def sdk_result(*, outcome: str = "fail", cases: int = 1,
               assertions: int = 2) -> str:
    return "SDK_RESULT " + json.dumps({
        "schema_version": 1,
        "suite": "sdk-state",
        "outcome": outcome,
        "cases": cases,
        "assertions": assertions,
    })


def valid_negative_output(validator: str = "ym-irq-relation") -> str:
    return "\n".join((
        "# CASE sdk.state.hostile.negative-control-disable-" + validator,
        "# ASSERT sdk.state.hostile.precheck expected=1 observed=1",
        "SDK_STATE_NEGATIVE_CONTROL accepted_disabled_validator=" + validator,
        f"# ASSERT {EXPECTED_REJECTION} expected=3 observed=0",
        sdk_result(),
    ))


class StateControlTests(unittest.TestCase):
    def test_aggregate_uses_real_case_and_assertion_denominators(self) -> None:
        hostile = {"cases": 43, "assertions": 1041}
        controls = [
            {"cases": 1, "assertions": 7},
            {"cases": 1, "assertions": 7},
            {"cases": 1, "assertions": 10},
            {"cases": 1, "assertions": 10},
            {"cases": 1, "assertions": 10},
        ]
        self.assertEqual(
            verify_state_controls.aggregate_results(hostile, controls),
            {"outcome": "pass", "cases": 48, "assertions": 1085},
        )

    def test_sdk_result_rejects_missing_malformed_and_duplicate_records(self) -> None:
        for output in (
            "no result",
            "SDK_RESULT {not-json}",
            sdk_result() + "\n" + sdk_result(),
            "SDK_RESULT " + json.dumps({"schema_version": 1}),
        ):
            with self.subTest(output=output):
                result, error = verify_state_controls.parse_sdk_result(output)
                self.assertIsNone(result)
                self.assertTrue(error)

    def test_negative_control_requires_one_named_failure_and_matching_count(self) -> None:
        result, error = verify_state_controls.validate_negative_control(
            1, valid_negative_output(), "ym-irq-relation"
        )
        self.assertIsNone(error)
        self.assertEqual(result["assertions"], 2)

        multiple_failures = "\n".join((
            "# CASE sdk.state.hostile.negative-control-disable-ym-irq-relation",
            "# ASSERT sdk.state.hostile.precheck expected=1 observed=0",
            "SDK_STATE_NEGATIVE_CONTROL accepted_disabled_validator=ym-irq-relation",
            f"# ASSERT {EXPECTED_REJECTION} expected=3 observed=0",
            sdk_result(assertions=2),
        ))
        bad_count = valid_negative_output().replace(
            sdk_result(), sdk_result(assertions=3)
        )
        bad_case_count = valid_negative_output().replace(
            sdk_result(), sdk_result(cases=2)
        )
        for status, output in (
            (1, "SDK_STATE_NEGATIVE_CONTROL accepted_disabled_validator=ym-irq-relation"),
            (1, valid_negative_output().replace(sdk_result(), "SDK_RESULT {bad")),
            (1, multiple_failures),
            (1, bad_count),
            (1, bad_case_count),
            (1, valid_negative_output().replace(
                "# CASE sdk.state.hostile.negative-control-disable-ym-irq-relation\n", ""
            )),
            (1, valid_negative_output() + "\n# CASE unexpected.extra-case"),
            (0, valid_negative_output()),
            (-11, valid_negative_output()),
            (None, valid_negative_output()),
            (1, valid_negative_output() + "\nAddressSanitizer: error"),
        ):
            with self.subTest(status=status, output=output):
                rejected, error = verify_state_controls.validate_negative_control(
                    status, output, "ym-irq-relation"
                )
                self.assertIsNone(rejected)
                self.assertTrue(error)

    def test_ym_irq_relation_bypass_reaches_expected_acceptance(self) -> None:
        result = subprocess.run(
            [str(EXECUTABLE), "negative-control-ym-irq-relation"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
            timeout=60,
        )
        output = result.stdout + result.stderr
        self.assertEqual(result.returncode, 1, output)
        self.assertIn(
            "sdk.state.hostile.negative-control-ym-irq-relation-is-active "
            "expected=3 observed=3",
            output,
        )
        self.assertIn(
            "SDK_STATE_NEGATIVE_CONTROL "
            "accepted_disabled_validator=ym-irq-relation",
            output,
        )
        self.assertIn(
            "sdk.state.hostile.negative-control.expected-rejection "
            "expected=3 observed=0",
            output,
        )


if __name__ == "__main__":
    unittest.main()
