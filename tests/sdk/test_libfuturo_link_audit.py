#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Exact provider export and harness/native link-boundary audit.

The installed provider must export exactly the frozen ``gn_lf_*`` set. The
harness executable must import only ``gn_lf_*`` names among its native ``gn_*``
imports, and the independent native reference must import no ``gn_lf_*`` name.
The source half rejects the private adapter header and provider test hooks in
the harness sources, and rejects ``gn_lf_`` references in the native-reference
sources. Synthetic leak sets exercise the same provider-name checker.

Windows or a missing ``nm`` records the symbol half as unsupported with its
exact reason, writes the canonical JSON result and exits 77.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
SKIP = 77
NATIVE_REFERENCE_SOURCES = {
    "lf_native_reference.c", "lf_native_reference.h",
    "lf_bundle.c", "lf_bundle.h",
}
FORBIDDEN_IN_ALL = ("adapter_private.h", "gn_lf_test_", "GLUEYNEO_SDK_TEST_HOOKS")
NEGATIVE_CONTROLS = {
    "bare_lf": {"lf_create"},
    "native_gn": {"gn_create"},
    "zlib_inflate": {"inflate"},
    "zlib_deflate": {"deflate"},
    "zlib_crc32": {"crc32"},
    "test_hook": {"gn_test_x"},
    "private_owner": {"owned_cpu_x"},
    "archive_private": {"gn_mvs_archive_x"},
}


class AuditError(Exception):
    """A named failing export, symbol or source-boundary check."""


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise AuditError(f"cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _check_package(root: Path):
    return _load_module("glueyneo_check_package",
                        root / "tests" / "consumers" / "check_package.py")


def _host_scanner(root: Path):
    return _load_module("glueyneo_host_scanner",
                        root / "tests" / "tools" / "check_runtime_host.py")


def audit_sources(root: Path) -> dict:
    """Comment- and literal-aware source boundary audit."""
    host = _host_scanner(root)
    directory = root / "tests" / "libfuturo"
    paths = sorted(directory.glob("*.c")) + sorted(directory.glob("*.h"))
    if not paths:
        raise AuditError("no tests/libfuturo sources were found")
    native_reference = []
    for path in paths:
        text = path.read_text(encoding="utf-8")
        code = host._without_c_comments(text)
        for forbidden in FORBIDDEN_IN_ALL:
            if forbidden in code:
                raise AuditError(
                    f"{path.name} contains a forbidden provider reference: {forbidden}")
        if path.name in NATIVE_REFERENCE_SOURCES:
            native_reference.append(path.name)
            if "gn_lf_" in code:
                raise AuditError(
                    f"{path.name} references a provider gn_lf_* name")
    if not native_reference:
        raise AuditError("native-reference sources were not found")
    return {
        "status": "pass",
        "files_scanned": len(paths),
        "native_reference_sources": sorted(native_reference),
    }


def negative_controls(check_package) -> list[dict]:
    expected = set(check_package.EXPECTED_PROVIDER_EXPORTS)
    rows = []
    for label, leak in NEGATIVE_CONTROLS.items():
        try:
            check_package.check_provider_names(expected | leak)
        except check_package.CheckError:
            rows.append({"case": label, "rejected": True})
        else:
            raise AuditError(f"provider-name control accepted a leak: {label}")
    for label, names in {
        "missing": expected - {"gn_lf_create"},
        "extra": expected | {"gn_lf_extra"},
    }.items():
        try:
            check_package.check_provider_names(names)
        except check_package.CheckError:
            rows.append({"case": label, "rejected": True})
        else:
            raise AuditError(f"provider-name control accepted a wrong set: {label}")
    return rows


def _normalized_symbol(token: str) -> str:
    symbol = token[1:] if token.startswith("_") else token
    return symbol.split("@", 1)[0]


def undefined_symbols(nm: str, executable: Path) -> list[str]:
    if not nm.strip() or shutil.which(nm) is None:
        raise AuditError("no nm configured")
    if not executable.is_file():
        raise AuditError(f"executable not found: {executable.name}")
    environment = {"PATH": os.environ.get("PATH", ""), "LC_ALL": "C"}
    try:
        result = subprocess.run([nm, "-u", str(executable)],
                                capture_output=True, text=True, timeout=60,
                                env=environment, check=False)
    except (OSError, subprocess.TimeoutExpired) as error:
        raise AuditError(
            f"cannot inspect {executable.name}: {type(error).__name__}") from error
    if result.returncode != 0:
        raise AuditError(
            f"{nm} failed with status {result.returncode} on {executable.name}")
    symbols = []
    for line in result.stdout.splitlines():
        tokens = line.split()
        if not tokens:
            continue
        token = tokens[-1]
        if token in {"U", "w", "v"}:
            continue
        symbols.append(_normalized_symbol(token))
    if not symbols:
        raise AuditError(f"no undefined symbols parsed from {executable.name}")
    return symbols


def audit_harness(nm: str, executable: Path) -> dict:
    symbols = undefined_symbols(nm, executable)
    gn_names = [name for name in symbols if name.startswith("gn_")]
    provider = [name for name in gn_names if name.startswith("gn_lf_")]
    native = [name for name in gn_names if not name.startswith("gn_lf_")]
    if native:
        raise AuditError(
            f"harness imports native gn_* symbols: {sorted(native)}")
    if not provider:
        raise AuditError("harness imports no gn_lf_* provider symbol")
    return {
        "status": "pass",
        "undefined_count": len(symbols),
        "gn_lf_imports": sorted(provider),
    }


def audit_native_reference(nm: str, executable: Path) -> dict:
    symbols = undefined_symbols(nm, executable)
    provider = [name for name in symbols if name.startswith("gn_lf_")]
    native = [name for name in symbols if name.startswith("gn_")]
    if provider:
        raise AuditError(
            f"native reference imports gn_lf_* symbols: {sorted(provider)}")
    return {
        "status": "pass",
        "undefined_count": len(symbols),
        "native_gn_imports": sorted(native),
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
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--library", type=Path, required=True)
    parser.add_argument("--harness", type=Path, required=True)
    parser.add_argument("--native-reference", type=Path, required=True)
    parser.add_argument("--nm", default="nm")
    parser.add_argument("--json")
    args = parser.parse_args(argv)
    root = args.root.resolve()
    payload: dict = {
        "schema_version": 1,
        "suite": "libfuturo_link_audit",
        "outcome": "fail",
    }
    try:
        check_package = _check_package(root)
        # Resolve the undefined-symbol inspector availability first, before the
        # export inspector is required. A missing nm is the documented
        # unsupported class, not a traceback.
        unsupported = None
        if sys.platform == "win32":
            unsupported = "undefined-symbol audit needs nm on a POSIX host"
        elif not args.nm.strip() or shutil.which(args.nm) is None:
            unsupported = "no nm configured"
        controls = negative_controls(check_package)
        source_audit = audit_sources(root)
        try:
            provider = check_package.provider_exports(args.library.resolve())
        except check_package.CheckError as error:
            message = str(error)
            if ("is required to inspect" in message
                    or "not implemented for" in message):
                payload.update({
                    "provider_exports": [],
                    "provider_export_count": 0,
                    "source_audit": source_audit,
                    "negative_controls": controls,
                })
                payload["outcome"] = "unsupported"
                payload["unsupported_reason"] = (
                    f"provider export inspector unavailable: {message}")
                payload["harness"] = {"status": "unsupported",
                                      "reason": message}
                payload["native_reference"] = {"status": "unsupported",
                                               "reason": message}
                write_canonical(Path(args.json) if args.json else None, payload)
                print("SKIP: provider export inspector unavailable; "
                      "source half passed")
                return SKIP
            raise AuditError(message) from error
        payload.update({
            "provider_exports": provider,
            "provider_export_count": len(provider),
            "source_audit": source_audit,
            "negative_controls": controls,
        })
        if unsupported is not None:
            payload["outcome"] = "unsupported"
            payload["unsupported_reason"] = unsupported
            payload["harness"] = {"status": "unsupported",
                                  "reason": unsupported}
            payload["native_reference"] = {"status": "unsupported",
                                           "reason": unsupported}
            write_canonical(Path(args.json) if args.json else None, payload)
            print(f"SKIP: {unsupported}; source half passed")
            return SKIP
        payload["harness"] = audit_harness(args.nm, args.harness.resolve())
        payload["native_reference"] = audit_native_reference(
            args.nm, args.native_reference.resolve())
        payload["outcome"] = "pass"
        write_canonical(Path(args.json) if args.json else None, payload)
        print("PASS: exact gn_lf_* provider surface; harness imports only "
              "gn_lf_*; native reference imports no gn_lf_*; "
              f"{len(controls)} negative controls rejected; "
              f"{source_audit['files_scanned']} sources audited")
        return 0
    except (AuditError, OSError, ValueError) as error:
        payload["error"] = str(error)
        write_canonical(Path(args.json) if args.json else None, payload)
        print(f"FAIL: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
