#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Exact-failure supervisor for the public libfuturo harness mutants.

The unmutated harness must pass in the same run. Each mutant executable is
compiled from the same harness sources with one ``GN_LF_MUTANT_*`` macro and
must exit 1 with exactly one failed assertion at its intended stable ID, an
expected/observed pair that differs, exactly one ``1 Tests 1 Failures 0
Ignored`` summary, and exactly one failing ``SDK_RESULT`` with one case and a
positive assertion count. ``WILL_FAIL`` alone is not accepted because a crash
or a different assertion would count as a pass.

The supervisor owns a per-run temporary directory, runs children without a
shell under wall/CPU/output limits with process-group kill, and removes its
scratch files before returning.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tests" / "sdk"))
from controls import negative_control_is_valid  # noqa: E402

MAX_CHILD_SECONDS = 300.0
MAX_CHILD_CPU_SECONDS = 120
MAX_CHILD_OUTPUT_BYTES = 1_048_576

# The stable harness assertion each mutant must fail at. Every mutant aborts
# the Unity test at its first differing check, so the ID appears once.
KNOWN_MUTANTS = {
    "swap_rb": "lf_harness.rgb24.video-digest",
    "capacity_samples": "lf_harness.advance.short-audio-capacity",
    "ack_inside_copy": "lf_harness.save.pending-after-copy",
    "ignored_stride": "lf_harness.rgb24.stride-padding",
}
EXPECTED_MUTANT_COUNT = 4


class SupervisorError(Exception):
    """The harness or a mutant did not produce the exact required outcome."""


def _child_limits(cpu_seconds: int) -> None:
    try:
        import resource
    except ImportError:  # pragma: no cover - non-POSIX
        return
    resource.setrlimit(resource.RLIMIT_CPU, (cpu_seconds, cpu_seconds))
    resource.setrlimit(resource.RLIMIT_FSIZE, (MAX_CHILD_OUTPUT_BYTES,
                                               MAX_CHILD_OUTPUT_BYTES))


def run_child(command: list[str], *, timeout: float = MAX_CHILD_SECONDS) -> dict:
    """Run one child without a shell, bounded in time, CPU and output."""
    started = time.monotonic()
    try:
        child = subprocess.Popen(
            command,
            cwd=ROOT,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            start_new_session=(os.name == "posix"),
            preexec_fn=(
                (lambda: _child_limits(MAX_CHILD_CPU_SECONDS))
                if os.name == "posix"
                else None
            ),
        )
    except OSError as error:
        raise SupervisorError(
            f"could not start {command[0]}: {error.__class__.__name__}"
        ) from error
    output = bytearray()
    overflow = threading.Event()

    def read_output() -> None:
        assert child.stdout is not None
        while True:
            chunk = child.stdout.read(4096)
            if not chunk:
                return
            if len(output) + len(chunk) > MAX_CHILD_OUTPUT_BYTES:
                overflow.set()
                return
            output.extend(chunk)

    reader = threading.Thread(target=read_output, daemon=True)
    reader.start()
    deadline = time.monotonic() + timeout
    timed_out = False
    while child.poll() is None:
        if overflow.is_set() or time.monotonic() >= deadline:
            timed_out = not overflow.is_set()
            if os.name == "posix":
                try:
                    os.killpg(child.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
            else:  # pragma: no cover - non-POSIX
                child.kill()
            break
        time.sleep(0.02)
    returncode = child.wait()
    reader.join(timeout=2.0)
    if child.stdout is not None:
        child.stdout.close()
    return {
        "command": command,
        "returncode": returncode,
        # Windows children emit CRLF; normalize so line-anchored assertion
        # regexes match the same text on every platform.
        "output": output.decode("utf-8", errors="replace")
        .replace("\r\n", "\n").replace("\r", "\n"),
        "timed_out": timed_out,
        "overflow": overflow.is_set(),
        "seconds": time.monotonic() - started,
    }


def require_clean_child(child: dict, label: str) -> None:
    if child["timed_out"]:
        raise SupervisorError(f"{label} exceeded its time bound")
    if child["overflow"]:
        raise SupervisorError(f"{label} exceeded its output bound")


def parse_sdk_result(output: str) -> dict:
    lines = [line for line in output.splitlines()
             if line.startswith("SDK_RESULT ")]
    if len(lines) != 1:
        raise SupervisorError(
            f"expected exactly one SDK_RESULT line, observed {len(lines)}")
    try:
        return json.loads(lines[0][len("SDK_RESULT "):])
    except json.JSONDecodeError as error:
        raise SupervisorError("SDK_RESULT is not valid JSON") from error


def assertion_record(output: str, assertion_id: str) -> tuple[int, int]:
    matches = [line for line in output.splitlines()
               if line.startswith(f"# ASSERT {assertion_id} ")]
    if len(matches) != 1:
        raise SupervisorError(
            f"expected one ASSERT for {assertion_id}, observed {len(matches)}")
    fields = {}
    for token in matches[0].split()[3:]:
        key, separator, value = token.partition("=")
        if separator:
            fields[key] = value
    try:
        return int(fields["expected"]), int(fields["observed"])
    except (KeyError, ValueError) as error:
        raise SupervisorError(
            f"ASSERT record for {assertion_id} is not numeric") from error


def observed_assertion_id(output: str) -> str:
    lines = [line for line in output.splitlines() if ":FAIL:" in line]
    if len(lines) != 1:
        raise SupervisorError(
            f"expected one FAIL line, observed {len(lines)}")
    # Unity prints ``...:FAIL: [Expected X Was Y:]<message>``; the message is
    # the assertion ID passed by the harness.
    message = lines[0].rsplit(":", 1)[-1].strip()
    return message or "<missing>"


def self_controls() -> int:
    """Prove the exact-failure validator rejects every weaker shape."""
    target = KNOWN_MUTANTS["swap_rb"]
    good = (
        f"# ASSERT {target} expected=10 observed=11\n"
        "1 Tests 1 Failures 0 Ignored\n"
        'SDK_RESULT {"outcome":"fail","cases":1,"assertions":1}\n'
        f"file.c:1:test:FAIL: {target}\n"
    )
    rejected = {
        "normal exit": (0, good),
        "signal": (-11, good),
        "unrelated assertion": (
            1, good.replace(target, "lf_harness.other.claim")),
        "unchanged value": (
            1, good.replace("observed=11", "observed=10")),
        "multiple failures": (
            1, good + "file.c:2:test:FAIL: unrelated\n"),
        "zero denominator": (
            1, good.replace('"assertions":1', '"assertions":0')),
        "zero cases": (
            1, good.replace("1 Tests 1 Failures", "0 Tests 1 Failures")),
    }
    for name, (returncode, output) in rejected.items():
        if negative_control_is_valid(returncode, output, target):
            raise SupervisorError(
                f"supervisor accepted malformed child outcome: {name}")
    if negative_control_is_valid(None, good, target):  # type: ignore[arg-type]
        raise SupervisorError("supervisor accepted a timed-out child")
    return len(rejected) + 1


def run_positive_control(harness: str, work: Path) -> dict:
    output_dir = work / "positive"
    output_dir.mkdir(mode=0o700)
    child = run_child([harness, "sequence", "--output", str(output_dir)])
    require_clean_child(child, "unmutated harness")
    if child["returncode"] != 0:
        raise SupervisorError(
            f"unmutated harness exited {child['returncode']}:\n"
            f"{child['output'][-4000:]}")
    if "1 Tests 0 Failures 0 Ignored" not in child["output"]:
        raise SupervisorError(
            "unmutated harness did not report exactly one passing test")
    result = parse_sdk_result(child["output"])
    if result.get("outcome") != "pass":
        raise SupervisorError(
            f"unmutated SDK_RESULT outcome is {result.get('outcome')!r}")
    if result.get("cases") != 1:
        raise SupervisorError(
            f"unmutated SDK_RESULT cases is {result.get('cases')!r}, not 1")
    if not isinstance(result.get("assertions"), int) or \
            result["assertions"] <= 0:
        raise SupervisorError(
            "unmutated SDK_RESULT assertions is not positive")
    return {
        "cases": result["cases"],
        "assertions": result["assertions"],
        "output_sha256": hashlib.sha256(
            child["output"].encode("utf-8", errors="replace")).hexdigest(),
    }


def run_mutant(name: str, path: str, expected_id: str,
               work: Path) -> dict:
    output_dir = work / f"mutant-{name}"
    output_dir.mkdir(mode=0o700)
    child = run_child([path, "sequence", "--output", str(output_dir)])
    require_clean_child(child, f"mutant {name}")
    if not negative_control_is_valid(child["returncode"], child["output"],
                                     expected_id):
        raise SupervisorError(
            f"mutant {name} did not fail its exact assertion {expected_id} "
            f"(exit {child['returncode']}):\n{child['output'][-4000:]}")
    expected, observed = assertion_record(child["output"], expected_id)
    result = parse_sdk_result(child["output"])
    return {
        "name": name,
        "expected_assertion_id": expected_id,
        "observed_assertion_id": observed_assertion_id(child["output"]),
        "expected": expected,
        "observed": observed,
        "assertions": result["assertions"],
        "returncode": child["returncode"],
        "output_sha256": hashlib.sha256(
            child["output"].encode("utf-8", errors="replace")).hexdigest(),
    }


def write_canonical(path: Path | None, payload: dict) -> None:
    if path is None:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(payload, sort_keys=True, separators=(",", ":")) + "\n"
    with open(path, "w", encoding="utf-8", newline="\n") as stream:
        stream.write(text)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--harness", required=True)
    parser.add_argument("--mutant", action="append", default=[],
                        metavar="NAME=PATH")
    parser.add_argument("--json")
    args = parser.parse_args(argv)
    mutants: list[tuple[str, str]] = []
    for entry in args.mutant:
        name, separator, path = entry.partition("=")
        if not separator or not name or not path:
            print(f"FAIL: --mutant must be NAME=PATH, got {entry!r}",
                  file=sys.stderr)
            return 1
        if name not in KNOWN_MUTANTS:
            print(f"FAIL: unknown mutant name {name!r}", file=sys.stderr)
            return 1
        mutants.append((name, path))
    names = {name for name, _ in mutants}
    if len(names) != len(mutants):
        print("FAIL: mutant names must be unique", file=sys.stderr)
        return 1
    if len(mutants) != EXPECTED_MUTANT_COUNT:
        print(f"FAIL: expected exactly {EXPECTED_MUTANT_COUNT} mutants, "
              f"observed {len(mutants)}", file=sys.stderr)
        return 1

    temp_root = Path(tempfile.mkdtemp(prefix="lf-harness-mutants-"))
    os.chmod(temp_root, 0o700)
    try:
        try:
            controls = self_controls()
            positive = run_positive_control(args.harness, temp_root)
            rows = [run_mutant(name, path, KNOWN_MUTANTS[name], temp_root)
                    for name, path in mutants]
        except SupervisorError as error:
            print(f"FAIL: {error}", file=sys.stderr)
            return 1
        payload = {
            "schema_version": 1,
            "suite": "lf_harness_mutants",
            "outcome": "pass",
            "self_controls": controls,
            "harness": positive,
            "mutants": rows,
        }
        write_canonical(Path(args.json) if args.json else None, payload)
        print("LF_HARNESS_MUTANTS_RESULT " + json.dumps(
            payload, sort_keys=True, separators=(",", ":")))
        for row in rows:
            print(f"PASS: mutant={row['name']} "
                  f"assertion={row['expected_assertion_id']} "
                  f"expected={row['expected']} observed={row['observed']} "
                  f"assertions={row['assertions']}")
        return 0
    finally:
        shutil.rmtree(temp_root, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())
