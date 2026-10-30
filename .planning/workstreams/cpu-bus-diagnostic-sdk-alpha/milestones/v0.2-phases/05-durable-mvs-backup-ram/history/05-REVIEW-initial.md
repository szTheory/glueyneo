---
phase: 05-durable-mvs-backup-ram
reviewed: 2026-10-26T22:15:49Z
reviewed_head: 5a15a47808e3b70f46aee6aa82d34503b07dcdea
depth: standard
files_reviewed: 12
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
findings:
  critical: 3
  warning: 1
  info: 0
  total: 4
status: issues_found
---

# Phase 05: Code Review Report

**Reviewed:** 2026-10-26T22:15:49Z  
**Reviewed HEAD:** `5a15a47808e3b70f46aee6aa82d34503b07dcdea`  
**Depth:** standard  
**Files Reviewed:** 12  
**Status:** issues_found

## Summary

Reviewed the 05-01 source and documentation diff against its stated contracts and relevant runtime call sites. Found three blockers: the new process target breaks the Windows build, a missing first save is treated as a fatal read error, and an uncertain post-rename commit discards the pending transfer before reconciliation. The Python supervisor also checks its output limit only after capturing all output. No tests were run by this review; the parent has the owned-debug suite in progress.

## Narrative Findings (AI reviewer)

### Critical Issues

#### CR-01: [BLOCKER] POSIX-only save harness breaks the Windows build

**File:** `tests/sdk/save_process.c:11-12, 140-149, 182-185, 290-295`; target registration in `CMakeLists.txt:954-983`

**Issue:** The target is added unconditionally, but the source unconditionally includes `unistd.h` and uses POSIX APIs, plus `arc4random_buf`. The Windows MSVC matrix invokes the default `sdk-debug` build, which builds this target and fails before tests can run. The Darwin-only commit stub does not guard these other declarations and calls.

**Fix:** Put platform-specific file/process/random APIs behind a portability layer or compile-time guards. If the reference host is intentionally Darwin-only, keep a compilable unsupported stub on other platforms and mark its CTest case skipped there; do not compile POSIX-only code under MSVC.

#### CR-02: [BLOCKER] A missing first save aborts reader startup

**File:** `tests/sdk/save_process.c:266-287, 568-575`

**Issue:** `host_read_authoritative` returns the same false result for `ENOENT`, an unreadable file, and a malformed file. The caller then exits with `save.authoritative-read failed` for all of them. A host opening a new slot therefore cannot start the guest with its zero-filled SRAM, despite the startup import contract requiring a distinct fresh-medium outcome and fail-closed handling for corrupt or unreadable existing saves.

**Fix:** Return distinct `missing`, `readable`, and `invalid/error` outcomes. On `ENOENT`, continue without baseline import and keep the new medium's baseline status unknown; reject unreadable, wrong-size, and invalid existing saves visibly. Add a first-slot startup case.

#### CR-03: [BLOCKER] Uncertain commit drops the only pending transfer

**File:** `tests/sdk/save_process.c:640-691`

**Issue:** `host_commit_darwin` can return `HOST_COMMIT_OUTCOME_UNCERTAIN` after rename when directory sync/close or ACK fails. `run_process` then prints the uncertain result, frees `save_bytes`, destroys the instance, and exits. It retains no unresolved transaction state or retry/reconciliation route, so a post-rename failure loses the immutable bytes and ownership needed to resolve the outcome before the next save or lifecycle transition.

**Fix:** Keep the slot, immutable export, receipt, and uncertain status in a host transaction record until explicit reconciliation or deliberate discard. Gate further publication and lifecycle transitions while it is unresolved; do not destroy the owner or free the transfer on the uncertain path.

### Warnings

#### WR-01: [WARNING] Child output limit is enforced after unbounded capture

**File:** `tests/sdk/test_save_process.py:61-70`

**Issue:** `subprocess.run(capture_output=True)` accumulates all child output in memory. The 1 MiB assertions happen only after the child exits or times out, so a faulty runner that emits output rapidly can exceed the documented per-child bound and exhaust the test process before the check fires.

**Fix:** Drain child output with a hard byte limit while it runs and terminate the child once the limit is exceeded; retain only a bounded diagnostic prefix for assertion messages.

---

_Reviewed: 2026-10-26T22:15:49Z_  
_Reviewer: the agent (gsd-code-reviewer)_  
_Depth: standard_
