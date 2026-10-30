---
phase: 05-durable-mvs-backup-ram
reviewed: 2026-10-26T22:38:57Z
reviewed_head: 82fd428bd812b7914ff9830c66222e3a1c5b9567
depth: standard
files_reviewed: 16
files_reviewed_list:
  - CMakeLists.txt
  - docs/native-save.md
  - docs/native-state.md
  - docs/ownership-and-errors.md
  - docs/state-inventory.md
  - include/glueyneo/glueyneo.h
  - src/instance.c
  - tests/fixture/ORACLE.md
  - tests/fixture/public_save_guest.c
  - tests/fixture/rights-manifest.json
  - tests/sdk/save_process.c
  - tests/sdk/test_save_process.py
  - experiments/owned_cpu/source-manifest.json
  - tests/consumers/check_package.py
  - tests/consumers/test_exports.py
  - tests/sdk/test_sdk.c
findings:
  critical: 0
  warning: 2
  info: 0
  total: 2
status: issues_found
---

# Phase 05: Code Review Report

**Reviewed:** 2026-10-26T22:38:57Z
**Reviewed HEAD:** `82fd428bd812b7914ff9830c66222e3a1c5b9567`
**Depth:** standard
**Files Reviewed:** 16
**Status:** issues_found

## Summary

Re-reviewed the 05-01 implementation and its repair commits at the exact current HEAD, including the core API guards and hooks, canonical envelope, host commit/retry path, subprocess supervisor, package consumers, and MVS-versus-diagnostic save identities. The four findings from the initial report are addressed. Two edge cases remain in the reference host: stage logging can permanently prevent a later successful retry, and opening a FIFO can block before the documented nonregular-file rejection. Parent-supplied final test evidence was considered; this review did not rerun the campaigns. The retry, discard, first-slot, and output-limit regressions provide automated evidence, so no additional human verification is required for those tested behaviors.

## Narrative Findings (AI reviewer)

### Warnings

#### WR-01: [WARNING] Retry stage logging can prevent a successful retry

**File:** `tests/sdk/save_process.c:345-355`

**Issue:** Each retry appends `retry-directory-open` to the fixed 256-byte `stages` buffer, and the retry treats failure to append `retry-directory-fsync` or `retry-directory-close` as failure of the corresponding I/O stage. After repeated directory `fsync` failures, the log fills. A later retry can then fail at the logging append even when `fsync` and `close` succeed, so it never ACKs or clears `unresolved`; subsequent retries cannot recover because even the open-stage append fails. For example, with the post-rename trace already present, eight failed sync attempts leave insufficient room to record a successful ninth attempt's sync stage.

**Fix:** Make trace recording best-effort and independent of sync, close, and ACK success. Keep the actual I/O results in separate status values, and add a regression that injects repeated sync failures followed by success and verifies the retained receipt is ACKed and the unresolved barrier clears.

#### WR-02: [WARNING] FIFO save paths block before nonregular-file validation

**File:** `tests/sdk/save_process.c:426-432`

**Issue:** The reader calls `open(path, O_RDONLY)` before checking `S_ISREG` with `fstat`. If an existing selected slot is a FIFO with no writer, that `open` blocks indefinitely and the reader never returns the documented `invalid` outcome for nonregular files. The Python supervisor eventually kills this child at its timeout, but direct use of the reference host hangs instead of failing visibly.

**Fix:** Open with a nonblocking flag supported on the qualified Darwin host, then `fstat` and reject nonregular descriptors before reading. Add a FIFO-with-no-writer regression that asserts prompt `invalid` handling under the bounded process runner.

---

_Reviewed: 2026-10-26T22:38:57Z_
_Reviewer: the agent (gsd-code-reviewer)_
_Depth: standard_
