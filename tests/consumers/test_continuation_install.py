#!/usr/bin/env python3
"""Exercise the public continuation example from a relocated installed SDK."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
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


class ContinuationInstallTests(unittest.TestCase):
    variant = "static"
    mode = "instance"

    @classmethod
    def setUpClass(cls) -> None:
        if cls.mode not in {"instance", "process"}:
            raise ValueError(f"unknown continuation mode: {cls.mode}")
        cls.work = new_work_dir(f"continuation-{cls.variant}-{cls.mode}")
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
        cls.fixture = cls.work / "public-sound-mvs.bin"
        sound = _exe(cls.consumer_build, "glueyneo-installed-sound")
        if cls.variant == "shared":
            run_with_loader_trace(sound, ["--write-fixture", str(cls.fixture)], cls.layout)
        else:
            run([str(sound), "--write-fixture", str(cls.fixture)])
        if not cls.fixture.is_file() or cls.fixture.stat().st_size <= 0:
            raise AssertionError("staged original public sound fixture was not generated")
        cls.continuation = _exe(cls.consumer_build, "glueyneo-installed-continuation")

    def _run_sample(self, fixture: Path, trace: Path, expected_returncode: int = 0) -> str:
        args = [str(self.continuation), str(fixture), str(trace)]
        if self.variant == "shared":
            return run_with_loader_trace(
                self.continuation, args[1:], self.layout,
                expected_returncode=expected_returncode,
            )
        return run(args, expected_returncode=expected_returncode).stdout

    def test_installed_instance_continuation(self) -> None:
        trace = self.work / "instance.trace"
        output = self._run_sample(self.fixture, trace)
        records = [line.removeprefix("SDK_CONTINUATION ")
                   for line in output.splitlines()
                   if line.startswith("SDK_CONTINUATION ")]
        self.assertEqual(len(records), 1, "example must emit one public result record")
        result = json.loads(records[0])
        self.assertEqual(result.get("outcome"), "pass")
        self.assertEqual(result.get("case_id"), "sdk.continuation.instance")
        self.assertGreaterEqual(result.get("assertions", 0), 20)
        self.assertEqual(result.get("frames"), 3)
        self.assertGreater(result.get("elapsed_cycles", 0), 0)
        self.assertEqual(result.get("video_pixels"), 320 * 224)
        self.assertGreater(result.get("audio_frames", 0), 0)
        self.assertGreater(result.get("nonzero_audio_samples", 0), 0)
        self.assertTrue(result.get("tone") == "pass")
        self.assertTrue(result.get("fire") == "pass")
        self.assertTrue(result.get("release") == "pass")
        self.assertGreater(trace.stat().st_size, 0)

    def test_missing_fixture_and_output_failures_are_nonzero(self) -> None:
        missing = self.work / "missing-public-media.bin"
        self._run_sample(missing, self.work / "missing.trace", expected_returncode=2)
        blocked_output = self.work / "absent-directory" / "trace.bin"
        self._run_sample(self.fixture, blocked_output, expected_returncode=2)

    def test_public_only_example_has_no_checkout_or_private_dependency(self) -> None:
        source = ROOT / "examples" / "continuation.c"
        contents = source.read_text(encoding="utf-8")
        includes = re.findall(r"^\s*#\s*include\s*[<\"]([^>\"]+)[>\"]",
                              contents, re.MULTILINE)
        self.assertIn("glueyneo/glueyneo.h", includes)
        self.assertFalse(any("gn_test_" in name or "/src/" in name
                             for name in includes))
        for forbidden in ("gn_test_", "tests/fixture", "experiments/owned_cpu",
                          "third_party/", "GLUEYNEO_SOURCE_DIR"):
            self.assertNotIn(forbidden, contents)
        staged = self.consumer_source / "continuation.c"
        self.assertEqual(staged.read_bytes(), source.read_bytes())
        compile_commands = json.loads(
            (self.consumer_build / "compile_commands.json").read_text(encoding="utf-8"))
        continuation_rows = [row for row in compile_commands
                             if row.get("file", "").endswith("/continuation.c")]
        self.assertEqual(len(continuation_rows), 1)
        compile_text = json.dumps(continuation_rows[0], sort_keys=True)
        self.assertIn(str(self.relocated_prefix), compile_text)
        for forbidden in (str(ROOT), str(self.package_build), str(self.work / "producer")):
            self.assertNotIn(forbidden, compile_text)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--variant", choices=("static", "shared"), required=True)
    parser.add_argument("--mode", choices=("instance", "process"), required=True)
    args = parser.parse_args()
    ContinuationInstallTests.variant = args.variant
    ContinuationInstallTests.mode = args.mode
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(ContinuationInstallTests)
    result = unittest.TextTestRunner(stream=sys.stdout, verbosity=2).run(suite)
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(main())
