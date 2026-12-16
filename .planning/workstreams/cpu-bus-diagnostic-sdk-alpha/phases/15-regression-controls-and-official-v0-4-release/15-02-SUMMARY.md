---
phase: 15-regression-controls-and-official-v0-4-release
plan: 02
subsystem: regression-controls
tags: [lb2, msx, retroarch, observation-budget, state-continuation, rights-cascade, private-evidence]

requires:
  - phase: 15-01
    provides: frozen control HEAD c14f7841 and the official-release boundary
  - phase: 09
    provides: accepted LB2 input-compatibility and state/continuation contracts
  - phase: 08
    provides: accepted MSX ZIP/BIOS route campaign and recovery continuation
provides:
  - fresh phase15 LB2 route/audio manifests bound to frozen-HEAD cores and the repaired route tool
  - passing LB2 input-compatibility control with bounded dense observations under the fixed 1024-record budget
  - passing MSX route (all predicates, sound, notification, recovery, memory) at the frozen HEAD
  - passing selected-scene native state/continuation control (full trace, atomic invalid import, historical SRAM, independent processes)
  - path-free private evidence and a preserved set of failed attempts
affects: [15-03, 15-04, 15-05]

actuals:
  tokens: 4211
  tasks: 3
  commits: 3
  plan_head_before: a6694efed8bb556a2d394fa1ead1926a42e246f0
  plan_head_after: fcdd4824e4db1b661c440ebde0336fdf6236df12

tech-stack:
  added: []
  patterns:
    - Bounded dense L3 observation ranges around fixed orchestration checkpoints
    - One-V-row-per-dense-frame observation budget model
    - Isolated native state runner rebuilt at the frozen HEAD
    - Path-free derived evidence from a path-bearing private report

key-files:
  created: []
  modified:
    - tools/mvs/qualify_local_lb2.py
    - tests/libretro/test_lb2_frontend.py
    - tests/fixture/rights-manifest.json
    - docs/rights-inventory.md

key-decisions:
  - "Keep the fixed 1024-record observation budget; bound dense L3 to the pause checkpoint and the capture/sentinel window instead of the full prefix."
  - "Model the post-9e5ab6ad cadence as one V row per dense-requested frame and add a regression that catches a return to the every-other-frame assumption."
  - "Rebuild build/owned-debug-isolated/sdk_state_process at the frozen HEAD because the independent reset-prefix witness is the isolated runner."
  - "Rebuild the owned-release observation core before the MSX route because the frontend acceptance path checks freshness without rebuilding."
  - "Run the MSX recovery-only stage with the bounded foreground notification under the fresh host-readiness record."
  - "Publish a path-free derived copy of the private MSX report; preserve the original path-bearing report under ignored local/."
  - "REG-01 stays Pending because 15-03 owns the LB2 route/audio/continuation/policies and isolation controls."

patterns-established:
  - "Dense observation scheduling: request dense L3 only around fixed pause/capture/sentinel checkpoints and prove every sampled input from per-frame audio rows."
  - "Observation budget proof: derive the bound from the actual core cadence and the exact dense frame count, not a fixed per-frame assumption."
  - "Private evidence derivation: keep the raw report, publish a path-redacted copy, and record the raw digest."

requirements-completed: []
# REG-01 is shared by 15-02 and 15-03; it stays Pending until 15-03 covers the
# LB2 route/audio/continuation/policies and per-instance isolation controls.

coverage:
  - id: D1
    description: "Fresh phase15 LB2 route/audio manifests bound to the frozen-HEAD cores and the repaired route tool, with fresh private output roots."
    requirement: REG-01
    verification:
      - kind: integration
        ref: "python3 tools/mvs/qualify_local_lb2.py --mode input-compatibility --preflight-only --build-preset owned-debug-isolated --input-manifest local/qualification/phase15/phase15-route-manifest.json"
        status: pass
      - kind: integration
        ref: "route.load_manifest for both phase15 manifests"
        status: pass
    human_judgment: false
  - id: D2
    description: "LB2 input-compatibility control passes with bounded dense observations, the fixed 1024-record budget and strict receipt validation."
    requirement: REG-01
    verification:
      - kind: integration
        ref: "local/qualification/phase09/phase15-input-compat-run3/lb2-input-compatibility.json (status pass)"
        status: pass
      - kind: integration
        ref: "python3 tools/mvs/qualify_local_lb2.py --mode input-compatibility --validate-receipt ..."
        status: pass
    human_judgment: false
  - id: D3
    description: "Accepted MSX ZIP/BIOS route completes with every predicate, sound, notification, retry, sentinel and recovery outcome passing and positive sampled memory."
    requirement: REG-01
    verification:
      - kind: integration
        ref: "build/phase15/msx-route-report.json (status complete, all outcomes pass, memory_high_water > 0)"
        status: pass
      - kind: integration
        ref: "private_paths.scan_public on the path-free evidence copy"
        status: pass
    human_judgment: false
  - id: D4
    description: "Selected-scene native state/continuation control passes full trace equality, atomic invalid import, historical SRAM restore and the boolean independent-process contract."
    requirement: REG-01
    verification:
      - kind: integration
        ref: "build/phase15/msx-state-result.log PRIVATE_STATE_RESULT"
        status: pass
    human_judgment: false
  - id: D5
    description: "Observation-cadence harness repair with tests and the rights cascade."
    requirement: REG-01
    verification:
      - kind: unit
        ref: "python3 -m unittest tests.libretro.test_lb2_frontend.LB2FrontendContractTests (222 tests)"
        status: pass
      - kind: integration
        ref: "python3 tools/verify_playable.py --check-docs"
        status: pass
      - kind: integration
        ref: "python3 -c 'import tools.public_content as p; p.validate_repository_inventory()'"
        status: pass
    human_judgment: false
  - id: D6
    description: "No task-owned RetroArch process remains and every failed or incomplete attempt is preserved."
    requirement: REG-01
    verification:
      - kind: integration
        ref: "! pgrep -x RetroArch; preserved attempt logs under build/phase15/"
        status: pass
    human_judgment: false

duration: "~44min"
completed: 2026-12-16
status: complete
---

# Phase 15 Plan 02: Frozen-HEAD regression controls and bounded observation repair Summary

**The frozen-HEAD LB2 input-compatibility control now passes under the fixed 1024-record budget, and the accepted MSX route and selected-scene state/continuation controls pass with path-free private evidence and preserved failures.**

## Performance

- **Duration:** ~44 min (including the full ten-case MSX campaign and the recovery continuation)
- **Started:** 2026-12-16T00:50Z (host-readiness record)
- **Completed:** 2026-12-16T01:34Z
- **Tasks:** 3/3
- **Tracked files modified:** 4 (harness, test, fixture rights, inventory)

## Accomplishments

- Built the ordinary/observed cores, importer and native witnesses at the frozen-HEAD source tree; recorded both core hashes, the witness, the route tool and the importer in `build/phase15/core-identities.json`.
- Allocated fresh owner-only phase15 route/audio manifests and output roots, re-pinned the changed route tool after the harness repair, and validated both manifests through `load_manifest`.
- Diagnosed the LB2 input-compatibility failure as a stale observation-cadence model: `9e5ab6ad` emits one V row per dense-requested frame, while the bound and the full-prefix dense range still assumed one every two frames.
- Repaired the harness without relaxing the control: kept the 1024-record budget, bounded dense L3 to the pause checkpoint and the capture/sentinel window, and updated the bound/tests to the one-row-per-frame cadence.
- Rebuilt the isolated native state runner at the frozen HEAD; the independent reset-prefix witness then passed.
- Ran the MSX ZIP/BIOS campaign and its recovery continuation; the final report is `complete` with every predicate, sound, notification, retry, sentinel and recovery outcome passing and sampled memory above zero.
- Ran the selected-scene native state/continuation control; it reports `outcome: pass`, full trace equality, atomic invalid import, historical SRAM restore and `independent_processes: true`.
- Published a path-free derived copy of the MSX report and preserved every failed or incomplete attempt.

## Task Commits

Each tracked task change was committed atomically:

1. **Task 2a: Bound LB2 input-compatibility observations to the dense cadence** - `85393bc5` (fix)
2. **Task 2b: Rebind the LB2 harness rights rows** - `0fd9ee10` (chore)
3. **Task 2c: Rebind the rights inventory for the LB2 harness** - `fcdd4824` (chore)

Tasks 1 and 3 produced only ignored private evidence and had no tracked commit. The plan metadata commit follows this summary.

## Files Created/Modified

- `tools/mvs/qualify_local_lb2.py` — one-V-per-dense-frame bound with an exact dense-frame count; bounded dense L3 ranges around the pause and capture/sentinel checkpoints.
- `tests/libretro/test_lb2_frontend.py` — updated the frozen-run budget test and added a cadence-drift regression.
- `tests/fixture/rights-manifest.json` — rebound both changed rows to the harness commit.
- `docs/rights-inventory.md` — rebound the fixture-manifest row and the LB2 test row.
- Ignored private evidence: `build/phase15/` (readiness, core identities, setup outcomes, route report copy, state log) and `local/qualification/phase15/` (allocator, manifests, overlay).

## Decisions Made

- Kept the fixed 1024-record observation budget. The repair is to the stale cadence model and the dense-range schedule, not to the control threshold.
- Dense L3 is requested only in `[1032, 1036]` around the pause checkpoint (1034) and `[1174, 1215]` around the capture/sentinel boundary (1214–1215). Per-frame audio rows still carry every sampled input, so the frame-advance, state, suffix and independent-process predicates are unchanged.
- The bound is `159` for the frozen run (47 dense frames) and counts one V row per dense frame; a regression asserts that one additional dense frame adds exactly one row.
- Rebuilt `build/owned-debug-isolated/sdk_state_process` at the frozen HEAD; the independent reset-prefix witness requires the isolated runner, and the prior binary predated the merge.
- Rebuilt the owned-release observation core before the MSX route; the frontend acceptance path checks freshness without rebuilding, so a stale core produced `active_scene_frontend_build_failed`.
- Ran the MSX recovery-only stage with `--foreground-notification` under the fresh host-readiness record; the full campaign alone writes an incomplete report.
- Published `build/phase15/msx-route-report.json` as a path-redacted derived copy; the raw path-bearing report remains under ignored `local/qualification/` and its digest is recorded in the copy.
- REG-01 remains Pending: 15-03 owns the LB2 route/audio/continuation/policies and isolation controls.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug / approved harness repair] LB2 input-compatibility observation budget assumed the old cadence**
- **Found during:** Task 2
- **Issue:** `9e5ab6ad` changed dense video emission to one V row per requested frame. The full-prefix dense range (1215 masks) produced 1024 records before the capture frame; the old bound assumed one row every two frames (755).
- **Fix:** Kept the 1024-record budget; bounded dense L3 to the pause and capture/sentinel checkpoints; updated the bound to one row per dense frame; added a cadence regression; ran the fixture/inventory rights cascade.
- **Files modified:** `tools/mvs/qualify_local_lb2.py`, `tests/libretro/test_lb2_frontend.py`, `tests/fixture/rights-manifest.json`, `docs/rights-inventory.md`
- **Commit:** `85393bc5`, `0fd9ee10`, `fcdd4824`

**2. [Rule 3 - Blocking] Stale isolated native state runner**
- **Found during:** Task 2 rerun (run2)
- **Issue:** The independent reset-prefix supervisor asserted `sdk.state.local.exporter-source-configuration-evidence` because `build/owned-debug-isolated/sdk_state_process` embedded an older source revision/content.
- **Fix:** Configured and built the isolated `sdk_state_process` target at the frozen HEAD; no tracked change.
- **Files modified:** `build/owned-debug-isolated/sdk_state_process` (ignored)
- **Commit:** none (private build artifact)

**3. [Rule 3 - Blocking] Stale owned-release observation core**
- **Found during:** Task 3, first MSX attempt
- **Issue:** The frontend acceptance path checks the existing `build/local-frontend-observations-release` core for freshness and does not rebuild it; the core predated the merge, so the tool returned `active_scene_frontend_build_failed`.
- **Fix:** Configured and built the owned-release observation core with `GLUEYNEO_MVS_INPUT_OBSERVATIONS=ON`; the fresh core identity passed.
- **Files modified:** `build/local-frontend-observations-release/glueyneo_libretro.dylib` (ignored)
- **Commit:** none (private build artifact)

**4. [Rule 3 - Blocking] MSX full campaign writes an incomplete report**
- **Found during:** Task 3
- **Issue:** The ten-case campaign completed every scene/sound predicate and measured memory, but notification/retry/sentinel/recovery remained unknown, so the report status was `incomplete`.
- **Fix:** Ran the established recovery-only continuation against the retained frontend report with the bounded foreground notification; the final report is `complete` with all outcomes passing.
- **Files modified:** private report/log under ignored `local/qualification/` and `build/phase15/`
- **Commit:** none (private evidence)

### Ordering note (not a failure)

- The first MSX attempt (`build/phase15/phase08-zip-terminal-9738ac0f62e643d382244aaad0bcddb9.log`) and the second input-compatibility attempt (`local/qualification/phase09/phase15-input-compat-run2/`) are preserved as failed/incomplete evidence. The first input-compatibility attempt remains under `local/qualification/phase09/phase15-input-compat/`.

---

**Total deviations:** 4 auto-fixed (one approved tracked harness repair; three private setup/continuation blockers). No predicate, golden or acceptance threshold was relaxed.

## Issues Encountered

- The original LB2 input-compatibility receipt overran the fixed observation budget at frame 1010 of 1214 (1 B, 11 S, 1009 V, 1 X = 1024). The repaired run produced 1 B, 15 S, 105 V, 1 R, 1 P = 123 records with bound 159.
- The full MSX campaign took 136.6 s of replay time; the recovery continuation supplied the visible notification and recovery outcomes.
- The private phase08 report contains repository-root absolute paths; the published copy redacts them and preserves the raw digest. The original remains ignored.

## User Setup Required

None. The host-readiness record was supplied by the user for this control session; macOS event-posting access was granted. No credential or account change was requested.

## Next Phase Readiness

- 15-03 can run the LB2 route/audio/continuation/policies and isolation controls with the fresh phase15 manifests, the repaired route tool and the fresh `phase15-route`/`phase15-audio` output roots.
- The LB2 input-compatibility receipt at `local/qualification/phase09/phase15-input-compat-run3/` validates after Task 3; the importer and pinned core hashes are unchanged.
- The MSX route/state evidence is path-free and complete; no task-owned RetroArch process remains.
- REG-01 remains Pending until 15-03 covers the remaining LB2 controls and isolation.

---

*Phase: 15-regression-controls-and-official-v0-4-release*
*Completed: 2026-12-16*

## Self-Check: PASSED

- SUMMARY.md exists.
- All task commits (`85393bc5`, `0fd9ee10`, `fcdd4824`) are ancestors of HEAD.
- `build/phase15/msx-route-report.json` passes the acceptance and path-free scans.
- `build/phase15/msx-state-result.log` passes the state contract and path-free scan.
- The LB2 input-compatibility receipt validates; no task-owned RetroArch process remains.
