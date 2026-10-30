---
phase: 04-native-playable-continuation
plan: "10"
subsystem: native-state
tags: [ym2610, state-restore, timers, hostile-input, rights-inventory]
requires:
  - phase: 04-native-playable-continuation
    provides: staged YM restore, MVS section validation, and hostile-input harness
provides:
  - YM timer-active flags, deadlines, and busy deadline are checked against the staged chip using source-derived bounds.
  - Five negative controls prove their named validator is active before applying its isolated bypass.
  - Rights records bind changed corpus, fixture, and test-source bytes to repository commits.
affects: [04-11-native-playable-continuation]
actuals:
  tokens: 27934
  tasks: 2
  commits: 6
plan_head_before: c3e498a51225e59878090bc2d5633c55cd49b924
plan_head_after: 8a1a5023dfcf8937917b7394f053d3d8ccdaac4f
tech-stack:
  added: []
  patterns:
    - Validate wrapper-to-chip relations after YM traversal and before staged candidate acceptance.
    - Keep validation bypasses one-shot and behind SDK test-hook compilation.
key-files:
  created:
    - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/04-native-playable-continuation/04-10-01-RED-EVIDENCE.json
    - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/04-native-playable-continuation/04-10-02-RED-EVIDENCE.json
    - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/04-native-playable-continuation/04-10-A5-PRECONDITION-FAILURES.json
    - tests/fuzz/test_state_controls.py
  modified:
    - src/chips/ym2610_candidate.cpp
    - src/chips/ym2610_candidate.h
    - src/instance.c
    - src/sdk_private.h
    - tests/fuzz/state_mutation.c
    - tests/fuzz/state_regressions.json
    - tests/fuzz/verify_state_controls.py
    - tests/sdk/state_fixture.h
    - tests/sdk/test_state.c
    - tests/workflow/test_public_content.py
    - docs/rights-inventory.md
key-decisions:
  - "Source maxima use 24 operators and prescale 6: Timer A 147456 clocks, Timer B 589824 clocks, and busy 192 clocks."
  - "The active-timer A5 repair uses a dedicated fixture variant and leaves the shared guest baseline unchanged."
  - "The YM IRQ test bypass has its own one-shot instance field and does not arm the Z80 failpoint."
  - "Rights inventory updates follow the commits holding each byte sequence, with the final inventory refresh isolated."
patterns-established:
  - "Match active timer flags to chip state and bound only future active deadlines."
  - "Allow expired busy deadlines and use subtraction for overflow-safe future bounds."
requirements-completed: []
coverage:
  - id: D1
    description: Forged YM timer and busy relations are rejected while boundary-valid states remain accepted.
    requirement: STATE-03
    verification:
      - kind: integration
        ref: python3 tools/verify_sdk.py --suite state
        status: pass
      - kind: unit
        ref: python3 tests/fuzz/verify_state_controls.py build/sdk-debug/sdk_state_mutation
        status: pass
    human_judgment: false
  - id: D2
    description: All five controls prove the active validator and fail only at the intentional expected-rejection assertion.
    requirement: STATE-03
    verification:
      - kind: unit
        ref: five negative-control selector suites
        status: pass
      - kind: unit
        ref: NO_COLOR=1 python3 tests/fuzz/test_state_controls.py
        status: pass
    human_judgment: false
  - id: D3
    description: Rights rows match the recorded fixture, recipe corpus, and reporter test bytes.
    requirement: EVID-05
    verification:
      - kind: unit
        ref: tests/workflow/test_public_content.py::test_repository_inventory_matches_recorded_fixture_and_dependency_bytes
        status: pass
      - kind: integration
        ref: public_content.scan_inputs(history_text="")
        status: pass
      - kind: integration
        ref: rights_revision_errors
        status: pass
    human_judgment: false
duration: 31m
completed: 2026-10-26
status: complete
---

# Phase 04 Plan 10: Native Playable Continuation Summary

**YM timer-active, deadline, and busy-window relations now reject inconsistent snapshots before staged YM state is accepted.**

## Performance

- Duration: 31 min
- Started: 2026-10-26T17:44:29Z
- Completed: 2026-10-26T18:15:45Z
- Tasks: 2
- Files modified: 15 task files; summary and scoped planning metadata are separate.

## Accomplishments

- Added the staged YM wrapper-to-chip relation check. It matches timer_active flags to chip timer_running state, bounds active deadlines at offsets 24 and 32, and checks busy_end at offset 16. Busy deadlines at or before now remain valid.
- Added four capture-derived recipes and exact-boundary acceptance cases. A dedicated fixture variant keeps Timer A active after one frame; the hostile matrix asserts both active and inactive timer captures.
- Added IRQ, timer, and busy negative controls. All five selectors emit their marker, pass their named precheck, and exit 1 only on the expected-rejection assertion.
- Updated rights records for the recipe corpus, changed fixture interface, and new unittest reporter. The inventory now has 95 items.

## Source-Derived Assumptions

A1, A2, and A6 were confirmed against the pinned vendored ymfm code:

- A1: ymfm_fm.ipp lines 1500–1520 sets m_timer_running together with ymfm_set_timer on enable and clears both on disable. Timer A's minimum period is one clock; Timer B's 16-clock minimum can be reduced by at most 15 clocks at lines 1613–1614. With 24 operators and minimum prescale 2, the smallest enabled duration is 48 clocks. The candidate clock starts at zero and advances one clock at a time, so zero/negative duration handling cannot disagree with the running flag for ordinary bounded captures.
- A2: Timer A's period max is 1024 and Timer B's is 4096 (ymfm_fm.ipp lines 1507–1512). The maximum prescale 6 gives conservative limits when prescale changes after arming: 1024×24×6=147456 and 4096×24×6=589824. Traversal already requires active due > now; inactive deadlines remain unconstrained.
- A6: ym2610::write_data and write_data_hi are the YM2610 busy paths (ymfm_opn.cpp lines 2021–2057 and 2078–2096); each sets 32×prescale, so the maximum is 192 clocks. There is no lower bound because reset sets busy_end to zero and expired values are valid. Future differences are checked with subtraction to avoid overflow.

These are source-derived limits from the pinned implementation, not new claims about hardware truth.

## TDD Gate Compliance

| Task | RED | GREEN |
| --- | --- | --- |
| Timer and busy relations | 04-10-01-RED-EVIDENCE.json classified RED_EVIDENCE_OK; a forged timer recipe was accepted before enforcement. Both fixture guards passed. | Hostile matrix and SDK state suite passed, including the four recipes and boundary cases. |
| Per-selector controls | 04-10-02-RED-EVIDENCE.json classified RED_EVIDENCE_OK; the IRQ precheck rejected with CPU_STATE in sound section 4 and preserved the target, then the unavailable bypass arm caused the planned failure. | Reporter unittest passed; five-control verifier passed with 48 cases and 1046 assertions. |

No bound or expected value was relaxed. No refactor-only commit was needed.

## Verification

- Debug and Release SDK presets configured and built successfully; Release emitted only existing vendored ymfm unused-parameter warnings.
- Five-control verifier: 48 cases and 1046 assertions.
- SDK state suite: 13/13 cases and 2580 assertions.
- All five selector suites exited 1 only at the deliberate expected-rejection assertion; all three new relation prechecks passed.
- Reporter unittest passed.
- Focused rights inventory test passed with 95 items; scan_inputs(history_text="") passed; RIGHTS_REVISION_ERRORS was 0.
- Both RED evidence records reclassified as RED_EVIDENCE_OK. git diff --check passed.

## Task Commits

1. Task 1 RED: 186754aa — test(04-10): add failing YM wrapper relation cases
2. Task 1 implementation: 1c3c75a6 — feat(04-10): enforce YM timer and busy relations
3. Task 2 RED: 45d7fc4f — test(04-10): add YM relation negative controls
4. Task 2 implementation: 00037cb6 — feat(04-10): add YM IRQ relation bypass selector
5. Rights-count test update: f51915ab — test(04-10): account for added rights source
6. Inventory-only update: 8a1a5023dfcf8937917b7394f053d3d8ccdaac4f — docs(04-10): refresh native state rights records

## Files Created and Modified

- RED evidence: 04-10-01-RED-EVIDENCE.json and 04-10-02-RED-EVIDENCE.json.
- Failed A5 fixture results: 04-10-A5-PRECONDITION-FAILURES.json.
- Runtime: src/chips/ym2610_candidate.cpp, src/chips/ym2610_candidate.h, src/instance.c, src/sdk_private.h.
- Harness and fixtures: tests/fuzz/state_mutation.c, tests/fuzz/state_regressions.json, tests/fuzz/verify_state_controls.py, tests/fuzz/test_state_controls.py, tests/sdk/state_fixture.h, tests/sdk/test_state.c.
- Inventory: docs/rights-inventory.md; its exact count assertion in tests/workflow/test_public_content.py is 95.

## Deviations from Plan

### Auto-fixed Issues

1. [Rule 3 - Blocking] Repair A5 with an isolated active-timer fixture.
   - Found before Task 1 relation work. Initial captures had no active timer; the default ISR acknowledged with 0x10 and cleared the timer load bit after one frame.
   - Added a dedicated long-period Timer A fixture variant with ISR acknowledgement 0x11, advanced target and witness once, and asserted active and inactive timer states. Both original failures remain in the A5 evidence file.
   - Files: tests/sdk/state_fixture.h, tests/fuzz/state_mutation.c.
   - Verified by the two fixture guards and the final hostile matrix.
   - Commit: 186754aa.

2. [Rule 3 - Blocking] Add classifiable RED evidence for the direct IRQ selector.
   - The selector is invoked as a direct Unity executable suite and no new CTest name is permitted. The installed RED classifier needs a supported reporter.
   - Added a stdlib unittest wrapper asserting the IRQ active precheck, acceptance marker, and expected-rejection assertion.
   - Verified RED_EVIDENCE_OK before implementation and the same unittest green afterward.
   - Files: tests/fuzz/test_state_controls.py, tests/fuzz/state_mutation.c, tests/sdk/test_state.c, tests/fuzz/verify_state_controls.py.
   - Commits: 45d7fc4f, 00037cb6.

3. [Rule 2 - Missing Critical] Refresh rights for new and changed test sources.
   - The fixture edit changed an existing inventoried file; the reporter unittest added a new rights candidate. The inventory test also had a fixed count of 94.
   - Updated fixture and corpus digests/revisions, added the reporter source row, and updated the count to 95.
   - Verified inventory, scan_inputs, and rights revision binding.
   - Commits: f51915ab, 8a1a5023.

Total deviations: 3 auto-fixed (two Rule 3, one Rule 2). No scope expansion beyond the fixture, reporter, and required rights bindings.

## Issues Encountered

Initial inventory checks identified, in order, the missing reporter row, a stale fixture digest, and the prior 94-item assertion. Those were fixed and the final 95-item inventory and full source scan passed. Stub scan found no new stubs; lexical matches were pre-existing comments and test sentinels outside changed lines.

## User Setup Required

None.

## Self-Check: PASSED

- Summary file exists and all six task commits are ancestors of the current HEAD.
- Task counts, measured plan heads, rights item count, and verification results match the recorded runs.

## Next Phase Readiness

Plan 04-10 is complete. Phase 04 remains incomplete; 04-11 and phase-level verification have not started. Phase requirements STATE-03 and EVID-05 remain pending.

---
Phase: 04-native-playable-continuation
Completed: 2026-10-26
