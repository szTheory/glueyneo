---
phase: 05-selected-mvs-boot
reviewed: 2026-10-15T12:32:23Z
depth: deep
source_revision: 1e331a206e86f908119bb1048513ac1d228f93e3
diff_base: 3e724e76e04e9522c23865acbcb32ce8dc0daefb
files_reviewed: 17
files_reviewed_list:
  - CMakeLists.txt
  - docs/mvs-media.md
  - docs/ownership-and-errors.md
  - docs/rights-inventory.md
  - docs/testing.md
  - src/instance.c
  - src/mvs/mvs_bus.c
  - src/sdk_private.h
  - tests/mvs/qualification_failure_driver.c
  - tests/mvs/test_mvs.c
  - tests/mvs/test_mvs_qualification.py
  - tests/sdk/test_evidence.py
  - tests/sdk/test_matrix_evidence.py
  - tools/mvs/mvs_qualify.c
  - tools/mvs/qualify_local_boot.py
  - tools/sdk_evidence.py
  - tools/verify_sdk.py
findings:
  blocker: 2
  warning: 0
  info: 0
  total: 2
status: issues_found
---

# Phase 05 Frozen Closeout Review

**Reviewed:** 2026-10-15T12:32:23Z
**Frozen source:** `1e331a206e86f908119bb1048513ac1d228f93e3`
**Diff reviewed:** `3e724e76e04e9522c23865acbcb32ce8dc0daefb..1e331a206e86f908119bb1048513ac1d228f93e3`
**Depth:** deep
**Files reviewed:** 17
**Status:** issues_found

## Summary

I reviewed all 17 changed runtime, tool, test, and documentation files at the frozen source. The native diagnostic record is per MVS image, retains its first failure, counts completed main-CPU instructions, and stays outside guest state and public ABI. The producer and wrapper limit failure details to the documented finite token set. The synthetic driver covers main and sound failure paths and reset/instance isolation. I found two remaining wrapper defects that can accept an unsuccessful native invocation as `attract_start` or lose the receipt for an invocation that did run.

Both defects must be repaired and independently reviewed before another selected call. The current position remains C46/50 at R22; C47 was not attempted. Phase 05 success criteria remain unmet: MEDIA-02 is Complete, while MEDIA-03, MEDIA-04, and GAME-02 remain Pending. This review ran no selected media, full suite, or hosted/app path. Its only probes used synthetic mock outputs and a synthetic child process that emitted invalid UTF-8.

## Narrative Findings

### CR-31-01: A nonzero qualifier exit can be accepted as attract/start — BLOCKER

**File:** `tools/mvs/qualify_local_boot.py:745-747`

**Issue:** After launching `mvs_qualify`, the wrapper parses stdout and passes it to `safe_result` without checking `execution.returncode`. A valid `attract_start` JSON object is accepted even when the child exits nonzero. I reproduced this through `run_selected_qualification`: a synthetic `CompletedProcess` with return code 9 and the exact valid positive JSON returned status `attract_start`. That can turn a failed or interrupted run into a false GAME-02 checkpoint and authorize downstream work.

**Fix:** Require `execution.returncode == 0` before accepting any producer result. If it is nonzero, return the generic `native_qualification_failed` status, omit guest progress/checkpoint fields, and retain `qualification_invocation_state: attempted` because the launcher was invoked. Add a regression with valid attract/start JSON and nonzero exit status, alongside the existing zero-exit positive control. A selected invocation still consumes its slot on this error.

### CR-31-02: Invalid UTF-8 can escape before the attempted receipt is written — BLOCKER

**File:** `tools/mvs/qualify_local_boot.py:740-749`

**Issue:** The native launch requests `text=True`. `subprocess.run` decodes stdout strictly, so invalid UTF-8 raises `UnicodeDecodeError` during `execute`. The launch handler catches only `OSError` and `TimeoutExpired`, and the following handler catches only `JSONDecodeError` and `TypeError`; the decode exception escapes `run_selected_qualification`. The wrapper's in-memory state has already changed to `attempted`, but `main` never receives a result to persist. I confirmed a child that writes byte `0xff` makes `subprocess.run(..., capture_output=True, text=True)` raise `UnicodeDecodeError`, and the exception is not handled by this path. A caller can therefore lose the durable count receipt and mistakenly retry beyond the selected-run budget.

**Fix:** Read raw bytes and decode within an explicit guarded step, or catch `UnicodeError` around the launch/result decoding. Return and persist a generic `native_qualification_failed` result with `qualification_invocation_state: uncertain` for a lost or undecodable result after launch; keep private bytes out of the report. Add a regression proving that invalid output does not escape and that the slot remains consumed. Do not retry the selected launcher to validate this path.

## Historical Finding Dispositions

- The prior closeout review's **WR-01** (native failure stage/progress discarded) is fixed by the current per-instance native record, bounded producer schema, and wrapper handling; the independent `05-30-REVIEW.md` records its tests and evidence.
- The prior closeout review's **WR-02** (stale C27 handoff) is fixed by the supersession notice prepended to `05-27-RESUME.md`; the historical body remains preserved.
- `05-30-REVIEW.md` **CR-01** (non-object runner JSON could discard the counted attempt) is fixed and its four JSON-shape regressions are present. Its **WR-03** (stale qualification-test rights digest) is recorded fixed at `9fdf082`; the current row was separately reported hash-matched. Neither is reopened by this review.

## Scope, Inventory, and C47 Boundary

The reviewed code and tests add diagnostic coverage, but they do not satisfy Phase 05's selected load, actionable media-error recovery, and guest attract/start criteria. The halted 05-30 receipt remains 65/66 on the required owned Debug suite: `owned_cpu_inventory_check` rejected the stale `CMakeLists.txt` source-manifest record changed by the CTest registration. That ownership/manifest failure is an execution prerequisite, not an additional runtime defect found by this review. The missing SDK/storage and sanitizer aggregate gates did not run after that first required failure.

The root preflight separately reports current public-content/history validation passing with 48 rights rows and the owned inventory still failing on `CMakeLists.txt`. Resolve the manifest owner and intended identity contract in the next planning step, repair the two findings above with focused regressions, and complete the required current-source gates plus same-run independent review before C47. No waiver, manifest refresh, or further selected observation is implied by this review. The frozen table remains C46/50 and R22, and both original archive-test causes remain independently UNKNOWN.

The review applies the phase's emulator, host-safety, evidence, and integrator boundaries together: synthetic diagnostics can test the native-to-wrapper contract, but do not establish selected game behavior, hardware truth, pinned RetroArch behavior, or sound qualification. No source changes were made.

---

_Reviewed: 2026-10-15T12:32:23Z_
_Reviewer: gsd-code-reviewer (independent frozen closeout review)_
_Depth: deep_
