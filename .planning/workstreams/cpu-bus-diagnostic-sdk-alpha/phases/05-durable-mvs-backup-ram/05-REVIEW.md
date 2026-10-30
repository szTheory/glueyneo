---
phase: 05-durable-mvs-backup-ram
reviewed: 2026-10-30T12:29:10Z
reviewed_head: a5df3c039033dd71a6814a0571941a87c8c17433
diff_base: 767be303ab5db6fb5ff0b0b407fb6e593a739a63
depth: standard
files_reviewed: 27
files_reviewed_list:
  - .github/workflows/ci.yml
  - CMakeLists.txt
  - docs/native-save.md
  - docs/native-state.md
  - docs/ownership-and-errors.md
  - docs/state-inventory.md
  - docs/testing.md
  - include/glueyneo/glueyneo.h
  - src/instance.c
  - src/sdk_private.h
  - tests/fixture/ORACLE.md
  - tests/fixture/public_save_guest.c
  - tests/fixture/rights-manifest.json
  - tests/sdk/controls.py
  - tests/sdk/save_controls.py
  - tests/sdk/save_fixture.c
  - tests/sdk/save_fixture.h
  - tests/sdk/save_host.c
  - tests/sdk/save_host.h
  - tests/sdk/save_process.c
  - tests/sdk/test_matrix_evidence.py
  - tests/sdk/test_save.c
  - tests/sdk/test_save_lifecycle.c
  - tests/sdk/test_save_process.py
  - tests/sdk/test_save_registration.py
  - tests/workflow/test_ci_policy.py
  - tools/verify_sdk.py
findings:
  critical: 0
  warning: 2
  info: 0
  total: 2
status: issues_found
---

# Phase 05: Code Review Report

**Reviewed:** 2026-10-30T12:29:10Z
**Reviewed HEAD:** `a5df3c039033dd71a6814a0571941a87c8c17433`
**Diff base:** `767be303ab5db6fb5ff0b0b407fb6e593a739a63`
**Depth:** standard
**Files Reviewed:** 27
**Status:** issues_found

## Summary

Reviewed all 27 scoped files and relevant callers for save ownership, checked lifecycle transitions, ordered file publication, process recovery, and evidence verification. The supplied current-revision evidence reports 7/7 selected save CTests with 2,184 assertions, a 4/4 provenance suite with 124 assertions, a 19-test/1,308-assertion docs replay, and a passing CI policy check. The host publication evidence is Darwin/APFS-specific. These results support the review but do not resolve the two findings below; no test campaign was run as part of this review.

## Narrative Findings (AI reviewer)

### WR-01: Explicit discard is blocked before the first publish attempt

**Classification:** WARNING
**File:** `tests/sdk/save_host.c:324,432-435,452-455`

**Issue:** `save_host_context_init` marks a newly exported transaction active, but `commit_failed` is still clear and no publication is in flight. In that state, `save_host_before_transition` rejects the transition, and both checked lifecycle wrappers only bypass that guard for `commit_failed`. Calling `save_host_unload` or `save_host_destroy` with `GN_MVS_SAVE_LIFECYCLE_ALLOW_DISCARD` therefore returns `GN_STATUS_INVALID_STATE` even though no filesystem operation has started. The reference host cannot honor an explicit discard choice for this pending export without attempting publication first. This conflicts with D5-10's save-or-deliberately-discard requirement and the documented lifecycle policy.

**Fix:** Add an explicit host discard path for a transaction with no publication in flight and no unresolved outcome, including the never-attempted state; keep it blocked after rename until the outcome is known. Alternatively, let the checked wrappers recognize `publish_attempts == 0` as safely discardable. On successful checked lifecycle transition, clear the transaction state. Add a regression that initializes an exported transaction, chooses `ALLOW_DISCARD` before calling commit, verifies the transition succeeds and reports discarded pending SRAM, and verifies no file was published.

### WR-02: Save evidence accepts a reduced Python test inventory

**Classification:** WARNING
**File:** `tools/verify_sdk.py:1546-1558`

**Issue:** `_python_assertion_count` checks only that the reported test count is positive and matches unittest's `Ran N tests` line, and that the assertion count is positive. It does not check the internal test IDs or planned per-mode inventory. The modes are selected through hand-maintained lists and exclusions in `tests/sdk/test_save_process.py:2645-2689`; the docs replay at `tools/verify_sdk.py:2774-2784` also dynamically loads whichever methods remain. Removing a required method from the class can therefore leave all selected CTest names and positive Python denominators valid, allowing the verifier to pass with less coverage than intended.

**Fix:** Define the expected unittest method IDs for each mode and for the docs replay, capture the emitted IDs, and fail on missing, extra, or duplicate IDs. Add a verifier mutation control that removes one required method and confirms the suite rejects the reduced inventory.

---

_Reviewed: 2026-10-30T12:29:10Z_
_Reviewer: the agent (gsd-code-reviewer)_
_Depth: standard_
