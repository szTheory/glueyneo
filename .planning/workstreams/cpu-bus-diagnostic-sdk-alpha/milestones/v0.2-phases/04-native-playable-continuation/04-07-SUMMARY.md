---
phase: 04-native-playable-continuation
plan: "07"
subsystem: testing
tags: [native-state, mvs, process-isolation, debug-release, provenance]
requires:
  - phase: 04-native-playable-continuation
    provides: ["Public diagnostic and MVS state capture/restore contracts from plans 04-01 through 04-06"]
provides:
  - "Exited exporter and fresh importer process continuation witnesses for diagnostic and authored MVS media"
  - "Full SDK Release configure/build/test presets and distinct Debug/Release exchange CTest"
  - "Measured, source-bound Debug/Release continuation matrix limited to one executed macOS arm64 pair"
affects: [phase-04-verification, native-state, sdk-state-exchange]
actuals:
  tokens: 19953
  tasks: 2
  commits: 5
commits: 5
plan_head_before: bc4ab8c5236775b3427d8df6046edd622d58b569
plan_head_after: e57a000a62be9599767ba42e11859626e157f64d
tech-stack:
  added: []
  patterns:
    - "Host-only bounded child-process supervisor passes state bytes through temporary files; the native core has no filesystem dependency."
    - "Compile-command digests, dependency source identities, normalized fixture identities and exact future-trace hashes bind named exchange evidence."
key-files:
  created:
    - tests/sdk/state_process.c
    - tests/sdk/test_state_exchange.py
    - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/04-native-playable-continuation/04-07-01-RED-EVIDENCE.json
    - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/04-native-playable-continuation/04-07-02-RED-EVIDENCE.json
  modified:
    - CMakeLists.txt
    - CMakePresets.json
    - docs/native-state.md
    - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/04-native-playable-continuation/deferred-items.md
key-decisions:
  - "Record source revision and source-content hashes as build freshness/provenance; keep native import gates on schema, profile, configuration and normalized media identity."
  - "Register cross-build CTest only when both full-SDK Debug and Release runners exist, pass distinct paths, and never configure or build recursively from the test."
patterns-established:
  - "Fresh-process state tests require exporter exit before importer start, distinct process IDs, independently loaded media, and exact future output equality."
  - "Cross-build compatibility claims name the tested compiler, platform, options, dependencies, media, input schedule and observation counts."
requirements-completed: []
coverage:
  - id: D1
    description: "Fresh diagnostic and MVS importers continue exact futures after exporter exit, with independent media and distinguishable peers."
    verification:
      - kind: integration
        ref: "ctest --preset sdk-debug --no-tests=error -R ^sdk_state_process$ --output-on-failure"
        status: pass
    human_judgment: false
  - id: D2
    description: "Distinct full-SDK Debug and Release processes exchange and continue diagnostic and MVS state in both directions."
    verification:
      - kind: integration
        ref: "python3 tests/sdk/test_state_exchange.py --debug-runner build/sdk-debug/sdk_state_process --release-runner build/sdk-release/sdk_state_process --mode exchange"
        status: pass
      - kind: integration
        ref: "ctest --preset sdk-release --no-tests=error -R ^sdk_state_exchange$ --output-on-failure"
        status: pass
    human_judgment: false
  - id: D3
    description: "The complete full-SDK Debug suite and named support matrix pass with explicit platform and source limits."
    verification:
      - kind: integration
        ref: "ctest --preset sdk-debug --no-tests=error --output-on-failure (74/74)"
        status: pass
    human_judgment: false
duration: 20m
completed: 2026-10-26
status: complete
---

# Phase 04 Plan 07: Fresh-Process Continuation Summary

**Fresh-process native continuation and bidirectional full-SDK Debug/Release exchange with exact MVS pixels, PCM, guest effects and emulated time**

## Performance

- **Duration:** 20 minutes, from the first recorded RED execution through final implementation and verification.
- **Started:** 2026-10-26T03:09:45Z (first recorded RED run).
- **Completed:** 2026-10-26.
- **Tasks:** 2.
- **Files modified:** 8 plan files, excluding this summary and unrelated user edits.

## Accomplishments

- Added a host-only supervisor and C child executable. The exporter exits before the importer starts; the importer reloads independently generated diagnostic or authored MVS media, restores public state, repeats import and peer-isolation controls, then produces a byte-exact future witness.
- Added full-SDK `sdk-release` configure, build and test presets. The exchange runner verifies same-build controls and distinct Debug-to-Release and Release-to-Debug processes for both profiles. It records current source and dirty-content identities, compile-command/options digests, CMake/compiler/platform, pinned dependency identities, normalized media/input identities, exact observation hashes and nonzero output counts.
- Published the single passing support pair in `docs/native-state.md`. It is limited to Darwin 25.6.0 arm64, Ninja, CMake 4.4.3 and AppleClang 21.0.0.21000101. No other OS, architecture, compiler, distribution or shipped-package combination is qualified.
- Kept each child to 60 seconds wall time, 30 seconds CPU and 16 KiB combined output. Across the final eight-pair exchange run, the highest observed child use was 3.941 CPU seconds, 4.007 wall seconds and 1,197 output bytes; the largest state payload was 224,113 bytes.
- The final committed-revision exchange passed 8 pair cases and 176 supervisor assertions. Both directions matched 12 diagnostic observations (132 cycles) and four MVS observations (811,010 cycles, 1,146,880 raw video bytes with 48 nonzero bytes, 3,244 delivered PCM frames / 6,488 sample values with 4,186 nonzero values). The MVS payload was 224,113 bytes; diagnostic payload was 4,336 bytes.
- Full-SDK Release configure and build passed. Full-SDK Debug CTest passed 74/74 tests with zero skipped tests in 331.02 seconds. The Release `sdk_state_exchange` CTest passed 1/1 in 18.55 seconds.

## Task Commits

1. **Task 1 RED: Add failing fresh-process continuation witness** — `22c7acff` (`test`).
2. **Task 1 GREEN: Implement fresh-process state continuation** — `aa3b3db6` (`feat`).
3. **Task 2 RED: Reject same-binary configuration exchange** — `9d9f0982` (`test`).
4. **Task 2 GREEN: Add full SDK Debug/Release state exchange** — `1aee4c03` (`feat`).
5. **Measured matrix and deferred warning note** — `e57a000a` (`docs`).

The plan head advanced from `bc4ab8c5236775b3427d8df6046edd622d58b569` to `e57a000a` through five measured commits. TDD evidence is retained in `04-07-01-RED-EVIDENCE.json` and `04-07-02-RED-EVIDENCE.json`; both records passed `gsd-tools check tdd-red-evidence`. RED reached the exact named future-observation mismatch for Task 1 and the identical-runner rejection for Task 2. Each task's Green path passed its focused checks.

## Files Created/Modified

- `tests/sdk/state_process.c` — public capture/restore child actor with diagnostic and MVS future observation streams.
- `tests/sdk/test_state_exchange.py` — bounded subprocess lifecycle, state transfer, exact future comparison, cross-build provenance and failure records.
- `CMakeLists.txt` — strict C17 child target, focused process CTest and conditional distinct-runner exchange CTest.
- `CMakePresets.json` — compile-command-enabled full SDK Debug and separate Release configure/build/test presets, bounded to two jobs.
- `docs/native-state.md` — exact named compatibility matrix and limits.
- `04-07-01-RED-EVIDENCE.json`, `04-07-02-RED-EVIDENCE.json` — machine-checked TDD RED records.
- `deferred-items.md` — note for existing unused-parameter warnings in unchanged vendored ymfm sources.

## Decisions Made

- Source revision and source-content digests are recorded for freshness and provenance. They do not gate the native state import; schema, profile, configuration and normalized media identities remain the import compatibility gates.
- The exchange CTest is registered only when both full-SDK executable paths exist. The supervisor resolves and rejects identical paths before launching children; it does not invoke CMake or build recursively.
- The support matrix names only the observed macOS arm64 / AppleClang pair and exact current source, dependency, build-option, media and input identities.

## TDD Gate Compliance

| Task | RED evidence | GREEN evidence |
| --- | --- | --- |
| 04-07-01 | `sdk_state_process` failed at `sdk.state.process.mvs.fresh-process-future-observations-exact` after distinct exporter/importer processes and complete traces. | Focused process CTest passed; final full Debug suite passed 74/74. |
| 04-07-02 | `sdk_state_exchange` failed at `sdk.state.exchange.distinct-debug-release-runners` when passed the same executable twice. | Debug focused CTests passed 2/2, Release exchange CTest passed 1/1, and the final source-bound command passed all 8 pair cases / 176 assertions. |

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 3 - Blocking] Keep MVS test assertions enabled in Release**

- **Found during:** Task 2 full-SDK Release build.
- **Issue:** Release's `NDEBUG` removed standard `assert` expressions from `tests/mvs/test_mvs.c`; variables used by those assertions then failed the strict `-Werror` build, and the assertions would have been absent from Release tests.
- **Fix:** Added `/UNDEBUG` or `-UNDEBUG` to the `mvs_test` and `mvs_observations_test` targets, preserving assertion evaluation in both configurations.
- **Files modified:** `CMakeLists.txt`.
- **Verification:** Full `sdk-release` build passed; final full Debug CTest passed 74/74; distinct Debug/Release exchange passed.
- **Committed in:** `1aee4c03`.

**Total deviations:** 1 auto-fixed blocking issue.
**Impact on plan:** Required to build and keep the full SDK Release tests meaningful; no runtime library or public API behavior changed.

## Issues Encountered and Limits

- The first Release build exposed the `NDEBUG` issue above. A provenance parser initially missed the backticks around the pinned Z80 revision; the parser was corrected. One run after editing the supervisor intentionally failed its stale-binary source-content check; both build trees were reconfigured and rebuilt before the passing source-bound exchange. These failed results remain in ignored `build/sdk-debug/state-exchange-failures/` records; temporary fixture and payload files were cleaned.
- Release compilation emitted unused-parameter warnings from unchanged vendored ymfm source. They are noted in `deferred-items.md`; no vendored source was changed for this plan.
- Only one OS/architecture/compiler combination was executed. The matrix does not establish broader platform support, shipped-package continuation, durable saves or a stable public ABI.
- No stubs, skipped tests or unrun plan verification remain. Intentional empty Unity setup/teardown hooks perform no fixture work; each child mode owns its explicit fixture setup and teardown.

## User Setup Required

None. No external service or secret is used.

## Next Phase Readiness

Plan 04-07 is complete. Phase 04 remains incomplete: Plan 04-08 and phase-level goal verification remain. The five Phase 04 requirements remain pending in the workstream requirements until that verification; this plan did not update requirement checkboxes. Continue with Plan 04-08 only after the authorized plan boundary is released.

---
*Phase: 04-native-playable-continuation*
*Completed: 2026-10-26*

## Self-Check: PASSED

- Summary exists and `gsd-tools verify-summary` passed.
- Task commits `22c7acff`, `aa3b3db6`, `9d9f0982`, `1aee4c03` and matrix commit `e57a000a` are ancestors of the current plan head.
- Final full-SDK Debug JUnit record confirms 74 tests, zero unsuccessful cases and zero skipped tests.
