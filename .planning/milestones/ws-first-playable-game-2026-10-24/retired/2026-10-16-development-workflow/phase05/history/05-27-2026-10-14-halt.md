---
phase: 05-selected-mvs-boot
plan: 27
subsystem: testing
tags: [mvs, qualification, verification, recovery]
requires:
  - phase: 05-selected-mvs-boot
    provides: Actual R20/C26 stop and completed 05-29 recovery route
provides:
  - Recorded E4 recovery precondition at R20/C26
  - Halted execution evidence before the counted C27 observation
affects: [selected-mvs-boot, game-02, qualification]
actuals:
  tokens: 2222
  tasks: 0
  commits: 1
plan_head_before: 9ad6858aacd65bfabbe0cae556f95c651ede0b6f
plan_head_after: 567a7329355e688dcbe13e30bccb105be711d45a
tech-stack:
  added: []
  patterns:
    - Preserve the cumulative guest-run counter when a pre-run verification gate fails.
key-files:
  created:
    - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-27-SUMMARY.md
  modified:
    - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-VALIDATION.md
key-decisions:
  - Keep C at 26 and the shared rerun table unchanged because the required owned-debug verification gate failed before C27.
  - Leave the archive-completeness failure unresolved; its tooling and test are outside this plan's declared files.
requirements-completed: []
coverage:
  - id: D1
    description: Recovery is held at the actual R20/C26 boundary before C27.
    requirement: GAME-02
    verification:
      - kind: other
        ref: 05-VALIDATION.md E4 precondition and shared rerun table integrity check
        status: pass
      - kind: integration
        ref: ctest --preset owned-debug --output-on-failure --no-tests=error
        status: fail
      - kind: integration
        ref: Fresh production qualification at C27
        status: unknown
    human_judgment: true
    rationale: No post-05-29 guest observation or selected-media acceptance was produced; GAME-02 remains Pending.
duration: about 10 minutes
completed: 2026-10-14
status: halted
---

# Phase 05 Plan 27: Segment 3b Recovery Halt Summary

**The E4 R20/C26 boundary is recorded, but the required owned-debug suite failed before the fresh C27 observation; no guest demand was added.**

## Performance

- **Duration:** About 10 minutes, from 2026-10-14T01:19:30Z to summary creation.
- **Started:** 2026-10-14T01:19:30Z.
- **Completed:** 2026-10-14.
- **Tasks:** 0/3 completed; Task 1 stopped during its required verification.
- **Files changed:** One plan-owned validation file and this halted summary; no runtime source files changed.

## Accomplishments

- Recorded and committed the E4 precondition in `05-VALIDATION.md` as `567a732`.
- Confirmed the shared rerun table remains byte-identical to its precondition-commit version. Its last row is still the actual R20 stop after rerun 25 at C26.
- The owned-state inventory passed. SDK Debug passed the selected MVS/Z80/storage gate, 17/17 tests, and `MAX_RUN_CHUNKS` remains 256.
- The qualifier freshness check passed, but no production qualification was started after the parent-directed halt. C remains 26, with no C27 row or added item.

## Task Commits

1. **Task 1 precondition record (preparatory commit only):** `567a732` (`docs(05-27): record recovery precondition`). Task 1 did not complete.

**Plan ledger:** 1 commit from `plan_head_before` through `plan_head_after`; the summary commit is separate.

## Execution Evidence

- The initial owned-debug CTest run failed **64/65**. The sole failure was `qualification_runner`: `GuideClaimTest.test_claims_appended_after_the_generated_block_are_rejected` received a Git archive completeness error instead of its expected status-claim error. The raw command output stayed outside the repository. The archive cause remains **UNKNOWN**; no fix, exclusion, or diagnostic rerun was attempted.
- `python3 tools/owned_cpu/inventory.py check --build-dir build/owned-debug` passed.
- SDK Debug configuration and build passed. `ctest --preset sdk-debug -R '^(mvs_|z80_admission|runtime_writable_storage)' --output-on-failure --no-tests=error` passed **17/17**.
- `python3 tools/mvs/qualify_local_boot.py --check-fresh` passed. This is a freshness check only; it did not produce a counted guest observation.
- Content gate G3 passed after the precondition commit, checking 64 segment-3 commits with no findings. The shared table integrity check confirmed its bytes and R20/C26 last row are unchanged.

## Task Status and Halt

- **Task 1:** E4 was satisfied and its precondition committed. The required owned-debug gate failed 64/65, so execution halted before the C27 resume confirmation.
- **Task 2:** Not started; it requires a completed C27 confirmation and a continuing first-blocker row.
- **Task 3:** Not started; the plan's implementation and review closeout did not occur.

No C27 qualification ran. No row was added, C was not incremented, and the segment-start history, bound, budget, goldens, and `MAX_RUN_CHUNKS` were not changed. `GAME-02` remains Pending. No authentication gate occurred.

## Deferred Issues

- The `qualification_runner` archive-completeness failure needs ownership of `tools/verify_playable.py` and `tests/tools/test_verify_playable.py`, which are outside this plan's declared 15 files. Its cause is unresolved and remains UNKNOWN. No speculative fix or repeat of the named archive diagnostic was made.
- The C27 qualification and all Task 2/Task 3 checks remain unrun after the owned-debug gate failure. Resolve the out-of-scope verification blocker through the parent’s current closeout/readiness process before another guest observation.

## Deviations from Plan

Execution intentionally halted at the first required verification failure. The plan's declared scope excludes the failing archive tooling and test, so no out-of-scope changes were made. The counted loop did not begin and no guest behavior was added.

## Decisions Made

- Preserve R20/C26 and keep the rerun table unchanged until the verification gate is resolved.
- Keep the archive-completeness cause UNKNOWN rather than treating the failure as a fix, acceptance, or reason to suppress the test.

## Next Phase Readiness

Plan 05-27 is **halted**, not complete. The E4 entry record is durable, but the first post-05-29 guest observation and all implementation/closeout work remain outstanding. Phase 05 remains In Progress and GAME-02 remains Pending. Hold later-plan dispatch until the parent completes current closeout/readiness.

---
*Phase: 05-selected-mvs-boot*
*Completed: 2026-10-14 (halted)*

## Self-Check: PASSED

- The summary file exists and the precondition commit is an ancestor of HEAD.
- The shared rerun table is byte-identical to its state before the precondition commit; its last row remains R20/C26.
- G3 passed after the precondition commit, and the installed coverage classifier returned `errors: []`.
