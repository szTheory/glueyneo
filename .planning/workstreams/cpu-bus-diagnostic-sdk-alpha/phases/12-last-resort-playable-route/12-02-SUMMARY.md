---
phase: 12-last-resort-playable-route
plan: "02"
subsystem: qualification-harness
tags: [last-resort, replay, generic-profile, process-local-input, receipt, ctypes]

# Dependency graph
requires:
  - phase: 12-last-resort-playable-route
    plan: "01"
    provides: CMP.W/L An,Dn and a cleared native route
  - phase: 11-generic-mvs-media-admission-and-verified-manifests
    provides: admitted generic GNMV v3 Last Resort bundle
provides:
  - fixed replay core-log callback and first-fault capture
  - observation and plain Release cores rebuilt from HEAD
  - generic GNMV v3 profile acceptance in frontend input validation
  - gnmv process-local route admission and bounded Last Resort driver
  - deterministic 1801-mask replay receipt and path-free summary
affects: [12-last-resort-playable-route, 13-neo-bomberman-playable-route, 14-generalized-cpu-board-coverage]

actuals:
  tokens: 11224
  tasks: 3
  commits: 2

tech-stack:
  added: []
  patterns:
    - bytes-format core log callback with focused ctypes regression
    - per-role generic-profile size validation mirroring the native loader
    - thin bounded driver reusing existing process-local replay/capture primitives

key-files:
  created:
    - tools/mvs/qualify_local_lastresort.py
    - tests/mvs/test_qualify_local_lastresort.py
  modified:
    - tools/mvs/replay_route.py
    - tests/mvs/test_replay_route.py
    - tests/libretro/retroarch_smoke.py

key-decisions:
  - "Compare the core log format as bytes directly; never call c.string_at(fmt), and declare nonlocal fault_line so a first fault is recorded instead of raising."
  - "Accept the generic GNMV v3 profile additively with per-role size checks that mirror src/instance.c; leave MSX/LB2 exact-size checks and ZIP behavior unchanged."
  - "Admit the self-contained .gnmv bundle to process-local BSV replay alongside ZIP via one route predicate."
  - "Keep one deterministic 1801-mask schedule as the single source for the offline replay and the prepared frontend route."

patterns-established:
  - "Harness repair: reproduce the crash with a focused ctypes unit test, fix the pointer/bytes boundary, rebuild both Release cores, then prove a short replay."

requirements-completed: []

coverage:
  - id: D1
    description: "The replay log callback treats fmt as bytes, records a first-fault line and no longer segfaults."
    requirement: PLAY-03
    verification:
      - kind: unit
        ref: "python3 tests/mvs/test_replay_route.py CoreLogCaptureTests"
        status: pass
    human_judgment: false
  - id: D2
    description: "The observation-enabled Release core rebuilt from HEAD loads the generic bundle and replays a 120-frame schedule to a clean receipt."
    requirement: PLAY-03
    verification:
      - kind: integration
        ref: "replay_route replay --core build/local-frontend-observations-release/glueyneo_libretro.dylib --content build/phase11/lresort.gnmv --schedule build/phase12/smoke-schedule.json"
        status: pass
    human_judgment: false
  - id: D3
    description: "The generic GNMV v3 bundle passes is_normalized_mvs_bundle, normalized_mvs_bundle_limit and validate_inputs; MSX/LB2 and ZIP behavior is unchanged."
    requirement: PLAY-03
    verification:
      - kind: unit
        ref: "python3 tests/mvs/test_qualify_local_lastresort.py SelectedBundleTests + tests/libretro/test_retroarch_smoke.py SelectedMVSContentTests"
        status: pass
    human_judgment: false
  - id: D4
    description: "The bounded driver prepares a deterministic 1801-mask schedule and a path-free plan without launching a frontend."
    requirement: PLAY-03
    verification:
      - kind: unit
        ref: "python3 tests/mvs/test_qualify_local_lastresort.py + prepare assertion"
        status: pass
    human_judgment: false
  - id: D5
    description: "The full 1801-mask schedule replays deterministically to a path-free receipt with no first fault."
    requirement: PLAY-03
    verification:
      - kind: integration
        ref: "build/phase12/lresort-replay.json + build/phase12/lresort-replay-summary.json"
        status: pass
    human_judgment: false

duration: ~35min
completed: 2026-12-14
status: complete
---

# Phase 12 Plan 02: Replay harness repair, generic-profile admission and bounded Last Resort route preparation Summary

**Fixed the replay core-log segfault, rebuilt both Release cores from HEAD, admitted the generic GNMV v3 bundle to frontend validation and process-local replay, and replayed the full 1801-mask Last Resort schedule to a deterministic path-free receipt with no fault.**

## Performance

- **Duration:** ~35 min
- **Tasks:** 3 (Task 3 was verification-only; no source change)
- **Files modified/created:** 5 tracked
- **Commits:** 2 task commits (measured from `e58aa441`)

## Accomplishments

- Factored the nested core-log handler into `_capture_core_log`, comparing the `c_char_p` format as bytes instead of `c.string_at(fmt)`; added `nonlocal fault_line` and five focused `ctypes` regressions.
- Rebuilt `build/local-frontend-observations-release` (observations ON) and `build/owned-release` from HEAD; the observation core loads the generic bundle and replays 120 frames to `schedule-end` with `fault_line: null`.
- Added additive generic GNMV v3 acceptance: `GNMV_PROFILE_GENERIC`, `GNMV_GENERIC_MAX_BYTES`, `_gnmv_generic_region_size_valid`, and generic branches in `is_normalized_mvs_bundle`/`normalized_mvs_bundle_limit`; `validate_inputs` now accepts the generic bundle while MSX/LB2 exact-size checks and ZIP stay unchanged.
- Added `_process_local_route_supported` and admitted the self-contained `.gnmv` route to process-local BSV replay alongside ZIP.
- Added `tools/mvs/qualify_local_lastresort.py`: private manifest validation, deterministic `build_route_masks(1800)` (1801 masks), path-free `prepare`, and a gated `run` with readiness-file, ISO-8601 UTC freshness, session-lock, stacked-launch and receipt checks.
- Added 22 unit tests covering mask positions/bounds, manifest rejection, readiness freshness/UTC, run refusal (no `--ready`, missing readiness, locked/unknown session), prepare no-launch, the route guard and the synthetic generic bundle.
- Replayed the full 1801-mask schedule on the rebuilt observation core: `schedule-end`, `frames_requested`/`frames_executed` 1801, `fault_line` null, 64-hex `final_state_sha256`; wrote a path-free summary.

## Task Commits

1. **Task 1: Fix the replay log callback and prove a rebuilt observation core replays the generic bundle** - `b369d1ac` (fix)
2. **Task 2: Admit the gnmv process-local route and add the bounded Last Resort driver with unit tests** - `3b14b9e9` (feat)
3. **Task 3: Produce the full deterministic Last Resort replay receipt and first-fault record** - no commit (verification only; ignored `build/phase12/` receipts)

**Plan metadata:** committed separately after this summary (docs: complete 12-02 plan).

## Files Created/Modified

- `tools/mvs/replay_route.py` - module-level `_capture_core_log`, `nonlocal fault_line`
- `tests/mvs/test_replay_route.py` - `CoreLogCaptureTests` (5 tests)
- `tests/libretro/retroarch_smoke.py` - generic profile constants, `_gnmv_generic_region_size_valid`, generic branches, `_process_local_route_supported`, route guard
- `tools/mvs/qualify_local_lastresort.py` - bounded prepare/run driver and path-free receipts
- `tests/mvs/test_qualify_local_lastresort.py` - 22 unit tests

Private ignored evidence (not committed):

- `build/local-frontend-observations-release/glueyneo_libretro.dylib`, `build/owned-release/glueyneo_libretro.dylib` - rebuilt from HEAD
- `build/phase12/smoke-schedule.json`, `build/phase12/smoke-replay.json` - short harness-repair replay
- `build/phase12/lresort-schedule.json`, `build/phase12/lresort-plan.json` - 1801-mask schedule and path-free plan
- `build/phase12/lresort-replay.json`, `build/phase12/lresort-replay-summary.json` - deterministic receipt and summary
- `local/qualification/phase12/lresort-manifest.json` - private route manifest

## Decisions Made

- Compare the core log format as bytes directly; only `argument` is a pointer. This removes the verified `string_at(fmt)` segfault and lets a first fault be recorded.
- Keep the generic profile additive: BIOS/fixed/audio/zoom stay exact; program/samples/sprites are variable within the native board maxima.
- Admit `.gnmv` to process-local replay through one predicate so ZIP and the self-contained bundle share the same guard.
- Use one deterministic 1801-mask schedule for both the offline replay and the prepared frontend route so identities stay bound.

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered

- **Task 3 first-fault record:** the full replay completed with no first fault, so no new `build/phase12/first-fault-ledger.json` entry was needed. The 12-01 ledger already records the pre-fix `CMP.L A0,D0` site and the cleared native route.
- **Actual-run risk for 12-03:** the plan prescribes `input_replay={"masks": masks, "origin": 1}`. The existing `_run_mvs_active_scene_impl` replay branch expects the observed P1-start (`P`) event to precede `origin`, while the prepared schedule embeds coin/start inside the 1801 masks. This plan only unit-tests `run` (no frontend launch), so 12-03 must confirm or adjust the origin/prefix mapping when it performs the gated actual run.

## Requirement Status

`PLAY-03` is shared by plans 12-01, 12-02 and 12-03 and is **not** marked complete here. This plan prepares the offline harness, generic-profile admission and deterministic replay; the actual RetroArch boot/attract/start route with video/PCM evidence remains for 12-03 and phase verification. REQUIREMENTS.md keeps `PLAY-03` Pending.

## User Setup Required

None for this plan. The actual foreground run remains gated on the user unlocking the Mac and recording `build/phase12/host-readiness.json` in 12-03.

## Next Phase Readiness

- Harness blockers (stale core, replay log callback) are removed.
- Generic bundle acceptance and the gnmv process-local route are in place.
- The deterministic schedule and path-free replay receipt are retained under ignored `build/phase12/`.
- Remaining phase 12 work: the gated actual RetroArch route (12-03) with coherent video and representative PCM evidence.

---

*Phase: 12-last-resort-playable-route*
*Completed: 2026-12-14*

## Self-Check: PASSED

- SUMMARY file exists at `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/12-last-resort-playable-route/12-02-SUMMARY.md`
- Task commits `b369d1ac` and `3b14b9e9` are ancestors of HEAD
- All five tracked files exist
- `build/phase12/lresort-replay.json` and `lresort-replay-summary.json` exist with a 1801-frame schedule-end receipt
