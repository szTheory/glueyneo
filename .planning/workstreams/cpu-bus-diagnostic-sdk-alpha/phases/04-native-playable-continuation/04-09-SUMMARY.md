---
phase: 04-native-playable-continuation
plan: "09"
subsystem: native-state
tags: [ym2610, state-restore, irq, provenance, rights-inventory]

# Dependency graph
requires:
  - phase: 04-native-playable-continuation
    provides: staged Z80/YM candidates, decoded MVS sound state, and hostile state mutation harness
provides:
  - Staged MVS restore rejects a mismatch between sound.ym_irq and the YM2610 chip IRQ state before callback rebind.
  - Read-only ymfm IRQ/timer accessors and a private C IRQ accessor with pinned provenance.
  - Single-use YM state-validation test bypass consumed at stage entry, including allocation failure.
  - Six repaired rights-inventory rows with 94 total items and exact source-revision bindings.
affects: [04-10-native-playable-continuation, 04-11-native-playable-continuation]

# Actuals use chars/4 over the realized plan diff; commits are measured from the persisted plan ledger.
actuals:
  tokens: 34719
  tasks: 3
  commits: 4
plan_head_before: 07af97344388664fcb72b23400d97491eb25c407
plan_head_after: e4dfe41560456d25bba89c44ad08e29458df5d33

# Tech tracking
tech-stack:
  added: []
  patterns:
    - Read-only private accessors expose existing staged chip state without changing serialized state or callbacks.
    - Cross-section relations are checked after staging and before live rebind.
key-files:
  created:
    - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/04-native-playable-continuation/04-09-01-RED-EVIDENCE.json
    - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/04-native-playable-continuation/04-09-02-RED-EVIDENCE.json
  modified:
    - src/instance.c
    - src/chips/ym2610_candidate.h
    - src/chips/ym2610_candidate.cpp
    - third_party/ymfm/src/ymfm_fm.h
    - third_party/ymfm/src/ymfm_opn.h
    - third_party/ymfm/NOTICE.md
    - tests/chips/check_ym2610.py
    - tests/chips/test_ym2610.c
    - tests/fuzz/state_mutation.c
    - tests/fuzz/state_regressions.json
    - docs/rights-inventory.md
key-decisions:
  - Compare the sound wrapper IRQ with the staged YM chip IRQ at the existing MVS sound error location and retain the existing CPU_STATE reason/status ABI.
  - Consume the hooks-only bypass flag with std::exchange at state-stage entry so it cannot survive argument rejection or allocation failure.
  - Keep third-party source_revision values at the upstream ymfm pin; bind changed project-owned rows to the implementation commit 44166ce485e2de4ff21b858eab68b21571537ec8.
patterns-established:
  - Validate staged cross-section invariants before rebind or live mutation.
  - Keep one-shot state-validation hooks under the same test-only compile guard at declaration, setter, and consumer.

# Phase requirements remain open pending the remaining gap plans and phase-level verification.
requirements-completed: []
coverage:
  - id: D1
    description: Forged MVS sound YM IRQ mismatch is rejected before live mutation with the existing CPU_STATE/MVS_SOUND error and section-relative offset.
    requirement: STATE-03
    verification:
      - kind: integration
        ref: ctest --preset sdk-debug -R '^(sdk_state_hostile|sdk_state_oom|ym2610_admission)$'
        status: pass
      - kind: integration
        ref: sdk_state_mutation hostile includes state.sound.ym-irq-mismatch
        status: pass
    human_judgment: false
  - id: D2
    description: The admission test bypass is active once, consumed even when its stage allocation fails, and absent from the production archive.
    requirement: STATE-03
    verification:
      - kind: unit
        ref: ctest --preset sdk-debug -R '^ym2610_admission$'
        status: pass
      - kind: other
        ref: nm build/sdk-debug/libglueyneo.a | grep -c test_bypass == 0
        status: pass
    human_judgment: false
  - id: D3
    description: Rights digests and project-owned source revisions match the six changed shipped files.
    requirement: EVID-05
    verification:
      - kind: unit
        ref: tests/workflow/test_public_content.py::test_repository_inventory_matches_recorded_fixture_and_dependency_bytes
        status: pass
      - kind: integration
        ref: public_content.scan_inputs(history_text="")
        status: pass
    human_judgment: false

# Metrics
duration: 19m19s
completed: 2026-10-26
status: complete
---

# Phase 04 Plan 09: YM IRQ relation, single-use staging hook, and rights provenance

**Staged MVS restore now rejects a forged YM IRQ relation, the validation bypass is single-use, and all six affected rights rows match their committed bytes.**

## Performance

- **Duration:** 19m19s
- **Started:** 2026-10-26T17:13:30Z
- **Completed:** 2026-10-26T17:32:49Z
- **Tasks:** 3
- **Files modified:** 13 plan files

## Accomplishments

- Added read-only ymfm accessors and a private C seam, then compared `sound.ym_irq` with staged chip IRQ state before MVS callback rebind. Mismatch reports `GN_STATUS_INVALID_MEDIA`, `GN_STATE_REASON_CPU_STATE`, `GN_STATE_SECTION_MVS_SOUND`, and offset `sections[3] - input + z80_bytes + 1`; staged candidates are discarded before live state changes.
- Added the hostile recipe `state.sound.ym-irq-mismatch` and preserved its RED evidence. The WR-03 admission regression proves the bypass works once and is consumed even when the first staged-object allocation fails.
- Reconciled only the six planned rights rows, retaining the upstream ymfm revision and binding project-owned rows to commit `44166ce485e2de4ff21b858eab68b21571537ec8`.

## Task Commits

1. **Task 1 RED:** `b4d27951` — reproduce forged YM IRQ mismatch.
2. **Task 1 implementation:** `3c4f97f5` — enforce staged YM IRQ relation.
3. **Task 2:** `44166ce4` — consume validation bypass once; includes its RED evidence.
4. **Task 3:** `e4dfe415` — align the six rights rows; inventory-only commit.

## Verification

- RED evidence classifier returned `RED_EVIDENCE_OK` for both regressions. Task 1 observed restore status `GN_STATUS_OK` before the relation check; Task 2's Unity case failed at the first bypass assertion (`Expected 0 Was 1`) while the other eight admission tests passed.
- `cmake --build --preset sdk-debug` passed.
- `python3 tests/fuzz/verify_state_controls.py build/sdk-debug/sdk_state_mutation` passed the hostile matrix: 40 cases and 894 assertions. The direct hostile runner emitted `state.sound.ym-irq-mismatch` and passed after the fix.
- `ctest --preset sdk-debug --no-tests=error -R '^(sdk_state_hostile|sdk_state_oom|ym2610_admission)$' --output-on-failure` passed 3/3.
- Hook checks passed: the typo guard count is 0, `std::exchange` is present, the Unity test is registered, and the production archive contains no `test_bypass` symbol.
- The focused rights-inventory test passed with 94 items; `RIGHTS_REVISION_ERRORS` was 0; YM2610 admission passed; `scan_inputs(history_text="")` returned `pass`.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 2 - Missing test integration] Updated the YM2610 admission checker for the ninth Unity test.**
- **Found during:** Task 2
- **Issue:** The checker required exactly eight tests and did not recognize the new bypass regression, so it would reject a green Unity run.
- **Fix:** Added the test to the required result map and updated the expected Unity total to nine.
- **Files modified:** `tests/chips/check_ym2610.py`
- **Verification:** `ym2610_admission` passed after the update.
- **Commit:** `44166ce4`

## Issues Encountered and Deferred

- At plan start, the working tree already had rights-digest drift in `third_party/ymfm/NOTICE.md`, `tests/chips/check_ym2610.py`, and `tests/fuzz/state_regressions.json`; this plan did not cause that starting drift. The six-row repair also accounts for the two patched ymfm headers and the new YM2610 admission regression.
- The first Task 1 build caught `fm_engine_state()` placed in the wrong ymfm class. It was moved into `ym2610` before the implementation commit; the subsequent build and targeted regressions passed.
- The full-history public-content scan and the dated correction for historical 04-08 false pass claims remain assigned to 04-11. No historical SUMMARY was rewritten. Phase 04 remains incomplete; 04-10, 04-11, and phase-level verification remain.

## Self-Check: PASSED

---
*Phase: 04-native-playable-continuation*
*Plan: 09*
*Completed: 2026-10-26*

## Post-wave integration gate — 2026-10-26

The orchestrator ran the configured owned-debug build and full CTest gate after
plan completion. Initial outcome: **90/93 passed**, retained in the local wave
log. Failures were `owned_cpu_inventory_check` (two stale current distribution
hashes for CMakeLists.txt/CMakePresets.json), `sdk_state_exchange` (the external
sdk-debug/sdk-release runners carried stale source identities), and
`qualification_runner` (one receipt archive reported 38 missing members).

The current-source manifest was regenerated with the existing inventory tool;
only those two hashes changed in `efa6c84c`. The focused inventory CTest passed
1/1. Both full SDK configurations were reconfigured/rebuilt, and exchange passed
1/1. The receipt check passed in isolation and the complete qualification runner
passed 1/1 (184 Python cases); the first archive failure is preserved as an
intermittent observation, not retroactively relabeled a pass. No archive gate
was weakened and no historical acceptance receipt was regenerated.
