#!/usr/bin/env python3
"""Opt-in conformance check of the private ABI mirror against the pinned header.

The driver reads GLUEYNEO_LIBFUTURO_PIN at run time. When the variable is
unset it exits 77, which CTest maps to a skipped test through
SKIP_RETURN_CODE. When it is set, the path must name the exact pin: a Git
checkout at the pin with a clean status and the recorded header size and
digest, or a pristine git-archive extraction whose installed header matches
the recorded size and digest. The driver never writes into the supplied path.

Two disposable probes are compiled into the build work directory:

* the pin probe includes libfuturo/libfuturo.h first and glueyneo/gn_lf.h
  second, which exercises the documented include order; the repository
  include directory is searched first so the supplied pin supplies only
  libfuturo/ and cannot shadow the provider header under test;
* the mirror probe includes the private namespaced mirror.

Each probe emits canonical TYPE, FIELD, ENUM, MACRO and SIG fact lines. The
mirror dump is normalized by stripping its namespace and compared with the pin
dump line by line. Compilation and execution use argument arrays only, never a
shell, and both are bounded in time and output size.
"""

from __future__ import annotations

import argparse
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import threading

PIN = "3986194fecd41c8e45f7cf0e6d9f2b618898d567"
PIN_HEADER_RELATIVE = Path("include/libfuturo/libfuturo.h")
PIN_HEADER_BYTES = 16264
PIN_HEADER_SHA256 = (
    "f02dfea378c724a1ba752ec262604d2c937cb6140f155889e5314dcc18d4bc9c"
)
SKIP_RETURN_CODE = 77
COMPILE_TIMEOUT_SECONDS = 60
RUN_TIMEOUT_SECONDS = 30
MAX_OUTPUT_BYTES = 1 << 20
MAX_DIAGNOSTIC_BYTES = 4000
# 8 TYPE + 78 FIELD + 26 ENUM + 4 SIZEOF_ENUM + 2 MACRO + 14 SIG lines.
# A regression that empties either probe must fail, not report "0 facts agree".
EXPECTED_FACT_COUNT = 132
ROOT = Path(__file__).resolve().parents[2]

RECORDS = (
    (
        "lf_create_options",
        ("struct_size", "allocate", "deallocate", "allocator_context"),
    ),
    ("lf_input", ("struct_size", "buttons")),
    (
        "lf_load_request",
        ("struct_size", "content_data", "content_size_bytes", "configuration_id"),
    ),
    (
        "lf_load_result",
        ("struct_size", "loaded", "content_size_bytes", "effective_configuration_id"),
    ),
    (
        "lf_run_request",
        (
            "struct_size",
            "work_units",
            "video_data",
            "video_capacity_bytes",
            "video_stride_bytes",
            "audio_data",
            "audio_capacity_samples",
        ),
    ),
    (
        "lf_run_result",
        (
            "struct_size",
            "requested_units",
            "actual_units",
            "overshoot_units",
            "sampled_buttons",
            "video_valid",
            "audio_valid",
            "cumulative_units",
            "core_ticks_valid",
            "cumulative_core_ticks",
            "time_unit",
            "core_tick_time_unit",
            "stop_reason",
            "video_format",
            "audio_encoding",
            "audio_layout",
            "video_width",
            "video_height",
            "audio_rate_numerator",
            "audio_rate_denominator",
            "audio_channels",
            "video_stride_bytes",
            "video_extent_bytes",
            "audio_produced_samples",
        ),
    ),
    (
        "lf_media_info",
        ("struct_size", "identity", "extent_bytes", "guest_generation"),
    ),
    (
        "lf_profile",
        (
            "struct_size",
            "profile_id",
            "core_id",
            "build_id",
            "api_revision",
            "behavior_revision",
            "input_mask",
            "max_work_units",
            "max_guest_units",
            "atomic_quantum_units",
            "max_overshoot_units",
            "time_unit",
            "input_sampling",
            "video_format",
            "audio_encoding",
            "audio_layout",
            "video_width",
            "video_height",
            "video_bytes_per_pixel",
            "audio_rate_numerator",
            "audio_rate_denominator",
            "audio_channels",
            "min_video_stride_bytes",
            "max_audio_samples_per_call",
            "media_extent_bytes",
            "max_content_bytes",
            "effective_configuration_id",
            "frame_rate_numerator",
            "frame_rate_denominator",
        ),
    ),
)

ENUM_VALUES = (
    "LF_OK",
    "LF_INVALID_ARGUMENT",
    "LF_UNSUPPORTED",
    "LF_LIMIT_EXCEEDED",
    "LF_BUFFER_TOO_SMALL",
    "LF_RESOURCE_EXHAUSTED",
    "LF_CAP_LOGICAL_INPUT",
    "LF_CAP_BOUNDED_EXECUTION",
    "LF_CAP_SOFTWARE_VIDEO",
    "LF_CAP_AUDIO",
    "LF_CAP_IN_MEMORY_MEDIA_COPY",
    "LF_CAP_SNAPSHOT",
    "LF_CAP_HARDWARE_VIDEO",
    "LF_CAP_CONCURRENT_USE",
    "LF_TIME_SYNTHETIC_STEP",
    "LF_TIME_FRAME",
    "LF_TIME_NES_HALF_MASTER_TICK",
    "LF_INPUT_AT_ADVANCE_START",
    "LF_VIDEO_GRAY8",
    "LF_VIDEO_RGB24",
    "LF_VIDEO_INDEX8",
    "LF_AUDIO_S16_NATIVE",
    "LF_AUDIO_INTERLEAVED",
    "LF_STOP_BUDGET_REACHED",
    "LF_STOP_REJECTED",
    "LF_STOP_CORE_HALTED",
)

ENUM_STORAGE = ("lf_status", "lf_capability", "lf_time_unit", "lf_stop_reason")

MACRO_VALUES = (
    "LF_MUHTARI_NTSC_V1_INPUT_CONSOLE_RESET",
    "LF_MUHTARI_NTSC_V1_INPUT_CONSOLE_SELECT",
)


class ProbeError(RuntimeError):
    pass


def fail(message: str) -> int:
    print(f"libfuturo pin conformance failed: {message}", file=sys.stderr)
    return 1


def bounded(text: str) -> str:
    if len(text) <= MAX_DIAGNOSTIC_BYTES:
        return text
    return text[:MAX_DIAGNOSTIC_BYTES] + "\n... (diagnostic truncated)"


def execute(argv: list[str], *, timeout: int) -> subprocess.CompletedProcess[str]:
    try:
        return subprocess.run(
            argv,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
    except subprocess.TimeoutExpired as error:
        raise ProbeError(f"timed out after {timeout}s: {' '.join(argv)}") from error
    except OSError as error:
        raise ProbeError(f"could not start {' '.join(argv)}: {error}") from error


def execute_bounded(
    argv: list[str], *, timeout: int
) -> subprocess.CompletedProcess[str]:
    """Run a command with a hard cap on captured output.

    The child's stdout is read incrementally and the process is killed once it
    exceeds MAX_OUTPUT_BYTES. stderr is capped at MAX_DIAGNOSTIC_BYTES and the
    excess is discarded. Both caps bound memory while the child runs; a
    capture_output call would buffer the whole stream before any check.
    """
    try:
        process = subprocess.Popen(
            argv,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
    except OSError as error:
        raise ProbeError(f"could not start {' '.join(argv)}: {error}") from error

    captured = {"stdout": bytearray(), "stderr": bytearray()}
    limits = {"stdout": MAX_OUTPUT_BYTES, "stderr": MAX_DIAGNOSTIC_BYTES}
    stdout_overflow = threading.Event()
    lock = threading.Lock()

    def drain(stream, key: str) -> None:
        limit = limits[key]
        while True:
            chunk = stream.read(4096)
            if not chunk:
                break
            with lock:
                remaining = limit - len(captured[key])
                if remaining > 0:
                    captured[key].extend(chunk[:remaining])
                exceeded = len(chunk) > remaining
            if exceeded and key == "stdout":
                stdout_overflow.set()
                process.kill()
        stream.close()

    threads = [
        threading.Thread(target=drain, args=(process.stdout, "stdout")),
        threading.Thread(target=drain, args=(process.stderr, "stderr")),
    ]
    for thread in threads:
        thread.start()
    try:
        process.wait(timeout=timeout)
    except subprocess.TimeoutExpired as error:
        process.kill()
        process.wait()
        raise ProbeError(f"timed out after {timeout}s: {' '.join(argv)}") from error
    finally:
        for thread in threads:
            thread.join()
    if stdout_overflow.is_set():
        raise ProbeError(
            f"command output exceeded {MAX_OUTPUT_BYTES} bytes: {' '.join(argv)}"
        )
    return subprocess.CompletedProcess(
        argv,
        process.returncode,
        captured["stdout"].decode("utf-8", "replace"),
        captured["stderr"].decode("utf-8", "replace"),
    )


def validate_pin_header(pin: Path) -> str | None:
    """Check the pinned header's size and digest.

    Both the Git-checkout and archive paths use this check. On a checkout the
    HEAD and clean-status checks alone are bypassable: `git update-index
    --assume-unchanged` or `--skip-worktree` hides a modified header from
    `git status --short`. The digest is the authoritative check for the one
    pin file the probe reads.
    """
    header = pin / PIN_HEADER_RELATIVE
    if header.is_symlink() or not header.is_file():
        return (
            "GLUEYNEO_LIBFUTURO_PIN: "
            f"{PIN_HEADER_RELATIVE} is not a regular file"
        )
    size = header.stat().st_size
    if size != PIN_HEADER_BYTES:
        return f"{PIN_HEADER_RELATIVE} is {size} bytes, expected {PIN_HEADER_BYTES}"
    digest = hashlib.sha256(header.read_bytes()).hexdigest()
    if digest != PIN_HEADER_SHA256:
        return (
            f"{PIN_HEADER_RELATIVE} has SHA-256 {digest}, expected "
            f"{PIN_HEADER_SHA256}"
        )
    return None


def validate_pin(pin: Path) -> str | None:
    if pin.is_symlink():
        return f"GLUEYNEO_LIBFUTURO_PIN must not be a symlink: {pin}"
    if not pin.exists():
        return f"GLUEYNEO_LIBFUTURO_PIN does not exist: {pin}"
    if not pin.is_dir():
        return f"GLUEYNEO_LIBFUTURO_PIN is not a directory: {pin}"

    git_marker = pin / ".git"
    if git_marker.exists():
        try:
            head = execute(
                ["git", "-C", str(pin), "rev-parse", "HEAD"],
                timeout=RUN_TIMEOUT_SECONDS,
            )
        except ProbeError as error:
            return str(error)
        if head.returncode != 0:
            return f"could not read the pin checkout HEAD: {bounded(head.stderr)}"
        if head.stdout.strip() != PIN:
            return (
                "GLUEYNEO_LIBFUTURO_PIN is not at the pinned revision "
                f"{PIN} (found {head.stdout.strip()})"
            )
        try:
            status = execute(
                ["git", "-C", str(pin), "status", "--short"],
                timeout=RUN_TIMEOUT_SECONDS,
            )
        except ProbeError as error:
            return str(error)
        if status.returncode != 0:
            return f"could not read the pin checkout status: {bounded(status.stderr)}"
        if status.stdout.strip():
            return "GLUEYNEO_LIBFUTURO_PIN checkout is not clean"
        return validate_pin_header(pin)

    return validate_pin_header(pin)


def signature_shapes(record) -> tuple[tuple[str, str], ...]:
    status = record("lf_status")
    instance = record("lf_instance")
    profile = record("lf_profile")
    capability = record("lf_capability")
    create_options = record("lf_create_options")
    input_record = record("lf_input")
    load_request = record("lf_load_request")
    load_result = record("lf_load_result")
    run_request = record("lf_run_request")
    run_result = record("lf_run_result")
    media_info = record("lf_media_info")
    return (
        ("lf_get_profile", f"{status} (*)(const char *, const char *, {profile} *)"),
        (
            "lf_get_capability",
            f"{status} (*)(const char *, const char *, {capability}, uint32_t *)",
        ),
        ("lf_get_snapshot_size", f"{status} (*)({instance} *, size_t *)"),
        ("lf_capture_snapshot", f"{status} (*)({instance} *, uint8_t *, size_t)"),
        (
            "lf_restore_snapshot",
            f"{status} (*)({instance} *, const uint8_t *, size_t)",
        ),
        (
            "lf_create",
            f"{status} (*)(const char *, const {create_options} *, {instance} **)",
        ),
        ("lf_destroy", f"{status} (*)({instance} **)"),
        ("lf_set_input", f"{status} (*)({instance} *, const {input_record} *)"),
        (
            "lf_load",
            f"{status} (*)({instance} *, const {load_request} *, {load_result} *)",
        ),
        (
            "lf_advance",
            f"{status} (*)({instance} *, const {run_request} *, {run_result} *)",
        ),
        (
            "lf_copy_media",
            f"{status} (*)({instance} *, uint8_t *, size_t, {media_info} *)",
        ),
        (
            "lf_import_media",
            f"{status} (*)({instance} *, const char *, const uint8_t *, size_t)",
        ),
    )


def probe_source(namespace: str) -> str:
    if namespace == "pin":
        preamble = "#include <libfuturo/libfuturo.h>\n#include <glueyneo/gn_lf.h>"
        type_prefix = ""
        enum_prefix = ""
        function_prefix = ""
    else:
        preamble = '#include "libfuturo_abi_mirror.h"'
        type_prefix = "gn_lf_mirror_"
        enum_prefix = "GN_LF_MIRROR_"
        function_prefix = "gn_lf_mirror_"

    def record(name: str) -> str:
        return type_prefix + name

    def constant(name: str) -> str:
        return enum_prefix + name

    def function(name: str) -> str:
        return function_prefix + name

    lines = [
        "/* Generated by test_libfuturo_pin_conformance.py. Disposable. */",
        "#include <stddef.h>",
        "#include <stdint.h>",
        "#include <stdio.h>",
        preamble,
        "",
        "int main(void) {",
    ]
    for record_name, fields in RECORDS:
        identifier = record(record_name)
        lines.append(
            f'  printf("TYPE %s %zu %zu\\n", "{identifier}", '
            f"sizeof({identifier}), _Alignof({identifier}));"
        )
        for field in fields:
            lines.append(
                f'  printf("FIELD %s %s %zu %zu\\n", "{identifier}", "{field}", '
                f"offsetof({identifier}, {field}), "
                f"sizeof((({identifier} *)0)->{field}));"
            )
    for enum_name in ENUM_VALUES:
        identifier = constant(enum_name)
        lines.append(
            f'  printf("ENUM %s %lld\\n", "{identifier}", '
            f"(long long){identifier});"
        )
    for record_name in ENUM_STORAGE:
        identifier = record(record_name)
        lines.append(
            f'  printf("SIZEOF_ENUM %s %zu\\n", "{identifier}", '
            f"sizeof({identifier}));"
        )
    for macro_name in MACRO_VALUES:
        identifier = constant(macro_name)
        lines.append(
            f'  printf("MACRO %s %llu\\n", "{identifier}", '
            f"(unsigned long long){identifier});"
        )
    for name, shape in signature_shapes(record):
        identifier = function(name)
        lines.append(
            f'  printf("SIG %s %d\\n", "{identifier}", '
            f"_Generic(&{identifier}, {shape}: 1, default: 0));"
        )
    for name, shape in (
        ("lf_allocate_fn", "void *(*)(void *, size_t)"),
        ("lf_deallocate_fn", "void (*)(void *, void *)"),
    ):
        identifier = record(name)
        lines.append(
            f'  printf("SIG %s %d\\n", "{identifier}", '
            f"_Generic(({identifier})0, {shape}: 1, default: 0));"
        )
    lines.append("  return 0;")
    lines.append("}")
    return "\n".join(lines) + "\n"


def compile_probe(
    compiler: str,
    include_dirs: list[Path],
    source: Path,
    executable: Path,
) -> None:
    args = [compiler]
    name = Path(compiler).name.lower()
    if name.startswith("cl") and not name.startswith("clang"):
        args += ["/std:c17", "/W4", "/WX"]
        for directory in include_dirs:
            args.append("/I" + str(directory))
        args += ["/Fe:" + str(executable), str(source)]
    else:
        args += ["-std=c17", "-Wall", "-Wextra", "-Werror"]
        for directory in include_dirs:
            args += ["-I", str(directory)]
        args += ["-o", str(executable), str(source)]
    try:
        result = execute_bounded(args, timeout=COMPILE_TIMEOUT_SECONDS)
    except ProbeError as error:
        raise ProbeError(str(error)) from error
    if result.returncode != 0:
        raise ProbeError(
            f"probe compilation failed (exit {result.returncode}):\n"
            f"{bounded(result.stderr or result.stdout)}"
        )


def run_probe(executable: Path) -> str:
    try:
        result = execute_bounded([str(executable)], timeout=RUN_TIMEOUT_SECONDS)
    except ProbeError as error:
        raise ProbeError(str(error)) from error
    if result.returncode != 0:
        raise ProbeError(
            f"probe execution failed (exit {result.returncode}):\n"
            f"{bounded(result.stderr or result.stdout)}"
        )
    return result.stdout


def normalize_mirror_line(line: str) -> str:
    # The committed mirror prefixes every identifier with its namespace
    # (gn_lf_mirror_lf_* / GN_LF_MIRROR_LF_*). Stripping that prefix yields the
    # pin's names. A literal gn_lf_mirror_ -> lf_ replacement would double the
    # lf_ because the mirror keeps the stock base name after the namespace.
    return (
        line.replace("gn_lf_mirror_lf_", "lf_")
        .replace("GN_LF_MIRROR_LF_", "LF_")
    )


def first_difference(
    expected_lines: list[str], observed_lines: list[str]
) -> tuple[int, str, str] | None:
    for index, (expected, observed) in enumerate(
        zip(expected_lines, observed_lines), start=1
    ):
        if expected != observed:
            return index, expected, observed
    if len(expected_lines) != len(observed_lines):
        index = min(len(expected_lines), len(observed_lines)) + 1
        expected = (
            expected_lines[index - 1] if index <= len(expected_lines) else "<missing>"
        )
        observed = (
            observed_lines[index - 1] if index <= len(observed_lines) else "<missing>"
        )
        return index, expected, observed
    return None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Compare the private ABI mirror with the pinned libfuturo header."
    )
    parser.add_argument("--compiler", required=True)
    parser.add_argument("--mirror", required=True, type=Path)
    parser.add_argument("--work-dir", required=True, type=Path)
    args = parser.parse_args(argv)

    pin_value = os.environ.get("GLUEYNEO_LIBFUTURO_PIN", "")
    if not pin_value:
        print(
            "libfuturo pin conformance skipped: GLUEYNEO_LIBFUTURO_PIN is not set"
        )
        return SKIP_RETURN_CODE

    pin = Path(pin_value)
    problem = validate_pin(pin)
    if problem:
        return fail(problem)

    work_dir: Path = args.work_dir
    work_dir.mkdir(parents=True, exist_ok=True)
    temp_dir = Path(tempfile.mkdtemp(prefix="probe-", dir=work_dir))
    try:
        pin_source = temp_dir / "pin_probe.c"
        mirror_source = temp_dir / "mirror_probe.c"
        pin_source.write_text(probe_source("pin"), encoding="utf-8")
        mirror_source.write_text(probe_source("mirror"), encoding="utf-8")

        pin_executable = temp_dir / "pin_probe"
        mirror_executable = temp_dir / "mirror_probe"
        # The repository include directory is searched first so the provider
        # header is always this tree's include/glueyneo/gn_lf.h. The pin
        # directory supplies only libfuturo/libfuturo.h; a supplied extraction
        # cannot shadow or redefine the provider header under test.
        compile_probe(
            args.compiler,
            [ROOT / "include", pin / "include"],
            pin_source,
            pin_executable,
        )
        compile_probe(
            args.compiler,
            [args.mirror.parent],
            mirror_source,
            mirror_executable,
        )

        pin_output = run_probe(pin_executable)
        mirror_output = run_probe(mirror_executable)
    except ProbeError as error:
        return fail(str(error))
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)

    expected_lines = pin_output.splitlines()
    observed_lines = [
        normalize_mirror_line(line) for line in mirror_output.splitlines()
    ]
    if len(expected_lines) != EXPECTED_FACT_COUNT:
        return fail(
            f"pin probe emitted {len(expected_lines)} facts, expected "
            f"{EXPECTED_FACT_COUNT}"
        )
    if len(observed_lines) != EXPECTED_FACT_COUNT:
        return fail(
            f"mirror probe emitted {len(observed_lines)} facts, expected "
            f"{EXPECTED_FACT_COUNT}"
        )
    difference = first_difference(expected_lines, observed_lines)
    if difference is not None:
        index, expected, observed = difference
        return fail(
            f"fact mismatch at line {index}:\n"
            f"  pin:    {expected}\n"
            f"  mirror: {observed}"
        )

    print(
        f"libfuturo pin conformance passed: {len(expected_lines)} facts agree "
        f"at {PIN}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
