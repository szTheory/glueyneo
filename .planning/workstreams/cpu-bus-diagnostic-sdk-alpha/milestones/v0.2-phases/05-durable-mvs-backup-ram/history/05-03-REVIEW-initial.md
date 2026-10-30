---
phase: 05-durable-mvs-backup-ram
reviewed: 2026-10-27T01:02:06Z
depth: deep
files_reviewed: 7
files_reviewed_list:
  - CMakeLists.txt
  - docs/native-save.md
  - tests/sdk/save_host.c
  - tests/sdk/save_host.h
  - tests/sdk/save_process.c
  - tests/sdk/test_save_process.py
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/05-durable-mvs-backup-ram/05-03-SUMMARY.md
findings:
  critical: 1
  warning: 3
  info: 0
  total: 4
status: issues_found
---

# Phase 05: Code Review Report

**Reviewed:** 2026-10-27T01:02:06Z  
**Depth:** deep  
**Files Reviewed:** 7  
**Status:** issues_found

## Summary

Reviewed the source diff from `adccef37eea3e0df68c92819e072f85784001b4f` through `fee87e3128eca7f94783fb1f75d8110093a5be59`, plus the Plan 05-03 summary for the requested privacy check. The host publication ordering and fresh-reader stage harness are traceable in source. Findings remain in the tracked summary's machine-specific filesystem detail and in three gaps between the plan's barrier, retry, and invalid-slot acceptance claims and the assertions that currently establish them. The test suites were not rerun; the review is static and grounded in the cited current source. No reviewed source file was modified.

## Narrative Findings (AI reviewer)

## Critical Issues

### CR-01: Tracked summary exposes a machine-specific device identifier (BLOCKER)

**File:** `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/05-durable-mvs-backup-ram/05-03-SUMMARY.md:169`  
**Issue:** The tracked execution summary records the exact local block-device name and mount path used for the APFS run. This is machine-identifying environment detail prohibited by the repository's public-hygiene rules, and it would be disclosed if the summary is published.
**Fix:** Remove the exact device name and mount path. Retain only the non-identifying platform/filesystem description and the tested `F_FULLFSYNC` capability.

## Warnings

### WR-01: Transition barriers are probed before the transaction becomes unresolved (WARNING)

**File:** `tests/sdk/test_save_process.py:701-716`; `tests/sdk/save_host.c:330-340`  
**Issue:** The six barrier probes run at the `file-close` stage, before rename. At that point `save_host_context_init` has set `active`, and `save_host_commit` has set `publication_in_flight`; `unresolved` is assigned only after `save_host_publish` returns. Therefore the test proves rejection during active publication, but it does not exercise the distinct post-rename uncertain state that the plan says must remain blocked. A regression that stopped checking `unresolved` could pass this barrier test.
**Fix:** Add a deterministic post-rename failure gate that pauses with `transaction->unresolved == 1` before retry/discard resolution. Probe all six transitions there and assert they remain blocked, including that destroy leaves the owner handle intact.

### WR-02: Retry tests do not compare the full retained envelope (WARNING)

**File:** `tests/sdk/test_save_process.py:480-503`  
**Issue:** The retry test checks envelope length and six selected SRAM offsets, but never compares the final envelope with the immutable bytes captured before the uncertain commit or validates its digest. Changes to any other SRAM byte or metadata field during retry would go undetected by these assertions, despite the plan's retained-immutable-transfer requirement.
**Fix:** Preserve the pre-failure exported envelope (or its full cryptographic digest) and compare all bytes after retry; also validate the envelope digest or import it in a fresh reader so corruption outside the six guest-observed offsets fails.

### WR-03: Existing malformed-slot outcomes lack host-reader regressions (WARNING)

**File:** `tests/sdk/test_save_process.py:431-478`; `tests/sdk/save_host.c:268-299`; `tests/sdk/save_process.c:313-331`  
**Issue:** The changed process tests exercise a missing slot and a FIFO, but not an existing truncated, oversized/trailing, corrupt, or incompatible authoritative file. `corrupt_import_is_atomic` mutates an already-read buffer in memory, so it does not verify startup classification or prove that malformed on-disk data fails visibly instead of becoming a fresh zero baseline. The documentation checker mentions wrong-size/truncated outcomes as prose, not as runtime cases.
**Fix:** Add fresh-reader cases that place truncated, trailing-byte, bad-digest, and media-incompatible files at the authoritative path. Assert each is rejected as invalid before guest execution and that none is classified as missing or imported as a zero baseline.

---

_Reviewed: 2026-10-27T01:02:06Z_  
_Reviewer: gsd-code-reviewer subagent_  
_Depth: deep_
