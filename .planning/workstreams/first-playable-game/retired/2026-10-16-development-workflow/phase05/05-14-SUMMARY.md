---
phase: 05-selected-mvs-boot
plan: 14
subsystem: mvs-input
status: complete
tags: [mvs, input, libretro, qualifier, freshness]
requires:
  - phase: 05-29
    provides: native MVS synthetic and qualification foundation
provides:
  - Versioned coin/Start API and BIOS P1 indication observation
  - MVS adapter frame/input execution and bounded scripted qualification
  - Byte-bound importer and native qualifier freshness
  - Explicit selected-check non-attempt pending retained acceptance owner
affects: [05-33, 05-13, 05-15]
actuals:
  tasks: 3
  commits: 16
tech-stack:
  added: []
  patterns: [per-instance inputs, source-qualified guest observation, executable identity checks]
key-files:
  created:
    - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-14-CLOSEOUT-REVIEW.md
  modified:
    - include/glueyneo/glueyneo.h
    - src/instance.c
    - src/mvs/mvs_protocol.c
    - src/sdk_private.h
    - src/libretro/libretro_core.c
    - tests/consumers/check_package.py
    - tests/mvs/test_mvs.c
    - tests/mvs/test_mvs_qualification.py
    - tools/mvs/mvs_qualify.c
    - tools/mvs/qualify_local_boot.py
    - docs/mvs-media.md
    - docs/rights-inventory.md
key-decisions:
  - Source-semantic BIOS P1 indication plus transfer is distinct from game acceptance and credit deduction.
  - Selected qualification stays unattempted in this synthetic implementation plan.
  - Both qualifier executables must rebuild and retain their captured byte identities before execution.
requirements-completed: []
coverage:
  - id: P14-API
    description: Synthetic coin and Start inputs with per-instance rejection/reset and BIOS P1 indication controls
    verification:
      - kind: integration
        ref: ctest --preset sdk-debug (affected 34/34) and ctest --preset owned-debug (67/67)
        status: pass
    human_judgment: false
  - id: P14-ADAPTER
    description: Synthetic MVS adapter frames and one fixed BIOS indication log; existing public fixture callbacks retained
    verification:
      - kind: integration
        ref: mvs_callback_contract and libretro_callback in passing 34/34 and 67/67 batches
        status: pass
    human_judgment: false
  - id: P14-SCRIPT
    description: Bounded synthetic scripted input, exact response tokens and refusal of stale runner substitutions
    verification:
      - kind: integration
        ref: mvs_import_contract positive 40/40; mutation 23/23; actual --check-fresh
        status: pass
    human_judgment: false
duration: 18min resumed closeout
completed: 2026-10-15
---

# Phase 05 Plan 14 Summary

**Coin/Start inputs now drive the synthetic MVS guest and expose a source-qualified BIOS P1 indication through native, libretro and bounded qualification consumers.**

## Accomplishments

- Retained Tasks 1/2 implement the additive versioned input/progress API, input register mapping, per-instance reset/isolation, adapter emulated frame execution and a single generic indication log. The black adapter buffer remains explicitly separate from Phase06 game rendering.
- CR-01 is repaired by fresh BIOS-region P1 flag writes between the latest Start edge and PLAYER_START fetch; timer-only polling, stale/cleared/cartridge flags and lane/epoch controls prevent the original false positive. No arbitrary-BIOS causal, post-return game acceptance, credit or physical-board claim is made.
- Task3 supplies the bounded native script, two-token response whitelist and executable freshness controls. Same-run full-entry review found and closed CR-02 through byte-bound rebuilding and rechecks of both the importer and native qualifier. The selected check is explicitly unattempted under this plan's reordered contract.

## Task Commits

| Task | Retained implementation and follow-up |
|---|---|
| 1: API and synthetic guest | 9209039; CR-01 repair fb5078a and rights800e49f |
| 2: Adapter frames and input | RED b1b44ef; implementation a9465d2; predicate consumer repair fb5078a |
| 3: Native script, freshness and closeout | 72cfef9; CR-02 repair9c556c2; rights191c811; this completion receipt |

Original implementation entry: `2eeb938084822e70abe003e75cd081377891400e`.
Resumed execution entry: `daa722583bf7a2975b47e3a3d99b4d99fee0c4b0`.
Final source/rights head before metadata: `191c811abc18ae3118d8908a883681e084980e52`.

## Verification

- Required owned Debug integration: **67/67**,156.23s, after source/rights commits; no archive mismatch capture.
- Initial SDK affected batch:34/34,171.53s. After the Python-only repair:positive40/40,mutation23/23 and affected CTest2/2,170.31s; qualification_runner177/177. No C/C++ source changed in this closeout.
- SDK matrix after repair:46cases/1,440assertions/10laneexecutions,27.594825s; actual freshness command passes.
- Source gate141rows (unchanged table); exact committed G3 218commits/196digests/49names/0guestPCs; HEAD public scan zero findings/50rightsrows; docs gate exit0. Dated VALIDATION owns exact receipt boundaries.
- Independent full-entry review, repair re-review and committed identity addendum:zero current findings. Historical05-14-REVIEW.md and CR-02 finding are retained as provenance; current verdict is05-14-CLOSEOUT-REVIEW.md.

## Deviations from Plan

The previous authorized debug step repaired CR-01 without closing this plan.
This resume preserved those commits and completed their remaining closeout.
Same-run review found CR-02 in the already-declared wrapper/test/docs paths;
its regression and repair remained in scope. Transient old test-fixture failures
and an interrupted stale affected run are retained locally and do not count as
passing receipts. No budgets, goldens, source predicates or acceptance gates
were relaxed.

## Selected Result and Next Readiness

native scripted start not attempted: GAME-02 Pending

Plan05-14 is complete for its synthetic implementation and explicit selected
non-attempt contract. It closes no full selected-game requirement. MEDIA-02
remains Complete; MEDIA-03/04/GAME-02 remain Pending, with all security statuses
unchanged. Phase05 remains incomplete. No selected input, app or hosted action
occurred; C47 is unchanged and C48 remains unspent. The ready dependency is
Plan05-33, within the same authorized execute-phase step. Its full gates,
exclusive reservation, exact-tree independent review and unchanged acceptance
predicate remain required before a counted launch or continuing handoff.

## Self-Check: PASSED

Retained task commits and current source/rights commits exist on this branch;
all named files exist; mandatory checks and same-run independent review passed;
no selected result or requirement completion is fabricated. Unrelated worktree
changes remain excluded. Native summary/coverage classification and final
metadata content checks are verified before downstream dispatch.
