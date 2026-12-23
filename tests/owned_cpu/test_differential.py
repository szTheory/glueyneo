"""Named controls for the test-only Musashi differential.

The differential compares two live implementations, so it has no stored golden
vector. These controls prove the three failure paths that matter: a mutated
architectural value is reported, a stale (never fired) exclusion is rejected,
and a removed required cycle exclusion surfaces a named mismatch. The
exclusions file is also validated as a sorted allowlist.
"""

from __future__ import annotations

import json
from pathlib import Path
import os
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
EXCLUSIONS = ROOT / "tests/owned_cpu/musashi_differential_exclusions.json"
DEFAULT_RUNNER = (
    ROOT / "build/owned-debug-isolated/experiments/owned_cpu/"
    "owned_cpu_musashi_differential"
)
KNOWN_FIELDS = {"registers", "sr", "pc", "ram", "cycles", "undefined_flags"}


def runner() -> Path:
    return Path(os.environ.get("OWNED_CPU_MUSASHI_DIFFERENTIAL", DEFAULT_RUNNER))


def run(arguments: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [str(runner()), *arguments],
        cwd=ROOT,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
        timeout=120,
    )


class ExclusionDocumentTests(unittest.TestCase):
    def test_exclusions_are_a_sorted_bounded_allowlist(self):
        document = json.loads(EXCLUSIONS.read_text(encoding="utf-8"))
        self.assertEqual(1, document["schema"])
        self.assertEqual(
            "Musashi-derived comparison; agreement locates disagreements and is "
            "not hardware truth",
            document["evidence_class"],
        )
        entries = document["exclusions"]
        self.assertTrue(entries)
        keys = []
        for entry in entries:
            self.assertEqual({"opcode", "field", "reason"}, set(entry))
            opcode = entry["opcode"]
            if opcode == "*":
                key = (0, "")
            else:
                self.assertRegex(opcode, r"^0x[0-9a-f]{4}$")
                key = (int(opcode, 16), entry["field"])
            self.assertIn(entry["field"], KNOWN_FIELDS)
            self.assertTrue(entry["reason"].strip())
            keys.append(key)
        self.assertEqual(keys, sorted(keys))
        self.assertEqual(len(keys), len(set(keys)))


class DifferentialControlTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not runner().is_file():
            raise unittest.SkipTest(f"differential executable is absent: {runner()}")
        cls.document = json.loads(EXCLUSIONS.read_text(encoding="utf-8"))

    def test_baseline_passes_with_every_exclusion_used(self):
        result = run(["--exclusions", str(EXCLUSIONS)])
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertIn("mismatches=0", result.stdout)
        self.assertIn("unused_exclusions=0", result.stdout)
        self.assertIn("uncovered=0", result.stdout)
        self.assertNotIn("EXCLUSION_UNUSED", result.stdout)
        self.assertNotIn("FAMILY_UNCOVERED", result.stdout)

    def test_mutated_architectural_value_is_reported(self):
        result = run(["--exclusions", str(EXCLUSIONS), "--mutate-owned-sr"])
        self.assertEqual(1, result.returncode, result.stdout + result.stderr)
        self.assertRegex(result.stdout, r"(?m)^MISMATCH \d+ \S+ opcode=[0-9a-f]{4} sr expected=")

    def test_stale_exclusion_is_rejected(self):
        document = json.loads(json.dumps(self.document))
        document["exclusions"].append(
            {"opcode": "0x4e72", "field": "cycles", "reason": "stale control entry"}
        )
        document["exclusions"].sort(key=lambda entry: (int(entry["opcode"], 16), entry["field"]))
        with tempfile.TemporaryDirectory(prefix="glueyneo-differential-") as temporary:
            path = Path(temporary) / "exclusions.json"
            path.write_text(json.dumps(document), encoding="utf-8")
            result = run(["--exclusions", str(path)])
        self.assertEqual(1, result.returncode, result.stdout + result.stderr)
        self.assertIn("EXCLUSION_UNUSED 0x4e72 cycles", result.stdout)

    def test_removed_required_exclusion_surfaces_a_named_mismatch(self):
        document = json.loads(json.dumps(self.document))
        document["exclusions"] = [
            entry for entry in document["exclusions"]
            if not (entry["opcode"] == "0xd080" and entry["field"] == "cycles")
        ]
        with tempfile.TemporaryDirectory(prefix="glueyneo-differential-") as temporary:
            path = Path(temporary) / "exclusions.json"
            path.write_text(json.dumps(document), encoding="utf-8")
            result = run(["--exclusions", str(path)])
        self.assertEqual(1, result.returncode, result.stdout + result.stderr)
        self.assertRegex(
            result.stdout,
            r"(?m)^MISMATCH \d+ add opcode=d080 cycles expected=",
        )

    def test_unsorted_exclusions_fail_closed(self):
        document = json.loads(json.dumps(self.document))
        document["exclusions"].reverse()
        with tempfile.TemporaryDirectory(prefix="glueyneo-differential-") as temporary:
            path = Path(temporary) / "exclusions.json"
            path.write_text(json.dumps(document), encoding="utf-8")
            result = run(["--exclusions", str(path)])
        self.assertEqual(2, result.returncode, result.stdout + result.stderr)
        self.assertIn("not sorted", result.stderr)


if __name__ == "__main__":
    unittest.main()
