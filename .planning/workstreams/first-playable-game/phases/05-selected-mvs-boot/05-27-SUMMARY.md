---
phase: 05-selected-mvs-boot
plan: 27
subsystem: testing
tags: [mvs, z80, sound, qualification, sanitizers]
requires:
  - phase: 05-selected-mvs-boot
    provides: Successful 05-29 recovery and preserved C27-C45 demand history
provides:
  - Source-qualified synthetic per-instance sound command/NMI/reply behavior
  - Counted C46 qualification result and R22 stop classification
affects: [05-28, GAME-02, G-05-3]
actuals:
  tasks: 3
  commits: 90
plan_head_before: 9ad6858aacd65bfabbe0cae556f95c651ede0b6f
plan_head_after: c8f0e1cc6928b762476c061272da8c127dedf3e2
tech-stack:
  added: []
  patterns:
    - Per-instance sound state with replies emitted only by the loaded audio program
    - Fresh-qualifier checks and source-qualified synthetic controls around counted runs
key-files:
  created: []
  modified:
    - experiments/owned_cpu/cpu.c
    - experiments/owned_cpu/cpu.h
    - experiments/owned_cpu/source-manifest.json
    - experiments/owned_cpu/state-inventory.json
    - tests/owned_cpu/test_semantics.c
    - src/instance.c
    - src/mvs/mvs_bus.c
    - src/sdk_private.h
    - CMakeLists.txt
    - tools/sdk_evidence.py
    - tests/mvs/test_mvs.c
    - tests/mvs/test_mvs_qualification.py
    - docs/mvs-media.md
    - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-VALIDATION.md
key-decisions:
  - "Preserve C27-C45 rows exactly; correct the premature C45 R20 ownership conclusion without replaying C45."
  - "HC259 reset selects audio BIOS 0; missing audio BIOS is reported without substitution or a held-reset assumption."
  - "A fresh C46 native_execution_error is R22 and ends observations pending replan."
requirements-completed: []
coverage:
  - id: D1
    description: Source-qualified synthetic per-instance sound command, NMI, and reply path with reset and isolation controls.
    verification:
      - kind: unit
        ref: ctest --preset sdk-debug -R '^mvs_board_behavior$' --output-on-failure
        status: pass
      - kind: integration
        ref: Focused SDK Debug MVS/Z80/storage suite (17 cases)
        status: pass
    human_judgment: false
  - id: D2
    description: Selected-game qualification after the sound integration change.
    requirement: GAME-02
    verification:
      - kind: integration
        ref: Fresh C46 selected qualification; safe report contains native_execution_error with no first-event detail.
        status: unknown
    human_judgment: false
    rationale: The selected run did not expose a safe first event or establish gameplay or audible output; R22 requires technical diagnosis before another observation. Human confirmation cannot clear the execution error.
duration: 39min
completed: 2026-10-14
status: halted
---

# Phase 05 Plan 27: Demand-Loop Sound Integration Summary

**The synthetic per-instance sound command/NMI/reply path passes source-qualified controls; selected qualification stopped at C46/R22.**

All three plan tasks have an execution receipt. The installed `halted` summary status records the designed R22 stop and blocks dependent plans; it does not mark Phase 05 or GAME-02 complete.

## Performance

- **Duration:** 39 minutes
- **Started:** 2026-10-14 20:55:55 EDT
- **Completed:** 2026-10-14 21:35:00 EDT
- **Tasks:** 3/3
- **Plan paths modified:** 14 of 15 declared paths
- **Plan commits:** 90 reachable commits from the recorded base through `c8f0e1c`

## Accomplishments

- Continued the demand loop without changing the C27-C45 history, C, or `MAX_RUN_CHUNKS`. The corrected P27-R20-01 disposition establishes that the existing sound demand belonged to 05-27; `tests/chips/Z80-ADMISSION.md` remains owned by 05-28.
- Integrated an explicit per-instance audio program path and source-qualified command/NMI/reply behavior. Synthetic controls cover reset source selection, missing-source handling, reply execution, and instance isolation. The reply is produced by the admitted Z80 executing the loaded audio program; there is no canned reply.
- Recorded the one eligible fresh selected qualification as rerun 44 at C46. It returned `native_execution_error` without safe first-event detail, so R22 stops further observation. C remains 46/50 and `MAX_RUN_CHUNKS` remains 256.
- Closed Task 3 with owned Debug 65/65, focused SDK Debug 17/17, owned ASan/UBSan 65/65, full SDK ASan/UBSan 52/52 without exclusions, linked-Z80 SDK TSan 15/15 without exclusions, matrix evidence 45 cases/1,440 assertions, source verification 128 rows, and final SDK Debug checks 3/3. Inventory reported 31 fields across 10 sources; timing controls covered 361 assertions and 51 neighbor tables.

## Task Commits

Tasks used multiple atomic RED/GREEN/evidence commits across the bounded loop. Git history contains 90 reachable commits from `9ad6858aacd65bfabbe0cae556f95c651ede0b6f` through `c8f0e1cc6928b762476c061272da8c127dedf3e2`.

1. **Task 1: Confirm recovery and serve the first observed demand through C45** — demand and boundary records culminated in `c068042` (the C45 stop record; its ownership conclusion was later corrected).
2. **Task 2: Continue the demand loop through the sound item and C46** — `b9f6daa` records rerun 44 and the R22 result. The resolved runtime repair is preserved at `4c99656605781aea7eedec72502d495c3567d136` from the completed debug step.
3. **Task 3: In-plan review and sanitizer closeout** — `c8f0e1c` records the current review and unexcluded sanitizer results.

## Decisions Made

- Keep the sound program and CPU state instance-owned; use explicit selected program bytes and report missing BIOS input instead of substituting a different source.
- Treat `native_execution_error` as the R22 producer/run status only. The safe report does not establish a guest event, PC, opcode, gameplay progress, or audible output.
- Keep GAME-02 pending and route the next step to replanning after this designed stop.

## Deviations from Plan

None. Work stayed within the declared 15-path allowance and the existing run bound. The ownership correction and the stronger current sanitizer evidence are documented in the validation record; no exclusions or timeouts were relaxed.

## Issues Encountered

- The C46 result is a designed R22 replan-required stop. Do not replay C45, reset the counter, infer a first event from the safe report, or begin another selected run before replanning.
- The original archive-test cause remains UNKNOWN. Earlier sanitizer batches that excluded storage/importer checks are historical; the final current-candidate gates reran those checks with no exclusions and passed.

No stubs or skipped tests were introduced. Null assignments found by the diff scan initialize guarded private state and are not placeholder implementations. The change adds no new network, authentication, filesystem, or schema trust boundary.

## User Setup Required

None.

## Next Phase Readiness

Plan 05-27 is complete at its designed R22 stop. Phase 05 and GAME-02 remain incomplete. No selected-media acceptance, attract/start state, audible-output result, or physical-hardware claim is made. The next GSD step is `$gsd-plan-phase 05 --ws first-playable-game --gaps`; do not start 05-28 before that replan resolves R22.

---
*Phase: 05-selected-mvs-boot*
*Completed: 2026-10-14*

## Self-Check: PASSED

The summary exists, and task-closeout commits `c068042`, `b9f6daa`, `c8f0e1c` plus the resolved repair commit `4c99656605781aea7eedec72502d495c3567d136` are ancestors of the current HEAD. Task receipts, Git history and the plan-path diff support the task count, commit count and plan base/head values. Token-use telemetry is unavailable; no exact token count is claimed.

## Orchestrator closeout

The post-wave owned Debug configure/build passed, and CTest passed 65/65 in 143.91 seconds with private archive diagnostics enabled and zero mismatch captures. This passing batch does not resolve the original archive cause. All earlier shared-table rows remain byte-identical; exactly one new observation records C46. No runtime source changed during this resumed execute step.

Independent receipt review confirmed the actual R22 classification and current sanitizer receipts. Its routing blocker is closed by the installed `halted` summary status; its unsupported token-telemetry warning is closed by removing that claim. The current STATE position is aligned with C46/R22. The native plan index has no ready plans and blocks 05-28 and 05-13 through 05-17 on 05-27. These are receipt corrections, not a fresh whole-phase verification or Plan 05-28's combined review. Phase 05 and GAME-02 remain incomplete; the next named step is gap planning under METHODOLOGY.md's fresh-evidence requirement.
