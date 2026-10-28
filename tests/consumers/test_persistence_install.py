#!/usr/bin/env python3
"""Exercise the public persistence example from a relocated installed SDK."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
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
            "--slot", str(slot),
        )
        self.assertEqual(producer_code, 0, f"producer failed: {producer_output}")
        producer = self._record(producer_output, "producer")
        reader_code, reader_pid, reader_output = self._run_process(
            "--mode", "portable", "--role", "reader", "--slot", str(slot),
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
        self.assertNotEqual(reader_a.get("public_observation"),
                            reader_b.get("public_observation"))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--variant", choices=("static", "shared"), required=True)
    parser.add_argument("--mode", choices=("portable", "host", "faults"), required=True)
    parser.add_argument("--test", choices=("test_portable_fresh_process_consumes_save",))
    args = parser.parse_args()
    PersistenceInstallTests.variant = args.variant
    PersistenceInstallTests.mode = args.mode
    names = (args.test,) if args.test else ("test_portable_fresh_process_consumes_save",)
    suite = unittest.TestSuite(
        unittest.defaultTestLoader.loadTestsFromName(
            f"PersistenceInstallTests.{name}", module=sys.modules[__name__])
        for name in names
    )
    result = unittest.TextTestRunner(stream=sys.stdout, verbosity=2).run(suite)
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(main())
