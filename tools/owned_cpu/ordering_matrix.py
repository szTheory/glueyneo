#!/usr/bin/env python3
"""Fail-closed ordering and fault-chronology matrix for the owned CPU.

Phase 26 revalidates four named properties over the frozen admitted set:
predecrement/postincrement chronology, counter-preflight placement, A7
stack-bank synchronization, and the maximum instruction-length bound. This
tool binds each property to the exact ``RUN_TEST`` registrations that already
carry it, proves the owning executables pass, and recomputes the bound from the
admitted timing rows and the SUBSET run policy.

A registration counts only when it is live source text: comments and disabled
``#if 0`` regions are removed first, so a commented-out or preprocessed-away
assertion is one named finding. Each binding is also checked against the build
system's compile database, so a test whose source is not compiled into its
declared executable is one named finding.

The matrix record is canonical JSON. Declared fields are reviewed data; the
``observed`` maximum and row counts are measured and may be rewritten only by
``write``. ``check`` recomputes every measured field and fails on any mismatch,
so a renamed or deleted assertion, a shrunk dimension, a failing executable, a
stale bound or a timing row above the bound is one named finding. A variable
length expression such as ``8+2n`` is evaluated at the maximum count the row
documents; a row that states a variable expression without a count range, or
whose expected-clock cell begins with prose, is disclosed as unbounded rather
than silently treated as zero.

Standard library only. Exit 0 clean, 1 for a finding, 2 for a malformed record
or unreadable input.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Callable

ROOT = Path(__file__).resolve().parents[2]

MATRIX_PATH = ROOT / "experiments/owned_cpu/ordering-matrix-26.json"
ORACLE_PATH = ROOT / "tests/owned_cpu/ORACLE.md"
SUBSET_PATH = ROOT / "experiments/owned_cpu/SUBSET.md"

MATRIX_SCHEMA = 1
MATRIX_PHASE = 26
MATRIX_REQUIREMENT = "TIME-02"

# The requirement names these four properties. The set is fixed so a dimension
# cannot be dropped or renamed to shrink the gate.
DIMENSION_IDS = (
    "a7_stack_bank",
    "auto_update_chronology",
    "maximum_instruction_length",
    "preflight_placement",
)

TIMING_HEADING = "## Timing table and accounting limits"
EXECUTABLE_SUBDIR = Path("experiments/owned_cpu")
EXECUTABLE_TIMEOUT = 180
NAMED_TEST_TIMEOUT = 120

RUN_TEST = re.compile(r"RUN_TEST\(([A-Za-z0-9_]+)\)")
# A source-level ``--test <name>`` dispatch, where the test binary offers one.
DISPATCH_NAME = re.compile(r'strcmp\(argv\[2\],\s*"([A-Za-z0-9_]+)"\)')
TEST_NAME = re.compile(r"^[A-Za-z0-9_]+$")
SEPARATOR_CELL = re.compile(r"^:?-{3,}:?$")
# A leading numeric expression: integers joined by / + -, where any integer may
# carry the variable register-count suffix "n" (for example "6+2n"). Anything
# else is prose and disclosed.
LEADING_NUMERIC = re.compile(r"^\d+(?:\s*[/+\-]\s*\d+(?:\s*n)?)*")
# A variable-length term anywhere in the cell: "8+2n" is 8 clocks plus twice the
# documented maximum count. The scan evaluates every such term, not only the
# leading one.
VARIABLE_TERM = re.compile(r"(\d+)\s*\+\s*(\d+)\s*n\b")
# The documented maximum count for a variable-length term, read from the row
# itself: a Dm count field reaches 63 (Dm[5:0] modulo 64), an immediate count
# field or an explicit "n = a..b" range states its own upper bound.
VARIABLE_COUNT_REGISTER = re.compile(r"Dm\[5:0\]|modulo\s+64")
VARIABLE_COUNT_RANGE = re.compile(r"(\d+)\s*\.\.\s*(\d+)")
VARIABLE_COUNT_FIELD = re.compile(r"count field\s+(\d+)\s*[-\u2013]\s*(\d+)")
MAXIMUM_STATEMENT = re.compile(r"maximum\s+is\s*(\d+)\s*clocks")
EXCESS_STATEMENT = re.compile(r"at\s+most\s*(\d+)\s*clocks")

TOP_FIELDS = frozenset(
    ("schema", "phase", "requirement", "scope", "dimensions", "maximum_bound",
     "observed", "unbounded_rows"))
DIMENSION_FIELDS = frozenset(
    ("id", "statement", "documented_by", "minimum_tests", "tests"))
TEST_FIELDS = frozenset(("name", "source", "executable"))
BOUND_FIELDS = frozenset(
    ("clocks", "excess", "document", "section", "named_test",
     "named_test_source", "named_test_executable"))
OBSERVED_FIELDS = frozenset(("maximum_clocks", "rows_scanned"))
UNBOUNDED_FIELDS = frozenset(("count", "reason"))

Runner = Callable[[Path, list[str]], None]


class GateError(RuntimeError):
    """Malformed record or unreadable input (exit 2)."""


class BuildArtifactError(RuntimeError):
    """A required executable is missing or fails (exit 1)."""


def repository_path(path: Path) -> str:
    """Repository-relative POSIX path, or a stable marker for outside inputs."""
    try:
        return path.resolve().relative_to(ROOT.resolve()).as_posix()
    except ValueError:
        return path.name


def read_text(path: Path, label: str) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        raise GateError(f"cannot read {label} {repository_path(path)}: {error}") from error


def canonical_json(document: dict[str, Any]) -> str:
    return json.dumps(document, indent=2, sort_keys=True, ensure_ascii=False) + "\n"


def is_relative_path(value: str) -> bool:
    if not isinstance(value, str) or not value or value.startswith("/"):
        return False
    return ".." not in Path(value).parts


def require_int(value: Any, field: str) -> int:
    if type(value) is not int:
        raise GateError(f"field {field} is not a canonical integer")
    if value < 0:
        raise GateError(f"field {field} is negative")
    return value


def require_text(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise GateError(f"field {field} must be a non-empty string")
    return value


def require_exact_fields(document: Any, fields: frozenset[str], label: str) -> None:
    if not isinstance(document, dict):
        raise GateError(f"{label} is not a JSON object")
    unknown = sorted(set(document) - fields)
    if unknown:
        raise GateError(f"{label} has unknown field(s): {', '.join(unknown)}")
    missing = sorted(fields - set(document))
    if missing:
        raise GateError(f"{label} is missing field(s): {', '.join(missing)}")


# ---------------------------------------------------------------------------
# Record validation


def validate_matrix(document: Any) -> dict[str, Any]:
    require_exact_fields(document, TOP_FIELDS, "matrix record")
    if type(document["schema"]) is not int or document["schema"] != MATRIX_SCHEMA:
        raise GateError(
            f"matrix schema is {document['schema']!r}, expected {MATRIX_SCHEMA}")
    if type(document["phase"]) is not int or document["phase"] != MATRIX_PHASE:
        raise GateError(f"matrix phase is {document['phase']!r}, expected {MATRIX_PHASE}")
    if document["requirement"] != MATRIX_REQUIREMENT:
        raise GateError(
            f"matrix requirement is {document['requirement']!r}, "
            f"expected {MATRIX_REQUIREMENT!r}")
    require_text(document["scope"], "scope")

    dimensions = document["dimensions"]
    if not isinstance(dimensions, list):
        raise GateError("field dimensions is not an array")
    seen: list[str] = []
    for index, dimension in enumerate(dimensions):
        require_exact_fields(dimension, DIMENSION_FIELDS, f"dimension {index}")
        dimension_id = dimension["id"]
        if not isinstance(dimension_id, str) or not dimension_id:
            raise GateError(f"dimension {index} id must be a non-empty string")
        if dimension_id in seen:
            raise GateError(f"duplicate dimension id {dimension_id!r}")
        seen.append(dimension_id)
        require_text(dimension["statement"], f"dimension {dimension_id} statement")
        require_text(dimension["documented_by"], f"dimension {dimension_id} documented_by")
        require_int(dimension["minimum_tests"], f"dimension {dimension_id} minimum_tests")
        tests = dimension["tests"]
        if not isinstance(tests, list) or not tests:
            raise GateError(f"dimension {dimension_id} tests must be a non-empty array")
        names: list[str] = []
        for test_index, test in enumerate(tests):
            require_exact_fields(
                test, TEST_FIELDS, f"dimension {dimension_id} test {test_index}")
            name = test["name"]
            if not isinstance(name, str) or TEST_NAME.fullmatch(name) is None:
                raise GateError(
                    f"dimension {dimension_id} test {test_index} name is not a test identifier")
            if name in names:
                raise GateError(f"dimension {dimension_id} duplicates test {name!r}")
            names.append(name)
            if not is_relative_path(test["source"]):
                raise GateError(
                    f"dimension {dimension_id} test {name} source is not a relative POSIX path")
            if not is_relative_path(test["executable"]):
                raise GateError(
                    f"dimension {dimension_id} test {name} executable is not a relative POSIX path")
    if sorted(seen) != sorted(DIMENSION_IDS):
        raise GateError(
            f"matrix dimensions are {seen!r}, expected exactly {list(DIMENSION_IDS)!r}")

    bound = document["maximum_bound"]
    require_exact_fields(bound, BOUND_FIELDS, "maximum_bound")
    require_int(bound["clocks"], "maximum_bound clocks")
    require_int(bound["excess"], "maximum_bound excess")
    if not is_relative_path(bound["document"]):
        raise GateError("maximum_bound document is not a relative POSIX path")
    require_text(bound["section"], "maximum_bound section")
    if not isinstance(bound["named_test"], str) \
            or TEST_NAME.fullmatch(bound["named_test"]) is None:
        raise GateError("maximum_bound named_test is not a test identifier")
    if not is_relative_path(bound["named_test_source"]):
        raise GateError("maximum_bound named_test_source is not a relative POSIX path")
    if not is_relative_path(bound["named_test_executable"]):
        raise GateError("maximum_bound named_test_executable is not a relative POSIX path")

    observed = document["observed"]
    require_exact_fields(observed, OBSERVED_FIELDS, "observed")
    require_int(observed["maximum_clocks"], "observed maximum_clocks")
    require_int(observed["rows_scanned"], "observed rows_scanned")

    unbounded = document["unbounded_rows"]
    require_exact_fields(unbounded, UNBOUNDED_FIELDS, "unbounded_rows")
    require_int(unbounded["count"], "unbounded_rows count")
    require_text(unbounded["reason"], "unbounded_rows reason")
    return document


def load_matrix(path: Path, *, require_canonical: bool = False) -> dict[str, Any]:
    if not path.is_file():
        raise GateError(f"missing matrix record {repository_path(path)}")
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        raise GateError(f"cannot read matrix record {repository_path(path)}: {error}") from error
    try:
        document = json.loads(text)
    except json.JSONDecodeError as error:
        raise GateError(f"malformed matrix record {repository_path(path)}: {error}") from error
    document = validate_matrix(document)
    if require_canonical and canonical_json(document) != text:
        raise GateError(f"matrix record {repository_path(path)} is not canonical JSON")
    return document


# ---------------------------------------------------------------------------
# Document regions and the timing scan


def region_lines(lines: list[str], heading: str, *, label: str) -> list[str]:
    try:
        start = lines.index(heading)
    except ValueError as error:
        raise GateError(f"{label}: missing region heading {heading!r}") from error
    end = next((index for index in range(start + 1, len(lines))
                if lines[index].startswith("## ")), len(lines))
    return lines[start + 1:end]


def _table_cells(line: str) -> list[str]:
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def variable_count_maximum(row_text: str) -> int | None:
    """Documented maximum count for a variable-length timing term in a row.

    ``None`` means the row does not state the count range, so the expression
    cannot be bounded and the row is disclosed as unbounded instead of guessed.
    """
    maximum: int | None = None
    if VARIABLE_COUNT_REGISTER.search(row_text) is not None:
        maximum = 63
    for pattern in (VARIABLE_COUNT_RANGE, VARIABLE_COUNT_FIELD):
        for match in pattern.finditer(row_text):
            maximum = max(maximum or 0, int(match.group(2)))
    return maximum


def scan_timing_table(text: str, *, clocks: int, label: str) -> dict[str, Any]:
    """Measure the maximum clock expression in the ORACLE timing table.

    Every variable-length ``+Nn`` term in a scanned row is evaluated at its
    documented maximum count, so a row such as ``8+2n`` is compared at its true
    maximum rather than at its leading constant.
    """
    region = region_lines(text.splitlines(), TIMING_HEADING, label=label)
    maximum = 0
    scanned = 0
    unbounded = 0
    violations: list[dict[str, Any]] = []
    for index, line in enumerate(region):
        stripped = line.strip()
        if not stripped.startswith("|"):
            continue
        cells = _table_cells(stripped)
        if not cells or all(SEPARATOR_CELL.fullmatch(cell) for cell in cells if cell):
            continue
        following = region[index + 1].strip() if index + 1 < len(region) else ""
        if following.startswith("|"):
            following_cells = _table_cells(following)
            if all(SEPARATOR_CELL.fullmatch(cell) for cell in following_cells if cell):
                continue  # this row is a table header
        if len(cells) < 2:
            continue
        cell = cells[1]
        match = LEADING_NUMERIC.match(cell)
        if match is None:
            unbounded += 1
            continue
        variable_terms = VARIABLE_TERM.findall(cell)
        count_maximum = variable_count_maximum(" ".join(cells)) if variable_terms else None
        if variable_terms and count_maximum is None:
            # The row states a variable-length expression but not its count
            # range; disclose it rather than silently scanning the constant.
            unbounded += 1
            continue
        scanned += 1
        values = [int(token) for token in re.findall(r"\d+", match.group(0))]
        for base, step in variable_terms:
            values.append(int(base) + int(step) * (count_maximum or 0))
        for value in values:
            maximum = max(maximum, value)
            if value > clocks:
                violations.append({"row": cells[0], "value": value})
    return {
        "maximum": maximum,
        "scanned": scanned,
        "unbounded": unbounded,
        "violations": violations,
    }


def run_policy(text: str, section: str, *, label: str) -> dict[str, int]:
    """Read the documented maximum and one-clock excess from the run policy."""
    region = "\n".join(region_lines(text.splitlines(), section, label=label))
    maximum = MAXIMUM_STATEMENT.search(region)
    if maximum is None:
        raise GateError(
            f"{label}: section {section!r} does not state the maximum instruction clocks")
    excess = EXCESS_STATEMENT.search(region)
    if excess is None:
        raise GateError(
            f"{label}: section {section!r} does not state the one-clock excess")
    return {"maximum": int(maximum.group(1)), "excess": int(excess.group(1))}


# ---------------------------------------------------------------------------
# Executables


def executable_path(build_dir: Path, executable: str) -> Path:
    return build_dir / EXECUTABLE_SUBDIR / executable


COMPILE_DATABASE = "compile_commands.json"
COMPILE_TARGET = re.compile(r"(?:^|/)CMakeFiles/([^/]+)\.dir/")


def source_relative(path: Path, root: Path) -> str | None:
    """Repository-relative POSIX path for a compile-database source, if inside root."""
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except (OSError, ValueError):
        return None


def compiled_targets(build_dir: Path, *, root: Path) -> dict[str, set[str]]:
    """Map each build target to the repository-relative sources compiled into it.

    The compile database is the build system's own record of what each target
    links, so a test whose source is not compiled into its declared executable
    is one named finding instead of an unchecked binding.
    """
    path = build_dir / COMPILE_DATABASE
    if not path.is_file():
        raise BuildArtifactError(
            f"missing compile database under {repository_path(build_dir)}")
    try:
        rows = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        raise BuildArtifactError(
            f"invalid compile database under {repository_path(build_dir)}: {error}") from error
    targets: dict[str, set[str]] = {}
    for row in rows if isinstance(rows, list) else []:
        if not isinstance(row, dict):
            continue
        output = row.get("output")
        if not isinstance(output, str):
            arguments = row.get("arguments")
            output = ""
            if isinstance(arguments, list) and "-o" in arguments:
                index = arguments.index("-o")
                if index + 1 < len(arguments):
                    output = str(arguments[index + 1])
        target = COMPILE_TARGET.search(output)
        source = row.get("file")
        if target is None or not isinstance(source, str):
            continue
        relative = source_relative(Path(source), root)
        if relative is not None:
            targets.setdefault(target.group(1), set()).add(relative)
    return targets


def run_executable(build_dir: Path, executable: str, arguments: list[str], *,
                   timeout: int, runner: Runner | None) -> None:
    path = executable_path(build_dir, executable)
    if not path.is_file():
        raise BuildArtifactError(
            f"missing {executable} under {repository_path(build_dir)}")
    if runner is not None:
        runner(path, arguments)
        return
    try:
        result = subprocess.run(
            [str(path), *arguments], text=True, capture_output=True,
            timeout=timeout, check=False)
    except subprocess.TimeoutExpired as error:
        raise BuildArtifactError(
            f"{executable} exceeded {timeout} seconds") from error
    except OSError as error:
        raise BuildArtifactError(f"cannot run {executable}: {error}") from error
    if result.returncode != 0:
        detail = (result.stderr or result.stdout).strip().replace("\n", " | ")
        raise BuildArtifactError(
            f"{executable} exited {result.returncode}: {detail}")


BLOCK_COMMENT = re.compile(r"/\*.*?\*/", re.S)
LINE_COMMENT = re.compile(r"//[^\n]*")
PREPROCESSOR = re.compile(r"^\s*#\s*(if|ifdef|ifndef|elif|else|endif)\b(.*)$")


def live_source(text: str) -> str:
    """Source text with comments and disabled ``#if 0`` regions removed.

    A registration that appears only in a comment or inside a disabled
    preprocessor region never runs, so it must not count as registered. The
    scan is conservative: an ``#if`` condition other than a literal zero is
    treated as live, and a disabled ``#if 0`` frame becomes live again at its
    ``#else``/``#elif`` branch, which is what the compiler does.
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


def registered(source_text: str, name: str) -> bool:
    """True when ``name`` has a live ``RUN_TEST`` registration in the source."""
    return re.search(rf"RUN_TEST\({re.escape(name)}\)", live_source(source_text)) is not None


# ---------------------------------------------------------------------------
# Check


def check_record(record: dict[str, Any], *, root: Path, build_dir: Path,
                 oracle: Path, subset: Path,
                 runner: Runner | None = None) -> dict[str, Any]:
    failures: list[str] = []
    bound = record["maximum_bound"]
    clocks = bound["clocks"]
    excess = bound["excess"]

    sources: dict[str, str] = {}
    executables: set[str] = set()

    def source_text(source: str) -> str:
        if source not in sources:
            sources[source] = read_text(root / source, "source")
        return sources[source]

    try:
        targets: dict[str, set[str]] | None = compiled_targets(build_dir, root=root)
    except BuildArtifactError as error:
        failures.append(f"compile database: {error}")
        targets = None

    def check_binding(label: str, test: dict[str, str]) -> None:
        if targets is not None and test["source"] not in targets.get(
                test["executable"], set()):
            failures.append(
                f"{label}: test {test['name']!r} source {test['source']} is not "
                f"compiled into {test['executable']}")

    for dimension in record["dimensions"]:
        dimension_id = dimension["id"]
        tests = dimension["tests"]
        minimum = dimension["minimum_tests"]
        if len(tests) < minimum:
            failures.append(
                f"{dimension_id}: {len(tests)} tests below recorded minimum {minimum}")
        for test in tests:
            if not registered(source_text(test["source"]), test["name"]):
                failures.append(
                    f"{dimension_id}: test {test['name']!r} is not registered in "
                    f"{test['source']}")
            check_binding(dimension_id, test)
            executables.add(test["executable"])

    if not registered(source_text(bound["named_test_source"]), bound["named_test"]):
        failures.append(
            f"maximum_bound: named test {bound['named_test']!r} is not registered in "
            f"{bound['named_test_source']}")
    check_binding("maximum_bound", {
        "name": bound["named_test"],
        "source": bound["named_test_source"],
        "executable": bound["named_test_executable"],
    })
    executables.add(bound["named_test_executable"])

    for executable in sorted(executables):
        try:
            run_executable(build_dir, executable, [], timeout=EXECUTABLE_TIMEOUT,
                           runner=runner)
        except BuildArtifactError as error:
            failures.append(f"executable {executable}: {error}")

    # The full executable run above executes every registration, so a failing
    # named test already appears as a nonzero exit. When the binary also offers
    # an exact ``--test <name>`` dispatch, run it alone to name the case.
    named_source = source_text(bound["named_test_source"])
    if registered(named_source, bound["named_test"]) \
            and bound["named_test"] in set(DISPATCH_NAME.findall(named_source)):
        try:
            run_executable(build_dir, bound["named_test_executable"],
                           ["--test", bound["named_test"]],
                           timeout=NAMED_TEST_TIMEOUT, runner=runner)
        except BuildArtifactError as error:
            failures.append(
                f"maximum_bound: named test {bound['named_test']!r} did not pass: {error}")

    documented = run_policy(read_text(subset, "subset"), bound["section"],
                            label=repository_path(subset))
    if documented["maximum"] != clocks:
        failures.append(
            f"maximum_bound: declared {clocks} clocks, run policy states "
            f"{documented['maximum']}")
    if documented["excess"] != excess:
        failures.append(
            f"maximum_bound: declared excess {excess}, run policy states "
            f"{documented['excess']}")
    if excess != clocks - 1:
        failures.append(
            f"maximum_bound: excess {excess} does not equal clocks {clocks} minus one")

    scan = scan_timing_table(read_text(oracle, "oracle"), clocks=clocks,
                             label=repository_path(oracle))
    for violation in scan["violations"]:
        failures.append(
            f"timing row {violation['row']!r}: {violation['value']} clocks exceeds "
            f"bound {clocks}")

    observed = record["observed"]
    if observed["maximum_clocks"] != scan["maximum"]:
        failures.append(
            f"observed maximum_clocks: observed {scan['maximum']} "
            f"recorded {observed['maximum_clocks']}")
    if observed["rows_scanned"] != scan["scanned"]:
        failures.append(
            f"observed rows_scanned: observed {scan['scanned']} "
            f"recorded {observed['rows_scanned']}")
    if record["unbounded_rows"]["count"] != scan["unbounded"]:
        failures.append(
            f"unbounded_rows count: observed {scan['unbounded']} "
            f"recorded {record['unbounded_rows']['count']}")

    return {"failures": failures, "scan": scan, "documented": documented}


def report(record: dict[str, Any], result: dict[str, Any]) -> int:
    for failure in result["failures"]:
        print(f"FAIL: {failure}", file=sys.stderr)
    if result["failures"]:
        return 1
    bound = record["maximum_bound"]
    scan = result["scan"]
    print(
        f"ordering_matrix: {len(record['dimensions'])} dimensions, "
        f"{sum(len(dimension['tests']) for dimension in record['dimensions'])} tests, "
        f"{scan['scanned']} scanned rows, {scan['unbounded']} unbounded rows, "
        f"observed maximum {scan['maximum']} clocks (bound {bound['clocks']}, "
        f"excess {bound['excess']})")
    return 0


# ---------------------------------------------------------------------------
# Modes


def command_check(options: argparse.Namespace) -> int:
    record = load_matrix(Path(options.matrix), require_canonical=True)
    result = check_record(
        record, root=ROOT, build_dir=Path(options.build_dir),
        oracle=Path(options.oracle), subset=Path(options.subset))
    return report(record, result)


def command_write(options: argparse.Namespace) -> int:
    record = load_matrix(Path(options.matrix))
    bound = record["maximum_bound"]
    scan = scan_timing_table(read_text(Path(options.oracle), "oracle"),
                             clocks=bound["clocks"],
                             label=repository_path(Path(options.oracle)))
    before = {key: value for key, value in record.items()
              if key not in ("observed", "unbounded_rows")}
    record["observed"]["maximum_clocks"] = scan["maximum"]
    record["observed"]["rows_scanned"] = scan["scanned"]
    record["unbounded_rows"]["count"] = scan["unbounded"]
    after = {key: value for key, value in record.items()
             if key not in ("observed", "unbounded_rows")}
    if before != after:
        raise GateError("write attempted to change a declared field")
    path = Path(options.matrix)
    path.write_text(canonical_json(record), encoding="utf-8")
    print(
        f"ordering_matrix: wrote {repository_path(path)} "
        f"(observed maximum {scan['maximum']}, {scan['scanned']} scanned rows, "
        f"{scan['unbounded']} unbounded rows)")
    return 0


def command_list(options: argparse.Namespace) -> int:
    record = load_matrix(Path(options.matrix))
    failed = False
    try:
        targets: dict[str, set[str]] | None = compiled_targets(
            Path(options.build_dir), root=ROOT)
    except BuildArtifactError as error:
        print(f"FAIL: compile database: {error}", file=sys.stderr)
        targets = None
        failed = True
    for dimension in record["dimensions"]:
        dimension_id = dimension["id"]
        tests = dimension["tests"]
        print(f"{dimension_id}: {len(tests)} tests (minimum {dimension['minimum_tests']}) "
              f"documented by {dimension['documented_by']}")
        if len(tests) < dimension["minimum_tests"]:
            print(f"FAIL: {dimension_id}: {len(tests)} tests below recorded minimum "
                  f"{dimension['minimum_tests']}", file=sys.stderr)
            failed = True
        for test in tests:
            source = read_text(ROOT / test["source"], "source")
            if not registered(source, test["name"]):
                print(f"FAIL: {dimension_id}: test {test['name']!r} is not registered in "
                      f"{test['source']}", file=sys.stderr)
                failed = True
            if targets is not None and test["source"] not in targets.get(
                    test["executable"], set()):
                print(f"FAIL: {dimension_id}: test {test['name']!r} source "
                      f"{test['source']} is not compiled into {test['executable']}",
                      file=sys.stderr)
                failed = True
    bound = record["maximum_bound"]
    scan = scan_timing_table(read_text(Path(options.oracle), "oracle"),
                             clocks=bound["clocks"],
                             label=repository_path(Path(options.oracle)))
    print(f"observed maximum: {scan['maximum']} clocks; {scan['scanned']} scanned rows; "
          f"{scan['unbounded']} unbounded rows; declared bound {bound['clocks']} "
          f"(excess {bound['excess']})")
    if scan["maximum"] > bound["clocks"]:
        print(f"FAIL: observed maximum {scan['maximum']} exceeds declared bound "
              f"{bound['clocks']}", file=sys.stderr)
        failed = True
    return 1 if failed else 0


# ---------------------------------------------------------------------------
# Self-test


def _synthetic_tree(tree: Path) -> dict[str, Path]:
    root = tree
    test_dir = root / "tests/owned_cpu"
    test_dir.mkdir(parents=True)
    semantics_names = (
        "auto_a", "auto_b", "auto_c", "auto_d",
        "pre_a", "pre_b", "pre_c", "pre_d",
        "max_a", "max_b", "max_c", "max_d",
    )
    (test_dir / "test_semantics.c").write_text(
        "".join(f"    RUN_TEST({name});\n" for name in semantics_names),
        encoding="utf-8")
    (test_dir / "test_timing.c").write_text(
        "".join(f"    RUN_TEST({name});\n"
                for name in ("bank_a", "bank_b", "bank_c", "bank_d")),
        encoding="utf-8")

    subset_dir = root / "experiments/owned_cpu"
    subset_dir.mkdir(parents=True)
    subset = subset_dir / "SUBSET.md"
    subset.write_text(
        "# Synthetic subset\n\n"
        "## Run and counter policy\n\n"
        "The current supported ordinary-instruction maximum is160 clocks.\n"
        "With a one-clock request, indivisible instruction excess is therefore "
        "at most159 clocks.\n\n"
        "## Evidence and exclusions\n",
        encoding="utf-8")

    oracle = root / "ORACLE.md"
    oracle.write_text(
        "# Synthetic oracle\n\n"
        "## Timing table and accounting limits\n\n"
        "| Fixture operation | Expected clocks | Primary source |\n"
        "|---|---:|---|\n"
        "| `SYNTH` | 160 (one synthetic event) | synthetic |\n\n"
        "## Named fixture outcomes\n",
        encoding="utf-8")

    build_dir = root / "build"
    executable_dir = build_dir / EXECUTABLE_SUBDIR
    executable_dir.mkdir(parents=True)
    for name in ("owned_cpu_semantics", "owned_cpu_timing"):
        (executable_dir / name).write_text("", encoding="utf-8")
    (build_dir / COMPILE_DATABASE).write_text(json.dumps([
        {"file": str(test_dir / "test_semantics.c"),
         "output": str(executable_dir /
                       "CMakeFiles/owned_cpu_semantics.dir/__/__/tests/owned_cpu/"
                       "test_semantics.c.o")},
        {"file": str(test_dir / "test_timing.c"),
         "output": str(executable_dir /
                       "CMakeFiles/owned_cpu_timing.dir/__/__/tests/owned_cpu/"
                       "test_timing.c.o")},
    ]), encoding="utf-8")
    return {"root": root, "subset": subset, "oracle": oracle, "build": build_dir}


def synthetic_matrix() -> dict[str, Any]:
    def tests(prefix: str, source: str, executable: str) -> list[dict[str, str]]:
        return [{"name": f"{prefix}_{suffix}", "source": source,
                 "executable": executable} for suffix in ("a", "b", "c", "d")]

    return {
        "schema": MATRIX_SCHEMA,
        "phase": MATRIX_PHASE,
        "requirement": MATRIX_REQUIREMENT,
        "scope": "Synthetic self-test record; no admitted behavior.",
        "dimensions": [
            {"id": "a7_stack_bank", "statement": "synthetic bank",
             "documented_by": "synthetic", "minimum_tests": 4,
             "tests": tests("bank", "tests/owned_cpu/test_timing.c", "owned_cpu_timing")},
            {"id": "auto_update_chronology", "statement": "synthetic chronology",
             "documented_by": "synthetic", "minimum_tests": 4,
             "tests": tests("auto", "tests/owned_cpu/test_semantics.c",
                            "owned_cpu_semantics")},
            {"id": "maximum_instruction_length", "statement": "synthetic bound",
             "documented_by": "synthetic", "minimum_tests": 4,
             "tests": tests("max", "tests/owned_cpu/test_semantics.c",
                            "owned_cpu_semantics")},
            {"id": "preflight_placement", "statement": "synthetic preflight",
             "documented_by": "synthetic", "minimum_tests": 4,
             "tests": tests("pre", "tests/owned_cpu/test_semantics.c",
                            "owned_cpu_semantics")},
        ],
        "maximum_bound": {
            "clocks": 160,
            "excess": 159,
            "document": "experiments/owned_cpu/SUBSET.md",
            "section": "## Run and counter policy",
            "named_test": "max_d",
            "named_test_source": "tests/owned_cpu/test_semantics.c",
            "named_test_executable": "owned_cpu_semantics",
        },
        "observed": {"maximum_clocks": 160, "rows_scanned": 1},
        "unbounded_rows": {"count": 0, "reason": "synthetic"},
    }


def _run(record: dict[str, Any], tree: dict[str, Path],
         runner: Runner | None = None) -> dict[str, Any]:
    return check_record(record, root=tree["root"], build_dir=tree["build"],
                        oracle=tree["oracle"], subset=tree["subset"],
                        runner=runner or (lambda path, arguments: None))


def _expect_failure(result: dict[str, Any], needle: str, control: str,
                    controls: list[str]) -> None:
    if not any(needle in failure for failure in result["failures"]):
        raise RuntimeError(f"self-test control did not fail naming {needle!r}: {control}")
    controls.append(control)


def self_test() -> dict[str, Any]:
    controls: list[str] = []
    with tempfile.TemporaryDirectory(prefix="ordering-matrix-self-test-") as directory:
        tree = _synthetic_tree(Path(directory))
        record = validate_matrix(synthetic_matrix())

        clean = _run(record, tree)
        if clean["failures"]:
            raise RuntimeError(
                "self-test baseline record does not pass unchanged: "
                + "; ".join(clean["failures"]))
        controls.append("unchanged synthetic record passes")

        # An unknown test name.
        unknown = json.loads(json.dumps(record))
        unknown["dimensions"][1]["tests"].append(
            {"name": "ghost_case", "source": "tests/owned_cpu/test_semantics.c",
             "executable": "owned_cpu_semantics"})
        result = _run(validate_matrix(unknown), tree)
        _expect_failure(result, "auto_update_chronology", "an unknown test name fails",
                        controls)
        _expect_failure(result, "ghost_case", "the unknown name is reported", controls)

        # A test declared in the wrong source.
        moved = json.loads(json.dumps(record))
        moved["dimensions"][1]["tests"][0]["source"] = "tests/owned_cpu/test_timing.c"
        result = _run(validate_matrix(moved), tree)
        _expect_failure(result, "auto_a", "a test moved to the wrong source fails",
                        controls)

        # A registration that is commented out or disabled by #if 0 never runs,
        # so it must not count as registered.
        semantics_source = tree["root"] / "tests/owned_cpu/test_semantics.c"
        original_semantics = semantics_source.read_text(encoding="utf-8")
        for control, replacement in (
            ("a commented-out registration fails",
             "    /* RUN_TEST(auto_a); */\n"),
            ("a registration under #if 0 fails",
             "#if 0\n    RUN_TEST(auto_a);\n#endif\n"),
        ):
            mutated = original_semantics.replace("    RUN_TEST(auto_a);\n",
                                                 replacement)
            if mutated == original_semantics:
                raise RuntimeError("self-test source has no auto_a registration")
            semantics_source.write_text(mutated, encoding="utf-8")
            result = _run(record, tree)
            _expect_failure(result, "auto_a", control, controls)
        semantics_source.write_text(original_semantics, encoding="utf-8")

        # A test whose source is not compiled into its declared executable fails.
        misplaced = json.loads(json.dumps(record))
        misplaced["dimensions"][1]["tests"][0]["executable"] = "owned_cpu_timing"
        result = _run(validate_matrix(misplaced), tree)
        _expect_failure(result, "is not compiled into",
                        "a test bound to the wrong executable fails", controls)

        # A missing compile database is a finding, not an unchecked binding.
        bare_build = tree["root"] / "build-no-database"
        bare_executables = bare_build / EXECUTABLE_SUBDIR
        bare_executables.mkdir(parents=True)
        for name in ("owned_cpu_semantics", "owned_cpu_timing"):
            (bare_executables / name).write_text("", encoding="utf-8")
        bare = dict(tree)
        bare["build"] = bare_build
        result = _run(record, bare)
        _expect_failure(result, "compile database",
                        "a missing compile database fails", controls)

        # A dimension below its recorded minimum.
        shrunk = json.loads(json.dumps(record))
        shrunk["dimensions"][3]["tests"].pop()
        result = _run(validate_matrix(shrunk), tree)
        _expect_failure(result, "below recorded minimum", "a shrunk dimension fails",
                        controls)

        # A declared bound above the documented one.
        inflated = json.loads(json.dumps(record))
        inflated["maximum_bound"]["clocks"] = 161
        inflated["maximum_bound"]["excess"] = 160
        result = _run(validate_matrix(inflated), tree)
        _expect_failure(result, "run policy states 160", "a bound of 161 fails",
                        controls)

        # Excess not equal to clocks minus one.
        bad_excess = json.loads(json.dumps(record))
        bad_excess["maximum_bound"]["excess"] = 160
        result = _run(validate_matrix(bad_excess), tree)
        _expect_failure(result, "minus one", "a wrong excess fails", controls)

        # A timing row above the bound.
        over = json.loads(json.dumps(record))
        over["maximum_bound"]["clocks"] = 159
        over["maximum_bound"]["excess"] = 158
        result = _run(validate_matrix(over), tree)
        _expect_failure(result, "exceeds bound", "a row above the bound fails", controls)

        oracle_text = tree["oracle"].read_text(encoding="utf-8")

        def oracle_with(row: str) -> Path:
            path = tree["root"] / "oracle-planted.md"
            path.write_text(
                oracle_text.replace("## Named fixture outcomes",
                                    row + "\n\n## Named fixture outcomes"),
                encoding="utf-8")
            return path

        def minimal_oracle(row: str) -> Path:
            path = tree["root"] / "oracle-minimal.md"
            path.write_text(
                "# Synthetic oracle\n\n## Timing table and accounting limits\n\n"
                "| Fixture operation | Expected clocks | Primary source |\n"
                "|---|---:|---|\n" + row + "\n\n## Named fixture outcomes\n",
                encoding="utf-8")
            return path

        # A variable-length term is evaluated at its documented maximum, so a
        # row whose constant equals the bound but whose true maximum exceeds it
        # fails.
        planted = dict(tree)
        planted["oracle"] = oracle_with(
            "| PLANTED-VARIABLE | 160+2n clocks, n = 1..8 | synthetic |")
        result = _run(record, planted)
        _expect_failure(result, "exceeds bound",
                        "a variable-length row above the bound fails", controls)
        if result["scan"]["maximum"] != 176:
            raise RuntimeError(
                "self-test did not evaluate 160+2n at n = 8: "
                f"maximum {result['scan']['maximum']}")

        # A register-count term reaches Dm[5:0] modulo 64.
        register = dict(tree)
        register["oracle"] = minimal_oracle(
            "| PLANTED-REGISTER | 8+2n clocks, count n from Dm[5:0] modulo 64 | "
            "synthetic |")
        result = _run(record, register)
        if result["scan"]["maximum"] != 134 or result["scan"]["scanned"] != 1:
            raise RuntimeError(
                "self-test did not evaluate 8+2n at the register maximum: "
                f"maximum {result['scan']['maximum']} "
                f"scanned {result['scan']['scanned']}")
        controls.append("a register-count term is evaluated at 63")

        # A variable-length row that does not state its count range is disclosed
        # as unbounded, never silently scanned at its constant.
        unstated = dict(tree)
        unstated["oracle"] = minimal_oracle(
            "| PLANTED-UNSTATED | 8+2n clocks | synthetic |")
        result = _run(record, unstated)
        if result["scan"]["unbounded"] != 1 or result["scan"]["scanned"] != 0:
            raise RuntimeError(
                "self-test did not disclose a variable row without a stated count: "
                f"scanned {result['scan']['scanned']} "
                f"unbounded {result['scan']['unbounded']}")
        _expect_failure(result, "unbounded_rows count",
                        "a variable row without a stated count is disclosed",
                        controls)

        # A run-policy section missing the excess value is unreadable (exit 2).
        missing_excess = tree["subset"].with_name("SUBSET-missing-excess.md")
        missing_excess.write_text(
            "# Synthetic subset\n\n## Run and counter policy\n\n"
            "The current supported ordinary-instruction maximum is160 clocks.\n\n"
            "## Evidence and exclusions\n", encoding="utf-8")
        try:
            run_policy(missing_excess.read_text(encoding="utf-8"),
                       "## Run and counter policy", label="synthetic")
        except GateError:
            controls.append("a missing excess value is unreadable (exit 2)")
        else:
            raise RuntimeError("self-test did not reject a missing excess value")

        # Malformed records are unreadable (exit 2).
        duplicate = json.loads(json.dumps(record))
        duplicate["dimensions"][1]["id"] = "a7_stack_bank"
        try:
            validate_matrix(duplicate)
        except GateError:
            controls.append("a duplicate dimension id is malformed (exit 2)")
        else:
            raise RuntimeError("self-test did not reject a duplicate dimension id")

        noncanonical = json.loads(json.dumps(record))
        noncanonical["maximum_bound"]["clocks"] = float(
            noncanonical["maximum_bound"]["clocks"])
        try:
            validate_matrix(noncanonical)
        except GateError:
            controls.append("a non-canonical number is malformed (exit 2)")
        else:
            raise RuntimeError("self-test did not reject a non-canonical number")

        # A failing executable is a finding, not a clean run.
        def failing_runner(path: Path, arguments: list[str]) -> None:
            raise BuildArtifactError(f"{path.name} exited 1")

        result = _run(record, tree, runner=failing_runner)
        _expect_failure(result, "executable", "a failing executable is a finding",
                        controls)

    return {"status": "pass", "controls": controls}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--matrix", default=str(MATRIX_PATH))
    parser.add_argument("--build-dir", default=str(ROOT / "build/owned-debug-isolated"))
    parser.add_argument("--oracle", default=str(ORACLE_PATH))
    parser.add_argument("--subset", default=str(SUBSET_PATH))
    parser.add_argument("--list", action="store_true", dest="list_mode")
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("command", nargs="?", default="check", choices=("write", "check"))
    options = parser.parse_args(argv)

    try:
        if options.self_test:
            print(json.dumps(self_test(), indent=2))
            return 0
        if options.list_mode:
            return command_list(options)
        if options.command == "write":
            return command_write(options)
        return command_check(options)
    except BuildArtifactError as error:
        print(f"FAIL: build: {error}", file=sys.stderr)
        return 1
    except GateError as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
