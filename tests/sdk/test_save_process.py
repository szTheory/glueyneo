#!/usr/bin/env python3
"""Bounded process-level guest persistence regression."""

from __future__ import annotations

import argparse
import subprocess
import tempfile
import unittest
from pathlib import Path


EXPECTED = {"A": "123456789abc", "B": "a1b2c3d4e5f6"}


class SaveProcessTests(unittest.TestCase):
    runner: Path

    def run_child(self, mode: str, value: str, save_file: Path) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [str(self.runner), "--mode", mode, "--value", value,
             "--save-file", str(save_file)],
            check=False,
            capture_output=True,
            text=True,
            timeout=15,
        )

    def test_guest_output_uses_value_from_previous_process(self) -> None:
        with tempfile.TemporaryDirectory(prefix="glueyneo-save-") as directory:
            save_file = Path(directory) / "slot.gnsave"
            writer = self.run_child("write", "A", save_file)
            self.assertEqual(0, writer.returncode, writer.stdout + writer.stderr)
            writer_initial = writer.stdout.split("save.guest-output=")[-1].splitlines()[0]
            self.assertEqual("000000000000", writer_initial,
                             "save.guest-read-before-write")
            writer_values = writer.stdout.split("save.writer-readback=")[-1].splitlines()[0]
            self.assertEqual(EXPECTED["A"], writer_values, "save.guest-write")
            reader = self.run_child("read", "A", save_file)
            self.assertEqual(0, reader.returncode, reader.stdout + reader.stderr)
            writer_pid = writer.stdout.split("save.process-id=")[-1].splitlines()[0]
            reader_pid = reader.stdout.split("save.process-id=")[-1].splitlines()[0]
            self.assertNotEqual(writer_pid, reader_pid, "save.process-isolation")
            observed = reader.stdout.split("save.guest-output=")[-1].splitlines()[0]
            self.assertEqual(EXPECTED["A"], observed, "save.guest-output")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--runner", required=True, type=Path)
    parser.add_argument("--mode", choices=("process",), default="process")
    args = parser.parse_args()
    SaveProcessTests.runner = args.runner.resolve()
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(SaveProcessTests)
    return 0 if unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(main())
