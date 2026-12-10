#!/usr/bin/env python3
"""Run the hostile state matrix and prove each nested validator control."""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path


SANITIZER_MARKERS = (
    "AddressSanitizer", "UndefinedBehaviorSanitizer", "ThreadSanitizer",
    "runtime error:", "Sanitizer: ",
)
RESULT = re.compile(r"(?m)^SDK_RESULT(?:[ \t]+(.*))?$")
ASSERTION = re.compile(
    r"^# ASSERT ([A-Za-z0-9_.-]+) expected=(-?[0-9]+) observed=(-?[0-9]+)$"
)
RECIPE_CASE = re.compile(r"(?m)^# CASE (state\.[A-Za-z0-9_.-]+)$")
EXPECTED_NEGATIVE_ASSERTION = "sdk.state.hostile.negative-control.expected-rejection"


def run(executable: str, suite: str) -> tuple[int | None, str]:
    try:
        result = subprocess.run(
            [executable, suite], capture_output=True, text=True,
            errors="replace", timeout=60, check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        return None, f"could not run {suite}: {error}"
    return result.returncode, result.stdout + result.stderr


def parse_sdk_result(output: str) -> tuple[dict | None, str | None]:
    """Parse one well-formed SDK result with the current result schema."""
    matches = RESULT.findall(output)
    if len(matches) != 1:
        return None, "expected exactly one SDK_RESULT line"
    try:
        result = json.loads(matches[0])
    except json.JSONDecodeError as error:
        return None, f"malformed SDK_RESULT JSON: {error}"
    if not isinstance(result, dict):
        return None, "SDK_RESULT must be a JSON object"
    if (type(result.get("schema_version")) is not int or
            result["schema_version"] != 1 or result.get("suite") != "sdk-state"):
        return None, "SDK_RESULT has an unsupported schema or suite"
    outcome = result.get("outcome")
    if not isinstance(outcome, str) or outcome not in {
        "pass", "fail", "skipped", "unsupported", "unknown",
    }:
        return None, "SDK_RESULT has an invalid outcome"
    for field in ("cases", "assertions"):
        value = result.get(field)
        if type(value) is not int or value < 0:
            return None, f"SDK_RESULT has an invalid {field} count"
    return result, None


def validate_assertion_count(output: str, result: dict) -> str | None:
    """Require the emitted assertion records to match the runner's denominator."""
    lines = [line for line in output.splitlines() if line.startswith("# ASSERT")]
    parsed = [ASSERTION.fullmatch(line) for line in lines]
    if any(match is None for match in parsed):
        return "output contains a malformed SDK assertion record"
    if len(parsed) != result["assertions"]:
        return (f"SDK_RESULT assertion count {result['assertions']} does not match "
                f"{len(parsed)} emitted assertions")
    return None


def validate_hostile_result(status: int | None, output: str) -> tuple[dict | None, str | None]:
    if status != 0:
        return None, "hostile state matrix exited unsuccessfully or did not complete"
    if any(marker in output for marker in SANITIZER_MARKERS):
        return None, "hostile state matrix emitted a sanitizer diagnostic"
    result, error = parse_sdk_result(output)
    if error:
        return None, error
    assert result is not None
    if result["outcome"] != "pass" or result["cases"] <= 0 or result["assertions"] <= 0:
        return None, "hostile matrix has zero cases/assertions or did not pass"
    case_lines = [line for line in output.splitlines() if line.startswith("# CASE ")]
    if len(case_lines) != result["cases"]:
        return None, (f"SDK_RESULT case count {result['cases']} does not match "
                      f"{len(case_lines)} emitted cases")
    error = validate_assertion_count(output, result)
    if error:
        return None, error
    return result, None


def validate_negative_control(
    status: int | None, output: str, validator: str,
) -> tuple[dict | None, str | None]:
    if status != 1:
        return None, f"{validator} control exited unsuccessfully or did not complete"
    if any(marker in output for marker in SANITIZER_MARKERS):
        return None, f"{validator} control emitted a sanitizer diagnostic"
    marker = f"SDK_STATE_NEGATIVE_CONTROL accepted_disabled_validator={validator}"
    if output.splitlines().count(marker) != 1:
        return None, f"{validator} control did not emit its unique disabled-validator marker"
    result, error = parse_sdk_result(output)
    if error:
        return None, error
    assert result is not None
    if result["outcome"] != "fail" or result["cases"] != 1:
        return None, f"{validator} control did not report one expected failing case"
    case_lines = [line for line in output.splitlines() if line.startswith("# CASE ")]
    if len(case_lines) != result["cases"]:
        return None, f"{validator} control case count does not match emitted cases"
    case_lines = [line for line in output.splitlines() if line.startswith("# CASE ")]
    if len(case_lines) != result["cases"]:
        return None, (f"SDK_RESULT case count {result['cases']} does not match "
                      f"{len(case_lines)} emitted cases")
    error = validate_assertion_count(output, result)
    if error:
        return None, error
    assertion_lines = [line for line in output.splitlines() if line.startswith("# ASSERT")]
    assertions = [ASSERTION.fullmatch(line) for line in assertion_lines]
    failures = [match for match in assertions if match and match.group(2) != match.group(3)]
    if (len(failures) != 1 or failures[0].group(1) != EXPECTED_NEGATIVE_ASSERTION or
            failures[0].group(2) != "3" or failures[0].group(3) != "0"):
        return None, f"{validator} control did not have exactly its named expected rejection"
    return result, None


def aggregate_results(hostile: dict, negative_controls: list[dict]) -> dict:
    return {
        "outcome": "pass",
        "cases": hostile["cases"] + sum(result["cases"] for result in negative_controls),
        "assertions": hostile["assertions"] + sum(
            result["assertions"] for result in negative_controls
        ),
    }


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: verify_state_controls.py <sdk_state_mutation>",
              file=sys.stderr)
        return 2
    executable = sys.argv[1]
    status, output = run(executable, "hostile")
    result, error = validate_hostile_result(status, output)
    if error:
        print(f"FAIL: hostile state matrix: {error}", file=sys.stderr)
        print(output, file=sys.stderr)
        return 1
    corpus_path = Path(__file__).resolve().parents[2] / "tests" / "fuzz" / \
        "state_regressions.json"
    try:
        corpus = json.loads(corpus_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        print(f"FAIL: cannot load synthetic state corpus: {error}",
              file=sys.stderr)
        return 1
    expected_recipes = {recipe["id"] for recipe in corpus.get("recipes", [])}
    observed_recipes = set(RECIPE_CASE.findall(output))
    if (len(expected_recipes) < 20 or expected_recipes != observed_recipes or
            len(RECIPE_CASE.findall(output)) != len(expected_recipes)):
        print("FAIL: emitted mutation cases do not match the registered corpus",
              file=sys.stderr)
        print(f"expected={sorted(expected_recipes)}", file=sys.stderr)
        print(f"observed={sorted(observed_recipes)}", file=sys.stderr)
        return 1

    validators = (
        "z80", "ym", "ym-irq-relation", "ym-timer-relation",
        "ym-busy-relation",
    )
    negative_results = []
    for validator in validators:
        suite = f"negative-control-{validator}"
        status, output = run(executable, suite)
        control_result, error = validate_negative_control(status, output, validator)
        if error:
            print(f"FAIL: {validator} validator negative control: {error}",
                  file=sys.stderr)
            print(output, file=sys.stderr)
            return 1
        assert control_result is not None
        negative_results.append(control_result)
    print("PASS: hostile matrix plus five validator disabled controls")
    print("STATE_HOSTILE_RESULT " + json.dumps(
        aggregate_results(result, negative_results), sort_keys=True
    ))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
