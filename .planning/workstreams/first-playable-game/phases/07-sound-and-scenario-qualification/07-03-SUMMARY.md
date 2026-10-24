---
phase: 07-sound-and-scenario-qualification
plan: "03"
subsystem: audio
tags: [C17, MVS, Z80, YM2610, PCM, isolation, lifecycle, sanitizers]

requires: [07-02]
provides:
  - Distinguishable complete native MVS sound streams compared across repeated, interleaved, overlapping, and lifecycle boundaries
  - One exact reachable actual-clock partition result and explicit unsupported behavior for any unreachable reference endpoint
  - Test-only audit of owned sound clocks, timer/IRQ/bank events, converter phase/history, and call-scoped PCM sink
affects: [07-04, 07-05, 07-06, 07-07]

actuals:
  tokens: 16771
  tasks: 2
  commits: 2
plan_head_before: 416a1295920df85615403bee89dcedfcdd098429
plan_head_after: 9a5c09823b3d8da3270d85d9b5fb201e5e32342d
commits: 2

tech-stack:
  added: []
  patterns:
    - Compare distinct native instances at equal cumulative actual execution boundaries with guest, video, bus, PCM, and private sound-state observations
    - Treat unreachable actual-clock partition endpoints as unsupported instead of equating requested budgets
    - Keep sound-state probes and transition counters behind SDK test hooks, outside the public ABI

key-files:
  created: []
  modified:
    - tests/mvs/test_mvs.c
    - tests/sdk/test_sdk.c
    - src/sdk_private.h
    - src/instance.c
    - src/mvs/mvs_bus.c
    - docs/audio-contract.md

key-decisions:
  - "Use private per-instance audit hooks for mutable sound state; this work makes no public snapshot or shared-instance concurrency claim."
  - "Compare partitioned and single-call machines only when their actual consumed clock totals match exactly."
  - "No emulation behavior fix was justified: the new lifecycle and isolation assertions passed on the existing runtime."

patterns-established:
  - "Native overlap evidence requires both workers to complete frame progress while their execution calls overlap."
  - "Lifecycle comparisons include the unaffected peer's full PCM and machine observations at each equal frame boundary."

requirements-completed: []
requirements-contributed: [API-06, QUAL-01]

coverage:
  - id: D1
    description: "Two distinguishable full-MVS sound streams match their isolated baselines over repeated, interleaved, and genuinely overlapping native frame calls."
    requirement: API-06
    verification:
      - kind: integration
        ref: "ctest --preset owned-debug -R '^(mvs_board_behavior|sdk_isolation)$'"
        status: pass
      - kind: integration
        ref: "sdk_isolation: 2 MVS owners x 6 frames; overlap_mask=3 and progress_mask=3"
        status: pass
    human_judgment: false
  - id: D2
    description: "One generated guest has a supported 30,011-clock boundary reached by three raw calls and one equal-total single call, with converter and machine state compared."
    requirement: API-06
    verification:
      - kind: integration
        ref: "mvs_board_behavior: MVS_PCM_PARTITION supported requests=3 actual_clocks=30011 pcm_frames=120 native_samples=1250"
        status: pass
    human_judgment: false
  - id: D3
    description: "A distinct peer retains its exact continuation through short preflight rejection, sound failure/reset, discard, failed load, unload/reload, and subject destruction."
    requirement: QUAL-01
    verification:
      - kind: integration
        ref: "sdk_isolation: SDK_MVS_LIFECYCLE peer_frames=6 reset=1 discard=1 failure=1 rejected_load=1 reload=1 destroy=1"
        status: pass
      - kind: integration
        ref: "ctest --preset sdk-asan-ubsan -R '^(mvs_board_behavior|sdk_isolation|sdk_lifecycle|mvs_failure_diagnostics)$'"
        status: pass
      - kind: integration
        ref: "ctest --preset sdk-tsan -R '^sdk_isolation$'"
        status: pass
    human_judgment: false

duration: "~8m from first persisted task commit; initial dispatch timestamp was not retained"
completed: "2026-10-23"
status: complete
---

# Phase 07 Plan 03: Native Sound and Lifecycle Isolation Summary

**Distinct full-MVS streams now match isolated audio and machine baselines through actual-clock partitioning, concurrent native progress, and instance lifecycle transitions.**

## Performance

- **Duration:** Approximately 8 minutes from the first persisted task commit; the earlier dispatch timestamp was not retained after context compaction.
- **Started:** 2026-10-23T20:03:59-04:00 (first task commit; earlier work preceded it).
- **Completed:** 2026-10-23.
- **Tasks:** 2.
- **Plan files modified:** 6.
- **Task commits measured from the persisted plan ledger:** 2 (before the final metadata commit).
- **Realized task diff:** 67,083 characters / 4 = 16,771 tokens.

## Accomplishments

- Added a source-fixture pair with different guest command replies, SSG periods, ADPCM-B pan/sample data, and input schedules. Each owner's isolated baseline includes six frames of guest reply, exact frame result, video activity and pixels, bus observations, all delivered PCM bytes, cumulative actual clocks, and a private sound-state audit. Repeated runs and six interleaved boundary pairs match their own baselines; a swapped-owner comparison is rejected.
- The six-frame fixture window stays below the MVS watchdog threshold so timer/IRQ counters remain comparable; this workload does not claim post-watchdog event-counter coverage.
- Required observed overlap and native progress for both workers, not just concurrent thread creation. The direct MVS report records two owners, six frame calls each, `overlap_mask=3`, and `progress_mask=3`. The existing SDK isolation denominator remains one case with 11 assertions; its separate diagnostic fixture still reports 13 boundaries, 16 interleaved pairs, 16 barrier-concurrent pairs, and 32 candidate failure paths.
- Measured an exact reachable partition for one generated sound guest: requests of 10,001, 10,003, and 10,007 clocks consume 30,011 actual clocks total, matching one call to exactly 30,011 clocks. The compared endpoint includes 1,250 native samples, 120 output frames, PCM bytes, pixels, video activity, bus observation, and per-instance sound state. Intermediate checkpoints visit nonzero modulo-3, modulo-16, and modulo-125 phases. The test reports unsupported and skips equality if a future actual endpoint is not reachable exactly.
- Extended lifecycle checks so owner A receives short-capacity preflight rejection, a sound tick failure followed by reset/replay, discarded output, rejected replacement media, unload/reload, and destruction while distinct owner B advances through all six isolated frame boundaries. The peer's exact PCM and machine observations remain unchanged. Failure and preflight paths also check result accounting, caller-buffer sentinels, audio canaries, and state preservation.
- Added test-only state observation and event counters for clock/sample progress, IRQ assertions/deassertions, bank changes, timer-register writes, converter phases, FIR history digest, and failure state. Documented ownership and limits in `docs/audio-contract.md`; no public symbols, state format, shared-instance guarantee, libretro reentrancy claim, or physical-silicon claim was added.

## Task Commits

| Task | Commit | Message |
|---|---|---|
| 1. Distinguishable native streams at equal actual boundaries | `06892b49` | `test(07-03): qualify native MVS sound behavior` |
| 2. Destruction/reset/failure isolation and bounded sanitizer coverage | `9a5c0982` | `test(07-03): qualify audio lifecycle isolation` |

## Test Results

| Mode | Selected cases | Result | Observed duration |
|---|---|---:|---:|
| Owned debug | `mvs_board_behavior`, `sdk_isolation` | 2/2 passed | 12.07 s total; MVS 12.06 s, SDK 0.40 s |
| ASan/UBSan | `mvs_board_behavior`, `sdk_isolation`, `sdk_lifecycle`, `mvs_failure_diagnostics` | 4/4 passed | 62.96 s total; MVS behavior 62.95 s |
| TSan | `sdk_isolation` | 1/1 passed; no race diagnostic | 5.33 s |

The sanitizer runs cover these focused existing tests only. The TSan lane built and ran successfully on this toolchain; it is not evidence for simultaneous use of one instance. Compilation emitted existing unused-parameter warnings from the pinned YMFM source; no vendored source was modified.

## Files Modified

- `tests/mvs/test_mvs.c` — Actual-elapsed partition trace and exact endpoint comparison with PCM, video, bus, and converter-state checks.
- `tests/sdk/test_sdk.c` — Distinguishable sound workloads, repeat/interleave/overlap comparisons, lifecycle peer checks, preflight/error canaries, and per-owner event assertions.
- `src/sdk_private.h`, `src/instance.c`, `src/mvs/mvs_bus.c` — Private test-hook state and event observation; no public ABI changes.
- `docs/audio-contract.md` — Mutable-state ownership, fixture denominator, exact supported partition, lifecycle outcomes, and nonclaims.

## Decisions Made

- Actual consumed clocks are the partition oracle. Requested budgets may select work, but matching requested numbers alone cannot establish equivalent machine state.
- Only the single generated trace with the exact 30,011-clock endpoint is reported supported. The test deliberately preserves an unsupported outcome if the single-call reference overshoots a later target.
- Existing native behavior already isolated distinct instances through the required lifecycle actions. The changes therefore add qualification and test-only observations instead of a runtime behavior rewrite.
- `API-06` and `QUAL-01` receive evidence contributions only. Phase-wide requirements remain pending; `SND-04`, `QUAL-01`, and `QUAL-02` are not marked complete by this plan.

## TDD Gate Compliance

Neither task produced a valid RED result. Initial Task 1 failures came from fixture construction/assertion mistakes (bundle-envelope sizing, variant event counts, hexadecimal YM register addresses, and checking a final converter phase that was zero); these were corrected and are not treated as behavior failures. After correction, the planned isolation behavior passed on the existing runtime. For Task 2 the unchanged JUnit report was submitted to `gsd_run check tdd-red-evidence`; the classifier returned `INVALID_RED (unexpected_green)`, and semantic review confirmed that the lifecycle assertions executed and passed. Those records remain under ignored `build/owned-debug/` output. Since investigation found no missing behavior, no implementation-only GREEN commit was manufactured. Task commits contain test qualification, private instrumentation, and contract documentation.

## Deviations from Plan

No runtime behavior fix or dependency change was needed. The requested test, audit, documentation, and sanitizer work is complete; the unexpected-green TDD results are recorded above rather than misreported as RED evidence.

## Issues Encountered

- The fixture builder initially counted the fixed GNMV envelope against the region-data size cap, expected the wrong variant event counts, and used decimal YM register numbers. The assertion also initially required a nonzero final 125-phase value instead of checking an intermediate phase. Correcting those test setup details produced the intended fixture, event coverage, and partition assertion. These preliminary failures are not valid RED evidence.
- The sanitizer build reported unused-parameter warnings from pinned YMFM code. They are existing third-party warnings and are not part of this plan's changed behavior.
- No stub was introduced. The stub-pattern scan found only the unchanged `src/instance.c` comment referencing an upstream TODO outside this plan's edits.

## User Setup Required

None - no external service or user configuration is required.

## Next Plan Readiness

Plan07-03 is complete. Phase07 remains executing and incomplete at 3/7 plans. Plan07-04 is the next ready plan within the already authorized phase execution; named verification/UAT and shipping have not started. This plan does not qualify private game audio, frontend device playback, arbitrary instruction partitions, same-instance concurrency, or physical YM2610 behavior.

---
*Phase: 07-sound-and-scenario-qualification*
*Completed: 2026-10-23*

## Self-Check: PASSED

- The summary exists and records the measured task commit count and plan heads.
- Task commits `06892b49` and `9a5c0982` are ancestors of the plan head.
- No new stub markers or public API changes were introduced.
