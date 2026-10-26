#!/usr/bin/env python3
"""Bounded host-side supervisor for real native-state process exchange."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import signal
import struct
import subprocess
import sys
import tempfile
import threading
import time
from dataclasses import dataclass, field


ROOT = Path(__file__).resolve().parents[2]
MAX_CHILD_SECONDS = 60.0
MAX_CHILD_CPU_SECONDS = 30
MAX_CHILD_OUTPUT_BYTES = 16 * 1024
MAX_PAYLOAD_BYTES = 1024 * 1024
MAX_TRACE_BYTES = 2 * 1024 * 1024
DIAGNOSTIC_BUDGETS = [4, 8, 20, 4, 16, 8, 20, 4, 16, 8, 20, 4]
MVS_INPUTS = [0, 0x40, 0x80, 0]
PROFILE_CASES = ("mvs", "diagnostic")

IDENTITY_ROOTS = (
    "src",
    "include/glueyneo",
    "tests/sdk",
    "tests/fixture",
    "third_party/chips",
    "third_party/ymfm/src",
)
IDENTITY_EXTRA_FILES = (
    "CMakeLists.txt",
    "CMakePresets.json",
    "third_party/ymfm/NOTICE.md",
)
IDENTITY_SUFFIXES = {".c", ".h", ".cpp", ".hpp", ".py", ".json", ".md"}


class ExchangeFailure(RuntimeError):
    def __init__(self, assertion: str, report: dict[str, object]):
        super().__init__(assertion)
        self.assertion = assertion
        self.report = report


@dataclass
class ChildResult:
    command: list[str]
    returncode: int
    started_ns: int
    finished_ns: int
    output: str
    pid: int | None
    wall_seconds: float
    output_bytes: int
    timed_out: bool = False
    output_overflow: bool = False


@dataclass
class PairReport:
    profile: str
    exporter: ChildResult | None = None
    importer: ChildResult | None = None
    export_metadata: dict[str, object] = field(default_factory=dict)
    import_metadata: dict[str, object] = field(default_factory=dict)
    expected_sha256: str = ""
    actual_sha256: str = ""
    payload_sha256: str = ""
    trace_stats: dict[str, int] = field(default_factory=dict)
    passed_assertions: int = 0


def source_identity(root: Path = ROOT) -> str:
    paths: set[str] = set()
    for directory in IDENTITY_ROOTS:
        base = root / directory
        if not base.exists():
            continue
        for path in base.rglob("*"):
            if path.is_file() and path.suffix in IDENTITY_SUFFIXES:
                paths.add(path.relative_to(root).as_posix())
    paths.update(IDENTITY_EXTRA_FILES)
    material = bytearray()
    for relative in sorted(paths):
        path = root / relative
        if not path.is_file():
            continue
        file_digest = hashlib.sha256(path.read_bytes()).hexdigest()
        material.extend(f"{relative}:{file_digest}\n".encode("utf-8"))
    return hashlib.sha256(material).hexdigest()


def u32(data: bytes, offset: int) -> tuple[int, int]:
    if len(data) - offset < 4:
        raise ValueError("truncated 32-bit field")
    return struct.unpack_from(">I", data, offset)[0], offset + 4


def u64(data: bytes, offset: int) -> tuple[int, int]:
    if len(data) - offset < 8:
        raise ValueError("truncated 64-bit field")
    return struct.unpack_from(">Q", data, offset)[0], offset + 8


def parse_trace(profile: str, data: bytes) -> dict[str, int]:
    if len(data) > MAX_TRACE_BYTES or len(data) < 12:
        raise ValueError("missing or oversized trace")
    expected_magic = b"GNSM" if profile == "mvs" else b"GNSD"
    if data[:4] != expected_magic:
        raise ValueError("wrong trace profile or missing observation")
    version, offset = u32(data, 4)
    count, offset = u32(data, offset)
    if version != 1 or count == 0 or count > 16:
        raise ValueError("invalid trace header or zero observations")

    stats = {
        "observation_count": count,
        "elapsed_cycles": 0,
        "nonzero_guest_values": 0,
        "video_frames": 0,
        "video_pixels": 0,
        "video_bytes": 0,
        "nonzero_video_bytes": 0,
        "audio_frames": 0,
        "audio_samples": 0,
        "nonzero_audio_samples": 0,
    }
    if profile == "diagnostic":
        if count != len(DIAGNOSTIC_BUDGETS):
            raise ValueError("diagnostic observation count differs from schedule")
        for expected_budget in DIAGNOSTIC_BUDGETS:
            budget, offset = u64(data, offset)
            requested, offset = u64(data, offset)
            elapsed, offset = u64(data, offset)
            _overshoot, offset = u64(data, offset)
            _instructions, offset = u64(data, offset)
            for _ in range(7):
                _field, offset = u32(data, offset)
            if len(data) - offset < 1:
                raise ValueError("missing diagnostic ready observation")
            ready = data[offset]
            offset += 1
            total_cycles, offset = u64(data, offset)
            if budget != expected_budget or requested != expected_budget:
                raise ValueError("diagnostic input/result schedule mismatch")
            stats["elapsed_cycles"] += elapsed
            stats["nonzero_guest_values"] += bool(ready)
            stats["nonzero_guest_values"] += bool(total_cycles)
        if offset != len(data):
            raise ValueError("unexpected diagnostic observation bytes")
        return stats

    if profile != "mvs" or count != len(MVS_INPUTS):
        raise ValueError("unsupported MVS observation count")
    pixel_bytes_per_frame = 320 * 224 * 4
    for expected_input in MVS_INPUTS:
        input_mask, offset = u32(data, offset)
        _version, offset = u32(data, offset)
        _requested, offset = u64(data, offset)
        elapsed, offset = u64(data, offset)
        _instructions, offset = u64(data, offset)
        _frame_num, offset = u64(data, offset)
        _frame_den, offset = u64(data, offset)
        _clock_num, offset = u32(data, offset)
        _clock_den, offset = u32(data, offset)
        _reason, offset = u32(data, offset)
        _audio_format, offset = u32(data, offset)
        _sample_rate, offset = u32(data, offset)
        _channels, offset = u32(data, offset)
        generated, offset = u64(data, offset)
        discarded, offset = u64(data, offset)
        delivered, offset = u64(data, offset)
        pixels, offset = u64(data, offset)
        if len(data) - offset < 1:
            raise ValueError("missing guest effect observation")
        guest_reply = data[offset]
        offset += 1
        _total_cycles, offset = u64(data, offset)
        audio_frames, offset = u64(data, offset)
        if input_mask != expected_input or generated != delivered or discarded != 0:
            raise ValueError("MVS input or exact PCM count mismatch")
        if pixels != 320 * 224 or audio_frames != delivered:
            raise ValueError("MVS raw output count mismatch")
        if len(data) - offset < pixel_bytes_per_frame:
            raise ValueError("missing full raw video frame")
        raw_pixels = data[offset : offset + pixel_bytes_per_frame]
        offset += pixel_bytes_per_frame
        sample_bytes = audio_frames * 4
        if len(data) - offset < sample_bytes:
            raise ValueError("missing complete PCM observation")
        raw_audio = data[offset : offset + sample_bytes]
        offset += sample_bytes
        stats["elapsed_cycles"] += elapsed
        stats["video_frames"] += 1
        stats["video_pixels"] += pixels
        stats["video_bytes"] += pixel_bytes_per_frame
        stats["nonzero_video_bytes"] += sum(value != 0 for value in raw_pixels)
        stats["audio_frames"] += audio_frames
        stats["audio_samples"] += audio_frames * 2
        stats["nonzero_audio_samples"] += sum(
            int.from_bytes(raw_audio[index : index + 2], "big", signed=True) != 0
            for index in range(0, len(raw_audio), 2)
        )
        stats["nonzero_guest_values"] += guest_reply != 0
    if offset != len(data):
        raise ValueError("unexpected MVS observation bytes")
    return stats


def child_limits() -> None:
    try:
        import resource

        if hasattr(resource, "RLIMIT_CPU"):
            resource.setrlimit(resource.RLIMIT_CPU,
                               (MAX_CHILD_CPU_SECONDS,
                                MAX_CHILD_CPU_SECONDS + 1))
    except (ImportError, OSError, ValueError):
        pass


def terminate_child(child: subprocess.Popen[bytes]) -> None:
    if child.poll() is not None:
        return
    if os.name == "posix":
        try:
            os.killpg(child.pid, signal.SIGTERM)
        except ProcessLookupError:
            pass
    else:
        child.terminate()
    try:
        child.wait(timeout=2.0)
    except subprocess.TimeoutExpired:
        if os.name == "posix":
            try:
                os.killpg(child.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
        else:
            child.kill()
        child.wait()


def run_child(command: list[str]) -> ChildResult:
    started_ns = time.time_ns()
    output = bytearray()
    overflow = threading.Event()
    read_error: list[BaseException] = []
    try:
        child = subprocess.Popen(
            command,
            cwd=ROOT,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            start_new_session=(os.name == "posix"),
            preexec_fn=child_limits if os.name == "posix" else None,
        )
    except OSError as error:
        finished_ns = time.time_ns()
        return ChildResult(command, 127, started_ns, finished_ns,
                           f"could not start child: {error.__class__.__name__}",
                           None, (finished_ns - started_ns) / 1_000_000_000,
                           0)

    def read_output() -> None:
        assert child.stdout is not None
        try:
            while True:
                chunk = child.stdout.read(4096)
                if not chunk:
                    return
                if len(output) + len(chunk) > MAX_CHILD_OUTPUT_BYTES:
                    overflow.set()
                    return
                output.extend(chunk)
        except BaseException as error:  # surfaced by the supervisor below
            read_error.append(error)

    reader = threading.Thread(target=read_output, daemon=True)
    reader.start()
    deadline = time.monotonic() + MAX_CHILD_SECONDS
    timed_out = False
    while child.poll() is None:
        if overflow.is_set() or time.monotonic() >= deadline:
            timed_out = not overflow.is_set()
            terminate_child(child)
            break
        time.sleep(0.02)
    returncode = child.wait()
    reader.join(timeout=2.0)
    if child.stdout is not None:
        child.stdout.close()
    finished_ns = time.time_ns()
    decoded = output.decode("utf-8", errors="replace")
    if read_error:
        decoded += "\noutput-reader-error=" + read_error[0].__class__.__name__
    return ChildResult(command, returncode, started_ns, finished_ns, decoded,
                       child.pid, (finished_ns - started_ns) / 1_000_000_000,
                       len(output), timed_out, overflow.is_set())


def parse_child_metadata(child: ChildResult) -> dict[str, object]:
    for line in child.output.splitlines():
        if line.startswith("STATE_RESULT "):
            return json.loads(line[len("STATE_RESULT ") :])
    return {}


def fail(assertion: str, report: dict[str, object]) -> None:
    raise ExchangeFailure(assertion, report)


def require(condition: bool, assertion: str, report: dict[str, object]) -> None:
    if not condition:
        fail(assertion, report)


def ensure_trace(path: Path, profile: str, report: dict[str, object]) -> bytes:
    if not path.is_file():
        fail(f"sdk.state.process.{profile}.observation-result-present", report)
    data = path.read_bytes()
    if not data or len(data) > MAX_TRACE_BYTES:
        fail(f"sdk.state.process.{profile}.observation-result-bounded", report)
    try:
        stats = parse_trace(profile, data)
    except (ValueError, struct.error) as error:
        fail(f"sdk.state.process.{profile}.observation-valid:{error}", report)
    report["trace_stats"] = stats
    return data


def check_metadata(profile: str, mode: str, metadata: dict[str, object],
                   child: ChildResult, report: dict[str, object]) -> None:
    require(child.pid is not None and metadata.get("process_id") == child.pid,
            f"sdk.state.process.{profile}.{mode}-process-identity", report)
    require(metadata.get("mode") == mode and metadata.get("profile") == profile,
            f"sdk.state.process.{profile}.{mode}-result-identity", report)
    require(isinstance(metadata.get("assertions"), int) and
            metadata["assertions"] > 0,
            f"sdk.state.process.{profile}.{mode}-nonzero-assertions", report)
    cpu_seconds = metadata.get("cpu_seconds")
    require(isinstance(cpu_seconds, (int, float)) and
            0.0 <= float(cpu_seconds) <= MAX_CHILD_CPU_SECONDS,
            f"sdk.state.process.{profile}.{mode}-bounded-child-cpu", report)
    require(isinstance(metadata.get("observations"), int) and
            metadata["observations"] > 0,
            f"sdk.state.process.{profile}.{mode}-nonzero-observations", report)
    require(metadata.get("source_revision") not in (None, "", "unknown") and
            metadata.get("source_content_sha256") == source_identity(),
            f"sdk.state.process.{profile}.{mode}-current-source-identity", report)
    require(metadata.get("sanitizer") == "NONE",
            f"sdk.state.process.{profile}.{mode}-unsanitized-named-evidence", report)
    identity = metadata.get("media_identity_sha256")
    require(isinstance(identity, str) and re.fullmatch(r"[0-9a-f]{64}", identity),
            f"sdk.state.process.{profile}.{mode}-normalized-media-identity", report)
    if profile == "mvs":
        require(metadata.get("profile_id") == 0x4D53584D and
                metadata.get("configuration_id") == 2,
                f"sdk.state.process.mvs.{mode}-profile-config-identity", report)
    else:
        require(metadata.get("profile_id") == 1 and
                metadata.get("configuration_id") == 1,
                f"sdk.state.process.diagnostic.{mode}-profile-config-identity", report)


def run_profile_pair(runner: Path, profile: str) -> PairReport:
    report = PairReport(profile)
    summary: dict[str, object] = {"profile": profile}
    try:
        with tempfile.TemporaryDirectory(prefix="glueyneo-state-process-") as temp:
            temp_dir = Path(temp)
            payload = temp_dir / "state.bin"
            expected = temp_dir / "expected.trace"
            actual = temp_dir / "actual.trace"
            exporter = run_child([str(runner), "export", profile,
                                  str(payload), str(expected)])
            report.exporter = exporter
            report.export_metadata = parse_child_metadata(exporter)
            summary["exporter_output"] = exporter.output
            summary["exporter_returncode"] = exporter.returncode
            summary["exporter_pid"] = exporter.pid
            summary["exporter_wall_seconds"] = exporter.wall_seconds
            summary["exporter_output_bytes"] = exporter.output_bytes
            require(not exporter.output_overflow and not exporter.timed_out,
                    f"sdk.state.process.{profile}.exporter-bounded", summary)
            require(exporter.wall_seconds <= MAX_CHILD_SECONDS and
                    exporter.output_bytes <= MAX_CHILD_OUTPUT_BYTES,
                    f"sdk.state.process.{profile}.exporter-wall-output-bounds",
                    summary)
            require(exporter.returncode == 0,
                    f"sdk.state.process.{profile}.exporter-completed", summary)
            check_metadata(profile, "export", report.export_metadata,
                           exporter, summary)
            require(payload.is_file() and 0 < payload.stat().st_size <= MAX_PAYLOAD_BYTES,
                    f"sdk.state.process.{profile}.exported-payload-present-bounded",
                    summary)
            expected_bytes = ensure_trace(expected, profile, summary)
            report.expected_sha256 = hashlib.sha256(expected_bytes).hexdigest()
            report.payload_sha256 = hashlib.sha256(payload.read_bytes()).hexdigest()
            source_exit_ns = exporter.finished_ns

            importer = run_child([str(runner), "import", profile,
                                  str(payload), str(actual)])
            report.importer = importer
            report.import_metadata = parse_child_metadata(importer)
            summary["importer_output"] = importer.output
            summary["importer_returncode"] = importer.returncode
            summary["importer_pid"] = importer.pid
            summary["importer_wall_seconds"] = importer.wall_seconds
            summary["importer_output_bytes"] = importer.output_bytes
            summary["importer_started_after_exporter_exit"] = (
                importer.started_ns >= source_exit_ns and
                exporter.returncode is not None
            )
            require(importer.started_ns >= source_exit_ns and
                    exporter.returncode is not None,
                    f"sdk.state.process.{profile}.exporter-terminated-before-importer-start",
                    summary)
            require(importer.pid is not None and exporter.pid != importer.pid,
                    f"sdk.state.process.{profile}.fresh-importer-process-id", summary)
            require(not importer.output_overflow and not importer.timed_out,
                    f"sdk.state.process.{profile}.importer-bounded", summary)
            require(importer.wall_seconds <= MAX_CHILD_SECONDS and
                    importer.output_bytes <= MAX_CHILD_OUTPUT_BYTES,
                    f"sdk.state.process.{profile}.importer-wall-output-bounds",
                    summary)
            require(importer.returncode == 0,
                    f"sdk.state.process.{profile}.importer-completed", summary)
            check_metadata(profile, "import", report.import_metadata,
                           importer, summary)
            require(report.export_metadata.get("media_identity_sha256") ==
                    report.import_metadata.get("media_identity_sha256"),
                    f"sdk.state.process.{profile}.independently-loaded-media-match",
                    summary)
            actual_bytes = ensure_trace(actual, profile, summary)
            report.actual_sha256 = hashlib.sha256(actual_bytes).hexdigest()
            require(expected_bytes == actual_bytes,
                    f"sdk.state.process.{profile}.fresh-process-future-observations-exact",
                    summary)
            report.trace_stats = parse_trace(profile, actual_bytes)
            if profile == "mvs":
                require(report.trace_stats["video_frames"] > 0 and
                        report.trace_stats["nonzero_video_bytes"] > 0,
                        "sdk.state.process.mvs.full-nonzero-raw-video", summary)
                require(report.trace_stats["audio_frames"] > 0 and
                        report.trace_stats["nonzero_audio_samples"] > 0,
                        "sdk.state.process.mvs.full-nonzero-exact-pcm", summary)
            else:
                require(report.trace_stats["nonzero_guest_values"] > 0,
                        "sdk.state.process.diagnostic.guest-effects-observed",
                        summary)
            report.passed_assertions = int(report.export_metadata["assertions"]) + \
                int(report.import_metadata["assertions"]) + 10
    except ExchangeFailure as error:
        summary["failed_assertion"] = error.assertion
        summary["exporter_output"] = (report.exporter.output
                                      if report.exporter else "")
        summary["importer_output"] = (report.importer.output
                                      if report.importer else "")
        summary["exporter_returncode"] = (report.exporter.returncode
                                          if report.exporter else None)
        summary["importer_returncode"] = (report.importer.returncode
                                          if report.importer else None)
        summary["exporter_pid"] = report.exporter.pid if report.exporter else None
        summary["importer_pid"] = report.importer.pid if report.importer else None
        summary["expected_sha256"] = report.expected_sha256
        summary["actual_sha256"] = report.actual_sha256
        summary["payload_sha256"] = report.payload_sha256
        save_failure_evidence(summary, f"state-process-{profile}")
        raise
    summary.update({
        "expected_sha256": report.expected_sha256,
        "actual_sha256": report.actual_sha256,
        "payload_sha256": report.payload_sha256,
        "exporter_cpu_seconds": report.export_metadata.get("cpu_seconds"),
        "importer_cpu_seconds": report.import_metadata.get("cpu_seconds"),
        "assertions": report.passed_assertions,
        **report.trace_stats,
    })
    print("STATE_CASE " + json.dumps(summary, sort_keys=True))
    return report


def save_failure_evidence(report: dict[str, object], stem: str) -> None:
    destination = ROOT / "build" / "sdk-debug" / "state-exchange-failures"
    try:
        destination.mkdir(parents=True, exist_ok=True)
        record = dict(report)
        record["temporary_payload_and_observations"] = "cleaned by supervisor"
        path = destination / f"{stem}-{time.time_ns()}.json"
        path.write_text(json.dumps(record, sort_keys=True, indent=2) + "\n",
                        encoding="utf-8")
        print(f"STATE_FAILURE_EVIDENCE {path.relative_to(ROOT).as_posix()}",
              file=sys.stderr)
    except OSError as error:
        print(f"could not preserve failure record: {error.__class__.__name__}",
              file=sys.stderr)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-identity", action="store_true")
    parser.add_argument("--mode", choices=("process", "exchange"), default="process")
    parser.add_argument("--runner", type=Path)
    parser.add_argument("--debug-runner", type=Path)
    parser.add_argument("--release-runner", type=Path)
    args = parser.parse_args()
    if args.source_identity:
        print(source_identity())
        return 0
    if args.runner is None or not args.runner.is_file():
        if args.mode == "process":
            print("ASSERTION FAILED sdk.state.process.runner-present", file=sys.stderr)
            return 2
    if args.mode == "exchange":
        debug_runner = args.debug_runner
        release_runner = args.release_runner
        if (debug_runner is None or release_runner is None or
                not debug_runner.is_file() or not release_runner.is_file()):
            print("ASSERTION FAILED sdk.state.exchange.runners-present", file=sys.stderr)
            return 2
        if debug_runner.resolve() == release_runner.resolve():
            print("ASSERTION FAILED sdk.state.exchange.distinct-debug-release-runners",
                  file=sys.stderr)
            return 1
        print("ASSERTION FAILED sdk.state.exchange.exchange-not-implemented",
              file=sys.stderr)
        return 1
    runner = args.runner.resolve()
    try:
        reports = [run_profile_pair(runner, profile) for profile in PROFILE_CASES]
    except ExchangeFailure as error:
        print(f"ASSERTION FAILED {error.assertion}", file=sys.stderr)
        return 1
    assertion_count = sum(item.passed_assertions for item in reports)
    case_count = len(reports)
    if case_count == 0 or assertion_count == 0:
        print("ASSERTION FAILED sdk.state.process.nonzero-cases-and-assertions",
              file=sys.stderr)
        return 1
    print("STATE_EXCHANGE_RESULT " + json.dumps({
        "schema_version": 1,
        "mode": "process",
        "outcome": "pass",
        "cases": case_count,
        "assertions": assertion_count,
        "source_content_sha256": source_identity(),
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
