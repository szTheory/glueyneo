---
phase: 05-durable-mvs-backup-ram
plan: "02"
subsystem: native-save
tags: [C17, backup-ram, receipts, lifecycle, Unity, CTest]
plan_head_before: 767be303ab5db6fb5ff0b0b407fb6e593a739a63
plan_head_after: be9b6323a1a39e52485e7070996de83d1a56751e
commits: 4

# Dependency graph
requires:
  - phase: 05-durable-mvs-backup-ram
    plan: "01"
    provides: Native save envelope and receipt contract
provides:
  - Exact save receipt and nonwrapping lineage regressions
  - Checked MVS load, unload, and destroy lifecycle with failure-atomic replacement
  - Reset, restore, import, and allocation-failure ownership tests
affects: [05-03, 05-04, native-save-host]

# Actuals use the plan estimate scale: changed diff characters / 4.
actuals:
  tokens: 36500
  tasks: 2
  commits: 4

# Tech tracking
tech-stack:
  added: []
  patterns: [stage candidate initialization before ownership replacement, checked destructive lifecycle policy]

key-files:
  created:
    - tests/sdk/test_save.c
    - tests/sdk/test_save_lifecycle.c
    - tests/sdk/save_fixture.c
    - tests/sdk/save_fixture.h
    - tests/sdk/save_controls.py
  modified:
    - include/glueyneo/glueyneo.h
    - src/instance.c
    - src/sdk_private.h
    - CMakeLists.txt
    - tests/sdk/test_save_process.py
    - docs/native-save.md
    - docs/ownership-and-errors.md

key-decisions:
  - "Keep test-only lineage seeding and stale-clean bypass hooks private to SDK test builds."
  - "Perform every fallible candidate initialization step before replacing the current machine."
  - "Require explicit host resolution for destructive transitions unless the caller selects the explicit discard policy."

patterns-established:
  - "Checked lifecycle transitions report whether pending core SRAM was discarded without claiming durable host completion."
  - "A failed replacement preserves the prior machine, SRAM backing, continuation, and receipt eligibility."

requirements-completed: []

# Coverage metadata
coverage:
  - id: D1
    description: Exact receipt ordering, rejection atomicity, and nonwrapping save lineage are exercised through the public save API.
    requirement: SAVE-02
    verification:
      - kind: unit
        ref: "ctest --preset sdk-debug --no-tests=error -R '^sdk_save_(api|receipts|lifecycle)$' --output-on-failure"
        status: pass
    human_judgment: false
  - id: D2
    description: Reset and restore ownership plus checked load, unload, and destroy preserve a usable machine on rejected transitions.
    requirement: SAVE-03
    verification:
      - kind: unit
        ref: "tests/sdk/test_save_lifecycle.c; sdk_save_lifecycle"
        status: pass
      - kind: integration
        ref: "ctest --preset sdk-debug --no-tests=error -R '^sdk_state_(continuation|controls)$' --output-on-failure"
        status: pass
    human_judgment: false
  - id: D3
    description: Native save documentation and its contract checker agree on ownership, host ordering, measured blocks, and error behavior.
    verification:
      - kind: unit
        ref: "python3 tests/sdk/test_save_process.py --mode docs --runner build/sdk-debug/sdk_save_process"
        status: pass
    human_judgment: false

# Metrics
duration: 44min
completed: 2026-10-26
status: complete
---

# Phase 05 Plan 02: Durable MVS backup RAM Summary

**Native save receipts now reject stale ownership, while checked lifecycle transitions preserve the usable machine on failure.**

## Performance

- **Duration:** 44 minutes
- **Started:** 2026-10-26T22:47:23Z (execution session start)
- **Completed:** 2026-10-26T23:31:46Z
- **Tasks:** 2
- **Files modified:** 12

## Accomplishments

- Added public checked load, unload, and destroy APIs with explicit require-resolved and allow-discard policies. The discard result reports pending core SRAM loss and makes no durable-completion claim.
- Staged candidate validation, allocation, and initialization before replacement. Failed candidates preserve the old machine, guest continuation, SRAM bytes/backing address, and receipt eligibility.
- Added receipt regressions for stale, duplicate, reordered, foreign, and recreated-address ownership; equal-byte restore; counter exhaustion; reset/watchdog retention; startup-import closure; malformed state; and failed replacement.
- Documented save ownership and host ordering. The docs checker validates ownership, error handling, envelope and measured-block rules.

## Task Commits

1. **Task 1 RED:** `86f2d044` — Add failing durable save ownership regressions.
2. **Task 1 GREEN:** `ff8f64d0` — Verify save API boundaries and receipt controls.
3. **Task 2 RED:** `29e2c5eb` — Add failing save lifecycle regression.
4. **Task 2 GREEN:** `be9b6323` — Add checked save lifecycle transitions.

The four task commits are measured from `767be303ab5db6fb5ff0b0b407fb6e593a739a63` to `be9b6323a1a39e52485e7070996de83d1a56751e`. The plan metadata is committed separately after this summary and the workstream state/progress update.

## Files Created/Modified

- `include/glueyneo/glueyneo.h`, `src/instance.c`, `src/sdk_private.h` — public checked lifecycle policy/API and private test hooks.
- `tests/sdk/test_save.c`, `tests/sdk/test_save_lifecycle.c`, `tests/sdk/save_fixture.c`, `tests/sdk/save_fixture.h`, `tests/sdk/save_controls.py` — save transfer, receipt, lifecycle, and negative-control witnesses.
- `CMakeLists.txt`, `tests/sdk/test_save_process.py` — test registration and process/docs contract checks.
- `docs/native-save.md`, `docs/ownership-and-errors.md` — native save ownership and transition behavior.

## TDD Gate Compliance

- Task 1 RED record: `build/sdk-debug/05-02-task1-unittest-red-evidence.json`. `gsd_run check tdd-red-evidence` returned `RED_EVIDENCE_OK`; `test_receipt_pending` reached the planned `save.pending-newer` assertion after 24 prior assertions. The stale-clean mutation caused dirty SRAM to be observed as clean, the intended failure.
- Task 2 RED record: `build/sdk-debug/05-02-task2-unittest-red-evidence.json`. The same gate returned `RED_EVIDENCE_OK`; `test_repeated_baseline_import` reached `save.lifecycle.repeated-pre-execution-import`, where the second valid baseline import returned `GN_STATUS_INVALID_STATE` (2), the intended failure.
- GREEN verification passed at committed source `be9b6323`. Both failures were retained as local ignored build evidence; neither test oracle nor acceptance criteria were weakened.

## Executed Checks

- `cmake --preset sdk-debug && cmake --build --preset sdk-debug --parallel 4` — passed.
- `ctest --preset sdk-debug --no-tests=error -R '^sdk_save_(api|receipts|lifecycle)$' --output-on-failure` — 3/3 CTests passed. Direct Unity counts: API 3 cases / 179 assertions; receipt positive 3 / 116; named stale-clean negative control 1 / 25; lifecycle 5 / 333.
- `ctest --preset sdk-debug --no-tests=error -R '^sdk_state_(continuation|controls)$' --output-on-failure` — 2/2 CTests passed.
- `python3 tests/sdk/test_save_process.py --mode docs --runner build/sdk-debug/sdk_save_process` — 10/10 documentation checker cases passed; outputs cover docs API (62), contradiction (3), envelope (12), host order (32), measurements (10), missing requirements (3), ownership (34), and required measured block (1).
- `git diff --check` — passed.

## Failure and Resource Evidence

- The named negative control is `save.pending-newer`. With the hooks-only stale-clean bypass armed, the ordinary receipt test fails that assertion because a rejected stale ACK clears dirty state. The bypass is test-build-only and not declared in installed headers.
- Candidate replacement OOM sweep: 14 injected allocator failpoints rejected the candidate; the next allocation index (15) allowed success. Each failure retained the original machine, SRAM, backing address, pending state, receipt eligibility, and balanced allocator live-allocation/live-byte counters.
- Full state restore staging: 3 OOM points were exercised (2 C state allocations and 1 YM staging allocation). Failures retained the target guest state/data, SRAM ownership, backing, and receipt state.

## Decisions Made

- A repeated validated baseline import is accepted only before the target executes its first guest instruction; reset does not reopen that startup window.
- Checked replacement and lifecycle operations stage fallible work before modifying caller ownership.
- Counter seeds and stale-clean mutation stay in private SDK test hooks; they are not public API or serialized state.

## Deviations from Plan

**1. Corrected the local plan commit ledger base.** The existing ignored ledger pointed to an earlier 05-01 commit and measured 826 historical commits. The dispatch explicitly pinned this plan start at `767be303`; after the sandbox denied the initial local metadata write, approved escalation updated only `.git/gsd-plan-head-before-05-02`. The measured plan range is four task commits. No tracked code was changed for this correction.

**2. Updated save contract documentation and process/docs assertions.** These companion files were needed to keep public lifecycle behavior and the native host contract aligned with the implementation and are included in the task commits.

## Issues Encountered

The first plan-ledger write was denied because `.git` metadata is outside the workspace write root. A narrowly scoped escalation succeeded; no files outside the repository's Git metadata and tracked plan outputs were changed by this step.

## Limitations and Next Phase Readiness

This plan proves native SDK receipt and lifecycle behavior on the `sdk-debug` configuration. It does not complete fresh-process guest-consumption or frontend persistence acceptance; broader SAVE requirements remain pending until Phase 05 acceptance. Windows/MSVC execution remains unverified. Plan 05-03 can now test host transitions against the checked lifecycle contract.

Next command: `$gsd-execute-phase 05 --ws cpu-bus-diagnostic-sdk-alpha`.

## Known Stubs

- `src/instance.c:956` — RTC serial interrupt-output commands 12–14 remain unsupported; the comment cites an upstream TODO. This pre-existing hardware gap is outside Plan 05-02 save ownership scope and does not prevent this plan's goal.

---
*Phase: 05-durable-mvs-backup-ram*
*Plan: 02*
*Completed: 2026-10-26*

## Self-Check: PASSED

- Summary file exists at the required workstream phase path.
- All four measured task commit hashes are ancestors of the plan metadata head.
- New save API and lifecycle test files exist.
- SAVE-01 through SAVE-04 remain pending in REQUIREMENTS.md; no requirement completion was applied.

## Post-wave integration and review closeout

The initial task evidence above remains bound to `be9b6323`. Post-wave review
found and repaired the host-resolution discard barrier, pre-write manifest and
nested-region alias validation, and the checked v3 version gate in `971028a1`.
A focused repair review found the malformed-count alias edge; `46e6242b` fixes
it and tests both output kinds against every region at normal, capacity+1 and
SIZE_MAX counts. Final lifecycle coverage is 6 cases / 449 assertions. All
source findings are closed by independent review; original reports remain
unchanged under history with supersession links.

The broader configured gate initially failed 5/97 checks (92 passed, exit 8).
[Review repairs and affected reruns](05-02-REVIEW-FIX.md) preserve those failures,
the export-contract and parser repairs, the exact source-manifest refresh and
the stale cross-build identity correction. Debug aggregate board timeouts were
investigated with bounded timing probes, then repaired as a six-case harness
partition preserving all 30 original subchecks and unchanged 180-second limits.
The runtime and identity implementation are unchanged by that harness repair.
The [timing record](05-02-BOARD-TIMING.md) preserves measurements and uncertainty.

At source `508c3de6`, final affected save/process, continuation/control/exchange
and static/shared package checks passed **12/12** (including one sound fixture
prerequisite); process/docs checker **10/10**, matrix/registration **12/12**,
board partitions **6/6**, export unit tests **14/14**, owned inventory passed.
No later full-suite green claim is made. The [current lifecycle review](05-02-REVIEW.md)
and [board repair review](05-02-BOARD-REVIEW.md) record independent review scope.

Plans 05-01 and 05-02 are executed (**2/4**). Phase 05 and SAVE-01–04 remain
incomplete. Under the installed ready-wave gate, plans 05-03 and 05-04 were not
ready at this invocation's discovery and were not dispatched. Next invocation:
`$gsd-execute-phase 05 --ws cpu-bus-diagnostic-sdk-alpha`, selecting 05-03.
