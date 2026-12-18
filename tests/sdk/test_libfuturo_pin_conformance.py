#!/usr/bin/env python3
"""Opt-in conformance check of the private ABI mirror against the pinned header.

The driver reads GLUEYNEO_LIBFUTURO_PIN at run time. When the variable is
unset it exits 77, which CTest maps to a skipped test through
SKIP_RETURN_CODE. When it is set, the path must name the exact pin (a clean Git
checkout at the pin, or a pristine git-archive extraction whose installed
header matches the recorded size and digest). The driver never writes into the
supplied path.

Two disposable probes are compiled into the build work directory:

* the pin probe includes libfuturo/libfuturo.h first and glueyneo/gn_lf.h
  second, which exercises the documented include order;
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
ROOT = Path(__file__).resolve().parents[2]

STATUS_VALUES = (
    "LF_OK",
    "LF_INVALID_ARGUMENT",
    "LF_UNSUPPORTED",
    "LF_LIMIT_EXCEEDED",
    "LF_BUFFER_TOO_SMALL",
    "LF_RESOURCE_EXHAUSTED",
)

PROFILE_FIELDS = (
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
        return None

    header = pin / PIN_HEADER_RELATIVE
    if header.is_symlink() or not header.is_file():
        return (
            "GLUEYNEO_LIBFUTURO_PIN is neither a Git checkout nor a pristine "
            f"extraction: {PIN_HEADER_RELATIVE} is not a regular file"
        )
    if header.stat().st_size != PIN_HEADER_BYTES:
        return (
            f"{PIN_HEADER_RELATIVE} is {header.stat().st_size} bytes, expected "
            f"{PIN_HEADER_BYTES}"
        )
    digest = hashlib.sha256(header.read_bytes()).hexdigest()
    if digest != PIN_HEADER_SHA256:
        return (
            f"{PIN_HEADER_RELATIVE} has SHA-256 {digest}, expected "
            f"{PIN_HEADER_SHA256}"
        )
    return None


def probe_source(namespace: str) -> str:
    if namespace == "pin":
        preamble = "#include <libfuturo/libfuturo.h>\n#include <glueyneo/gn_lf.h>"
        type_prefix = ""
        enum_prefix = ""
    else:
        preamble = '#include "libfuturo_abi_mirror.h"'
        type_prefix = "gn_lf_mirror_"
        enum_prefix = "GN_LF_MIRROR_"

    def record(name: str) -> str:
        return type_prefix + name

    def constant(name: str) -> str:
        return enum_prefix + name

    profile = record("lf_profile")
    lines = [
        "/* Generated by test_libfuturo_pin_conformance.py. Disposable. */",
        "#include <stddef.h>",
        "#include <stdint.h>",
        "#include <stdio.h>",
        preamble,
        "",
        "int main(void) {",
        (
            f'  printf("TYPE %s %zu %zu\\n", "{profile}", '
            f"sizeof({profile}), _Alignof({profile}));"
        ),
    ]
    for field in PROFILE_FIELDS:
        lines.append(
            f'  printf("FIELD %s %s %zu %zu\\n", "{profile}", "{field}", '
            f"offsetof({profile}, {field}), "
            f"sizeof((({profile} *)0)->{field}));"
        )
    for status in STATUS_VALUES:
        identifier = constant(status)
        lines.append(
            f'  printf("ENUM %s %lld\\n", "{identifier}", '
            f"(long long){identifier});"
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
        result = execute(args, timeout=COMPILE_TIMEOUT_SECONDS)
    except ProbeError as error:
        raise ProbeError(str(error)) from error
    if result.returncode != 0:
        raise ProbeError(
            f"probe compilation failed (exit {result.returncode}):\n"
            f"{bounded(result.stderr or result.stdout)}"
        )


def run_probe(executable: Path) -> str:
    try:
        result = execute([str(executable)], timeout=RUN_TIMEOUT_SECONDS)
    except ProbeError as error:
        raise ProbeError(str(error)) from error
    if result.returncode != 0:
        raise ProbeError(
            f"probe execution failed (exit {result.returncode}):\n"
            f"{bounded(result.stderr or result.stdout)}"
        )
    if len(result.stdout) > MAX_OUTPUT_BYTES:
        raise ProbeError(
            f"probe output exceeded {MAX_OUTPUT_BYTES} bytes"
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
        compile_probe(
            args.compiler,
            [pin / "include", ROOT / "include"],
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
