#!/usr/bin/env python3
"""Bounded process-level guest persistence regression."""

from __future__ import annotations

import argparse
import hashlib
import json
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path


EXPECTED = {"A": "123456789abc", "B": "a1b2c3d4e5f6"}
LEGACY_FIXTURE_BYTES = 67_108_976
LEGACY_FIXTURE_SHA256 = "9cefb11420e190f5902e8861f5becda1c63c7ccd988118d7d93dc814a1b36690"


class SaveProcessTests(unittest.TestCase):
    runner: Path

    def test_write_fixture_is_stable_and_preserves_legacy_identity(self) -> None:
        with tempfile.TemporaryDirectory(prefix="glueyneo-save-fixture-") as directory:
            hashes = []
            for index in range(2):
                fixture = Path(directory) / f"save-{index}.gnmv"
                result = subprocess.run(
                    [str(self.runner), "--write-fixture", str(fixture)],
                    check=False,
                    capture_output=True,
                    text=True,
                    timeout=15,
                )
                self.assertEqual(0, result.returncode,
                                 f"save.fixture-generation: {result.stdout}"
                                 f"{result.stderr}")
                self.assertEqual(LEGACY_FIXTURE_BYTES, fixture.stat().st_size,
                                 "save.fixture-size")
                hashes.append(hashlib.sha256(fixture.read_bytes()).hexdigest())
            self.assertEqual([LEGACY_FIXTURE_SHA256] * 2, hashes,
                             "save.fixture-identity")

    def run_child(
        self, mode: str, value: str, save_file: Path, *, no_import: bool = False
    ) -> subprocess.CompletedProcess[str]:
        command = [str(self.runner), "--mode", mode, "--value", value,
                   "--save-file", str(save_file)]
        if no_import:
            command.append("--no-import")
        result = subprocess.run(
            command,
            check=False,
            capture_output=True,
            text=True,
            timeout=15,
        )
        self.assertLessEqual(len(result.stdout), 1024 * 1024, "save.child-output-bound")
        self.assertLessEqual(len(result.stderr), 1024 * 1024, "save.child-error-bound")
        return result

    @staticmethod
    def observation(child: subprocess.CompletedProcess[str]) -> dict[str, object]:
        line = next((line for line in child.stdout.splitlines()
                     if line.startswith("SAVE_OBSERVATION ")), None)
        if line is None:
            raise AssertionError("save.observation missing")
        return json.loads(line.removeprefix("SAVE_OBSERVATION "))

    def test_guest_output_uses_value_from_previous_process(self) -> None:
        with tempfile.TemporaryDirectory(prefix="glueyneo-save-") as directory:
            media_identities = []
            for value in ("A", "B"):
                save_file = Path(directory) / f"slot-{value}.gnsave"
                writer = self.run_child("write", value, save_file)
                self.assertEqual(0, writer.returncode, writer.stdout + writer.stderr)
                writer_initial = writer.stdout.split("save.guest-output=")[-1].splitlines()[0]
                self.assertEqual("000000000000", writer_initial,
                                 "save.guest-read-before-write")
                writer_values = writer.stdout.split("save.writer-readback=")[-1].splitlines()[0]
                self.assertEqual(EXPECTED[value], writer_values, "save.guest-write")
                writer_pid = writer.stdout.split("save.process-id=")[-1].splitlines()[0]
                writer_observation = self.observation(writer)
                self.assertEqual("committed", writer_observation["host_outcome"])
                self.assertEqual(1, writer_observation["after_guest_dirty"])
                self.assertEqual(1, writer_observation["after_export_dirty"])
                self.assertEqual(0, writer_observation["after_ack_dirty"])
                self.assertEqual(1, writer_observation["after_ack_baseline_known"])
                self.assertEqual(1, writer_observation["reset_preserved_sram"])
                self.assertEqual(1, writer_observation["restore_branched"])
                self.assertEqual(1, writer_observation["stale_ack_preserved_dirty"])
                self.assertEqual(1, writer_observation["duplicate_ack_rejected"])
                self.assertEqual(4, writer_observation["receipt_mutation_sequence"])
                self.assertEqual(1, writer_observation["receipt_restore_branch"])
                self.assertEqual(2, writer_observation["receipt_export_sequence"])
                self.assertEqual(
                    "temp-created,write,file-fullfsync,file-close,rename,"
                    "directory-open,directory-fsync,directory-close,ack",
                    writer_observation["stages"],
                )
                envelope = save_file.read_bytes()
                media_identities.append(envelope[32:64])
                self.assertEqual(65_632, len(envelope), "save.envelope-length")
                self.assertEqual(b"GNSV", envelope[:4], "save.envelope-magic")
                self.assertEqual((1, 96, 65_632, 65_536, 1),
                                 struct.unpack(">IIIII", envelope[4:24]),
                                 "save.envelope-header")
                self.assertEqual(0, struct.unpack(">I", envelope[28:32])[0],
                                 "save.envelope-reserved")
                self.assertEqual(
                    hashlib.sha256(b"Glueyneo MVS save v1" +
                                   envelope[:64] + envelope[96:]).digest(),
                    envelope[64:96], "save.envelope-digest",
                )
                self.assertEqual(EXPECTED[value], bytes(
                    envelope[96 + offset] for offset in (0, 1, 0x1234, 0x1235,
                                                         0xFFFE, 0xFFFF)
                ).hex(), "save.envelope-payload")

                reader = self.run_child("read", value, save_file)
                self.assertEqual(0, reader.returncode, reader.stdout + reader.stderr)
                reader_pid = reader.stdout.split("save.process-id=")[-1].splitlines()[0]
                self.assertNotEqual(writer_pid, reader_pid, "save.process-isolation")
                observed = reader.stdout.split("save.guest-output=")[-1].splitlines()[0]
                self.assertEqual(EXPECTED[value], observed, "save.guest-output")
                reader_observation = self.observation(reader)
                self.assertEqual(1, reader_observation["after_import_baseline_known"])
                self.assertEqual(0, reader_observation["after_guest_dirty"])
                self.assertEqual(0, reader_observation["after_guest_startup_import_allowed"])
                self.assertEqual(1, reader_observation["closed_import_rejected"])
                self.assertEqual("read,import", reader_observation["stages"])
            self.assertEqual(media_identities[0], media_identities[1],
                             "save.shared-media-identity")

    def assert_guest_output_control_fails(
        self, child: subprocess.CompletedProcess[str]
    ) -> None:
        self.assertEqual(1, child.returncode, child.stdout + child.stderr)
        self.assertIn("ASSERTION FAILED save.guest-output", child.stderr)

    def test_no_import_control_fails_at_guest_output(self) -> None:
        with tempfile.TemporaryDirectory(prefix="glueyneo-save-no-import-") as directory:
            save_file = Path(directory) / "slot.gnsave"
            writer = self.run_child("write", "A", save_file)
            self.assertEqual(0, writer.returncode, writer.stdout + writer.stderr)
            control = self.run_child("read", "A", save_file, no_import=True)
            self.assert_guest_output_control_fails(control)

    def test_wrong_valid_value_control_fails_at_guest_output(self) -> None:
        with tempfile.TemporaryDirectory(prefix="glueyneo-save-wrong-value-") as directory:
            save_file = Path(directory) / "slot.gnsave"
            writer = self.run_child("write", "B", save_file)
            self.assertEqual(0, writer.returncode, writer.stdout + writer.stderr)
            control = self.run_child("read", "A", save_file)
            self.assert_guest_output_control_fails(control)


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
