#!/usr/bin/env python3
"""Independent reference for the CMC42/CMC50 graphics decrypt.

This tool parses the tracked, pinned MAME snapshot with its own parser (it
never reads the generated C header) and reimplements the pinned two-pass
algorithm in Python. It writes the synthetic vectors consumed by
``tests/mvs/cmc_vectors.h`` and self-tests the mutation controls that prove
the implementation's load-bearing steps.

Every vector is generated from the documented formula below; no game ROM,
BIOS, capture or private media byte is read or emitted. Standard library only.
"""

from __future__ import annotations

import argparse
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SNAPSHOT_RELATIVE = "corpus/source/mame-31e52312/prot_cmc.cpp"
SNAPSHOT_BYTES = 42245
SNAPSHOT_SHA256 = "f6b618e70a1e6dcdcbbed1ee9c3fbc352dd195a895baf2fbb2e22ee413e3bf84"
PIN_REVISION = "31e52312c59e4d60d70235118bcbccd220f5232e"
DEFAULT_VECTORS = "tests/mvs/cmc_vectors.h"

VECTOR_BYTES = 4096
SFIX_BYTES = 128
# A second, positioned vector large enough that the word index reaches the
# high-order table lookups: 512 KiB is 0x20000 32-bit words, so the data-pass
# index `(rpos >> 8) & 0xff` spans 0-255 and the `(rpos >> 16)` invert term
# takes both values. Its expected output is pinned as a checksum rather than
# 512 KiB of literal bytes; the independent implementation above is the
# oracle and the self-test's index-expression controls prove the checksum
# discriminates them.
POSITIONED_BYTES = 0x80000
POSITIONED_STRIDE = 59
POSITIONED_OFFSET = 23
POSITIONED_KEY = 0x5A
FNV1A64_OFFSET = 0xCBF29CE484222325
FNV1A64_PRIME = 0x100000001B3
FNV1A64_MASK = 0xFFFFFFFFFFFFFFFF
CMC42_KEY = 0xFE
CMC50_KEY = 0x1E
CMC42_STRIDE = 37
CMC42_OFFSET = 11
CMC50_STRIDE = 53
CMC50_OFFSET = 29

CHIP_PREFIX = {"cmc42": "kof99", "cmc50": "kof2000"}
TABLE_SUFFIXES = (
    "type0_t03",
    "type0_t12",
    "type1_t03",
    "type1_t12",
    "address_8_15_xor1",
    "address_8_15_xor2",
    "address_16_23_xor1",
    "address_16_23_xor2",
    "address_0_7_xor",
)


class ReferenceError(Exception):
    """The snapshot, vector or mutation violates the reference contract."""


def read_snapshot() -> str:
    """Assert the pinned snapshot identity and return its text."""
    path = ROOT / SNAPSHOT_RELATIVE
    try:
        data = path.read_bytes()
    except OSError as error:
        raise ReferenceError(f"cannot read {SNAPSHOT_RELATIVE}: {error}")
    if len(data) != SNAPSHOT_BYTES:
        raise ReferenceError(
            f"{SNAPSHOT_RELATIVE}: {len(data)} bytes, expected {SNAPSHOT_BYTES}")
    digest = hashlib.sha256(data).hexdigest()
    if digest != SNAPSHOT_SHA256:
        raise ReferenceError(
            f"{SNAPSHOT_RELATIVE}: sha256 {digest}, expected {SNAPSHOT_SHA256}")
    return data.decode("utf-8")


def parse_tables(text: str) -> dict[str, list[int]]:
    """Parse every ``NAME[256]`` table with a line-oriented state machine.

    The parser is intentionally independent of ``make_cmc_tables.py`` so a
    parser bug in either tool shows up as a value disagreement in the tests.
    """
    lines = text.splitlines()
    tables: dict[str, list[int]] = {}
    index = 0
    while index < len(lines):
        line = lines[index].strip()
        if not line.startswith("static const uint8_t "):
            index += 1
            continue
        declaration = line[len("static const uint8_t "):]
        name, separator, rest = declaration.partition("[")
        if not separator:
            index += 1
            continue
        count, separator, tail = rest.partition("]")
        if not separator or count.strip() != "256" or "=" not in tail:
            index += 1
            continue
        values: list[int] = []
        index += 1
        while index < len(lines):
            body = lines[index].strip()
            if body.startswith("};"):
                break
            body = body.split("//", 1)[0]
            for token in body.replace(",", " ").split():
                if token in ("{", "}"):
                    continue
                if token.startswith("0x") or token.startswith("0X"):
                    values.append(int(token, 16))
                else:
                    raise ReferenceError(f"{name}: unexpected token {token!r}")
            index += 1
        index += 1
        if len(values) != 256:
            raise ReferenceError(f"{name}: {len(values)} values, expected 256")
        if name.startswith(("kof99_", "kof2000_")):
            tables[name] = values
    expected = {f"{prefix}_{suffix}"
                for prefix in CHIP_PREFIX.values()
                for suffix in TABLE_SUFFIXES}
    if set(tables) != expected:
        missing = sorted(expected - set(tables))
        extra = sorted(set(tables) - expected)
        raise ReferenceError(
            f"table set mismatch: missing {missing}, unexpected {extra}")
    return tables


def _decrypt_pair(tables: dict[str, list[int]], base: int, c0: int, c1: int,
                  table0hi: str, table0lo: str, table1: str,
                  invert: int) -> tuple[int, int]:
    tmp = tables[table1][(base & 0xFF) ^
                         tables["address_0_7_xor"][(base >> 8) & 0xFF]]
    xor0 = (tables[table0hi][(base >> 8) & 0xFF] & 0xFE) | (tmp & 0x01)
    xor1 = (tmp & 0xFE) | (tables[table0lo][(base >> 8) & 0xFF] & 0x01)
    if invert:
        return c1 ^ xor0, c0 ^ xor1
    return c0 ^ xor0, c1 ^ xor1


def _address(tables: dict[str, list[int]], rpos: int, key: int) -> int:
    baser = rpos ^ key
    baser ^= tables["address_8_15_xor1"][(baser >> 16) & 0xFF] << 8
    baser ^= tables["address_8_15_xor2"][baser & 0xFF] << 8
    baser ^= tables["address_16_23_xor1"][baser & 0xFF] << 16
    baser ^= tables["address_16_23_xor2"][(baser >> 8) & 0xFF] << 16
    baser ^= tables["address_0_7_xor"][(baser >> 8) & 0xFF]
    return baser


def _invert_term(tables: dict[str, list[int]], rpos: int) -> int:
    return ((rpos >> 16) ^
            tables["address_16_23_xor2"][(rpos >> 8) & 0xFF]) & 1


def validate_geometry(size: int) -> int:
    """Return the 32-bit word count, failing closed on unsupported geometry."""
    if size == 0x3000000 or size == 0x6000000:
        raise ReferenceError(f"unsupported CMC size 0x{size:x}")
    if size <= 0 or size % 4 != 0:
        raise ReferenceError(f"CMC size {size} is not a positive multiple of 4")
    words = size // 4
    if words & (words - 1):
        raise ReferenceError(f"CMC word count {words} is not a power of two")
    return words


def _tables_for(chip: str, tables: dict[str, list[int]] | None = None) -> dict[str, list[int]]:
    if chip not in CHIP_PREFIX:
        raise ReferenceError(f"unknown CMC chip {chip!r}")
    parsed = parse_tables(read_snapshot()) if tables is None else tables
    prefix = CHIP_PREFIX[chip]
    return {suffix: parsed[f"{prefix}_{suffix}"] for suffix in TABLE_SUFFIXES}


def _decrypt_with(tables: dict[str, list[int]], data: bytes, key: int,
                  address=_address,
                  invert_term=_invert_term) -> bytes:
    """The pinned two-pass transform with replaceable index expressions.

    ``address`` and ``invert_term`` are the only two places an index
    expression can be mutated; the defaults are the pinned algorithm and the
    self-test's controls differ only there.
    """
    words = validate_geometry(len(data))
    scratch = bytearray(len(data))
    for rpos in range(words):
        offset = 4 * rpos
        out0, out3 = _decrypt_pair(
            tables, rpos, data[offset], data[offset + 3],
            "type0_t03", "type0_t12", "type1_t03", (rpos >> 8) & 1)
        scratch[offset] = out0
        scratch[offset + 3] = out3
        out1, out2 = _decrypt_pair(
            tables, rpos, data[offset + 1], data[offset + 2],
            "type0_t12", "type0_t03", "type1_t12", invert_term(tables, rpos))
        scratch[offset + 1] = out1
        scratch[offset + 2] = out2
    result = bytearray(len(data))
    mask = words - 1
    for rpos in range(words):
        source = 4 * (address(tables, rpos, key) & mask)
        destination = 4 * rpos
        result[destination:destination + 4] = scratch[source:source + 4]
    return bytes(result)


def gfx_decrypt(chip: str, data: bytes, key: int,
                tables: dict[str, list[int]] | None = None) -> bytes:
    """Apply the pinned two-pass data and address permutation."""
    return _decrypt_with(_tables_for(chip, tables), data, key)


def sfix(source: bytes, fixed_size: int) -> bytes:
    """The pinned 32-byte block permutation over the source tail."""
    if fixed_size <= 0 or fixed_size % 32 != 0 or fixed_size > len(source):
        raise ReferenceError(f"invalid sfix size {fixed_size}")
    tail = source[len(source) - fixed_size:]
    return bytes(tail[(i & ~0x1F) + ((i & 7) << 2) +
                      ((~i & 8) >> 2) + ((i & 0x10) >> 4)]
                 for i in range(fixed_size))


def _sfix_permutation(index: int) -> int:
    return ((index & ~0x1F) + ((index & 7) << 2) +
            ((~index & 8) >> 2) + ((index & 0x10) >> 4))


def vector_input(stride: int, offset: int,
                 size: int = VECTOR_BYTES) -> bytes:
    return bytes((i * stride + offset) & 0xFF for i in range(size))


def positioned_input() -> bytes:
    return vector_input(POSITIONED_STRIDE, POSITIONED_OFFSET, POSITIONED_BYTES)


def fnv1a64(data: bytes) -> int:
    """64-bit FNV-1a, so a 512 KiB expectation fits one header constant."""
    value = FNV1A64_OFFSET
    for byte in data:
        value ^= byte
        value = (value * FNV1A64_PRIME) & FNV1A64_MASK
    return value


def positioned_checksum(tables: dict[str, list[int]] | None = None) -> int:
    """The FNV-1a 64 checksum of the positioned vector's decrypted bytes."""
    parsed = parse_tables(read_snapshot()) if tables is None else tables
    decrypted = gfx_decrypt("cmc42", positioned_input(), POSITIONED_KEY, parsed)
    return fnv1a64(decrypted)


def vectors() -> dict[str, bytes]:
    tables = parse_tables(read_snapshot())
    cmc42_input = vector_input(CMC42_STRIDE, CMC42_OFFSET)
    cmc50_input = vector_input(CMC50_STRIDE, CMC50_OFFSET)
    cmc42_expected = gfx_decrypt("cmc42", cmc42_input, CMC42_KEY, tables)
    cmc50_expected = gfx_decrypt("cmc50", cmc50_input, CMC50_KEY, tables)
    return {
        "cmc42_input": cmc42_input,
        "cmc42_expected": cmc42_expected,
        "cmc50_input": cmc50_input,
        "cmc50_expected": cmc50_expected,
        "sfix_expected": sfix(cmc42_expected, SFIX_BYTES),
    }


def _format_bytes(values: bytes) -> str:
    lines = []
    for start in range(0, len(values), 16):
        chunk = values[start:start + 16]
        lines.append("    " + ", ".join(f"0x{value:02x}" for value in chunk) + ",")
    return "\n".join(lines)


def render_vectors() -> bytes:
    data = vectors()
    parts = [
        "/* SPDX-License-Identifier: MIT */",
        "/* Generated by tools/mvs/cmc_reference.py. Do not edit.",
        f" * Source: {SNAPSHOT_RELATIVE}",
        f" * MAME revision: {PIN_REVISION}",
        f" * Snapshot SHA-256: {SNAPSHOT_SHA256}",
        " * Every input byte is generated by the documented formula; these",
        " * vectors contain no game ROM, BIOS, capture or private media bytes.",
        " * Regenerate with `python3 tools/mvs/cmc_reference.py --write-vectors`",
        " * and verify with `python3 tools/mvs/cmc_reference.py --check`. */",
        "#ifndef GLUEYNEO_TESTS_CMC_VECTORS_H",
        "#define GLUEYNEO_TESTS_CMC_VECTORS_H",
        "",
        "#include <stdint.h>",
        "",
        f"#define GN_CMC_VECTOR_BYTES {VECTOR_BYTES}u",
        f"#define GN_CMC_VECTOR_SFIX_BYTES {SFIX_BYTES}u",
        f"#define GN_CMC_VECTOR_CMC42_KEY 0x{CMC42_KEY:02x}u",
        f"#define GN_CMC_VECTOR_CMC50_KEY 0x{CMC50_KEY:02x}u",
        f"#define GN_CMC_VECTOR_CMC42_STRIDE {CMC42_STRIDE}u",
        f"#define GN_CMC_VECTOR_CMC42_OFFSET {CMC42_OFFSET}u",
        f"#define GN_CMC_VECTOR_CMC50_STRIDE {CMC50_STRIDE}u",
        f"#define GN_CMC_VECTOR_CMC50_OFFSET {CMC50_OFFSET}u",
        "",
        "/* The positioned vector: a 512 KiB input generated from the documented",
        " * formula and checked through its FNV-1a 64 checksum, so the high-order",
        " * table lookups and the (rpos >> 16) invert term are exercised without",
        " * 512 KiB of literal bytes. */",
        f"#define GN_CMC_POSITIONED_BYTES {POSITIONED_BYTES}u",
        f"#define GN_CMC_POSITIONED_STRIDE {POSITIONED_STRIDE}u",
        f"#define GN_CMC_POSITIONED_OFFSET {POSITIONED_OFFSET}u",
        f"#define GN_CMC_POSITIONED_KEY 0x{POSITIONED_KEY:02x}u",
        f"#define GN_CMC_POSITIONED_FNV1A64 "
        f"UINT64_C(0x{positioned_checksum():016x})",
        "",
    ]
    for name in ("cmc42_input", "cmc42_expected", "cmc50_input",
                 "cmc50_expected"):
        parts.append(f"static const uint8_t gn_{name}[GN_CMC_VECTOR_BYTES] = {{")
        parts.append(_format_bytes(data[name]))
        parts.append("};")
        parts.append("")
    parts.append("static const uint8_t gn_cmc_sfix_expected[GN_CMC_VECTOR_SFIX_BYTES] = {")
    parts.append(_format_bytes(data["sfix_expected"]))
    parts.append("};")
    parts.append("")
    parts.append("#endif")
    parts.append("")
    return "\n".join(parts).encode("utf-8")


def _mutant_single_pass(tables: dict[str, list[int]], data: bytes,
                        key: int) -> bytes:
    """One loop that writes the data pass before reading it back."""
    words = validate_geometry(len(data))
    table = {suffix: tables[f"kof99_{suffix}"] for suffix in TABLE_SUFFIXES}
    scratch = bytearray(data)
    result = bytearray(len(data))
    mask = words - 1
    for rpos in range(words):
        offset = 4 * rpos
        out0, out3 = _decrypt_pair(
            table, rpos, scratch[offset], scratch[offset + 3],
            "type0_t03", "type0_t12", "type1_t03", (rpos >> 8) & 1)
        scratch[offset] = out0
        scratch[offset + 3] = out3
        invert = ((rpos >> 16) ^
                  table["address_16_23_xor2"][(rpos >> 8) & 0xFF]) & 1
        out1, out2 = _decrypt_pair(
            table, rpos, scratch[offset + 1], scratch[offset + 2],
            "type0_t12", "type0_t03", "type1_t12", invert)
        scratch[offset + 1] = out1
        scratch[offset + 2] = out2
        source = 4 * (_address(table, rpos, key) & mask)
        result[offset:offset + 4] = scratch[source:source + 4]
    return bytes(result)


def _mutant_byte_offset(tables: dict[str, list[int]], data: bytes,
                        key: int) -> bytes:
    """Use the byte offset, not the word index, for every table lookup."""
    words = validate_geometry(len(data))
    table = {suffix: tables[f"kof99_{suffix}"] for suffix in TABLE_SUFFIXES}
    scratch = bytearray(len(data))
    for rpos in range(words):
        offset = 4 * rpos
        out0, out3 = _decrypt_pair(
            table, offset, data[offset], data[offset + 3],
            "type0_t03", "type0_t12", "type1_t03", (offset >> 8) & 1)
        scratch[offset] = out0
        scratch[offset + 3] = out3
        invert = ((offset >> 16) ^
                  table["address_16_23_xor2"][(offset >> 8) & 0xFF]) & 1
        out1, out2 = _decrypt_pair(
            table, offset, data[offset + 1], data[offset + 2],
            "type0_t12", "type0_t03", "type1_t12", invert)
        scratch[offset + 1] = out1
        scratch[offset + 2] = out2
    result = bytearray(len(data))
    mask = words - 1
    for rpos in range(words):
        source = 4 * (_address(table, rpos, key) & mask)
        destination = 4 * rpos
        result[destination:destination + 4] = scratch[source:source + 4]
    return bytes(result)


def _address_high_byte_mutant(tables: dict[str, list[int]], rpos: int,
                              key: int) -> int:
    """Control: index address_8_15_xor1 with `baser >> 24`, not `baser >> 16`."""
    baser = rpos ^ key
    baser ^= tables["address_8_15_xor1"][(baser >> 24) & 0xFF] << 8
    baser ^= tables["address_8_15_xor2"][baser & 0xFF] << 8
    baser ^= tables["address_16_23_xor1"][baser & 0xFF] << 16
    baser ^= tables["address_16_23_xor2"][(baser >> 8) & 0xFF] << 16
    baser ^= tables["address_0_7_xor"][(baser >> 8) & 0xFF]
    return baser


def _invert_term_without_rpos_high(tables: dict[str, list[int]],
                                   rpos: int) -> int:
    """Control: drop the `(rpos >> 16)` term from the second invert."""
    return tables["address_16_23_xor2"][(rpos >> 8) & 0xFF] & 1


def _positioned_coverage(tables: dict[str, list[int]]) -> None:
    """Prove the positioned vector reaches the indices the controls mutate.

    Without this, an index-expression control could pass by coincidence at a
    single index. Every assertion here is a property of the pinned algorithm
    and the vector, not of a table value.
    """
    words = validate_geometry(POSITIONED_BYTES)
    data_indices = {((rpos >> 8) & 0xFF) for rpos in range(words)}
    if min(data_indices) != 0 or max(data_indices) != 0xFF:
        raise ReferenceError(
            "positioned vector does not span the data-pass index byte")
    if not any((rpos >> 16) & 1 for rpos in range(words)):
        raise ReferenceError(
            "positioned vector never sets the rpos>>16 invert term")
    address_indices = {(_address(tables, rpos, POSITIONED_KEY) >> 16) & 0xFF
                       for rpos in range(words)}
    if max(address_indices) < 1:
        raise ReferenceError(
            "positioned vector only ever indexes the address table at 0")


def self_test() -> None:
    tables = parse_tables(read_snapshot())
    data = vectors()
    for block in range(0, SFIX_BYTES, 32):
        mapped = {_sfix_permutation(i) for i in range(block, block + 32)}
        expected = set(range(block, block + 32))
        if mapped != expected:
            raise ReferenceError(f"sfix block at {block} is not a bijection")
    cmc42_input = data["cmc42_input"]
    cmc42_expected = data["cmc42_expected"]
    mutants = {
        "single-pass": _mutant_single_pass(tables, cmc42_input, CMC42_KEY),
        "byte-offset": _mutant_byte_offset(tables, cmc42_input, CMC42_KEY),
        "omitted-key": gfx_decrypt("cmc42", cmc42_input, 0, tables),
    }
    for label, mutant in mutants.items():
        if mutant == cmc42_expected:
            raise ReferenceError(f"mutation {label} still matches the vector")
    if sfix(cmc42_input, SFIX_BYTES) == data["sfix_expected"]:
        raise ReferenceError("sfix applied before the decrypt still matches")

    # The positioned vector's index expressions are the only oracle for the
    # high-order lookups, so a control that differs only in one expression
    # must change its checksum.
    table = _tables_for("cmc42", tables)
    _positioned_coverage(table)
    positioned = gfx_decrypt("cmc42", positioned_input(), POSITIONED_KEY, tables)
    expected_checksum = fnv1a64(positioned)
    if expected_checksum != positioned_checksum(tables):
        raise ReferenceError("positioned checksum is not reproducible")
    expression_mutants = {
        "address-high-byte": _decrypt_with(
            table, positioned_input(), POSITIONED_KEY,
            address=_address_high_byte_mutant),
        "invert-without-rpos-high": _decrypt_with(
            table, positioned_input(), POSITIONED_KEY,
            invert_term=_invert_term_without_rpos_high),
    }
    for label, mutant in expression_mutants.items():
        if fnv1a64(mutant) == expected_checksum:
            raise ReferenceError(
                f"index-expression mutation {label} still matches the vector")


def display_path(path: Path) -> str:
    """A path that cannot fail to render, for a repository or absolute target."""
    try:
        return str(path.relative_to(ROOT))
    except ValueError:
        return str(path)


def write_vectors(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(render_vectors())


def check_vectors(path: Path) -> None:
    """Compare the tracked header with the regenerated bytes."""
    expected = render_vectors()
    actual = path.read_bytes() if path.is_file() else None
    if actual is None:
        raise ReferenceError(f"{path}: missing vector header")
    if actual != expected:
        raise ReferenceError(f"{path}: vector header is stale or hand-edited")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--write-vectors", nargs="?", const=DEFAULT_VECTORS,
                       metavar="PATH",
                       help=f"write the vector header (default {DEFAULT_VECTORS})")
    group.add_argument("--check", nargs="?", const=DEFAULT_VECTORS,
                       metavar="PATH",
                       help=f"regenerate and compare (default {DEFAULT_VECTORS})")
    group.add_argument("--self-test", action="store_true",
                       help="prove the sfix bijection and the mutation controls")
    arguments = parser.parse_args(argv)
    try:
        if arguments.self_test:
            self_test()
            print("self-test: ok")
            return 0
        if arguments.write_vectors is None and arguments.check is None:
            # A bare invocation is a no-op: it must never rewrite a tracked
            # generated file just because someone asked for usage.
            parser.print_help()
            return 0
        target = Path(arguments.write_vectors or arguments.check)
        if not target.is_absolute():
            target = ROOT / target
        if arguments.check is not None:
            check_vectors(target)
            print(f"{display_path(target)}: ok")
        else:
            write_vectors(target)
            print(f"{display_path(target)}: written")
    except ReferenceError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
