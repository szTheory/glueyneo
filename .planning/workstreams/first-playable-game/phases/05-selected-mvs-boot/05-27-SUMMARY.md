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

## Current debug continuation — 2026-10-14

The authorized `phase05-z80-integration` debugging step repairs all five findings together. The captured WIP and original 63/65 result above remain historical evidence. Current repairs add before-transfer sound catch-up, explicit BIOS/cart source selection, relocated header staging, complete header identity, and fetched clock/partition evidence. Independent review rejected an initial reset-to-cart assumption: the pinned HC259 reset clears the selector to BIOS. Manifest/bundle v2 therefore appends a distinct audio BIOS region; v1 retains its six-entry read boundary and reports a missing source without substitution. Original synthetic programs test source switching, reset/watchdog behavior and instance isolation.

The direct sanitizer prerequisites also required repairs: test-only importer compilation now propagates THREAD flags; the earlier uninstrumented-zlib diagnosis was incorrect because the archive was instrumented and the helper omitted the flags; the storage audit retains its strict parser and compares production-source/option closure for a separate uninstrumented archive. A repeated unchanged-budget TSan timeout was traced to the aggregate duplicating the entire required standalone board workload; only that duplicate call was removed, preserving its standalone assertions and timeout. Initial failures remain recorded in the debug session.

Focused integrated tests, 128 fetched source rows and independent focused rereview pass. Full owned Debug 65/65, SDK Debug 52/52, owned ASan/UBSan 65/65, SDK ASan/UBSan 52/52, applicable TSan 15/15 and matrix 45 cases/1440 assertions pass without exclusions or changed timeouts. The final bounded Libretro legacy-source preflight was covered by the current full SDK Debug/owned ASan/TSan lanes and an affected SDK ASan rerun 4/4 after the full SDK ASan batch. Initial failed batches remain evidence, including the corrected v2 negative-version fixture.

Repair commit `4c99656605781aea7eedec72502d495c3567d136` passes clean runtime identity, 128 source rows, owned inventory and exact C45 controls. The original strict G3 postcommit findings remain evidence; the synchronized active Plan 25/27/28 owning G3 passes with the exact public-source disposition ledger, retaining global predicates and deletion rejection. The manager owns final contract review and documentation revision checks. These repairs do not close Task 2/3 or qualify selected media. C remains 45/50 and the shared table is unchanged. No C46, C45 replay, downstream plan or next named GSD step is authorized by this receipt. Plan 05-28 transcription and combined review await actual resumed 05-27 closeout. A compatible alternate private input is staged with originals retained and restrictive permissions; this is input readiness, not an executed qualification.

The debug session is resolved in place. Plan 05-27 remains incomplete 1/3 and Phase 05 remains incomplete. Next user-invoked command: `$gsd-execute-phase 05 --gaps-only --ws first-playable-game`. No named workflow was started.
