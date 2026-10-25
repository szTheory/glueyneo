---
phase: 05-selected-mvs-boot
plan: 26
subsystem: review-and-repair
tags: [mvs, independent-review, calendar, evidence-freshness, halted]
status: halted
routing: "replan-required (WR-01)"
requires:
  - phase: 05-selected-mvs-boot
    provides: 05-25 stopped loop code at R20 and C26
provides:
  - Recorded independent review of the exact 05-21, 05-22, 05-24 and 05-25 loop scope
  - Calendar invariant checks compare every defined member without observing padding
  - Explicit open importer-freshness finding and stop routing before later plans
affects: [05-27, 05-28, GAME-02]
actuals:
  tokens: 2615
  tasks: 3
  commits: 6
tech-stack:
  added: []
  patterns: [field-wise-state-invariants, bounded-review-repair, explicit-halt-routing]
key-files:
  created: [.planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-26-SUMMARY.md]
  modified: [tests/mvs/test_mvs.c, .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-VALIDATION.md]
key-decisions:
  - "Keep gate-weakening WR-01 open because both required repair files are outside 05-26; route to replanning without widening the allowance."
  - "Apply the explicit test-text-only single-commit exception to WR-02; preserve all defined calendar state checks and change no runtime behavior."
  - "Use the installed halted summary status so dependent plans are blocked; a stopped review plan does not qualify the phase."
requirements-completed: []
coverage:
  - id: D1
    description: Calendar bus-access invariants compare both complete arrays and all 15 scalar fields
    verification:
      - kind: integration
        ref: "ctest --preset sdk-debug -R '^(mvs_board_behavior|mvs_synthetic_trace)$' --output-on-failure --no-tests=error"
        status: pass
      - kind: integration
        ref: SDK ASan/UBSan 51/51 with the documented runtime_writable_storage exclusion
        status: pass
    human_judgment: false
  - id: D2
    description: Independent review outcome, every finding disposition and stop routing are recorded without changing the rerun table
    verification:
      - kind: other
        ref: 05-26-PLAN.md Task 2 outcome and Task 3 counter/control, review-record and G3 commands
        status: pass
    human_judgment: false
duration: 10min
completed: 2026-10-13
---

# Phase 05 Plan 26: Independent Review and Bounded Repairs Summary

**The independent loop review found two Warnings. Calendar test comparisons are repaired; the importer freshness gate needs undeclared files, so this plan stops with WR-01 open.**

## Performance

- Resumed execution: 10 minutes through the routing commit and acceptance checks; metadata handoff time is excluded.
- Resume started: 2026-10-13T21:52:43.370121+00:00; routing accepted: 2026-10-13T22:01:48.196552+00:00.
- Tasks: 3 accounted for. Task 1 was carried from its committed checkpoint; Task 2's independent review ran in the separate named review step, and this run recorded its outcome and executed Task 3.
- Task files modified: 2. Six plan-tagged commits exist before this summary, including checkpoint continuity commits; the separate review-report commit is listed below.
- Actual token estimate: realized test/validation diff characters divided by four, excluding the separately produced review report and administrative tracking; this is not a harness token count.

## Accomplishments

- Recorded the first independent fresh-context review of LOOP_BASE 5322a20a0bbb through REVIEW_HEAD 004dd065be10: 15 files, standard depth, 0 Critical, 2 Warnings, 0 Info. Current findings are WR-01 and WR-02; appended historical reports do not contribute to current counts.
- Replaced both whole-struct calendar comparisons with checks of the complete 6-byte time counter, complete 7-byte shift register and every scalar field. The defined-state invariants remain intact.
- Recorded WR-01 as open and gate-weakening, requiring tools/mvs/qualify_local_boot.py and tests/mvs/test_mvs_qualification.py. Both are outside the plan's declared repair set. No repair or risk acceptance was fabricated.
- Preserved C26, the byte-identical rerun table, the bound, budgets, goldens and unsupported output-3 control. No qualification run or guest-demanded item was added.

## Task Commits

| Task / evidence | Commit | Result |
|---|---|---|
| Task 1 scope, carried | 4b35ce0 | Exact review scope on the recorded green tree |
| Task 2 independent review, separate named step | 95ee7a04ada1 | 0 Critical, 2 Warnings, 0 Info |
| Task 2 outcome / RR_BASE | 5784c9b | `docs(05-26): record independent review outcome` |
| Task 3 test-text repair | 4ca685e | `fix(05-26): review finding WR-02` |
| Task 3 dispositions and stop | f3ebce3 | `docs(05-26): record review repairs and routing` |

The explicit test-text-only exception permits WR-02's single fix commit. No runtime RED/GREEN pair, runtime identity refresh or new primary-source behavior citation was needed because the runtime did not change.

## Verification

All implementation checks ran after the last test-source change at 4ca685e:

- Focused SDK tests: 2/2. A compiled C17 diagnostic using the exact struct/helper accepted differing padding with equal members and rejected all 28 member/array-element mutation controls. This establishes comparison coverage, not reproduction of the original compiler-dependent flake.
- Owned debug: 65/65, 117.33 seconds. Inventory: 30 fields, 10 compiled sources, no runtime mutable globals or callback owner mutation.
- SDK debug MVS/Z80/storage: 17/17, 6.64 seconds. Matrix-evidence controls, pinned Z80 source identity and unchanged MAX_RUN_CHUNKS check passed.
- Owned ASan/UBSan: 65/65, 126.59 seconds. SDK ASan/UBSan: 51/51, 123.72 seconds; only the documented runtime_writable_storage instrumentation-symbol exclusion. No sanitizer diagnostic or new exclusion.
- Counter/control checks: C26 within bound 35; 361 timing assertions and 39 neighbor tables preserved. The rerun table equals the scope-commit bytes. Review record and privacy checks passed; G3 passed after every new commit through routing (44 segment-3 commits).
- Independent focused repair review: PASS, no findings, over 5784c9b..4ca685e for tests/mvs/test_mvs.c against the calendar definition. Read-only source inspection; the reviewer did not rerun suites or inspect private media. This does not execute 05-28.
- Post-wave schema check: no drift. Codebase drift advisory: skipped because no STRUCTURE.md exists.

## Decisions Made

WR-01 cannot be fixed within this plan's allowance. The strongest alternative is a narrowly declared wrapper/test repair that binds freshness to the executed importer; it belongs in a reconciled subsequent plan. Silently trusting the override or expanding this plan's file set would defeat the recorded evidence boundary. WR-02 is fixed without changing guest behavior or reducing state coverage.

## Deviations from Plan

None in repair scope or routing. Execution resumed inline from the existing checkpoint rather than replaying Task 1 or rerunning the completed named code-review step. The plan's explicit test-text exception was used. The summary uses the installed `halted` status for the required stopped outcome and dependency blocking.

## Issues Encountered

- WR-01 remains open and blocks continuation.
- R20 at C26 remains the output-3 demand/control-ownership blocker. The withdrawn implementation remains absent; no C35 handoff exists.
- 25-SR-06 remains UNKNOWN. The retained initial archive-test failure is unexplained; the fresh full passes do not prove a fix.

## Next Phase Readiness

repair changes guest behavior: no

C unchanged; no rerun row added

independent reviewer: first round done (05-26), re-review at 05-28

Routing: replan-required (WR-01)

05-26 is stopped; Phase 05 and GAME-02 remain incomplete. 05-27 and every later plan were not started. Next command:

`$gsd-plan-phase 05 --ws first-playable-game --gaps`

Before creating another gap plan, obtain the fresh whole-phase goal assessment and reconciled gap ledger required by METHODOLOGY. Include WR-01, R20 and the carried uncertainty; do not plan from the unchanged stale verification report or treat summary counts as phase acceptance. 05-13's guest precondition remains unmet. No private selected qualification, hardware evidence or selected frontend behavior was established in this run.

## Self-Check: PASSED

Task artifacts, commit identities, current finding dispositions, test-text exception, fresh closeout counts, unchanged runtime/counter/control scope, privacy checks and the explicit stopped route were checked. This self-check qualifies the executed review/repair record; it does not close WR-01 or qualify Phase 05.
