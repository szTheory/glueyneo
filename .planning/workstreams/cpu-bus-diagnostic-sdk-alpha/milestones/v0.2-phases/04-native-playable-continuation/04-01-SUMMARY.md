---
phase: 04-native-playable-continuation
plan: "01"
subsystem: native-state
tags: [C17, CTest, SHA-256, diagnostic-continuation, state-inventory]
requires: []
provides:
  - Diagnostic CPU and 4 KiB RAM continuation API with canonical v1 encoding
  - Normalized media identity and independent native-state compatibility IDs
  - Field-by-field inventory for diagnostic and not-yet-supported MVS state
affects: [04-02, 04-03, 04-04, 04-05, 04-06, 04-07]
actuals:
  tokens: 31037
  tasks: 3
  commits: 6
commits: 6
plan_head_before: fab9138aaeafb32884f5e4531be2d8d073ccdd5c
plan_head_after: 6e1476120a8178c863b5e7b0736f8cd058c3bdd2
tech-stack:
  added: []
  patterns:
    - Named fixed-width big-endian state fields; never serialize native object bytes
    - Validate staged guest continuation before mutating destination-owned state
    - Keep diagnostic history and host bindings outside the guest snapshot
key-files:
  created:
    - docs/native-state.md
    - docs/state-inventory.md
    - tests/cmake/test_state_test_metadata.py
  modified:
    - include/glueyneo/glueyneo.h
    - src/instance.c
    - src/sdk_private.h
    - experiments/owned_cpu/cpu.h
    - experiments/owned_cpu/cpu.c
    - experiments/owned_cpu/state-inventory.json
    - experiments/owned_cpu/source-manifest.json
    - tests/sdk/test_sdk.c
    - CMakeLists.txt
    - tests/consumers/check_package.py
    - tests/consumers/test_exports.py
    - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/04-native-playable-continuation/deferred-items.md
key-decisions:
  - "Native v1 supports only the diagnostic CPU and mapped RAM; MVS profiles remain rejected until plans 04-02 through 04-04 add device codecs."
  - "Media, format, replay, ABI, profile, and configuration identities remain separate; durable-save identity remains unsupported."
  - "Preserve destination host bindings and reset only observation history whose contract explicitly permits reset."
patterns-established:
  - "Diagnostic state is encoded through named schema fields and fixed byte order, with exact-length and semantic validation before apply."
  - "State inventory classifies future-affecting fields separately from immutable media, reconstructible caches, host ownership, and diagnostics."
requirements-completed: [] # Phase requirements remain open while plans 04-02 through 04-08 are outstanding.
coverage:
  - id: D1
    description: "Diagnostic CPU/RAM capture, restore, and independent continuation witness"
    verification:
      - kind: unit
        ref: "tests/sdk/test_sdk.c#state-tracer; sdk_state_tracer"
        status: pass
    human_judgment: false
  - id: D2
    description: "Normalized media identity, independent compatibility IDs, and SHA-256 known-answer vectors"
    verification:
      - kind: unit
        ref: "tests/sdk/test_sdk.c#state-identity"
        status: pass
    human_judgment: false
  - id: D3
    description: "CTest labels/timeouts and inventory of diagnostic and future MVS state fields"
    verification:
      - kind: unit
        ref: "tests/cmake/test_state_test_metadata.py#test_both_state_suites_have_bounded_state_metadata"
        status: pass
      - kind: integration
        ref: "ctest --preset sdk-debug --no-tests=error --output-on-failure"
        status: pass
    human_judgment: false
duration: 32min
completed: 2026-10-25
status: complete
---

# Phase 04 Plan 01: Diagnostic native continuation summary

**Diagnostic CPU/RAM continuation with normalized SHA-256 media identity, independent compatibility IDs, and an explicit live-state inventory.**

## Performance

- **Duration:** 32 minutes
- **Started:** 2026-10-25T22:39:14Z
- **Completed:** 2026-10-25T23:11:18Z
- **Tasks:** 3/3
- **Files modified:** 14 files in the measured plan diff

## Accomplishments

- Added the public v1 diagnostic state API. The exact 4,336-byte envelope stores named 68000 state and 4 KiB mapped RAM in canonical big-endian sections; restore validates before applying and retains destination ownership.
- Added normalized role-ordered media SHA-256 identity, separate format/replay/ABI/profile/configuration IDs, an unsupported durable-save ID, and RFC 6234 known-answer vectors.
- Documented the current diagnostic boundary and classified live image, CPU, Z80, YM2610, calendar, board, protocol, and converter fields. The inventory identifies MVS codecs as later-plan obligations and calls out the pinned YM2610 held-output omission for 04-03 review.
- Registered `sdk_state_tracer` and `sdk_state_identity` with `sdk-state` labels and 60-second timeouts. Added a generated-CTest metadata regression and aligned the exact shared-library export contract with the five new public state symbols.

## Verification

- `build/sdk-debug/sdk_diagnostic state-tracer`: 1 case, 69 assertions passed.
- `build/sdk-debug/sdk_diagnostic state-identity`: 1 case, 50 assertions passed, including empty, `abc`, 56-byte padding-boundary, and 640-byte exact-block SHA-256 vectors.
- `python3 -m unittest discover -s tests/cmake -p 'test_state_test_metadata.py' -v`: 1 test passed; `sdk_state_registration` also passed in CTest.
- `python3 -m unittest discover -s tests/consumers -p 'test_exports.py' -v`: 12 tests passed.
- `python3 tools/owned_cpu/inventory.py check --build-dir build/owned-cpu`: passed; 31 owned fields and 10 compiled source files.
- Fresh final verification: `cmake --preset sdk-debug && cmake --build --preset sdk-debug && ctest --preset sdk-debug --no-tests=error --output-on-failure` — 63/63 CTest cases passed. This included both shared-package checks and the state metadata test.
- An earlier full-suite run recorded 61/63 passing; the two failures were the exact shared export contract rejecting the five newly public `gn_state_*` symbols. The export contract and Windows fixture were updated, the targeted package checks passed, and the fresh full run passed 63/63.

## Task Commits

1. **Task 1: Capture, restore and continue a diagnostic guest** — `53ce884a` RED, `e7bb8683` GREEN.
2. **Task 2: Qualify hash identity and publish the native contract** — `97dd3466` RED, `7a1cefef` GREEN.
3. **Task 3: Register state tests and classify fields** — `59fe5488` RED, `6e147612` GREEN.

Measured task commit count is 6 from `fab9138aaeafb32884f5e4531be2d8d073ccdd5c` through `6e1476120a8178c863b5e7b0736f8cd058c3bdd2`; the summary and execution-metadata commit follow separately.

## Files Created/Modified

- `include/glueyneo/glueyneo.h`, `src/instance.c`, `src/sdk_private.h` — public contract, normalized media identity, diagnostic envelope, validation, and atomic CPU/RAM apply.
- `experiments/owned_cpu/cpu.h`, `experiments/owned_cpu/cpu.c`, `experiments/owned_cpu/state-inventory.json`, `experiments/owned_cpu/source-manifest.json` — private production CPU continuation seam and refreshed ownership/source evidence.
- `tests/sdk/test_sdk.c` — real API tracer and identity suites.
- `docs/native-state.md`, `docs/state-inventory.md` — v1 contract and exhaustive current field mapping with explicit downstream limits.
- `CMakeLists.txt`, `tests/cmake/test_state_test_metadata.py` — state test registrations and label/timeout regression.
- `tests/consumers/check_package.py`, `tests/consumers/test_exports.py` — exact shared export contract for the new API.
- `deferred-items.md` — records the unrelated planning consistency check that CMake could not register for this workstream.

## Decisions Made

- Diagnostic v1 remains limited to CPU and mapped RAM; the API rejects MVS profiles until canonical validated Z80, YM2610, and board/device sections are implemented.
- Media identity uses normalized immutable bytes and role/extent metadata. The digest is an import identity check, not authenticity, provenance rights, or source equivalence.
- The new public state functions are included in the exact shared-library export contract; the package contract remains fail-closed for unknown exports.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] Updated the shared export contract for the new public state API**
- **Found during:** Overall verification after Task 3.
- **Issue:** Shared package build and consumer checks rejected the five intended `gn_state_*_v1` symbols as unexpected exports.
- **Fix:** Added the five state API names to the exact export set and its Windows DUMPBIN fixture.
- **Files modified:** `tests/consumers/check_package.py`, `tests/consumers/test_exports.py`.
- **Verification:** 12 export tests and both shared package CTests passed; fresh full suite passed 63/63.
- **Committed in:** `6e147612`.

**2. [Rule 3 - Blocking] Guarded a test helper from consumer builds**
- **Found during:** Task 1 (diagnostic state tracer).
- **Issue:** The strict production-consumer build saw a test-only helper as unused when test hooks were disabled.
- **Fix:** Compile the helper only when `GLUEYNEO_SDK_TEST_HOOKS` is enabled.
- **Files modified:** `tests/sdk/test_sdk.c`.
- **Verification:** The diagnostic tracer build and named suite passed after the guard.
- **Committed in:** `e7bb8683`.

### Verification Additions

- The first Task 2 RED attempt used Unity console output that the installed TDD classifier does not support. That attempt was rejected as invalid evidence; the same named identity test was rerun through the supported CTest JUnit report, which recorded the intended failing SHA test-hook assertion before GREEN. The JUnit evidence remains under ignored `build/sdk-debug/`.
- Task 3 adds `tests/cmake/test_state_test_metadata.py` and the small `sdk_state_registration` CTest. This directly checks the generated label/timeout properties so the requested metadata remains regression-tested.
- Task 1's first build caught a test helper that was unused in consumer builds; it was guarded by the test API compile definition, then the tracer verification passed.

**Total deviations:** 2 correctness/build repairs and 2 verification adaptations. **Impact:** all were limited to completing or proving the plan's public diagnostic contract; no MVS continuation behavior was added.

## Deferred Issues

- Configure reports `planning_security_register_consistency` as not registered because `.planning/workstreams/first-playable-game` is absent. It is outside this plan's scope; the issue is recorded in `deferred-items.md` and the shared `.planning/WINDOWS.md` ledger as entry 15 (`unrun-verify`).
- Plans 04-02 through 04-04 still need canonical device codecs and an integrated MVS continuation witness. The inventory specifically notes that pinned `ym2610::save_restore` omits held `m_last_fm` output state; 04-03 must validate and cover this before using that upstream traversal.
- Phase-wide requirements remain open. This plan does not establish complete MVS restoration, fresh-process exchange, durable saves, cross-build compatibility, or hardware fidelity.

## User Setup Required

None — no external service configuration is required.

## Next Phase Readiness

Plan 04-01 is complete. Its public diagnostic contract and field inventory are ready for the next execution plan. Phase 04 remains incomplete with plans 04-02 through 04-08 outstanding; no phase requirements are marked complete.

---
*Phase: 04-native-playable-continuation*
*Completed: 2026-10-25*

## Self-Check: PASSED

The summary, native-state documentation, field inventory, and metadata regression file exist. All six task commits are ancestors of the final task commit recorded above.
