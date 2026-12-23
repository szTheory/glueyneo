#!/usr/bin/env python3
"""Fail-closed provenance and machine-readable evidence helpers for the SDK."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import platform
import re
import shutil
import struct
import subprocess
import sys
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
MANIFEST_PATH = Path("fixtures/diagnostic/manifest.json")
EVIDENCE_PATH = Path("evidence/sdk/verification.json")
UNITY_PIN = "b6763fbd9cedfacaa89e2ad9fd00d615a234e355"
UNITY_FILES = {
    "third_party/unity/src/unity.c": "a6cc4b143075a03317d72c760b5ed67a4a12eeda1242f575464ad23f34042275",
    "third_party/unity/src/unity.h": "b30ba4db1e0be1a1f6c862d359d73c91025a114977e41d3dad17103363804334",
    "third_party/unity/src/unity_internals.h": "35bffad23ebc533977291e7a848c646027513572268fbfa9bd03d5ec21ee818a",
    "third_party/unity/LICENSE.txt": "ec6cf55f05ba2aa538b9677b2481b9ac14a87c63594fce8a0677d4f71c583980",
}
YM2610_RUNTIME_SOURCE_FILES = (
    "src/chips/ym2610_candidate.cpp", "src/chips/ym2610_candidate.h",
    "third_party/ymfm/LICENSE", "third_party/ymfm/NOTICE.md",
    "third_party/ymfm/src/ymfm.h", "third_party/ymfm/src/ymfm_adpcm.cpp",
    "third_party/ymfm/src/ymfm_adpcm.h", "third_party/ymfm/src/ymfm_fm.h",
    "third_party/ymfm/src/ymfm_fm.ipp", "third_party/ymfm/src/ymfm_opn.cpp",
    "third_party/ymfm/src/ymfm_opn.h", "third_party/ymfm/src/ymfm_ssg.cpp",
    "third_party/ymfm/src/ymfm_ssg.h",
)
MVS_IMPORTER_SOURCE_FILES = tuple(sorted(set((
    "CMakeLists.txt", "cmake/GlueyneoBuildIdentity.cmake",
    "CMakePresets.json",
    "corpus/generated/mvs_set_catalog_v2.inc",
    "corpus/generated/mvs_set_tables_v1.inc",
    "docs/mvs-media.md",
    "src/host/mvs_archive.c",
    "src/host/mvs_archive.h",
    "src/host/mvs_set_catalog.c",
    "src/host/mvs_set_catalog.h",
    "src/host/mvs_set_catalog_file.c",
    "src/instance.c",
    "src/mvs/mvs_bus.c",
    "src/sdk_private.h",
    "tests/support/portable_stdio.h",
    "tests/mvs/qualification_failure_driver.c",
    "tests/mvs/test_mvs.c",
    "tests/mvs/test_mvs_qualification.py",
    "tools/verify_sdk.py",
    "tools/mvs/mvs_import.c",
    "tools/mvs/mvs_qualify.c",
    "tools/mvs/qualify_local_boot.py",
    "third_party/zlib/LICENSE",
    "third_party/zlib/adler32.c",
    "third_party/zlib/crc32.c",
    "third_party/zlib/crc32.h",
    "third_party/zlib/gzguts.h",
    "third_party/zlib/inffast.c",
    "third_party/zlib/inffast.h",
    "third_party/zlib/inffixed.h",
    "third_party/zlib/inflate.c",
    "third_party/zlib/inflate.h",
    "third_party/zlib/inftrees.c",
    "third_party/zlib/inftrees.h",
    "third_party/zlib/zconf.h",
    "third_party/zlib/zlib.h",
    "third_party/zlib/zutil.c",
    "third_party/zlib/zutil.h",
)) | set(YM2610_RUNTIME_SOURCE_FILES)))
FIXTURES = {
    "a": {
        "file": "build/sdk-debug/diagnostic-original-a.bin",
        "sha256": "495eb195089d0ee7e73f4090514980b47a5fd4a55869d9e7f46376bce1646948",
        "output_sha256": "e0cb8ba07f599ed85a8217d196f577e539cddbba86f2c930da0ed5f468a806bf",
        "values": (10, 0x1237, 1),
    },
    "b": {
        "file": "build/sdk-debug/diagnostic-original-b.bin",
        "sha256": "be1d769bc7c89530a5e09ac60f8cd89858454b0ae604dd0fe506dcd52b154855",
        "output_sha256": "b551afb0fd32171001a3155599f3ee51521a95b7994b4f94fdbb1861790c0cfb",
        "values": (16, 0x2348, 1),
    },
}
OUTCOMES = {"pass", "fail", "skipped", "unsupported", "unknown"}
MATRIX_SCHEMA_VERSION = 1
REQUIRED_MATRIX_LANES = (
    "linux-clang", "linux-gcc", "macos-appleclang", "windows-msvc",
    "linux-clang-sanitizer", "linux-clang-fuzz",
)
# Pull-request CI is Linux only; macOS and Windows run on the scheduled
# platform lane and must pass before a release, not on every pull request.
PULL_REQUEST_MATRIX_LANES = (
    "linux-clang", "linux-gcc", "linux-clang-sanitizer", "linux-clang-fuzz",
)
MATRIX_LANE_IDENTITY = {
    "linux-clang": ("Linux", {"Clang"}, {"x86_64", "AMD64"}),
    "linux-gcc": ("Linux", {"GNU"}, {"x86_64", "AMD64"}),
    "macos-appleclang": ("Darwin", {"AppleClang"}, {"arm64", "aarch64"}),
    "windows-msvc": ("Windows", {"MSVC"}, {"AMD64", "x86_64"}),
    "linux-clang-sanitizer": ("Linux", {"Clang"}, {"x86_64", "AMD64"}),
    "linux-clang-fuzz": ("Linux", {"Clang"}, {"x86_64", "AMD64"}),
}
IDENTITY_FIELDS = {
    "source_revision", "relevant_source_sha256", "working_tree_dirty",
    "owned_backend_sha256", "unity_pin", "unity_files", "fixture_manifest_sha256",
    "fixture_sha256", "expected_output_sha256", "runtime_artifacts",
    "compiler", "cmake", "generator", "sdk", "os", "architecture",
    "configuration", "build_flags", "host_class",
}

BASELINE_SCHEMA_VERSION = 1
BASELINE_WORKLOAD_ID = "diagnostic-original-a-172-cycles"
BASELINE_EXECUTION_RUNS_PER_SAMPLE = 32
BASELINE_INPUT_SHA256 = FIXTURES["a"]["sha256"]
BASELINE_OUTPUT_SHA256 = FIXTURES["a"]["output_sha256"]
BASELINE_EXPECTED_OUTPUT = {
    "arithmetic_result": 10,
    "initialized_result": 0x1237,
    "bss_result": 1,
    "ready": 1,
    "requested_cycles": 172,
    "elapsed_cycles": 172,
    "overshoot_cycles": 0,
    "instructions": 12,
    "terminal_pc": 0x12E,
    "stop_reason": 1,
}

RELEVANT_FILES = (
    "CMakeLists.txt", "CMakePresets.json", "cmake/GlueyneoConfig.cmake.in",
    "include/glueyneo/glueyneo.h", "src/instance.c", "src/sdk_private.h",
    "experiments/owned_cpu/cpu.c", "experiments/owned_cpu/cpu.h",
    "tests/sdk/guest_fixture.c", "tests/sdk/guest_fixture.h",
    "tests/sdk/test_sdk.c", "tests/sdk/test_support.h", "tests/sdk/controls.py",
    "tests/sdk/ORACLE.md", "tests/fuzz/sdk_mutation.c", "tests/fuzz/regressions.json",
    "tests/fuzz/minimize.py", "tests/consumers/CMakeLists.txt",
    "tests/consumers/check_package.py", "tests/consumers/header.cpp",
    "tests/consumers/sound_consumer.c", "tests/consumers/test_playable_install.py",
    "tests/fixture/public_guest.c", "tests/fixture/test_public_guest.c",
    "tests/fixture/public_sound_guest.c", "tests/fixture/test_public_sound_guest.c",
    "tests/support/portable_stdio.h",
    "tests/libretro/callback_harness.c",
    "tools/diagnostic/main.c", "tools/sdk_evidence.py", "tools/verify_sdk.py",
    "src/mvs/mvs_bus.c", "src/mvs/mvs_protocol.c",
    "src/chips/z80_candidate.c", "src/chips/z80_candidate.h",
    "third_party/chips/z80.h",
    "tests/tools/check_runtime_storage.py", "tests/tools/test_check_runtime_storage.py",
    "tests/tools/check_runtime_host.py", "tests/tools/test_check_runtime_host.py",
    "tests/chips/check_ym2610.py",
    "src/libretro/libretro_core.c", "tools/mvs/mvs_import.c",
    "tools/mvs/qualify_local_boot.py", "tools/mvs/mvs_qualify.c",
    "tools/mvs/make_corpus.py", "tools/mvs/qualify_runner.py",
    "tools/mvs/corpus_run.py",
    "tests/mvs/test_mvs.c", "tests/mvs/test_mvs_qualification.py",
    "tests/mvs/fuzz_import.c", "tests/libretro/retroarch_smoke.py",
    "tests/libretro/test_retroarch_smoke.py", "docs/mvs-media.md",
    "tools/mvs/frontend_replay.py", "tests/libretro/test_frontend_replay.py",
    "docs/audio-contract.md",
    "tools/workflow/ci_policy.py", "tests/workflow/test_ci_policy.py",
    "tests/sdk/test_matrix_evidence.py", ".github/workflows/ci.yml",
    "fixtures/diagnostic/manifest.json",
    "docs/evidence-schema.md", "docs/ownership-and-errors.md", "docs/testing.md",
    "README.md", "tools/sdk_baseline.py", "third_party/unity/src/unity.c", "third_party/unity/src/unity.h",
    "third_party/unity/src/unity_internals.h", "third_party/unity/LICENSE.txt",
    "third_party/unity/PROVENANCE.md",
)
EXAMPLE_SOURCE_FILES = (
    "CMakeLists.txt", "cmake/GlueyneoBuildIdentity.cmake",
    "docs/frontend-continuation.md", "docs/native-save.md", "docs/native-state.md",
    "docs/ownership-and-errors.md", "docs/public-content.md", "docs/releasing.md",
    "docs/sdk-examples.md", "docs/testing.md",
    "examples/continuation.c", "examples/diagnostic.c", "examples/persistence.c",
    "examples/persistence_host.c", "examples/persistence_host.h",
    "tests/consumers/CMakeLists.txt", "tests/consumers/check_package.py",
    "tests/consumers/test_check_package.py", "tests/consumers/test_continuation_install.py",
    "tests/consumers/test_example_docs.py", "tests/consumers/test_persistence_install.py",
    "tests/consumers/test_release_consumer.py",
    "tests/fixture/public_persistence_guest.c", "tests/fixture/public_save_guest.c",
    "tools/release_manifest.py",
    "tools/release_state.py", "tools/verify_sdk.py",
)
RELEVANT_FILES = tuple(sorted(set(RELEVANT_FILES) | set(MVS_IMPORTER_SOURCE_FILES)
                              | set(EXAMPLE_SOURCE_FILES)))

PRIVACY_PATTERNS = (
    re.compile(r"(?i)(?:^|[\s\"'=])/(?:Users|home|private/var|var/folders)/[^\s\"']+"),
    re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.IGNORECASE),
    re.compile(r"(?i)\b(?:serial|machine_id|hostname)\s*[:=]\s*[^\s,}]+"),
)


class EvidenceError(ValueError):
    """A stable, named rejection reason used by the mutation controls."""

    def __init__(self, reason: str, message: str):
        super().__init__(message)
        self.reason = reason


def _positive_finite(value: Any) -> bool:
    return (isinstance(value, (int, float)) and not isinstance(value, bool)
            and value > 0 and value < float("inf"))


def validate_matrix_report(report: Any, *,
                           required_lanes: tuple[str, ...] = REQUIRED_MATRIX_LANES) -> None:
    """Validate exact observed lane identities, outcomes and measured CI cost."""
    require(isinstance(report, dict), "matrix-malformed", "matrix report must be an object")
    require(report.get("schema_version") == MATRIX_SCHEMA_VERSION,
            "matrix-schema-version", "unsupported matrix schema version")
    revision = report.get("source_revision")
    require(isinstance(revision, str) and re.fullmatch(r"[0-9a-f]{40,64}", revision),
            "matrix-revision-missing", "matrix source revision must be a full hexadecimal object ID")
    lanes = report.get("lanes")
    require(isinstance(lanes, list), "matrix-lanes-missing", "matrix lanes must be an array")
    by_name = {}
    for row in lanes:
        require(isinstance(row, dict), "matrix-lane-malformed", "each lane must be an object")
        name = row.get("lane")
        require(name in required_lanes and name not in by_name,
                "matrix-lane-duplicate", "lane name is unknown or duplicated")
        by_name[name] = row
    require(set(by_name) == set(required_lanes),
            "matrix-missing-lane", "matrix must preserve every required platform and control lane")
    for name in required_lanes:
        row = by_name[name]
        outcome = row.get("outcome")
        require(outcome in OUTCOMES, "matrix-outcome-invalid", "lane outcome is outside the declared vocabulary")
        require(row.get("source_revision") == revision,
                "matrix-revision-mismatch", "lane source revision differs from aggregate source revision")
        compiler = row.get("compiler")
        sdk = row.get("sdk")
        build = row.get("build_identity")
        identity_values = [row.get("os_image"), row.get("architecture"), row.get("configuration"),
                           row.get("runner_id"), compiler.get("id") if isinstance(compiler, dict) else None,
                           compiler.get("version") if isinstance(compiler, dict) else None,
                           sdk.get("name") if isinstance(sdk, dict) else None,
                           sdk.get("version") if isinstance(sdk, dict) else None,
                           build.get("cmake") if isinstance(build, dict) else None,
                           build.get("generator") if isinstance(build, dict) else None,
                           build.get("fixture_sha256") if isinstance(build, dict) else None]
        require(all(isinstance(value, str) and value and value != "unknown" for value in identity_values),
                "matrix-identity-missing", "lane lacks a measured compiler, SDK, OS, build, fixture or runner identity")
        expected_os, expected_compilers, expected_arches = MATRIX_LANE_IDENTITY[name]
        require(row.get("os") == expected_os and compiler.get("id") in expected_compilers
                and row.get("architecture") in expected_arches,
                "matrix-lane-identity-mismatch", "observed OS, compiler or architecture does not match its exact lane")
        require(re.fullmatch(r"[0-9a-f]{64}", str(build.get("fixture_sha256", ""))) is not None,
                "matrix-identity-missing", "lane fixture identity must be a SHA-256 digest")
        assertions = row.get("assertions")
        require(isinstance(assertions, int) and not isinstance(assertions, bool) and assertions >= 0,
                "matrix-invalid-assertions", "lane assertion count must be a nonnegative integer")
        require(isinstance(row.get("working_tree_dirty"), bool),
                "matrix-identity-missing", "lane must record whether its source tree was dirty")
        if outcome == "pass":
            require(row["working_tree_dirty"] is False,
                    "matrix-dirty-source", "passing matrix lane must bind to a clean committed source tree")
            require(assertions > 0, "matrix-zero-assertions", "passing lane needs positive diagnostic and consumer assertions")
        else:
            require(isinstance(row.get("reason"), str) and row["reason"].strip(),
                    "matrix-reason-missing", "non-pass lane needs an explicit reason")
        require(_positive_finite(row.get("duration_seconds")),
                "matrix-invalid-duration", "lane duration must be a positive measured number of seconds")
        require(_positive_finite(row.get("runner_minutes")),
                "matrix-invalid-duration", "lane runner minutes must be positive and measured")
        require(_positive_finite(row.get("cold_build_seconds")),
                "matrix-invalid-duration", "lane cold build must have a measured positive duration")
    cost = report.get("cost")
    require(isinstance(cost, dict), "matrix-cost-missing", "matrix cost record is required")
    for field in ("cold_build_seconds", "critical_path_seconds", "runner_minutes"):
        require(_positive_finite(cost.get(field)), "matrix-invalid-duration", f"{field} must be positive and measured")
    durations = cost.get("job_durations_seconds")
    require(isinstance(durations, list) and len(durations) == len(required_lanes)
            and all(_positive_finite(value) for value in durations),
            "matrix-invalid-duration", "cost must retain one positive duration for every required lane")
    require(abs(cost["critical_path_seconds"] - max(durations)) < 0.001,
            "matrix-cost-mismatch", "critical path must equal the slowest measured required job")
    expected_minutes = sum(durations) / 60
    require(abs(cost["runner_minutes"] - expected_minutes) < 0.001,
            "matrix-cost-mismatch", "runner minutes must equal measured job durations")
    expected_outcome = ("fail" if any(row["outcome"] == "fail" for row in lanes) else
                        "pass" if all(row["outcome"] == "pass" for row in lanes) else "unknown")
    require(report.get("outcome") == expected_outcome,
            "matrix-outcome-mismatch", "aggregate outcome must preserve failed and untested lane outcomes")


def matrix_lane_from_environment(lane: str, verification: dict[str, Any],
                                 duration_seconds: float,
                                 root: Path = ROOT) -> dict[str, Any]:
    """Capture this runner's actual CMake/compiler and diagnostic identities."""
    require(lane in REQUIRED_MATRIX_LANES, "matrix-lane-unknown", "unknown matrix lane")
    identity = current_identity(root)
    aggregate = verification.get("aggregate", {})
    assertions = aggregate.get("assertion_count", 0)
    outcome = verification.get("outcome", "unknown")
    require(outcome in OUTCOMES, "matrix-outcome-invalid", "verification output has an invalid outcome")
    source_dirty = identity.get("working_tree_dirty", True)
    hosted_identity_available = (os.environ.get("GITHUB_ACTIONS") == "true"
                                 and bool(os.environ.get("GITHUB_RUN_ID"))
                                 and bool(os.environ.get("ImageOS"))
                                 and bool(os.environ.get("ImageVersion")))
    if source_dirty:
        outcome = "unknown"
    elif not hosted_identity_available:
        outcome = "unknown"
    cache = root / "build/sdk-debug/CMakeCache.txt"
    sdk_name = platform.system()
    sdk_version = identity.get("sdk", {}).get("version", "unknown")
    if sys.platform == "linux":
        sdk_name = "GNU/Linux userspace"
        libc, version = platform.libc_ver()
        sdk_version = f"{libc} {version}" if libc and version else "unknown"
    elif sys.platform == "win32":
        sdk_name = "Windows SDK"
        sdk_version = os.environ.get("WindowsSDKVersion", "").rstrip("\\/") or _cache_value(
            cache, "CMAKE_VS_WINDOWS_TARGET_PLATFORM_VERSION", "unknown")
    elif sys.platform == "darwin":
        sdk_name = "macOS SDK"
    image = os.environ.get("ImageOS")
    image_version = os.environ.get("ImageVersion")
    if image and image_version:
        os_image = f"{image}@{image_version}"
    else:
        os_image = f"local-{platform.system()}-{platform.release()}"
    runner_id = os.environ.get("GITHUB_RUNNER")
    run_id = os.environ.get("GITHUB_RUN_ID")
    if runner_id and run_id:
        runner_id = f"{runner_id}/{run_id}/{os.environ.get('GITHUB_RUN_ATTEMPT', '1')}"
    else:
        runner_id = f"local-{platform.system()}-{platform.machine()}"
    baseline = verification.get("lanes", {}).get("baseline", {})
    cold_samples = baseline.get("raw_samples", {}).get("cold_build_ns", [])
    cold_seconds = float(verification.get("cold_build_seconds", 0))
    if not cold_seconds and cold_samples:
        cold_seconds = float(sorted(cold_samples)[len(cold_samples) // 2]) / 1_000_000_000
    lane_record = {
        "lane": lane,
        "compiler": identity["compiler"],
        "sdk": {"name": sdk_name, "version": sdk_version},
        "os_image": os_image,
        "os": platform.system(),
        "architecture": identity["architecture"],
        "configuration": identity["configuration"],
        "source_revision": identity["source_revision"],
        "working_tree_dirty": source_dirty,
        "build_identity": {"cmake": identity["cmake"],
                           "generator": identity["generator"]["name"] + " " + identity["generator"]["version"],
                           "fixture_sha256": identity["fixture_manifest_sha256"],
                           "runtime_artifacts": identity["runtime_artifacts"]},
        "outcome": outcome,
        "assertions": assertions if outcome == "pass" else 0,
        "reason": None if outcome == "pass" else (
            "relevant source tree contains uncommitted changes; observations are not bound to the recorded commit"
            if source_dirty else "local execution did not identify a GitHub hosted runner image"
            if not hosted_identity_available else verification.get("reason", "lane did not pass")),
        "duration_seconds": duration_seconds,
        "cold_build_seconds": cold_seconds,
        "runner_id": runner_id,
        "runner_minutes": duration_seconds / 60,
    }
    if verification.get("suite") == "sanitizer":
        sanitizer = verification.get("lanes")
        require(isinstance(sanitizer, dict), "sanitizer-diagnostics-malformed",
                "sanitizer lane report must be an object")
        failures = sanitizer.get("failed", [])
        require(isinstance(failures, list) and len(failures) <= 2
                and all(isinstance(row, dict) for row in failures),
                "sanitizer-diagnostics-malformed",
                "sanitizer failures must be at most two lane records")
        diagnostics = []
        seen_lanes = set()
        fields = (
            "lane", "stage", "failure_diagnostic", "failed_tests", "attempted_tests",
            "passed_tests", "source_revision", "relevant_source_sha256", "runtime_log_sha256",
            "runtime_ctest_output_sha256", "runtime_ctest_output_bytes",
            "runtime_ctest_output_excerpt_truncated", "runtime_ctest_output_excerpt",
        )
        for failure in failures:
            failure_lane = failure.get("lane")
            require(isinstance(failure_lane, str)
                    and failure_lane in {"asan-ubsan", "tsan"}
                    and failure_lane not in seen_lanes,
                    "sanitizer-diagnostics-malformed", "sanitizer failure lane is invalid or duplicated")
            seen_lanes.add(failure_lane)
            stage = failure.get("stage")
            message = failure.get("failure_diagnostic")
            failed_tests = failure.get("failed_tests")
            attempted = failure.get("attempted_tests")
            passed = failure.get("passed_tests")
            revision = failure.get("source_revision")
            source_sha256 = failure.get("relevant_source_sha256")
            require(isinstance(stage, str)
                    and stage in {"configure", "build", "startup", "runtime", "unknown"}
                    and isinstance(message, str)
                    and isinstance(failed_tests, list)
                    and all(isinstance(name, str) and re.fullmatch(r"sdk_\w+", name)
                            for name in failed_tests)
                    and isinstance(attempted, int) and not isinstance(attempted, bool)
                    and isinstance(passed, int) and not isinstance(passed, bool)
                    and isinstance(revision, str) and re.fullmatch(r"[0-9a-f]{40}", revision)
                    and isinstance(source_sha256, str) and re.fullmatch(r"[0-9a-f]{64}", source_sha256),
                    "sanitizer-diagnostics-malformed", "sanitizer failure fields have invalid types or identities")
            maximum_tests = 13 if failure_lane == "asan-ubsan" else 3
            require(len(failed_tests) <= maximum_tests
                    and 0 <= passed <= attempted <= maximum_tests,
                    "sanitizer-diagnostics-malformed", "sanitizer failure counts exceed the lane inventory")
            for hash_field in ("runtime_log_sha256", "runtime_ctest_output_sha256"):
                digest = failure.get(hash_field)
                require(digest is None or (isinstance(digest, str)
                        and re.fullmatch(r"[0-9a-f]{64}", digest)),
                        "sanitizer-diagnostics-malformed", f"{hash_field} must be a SHA-256 digest")
            output_bytes = failure.get("runtime_ctest_output_bytes")
            excerpt_truncated = failure.get("runtime_ctest_output_excerpt_truncated")
            excerpt = failure.get("runtime_ctest_output_excerpt")
            require(output_bytes is None or (isinstance(output_bytes, int)
                    and not isinstance(output_bytes, bool) and 0 <= output_bytes <= 2**63 - 1),
                    "sanitizer-diagnostics-malformed", "CTest output byte count is invalid")
            require(excerpt_truncated is None or isinstance(excerpt_truncated, bool),
                    "sanitizer-diagnostics-malformed", "CTest excerpt truncation flag is invalid")
            require(excerpt is None or isinstance(excerpt, str),
                    "sanitizer-diagnostics-malformed", "CTest excerpt must be text")
            require(len(message.encode("utf-8", errors="replace")) <= 8_000,
                    "sanitizer-diagnostic-too-large", "sanitizer failure detail exceeds the public bound")
            require(excerpt is None or len(excerpt.encode("utf-8", errors="replace")) <= 16_000,
                    "sanitizer-diagnostic-too-large", "sanitizer CTest excerpt exceeds the public bound")
            diagnostic = {key: failure[key] for key in fields if key in failure}
            diagnostics.append(diagnostic)
        if diagnostics:
            lane_record["failure_diagnostics"] = diagnostics
    return lane_record


def build_matrix_report(lanes: list[dict[str, Any]], *,
                        required_lanes: tuple[str, ...] = REQUIRED_MATRIX_LANES) -> dict[str, Any]:
    """Aggregate per-job receipts without converting unknowns into support."""
    require(isinstance(lanes, list), "matrix-lanes-missing", "matrix lanes must be an array")
    require(all(isinstance(row, dict) for row in lanes), "matrix-lane-malformed",
            "each lane must be an object")
    rows = sorted(lanes, key=lambda row: row.get("lane", ""))
    durations = [row.get("duration_seconds") for row in rows]
    report = {
        "schema_version": MATRIX_SCHEMA_VERSION,
        "source_revision": rows[0].get("source_revision") if rows else "",
        "outcome": ("fail" if any(row.get("outcome") == "fail" for row in rows) else
                    "pass" if rows and all(row.get("outcome") == "pass" for row in rows) else "unknown"),
        "lanes": rows,
        "cost": {
            "cold_build_seconds": max((row.get("cold_build_seconds", 0) for row in rows), default=0),
            "critical_path_seconds": max(durations, default=0),
            "runner_minutes": sum((row.get("runner_minutes", 0) for row in rows), 0),
            "job_durations_seconds": durations,
            "runner_id": "per-lane runner identities in lane rows",
        },
    }
    validate_matrix_report(report, required_lanes=required_lanes)
    return report


def require(condition: bool, reason: str, message: str) -> None:
    if not condition:
        raise EvidenceError(reason, message)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    try:
        digest = hashlib.sha256()
        with path.open("rb") as stream:
            for block in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(block)
        return digest.hexdigest()
    except OSError as error:
        raise EvidenceError("missing-input", f"required evidence input is unavailable: {path.name}") from error


def canonical_bytes(value: Any) -> bytes:
    return (json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(",", ":")) + "\n").encode()


def _unique_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        require(key not in result, "duplicate-key", f"duplicate object key: {key}")
        result[key] = value
    return result


def load_canonical_json(data: bytes, *, label: str = "record") -> Any:
    try:
        value = json.loads(data.decode("utf-8"), object_pairs_hook=_unique_pairs)
    except EvidenceError:
        raise
    except (UnicodeError, json.JSONDecodeError) as error:
        raise EvidenceError("malformed-json", f"{label} is malformed or truncated JSON") from error
    require(data == canonical_bytes(value), "noncanonical-json", f"{label} is not canonical sorted JSON")
    return value


def _run(argv: list[str], *, timeout: int = 20, cwd: Path = ROOT) -> str:
    try:
        result = subprocess.run(argv, cwd=cwd, capture_output=True, text=True,
                                timeout=timeout, check=False)
    except (OSError, subprocess.TimeoutExpired) as error:
        raise EvidenceError("identity-unavailable", f"could not inspect required build identity: {argv[0]}") from error
    require(result.returncode == 0, "identity-unavailable", f"identity command failed: {Path(argv[0]).name}")
    return result.stdout.strip()


def _git(*args: str, cwd: Path = ROOT) -> str:
    return _run(["git", *args], cwd=cwd)


def _cache_value(cache: Path, name: str, fallback: str) -> str:
    if not cache.is_file():
        return fallback
    pattern = re.compile(rf"^{re.escape(name)}:[^=]*=(.*)$", re.MULTILINE)
    match = pattern.search(cache.read_text(encoding="utf-8", errors="replace"))
    return match.group(1).strip() if match else fallback


def _cmake_generated_value(build_dir: Path, name: str, fallback: str) -> str:
    generated = sorted((build_dir / "CMakeFiles").glob("*/CMakeCCompiler.cmake"))
    if not generated:
        return fallback
    text = generated[-1].read_text(encoding="utf-8", errors="replace")
    match = re.search(rf'^set\({re.escape(name)} "([^"]*)"\)$', text, re.MULTILINE)
    return match.group(1) if match else fallback


def relevant_source_rows(root: Path = ROOT,
                         paths: tuple[str, ...] | None = None) -> list[dict[str, Any]]:
    rows = []
    selected = sorted(RELEVANT_FILES if paths is None else paths)
    require(len(selected) == len(set(selected)), "identity-order",
            "identity paths must be unique")
    for relative in selected:
        path = root / relative
        require(path.is_file(), "missing-identity-row", f"required identity file is missing: {relative}")
        rows.append({"path": relative, "sha256": sha256_file(path), "bytes": path.stat().st_size})
    require(rows and [r["path"] for r in rows] == sorted({r["path"] for r in rows}),
            "identity-order", "identity paths must be unique and sorted")
    return rows


def mvs_importer_identity(root: Path = ROOT,
                          build_relative: str = "build/sdk-debug") -> dict[str, Any]:
    """Bind the configured MVS importer artifact to its complete source closure."""
    basename = "mvs_importer.exe" if sys.platform == "win32" else "mvs_importer"
    artifact = root / build_relative / basename
    require(artifact.is_file(), "missing-artifact",
            "MVS importer must be built before collecting evidence")
    rows = relevant_source_rows(root, MVS_IMPORTER_SOURCE_FILES)
    source_dirty = bool(_git("status", "--porcelain", "--untracked-files=all",
                             "--", *MVS_IMPORTER_SOURCE_FILES, cwd=root))
    return {
        "basename": basename,
        "sha256": sha256_file(artifact),
        "source_files": rows,
        "source_sha256": sha256_bytes(canonical_bytes(rows)),
        "working_tree_dirty": source_dirty,
    }


def public_source_identity(root: Path = ROOT,
                           build_relative: str = "build/sdk-debug") -> dict[str, Any]:
    rows = relevant_source_rows(root)
    relevant_digest = sha256_bytes(canonical_bytes(rows))
    dirty = bool(_git("status", "--porcelain", "--untracked-files=all", "--",
                      *RELEVANT_FILES, cwd=root))
    build_dir = root / build_relative
    cache = build_dir / "CMakeCache.txt"
    compiler_path = _cache_value(cache, "CMAKE_C_COMPILER", "unknown")
    compiler_id = _cmake_generated_value(build_dir, "CMAKE_C_COMPILER_ID", "unknown")
    compiler_version = _cmake_generated_value(build_dir, "CMAKE_C_COMPILER_VERSION", "unknown")
    cmake_version = _run(["cmake", "--version"]).splitlines()[0]
    generator = _cache_value(cache, "CMAKE_GENERATOR", "unknown")
    ninja = shutil.which("ninja")
    generator_version = _run([ninja, "--version"]) if ninja else "unknown"
    runtime_candidates = [build_dir / "libglueyneo.a",
                          build_dir / "libglueyneo_test.a",
                          build_dir / "libglueyneo.dylib",
                          build_dir / "libglueyneo.so",
                          build_dir / "glueyneo.lib",
                          build_dir / "glueyneo_test.lib",
                          build_dir / "glueyneo.dll"]
    runner = build_dir / ("glueyneo-diagnostic.exe" if sys.platform == "win32"
                          else "glueyneo-diagnostic")
    runtime = [p for p in runtime_candidates if p.is_file()]
    require(runtime and runner.is_file(), "missing-artifact", "SDK runtime and runner must be built before collecting evidence")
    manifest = root / MANIFEST_PATH
    require(manifest.is_file(), "manifest-missing", "diagnostic fixture manifest is missing")
    fixture_hashes = [FIXTURES[key]["sha256"] for key in ("a", "b")]
    configuration = _cache_value(cache, "CMAKE_BUILD_TYPE", "unknown")
    configuration_flags = _cache_value(cache, "CMAKE_C_FLAGS_" + configuration.upper(), "")
    return {
        "source_revision": _git("rev-parse", "HEAD", cwd=root),
        "relevant_source_sha256": relevant_digest,
        "working_tree_dirty": dirty,
        "relevant_source_files": rows,
        "owned_backend_sha256": sha256_file(root / "experiments/owned_cpu/cpu.c"),
        "unity_pin": UNITY_PIN,
        "unity_files": [{"path": p, "sha256": h} for p, h in sorted(UNITY_FILES.items())],
        "fixture_manifest_sha256": sha256_file(manifest),
        "fixture_sha256": sha256_bytes(canonical_bytes([{"scenario": key, "sha256": FIXTURES[key]["sha256"]} for key in ("a", "b")])),
        "expected_output_sha256": sha256_bytes(canonical_bytes([{"scenario": key, "sha256": FIXTURES[key]["output_sha256"]} for key in ("a", "b")])),
        "runtime_artifacts": sorted(
            [{"path": p.name, "sha256": sha256_file(p)} for p in runtime] +
            [{"path": runner.name, "sha256": sha256_file(runner)}],
            key=lambda row: row["path"]),
        "mvs_importer": mvs_importer_identity(root, build_relative),
        "compiler": {"path_basename": Path(compiler_path).name, "id": compiler_id, "version": compiler_version},
        "cmake": cmake_version,
        "generator": {"name": generator, "version": generator_version},
        "sdk": {"status": "measured", "version": _run(["xcrun", "--show-sdk-version"]) if sys.platform == "darwin" and shutil.which("xcrun") else "unknown"},
        "os": platform.system() + "-" + (platform.mac_ver()[0].split(".")[0] if sys.platform == "darwin" and platform.mac_ver()[0] else "unknown"),
        "architecture": platform.machine(),
        "configuration": configuration,
        "build_flags": {
            "c_flags": _cache_value(cache, "CMAKE_C_FLAGS", ""),
            "configuration_c_flags": configuration_flags,
            "shared_libraries": _cache_value(cache, "BUILD_SHARED_LIBS", "OFF"),
            "sdk_sanitizer": _cache_value(cache, "GLUEYNEO_SDK_SANITIZER", "NONE"),
        },
        "host_class": ("macOS-" + platform.machine()) if sys.platform == "darwin" else (platform.system() + "-" + platform.machine()),
    }


def scan_public_value(value: Any) -> None:
    if isinstance(value, dict):
        for key, child in value.items():
            scan_public_value(key)
            scan_public_value(child)
    elif isinstance(value, list):
        for child in value:
            scan_public_value(child)
    elif isinstance(value, str):
        for pattern in PRIVACY_PATTERNS:
            require(pattern.search(value) is None, "privacy-contamination", "public evidence contains a personal path or identifier")


def validate_mvs_importer_identity(importer: Any,
                                   relevant_rows: list[dict[str, Any]]) -> None:
    require(isinstance(importer, dict), "importer-identity-missing",
            "MVS importer identity must be an object")
    require(set(importer) == {"basename", "sha256", "source_files", "source_sha256",
                              "working_tree_dirty"},
            "importer-identity-malformed", "MVS importer identity fields are incomplete or unknown")
    require(importer.get("basename") in {"mvs_importer", "mvs_importer.exe"},
            "importer-identity-malformed", "MVS importer identity needs a platform executable basename")
    require(re.fullmatch(r"[0-9a-f]{64}", str(importer.get("sha256", ""))) is not None,
            "importer-identity-malformed", "MVS importer artifact digest is not SHA-256")
    require(isinstance(importer.get("working_tree_dirty"), bool),
            "importer-identity-malformed", "MVS importer dirty flag must be boolean")
    rows = importer.get("source_files")
    require(isinstance(rows, list) and rows,
            "importer-identity-order", "MVS importer source rows must be present and sorted")
    require(all(isinstance(row, dict) for row in rows), "importer-identity-malformed",
            "MVS importer source rows must be objects")
    require(rows == sorted(rows, key=lambda row: row.get("path", "")),
            "importer-identity-order", "MVS importer source rows must be present and sorted")
    paths = [row.get("path") for row in rows]
    require(len(paths) == len(set(paths)), "duplicate-identity-row",
            "MVS importer source inventory contains duplicate paths")
    require(paths == list(MVS_IMPORTER_SOURCE_FILES), "importer-identity-mismatch",
            "MVS importer source inventory differs from the complete pinned closure")
    require(all(isinstance(row.get("bytes"), int) and not isinstance(row.get("bytes"), bool)
                and row["bytes"] > 0
                and re.fullmatch(r"[0-9a-f]{64}", str(row.get("sha256", "")))
                for row in rows),
            "importer-identity-malformed", "MVS importer source rows need positive sizes and SHA-256 digests")
    require(sha256_bytes(canonical_bytes(rows)) == importer.get("source_sha256"),
            "importer-identity-mismatch", "MVS importer source digest does not match its file inventory")
    require(isinstance(relevant_rows, list), "identity-malformed",
            "relevant source identity rows must be an array")
    require(all(isinstance(row, dict) for row in relevant_rows), "identity-malformed",
            "relevant source identity rows must be objects")
    relevant_by_path = {row.get("path"): row for row in relevant_rows}
    require(all(relevant_by_path.get(row["path"]) == row for row in rows),
            "importer-identity-mismatch",
            "MVS importer proof differs from the global relevant-source inventory")


def validate_identity(identity: Any, expected: dict[str, Any] | None = None) -> None:
    require(isinstance(identity, dict), "identity-missing", "identity must be an object")
    missing = IDENTITY_FIELDS - identity.keys()
    require(not missing, "identity-missing", "identity fields missing: " + ",".join(sorted(missing)))
    require(bool(identity.get("source_revision")), "identity-missing", "source revision is empty")
    require(re.fullmatch(r"[0-9a-f]{64}", str(identity.get("relevant_source_sha256"))) is not None,
            "identity-malformed", "relevant-source digest is not SHA-256")
    require(isinstance(identity.get("working_tree_dirty"), bool), "identity-malformed", "dirty flag must be boolean")
    require(identity.get("unity_pin") == UNITY_PIN, "identity-mismatch", "Unity immutable pin differs")
    unity_files = identity.get("unity_files")
    require(isinstance(unity_files, list), "identity-order", "Unity identity rows must be present and sorted")
    require(all(isinstance(row, dict) for row in unity_files), "identity-malformed",
            "Unity identity rows must be objects")
    require(unity_files == sorted(unity_files, key=lambda r: r.get("path", "")),
            "identity-order", "Unity identity rows must be present and sorted")
    require({row.get("path"): row.get("sha256") for row in unity_files} == UNITY_FILES,
            "identity-mismatch", "Unity source or notice digest differs")
    rows = identity.get("relevant_source_files")
    require(isinstance(rows, list) and rows,
            "identity-order", "relevant source identity rows must be nonempty and sorted")
    require(all(isinstance(row, dict) for row in rows), "identity-malformed",
            "relevant source identity rows must be objects")
    require(rows == sorted(rows, key=lambda r: r.get("path", "")),
            "identity-order", "relevant source identity rows must be nonempty and sorted")
    paths = [row.get("path") for row in rows]
    require(len(paths) == len(set(paths)), "duplicate-identity-row", "relevant source identity contains duplicate paths")
    require(all(isinstance(row.get("bytes"), int) and row["bytes"] > 0 and re.fullmatch(r"[0-9a-f]{64}", str(row.get("sha256"))) for row in rows),
            "identity-malformed", "source identity rows need positive sizes and SHA-256 digests")
    require(sha256_bytes(canonical_bytes(rows)) == identity.get("relevant_source_sha256"),
            "identity-mismatch", "relevant-source digest does not match its canonical file inventory")
    if "mvs_importer" in identity:
        validate_mvs_importer_identity(identity["mvs_importer"], rows)
    for field in ("owned_backend_sha256", "fixture_manifest_sha256", "fixture_sha256", "expected_output_sha256"):
        require(re.fullmatch(r"[0-9a-f]{64}", str(identity.get(field, ""))) is not None,
                "identity-malformed", f"{field} is not SHA-256")
    artifacts = identity.get("runtime_artifacts")
    require(isinstance(artifacts, list) and artifacts,
            "identity-order", "runtime artifact rows must be nonempty and sorted")
    require(all(isinstance(row, dict) for row in artifacts), "identity-malformed",
            "runtime artifact rows must be objects")
    require(artifacts == sorted(artifacts, key=lambda r: r.get("path", "")),
            "identity-order", "runtime artifact rows must be nonempty and sorted")
    artifact_paths = [row.get("path") for row in artifacts]
    require(len(artifact_paths) == len(set(artifact_paths)), "duplicate-identity-row", "runtime artifact identity contains duplicate paths")
    require(all(isinstance(path, str) and path and Path(path).name == path and
                re.fullmatch(r"[0-9a-f]{64}", str(row.get("sha256", "")))
                for row, path in zip(artifacts, artifact_paths)),
            "identity-malformed", "runtime artifact rows require basename and digest")
    if expected is not None:
        require(identity == expected, "identity-mismatch", "record identity does not match current source/build/input identity")


def validate_case_record(record: Any, expected_identity: dict[str, Any] | None = None) -> None:
    require(isinstance(record, dict), "malformed-record", "evidence record must be an object")
    require(record.get("schema_version") == 1, "schema-version", "unsupported evidence schema version")
    status = record.get("outcome")
    require(status in OUTCOMES, "outcome-unknown", "outcome must be one of the five declared values")
    validate_identity(record.get("identity"), expected_identity)
    require(isinstance(record.get("command"), str) and record["command"].strip(), "missing-command", "record command is required")
    failures = record.get("failure_history", [])
    retained = record.get("retained_failures", [])
    require(isinstance(failures, list) and isinstance(retained, list), "malformed-record", "failure history must be arrays")
    require(not failures or len(retained) >= len(failures), "erased-failure", "a prior failed result was omitted from retained evidence")
    if status in {"skipped", "unsupported", "unknown"}:
        require(isinstance(record.get("reason"), str) and record["reason"].strip(), "missing-reason", "non-pass result needs an explicit reason")
    cases = record.get("cases")
    require(isinstance(cases, list), "malformed-record", "cases must be an array")
    if not cases:
        require(status != "pass", "zero-cases", "passing evidence needs at least one executed named case")
        require(record.get("case_count") == 0 and record.get("assertion_count") == 0,
                "count-mismatch", "empty non-pass result must have zero case/assertion counts")
        require(isinstance(record.get("reason"), str) and record["reason"].strip(),
                "missing-reason", "empty non-pass result needs an explicit reason")
        scan_public_value(record)
        return
    ids = [case.get("case_id") if isinstance(case, dict) else None for case in cases]
    require(all(isinstance(case_id, str) and case_id for case_id in ids), "malformed-record", "every case needs a stable case_id")
    require(len(ids) == len(set(ids)), "duplicate-case", "case IDs must be unique")
    require(ids == sorted(ids), "case-order", "case rows must be sorted by case_id")
    assertions = 0
    for case in cases:
        require(case.get("outcome") in OUTCOMES, "outcome-unknown", "case outcome must preserve the five-value vocabulary")
        count = case.get("assertions")
        require(isinstance(count, int) and count >= 0, "invalid-count", "case assertion count must be a nonnegative integer")
        if case["outcome"] == "pass":
            require(count > 0, "zero-assertions", "passing behavioral case needs positive assertion count")
            require("expected" in case and "observed" in case, "missing-observation", "passing case requires expected and observed values")
            require(case["expected"] == case["observed"], "outcome-mismatch", "passing case differs from expected observations")
        if case["outcome"] in {"skipped", "unsupported", "unknown"}:
            require(isinstance(case.get("reason"), str) and case["reason"].strip(), "missing-reason", "non-pass outcomes require a reason")
        assertions += count
    require(record.get("case_count") == len(cases), "count-mismatch", "case_count does not match executed named cases")
    require(record.get("assertion_count") == assertions,
            "count-mismatch", "assertion_count does not match named cases")
    if status == "pass":
        require(assertions > 0, "zero-assertions", "passing evidence needs positive executed assertions")
    require(status != "pass" or all(case["outcome"] == "pass" for case in cases),
            "outcome-mismatch", "record cannot pass while a named case is not passing")
    scan_public_value(record)


def _positive_integer(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value > 0


def _sample_summary(samples: list[int]) -> dict[str, int]:
    ordered = sorted(samples)
    minimum, maximum = ordered[0], ordered[-1]
    median = ordered[len(ordered) // 2]
    return {
        "median_ns": median,
        "minimum_ns": minimum,
        "maximum_ns": maximum,
        "range_ns": maximum - minimum,
        "spread_basis_points": ((maximum - minimum) * 10000) // median,
    }


def baseline_output_sha256(observed: dict[str, Any]) -> str:
    return sha256_bytes(struct.pack(
        ">IIIQQQQII", observed["arithmetic_result"],
        observed["initialized_result"], observed["bss_result"],
        observed["requested_cycles"], observed["elapsed_cycles"],
        observed["overshoot_cycles"], observed["instructions"],
        observed["terminal_pc"], observed["stop_reason"]))


def validate_baseline_record(record: Any,
                             expected_identity: dict[str, Any] | None = None) -> None:
    """Validate retained raw measurements against their exact fixed workload."""
    require(isinstance(record, dict), "malformed-baseline", "baseline must be an object")
    require(record.get("schema_version") == BASELINE_SCHEMA_VERSION,
            "schema-version", "unsupported baseline schema version")
    require(record.get("suite") == "baseline", "baseline-suite", "record is not the baseline suite")
    outcome = record.get("outcome")
    require(outcome in OUTCOMES, "outcome-unknown", "baseline outcome is outside the five-value vocabulary")
    if outcome != "pass":
        require(isinstance(record.get("reason"), str) and record["reason"].strip(),
                "missing-reason", "non-passing baseline needs an explicit reason")
    failures = record.get("failure_history", [])
    retained = record.get("retained_failures", [])
    require(isinstance(failures, list) and isinstance(retained, list),
            "malformed-baseline", "baseline failure history must be arrays")
    require(not failures or len(retained) >= len(failures), "erased-failure",
            "a previous baseline failure is missing from retained evidence")
    for failure in failures:
        require(isinstance(failure, dict) and failure.get("outcome") == "fail" and
                isinstance(failure.get("reason"), str) and failure["reason"].strip(),
                "malformed-baseline", "failure history entries need a named failure outcome")
    identity = record.get("identity")
    validate_identity(identity, expected_identity)
    require(identity.get("configuration") == "Release", "configuration-mismatch",
            "baseline identity must name the Release configuration")
    require(identity.get("build_flags", {}).get("sdk_sanitizer") == "NONE",
            "configuration-mismatch", "baseline must use the unsanitized Release runtime")

    workload = record.get("workload")
    require(isinstance(workload, dict), "workload-mismatch", "fixed workload identity is missing")
    require(workload.get("workload_id") == BASELINE_WORKLOAD_ID and
            workload.get("configuration") == "Release" and
            workload.get("input_sha256") == BASELINE_INPUT_SHA256 and
            workload.get("output_sha256") == BASELINE_OUTPUT_SHA256 and
            workload.get("expected_output") == BASELINE_EXPECTED_OUTPUT,
            "workload-mismatch", "baseline workload or expected output differs from the fixed original scenario")
    observed_output = workload.get("observed_output")
    require(observed_output == BASELINE_EXPECTED_OUTPUT and
            all(type(value) is int for value in observed_output.values()),
            "workload-mismatch", "measured run did not observe the exact fixed diagnostic output")
    observed_output_digest = baseline_output_sha256(observed_output)
    require(observed_output_digest == BASELINE_OUTPUT_SHA256 and
            workload.get("observed_output_sha256") == observed_output_digest,
            "workload-mismatch", "observed output digest differs from the explicit big-endian result tuple")
    require(workload.get("guest_cycles") == 172,
            "workload-mismatch", "baseline guest-cycle request differs from 172")

    protocol = record.get("protocol")
    require(isinstance(protocol, dict), "missing-raw-samples", "sampling protocol is missing")
    require(protocol.get("warmup_samples") == 3,
            "insufficient-samples", "baseline must perform exactly three warmups")
    raw = record.get("raw_samples")
    require(isinstance(raw, dict), "missing-raw-samples", "raw sample arrays are missing")
    samples_by_kind: dict[str, list[int]] = {}
    for kind in ("load_ns", "load_batch_ns", "execution_ns", "execution_batch_ns", "cold_build_ns"):
        samples = raw.get(kind)
        require(isinstance(samples, list), "missing-raw-samples", f"raw {kind} samples are missing")
        require(all(_positive_integer(sample) for sample in samples),
                "invalid-measurement", f"raw {kind} samples must be positive integer nanoseconds")
        samples_by_kind[kind] = samples
    load_samples = samples_by_kind["load_ns"]
    load_batches = samples_by_kind["load_batch_ns"]
    execution_samples = samples_by_kind["execution_ns"]
    execution_batches = samples_by_kind["execution_batch_ns"]
    cold_samples = samples_by_kind["cold_build_ns"]
    require(isinstance(protocol.get("retained_samples"), int) and
            not isinstance(protocol.get("retained_samples"), bool) and
            protocol["retained_samples"] >= 30 and len(load_samples) >= 30 and
            len(execution_samples) >= 30 and len(cold_samples) >= 3,
            "insufficient-samples", "at least thirty load/execution and three cold-build samples are required")
    require(protocol.get("cold_build_configuration") == {
        "build_type": "Release", "generator": "Ninja", "BUILD_TESTING": False,
        "GLUEYNEO_BUILD_TESTS": False, "GLUEYNEO_SDK_SANITIZER": "NONE",
        "GLUEYNEO_CPU_EXPERIMENT": False,
        "GLUEYNEO_OWNED_CPU_EXPERIMENT": False,
    }, "configuration-mismatch", "cold build configuration differs from the named protocol")
    require(protocol.get("load_runs_per_sample") == BASELINE_EXECUTION_RUNS_PER_SAMPLE and
            len(load_batches) == len(load_samples) and
            all(batch // BASELINE_EXECUTION_RUNS_PER_SAMPLE == average
                for batch, average in zip(load_batches, load_samples)),
            "summary-mismatch", "load averages must match 32-load raw batch intervals")
    require(protocol.get("execution_runs_per_sample") == BASELINE_EXECUTION_RUNS_PER_SAMPLE and
            len(execution_batches) == len(execution_samples) and
            all(batch // BASELINE_EXECUTION_RUNS_PER_SAMPLE == average
                for batch, average in zip(execution_batches, execution_samples)),
            "summary-mismatch", "execution averages must match 32-run raw batch intervals")
    require(len(load_samples) == len(execution_samples) and
            protocol.get("retained_samples") == len(load_samples),
            "insufficient-samples", "at least thirty paired load/execution samples are required")
    cold_ids = protocol.get("cold_build_ids")
    require(isinstance(cold_ids, list) and len(cold_ids) == len(cold_samples) and
            len(cold_samples) >= 3 and len(cold_ids) == len(set(cold_ids)) and
            all(isinstance(item, str) and item for item in cold_ids),
            "insufficient-samples", "at least three distinct cold-build directories are required")
    timer = record.get("timer")
    require(isinstance(timer, dict) and timer.get("clock") == "CLOCK_MONOTONIC" and
            _positive_integer(timer.get("resolution_ns")),
            "timer-resolution", "monotonic timer resolution must be measured and positive")

    summaries = record.get("summaries")
    require(isinstance(summaries, dict), "summary-mismatch", "uncertainty summaries are missing")
    for kind, samples in samples_by_kind.items():
        require(summaries.get(kind) == _sample_summary(samples),
                "summary-mismatch", f"{kind} summary does not match raw retained samples")

    discarded = record.get("discarded_samples")
    require(isinstance(discarded, list), "discarded-sample", "discarded sample inventory must be an array")
    for row in discarded:
        require(isinstance(row, dict) and isinstance(row.get("kind"), str) and
                _positive_integer(row.get("original_ns")) and
                isinstance(row.get("reason"), str) and row["reason"].strip(),
                "discarded-sample", "every discarded observation needs its value and explanation")
    require(outcome != "pass" or not discarded,
            "discarded-sample", "passing baseline may not discard any observation")

    memory = record.get("memory")
    require(isinstance(memory, dict), "memory-unsupported", "memory result must be explicit")
    memory_status = memory.get("status")
    require(memory_status in {"measured", "unsupported"}, "memory-unsupported",
            "memory status must be measured or unsupported")
    if memory_status == "unsupported":
        require(isinstance(memory.get("reason"), str) and memory["reason"].strip(),
                "memory-unsupported", "unsupported memory result needs a reason")
        require(outcome != "pass", "memory-unsupported", "unsupported owned-memory measurement cannot pass the required baseline")
    else:
        memory_samples = memory.get("samples")
        require(isinstance(memory_samples, list) and len(memory_samples) == len(load_samples),
                "memory-unsupported", "allocator memory counters must bind every retained workload sample")
        for row in memory_samples:
            require(isinstance(row, dict) and _positive_integer(row.get("allocations")) and
                    _positive_integer(row.get("bytes")) and _positive_integer(row.get("attempts")),
                    "invalid-measurement", "allocator count, bytes, and attempts must be positive")
        require(memory.get("allocator") == "gn_test_allocator" and
                memory.get("scope") == "successful first load plus exact diagnostic run" and
                memory.get("current_allocations") == memory_samples[-1]["allocations"] and
                memory.get("current_bytes") == memory_samples[-1]["bytes"] and
                memory.get("peak_allocations") == max(row["allocations"] for row in memory_samples) and
                memory.get("peak_bytes") == max(row["bytes"] for row in memory_samples),
                "summary-mismatch", "allocator current/peak summaries differ from measured counters")
    host_rss = record.get("host_rss")
    require(isinstance(host_rss, dict) and host_rss.get("status") in {"measured", "unsupported"},
            "memory-unsupported", "host RSS must be explicitly measured or unsupported")
    if host_rss.get("status") == "unsupported":
        require(isinstance(host_rss.get("reason"), str) and host_rss["reason"].strip(),
                "memory-unsupported", "unsupported host RSS needs a reason")

    measurement_tool = record.get("measurement_tool")
    require(isinstance(measurement_tool, dict) and
            all(re.fullmatch(r"[0-9a-f]{64}", str(measurement_tool.get(field, "")))
                for field in ("source_sha256", "binary_sha256")) and
            measurement_tool.get("compiler") == identity.get("compiler"),
            "identity-mismatch", "measurement helper identity/compiler is incomplete or mismatched")
    require(isinstance(record.get("command"), str) and record["command"].strip(),
            "missing-command", "baseline collection command is required")
    scan_public_value(record)


def validate_manifest_document(manifest: Any) -> None:
    require(isinstance(manifest, dict) and manifest.get("schema_version") == 1,
            "manifest-schema", "fixture manifest has unsupported shape/version")
    require(bool(manifest.get("manifest_id")), "manifest-empty", "fixture manifest identity is empty")
    rights = manifest.get("rights")
    require(isinstance(rights, dict) and rights.get("spdx") == "MIT" and
            rights.get("original_work") is True and rights.get("commercial_media_included") is False and
            rights.get("notice_file") == "LICENSE", "manifest-notice", "fixture rights/notice declaration is incomplete")
    require(manifest.get("firmware_required") is False, "manifest-firmware", "original diagnostic must explicitly require no firmware")
    generation = manifest.get("generation")
    require(isinstance(generation, dict) and all(generation.get(key) for key in
            ("recipe", "interface", "command", "configuration", "source_revision")),
            "manifest-empty", "fixture generation identity is incomplete")
    require(re.fullmatch(r"[0-9a-f]{40,64}", str(manifest.get("source_revision", ""))) is not None,
            "manifest-identity", "manifest source revision is malformed")
    oracle = manifest.get("oracle")
    require(isinstance(oracle, dict) and oracle.get("references"),
            "manifest-ancestry", "fixture oracle references are empty")
    require(oracle.get("primary_sources"), "manifest-ancestry", "fixture primary sources are empty")
    require(oracle.get("ancestry"), "manifest-ancestry", "fixture test-oracle ancestry is empty")
    sources = manifest.get("source_inputs")
    require(isinstance(sources, list) and sources,
            "manifest-empty", "fixture source inputs are empty or noncanonical")
    require(all(isinstance(row, dict) for row in sources), "manifest-identity",
            "fixture source rows must be objects")
    require(sources == sorted(sources, key=lambda row: row.get("path", "")),
            "manifest-empty", "fixture source inputs are empty or noncanonical")
    source_paths = [row.get("path") for row in sources]
    require(len(source_paths) == len(set(source_paths)), "manifest-identity", "manifest source identities are duplicated")
    require(set(source_paths) == {"tests/sdk/guest_fixture.c", "tests/sdk/guest_fixture.h", "tests/sdk/ORACLE.md"},
            "manifest-identity", "manifest does not bind the full original recipe, interface, and oracle")
    require(all(re.fullmatch(r"[0-9a-f]{64}", str(row.get("sha256", ""))) and
                isinstance(row.get("bytes"), int) and not isinstance(row.get("bytes"), bool) and
                row["bytes"] > 0 for row in sources),
            "manifest-identity", "manifest source rows need positive size and SHA-256")
    dependencies = manifest.get("dependencies")
    require(isinstance(dependencies, list), "manifest-dependency",
            "manifest dependencies must be an array")
    require(all(isinstance(row, dict) for row in dependencies), "manifest-dependency",
            "manifest dependency rows must be objects")
    require(len(dependencies) == 1, "manifest-dependency",
            "manifest must identify the pinned test-only dependency")
    dependency = dependencies[0]
    require(dependency.get("name") == "Unity" and dependency.get("revision") == UNITY_PIN and
            dependency.get("license") == "MIT", "manifest-dependency", "Unity manifest pin or notice is not immutable")
    unity_records = dependency.get("files")
    require(isinstance(unity_records, list), "manifest-order",
            "dependency source and notice rows must be sorted")
    require(all(isinstance(row, dict) for row in unity_records), "manifest-dependency",
            "dependency file rows must be objects")
    require(unity_records == sorted(unity_records, key=lambda row: row.get("path", "")),
            "manifest-order", "dependency source and notice rows must be sorted")
    unity_paths = [row.get("path") for row in unity_records]
    require(len(unity_paths) == len(set(unity_paths)), "manifest-dependency",
            "Unity dependency file inventory contains duplicate paths")
    require({row.get("path"): row.get("sha256") for row in unity_records} == UNITY_FILES,
            "manifest-dependency", "Unity source/license digest inventory is incomplete")
    fixtures = manifest.get("fixtures")
    require(isinstance(fixtures, list) and fixtures, "manifest-empty", "fixture manifest contains no generated outputs")
    require(all(isinstance(row, dict) for row in fixtures), "manifest-fixture",
            "fixture rows must be objects")
    require(len(fixtures) == 2 and [item.get("scenario") for item in fixtures] == ["a", "b"],
            "manifest-order", "fixture scenarios must include A then B in canonical order")
    for item in fixtures:
        key = item.get("scenario")
        spec = FIXTURES.get(key)
        require(spec is not None, "manifest-fixture", "unknown original fixture scenario")
        require(item.get("bytes") == 522 and item.get("sha256") == spec["sha256"] and
                item.get("layout") == "ROM[512] || RAM_INITIALIZATION[10]" and
                item.get("firmware_required") is False,
                "manifest-fixture", f"fixture {key} digest/length/layout differs from the original oracle")
        expected_values = [*spec["values"], 172, 172, 0, 12, 0x12e, 1]
        record = struct.pack(">IIIQQQQII", *expected_values)
        expected_output = item.get("expected_output")
        require(len(record) == 52 and sha256_bytes(record) == spec["output_sha256"] and
                isinstance(expected_output, dict) and expected_output.get("encoding") == ">IIIQQQQII" and
                expected_output.get("fields") == ["arithmetic:u32", "initialized:u32", "bss:u32", "requested_cycles:u64", "elapsed_cycles:u64", "overshoot_cycles:u64", "instructions:u64", "terminal_pc:u32", "stop_reason:u32"] and
                expected_output.get("bytes") == 52 and expected_output.get("sha256") == spec["output_sha256"] and
                expected_output.get("values") == expected_values,
                "manifest-output", f"fixture {key} explicit big-endian output tuple differs")
    scan_public_value(manifest)


def verify_manifest(root: Path = ROOT, *, check_artifacts: bool = True,
                    manifest_data: Any | None = None) -> dict[str, Any]:
    path = root / MANIFEST_PATH
    if manifest_data is None:
        require(path.is_file(), "manifest-missing", "fixture manifest is missing")
        manifest = load_canonical_json(path.read_bytes(), label="fixture manifest")
    else:
        manifest = manifest_data
    validate_manifest_document(manifest)
    sources = manifest["source_inputs"]
    fixtures = manifest["fixtures"]
    for row in sources:
        require((root / row["path"]).is_file() and sha256_file(root / row["path"]) == row["sha256"],
                "manifest-source-mismatch", f"manifest source identity mismatch: {row['path']}")
    for relative, expected in UNITY_FILES.items():
        require(sha256_file(root / relative) == expected, "manifest-dependency", f"Unity input changed: {relative}")
    for item in fixtures:
        key = item["scenario"]
        spec = FIXTURES.get(key)
        require(spec is not None, "manifest-fixture", "unknown original fixture scenario")
        require(item.get("bytes") == 522 and item.get("sha256") == spec["sha256"],
                "manifest-fixture", f"fixture {key} digest/length differs from the original oracle")
        if check_artifacts:
            artifact = root / spec["file"]
            require(artifact.is_file() and artifact.stat().st_size == 522 and
                    sha256_file(artifact) == spec["sha256"], "fixture-artifact-mismatch",
                    f"generated scenario {key} bytes do not match the manifest")
    scan_public_value(manifest)
    return manifest


def build_manifest(root: Path = ROOT, source_revision: str | None = None) -> dict[str, Any]:
    recipe = "tests/sdk/guest_fixture.c"
    interface = "tests/sdk/guest_fixture.h"
    sources = [{"path": relative, "sha256": sha256_file(root / relative), "bytes": (root / relative).stat().st_size}
               for relative in sorted((recipe, interface, "tests/sdk/ORACLE.md"))]
    fixtures = []
    for key in ("a", "b"):
        spec = FIXTURES[key]
        path = root / spec["file"]
        require(path.is_file() and path.stat().st_size == 522, "fixture-artifact-mismatch", f"generated fixture {key} is absent or has wrong length")
        digest = sha256_file(path)
        require(digest == spec["sha256"], "fixture-artifact-mismatch", f"generated fixture {key} differs from the independently recorded identity")
        output = struct.pack(">IIIQQQQII", *spec["values"], 172, 172, 0, 12, 0x12e, 1)
        fixtures.append({
            "scenario": key,
            "bytes": 522,
            "sha256": digest,
            "layout": "ROM[512] || RAM_INITIALIZATION[10]",
            "firmware_required": False,
            "expected_output": {"encoding": ">IIIQQQQII", "fields": ["arithmetic:u32", "initialized:u32", "bss:u32", "requested_cycles:u64", "elapsed_cycles:u64", "overshoot_cycles:u64", "instructions:u64", "terminal_pc:u32", "stop_reason:u32"], "bytes": len(output), "sha256": sha256_bytes(output), "values": [*spec["values"], 172, 172, 0, 12, 0x12e, 1]},
        })
    unity = [{"path": p, "sha256": h, "notice": p.endswith("LICENSE.txt")} for p, h in sorted(UNITY_FILES.items())]
    return {
        "schema_version": 1,
        "manifest_id": "glueyneo-original-diagnostic-sdk-v1",
        "rights": {"spdx": "MIT", "notice_file": "LICENSE", "original_work": True, "commercial_media_included": False},
        "firmware_required": False,
        "source_revision": source_revision or _git("rev-parse", "HEAD"),
        "source_inputs": sources,
        "generation": {"recipe": recipe, "interface": interface, "command": "glueyneo-diagnostic --write-fixture <build-local-path> [--scenario-b]", "output_not_committed": True, "configuration": "sdk-debug / Debug", "source_revision": source_revision or _git("rev-parse", "HEAD")},
        "fixtures": fixtures,
        "dependencies": [{"name": "Unity", "license": "MIT", "revision": UNITY_PIN, "source_url": "https://github.com/ThrowTheSwitch/Unity/tree/" + UNITY_PIN, "role": "test-only assertion library; absent from runtime exports", "files": unity}],
        "oracle": {
            "references": ["tests/sdk/ORACLE.md", ".planning/phases/01-cpu-acceptance-experiment/01-VERIFICATION.md"],
            "primary_sources": [
                {"title": "Motorola M68000 Family Programmer's Reference Manual", "edition_date": "1992", "url": "https://www.nxp.com/docs/en/reference-manual/M68000PRM.pdf", "claim": "instruction encodings and CPU-visible results"},
                {"title": "Motorola M68000 8-/16-/32-Bit Microprocessors User's Manual", "edition_date": "1993, ninth edition", "url": "https://www.nxp.com/docs/en/reference-manual/MC68000UM.pdf", "claim": "reset and selected instruction timing"},
            ],
            "ancestry": ["Original MIT C recipe", "manual-derived expected instruction effects and timing", "explicit big-endian result tuple", "runner output compared against fixed independent expectations"],
            "limits": ["manuals do not establish Neo Geo board behavior", "callback order is not physical bus evidence", "no original BIOS/game/hardware claim"],
        },
        "notices": {"project": "MIT; see LICENSE", "Unity": "MIT; see third_party/unity/LICENSE.txt and third_party/unity/PROVENANCE.md"},
    }


def write_manifest(root: Path = ROOT) -> dict[str, Any]:
    manifest = build_manifest(root)
    scan_public_value(manifest)
    path = root / MANIFEST_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(canonical_bytes(manifest))
    return manifest


def current_identity(root: Path = ROOT,
                     build_relative: str = "build/sdk-debug") -> dict[str, Any]:
    identity = public_source_identity(root, build_relative)
    manifest = verify_manifest(root)
    # Re-evaluate the manifest after verification and bind both lawful scenarios.
    validate_identity(identity)
    return identity


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--write-manifest", action="store_true")
    group.add_argument("--verify-manifest", action="store_true")
    args = parser.parse_args()
    try:
        value = write_manifest() if args.write_manifest else verify_manifest()
        print(json.dumps({"schema_version": 1, "outcome": "pass", "manifest_id": value.get("manifest_id"), "fixtures": len(value.get("fixtures", []))}, sort_keys=True))
    except EvidenceError as error:
        print(json.dumps({"schema_version": 1, "outcome": "fail", "reason": error.reason}, sort_keys=True), file=sys.stderr)
        raise SystemExit(1)
