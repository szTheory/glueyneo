---
phase: 04-native-playable-continuation
plan: "06"
subsystem: testing
tags: [native-state, mvs, z80, ym2610, allocation-failure, minimizer]
requires:
  - phase: 04-native-playable-continuation
    provides: ["bounded MVS state capture, validation and atomic restore from 04-04/04-05"]
provides:
  - "Synthetic hostile outer and nested state corpus with continuation and ownership witnesses"
  - "Reachable Z80/YM validator negative controls and bounded state recipe minimizer"
  - "Measured C/C++ restore allocation sweep with failure unwind and success-after-sweep evidence"
affects: [04-07, 04-08, phase-04-verification]
actuals:
  tokens: 34362
  tasks: 2
  commits: 2
commits: 2
plan_head_before: 8e823e98902b3adc5398e93e98cafadf679783a2
plan_head_after: cdbdc79c9f66258db07a686e1a5be415f7174f03
tech-stack:
  added: []
  patterns: ["Per-instance C allocation failpoints and thread-local YM allocation scopes in test builds"]
key-files:
  created:
    - tests/fuzz/state_mutation.c
    - tests/fuzz/state_oom.c
    - tests/fuzz/state_regressions.json
    - tests/fuzz/verify_state_controls.py
    - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/04-native-playable-continuation/04-06-EXECUTION-LEDGER.json
    - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/04-native-playable-continuation/04-06-RED-EVIDENCE.json
    - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/04-native-playable-continuation/04-06-HOSTILE-RED-EVIDENCE.json
  modified:
    - CMakeLists.txt
    - src/instance.c
    - src/sdk_private.h
    - src/mvs/mvs_bus.c
    - src/chips/z80_candidate.c
    - src/chips/z80_candidate.h
    - src/chips/ym2610_candidate.cpp
    - src/chips/ym2610_candidate.h
    - third_party/ymfm/src/ymfm.h
    - third_party/ymfm/src/ymfm_adpcm.cpp
    - third_party/ymfm/src/ymfm_fm.ipp
    - third_party/ymfm/NOTICE.md
    - docs/rights-inventory.md
    - tests/chips/check_ym2610.py
    - tests/fuzz/minimize.py
    - tests/sdk/test_state.c
key-decisions:
  - "Keep all allocation failpoints test-only and scoped to the target instance or current YM import invocation."
  - "Measure the actual staging sites and requested bytes reached by public restore, rather than deriving a memory bound from serialized length."
patterns-established:
  - "Rejected public imports are checked against a future output/time witness, retained save-RAM identity and independent peer."
  - "Hostile recipe and minimizer controls name the exact accepted input, rejection reason and assertion under test."
requirements-completed: [STATE-03, STATE-04, EVID-05]
coverage:
  - id: D1
    description: "Hostile outer/nested state corpus proves bounded rejection, validator reachability and continuation preservation."
    requirement: STATE-03
    verification:
      - kind: integration
        ref: "ctest --preset sdk-debug --no-tests=error -R ^sdk_state_hostile$ --output-on-failure"
        status: pass
    human_judgment: false
  - id: D2
    description: "C and C++ restore allocations are failed one by one with unwind, retained-owner, peer and eventual-success checks."
    requirement: STATE-04
    verification:
      - kind: integration
        ref: "ctest --preset sdk-debug --no-tests=error -R ^sdk_state_oom$ --output-on-failure"
        status: pass
    human_judgment: false
  - id: D3
    description: "State recipe minimizer preserves the exact assertion and rejects clean, unrelated, crashing, sanitizer and timeout controls."
    requirement: EVID-05
    verification:
      - kind: unit
        ref: "ctest --preset sdk-debug --no-tests=error -R ^sdk_state_minimizer$ --output-on-failure"
        status: pass
    human_judgment: false
duration: 56m
completed: 2026-10-25
status: complete
---

# Phase 04 Plan 06: Hostile State Imports and OOM Summary

**Nested hostile-state import controls and measured C/C++ restore-failure unwind sweeps**

## Performance

- **Duration:** 56m
- **Started:** 2026-10-26T01:55:47Z
- **Completed:** 2026-10-26T02:52:18Z
- **Tasks:** 2
- **Files modified:** 27

## Accomplishments

- Added a synthetic corpus of 32 named public-state recipes covering outer framing, compatibility identities, section structure, Z80 semantics and YM2610 nested state. Every rejection checks bounded diagnostics, input preservation, future guest/video/PCM/time observations, retained save-RAM identity and an independent peer.
- Added Z80 and YM validator-disabled negative controls that must trip the named invalid-import assertion, plus exact corpus-to-case registration checks.
- Swept the actual public restore path: two Z80 C allocation sites and 38 YM C++ construction points. Every forced failure returned OOM, unwound partial state, preserved the target and peer witnesses, and was followed by a successful restore after the sweep.
- Extended the state-aware minimizer with bounded execution and exact-recipe/assertion matching; its clean, unrelated, crash, sanitizer and timeout controls all reject.
- Recorded the final Debug fixture measurement at source `cdbdc79c9f66`: 224,113-byte state; 0 outer-parser and 0 CPU-state heap allocation sites; 2 Z80 sites with 208 requested-byte high-water; 38 YM construction points with 6,632 requested-byte high-water (site failures `6,1,6,24,0,0,1`); one observed host restore used 91,000 ns of process CPU time. Emulated time remains guest cycles.

## Task Commits

Each task was committed atomically:

1. **Task 1: Add deterministic outer/nested hostile-state corpus with live witnesses** — `3dffd011` (`test`)
2. **Task 2: Sweep staging OOM and minimize public regressions** — `cdbdc79c` (`test`)

The plan commit count is measured from `8e823e98902b3adc5398e93e98cafadf679783a2`: 2 task commits, ending at `cdbdc79c9f66258db07a686e1a5be415f7174f03`.

## Decisions Made

- Kept C failpoints in the target instance and YM C++ failpoints in a thread-local import scope, compiled only for test builds.
- Reported YM requested object bytes separately from encoded payload length; the measurement excludes allocator metadata and stack-resident staging.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] Preserve the OOM status from Z80 staging**
- **Found during:** Task 2 (allocation failure sweep)
- **Issue:** A real failure at the Z80 state-staging allocation was reported as invalid media.
- **Fix:** Mapped `Z80_CANDIDATE_OUT_OF_MEMORY` to `GN_STATUS_OUT_OF_MEMORY` at the public restore boundary.
- **Files modified:** `src/instance.c`
- **Verification:** Every enumerated Z80 and YM failpoint rejects with OOM; focused OOM and full SDK suites pass.
- **Committed in:** `3dffd011`

**2. [Rule 3 - Blocking] Refresh YMFM source digest pins after test instrumentation**
- **Found during:** Task 1 (first full SDK verification)
- **Issue:** The first full run failed `ym2610_admission`, `sdk_host_closure`, and `runtime_host_source_audit` because their expected YMFM digests predated the test-only allocation instrumentation.
- **Fix:** Updated the exact source digests and rights provenance for the three modified YMFM files; preserved the failed run in the execution ledger.
- **Files modified:** `tests/chips/check_ym2610.py`, `third_party/ymfm/NOTICE.md`, `docs/rights-inventory.md`
- **Verification:** The exact-commit full SDK run passed 72/72.
- **Committed in:** `3dffd011`

**3. [Rule 2 - Missing Critical] Avoid printing retained memory addresses**
- **Found during:** Task 2 (direct OOM report review)
- **Issue:** Numeric assertions printed raw save-RAM addresses in test output.
- **Fix:** Keep the identity checks but log only boolean equality results.
- **Files modified:** `tests/fuzz/state_mutation.c`, `tests/fuzz/state_oom.c`
- **Verification:** Focused hostile/OOM/minimizer tests pass and owner assertions print only `0`/`1`.
- **Committed in:** `cdbdc79c`

**Total deviations:** 3 auto-fixed (1 bug, 1 blocking verification issue, 1 test-output disclosure)
**Impact on plan:** All fixes were needed for correct status reporting, source integrity checks and safe public test output. No runtime API or feature scope was added.

## Test Runs and Issues Encountered

- RED evidence is retained in `04-06-RED-EVIDENCE.json` and `04-06-HOSTILE-RED-EVIDENCE.json`; each records the intentional failing assertion before its implementation fix.
- Final committed-revision command: `cmake --preset sdk-debug && cmake --build --preset sdk-debug -j 4 && ctest --preset sdk-debug --no-tests=error --output-on-failure` — **72/72 passed** in 321.80 seconds. Focused hostile/OOM/minimizer tests also passed 3/3.
- The allocation report counts requested object bytes at real instrumented construction sites; it does not include allocator metadata or stack bytes. The single host latency sample is a Debug fixture observation, not a performance claim.
- No stubs, skipped tests or unrun verification steps remain for this plan.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

Plan 04-06 is complete. Phase 04 remains incomplete: plans 04-07 and 04-08 plus phase-level verification remain. `STATE-03`, `STATE-04` and `EVID-05` remain pending in the workstream requirements until the Phase 04 goal is verified. The measured restore allocation sweep closes the prior staging-measurement blocker for this fixture; its allocator-overhead and stack-use limits are stated above.

---
*Phase: 04-native-playable-continuation*
*Completed: 2026-10-25*

## Self-Check: PASSED

- Summary, execution ledger, both RED evidence files, hostile corpus, OOM sweep and minimizer are present.
- Task commits `3dffd011` and `cdbdc79c` are ancestors of the current plan head.
