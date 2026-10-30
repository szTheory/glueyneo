---
phase: 04-native-playable-continuation
plan: "05"
subsystem: native-state
tags: [state, continuation, isolation, evidence]
dependency-graph:
  requires: [04-04 canonical native state transactions and codecs]
  provides: [observation-sensitive continuation and isolation evidence]
  affects: [04-06, 04-07, 04-08]
tech-stack:
  added: []
  patterns: [public capture/restore witnesses, exact-signature omission controls, different-instance concurrency]
key-files:
  created: [tests/sdk/state_fixture.h, tests/sdk/state_controls.py]
  modified: [tests/sdk/test_state.c, CMakeLists.txt, src/sdk_private.h, src/instance.c, tests/fixture/ORACLE.md, tests/fixture/rights-manifest.json]
decisions:
  - "Use private test seeds only to reach deterministic machine states; capture and restore through the public API."
  - "Keep test-only machine observations behind the private SDK interface and enabled test build."
  - "Run concurrent operations only on distinct instances with disjoint caller buffers."
metrics:
  duration: 20m32s
  completed: 2026-10-26
status: complete
actuals:
  tokens: 14836
  tasks: 2
  commits: 3
commits: 3
plan_head_before: fc9ba641c4efee322fd0c335f8f0f8eb4ab6fa3f
plan_head_after: ec63a04be767b950ed7bcb33cef80e75c01e816c
---

# Phase 04 Plan 05: Native State Continuation and Isolation Summary

Added public-API machine continuation witnesses that compare future guest effects, full raw video and PCM, and machine time across independent instances and repeated restores.

## Completed Tasks

### 04-05-01: Public whole-machine witness and omission controls

- Added reusable public guest fixtures that reach nontrivial CPU, board, video, sound, YM timer/filter, calendar/watchdog, interrupt, and frame/cycle carry states.
- Compared continued execution against independent uninterrupted witnesses using guest memory effects, complete raw frames, all delivered PCM samples and counts, and elapsed/call-cycle observations.
- Added controlled state omissions and a supervisor that requires the expected named future-observation assertion while rejecting unknown selectors, unrelated failures, crashes, sanitizer errors, timeouts, and zero-result children.
- Added a private test-build machine observer for the board/time facts needed by the test oracle; no public ABI or serialized-state format changed.

### 04-05-02: Repeated restore and distinguishable-instance isolation

- Exercised repeated restore, restore after progress, same-payload rejection, and clean unload/reload against the same future observation witness.
- Compared distinguishable A/B/C schedules to serial references after interleaving and concurrent compatibility-query/restore calls on separate instances. Guarded caller buffers and retained save-RAM addresses with sentinels.
- Added source ancestry, oracle scope, rights, and content identities for the generated public fixture. Generator storage is transferred, overwritten, and released before the public continuation checks.

## Verification

- TDD RED: temporarily disabled the test-only machine observer; `sdk_state_continuation` failed at the intended `sdk.state.nontrivial-calendar-watchdog-and-irq` observation. CTest JUnit recorded the one intended failure, and `gsd_run check tdd-red-evidence` returned `RED_EVIDENCE_OK` (`target_test_failed`). The observer was restored before proceeding.
- Focused build and suites: `cmake --build --preset sdk-debug --target sdk_state_test` followed by `ctest --preset sdk-debug --no-tests=error -R '^sdk_state_(continuation|controls|isolation|repeat)$' --output-on-failure` — **4/4 passed**, 14.60 seconds reported.
- Full debug suite: `cmake --preset sdk-debug`, `cmake --build --preset sdk-debug`, and `ctest --preset sdk-debug --no-tests=error --output-on-failure` — **69/69 passed**, 259.51 seconds total test time.
- `git diff --check`, manifest JSON parsing, and SHA-256/byte-count checks for the new public fixture, test, supervisor, and oracle record passed.
- The prior 04-04 timeout was repaired and its follow-up verification was green before this plan; it is not an open failure. This plan did not measure aggregate C/C++ staging peak memory; that measurement belongs to 04-06. Ordinary threaded success does not establish TSan coverage; 04-08 owns that check.

## Decisions Made

- State corruption controls run through public restore and are judged by their named future output/time assertion, not snapshot-byte inequality.
- Test-only board observations remain private to test builds. Concurrent calls cover separate instances only; overlapping calls on one instance remain outside the contract.
- Fixture rights and oracle ancestry are explicit; no private game, BIOS, or captured output bytes were added.
- STATE-01, STATE-02, STATE-04, and EVID-05 remain pending at the shared phase gate; this plan does not mark phase requirements complete.

## Deviations from Plan

### Auto-added missing critical harness functionality

**1. [Rule 2 - Missing critical harness functionality] Added a dedicated exact-signature supervisor.**
- **Found during:** Task 04-05-01
- **Issue:** The required omission-control gate must reject crashes, timeouts, unknown selectors, zero cases, and unrelated assertion failures while accepting only each expected named observation failure.
- **Fix:** Added `tests/sdk/state_controls.py` and registered the supervisor-backed CTest control suite.
- **Files modified:** `tests/sdk/state_controls.py`, `CMakeLists.txt`
- **Commit:** `c0199f57`

## Known Stubs

None.

## Self-Check: PASSED

- Summary file exists at the required workstream phase path.
- Task commits `c0199f57`, `cdf4ad4d`, and `ec63a04b` are ancestors of the plan head recorded above.
- No unexpected tracked deletions were introduced.
