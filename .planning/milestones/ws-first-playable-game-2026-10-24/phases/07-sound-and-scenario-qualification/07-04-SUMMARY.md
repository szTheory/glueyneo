---
phase: 07-sound-and-scenario-qualification
plan: "04"
subsystem: audio
tags: [MVS, YM2610, native-PCM, qualification, sound-causality]

requires:
  - phase: 07-01
    provides: bounded native PCM frame API, converter, and proven frame-capacity contract
  - phase: 07-02
    provides: original public sound fixture and native/libretro consumer path
  - phase: 07-03
    provides: actual-boundary instance tests and private per-instance sound audit pattern
provides:
  - causal native music, fire, and release outcomes for the accepted private scene
  - bounded per-frame chip and board observations through the local qualification route
  - frame/sample alignment checks using the proven CPU/event excess bound
  - compact sound-program bank mapping regression and repair
affects: [07-05, 07-06, 07-07, SND-03, SND-04, QUAL-02]

actuals:
  tokens: 44370
  tasks: 3
  commits: 14
commits: 14
plan_head_before: cc4aa4e3add7598c02bd9d957f5bc6af3cc21005
plan_head_after: 29b36debb1cdce69a01a3ed3f65b04ae3b502cf9

tech-stack:
  added: []
  patterns:
    - Per-instance bounded chip observations remain behind private interfaces and local qualification tools
    - Compare paired private windows at each guest-frame audio-sample prefix while bounding actual cycle divergence

key-files:
  created: []
  modified:
    - src/chips/ym2610_candidate.cpp
    - src/chips/ym2610_candidate.h
    - src/instance.c
    - src/mvs/mvs_bus.c
    - src/sdk_private.h
    - tests/chips/check_ym2610.py
    - tests/chips/test_ym2610.c
    - tests/mvs/test_mvs.c
    - tests/mvs/test_mvs_qualification.py
    - tools/mvs/mvs_qualify.c
    - tools/mvs/qualify_local_boot.py

key-decisions:
  - "Preserve the frozen same-guest-frame/audio-frame alignment criterion and sound thresholds; allow only the proven 131-clock common-history carry difference and compare cumulative audio positions at every paired frame."
  - "Allow a 262-clock cumulative bound for release windows because their pre-window histories already diverge at the fire action."
  - "Reuse the accepted Phase06 visual predicates by replaying them with the current evaluator identity before freezing sound evidence; do not edit the accepted visual contract."
  - "Keep local chip/board observation symbols private and make no public ABI, frontend playback, or device audibility claim."

requirements-completed: []
requirements-contributed: [SND-03, SND-04, QUAL-02]

coverage:
  - id: D1
    description: "The accepted private scene produces causally supported native music, firing, and release outcomes on a fresh frozen run."
    verification:
      - kind: integration
        ref: "python3 -B tools/mvs/qualify_local_boot.py --active-scene native --scene-contract local/qualification/phase06-contract.json --sound-contract local/qualification/phase07-sound-contract.json"
        status: pass
    human_judgment: false
  - id: D2
    description: "Observed chip activity and compact audio bank windows have focused tests with wrong-source controls."
    verification:
      - kind: integration
        ref: "ctest --preset owned-debug -R '^(ym2610_admission|public_sound_fixture|qualification_runner)$'"
        status: pass
      - kind: integration
        ref: "build/owned-debug/mvs_test --sound-sources"
        status: pass
    human_judgment: false
  - id: D3
    description: "Synthetic qualification rejects shifted frames, sample-prefix divergence, absent or zero clocks, excess clocks, and fire evidence without common pre-action history."
    verification:
      - kind: unit
        ref: "tests/mvs/test_mvs_qualification.py#test_phase07_alignment_uses_sample_prefixes_and_supported_clock_excess"
        status: pass
      - kind: unit
        ref: "ctest --preset owned-debug -R '^qualification_runner$'"
        status: pass
    human_judgment: false
  - id: D4
    description: "All accepted Phase06 visual predicates still pass when rerun under the current Phase07 evaluator."
    verification:
      - kind: integration
        ref: "fresh --active-scene native result: overall visual predicate pass"
        status: pass
    human_judgment: false

duration: 3h 30m
completed: 2026-10-24
status: complete
---

# Phase 07 Plan 04: Sound and Scenario Qualification Summary

**Frame-aligned native music, fire, and release qualification for the accepted scene, with bounded chip evidence and corrected compact sound-bank mapping**

## Performance

- **Duration:** 3h 30m
- **Started:** 2026-10-24T00:14:10Z
- **Completed:** 2026-10-24T03:44:27Z
- **Tasks:** 3
- **Files modified:** 11

## Accomplishments

- Added the existing `--active-scene calibrate/native` sound-contract path with per-frame native/converted PCM, sampled input masks, actual elapsed cycles, board state, and bounded chip observations. Private samples, derived records, media identities, and exact run identities remain in ignored local storage; public output remains finite and generic.
- The frozen native run passed music, fire, and release. Fire required a localized PCM difference on a frame with corroborating native family output and an accepted common pre-action music window. Release was supported by a same-window chip stop observation. All nine accepted visual predicates passed again under the current evaluator.
- Fixed compact 128 KiB audio-program bank translation. The importer retains compact bytes while the pinned loader reloads that program at an expanded base; the mapper now indexes the compact source correctly. Original guest tests check the first and last address of all four mapped windows and distinguish the wrong expanded offset.
- Preserved the frozen `same_guest_frame_and_audio_frame_count` criterion and all sound thresholds. Paired recordings now require identical cumulative audio-frame positions at every guest-frame boundary. Each actual frame interval stays within the proven 131-clock excess of the 202,752-clock budget; common-history pairs allow at most 131 clocks of cumulative divergence. Release comparisons use 262 clocks because the preceding fire histories differ.
- Added four private per-instance observation functions: `gn_private_mvs_sound_diagnostics_clear`, `gn_private_mvs_sound_observe`, `ym2610_candidate_diagnostics_clear`, and `ym2610_candidate_observe`. They expose bounded test/qualification observations only; the public ABI and export closure remain unchanged.

## Task Commits

1. **Task 1: Input-bound native PCM windows** — `581d02dd`, `f99141f1`
2. **Task 2: Chip observations and workload-driven cases** — `45cbb413`, `baf82a24`, `7c43d766`, `897f5c80`
3. **Task 3: Bank mapping, frozen controls, and alignment repair** — `c4a476bb`, `2b5cec78`, `46fc40c6`, `37977082`, `706c98e1`, `007f9601`, `301adc7d`, `29b36deb`

## Files Created/Modified

- `src/chips/ym2610_candidate.cpp`, `src/chips/ym2610_candidate.h` — bounded private YM2610 observation state and accessors.
- `src/instance.c`, `src/sdk_private.h` — per-instance board/chip diagnostic access through the private SDK seam.
- `src/mvs/mvs_bus.c` — compact audio-program bank offset correction.
- `tests/chips/check_ym2610.py`, `tests/chips/test_ym2610.c` — observer and focused family/timer/bank checks.
- `tests/mvs/test_mvs.c` — guest-executed bank-window boundary and wrong-offset controls.
- `tests/mvs/test_mvs_qualification.py`, `tools/mvs/mvs_qualify.c`, `tools/mvs/qualify_local_boot.py` — private sound windows, causal outcomes, freshness checks, and bounded native observations.

## Decisions Made

- Independent frame calls may execute different instruction tails. Exact per-frame cycle equality contradicted the frozen alignment contract and incorrectly rejected the observed native fire/release result. Cycle evidence remains validated and bounded; sample positions, guest frames, common history, and same-frame chip evidence decide causal alignment.
- The frame timing bound comes from the existing 202,752-clock scheduler and the Phase07-01 proof of at most 131 clocks of supported atomic excess. No new acceptance threshold was introduced.
- Historical Phase06 evaluator identity is not reused as if it were current. Sound calibration validates the immutable accepted visual evidence and reruns its unchanged predicates with the current evaluator before freezing the sound contract.
- Phase07-04 contributes to SND-03, SND-04, and QUAL-02. `requirements-completed` remains empty because frontend/device audibility and phase-wide integration evidence remain outstanding.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] Corrected compact audio-program bank translation**
- **Found during:** Task 2
- **Issue:** The sound mapper applied a loader-expanded base to an importer-owned compact program, selecting incorrect source bytes at bank windows.
- **Fix:** Translate mapped bank addresses back to the compact source index and add original guest-executed boundary/wrong-offset controls.
- **Files modified:** `src/mvs/mvs_bus.c`, `tests/mvs/test_mvs.c`
- **Verification:** Debug and ASan/UBSan `mvs_test --sound-sources` both pass.
- **Committed in:** `46fc40c6`

**2. [Rule 1 - Bug] Removed exact cross-run CPU-cycle equality from sound alignment**
- **Found during:** Task 3
- **Issue:** Independent instruction overshoot made valid action/control frames differ by a few actual clocks despite matching guest frames and sample positions; equality incorrectly left native outcomes unknown.
- **Fix:** Validate each actual interval against the proved 131-clock bound, compare cumulative sample positions at every frame, and bound cumulative actual-clock divergence according to common-history state.
- **Files modified:** `tools/mvs/qualify_local_boot.py`, `tests/mvs/test_mvs_qualification.py`
- **Verification:** Both new RED tests were classified `RED_EVIDENCE_OK`; four focused Python tests and the three-target CTest gate pass; a fresh frozen native run reports music/fire/release pass.
- **Committed in:** `007f9601`, `301adc7d`, `29b36deb`

**3. [Rule 3 - Blocking] Rebound sound calibration to the current evaluator**
- **Found during:** Task 3
- **Issue:** The accepted Phase06 visual artifact carries a historical evaluator identity, so the new sound route could not use it as a current-run identity.
- **Fix:** Validate the accepted contract/media integrity, then rerun the unchanged visual predicates with the current evaluator and bind those results into the Phase07 sound contract.
- **Files modified:** `tools/mvs/qualify_local_boot.py`, `tests/mvs/test_mvs_qualification.py`
- **Verification:** Calibration and fresh native runs both pass all visual predicates; the Phase06 contract and thresholds were not edited.
- **Committed in:** `706c98e1`

**Total deviations:** 3 auto-fixed (2 Rule 1 bugs, 1 Rule 3 blocker). **Impact:** All fixes were required to make the existing native sound route truthful and to qualify the compact bank path; no dependencies, public runtime hooks, title hooks, or acceptance-threshold changes were added.

## TDD Evidence

- `test_phase07_alignment_uses_sample_prefixes_and_supported_clock_excess` failed on the expected over-bound interval assertion before the fix; the unchanged `unittest` report was accepted by the GSD RED classifier.
- `test_phase07_sound_windows_require_bounded_aligned_non_silent_pcm` independently failed when the observation validator accepted an interval 132 clocks beyond the proven bound; its unchanged report was also accepted by the GSD RED classifier.
- Both records remain in ignored local qualification storage. The corrected tests pass with the current evaluator.

## Issues Encountered

- Earlier failed native receipts with unknown fire/release outcomes remain preserved locally; they were not overwritten or reclassified. The final native receipt is bound to the committed evaluator and passed.
- ASan/UBSan coverage was rerun for the sound-source/mapping path. This plan makes no full TSan claim; Plan07-03's focused TSan isolation check remains its separate evidence.

## User Setup Required

None.

## Next Phase Readiness

Plan07-04 is complete; Phase07 remains incomplete at 4/7 plans. Plan07-05 owns actual frontend/device playback evidence. No audible speaker/device, full-game, or broad hardware compatibility claim follows from native PCM success. SND-03, SND-04, and QUAL-02 remain phase-wide pending.

---
*Phase: 07-sound-and-scenario-qualification*
*Completed: 2026-10-24*

## Self-Check: PASSED

- Summary exists at the assigned workstream path.
- All 14 task commits from `581d02dd` through `29b36deb` are ancestors of the current branch HEAD.
- `gsd_run check evaluation-scope --plan 07-04 --commits-only --raw` resolved all 14 plan commits with no missing or unreachable entries.
- The plan's automated acceptance commands, focused debug/ASan sound-source regressions, calibration, freeze, and fresh native run all passed.
