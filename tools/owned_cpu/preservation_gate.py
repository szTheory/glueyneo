#!/usr/bin/env python3
"""Recomputed preservation receipt for the owned-CPU admitted set and 64K boundary.

Phase 26 must prove that the Phase 25 family refactor kept every previously
admitted exact form and every closed neighbor. This tool binds that proof to a
canonical, path-free receipt and recomputes every field from the tree and the
built binaries on each check:

* the admitted-form denominator and label digest from the SUBSET
  "## Supported operations" table;
* the owned-CPU CTest inventory from ``ctest -N -L owned-cpu``;
* the closed-neighbor control inventory from ``RUN_TEST`` registrations in
  ``tests/owned_cpu/*.c`` whose name contains ``stay_unsupported``;
* the 65536-opcode classification digest from ``owned_cpu_families
  --matrix-emit`` written to a per-invocation temporary file;
* the baseline and ordered delta file digests; and
* the core digest of ``experiments/owned_cpu/cpu.c``.

``check`` also runs ``family_matrix.py check`` so the receipt cannot certify a
classification the union checker rejects. The recorded ``source_revision`` must
hold the recorded ``core_sha256`` bytes, so a dirty ``cpu.c`` is not certified.
A stored count or digest is never trusted: every mismatch is reported as one
line naming the receipt field and the observed versus recorded value. Standard
library only.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Callable

ROOT = Path(__file__).resolve().parents[2]

SUBSET_PATH = ROOT / "experiments/owned_cpu/SUBSET.md"
ORACLE_PATH = ROOT / "tests/owned_cpu/ORACLE.md"
BASELINE_PATH = ROOT / "experiments/owned_cpu/opcode-classification-v1.txt"
RECEIPT_PATH = ROOT / "experiments/owned_cpu/preservation-gate-26.json"
DELTA_DIR = ROOT / "experiments/owned_cpu"
CORE_PATH = ROOT / "experiments/owned_cpu/cpu.c"
CORE_RELATIVE = CORE_PATH.relative_to(ROOT).as_posix()
TEST_DIR = ROOT / "tests/owned_cpu"
FAMILY_MATRIX = ROOT / "tools/owned_cpu/family_matrix.py"

# The committed Phase 25 delta chain in batch order. The empty 25-09 file is the
# final reconciliation batch, so the current classification equals the frozen
# baseline plus these six deltas.
DEFAULT_DELTAS = tuple(
    DELTA_DIR / f"opcode-classification-delta-25-{batch}.txt"
    for batch in ("02", "03", "04", "05", "06", "09")
)

SUBSET_HEADING = "## Supported operations"
SUBSET_TERMINATOR = "User execution of"

RECEIPT_SCHEMA = 1
RECEIPT_PHASE = 26
RECEIPT_REQUIREMENT = "TIME-01"
RECEIPT_SCOPE = (
    "Binds admitted-form completeness and the fail-closed 64K boundary only."
)

SEPARATOR_CELL = re.compile(r"^:?-{3,}:?$")
RUN_TEST = re.compile(r"RUN_TEST\(([A-Za-z0-9_]+)\)")
BLOCK_COMMENT = re.compile(r"/\*.*?\*/", re.S)
LINE_COMMENT = re.compile(r"//[^\n]*")
PREPROCESSOR = re.compile(r"^\s*#\s*(if|ifdef|ifndef|elif|else|endif)\b(.*)$")
CTEST_TEST = re.compile(r"^\s*Test\s+#\d+:\s+(.+?)\s*$")
CTEST_DISABLED = " (Disabled)"
CTEST_TOTAL = re.compile(r"^Total Tests:\s*(\d+)\s*$")
HEX64 = re.compile(r"^[0-9a-f]{64}$")
REVISION = re.compile(r"^[0-9a-f]{40}$")

COUNT_FIELDS = ("admitted_rows", "owned_cpu_ctest_cases", "closed_neighbor_controls",
                "classification_lines")
DIGEST_FIELDS = ("admitted_labels_sha256", "owned_cpu_ctest_names_sha256",
                 "closed_neighbor_names_sha256", "classification_sha256",
                 "baseline_sha256", "core_sha256")
COMPARED_FIELDS = (
    "admitted_rows", "admitted_labels_sha256",
    "owned_cpu_ctest_cases", "owned_cpu_ctest_names_sha256",
    "closed_neighbor_controls", "closed_neighbor_names_sha256",
    "classification_sha256", "classification_lines",
    "baseline_sha256", "deltas", "core_sha256", "source_revision",
)
RECEIPT_FIELDS = frozenset(
    ("schema", "phase", "requirement", "scope") + COMPARED_FIELDS
)


class GateError(RuntimeError):
    """Malformed or unreadable input (exit 2)."""


class BuildArtifactError(RuntimeError):
    """A required build artifact is missing or unusable (exit 1)."""


class FindingError(RuntimeError):
    """A checked artifact disagrees with the receipt (exit 1)."""


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_path(path: Path) -> str:
    try:
        return sha256_bytes(path.read_bytes())
    except OSError as error:
        raise GateError(f"cannot read {repository_path(path)}: {error}") from error


def repository_path(path: Path) -> str:
    """Repository-relative POSIX path, or a stable marker for outside inputs."""
    try:
        return path.resolve().relative_to(ROOT.resolve()).as_posix()
    except ValueError:
        return path.name


def require_readable(path: Path, label: str) -> None:
    try:
        path.read_bytes()
    except OSError as error:
        raise GateError(f"cannot read {label} {repository_path(path)}: {error}") from error


def join_digest(values: list[str]) -> str:
    return sha256_bytes("\n".join(values).encode("utf-8"))


# ---------------------------------------------------------------------------
# Admitted-form denominator


def _table_data_rows(lines: list[str], start: int, end: int):
    """Yield first cells of markdown data rows in a bounded region."""
    for index in range(start, end):
        stripped = lines[index].strip()
        if not stripped.startswith("|"):
            continue
        cells = [cell.strip() for cell in stripped.strip("|").split("|")]
        if all(SEPARATOR_CELL.fullmatch(cell) for cell in cells if cell):
            continue
        if index + 1 < end:
            following = lines[index + 1].strip()
            if following.startswith("|"):
                following_cells = [cell.strip()
                                   for cell in following.strip("|").split("|")]
                if all(SEPARATOR_CELL.fullmatch(cell) for cell in following_cells if cell):
                    continue  # this row is a table header
        yield cells


def parse_admitted_labels(text: str, *, label: str) -> list[str]:
    lines = text.splitlines()
    try:
        start = lines.index(SUBSET_HEADING)
    except ValueError as error:
        raise GateError(f"{label}: missing region heading {SUBSET_HEADING!r}") from error
    end = next((index for index in range(start + 1, len(lines))
                if lines[index].startswith(SUBSET_TERMINATOR)), None)
    if end is None:
        raise GateError(
            f"{label}: missing region terminator {SUBSET_TERMINATOR!r} after {SUBSET_HEADING!r}")
    labels: list[str] = []
    for cells in _table_data_rows(lines, start + 1, end):
        if not cells or not cells[0].startswith("`"):
            continue
        normalized = " ".join(cells[0].replace("`", "").split())
        if normalized:
            labels.append(normalized)
    return labels


def admitted_inventory(subset_path: Path) -> dict[str, Any]:
    require_readable(subset_path, "subset")
    try:
        text = subset_path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        raise GateError(f"cannot decode subset {repository_path(subset_path)}: {error}") from error
    labels = parse_admitted_labels(text, label=repository_path(subset_path))
    return {
        "admitted_rows": len(labels),
        "admitted_labels_sha256": join_digest(sorted(labels)),
    }


# ---------------------------------------------------------------------------
# Owned-CPU CTest inventory


def parse_ctest_names(text: str, *, label: str) -> tuple[list[str], int]:
    names: list[str] = []
    total: int | None = None
    for line in text.splitlines():
        match = CTEST_TEST.match(line)
        if match is not None:
            name = match.group(1)
            if name.endswith(CTEST_DISABLED):
                name = name[:-len(CTEST_DISABLED)].rstrip()
            names.append(name)
            continue
        total_match = CTEST_TOTAL.match(line.strip())
        if total_match is not None:
            total = int(total_match.group(1))
    if total is None:
        raise GateError(f"{label}: ctest output has no 'Total Tests' line")
    return names, total


def ctest_inventory(build_dir: Path) -> dict[str, Any]:
    if not build_dir.is_dir():
        raise BuildArtifactError(f"missing build directory {repository_path(build_dir)}")
    command = ["ctest", "--test-dir", str(build_dir), "-N", "-L", "owned-cpu"]
    try:
        result = subprocess.run(command, text=True, capture_output=True, check=False)
    except OSError as error:
        raise BuildArtifactError(f"cannot run ctest: {error}") from error
    if result.returncode != 0:
        raise BuildArtifactError(
            f"ctest listing failed with exit {result.returncode}: {result.stderr.strip()}")
    names, total = parse_ctest_names(result.stdout, label="ctest -N -L owned-cpu")
    if total != len(names):
        raise GateError(
            f"ctest total {total} disagrees with {len(names)} parsed test names")
    unique = sorted(set(names))
    return {
        "owned_cpu_ctest_cases": len(unique),
        "owned_cpu_ctest_names_sha256": join_digest(unique),
    }


# ---------------------------------------------------------------------------
# Closed-neighbor control inventory


def live_source(text: str) -> str:
    """Source text with comments and disabled ``#if 0`` regions removed.

    A control that appears only in a comment or inside a disabled preprocessor
    region never runs, so it must not count toward the closed-neighbor
    denominator. The scan is conservative: an ``#if`` condition other than a
    literal zero is treated as live, and a disabled ``#if 0`` frame becomes live
    again at its ``#else``/``#elif`` branch, which is what the compiler does.
    """
    text = BLOCK_COMMENT.sub("", text)
    text = LINE_COMMENT.sub("", text)
    kept: list[str] = []
    disabled: list[bool] = []
    for line in text.splitlines():
        directive = PREPROCESSOR.match(line)
        if directive is not None:
            keyword = directive.group(1)
            rest = directive.group(2).strip()
            if keyword in ("if", "ifdef", "ifndef"):
                disabled.append(keyword == "if" and rest == "0")
                continue
            if keyword in ("else", "elif"):
                if disabled:
                    disabled[-1] = False
                continue
            if keyword == "endif" and disabled:
                disabled.pop()
                continue
        if not any(disabled):
            kept.append(line)
    return "\n".join(kept)


def parse_neighbor_names(texts: dict[str, str]) -> list[str]:
    names: set[str] = set()
    for text in texts.values():
        for match in RUN_TEST.finditer(live_source(text)):
            name = match.group(1)
            if "stay_unsupported" in name:
                names.add(name)
    return sorted(names)


def neighbor_inventory(directory: Path) -> dict[str, Any]:
    if not directory.is_dir():
        raise GateError(f"missing test directory {repository_path(directory)}")
    texts: dict[str, str] = {}
    for path in sorted(directory.glob("*.c")):
        try:
            texts[path.name] = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as error:
            raise GateError(f"cannot read {repository_path(path)}: {error}") from error
    names = parse_neighbor_names(texts)
    return {
        "closed_neighbor_controls": len(names),
        "closed_neighbor_names_sha256": join_digest(names),
    }


# ---------------------------------------------------------------------------
# 64K classification, baseline and deltas


def families_executable(build_dir: Path) -> Path:
    candidate = build_dir / "experiments/owned_cpu/owned_cpu_families"
    if not candidate.is_file():
        raise BuildArtifactError(
            f"missing owned_cpu_families under {repository_path(build_dir)}")
    return candidate


def classification_inventory(build_dir: Path) -> dict[str, Any]:
    executable = families_executable(build_dir)
    with tempfile.TemporaryDirectory(prefix="glueyneo-preservation-gate-") as scratch:
        emitted = Path(scratch) / "matrix.txt"
        try:
            result = subprocess.run(
                [str(executable), "--matrix-emit", str(emitted)],
                text=True, capture_output=True, check=False)
        except OSError as error:
            raise BuildArtifactError(f"cannot run owned_cpu_families: {error}") from error
        if result.returncode != 0:
            raise BuildArtifactError(
                f"owned_cpu_families --matrix-emit failed with exit {result.returncode}")
        try:
            data = emitted.read_bytes()
        except OSError as error:
            raise BuildArtifactError(f"matrix emit wrote no readable file: {error}") from error
    return {
        "classification_sha256": sha256_bytes(data),
        "classification_lines": len(data.splitlines()),
    }


def delta_entries(deltas: list[Path]) -> list[dict[str, str]]:
    entries: list[dict[str, str]] = []
    for path in deltas:
        require_readable(path, "delta")
        entries.append({"path": repository_path(path), "sha256": sha256_path(path)})
    return entries


def source_revision() -> str:
    try:
        result = subprocess.run(
            ["git", "-C", str(ROOT), "log", "-1", "--format=%H", "--",
             CORE_RELATIVE],
            text=True, capture_output=True, check=False)
    except OSError as error:
        raise GateError(f"cannot run git: {error}") from error
    revision = result.stdout.strip()
    if result.returncode != 0 or REVISION.fullmatch(revision) is None:
        raise GateError("cannot resolve the core source revision from git")
    return revision


def revision_blob_digest(revision: str, relative: str) -> str | None:
    """SHA-256 of a repository-relative file at a revision, or None if absent."""
    try:
        result = subprocess.run(
            ["git", "-C", str(ROOT), "show", f"{revision}:{relative}"],
            capture_output=True, check=False)
    except OSError as error:
        raise GateError(f"cannot run git: {error}") from error
    if result.returncode != 0:
        return None
    return sha256_bytes(result.stdout)


def core_binding_failure(source_revision: str, core_sha256: str,
                         blob_digest: Callable[[str, str], str | None]) -> str | None:
    """Report a working-tree core that the recorded revision does not hold.

    The receipt's ``core_sha256`` is the working-tree digest, so without this
    binding a dirty ``cpu.c`` could be certified against a revision that holds
    different bytes.
    """
    digest = blob_digest(source_revision, CORE_RELATIVE)
    if digest is None:
        return f"source_revision: cannot read {CORE_RELATIVE} at {source_revision}"
    if digest != core_sha256:
        return (f"core_sha256: the working tree {CORE_RELATIVE} does not match "
                f"revision {source_revision}")
    return None


def derive(build_dir: Path, subset: Path, oracle: Path, baseline: Path,
           deltas: list[Path]) -> dict[str, Any]:
    require_readable(oracle, "oracle")
    require_readable(baseline, "baseline")
    derived: dict[str, Any] = {}
    derived.update(admitted_inventory(subset))
    derived.update(ctest_inventory(build_dir))
    derived.update(neighbor_inventory(TEST_DIR))
    derived.update(classification_inventory(build_dir))
    derived["baseline_sha256"] = sha256_path(baseline)
    derived["deltas"] = delta_entries(deltas)
    derived["core_sha256"] = sha256_path(CORE_PATH)
    derived["source_revision"] = source_revision()
    return derived


# ---------------------------------------------------------------------------
# Receipt handling


def canonical_json(document: dict[str, Any]) -> str:
    return json.dumps(document, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False) + "\n"


def build_receipt(derived: dict[str, Any]) -> dict[str, Any]:
    receipt = {
        "schema": RECEIPT_SCHEMA,
        "phase": RECEIPT_PHASE,
        "requirement": RECEIPT_REQUIREMENT,
        "scope": RECEIPT_SCOPE,
    }
    for field in COMPARED_FIELDS:
        receipt[field] = derived[field]
    return receipt


def validate_receipt(document: Any) -> dict[str, Any]:
    if not isinstance(document, dict):
        raise GateError("receipt is not a JSON object")
    unknown = sorted(set(document) - RECEIPT_FIELDS)
    if unknown:
        raise GateError(f"receipt has unknown field(s): {', '.join(unknown)}")
    missing = sorted(RECEIPT_FIELDS - set(document))
    if missing:
        raise GateError(f"receipt is missing field(s): {', '.join(missing)}")
    if document["schema"] != RECEIPT_SCHEMA:
        raise GateError(f"receipt schema is {document['schema']!r}, expected {RECEIPT_SCHEMA}")
    if document["phase"] != RECEIPT_PHASE:
        raise GateError(f"receipt phase is {document['phase']!r}, expected {RECEIPT_PHASE}")
    if document["requirement"] != RECEIPT_REQUIREMENT:
        raise GateError(
            f"receipt requirement is {document['requirement']!r}, expected {RECEIPT_REQUIREMENT!r}")
    if not isinstance(document["scope"], str) or not document["scope"].strip():
        raise GateError("receipt scope must be a non-empty string")
    for field in COUNT_FIELDS:
        value = document[field]
        if not isinstance(value, int) or isinstance(value, bool):
            raise GateError(f"receipt field {field} is not a canonical integer")
        if value < 0:
            raise GateError(f"receipt field {field} is negative")
    for field in DIGEST_FIELDS:
        value = document[field]
        if not isinstance(value, str) or HEX64.fullmatch(value) is None:
            raise GateError(f"receipt field {field} is not a lowercase SHA-256")
    if not isinstance(document["source_revision"], str) \
            or REVISION.fullmatch(document["source_revision"]) is None:
        raise GateError("receipt field source_revision is not a full commit revision")
    deltas = document["deltas"]
    if not isinstance(deltas, list) or not deltas:
        raise GateError("receipt field deltas must be a non-empty array")
    for index, entry in enumerate(deltas):
        if not isinstance(entry, dict) or set(entry) != {"path", "sha256"}:
            raise GateError(f"receipt delta {index} must hold exactly path and sha256")
        path = entry["path"]
        digest = entry["sha256"]
        if not isinstance(path, str) or not path or path.startswith("/") \
                or ".." in Path(path).parts:
            raise GateError(f"receipt delta {index} path is not a relative POSIX path")
        if not isinstance(digest, str) or HEX64.fullmatch(digest) is None:
            raise GateError(f"receipt delta {index} sha256 is not a lowercase SHA-256")
    return document


def compare(recorded: dict[str, Any], derived: dict[str, Any]) -> list[str]:
    failures: list[str] = []
    for field in COMPARED_FIELDS:
        observed = derived[field]
        expected = recorded[field]
        if observed != expected:
            failures.append(
                f"{field}: observed {observed!r} recorded {expected!r}")
    return failures


def load_receipt(path: Path) -> dict[str, Any]:
    if not path.is_file():
        raise FileNotFoundError(repository_path(path))
    try:
        document = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError) as error:
        raise GateError(f"cannot read receipt {repository_path(path)}: {error}") from error
    except json.JSONDecodeError as error:
        raise GateError(f"malformed receipt {repository_path(path)}: {error}") from error
    return validate_receipt(document)


def union_check(build_dir: Path, baseline: Path) -> None:
    try:
        result = subprocess.run(
            [sys.executable, str(FAMILY_MATRIX), "check",
             "--build-dir", str(build_dir), "--baseline", str(baseline)],
            text=True, capture_output=True, check=False)
    except OSError as error:
        raise BuildArtifactError(f"cannot run family_matrix.py: {error}") from error
    if result.returncode != 0:
        detail = (result.stderr or result.stdout).strip().replace("\n", " | ")
        raise FindingError(
            f"classification_union_check: family_matrix.py check exited "
            f"{result.returncode}: {detail}")


# ---------------------------------------------------------------------------
# Modes


def command_write(options: argparse.Namespace) -> int:
    derived = derive(Path(options.build_dir), Path(options.subset),
                     Path(options.oracle), Path(options.baseline),
                     [Path(item) for item in options.delta])
    for field in COUNT_FIELDS:
        if derived[field] == 0:
            raise GateError(f"{field}: refusing to write an empty denominator")
    binding = core_binding_failure(derived["source_revision"], derived["core_sha256"],
                                   revision_blob_digest)
    if binding is not None:
        raise GateError(binding)
    receipt = build_receipt(derived)
    receipt_path = Path(options.receipt)
    receipt_path.write_text(canonical_json(receipt), encoding="utf-8")
    print(f"preservation_gate: wrote {repository_path(receipt_path)}")
    return 0


def command_check(options: argparse.Namespace) -> int:
    recorded = load_receipt(Path(options.receipt))
    derived = derive(Path(options.build_dir), Path(options.subset),
                     Path(options.oracle), Path(options.baseline),
                     [Path(item) for item in options.delta])
    failures = compare(recorded, derived)
    binding = core_binding_failure(derived["source_revision"], derived["core_sha256"],
                                   revision_blob_digest)
    if binding is not None:
        failures.append(binding)
    if failures:
        for failure in failures:
            print(f"FAIL: {failure}", file=sys.stderr)
        return 1
    union_check(Path(options.build_dir), Path(options.baseline))
    print(f"preservation_gate: {recorded['admitted_rows']} admitted rows, "
          f"{recorded['owned_cpu_ctest_cases']} CTest cases, "
          f"{recorded['closed_neighbor_controls']} closed neighbors, "
          f"{recorded['classification_lines']} classification lines; recomputed and matched")
    return 0


def command_list(options: argparse.Namespace) -> int:
    admitted = admitted_inventory(Path(options.subset))
    ctest = ctest_inventory(Path(options.build_dir))
    neighbors = neighbor_inventory(TEST_DIR)
    classification = classification_inventory(Path(options.build_dir))
    labels = parse_admitted_labels(
        Path(options.subset).read_text(encoding="utf-8"),
        label=repository_path(Path(options.subset)))
    names, total = _ctest_names(Path(options.build_dir))
    neighbor_names = parse_neighbor_names(
        {path.name: path.read_text(encoding="utf-8")
         for path in sorted(TEST_DIR.glob("*.c"))})
    print(f"admitted_rows: {admitted['admitted_rows']}")
    print(f"admitted first: {labels[0] if labels else '<none>'}")
    print(f"admitted last: {labels[-1] if labels else '<none>'}")
    print(f"owned_cpu_ctest_cases: {ctest['owned_cpu_ctest_cases']} (ctest total {total})")
    print(f"ctest first: {names[0] if names else '<none>'}")
    print(f"ctest last: {names[-1] if names else '<none>'}")
    print(f"closed_neighbor_controls: {neighbors['closed_neighbor_controls']}")
    print(f"neighbor first: {neighbor_names[0] if neighbor_names else '<none>'}")
    print(f"neighbor last: {neighbor_names[-1] if neighbor_names else '<none>'}")
    print(f"classification_lines: {classification['classification_lines']}")
    failed = False
    if admitted["admitted_rows"] == 0:
        print("FAIL: admitted_rows: observed 0", file=sys.stderr)
        failed = True
    if ctest["owned_cpu_ctest_cases"] == 0:
        print("FAIL: owned_cpu_ctest_cases: observed 0", file=sys.stderr)
        failed = True
    if neighbors["closed_neighbor_controls"] == 0:
        print("FAIL: closed_neighbor_controls: observed 0", file=sys.stderr)
        failed = True
    if total != len(set(names)):
        print(f"FAIL: owned_cpu_ctest_cases: ctest total {total} disagrees with "
              f"{len(set(names))} parsed names", file=sys.stderr)
        failed = True
    return 1 if failed else 0


def _ctest_names(build_dir: Path) -> tuple[list[str], int]:
    if not build_dir.is_dir():
        raise BuildArtifactError(f"missing build directory {repository_path(build_dir)}")
    try:
        result = subprocess.run(
            ["ctest", "--test-dir", str(build_dir), "-N", "-L", "owned-cpu"],
            text=True, capture_output=True, check=False)
    except OSError as error:
        raise BuildArtifactError(f"cannot run ctest: {error}") from error
    if result.returncode != 0:
        raise BuildArtifactError(
            f"ctest listing failed with exit {result.returncode}: {result.stderr.strip()}")
    names, total = parse_ctest_names(result.stdout, label="ctest -N -L owned-cpu")
    return sorted(set(names)), total


# ---------------------------------------------------------------------------
# Self-test


def _expect_failure(failures: list[str], field: str, name: str,
                    controls: list[str]) -> None:
    if not any(item.startswith(f"{field}:") for item in failures):
        raise RuntimeError(f"self-test control did not fail naming {field}: {name}")
    controls.append(name)


def self_test() -> dict[str, Any]:
    controls: list[str] = []
    with tempfile.TemporaryDirectory(prefix="preservation-gate-self-test-") as directory:
        tree = Path(directory)
        subset_dir = tree / "experiments/owned_cpu"
        subset_dir.mkdir(parents=True)
        subset = subset_dir / "SUBSET.md"
        subset.write_bytes(SUBSET_PATH.read_bytes())

        oracle = tree / "ORACLE.md"
        oracle.write_bytes(ORACLE_PATH.read_bytes())

        baseline = tree / "baseline.txt"
        baseline.write_bytes(BASELINE_PATH.read_bytes())

        deltas: list[Path] = []
        for index, source in enumerate(DEFAULT_DELTAS):
            target = tree / f"delta-{index:02d}.txt"
            target.write_bytes(source.read_bytes())
            deltas.append(target)

        test_dir = tree / "tests/owned_cpu"
        test_dir.mkdir(parents=True)
        for source in sorted(TEST_DIR.glob("*.c")):
            (test_dir / source.name).write_bytes(source.read_bytes())

        # Synthetic build-derived inputs so the self-test needs no real build tree.
        ctest_text = (
            "Test #1: owned_cpu_alpha\n"
            "Test #2: owned_cpu_beta (Disabled)\n"
            "Test #3: owned_cpu gamma\n"
            "Total Tests: 3\n")
        names, total = parse_ctest_names(ctest_text, label="synthetic ctest")
        if total != len(names):
            raise RuntimeError("synthetic ctest total does not match its names")
        if names != ["owned_cpu_alpha", "owned_cpu_beta", "owned_cpu gamma"]:
            raise RuntimeError(
                "synthetic ctest parsing did not keep a spaced name or strip the "
                f"disabled suffix: {names!r}")
        controls.append("a spaced name is kept and a disabled suffix is stripped")
        matrix = tree / "matrix.txt"
        matrix.write_text("synthetic-matrix\n", encoding="utf-8")

        derived: dict[str, Any] = {}
        derived.update(admitted_inventory(subset))
        derived.update({
            "owned_cpu_ctest_cases": len(names),
            "owned_cpu_ctest_names_sha256": join_digest(sorted(names)),
        })
        derived.update(neighbor_inventory(test_dir))
        derived.update({
            "classification_sha256": sha256_path(matrix),
            "classification_lines": len(matrix.read_bytes().splitlines()),
        })
        derived["baseline_sha256"] = sha256_path(baseline)
        derived["deltas"] = delta_entries(deltas)
        derived["core_sha256"] = sha256_path(CORE_PATH)
        derived["source_revision"] = "0" * 40

        receipt = validate_receipt(build_receipt(derived))
        if compare(receipt, derived):
            raise RuntimeError("self-test baseline receipt does not pass unchanged")
        controls.append("unchanged inputs pass")

        # A removed CTest case name.
        removed = dict(derived)
        removed_names = [name for name in names if name != names[0]]
        removed["owned_cpu_ctest_cases"] = len(removed_names)
        removed["owned_cpu_ctest_names_sha256"] = join_digest(sorted(removed_names))
        _expect_failure(compare(receipt, removed), "owned_cpu_ctest_names_sha256",
                        "a removed CTest case name fails", controls)

        # A renamed closed-neighbor control.
        renamed_file = None
        original_text = ""
        match = None
        for candidate in sorted(test_dir.glob("*.c")):
            text = candidate.read_text(encoding="utf-8")
            found = next((item for item in RUN_TEST.finditer(text)
                          if "stay_unsupported" in item.group(1)), None)
            if found is not None:
                renamed_file, original_text, match = candidate, text, found
                break
        if match is None:
            raise RuntimeError("self-test source copy has no stay_unsupported control")
        renamed_file.write_text(
            original_text[:match.start(1)] + match.group(1) + "_renamed"
            + original_text[match.end(1):], encoding="utf-8")
        renamed = dict(derived)
        renamed.update(neighbor_inventory(test_dir))
        _expect_failure(compare(receipt, renamed), "closed_neighbor_names_sha256",
                        "a renamed neighbor control fails", controls)
        renamed_file.write_text(original_text, encoding="utf-8")

        # A commented-out control never runs, so it must leave the denominator.
        neighbor_texts = {path.name: path.read_text(encoding="utf-8")
                          for path in sorted(test_dir.glob("*.c"))}
        target_name = next((match.group(1) for text in neighbor_texts.values()
                            for match in RUN_TEST.finditer(text)
                            if "stay_unsupported" in match.group(1)), None)
        if target_name is None:
            raise RuntimeError("self-test source copy has no stay_unsupported control")
        for name, text in neighbor_texts.items():
            (test_dir / name).write_text(
                text.replace(f"RUN_TEST({target_name})",
                             f"/* RUN_TEST({target_name}) */"),
                encoding="utf-8")
        commented = dict(derived)
        commented.update(neighbor_inventory(test_dir))
        _expect_failure(compare(receipt, commented), "closed_neighbor_names_sha256",
                        "a commented-out neighbor control fails", controls)
        for name, text in neighbor_texts.items():
            (test_dir / name).write_text(text, encoding="utf-8")

        # A changed SUBSET row label.
        changed_text = subset.read_text(encoding="utf-8").replace(
            "`MOVE.W Dn,CCR`", "`MOVE.W Dn,CCR changed`", 1)
        subset.write_text(changed_text, encoding="utf-8")
        changed = dict(derived)
        changed.update(admitted_inventory(subset))
        _expect_failure(compare(receipt, changed), "admitted_labels_sha256",
                        "a changed SUBSET row label fails", controls)
        subset.write_bytes(SUBSET_PATH.read_bytes())

        # A mutated matrix emit.
        mutated_matrix = tree / "mutated-matrix.txt"
        mutated_matrix.write_text("synthetic-matriX\n", encoding="utf-8")
        mutated = dict(derived)
        mutated["classification_sha256"] = sha256_path(mutated_matrix)
        _expect_failure(compare(receipt, mutated), "classification_sha256",
                        "a mutated matrix emit fails", controls)

        # The working-tree core must hash to the recorded revision's blob.
        dirty = core_binding_failure("0" * 40, derived["core_sha256"],
                                     lambda revision, relative: "9" * 64)
        if dirty is None or "does not match revision" not in dirty:
            raise RuntimeError("self-test did not reject a dirty core")
        controls.append("a working-tree core that differs from its revision fails")
        absent = core_binding_failure("0" * 40, derived["core_sha256"],
                                      lambda revision, relative: None)
        if absent is None or "cannot read" not in absent:
            raise RuntimeError("self-test did not reject an unreadable revision")
        controls.append("an unreadable core at the recorded revision fails")

        # Malformed receipts.
        extra = dict(receipt)
        extra["unexpected"] = 1
        try:
            validate_receipt(extra)
        except GateError:
            controls.append("an unknown extra receipt field is malformed")
        else:
            raise RuntimeError("self-test did not reject an unknown receipt field")

        noncanonical = dict(receipt)
        noncanonical["admitted_rows"] = float(receipt["admitted_rows"])
        try:
            validate_receipt(noncanonical)
        except GateError:
            controls.append("a non-canonical receipt number is malformed")
        else:
            raise RuntimeError("self-test did not reject a non-canonical number")

        # Missing baseline or delta is an unreadable input.
        for label, paths in (
            ("a missing baseline is an unreadable input",
             (tree / "absent-baseline.txt",)),
            ("a missing delta is an unreadable input",
             (deltas[0], tree / "absent-delta.txt")),
        ):
            try:
                if label.startswith("a missing baseline"):
                    require_readable(paths[0], "baseline")
                else:
                    delta_entries([paths[0], paths[1]])
            except GateError:
                controls.append(label)
            else:
                raise RuntimeError(f"self-test did not reject {label}")

    return {"status": "pass", "controls": controls}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build-dir", default=str(ROOT / "build/owned-debug-isolated"))
    parser.add_argument("--receipt", default=str(RECEIPT_PATH))
    parser.add_argument("--subset", default=str(SUBSET_PATH))
    parser.add_argument("--oracle", default=str(ORACLE_PATH))
    parser.add_argument("--baseline", default=str(BASELINE_PATH))
    parser.add_argument("--delta", action="append", default=None,
                        help="ordered classification delta (repeatable)")
    parser.add_argument("--list", action="store_true", dest="list_mode")
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("command", nargs="?", default="check", choices=("write", "check"))
    options = parser.parse_args(argv)
    if options.delta is None:
        options.delta = [str(path) for path in DEFAULT_DELTAS]

    try:
        if options.self_test:
            print(json.dumps(self_test(), indent=2))
            return 0
        if options.list_mode:
            return command_list(options)
        if options.command == "write":
            return command_write(options)
        return command_check(options)
    except FileNotFoundError as error:
        print(f"FAIL: receipt: missing {error}", file=sys.stderr)
        return 1
    except FindingError as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 1
    except BuildArtifactError as error:
        print(f"FAIL: build: {error}", file=sys.stderr)
        return 1
    except GateError as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
