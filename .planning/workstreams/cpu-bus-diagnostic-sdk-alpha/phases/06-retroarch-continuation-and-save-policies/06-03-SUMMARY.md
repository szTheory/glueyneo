---
phase: 06-retroarch-continuation-and-save-policies
plan: "03"
subsystem: frontend-testing
tags: [retroarch, libretro, RASTATE, GNST, continuation, PCM]

requires:
  - phase: 06-retroarch-continuation-and-save-policies
    provides: [06-01 save-memory fixture and input observations, 06-02 adapter state safety]
provides:
  - Bounded RASTATE MEM extraction and actual pinned RetroArch state-continuation route
  - Fresh native witness importing the actual frontend payload and comparing raw outputs, input order, and cycles
  - Default-off observer core, observer transparency CTest, and causal mutation controls
affects: [06-04 SRAM policies, Phase 06 frontend verification]

actuals:
  tokens: 30058
  tasks: 2
  commits: 3
commits: 3
plan_head_before: 709295164bec0aba057e96d139007fefdb891fbf
plan_head_after: a452e880031d625531cf4dbd1b26cc8dda816386

tech-stack:
  added: []
  patterns: [separate opt-in observer core, bounded native-import witness, lossless raw callback comparison]

key-files:
  created: [tests/libretro/frontend_observer_test.py]
  modified: [CMakeLists.txt, src/libretro/libretro_core.c, tests/libretro/callback_harness.c, tests/libretro/retroarch_smoke.py, tests/libretro/test_retroarch_smoke.py, tests/sdk/state_process.c]

key-decisions:
  - "Use the original public save guest for real state/SRAM branch semantics and its silent four-frame continuation; use the plan's supplementary sound GNMV fixture for required nonzero raw PCM/video transparency evidence."
  - "Report clean-exit SRAM writeback as not_written and leave it for 06-04, which owns actual writeback and fresh-frontend consumption."

patterns-established:
  - "Compare raw video, core PCM, sampled inputs, and completed guest cycles at the same four post-restore frame boundaries against a fresh native process."
  - "Compile continuation observation only in a separately named opt-in core; keep the production target free of observer instrumentation."

requirements-completed: []
coverage:
  - id: D1
    description: "A real pinned RetroArch save/load payload drives the same four-frame guest continuation in a fresh native witness."
    verification:
      - kind: integration
        ref: "tests/libretro/retroarch_smoke.py --continuation-route public-state (private report; final committed source revision a452e880031d)"
        status: pass
      - kind: integration
        ref: "ctest --preset owned-debug --no-tests=error -R '^libretro_frontend_observer$' --output-on-failure"
        status: pass
    human_judgment: false
  - id: D2
    description: "Malformed containers, changed MEM, raw output, input/cycle alignment, restore boundaries, and swallowed loads fail causal assertions."
    verification:
      - kind: unit
        ref: "tests/libretro/test_retroarch_smoke.py RetroArchContinuationLogTests"
        status: pass
      - kind: integration
        ref: "libretro_frontend_observer mutated-MEM negative control"
        status: pass
    human_judgment: false

duration: 117min
completed: 2026-10-27
status: complete
---

# Phase 06 Plan 03: RetroArch Continuation and Save Policies Summary

**Pinned RetroArch 1.22.2 restored a real RASTATE payload into a fresh native witness with exact four-frame input, cycle, video, and PCM comparisons.**

## Performance

- **Duration:** 117 minutes (approximate; the plan start marker was not retained across executor continuation)
- **Started:** approximately 2026-10-27T15:26:13Z
- **Completed:** 2026-10-27T17:23:24Z
- **Tasks:** 2
- **Files modified:** 7

## Accomplishments

- Added a bounded RASTATE container parser and a safe actual-frontend route. RetroArch saved two distinguishable A/B states, loaded slot A after advancing branch B, and the extracted MEM bytes drove a separate `sdk_state_process frontend-import` process.
- Added a separately named observer core and a known-signal sound-fixture CTest. It compares lossless callback bytes and guest cycles against both a direct native witness and the production adapter; a mutated MEM payload fails at the native restore assertion.
- Added unit mutation controls for video bytes, one PCM byte, input mask and order, replay-cursor input alignment, cycles, extracted MEM, restore boundary, omitted load, malformed RASTATE framing, bounds, and fail-closed frontend preflight.
- Kept all private frontend captures, logs, state files, and reports outside Git in owner-only temporary workspaces. The tracked report contains hashes and counts only, never raw capture bytes or private absolute paths.

## Task Commits

1. **Task 1: 06-03-01 actual frontend state into an independent native witness** — `f42b74e3` (TDD RED), `60a711ed` (implementation).
2. **Task 2: 06-03-02 wrong-boundary, raw-output, and container controls** — `a452e880` (regression tests).

The plan metadata commit records this summary and sequential workstream state after the self-check.

## Verification

Commands run against the committed implementation:

```text
cmake --preset owned-debug -DGLUEYNEO_LIBRETRO_CONTINUATION_OBSERVATIONS=ON
cmake --build --preset owned-debug
ctest --preset owned-debug --no-tests=error -R '^libretro_frontend_observer$' --output-on-failure
python3 -m unittest discover -s tests/libretro -p test_retroarch_smoke.py
build/owned-debug/libretro_callback_test --mvs-state build/owned-debug/public-save.gnmv
```

Results: build completed; observer CTest passed 1/1; Python suite passed 178 tests with 1 skipped; callback harness passed 179 assertions. The observer CTest's sound fixture requires nonzero raw audio and video, exact native/production trace equality, and rejection of a corrupted actual GNST payload at `sdk.state.frontend.accepts-actual-frontend-mem-payload`.

The fixture and actual frontend command were:

```text
build/owned-debug/libretro_callback_test --write-save-fixture build/owned-debug/public-save.gnmv
GLUEYNEO_FRONTEND_WORK=<owner-only temporary directory> python3 tests/libretro/retroarch_smoke.py --retroarch /Applications/RetroArch.app --core build/owned-debug/glueyneo_libretro.dylib --observed-core build/owned-debug/glueyneo_libretro_observed.dylib --content build/owned-debug/public-save.gnmv --witness build/owned-debug/sdk_state_process --continuation-route public-state --report "$GLUEYNEO_FRONTEND_WORK/public-state.json" --child-pid-file "$GLUEYNEO_FRONTEND_WORK/child.pid" --timeout 45
```

Final actual route: `status=pass`, RetroArch exited with code 0, three actual save captures, branch B was distinguishable from restored slot A, the extracted state was 224,113 bytes, and the four post-restore input masks were `[0, 64, 128, 32]`. The fresh native witness matched raw video, raw PCM, input order, and 811,000 elapsed guest cycles across four frames. The actual frontend queried SAVE_RAM size and data once each; reported size was 65,536 bytes. The original save guest reported `nonzero_audio_samples=0` and `nonzero_video_bytes=0` over this four-frame continuation; exact byte equality still passed. Nonzero signal evidence comes from the plan's supplementary sound fixture CTest, not from substituting that fixture for the actual state route.

The pinned runtime identities were RetroArch 1.22.2 upstream `69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576`, executable SHA-256 `ed90b54434a2899de0ddbfed59f335255fb462c8691bd970a1a761ebb5656d65`, bundle identifier `com.libretro.dist.RetroArch`, public fixture SHA-256 `9cefb11420e190f5902e8861f5becda1c63c7ccd988118d7d93dc814a1b36690`, production core SHA-256 `ed37df1c62da39259d0922c6a255e487f5237dd6b006bf7c1c4dca126fc514fa`, observer core SHA-256 `01ec5aaa13d42ac49b35adaf3085f8ca8cf06d06a872b821553ab440c1b63c32`, and native witness SHA-256 `81a9d49d579de76fc9960d04cab571b81c5f4ffeda22348843e1e76462000ee6`. Witness source revision was `a452e880031d`. The private trace identity is SHA-256 `2c4c906c4f947cee8fe8eed64ddebe07e9ddbc6dd50876af310ebaa060f319d7` with 3,017,643 raw record bytes; raw data remains private.

The final production configuration set `GLUEYNEO_LIBRETRO_CONTINUATION_OBSERVATIONS=OFF`; the production core's hash matched the actual production control, and its binary contained no continuation-observer marker. The separate production `run_smoke` control confirmed matching core/content identities and clean frontend unload, while its selected-game input classification remained `unknown`; no game-recognition claim is made.

## Decisions Made

- The actual save guest is the state and SRAM-semantic oracle. Its output is silent over the measured future frames, so its raw output is compared exactly while nonzero PCM/video transparency is established by the supplementary original sound guest as 06-03-02 directs.
- The clean-exit save directory contained no `.srm` file (`sram_exit.status=not_written`, `entry_count=0`). This plan does not own frontend disk writeback or fresh-restart consumption; 06-04 does. FRONT-02 and FRONT-03 remain open.
- FRONT-01 also remains open: this plan proves one bounded actual continuation route, not every approved frontend size/lifetime and compatibility criterion. No FRONT requirement is marked complete here.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 3 - Blocking issue] Pinned RetroArch's frame-advance hotkey is edge-triggered.**
- **Found during:** Task 1
- **Issue:** Consecutive frame-advance key-down events produced one frame because RetroArch required an observed key-up transition.
- **Fix:** Added a bounded 100 ms release-observation gap between paused frame steps and preserved failed attempt logs privately.
- **Files modified:** `tests/libretro/retroarch_smoke.py`
- **Verification:** Final actual frontend route recorded all four requested masks and matched the fresh native witness.
- **Committed in:** `60a711ed`

**2. [Rule 1 - Bug] RetroArch log prefixes hid continuation records from the parser.**
- **Found during:** Task 1
- **Issue:** The pinned frontend emitted `[libretro INFO]` before observer markers.
- **Fix:** Accepted the bounded pinned log prefix and added a parser regression.
- **Files modified:** `tests/libretro/retroarch_smoke.py`, `tests/libretro/test_retroarch_smoke.py`
- **Verification:** Prefix parser unit tests and actual frontend route passed.
- **Committed in:** `60a711ed`, `a452e880`

**3. [Rule 1 - Bug] Mutation test initially changed the wrong GNFO input offset.**
- **Found during:** Task 2
- **Issue:** The first synthetic input-order mutation did not reach the input-field comparison.
- **Fix:** Corrected the second-frame record offset; the mutation now fails at the intended input/cycle assertion.
- **Files modified:** `tests/libretro/test_retroarch_smoke.py`
- **Verification:** Focused suite passed 178 tests with 1 skipped.
- **Committed in:** `a452e880`

**Total deviations:** 3 automatic fixes. **Impact:** All were needed to capture the real UI transaction safely or make the planned causal controls exact; no acceptance threshold was weakened.

## Issues Encountered and Limits

- The initial process-enumeration probe was denied in the default sandbox. It was retried with authorized escalation; the safe preflight found no existing RetroArch process, and the final launch completed under the owned-child cleanup path. This was not a frontend blocker.
- Earlier frame-advance and witness attempts failed and were retained in private owner-only workspaces. The corrected final actual transaction passed. The clean-exit `.srm` result remains `not_written`; 06-04 owns writeback and fresh-restart verification.
- Production `run_smoke` reports `status=unknown` for selected-game input classification, although it verifies the production core/content hashes and clean unload. This does not establish user-visible game recognition.
- Tested frontend scope is one local macOS arm64 runtime and one rights-audited public fixture. No broader frontend, platform, save-writeback, or public ABI claim is made.

## User Setup Required

None.

## Next Plan Readiness

Plan 06-03 is execution-complete. Phase 06 remains incomplete. Plan 06-04 owns the unresolved actual SAVE_RAM writeback, policy, and fresh-frontend restart checks; this executor stops here for the phase orchestrator.

---
*Phase: 06-retroarch-continuation-and-save-policies*
*Plan: 03*
*Completed: 2026-10-27*

## Self-Check: PASSED

- Summary file exists at the planned workstream phase path.
- Task commits `f42b74e3`, `60a711ed`, and `a452e880` are ancestors of HEAD.
- Persisted plan ledger measured 3 commits from `709295164bec0aba057e96d139007fefdb891fbf` through `a452e880031d625531cf4dbd1b26cc8dda816386`.
