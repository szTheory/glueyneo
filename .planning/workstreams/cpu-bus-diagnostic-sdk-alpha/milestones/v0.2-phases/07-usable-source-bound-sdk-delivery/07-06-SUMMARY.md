---
phase: 07-usable-source-bound-sdk-delivery
plan: "06"
subsystem: release
tags: [sdk, archives, provenance, ctest, ci-routing]
requires:
  - phase: 07-usable-source-bound-sdk-delivery
    provides: [source-bound release builder, installed static/shared package baseline, published example guides]
provides:
  - offline source and SDK archives with the complete public continuation/persistence consumer closure
  - exact resource, manifest identity, tamper, and relocated command checks
  - current-source example identity and fail-safe CI/CTest inventories
affects: [07-usable-source-bound-sdk-delivery, 07-07 rights reconciliation, 07-08 delivery]
actuals:
  tokens: 12103
  tasks: 2
  commits: 4
  plan_head_before: 78f4f2f48c8304e5d6862619d9a3596c8821b295
  plan_head_after: 9c0fb45f78ec1164219dcf885ec887d8c3c38be2
tech-stack:
  added: []
  patterns: [archive-rooted offline command tests, exact example CTest inventory, fail-safe documentation path routing]
key-files:
  created:
    - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/07-usable-source-bound-sdk-delivery/07-06-01-RED-EVIDENCE.json
    - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/07-usable-source-bound-sdk-delivery/07-06-02-RED-EVIDENCE.json
  modified:
    - tools/release_manifest.py
    - tools/release_state.py
    - tests/consumers/check_package.py
    - tests/consumers/test_check_package.py
    - tests/consumers/test_release_consumer.py
    - docs/releasing.md
    - tools/sdk_evidence.py
    - tools/verify_sdk.py
    - tools/workflow/ci_policy.py
    - tests/workflow/test_ci_policy.py
key-decisions:
  - Keep the release rights scanner fail-closed and leave 07-07 to reconcile its current-source inventory.
  - Treat only known documentation file types under docs/ as docs-only; unknown paths keep both required CI jobs.
  - Reject boolean schema versions where an exact integer version is required.
patterns-established:
  - Build archive consumers only from files shipped with that archive, then run them after relocating the SDK prefix.
  - Require exact named continuation/persistence CTest membership with a positive denominator.
requirements-completed: [DOC-03, EVID-06]
coverage:
  - id: D1
    description: Extracted source and SDK archives contain runnable guide, continuation, persistence, recipe, helper, and notice closure.
    requirement: DOC-03
    verification:
      - kind: integration
        ref: tests/consumers/test_release_consumer.py#ReleaseConsumerTests.test_release_archive_rebuilds_offline_and_relocates_consumers
        status: pass
    human_judgment: false
  - id: D2
    description: Archive limits and release/download identity reject boundary, malformed-row, digest, commit, size, and tamper cases.
    verification:
      - kind: unit
        ref: tests/consumers/test_release_consumer.py#ArchiveMemberBoundaryTests
        status: pass
      - kind: unit
        ref: tests/consumers/test_release_consumer.py#ReleaseManifestBoundaryTests
        status: pass
    human_judgment: false
  - id: D3
    description: New runtime paths enter source identity and full CI routing, and recurring example inventories cannot be empty or partial.
    requirement: EVID-06
    verification:
      - kind: unit
        ref: tests/workflow/test_ci_policy.py#ExampleRoutingTests
        status: pass
      - kind: integration
        ref: tools/verify_sdk.py#suite_evidence (33 cases, 768 assertions, committed source 9c0fb45, clean relevant tree)
        status: pass
      - kind: integration
        ref: tools/verify_sdk.py#run_existing_ctest(examples) (5/5 named cases)
        status: pass
    human_judgment: false
duration: 26min
completed: 2026-10-28
status: complete
---

# Phase 07 Plan 06: Offline Archive and Example Routing Summary

**The source and SDK bundles now carry the runnable continuation/persistence example closure, with exact archive limits, manifest identity, and CI path checks.**

## Performance

- **Duration:** about 26 minutes.
- **Started:** approximately 2026-10-28T17:14:00Z.
- **Completed:** 2026-10-28T17:40:26Z.
- **Tasks:** 2/2 implementation tasks completed.
- **Files modified:** 13 plan-owned files, including two RED evidence records.
- **Example CTest cost:** 5/5 cases passed; CTest recorded 61.64 processor-seconds (about 1.03 runner-minutes) across the continuation and persistence groups with two workers. The broader matrix run stopped before this lane on an existing `sdk-controls` inventory mismatch, so its total critical path was not measured.

## Accomplishments

- The SDK bundle now includes the continuation and persistence examples, host helper, original public guest recipes, standalone consumer CMake project, manifest, linked guides, and Unity license alongside separate static/shared installs.
- The extracted source archive built offline. The documented guide ran 28 commands, checked 12 result records, and passed 143 assertions. Relocated static/shared consumers checked continuation frames, deterministic cycles, video and PCM trace equality, portable save consumption against a no-import control, and the distinct host-file outcome contract.
- Archive member count, member extent, and expanded-size tests use reduced test limits and cover limit-1, limit, and limit+1. Manifest regressions cover malformed rows, missing/extra assets, exact integer sizes, full digest/commit identity, schema booleans, and altered bytes.
- Current source identity now covers 116 unique existing files. The verifier enforces five exact continuation/persistence CTests and the documented static/shared guide command denominator. Unknown file types under `docs/` no longer take the docs-only route.

## Task Commits

1. **Task 1: Build and execute complete examples from actual offline archives** — RED `3a304472`; implementation `c4ccadba`.
2. **Task 2: Bind new paths, exact case membership, and fail-safe CI routing** — RED `80d29308`; implementation `9c0fb45f`.

The measured plan commit range is four commits, from `78f4f2f48c8304e5d6862619d9a3596c8821b295` through `9c0fb45f78ec1164219dcf885ec887d8c3c38be2`. The summary and active-state metadata are committed separately.

## Test Results

- **Pass:** python3 -m unittest discover -s tests/consumers -p test_check_package.py — 9/9.
- **Pass:** python3 -m unittest discover -s tests/workflow -p test_ci_policy.py — 2/2; python3 tests/workflow/test_ci_policy.py also passes.
- **Pass:** python3 tools/verify_sdk.py --suite evidence — 33 cases, 768 assertions, clean relevant tree at source `9c0fb45f`.
- **Pass:** exact continuation/persistence CTest lane — 5/5 named cases.
- **Partial:** the ordinary archive integration completed the offline build, guide commands, relocated consumers, and SDK archive scan, then failed its source archive scan with `rights-path-set`.
- **Fail, pending 07-07:** python3 tools/verify_sdk.py --suite release-consumer — 21/22 tests pass; the archive integration is the sole failure at the same source `rights-path-set` scanner check. No scanner or rights gate was moved or weakened.
- **Pass, reconciliation 2026-10-28:** `python3 tests/consumers/test_release_consumer.py` — 22/22; the refreshed 114-path rights inventory passed the actual source archive and SDK archive checks. The original failed result above remains historical evidence.
- **Unrelated existing failure:** python3 tools/verify_sdk.py --suite matrix stopped before the new example lane because the controls CTest expected `sdk_controls` but observed both `sdk_state_controls` and `sdk_controls`. The example lane was run and verified separately.

The source archive has 114 rights-candidate paths while the current rights inventory declares 95. No declared paths are stale in this archive; the following 19 actual paths have no inventory row:

- `tests/consumers/sanitizer_runtime.cpp`
- `tests/consumers/test_continuation_install.py`
- `tests/consumers/test_example_docs.py`
- `tests/consumers/test_persistence_install.py`
- `tests/fixture/public_persistence_guest.c`
- `tests/fixture/public_save_guest.c`
- `tests/libretro/frontend_observer_test.py`
- `tests/libretro/state_safety.c`
- `tests/libretro/test_frontend_registration.py`
- `tests/sdk/save_controls.py`
- `tests/sdk/save_fixture.c`
- `tests/sdk/save_fixture.h`
- `tests/sdk/save_host.c`
- `tests/sdk/save_host.h`
- `tests/sdk/save_process.c`
- `tests/sdk/test_save.c`
- `tests/sdk/test_save_lifecycle.c`
- `tests/sdk/test_save_process.py`
- `tests/sdk/test_save_registration.py`

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Correctness] Reject boolean schema versions instead of accepting `true` as integer version 1.**

- **Found during:** Task 1 boundary controls.
- **Issue:** Python considers `True == 1`, so release/download schema checks accepted a boolean value.
- **Fix:** Require an exact integer type in both downloaded-asset validation entrypoints and in packaged result records.
- **Files modified:** `tools/release_state.py`, `tests/consumers/test_release_consumer.py`.
- **Verification:** Boolean-schema regressions pass in the 21 passing release-consumer tests.
- **Committed in:** `c4ccadba`.

**Total deviations:** 1 auto-fixed correctness issue.
**Impact on plan:** No new dependency or release path; the rights inventory remains unchanged and fail-closed.

## Issues Encountered

- The original release-consumer failure is reconciled by the 2026-10-28 22/22 run above after 07-07 closed all 114 current rights-candidate paths. This resolves the archive path-set failure only; final sanitized-source qualification and actual protected delivery remain for 07-08. Do not mark DEL-06 complete from this plan.
- The broader matrix command also surfaced the pre-existing controls-label mismatch recorded above. It did not prevent the separate exact example CTest lane from passing.

## User Setup Required

None.

## Next Phase Readiness

Plan 07-06 implementation is complete and committed. Its archive acceptance is now reconciled by 07-07, but Phase 07 remains incomplete. DOC-03 and EVID-06 are complete; DEL-06 remains pending until 07-08 completes final sanitized-source checks and actual protected delivery. After the user continues, the next plan is `$gsd-execute-phase 07 --ws cpu-bus-diagnostic-sdk-alpha` (07-08).

---
*Phase: 07-usable-source-bound-sdk-delivery*
*Completed: 2026-10-28*

## Self-Check: PASSED

- Summary file exists at the required workstream phase path.
- All four task commits are ancestors of the current plan head.
- Measured plan commit count is four from the recorded base.
