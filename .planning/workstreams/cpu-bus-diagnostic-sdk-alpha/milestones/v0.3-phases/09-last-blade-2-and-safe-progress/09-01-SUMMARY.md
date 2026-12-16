---
phase: 09-last-blade-2-and-safe-progress
plan: "01"
subsystem: emulator-qualification
tags: [mvs, lb2, retroarch, zip, 68000, callback-pcm]

requires: []
provides:
  - Genuine LB2 profile admission, bounded current-identity route evidence, and reached CPU-subset regressions.
  - Bounded MSX/LB2 archive candidate resolution with ambiguity, mutation, allocation, and concurrency coverage.
  - Identity-bound matched callback audio comparison with cumulative sample-count boundaries and exact shared-prefix PCM.
affects: [phase-09-plans-02-04, docs/audio-contract]

actuals:
  tokens: 360351
  tasks: 3
  commits: 91
plan_head_before: 3186e4fcb4e566a4df1a05f2975b743b22e835e7
plan_head_after: 00e26157673f92258a8eed026fb6e19f7ed66e50

tech-stack:
  added: []
  patterns:
    - Private, identity-bound local frontend receipts with no commercial media in tracked fixtures.
    - Guest-frame-aligned callback PCM with per-row counts retained as diagnostics and stable cumulative boundaries as acceptance gates.

key-files:
  created:
    - tools/mvs/bind_lb2_audio_route.py
    - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/09-last-blade-2-and-safe-progress/09-01-CHECKPOINT.md
  modified:
    - tools/mvs/qualify_local_lb2.py
    - tests/libretro/test_lb2_frontend.py
    - experiments/owned_cpu/cpu.c
    - src/host/mvs_archive.c
    - docs/mvs-media.md
    - docs/audio-contract.md

key-decisions:
  - "Keep the fixed Kaede/Moriya route, input schedule, 3600 guest rows, 3660 frontend frames, and 180-second child bound unchanged."
  - "Compare cumulative callback sample counts at the shared prefix, each 30-row block, the action suffix, and full window; retain exact prefix PCM and per-row diagnostics."
  - "Keep private media, captures, PCM, and identity receipts in the ignored local tree."

patterns-established:
  - "A route result is accepted only when fresh current evidence is bound to its media, core, configuration, tools, and ordered guest-frame inputs."
  - "Frame callback counts may redistribute across adjacent rows; accepted window boundaries must retain equal totals and the matched action suffix must differ."

requirements-completed: [LOAD-02, PLAY-02]
coverage:
  - id: D1
    description: "The selected LB2 profile loads through the pinned frontend and reaches the fixed first-match exchange."
    requirement: PLAY-02
    verification:
      - kind: integration
        ref: "Validated current-identity private Task 09-01-01 route receipt"
        status: pass
      - kind: unit
        ref: "libretro_lb2_route_contract"
        status: pass
    human_judgment: false
  - id: D2
    description: "Selected MSX and LB2 archive layouts normalize with bounded ambiguity handling."
    requirement: LOAD-02
    verification:
      - kind: integration
        ref: "mvs_import_contract and mvs_lb2_import_contract"
        status: pass
    human_judgment: false
  - id: D3
    description: "Matched action and omission runs provide aligned callback PCM evidence under the fixed 120-row route window."
    verification:
      - kind: integration
        ref: "Offline recomputation from preserved action/omission PCM and bound child receipts"
        status: pass
      - kind: unit
        ref: "tests/libretro/test_lb2_frontend.py"
        status: pass
    human_judgment: false

duration: "Multi-session; about 23h15m elapsed from the first plan commit to closeout, active time not measured"
completed: 2026-11-02
status: complete
---

# Phase 09 Plan 09-01: Last Blade 2 profile, route, archive bounds, and callback audio summary

**The selected LB2 ZIP now reaches a verified first-match exchange through the pinned frontend, and its matched 120-row callback audio pair passes the evidence-bound acceptance checks.**

## Performance

- **Duration:** Multi-session; about 23h15m elapsed from the first plan commit to closeout. Active time was not measured.
- **Started:** Exact GSD start timestamp was not retained; first task commit was 2026-11-01.
- **Completed:** 2026-11-02
- **Tasks:** 3
- **Files modified:** 34 in the measured Plan 09-01 diff.

## Accomplishments

- Added and validated the selected LB2 profile through ordinary pinned RetroArch loading, with ordered startup/selector evidence, a fresh Kaede/Moriya HUD, readiness, the fixed exchange, and post-exchange visual evidence.
- Completed finite MSX/LB2 archive candidate resolution and generated boundary, ambiguity, mutation, allocation-failure, and concurrency coverage while preserving the existing MSX contract.
- Bound action and omission runs to the same 120 guest rows. The original strict per-row comparison failure remains untouched; a separate private recomputation passes cumulative sample totals at the shared pre-action prefix, each 30-row block, action suffix, and full window, with exact shared-prefix PCM, nonempty blocks, and a nonempty differing action suffix.
- Added the reached 68000 subset forms needed by the actual route with focused CPU regressions and updated subset/oracle documentation.

## Task Commits

1. **Task 09-01-01: LB2 profile, route, and reached CPU subset** — route/profile work is recorded across the plan's RED/GREEN commits; final uncommitted CPU/runtime completion: `03f89137`.
2. **Task 09-01-02: bounded archive layouts and ambiguity rejection** — generated archive/import coverage and LB2 profile work, including `f403d3c0`, `1b44c6af`, and `28384ca1`.
3. **Task 09-01-03: matched callback PCM evidence** — initial comparison/capture work in `380c3981` and `955acb4d`; acceptance-boundary correction in `6fd31be1`.

## Files Created/Modified

- `tools/mvs/qualify_local_lb2.py` — fixed-bound local route/audio workflow, receipts, classifiers, and paired PCM comparison.
- `tools/mvs/bind_lb2_audio_route.py` — validates the private Task-01 route binding and matched audio child receipts.
- `experiments/owned_cpu/cpu.c` and `tests/owned_cpu/test_semantics.c` — narrow route-reached CPU subset and regressions.
- `tests/libretro/test_lb2_frontend.py` — generated route, capture, timing, identity, and callback-comparison contracts.
- `docs/mvs-media.md` and `docs/audio-contract.md` — accepted profile, archive, route, and callback evidence scope.
- `09-01-PLAN.md` and `09-01-CHECKPOINT.md` — current acceptance wording and workflow handoff.

## Decisions Made

- Kept the selected fighters, event order, active exchange, guest-row cap, frontend allowance, and wall-clock limit fixed.
- Accepted stable cumulative sample totals at defined frame-window boundaries while retaining per-row counts for diagnosis; the saved samples established the revised rule without a new frontend run.
- Kept the claim limited to submitted callback PCM. No physical playback, listener audibility, full-game, or broader sound-effects result is claimed.

## Deviations from Plan

### Evidence-driven in-scope fixes

The real route successively reached valid instructions and input paths that were absent from the initial owned diagnostic subset. Narrow CPU forms and additive P2 inputs were added with generated regressions, documentation, and updated source/state inventories. The fixed route target, input schedule, and run bounds were preserved.

The first matched PCM comparison also found a one-sample redistribution between adjacent callback rows despite equal cumulative totals at the required boundaries. The saved action/omission PCM was re-evaluated under the explicitly authorized boundary contract; the original failed receipt was preserved and no route was rerun.

## Verification

- `cmake --build --preset owned-debug` — passed; no rebuild work remained.
- Selected CTests: `mvs_import_contract`, `mvs_lb2_import_contract`, `libretro_lb2_route_contract`, `qualification_frontend_replay`, and selected owned CPU tests — 8/8 passed.
- `python3 -m unittest tests.libretro.test_lb2_frontend` — 143 tests passed.
- Python syntax validation and `git diff --check` — passed.
- Independent offline recomputation matched the bound post-hoc result and both child receipt identities. No emulator process remains running.
- The known CMake provenance lane remains a preserved unrelated failure; it was not re-pinned or rewritten to force a green result.

## Deferred Phase-Level Work

Plan 09-01 is complete and `LOAD-02`/`PLAY-02` are marked complete. Its profile/configuration identity contribution is recorded; full phase-level `STATE-05` compatibility remains open for later Phase 09 work. `FRONT-04` also remains open. Plans 09-02 through 09-04 have not started. The workstream's CMake provenance limitation remains recorded for later diagnosis. No Phase 08 acceptance or GUI evidence was reused.

## User Setup Required

None.

## Next Phase Readiness

The Phase 09 Plan 09-01 boundary is ready for handoff. After the user resumes the workflow, run `$gsd-execute-phase 09 --ws cpu-bus-diagnostic-sdk-alpha` to continue with Plan 09-02. Do not infer that Phase 09 itself is complete.

---
*Phase: 09-last-blade-2-and-safe-progress*
*Completed: 2026-11-02*

## Self-Check: PASSED

- The summary and Plan 09-01 checkpoint exist.
- The CPU and audio task commits listed above are ancestors of the current plan head.
