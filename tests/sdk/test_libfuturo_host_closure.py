#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Audit the provider's host-call and linked-symbol closure.

The provider must not reach filesystem, clock, device, network or environment
services. This check scans the provider sources with the shared comment- and
literal-aware scanner, then inspects the linked library's undefined symbols.
Windows or a missing ``nm`` reports a CTest skip (77) for the symbol half; the
source half still runs and fails closed.
"""

from __future__ import annotations

import argparse
import importlib.util
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
SKIP = 77
SOURCES = ("src/libfuturo/adapter.c", "src/mvs/mvs_bundle.c")
FORBIDDEN = (
    "fopen", "freopen", "fread", "fwrite", "remove", "rename", "open", "close",
    "read", "write", "time", "clock", "gettimeofday", "socket", "connect",
    "accept", "system", "fork", "execve", "pthread_create",
    "pthread_mutex_lock", "getenv", "secure_getenv", "setenv", "putenv",
    "unsetenv",
    "CreateFileA", "CreateFileW", "ReadFile", "WriteFile", "DeleteFileA",
    "DeleteFileW", "MoveFileA", "MoveFileW", "GetSystemTime",
    "GetSystemTimeAsFileTime", "GetSystemTimePreciseAsFileTime",
    "GetTickCount", "GetTickCount64", "QueryPerformanceCounter",
    "QueryPerformanceFrequency", "timeGetTime", "GetEnvironmentVariableA",
    "GetEnvironmentVariableW", "WSAStartup", "closesocket", "getaddrinfo",
    "send", "recv", "bind", "listen", "CreateThread", "_beginthread",
    "_beginthreadex", "CreateMutexA", "CreateMutexW", "WaitForSingleObject",
    "WaitForMultipleObjects", "EnterCriticalSection",
    "AcquireSRWLockExclusive", "AcquireSRWLockShared", "Sleep", "SleepEx",
    "SwitchToThread",
)
NAMES = "|".join(FORBIDDEN)
CALL = re.compile(r"(?:^|[^A-Za-z0-9_])(" + NAMES + r")\s*\(")


class AuditError(Exception):
    """A named failing source file, symbol or inspection step."""


def _host_tool():
    """Load the shared comment/literal-aware host scanner without running it."""
    path = ROOT / "tests/tools/check_runtime_host.py"
    spec = importlib.util.spec_from_file_location(
        "glueyneo_host_closure_tool", path)
    if spec is None or spec.loader is None:
        raise AuditError(f"cannot load {path.relative_to(ROOT).as_posix()}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _platform() -> str:
    if sys.platform == "darwin":
        return "darwin"
    if sys.platform in {"win32", "cygwin", "msys"}:
        return "windows"
    return "linux"


def scan_sources(root: Path) -> int:
    host = _host_tool()
    for relative in SOURCES:
        path = root / relative
        try:
            text = path.read_text(encoding="utf-8")
        except OSError as error:
            raise AuditError(
                f"cannot read {relative}: {type(error).__name__}") from error
        if not host.has_host_call(text, NAMES, cpp=False):
            continue
        match = CALL.search(host._without_c_comments(text))
        found = match.group(1) if match is not None else "forbidden call"
        raise AuditError(f"{relative} contains a forbidden host call: {found}")
    return len(SOURCES)


def _forbidden_symbol(token: str, forbidden: set[str]) -> str | None:
    """Normalize one ``nm`` token and return the forbidden name it denotes.

    GNU ``nm -u`` prints versioned undefined imports as ``fopen@GLIBC_2.2.5``,
    so the version suffix must be stripped before the membership test.
    """
    symbol = token[1:] if token.startswith("_") else token
    symbol = symbol.split("@", 1)[0]
    return symbol if symbol in forbidden else None


def scan_symbols(stdout: str, library_name: str,
                 forbidden: set[str]) -> int:
    """Reject a forbidden undefined symbol in ``nm -u`` output; return a count."""
    parsed = 0
    for line in stdout.splitlines():
        tokens = line.split()
        if not tokens:
            continue
        token = tokens[-1]
        if token in {"U", "w", "v"}:
            continue
        parsed += 1
        symbol = _forbidden_symbol(token, forbidden)
        if symbol is not None:
            raise AuditError(
                f"forbidden host symbol linked into {library_name}: {symbol}")
    return parsed


def negative_control() -> int:
    """Prove the symbol parser rejects the versioned and underscored forms."""
    forbidden = set(FORBIDDEN)
    checked = 0
    for token in ("fopen@GLIBC_2.2.5", "fopen@@GLIBC_2.34", "_fopen"):
        try:
            scan_symbols(f"         U {token}\n", "negative control",
                         forbidden)
        except AuditError:
            checked += 1
        else:
            raise AuditError(
                "negative control missed a forbidden linked symbol: "
                f"{token}")
    return checked


def scan_library(library: Path, nm: str) -> str | None:
    """Return a skip reason, or None after a successful symbol inspection."""
    if _platform() == "windows":
        return "linked-symbol audit needs nm on a POSIX host"
    if not nm.strip() or shutil.which(nm) is None:
        return "no nm configured"
    if not library.is_file():
        raise AuditError(f"library not found: {library.name}")
    environment = {"PATH": os.environ.get("PATH", ""), "LC_ALL": "C"}
    try:
        result = subprocess.run(
            [nm, "-u", str(library)], capture_output=True, text=True,
            timeout=60, env=environment, check=False)
    except (OSError, subprocess.TimeoutExpired) as error:
        raise AuditError(
            f"cannot inspect {library.name}: {type(error).__name__}") from error
    if result.returncode != 0:
        raise AuditError(
            f"{nm} failed with status {result.returncode} on {library.name}")
    parsed = scan_symbols(result.stdout, library.name, set(FORBIDDEN))
    if parsed == 0:
        raise AuditError(f"no undefined symbols parsed from {library.name}")
    return None


def main(arguments: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--library", type=Path)
    parser.add_argument("--nm", default="nm")
    options = parser.parse_args(arguments)
    root = options.root.resolve()
    try:
        scanned = scan_sources(root)
        controls = negative_control()
        if options.library is None:
            print(f"PASS: {scanned} provider sources are free of host calls; "
                  f"{controls} symbol-parser negative controls rejected; "
                  "no linked library supplied")
            return 0
        skip = scan_library(options.library.resolve(), options.nm)
    except AuditError as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 1
    if skip is not None:
        print(f"SKIP: {skip}")
        return SKIP
    print(f"PASS: {scanned} provider sources are free of host calls; "
          f"{controls} symbol-parser negative controls rejected; "
          f"{options.library.name} links no forbidden host symbol")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
