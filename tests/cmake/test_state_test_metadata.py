"""Check generated CTest metadata for the native state suites."""

import json
import pathlib
import shutil
import subprocess
import unittest


class StateTestMetadataTests(unittest.TestCase):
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
