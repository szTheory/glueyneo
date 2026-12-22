#!/usr/bin/env python3
"""Test-only SingleStepTests/m68000 comparison driver.

The vendored ``decode.py`` is retained verbatim as the pinned format reference
and provenance; this module implements its own bounded in-memory reader for the
same compact binary format and never executes the upstream script. One fixture
file is decoded at a time into bounded case records, streamed as a compact text
vector to a per-task temporary directory, and compared one instruction at a
time by the ``owned_cpu_singlestep`` runner.

Evidence class: the corpus is MAME-derived. Agreement locates disagreements
with that model; it is not physical hardware truth. The fixture and this driver
are test-only and never enter the runtime, installed SDK or release archive.
"""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass, field
from pathlib import Path
import re
import struct
import subprocess
import sys
import tempfile
from typing import Iterable, Sequence


ROOT = Path(__file__).resolve().parents[2]
FIXTURE_DIR = ROOT / "third_party/singlestep-m68000/v1"
EXCLUSIONS_PATH = ROOT / "tests/owned_cpu/singlestep_exclusions.json"
DEFAULT_RUNNER = ROOT / "build/owned-debug-isolated/experiments/owned_cpu/owned_cpu_singlestep"

SELECTED_FILES = (
    "MOVE.b.json.bin",
    "MOVE.w.json.bin",
    "MOVE.l.json.bin",
    "TST.b.json.bin",
    "CLR.b.json.bin",
    "BCHG.json.bin",
    "BTST.json.bin",
    "BCLR.json.bin",
    "BSET.json.bin",
)

REGISTER_ORDER = (
    "d0", "d1", "d2", "d3", "d4", "d5", "d6", "d7",
    "a0", "a1", "a2", "a3", "a4", "a5", "a6", "usp", "ssp", "sr", "pc",
)

GLOBAL_FIELDS = ("prefetch", "uds_lds", "function_code", "bus_sequence",
                 "exception_frame")
COMPARED_FIELDS = ("registers", "sr", "pc", "ram", "cycles")
KNOWN_FIELDS = frozenset(GLOBAL_FIELDS + COMPARED_FIELDS)

MAX_CASES_PER_FILE = 100_000
MAX_RAM_WORDS = 4096
MAX_FILE_BYTES = 8 * 1024 * 1024


class SinglestepError(RuntimeError):
    """A bounded, named comparison failure."""


@dataclass(frozen=True)
class Case:
    index: int
    name: str
    initial: dict[str, int]
    initial_ram: dict[int, int]
    final: dict[str, int]
    final_ram: dict[int, int]
    cycles: int
    # True when the fixture records a read/write address-error transaction
    # (kinds 4/5). The owned core must raise its own exception for exactly
    # these admitted cases; any other exception is a spurious regression.
    expects_exception: bool

    def opcode(self) -> int:
        address = self.initial["pc"] - 4 if self.initial["pc"] >= 4 else self.initial["pc"]
        try:
            return self.initial_ram[address]
        except KeyError as error:
            raise SinglestepError(
                f"case {self.index} has no opcode word at PC") from error


@dataclass
class RunResult:
    returncode: int
    stdout: str
    stderr: str
    summary: dict[str, int]
    mismatches: list[dict[str, object]] = field(default_factory=list)
    unused: list[tuple[str, str]] = field(default_factory=list)
    used: list[tuple[str, str, int]] = field(default_factory=list)
    admitted_indices: list[int] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return (self.returncode == 0 and not self.mismatches and not self.unused
                and self.summary.get("compared", 0) > 0)


class _Reader:
    def __init__(self, content: bytes, label: str) -> None:
        self.content = content
        self.label = label
        self.offset = 0

    def take(self, count: int) -> bytes:
        if count < 0 or self.offset + count > len(self.content):
            raise SinglestepError(f"truncated fixture: {self.label}")
        chunk = self.content[self.offset:self.offset + count]
        self.offset += count
        return chunk

    def u32(self) -> int:
        return struct.unpack("<I", self.take(4))[0]

    def expect(self, magic: int) -> None:
        if self.u32() != magic:
            raise SinglestepError(f"bad magic in fixture: {self.label}")


def _read_name(reader: _Reader) -> str:
    _numbytes = reader.u32()
    reader.expect(0x89ABCDEF)
    length = reader.u32()
    if length > 4096:
        raise SinglestepError(f"oversized case name: {reader.label}")
    return reader.take(length).decode("utf-8")


def _read_state(reader: _Reader) -> tuple[dict[str, int], dict[int, int]]:
    _numbytes = reader.u32()
    reader.expect(0x01234567)
    state = {name: reader.u32() for name in REGISTER_ORDER}
    state["prefetch0"] = reader.u32()
    state["prefetch1"] = reader.u32()
    count = reader.u32()
    if count > MAX_RAM_WORDS:
        raise SinglestepError(f"oversized RAM list: {reader.label}")
    ram: dict[int, int] = {}
    for _ in range(count):
        address = reader.u32()
        value = struct.unpack("<H", reader.take(2))[0]
        if address >= 0x1000000:
            raise SinglestepError(f"RAM address outside 24-bit space: {reader.label}")
        if address & 1:
            raise SinglestepError(f"unaligned RAM word: {reader.label}")
        ram[address] = value
    return state, ram


def _read_transactions(reader: _Reader) -> tuple[int, bool]:
    _numbytes = reader.u32()
    reader.expect(0x456789AB)
    cycles = reader.u32()
    count = reader.u32()
    if count > 1_000_000:
        raise SinglestepError(f"oversized transaction list: {reader.label}")
    address_error = False
    for _ in range(count):
        kind = reader.take(1)[0]
        _cycles = reader.u32()
        if kind != 0:
            reader.take(20)
        if kind in (4, 5):
            # Kinds 4/5 are the fixture's read/write address errors (no AS
            # assert). These are the only cases whose frame the owned core
            # models with its own exception, so pin the expectation per case.
            address_error = True
    return cycles, address_error


def decode_bytes(content: bytes, label: str) -> list[Case]:
    if len(content) > MAX_FILE_BYTES:
        raise SinglestepError(f"fixture exceeds the bounded size: {label}")
    reader = _Reader(content, label)
    reader.expect(0x1A3F5D71)
    count = reader.u32()
    if count > MAX_CASES_PER_FILE:
        raise SinglestepError(f"fixture exceeds the bounded case count: {label}")
    cases: list[Case] = []
    for index in range(count):
        _numbytes = reader.u32()
        reader.expect(0xABC12367)
        name = _read_name(reader)
        initial, initial_ram = _read_state(reader)
        final, final_ram = _read_state(reader)
        cycles, expects_exception = _read_transactions(reader)
        if initial["pc"] >= 4:
            if initial_ram.get(initial["pc"] - 4) != initial["prefetch0"]:
                raise SinglestepError(
                    f"prefetched opcode disagrees with RAM: {label} case {index}")
            if initial_ram.get(initial["pc"] - 2) != initial["prefetch1"]:
                raise SinglestepError(
                    f"prefetched second word disagrees with RAM: {label} case {index}")
        cases.append(Case(index, name, initial, initial_ram, final, final_ram,
                          cycles, expects_exception))
    if reader.offset != len(content):
        raise SinglestepError(f"trailing bytes in fixture: {label}")
    return cases


def decode_file(path: Path) -> list[Case]:
    try:
        content = path.read_bytes()
    except OSError as error:
        raise SinglestepError(f"cannot read fixture: {path}") from error
    return decode_bytes(content, path.name)


def _hex(value: int) -> str:
    return f"{value:x}"


def _register_line(prefix: str, state: dict[str, int]) -> str:
    return prefix + " " + " ".join(_hex(state[name]) for name in REGISTER_ORDER)


def _ram_lines(prefix: str, ram: dict[int, int]) -> list[str]:
    lines = [f"{prefix} {_hex(len(ram))}"]
    for address in sorted(ram):
        lines.append(f"{_hex(address)} {_hex(ram[address])}")
    return lines


def vector_text(cases: Sequence[Case],
               mutate: dict[int, dict[str, object]] | None = None) -> str:
    """Render a compact vector. ``mutate`` maps case index to field overrides.

    Supported overrides: ``final`` (a partial register/ram dict), ``cycles``,
    ``initial_ram`` (a partial word dict) and ``expects_exception``.
    """
    overrides = mutate or {}
    lines = ["SINGLESTEP-VECTOR 1", f"CASES {len(cases):x}"]
    for case in cases:
        override = overrides.get(case.index, {})
        cycles = int(override.get("cycles", case.cycles))
        expected = int(override.get("expects_exception",
                                    case.expects_exception))
        lines.append(f"CASE {_hex(case.index)} {_hex(cycles)} {expected}")
        initial_ram = dict(case.initial_ram)
        initial_ram.update(override.get("initial_ram", {}))  # type: ignore[arg-type]
        lines.append(_register_line("I", case.initial))
        lines.extend(_ram_lines("R", initial_ram))
        final = dict(case.final)
        final.update(override.get("final", {}))  # type: ignore[arg-type]
        final_ram = dict(case.final_ram)
        final_ram.update(override.get("final_ram", {}))  # type: ignore[arg-type]
        lines.append(_register_line("F", final))
        lines.extend(_ram_lines("M", final_ram))
    return "\n".join(lines) + "\n"


def load_exclusions(path: Path = EXCLUSIONS_PATH) -> list[dict[str, str]]:
    try:
        document = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise SinglestepError(f"cannot read exclusions: {path}") from error
    if not isinstance(document, dict) or document.get("schema") != 1:
        raise SinglestepError("exclusion schema must be 1")
    entries = document.get("exclusions")
    if not isinstance(entries, list) or not entries:
        raise SinglestepError("exclusion list must be non-empty")
    normalized: list[tuple[tuple[int, str], dict[str, str]]] = []
    seen: set[tuple[str, str]] = set()
    for entry in entries:
        if not isinstance(entry, dict):
            raise SinglestepError("exclusion entry must be an object")
        opcode = entry.get("opcode")
        field_name = entry.get("field")
        reason = entry.get("reason")
        if not isinstance(opcode, str) or not isinstance(field_name, str):
            raise SinglestepError("exclusion entry needs string opcode and field")
        if not isinstance(reason, str) or not reason.strip():
            raise SinglestepError("exclusion entry needs a non-empty reason")
        if field_name not in KNOWN_FIELDS:
            raise SinglestepError(f"unknown excluded field: {field_name}")
        if opcode == "*":
            key = -1
        elif re.fullmatch(r"0x[0-9a-f]{1,4}", opcode):
            key = int(opcode, 16)
            if key > 0xFFFF:
                raise SinglestepError(f"opcode outside 16 bits: {opcode}")
        else:
            raise SinglestepError(f"malformed exclusion opcode: {opcode}")
        if (opcode, field_name) in seen:
            raise SinglestepError(f"duplicate exclusion: {opcode} {field_name}")
        seen.add((opcode, field_name))
        normalized.append(((key, field_name), {"opcode": opcode, "field": field_name, "reason": reason}))
    normalized.sort(key=lambda item: item[0])
    if [item[1] for item in normalized] != entries:
        raise SinglestepError("exclusions must be sorted by opcode then field")
    return [entry for _key, entry in normalized]


def exclusion_table(entries: Iterable[dict[str, str]]) -> str:
    lines = []
    for entry in entries:
        lines.append(f"{entry['opcode']} {entry['field']} {entry['reason']}")
    return "\n".join(lines) + "\n"


def parse_output(stdout: str) -> RunResult:
    summary: dict[str, int] = {}
    mismatches: list[dict[str, object]] = []
    unused: list[tuple[str, str]] = []
    used: list[tuple[str, str, int]] = []
    admitted: list[int] = []
    for line in stdout.splitlines():
        if line.startswith("SUMMARY "):
            summary = {key: int(value)
                       for key, value in (token.split("=", 1)
                                          for token in line.split()[1:])}
        elif line.startswith("MISMATCH "):
            tokens = line.split()
            record: dict[str, object] = {"index": int(tokens[1]),
                                         "field": tokens[2]}
            for token in tokens[3:]:
                key, value = token.split("=", 1)
                record[key] = int(value, 16)
            mismatches.append(record)
        elif line.startswith("EXCLUSION_UNUSED "):
            tokens = line.split()
            unused.append((tokens[1], tokens[2]))
        elif line.startswith("EXCLUSION_USED "):
            tokens = line.split()
            used.append((tokens[1], tokens[2], int(tokens[3])))
        elif line.startswith("ADMITTED "):
            admitted.append(int(line.split()[1]))
    return RunResult(returncode=0, stdout=stdout, stderr="", summary=summary,
                     mismatches=mismatches, unused=unused, used=used,
                     admitted_indices=admitted)


def run_vector(runner: Path, vector: str, table: str, *,
               timeout: int = 120, admitted: bool = False) -> RunResult:
    if not runner.is_file():
        raise SinglestepError(f"runner not found: {runner}")
    with tempfile.TemporaryDirectory(prefix="owned-cpu-singlestep-") as directory:
        vector_path = Path(directory) / "vector.txt"
        table_path = Path(directory) / "exclusions.txt"
        vector_path.write_text(vector, encoding="utf-8")
        table_path.write_text(table, encoding="utf-8")
        command = [str(runner), str(vector_path), str(table_path)]
        if admitted:
            command.append("--admitted")
        try:
            completed = subprocess.run(command, text=True, capture_output=True,
                                       timeout=timeout, check=False)
        except (OSError, subprocess.TimeoutExpired) as error:
            raise SinglestepError(f"runner failed: {type(error).__name__}") from error
    result = parse_output(completed.stdout)
    result.returncode = completed.returncode
    result.stderr = completed.stderr
    return result


def _describe(result: RunResult, cases: Sequence[Case], label: str) -> list[str]:
    errors: list[str] = []
    for record in result.mismatches:
        index = int(record["index"])
        name = cases[index].name if 0 <= index < len(cases) else f"case {index}"
        details = " ".join(f"{key}={value:x}" for key, value in record.items()
                           if key not in ("index", "field"))
        errors.append(f"{label}: {name}: field {record['field']} {details}")
    if result.summary.get("compared", 0) == 0:
        errors.append(f"{label}: no admitted cases were compared")
    return errors


def compare(runner: Path, fixture_dir: Path = FIXTURE_DIR,
            exclusions_path: Path = EXCLUSIONS_PATH,
            files: Sequence[str] = SELECTED_FILES,
            timeout: int = 120) -> dict[str, object]:
    if not files:
        raise SinglestepError("selected fixture file set is empty")
    entries = load_exclusions(exclusions_path)
    table = exclusion_table(entries)
    errors: list[str] = []
    used_union: set[tuple[str, str]] = set()
    totals = {"cases": 0, "admitted": 0, "not_admitted": 0, "exceptions": 0,
              "expected_exceptions": 0, "compared": 0, "mismatches": 0,
              "files": 0}
    per_file: list[str] = []
    for name in files:
        path = fixture_dir / name
        if not path.is_file():
            raise SinglestepError(f"selected fixture is missing: {path}")
        cases = decode_file(path)
        if not cases:
            raise SinglestepError(f"fixture has no cases: {path}")
        result = run_vector(runner, vector_text(cases), table, timeout=timeout,
                            admitted=True)
        used_union.update((opcode, field_name)
                          for opcode, field_name, _count in result.used)
        errors.extend(_describe(result, cases, name))
        # Pin the expected address-error population for the admitted cases of
        # this file. A regression that raises an exception for an admitted
        # instruction, or that silently drops a fixture address error, moves
        # this count and fails closed.
        expected_exceptions = sum(
            1 for index in result.admitted_indices
            if 0 <= index < len(cases) and cases[index].expects_exception)
        actual_exceptions = result.summary.get("exceptions", 0)
        if actual_exceptions != expected_exceptions:
            errors.append(
                f"{name}: {actual_exceptions} admitted address-error exceptions "
                f"differ from the pinned expectation of {expected_exceptions}")
        totals["files"] += 1
        totals["cases"] += result.summary.get("cases", 0)
        totals["admitted"] += result.summary.get("admitted", 0)
        totals["not_admitted"] += result.summary.get("not_admitted", 0)
        totals["exceptions"] += result.summary.get("exceptions", 0)
        totals["expected_exceptions"] += expected_exceptions
        totals["compared"] += result.summary.get("compared", 0)
        totals["mismatches"] += result.summary.get("mismatches", 0)
        per_file.append(
            f"{name}: cases={result.summary.get('cases', 0)} "
            f"admitted={result.summary.get('admitted', 0)} "
            f"not_admitted={result.summary.get('not_admitted', 0)} "
            f"exceptions={result.summary.get('exceptions', 0)} "
            f"expected_exceptions={expected_exceptions} "
            f"compared={result.summary.get('compared', 0)} "
            f"mismatches={result.summary.get('mismatches', 0)}")
    if totals["compared"] == 0:
        errors.append("no admitted cases were compared across the selected files")
    for entry in entries:
        if (entry["opcode"], entry["field"]) not in used_union:
            errors.append(
                f"exclusion never fired across the selected files: "
                f"{entry['opcode']} {entry['field']}")
    return {"ok": not errors, "errors": errors, "totals": totals,
            "per_file": per_file, "files": list(files),
            "exclusions": entries}


def main(arguments: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runner", type=Path, default=DEFAULT_RUNNER)
    parser.add_argument("--fixture-dir", type=Path, default=FIXTURE_DIR)
    parser.add_argument("--exclusions", type=Path, default=EXCLUSIONS_PATH)
    parser.add_argument("--timeout", type=int, default=120)
    options = parser.parse_args(arguments)
    try:
        report = compare(options.runner, options.fixture_dir, options.exclusions,
                         timeout=options.timeout)
    except SinglestepError as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 2
    print(f"FILES {report['totals']['files']}: " + ", ".join(report["files"]))
    for line in report["per_file"]:
        print(line)
    print("TOTALS " + " ".join(f"{key}={value}" for key, value in report["totals"].items()))
    if not report["ok"]:
        for error in report["errors"]:
            print(f"FAIL: {error}", file=sys.stderr)
        return 1
    print("PASS: pinned SingleStepTests comparison (MAME-derived, not hardware truth)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
