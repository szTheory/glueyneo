#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Audit the one shared GNMV parser across libretro and the provider adapter.

The scan is comment-aware: comments and string/character literals cannot hide a
real call or fake one. It requires the parser definition in
``src/mvs/mvs_bundle.c``, a call in both consumers, no second parser in the
adapter, no leftover inline GNMV parsing in libretro, and the parser target in
both link lines.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
PARSER = Path("src/mvs/mvs_bundle.c")
LIBRETRO = Path("src/libretro/libretro_core.c")
ADAPTER = Path("src/libfuturo/adapter.c")
CMAKE = Path("CMakeLists.txt")
LINKED_TARGETS = ("glueyneo_libretro", "glueyneo_libfuturo")
ALLOCATOR_NAMES = "malloc|calloc|realloc|free"
DEFINITION = re.compile(r"\bgn_status\s+gn_mvs_bundle_parse\s*\(")
CALL = re.compile(r"\bgn_mvs_bundle_parse\s*\(")


class AuditError(Exception):
    """A named failing file and reason."""


def _host_tool():
    """Load the shared comment/literal-aware host scanner without running it."""
    path = ROOT / "tests/tools/check_runtime_host.py"
    spec = importlib.util.spec_from_file_location(
        "glueyneo_parser_shared_host_tool", path)
    if spec is None or spec.loader is None:
        raise AuditError(f"cannot load {path.relative_to(ROOT).as_posix()}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _read(relative: Path) -> str:
    try:
        return (ROOT / relative).read_text(encoding="utf-8")
    except OSError as error:
        raise AuditError(
            f"cannot read {relative.as_posix()}: {type(error).__name__}") from error


def _without_comments(text: str) -> str:
    """Blank C comments while preserving string and character literals."""
    output = list(text)
    index = 0
    quote: str | None = None
    while index < len(text):
        char = text[index]
        if quote is not None:
            if char == "\\":
                index += 2
                continue
            if char == quote:
                quote = None
            index += 1
            continue
        if char in "\"'":
            quote = char
            index += 1
            continue
        if text.startswith("//", index):
            end = text.find("\n", index)
            end = len(text) if end < 0 else end
            for position in range(index, end):
                output[position] = " "
            index = end
            continue
        if text.startswith("/*", index):
            end = text.find("*/", index + 2)
            end = len(text) if end < 0 else end + 2
            for position in range(index, end):
                if output[position] != "\n":
                    output[position] = " "
            index = end
            continue
        index += 1
    return "".join(output)


def _link_block(cmake: str, target: str) -> str:
    match = re.search(
        r"target_link_libraries\s*\(\s*" + re.escape(target) + r"(?=\s)(.*?)\)",
        cmake, re.DOTALL)
    if match is None:
        raise AuditError(f"{CMAKE.as_posix()} has no target_link_libraries "
                         f"block for {target}")
    return match.group(1)


def audit() -> None:
    host = _host_tool()
    parser = _read(PARSER)
    libretro = _read(LIBRETRO)
    adapter = _read(ADAPTER)
    cmake = _read(CMAKE)

    parser_code = host._without_c_comments(parser)
    if DEFINITION.search(parser_code) is None:
        raise AuditError(
            f"{PARSER.as_posix()} does not define gn_mvs_bundle_parse")
    if host.has_host_call(parser, ALLOCATOR_NAMES, cpp=False):
        raise AuditError(
            f"{PARSER.as_posix()} allocates memory; the parser must be zero-copy")

    libretro_code = host._without_c_comments(libretro)
    if DEFINITION.search(libretro_code) is not None:
        raise AuditError(
            f"{LIBRETRO.as_posix()} defines a second GNMV parser")
    if CALL.search(libretro_code) is None:
        raise AuditError(
            f"{LIBRETRO.as_posix()} does not call gn_mvs_bundle_parse")

    adapter_code = host._without_c_comments(adapter)
    if DEFINITION.search(adapter_code) is not None:
        raise AuditError(
            f"{ADAPTER.as_posix()} defines a second GNMV parser")
    if CALL.search(adapter_code) is None:
        raise AuditError(
            f"{ADAPTER.as_posix()} does not call gn_mvs_bundle_parse")

    libretro_literals = _without_comments(libretro)
    if '"GNMV"' in libretro_literals:
        raise AuditError(
            f'{LIBRETRO.as_posix()} still contains the inline "GNMV" header literal')
    if re.search(r"\bmemcmp\s*\([^;]*\"GNMV\"", libretro_literals):
        raise AuditError(
            f"{LIBRETRO.as_posix()} still compares against the inline GNMV magic")
    if re.search(r"\bregions\s*\[\s*index\s*\]", libretro_literals):
        raise AuditError(
            f"{LIBRETRO.as_posix()} still assigns an inline GNMV region record")

    adapter_literals = _without_comments(adapter)
    if '"GNMV"' in adapter_literals:
        raise AuditError(
            f'{ADAPTER.as_posix()} contains an inline "GNMV" header literal')
    if re.search(r"\bmemcmp\s*\([^;]*\"GNMV\"", adapter_literals):
        raise AuditError(
            f"{ADAPTER.as_posix()} compares against the inline GNMV magic")

    for target in LINKED_TARGETS:
        block = _link_block(cmake, target)
        if re.search(r"(^|\s)glueyneo_mvs_bundle(\s|$)", block) is None:
            raise AuditError(
                f"{CMAKE.as_posix()} does not link glueyneo_mvs_bundle into {target}")

    print("PASS: shared GNMV parser definition and call sites in "
          "src/mvs/mvs_bundle.c, src/libretro/libretro_core.c and "
          "src/libfuturo/adapter.c; glueyneo_libretro and glueyneo_libfuturo "
          "link glueyneo_mvs_bundle")


def main() -> int:
    try:
        audit()
    except AuditError as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
