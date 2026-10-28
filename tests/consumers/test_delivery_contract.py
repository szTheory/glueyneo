#!/usr/bin/env python3
"""Protected delivery evidence contract and fail-closed receipt checks."""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
WORKFLOW = ROOT / ".github/workflows/release.yml"
REPOSITORY = "szTheory/glueyneo"
PROFILES = ("linux-x86_64", "macos-arm64", "windows-x86_64")
ARCHIVES = {
    "glueyneo-source": "source",
    **{f"glueyneo-sdk-{profile}": profile for profile in PROFILES},
}
CASE_IDS = (
    "downloaded-assets",
    "offline-source-build",
    "guide-command-closure",
    "static-diagnostic",
    "static-c-consumer",
    "static-continuation",
    "static-portable-persistence",
    "static-host-persistence",
    "shared-diagnostic",
    "shared-c-consumer",
    "shared-continuation",
    "shared-portable-persistence",
    "shared-host-persistence",
)
SHA_RE = re.compile(r"^[0-9a-f]{40}$")
DIGEST_RE = re.compile(r"^[0-9a-f]{64}$")


class DeliveryContractError(ValueError):
    """A receipt or producer output does not prove the required delivery contract."""


def canonical_json(value: object) -> bytes:
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True) + "\n").encode()


def digest(value: object) -> str:
    return hashlib.sha256(canonical_json(value)).hexdigest()


def require(condition: bool, message: str) -> None:
    if not condition:
        raise DeliveryContractError(message)


def workflow_job(name: str) -> str:
    workflow = WORKFLOW.read_text(encoding="utf-8")
    match = re.search(rf"\n  {re.escape(name)}:\n", workflow)
    if match is None:
        raise DeliveryContractError(f"release workflow is missing job {name}")
    following = re.search(r"\n  [a-z][\w-]*:\n", workflow[match.end():])
    end = match.end() + following.start() if following else len(workflow)
    return workflow[match.end():end]


def _asset_rows(manifest: object, *, commit: str, version: str) -> list[dict[str, object]]:
    require(isinstance(manifest, dict), "release manifest is not an object")
    require(type(manifest.get("schema_version")) is int and manifest["schema_version"] == 1,
            "release manifest schema is unsupported")
    require(manifest.get("source_commit") == commit, "release manifest source differs from intended public commit")
    require(manifest.get("version") == version and manifest.get("tag") == f"v{version}",
            "release manifest tag/version differs from Release Please identity")
    rows = manifest.get("assets")
    require(isinstance(rows, list), "release manifest assets are missing")
    names: list[str] = []
    for row in rows:
        require(isinstance(row, dict), "release manifest asset row is malformed")
        name, size, sha = row.get("name"), row.get("size"), row.get("sha256")
        require(isinstance(name, str) and name and name not in names, "release manifest asset names are duplicate or malformed")
        require(type(size) is int and size > 0, "release manifest asset size is not positive")
        require(isinstance(sha, str) and DIGEST_RE.fullmatch(sha) is not None,
                "release manifest asset digest is malformed")
        names.append(name)
    expected = {
        f"glueyneo-source-{version}.tar.gz",
        *(f"glueyneo-sdk-{version}-{profile}.tar.gz" for profile in PROFILES),
    }
    require(set(names) == expected, "release manifest is missing or adds a required distributable")
    return rows


def _validate_consumer_result(result: object, *, commit: str, version: str,
                              profile: str, source_sha: str, sdk_sha: str) -> None:
    require(isinstance(result, dict), "consumer result is not an object")
    require(result.get("outcome") == "pass" and result.get("source_commit") == commit,
            "consumer result does not pass at the intended public source")
    require(result.get("version") == version and result.get("platform") == profile,
            "consumer result source version or named profile differs")
    require(result.get("downloaded_byte_verification") == "pass"
            and result.get("source_archive_sha256") == source_sha
            and result.get("sdk_archive_sha256") == sdk_sha,
            "consumer result is not bound to the exact downloaded source and SDK bytes")
    require(result.get("offline_source_rebuild") == "pass"
            and result.get("guide_command_closure") == "pass",
            "consumer result omits offline source or documented-command qualification")
    require(result.get("variants") == ["static", "shared"], "consumer result omits static/shared consumers")
    cases = result.get("cases")
    require(isinstance(cases, list), "consumer result case rows are missing")
    by_id: dict[str, object] = {}
    for row in cases:
        require(isinstance(row, dict) and isinstance(row.get("id"), str), "consumer case row is malformed")
        case_id = row["id"]
        require(case_id not in by_id, "consumer result duplicates a case row")
        by_id[case_id] = row
    require(set(by_id) == set(CASE_IDS), "consumer result case membership is incomplete or unexpected")
    for case_id in CASE_IDS:
        status = by_id[case_id].get("status")
        if case_id.endswith("host-persistence") and profile != "macos-arm64":
            require(status == "unsupported", "non-Darwin host persistence must remain explicitly unsupported")
        else:
            require(status == "pass", f"consumer case did not pass: {case_id}")
    toolchain = result.get("toolchain")
    require(isinstance(toolchain, dict) and isinstance(toolchain.get("cmake_version"), str)
            and toolchain.get("configuration") == "Release"
            and isinstance(toolchain.get("source_compiler_id"), str) and toolchain["source_compiler_id"]
            and isinstance(toolchain.get("source_compiler_version"), str) and toolchain["source_compiler_version"],
            "consumer toolchain/configuration evidence is missing")
    builds = toolchain.get("builds")
    require(isinstance(builds, list) and [row.get("linkage") for row in builds if isinstance(row, dict)] == ["static", "shared"],
            "consumer toolchain does not identify both linkage profiles")
    for row in builds:
        require(isinstance(row.get("compiler_id"), str) and row["compiler_id"]
                and isinstance(row.get("compiler_version"), str) and row["compiler_version"],
                "consumer toolchain compiler identity is incomplete")


def _validate_platform_evidence(item: object, *, source: dict[str, object], release: dict[str, object],
                                distribution: str, profile: str) -> None:
    require(isinstance(item, dict), "platform evidence is not an object")
    payload = {key: value for key, value in item.items() if key != "evidence_sha256"}
    require(item.get("evidence_sha256") == digest(payload), "platform evidence digest does not match its producer record")
    require(item.get("distribution") == distribution and item.get("platform") == profile,
            "platform evidence has the wrong distribution or profile")
    require(item.get("source_commit") == source["commit"] and item.get("version") == source["version"],
            "platform evidence is stale or uses a planning identity")
    require(item.get("workflow_commit") == source["workflow_commit"] == source["commit"],
            "platform evidence is not bound to the current workflow source commit")
    manifest = item.get("manifest")
    require(isinstance(manifest, dict) and manifest == release["manifest"],
            "platform evidence manifest differs from the published release manifest")
    require(item.get("manifest_sha256") == digest(manifest), "platform manifest producer digest is invalid")
    rows = _asset_rows(manifest, commit=str(source["commit"]), version=str(source["version"]))
    assets = item.get("downloaded_assets")
    require(isinstance(assets, list), "platform evidence omits its observed downloaded asset rows")
    expected = {row["name"]: row for row in rows}
    observed: dict[str, object] = {}
    for row in assets:
        require(isinstance(row, dict) and isinstance(row.get("name"), str), "downloaded asset evidence row is malformed")
        require(row["name"] not in observed, "downloaded asset evidence has duplicate rows")
        observed[row["name"]] = row
    require(set(observed) == set(expected), "downloaded bytes do not cover the exact manifest asset set")
    for name, expected_row in expected.items():
        require(observed[name] == expected_row, f"downloaded bytes differ from the staged manifest: {name}")
    source_name = f"glueyneo-source-{source['version']}.tar.gz"
    sdk_name = f"glueyneo-sdk-{source['version']}-{profile}.tar.gz"
    consumer = item.get("consumer_result")
    require(item.get("consumer_result_sha256") == digest(consumer), "consumer producer-output digest is invalid")
    _validate_consumer_result(consumer, commit=str(source["commit"]), version=str(source["version"]),
                              profile=profile, source_sha=str(expected[source_name]["sha256"]),
                              sdk_sha=str(expected[sdk_name]["sha256"]))
    run = item.get("run")
    require(isinstance(run, dict), "platform run identity is missing")
    run_id, attempt, job_id = run.get("run_id"), run.get("attempt"), run.get("job_id")
    require(type(run_id) is int and run_id > 0 and type(attempt) is int and attempt > 0
            and type(job_id) is int and job_id > 0, "platform run/job identity is invalid")
    base = f"https://github.com/{REPOSITORY}/actions/runs/{run_id}"
    require(run.get("repository") == REPOSITORY and run.get("run_url") == base
            and run.get("job_url") == f"{base}/job/{job_id}", "platform evidence URLs are not exact GitHub producer URLs")
    release_run = release.get("run")
    require(isinstance(release_run, dict) and run_id == release_run.get("run_id")
            and attempt == release_run.get("attempt"), "platform evidence belongs to a different workflow run")


def validate_receipt(receipt: object) -> dict[str, object]:
    require(isinstance(receipt, dict), "delivery receipt must be a JSON object")
    require(type(receipt.get("schema_version")) is int and receipt["schema_version"] == 1,
            "delivery receipt schema is unsupported")
    require(receipt.get("status") == "published", "receipt is not an actually published delivery")
    source = receipt.get("source")
    require(isinstance(source, dict), "public source identity is missing")
    commit, workflow_commit = source.get("commit"), source.get("workflow_commit")
    version, tag = source.get("version"), source.get("tag")
    require(isinstance(commit, str) and SHA_RE.fullmatch(commit) is not None,
            "source commit must be a full immutable public commit")
    require(workflow_commit == commit, "workflow revision differs from the intended public source commit")
    require(isinstance(version, str) and re.fullmatch(r"\d+\.\d+\.\d+", version)
            and tag == f"v{version}", "source version must come from Release Please tag identity")
    require(source.get("repository") == REPOSITORY and source.get("public_ref") == "refs/heads/main",
            "receipt does not identify the public protected source")
    state_head = source.get("planning_state_head")
    require(isinstance(state_head, str) and SHA_RE.fullmatch(state_head) is not None and state_head != commit,
            "mutable planning state head cannot substitute for public source commit")
    require(source.get("private_history_included") is False,
            "private development history must be excluded from the public source")
    refs = source.get("publication_refs")
    require(refs == ["refs/heads/main", f"refs/tags/{tag}"], "public source ref set is not the intended sanitized release set")
    history = source.get("history_scan")
    require(isinstance(history, dict) and history.get("status") == "pass"
            and history.get("revision") == commit and history.get("selected_ref") == "refs/heads/main"
            and history.get("private_refs_included") is False,
            "history scan is not bound to the exact sanitized public refs")
    report = source.get("public_content_report")
    report_sha = digest(report)
    require(source.get("public_content_report_sha256") == report_sha,
            "public-content producer report digest is invalid")
    require(isinstance(report, dict) and report.get("schema") == 1 and report.get("outcome") == "pass"
            and report.get("findings") == [] and report.get("detector_negative_only") is True,
            "public-content producer report is failed or malformed")
    coverage = report.get("coverage")
    counts = report.get("counts")
    rights_report = report.get("rights")
    require(isinstance(coverage, dict) and coverage.get("history_mode") == "selected revision"
            and coverage.get("history_revision") == commit,
            "public-content history report does not scan the exact selected revision")
    require(isinstance(counts, dict) and isinstance(counts.get("history"), dict)
            and isinstance(counts.get("source"), dict) and isinstance(counts.get("logs"), dict)
            and isinstance(rights_report, dict), "public-content report omitted scan denominators")
    require(history.get("report_sha256") == report_sha
            and history.get("files_scanned") == counts["history"].get("files")
            and history.get("bytes_scanned") == counts["history"].get("bytes"),
            "history scan counts differ from the actual public-content producer report")
    for field in ("files_scanned", "bytes_scanned"):
        require(type(history.get(field)) is int and history[field] > 0, f"history scan omitted positive {field}")
    rights = source.get("rights_scan")
    require(isinstance(rights, dict) and rights.get("status") == "pass" and rights.get("revision") == commit,
            "rights scan is not bound to the exact public source")
    for field in ("candidate_count", "rights_rows", "archive_count", "log_count", "source_file_count", "source_bytes"):
        require(type(rights.get(field)) is int and rights[field] > 0, f"rights/content evidence omitted positive {field}")
    require(rights.get("candidate_count") == rights.get("rights_rows"), "rights inventory is not complete")
    require(rights.get("report_sha256") == report_sha
            and rights.get("candidate_count") == rights_report.get("files")
            and rights.get("archive_count") == coverage.get("archives_supplied")
            and rights.get("log_count") == coverage.get("logs_supplied")
            and rights.get("source_file_count") == counts["source"].get("files")
            and rights.get("source_bytes") == counts["source"].get("bytes"),
            "rights/content denominators differ from the actual producer report")
    require(type(rights_report.get("files")) is int and rights_report["files"] > 0
            and isinstance(rights_report.get("inventory_sha256"), str)
            and DIGEST_RE.fullmatch(rights_report["inventory_sha256"]) is not None,
            "rights inventory report is incomplete")
    source_sha = source.get("source_archive_sha256")
    require(isinstance(source_sha, str) and DIGEST_RE.fullmatch(source_sha) is not None,
            "public source archive digest is missing")
    mapping = source.get("local_source_mapping_sha256")
    require(isinstance(mapping, str) and DIGEST_RE.fullmatch(mapping) is not None,
            "local-to-sanitized source correspondence is not recorded")
    require(source.get("source_tree_clean") is True, "sanitized public source tree was not clean")

    release = receipt.get("release")
    require(isinstance(release, dict) and release.get("status") == "published"
            and release.get("tag") == tag and release.get("version") == version
            and release.get("source_commit") == commit, "published release identity differs from source")
    require(release.get("url") == f"https://github.com/{REPOSITORY}/releases/tag/{tag}",
            "published release URL does not name the exact public tag")
    release_run = release.get("run")
    require(isinstance(release_run, dict) and type(release_run.get("run_id")) is int
            and release_run["run_id"] > 0 and type(release_run.get("attempt")) is int
            and release_run["attempt"] > 0, "release workflow run identity is missing")
    run_url = f"https://github.com/{REPOSITORY}/actions/runs/{release_run['run_id']}"
    require(release_run.get("repository") == REPOSITORY and release_run.get("run_url") == run_url
            and isinstance(release_run.get("publish_job_url"), str)
            and release_run["publish_job_url"].startswith(run_url + "/job/"),
            "release workflow or publisher job URL is invalid")
    manifest = release.get("manifest")
    rows = _asset_rows(manifest, commit=commit, version=version)
    require(release.get("manifest_sha256") == digest(manifest), "published manifest digest is invalid")
    require(release.get("anonymous_download") is True, "final anonymous release download was not verified")
    require(release.get("published_at") and isinstance(release.get("published_at"), str),
            "published timestamp is missing")

    correspondence = receipt.get("local_publication")
    require(isinstance(correspondence, dict) and correspondence.get("status") == "pass"
            and correspondence.get("source_commit") == commit and correspondence.get("clean_checkout") is True
            and correspondence.get("private_refs_pushed") is False,
            "isolated sanitized-public source correspondence is incomplete")
    require(type(correspondence.get("path_count")) is int and correspondence["path_count"] > 0
            and correspondence.get("mapping_sha256") == mapping,
            "local/public source mapping does not have a positive exact path denominator")

    gates = receipt.get("gates")
    require(isinstance(gates, dict), "current-head release gates are missing")
    review = gates.get("independent_review")
    require(isinstance(review, dict) and review.get("review_type") == "gsd-code-review"
            and review.get("sha") == commit and review.get("outcome") == "pass",
            "independent review is not bound to the exact public commit")
    require(isinstance(review.get("url"), str) and review["url"].startswith("https://github.com/"),
            "independent review URL is missing")
    require(isinstance(review.get("report_sha256"), str) and DIGEST_RE.fullmatch(review["report_sha256"]) is not None,
            "independent review report digest is missing")
    findings = review.get("findings")
    require(isinstance(findings, list) and all(isinstance(item, dict)
            and item.get("status") in {"resolved", "dispositioned"} for item in findings),
            "independent review contains an unresolved finding")
    checks = gates.get("required_checks")
    require(isinstance(checks, dict) and checks.get("sha") == commit and checks.get("outcome") == "pass"
            and checks.get("strict_current_head") is True,
            "required checks are not current and strict for the published source")
    require(type(checks.get("lane_count")) is int and checks["lane_count"] > 0
            and type(checks.get("assertion_count")) is int and checks["assertion_count"] > 0,
            "required-check producer counts must be positive")
    require(isinstance(checks.get("run_url"), str) and checks["run_url"].startswith("https://github.com/")
            and isinstance(checks.get("job_url"), str) and checks["job_url"].startswith(checks["run_url"] + "/job/"),
            "required-check run/job URLs are missing")
    require(gates.get("source_event") == "push-main", "a pull-request event cannot stand in for protected release source")
    require(gates.get("live_fork_trial") == "not-claimed",
            "an owner pull request cannot be represented as a live first-time-fork trial")

    evidence = receipt.get("platform_evidence")
    require(isinstance(evidence, list), "actual platform producer outputs are missing")
    expected_pairs = {(distribution, profile) for distribution in ("staged", "published") for profile in PROFILES}
    seen: set[tuple[str, str]] = set()
    for item in evidence:
        require(isinstance(item, dict), "platform producer output is malformed")
        key = (item.get("distribution"), item.get("platform"))
        require(key not in seen, "platform producer output is duplicated")
        _validate_platform_evidence(item, source=source, release=release,
                                    distribution=str(key[0]), profile=str(key[1]))
        seen.add(key)
    require(seen == expected_pairs, "actual staged and anonymous-published consumers are incomplete")
    require(next(row for row in rows if row["name"] == f"glueyneo-source-{version}.tar.gz")["sha256"] == source_sha,
            "rights source archive digest differs from release bytes")
    return {"status": "pass", "source_commit": commit, "version": version,
            "platform_rows": len(evidence), "case_rows": len(evidence) * len(CASE_IDS)}


def _find_current_job(profile: str) -> dict[str, object]:
    env = os.environ
    repository = env.get("GITHUB_REPOSITORY", "")
    run_id = env.get("GITHUB_RUN_ID", "")
    attempt = env.get("GITHUB_RUN_ATTEMPT", "")
    job_key = env.get("GITHUB_JOB", "")
    require(repository == REPOSITORY and run_id.isdigit() and attempt.isdigit() and job_key,
            "GitHub run/job identity is unavailable")
    api = env.get("GITHUB_API_URL", "https://api.github.com").rstrip("/")
    endpoint = f"{api}/repos/{repository}/actions/runs/{run_id}/attempts/{attempt}/jobs?per_page=100"
    result = subprocess.run(["gh", "api", endpoint], capture_output=True, text=True, check=False, timeout=30)
    require(result.returncode == 0, "read-only GitHub job metadata query failed")
    try:
        payload = json.loads(result.stdout)
    except json.JSONDecodeError as error:
        raise DeliveryContractError("GitHub job metadata response is malformed") from error
    jobs = payload.get("jobs") if isinstance(payload, dict) else None
    require(isinstance(jobs, list), "GitHub job metadata omitted jobs")
    matches = [job for job in jobs if isinstance(job, dict)
               and str(job.get("name", "")).startswith(job_key + " (")
               and profile in str(job.get("name", ""))]
    require(len(matches) == 1, "current named platform job is missing or ambiguous")
    job = matches[0]
    require(type(job.get("id")) is int and job["id"] > 0 and job.get("status") in {"in_progress", "completed"},
            "current GitHub job is not an identified running/completed producer")
    run_url = f"{env.get('GITHUB_SERVER_URL', 'https://github.com').rstrip('/')}/{repository}/actions/runs/{run_id}"
    require(job.get("html_url") == f"{run_url}/job/{job['id']}", "GitHub job URL does not match its producer ID")
    return {"repository": repository, "run_id": int(run_id), "attempt": int(attempt),
            "run_url": run_url,
            "job_id": job["id"], "job_url": job.get("html_url"), "job_name": job["name"]}


def create_platform_evidence(*, directory: Path, manifest_path: Path, consumer_path: Path,
                             profile: str, distribution: str) -> dict[str, object]:
    require(profile in PROFILES and distribution in {"staged", "published"},
            "platform evidence profile or distribution is unsupported")
    try:
        import release_state
        identity = release_state.validate_downloaded_assets(directory, manifest_path)
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        consumer = json.loads(consumer_path.read_text(encoding="utf-8"))
        downloaded_manifest = json.loads((directory / "release-manifest.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError, ValueError) as error:
        raise DeliveryContractError(f"producer inputs are unreadable or invalid: {error}") from error
    commit, version = identity.get("source_commit"), identity.get("version")
    workflow_commit = os.environ.get("RELEASE_WORKFLOW_COMMIT", "")
    require(isinstance(commit, str) and SHA_RE.fullmatch(commit) is not None
            and SHA_RE.fullmatch(workflow_commit) is not None,
            "selected Release Please source or workflow revision is not a full commit identity")
    rows = _asset_rows(manifest, commit=str(commit), version=str(version))
    require(downloaded_manifest == manifest, "downloaded release manifest differs from trusted staged producer manifest")
    downloaded_assets: list[dict[str, object]] = []
    for row in rows:
        path = directory / str(row["name"])
        data = path.read_bytes()
        observed = {"name": row["name"], "size": len(data), "sha256": hashlib.sha256(data).hexdigest()}
        require(observed == row, f"downloaded asset bytes differ from producer manifest: {row['name']}")
        downloaded_assets.append(observed)
    source_name = f"glueyneo-source-{version}.tar.gz"
    sdk_name = f"glueyneo-sdk-{version}-{profile}.tar.gz"
    _validate_consumer_result(consumer, commit=str(commit), version=str(version), profile=profile,
                              source_sha=str(next(row["sha256"] for row in rows if row["name"] == source_name)),
                              sdk_sha=str(next(row["sha256"] for row in rows if row["name"] == sdk_name)))
    evidence: dict[str, object] = {
        "distribution": distribution,
        "platform": profile,
        "source_commit": commit,
        "workflow_commit": workflow_commit,
        "version": version,
        "manifest": manifest,
        "manifest_sha256": digest(manifest),
        "downloaded_assets": downloaded_assets,
        "consumer_result": consumer,
        "consumer_result_sha256": digest(consumer),
        "run": _find_current_job(profile),
    }
    evidence["evidence_sha256"] = digest(evidence)
    return evidence


def _valid_platform_result() -> dict[str, object]:
    cases = [{"id": case_id, "status": "unsupported" if case_id.endswith("host-persistence") else "pass"}
             for case_id in CASE_IDS]
    return {"outcome": "pass", "source_commit": "a" * 40, "version": "1.2.3",
            "platform": "linux-x86_64", "variants": ["static", "shared"],
            "downloaded_byte_verification": "pass", "source_archive_sha256": "1" * 64,
            "sdk_archive_sha256": "2" * 64, "offline_source_rebuild": "pass",
            "guide_command_closure": "pass", "cases": cases,
            "toolchain": {"cmake_version": "3.30.0", "configuration": "Release",
                          "source_compiler_id": "Clang", "source_compiler_version": "19.1",
                          "builds": [{"linkage": "static", "compiler_id": "Clang", "compiler_version": "19.1"},
                                     {"linkage": "shared", "compiler_id": "Clang", "compiler_version": "19.1"}]}}


def _valid_manifest() -> dict[str, object]:
    names = ["glueyneo-source-1.2.3.tar.gz",
             *(f"glueyneo-sdk-1.2.3-{profile}.tar.gz" for profile in PROFILES)]
    return {"schema_version": 1, "tag": "v1.2.3", "source_commit": "a" * 40,
            "version": "1.2.3", "assets": [{"name": name, "size": 12, "sha256": hashlib.sha256(name.encode()).hexdigest()}
                                               for name in names]}


def _valid_evidence(profile: str, distribution: str) -> dict[str, object]:
    manifest = _valid_manifest()
    rows = manifest["assets"]
    source_sha = next(row["sha256"] for row in rows if row["name"].startswith("glueyneo-source-"))
    sdk_sha = next(row["sha256"] for row in rows if f"-{profile}.tar.gz" in row["name"])
    consumer = _valid_platform_result()
    consumer.update(platform=profile, source_archive_sha256=source_sha, sdk_archive_sha256=sdk_sha)
    if profile == "macos-arm64":
        for row in consumer["cases"]:
            if row["id"].endswith("host-persistence"):
                row["status"] = "pass"
    base = {"distribution": distribution, "platform": profile, "source_commit": "a" * 40,
            "workflow_commit": "a" * 40, "version": "1.2.3", "manifest": manifest,
            "manifest_sha256": digest(manifest),
            "downloaded_assets": copy.deepcopy(rows), "consumer_result": consumer,
            "consumer_result_sha256": digest(consumer),
            "run": {"repository": REPOSITORY, "run_id": 123, "attempt": 1,
                    "run_url": f"https://github.com/{REPOSITORY}/actions/runs/123",
                    "job_id": 987, "job_url": f"https://github.com/{REPOSITORY}/actions/runs/123/job/987"}}
    base["evidence_sha256"] = digest(base)
    return base


def _valid_receipt() -> dict[str, object]:
    manifest = _valid_manifest()
    source_sha = manifest["assets"][0]["sha256"]
    refs = ["refs/heads/main", "refs/tags/v1.2.3"]
    run = {"repository": REPOSITORY, "run_id": 123, "attempt": 1,
           "run_url": f"https://github.com/{REPOSITORY}/actions/runs/123",
           "publish_job_url": f"https://github.com/{REPOSITORY}/actions/runs/123/job/987"}
    receipt = {
        "schema_version": 1, "status": "published",
        "source": {"repository": REPOSITORY, "commit": "a" * 40, "workflow_commit": "a" * 40,
                   "planning_state_head": "b" * 40, "version": "1.2.3", "tag": "v1.2.3",
                   "public_ref": "refs/heads/main", "publication_refs": refs, "private_history_included": False,
                   "source_tree_clean": True, "source_archive_sha256": source_sha,
                   "local_source_mapping_sha256": "3" * 64,
                   "public_content_report": {"schema": 1, "outcome": "pass", "findings": [],
                                             "detector_negative_only": True,
                                             "rights": {"files": 120, "bytes": 9000,
                                                        "inventory_sha256": "7" * 64},
                                             "coverage": {"history_mode": "selected revision",
                                                          "history_revision": "a" * 40,
                                                          "archives_supplied": 4, "logs_supplied": 2},
                                             "counts": {"source": {"files": 250, "bytes": 900000},
                                                        "history": {"files": 200, "bytes": 3000},
                                                        "logs": {"files": 2, "bytes": 1000},
                                                        "archives": {"files": 400, "bytes": 50000}}},
                   "public_content_report_sha256": "",
                   "history_scan": {"status": "pass", "revision": "a" * 40,
                                    "selected_ref": "refs/heads/main", "private_refs_included": False,
                                    "files_scanned": 200, "bytes_scanned": 3000, "report_sha256": ""},
                   "rights_scan": {"status": "pass", "revision": "a" * 40, "candidate_count": 120,
                                   "rights_rows": 120, "archive_count": 4, "log_count": 2,
                                   "source_file_count": 250, "source_bytes": 900000, "report_sha256": ""}},
        "release": {"status": "published", "tag": "v1.2.3", "version": "1.2.3",
                    "source_commit": "a" * 40, "url": f"https://github.com/{REPOSITORY}/releases/tag/v1.2.3",
                    "published_at": "2026-10-28T12:00:00Z", "run": run, "manifest": manifest,
                    "manifest_sha256": digest(manifest), "anonymous_download": True},
        "local_publication": {"status": "pass", "source_commit": "a" * 40, "clean_checkout": True,
                              "private_refs_pushed": False, "path_count": 200,
                              "mapping_sha256": "3" * 64},
        "gates": {"independent_review": {"review_type": "gsd-code-review", "sha": "a" * 40,
                                          "outcome": "pass", "url": "https://github.com/szTheory/glueyneo/pull/10",
                                          "report_sha256": "6" * 64, "findings": []},
                  "required_checks": {"sha": "a" * 40, "outcome": "pass", "strict_current_head": True,
                                      "lane_count": 3, "assertion_count": 1000,
                                      "run_url": f"https://github.com/{REPOSITORY}/actions/runs/124",
                                      "job_url": f"https://github.com/{REPOSITORY}/actions/runs/124/job/988"},
                  "source_event": "push-main", "live_fork_trial": "not-claimed"},
        "platform_evidence": [_valid_evidence(profile, distribution)
                              for distribution in ("staged", "published") for profile in PROFILES],
    }
    return _seal_receipt_reports(receipt)


def _seal_receipt_reports(receipt: dict[str, object]) -> dict[str, object]:
    source = receipt["source"]
    report = source["public_content_report"]
    report_sha = digest(report)
    source["public_content_report_sha256"] = report_sha
    source["history_scan"]["report_sha256"] = report_sha
    source["rights_scan"]["report_sha256"] = report_sha
    return receipt


class DeliveryReceiptTests(unittest.TestCase):
    def test_valid_source_bound_delivery_receipt_passes(self) -> None:
        self.assertEqual(validate_receipt(_valid_receipt())["status"], "pass")

    def test_stale_source_and_state_head_substitution_are_rejected(self) -> None:
        receipt = _valid_receipt()
        receipt["platform_evidence"][0]["source_commit"] = "c" * 40
        receipt["platform_evidence"][0]["evidence_sha256"] = digest({k: v for k, v in receipt["platform_evidence"][0].items() if k != "evidence_sha256"})
        with self.assertRaisesRegex(DeliveryContractError, "stale"):
            validate_receipt(receipt)
        receipt = _valid_receipt()
        receipt["source"]["commit"] = receipt["source"]["planning_state_head"]
        receipt["source"]["workflow_commit"] = receipt["source"]["commit"]
        with self.assertRaisesRegex(DeliveryContractError, "planning state"):
            validate_receipt(receipt)

    def test_private_ref_exclusion_and_history_denominator_are_required(self) -> None:
        receipt = _valid_receipt()
        receipt["source"]["publication_refs"].append("refs/heads/private-work")
        with self.assertRaisesRegex(DeliveryContractError, "ref set"):
            validate_receipt(receipt)
        receipt = _valid_receipt()
        receipt["source"]["history_scan"]["bytes_scanned"] = 0
        with self.assertRaisesRegex(DeliveryContractError, "counts differ"):
            validate_receipt(receipt)

    def test_downloaded_examples_require_exact_manifest_and_nonzero_case_membership(self) -> None:
        receipt = _valid_receipt()
        consumer = receipt["platform_evidence"][0]["consumer_result"]
        consumer["cases"].pop()
        receipt["platform_evidence"][0]["consumer_result_sha256"] = digest(consumer)
        receipt["platform_evidence"][0]["evidence_sha256"] = digest({k: v for k, v in receipt["platform_evidence"][0].items() if k != "evidence_sha256"})
        with self.assertRaisesRegex(DeliveryContractError, "case membership"):
            validate_receipt(receipt)
        receipt = _valid_receipt()
        receipt["platform_evidence"][0]["downloaded_assets"][0]["sha256"] = "f" * 64
        receipt["platform_evidence"][0]["evidence_sha256"] = digest({k: v for k, v in receipt["platform_evidence"][0].items() if k != "evidence_sha256"})
        with self.assertRaisesRegex(DeliveryContractError, "differ from the staged manifest"):
            validate_receipt(receipt)

    def test_receipt_rejects_failed_or_unbound_public_content_producer_report(self) -> None:
        receipt = _valid_receipt()
        receipt["source"]["public_content_report"]["outcome"] = "fail"
        _seal_receipt_reports(receipt)
        with self.assertRaisesRegex(DeliveryContractError, "producer report is failed"):
            validate_receipt(receipt)

    def test_untrusted_job_has_no_publish_authority(self) -> None:
        verify = workflow_job("verify-downloaded-release")
        self.assertIn("permissions:\n      contents: read\n      actions: read", verify)
        self.assertNotIn("contents: write", verify)
        self.assertNotIn("secrets.RELEASE_APP_PRIVATE_KEY", verify)
        published = workflow_job("verify-published-release")
        self.assertIn("contents: read", published)
        self.assertNotIn("contents: write", published)
        self.assertNotIn("GH_TOKEN: ${{ steps.app-token.outputs.token }}", published)


class DeliveryWorkflowTests(unittest.TestCase):
    def test_delivery_current_source_is_checked_and_recorded(self) -> None:
        workflow = WORKFLOW.read_text(encoding="utf-8")
        for job in ("build-release", "verify-downloaded-release", "verify-published-release"):
            section = workflow_job(job)
            self.assertIn("ref: ${{ needs.release-control.outputs.commit }}", section)
        control = workflow_job("release-control")
        self.assertIn("workflow_commit: ${{ steps.identity.outputs.workflow_commit }}", control)
        publish = workflow_job("publish-release")
        self.assertIn("outputs.commit == needs.release-control.outputs.workflow_commit", publish)
        self.assertIn("workflow_commit", (ROOT / "tools/workflow/release_identity.py").read_text(encoding="utf-8"))

    def test_private_ref_exclusion_uses_exact_sanitized_public_revision(self) -> None:
        verify = workflow_job("verify-downloaded-release")
        self.assertIn('--history-revision "$RELEASE_COMMIT"', verify)
        self.assertNotIn("--history-revision HEAD", verify)
        self.assertNotIn("--history-revision --all", verify)

    def test_stale_source_rejected(self) -> None:
        receipt = _valid_receipt()
        receipt["release"]["source_commit"] = "c" * 40
        with self.assertRaisesRegex(DeliveryContractError, "release identity"):
            validate_receipt(receipt)

    def test_state_head_not_source(self) -> None:
        receipt = _valid_receipt()
        receipt["source"]["commit"] = receipt["source"]["planning_state_head"]
        with self.assertRaises(DeliveryContractError):
            validate_receipt(receipt)

    def test_downloaded_examples_required(self) -> None:
        verify = workflow_job("verify-downloaded-release")
        self.assertIn("test_delivery_contract.py --mode platform", verify)
        self.assertIn("consumer-result.json", verify)
        self.assertIn("actions/upload-artifact@", verify)
        published = workflow_job("verify-published-release")
        self.assertIn("--mode public-download", published)
        self.assertIn("urlretrieve", (ROOT / "tests/consumers/test_delivery_contract.py").read_text(encoding="utf-8"))
        self.assertIn("--distribution published", published)

    def test_untrusted_job_has_no_publish_authority(self) -> None:
        verify = workflow_job("verify-downloaded-release")
        self.assertNotIn("permission-contents: write", verify)
        self.assertNotIn("secrets.", verify)
        self.assertNotIn("steps.app-token.outputs.token", verify)
        published = workflow_job("verify-published-release")
        self.assertNotIn("permission-contents: write", published)
        self.assertNotIn("secrets.", published)
        self.assertNotIn("steps.app-token.outputs.token", published)


def _read_json(path: Path) -> object:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise DeliveryContractError(f"JSON producer output is missing or malformed: {path}") from error


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("unit", "platform", "public-download", "verify"), required=True)
    parser.add_argument("--directory", type=Path)
    parser.add_argument("--manifest", type=Path)
    parser.add_argument("--consumer-result", type=Path)
    parser.add_argument("--platform")
    parser.add_argument("--distribution", choices=("staged", "published"))
    parser.add_argument("--output", type=Path)
    parser.add_argument("--receipt", type=Path)
    parser.add_argument("--tag")
    parser.add_argument("--version")
    args = parser.parse_args(argv)
    try:
        if args.mode == "unit":
            suite = unittest.defaultTestLoader.loadTestsFromModule(sys.modules[__name__])
            result = unittest.TextTestRunner(verbosity=2).run(suite)
            return 0 if result.wasSuccessful() else 1
        if args.mode == "verify":
            require(args.receipt is not None, "--receipt is required")
            result = validate_receipt(_read_json(args.receipt))
            result["receipt_sha256"] = hashlib.sha256(args.receipt.read_bytes()).hexdigest()
            print(json.dumps(result, sort_keys=True, separators=(",", ":")))
            return 0
        if args.mode == "public-download":
            require(args.directory is not None and args.manifest is not None
                    and args.tag is not None and args.version is not None,
                    "public-download requires --directory, --manifest, --tag and --version")
            require(re.fullmatch(r"\d+\.\d+\.\d+", args.version) is not None
                    and args.tag == f"v{args.version}", "public release tag/version is malformed or inconsistent")
            args.directory.mkdir(parents=True, exist_ok=True)
            names = ["release-manifest.json", f"glueyneo-source-{args.version}.tar.gz",
                     *(f"glueyneo-sdk-{args.version}-{profile}.tar.gz" for profile in PROFILES)]
            base = f"https://github.com/{REPOSITORY}/releases/download/{args.tag}"
            for name in names:
                request = subprocess.run([sys.executable, "-c",
                    "import sys,urllib.request; urllib.request.urlretrieve(sys.argv[1],sys.argv[2])",
                    f"{base}/{name}", str(args.directory / name)], capture_output=True, text=True, check=False, timeout=120)
                require(request.returncode == 0, f"anonymous public download failed for {name}")
            import release_state
            release_state.validate_downloaded_assets(args.directory, args.manifest)
            expected = _read_json(args.manifest)
            observed = _read_json(args.directory / "release-manifest.json")
            require(observed == expected, "anonymous release manifest differs from protected staged manifest")
            print(json.dumps({"outcome": "pass", "tag": args.tag, "asset_count": len(names)}, sort_keys=True))
            return 0
        require(args.directory is not None and args.manifest is not None and args.consumer_result is not None
                and args.platform is not None and args.distribution is not None and args.output is not None,
                "platform mode requires producer output paths, profile and distribution")
        evidence = create_platform_evidence(directory=args.directory, manifest_path=args.manifest,
                                            consumer_path=args.consumer_result, profile=args.platform,
                                            distribution=args.distribution)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_bytes(canonical_json(evidence))
        print(json.dumps({"outcome": "pass", "platform": args.platform,
                          "distribution": args.distribution, "evidence_sha256": evidence["evidence_sha256"]},
                         sort_keys=True, separators=(",", ":")))
        return 0
    except (DeliveryContractError, OSError, subprocess.SubprocessError, ValueError) as error:
        print(f"delivery contract rejected: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
