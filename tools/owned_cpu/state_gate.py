#!/usr/bin/env python3
"""Recomputed state-continuity receipt over the existing dedicated suites.

Phase 26 must prove that fresh-process continuation, two-instance isolation,
GNST snapshot behavior and GNSV save behavior are unchanged at this head. This
tool binds those four channels to the dedicated suites that already carry them,
observes every outcome from one CTest run, and recomputes the owned core digest
and the SDK source identity on each check.

The receipt is canonical, path-free JSON. ``write`` runs the bound suites once
with ``--output-junit`` into a per-invocation temporary directory, parses each
case's status, and deletes the report; the report carries the machine hostname
and absolute source paths, so it is never copied into the repository and never
printed. A passed case is ``pass``; a skipped case is ``unsupported`` and needs
a reason; a failed case stops the write without touching the receipt. ``check``
re-runs the bound suites in the same discarded-report way and compares every
observed outcome with the recorded one, so a recorded ``pass`` can never certify
a suite that now fails or is skipped. It also recomputes the core digest, the
Phase 25 core digest from the recorded phase base, and the SDK source identity
by import, and fails on any mismatch.

Standard library only. Exit 0 clean, 1 for a finding, 2 for a malformed record
or unreadable input.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import re
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ElementTree
from pathlib import Path
from typing import Any, Callable

ROOT = Path(__file__).resolve().parents[2]

RECEIPT_PATH = ROOT / "experiments/owned_cpu/state-continuity-26.json"
CORE_PATH = ROOT / "experiments/owned_cpu/cpu.c"
CORE_RELATIVE = CORE_PATH.relative_to(ROOT).as_posix()
SDK_TEST_PATH = ROOT / "tests/sdk/test_state_exchange.py"

RECEIPT_SCHEMA = 1
RECEIPT_PHASE = 26
RECEIPT_REQUIREMENT = "TIME-03"
RECEIPT_SCOPE = (
    "Binds the existing fresh-process continuation, two-instance isolation, "
    "GNST snapshot and GNSV save suites at this head; adds no new state contract."
)
# The Phase 25 close revision whose cpu.c digest the receipt records. Pinning it
# here means a receipt cannot claim Phase 25 preservation by pointing the base
# at an arbitrary revision such as HEAD.
PHASE_25_CLOSE_REVISION = "5cb2aaa3ac8e31ec3e58351963c31515ed6c668a"

# The four TIME-03 channels and the exact suites that already prove them. The
# binding is fixed so a channel cannot be emptied or a suite moved to a
# different channel to shrink the gate.
CHANNELS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("fresh_process_continuation", (
        "sdk_state_process",
        "sdk_state_continuation",
        "sdk_cold",
        "owned_cpu_cold",
    )),
    ("two_instance_isolation", (
        "sdk_state_isolation",
        "mvs_lb2_isolation_contract",
        "owned_cpu_isolation",
    )),
    ("gnst_snapshot", (
        "mvs_lb2_state_contract",
        "sdk_state_tracer",
        "sdk_state_identity",
        "owned_cpu_state",
    )),
    ("gnsv_save", (
        "sdk_save_process",
        "sdk_save_api",
        "sdk_save_lifecycle",
        "sdk_save_receipts",
        "sdk_save_restore_modes",
        "sdk_save_registration",
        "libfuturo_save_snapshot",
        "libfuturo_save_topology",
        "libfuturo_save_lifecycle",
        "libfuturo_save_stock",
        "sdk_state_machine",
    )),
)
CHANNEL_IDS = tuple(channel for channel, _ in CHANNELS)
REQUIRED_BINDING = {name: channel for channel, names in CHANNELS for name in names}

OUTCOME_PASS = "pass"
OUTCOME_UNSUPPORTED = "unsupported"
OUTCOMES = (OUTCOME_PASS, OUTCOME_UNSUPPORTED)

# Every observation ``evaluate`` consumes. A caller that forgets one is a
# malformed input, not a silent comparison against a missing value.
OBSERVED_KEYS = frozenset((
    "inventory", "outcomes", "core_sha256", "phase_core_sha256",
    "sdk_source_identity_sha256", "head_revision", "is_ancestor",
    "identity_revision", "identity_clean", "core_blob_digest",
))

TOP_FIELDS = frozenset((
    "schema", "phase", "requirement", "scope", "core_sha256",
    "phase25_core_sha256", "phase_base_revision", "sdk_source_identity_sha256",
    "source_revision", "suites", "unsupported",
))
SUITE_FIELDS = frozenset(("name", "channel", "outcome"))
UNSUPPORTED_FIELDS = frozenset(("suite", "reason"))

TEST_NAME = re.compile(r"^[A-Za-z0-9_]+$")
HEX64 = re.compile(r"^[0-9a-f]{64}$")
REVISION = re.compile(r"^[0-9a-f]{40}$")
CTEST_TEST = re.compile(r"^\s*Test\s+#\d+:\s+(.+?)\s*$")
CTEST_DISABLED = " (Disabled)"
CTEST_TOTAL = re.compile(r"^Total Tests:\s*(\d+)\s*$")


class GateError(RuntimeError):
    """Malformed record or unreadable input (exit 2)."""


class BuildArtifactError(RuntimeError):
    """A bound suite is absent, fails or produces no usable report (exit 1)."""


def repository_path(path: Path) -> str:
    """Repository-relative POSIX path, or a stable marker for outside inputs."""
    try:
        return path.resolve().relative_to(ROOT.resolve()).as_posix()
    except ValueError:
        return path.name


def canonical_json(document: dict[str, Any]) -> str:
    return json.dumps(document, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False) + "\n"


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_path(path: Path) -> str:
    try:
        return sha256_bytes(path.read_bytes())
    except OSError as error:
        raise GateError(f"cannot read {repository_path(path)}: {error}") from error


# ---------------------------------------------------------------------------
# Receipt structure


def require_exact_fields(document: Any, fields: frozenset[str], label: str) -> None:
    if not isinstance(document, dict):
        raise GateError(f"{label} is not a JSON object")
    unknown = sorted(set(document) - fields)
    if unknown:
        raise GateError(f"{label} has unknown field(s): {', '.join(unknown)}")
    missing = sorted(fields - set(document))
    if missing:
        raise GateError(f"{label} is missing field(s): {', '.join(missing)}")


def require_text(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise GateError(f"field {field} must be a non-empty string")
    return value


def validate_receipt(document: Any) -> dict[str, Any]:
    require_exact_fields(document, TOP_FIELDS, "receipt")
    if type(document["schema"]) is not int or document["schema"] != RECEIPT_SCHEMA:
        raise GateError(
            f"receipt schema is {document['schema']!r}, expected {RECEIPT_SCHEMA}")
    if type(document["phase"]) is not int or document["phase"] != RECEIPT_PHASE:
        raise GateError(
            f"receipt phase is {document['phase']!r}, expected {RECEIPT_PHASE}")
    if document["requirement"] != RECEIPT_REQUIREMENT:
        raise GateError(
            f"receipt requirement is {document['requirement']!r}, "
            f"expected {RECEIPT_REQUIREMENT!r}")
    require_text(document["scope"], "scope")
    for field in ("core_sha256", "phase25_core_sha256", "sdk_source_identity_sha256"):
        value = document[field]
        if not isinstance(value, str) or HEX64.fullmatch(value) is None:
            raise GateError(f"receipt field {field} is not a lowercase SHA-256")
    if not isinstance(document["source_revision"], str) \
            or REVISION.fullmatch(document["source_revision"]) is None:
        raise GateError("receipt field source_revision is not a full commit revision")
    if not isinstance(document["phase_base_revision"], str) \
            or REVISION.fullmatch(document["phase_base_revision"]) is None:
        raise GateError("receipt field phase_base_revision is not a full commit revision")

    suites = document["suites"]
    if not isinstance(suites, list) or not suites:
        raise GateError("receipt field suites must be a non-empty array")
    seen: set[str] = set()
    for index, entry in enumerate(suites):
        require_exact_fields(entry, SUITE_FIELDS, f"receipt suite {index}")
        name = require_text(entry["name"], f"suites[{index}].name")
        require_text(entry["channel"], f"suites[{index}].channel")
        require_text(entry["outcome"], f"suites[{index}].outcome")
        if TEST_NAME.fullmatch(name) is None:
            raise GateError(f"receipt suite {index} name is not a CTest test name")
        if name in seen:
            raise GateError(f"receipt has a duplicate suite name: {name}")
        seen.add(name)

    unsupported = document["unsupported"]
    if not isinstance(unsupported, list):
        raise GateError("receipt field unsupported must be an array")
    reasons: set[str] = set()
    for index, entry in enumerate(unsupported):
        require_exact_fields(entry, UNSUPPORTED_FIELDS, f"receipt unsupported {index}")
        suite = require_text(entry["suite"], f"unsupported[{index}].suite")
        require_text(entry["reason"], f"unsupported[{index}].reason")
        if suite in reasons:
            raise GateError(f"receipt has a duplicate unsupported entry: {suite}")
        reasons.add(suite)
    return document


def parse_receipt_text(text: str, label: str) -> dict[str, Any]:
    try:
        document = json.loads(text)
    except json.JSONDecodeError as error:
        raise GateError(f"malformed receipt {label}: {error}") from error
    document = validate_receipt(document)
    if canonical_json(document) != text:
        raise GateError(f"receipt {label} is not canonical JSON")
    return document


def load_receipt(path: Path) -> dict[str, Any]:
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError as error:
        raise FileNotFoundError(repository_path(path)) from error
    except (OSError, UnicodeError) as error:
        raise GateError(f"cannot read receipt {repository_path(path)}: {error}") from error
    return parse_receipt_text(text, repository_path(path))


# ---------------------------------------------------------------------------
# Recomputed observations


def ctest_inventory(build_dir: Path) -> set[str]:
    if not build_dir.is_dir():
        raise BuildArtifactError(f"missing build directory {repository_path(build_dir)}")
    try:
        result = subprocess.run(
            ["ctest", "--test-dir", str(build_dir), "-N"],
            text=True, capture_output=True, check=False)
    except OSError as error:
        raise BuildArtifactError(f"cannot run ctest: {error}") from error
    if result.returncode != 0:
        raise BuildArtifactError(
            f"ctest listing failed with exit {result.returncode}")
    names: list[str] = []
    total: int | None = None
    for line in result.stdout.splitlines():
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
        raise BuildArtifactError("ctest listing has no 'Total Tests' line")
    if total != len(names):
        raise GateError(
            f"ctest total {total} disagrees with {len(names)} parsed test names")
    return set(names)


def alternation(names: list[str]) -> str:
    return "^(" + "|".join(names) + ")$"


def run_bound_suites(build_dir: Path, names: list[str]) -> dict[str, tuple[str, str | None]]:
    """Run the bound suites once and read their statuses from a discarded JUnit file."""
    outcomes: dict[str, tuple[str, str | None]] = {}
    with tempfile.TemporaryDirectory(prefix="glueyneo-state-gate-") as scratch:
        report = Path(scratch) / "junit.xml"
        command = ["ctest", "--test-dir", str(build_dir),
                   "-R", alternation(names), "--output-junit", str(report)]
        try:
            result = subprocess.run(command, text=True, capture_output=True, check=False)
        except OSError as error:
            raise BuildArtifactError(f"cannot run ctest: {error}") from error
        if not report.is_file():
            raise BuildArtifactError(
                f"ctest wrote no JUnit report (exit {result.returncode})")
        try:
            root = ElementTree.parse(report).getroot()
        except ElementTree.ParseError as error:
            raise BuildArtifactError(
                f"ctest JUnit report is not parseable: {error}") from error
        for case in root.iter("testcase"):
            name = case.get("name")
            if name is None or name not in names:
                continue
            status = case.get("status")
            children = {child.tag: child for child in case}
            if "failure" in children or status == "fail":
                outcomes[name] = ("fail", None)
            elif "skipped" in children or status == "notrun":
                message = (children["skipped"].get("message") or "").strip() \
                    if "skipped" in children else ""
                outcomes[name] = (
                    OUTCOME_UNSUPPORTED,
                    message or "ctest reported the case as not run without a message")
            elif status == "run":
                outcomes[name] = (OUTCOME_PASS, None)
            else:
                raise BuildArtifactError(
                    f"ctest reported an unknown status {status!r} for {name}")
    return outcomes


def core_digest() -> str:
    return sha256_path(CORE_PATH)


def revision_digest(revision: str, relative: str) -> str:
    """SHA-256 of a repository-relative file at a recorded revision."""
    try:
        result = subprocess.run(
            ["git", "-C", str(ROOT), "show", f"{revision}:{relative}"],
            capture_output=True, check=False)
    except OSError as error:
        raise GateError(f"cannot run git: {error}") from error
    if result.returncode != 0:
        raise GateError(f"cannot read {relative} at revision {revision}")
    return sha256_bytes(result.stdout)


def phase_core_digest(revision: str) -> str:
    return revision_digest(revision, CORE_RELATIVE)


def head_revision() -> str:
    try:
        result = subprocess.run(
            ["git", "-C", str(ROOT), "rev-parse", "HEAD"],
            text=True, capture_output=True, check=False)
    except OSError as error:
        raise GateError(f"cannot run git: {error}") from error
    revision = result.stdout.strip()
    if result.returncode != 0 or REVISION.fullmatch(revision) is None:
        raise GateError("cannot resolve the checked head from git")
    return revision


# The sources whose bytes the receipt's core digest and SDK identity describe.
# Recording HEAD instead would make every rewrite of the receipt change its own
# provenance field and force a manifest refresh; this revision changes only when
# those sources change, so ``write`` is idempotent at a fixed tree. ``check``
# still requires it to be an ancestor of the checked head.
IDENTITY_PATHS = (
    "experiments/owned_cpu/cpu.c",
    "experiments/owned_cpu/cpu.h",
    "src",
    "include/glueyneo",
    "tests/sdk",
    "tests/fixture",
    "third_party/chips",
    "third_party/ymfm/src",
    "CMakeLists.txt",
    "CMakePresets.json",
    "third_party/ymfm/NOTICE.md",
)


def identity_source_revision() -> str:
    """Last commit that changed an identity-bearing source."""
    try:
        result = subprocess.run(
            ["git", "-C", str(ROOT), "log", "-1", "--format=%H", "--",
             *IDENTITY_PATHS],
            text=True, capture_output=True, check=False)
    except OSError as error:
        raise GateError(f"cannot run git: {error}") from error
    revision = result.stdout.strip()
    if result.returncode != 0 or REVISION.fullmatch(revision) is None:
        raise GateError("cannot resolve the identity source revision from git")
    return revision


def revision_is_ancestor(revision: str, head: str) -> bool:
    try:
        result = subprocess.run(
            ["git", "-C", str(ROOT), "merge-base", "--is-ancestor", revision, head],
            capture_output=True, check=False)
    except OSError as error:
        raise GateError(f"cannot run git: {error}") from error
    return result.returncode == 0


def identity_paths_clean() -> bool:
    """True when the identity-bearing sources match the checked head.

    The core digest and the composite SDK identity describe working-tree bytes,
    so a dirty identity path would let the receipt certify bytes that no commit
    holds. A clean identity tree is what makes the recorded revision a faithful
    description of those digests.
    """
    try:
        result = subprocess.run(
            ["git", "-C", str(ROOT), "status", "--porcelain", "--", *IDENTITY_PATHS],
            text=True, capture_output=True, check=False)
    except OSError as error:
        raise GateError(f"cannot run git: {error}") from error
    if result.returncode != 0:
        raise GateError("cannot read the identity source status from git")
    return not result.stdout.strip()


def sdk_source_identity() -> str:
    """Recompute the SDK source identity by importing the SDK test's function."""
    module_name = "glueyneo_state_exchange_identity"
    try:
        spec = importlib.util.spec_from_file_location(module_name, SDK_TEST_PATH)
        if spec is None or spec.loader is None:
            raise GateError(
                f"cannot load {repository_path(SDK_TEST_PATH)}")
        module = importlib.util.module_from_spec(spec)
        # The test module declares dataclasses, whose annotation resolution
        # reads the owning module from sys.modules, so register it first.
        sys.modules[module_name] = module
        try:
            spec.loader.exec_module(module)
        finally:
            sys.modules.pop(module_name, None)
        identity = module.source_identity()
    except GateError:
        raise
    except (OSError, ImportError, AttributeError, TypeError) as error:
        raise GateError(
            f"cannot recompute the SDK source identity: {error}") from error
    if not isinstance(identity, str) or HEX64.fullmatch(identity) is None:
        raise GateError("the SDK source identity is not a lowercase SHA-256")
    return identity


# ---------------------------------------------------------------------------
# Semantics


def evaluate(document: dict[str, Any], observed: dict[str, Any]) -> list[str]:
    """Compare a validated receipt against recomputed observations."""
    missing = sorted(OBSERVED_KEYS - set(observed))
    if missing:
        raise GateError(
            f"observed input is missing field(s): {', '.join(missing)}")
    failures: list[str] = []
    inventory: set[str] = observed["inventory"]

    suites = document["suites"]
    reasons = {entry["suite"]: entry["reason"] for entry in document["unsupported"]}
    bound: dict[str, str] = {}
    for entry in suites:
        name = entry["name"]
        channel = entry["channel"]
        outcome = entry["outcome"]
        bound[name] = outcome
        expected_channel = REQUIRED_BINDING.get(name)
        if expected_channel is None:
            failures.append(
                f"suites.{name}: unknown suite name for every channel")
        elif expected_channel != channel:
            failures.append(
                f"suites.{name}.channel: observed {channel!r} "
                f"expected {expected_channel!r}")
        if name not in inventory:
            failures.append(
                f"suites.{name}: absent from the CTest inventory")
        if outcome not in OUTCOMES:
            failures.append(
                f"suites.{name}.outcome: observed {outcome!r} "
                f"expected 'pass' or 'unsupported'")
            continue
        if outcome == OUTCOME_UNSUPPORTED and name not in reasons:
            failures.append(
                f"suites.{name}.reason: unsupported outcome has no reason")
        if outcome == OUTCOME_PASS and name in reasons:
            failures.append(
                f"unsupported.{name}.reason: a passing suite records a reason")
        observed_outcome = observed["outcomes"].get(name)
        if observed_outcome is None:
            failures.append(
                f"suites.{name}.outcome: the bound suite produced no observed result")
        elif observed_outcome[0] != outcome:
            failures.append(
                f"suites.{name}.outcome: observed {observed_outcome[0]!r} "
                f"recorded {outcome!r}")
        elif outcome == OUTCOME_UNSUPPORTED and not (observed_outcome[1] or "").strip():
            failures.append(
                f"suites.{name}.reason: the skipped case reported no reason")

    for channel in CHANNEL_IDS:
        if not any(entry["channel"] == channel for entry in suites):
            failures.append(f"channels.{channel}: no suite bound")
    for name in sorted(set(REQUIRED_BINDING) - set(bound)):
        failures.append(f"suites.{name}: required suite is not bound")

    for suite in sorted(reasons):
        if suite not in REQUIRED_BINDING:
            failures.append(f"unsupported.{suite}: unknown suite name")
        elif bound.get(suite) != OUTCOME_UNSUPPORTED:
            failures.append(
                f"unsupported.{suite}: reason recorded for an outcome "
                f"{bound.get(suite)!r}")

    recorded_core = document["core_sha256"]
    if recorded_core != observed["core_sha256"]:
        failures.append(
            f"core_sha256: observed {observed['core_sha256']} recorded {recorded_core}")
    if document["phase_base_revision"] != PHASE_25_CLOSE_REVISION:
        failures.append(
            f"phase_base_revision: observed {PHASE_25_CLOSE_REVISION} "
            f"recorded {document['phase_base_revision']}")
    else:
        expected_phase = observed["phase_core_sha256"](PHASE_25_CLOSE_REVISION)
        if document["phase25_core_sha256"] != expected_phase:
            failures.append(
                f"phase25_core_sha256: observed {expected_phase} "
                f"recorded {document['phase25_core_sha256']}")
    if document["sdk_source_identity_sha256"] != observed["sdk_source_identity_sha256"]:
        failures.append(
            f"sdk_source_identity_sha256: observed "
            f"{observed['sdk_source_identity_sha256']} recorded "
            f"{document['sdk_source_identity_sha256']}")

    source_revision = document["source_revision"]
    if not observed["is_ancestor"](source_revision, observed["head_revision"]):
        failures.append(
            f"source_revision: {source_revision} is not an ancestor "
            f"of {observed['head_revision']}")
    if source_revision != observed["identity_revision"]:
        failures.append(
            f"source_revision: observed {observed['identity_revision']} "
            f"recorded {source_revision}")
    if not observed["identity_clean"]:
        failures.append(
            "identity_paths: the working tree identity sources differ from the "
            "checked head")
    bound_core = observed["core_blob_digest"](source_revision)
    if bound_core != recorded_core:
        failures.append(
            f"core_sha256: the blob at {source_revision} hashes to {bound_core}, "
            f"recorded {recorded_core}")
    return failures


def build_receipt(derived: dict[str, Any]) -> dict[str, Any]:
    return {
        "schema": RECEIPT_SCHEMA,
        "phase": RECEIPT_PHASE,
        "requirement": RECEIPT_REQUIREMENT,
        "scope": RECEIPT_SCOPE,
        "core_sha256": derived["core_sha256"],
        "phase25_core_sha256": derived["phase25_core_sha256"],
        "phase_base_revision": derived["phase_base_revision"],
        "sdk_source_identity_sha256": derived["sdk_source_identity_sha256"],
        "source_revision": derived["source_revision"],
        "suites": derived["suites"],
        "unsupported": derived["unsupported"],
    }


# ---------------------------------------------------------------------------
# Modes


def command_write(options: argparse.Namespace) -> int:
    build_dir = Path(options.build_dir)
    phase_base = options.phase_base or PHASE_25_CLOSE_REVISION
    if phase_base != PHASE_25_CLOSE_REVISION:
        raise GateError(
            f"--phase-base must be the Phase 25 close revision "
            f"{PHASE_25_CLOSE_REVISION}, not {phase_base}")
    names = sorted(REQUIRED_BINDING)
    inventory = ctest_inventory(build_dir)
    missing = [name for name in names if name not in inventory]
    if missing:
        raise BuildArtifactError(
            "bound suite(s) absent from the CTest inventory: " + ", ".join(missing))
    outcomes = run_bound_suites(build_dir, names)
    unreported = [name for name in names if name not in outcomes]
    if unreported:
        raise BuildArtifactError(
            "bound suite(s) produced no JUnit case: " + ", ".join(unreported))
    failed = [name for name in names if outcomes[name][0] == "fail"]
    if failed:
        raise BuildArtifactError(
            "bound suite(s) failed; the receipt was not written: " + ", ".join(failed))

    suites: list[dict[str, str]] = []
    unsupported: list[dict[str, str]] = []
    for name in names:
        outcome, reason = outcomes[name]
        suites.append({"name": name, "channel": REQUIRED_BINDING[name],
                       "outcome": outcome})
        if outcome == OUTCOME_UNSUPPORTED:
            unsupported.append({"suite": name, "reason": reason or ""})

    derived = {
        "core_sha256": core_digest(),
        "phase25_core_sha256": phase_core_digest(PHASE_25_CLOSE_REVISION),
        "phase_base_revision": PHASE_25_CLOSE_REVISION,
        "sdk_source_identity_sha256": sdk_source_identity(),
        "source_revision": identity_source_revision(),
        "suites": suites,
        "unsupported": unsupported,
    }
    receipt = validate_receipt(build_receipt(derived))
    receipt_path = Path(options.receipt)
    receipt_path.write_text(canonical_json(receipt), encoding="utf-8")
    passed = sum(1 for entry in suites if entry["outcome"] == OUTCOME_PASS)
    print(f"state_gate: wrote {repository_path(receipt_path)}: "
          f"{len(suites)} suites, {passed} pass, {len(unsupported)} unsupported")
    return 0


def command_check(options: argparse.Namespace) -> int:
    recorded = load_receipt(Path(options.receipt))
    build_dir = Path(options.build_dir)
    observed = {
        "inventory": ctest_inventory(build_dir),
        "outcomes": run_bound_suites(build_dir, sorted(REQUIRED_BINDING)),
        "core_sha256": core_digest(),
        "phase_core_sha256": phase_core_digest,
        "sdk_source_identity_sha256": sdk_source_identity(),
        "head_revision": head_revision(),
        "is_ancestor": revision_is_ancestor,
        "identity_revision": identity_source_revision(),
        "identity_clean": identity_paths_clean(),
        "core_blob_digest": lambda revision: revision_digest(revision, CORE_RELATIVE),
    }
    failures = evaluate(recorded, observed)
    if failures:
        for failure in failures:
            print(f"FAIL: {failure}", file=sys.stderr)
        return 1
    passed = sum(1 for entry in recorded["suites"]
                 if entry["outcome"] == OUTCOME_PASS)
    print(f"state_gate: {len(recorded['suites'])} suites, {passed} pass, "
          f"{len(recorded['unsupported'])} unsupported; rerun and matched")
    return 0


def command_list(options: argparse.Namespace) -> int:
    recorded = load_receipt(Path(options.receipt))
    reasons = {entry["suite"]: entry["reason"] for entry in recorded["unsupported"]}
    for channel in CHANNEL_IDS:
        entries = [entry for entry in recorded["suites"]
                   if entry["channel"] == channel]
        print(f"{channel}: {len(entries)} suite(s)")
        for entry in sorted(entries, key=lambda item: item["name"]):
            suffix = ""
            if entry["outcome"] == OUTCOME_UNSUPPORTED:
                suffix = f" ({reasons.get(entry['name'], '<no reason>')})"
            print(f"  {entry['name']}: {entry['outcome']}{suffix}")
    print(f"core_sha256: {recorded['core_sha256']}")
    print(f"phase25_core_sha256: {recorded['phase25_core_sha256']}")
    print(f"sdk_source_identity_sha256: {recorded['sdk_source_identity_sha256']}")
    print(f"source_revision: {recorded['source_revision']}")
    return 0


# ---------------------------------------------------------------------------
# Self-test


def _expect_failure(failures: list[str], needle: str, control: str,
                    controls: list[str]) -> None:
    if not any(needle in failure for failure in failures):
        raise RuntimeError(f"self-test control did not fail naming {needle!r}: {control}")
    controls.append(control)


def _synthetic_receipt() -> dict[str, Any]:
    return {
        "schema": RECEIPT_SCHEMA,
        "phase": RECEIPT_PHASE,
        "requirement": RECEIPT_REQUIREMENT,
        "scope": RECEIPT_SCOPE,
        "core_sha256": "1" * 64,
        "phase25_core_sha256": "1" * 64,
        "phase_base_revision": PHASE_25_CLOSE_REVISION,
        "sdk_source_identity_sha256": "2" * 64,
        "source_revision": "0" * 40,
        "suites": [{"name": name, "channel": REQUIRED_BINDING[name],
                    "outcome": OUTCOME_PASS} for name in sorted(REQUIRED_BINDING)],
        "unsupported": [],
    }


def _synthetic_observed(*, inventory: set[str] | None = None,
                        core: str = "1" * 64, sdk: str = "2" * 64,
                        head: str = "0" * 40,
                        ancestor: bool = True,
                        outcomes: dict[str, tuple[str, str | None]] | None = None,
                        phase: str = "1" * 64,
                        identity_revision: str = "0" * 40,
                        identity_clean: bool = True,
                        core_blob_digest: Callable[[str], str] | None = None
                        ) -> dict[str, Any]:
    return {
        "inventory": set(REQUIRED_BINDING) if inventory is None else inventory,
        "outcomes": ({name: (OUTCOME_PASS, None) for name in REQUIRED_BINDING}
                     if outcomes is None else outcomes),
        "core_sha256": core,
        "phase_core_sha256": lambda revision: phase,
        "sdk_source_identity_sha256": sdk,
        "head_revision": head,
        "is_ancestor": lambda revision, head_revision: ancestor,
        "identity_revision": identity_revision,
        "identity_clean": identity_clean,
        "core_blob_digest": (core_blob_digest
                             if core_blob_digest is not None
                             else lambda revision: "1" * 64),
    }


def _clone(record: dict[str, Any]) -> dict[str, Any]:
    return json.loads(json.dumps(record))


def self_test() -> dict[str, Any]:
    controls: list[str] = []
    record = validate_receipt(_synthetic_receipt())
    observed = _synthetic_observed()

    clean = evaluate(record, observed)
    if clean:
        raise RuntimeError(
            "self-test baseline receipt does not pass unchanged: " + "; ".join(clean))
    controls.append("unchanged synthetic receipt passes")

    # An unknown suite name is a finding, not an extra channel member.
    unknown = _clone(record)
    unknown["suites"].append({"name": "ghost_case", "channel": "gnst_snapshot",
                              "outcome": OUTCOME_PASS})
    failures = evaluate(validate_receipt(unknown), observed)
    _expect_failure(failures, "ghost_case: unknown suite name",
                    "an unknown suite name fails", controls)

    # A bound name missing from the build's CTest inventory is a finding.
    reduced = set(REQUIRED_BINDING) - {"owned_cpu_state"}
    failures = evaluate(record, _synthetic_observed(inventory=reduced))
    _expect_failure(failures, "suites.owned_cpu_state: absent from the CTest inventory",
                    "a suite absent from the CTest inventory fails", controls)

    # A channel with no suite is a finding even when other channels are full.
    emptied = _clone(record)
    emptied["suites"] = [entry for entry in emptied["suites"]
                         if entry["channel"] != "gnsv_save"]
    failures = evaluate(validate_receipt(emptied), observed)
    _expect_failure(failures, "channels.gnsv_save: no suite bound",
                    "a channel with no suite fails", controls)
    _expect_failure(failures, "suites.sdk_save_api: required suite is not bound",
                    "the dropped suite names are reported", controls)

    # A suite bound to the wrong channel is a finding.
    moved = _clone(record)
    relocated = next(entry for entry in moved["suites"]
                     if entry["name"] == "owned_cpu_state")
    relocated["channel"] = "gnsv_save"
    failures = evaluate(validate_receipt(moved), observed)
    _expect_failure(failures,
                    "suites.owned_cpu_state.channel: observed 'gnsv_save'",
                    "a suite bound to the wrong channel fails", controls)

    # A skipped or failed outcome can never read as a pass.
    for outcome in ("skipped", "failed"):
        wrong = _clone(record)
        wrong["suites"][0]["outcome"] = outcome
        failures = evaluate(validate_receipt(wrong), observed)
        _expect_failure(failures, ".outcome: observed",
                        f"an outcome of {outcome} fails", controls)

    # An unsupported outcome needs a reason; a passing suite may not carry one.
    silent = _clone(record)
    silent["suites"][0]["outcome"] = OUTCOME_UNSUPPORTED
    failures = evaluate(validate_receipt(silent), observed)
    _expect_failure(failures, ".reason: unsupported outcome has no reason",
                    "an unsupported outcome without a reason fails", controls)

    reasoned = _clone(record)
    reasoned["unsupported"].append({"suite": "owned_cpu_state",
                                    "reason": "synthetic platform skip"})
    failures = evaluate(validate_receipt(reasoned), observed)
    _expect_failure(failures, "unsupported.owned_cpu_state.reason: a passing suite records a reason",
                    "a reason on a passing suite fails", controls)

    # A recorded pass whose rerun fails or is skipped is a finding.
    for rerun_outcome in ("fail", "unsupported"):
        rerun = {name: (OUTCOME_PASS, None) for name in REQUIRED_BINDING}
        rerun["owned_cpu_state"] = (rerun_outcome, None)
        failures = evaluate(record, _synthetic_observed(outcomes=rerun))
        _expect_failure(failures, "suites.owned_cpu_state.outcome: observed",
                        f"a rerun outcome of {rerun_outcome} fails", controls)

    # A bound suite with no observed rerun result is a finding.
    absent = {name: (OUTCOME_PASS, None) for name in REQUIRED_BINDING}
    absent.pop("owned_cpu_state")
    failures = evaluate(record, _synthetic_observed(outcomes=absent))
    _expect_failure(
        failures,
        "suites.owned_cpu_state.outcome: the bound suite produced no observed result",
        "a suite with no rerun result fails", controls)

    # The core digest and the SDK identity are recomputed, not trusted.
    failures = evaluate(record, _synthetic_observed(core="3" * 64))
    _expect_failure(failures, "core_sha256: observed " + "3" * 64,
                    "a changed core digest fails", controls)
    failures = evaluate(record, _synthetic_observed(sdk="4" * 64))
    _expect_failure(failures, "sdk_source_identity_sha256: observed " + "4" * 64,
                    "a changed SDK source identity fails", controls)

    # The Phase 25 digest is recomputed from the recorded base revision, not
    # compared with the current core.
    failures = evaluate(record, _synthetic_observed(phase="5" * 64))
    _expect_failure(failures, "phase25_core_sha256: observed " + "5" * 64,
                    "a changed Phase 25 core digest fails", controls)
    changed_phase = _clone(record)
    changed_phase["phase25_core_sha256"] = "6" * 64
    failures = evaluate(validate_receipt(changed_phase), observed)
    _expect_failure(failures, "phase25_core_sha256: observed " + "1" * 64,
                    "a changed recorded Phase 25 digest fails", controls)

    # A receipt that points its phase base at another revision fails.
    wrong_base = _clone(record)
    wrong_base["phase_base_revision"] = "9" * 40
    failures = evaluate(validate_receipt(wrong_base), observed)
    _expect_failure(failures, "phase_base_revision: observed " + PHASE_25_CLOSE_REVISION,
                    "a different phase base revision fails", controls)

    # The revision must be an ancestor of the checked head.
    failures = evaluate(record, _synthetic_observed(ancestor=False))
    _expect_failure(failures, "source_revision: " + "0" * 40 + " is not an ancestor",
                    "a non-ancestor revision fails", controls)

    # The revision must also be the identity source revision, the identity tree
    # must be clean, and the recorded core must be the blob at that revision.
    failures = evaluate(record, _synthetic_observed(identity_revision="7" * 40))
    _expect_failure(failures, "source_revision: observed " + "7" * 40,
                    "a revision other than the identity revision fails", controls)
    failures = evaluate(record, _synthetic_observed(identity_clean=False))
    _expect_failure(failures, "identity_paths",
                    "a dirty identity tree fails", controls)
    failures = evaluate(record, _synthetic_observed(
        core_blob_digest=lambda revision: "8" * 64))
    _expect_failure(failures, "core_sha256: the blob at " + "0" * 40,
                    "a core digest that does not match its revision fails", controls)

    # Structural problems are malformed records (exit 2).
    incomplete = _synthetic_observed()
    incomplete.pop("phase_core_sha256")
    try:
        evaluate(record, incomplete)
    except GateError:
        controls.append("an incomplete observation set is malformed (exit 2)")
    else:
        raise RuntimeError("self-test did not reject an incomplete observation set")

    extra = _clone(record)
    extra["unexpected"] = 1
    try:
        validate_receipt(extra)
    except GateError:
        controls.append("an unknown extra receipt field is malformed (exit 2)")
    else:
        raise RuntimeError("self-test did not reject an unknown receipt field")

    duplicate = _clone(record)
    duplicate["suites"].append({"name": duplicate["suites"][0]["name"],
                                "channel": duplicate["suites"][0]["channel"],
                                "outcome": OUTCOME_PASS})
    try:
        validate_receipt(duplicate)
    except GateError:
        controls.append("a duplicate suite name is malformed (exit 2)")
    else:
        raise RuntimeError("self-test did not reject a duplicate suite name")

    try:
        parse_receipt_text(json.dumps(record, indent=2) + "\n", "synthetic")
    except GateError:
        controls.append("a non-canonical receipt is malformed (exit 2)")
    else:
        raise RuntimeError("self-test did not reject a non-canonical receipt")

    try:
        parse_receipt_text("{not json", "synthetic")
    except GateError:
        controls.append("malformed JSON is unreadable (exit 2)")
    else:
        raise RuntimeError("self-test did not reject malformed JSON")

    return {"status": "pass", "controls": controls}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build-dir", default=str(ROOT / "build/owned-debug-isolated"))
    parser.add_argument("--receipt", default=str(RECEIPT_PATH))
    parser.add_argument("--phase-base", default=None,
                        help="Phase 25 close revision whose cpu.c digest is recorded "
                             "(fixed; validated when provided)")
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
    except FileNotFoundError as error:
        print(f"FAIL: receipt: missing {error}", file=sys.stderr)
        return 1
    except BuildArtifactError as error:
        print(f"FAIL: build: {error}", file=sys.stderr)
        return 1
    except GateError as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
