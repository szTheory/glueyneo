#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Bounded fresh-process supervisor for the libfuturo harness.

Channels:

  gnst  A snapshot is captured after a two-frame P1-A prefix, restored by a
        separate importer process before any continuation frame, and the four
        continuation records must match the uninterrupted control's records
        2-5 on the guest-visible projection.
  gnsv  A durable save is exported after a one-frame P1-A prefix and imported
        as a baseline before any guest execution. The four continuation records
        are compared only on the work/stop projection and the six SRAM bytes;
        the video digest is recorded as a static-fixture invariant and audio is
        never claimed.

The exporter, control and importer are distinct child processes. The importer
starts after the exporter (and control) exit. Children run without a shell under
wall, CPU and output limits with process-group kill. The driver owns a 0o700
temporary directory and removes it before returning.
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
import stat
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_COMPARATOR = ROOT / "tests" / "libfuturo" / "lf_compare.py"

MAX_CHILD_SECONDS = 120.0
MAX_CHILD_CPU_SECONDS = 60
MAX_CHILD_OUTPUT_BYTES = 1_048_576
MAX_FILE_BYTES = 64 * 1024 * 1024

XRGB_CONFIGURATION = "glueyneo-mvs-v1"
FRAME_COUNT = 6
CONTINUATION_FRAMES = 4
GNSV_SAVE_BYTES = 65_632
SAVE_HEADER_BYTES = 96
SRAM_OFFSETS = (0, 1, 0x1234, 0x1235, 0xFFFE, 0xFFFF)
EXPECTED_SRAM = "123456789abc"

# A snapshot restore resets the provider's progress counters, so `units`,
# `core_ticks` and `core_ticks_valid` are never part of the projection.
GNST_PROJECTED = (
    "status", "requested", "actual", "overshoot", "sampled", "video_valid",
    "audio_valid", "video_extent", "audio_samples", "stop", "video_xrgb",
    "video_rgb24", "audio",
)
GNSV_PROJECTED = ("status", "requested", "actual", "overshoot", "sampled",
                  "stop")
IGNORED_COUNTERS = ("units", "core_ticks", "core_ticks_valid")


class DriverError(Exception):
    """The process evidence is invalid."""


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
    started_ns = time.time_ns()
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
    finished_ns = time.time_ns()
    return {
        "command": command,
        "returncode": returncode,
        "pid": child.pid,
        "started_ns": started_ns,
        "finished_ns": finished_ns,
        "output": output.decode("utf-8", errors="replace"),
        "timed_out": timed_out,
        "overflow": overflow.is_set(),
        "seconds": time.monotonic() - started,
    }


def require_clean_child(child: dict, label: str) -> None:
    if child["timed_out"]:
        raise DriverError(f"{label} exceeded its time bound")
    if child["overflow"]:
        raise DriverError(f"{label} exceeded its output bound")
    if child["returncode"] != 0:
        raise DriverError(
            f"{label} exited {child['returncode']}:\n{child['output'][-4000:]}")


def require(condition: bool, message: str) -> None:
    if not condition:
        raise DriverError(message)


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


def parse_sdk_result(child: dict, label: str) -> dict:
    lines = [line for line in child["output"].splitlines()
             if line.startswith("SDK_RESULT ")]
    require(len(lines) == 1,
            f"{label} emitted {len(lines)} SDK_RESULT lines, expected one")
    try:
        result = json.loads(lines[0][len("SDK_RESULT "):])
    except json.JSONDecodeError as error:
        raise DriverError(f"{label} SDK_RESULT is not valid JSON") from error
    require(result.get("outcome") == "pass", f"{label} outcome is not pass")
    require(isinstance(result.get("cases"), int) and result["cases"] > 0,
            f"{label} case count is not positive")
    require(isinstance(result.get("assertions"), int) and
            result["assertions"] > 0,
            f"{label} assertion count is not positive")
    identity = result.get("identity")
    require(isinstance(identity, dict), f"{label} identity is missing")
    require(identity.get("source_revision") == head_revision()[:12],
            f"{label} source revision differs from the checked head")
    return result


def load_meta(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise DriverError(f"{path.name} is missing or invalid") from error


def require_meta(meta: dict, child: dict, mode: str, channel: str,
                 label: str) -> None:
    require(meta.get("schema_version") == 1, f"{label} meta schema differs")
    require(meta.get("suite") == "lf_harness_process",
            f"{label} meta suite differs")
    require(meta.get("mode") == mode, f"{label} meta mode differs")
    require(meta.get("channel") == channel, f"{label} meta channel differs")
    require(meta.get("pid") == child["pid"],
            f"{label} meta pid differs from the child pid")
    require(isinstance(meta.get("started_ns"), int) and
            meta["started_ns"] > 0, f"{label} start timestamp is invalid")
    require(isinstance(meta.get("finished_ns"), int) and
            meta["finished_ns"] >= meta["started_ns"],
            f"{label} finish timestamp is invalid")
    require(isinstance(meta.get("assertions"), int) and
            meta["assertions"] > 0, f"{label} assertions are not positive")
    require(meta.get("destroy_status") == 0,
            f"{label} checked destroy did not report LF_OK")
    require(isinstance(meta.get("source_revision"), str) and
            meta["source_revision"] not in ("", "unknown"),
            f"{label} source revision is missing")
    require(meta["source_revision"] == head_revision()[:12],
            f"{label} source revision differs from the checked head")


def require_regular_file(path: Path, label: str) -> os.stat_result:
    try:
        info = path.lstat()
    except OSError as error:
        raise DriverError(f"{label} is missing") from error
    require(stat.S_ISREG(info.st_mode),
            f"{label} is not a regular non-symlink file")
    require(0 < info.st_size <= MAX_FILE_BYTES,
            f"{label} size is out of bounds")
    return info


def file_identity(path: Path) -> dict:
    data = path.read_bytes()
    return {"sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data)}


def copy_private(source: Path, destination: Path) -> None:
    data = source.read_bytes()
    require(0 < len(data) <= MAX_FILE_BYTES,
            f"{source.name} is empty or oversized")
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0)
    flags |= getattr(os, "O_NOFOLLOW", 0)
    descriptor = os.open(destination, flags, 0o600)
    try:
        written = 0
        while written < len(data):
            written += os.write(descriptor, data[written:])
    finally:
        os.close(descriptor)


def parse_channel_trace(comparator, path: Path, expected_records: int,
                        label: str) -> dict:
    try:
        trace = comparator.parse_trace(path)
    except Exception as error:  # comparator raises its own TraceError
        raise DriverError(f"{label} trace is invalid: {error}") from error
    require(trace["configuration"] == XRGB_CONFIGURATION,
            f"{label} configuration differs")
    records = trace["records"]
    require([record["phase"] for record in records] ==
            ["advance"] * expected_records,
            f"{label} record inventory is not exactly {expected_records} "
            "advance records")
    return trace


def require_projection(restored: dict, control: dict, fields: tuple[str, ...],
                       index: int) -> None:
    for name in fields:
        require(restored[name] == control[name],
                f"continuation record {index} field {name}: restored "
                f"{restored[name]!r} != control {control[name]!r}")
    for name in IGNORED_COUNTERS:
        require(name not in fields,
                f"projection must ignore the provider counter {name}")


def sram_from_envelope(envelope: bytes) -> str:
    require(len(envelope) >= SAVE_HEADER_BYTES,
            "save envelope is shorter than its header")
    payload = envelope[SAVE_HEADER_BYTES:]
    return "".join(f"{payload[offset]:02x}" for offset in SRAM_OFFSETS)


def run_gnst(root: Path, harness: str, comparator) -> dict:
    export_dir = root / "gnst-export"
    control_dir = root / "gnst-control"
    import_dir = root / "gnst-import"
    for directory in (export_dir, control_dir, import_dir):
        directory.mkdir(mode=0o700)

    exporter = run_child([
        harness, "process-export", "--channel", "gnst",
        "--output-dir", str(export_dir)])
    require_clean_child(exporter, "gnst exporter")
    exporter_sdk = parse_sdk_result(exporter, "gnst exporter")
    export_meta = load_meta(export_dir / "meta.json")
    require_meta(export_meta, exporter, "process-export", "gnst",
                 "gnst exporter")
    require(export_meta["prefix_frames"] == 2,
            "gnst exporter prefix frame count differs")
    require(export_meta["discarded_pending"] == 1,
            "gnst exporter discarded_pending is not 1")
    snapshot = export_dir / "snapshot.bin"
    snapshot_info = require_regular_file(snapshot, "gnst snapshot.bin")
    require(snapshot_info.st_size == export_meta["snapshot_bytes"],
            "gnst snapshot size differs from its metadata")
    require(export_meta["snapshot_bytes"] > 0,
            "gnst snapshot size is not positive")

    control = run_child([
        harness, "process-control", "--channel", "gnst",
        "--output-dir", str(control_dir)])
    require_clean_child(control, "gnst control")
    control_sdk = parse_sdk_result(control, "gnst control")
    require(control["started_ns"] >= exporter["finished_ns"],
            "gnst control started before the exporter exited")
    control_meta = load_meta(control_dir / "meta.json")
    require_meta(control_meta, control, "process-control", "gnst",
                 "gnst control")
    require(control_meta["discarded_pending"] == 1,
            "gnst control discarded_pending is not 1")
    require(control_meta["advance_records"] == FRAME_COUNT,
            "gnst control advance record count differs")
    witness_path = control_dir / "witness.trace"
    witness_info = require_regular_file(witness_path, "gnst witness.trace")

    copy_private(snapshot, import_dir / "snapshot.bin")
    importer = run_child([
        harness, "process-import", "--channel", "gnst",
        "--output-dir", str(import_dir),
        "--witness", str(witness_path)])
    require_clean_child(importer, "gnst importer")
    importer_sdk = parse_sdk_result(importer, "gnst importer")
    require(importer["started_ns"] >= control["finished_ns"],
            "gnst importer started before the control exited")
    require(importer["pid"] != exporter["pid"],
            "gnst importer reused the exporter pid")
    require(importer["pid"] != control["pid"],
            "gnst importer reused the control pid")
    import_meta = load_meta(import_dir / "meta.json")
    require_meta(import_meta, importer, "process-import", "gnst",
                 "gnst importer")
    require(import_meta["discarded_pending"] == 1,
            "gnst importer discarded_pending is not 1")
    require(import_meta["snapshot_bytes"] == export_meta["snapshot_bytes"],
            "gnst importer restored a different snapshot size")
    require(import_meta["advance_records"] == CONTINUATION_FRAMES,
            "gnst importer advance record count differs")

    witness = parse_channel_trace(comparator, witness_path, FRAME_COUNT,
                                  "gnst witness")
    resumed_path = import_dir / "resumed.trace"
    resumed_info = require_regular_file(resumed_path, "gnst resumed.trace")
    resumed = parse_channel_trace(comparator, resumed_path,
                                  CONTINUATION_FRAMES, "gnst resumed")
    for index in range(CONTINUATION_FRAMES):
        require_projection(resumed["records"][index],
                           witness["records"][index + 2], GNST_PROJECTED,
                           index)
    require(resumed["sram"] == witness["sram"] == EXPECTED_SRAM,
            "gnst continuation SRAM differs from the control or the fixture")

    return {
        "pids": {
            "exporter": exporter["pid"],
            "control": control["pid"],
            "importer": importer["pid"],
        },
        "timestamps_ns": {
            "exporter_started": exporter["started_ns"],
            "exporter_finished": exporter["finished_ns"],
            "control_started": control["started_ns"],
            "control_finished": control["finished_ns"],
            "importer_started": importer["started_ns"],
            "importer_finished": importer["finished_ns"],
        },
        "snapshot_bytes": export_meta["snapshot_bytes"],
        "assertions": {
            "exporter": export_meta["assertions"],
            "control": control_meta["assertions"],
            "importer": import_meta["assertions"],
            "exporter_sdk": exporter_sdk["assertions"],
            "control_sdk": control_sdk["assertions"],
            "importer_sdk": importer_sdk["assertions"],
        },
        "discarded_pending": {
            "exporter": export_meta["discarded_pending"],
            "control": control_meta["discarded_pending"],
            "importer": import_meta["discarded_pending"],
        },
        "projection": {
            "fields": list(GNST_PROJECTED),
            "ignored_counters": list(IGNORED_COUNTERS),
            "compared_records": CONTINUATION_FRAMES,
            "witness_offset": 2,
        },
        "sram": resumed["sram"],
        "traces": {
            "witness.trace": {
                **file_identity(witness_path),
                "parsed_bytes": witness_info.st_size,
            },
            "resumed.trace": {
                **file_identity(resumed_path),
                "parsed_bytes": resumed_info.st_size,
            },
        },
        "files": {
            "snapshot.bin": file_identity(snapshot),
            "snapshot.bin.copy": file_identity(import_dir / "snapshot.bin"),
        },
        "seconds": round(exporter["seconds"] + control["seconds"] +
                         importer["seconds"], 3),
    }


def run_gnsv(root: Path, harness: str, comparator) -> dict:
    export_dir = root / "gnsv-export"
    control_dir = root / "gnsv-control"
    import_dir = root / "gnsv-import"
    for directory in (export_dir, control_dir, import_dir):
        directory.mkdir(mode=0o700)

    exporter = run_child([
        harness, "process-export", "--channel", "gnsv",
        "--output-dir", str(export_dir)])
    require_clean_child(exporter, "gnsv exporter")
    exporter_sdk = parse_sdk_result(exporter, "gnsv exporter")
    export_meta = load_meta(export_dir / "meta.json")
    require_meta(export_meta, exporter, "process-export", "gnsv",
                 "gnsv exporter")
    require(export_meta["prefix_frames"] == 1,
            "gnsv exporter prefix frame count differs")
    require(export_meta["discarded_pending"] == 0,
            "gnsv exporter discarded_pending is not 0 after its ack")
    save_path = export_dir / "save.bin"
    save_info = require_regular_file(save_path, "gnsv save.bin")
    require(save_info.st_size == GNSV_SAVE_BYTES,
            f"gnsv save size is {save_info.st_size}, not {GNSV_SAVE_BYTES}")
    require(export_meta["save_bytes"] == GNSV_SAVE_BYTES,
            "gnsv save metadata size differs")
    exported_sram = sram_from_envelope(save_path.read_bytes())
    require(exported_sram == EXPECTED_SRAM,
            "gnsv exported payload does not hold the fixture SRAM")

    control = run_child([
        harness, "process-control", "--channel", "gnsv",
        "--output-dir", str(control_dir)])
    require_clean_child(control, "gnsv control")
    control_sdk = parse_sdk_result(control, "gnsv control")
    require(control["started_ns"] >= exporter["finished_ns"],
            "gnsv control started before the exporter exited")
    control_meta = load_meta(control_dir / "meta.json")
    require_meta(control_meta, control, "process-control", "gnsv",
                 "gnsv control")
    require(control_meta["discarded_pending"] == 1,
            "gnsv control discarded_pending is not 1")
    require(control_meta["advance_records"] == CONTINUATION_FRAMES,
            "gnsv control advance record count differs")
    witness_path = control_dir / "witness.trace"
    witness_info = require_regular_file(witness_path, "gnsv witness.trace")

    copy_private(save_path, import_dir / "save.bin")
    importer = run_child([
        harness, "process-import", "--channel", "gnsv",
        "--output-dir", str(import_dir),
        "--witness", str(witness_path)])
    require_clean_child(importer, "gnsv importer")
    importer_sdk = parse_sdk_result(importer, "gnsv importer")
    require(importer["started_ns"] >= control["finished_ns"],
            "gnsv importer started before the control exited")
    require(importer["pid"] != exporter["pid"],
            "gnsv importer reused the exporter pid")
    require(importer["pid"] != control["pid"],
            "gnsv importer reused the control pid")
    import_meta = load_meta(import_dir / "meta.json")
    require_meta(import_meta, importer, "process-import", "gnsv",
                 "gnsv importer")
    require(import_meta["discarded_pending"] == 0,
            "gnsv importer discarded_pending is not 0")
    require(import_meta["baseline_import_before_execution"] is True,
            "gnsv baseline import is not recorded before guest execution")
    require(import_meta["save_bytes"] == GNSV_SAVE_BYTES,
            "gnsv importer read a different save size")
    require(import_meta["advance_records"] == CONTINUATION_FRAMES,
            "gnsv importer advance record count differs")

    witness = parse_channel_trace(comparator, witness_path,
                                  CONTINUATION_FRAMES, "gnsv witness")
    resumed_path = import_dir / "resumed.trace"
    resumed_info = require_regular_file(resumed_path, "gnsv resumed.trace")
    resumed = parse_channel_trace(comparator, resumed_path,
                                  CONTINUATION_FRAMES, "gnsv resumed")
    for index in range(CONTINUATION_FRAMES):
        require_projection(resumed["records"][index],
                           witness["records"][index], GNSV_PROJECTED, index)
    require(resumed["sram"] == witness["sram"] == exported_sram,
            "gnsv continuation SRAM differs from the control or import")
    # The video digest is a static-fixture invariant, not a continuation claim.
    # Audio is not compared for this channel.
    video_digests = {
        "witness": [record["video_xrgb"] for record in witness["records"]],
        "resumed": [record["video_xrgb"] for record in resumed["records"]],
    }

    return {
        "pids": {
            "exporter": exporter["pid"],
            "control": control["pid"],
            "importer": importer["pid"],
        },
        "timestamps_ns": {
            "exporter_started": exporter["started_ns"],
            "exporter_finished": exporter["finished_ns"],
            "control_started": control["started_ns"],
            "control_finished": control["finished_ns"],
            "importer_started": importer["started_ns"],
            "importer_finished": importer["finished_ns"],
        },
        "save_bytes": GNSV_SAVE_BYTES,
        "assertions": {
            "exporter": export_meta["assertions"],
            "control": control_meta["assertions"],
            "importer": import_meta["assertions"],
            "exporter_sdk": exporter_sdk["assertions"],
            "control_sdk": control_sdk["assertions"],
            "importer_sdk": importer_sdk["assertions"],
        },
        "discarded_pending": {
            "exporter": export_meta["discarded_pending"],
            "control": control_meta["discarded_pending"],
            "importer": import_meta["discarded_pending"],
        },
        "baseline_import_before_execution":
            import_meta["baseline_import_before_execution"],
        "projection": {
            "fields": list(GNSV_PROJECTED),
            "ignored_counters": list(IGNORED_COUNTERS),
            "compared_records": CONTINUATION_FRAMES,
            "audio_continuation_claimed": False,
            "video_digest_claim": "static-fixture-invariant",
        },
        "video_digests_recorded": video_digests,
        "sram": {
            "imported_payload": exported_sram,
            "control": witness["sram"],
            "resumed": resumed["sram"],
        },
        "traces": {
            "witness.trace": {
                **file_identity(witness_path),
                "parsed_bytes": witness_info.st_size,
            },
            "resumed.trace": {
                **file_identity(resumed_path),
                "parsed_bytes": resumed_info.st_size,
            },
        },
        "files": {
            "save.bin": file_identity(save_path),
            "save.bin.copy": file_identity(import_dir / "save.bin"),
        },
        "seconds": round(exporter["seconds"] + control["seconds"] +
                         importer["seconds"], 3),
    }


def write_canonical(path: Path | None, payload: dict) -> None:
    if path is None:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(payload, sort_keys=True, separators=(",", ":")) + "\n"
    with open(path, "w", encoding="utf-8", newline="\n") as stream:
        stream.write(text)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--harness", required=True)
    parser.add_argument("--channels", default="gnst,gnsv")
    parser.add_argument("--comparator", default=str(DEFAULT_COMPARATOR))
    parser.add_argument("--json", help="write the canonical result here")
    args = parser.parse_args(argv)
    channels = [channel.strip() for channel in args.channels.split(",")
                if channel.strip()]
    try:
        require(bool(channels), "no channel selected")
        require(set(channels) <= {"gnst", "gnsv"},
                f"unknown channel selection: {channels!r}")
        comparator = _load_comparator(Path(args.comparator))
        temp_root = Path(tempfile.mkdtemp(prefix="lf-harness-process-"))
        os.chmod(temp_root, 0o700)
        try:
            results = {}
            if "gnst" in channels:
                results["gnst"] = run_gnst(temp_root, args.harness, comparator)
            if "gnsv" in channels:
                results["gnsv"] = run_gnsv(temp_root, args.harness, comparator)
        finally:
            shutil.rmtree(temp_root, ignore_errors=True)
        payload = {
            "schema_version": 1,
            "suite": "lf_harness_process",
            "outcome": "pass",
            "channels": results,
        }
        write_canonical(Path(args.json) if args.json else None, payload)
        print("LF_HARNESS_PROCESS_RESULT "
              f"{json.dumps(payload, sort_keys=True, separators=(',', ':'))}")
        return 0
    except DriverError as error:
        failure = {
            "schema_version": 1,
            "suite": "lf_harness_process",
            "outcome": "fail",
            "error": str(error),
        }
        write_canonical(Path(args.json) if args.json else None, failure)
        print("LF_HARNESS_PROCESS_RESULT "
              f"{json.dumps(failure, sort_keys=True, separators=(',', ':'))}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
