#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Execute and validate the public first-run SDK guide."""

from __future__ import annotations

import json
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest

from check_package import (
    ROOT,
    COMMAND_TIMEOUT_SECONDS,
    CheckError,
    clean_environment,
    new_work_dir,
    run,
    sha256,
    stage_documentation_project,
    validate_persistence_result_record,
)


GUIDE = ROOT / "docs" / "sdk-examples.md"
REPAIR_FLAG = re.compile(
    r"(?:^|\s)(?:-I|-L|-Wl,|CMAKE_(?:PREFIX_PATH|MODULE_PATH|C_FLAGS|CXX_FLAGS)|"
    r"(?:DYLD|LD)_LIBRARY_PATH)(?:\s|=|$)"
)


def guide_commands(variant: str, guide: Path = GUIDE) -> list[str]:
    section = "static" if variant == "static" else "shared"
    start = f"<!-- sdk-examples:{section}-commands:start -->"
    end = f"<!-- sdk-examples:{section}-commands:end -->"
    text = guide.read_text(encoding="utf-8")
    if text.count(start) != 1 or text.count(end) != 1:
        raise CheckError(f"Guide must contain exactly one {variant} command block")
    body = text.split(start, 1)[1].split(end, 1)[0]
    fenced = re.search(r"```sh\s*\n(.*?)\n```", body, re.DOTALL)
    if fenced is None:
        raise CheckError(f"Guide {variant} commands are not in one shell block")
    commands: list[str] = []
    pending = ""
    for raw_line in fenced.group(1).splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if line.endswith("\\"):
            pending += line[:-1].rstrip() + " "
            continue
        commands.append(pending + line)
        pending = ""
    if pending:
        raise CheckError(f"Guide {variant} command block ends with an incomplete line")
    if len(commands) != 14:
        raise CheckError(f"Guide {variant} command block must contain 14 commands, found {len(commands)}")
    for command in commands:
        if REPAIR_FLAG.search(command):
            raise CheckError(f"Guide command contains a manual linker/search-path repair: {command}")
    return commands


def command_argv(command: str, cwd: Path) -> list[str]:
    expanded = command.replace('"$PWD"', str(cwd)).replace("$PWD", str(cwd))
    argv = shlex.split(expanded)
    if str(ROOT) in " ".join(argv):
        raise CheckError("Guide command refers to the original source checkout")
    return argv


def result_record(output: str, prefix: str, role: str) -> dict[str, object]:
    records = [line[len(prefix):] for line in output.splitlines() if line.startswith(prefix)]
    if len(records) != 1:
        raise CheckError(f"Expected one {prefix.strip()} result record, found {len(records)}")
    try:
        record = json.loads(records[0])
    except json.JSONDecodeError as error:
        raise CheckError(f"Malformed {prefix.strip()} result record: {error}") from error
    if record.get("role") != role:
        raise CheckError(f"Expected {role} result from {prefix.strip()}, got {record}")
    return record


def blocked_network_environment() -> dict[str, str]:
    env = clean_environment()
    for name in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "http_proxy", "https_proxy", "all_proxy"):
        env[name] = "http://127.0.0.1:9"
    env["NO_PROXY"] = ""
    env["no_proxy"] = ""
    return env


class ExampleGuideCommandTests(unittest.TestCase):
    assertion_count = 0

    def __getattribute__(self, name: str):
        attribute = super().__getattribute__(name)
        if name.startswith("assert") and callable(attribute):
            def count_assertion(*args, **kwargs):
                type(self).assertion_count += 1
                return attribute(*args, **kwargs)
            return count_assertion
        return attribute

    def test_documented_commands(self) -> None:
        type(self).assertion_count = 0
        self.assertTrue(GUIDE.is_file(), "the task-oriented guide must exist at docs/sdk-examples.md")
        network_env = blocked_network_environment()
        executed = 0
        checked_records = 0
        variants: dict[str, dict[str, object]] = {}

        for variant in ("static", "shared"):
            work = new_work_dir(f"example-guide-{variant}")
            source = work / "project"
            stage_documentation_project(source)
            staged_guide = source / "docs" / "sdk-examples.md"
            self.assertEqual(staged_guide.read_bytes(), GUIDE.read_bytes())
            commands = guide_commands(variant, staged_guide)
            last_outputs: list[tuple[list[str], str]] = []
            persistence_executable: Path | None = None
            host_producer: dict[str, object] | None = None
            fixture: Path | None = None
            for command in commands:
                argv = command_argv(command, source)
                result = run(argv, cwd=source, env=network_env,
                             timeout=COMMAND_TIMEOUT_SECONDS)
                executed += 1
                last_outputs.append((argv, result.stdout))
                executable = argv[0]
                if "glueyneo-installed-sound" in executable:
                    fixture = source / argv[-1]
                    self.assertTrue(fixture.is_file(), "the public fixture command must create its input")
                    self.assertGreater(fixture.stat().st_size, 0)
                elif "glueyneo-installed-continuation" in executable:
                    role = "producer" if "--produce" in argv else "reader"
                    record = result_record(result.stdout, "SDK_CONTINUATION ", role)
                    self.assertEqual(record.get("outcome"), "pass")
                    self.assertGreater(record.get("assertions", 0), 0)
                    checked_records += 1
                elif "glueyneo-installed-persistence" in executable:
                    persistence_executable = source / executable.removeprefix("./")
                    role = argv[argv.index("--role") + 1]
                    record = result_record(result.stdout, "SDK_PERSISTENCE ", role)
                    route = validate_persistence_result_record(record)
                    if route == "portable":
                        self.assertEqual(record.get("outcome"), "pass")
                        self.assertEqual(record.get("host_file_commit"), "not_claimed")
                        self.assertGreaterEqual(record.get("fixture_bytes", 0), 60 * 1024 * 1024)
                        self.assertLess(record.get("fixture_bytes", 0), 65 * 1024 * 1024)
                    else:
                        self.assertIn(record.get("outcome"), {"pass", "unsupported"})
                        if record.get("outcome") == "unsupported":
                            self.assertEqual(record.get("host_file_commit"), "unsupported")
                            self.assertTrue(record.get("reason"))
                        else:
                            self.assertIn(record.get("host_file_commit"),
                                          {"committed_darwin_apfs", "read_only_reopen"})
                        if role == "producer":
                            host_producer = record
                    checked_records += 1

            self.assertEqual(len(last_outputs), 14)
            self.assertEqual(checked_records % 6, 0)
            self.assertIsNotNone(fixture)
            self.assertIsNotNone(persistence_executable)
            compile_db = source / f"build/examples-{variant}" / "compile_commands.json"
            self.assertTrue(compile_db.is_file(), "guide must export consumer compile commands")
            compile_text = compile_db.read_text(encoding="utf-8")
            self.assertNotIn(str(ROOT), compile_text)
            self.assertNotIn(str(source / f"build/sdk-{variant}" / "CMakeFiles"), compile_text)
            self.assertIn(str(source / f"build/install-{variant}"), compile_text)
            self._check_host_failure_outcomes(
                source, variant, persistence_executable, host_producer, network_env,
            )
            self._check_missing_helper_control(source, variant, network_env)
            variants[variant] = {
                "commands": 14,
                "fixture_bytes": fixture.stat().st_size,
                "host_outcome": (host_producer or {}).get("outcome"),
            }

        self.assertEqual(executed, 28)
        self.assertEqual(checked_records, 12)
        self.assertEqual(set(variants), {"static", "shared"})
        print("SDK_EXAMPLE_DOCS " + json.dumps({
            "schema_version": 1,
            "case_id": "sdk.docs.runnable-entry-guide",
            "outcome": "pass",
            "assertions": type(self).assertion_count,
            "commands_executed": executed,
            "result_records_checked": checked_records,
            "missing_helper_controls": 2,
            "variants": variants,
        }, sort_keys=True))

    def _check_host_failure_outcomes(
        self,
        source: Path,
        variant: str,
        executable: Path,
        producer: dict[str, object] | None,
        env: dict[str, str],
    ) -> None:
        if producer is None or producer.get("outcome") == "unsupported":
            return
        slot = source / f"build/sdk-{variant}-host/slot.gnsave"
        before = sha256(slot)
        output = run([
            str(executable), "--mode", "host", "--role", "producer", "--value", "A",
            "--slot", str(slot), "--scratch-dir", str(slot.parent),
            "--scope", "00000000000000000000000000000003",
        ], cwd=source, env=env, expected_returncode=2)
        record = result_record(output.stdout, "SDK_PERSISTENCE ", "producer")
        self.assertEqual(record.get("outcome"), "invalid")
        self.assertEqual(record.get("reason"), "slot_already_exists")
        self.assertEqual(sha256(slot), before, "refusing an existing slot must preserve its bytes")

        missing_dir = source / f"build/sdk-{variant}-failure-missing"
        missing_dir.mkdir()
        missing = missing_dir / "slot.gnsave"
        output = run([
            str(executable), "--mode", "host", "--role", "reader", "--reopen",
            "--slot", str(missing), "--scratch-dir", str(missing_dir),
            "--scope", "00000000000000000000000000000009",
        ], cwd=source, env=env, expected_returncode=2)
        record = result_record(output.stdout, "SDK_PERSISTENCE ", "reader")
        self.assertEqual((record.get("outcome"), record.get("reason")), ("invalid", "slot_missing"))

        invalid_dir = source / f"build/sdk-{variant}-failure-invalid"
        invalid_dir.mkdir()
        invalid = invalid_dir / "slot.gnsave"
        invalid.write_bytes(b"not a GNSV save")
        output = run([
            str(executable), "--mode", "host", "--role", "reader", "--reopen",
            "--slot", str(invalid), "--scratch-dir", str(invalid_dir),
            "--scope", "0000000000000000000000000000000a",
        ], cwd=source, env=env, expected_returncode=2)
        record = result_record(output.stdout, "SDK_PERSISTENCE ", "reader")
        self.assertEqual((record.get("outcome"), record.get("reason")), ("invalid", "slot_invalid"))

        malformed_dir = source / f"build/sdk-{variant}-failure-format"
        malformed_dir.mkdir()
        malformed = malformed_dir / "slot.gnsave"
        malformed.write_bytes(bytes(96 + 65536))
        output = run([
            str(executable), "--mode", "host", "--role", "reader", "--reopen",
            "--slot", str(malformed), "--scratch-dir", str(malformed_dir),
            "--scope", "0000000000000000000000000000000b",
        ], cwd=source, env=env, expected_returncode=2)
        record = result_record(output.stdout, "SDK_PERSISTENCE ", "reader")
        self.assertEqual((record.get("outcome"), record.get("reason")),
                         ("invalid", "slot_format_invalid"))

    def _check_missing_helper_control(
        self, source: Path, variant: str, env: dict[str, str],
    ) -> None:
        missing_source = new_work_dir(f"example-guide-missing-{variant}") / "project"
        stage_documentation_project(missing_source)
        withheld = missing_source / "examples" / "persistence_host.c"
        self.assertTrue(withheld.is_file(), "the guide closure must include its host writer helper")
        withheld.unlink()
        installed = source / f"build/install-{variant}"
        shutil.copytree(installed, missing_source / f"build/install-{variant}")
        configure = next(
            command for command in guide_commands(variant, source / "docs" / "sdk-examples.md")
            if "cmake -S tests/consumers" in command
        )
        build = next(
            command for command in guide_commands(variant, source / "docs" / "sdk-examples.md")
            if command.startswith("cmake --build build/examples-")
        )
        run(command_argv(configure, missing_source), cwd=missing_source, env=env)
        run(command_argv(build, missing_source), cwd=missing_source, env=env)
        target = "glueyneo-installed-persistence"
        missing_target = subprocess.run([
            shutil.which("cmake") or "cmake", "--build", f"build/examples-{variant}",
            "--target", target,
        ], cwd=missing_source, env=env, text=True,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            timeout=COMMAND_TIMEOUT_SECONDS, check=False)
        self.assertNotEqual(missing_target.returncode, 0,
                            "withholding a documented helper must remove its target")
        self.assertRegex(missing_target.stdout.lower(), r"(no rule|unknown target|could not be found)")


class ExampleGuideContractTests(unittest.TestCase):
    pass


def main() -> int:
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("commands", "contracts"), required=True)
    args = parser.parse_args()
    if args.mode == "commands":
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(ExampleGuideCommandTests)
    else:
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(ExampleGuideContractTests)
    result = unittest.TextTestRunner(stream=sys.stdout, verbosity=2).run(suite)
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(main())
