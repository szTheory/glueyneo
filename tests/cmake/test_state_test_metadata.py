"""Check generated CTest metadata for the native state suites."""

import json
import importlib.util
import pathlib
import shutil
import subprocess
import unittest


class StateTestMetadataTests(unittest.TestCase):
    def test_state_suite_has_exact_named_cases_and_rejects_empty_evidence(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        spec = importlib.util.spec_from_file_location(
            "glueyneo_verify_sdk", root / "tools" / "verify_sdk.py")
        self.assertIsNotNone(spec)
        self.assertIsNotNone(spec.loader)
        verifier = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(verifier)

        expected = {
            "sdk_state_tracer", "sdk_state_identity", "sdk_state_ym",
            "sdk_state_machine", "sdk_state_continuation", "sdk_state_controls",
            "sdk_state_isolation", "sdk_state_repeat", "sdk_state_hostile",
            "sdk_state_oom", "sdk_state_process", "sdk_state_registration",
        }
        self.assertEqual(verifier.SUITE_LABELS.get("state"), "sdk-state")
        self.assertEqual(verifier.STATE_REQUIRED_CASES, expected)
        self.assertEqual(verifier.STATE_OPTIONAL_CASES, {"sdk_state_exchange"})

        complete_output = "\n".join(
            [f"Start {index}: {name}\n"
             "SDK_RESULT {\"outcome\":\"pass\",\"cases\":1,\"assertions\":1}"
             for index, name in enumerate(sorted(expected), start=1)] +
            [f"100% tests passed, 0 tests failed out of {len(expected)}"])
        validated = verifier.validate_state_ctest_output(complete_output)
        self.assertEqual(validated["cases"], len(expected))
        self.assertEqual(validated["assertions"], len(expected))
        self.assertEqual(set(validated["per_case_assertions"]), expected)

        missing_output = complete_output.replace(
            f"Start 1: {sorted(expected)[0]}\n"
            "SDK_RESULT {\"outcome\":\"pass\",\"cases\":1,\"assertions\":1}\n", "")
        with self.assertRaises(verifier.VerificationError):
            verifier.validate_state_ctest_output(missing_output)

        zero_output = complete_output.replace(
            "\"assertions\":1", "\"assertions\":0", 1)
        with self.assertRaises(verifier.VerificationError):
            verifier.validate_state_ctest_output(zero_output)

    def test_both_state_suites_have_bounded_state_metadata(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        build_dir = root / "build" / "sdk-debug"
        ctest = shutil.which("ctest")
        self.assertIsNotNone(ctest, "CTest must be available")

        result = subprocess.run(
            [
                ctest,
                "--test-dir",
                str(build_dir),
                "--show-only=json-v1",
                "-R",
                r"^sdk_state_(tracer|identity)$",
            ],
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        tests = {
            test["name"]: {
                prop["name"]: prop["value"]
                for prop in test.get("properties", [])
            }
            for test in json.loads(result.stdout)["tests"]
        }
        self.assertEqual(set(tests), {"sdk_state_tracer", "sdk_state_identity"})
        for name, properties in tests.items():
            with self.subTest(test=name):
                self.assertIn("sdk-state", properties.get("LABELS", []))
                self.assertEqual(properties.get("TIMEOUT"), 60.0)


if __name__ == "__main__":
    unittest.main()
