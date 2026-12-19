#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Bounded CTest driver for the public libfuturo harness.

Modes:

  sequence         Run the provider harness for both configurations, validate
                   the canonical SDK_RESULT and both traces, and emit a
                   canonical JSON result.
  native-reference Run the provider harness and the independent native
                   reference in one bounded temporary directory, compare the
                   traces with lf_compare.py, and emit a canonical JSON result.
  two-instance     Run two instances solo and interleaved in one process,
                   require the interleaved prefixes to equal the solo records
                   exactly, and prove the survivor still advances after the
                   other instance is destroyed.

The driver owns a 0o700 temporary directory, runs children without a shell
under wall/CPU/output limits with process-group kill, and removes its scratch
files before returning. It never treats a zero-case or zero-assertion run as a
pass.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_COMPARATOR = ROOT / "tests" / "libfuturo" / "lf_compare.py"
FIXTURE_MANIFEST = ROOT / "tests" / "fixture" / "rights-manifest.json"

MAX_CHILD_SECONDS = 240.0
MAX_CHILD_CPU_SECONDS = 120
MAX_CHILD_OUTPUT_BYTES = 1_048_576

XRGB_CONFIGURATION = "glueyneo-mvs-v1"
RGB24_CONFIGURATION = "glueyneo-mvs-v1-rgb24"
FRAME_COUNT = 6
EXPECTED_CASES = {"lf.harness.sequence"}

REQUIRED_ASSERTIONS = {
    "lf.harness.profile.input-mask",
    "lf.harness.profile.max-guest-units",
    "lf.harness.profile.max-work-units",
    "lf_harness.advance.short-audio-capacity",
    "lf.harness.short-audio.rejected-record",
    "lf.harness.zero-units.status",
    "lf.harness.zero-units.rejected-record",
    "lf.harness.export-a.sram",
    "lf.harness.export-b.advances-sequence",
    "lf.harness.media-copy.identity",
    "lf.harness.media-copy.sram",
    "lf_harness.save.pending-after-copy",
    "lf.harness.checked-destroy.require-kept",
    "lf.harness.checked-destroy.require-untouched",
    "lf.harness.checked-destroy.discard",
    "lf.harness.checked-destroy.discard-cleared",
    "lf.harness.checked-destroy.discard-pending",
    "lf.harness.trace.sram",
    "lf.harness.xrgb.expected-rgb24-positive",
    "lf_harness.rgb24.stride-padding",
    "lf_harness.rgb24.video-digest",
}
for _tag in ("xrgb", "rgb24"):
    for _frame in range(FRAME_COUNT):
        REQUIRED_ASSERTIONS.add(f"lf.harness.{_tag}.frame-{_frame}.padding")
        REQUIRED_ASSERTIONS.add(f"lf.harness.{_tag}.frame-{_frame}.tail")
        REQUIRED_ASSERTIONS.add(f"lf.harness.{_tag}.frame-{_frame}.audio-canary")


class DriverError(Exception):
    """The harness run or its evidence is invalid."""


def _load_comparator(path: Path):
    spec = importlib.util.spec_from_file_location("lf_compare", path)
    if spec is None or spec.loader is None:
        raise DriverError(f"could not load comparator from {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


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
        raise DriverError(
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
        "output": output.decode("utf-8", errors="replace"),
        "timed_out": timed_out,
        "overflow": overflow.is_set(),
        "seconds": time.monotonic() - started,
    }


def parse_sdk_result(output: str) -> dict:
    lines = [line for line in output.splitlines()
             if line.startswith("SDK_RESULT ")]
    if len(lines) != 1:
        raise DriverError(
            f"expected exactly one SDK_RESULT line, observed {len(lines)}")
    try:
        return json.loads(lines[0][len("SDK_RESULT "):])
    except json.JSONDecodeError as error:
        raise DriverError("SDK_RESULT is not valid JSON") from error


def parse_case_inventory(output: str) -> set[str]:
    return {
        line.split()[2]
        for line in output.splitlines()
        if line.startswith("# CASE ") and len(line.split()) >= 3
    }


def parse_assertion_inventory(output: str) -> set[str]:
    return {
        line.split()[2]
        for line in output.splitlines()
        if line.startswith("# ASSERT ") and len(line.split()) >= 3
    }


def head_revision() -> str:
    """Resolve the checked head the compiled artifacts must bind."""
    try:
        result = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT,
                                capture_output=True, text=True, timeout=60,
                                check=False)
    except (OSError, subprocess.TimeoutExpired) as error:
        raise DriverError("could not resolve the checked head") from error
    revision = result.stdout.strip()
    if (result.returncode != 0
            or re.fullmatch(r"[0-9a-f]{40}", revision) is None):
        raise DriverError("could not resolve the checked head")
    return revision


def require_sdk_result(sdk: dict) -> None:
    if sdk.get("outcome") != "pass":
        raise DriverError(f"SDK_RESULT outcome is {sdk.get('outcome')!r}")
    if not isinstance(sdk.get("cases"), int) or sdk["cases"] <= 0:
        raise DriverError("SDK_RESULT cases is not positive")
    if not isinstance(sdk.get("assertions"), int) or sdk["assertions"] <= 0:
        raise DriverError("SDK_RESULT assertions is not positive")
    identity = sdk.get("identity")
    if not isinstance(identity, dict):
        raise DriverError("SDK_RESULT identity is missing")
    if identity.get("source_revision") != head_revision()[:12]:
        raise DriverError(
            "SDK_RESULT source revision differs from the checked head")


def require_clean_child(child: dict, label: str) -> None:
    if child["timed_out"]:
        raise DriverError(f"{label} exceeded its time bound")
    if child["overflow"]:
        raise DriverError(f"{label} exceeded its output bound")
    if child["returncode"] != 0:
        raise DriverError(
            f"{label} exited {child['returncode']}:\n{child['output'][-4000:]}")


def fixture_identity() -> dict:
    try:
        manifest = json.loads(FIXTURE_MANIFEST.read_text(encoding="utf-8"))
        artifact = manifest["mvs_save_fixture"]["artifact"]
        return {
            "path": FIXTURE_MANIFEST.relative_to(ROOT).as_posix(),
            "bundle_sha256": artifact["sha256"],
            "bundle_bytes": int(artifact["bytes"]),
        }
    except (OSError, KeyError, ValueError) as error:
        raise DriverError("could not read the public fixture identity") from error


def file_identity(path: Path) -> dict:
    data = path.read_bytes()
    return {"sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data)}


def write_canonical(path: Path | None, payload: dict) -> None:
    if path is None:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(payload, sort_keys=True, separators=(",", ":")) + "\n"
    with open(path, "w", encoding="utf-8", newline="\n") as stream:
        stream.write(text)


def sequence_mode(args: argparse.Namespace) -> int:
    comparator = _load_comparator(Path(args.comparator))
    fixture = fixture_identity()
    temp_root = Path(tempfile.mkdtemp(prefix="lf-harness-"))
    os.chmod(temp_root, 0o700)
    try:
        output_dir = temp_root / "out"
        output_dir.mkdir(mode=0o700)
        child = run_child([args.harness, "sequence", "--output", str(output_dir)])
        require_clean_child(child, "lf_harness sequence")
        sdk = parse_sdk_result(child["output"])
        require_sdk_result(sdk)

        cases = parse_case_inventory(child["output"])
        if cases != EXPECTED_CASES:
            raise DriverError(
                f"case inventory differs: {sorted(cases)!r}")
        assertions = parse_assertion_inventory(child["output"])
        missing = sorted(REQUIRED_ASSERTIONS - assertions)
        if missing:
            raise DriverError(f"missing required assertions: {missing!r}")

        xrgb_path = output_dir / "provider-xrgb.trace"
        rgb24_path = output_dir / "provider-rgb24.trace"
        try:
            xrgb = comparator.parse_trace(xrgb_path)
            rgb24 = comparator.parse_trace(rgb24_path)
            if xrgb["configuration"] != XRGB_CONFIGURATION:
                raise DriverError("XRGB trace configuration is wrong")
            if rgb24["configuration"] != RGB24_CONFIGURATION:
                raise DriverError("RGB24 trace configuration is wrong")
            comparator.validate_provider_structure(xrgb)
            comparator.validate_provider_structure(rgb24)
        except (OSError, comparator.TraceError) as error:
            raise DriverError(f"provider trace is invalid: {error}") from error
        if xrgb["sram"] != rgb24["sram"]:
            raise DriverError("the two configurations wrote different SRAM")

        meta_path = output_dir / "sequence-meta.json"
        try:
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as error:
            raise DriverError("sequence-meta.json is missing or invalid") from error
        if meta.get("configurations") != [XRGB_CONFIGURATION,
                                           RGB24_CONFIGURATION]:
            raise DriverError("sequence-meta configurations differ")
        if meta.get("sub_cases") != ["lf.harness.xrgb", "lf.harness.rgb24"]:
            raise DriverError("sequence-meta sub-case inventory differs")
        if meta.get("instances") != 2:
            raise DriverError("sequence-meta instance count is not two")
        if meta.get("bundle_bytes") != fixture["bundle_bytes"]:
            raise DriverError("the harness built a different fixture byte count")
        bundle_digest = meta.get("bundle_fnv1a64")
        if (not isinstance(bundle_digest, str)
                or re.fullmatch(r"[0-9a-f]{16}", bundle_digest) is None):
            raise DriverError("sequence-meta bundle digest is missing or malformed")

        payload = {
            "schema_version": 1,
            "suite": "lf_harness_sequence",
            "mode": "sequence",
            "outcome": "pass",
            "source_revision": sdk["identity"]["source_revision"],
            "cases": sdk["cases"],
            "assertions": sdk["assertions"],
            "case_inventory": sorted(cases),
            "assertion_inventory": sorted(assertions),
            "configurations": [XRGB_CONFIGURATION, RGB24_CONFIGURATION],
            "traces": {
                xrgb_path.name: file_identity(xrgb_path),
                rgb24_path.name: file_identity(rgb24_path),
            },
            "fixture": {
                **fixture,
                "bundle_bytes_observed": meta["bundle_bytes"],
                "bundle_fnv1a64_observed": bundle_digest,
            },
            "seconds": round(child["seconds"], 3),
        }
        write_canonical(Path(args.json) if args.json else None, payload)
        print(f"LF_HARNESS_RESULT {json.dumps(payload, sort_keys=True, separators=(',', ':'))}")
        return 0
    finally:
        shutil.rmtree(temp_root, ignore_errors=True)


def native_reference_mode(args: argparse.Namespace) -> int:
    comparator_path = Path(args.comparator)
    comparator = _load_comparator(comparator_path)
    fixture = fixture_identity()
    temp_root = Path(tempfile.mkdtemp(prefix="lf-native-"))
    os.chmod(temp_root, 0o700)
    try:
        output_dir = temp_root / "out"
        output_dir.mkdir(mode=0o700)
        native_dir = temp_root / "native"
        native_dir.mkdir(mode=0o700)

        harness = run_child(
            [args.harness, "sequence", "--output", str(output_dir)])
        require_clean_child(harness, "lf_harness sequence")
        sdk = parse_sdk_result(harness["output"])
        require_sdk_result(sdk)

        native = run_child([args.native, "--output", str(native_dir)])
        require_clean_child(native, "lf_native_reference")
        native_lines = [line for line in native["output"].splitlines()
                        if line.startswith("NATIVE_RESULT ")]
        if len(native_lines) != 1:
            raise DriverError("expected exactly one NATIVE_RESULT line")
        try:
            native_result = json.loads(native_lines[0][len("NATIVE_RESULT "):])
        except json.JSONDecodeError as error:
            raise DriverError("NATIVE_RESULT is not valid JSON") from error
        if native_result.get("outcome") != "pass":
            raise DriverError("native reference outcome is not pass")
        if native_result.get("frames") != FRAME_COUNT:
            raise DriverError("native reference frame count differs")
        if not isinstance(native_result.get("assertions"), int) or \
                native_result["assertions"] <= 0:
            raise DriverError("native reference assertions are not positive")
        if native_result.get("source_revision") != head_revision()[:12]:
            raise DriverError(
                "native reference source revision differs from the checked head")

        xrgb_path = output_dir / "provider-xrgb.trace"
        rgb24_path = output_dir / "provider-rgb24.trace"
        native_path = native_dir / "native.trace"
        compare = run_child([
            sys.executable,
            str(comparator_path),
            "--provider", str(xrgb_path),
            "--provider-rgb24", str(rgb24_path),
            "--native", str(native_path),
        ])
        require_clean_child(compare, "lf_compare")
        compare_lines = [line for line in compare["output"].splitlines()
                         if line.startswith("COMPARE_RESULT ")]
        if len(compare_lines) != 1:
            raise DriverError("expected exactly one COMPARE_RESULT line")
        try:
            compare_result = json.loads(
                compare_lines[0][len("COMPARE_RESULT "):])
        except json.JSONDecodeError as error:
            raise DriverError("COMPARE_RESULT is not valid JSON") from error
        if compare_result.get("outcome") != "pass":
            raise DriverError("comparator outcome is not pass")
        if compare_result.get("compared_records") != FRAME_COUNT:
            raise DriverError("comparator compared-record count differs")

        # Re-run the strict parser in this process so a malformed file cannot
        # slip through a child that exited zero.
        try:
            xrgb = comparator.parse_trace(xrgb_path)
            rgb24 = comparator.parse_trace(rgb24_path)
            reference = comparator.parse_trace(native_path)
            comparator.validate_provider_structure(xrgb)
            comparator.validate_provider_structure(rgb24)
            comparator.validate_native_structure(reference)
        except (OSError, comparator.TraceError) as error:
            raise DriverError(f"trace is invalid: {error}") from error

        payload = {
            "schema_version": 1,
            "suite": "lf_harness_native_reference",
            "mode": "native-reference",
            "outcome": "pass",
            "source_revision": sdk["identity"]["source_revision"],
            "native_source_revision": native_result["source_revision"],
            "cases": sdk["cases"],
            "assertions": sdk["assertions"],
            "native_assertions": native_result["assertions"],
            "compared_records": compare_result["compared_records"],
            "configurations": compare_result["configurations"],
            "compared_fields": compare_result["compared_fields"],
            "traces": {
                xrgb_path.name: file_identity(xrgb_path),
                rgb24_path.name: file_identity(rgb24_path),
                native_path.name: file_identity(native_path),
            },
            "fixture": fixture,
            "seconds": round(harness["seconds"] + native["seconds"] +
                             compare["seconds"], 3),
        }
        write_canonical(Path(args.json) if args.json else None, payload)
        print(f"LF_HARNESS_RESULT {json.dumps(payload, sort_keys=True, separators=(',', ':'))}")
        return 0
    finally:
        shutil.rmtree(temp_root, ignore_errors=True)


def two_instance_mode(args: argparse.Namespace) -> int:
    """Prove two instances in one process stay isolated and the survivor runs."""
    comparator = _load_comparator(Path(args.comparator))
    temp_root = Path(tempfile.mkdtemp(prefix="lf-two-instance-"))
    os.chmod(temp_root, 0o700)
    try:
        output_dir = temp_root / "out"
        output_dir.mkdir(mode=0o700)
        child = run_child([args.harness, "two-instance", "--output-dir",
                           str(output_dir)])
        require_clean_child(child, "lf_harness two-instance")
        sdk = parse_sdk_result(child["output"])
        require_sdk_result(sdk)
        cases = parse_case_inventory(child["output"])
        if cases != {"lf.harness.two-instance"}:
            raise DriverError(f"case inventory differs: {sorted(cases)!r}")

        expected_counts = {
            "a-solo": 3,
            "b-solo": 3,
            "a-interleaved": 2,
            "b-interleaved": 3,
        }
        traces: dict[str, dict] = {}
        identities: dict[str, dict] = {}
        for name, expected in expected_counts.items():
            path = output_dir / f"{name}.trace"
            try:
                trace = comparator.parse_trace(path)
            except Exception as error:  # comparator raises its own TraceError
                raise DriverError(f"{name}.trace is invalid: {error}") from error
            if trace["configuration"] != XRGB_CONFIGURATION:
                raise DriverError(f"{name}.trace configuration differs")
            phases = [record["phase"] for record in trace["records"]]
            if phases != ["advance"] * expected:
                raise DriverError(
                    f"{name}.trace does not carry exactly {expected} advance "
                    f"records: {phases!r}")
            traces[name] = trace
            identities[f"{name}.trace"] = file_identity(path)

        solo_a = traces["a-solo"]["records"]
        solo_b = traces["b-solo"]["records"]
        interleaved_a = traces["a-interleaved"]["records"]
        interleaved_b = traces["b-interleaved"]["records"]
        for index in range(2):
            if interleaved_a[index] != solo_a[index]:
                raise DriverError(
                    f"a-interleaved record {index} differs from its solo run")
            if interleaved_b[index] != solo_b[index]:
                raise DriverError(
                    f"b-interleaved record {index} differs from its solo run")
        if interleaved_b[2] != solo_b[2]:
            raise DriverError(
                "the surviving instance's third record differs from its solo run")
        sram = {name: trace["sram"] for name, trace in traces.items()}
        if len(set(sram.values())) != 1:
            raise DriverError("the two-instance SRAM records differ")

        payload = {
            "schema_version": 1,
            "suite": "lf_harness_two_instance",
            "mode": "two-instance",
            "outcome": "pass",
            "source_revision": sdk["identity"]["source_revision"],
            "cases": sdk["cases"],
            "assertions": sdk["assertions"],
            "record_counts": expected_counts,
            "exact_equality": {
                "a_interleaved_prefix": True,
                "b_interleaved_prefix": True,
                "survivor_third_record": True,
            },
            "destroyed_instance": "a",
            "survivor_instance": "b",
            "sram": sram,
            "traces": identities,
            "seconds": round(child["seconds"], 3),
        }
        write_canonical(Path(args.json) if args.json else None, payload)
        print(f"LF_HARNESS_RESULT {json.dumps(payload, sort_keys=True, separators=(',', ':'))}")
        return 0
    finally:
        shutil.rmtree(temp_root, ignore_errors=True)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["sequence", "native-reference",
                                         "two-instance"])
    parser.add_argument("--harness", required=True)
    parser.add_argument("--native", help="native reference executable")
    parser.add_argument("--comparator", default=str(DEFAULT_COMPARATOR))
    parser.add_argument("--json", help="write the canonical result here")
    args = parser.parse_args(argv)
    try:
        if args.mode == "sequence":
            return sequence_mode(args)
        if args.mode == "two-instance":
            return two_instance_mode(args)
        if args.native is None:
            raise DriverError("native-reference mode requires --native")
        return native_reference_mode(args)
    except DriverError as error:
        failure = {
            "schema_version": 1,
            "mode": args.mode,
            "outcome": "fail",
            "error": str(error),
        }
        write_canonical(Path(args.json) if args.json else None, failure)
        print(f"LF_HARNESS_RESULT {json.dumps(failure, sort_keys=True, separators=(',', ':'))}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
