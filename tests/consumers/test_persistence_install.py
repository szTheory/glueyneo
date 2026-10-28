#!/usr/bin/env python3
"""Exercise the public persistence example from a relocated installed SDK."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import secrets
import shutil
import subprocess
import sys
import unittest

from check_package import (
    ROOT,
    build_package,
    installed_layout,
    new_work_dir,
    run,
    run_with_loader_trace,
    stage_consumer_project,
)


def _exe(build: Path, name: str) -> Path:
    return build / (name + (".exe" if sys.platform == "win32" else ""))


class PersistenceInstallTests(unittest.TestCase):
    variant = "static"
    mode = "portable"

    @classmethod
    def setUpClass(cls) -> None:
        if cls.mode not in {"portable", "host", "faults"}:
            raise ValueError(f"unknown persistence mode: {cls.mode}")
        cls.work = new_work_dir(f"persistence-{cls.variant}-{cls.mode}")
        package = build_package(cls.variant, cls.work)
        old_prefix = package["prefix"]
        cls.relocated_prefix = cls.work / "relocated" / "sdk-prefix"
        cls.relocated_prefix.parent.mkdir(parents=True)
        shutil.move(str(old_prefix), str(cls.relocated_prefix))
        if old_prefix.exists():
            raise AssertionError("original install prefix remains after relocation")
        cls.package_build = package["build_dir"]
        cls.layout = installed_layout(cls.relocated_prefix, cls.variant)
        cls.consumer_source = cls.work / "consumer-source"
        stage_consumer_project(cls.consumer_source)
        cls.consumer_build = cls.work / "consumer-build"
        cmake = shutil.which("cmake") or "cmake"
        run([
            cmake, "-G", "Ninja", "-S", str(cls.consumer_source),
            "-B", str(cls.consumer_build), "-DCMAKE_BUILD_TYPE=Release",
            "-DCMAKE_EXPORT_COMPILE_COMMANDS=ON",
            f"-DGlueyneo_DIR={cls.layout['config'].parent}",
            "-DGLUEYNEO_CONSUMER_C_SOURCE=diagnostic.c",
        ])
        run([cmake, "--build", str(cls.consumer_build), "--parallel", "2"])
        cls.persistence = _exe(cls.consumer_build, "glueyneo-installed-persistence")

    def _run_sample(self, *args: str) -> str:
        if self.variant == "shared":
            return run_with_loader_trace(self.persistence, list(args), self.layout)
        return run([str(self.persistence), *args]).stdout

    def _run_process(self, *args: str) -> tuple[int, int, str]:
        child = subprocess.Popen(
            [str(self.persistence), *args],
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
        )
        try:
            output, _ = child.communicate(timeout=30)
        except subprocess.TimeoutExpired:
            child.kill()
            output, _ = child.communicate()
            self.fail(f"persistence child exceeded 30 seconds: {output[-2000:]}")
        self.assertLessEqual(len(output.encode("utf-8")), 64 * 1024)
        return child.returncode, child.pid, output

    @staticmethod
    def _scope() -> str:
        return secrets.token_hex(16)

    def _record(self, output: str, role: str) -> dict[str, object]:
        records = [line.removeprefix("SDK_PERSISTENCE ")
                   for line in output.splitlines()
                   if line.startswith("SDK_PERSISTENCE ")]
        self.assertEqual(len(records), 1, f"{role} must emit one public persistence result")
        record = json.loads(records[0])
        self.assertEqual(record.get("role"), role)
        return record

    def _portable_pair(self, value: str, suffix: str) -> tuple[dict[str, object], dict[str, object], int, int]:
        slot = self.work / f"{suffix}.gnsave"
        producer_code, producer_pid, producer_output = self._run_process(
            "--mode", "portable", "--role", "producer", "--value", value,
            "--slot", str(slot), "--scope", self._scope(),
        )
        self.assertEqual(producer_code, 0, f"producer failed: {producer_output}")
        producer = self._record(producer_output, "producer")
        reader_code, reader_pid, reader_output = self._run_process(
            "--mode", "portable", "--role", "reader", "--slot", str(slot),
            "--scope", self._scope(),
        )
        self.assertNotEqual(producer_pid, reader_pid)
        self.assertEqual(reader_code, 0, f"reader failed: {reader_output}")
        reader = self._record(reader_output, "reader")
        return producer, reader, producer_pid, reader_pid

    def test_portable_fresh_process_consumes_save(self) -> None:
        producer_a, reader_a, producer_a_pid, reader_a_pid = self._portable_pair("A", "value-a")
        producer_b, reader_b, producer_b_pid, reader_b_pid = self._portable_pair("B", "value-b")
        self.assertNotEqual(producer_a_pid, reader_a_pid)
        self.assertNotEqual(producer_b_pid, reader_b_pid)
        self.assertEqual(producer_a.get("outcome"), "pass")
        self.assertEqual(producer_b.get("outcome"), "pass")
        self.assertEqual(reader_a.get("outcome"), "pass")
        self.assertEqual(reader_b.get("outcome"), "pass")
        self.assertEqual(reader_a.get("host_file_commit"), "not_claimed")
        self.assertEqual(reader_b.get("host_file_commit"), "not_claimed")
        self.assertEqual(reader_a.get("transfer_bytes"), 65632)
        self.assertEqual(reader_b.get("transfer_bytes"), 65632)
        self.assertGreater(reader_a.get("fixture_bytes", 0), 64 * 1024 * 1024)
        self.assertLessEqual(reader_a.get("fixture_bytes", 0),
                             64 * 1024 * 1024 + 16 + 8 * 12)
        self.assertNotEqual(reader_a.get("public_observation"),
                            reader_b.get("public_observation"))

    def test_omitted_and_wrong_import_are_detected(self) -> None:
        slot_a = self.work / "negative-a.gnsave"
        producer_code, _, producer_output = self._run_process(
            "--mode", "portable", "--role", "producer", "--value", "A",
            "--slot", str(slot_a), "--scope", self._scope(),
        )
        self.assertEqual(producer_code, 0, f"producer failed: {producer_output}")
        producer = self._record(producer_output, "producer")
        self.assertEqual(producer.get("outcome"), "pass")
        reader_a_code, _, reader_a_output = self._run_process(
            "--mode", "portable", "--role", "reader", "--slot", str(slot_a),
            "--scope", self._scope(),
        )
        self.assertEqual(reader_a_code, 0, f"reader failed: {reader_a_output}")
        reader_a = self._record(reader_a_output, "reader")
        omitted_code, _, omitted_output = self._run_process(
            "--mode", "portable", "--role", "reader", "--slot", str(slot_a),
            "--scope", self._scope(), "--no-import",
        )
        self.assertEqual(omitted_code, 0, f"omitted-import reader failed: {omitted_output}")
        omitted = self._record(omitted_output, "reader")
        self.assertNotEqual(reader_a.get("public_observation"),
                            omitted.get("public_observation"))

        slot_b = self.work / "negative-b.gnsave"
        producer_b_code, _, producer_b_output = self._run_process(
            "--mode", "portable", "--role", "producer", "--value", "B",
            "--slot", str(slot_b), "--scope", self._scope(),
        )
        self.assertEqual(producer_b_code, 0, f"producer failed: {producer_b_output}")
        reader_b_code, _, reader_b_output = self._run_process(
            "--mode", "portable", "--role", "reader", "--slot", str(slot_b),
            "--scope", self._scope(),
        )
        self.assertEqual(reader_b_code, 0, f"wrong-save reader failed: {reader_b_output}")
        reader_b = self._record(reader_b_output, "reader")
        self.assertNotEqual(reader_a.get("public_observation"),
                            reader_b.get("public_observation"))

    def test_public_example_uses_only_the_relocated_public_consumer(self) -> None:
        source = ROOT / "examples" / "persistence.c"
        contents = source.read_text(encoding="utf-8")
        includes = re.findall(r"^\s*#\s*include\s*[<\"]([^>\"]+)[>\"]",
                              contents, re.MULTILINE)
        self.assertIn("glueyneo/glueyneo.h", includes)
        self.assertEqual(len(includes), 5)
        self.assertNotIn("gn_test_", contents)
        self.assertNotIn("tests/fixture", contents)
        self.assertNotIn(str(ROOT), contents)
        self.assertEqual((self.consumer_source / "persistence.c").read_bytes(),
                         source.read_bytes())
        self.assertEqual((self.consumer_source / "public_persistence_guest.c").read_bytes(),
                         (ROOT / "tests/fixture/public_persistence_guest.c").read_bytes())
        self.assertEqual((self.consumer_source / "public_sound_guest.c").read_bytes(),
                         (ROOT / "tests/fixture/public_sound_guest.c").read_bytes())
        compile_commands = json.loads(
            (self.consumer_build / "compile_commands.json").read_text(encoding="utf-8"))
        rows = [row for row in compile_commands
                if row.get("file", "").endswith("/persistence.c")]
        self.assertEqual(len(rows), 1)
        command = json.dumps(rows[0], sort_keys=True)
        self.assertIn(str(self.relocated_prefix), command)
        for forbidden in (str(ROOT), str(self.package_build), str(self.work / "producer")):
            self.assertNotIn(forbidden, command)

    def test_publish_before_ack(self) -> None:
        with self.subTest(mode="host"):
            slot = self.work / "host-first" / "slot.gnsave"
            slot.parent.mkdir()
            code, _, output = self._run_process(
                "--mode", "host", "--role", "producer", "--value", "A",
                "--slot", str(slot), "--scope", self._scope(),
            )
            self.assertEqual(0, code, output)
            record = self._record(output, "producer")
            self.assertEqual(record.get("host_file_commit"), "committed_darwin_apfs")
            self.assertTrue(slot.is_file())
            self.assertEqual(record.get("stages"),
                             "temp-created,write,file-fullfsync,file-close,rename,"
                             "directory-open,directory-fsync,directory-close,ack")
            self.assertEqual(record.get("ack_after_publication"), True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--variant", choices=("static", "shared"), required=True)
    parser.add_argument("--mode", choices=("portable", "host", "faults"), required=True)
    parser.add_argument("--test", choices=(
        "test_portable_fresh_process_consumes_save",
        "test_omitted_and_wrong_import_are_detected",
        "test_public_example_uses_only_the_relocated_public_consumer",
        "test_publish_before_ack",
    ))
    args = parser.parse_args()
    PersistenceInstallTests.variant = args.variant
    PersistenceInstallTests.mode = args.mode
    names = (args.test,) if args.test else (
        "test_portable_fresh_process_consumes_save",
        "test_omitted_and_wrong_import_are_detected",
        "test_public_example_uses_only_the_relocated_public_consumer",
        "test_publish_before_ack",
    )
    suite = unittest.TestSuite(
        unittest.defaultTestLoader.loadTestsFromName(
            f"PersistenceInstallTests.{name}", module=sys.modules[__name__])
        for name in names
    )
    result = unittest.TextTestRunner(stream=sys.stdout, verbosity=2).run(suite)
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(main())
