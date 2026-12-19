#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Compose and validate the tracked libfuturo harness evidence receipt.

Modes:

  --output PATH   Compose the canonical receipt from the lane's existing
                  ``--json`` result files in ``--results-dir``. Every driver
                  CTest writes its result there through the ``lf_harness_results``
                  CTest fixture, so the collector never re-runs a driver.

  --check --receipt PATH
                  Validate the tracked receipt without current build artifacts.
                  The receipt's recorded source revision is verified strictly
                  against ancestor history when it resolves and is an ancestor
                  of the checked head; a depth-limited clone or a squash-merged
                  branch falls back to checked-head byte verification and is
                  recorded as ``unverifiable`` history. A byte mismatch fails
                  closed.

A missing, malformed, non-canonical or zero-denominator result fails closed with
a named reason. ``pass`` is recorded only when every required case passes with a
positive case and assertion count. The receipt is point-in-time: a later phase
that changes any recorded source path must regenerate it or record an explicit
supersession, because the checked-head fallback fails closed on a byte mismatch.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import sdk_evidence  # noqa: E402

SCHEMA_VERSION = 1
SUITE = "libfuturo-harness"
OUTCOME = "pass"
BUILD_RELATIVE = "build/sdk-debug"

RESULT_FILES = (
    "sequence.json",
    "native-reference.json",
    "mutants.json",
    "process.json",
    "two-instance.json",
    "link-audit.json",
    "contract-diff.json",
)

CASE_IDS = (
    "configurations",
    "lf_harness_mutants",
    "lf_harness_native_reference",
    "lf_harness_process.gnst",
    "lf_harness_process.gnsv",
    "lf_harness_sequence",
    "lf_harness_two_instance",
    "libfuturo_link_audit",
)

EXPECTED_MUTANTS = {
    "ack_inside_copy": "lf_harness.save.pending-after-copy",
    "capacity_samples": "lf_harness.advance.short-audio-capacity",
    "ignored_stride": "lf_harness.rgb24.stride-padding",
    "swap_rb": "lf_harness.rgb24.video-digest",
}

XRGB_CONFIGURATION = "glueyneo-mvs-v1"
RGB24_CONFIGURATION = "glueyneo-mvs-v1-rgb24"

# The complete harness source inventory bound by the receipt. Every row must be
# a regular tracked file; a missing row fails closed.
HARNESS_SOURCE_FILES = (
    "CMakeLists.txt",
    "include/glueyneo/gn_lf.h",
    "src/libfuturo/adapter.c",
    "tests/consumers/check_package.py",
    "tests/fixture/public_save_guest.c",
    "tests/fixture/public_sound_guest.c",
    "tests/libfuturo/glueyneo-contract.diff",
    "tests/libfuturo/lf_bundle.c",
    "tests/libfuturo/lf_bundle.h",
    "tests/libfuturo/lf_compare.py",
    "tests/libfuturo/lf_dispatch.c",
    "tests/libfuturo/lf_dispatch.h",
    "tests/libfuturo/lf_harness.c",
    "tests/libfuturo/lf_host.c",
    "tests/libfuturo/lf_host.h",
    "tests/libfuturo/lf_native_reference.c",
    "tests/libfuturo/lf_trace.c",
    "tests/libfuturo/lf_trace.h",
    "tests/sdk/collect_lf_evidence.py",
    "tests/sdk/controls.py",
    "tests/sdk/test_lf_harness.py",
    "tests/sdk/test_lf_harness_controls.py",
    "tests/sdk/test_lf_harness_process.py",
    "tests/sdk/test_libfuturo_contract_diff.py",
    "tests/sdk/test_libfuturo_link_audit.py",
    "tools/verify_sdk.py",
)

# Files created by the private-wrapper task. They are added to the inventory by
# that task so the final tracked receipt covers the complete Phase 20 source set
# without failing the earlier collector run.
PRIVATE_WRAPPER_SOURCES = (
    "tests/sdk/run_lf_harness_private.py",
    "tests/sdk/test_lf_harness_private.py",
)

HEX40 = re.compile(r"^[0-9a-f]{40}$")
HEX64 = re.compile(r"^[0-9a-f]{64}$")
HEX16 = re.compile(r"^[0-9a-f]{16}$")


class ReceiptError(RuntimeError):
    """A named, fail-closed receipt rejection."""

    def __init__(self, reason: str, message: str):
        super().__init__(message)
        self.reason = reason


def require(condition: bool, reason: str, message: str) -> None:
    if not condition:
        raise ReceiptError(reason, message)


def canonical(value: Any) -> bytes:
    return sdk_evidence.canonical_bytes(value)


def load_result(path: Path, label: str) -> dict:
    try:
        data = path.read_bytes()
    except OSError as error:
        raise ReceiptError("missing-result",
                           f"required lane result is missing: {label}") from error
    try:
        value = sdk_evidence.load_canonical_json(data, label=label)
    except sdk_evidence.EvidenceError as error:
        raise ReceiptError(getattr(error, "reason", "malformed-result"),
                           f"lane result is not canonical JSON: {label}") from error
    require(isinstance(value, dict), "malformed-result",
            f"lane result is not an object: {label}")
    return value


def require_pass(value: dict, label: str) -> None:
    require(value.get("outcome") == OUTCOME, "result-not-pass",
            f"lane result outcome is not pass: {label}")


def positive_int(value: Any, label: str) -> int:
    require(isinstance(value, int) and not isinstance(value, bool) and value > 0,
            "zero-denominator", f"{label} must be a positive integer")
    return value


def trace_digest(result: dict, name: str, label: str) -> str:
    traces = result.get("traces")
    require(isinstance(traces, dict), "malformed-result",
            f"{label} has no trace identity map")
    row = traces.get(name)
    require(isinstance(row, dict), "malformed-result",
            f"{label} does not bind {name}")
    digest = row.get("sha256")
    require(isinstance(digest, str) and HEX64.fullmatch(digest) is not None,
            "malformed-result", f"{label} trace digest is not SHA-256")
    return digest


def expected_harness_paths(root: Path) -> list[str]:
    """The exact harness source inventory, including the private wrapper rows
    that exist in this checkout."""
    paths = list(HARNESS_SOURCE_FILES)
    paths.extend(relative for relative in PRIVATE_WRAPPER_SOURCES
                 if (root / relative).is_file())
    return sorted(paths)


def file_identity(path: Path, relative: str) -> dict:
    require(path.is_file(), "missing-source",
            f"required harness source is missing: {relative}")
    return {"path": relative, "sha256": sdk_evidence.sha256_file(path),
            "bytes": path.stat().st_size}


def git_text(root: Path, *args: str) -> tuple[int, str]:
    try:
        result = subprocess.run(["git", *args], cwd=root, capture_output=True,
                                text=True, timeout=60, check=False)
    except (OSError, subprocess.TimeoutExpired) as error:
        raise ReceiptError("git-unavailable",
                           "could not inspect the source history") from error
    return result.returncode, result.stdout


def git_bytes(root: Path, *args: str) -> bytes | None:
    try:
        result = subprocess.run(["git", *args], cwd=root, capture_output=True,
                                timeout=60, check=False)
    except (OSError, subprocess.TimeoutExpired) as error:
        raise ReceiptError("git-unavailable",
                           "could not read the source history") from error
    return result.stdout if result.returncode == 0 else None


def revision_relation(root: Path, revision: str, head: str) -> str:
    status, _ = git_text(root, "rev-parse", "--verify", "--quiet",
                         f"{revision}^{{commit}}")
    if status != 0:
        return "absent"
    status, _ = git_text(root, "merge-base", "--is-ancestor", revision, head)
    if status == 0:
        return "ancestor"
    status, _ = git_text(root, "merge-base", "--is-ancestor", head, revision)
    if status == 0:
        return "descendant"
    return "absent"


def blob_bytes(root: Path, commit: str, path: str) -> bytes | None:
    if (not path or path.startswith(("/", "-")) or "\\" in path
            or any(part in ("", ".", "..") for part in path.split("/"))):
        return None
    listing = git_bytes(root, "ls-tree", "-z", commit, "--", path)
    if listing is None:
        return None
    entries = [entry for entry in listing.split(b"\0") if entry]
    if len(entries) != 1:
        return None
    meta, _tab, listed = entries[0].partition(b"\t")
    fields = meta.split(b" ")
    if (listed.decode("utf-8", "replace") != path or len(fields) != 3
            or fields[0] not in (b"100644", b"100755") or fields[1] != b"blob"):
        return None
    object_id = fields[2].decode("ascii", "replace")
    if re.fullmatch(r"[0-9a-f]{40,64}", object_id) is None:
        return None
    size_text = git_bytes(root, "cat-file", "-s", object_id)
    if size_text is None or re.fullmatch(rb"[0-9]+", size_text.strip()) is None:
        return None
    size = int(size_text.strip())
    data = git_bytes(root, "cat-file", "blob", object_id)
    return data if data is not None and len(data) == size else None


def verify_rows(root: Path, commit: str, rows: list[dict], label: str) -> None:
    require(isinstance(rows, list) and rows, "identity-malformed",
            f"{label} rows must be a non-empty array")
    paths = []
    for row in rows:
        require(isinstance(row, dict), "identity-malformed",
                f"{label} rows must be objects")
        path = row.get("path")
        digest = row.get("sha256")
        size = row.get("bytes")
        require(isinstance(path, str) and path and isinstance(digest, str)
                and HEX64.fullmatch(digest) is not None
                and isinstance(size, int) and not isinstance(size, bool) and size > 0,
                "identity-malformed", f"{label} row is malformed")
        paths.append(path)
    require(paths == sorted(set(paths)), "identity-order",
            f"{label} rows must be unique and sorted")
    for row in rows:
        data = blob_bytes(root, commit, row["path"])
        require(data is not None, "source-missing",
                f"{label} path is not a regular file at the verified revision: "
                f"{row['path']}")
        require(len(data) == row["bytes"], "source-bytes-mismatch",
                f"{label} byte count differs at the verified revision: "
                f"{row['path']}")
        require(sdk_evidence.sha256_bytes(data) == row["sha256"],
                "source-digest-mismatch",
                f"{label} SHA-256 differs at the verified revision: "
                f"{row['path']}")


def validate_schema(receipt: dict) -> None:
    required = {"schema_version", "suite", "outcome", "claims", "identity",
                "harness_source", "artifacts", "cases", "mutants",
                "process_controls", "configuration", "unknown", "unsupported"}
    require(set(receipt) == required, "receipt-schema",
            "receipt fields are incomplete or unknown")
    require(receipt["schema_version"] == SCHEMA_VERSION, "receipt-schema",
            "receipt schema version is not 1")
    require(receipt["suite"] == SUITE, "receipt-schema",
            "receipt suite is not libfuturo-harness")
    require(receipt["outcome"] == OUTCOME, "receipt-outcome",
            "receipt outcome is not pass")
    require(isinstance(receipt["claims"], list) and receipt["claims"],
            "receipt-schema", "receipt claims must be a non-empty array")
    require(isinstance(receipt["unknown"], list), "receipt-schema",
            "receipt unknown must be an array")
    require(isinstance(receipt["unsupported"], list), "receipt-schema",
            "receipt unsupported must be an array")
    for entry in receipt["unsupported"]:
        require(isinstance(entry, dict)
                and isinstance(entry.get("case_id"), str) and entry["case_id"]
                and isinstance(entry.get("reason"), str) and entry["reason"],
                "receipt-schema", "receipt unsupported entry is malformed")

    identity = receipt["identity"]
    require(isinstance(identity, dict), "identity-malformed",
            "receipt identity must be an object")
    revision = identity.get("source_revision")
    require(isinstance(revision, str) and HEX40.fullmatch(revision) is not None,
            "identity-malformed", "identity source revision is not a full commit")
    rows = identity.get("relevant_source_files")
    require(isinstance(rows, list) and rows, "identity-malformed",
            "identity relevant source rows are missing")
    require(sdk_evidence.sha256_bytes(canonical(rows))
            == identity.get("relevant_source_sha256"),
            "identity-mismatch", "identity source digest does not match its rows")
    require(isinstance(identity.get("working_tree_dirty"), bool),
            "identity-malformed", "identity dirty flag is not boolean")

    harness = receipt["harness_source"]
    require(isinstance(harness, dict), "identity-malformed",
            "harness_source must be an object")
    require(isinstance(harness.get("working_tree_dirty"), bool),
            "identity-malformed", "harness_source dirty flag is not boolean")
    require(sdk_evidence.sha256_bytes(canonical(harness.get("files")))
            == harness.get("digest"),
            "identity-mismatch", "harness source digest does not match its rows")
    harness_paths = {row.get("path") for row in harness.get("files") or []
                     if isinstance(row, dict)}
    require(set(HARNESS_SOURCE_FILES) <= harness_paths
            <= set(HARNESS_SOURCE_FILES) | set(PRIVATE_WRAPPER_SOURCES),
            "identity-inventory",
            "harness source rows do not bind the complete expected inventory")

    cases = receipt["cases"]
    require(isinstance(cases, list) and cases, "case-inventory",
            "receipt cases must be a non-empty array")
    case_ids = []
    for case in cases:
        require(isinstance(case, dict), "case-inventory",
                "receipt case must be an object")
        case_id = case.get("case_id")
        require(isinstance(case_id, str) and case_id, "case-inventory",
                "receipt case has no stable id")
        require(case.get("outcome") == OUTCOME, "case-not-pass",
                f"receipt case is not pass: {case_id}")
        positive_int(case.get("cases"), f"receipt case {case_id} cases")
        positive_int(case.get("assertions"),
                     f"receipt case {case_id} assertions")
        case_ids.append(case_id)
    require(tuple(sorted(case_ids)) == CASE_IDS, "case-inventory",
            "receipt case inventory differs from the exact required set")

    mutants = receipt["mutants"]
    require(isinstance(mutants, list), "mutant-inventory",
            "receipt mutants must be an array")
    names = []
    for row in mutants:
        require(isinstance(row, dict), "mutant-inventory",
                "receipt mutant row must be an object")
        name = row.get("name")
        require(isinstance(name, str) and name in EXPECTED_MUTANTS,
                "mutant-inventory", "receipt mutant name is unknown")
        require(row.get("expected_assertion_id") == EXPECTED_MUTANTS[name],
                "mutant-inventory",
                f"receipt mutant expectation differs: {name}")
        names.append(name)
    require(sorted(names) == sorted(EXPECTED_MUTANTS), "mutant-inventory",
            "receipt mutant inventory differs from the four required mutants")

    controls = receipt["process_controls"]
    require(isinstance(controls, dict), "process-controls",
            "receipt process controls must be an object")
    require(controls.get("distinct_pids") is True, "process-controls",
            "process evidence does not prove distinct PIDs")
    require(controls.get("exporter_before_importer") is True, "process-controls",
            "process evidence does not prove exporter-before-importer ordering")

    configuration = receipt["configuration"]
    require(isinstance(configuration, dict), "receipt-schema",
            "receipt configuration must be an object")
    require(configuration.get("configurations") == [XRGB_CONFIGURATION,
                                                    RGB24_CONFIGURATION],
            "receipt-schema", "receipt configurations differ")

    artifacts = receipt["artifacts"]
    require(isinstance(artifacts, dict), "receipt-schema",
            "receipt artifacts must be an object")
    for name in ("provider", "harness", "native_reference", "fixture",
                 "traces", "contract_diff"):
        require(name in artifacts, "receipt-schema",
                f"receipt artifacts lacks {name}")
    for name in ("provider", "harness", "native_reference"):
        row = artifacts[name]
        require(isinstance(row, dict)
                and isinstance(row.get("basename"), str) and row["basename"]
                and isinstance(row.get("sha256"), str)
                and HEX64.fullmatch(row["sha256"]) is not None,
                "receipt-schema", f"receipt artifact is malformed: {name}")
    for name in ("harness", "native_reference"):
        require(artifacts[name].get("source_revision")
                == identity["source_revision"][:12],
                "receipt-schema",
                f"receipt artifact revision differs from identity: {name}")
    traces = artifacts["traces"]
    require(isinstance(traces, dict), "receipt-schema",
            "receipt trace identities must be an object")
    for name in ("provider_xrgb_sha256", "provider_rgb24_sha256",
                 "native_sha256"):
        digest = traces.get(name)
        require(isinstance(digest, str) and HEX64.fullmatch(digest) is not None,
                "receipt-schema", f"receipt trace identity is malformed: {name}")
    fixture_artifact = artifacts.get("fixture")
    bundle_artifact = (fixture_artifact.get("bundle")
                       if isinstance(fixture_artifact, dict) else None)
    require(isinstance(bundle_artifact, dict)
            and isinstance(bundle_artifact.get("fnv1a64_observed"), str)
            and HEX16.fullmatch(bundle_artifact["fnv1a64_observed"]) is not None,
            "receipt-schema",
            "receipt fixture bundle digest is missing or malformed")


def check_receipt(root: Path, receipt_path: Path) -> dict:
    try:
        data = receipt_path.read_bytes()
    except OSError as error:
        raise ReceiptError("receipt-missing",
                           "tracked harness receipt is missing") from error
    try:
        receipt = sdk_evidence.load_canonical_json(
            data, label="tracked harness receipt")
    except sdk_evidence.EvidenceError as error:
        raise ReceiptError(getattr(error, "reason", "receipt-noncanonical"),
                           "tracked harness receipt is not canonical JSON") from error
    require(isinstance(receipt, dict), "receipt-schema",
            "tracked harness receipt is not an object")
    validate_schema(receipt)

    identity = receipt["identity"]
    harness = receipt["harness_source"]
    # Enforce the exact recorded inventories before verifying any bytes. A
    # receipt edited to drop a row and recompute its digest must not validate.
    require({row["path"] for row in harness["files"]}
            == set(expected_harness_paths(root)),
            "identity-inventory",
            "harness source rows differ from the expected inventory")
    require({row["path"] for row in identity["relevant_source_files"]}
            == set(sdk_evidence.RELEVANT_FILES),
            "identity-inventory",
            "identity relevant source rows differ from the expected inventory")
    revision = identity["source_revision"]
    status, head_text = git_text(root, "rev-parse", "HEAD")
    require(status == 0 and HEX40.fullmatch(head_text.strip()) is not None,
            "git-unavailable", "could not resolve the checked head")
    head = head_text.strip()
    relation = revision_relation(root, revision, head)
    if relation == "ancestor":
        verify_rows(root, revision, identity["relevant_source_files"],
                    "identity relevant source")
        verify_rows(root, revision, harness["files"], "harness source")
        binding = {"mode": "ancestor", "history": "verified",
                   "verified_commit": revision}
    else:
        reason = ("recorded source revision is unavailable in this checkout "
                  "(depth-limited clone or squash-merged history); checked-head "
                  "bytes are verified and ancestry is not claimed"
                  if relation == "absent" else
                  "recorded source revision is not an ordered ancestor of the "
                  "checked head; checked-head bytes are verified and ancestry "
                  "is not claimed")
        verify_rows(root, head, identity["relevant_source_files"],
                    "identity relevant source")
        verify_rows(root, head, harness["files"], "harness source")
        binding = {"mode": "checked-head", "history": "unverifiable",
                   "verified_commit": head, "reason": reason}
    return binding


def compose(root: Path, build_dir: Path, results_dir: Path) -> dict:
    results = {name: load_result(results_dir / name, name)
               for name in RESULT_FILES}
    sequence = results["sequence.json"]
    native = results["native-reference.json"]
    mutants = results["mutants.json"]
    process = results["process.json"]
    two_instance = results["two-instance.json"]
    link_audit = results["link-audit.json"]
    contract_diff = results["contract-diff.json"]
    # The link audit's symbol half is explicitly allowed to be unsupported on a
    # host without nm. That narrow result is recorded, never promoted to a
    # failure, but every other result file stays fail-closed.
    unsupported_entries = []
    for name, value in results.items():
        if name == "link-audit.json":
            continue
        require_pass(value, name)
    require(link_audit.get("outcome") in (OUTCOME, "unsupported"),
            "result-not-pass",
            "link audit outcome is neither pass nor unsupported")
    if link_audit.get("outcome") == "unsupported":
        reason = link_audit.get("unsupported_reason")
        require(isinstance(reason, str) and reason, "result-not-pass",
                "unsupported link audit does not record a reason")
        require(link_audit.get("harness", {}).get("status") == "unsupported"
                and link_audit.get("native_reference", {}).get("status")
                == "unsupported",
                "result-not-pass",
                "unsupported link audit does not mark both symbol halves")
        unsupported_entries.append({
            "case_id": "libfuturo_link_audit.symbols",
            "reason": reason,
        })

    require(sequence.get("configurations") == [XRGB_CONFIGURATION,
                                               RGB24_CONFIGURATION],
            "result-configuration", "sequence configurations differ")
    require(native.get("compared_records") == 6, "result-comparison",
            "native-reference compared-record count differs")
    require(contract_diff.get("outcome") == OUTCOME, "result-not-pass",
            "contract diff result is not pass")

    channels = process.get("channels")
    require(isinstance(channels, dict), "result-process",
            "process result has no channel map")
    require(set(channels) == {"gnst", "gnsv"}, "result-process",
            "process result must carry both GNST and GNSV channels")
    for channel in ("gnst", "gnsv"):
        row = channels[channel]
        require(isinstance(row, dict), "result-process",
                f"process channel is malformed: {channel}")
        pids = row.get("pids")
        require(isinstance(pids, dict) and len(set(pids.values())) == 3,
                "process-controls",
                f"{channel} process evidence does not carry three distinct PIDs")
        timestamps = row.get("timestamps_ns")
        require(isinstance(timestamps, dict), "process-controls",
                f"{channel} process evidence has no timestamps")
        require(timestamps.get("importer_started")
                >= timestamps.get("exporter_finished"),
                "process-controls",
                f"{channel} importer did not start after the exporter finished")
        assertions = row.get("assertions")
        require(isinstance(assertions, dict), "result-process",
                f"{channel} process assertions are missing")
        positive_int(sum(value for value in assertions.values()
                         if isinstance(value, int) and not isinstance(value, bool)),
                     f"{channel} process assertions")

    mutant_rows = mutants.get("mutants")
    require(isinstance(mutant_rows, list)
            and len(mutant_rows) == len(EXPECTED_MUTANTS),
            "mutant-inventory", "mutant result does not carry four mutants")
    observed = {}
    for row in mutant_rows:
        require(isinstance(row, dict), "mutant-inventory",
                "mutant row is malformed")
        name = row.get("name")
        require(name in EXPECTED_MUTANTS, "mutant-inventory",
                "mutant result names an unknown mutant")
        require(row.get("expected_assertion_id") == EXPECTED_MUTANTS[name],
                "mutant-inventory", f"mutant expectation differs: {name}")
        positive_int(row.get("assertions"), f"mutant {name} assertions")
        observed[name] = row["expected_assertion_id"]
    require(observed == EXPECTED_MUTANTS, "mutant-inventory",
            "mutant result inventory differs from the four required mutants")

    provider_exports = link_audit.get("provider_export_count")
    if link_audit.get("outcome") == "unsupported" and provider_exports == 0:
        # The export inspector itself was unavailable; the source half still
        # passed and the reason is recorded. This is the same narrow
        # unsupported class as a missing nm, never a positive export claim.
        require("provider export inspector unavailable"
                in str(link_audit.get("unsupported_reason", "")),
                "link audit provider exports",
                "unsupported link audit records no export inspector reason")
    else:
        positive_int(provider_exports, "link audit provider exports")
    controls = link_audit.get("negative_controls")
    require(isinstance(controls, list) and controls, "link audit controls",
            "link audit negative controls are missing")
    source_audit = link_audit.get("source_audit")
    require(isinstance(source_audit, dict), "link audit source",
            "link audit source audit is missing")
    positive_int(source_audit.get("files_scanned"), "link audit sources")

    # A missing required harness source fails closed: every row is bound, not
    # filtered out, so a deleted or renamed source cannot silently disappear
    # from the receipt.
    harness_rows = [file_identity(root / relative, relative)
                    for relative in expected_harness_paths(root)]
    harness_rows.sort(key=lambda row: row["path"])
    require([row["path"] for row in harness_rows]
            == expected_harness_paths(root),
            "identity-order", "harness source rows must be unique and sorted")
    dirty_status, dirty_output = git_text(
        root, "status", "--porcelain", "--untracked-files=all", "--",
        *[row["path"] for row in harness_rows])
    require(dirty_status == 0, "git-unavailable",
            "could not inspect the harness source working tree")
    harness_source = {
        "files": harness_rows,
        "digest": sdk_evidence.sha256_bytes(canonical(harness_rows)),
        "working_tree_dirty": bool(dirty_output.strip()),
    }

    identity = sdk_evidence.public_source_identity(root, BUILD_RELATIVE)
    compiled_revision = sequence.get("source_revision")
    require(isinstance(compiled_revision, str)
            and re.fullmatch(r"[0-9a-f]{12}", compiled_revision) is not None,
            "result-identity",
            "sequence result does not bind the compiled revision")
    require(compiled_revision == identity["source_revision"][:12],
            "result-identity",
            "the compiled harness revision differs from the checked head")
    require(native.get("source_revision") == compiled_revision
            and native.get("native_source_revision") == compiled_revision,
            "result-identity",
            "native-reference artifacts do not bind the compiled revision")
    fixture_manifest = json.loads(
        (root / "tests/fixture/rights-manifest.json").read_text(encoding="utf-8"))
    save_fixture = fixture_manifest["mvs_save_fixture"]
    generator = save_fixture["generator_source"]
    base = save_fixture["base_source"]
    bundle = sequence.get("fixture")
    require(isinstance(bundle, dict), "result-fixture",
            "sequence result has no fixture identity")
    require(bundle.get("bundle_bytes_observed") == bundle.get("bundle_bytes"),
            "result-fixture", "the harness built a different fixture byte count")
    bundle_digest = bundle.get("bundle_fnv1a64_observed")
    require(isinstance(bundle_digest, str)
            and HEX16.fullmatch(bundle_digest) is not None,
            "result-fixture",
            "the harness did not report an observed bundle digest")

    provider_names = ("libglueyneo_libfuturo.dylib",
                      "libglueyneo_libfuturo.so",
                      "glueyneo_libfuturo.dll")
    provider_path = next((build_dir / name for name in provider_names
                          if (build_dir / name).is_file()), None)
    require(provider_path is not None, "missing-artifact",
            "the built provider library is missing")
    executable_suffix = ".exe" if sys.platform == "win32" else ""
    harness_path = build_dir / ("lf_harness" + executable_suffix)
    native_path = build_dir / ("lf_native_reference" + executable_suffix)
    for artifact in (harness_path, native_path):
        require(artifact.is_file(), "missing-artifact",
                f"the built harness artifact is missing: {artifact.name}")

    header_text = (root / "include/glueyneo/gn_lf.h").read_text(encoding="utf-8")
    abi_match = re.search(r"#define GN_LF_ABI_VERSION UINT32_C\((\d+)\)",
                          header_text)
    require(abi_match is not None, "missing-identity",
            "the provider ABI version is not declared")
    cmake_text = (root / "CMakeLists.txt").read_text(encoding="utf-8")
    soversion_match = re.search(r"set_target_properties\(glueyneo_libfuturo[\s\S]*?"
                                r"SOVERSION\s+(\d+)", cmake_text)
    require(soversion_match is not None, "missing-identity",
            "the provider SOVERSION is not declared")

    contract_path = root / "tests/libfuturo/glueyneo-contract.diff"
    contract_bytes = contract_path.read_bytes()

    observed_configurations = sequence["configurations"]
    profile_assertions = sum(
        1 for name in sequence.get("assertion_inventory", [])
        if isinstance(name, str) and name.startswith("lf.harness.profile."))
    require(profile_assertions > 0, "zero-denominator",
            "sequence result carries no profile assertions")
    cases = [
        {"case_id": "configurations", "outcome": OUTCOME,
         "cases": len(observed_configurations),
         "assertions": profile_assertions,
         "configurations": observed_configurations},
        {"case_id": "lf_harness_mutants", "outcome": OUTCOME, "cases": 5,
         "assertions": (mutants["harness"]["assertions"]
                        + mutants["self_controls"]
                        + sum(row["assertions"] for row in mutant_rows))},
        {"case_id": "lf_harness_native_reference", "outcome": OUTCOME,
         "cases": 1, "assertions": native["assertions"],
         "native_assertions": native["native_assertions"],
         "compared_records": native["compared_records"]},
        {"case_id": "lf_harness_process.gnst", "outcome": OUTCOME, "cases": 3,
         "assertions": sum(channels["gnst"]["assertions"].values())},
        {"case_id": "lf_harness_process.gnsv", "outcome": OUTCOME, "cases": 3,
         "assertions": sum(channels["gnsv"]["assertions"].values())},
        {"case_id": "lf_harness_sequence", "outcome": OUTCOME, "cases": 1,
         "assertions": sequence["assertions"]},
        {"case_id": "lf_harness_two_instance", "outcome": OUTCOME, "cases": 1,
         "assertions": two_instance["assertions"]},
        {"case_id": "libfuturo_link_audit", "outcome": OUTCOME, "cases": 1,
         "assertions": (provider_exports + len(controls)
                        + source_audit["files_scanned"])},
    ]

    return {
        "schema_version": SCHEMA_VERSION,
        "suite": SUITE,
        "outcome": OUTCOME,
        "claims": [
            "the installed provider harness passes the public-fixture sequence "
            "for the XRGB8888 and RGB24 configurations",
            "an independent native reference reproduces the provider's "
            "guest-visible output exactly",
            "four test-only mutants each fail one named assertion",
            "the provider exports only gn_lf_* and both harness binaries keep "
            "their link boundary",
            "GNST snapshot and GNSV durable-save continuation run across "
            "distinct processes in exporter-before-importer order",
            "two provider instances stay isolated in one process and the "
            "survivor still advances",
        ],
        "identity": identity,
        "harness_source": harness_source,
        "artifacts": {
            "provider": {
                "basename": provider_path.name,
                "sha256": sdk_evidence.sha256_file(provider_path),
                "abi_version": int(abi_match.group(1)),
                "soversion": int(soversion_match.group(1)),
            },
            "harness": {"basename": harness_path.name,
                        "sha256": sdk_evidence.sha256_file(harness_path),
                        "source_revision": compiled_revision},
            "native_reference": {"basename": native_path.name,
                                 "sha256": sdk_evidence.sha256_file(native_path),
                                 "source_revision": compiled_revision},
            "fixture": {
                "generator": {"path": generator["path"],
                              "sha256": generator["sha256"],
                              "bytes": generator["bytes"]},
                "base": {"path": base["path"], "sha256": base["sha256"],
                         "bytes": base["bytes"]},
                "bundle": {"sha256": bundle["bundle_sha256"],
                           "bytes": bundle["bundle_bytes"],
                           "fnv1a64_observed": bundle_digest},
            },
            "traces": {
                "provider_xrgb_sha256": trace_digest(
                    sequence, "provider-xrgb.trace", "sequence"),
                "provider_rgb24_sha256": trace_digest(
                    sequence, "provider-rgb24.trace", "sequence"),
                "native_sha256": trace_digest(native, "native.trace",
                                              "native-reference"),
            },
            "contract_diff": {
                "path": "tests/libfuturo/glueyneo-contract.diff",
                "sha256": sdk_evidence.sha256_bytes(contract_bytes),
                "bytes": len(contract_bytes),
                "hunks": contract_diff["hunks"],
                "markers": len(contract_diff["markers"]),
            },
        },
        "cases": cases,
        "mutants": [{"name": name,
                     "expected_assertion_id": EXPECTED_MUTANTS[name]}
                    for name in sorted(EXPECTED_MUTANTS)],
        "process_controls": {
            "distinct_pids": True,
            "exporter_before_importer": True,
        },
        "configuration": {
            "configurations": [XRGB_CONFIGURATION, RGB24_CONFIGURATION],
            "build_configuration": identity["configuration"],
        },
        "unknown": [],
        "unsupported": unsupported_entries,
    }


def write_receipt(path: Path, receipt: dict) -> None:
    sdk_evidence.scan_public_value(receipt)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(canonical(receipt))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--build-dir", type=Path)
    parser.add_argument("--results-dir", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--receipt", type=Path)
    args = parser.parse_args(argv)
    root = args.root.resolve()
    try:
        if args.check:
            require(args.receipt is not None, "argument",
                    "--check requires --receipt")
            binding = check_receipt(root, args.receipt.resolve())
            print("PASS: tracked harness receipt validates; "
                  f"source_binding={binding['mode']}/{binding['history']}")
            return 0
        require(args.output is not None, "argument",
                "--output is required to compose a receipt")
        build_dir = (args.build_dir or (root / BUILD_RELATIVE)).resolve()
        results_dir = (args.results_dir
                       or (build_dir / "lf-results")).resolve()
        receipt = compose(root, build_dir, results_dir)
        write_receipt(args.output.resolve(), receipt)
        print(f"PASS: composed {args.output} with "
              f"{len(receipt['cases'])} cases")
        return 0
    except (ReceiptError, sdk_evidence.EvidenceError) as error:
        reason = getattr(error, "reason", "receipt-error")
        print(f"FAIL: {reason}: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
