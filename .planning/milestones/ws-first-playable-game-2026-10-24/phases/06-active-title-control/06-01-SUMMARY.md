---
phase: 06-active-title-control
plan: "01"
subsystem: emulation-input
tags: [mvs, input, libretro, cmake, ctest]
requires: []
provides:
  - Additive per-instance held P1 direction and A-D control mask with active-low bus reads.
  - Classic RetroPad mapping and static Neo Geo hardware-line descriptors.
  - Original synthetic guest coverage for control reads, shared pixels and lifecycle boundaries.
affects: [06-02, 06-03, 06-04]
actuals:
  tokens: 6565
  tasks: 2
  commits: 4
  plan_head_before: 947b93d16af5f980915e7208ca5e041ca98551e0
  plan_head_after: d74088ea6faed8aeb2ad44ba12adf4c6175f0498
tech-stack:
  added: []
  patterns: [complete per-instance held mask, active-low P1 bus decode, static libretro input descriptors]
key-files:
  created:
    - .planning/workstreams/first-playable-game/phases/06-active-title-control/deferred-items.md
  modified:
    - include/glueyneo/glueyneo.h
    - src/instance.c
    - src/libretro/libretro_core.c
    - tests/mvs/test_mvs.c
    - docs/mvs-media.md
key-decisions:
  - "Preserve Coin1=1 and P1 Start=2; assign the eight P1 lines to mask bits 2-9 and active-low bus bits 0-7."
  - "Map RetroPad B/A/Y/X to Neo Geo P1 A/B/C/D and describe emulated hardware lines without claiming title-specific actions."
  - "Treat synthetic guest-to-pixel success as input-seam evidence only; GAME-03 remains pending active-title evidence."
patterns-established:
  - "The setter replaces the complete held mask; zero releases all input lines."
  - "Synthetic guests validate native P1 line values through bus reads and guest-visible output."
requirements-completed: []
coverage:
  - id: D1
    description: "The complete P1 held mask reaches active-low native MVS reads and a guest-written pixel response through native and callback consumers."
    requirement: GAME-03
    verification:
      - kind: integration
        ref: "ctest --preset owned-debug -R '^(mvs_board_behavior|mvs_callback_contract)$' --output-on-failure --no-tests=error"
        status: pass
      - kind: integration
        ref: "ctest --preset owned-debug -R '^(mvs_board_behavior|mvs_media_contract|mvs_callback_contract|libretro_callback|public_guest_negative_left)$' --output-on-failure --no-tests=error"
        status: pass
    human_judgment: false
duration: 17min
completed: 2026-10-20
status: complete
---

# Phase 06 Plan 01: Active Title Control Summary

**Per-instance P1 held controls now reach active-low MVS reads and guest-written pixels, with Classic RetroPad mapping and lifecycle evidence.**

## Performance

- **Duration:** 17 minutes
- **Started:** 2026-10-20T23:56:00Z
- **Completed:** 2026-10-21T00:13:06Z
- **Tasks:** 2
- **Files modified:** 6

## Accomplishments

- Added public UP/DOWN/LEFT/RIGHT/A/B/C/D mask bits while preserving Coin1 and P1 Start values. The native P1 word and high-byte reads now reflect active-low held lines while the DIP lane and existing mirrors remain intact.
- Extended the MVS RetroPad adapter to sample all eight P1 lines, map B/A/Y/X to Neo Geo A/B/C/D, and publish static descriptors using hardware-line names.
- Added original-guest checks for each line, simultaneous and opposing directions, multi-frame holds, explicit release, rejected-mask retention, reset/load/unload/reload and instance isolation. Documented the pinned source ancestry and kept title action meanings pending.

## Task Commits

1. **Task 1: Sample RIGHT through adapter, guest bus read and shared pixels** — `9262536` (RED test), `3b68591` (GREEN implementation).
2. **Task 2: Complete held-state and lifecycle controls** — `d095527` (test coverage), `d74088e` (documentation and deferred-items record).

## Files Created/Modified

- `include/glueyneo/glueyneo.h` — additive public P1 input constants and held-state contract.
- `src/instance.c` — active-low P1 control-byte value for byte, word and mirrored reads.
- `src/libretro/libretro_core.c` — Classic RetroPad mapping and static MVS input descriptors.
- `tests/mvs/test_mvs.c` — guest-to-pixel tracer and held-state/lifecycle regressions.
- `docs/mvs-media.md` — P1 line source, adapter mapping and evidence limits.
- `.planning/workstreams/first-playable-game/phases/06-active-title-control/deferred-items.md` — unrelated pre-existing source-register failures found by the full source checker.

## Decisions Made

- Preserved the existing Coin1=`0x1` and P1 Start=`0x2` mask values. Allocated UP through D as `0x4` through `0x200`, matching the selected active-low line positions at `$300000`.
- Kept adapter labels at the hardware-line level. RetroArch owns physical-device bindings and remapping; selected-title A/B/C/D action meanings remain unverified.
- The pinned MAME source is differential emulator evidence, not a claim of physical-board truth.

## TDD Gate Compliance

- Task 1 RED commit `9262536` made `mvs_callback_contract` fail at the intended guest-to-pixel assertion. `gsd-tools check tdd-red-evidence` returned `RED_EVIDENCE_OK`. GREEN commit `3b68591` implemented the path; the task verification and tracer re-run each passed both selected CTests.
- Task 2 expanded boundary and lifecycle assertions passed on their first run against the already committed implementation. Review found no missing runtime behavior to repair, so no artificial failing test or production change was added for that task.

## Deviations from Plan

None. The task 2 checks confirmed the completed runtime behavior; no additional state or bus defect was demonstrated.

## Verification

- `cmake --preset owned-debug && cmake --build --preset owned-debug && ctest --preset owned-debug -R '^(mvs_board_behavior|mvs_callback_contract)$' --output-on-failure --no-tests=error` — passed 2/2, including the tracer re-run.
- `cmake --build --preset owned-debug && ctest --preset owned-debug -R '^(mvs_board_behavior|mvs_media_contract|mvs_callback_contract|libretro_callback|public_guest_negative_left)$' --output-on-failure --no-tests=error` — passed 5/5.
- Full owned-debug configure/build/CTest — passed 67/67; total test time 175.92 seconds.
- Pinned source row S41 passed an isolated `check_sources.py` validation against the immutable MAME revision and recorded SHA-256. The full source-table command still reports unrelated pre-existing malformed or stale rows; they are listed in `deferred-items.md`.

## Issues Encountered

The complete source-register checker validates all rows in `docs/mvs-media.md`, so it reports pre-existing issues outside S41. The new P1 row passes independently and the existing `mvs_media_contract` test passes. No runtime defect, dependency change or new threat surface was found.

## User Setup Required

None.

## Next Phase Readiness

Plan 06-01 is complete. Its input seam is ready for Plan 06-02, but GAME-03 remains pending until the later active-title and frontend evidence establishes actual movement and firing response. No private gameplay claim is made by this plan.

## Self-Check: PASSED

All six plan artifacts and all four task commits exist in the current history.

## Current coverage reconciliation — 2026-10-23

Only the coverage-routing metadata above was refreshed after Plan04 closeout.
The synthetic seam is machine-observable; the later current strict-equivalent
receipt validates the bounded native/frontend scene and its frozen semantic
reference ancestry. Earlier missing later-plan evidence is therefore no longer
a reason to request human repetition. Historical results and limitations below
remain point-in-time records; no old failure or receipt was changed.
