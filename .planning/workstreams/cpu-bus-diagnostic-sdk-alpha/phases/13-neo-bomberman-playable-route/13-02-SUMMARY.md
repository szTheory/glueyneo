---
phase: 13-neo-bomberman-playable-route
plan: "02"
subsystem: emulation-harness
tags: [neo-bomberman, qualification, libretro, retroarch, replay, ctest, receipt]

# Dependency graph
requires:
  - phase: 11-generic-mvs-media-admission-and-verified-manifests
    provides: admitted generic GNMV v3 Neo Bomberman bundle
  - phase: 12-last-resort-playable-route
    provides: bounded actual-route driver pattern (readiness, manifest, receipt, chip window)
  - phase: 13-neo-bomberman-playable-route
    plan: "01"
    provides: ORI.L and PC-indexed OR route blockers cleared, 3600-frame native probes
provides:
  - bounded tools/mvs/qualify_local_neobomberman.py driver reusing retroarch_smoke and replay_route
  - 1801-mask deterministic Neo Bomberman schedule and path-free preparation plan
  - named mvs_qualify_local_neobomberman CTest
  - HEAD-built observation and plain Release cores
  - clean 120-frame short replay receipt (schedule-end, null fault)
affects: [13-neo-bomberman-playable-route, 14-generalized-cpu-board-coverage]

actuals:
  tokens: 12734
  tasks: 2
  commits: 1
  plan_head_before: d576d974db40fdc63258c643383400bfa2aa11f4
  plan_head_after: 3e081e9c71f96cefc9f2f2f22fef0d7ff9b4e6e5

tech-stack:
  added: []
  patterns:
    - thin per-title driver mirrors the verified Last Resort driver and reuses existing primitives
    - process-local deterministic schedule with origin-relative chip-window aggregation
    - fail-closed private manifest/schedule bounds and path-free receipts

key-files:
  created:
    - tools/mvs/qualify_local_neobomberman.py
    - tests/mvs/test_qualify_local_neobomberman.py
  modified:
    - CMakeLists.txt

key-decisions:
  - "Added a self-contained Neo Bomberman driver rather than parameterizing the verified Last Resort driver; the Last Resort driver and its rights rows stay byte-identical to HEAD."
  - "Kept the Last Resort route masks but named them RIGHT_BOMB_MASK/LEFT_BOMB_MASK to express the Neo Bomberman movement/bomb intent; offsets remain coin@1-8, start@599-606, right+bomb@900-939, left+bomb@1150-1189, right+bomb@1400-1439."
  - "prepare writes build/phase13/neobombe-schedule.json and a path-free neobombe-plan.json with launch_authorized:false; no frontend is launched."
  - "Rebuilt both Release cores from HEAD and confirmed the observation core replays the generic bundle to schedule-end in 120 frames with a null fault line."

patterns-established:
  - "Per-title bounded route driver: mirror the verified pattern, reuse retroarch_smoke/replay_route, keep private inputs ignored and receipts path-free."
  - "Tracer feedback gate: re-run the full automated verify chain after the driver slice before expanding to build/replay work."

requirements-completed: []

coverage:
  - id: D1
    description: "The driver builds a 1801-mask schedule with the neutral bootstrap and the frozen coin/start/movement/bomb windows, and emits movement-only route events that never target the horizon."
    requirement: PLAY-04
    verification:
      - kind: unit
        ref: "python3 tests/mvs/test_qualify_local_neobomberman.py (RouteMaskTests)"
        status: pass
    human_judgment: false
  - id: D2
    description: "prepare writes the deterministic schedule and a path-free plan with launch_authorized:false and never launches a frontend."
    requirement: PLAY-04
    verification:
      - kind: unit
        ref: "PrepareTests and python3 tools/mvs/qualify_local_neobomberman.py prepare --manifest local/qualification/phase13/neobombe-manifest.json --output build/phase13"
        status: pass
    human_judgment: false
  - id: D3
    description: "The manifest loader fails closed on symlinks, outside paths, unknown keys and out-of-bound frames; readiness is freshness-bound and unconfirmed/stale records are refused; locked/unknown sessions and missing --ready block launch."
    requirement: PLAY-04
    verification:
      - kind: unit
        ref: "ManifestTests, ReadinessTests, RunRefusalTests, ScheduleVerificationTests"
        status: pass
    human_judgment: false
  - id: D4
    description: "The chip window aggregates origin-relative per-frame deltas and rejects silent/empty windows."
    requirement: PLAY-04
    verification:
      - kind: unit
        ref: "ChipWindowTests"
        status: pass
    human_judgment: false
  - id: D5
    description: "The new driver is registered in CTest and the generic bundle is accepted by the selected-route validator."
    requirement: PLAY-04
    verification:
      - kind: integration
        ref: "ctest --test-dir build/owned-debug-isolated -R '^mvs_qualify_local_neobomberman$' and SelectedBundleTests"
        status: pass
    human_judgment: false
  - id: D6
    description: "Both Release cores rebuild from HEAD and the observation core replays the generic Neo Bomberman bundle for 120 frames to schedule-end with a null fault line."
    requirement: PLAY-04
    verification:
      - kind: integration
        ref: "tools/mvs/replay_route.py replay against build/phase13/smoke-schedule.json"
        status: pass
    human_judgment: false

# Metrics
duration: ~15min
completed: 2026-12-14
status: complete
---

# Phase 13 Plan 02: Bounded Neo Bomberman Driver and Short Replay Summary

Added a bounded Neo Bomberman route driver that reuses the proven `retroarch_smoke` and `replay_route` primitives, registered its unit suite in CTest, rebuilt both Release cores from HEAD, and proved the observation core replays the generic bundle for 120 frames to a clean path-free receipt.

## Performance

- **Duration:** ~15 min
- **Started:** 2026-12-14 (session)
- **Completed:** 2026-12-14
- **Tasks:** 2
- **Files modified:** 3 (2 created, 1 modified)

## Accomplishments

- Created `tools/mvs/qualify_local_neobomberman.py` mirroring the verified Last Resort driver: bounded manifest load, 1801-mask schedule builder, movement-only route events, readiness/session/stacked-launch refusal, path-free prepare plan and receipt aggregation.
- Kept the Last Resort driver and its `docs/rights-inventory.md` rows byte-identical to HEAD, enforced by the `git diff --exit-code` and HEAD-row guard.
- Added `tests/mvs/test_qualify_local_neobomberman.py` (42 tests) covering masks, capture predicates, manifest rejection, readiness freshness, chip-window aggregation, schedule binding, run refusal, path-free errors, prepare no-launch, route guard and generic bundle acceptance.
- Registered `mvs_qualify_local_neobomberman` in `CMakeLists.txt` beside the Last Resort CTest (`LABELS "mvs;qualification-tools" TIMEOUT 60`).
- Ran `prepare` against the private manifest: wrote `build/phase13/neobombe-schedule.json` (1801 masks, frozen offsets) and a path-free `build/phase13/neobombe-plan.json` with `launch_authorized: false`.
- Rebuilt `build/local-frontend-observations-release/glueyneo_libretro.dylib` (observations ON) and `build/owned-release/glueyneo_libretro.dylib` from HEAD.
- Replayed `build/phase13/smoke-schedule.json` (`[0]*120`) against the observation core and the generic `neobombe.gnmv` bundle: `stop_reason=schedule-end`, `frames_executed=120`, `fault_line=null`.

## Task Commits

1. **Task 13-02-01: Add the bounded driver, its first tests and the CTest registration** — `3e081e9c` (feat)
2. **Task 13-02-02: Rebuild both Release cores and run the short smoke replay** — no tracked changes (verification only; ignored `build/phase13/` and Release build output)

## Files Created/Modified

- `tools/mvs/qualify_local_neobomberman.py` — new bounded Neo Bomberman prepare/run driver.
- `tests/mvs/test_qualify_local_neobomberman.py` — new unit suite (42 tests).
- `CMakeLists.txt` — new `mvs_qualify_local_neobomberman` CTest registration.

Private ignored evidence (not tracked): `local/qualification/phase13/neobombe-manifest.json`, `build/phase13/neobombe-schedule.json`, `build/phase13/neobombe-plan.json`, `build/phase13/smoke-schedule.json`, `build/phase13/smoke-replay.json`.

## Decisions Made

- The driver is self-contained rather than a parameterized Last Resort driver, so the verified Last Resort driver and rights rows stay untouched.
- Schedule offsets reuse the Phase 13-01 validated movement/bomb windows; no runtime calibration run was performed.
- `prepare` is launch-free and the actual foreground run remains gated in Plan 13-04 behind a fresh user confirmation.

## Deviations from Plan

None - plan executed as written.

## Issues Encountered

None.

## Known Stubs

None.

## Threat Flags

None beyond the plan's threat register. T-13-03 (manifest/schedule tampering) is covered by bounded, symlink-rejecting, fail-closed loaders and unit regressions. T-13-04 (information disclosure) is covered by path-free plan/receipt output and the absolute-path assertion. T-13-05 (stale/crashing core) is covered by rebuilding both cores from HEAD and the clean short replay. No new packages were introduced.

## Next Phase Readiness

- The bounded driver, schedule builder and CTest are ready for Plan 13-03 to run the full 1801-mask deterministic replay and retain the path-free receipt.
- `build/phase13/smoke-schedule.json` and `build/phase13/smoke-replay.json` are disposable intermediates to remove in Plan 13-03 after the full replay receipt is retained.
- `PLAY-04` stays Pending until the actual RetroArch route and phase verification (Plan 13-04), matching the Phase 12 `PLAY-03` precedent.

## Self-Check: PASSED

- Created files verified: `tools/mvs/qualify_local_neobomberman.py`, `tests/mvs/test_qualify_local_neobomberman.py`.
- Commit verified: `3e081e9c` is an ancestor of HEAD.
- Unit suite (42 tests), `prepare` assertions, the registered CTest, both Release builds and the short replay all pass.
