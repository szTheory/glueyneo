#!/usr/bin/env python3
"""Always-on structural check for the committed libfuturo contract diff.

The diff at tests/libfuturo/glueyneo-contract.diff is the machine-applicable
form of the eight extensions in docs/libfuturo-extension-proposal.md. This
check never needs a libfuturo checkout: it proves the committed artifact is a
non-empty unified diff with a trailing newline, names only the pinned header on
both sides, contains no absolute or parent-relative path, has at least one hunk
whose declared line counts match its body, and carries every extension marker on
an added, non-comment line.

The --json result is the evidence record: the diff path, SHA-256, byte count,
marker set, hunk count and outcome.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

PIN_HEADER = "include/libfuturo/libfuturo.h"
SIDES = ("a/" + PIN_HEADER, "b/" + PIN_HEADER)
MARKERS = (
    "lf_load_v2",
    "lf_region_role",
    "lf_input_v2",
    "LF_TIME_MVS_MASTER_TICK",
    "LF_VIDEO_XRGB8888",
    "lf_save_receipt",
    "lf_error_detail",
    "lf_lifecycle_policy",
)
HEADER_LINE = re.compile(r"^(?:--- |\+\+\+ |diff --git )")
HUNK_HEADER = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")
PATH_TOKEN = re.compile(r"[^\s]+")


class DiffError(RuntimeError):
    pass


def path_tokens(line: str) -> list[str]:
    """Return the path tokens on a unified-diff header line."""
    if line.startswith("diff --git "):
        rest = line[len("diff --git ") :]
        return [token for token in rest.split(" ") if token]
    rest = line[4:]
    # A traditional header may carry a tab-separated timestamp.
    return [rest.split("\t", 1)[0].strip()]


def check_diff(path: Path) -> dict:
    if not path.is_file():
        raise DiffError(f"diff is not a regular file: {path}")
    raw = path.read_bytes()
    if not raw:
        raise DiffError("diff is empty")
    if not raw.endswith(b"\n"):
        raise DiffError("diff does not end with a newline")
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as error:
        raise DiffError(f"diff is not UTF-8: {error}") from error

    lines = text.splitlines()
    hunks = 0
    added_lines: list[str] = []
    in_hunk = False
    old_remaining = 0
    new_remaining = 0
    for line in lines:
        header = HUNK_HEADER.match(line)
        if header:
            if in_hunk and (old_remaining != 0 or new_remaining != 0):
                raise DiffError(
                    f"hunk {hunks} line counts do not match its header")
            hunks += 1
            in_hunk = True
            old_remaining = int(header.group(2) or "1")
            new_remaining = int(header.group(4) or "1")
            continue
        if not in_hunk:
            continue
        if line.startswith("\\ No newline at end of file"):
            continue
        if line.startswith("+"):
            added_lines.append(line[1:])
            new_remaining -= 1
        elif line.startswith("-"):
            old_remaining -= 1
        elif line.startswith(" "):
            old_remaining -= 1
            new_remaining -= 1
        else:
            raise DiffError(f"unexpected line inside a hunk: {line!r}")
        if old_remaining < 0 or new_remaining < 0:
            raise DiffError(
                f"hunk {hunks} carries more lines than its header declares")
    if in_hunk and (old_remaining != 0 or new_remaining != 0):
        raise DiffError(f"hunk {hunks} line counts do not match its header")
    if hunks < 1:
        raise DiffError("diff contains no hunk")

    header_lines = [line for line in lines if HEADER_LINE.match(line)]
    if not header_lines:
        raise DiffError("diff has no file header lines")
    seen: list[str] = []
    for line in header_lines:
        for token in path_tokens(line):
            token = token.strip()
            if token.startswith("/"):
                raise DiffError(f"diff names an absolute path: {token}")
            segments = token.replace("\\", "/").split("/")
            if ".." in segments:
                raise DiffError(f"diff names a parent-relative path: {token}")
            if token not in SIDES:
                raise DiffError(
                    f"diff names a path other than the pinned header: {token}"
                )
            seen.append(token)
    if set(seen) != set(SIDES):
        raise DiffError(
            "diff does not name both sides of the pinned header: "
            f"{sorted(set(seen))}"
        )

    # Every extension marker must appear on an added, non-comment line. A
    # context line, a removed line or an added comment cannot satisfy the
    # structural claim.
    declaration_lines = [
        line for line in added_lines
        if not line.lstrip().startswith(("/*", "*", "//", "#"))
    ]
    missing = [marker for marker in MARKERS
               if not any(marker in line for line in declaration_lines)]
    if missing:
        raise DiffError(f"diff is missing extension markers on added lines: {missing}")

    return {
        "diff": {
            "path": str(path),
            "sha256": hashlib.sha256(raw).hexdigest(),
            "bytes": len(raw),
        },
        "hunks": hunks,
        "markers": {marker: True for marker in MARKERS},
        "outcome": "pass",
        "schema_version": 1,
    }


def emit(result: dict, json_path: Path | None) -> None:
    text = json.dumps(result, sort_keys=True, separators=(",", ":")) + "\n"
    if json_path is not None:
        json_path.parent.mkdir(parents=True, exist_ok=True)
        with open(json_path, "w", encoding="utf-8", newline="\n") as stream:
            stream.write(text)
    print(text, end="")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Structurally check the committed libfuturo contract diff."
    )
    parser.add_argument("--diff", required=True, type=Path)
    parser.add_argument("--json", type=Path)
    args = parser.parse_args(argv)

    try:
        result = check_diff(args.diff)
    except DiffError as error:
        result = {
            "diff": {"path": str(args.diff)},
            "outcome": "fail",
            "reason": str(error),
            "schema_version": 1,
        }
        emit(result, args.json)
        print(f"libfuturo contract diff failed: {error}", file=sys.stderr)
        return 1

    emit(result, args.json)
    print(
        "libfuturo contract diff passed: "
        f"{result['hunks']} hunks, {len(MARKERS)} markers, "
        f"{result['diff']['bytes']} bytes"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
