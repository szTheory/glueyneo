---
phase: 04-native-playable-continuation
plan: "11"
subsystem: native-state
tags: [ym2610, state-restore, timer-validation, provenance, documentation]

requires:
  - phase: 04-native-playable-continuation
    provides: Staged YM restore checks, hostile state recipes, and the rights inventory repair
provides:
  - Capture and restore documentation tied to the implemented YM validation boundaries
  - A machine-checkable relation map connecting check symbols to hostile recipes
  - Current state, sanitizer, CTest, rights, and source-scan evidence with the historical correction
affects: [phase-04-verification, native-state-contract]

actuals:
  tokens: 2182
  tasks: 2
  commits: 3
plan_head_before: 4535ff15934e94c26ae1955170ad27b8bd8599c2
plan_head_after: 792061e0baaedc7bca7d1700a360f45cee232d55

tech-stack:
  added: []
  patterns:
    - "Map only enforced relations to the validator and hostile recipe that cover them."
    - "Document scalar traversal constraints separately from wrapper-to-chip relations."

key-files:
  created:
    - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/04-native-playable-continuation/04-11-SUMMARY.md
  modified:
    - docs/native-state.md
    - docs/state-ym-inventory.md
    - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/04-native-playable-continuation/deferred-items.md
    - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/STATE.md
    - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/ROADMAP.md

key-decisions:
  - "Keep the internal IRQ formula and inactive-timer deadlines explicitly outside the enforced relation claims."
  - "Preserve the history-size deferral and correct the historical rights-pass statement additively."

requirements-completed: []
coverage:
  - id: D1
    description: "The capture boundary and YM relation claims match the implementation, with a five-row check-to-recipe map."
    requirement: STATE-03
    verification:
      - kind: integration
        ref: "cmake --build --preset sdk-debug; sdk_state_mutation hostile relation-map check"
        status: pass
    human_judgment: false
  - id: D2
    description: "Public-fixture continuation, hostile-input, sanitizer, and policy verification passed; private-scene evidence remains blocked/unavailable because its config was not readable."
    requirement: STATE-03
    verification:
      - kind: integration
        ref: "python3 tools/verify_sdk.py --suite state; python3 tools/verify_sdk.py --suite sanitizer; ctest --preset sdk-debug --no-tests=error --output-on-failure"
        status: pass
      - kind: integration
        ref: "python3 tools/verify_sdk.py --suite ci-policy; python3 tools/mvs/qualify_local_state.py --self-test"
        status: pass
    human_judgment: false
  - id: D3
    description: "The historical rights-digest failure is corrected without rewriting 04-08, and current source-tree rights and identity checks pass."
    requirement: EVID-05
    verification:
      - kind: unit
        ref: "PublicContentTests.test_repository_inventory_matches_recorded_fixture_and_dependency_bytes; rights_revision_errors"
        status: pass
      - kind: integration
        ref: "public_content.scan_inputs(history_text='')"
        status: pass
    human_judgment: false

duration: 28m
completed: 2026-10-26
status: complete
---

# Phase 04 Plan 11: Exact YM relation documentation and final evidence

**The native state docs now map each enforced YM relation to its check and hostile recipe, with public-fixture verification recorded at the tested revision.**

## Performance

- **Duration:** 28 min
- **Started:** approximately 2026-10-26T18:17:08Z (prior scoped state handoff)
- **Completed:** 2026-10-26T18:45:37Z
- **Tasks:** 2
- **Files created or modified:** 6

## Accomplishments

- Replaced the broad capture claim with the actual CPU, MVS fault, PCM, Z80, and YM capture checks. Restore relation checks are documented separately from capture.
- Added a five-row map from relation claims to validator symbols and hostile recipes. Source-derived timer and busy maxima are documented, and the chip-internal IRQ formula plus inactive-timer deadlines are explicitly marked as not enforced.
- Appended a dated correction for the false 04-08 rights-pass statement. The original 04-08 summary and earlier deferred-item text remain unchanged.
- Ran the required public-fixture continuation, sanitizer, full Debug CTest, policy, rights, and source-only content checks. The private selected scene was blocked/unavailable because its configuration was not set or readable.

## Relation enforcement map

| Claim | Check | Recipe | Negative-control selector |
|---|---|---|---|
| `sound.ym_irq` equals the staged YM chip IRQ state. | `gn_state_mvs_ym_irq_relation_valid` | `state.sound.ym-irq-mismatch` | `ym-irq-relation` |
| The chip timer is running while wrapper `timer_active` is false. | `check_wrapper_chip_relation` | `state.ym.timer-running-without-active` | `ym-timer-relation` |
| Wrapper `timer_active` is true while the chip timer is not running. | `check_wrapper_chip_relation` | `state.ym.timer-active-without-running` | `ym-timer-relation` |
| A future active deadline exceeds its source-derived maximum: 147456 clocks for A or 589824 for B. | `check_wrapper_chip_relation` | `state.ym.timer-due-beyond-period` | `ym-timer-relation` |
| A future `busy_end` exceeds 192 clocks after `now`; expired values remain valid. | `check_wrapper_chip_relation` | `state.ym.busy-end-beyond-window` | `ym-busy-relation` |

The active deadline lower bound (`timer_due > now`) is checked by YM traversal. The
relation map's timer recipe covers the upper-bound check; the wrapper-to-chip
validator checks the timer-running flags and future upper bounds before accepting
the staged candidate.

## Verification

The state, sanitizer, and full CTest runs used the Debug owned SDK on Darwin
arm64 with AppleClang 21.0.0.21000101, CMake 4.4.3, and Ninja 1.13.2. Their
source identity was `8f389d2b`; the later commits changed documentation and
planning metadata only.

- `cmake --build --preset sdk-debug`: passed; Ninja reported no work required.
- The enforcement-map check ran the hostile executable with subprocess exit
  checked: `MAP_ROWS 5 BAD []`. The follow-up greps confirmed the old blanket
  claim is gone, the non-enforcement statement is present, and the 147456,
  589824, and 192-clock bounds are documented.
- `python3 tools/verify_sdk.py --suite state`: passed 13/13 named cases with
  2,580 assertions in 39.46 seconds.
- `python3 tools/verify_sdk.py --suite sanitizer`: passed ASan+UBSan 10/10 and
  TSan 3/3 tests with 579,076 aggregate assertions in 89.74 seconds. The host
  could not provide process-tree RSS sampling; no RSS claim is made.
- `ctest --preset sdk-debug --no-tests=error --output-on-failure`: passed
  74/74 tests, zero skipped, in 311.20 seconds.
- `python3 tools/verify_sdk.py --suite ci-policy`: passed both policy tests.
- `python3 tools/mvs/qualify_local_state.py --self-test`: passed 1 case with
  30 assertions and two future frames (224,113 state bytes).
- The focused rights-inventory test passed; `RIGHTS_REVISION_ERRORS` was 0;
  `nm build/sdk-debug/libglueyneo.a` contained zero `test_bypass` symbols.
- `scan_inputs(history_text='')` returned `PUBLIC_CONTENT_SCAN pass` at
  `8f389d2b`; the scan included the tracked source tree, inventory, RED
  evidence, and NOTICE text, with history excluded.
- The private selected-scene command was not run: the configuration variable
  was absent or unreadable. This result is blocked/unavailable, not passed.
- The current full-history public-content scan remains deferred at
  `history-total-limit`; the source-only scan above passes.

## Historical rights-scan correction

At HEAD `b24cc96c`, the full public-content run first failed with
`rights-digest`: `third_party/ymfm/NOTICE.md`,
`tests/chips/check_ym2610.py`, and `tests/fuzz/state_regressions.json` had
drifted from `docs/rights-inventory.md`. The 04-08-SUMMARY.md statement that
source and rights checks passed, and the earlier deferred-items claim that the
inventory matched current sources, were false at that revision. Plan 04-09
Task 3 corrected the drift. With the rights drift repaired, the full-history
run's remaining failure is `history-total-limit`, which remains deferred.
The 04-08 summary is preserved unchanged.

## Task Commits

1. **Task 1: Exact relation documentation** — `8f389d2b` (`docs`)
2. **Task 2: Historical rights correction** — `0aae0723` (`docs`)
3. **Task 1 accuracy repair** — `792061e0` (`fix`)
4. **Plan metadata:** recorded in the final planning metadata commit.

## Files Created and Modified

- `docs/native-state.md` — accurate capture preconditions and named restore relation failures.
- `docs/state-ym-inventory.md` — source-derived limits, relation map, and explicit non-enforcement.
- `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/04-native-playable-continuation/deferred-items.md` — additive correction for the historical rights-digest failure.
- `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/04-native-playable-continuation/04-11-SUMMARY.md` — this execution record.
- `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/STATE.md` and `ROADMAP.md` — scoped plan progress only; phase and requirements remain pending.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Documentation claim] Separated the active-deadline lower bound from the wrapper-to-chip upper-bound validator**
- **Found during:** Focused repair review after Task 2.
- **Issue:** The first draft attributed the existing `timer_due > now` traversal check to `check_wrapper_chip_relation`, which enforces only the source-derived upper bound.
- **Fix:** Reworded the contract and narrowed the map row to the upper-bound relation.
- **Files modified:** `docs/native-state.md`, `docs/state-ym-inventory.md`.
- **Verification:** The map check passed with five rows and no missing symbols, recipes, or native-state citations.
- **Committed in:** `792061e0`.

**Total deviations:** 1 auto-fixed documentation issue.
**Impact on plan:** Kept the docs faithful to the existing checks; no runtime source or test changes.

## Issues Encountered

- The sandbox denied the initial Git index write. The authorized escalated retry committed only the reviewed plan files.
- A pre-existing local GSD plan ledger had an unrelated base. It was corrected to the dispatch-start HEAD before measuring the actuals; no tracked file was affected.
- Private selected-scene evidence remains unavailable until its configuration is readable.
- Full-history source scanning remains above the configured history-size bound; source-only scanning passes.

## User Setup Required

None.

## Next Phase Readiness

Plan 04-11 is complete and committed. Phase 04 remains incomplete, and
STATE-01..04 plus EVID-05 remain pending until phase-level verification. The
next named GSD step is `/gsd-verify-work 04 --ws cpu-bus-diagnostic-sdk-alpha`.
Do not start another phase or milestone from this plan.

## Self-Check: PASSED

- Summary file exists; all three task commits are ancestors of the current branch.
- The relation map check passed with five rows and no missing validator symbols, hostile recipes, or native-state citations.
- Required current-revision state, sanitizer, CTest, policy, rights, and source-only verification results are recorded above.
- The 04-08 summary remains unchanged.

---
*Phase: 04-native-playable-continuation*
*Plan: 11*
*Completed: 2026-10-26*

