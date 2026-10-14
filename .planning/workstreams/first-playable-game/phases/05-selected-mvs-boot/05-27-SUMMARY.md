---
phase: 05-selected-mvs-boot
plan: 27
subsystem: testing
tags: [mvs, qualification, recovery, sound, package]
requires:
  - phase: 05-selected-mvs-boot
    provides: Completed 05-29 recovery and retained counted C27-C45 observations
provides:
  - Captured sound-integration candidate, failing package consumers, and independent review
actuals:
  tasks: 1
plan_head_before: 9ad6858aacd65bfabbe0cae556f95c651ede0b6f
plan_head_after: 58302351d4b78dbcdadca8b48a932b7a794fd761
requirements-completed: []
key-files:
  created:
    - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-27-SOUND-REVIEW.md
  modified:
    - CMakeLists.txt
    - src/instance.c
    - src/mvs/mvs_bus.c
    - src/sdk_private.h
    - tools/sdk_evidence.py
    - tests/mvs/test_mvs.c
coverage:
  - id: D1
    description: Sound candidate is preserved at C45 with a passing focused test and captured failing package consumers.
    requirement: GAME-02
    verification:
      - kind: unit
        ref: mvs_board_behavior sound-command regression
        status: pass
      - kind: integration
        ref: sdk_package_docs_static and sdk_package_docs_shared
        status: fail
      - kind: integration
        ref: C46 selected qualification and current-candidate sanitizer closeout
        status: unknown
    human_judgment: false
    rationale: Deterministic package failures and open independent review findings block this candidate; no human confirmation can pass them.
status: blocked
updated: 2026-10-14
---

# Phase 05 Plan 27: Sound integration blocked at C45

Task 1 is complete. Task 2 is blocked; Task 3 remains incomplete for the current candidate. Phase 05 and GAME-02 remain incomplete. No C46 qualification or C45 replay occurred. C remains 45/50, MAX_RUN_CHUNKS remains 256, and the shared rerun table is unchanged.

## Captured implementation and actual failure

The sound regression RED is committed as `4155acb`. Its intended guest-write assertion failed after fixture setup and the installed classifier accepted its JUnit evidence. The candidate is preserved in WIP commit `5830235`; it is not a qualified GREEN or a completed sound integration. The focused MVS board test passes, including an executed synthetic Z80 NMI command/read/reply path. Full owned Debug is **63/65**: `sdk_package_docs_static` and `sdk_package_docs_shared` fail because the relocated source project omits the vendored Z80 header tree.

`tests/consumers/check_package.py::stage_documentation_project` must stage `third_party/chips` with its notice. That helper is outside this plan's fixed 15 paths. No outside-scope source change, test exclusion, budget/golden change, or gate waiver was made. The missing header is a captured implementation dependency, distinct from the earlier incorrect documentation-ownership R20.

## Independent review and gate state

[05-27-SOUND-REVIEW.md](05-27-SOUND-REVIEW.md) reviews the exact preserved candidate: three blockers and two warnings, all open.

| Finding | State |
|---|---|
| BL-01: catch up Z80 time before command/reply bus access | Open; current stepping occurs after the completed main-CPU instruction |
| BL-02: connect the per-instance audio source selection to the Z80 ROM map | Open; required source bytes and profile support must be checked, never defaulted silently |
| BL-03: stage the vendored header tree for relocated static/shared documentation builds | Open; concrete failed tests and owning helper captured |
| WR-01: include both runtime dependency headers in source/dirty identity | Open |
| WR-02: fetch/cite the clock-ratio source and test partitioned timing | Open; the candidate's arithmetic is not a hardware-timing qualification |

Fresh parent checks on the candidate passed focused `mvs_board_behavior` 1/1, owned inventory (30 fields/10 sources), and exact C45/control guard (361 timing assertions, 51 neighbor tables). The executor also recorded passing SDK selected tests, matrix evidence, candidate identity, qualifier freshness, and source/host-call checks. Full G3 passed after WIP preservation with zero findings. These checks do not close the two package failures or the independent findings. Earlier 65/65 and 51/51 sanitizer outcomes belong to the pre-sound revision in the historical receipt, not this candidate; the now-applicable conditional TSan lane has not qualified this candidate.

## Receipt and work preservation

[05-27-STOP-REVIEW.md](05-27-STOP-REVIEW.md) independently corrected the premature C45 R20: Z80-ADMISSION.md is explicitly deferred to 05-28 and was never a required edit during 05-27. The premature 3/3 receipt and prior row/commit crosswalk remain byte-identical in [the historical receipt](history/05-27-2026-10-14-c45-premature-stop.md). The subsequent attempt exposed the actual packaging boundary above. Original archive causes remain independently UNKNOWN.

The candidate, RED evidence, exact package-failure logs and source/control checks are retained in a private preservation bundle outside Git. The candidate is also committed as WIP, so it is reviewable without discarding work. Automatic approval review rejected withdrawing the uncommitted candidate because it considered that a discard without explicit authorization; no retry through another route was made. Preserving the work through the authorized GSD SDK left no runtime work uncommitted. No push or release occurred.

Token-use telemetry is unavailable; no character-count-derived token figure is treated as measured usage. The original plan base/preparation ancestry and all prior counted observations remain retained.

## Next authorized workflow

$gsd-debug "Phase 05 Z80 integration blockers" --ws first-playable-game

This proposed debug step should repair the captured package/runtime/identity/source findings together, then recheck the affected gates before any C46 run. Do not create another plan from the old phase verdict or replay 05-29/C45. Plan 05-28 transcription, rights and combined independent review remain pending actual 05-27 closeout. Later phase/selected-media acceptance remains unqualified.
