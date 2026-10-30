---
phase: 04-native-playable-continuation
plan: "03"
subsystem: native-state
tags:
  - ym2610
  - ymfm
  - canonical-state
  - staging
  - allocation-failure
dependency_graph:
  requires:
    - 04-01 private native-state C contract
    - Pinned YMFM YM2610 source closure
  provides:
    - Private checked GYM1 v1 YM2610 continuation traversal
    - YM wrapper clock/timer state, held output, and destination callback rebind
    - Nested hostile-input validation and C++ allocation failure evidence
    - Field-level YM state map and refreshed source/license provenance
  affects:
    - 04-04 whole-MVS state staging and continuation
    - Later private native-state consumers
tech_stack:
  added: []
  patterns:
    - Explicit canonical big-endian visitor alongside legacy YMFM traversal
    - Source-derived nested field validation before staged execution
    - Inert staging callbacks followed by allocation-free destination rebinding
    - Test-target-only failpoints at real allocation sites
key_files:
  created:
    - docs/state-ym-inventory.md
  modified:
    - CMakeLists.txt
    - docs/rights-inventory.md
    - docs/state-inventory.md
    - src/chips/ym2610_candidate.cpp
    - src/chips/ym2610_candidate.h
    - tests/chips/check_ym2610.py
    - tests/sdk/test_sdk.c
    - third_party/ymfm/NOTICE.md
    - third_party/ymfm/src/ymfm.h
    - third_party/ymfm/src/ymfm_adpcm.cpp
    - third_party/ymfm/src/ymfm_adpcm.h
    - third_party/ymfm/src/ymfm_fm.h
    - third_party/ymfm/src/ymfm_fm.ipp
    - third_party/ymfm/src/ymfm_opn.cpp
    - third_party/ymfm/src/ymfm_opn.h
    - third_party/ymfm/src/ymfm_ssg.cpp
    - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/04-native-playable-continuation/deferred-items.md
decisions:
  - Keep GYM1 v1 private behind the C candidate seam; it is not a public save-state ABI or durable snapshot contract.
  - Serialize wrapper clocks/timers, SSG resampler phase/held output, and the omitted YM2610 held FM output because they affect future output.
  - Reconstruct FM caches and resampler function pointers from fixed candidate configuration; rebind callbacks from the destination owner.
  - Compile allocation failpoints only in test builds and inject at actual constructor/vector growth sites.
patterns-established:
  - Checked state capture builds privately and copies to caller storage only after successful complete traversal.
  - State validation reports exact underflow/trailing offsets and rejects noncanonical booleans, enums, and source-derived ranges.
metrics:
  duration: 37m32s
  completed_date: "2026-10-25"
status: complete
actuals:
  tokens: 28906.75
  tasks: 2
  commits: 9
commits: 9
plan_head_before: 1872445e5089864a0133b2701f50eb4ddcd9dee9
plan_head_after: 17cecdd8ed568c68e0607c7ebe960dce10d34dda
---

# Phase 04 Plan 03: YM2610 continuation state Summary

Added private `GYM1` v1 YM2610 continuation with checked nested traversal, wrapper timing, held output, safe callback rebinding, and swept allocation failures.

## Performance

- **Duration:** 37m32s
- **Started:** 2026-10-25T23:39:01Z
- **Completed:** 2026-10-26T00:16:33Z
- **Tasks:** 2
- **Files modified:** 18

## Completed Tasks

| Task | Result | RED / GREEN commits |
| --- | --- | --- |
| 04-03-01: Round-trip YM chip and wrapper state with exact checked traversal | Complete | `89443d62` RED / `2354ebf4` GREEN |
| 04-03-02: Inject every C++ state-allocation failure and finish the chip contract | Complete | `c55f4abb` RED / `6a72a014` GREEN |

## Implementation

- Added a private checked canonical big-endian YMFM visitor while preserving the existing little-endian traversal for its other consumers. `GYM1` v1 includes wrapper clocks, busy/timer deadlines and active flags, clock remainder, total clocks, selected registers, the complete nested YM2610 traversal, and held FM output that upstream `ym2610::save_restore` omits.
- Validated exact length, magic/version, booleans, enums, timer and divider relations, YM2610 address/EOS masks, FM status/prescale/key/envelope/feedback ranges, SSG phase counters, and ADPCM decoder bounds. Capture measures the pinned traversal, builds into private storage, and copies to the caller only after success. Stage uses inert callbacks; destination bindings are supplied by a no-allocation/no-callback rebind.
- Added nonzero future PCM, timer, and IRQ continuation evidence after destroying the source owner and rebinding an independent destination. The hostile-input test rejects every truncated prefix and extension length, invalid EOS/boolean/enum/range values, and confirms failed staging leaves the candidate's bytes and callback observations unchanged.
- Swept 38 actual candidate-construction allocation points for both candidate creation and staging, plus all 12 state-vector growth allocations observed on this Apple Clang 21.0.0.21000101 / Debug runtime. Every injected allocation failure maps through the C boundary; partial object lifetimes balance, capture leaves caller bytes untouched, and rebind allocates nothing.
- Recorded the field/validation map in [`state-ym-inventory.md`](../../../../../docs/state-ym-inventory.md), refreshed the YMFM notice and rights/source hashes, and updated the general state inventory to distinguish the private YM codec from the still-unsupported public MVS profile.

## TDD Gate Compliance

| Task | RED evidence | GREEN evidence | REFACTOR | Status |
| --- | --- | --- | --- | --- |
| 04-03-01 | `sdk.state-ym.rejects-invalid-eos-status` accepted `0xff` at chip offset 55 instead of rejecting it; CTest JUnit classifier returned `RED_EVIDENCE_OK`. Record/report: `build/sdk-debug/04-03-01-red-evidence.json`, `build/sdk-debug/04-03-01-red.xml`. | Checked YM2610 EOS-mask validation and held-output traversal; focused suite passed. | No separate cleanup commit was needed. | PASS |
| 04-03-02 | `sdk.state-ym.candidate-construction-failpoint-sweep` observed 1 failure where the RED assertion expected 37; nested allocation points were not yet intercepted. Classifier returned `RED_EVIDENCE_OK`. Record/report: `build/sdk-debug/04-03-02-red-evidence.json`, `build/sdk-debug/04-03-02-red.xml`. | Actual nested constructor and vector growth failpoints passed; final coverage is 38 constructor/staging points and 12 capture-vector growth points on this runtime. | No separate cleanup commit was needed. | PASS |

Both RED reports were fresh CTest JUnit runs. The intended target assertions failed; their passing sibling continuation tests, fixtures, build, and report parsing established semantic RED rather than setup or discovery failures.

## Test Results

- `cmake --preset sdk-debug && cmake --build --preset sdk-debug && build/sdk-debug/sdk_diagnostic state-ym` — PASS; 3 Unity cases, 0 failures, 31 assertions. Build profile: Debug, AppleClang 21.0.0.21000101, sanitizer `NONE`.
- `ctest --preset sdk-debug --no-tests=error -R '^sdk_state_ym$' --output-on-failure` — PASS, 1/1 CTest target.
- `python3 tests/chips/check_ym2610.py source` plus YM admission/host-closure/source-audit CTests — PASS, 3/3 after refreshing the intentional source patch hashes.
- Provenance/package-doc/source-audit CTests after the final documentation update — PASS, 6/6 including fixture setup.
- `ctest --preset sdk-debug --no-tests=error --output-on-failure` — PASS, 64/64; 151.75 seconds. The first full run failed three checks because the YM admission and host-source audits still pinned pre-plan source hashes; see Deviations for the repair.
- The source check verifies the pinned upstream revision `81aec25ccbb98f4873a255f7551ac4dadac59b4a`, BSD-3-Clause license, all nine source files, and current file digests. The plan's exact local YMFM source patch hash is recorded in `third_party/ymfm/NOTICE.md`.
- Stub scan across changed implementation, tests, and documentation found no TODO/FIXME/placeholder stubs. No plan verification was skipped.

## Additional Plan Commits

- `55b827e0` — test every truncated prefix and extension length and preserve the live candidate after hostile staging.
- `15663da8` — update the YM source digest gate and rights inventory for the intentional checked traversal patch.
- `7ae1ac60` — document the exact YM field inventory, source patch, and current source hashes.
- `5414b010` — refresh the general state inventory so it no longer describes the YM codec as future work.
- `17cecdd8` — record the repeated unrelated workstream-config warning in the phase deferred-items ledger.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 3 - Blocking issue] Refresh stale YM source provenance gates**
- **Found during:** Overall sdk-debug verification.
- **Issue:** The checked traversal intentionally changed eight pinned YMFM files, so `ym2610_admission`, `sdk_host_closure`, and `runtime_host_source_audit` rejected the new source hashes.
- **Fix:** Updated the source checker and public rights inventory to match the exact bytes and retained upstream ancestry; recorded the patch hash in the notice.
- **Files modified:** `tests/chips/check_ym2610.py`, `docs/rights-inventory.md`, `third_party/ymfm/NOTICE.md`.
- **Verification:** Source gate, all three affected CTests, and the final 64/64 full suite passed.
- **Committed in:** `15663da8` and `7ae1ac60`.

**2. [Rule 2 - Missing critical documentation] Refresh the shared native state inventory**
- **Found during:** Final documentation review.
- **Issue:** `docs/state-inventory.md` still described the YM codec and held-output audit as future 04-03 work after this plan completed them.
- **Fix:** Documented the completed private YM codec and kept the public MVS state limitation explicit until integrated board state exists.
- **Files modified:** `docs/state-inventory.md`.
- **Verification:** Provenance and package-doc CTests passed after the update.
- **Committed in:** `5414b010`.

**Total deviations:** 2 auto-fixed (Rule 2: 1; Rule 3: 1).
**Impact on plan:** Both changes keep current source identity checks and continuation guidance accurate; no dependency or public API scope was added.

## Issues Encountered

- The shared `.git` plan ledger still pointed at an October 7 commit from a different workstream. The dispatch-provided 04-03 base (`1872445e`) was restored as the ledger baseline before measuring 9 plan commits, 18 changed files, and 115,627 diff characters / 4 = 28,906.75 actual tokens.
- CMake printed the pre-existing warning that `planning_security_register_consistency` was not registered because the root config points at a missing workstream path. The shared config was left untouched, and the repeated warning is recorded in [`deferred-items.md`](./deferred-items.md).

## User Setup Required

None - no external service or local configuration is required.

## Limits and Next Plan Readiness

The YM continuation seam remains private and is not a public or durable save-state ABI. Phase 04 still rejects public MVS state until 04-04 integrates the board/device state and proves whole-machine staging/application. No claim is made about broad game compatibility or physical-chip behavior. Plan 04-03 is complete; Phase 04 remains in progress at 3/8 plans, and the phase-level requirement checkboxes remain open pending all plans and goal verification.

## Self-Check: PASSED

The summary, YM state inventory, and deferred-items ledger exist. All nine plan commits are ancestors of the plan HEAD recorded above.

