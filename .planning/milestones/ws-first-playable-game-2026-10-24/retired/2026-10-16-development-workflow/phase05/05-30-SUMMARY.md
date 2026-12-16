---
phase: 05-selected-mvs-boot
plan: 30
subsystem: emulation/testing
tags: [mvs, diagnostics, guest-progress, nmi, ctest, rights]
requires:
  - phase: 05-selected-mvs-boot
    provides: "05-29 bounded MVS repair evidence and preserved C46/R22 execution boundary"
provides:
  - "Private per-instance native first-failure diagnostics and conservative guest-progress evidence"
  - "Source-mapped disabled-NMI pending-command regression and exact ten-case SDK MVS inventory"
  - "Halted 05-30 receipt at the owned CPU source-manifest gate; C47 was not attempted"
affects: [05-28, 05-13, selected-mvs-qualification, first-playable-game]
actuals:
  # Diff-size calibration units (chars/4), not runtime token use; runtime use is unknown.
  tokens: 35570
  tasks: 2
  commits: 9
plan_head_before: 3e724e76e04e9522c23865acbcb32ce8dc0daefb
plan_head_after: 7c95f2e6b842adb9d8a25569e4238efb31d39d1e
tech-stack:
  added: []
  patterns:
    - "Private per-instance first-error metadata with completed-main-instruction progress"
    - "Wrapper-owned invocation state merged after safely validating producer output"
key-files:
  created:
    - tests/mvs/qualification_failure_driver.c
    - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-30-REVIEW.md
    - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-30-SUMMARY.md
  modified:
    - CMakeLists.txt
    - src/instance.c
    - src/sdk_private.h
    - src/mvs/mvs_bus.c
    - tools/mvs/mvs_qualify.c
    - tools/mvs/qualify_local_boot.py
    - tests/mvs/test_mvs.c
    - tests/mvs/test_mvs_qualification.py
    - tools/sdk_evidence.py
    - tools/verify_sdk.py
    - tests/sdk/test_matrix_evidence.py
    - tests/sdk/test_evidence.py
    - docs/mvs-media.md
    - docs/ownership-and-errors.md
    - docs/testing.md
    - docs/rights-inventory.md
    - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-VALIDATION.md
    - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-GAP-LEDGER.md
    - .planning/workstreams/first-playable-game/STATE.md
    - .planning/workstreams/first-playable-game/ROADMAP.md
key-decisions:
  - "C47 is not spent unless every required current-source gate and the independent repair review pass."
  - "Do not change the owned CPU source manifest or relax its gate within Plan 05-30; preserve the concrete CMake ownership mismatch for a planned resolution."
  - "Keep both original archive-test causes UNKNOWN and preserve C46/R22 without another selected call."
patterns-established:
  - "A malformed native producer result still returns the wrapper-owned attempted/uncertain accounting receipt."
  - "A passing synthetic guest control is emulator-source differential evidence, not selected-game or hardware acceptance."
requirements-completed: []
coverage:
  - id: P05-30-D1
    description: "Private native failure diagnostics and wrapper-owned invocation accounting on synthetic inputs"
    requirement: MEDIA-04
    verification:
      - kind: integration
        ref: "ctest --preset sdk-debug -R '^mvs_failure_diagnostics$' --output-on-failure --no-tests=error"
        status: pass
      - kind: integration
        ref: "tests/mvs/test_mvs_qualification.py#test_non_object_runner_json_preserves_counted_attempt"
        status: pass
    human_judgment: false
  - id: P05-30-D2
    description: "Source-mapped pending-command disabled-NMI control and exact ten-case SDK inventory"
    verification:
      - kind: integration
        ref: "ctest --preset sdk-debug -R '^mvs_board_behavior$' --output-on-failure --no-tests=error"
        status: pass
      - kind: unit
        ref: "python3 tests/sdk/test_matrix_evidence.py"
        status: pass
    human_judgment: false
  - id: P05-30-D3
    description: "Independent repair-review receipt; selected boot remains blocked before any invocation"
    verification:
      - kind: other
        ref: "05-30-REVIEW.md, exact repair source 9fdf082, CR-01 and WR-03 fixed"
        status: pass
      - kind: other
        ref: "python3 tools/owned_cpu/inventory.py check --build-dir build/owned-debug"
        status: fail
    human_judgment: false
duration: 1h 5m 27s
completed: 2026-10-15
status: halted
---

# Phase 05 Plan 30: Selected MVS Boot Summary

**Private failure diagnostics, counted malformed-result receipts and disabled-NMI control are focused-tested; execution halted before C47 on the owned Debug manifest failure.**

## Performance

- **Duration:** 1h 5m
- **Started:** 2026-10-15T02:33:56Z
- **Completed:** 2026-10-15T03:39:23Z
- **Tasks:** 2/3 complete; Task 3 halted at its first required current-source gate
- **Files modified:** 23 (including the summary and workstream progress records)

## Accomplishments

- Added a private per-instance first-error record, completed-main-instruction evidence, a real synthetic failure driver, and bounded producer-to-wrapper diagnostic serialization without changing the public ABI.
- Added a source-mapped pending-command/NMI-disabled control, exact ten-case SDK MVS lane inventory, refreshed source-bound rights records, and preserved the old C46/R22 resume body.
- Added the independent repair review. Its malformed-JSON attempt-accounting and test-rights digest findings were fixed and rechecked; the remaining blocker is the required owned Debug gate, not an open repair finding.

## Task Commits

1. **Task 1 RED:** `c81785e` — production-path sound failure regression.
2. **Task 1 GREEN:** `c95d1bf` — private diagnostic producer, wrapper and synthetic driver.
3. **Task 2:** `497e975` — disabled-NMI pending-command regression.
4. **Task 3 evidence:** `e3cdebb` — source-rights refresh.
5. **Task 3 evidence:** `22ffe6c` — exact ten-case lane result and current test recipe.
6. **Review correction RED:** `e6aaa6a` — four malformed top-level JSON attempt-accounting cases.
7. **Review correction GREEN:** `d32a24e` — reject non-object producer JSON while retaining wrapper-owned attempt state.
8. **Review correction evidence:** `9fdf082` — bind the changed qualification test to its exact digest and source revision.
9. **Task 3 disposition:** `7c95f2e` — independent review, validation and gap-ledger halt receipt.

The nine measured plan commits end at `7c95f2e`; the execution metadata commit is made after this summary is self-checked.

## Verification

- Task 1 focused configured CTest selection: **4/4 passed**; matrix evidence passed **8 tests**; evidence CLI passed **28 cases / 62 assertions**.
- Task 2 `mvs_board_behavior`: **1/1 passed**. The synthetic regression passed on its first run because the existing behavior already matched the source-mapped contract; no runtime behavior change was needed.
- The post-review malformed-result regression passed all four JSON shapes, and configured `mvs_import_contract` passed **1/1** at the corrected source.
- `tools/mvs/check_sources.py` accepted **128 source rows**; `verify_playable.py --check-docs` passed its Phase 04 documentation gate; the exact unchanged G3 guard passed after each of the nine task/evidence commits, most recently at `7c95f2e` with 166 segment-3 commits, 196 media digests, 49 media names and zero guest-PC matches; it passed again after metadata commit `5a92480` with 167 commits and the same zero-finding counts.
- Required owned Debug CTest ran **66 cases: 65 passed, 1 failed**. `owned_cpu_inventory_check` rejected the changed `CMakeLists.txt` source-manifest record. All ten MVS-labelled cases passed in that run. The manifest is outside this plan’s ownership and this plan forbids refreshing it, so this required gate blocks further current-source checks.
- The remaining SDK/MVS/storage aggregate, CPU inventory CLI follow-up, owned and SDK ASan/UBSan, MVS/Z80 TSan, and full Phase 05 public-content/history gate were not run after the first required gate failed.

## Decisions Made

No selected observation was made. The current owned Debug gate failed before the optional observation gate, so C47 remains unspent and the table stays C46/50 at R22. The 05-13 acceptance predicate, `MAX_RUN_CHUNKS`, historical C1–C46 rows, 05-27 summary and both independently UNKNOWN archive causes remain unchanged. The exact gate failure and next ownership question are recorded in [05-VALIDATION.md](05-VALIDATION.md) and [05-GAP-LEDGER.md](05-GAP-LEDGER.md).

## Deviations from Plan

### Auto-fixed issues

**1. [Rule 1 — Bug] Preserve attempt accounting for valid non-object JSON.**
- **Found during:** Task 3 independent review.
- **Issue:** `safe_result` called `.get` on arrays, null and scalar JSON after the wrapper had marked the launcher attempted, escaping before it could return the counted receipt.
- **Fix:** Reject non-dictionary results as `native_qualification_failed`; retain wrapper-owned `attempted` state and add four regression shapes.
- **Files modified:** `tools/mvs/qualify_local_boot.py`, `tests/mvs/test_mvs_qualification.py`.
- **Verification:** RED reproduced four uncaught `AttributeError`s; the fixed focused regression and `mvs_import_contract` passed.
- **Committed in:** `e6aaa6a` and `d32a24e`.

**2. [Rule 3 — Blocking issue] Refresh the changed test’s source-bound rights row.**
- **Found during:** Task 3 independent review.
- **Issue:** The new regression changed `tests/mvs/test_mvs_qualification.py`, leaving its prior rights digest and source revision stale.
- **Fix:** Record the committed test blob’s SHA-256 and exact `e6aaa6a5f50ddc1086218e82c14d396d01768acd` source revision; leave CPU manifest ownership and other rights rows unchanged.
- **Files modified:** `docs/rights-inventory.md`.
- **Verification:** Phase 04 docs check passed; the reviewer independently confirmed the current blob matches the inventory row.
- **Committed in:** `9fdf082`.

**Total deviations:** 2 auto-fixed (one Rule 1 bug and one Rule 3 blocking evidence issue). Both remain inside Plan 05-30’s declared wrapper/test/rights scope.

## Issues Encountered

- The mandatory owned Debug suite failed only `owned_cpu_inventory_check` (65/66 total) because the plan’s CTest registration changes the `CMakeLists.txt` blob bound by the owned CPU source manifest. Updating that manifest is forbidden/outside this plan, so execution halted without waiver; no later aggregate gate or selected invocation occurred.
- The generic unittest-discovery command found zero tests because `tests/sdk/test_evidence.py` is a CLI case runner. The supported `python3 tests/sdk/test_evidence.py --all` command was used and passed 28 cases / 62 assertions.
- Both original archive-test causes remain independently UNKNOWN; no later green focused test was used to infer or clear them.

## User Setup Required

None.

## Next Phase Readiness

**Routing: halt.** Plan 05-30 is halted at Task 3. Phase 05 and GAME-02 remain incomplete; 05-28 is not ready. No C47 attempt occurred. Resolve who owns the CMake source-manifest identity when a test-only CTest registration changes that file, then plan an authorized gate rerun. Suggested next user-invoked command: `$gsd-plan-phase 05 --ws first-playable-game --gaps`.

## Self-Check: PASSED

The summary, review, failure-driver and validation records exist, and all nine measured task commits are ancestors of the pre-metadata HEAD `7c95f2e`.

---
*Phase: 05-selected-mvs-boot*
*Completed: 2026-10-15*
