#!/usr/bin/env python3
"""Named timing-citation audit for the owned-CPU contract documents.

The audit parses exactly three bounded regions and treats every markdown table
data row as one citation row. A row may not take a clock value from the
MC68000's 8-bit-bus execution-time material or from the later processor. Those
sources are identified by four canonical tokens held in ``PROHIBITED_TOKENS`` so
the audit and its controls cannot disagree.

A prohibited mention is accepted only through an exact, reason-bearing record in
the exclusion file, keyed by document path, normalized row label and canonical
token. A missing region, a malformed exclusion file, an unmatched mention or a
stale record all fail closed. Standard library only.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

# Canonical prohibited timing-source tokens, in the order the audit reports
# them. The first two name the MC68000's 8-bit-bus execution-time material; the
# last two name the later processor. Detection is case-insensitive.
PROHIBITED_TOKENS = ("Section 7", "Table 7-15", "Section 9", "68010")
TOKEN_EIGHT_BIT_SECTION, TOKEN_EIGHT_BIT_TABLE = PROHIBITED_TOKENS[0:2]
TOKEN_LATER_SECTION, TOKEN_LATER_MODEL = PROHIBITED_TOKENS[2:4]

ORACLE_TIMING_HEADING = "## Timing table and accounting limits"
ORACLE_REGISTRY_HEADING = "## Instruction family registry — Phase 25"
SUBSET_HEADING = "## Supported operations"
SUBSET_TERMINATOR = "User execution of"

ORACLE_DOCUMENT = "tests/owned_cpu/ORACLE.md"
SUBSET_DOCUMENT = "experiments/owned_cpu/SUBSET.md"
DEFAULT_ORACLE = ROOT / ORACLE_DOCUMENT
DEFAULT_SUBSET = ROOT / SUBSET_DOCUMENT
DEFAULT_EXCLUSIONS = ROOT / "experiments/owned_cpu/timing-citation-exclusions.json"

SEPARATOR_CELL = re.compile(r"^:?-{3,}:?$")


class ParseError(RuntimeError):
    """A usage, document-shape or exclusion-file problem (exit 2)."""


class SelfTestError(RuntimeError):
    """A control failed to observe the direction it exists to prove (exit 1)."""


def _read_lines(path: Path) -> list[str]:
    try:
        return path.read_text(encoding="utf-8").splitlines()
    except OSError as error:
        raise ParseError(f"cannot read {path}: {error}") from error


def _region(
    lines: list[str],
    heading: str,
    path: Path,
    terminator: str | None = None,
) -> tuple[int, int]:
    """Return the half-open line range of a bounded region.

    A missing heading or closing boundary is a parse failure, so a renamed
    heading cannot silently narrow the audit.
    """
    start = next((index for index, line in enumerate(lines)
                  if line.rstrip() == heading), None)
    if start is None:
        raise ParseError(f"missing region heading {heading!r} in {path}")
    if terminator is not None:
        end = next((index for index in range(start + 1, len(lines))
                    if lines[index].startswith(terminator)), None)
        if end is None:
            raise ParseError(
                f"missing region terminator {terminator!r} after {heading!r} in {path}")
    else:
        end = next((index for index in range(start + 1, len(lines))
                    if lines[index].startswith("## ")), None)
        if end is None:
            raise ParseError(
                f"missing closing level-two heading after {heading!r} in {path}")
    return start + 1, end


def _is_separator(cells: list[str]) -> bool:
    meaningful = [cell for cell in cells if cell]
    return bool(meaningful) and all(SEPARATOR_CELL.fullmatch(cell) for cell in meaningful)


def _table_rows(lines: list[str], start: int, end: int):
    """Yield (line number, normalized row label, raw text) for data rows only."""
    for index in range(start, end):
        stripped = lines[index].strip()
        if not stripped.startswith("|"):
            continue
        cells = [cell.strip() for cell in stripped.strip("|").split("|")]
        if _is_separator(cells):
            continue
        if index + 1 < end:
            following = lines[index + 1].strip()
            if following.startswith("|"):
                following_cells = [cell.strip()
                                   for cell in following.strip("|").split("|")]
                if _is_separator(following_cells):
                    continue  # this row is a table header
        label = cells[0].replace("`", "").strip()
        yield index + 1, label, stripped


def _occurrences(lines: list[str], start: int, end: int, document: str) -> list[dict]:
    found: list[dict] = []
    for line_number, label, text in _table_rows(lines, start, end):
        lowered = text.lower()
        for token in PROHIBITED_TOKENS:
            if token.lower() in lowered:
                found.append({
                    "document": document,
                    "line": line_number,
                    "row": label,
                    "token": token,
                })
    return found


def document_key(path: Path) -> str:
    """Repository-relative POSIX document key used by exclusion records."""
    try:
        return path.resolve().relative_to(ROOT.resolve()).as_posix()
    except ValueError as error:
        raise ParseError(f"document outside the repository: {path}") from error


def load_exclusions(path: Path) -> dict:
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as error:
        raise ParseError(f"cannot read exclusion file {path}: {error}") from error
    try:
        data = json.loads(text)
    except json.JSONDecodeError as error:
        raise ParseError(f"malformed exclusion file {path}: {error}") from error
    if not isinstance(data, dict):
        raise ParseError("exclusion file must be a JSON object")
    if data.get("schema") != 1:
        raise ParseError("unsupported exclusion schema (expected 1)")
    scope = data.get("scope")
    if not isinstance(scope, str) or not scope.strip():
        raise ParseError("exclusion file needs a non-empty scope sentence")
    items = data.get("exclusions")
    if not isinstance(items, list):
        raise ParseError("exclusion file needs an exclusions array")

    records: list[dict] = []
    seen: set[tuple[str, str, str]] = set()
    for index, item in enumerate(items):
        if not isinstance(item, dict):
            raise ParseError(f"exclusion {index} is not an object")
        for field in ("document", "row", "token", "reason"):
            value = item.get(field)
            if not isinstance(value, str) or not value.strip():
                raise ParseError(f"exclusion {index} is missing a non-empty {field}")
        document = item["document"].strip()
        row = item["row"].strip()
        token = item["token"].strip()
        reason = item["reason"].strip()
        if document.startswith("/") or ".." in Path(document).parts:
            raise ParseError(f"exclusion {index} document is not a relative POSIX path")
        if token not in PROHIBITED_TOKENS:
            raise ParseError(f"exclusion {index} token {token!r} is not canonical")
        key = (document, row, token)
        if key in seen:
            raise ParseError(f"duplicate exclusion record {key}")
        seen.add(key)
        records.append({
            "document": document,
            "row": row,
            "token": token,
            "reason": reason,
        })
    return {"schema": 1, "scope": scope.strip(), "exclusions": records}


def audit(
    oracle_path: Path,
    subset_path: Path,
    exclusions_path: Path,
    oracle_document: str,
    subset_document: str,
) -> tuple[list[dict], list[str], list[str]]:
    """Return (occurrences, unmatched findings, stale records)."""
    oracle_lines = _read_lines(oracle_path)
    subset_lines = _read_lines(subset_path)

    regions = (
        (oracle_path, oracle_lines, ORACLE_TIMING_HEADING, None, oracle_document),
        (oracle_path, oracle_lines, ORACLE_REGISTRY_HEADING, None, oracle_document),
        (subset_path, subset_lines, SUBSET_HEADING, SUBSET_TERMINATOR, subset_document),
    )
    occurrences: list[dict] = []
    for path, lines, heading, terminator, document in regions:
        start, end = _region(lines, heading, path, terminator)
        occurrences.extend(_occurrences(lines, start, end, document))

    exclusions = load_exclusions(exclusions_path)
    records = {(record["document"], record["row"], record["token"]): record
               for record in exclusions["exclusions"]}

    findings: list[str] = []
    used: set[tuple[str, str, str]] = set()
    for occurrence in occurrences:
        key = (occurrence["document"], occurrence["row"], occurrence["token"])
        if key in records:
            occurrence["matched"] = True
            used.add(key)
        else:
            occurrence["matched"] = False
            findings.append(
                f"{occurrence['document']}:{occurrence['line']}: unmatched timing citation "
                f"row={occurrence['row']!r} token={occurrence['token']!r}")

    stale = [
        f"{record['document']}: stale exclusion row={record['row']!r} token={record['token']!r}"
        for key, record in records.items() if key not in used
    ]
    return occurrences, findings, stale


def self_test() -> dict:
    controls: list[str] = []

    def expect(condition: bool, message: str) -> None:
        if not condition:
            raise SelfTestError(message)

    def expect_parse_failure(action, name: str) -> None:
        try:
            action()
        except ParseError:
            controls.append(name)
            return
        raise SelfTestError(f"self-test control did not fail closed: {name}")

    with tempfile.TemporaryDirectory(prefix="timing-citations-") as directory:
        tree = Path(directory)
        oracle = tree / "ORACLE.md"
        subset = tree / "SUBSET.md"
        exclusions = tree / "exclusions.json"
        oracle.write_bytes((ROOT / ORACLE_DOCUMENT).read_bytes())
        subset.write_bytes((ROOT / SUBSET_DOCUMENT).read_bytes())
        exclusions.write_bytes(DEFAULT_EXCLUSIONS.read_bytes())

        occurrences, findings, stale = audit(
            oracle, subset, exclusions, ORACLE_DOCUMENT, SUBSET_DOCUMENT)
        expect(not findings, f"committed documents reported unmatched citations: {findings}")
        expect(not stale, f"committed documents reported stale exclusions: {stale}")
        expect(len(occurrences) == 10,
               f"expected ten reason-bearing exclusions, found {len(occurrences)}")
        controls.append("committed documents pass with ten matched exclusions")

        base_lines = oracle.read_text(encoding="utf-8").splitlines()
        _, insert_at = _region(base_lines, ORACLE_TIMING_HEADING, oracle)
        base_exclusions = exclusions.read_text(encoding="utf-8")

        planted = (
            ("planted eight-bit-bus table row", TOKEN_EIGHT_BIT_TABLE,
             "planted-eight-bit-bus-table-row",
             f"| planted-eight-bit-bus-table-row | 4 | {TOKEN_EIGHT_BIT_TABLE}, printed p. 7-11 |"),
            ("planted eight-bit-bus section row", TOKEN_EIGHT_BIT_SECTION,
             "planted-eight-bit-bus-section-row",
             f"| planted-eight-bit-bus-section-row | 4 | {TOKEN_EIGHT_BIT_SECTION} execution timing |"),
            ("planted later-processor section row", TOKEN_LATER_SECTION,
             "planted-later-processor-section-row",
             f"| planted-later-processor-section-row | 4 | {TOKEN_LATER_SECTION} timing |"),
            ("planted later-processor model row", TOKEN_LATER_MODEL,
             "planted-later-processor-model-row",
             f"| planted-later-processor-model-row | 4 | 14-clock {TOKEN_LATER_MODEL} column |"),
        )
        for name, token, label, row_text in planted:
            with_row = base_lines[:insert_at] + [row_text] + base_lines[insert_at:]
            oracle.write_text("\n".join(with_row) + "\n", encoding="utf-8")
            _, planted_findings, planted_stale = audit(
                oracle, subset, exclusions, ORACLE_DOCUMENT, SUBSET_DOCUMENT)
            expect(len(planted_findings) == 1,
                   f"{name} did not yield exactly one finding: {planted_findings}")
            expect(label in planted_findings[0] and token in planted_findings[0],
                   f"{name} was not named with its token: {planted_findings[0]}")
            expect(not planted_stale,
                   f"{name} disturbed the baseline exclusions: {planted_stale}")
            controls.append(name)
        oracle.write_bytes((ROOT / ORACLE_DOCUMENT).read_bytes())

        data = json.loads(base_exclusions)
        target = {"document": ORACLE_DOCUMENT,
                  "row": "MOVE.W SR,Dn (reached bounded route)",
                  "token": TOKEN_LATER_MODEL}
        expect(any(item.get("document") == target["document"]
                   and item.get("row") == target["row"]
                   and item.get("token") == target["token"]
                   for item in data["exclusions"]),
               "the reference exclusion used by the controls is missing")

        removed = json.loads(base_exclusions)
        removed["exclusions"] = [
            item for item in removed["exclusions"]
            if not (item.get("document") == target["document"]
                    and item.get("row") == target["row"]
                    and item.get("token") == target["token"])]
        exclusions.write_text(json.dumps(removed, indent=2) + "\n", encoding="utf-8")
        _, removed_findings, _ = audit(
            oracle, subset, exclusions, ORACLE_DOCUMENT, SUBSET_DOCUMENT)
        expect(len(removed_findings) == 1
               and target["row"] in removed_findings[0]
               and target["token"] in removed_findings[0],
               f"deleting the reference exclusion did not fail exactly that row: {removed_findings}")
        controls.append("deleting an exact exclusion fails the same occurrence")

        exclusions.write_text(base_exclusions, encoding="utf-8")
        _, restored_findings, restored_stale = audit(
            oracle, subset, exclusions, ORACLE_DOCUMENT, SUBSET_DOCUMENT)
        expect(not restored_findings and not restored_stale,
               "restoring the exact exclusion did not pass")
        controls.append("restoring the exact exclusion passes")

        stale_data = json.loads(base_exclusions)
        stale_data["exclusions"].append({
            "document": ORACLE_DOCUMENT,
            "row": "planted-stale-row-that-does-not-exist",
            "token": TOKEN_LATER_MODEL,
            "reason": "Self-test control: this record intentionally matches no row.",
        })
        exclusions.write_text(json.dumps(stale_data, indent=2) + "\n", encoding="utf-8")
        _, stale_findings, stale_records = audit(
            oracle, subset, exclusions, ORACLE_DOCUMENT, SUBSET_DOCUMENT)
        expect(not stale_findings and len(stale_records) == 1
               and "planted-stale-row-that-does-not-exist" in stale_records[0],
               f"an unmatched exclusion record was not reported stale: {stale_records}")
        controls.append("an exclusion that matches nothing is stale")

        exclusions.write_text("{ not json", encoding="utf-8")
        expect_parse_failure(
            lambda: audit(oracle, subset, exclusions, ORACLE_DOCUMENT, SUBSET_DOCUMENT),
            "a malformed exclusion file exits 2")

        exclusions.write_text(base_exclusions, encoding="utf-8")
        oracle.write_text("\n".join(
            line for line in base_lines) + "\n", encoding="utf-8")

    return {"status": "pass", "controls": controls}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", nargs="?", default="check", choices=("check",))
    parser.add_argument("--oracle", type=Path, default=DEFAULT_ORACLE)
    parser.add_argument("--subset", type=Path, default=DEFAULT_SUBSET)
    parser.add_argument("--exclusions", type=Path, default=DEFAULT_EXCLUSIONS)
    parser.add_argument("--list", action="store_true", dest="list_mode")
    parser.add_argument("--self-test", action="store_true")
    options = parser.parse_args(argv)

    try:
        if options.self_test:
            print(json.dumps(self_test(), indent=2))
            return 0

        oracle_document = document_key(options.oracle)
        subset_document = document_key(options.subset)
        occurrences, findings, stale = audit(
            options.oracle, options.subset, options.exclusions,
            oracle_document, subset_document)

        if options.list_mode:
            for occurrence in occurrences:
                status = "matched" if occurrence["matched"] else "UNMATCHED"
                print(f"{occurrence['document']}:{occurrence['line']}: "
                      f"row={occurrence['row']!r} token={occurrence['token']!r} {status}")
            for line in stale:
                print("STALE " + line)
            print(f"summary: {len(occurrences)} occurrences, "
                  f"{len(findings)} unmatched, {len(stale)} stale")
            return 1 if findings or stale else 0

        if findings or stale:
            for line in findings + stale:
                print(line, file=sys.stderr)
            return 1
        print(f"timing-citation audit: {len(occurrences)} matched exclusions, "
              "0 violations, 0 stale records")
        return 0
    except ParseError as error:
        print("FAIL: " + str(error).replace(str(ROOT), "<source>"), file=sys.stderr)
        return 2
    except SelfTestError as error:
        print("FAIL: " + str(error).replace(str(ROOT), "<source>"), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
