#!/usr/bin/env python3
"""Fail-closed controls for CI path classification and required aggregation."""

from __future__ import annotations

import io
import sys
import tempfile
import json
import inspect
import os
import re
import subprocess
import unittest
from contextlib import redirect_stderr
from copy import deepcopy
from pathlib import Path
from unittest import TestCase, mock

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "workflow"))
import ci_policy as policy  # noqa: E402
sys.path.insert(0, str(ROOT / "tools"))
import sdk_evidence as evidence  # noqa: E402
import verify_sdk  # noqa: E402
sys.path.insert(0, str(ROOT / "tests" / "consumers"))
import test_example_docs as example_docs  # noqa: E402


DOCS_CONTRACTS_TIMEOUT_SECONDS = 120
DOCS_CONTRACTS_EXPECTED_TESTS = 9
_REAL_SUBPROCESS_RUN = subprocess.run


class ExampleRoutingTests(TestCase):
    def test_phase08_archive_sources_route_and_enter_current_sdk_identity(self):
        phase_sources = set(verify_sdk.FRONTEND_PHASE_SOURCE_FILES)
        for path in sorted(phase_sources):
            expected_jobs = ({policy.DOCS_JOB} if path in {"README.md", "LICENSE"}
                             or path.startswith("docs/")
                             else set(policy.REQUIRED_JOBS))
            with self.subTest(path=path):
                self.assertEqual(policy.classify_paths([path]), expected_jobs)

        host_archive_sources = {"src/host/mvs_archive.c", "src/host/mvs_archive.h"}
        self.assertTrue(host_archive_sources <= set(evidence.MVS_IMPORTER_SOURCE_FILES))
        self.assertTrue(host_archive_sources <= set(evidence.RELEVANT_FILES))
        self.assertEqual(policy.classify_paths([
            "src/host/mvs_archive.c", "docs/first-play.md"]), set(policy.REQUIRED_JOBS))

    def test_example_helper_change_routes_runtime(self):
        runtime_paths = (
            "CMakeLists.txt",
            "examples/continuation.c",
            "examples/persistence.c",
            "examples/persistence_host.c",
            "examples/persistence_host.h",
            "tests/fixture/public_persistence_guest.c",
            "tests/consumers/test_example_docs.py",
            "tests/consumers/test_continuation_install.py",
            "tests/consumers/test_persistence_install.py",
            "tests/consumers/test_release_consumer.py",
            "tests/consumers/test_check_package.py",
            "tools/release_manifest.py",
            "tools/release_state.py",
            "tools/sdk_evidence.py",
            "tools/verify_sdk.py",
            "tools/workflow/ci_policy.py",
        )
        for path in runtime_paths:
            with self.subTest(path=path):
                self.assertEqual(policy.classify_paths([path]), set(policy.REQUIRED_JOBS))
        self.assertEqual(policy.classify_paths(["docs/sdk-examples.md"]), {policy.DOCS_JOB})
        self.assertEqual(policy.classify_paths(["docs/new-helper.py"]), set(policy.REQUIRED_JOBS))
        expected_sources = set(runtime_paths) | {
            "docs/sdk-examples.md", "docs/native-state.md", "docs/native-save.md",
            "docs/testing.md", "docs/frontend-continuation.md", "docs/releasing.md",
            "docs/ownership-and-errors.md", "tests/fixture/public_save_guest.c",
        }
        self.assertTrue(expected_sources <= set(evidence.RELEVANT_FILES))

    def test_exact_example_inventory(self):
        expected = {
            "sdk_example_continuation_static",
            "sdk_example_continuation_shared",
            "sdk_example_persistence_static",
            "sdk_example_persistence_shared",
            "sdk_example_persistence_faults",
        }
        self.assertEqual(verify_sdk.EXAMPLE_CTEST_CASES, expected)
        self.assertEqual(verify_sdk.validate_example_inventory(len(expected), sorted(expected)), len(expected))
        missing = sorted(expected - {"sdk_example_persistence_faults"})
        duplicate = sorted(expected) + ["sdk_example_persistence_static"]
        for denominator, names in (
            (len(missing), missing),
            (len(duplicate), duplicate),
            (0, []),
        ):
            with self.subTest(denominator=denominator, names=names), self.assertRaises(
                    verify_sdk.VerificationError):
                verify_sdk.validate_example_inventory(denominator, names)

    def test_exact_docs_inventory(self):
        expected = {
            "sdk_package_docs_static",
            "sdk_package_docs_shared",
            "sdk_package_docs_readme",
            "sdk_example_docs",
            "sdk_example_docs_contracts",
        }
        self.assertEqual(verify_sdk.PACKAGE_CASES["docs"], expected)
        cmake = (ROOT / "CMakeLists.txt").read_text(encoding="utf-8")
        self.assertEqual(cmake.count("add_test(NAME sdk_example_docs_contracts"), 1)
        start = cmake.index("add_test(NAME sdk_example_docs_contracts")
        end = cmake.index("\n  add_test", start)
        registration = cmake[start:end]
        self.assertIn("${Python3_EXECUTABLE}", registration)
        self.assertIn("tests/consumers/test_example_docs.py", registration)
        self.assertRegex(registration, r"--mode\s+contracts")
        self.assertIn(
            'set_tests_properties(sdk_example_docs_contracts\n'
            '    PROPERTIES LABELS "sdk-package-docs" TIMEOUT 120)',
            cmake,
        )


def _save_matrix_identity(document: str) -> str:
    rows = [line for line in document.splitlines()
            if line.startswith("| Save source SHA-256 `")]
    if len(rows) != 1:
        raise AssertionError("native-save matrix must contain one measured source row")
    return rows[0].split("|", 2)[1].split("`", 2)[1]


def _replace_save_matrix_identity(document: str, identity: str) -> str:
    if not re.fullmatch(r"[0-9a-f]{64}", identity):
        raise AssertionError("save matrix identity must be a lowercase SHA-256")
    lines = document.splitlines()
    rows = [index for index, line in enumerate(lines)
            if line.startswith("| Save source SHA-256 `")]
    if len(rows) != 1:
        raise AssertionError("native-save matrix must contain one measured source row")
    index = rows[0]
    start = lines[index].index("Save source SHA-256 `") + len("Save source SHA-256 `")
    end = lines[index].index("`", start)
    lines[index] = lines[index][:start] + identity + lines[index][end:]
    return "\n".join(lines) + "\n"


_CONTRACT_CLI_FIXTURE_RUNNER = r"""
import importlib.util
import json
from pathlib import Path
import sys

script = Path(sys.argv[1]).resolve()
documents_path = Path(sys.argv[2]).resolve()
sys.path.insert(0, str(script.parent))
spec = importlib.util.spec_from_file_location("isolated_example_docs", script)
if spec is None or spec.loader is None:
    raise SystemExit("could not load the documentation contracts CLI")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
documents = json.loads(documents_path.read_text(encoding="utf-8"))
module.read_contract_documents = lambda: documents
sys.argv = [str(script), "--mode", "contracts"]
raise SystemExit(module.main())
"""


def _run_contract_cli_fixture(documents: dict[str, str]) -> subprocess.CompletedProcess[str]:
    with tempfile.TemporaryDirectory(prefix="ci-docs-contracts-fixture-") as temporary:
        fixture = Path(temporary) / "documents.json"
        fixture.write_text(json.dumps(documents), encoding="utf-8")
        script = ROOT / "tests" / "consumers" / "test_example_docs.py"
        return _REAL_SUBPROCESS_RUN(
            [sys.executable, "-B", "-c", _CONTRACT_CLI_FIXTURE_RUNNER,
             str(script), str(fixture)],
            cwd=temporary, text=True, stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, timeout=60, check=False,
        )


def _preserve_contract_output(output: str) -> bool:
    try:
        verify_sdk.preserve_output("ci-policy-docs-contracts", output)
    except OSError:
        return False
    return True


def run_docs_contract_handoff() -> int:
    """Run the real guide contract CLI as a bounded required CI-policy child."""
    command = [sys.executable, str(ROOT / "tests/consumers/test_example_docs.py"),
               "--mode", "contracts"]
    try:
        result = subprocess.run(
            command, cwd=ROOT, text=True, stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, timeout=DOCS_CONTRACTS_TIMEOUT_SECONDS,
            check=False,
        )
    except subprocess.TimeoutExpired as error:
        output = error.stdout or ""
        if isinstance(output, bytes):
            output = output.decode("utf-8", errors="replace")
        preserved = _preserve_contract_output(output)
        diagnostic = verify_sdk.redacted_failure_diagnostic(output, limit=1024)
        preservation = "" if preserved else "; raw failure output could not be preserved locally"
        raise ValueError(
            f"documentation contracts timed out after {DOCS_CONTRACTS_TIMEOUT_SECONDS}s{preservation}: {diagnostic}"
        ) from None
    except OSError:
        raise ValueError("documentation contracts child could not start") from None

    output = result.stdout or ""
    if result.returncode != 0:
        preserved = _preserve_contract_output(output)
        diagnostic = verify_sdk.redacted_failure_diagnostic(output, limit=1024)
        preservation = "" if preserved else "; raw failure output could not be preserved locally"
        raise ValueError(
            f"documentation contracts failed (returncode={result.returncode}){preservation}: {diagnostic}"
        )
    match = re.search(r"(?m)^Ran ([1-9][0-9]*) tests? in ", output)
    if match is None:
        preserved = _preserve_contract_output(output)
        preservation = "" if preserved else "; child output could not be preserved locally"
        raise ValueError(f"documentation contracts child reported no executed tests{preservation}")
    count = int(match.group(1))
    if count != DOCS_CONTRACTS_EXPECTED_TESTS:
        _preserve_contract_output(output)
        raise ValueError(
            f"documentation contracts expected {DOCS_CONTRACTS_EXPECTED_TESTS} tests; got {count}"
        )
    return count


class DocumentationContractHandoffTests(TestCase):
    def test_save_matrix_stale_digest_fails_real_cli_and_policy_handoff(self):
        documents = deepcopy(example_docs.read_contract_documents())
        native_save = documents["docs/native-save.md"]
        measured_row = next(line for line in native_save.splitlines()
                            if "save_source_identity_sha256" in line)
        boundary_rows = [line for line in native_save.splitlines()
                         if "Non-Darwin host commit protocol" in line or
                         "Physical power-loss recovery" in line]
        final_identity = verify_sdk.save_source_identity(ROOT)

        positive = deepcopy(documents)
        positive["docs/native-save.md"] = _replace_save_matrix_identity(
            native_save, final_identity)
        self.assertGreater(example_docs.validate_evidence_matrices(positive), 0)
        positive_save = positive["docs/native-save.md"]
        self.assertIn(measured_row, positive_save.splitlines())
        self.assertEqual(boundary_rows, [line for line in positive_save.splitlines()
                                         if "Non-Darwin host commit protocol" in line or
                                         "Physical power-loss recovery" in line])

        stale = deepcopy(positive)
        stale["docs/native-save.md"] = _replace_save_matrix_identity(
            positive_save, "0" * 64)
        self.assertNotEqual(_save_matrix_identity(stale["docs/native-save.md"]), final_identity)
        with self.assertRaisesRegex(example_docs.CheckError,
                                    "native persistence matrix lost its measured host"):
            example_docs.validate_evidence_matrices(stale)

        child = _run_contract_cli_fixture(stale)
        self.assertNotEqual(child.returncode, 0,
                            "stale matrix must fail through the contracts CLI")
        self.assertIn("native persistence matrix lost its measured host", child.stdout)
        expected_command = [sys.executable, str(ROOT / "tests/consumers/test_example_docs.py"),
                            "--mode", "contracts"]
        with mock.patch.object(subprocess, "run", return_value=child) as run_child, \
                mock.patch.object(verify_sdk, "preserve_output") as preserve:
            with self.assertRaisesRegex(ValueError, "documentation contracts failed") as caught:
                run_docs_contract_handoff()
        self.assertEqual(run_child.call_args.args[0], expected_command)
        self.assertEqual(run_child.call_args.kwargs["cwd"], ROOT)
        self.assertEqual(run_child.call_args.kwargs["timeout"], DOCS_CONTRACTS_TIMEOUT_SECONDS)
        self.assertEqual(run_child.call_args.kwargs["check"], False)
        self.assertNotIn(str(ROOT), str(caught.exception))
        self.assertLessEqual(len(str(caught.exception)), 1200)
        preserve.assert_called_once_with("ci-policy-docs-contracts", child.stdout)

    def test_handoff_checks_positive_test_count_and_bounds_failure_output(self):
        command = [sys.executable, str(ROOT / "tests/consumers/test_example_docs.py"),
                   "--mode", "contracts"]
        passed = subprocess.CompletedProcess(command, 0, "Ran 9 tests in 0.1s\n\nOK\n", "")
        with mock.patch.object(subprocess, "run", return_value=passed) as run_child:
            self.assertEqual(run_docs_contract_handoff(), 9)
        self.assertEqual(run_child.call_args.args[0], command)
        self.assertEqual(run_child.call_args.kwargs, {
            "cwd": ROOT, "text": True, "stdout": subprocess.PIPE,
            "stderr": subprocess.STDOUT, "timeout": DOCS_CONTRACTS_TIMEOUT_SECONDS,
            "check": False,
        })

        for output in ("Ran 1 test in 0.1s\n\nOK\n",
                       "Ran 8 tests in 0.1s\n\nOK\n",
                       "Ran 10 tests in 0.1s\n\nOK\n"):
            with self.subTest(output=output), \
                    mock.patch.object(subprocess, "run", return_value=
                                      subprocess.CompletedProcess(command, 0, output, "")), \
                    mock.patch.object(verify_sdk, "preserve_output"):
                with self.assertRaisesRegex(ValueError, "expected 9 tests"):
                    run_docs_contract_handoff()

        canary = "ghp_" + "A" * 36
        private_path = "/" + "/".join(("Users", "private-user", "token-output.txt"))
        failure = subprocess.CompletedProcess(command, 1,
                                              "failed at " + private_path + " token=" + canary, "")
        with mock.patch.object(subprocess, "run", return_value=failure), \
                mock.patch.object(verify_sdk, "preserve_output") as preserve:
            with self.assertRaisesRegex(ValueError, "returncode=1") as caught:
                run_docs_contract_handoff()
        self.assertNotIn(canary, str(caught.exception))
        self.assertNotIn(private_path, str(caught.exception))
        self.assertLessEqual(len(str(caught.exception)), 1200)
        preserve.assert_called_once_with("ci-policy-docs-contracts", failure.stdout)

        with mock.patch.object(subprocess, "run", return_value=failure), \
                mock.patch.object(verify_sdk, "preserve_output", side_effect=OSError("private log path")):
            with self.assertRaisesRegex(ValueError, "raw failure output could not be preserved") as caught:
                run_docs_contract_handoff()
        self.assertNotIn("private log path", str(caught.exception))
        self.assertNotIn(private_path, str(caught.exception))
        self.assertNotIn(canary, str(caught.exception))
        self.assertLessEqual(len(str(caught.exception)), 1300)

    def test_handoff_fails_on_timeout_and_main_returns_failure(self):
        command = [sys.executable, str(ROOT / "tests/consumers/test_example_docs.py"),
                   "--mode", "contracts"]
        timeout = subprocess.TimeoutExpired(command, DOCS_CONTRACTS_TIMEOUT_SECONDS,
                                            output="synthetic contract timeout")
        with mock.patch.object(subprocess, "run", side_effect=timeout), \
                mock.patch.object(verify_sdk, "preserve_output") as preserve:
            with self.assertRaisesRegex(ValueError, "timed out"):
                run_docs_contract_handoff()
        preserve.assert_called_once_with("ci-policy-docs-contracts", "synthetic contract timeout")

        with mock.patch.object(sys, "argv", ["test_ci_policy.py"]), \
                mock.patch.object(sys.modules[__name__], "run_docs_contract_handoff",
                                  side_effect=ValueError("synthetic docs failure")), \
                io.StringIO() as stderr, redirect_stderr(stderr):
            self.assertEqual(main(), 1)
            self.assertIn("synthetic docs failure", stderr.getvalue())


class CorpusWrapperBoundTests(TestCase):
    """A wrapper bound at or below the declared CTest allowance kills ctest
    before it can name the failing test, so the corpus cost surfaces as an
    unbound wrapper timeout instead of a bounded CTest diagnostic."""

    def test_corpus_wrapper_outlives_its_declared_ctest_allowance(self):
        cmake = (ROOT / "CMakeLists.txt").read_text(encoding="utf-8")
        blocks = re.findall(
            r"set_tests_properties\(mvs_import_fuzz_corpus PROPERTIES([^)]*)\)",
            cmake)
        declared = {int(value) for block in blocks
                    for value in re.findall(r"TIMEOUT\s+(\d+)", block)}
        self.assertTrue(declared, "CMakeLists.txt declares no corpus CTest timeout")
        self.assertEqual(declared, {verify_sdk.CORPUS_CTEST_TIMEOUT_SECONDS})
        self.assertGreater(verify_sdk.CORPUS_WRAPPER_TIMEOUT_SECONDS,
                           verify_sdk.CORPUS_CTEST_TIMEOUT_SECONDS)

    def test_every_corpus_covering_lane_uses_the_wrapper_bound(self):
        for covering_lane in (verify_sdk.run_existing_ctest,
                              verify_sdk.collect_audio_call_lane):
            self.assertIn("CORPUS_WRAPPER_TIMEOUT_SECONDS",
                          inspect.getsource(covering_lane))


class PublicContentSummaryTests(TestCase):
    def run_output(self, output, returncode):
        result = subprocess.CompletedProcess(
            [sys.executable, "-c", "synthetic"], returncode, output, "",
        )
        with mock.patch.object(policy.subprocess, "run", return_value=result):
            return policy.public_content_control_counts(ROOT)

    def run_summary(self, summary, returncode, *, extra_output=""):
        output = "PUBLIC_CONTENT_RESULT=" + json.dumps(summary) + "\n" + extra_output
        return self.run_output(output, returncode)

    def test_pass_summary_rejects_nonzero_failure_count(self):
        summary = {
            "schema_version": 1, "assertions": 1, "cases": 1,
            "failure_count": 1, "expected_failure_count": 0, "skipped_count": 0,
            "unexpected_success_count": 0,
            "nonpassing_test_ids": ["module.Tests.test_failure"],
            "nonpassing_test_ids_truncated": False, "outcome": "pass",
        }
        with self.assertRaisesRegex(ValueError, "failed|omitted|invalid"):
            self.run_summary(summary, returncode=0)

    def test_pass_summary_requires_exact_schema_and_field_types(self):
        valid = {
            "schema_version": 1, "assertions": 1, "cases": 1,
            "failure_count": 0, "expected_failure_count": 0, "skipped_count": 0,
            "unexpected_success_count": 0, "nonpassing_test_ids": [],
            "nonpassing_test_ids_truncated": False, "outcome": "pass",
        }
        invalid_rows = (
            dict(valid, schema_version=True),
            dict(valid, cases=True),
            dict(valid, assertions=False),
            dict(valid, failure_count=False),
            dict(valid, expected_failure_count=True),
            dict(valid, skipped_count=False),
            dict(valid, unexpected_success_count=0.0),
            dict(valid, nonpassing_test_ids=[{}]),
            dict(valid, nonpassing_test_ids_truncated=0),
            dict(valid, unexpected="extra"),
        )
        for row in invalid_rows:
            with self.subTest(row=row), self.assertRaises(ValueError):
                self.run_summary(row, returncode=0)

    def test_failure_identifier_is_scanned_before_diagnostic(self):
        summary = {
            "schema_version": 1, "assertions": 1, "cases": 1,
            "failure_count": 1, "expected_failure_count": 0, "skipped_count": 0,
            "unexpected_success_count": 0,
            "nonpassing_test_ids": ["ghp_" + ("A" * 36)],
            "nonpassing_test_ids_truncated": False, "outcome": "fail",
        }
        with self.assertRaises(ValueError) as caught:
            self.run_summary(summary, returncode=1)
        self.assertNotIn("ghp_", str(caught.exception))
        self.assertLessEqual(len(str(caught.exception)), 1024)

    def test_large_failure_counts_keep_diagnostic_bounded(self):
        summary = {
            "schema_version": 1, "assertions": 1, "cases": 10 ** 1400,
            "failure_count": 10 ** 1400, "expected_failure_count": 0,
            "skipped_count": 0, "unexpected_success_count": 0,
            "nonpassing_test_ids": ["test_failure"],
            "nonpassing_test_ids_truncated": False, "outcome": "fail",
        }
        with self.assertRaises(ValueError) as caught:
            self.run_summary(summary, returncode=1)
        self.assertLessEqual(len(str(caught.exception)), 1024)

    def test_duplicate_result_records_are_rejected(self):
        actual = {
            "schema_version": 1, "assertions": 1, "cases": 27,
            "failure_count": 0, "expected_failure_count": 0, "skipped_count": 0,
            "unexpected_success_count": 0, "nonpassing_test_ids": [],
            "nonpassing_test_ids_truncated": False, "outcome": "pass",
        }
        forged = dict(actual, assertions=1)
        extra = "PUBLIC_CONTENT_RESULT=" + json.dumps(forged) + "\n"
        with self.assertRaisesRegex(ValueError, "duplicate|invalid|omitted"):
            self.run_summary(actual, returncode=0, extra_output=extra)

    def test_malformed_result_records_count_as_duplicates(self):
        valid = {
            "schema_version": 1, "assertions": 1, "cases": 1,
            "failure_count": 0, "expected_failure_count": 0, "skipped_count": 0,
            "unexpected_success_count": 0, "nonpassing_test_ids": [],
            "nonpassing_test_ids_truncated": False, "outcome": "pass",
        }
        valid_line = "PUBLIC_CONTENT_RESULT=" + json.dumps(valid) + "\n"
        for malformed in ("PUBLIC_CONTENT_RESULT=\n",
                          "PUBLIC_CONTENT_RESULT=" + ("x" * 5000) + "\n"):
            with self.subTest(malformed_length=len(malformed)), self.assertRaises(ValueError):
                self.run_output(valid_line + malformed, returncode=0)

    def test_duplicate_json_object_keys_are_rejected(self):
        output = (
            'PUBLIC_CONTENT_RESULT={"schema_version":1,"assertions":0,'
            '"assertions":1,"cases":1,"failure_count":0,"expected_failure_count":0,'
            '"skipped_count":0,"unexpected_success_count":0,"nonpassing_test_ids":[],'
            '"nonpassing_test_ids_truncated":false,"outcome":"pass"}\n'
        )
        with self.assertRaises(ValueError):
            self.run_output(output, returncode=0)

    def test_expected_failures_and_skips_are_rejected_by_producer(self):
        with tempfile.TemporaryDirectory(prefix="ci-content-status-") as temp:
            root = Path(temp)
            workflow_tests = root / "tests" / "workflow"
            workflow_tests.mkdir(parents=True)
            (root / "tests" / "__init__.py").write_text("", encoding="utf-8")
            (workflow_tests / "__init__.py").write_text("", encoding="utf-8")
            (workflow_tests / "test_public_content.py").write_text(
                "import unittest\n"
                "class OutcomeTests(unittest.TestCase):\n"
                "    @unittest.expectedFailure\n"
                "    def test_expected_failure(self):\n"
                "        self.fail('synthetic')\n"
                "    @unittest.skip('synthetic')\n"
                "    def test_skipped(self):\n"
                "        self.assertTrue(True)\n"
                "    def test_passing_control(self):\n"
                "        self.assertTrue(True)\n",
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "expected_failures=1; skipped=1") as caught:
                policy.public_content_control_counts(root)
            self.assertIn("test_expected_failure", str(caught.exception))
            self.assertIn("test_skipped", str(caught.exception))


def expect(value: bool, message: str) -> None:
    if not value:
        raise AssertionError(message)


def check_public_content_failure_diagnostics() -> None:
    with tempfile.TemporaryDirectory(prefix="ci-content-failure-") as temp:
        root = Path(temp)
        workflow_tests = root / "tests" / "workflow"
        workflow_tests.mkdir(parents=True)
        (root / "tests" / "__init__.py").write_text("", encoding="utf-8")
        (workflow_tests / "__init__.py").write_text("", encoding="utf-8")
        failure_methods = "".join(
            (f"    def test_failure_{index}(self):\n"
             "        with self.subTest(private_path=__file__):\n"
             "            self.fail(__file__)\n") if index == 3 else
            f"    def test_failure_{index}(self):\n        self.fail(__file__)\n"
            for index in range(7)
        )
        long_class_name = "FailureTests" + "C" * 100
        (workflow_tests / "test_public_content.py").write_text(
            "import unittest\n"
            f"class {long_class_name}(unittest.TestCase):\n" + failure_methods,
            encoding="utf-8",
        )
        try:
            policy.public_content_control_counts(root)
        except ValueError as error:
            diagnostic = str(error)
            expect("returncode=1" in diagnostic,
                   "public-content failure diagnostics must include the child return code")
            expect("failures=7" in diagnostic,
                   "public-content failure diagnostics must count all failing controls")
            expect("nonpassing_test_ids=test_failure_0,test_failure_1,test_failure_2,test_failure_3,test_failure_4"
                   in diagnostic,
                   "public-content failure diagnostics must expose bounded source method names")
            expect("test_failure_5" not in diagnostic and "test_ids_truncated=true" in diagnostic,
                   "public-content failure diagnostics must cap and mark its test identifier list")
            expect(long_class_name not in diagnostic and "private_path" not in diagnostic,
                   "public-content failure diagnostics must omit qualified IDs and subtest parameters")
            expect("account_class=" in diagnostic,
                   "public-content failure diagnostics must report only the account-root class")
            expect(os.path.expanduser("~") not in diagnostic,
                   "public-content failure diagnostics must not include the host home path")
            expect(str(root) not in diagnostic,
                   "public-content failure diagnostics must not include the temporary host path")
            expect(len(diagnostic) <= 1024,
                   "public-content failure diagnostics must remain bounded")
        else:
            raise AssertionError("failing public-content controls must remain a failure")


def check_public_content_summary_controls() -> None:
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(PublicContentSummaryTests)
    result = unittest.TextTestRunner(stream=io.StringIO(), verbosity=0).run(suite)
    expect(result.wasSuccessful(), "public-content result summary controls must pass")


def check_public_content_handoff() -> tuple[int, int]:
    """Exercise the public-content producer's serialized artifact through aggregation."""
    actual_cases, actual_assertions = policy.public_content_control_counts(ROOT)
    expect(actual_cases == 39 and actual_assertions > actual_cases,
           "public-content controls must report the current 39 cases and measured assertion calls")
    with tempfile.TemporaryDirectory(prefix="ci-content-handoff-") as temp:
        root = Path(temp) / "source"
        root.mkdir()
        subprocess.run(["git", "init", "-q"], cwd=root, check=True)
        (root / ".gitignore").write_text("/build/\n", encoding="utf-8")
        (root / "README.md").write_text("synthetic public source\n", encoding="utf-8")
        subprocess.run(["git", "add", ".gitignore", "README.md"], cwd=root, check=True)
        subprocess.run(["git", "-c", "user.name=Public User", "-c",
                        "user.email=public@example.org", "commit", "-qm", "source"],
                       cwd=root, check=True)
        revision = subprocess.run(["git", "rev-parse", "HEAD"], cwd=root, check=True,
                                  text=True, stdout=subprocess.PIPE).stdout.strip()
        raw_report = {
            "schema": 1, "outcome": "pass", "findings": [],
            "detector_negative_only": True,
            "counts": {"source": {"files": 4, "bytes": 40},
                       "history": {"files": 23, "bytes": 230},
                       "logs": {"files": 0, "bytes": 0},
                       "archives": {"files": 0, "bytes": 0}},
            "coverage": {"logs_supplied": 0, "archives_supplied": 0,
                         "history_mode": "new since base (metadata only)",
                         "history_revision": f"{revision}..HEAD", "history_base": revision,
                         "history_blob_bodies_scanned": False,
                         "history_scope": "delivered source tree plus new commit metadata; historical blob bodies excluded"},
        }

        def run_public_content(argv, **_kwargs):
            if argv[:2] == ["git", "rev-parse"]:
                return subprocess.CompletedProcess(argv, 0, revision + "\n", "")
            if argv[:2] == ["git", "status"]:
                return subprocess.CompletedProcess(argv, 0, "", "")
            if argv[:3] == ["git", "merge-base", "--is-ancestor"]:
                return subprocess.CompletedProcess(argv, 0, "", "")
            if len(argv) > 1 and argv[1] == "-c":
                result = {"schema_version": 1,
                          "assertions": actual_assertions, "cases": actual_cases,
                          "failure_count": 0, "expected_failure_count": 0,
                          "skipped_count": 0, "unexpected_success_count": 0,
                          "nonpassing_test_ids": [],
                          "nonpassing_test_ids_truncated": False, "outcome": "pass"}
                return subprocess.CompletedProcess(
                    argv, 0, "PUBLIC_CONTENT_RESULT=" + json.dumps(result) + "\n", "",
                )
            report_index = argv.index("--json") + 1
            Path(argv[report_index]).write_bytes(evidence.canonical_bytes(raw_report))
            return subprocess.CompletedProcess(argv, 0, "", "")

        receipt_path = root / "build/verify-sdk/public-content-receipt.json"
        previous_argv = sys.argv
        try:
            sys.argv = ["ci_policy.py", "produce-public-content", "--root", str(root),
                        "--source-revision", revision, "--history-base", revision,
                        "--report-output", "build/verify-sdk/public-content.json", "--output",
                        "build/verify-sdk/public-content-receipt.json"]
            with mock.patch.object(policy.subprocess, "run", side_effect=run_public_content):
                expect(policy.main() == 0, "public-content producer should serialize a passing receipt")
        finally:
            sys.argv = previous_argv

        receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
        report_path = root / "build/verify-sdk/public-content.json"
        expect(receipt.get("source_revision") == revision and
               receipt.get("working_tree_dirty") is False,
               "producer receipt must bind the clean immutable source revision")
        expect(receipt.get("control_cases") == actual_cases and
               receipt.get("assertion_count") == actual_assertions
               and receipt.get("assertion_count_basis") ==
                   "unittest.TestCase assertion/fail method calls"
               and receipt.get("scanned_files") == 27,
               "producer must keep control cases, actual assertion calls, and scanned files distinct")
        expect(receipt.get("lane_execution_count") == 1 and
               receipt.get("report_sha256") == evidence.sha256_bytes(report_path.read_bytes()),
               "producer receipt must bind positive execution and the exact scanner artifact")

        artifact_dir = Path(temp) / "artifacts/public-content"
        artifact_dir.mkdir(parents=True)
        (artifact_dir / "public-content.json").write_bytes(report_path.read_bytes())
        (artifact_dir / "public-content-receipt.json").write_bytes(receipt_path.read_bytes())
        matrix_log_report = json.loads(json.dumps(raw_report))
        matrix_log_report["coverage"] = {
            "logs_supplied": 6, "archives_supplied": 0,
            "history_mode": "new since base (metadata only)",
            "history_base": revision, "history_revision": f"{revision}..HEAD",
            "history_blob_bodies_scanned": False,
            "history_scope": "delivered source tree plus new commit metadata; historical blob bodies excluded",
        }
        (artifact_dir / "matrix-logs.json").write_bytes(evidence.canonical_bytes(matrix_log_report))
        matrix_dir = Path(temp) / "matrix"
        matrix_dir.mkdir()
        for lane in evidence.PULL_REQUEST_MATRIX_LANES:
            os_name, compiler_ids, architectures = evidence.MATRIX_LANE_IDENTITY[lane]
            row = {
                "lane": lane, "compiler": {"id": next(iter(compiler_ids)), "version": "18.1"},
                "sdk": {"name": "test-sdk", "version": "1.0"},
                "os_image": {"Linux": "ubuntu-test", "Darwin": "macos-test",
                             "Windows": "windows-test"}[os_name],
                "os": os_name, "architecture": next(iter(architectures)),
                "configuration": "Debug", "source_revision": revision,
                "working_tree_dirty": False,
                "build_identity": {"cmake": "3.31", "generator": "Ninja 1.13",
                                   "fixture_sha256": "b" * 64},
                "outcome": "pass", "assertions": 3, "duration_seconds": 6.0,
                "cold_build_seconds": 1.0, "runner_id": f"runner-{lane}",
                "runner_minutes": 0.1,
            }
            (matrix_dir / f"{lane}.json").write_bytes(evidence.canonical_bytes(row))

        def aggregate_with_environment(output_dir: Path, *, matrix_result: str,
                                       matrix_planned: bool):
            input_artifacts = output_dir / "public-content"
            input_artifacts.mkdir(parents=True)
            for artifact in artifact_dir.iterdir():
                (input_artifacts / artifact.name).write_bytes(artifact.read_bytes())
            values = {"CLASSIFY_RESULT": "success", "MATRIX_RESULT": matrix_result,
                      "PUBLIC_CONTENT_RESULT": "success",
                      "MATRIX_PLANNED": "true" if matrix_planned else "false",
                      "CONTENT_PLANNED": "true", "SOURCE_REVISION": revision}
            with mock.patch.dict(os.environ, values):
                plan_path, results_path = policy.prepare_workflow_inputs(output_dir)
            return policy.assemble_aggregate(json.loads(results_path.read_text()),
                                             json.loads(plan_path.read_text()), matrix_dir)

        docs_only = aggregate_with_environment(Path(temp) / "docs-only", matrix_result="skipped",
                                               matrix_planned=False)
        expect(docs_only["outcome"] == "pass" and
               docs_only["jobs"][policy.DOCS_JOB]["assertion_count"] == actual_assertions,
               "aggregator should accept the actual serialized passing public-content artifact")

        matrix_success = aggregate_with_environment(Path(temp) / "matrix-success", matrix_result="success",
                                                    matrix_planned=True)
        expect(matrix_success["outcome"] == "pass" and
               matrix_success["jobs"][policy.DOCS_JOB]["assertion_count"] == actual_assertions,
               "aggregator should also accept the producer receipt with current-source scanned matrix logs")

        stale_base = "a" * 40
        stale_matrix_logs = json.loads(json.dumps(matrix_log_report))
        stale_matrix_logs["coverage"]["history_base"] = stale_base
        stale_matrix_logs["coverage"]["history_revision"] = f"{stale_base}..HEAD"
        (artifact_dir / "matrix-logs.json").write_bytes(
            evidence.canonical_bytes(stale_matrix_logs))
        stale_matrix = aggregate_with_environment(Path(temp) / "stale-matrix-base",
                                                  matrix_result="success", matrix_planned=True)
        expect(stale_matrix["outcome"] == "fail",
               "matrix log scan must bind the producer's exact history base")
        (artifact_dir / "matrix-logs.json").write_bytes(
            evidence.canonical_bytes(matrix_log_report))

        matrix_failed = aggregate_with_environment(Path(temp) / "matrix-failed", matrix_result="failure",
                                                   matrix_planned=True)
        expect(matrix_failed["outcome"] == "fail" and
               matrix_failed["jobs"][policy.DOCS_JOB]["assertion_count"] == actual_assertions and
               any("required job did not succeed: matrix" in issue
                   for issue in matrix_failed["issues"]),
               "passing content evidence must not mask the original required matrix failure")

        malformed_receipts = (
            ("empty lane", {"lane_execution_count": 0}),
            ("boolean lane", {"lane_execution_count": True}),
            ("zero assertions", {"assertion_count": 0}),
            ("boolean assertions", {"assertion_count": True}),
            ("zero controls", {"control_cases": 0}),
            ("boolean controls", {"control_cases": True}),
            ("boolean scanned files", {"scanned_files": True}),
            ("stale source", {"source_revision": "b" * 40}),
            ("stale report digest", {"report_sha256": "c" * 64}),
        )
        for index, (label, changes) in enumerate(malformed_receipts):
            malformed = dict(receipt, **changes)
            (artifact_dir / "public-content-receipt.json").write_bytes(
                evidence.canonical_bytes(malformed))
            rejected = aggregate_with_environment(Path(temp) / f"malformed-{index}",
                                                  matrix_result="skipped", matrix_planned=False)
            expect(rejected["outcome"] == "fail",
                   f"{label} producer artifact must fail closed")
        malformed_scan = json.loads(json.dumps(raw_report))
        malformed_scan["counts"]["source"]["files"] = True
        malformed_scan_bytes = evidence.canonical_bytes(malformed_scan)
        (artifact_dir / "public-content.json").write_bytes(malformed_scan_bytes)
        (artifact_dir / "public-content-receipt.json").write_bytes(evidence.canonical_bytes(
            dict(receipt, report_sha256=evidence.sha256_bytes(malformed_scan_bytes), scanned_files=24)))
        malformed_count = aggregate_with_environment(Path(temp) / "malformed-scan-count",
                                                     matrix_result="skipped", matrix_planned=False)
        expect(malformed_count["outcome"] == "fail",
               "boolean raw scanner counts must fail closed even with a matching report digest")
        (artifact_dir / "public-content.json").write_bytes(report_path.read_bytes())
        (artifact_dir / "public-content-receipt.json").write_bytes(receipt_path.read_bytes())
    return actual_cases, actual_assertions


def check_frontend_lane_contract() -> None:
    """Require the frontend suite in the fuzz lane and the corpus not in the frontend inventory,
    remaining in the mvs inventory."""
    workflow = (ROOT / ".github/workflows/ci.yml").read_text(encoding="utf-8")
    verify_sdk.validate_frontend_ci_contract(workflow)
    expect(workflow.count("python3 tools/verify_sdk.py --suite frontend") == 1,
           "frontend callback suite must run exactly once")
    restored = workflow.replace("if: matrix.lane == 'linux-clang-fuzz'",
                                "if: matrix.lane == 'linux-clang'", 1)
    try:
        verify_sdk.validate_frontend_ci_contract(restored)
    except verify_sdk.VerificationError:
        pass
    else:
        raise AssertionError("restoring the old linux-clang frontend lane must fail the CI contract")
    expect("mvs_import_fuzz_corpus" not in verify_sdk.FRONTEND_REQUIRED_CASES,
           "the frontend inventory must not own the deterministic corpus")
    expect("import_fuzz_corpus" not in verify_sdk.FRONTEND_CTEST_REGEX,
           "the frontend CTest regex must not select the deterministic corpus")
    expect("mvs_import_fuzz_corpus" in verify_sdk.CTEST_CASES["mvs"],
           "the mvs lane must retain the deterministic corpus")


def check_corpus_ownership_and_lane_inventory() -> None:
    """Require one normal corpus owner while release and platform keep the full inventory."""
    ci = (ROOT / ".github/workflows/ci.yml").read_text(encoding="utf-8")
    release = (ROOT / ".github/workflows/release.yml").read_text(encoding="utf-8")
    platform = (ROOT / ".github/workflows/platform-regression.yml").read_text(encoding="utf-8")
    expect(ci.count("GLUEYNEO_CI_EXCLUDE_CORPUS") == 1,
           "the pull-request matrix must set the corpus-exclusion flag exactly once")
    expect("GLUEYNEO_CI_EXCLUDE_CORPUS" not in release,
           "release workflow must never set the PR-only corpus exclusion")
    expect("GLUEYNEO_CI_EXCLUDE_CORPUS" not in platform,
           "platform-regression workflow must never set the PR-only corpus exclusion")
    expect(len(verify_sdk.FRONTEND_REQUIRED_CASES) == 14 and
           "mvs_import_fuzz_corpus" not in verify_sdk.FRONTEND_REQUIRED_CASES,
           "the frontend inventory must be 14 cases and must not own the corpus")
    expect(len(verify_sdk.CTEST_CASES["mvs"]) == 45 and
           "mvs_import_fuzz_corpus" in verify_sdk.CTEST_CASES["mvs"],
           "the mvs inventory must keep all 45 names including the corpus")
    expect(evidence.PULL_REQUEST_MATRIX_LANES ==
           ("linux-clang", "linux-gcc", "linux-clang-sanitizer", "linux-clang-fuzz"),
           "pull-request matrix lanes must stay the four documented Linux lanes")
    for lane in evidence.PULL_REQUEST_MATRIX_LANES:
        expect(f"lane: {lane}" in ci, f"ci.yml must name the {lane} matrix lane")
    testing = (ROOT / "docs/testing.md").read_text(encoding="utf-8")
    for required in (
        "Corpus ownership",
        "suite fuzz",
        "suite sanitizer",
        "separate instrumented execution",
        "not a second normal payment",
        "GLUEYNEO_CI_EXCLUDE_CORPUS",
        "Release and platform-regression never set that flag",
        "exact set equality",
    ):
        expect(required in testing, f"corpus ownership documentation omitted: {required}")


def check_synthetic_lane_aggregate(revision: str, public_content_cases: int,
                                   public_content_assertions: int) -> None:
    """Prove skipped, missing, and cancelled lanes fail the aggregate closed."""
    def lane_rows():
        rows = []
        for lane in evidence.PULL_REQUEST_MATRIX_LANES:
            os_name, compiler_ids, architectures = evidence.MATRIX_LANE_IDENTITY[lane]
            rows.append({
                "lane": lane, "compiler": {"id": next(iter(compiler_ids)), "version": "18.1"},
                "sdk": {"name": "test-sdk", "version": "1.0"},
                "os_image": {"Linux": "ubuntu-test", "Darwin": "macos-test",
                             "Windows": "windows-test"}[os_name],
                "os": os_name, "architecture": next(iter(architectures)),
                "configuration": "Debug", "source_revision": revision,
                "working_tree_dirty": False,
                "build_identity": {"cmake": "3.31", "generator": "Ninja 1.13",
                                   "fixture_sha256": "b" * 64},
                "outcome": "pass", "assertions": 3, "duration_seconds": 6.0,
                "cold_build_seconds": 1.0, "runner_id": f"runner-{lane}",
                "runner_minutes": 0.1,
            })
        return rows

    def aggregate_results():
        return {
            "classify": "success", "matrix": "success", "public-content": "success",
            "source_revision": revision,
            "public_content_receipt": {
                "schema_version": 1, "suite": "public-content",
                "source_revision": revision, "working_tree_dirty": False,
                "lane_count": 1, "assertion_count": public_content_assertions,
                "assertion_count_basis": "unittest.TestCase assertion/fail method calls",
                "control_cases": public_content_cases,
                "outcome": "pass", "detector_negative_only": True,
                "artifact_verified": True, "matrix_logs_verified": True,
                "coverage": {"logs_supplied": 6},
            },
        }

    def aggregate(rows, results, *, drop_lane=None):
        with tempfile.TemporaryDirectory(prefix="ci-synthetic-lanes-") as temp:
            matrix_dir = Path(temp)
            for row in rows:
                if row["lane"] == drop_lane:
                    continue
                (matrix_dir / f"{row['lane']}.json").write_bytes(evidence.canonical_bytes(row))
            plan = {"selected_jobs": sorted(policy.REQUIRED_JOBS)}
            return policy.assemble_aggregate(results, plan, matrix_dir)

    baseline = aggregate(lane_rows(), aggregate_results())
    expect(baseline["outcome"] == "pass", "baseline synthetic lanes must pass")

    skipped_rows = lane_rows()
    skipped_rows[0]["outcome"] = "skipped"
    skipped_rows[0]["reason"] = "synthetic skipped lane"
    skipped = aggregate(skipped_rows, aggregate_results())
    expect(skipped["outcome"] == "fail" and
           "one or more required matrix lanes are failed or untested" in skipped["issues"],
           "a skipped matrix lane must fail the aggregate")

    missing = aggregate(lane_rows(), aggregate_results(),
                        drop_lane=lane_rows()[0]["lane"])
    expect(missing["outcome"] == "fail" and
           "matrix receipts failed validation: matrix-missing-lane" in missing["issues"],
           "a missing matrix lane artifact must fail the aggregate")

    cancelled_job = aggregate_results()
    cancelled_job["matrix"] = "cancelled"
    job_cancelled = aggregate(lane_rows(), cancelled_job)
    expect(job_cancelled["outcome"] == "fail" and
           "required job did not succeed: matrix (cancelled)" in job_cancelled["issues"],
           "a cancelled matrix job must fail the aggregate")

    cancelled_rows = lane_rows()
    cancelled_rows[0]["outcome"] = "cancelled"
    try:
        evidence.build_matrix_report(cancelled_rows,
                                     required_lanes=evidence.PULL_REQUEST_MATRIX_LANES)
    except evidence.EvidenceError as error:
        expect(error.reason == "matrix-outcome-invalid",
               "a lane-level cancelled outcome must be rejected as matrix-outcome-invalid")
    else:
        raise AssertionError("a lane-level cancelled outcome must not validate")
    lane_cancelled = aggregate(cancelled_rows, aggregate_results())
    expect(lane_cancelled["outcome"] == "fail" and
           "matrix receipts failed validation: matrix-outcome-invalid" in lane_cancelled["issues"],
           "a lane-level cancelled outcome must fail the aggregate")


def main() -> int:
    hosted = sys.argv[1:] == ["--hosted"]
    if sys.argv[1:] and not hosted:
        raise SystemExit("usage: test_ci_policy.py [--hosted]")

    try:
        run_docs_contract_handoff()
    except ValueError as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 1

    controls = unittest.TestSuite(
        unittest.defaultTestLoader.loadTestsFromTestCase(case)
        for case in (ExampleRoutingTests, DocumentationContractHandoffTests)
    )
    result = unittest.TextTestRunner(stream=io.StringIO(), verbosity=0).run(controls)
    if not result.wasSuccessful():
        print("FAIL: documentation routing/handoff regression controls failed", file=sys.stderr)
        return 1
    print(f"Documentation routing/handoff regression controls: {result.testsRun} passed")

    with tempfile.TemporaryDirectory(prefix="ci-prepare-cli-") as temp:
        output_dir = Path(temp) / "inputs"
        completed = subprocess.run(
            [sys.executable, str(ROOT / "tools/workflow/ci_policy.py"), "prepare",
             "--output-dir", str(output_dir)], cwd=ROOT, text=True,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
        expect(completed.returncode == 0 and json.loads(completed.stdout)["outcome"] == "pass",
               "prepare CLI must complete without assuming the classify --output argument")
        expect((output_dir / "plan.json").is_file() and (output_dir / "results.json").is_file(),
               "prepare CLI must write its two expected inputs")

    private_path = os.path.expanduser("~") + "/private-ci-log.txt"
    windows_path = "\\".join(("C:", "Users", "synthetic-user", "AppData", "private.log"))
    fake_token = "ghp_" + "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
    fake_bearer = "Bearer " + "synthetic-token-value"
    fake_identity = "runner-user" + "@" + "private.invalid"
    fake_key_header = "-----BEGIN " + "OPENSSH PRIVATE KEY-----"
    diagnostic = verify_sdk.redacted_failure_diagnostic(
        "compile failed at " + private_path + " " + windows_path + " token=" + fake_token + " " +
        fake_bearer + " " + fake_identity + " " + fake_key_header +
        "\nsynthetic-key\n-----END OPENSSH PRIVATE KEY-----")
    expect(all(value not in diagnostic for value in
               (private_path, windows_path, fake_token, fake_bearer, fake_identity, fake_key_header)),
           "failure diagnostics must remove POSIX/Windows paths, keys, credentials and identities")
    expect("compile failed" in diagnostic, "failure diagnostics should retain safe stage details")
    raw_failure = "synthetic compiler output " + ("x" * 9000)
    failed_process = subprocess.CompletedProcess(["synthetic-compiler"], 1, stdout=raw_failure)
    with mock.patch.object(verify_sdk.subprocess, "run", return_value=failed_process), \
            mock.patch.object(verify_sdk, "preserve_output") as preserve:
        try:
            verify_sdk.run(["synthetic-compiler"])
        except verify_sdk.VerificationError:
            pass
        else:
            raise AssertionError("failed command must remain a verification failure")
        expect(preserve.call_args.args[1] == raw_failure,
               "complete raw subprocess output must remain in local private logs")
    with tempfile.TemporaryDirectory(prefix="matrix-failure-") as temp:
        receipt_path = Path(temp) / "matrix" / "linux-gcc.json"
        previous = sys.argv
        try:
            sys.argv = ["verify_sdk.py", "--suite", "matrix", "--lane", "linux-gcc",
                        "--output", str(receipt_path)]
            with mock.patch.dict(os.environ, {"SDK_SOURCE_REVISION": "a" * 40}), mock.patch.object(
                    verify_sdk, "suite_matrix", side_effect=verify_sdk.VerificationError("synthetic compiler stage failed")):
                code = verify_sdk.main()
        finally:
            sys.argv = previous
        failure = json.loads(receipt_path.read_text(encoding="utf-8"))
        expect(code == 1 and failure["outcome"] == "fail" and failure["stage"] == "linux-gcc",
               "verification exception must persist an explicit failed lane receipt")
        expect(failure["source_revision"] == "a" * 40,
               "failed lane receipt must bind the workflow-supplied exact source revision")
        expect("assertion_count" not in failure and "lane_count" not in failure,
               "failure receipt must not fabricate successful counts")

    # Merge readiness must bind both the required aggregate and the separate
    # GSD review to the exact proposed PR head.
    proposed_sha = "a" * 40
    receipt = {
        "schema_version": 1,
        "pr_head_sha": proposed_sha,
        "required_aggregate": {
            "sha": proposed_sha, "outcome": "pass", "lane_count": 6,
            "assertion_count": 120,
        },
        "independent_review": {
            "sha": proposed_sha, "review_type": "gsd-code-review", "outcome": "pass",
            "findings": [{"id": "R-1", "status": "dispositioned",
                          "disposition": "not-applicable", "evidence": "review note"}],
        },
    }
    expect(policy.validate_merge_readiness(receipt, proposed_sha=proposed_sha)["outcome"] == "pass",
           "complete exact-SHA aggregate and independent review must pass")
    for stale_field in ("pr_head_sha", "required_aggregate", "independent_review"):
        stale = json.loads(json.dumps(receipt))
        if stale_field == "required_aggregate":
            stale[stale_field]["sha"] = "b" * 40
        elif stale_field == "independent_review":
            stale[stale_field]["sha"] = "b" * 40
        else:
            stale[stale_field] = "b" * 40
        expect(policy.validate_merge_readiness(stale, proposed_sha=proposed_sha)["outcome"] == "fail",
               f"stale {stale_field} must reject merge readiness")
    open_finding = json.loads(json.dumps(receipt))
    open_finding["independent_review"]["findings"][0]["status"] = "open"
    expect(policy.validate_merge_readiness(open_finding, proposed_sha=proposed_sha)["outcome"] == "fail",
           "open review finding must reject merge readiness")
    unsupported_disposition = json.loads(json.dumps(receipt))
    unsupported_disposition["independent_review"]["findings"][0]["evidence"] = ""
    expect(policy.validate_merge_readiness(unsupported_disposition, proposed_sha=proposed_sha)["outcome"] == "fail",
           "finding disposition without evidence must reject merge readiness")
    resolved_without_evidence = json.loads(json.dumps(receipt))
    resolved_without_evidence["independent_review"]["findings"][0] = {"id": "R-1", "status": "resolved"}
    expect(policy.validate_merge_readiness(resolved_without_evidence, proposed_sha=proposed_sha)["outcome"] == "fail",
           "resolved finding without resolution evidence must reject merge readiness")
    other_review = json.loads(json.dumps(receipt))
    other_review["independent_review"]["review_type"] = "security-review"
    expect(policy.validate_merge_readiness(other_review, proposed_sha=proposed_sha)["outcome"] == "fail",
           "security review must not substitute for independent GSD code review")
    zero_lane = json.loads(json.dumps(receipt))
    zero_lane["required_aggregate"]["lane_count"] = 0
    expect(policy.validate_merge_readiness(zero_lane, proposed_sha=proposed_sha)["outcome"] == "fail",
           "zero-count aggregate must reject merge readiness")

    expect(policy.classify_paths(["docs/testing.md"]) == {policy.DOCS_JOB}, "docs-only change must retain the content gate")
    expect(policy.classify_paths(["src/instance.c"]) == set(policy.REQUIRED_JOBS), "source change must run every required lane")
    expect(policy.classify_paths(["new/unknown.file"]) == set(policy.REQUIRED_JOBS), "unknown path must fail open to every lane")
    expect(policy.classify_paths(None) == set(policy.REQUIRED_JOBS), "missing diff must fail open")
    expect(policy.classify_paths([], diff_error=True) == set(policy.REQUIRED_JOBS), "diff failure must fail open")

    jobs = {name: {"result": "success", "lane_count": 1, "assertion_count": 12}
            for name in policy.REQUIRED_JOBS}
    expect(policy.validate_aggregate(jobs, planned=set(policy.REQUIRED_JOBS))["outcome"] == "pass",
           "complete successful positive lanes must pass")
    expect(policy.validate_aggregate(jobs, planned={policy.MATRIX_JOB})["outcome"] == "fail",
           "matrix changes must not omit the independent public-content gate")
    for result in ("missing", "failure", "cancelled", "skipped"):
        altered = {key: dict(value) for key, value in jobs.items()}
        altered[policy.MATRIX_JOB]["result"] = result
        expect(policy.validate_aggregate(altered, planned=set(policy.REQUIRED_JOBS))["outcome"] == "fail",
               f"{result} matrix job must fail aggregate")
    altered = {key: dict(value) for key, value in jobs.items()}
    altered[policy.MATRIX_JOB]["lane_count"] = 0
    expect(policy.validate_aggregate(altered, planned=set(policy.REQUIRED_JOBS))["outcome"] == "fail",
           "empty required matrix must fail")
    altered = {key: dict(value) for key, value in jobs.items()}
    altered[policy.MATRIX_JOB]["result"] = "skipped"
    altered[policy.DOCS_JOB]["result"] = "success"
    altered[policy.DOCS_JOB]["assertion_count"] = 5
    expect(policy.validate_aggregate(altered, planned={policy.DOCS_JOB})["outcome"] == "pass",
           "documented selective skip may pass only with docs evidence")
    altered[policy.DOCS_JOB]["assertion_count"] = 0
    expect(policy.validate_aggregate(altered, planned={policy.DOCS_JOB})["outcome"] == "fail",
           "docs-only skip without positive evidence must fail")
    expect(policy.validate_aggregate(jobs, planned=set(policy.REQUIRED_JOBS) - {policy.MATRIX_JOB})["outcome"] == "fail",
           "unplanned matrix success must not be silently accepted")
    altered = {key: dict(value) for key, value in jobs.items()}
    altered[policy.DOCS_JOB]["result"] = "cancelled"
    expect(policy.validate_aggregate(altered, planned=set(policy.REQUIRED_JOBS))["outcome"] == "fail",
           "cancelled public content check must fail")

    workflow = (ROOT / ".github/workflows/ci.yml").read_text(encoding="utf-8")
    for required in (
        "pull_request:", "push:", "permissions:\n  contents: read", "max-parallel: 4",
        "if: always()", "linux-clang", "linux-gcc",
        "linux-clang-sanitizer", "linux-clang-fuzz",
        "actions/checkout@11d5960a326750d5838078e36cf38b85af677262",
        "actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02",
        "actions/download-artifact@d3f86a106a0bac45b974a628896c90dbdf5c8093",
        "Verify native save-state continuation and rejection suite",
        "Verify native durable MVS backup-RAM save suite",
        "produce-public-content", "SDK_SOURCE_REVISION", "SDK_HISTORY_BASE",
        "--history-base", "public-content-receipt.json",
        "tests/workflow/test_ci_policy.py --hosted",
        "cancel-in-progress: true",
        "github.event.pull_request.number || github.ref",
        "needs: classify", "needs: [classify, matrix, public-content]",
    ):
        expect(required in workflow, f"workflow omitted required contract: {required}")
    expect(workflow.index("\n  classify:\n") < workflow.index("\n  matrix:\n"),
           "classify must remain ahead of the matrix early-signal job")
    expect(workflow.index("\n  public-content:\n") < workflow.index("\n  ci-policy:\n"),
           "public-content must remain ahead of the ci-policy aggregate")
    expect("if: matrix.lane == 'linux-clang-fuzz'" in workflow,
           "frontend callback suite must run in the fuzz lane")
    expect(workflow.count("python3 tools/verify_sdk.py --suite frontend") == 1,
           "frontend callback suite must run exactly once")
    platform = (ROOT / ".github/workflows/platform-regression.yml").read_text(encoding="utf-8")
    for required in ("schedule:", "workflow_dispatch:", "windows-msvc", "macos-appleclang",
                     "--suite matrix --lane windows-msvc", "--suite matrix --lane macos-appleclang"):
        expect(required in platform, f"platform workflow omitted required contract: {required}")
    expect("macos-appleclang" not in workflow and "windows-msvc" not in workflow,
           "pull-request CI must stay Linux only")
    release = (ROOT / ".github/workflows/release.yml").read_text(encoding="utf-8")
    for required in ("macos-arm64", "windows-x86_64", "linux-x86_64",
                     "needs: [release-control, stage-release, verify-downloaded-release]"):
        expect(required in release, f"release workflow omitted platform gate: {required}")
    expect('--history-base "$SDK_HISTORY_BASE"' in workflow and
           "--history-revision=--all" not in workflow,
           "hosted public-content must scan the delivered source plus delta metadata, not full history")
    expect('--history-base "$HISTORY_BASE"' in workflow,
           "ci-policy matrix log scan must use the delta history base")
    state_command = "run: python3 tools/verify_sdk.py --suite state"
    save_command = "run: python3 tools/verify_sdk.py --suite save"
    expect(workflow.count(state_command) == 1 and workflow.count(save_command) == 1,
           "Linux Clang lane must run each native continuation/save suite exactly once")
    state_index = workflow.index(state_command)
    save_index = workflow.index(save_command)
    state_step_start = workflow.rfind("      - name:", 0, state_index)
    next_step = workflow.find("      - name:", state_index)
    save_step_start = workflow.rfind("      - name:", 0, save_index)
    state_step = workflow[state_step_start:next_step]
    save_step_end = workflow.find("      - name:", save_index)
    save_step = workflow[save_step_start:save_step_end]
    expect(save_index > state_index and next_step == save_step_start,
           "native save suite must run immediately after the existing state suite")
    expect("if: matrix.lane == 'linux-clang'" in state_step and
           "if: matrix.lane == 'linux-clang'" in save_step,
           "native state and save suites must stay in the existing bounded Linux Clang lane")
    expect("paths:" not in workflow, "workflow-level path filters can omit the required aggregate")
    expect("pull_request_target" not in workflow and "secrets." not in workflow,
           "untrusted PR workflow must not use privileged events or secrets")
    expect("contents: write" not in workflow, "PR workflow token must remain read-only")
    expect('"${{ matrix.' not in workflow,
           "matrix values must enter runner shells through environment variables, not inline interpolation")

    releasing = (ROOT / "docs/releasing.md").read_text(encoding="utf-8")
    for required in (
        "strict up-to-date branches", "independent GSD code review", "Any head change",
        "native auto-merge", "measured merge contention", "security-review threat dispositions",
        "This local validator does not fetch GitHub receipts or grant merge",
    ):
        expect(required in releasing, f"release policy documentation omitted: {required}")
    release_workflow = (ROOT / ".github/workflows/release.yml").read_text(encoding="utf-8")
    expect(release_workflow.count("app-id: ${{ vars.RELEASE_APP_ID }}") == 3
           and "app-id: ${{ secrets.RELEASE_APP_ID }}" not in release_workflow,
           "nonsecret GitHub App ID must come from repository variables in all privileged jobs")
    expect("RELEASE_APP_ID` Actions\nvariable" in releasing,
           "release setup docs must identify the App ID as a nonsecret variable")
    expect("Upload bounded matrix verification evidence" in release_workflow
           and "if: always()" in release_workflow,
           "matrix diagnostics artifact must upload after failed verification steps")
    testing = (ROOT / "docs/testing.md").read_text(encoding="utf-8")
    for required in (
        "Darwin-26", "Apple SDK 26.5", "1,440 assertions", "9.374 seconds",
        "runner-minutes", "A new SHA requires new evidence", "rights status unknown",
        "release App", "passed the archive checks and all three downloaded consumers before publishing",
        "PROJECT-D-50", "First-time fork approval and execution remain deferred and unverified",
        "python3 tools/verify_sdk.py --suite save", "7/7 named tests",
        "2,182 reported", "881 direct documentation assertions", "235.110 seconds",
        "1,308", "Python assertion calls",
        "macOS 26.6.2 / Darwin", "25.6.0 / APFS",
    ):
        expect(required in testing, f"qualification documentation omitted: {required}")
    expect("linux-clang-fuzz" in testing,
           "testing guide must name the frontend fuzz lane")
    expect("14 required" in testing,
           "testing guide must state the 14-case frontend inventory")
    # Immutable Phase03 publication baseline; source archives need not ship the
    # later local download receipts to retain this documentation regression.
    published_source = "fdc241e0f554d61c7a270cad141fd51c2aa2b334"
    published_tag = "v0.2.1"
    expect(published_source in testing and published_tag in testing,
           "published support docs must identify the exact released source and tag")
    # Hosted observations supersede the former unknown rows only for the exact
    # recorded source and identities. Keep the release/authority boundary above.
    planning_root = ROOT / ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha"
    if not hosted and planning_root.is_dir():
        hosted_paths = sorted(planning_root.rglob("03-CI-HOSTED-RECEIPT.json"))
        expect(len(hosted_paths) == 1, "exactly one canonical hosted CI observation must be available")
        hosted_receipt = evidence.load_canonical_json(hosted_paths[0].read_bytes(),
                                                      label="hosted CI observation")
        evidence.validate_matrix_report(hosted_receipt["aggregate"]["matrix"])
        expect(hosted_receipt["source_revision"] in testing,
               "hosted support docs must name the exact observed source")
        for lane in hosted_receipt["aggregate"]["matrix"]["lanes"]:
            expect(lane["outcome"] == "pass" and all(value in testing for value in
                   (lane["lane"], lane["compiler"]["version"], lane["sdk"]["version"],
                    lane["os_image"], lane["architecture"])),
                   "passing support rows must match measured hosted identities")

    check_public_content_summary_controls()
    check_public_content_failure_diagnostics()
    public_content_cases, public_content_assertions = check_public_content_handoff()

    revision = "a" * 40
    with tempfile.TemporaryDirectory(prefix="ci-matrix-test-") as temp:
        matrix_dir = Path(temp)
        for lane in evidence.PULL_REQUEST_MATRIX_LANES:
            os_name, compiler_ids, architectures = evidence.MATRIX_LANE_IDENTITY[lane]
            row = {
                "lane": lane, "compiler": {"id": next(iter(compiler_ids)), "version": "18.1"},
                "sdk": {"name": "test-sdk", "version": "1.0"},
                "os_image": {"Linux": "ubuntu-test", "Darwin": "macos-test", "Windows": "windows-test"}[os_name],
                "os": os_name, "architecture": next(iter(architectures)), "configuration": "Debug",
                "source_revision": revision, "working_tree_dirty": False,
                "build_identity": {"cmake": "3.31", "generator": "Ninja 1.13", "fixture_sha256": "b" * 64},
                "outcome": "pass", "assertions": 3, "duration_seconds": 6.0,
                "cold_build_seconds": 1.0, "runner_id": f"runner-{lane}", "runner_minutes": 0.1,
            }
            (matrix_dir / f"{lane}.json").write_bytes(evidence.canonical_bytes(row))
        planned = {"selected_jobs": sorted(policy.REQUIRED_JOBS)}
        results = {"classify": "success", "matrix": "success", "public-content": "success",
                   "source_revision": revision,
                   "public_content_receipt": {"schema_version": 1, "suite": "public-content",
                                               "source_revision": revision, "working_tree_dirty": False,
                                               "lane_count": 1,
                                               "assertion_count": public_content_assertions,
                                               "assertion_count_basis":
                                                   "unittest.TestCase assertion/fail method calls",
                                               "control_cases": public_content_cases,
                                               "outcome": "pass", "detector_negative_only": True,
                                               "artifact_verified": True, "matrix_logs_verified": True,
                                               "coverage": {"logs_supplied": 6}}}
        aggregate = policy.assemble_aggregate(results, planned, matrix_dir)
        expect(aggregate["outcome"] == "pass", "full current-SHA matrix with positive content scan must pass")
        stale = dict(results, source_revision="c" * 40)
        expect(policy.assemble_aggregate(stale, planned, matrix_dir)["outcome"] == "fail",
               "matrix evidence from a different current SHA must fail")
        docs_plan = {"selected_jobs": [policy.DOCS_JOB]}
        docs_only = dict(results, matrix="skipped")
        docs_only.pop("public_content_receipt")
        docs_only["public_content_receipt"] = {
            "schema_version": 1, "suite": "public-content", "source_revision": revision,
            "working_tree_dirty": False, "lane_count": 1, "assertion_count": 4,
            "assertion_count_basis": "unittest.TestCase assertion/fail method calls",
            "control_cases": public_content_cases, "outcome": "pass", "detector_negative_only": True,
            "artifact_verified": True, "matrix_logs_verified": False,
        }
        expect(policy.assemble_aggregate(docs_only, docs_plan, matrix_dir)["outcome"] == "pass",
               "documented classifier skip must pass only with positive docs evidence")
    check_synthetic_lane_aggregate(revision, public_content_cases, public_content_assertions)
    check_frontend_lane_contract()
    check_corpus_ownership_and_lane_inventory()
    print("PASS: hosted CI policy contracts" if hosted else
          "PASS: conservative CI classification and aggregate controls")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
