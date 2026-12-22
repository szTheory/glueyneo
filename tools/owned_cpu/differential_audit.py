#!/usr/bin/env python3
"""Bounded link-closure and non-sanitized audit for the Musashi differential.

The differential is test-only. This checker proves three named facts and does
not claim more:

* the differential executable compiles exactly the five allowed sources and no
  sanitizer flag;
* its symbols include the expected Musashi and owned-CPU entries, exclude every
  sanitizer runtime and exclude Unity or another test framework;
* the runtime archive(s), the installed provider when present and the
  ``GLUEYNEO_RUNTIME_SOURCES`` list carry no Musashi or differential source or
  symbol.

When ``nm`` is unavailable the symbol half records ``unsupported`` and the
process exits 77 so CTest can skip it; the source half still runs.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DIFFERENTIAL_TARGET = "owned_cpu_musashi_differential"
ALLOWED_SOURCES = {
    "tests/owned_cpu/musashi_differential.c",
    "experiments/owned_cpu/cpu.c",
    "experiments/cpu/cpu_adapter.c",
    "third_party/musashi/m68kcpu.c",
    "third_party/musashi/m68kops.c",
}
REQUIRED_SYMBOLS = (
    "m68k_init",
    "m68k_pulse_reset",
    "m68k_execute",
    "m68ki_build_opcode_table",
    "owned_cpu_create",
    "owned_cpu_run",
    "owned_cpu_apply_state",
)
SANITIZER_SYMBOL = re.compile(
    r"^_*(?:asan|ubsan|tsan|hwasan|msan|lsan|sanitizer|interceptor)"
)
MUSASHI_SYMBOL = re.compile(r"^m68k(?:i)?_")
DIFFERENTIAL_SYMBOL = re.compile(r"^(?:differential_|musashi_differential)")
FRAMEWORK_SYMBOL = re.compile(r"^(?:Unity|unity_|setUp$|tearDown$|CMock|CppUTest|TEST_ASSERT)")
RUNTIME_SOURCE_ENTRY = re.compile(r"experiments/owned_cpu/cpu\.c")
UNSUPPORTED_EXIT = 77


class AuditError(RuntimeError):
    """A named, bounded audit failure."""


def symbol_set(output: str) -> tuple[set[str], set[str]]:
    defined: set[str] = set()
    undefined: set[str] = set()
    for line in output.splitlines():
        parts = line.split()
        if len(parts) < 2 or len(parts[-2]) != 1:
            continue
        symbol = parts[-1]
        if sys.platform == "darwin" and symbol.startswith("_"):
            symbol = symbol[1:]
        (undefined if parts[-2] == "U" else defined).add(symbol)
    return defined, undefined


def nm_symbols(nm: str, path: Path) -> tuple[set[str], set[str]]:
    result = subprocess.run(
        [nm, str(path)], text=True, stdout=subprocess.PIPE,
        stderr=subprocess.PIPE, check=False, timeout=120,
    )
    if result.returncode != 0:
        raise AuditError(f"nm failed for {path.name}: {result.stderr.strip()}")
    return symbol_set(result.stdout)


def differential_source_errors(sources: set[str]) -> list[str]:
    errors: list[str] = []
    for source in sorted(ALLOWED_SOURCES - sources):
        errors.append(f"missing differential source: {source}")
    for source in sorted(sources - ALLOWED_SOURCES):
        errors.append(f"extra differential source: {source}")
    return errors


def differential_symbol_errors(symbols: set[str]) -> list[str]:
    errors = [f"missing differential symbol: {name}" for name in REQUIRED_SYMBOLS
              if name not in symbols]
    sanitizer = sorted(name for name in symbols if SANITIZER_SYMBOL.match(name))
    if sanitizer:
        errors.append("sanitizer runtime symbol in the differential: " + ", ".join(sanitizer[:8]))
    framework = sorted(name for name in symbols if FRAMEWORK_SYMBOL.match(name))
    if framework:
        errors.append("unlisted test framework symbol in the differential: " + ", ".join(framework[:8]))
    if not any(MUSASHI_SYMBOL.match(name) for name in symbols):
        errors.append("no Musashi symbol in the differential")
    return errors


def runtime_symbol_errors(symbols: set[str]) -> list[str]:
    errors: list[str] = []
    musashi = sorted(name for name in symbols if MUSASHI_SYMBOL.match(name))
    differential = sorted(name for name in symbols if DIFFERENTIAL_SYMBOL.match(name))
    if musashi:
        errors.append("Musashi symbol in a runtime archive: " + ", ".join(musashi[:8]))
    if differential:
        errors.append("differential symbol in a runtime archive: " + ", ".join(differential[:8]))
    return errors


def runtime_source_errors(sources: list[str]) -> list[str]:
    errors: list[str] = []
    if not any(RUNTIME_SOURCE_ENTRY.fullmatch(source) for source in sources):
        errors.append("GLUEYNEO_RUNTIME_SOURCES does not name experiments/owned_cpu/cpu.c")
    for source in sources:
        lowered = source.lower()
        if "musashi" in lowered or "differential" in lowered:
            errors.append(f"Musashi or differential source in GLUEYNEO_RUNTIME_SOURCES: {source}")
        elif source.startswith("tests/") or source.endswith("cpu_adapter.c"):
            errors.append(f"test or adapter source in GLUEYNEO_RUNTIME_SOURCES: {source}")
    return errors


def parse_runtime_sources(cmake_text: str) -> list[str]:
    match = re.search(
        r"set\(\s*GLUEYNEO_RUNTIME_SOURCES\s+(?P<body>.*?)\n\)",
        cmake_text,
        re.S,
    )
    if match is None:
        raise AuditError("GLUEYNEO_RUNTIME_SOURCES is missing from CMakeLists.txt")
    return [token for token in re.findall(r"[A-Za-z0-9_./-]+", match.group("body"))
            if token not in {"set", "GLUEYNEO_RUNTIME_SOURCES"}]


def differential_sources(build_dir: Path) -> set[str]:
    database = build_dir / "compile_commands.json"
    if not database.is_file():
        raise AuditError(f"missing compile database: {database}")
    rows = json.loads(database.read_text(encoding="utf-8"))
    sources: set[str] = set()
    for row in rows:
        arguments = row.get("arguments") if isinstance(row.get("arguments"), list) else None
        command = " ".join(str(value) for value in arguments) if arguments else str(row.get("command", ""))
        output_index = command.find(" -o ")
        output = command[output_index + 4:].split(" ", 1)[0] if output_index >= 0 else ""
        if f"CMakeFiles/{DIFFERENTIAL_TARGET}.dir/" not in output:
            continue
        if "-fsanitize=" in command:
            raise AuditError(f"sanitizer flag in the non-sanitized differential: {row.get('file')}")
        source = Path(str(row.get("file", "")))
        try:
            relative = source.resolve().relative_to(ROOT.resolve())
        except ValueError as error:
            raise AuditError(f"differential source outside the repository: {source}") from error
        sources.add(relative.as_posix())
    return sources


def locate_differential(build_dir: Path) -> Path:
    executable = build_dir / "experiments/owned_cpu" / DIFFERENTIAL_TARGET
    if not executable.is_file():
        raise AuditError(f"differential executable is missing: {executable}")
    return executable


def runtime_archives(build_dir: Path) -> list[Path]:
    candidates = [
        build_dir / "libglueyneo.a",
        build_dir / "libglueyneo.so",
        build_dir / "libglueyneo.dylib",
        build_dir / "libglueyneo_runtime_static.a",
    ]
    present = [path for path in candidates if path.is_file()]
    if not present:
        raise AuditError(f"no runtime archive found in {build_dir}")
    return present


def installed_archives(install_dir: Path) -> list[Path]:
    present: list[Path] = []
    for pattern in ("libglueyneo.a", "libglueyneo.so", "libglueyneo.dylib",
                    "libglueyneo_runtime_static.a"):
        present.extend(sorted(install_dir.rglob(pattern)))
    return present


def runtime_static_status(build_dir: Path) -> str:
    if (build_dir / "libglueyneo_runtime_static.a").is_file():
        return "present"
    shared = [path for path in (build_dir / "libglueyneo.so",
                                build_dir / "libglueyneo.dylib") if path.is_file()]
    if (build_dir / "libglueyneo.a").is_file() and not shared:
        # CMake defines glueyneo_runtime_static as an alias of glueyneo when
        # BUILD_SHARED_LIBS is off, so no separate archive exists.
        return "alias (static-only build)"
    cache = build_dir / "CMakeCache.txt"
    if cache.is_file():
        for line in cache.read_text(encoding="utf-8").splitlines():
            if line.startswith("BUILD_SHARED_LIBS"):
                value = line.split("=", 1)[-1].strip().upper()
                if value in {"OFF", "0", "FALSE"}:
                    return "alias (static-only build)"
    return "unknown"


def audit(build_dir: Path, nm: str | None, install_dir: Path | None) -> dict:
    build_dir = build_dir.resolve()
    report: dict = {"status": "pass", "build_dir": "<build>", "checks": {}}
    errors: list[str] = []

    sources = differential_sources(build_dir)
    source_errors = differential_source_errors(sources)
    report["checks"]["differential_sources"] = {
        "sources": sorted(sources), "errors": source_errors}
    errors.extend(source_errors)

    cmake_text = (ROOT / "CMakeLists.txt").read_text(encoding="utf-8")
    runtime_sources = parse_runtime_sources(cmake_text)
    runtime_errors = runtime_source_errors(runtime_sources)
    report["checks"]["runtime_sources"] = {
        "sources": runtime_sources, "errors": runtime_errors}
    errors.extend(runtime_errors)

    symbol_errors: list[str] = []
    symbol_state = "unsupported" if nm is None else "checked"
    if nm is not None:
        executable = locate_differential(build_dir)
        defined, undefined = nm_symbols(nm, executable)
        differential_symbols = defined | undefined
        symbol_errors.extend(differential_symbol_errors(differential_symbols))
        report["checks"]["differential_symbols"] = {
            "state": "checked",
            "musashi": len([name for name in differential_symbols if MUSASHI_SYMBOL.match(name)]),
            "owned": len([name for name in differential_symbols if name.startswith("owned_cpu_")]),
            "errors": [error for error in symbol_errors],
        }
        for archive in runtime_archives(build_dir):
            archive_defined, archive_undefined = nm_symbols(nm, archive)
            archive_errors = runtime_symbol_errors(archive_defined | archive_undefined)
            report["checks"].setdefault("runtime_symbols", {})[archive.name] = {
                "errors": archive_errors}
            symbol_errors.extend(f"{archive.name}: {error}" for error in archive_errors)
        if install_dir is not None:
            installed = installed_archives(install_dir)
            if not installed:
                report["checks"]["installed_provider"] = {"state": "absent"}
            else:
                for archive in installed:
                    archive_defined, archive_undefined = nm_symbols(nm, archive)
                    archive_errors = runtime_symbol_errors(archive_defined | archive_undefined)
                    report["checks"].setdefault("installed_provider", {})[
                        str(archive.relative_to(install_dir))] = {"errors": archive_errors}
                    symbol_errors.extend(
                        f"installed {archive.name}: {error}" for error in archive_errors)
        else:
            report["checks"]["installed_provider"] = {"state": "absent"}
    errors.extend(symbol_errors)
    report["checks"]["symbol_state"] = symbol_state
    report["checks"]["runtime_static"] = runtime_static_status(build_dir)

    if errors:
        report["status"] = "fail"
        report["errors"] = errors
        return report
    if nm is None:
        report["status"] = "unsupported"
        report["reason"] = "nm is unavailable; the symbol half did not run"
        return report
    return report


def self_test() -> dict:
    controls: list[str] = []

    def reject(name: str, errors: list[str]) -> None:
        if not errors:
            raise AuditError(f"self-test control was not rejected: {name}")
        controls.append(name)

    reject("Musashi symbol in the runtime",
           runtime_symbol_errors({"m68k_execute", "owned_cpu_create"}))
    reject("differential symbol in the runtime",
           runtime_symbol_errors({"differential_run_case"}))
    reject("sanitizer symbol in the differential",
           differential_symbol_errors(set(REQUIRED_SYMBOLS) | {"__asan_init"}))
    reject("unlisted framework in the differential",
           differential_symbol_errors(set(REQUIRED_SYMBOLS) | {"UnityBegin"}))
    reject("extra differential source",
           differential_source_errors(ALLOWED_SOURCES | {"tests/owned_cpu/extra.c"}))
    reject("missing differential source",
           differential_source_errors(ALLOWED_SOURCES - {"experiments/cpu/cpu_adapter.c"}))
    reject("widened runtime source list",
           runtime_source_errors(["experiments/owned_cpu/cpu.c",
                                  "third_party/musashi/m68kcpu.c"]))
    reject("missing owned runtime source",
           runtime_source_errors(["src/instance.c"]))
    reject("test source in the runtime",
           runtime_source_errors(["experiments/owned_cpu/cpu.c",
                                  "tests/owned_cpu/musashi_differential.c"]))
    return {"status": "pass", "controls": controls}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build-dir", type=Path, default=ROOT / "build/owned-debug-isolated")
    parser.add_argument("--nm", default=None, help="nm executable (default: search PATH)")
    parser.add_argument("--install-dir", type=Path, default=None)
    parser.add_argument("--self-test", action="store_true")
    options = parser.parse_args(argv)
    try:
        if options.self_test:
            result = self_test()
            print(json.dumps(result, indent=2))
            return 0
        nm = options.nm or shutil.which("nm")
        report = audit(options.build_dir, nm, options.install_dir)
        print(json.dumps(report, indent=2, sort_keys=True))
        if report["status"] == "unsupported":
            return UNSUPPORTED_EXIT
        return 0 if report["status"] == "pass" else 1
    except (AuditError, OSError, ValueError, json.JSONDecodeError) as error:
        print("FAIL: " + str(error).replace(str(ROOT), "<source>"), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
