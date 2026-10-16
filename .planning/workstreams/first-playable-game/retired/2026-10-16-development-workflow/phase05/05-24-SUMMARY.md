---
phase: 05-selected-mvs-boot
plan: 24
subsystem: testing
tags: [MVS, qualification, owned-68000, privacy, TDD]
requires:
  - phase: 05-selected-mvs-boot
    provides: bounded demand-loop state and the carried process, history, and MOVEM findings
provides:
  - Fresh-build enforcement and a dry-run freshness check for selected qualification
  - Audited plan-history dispositions with a tracked-plan privacy regression
  - Odd-address MOVEM.L address-error handling for the two admitted modes
  - Current loop-prerequisite validation record
affects: [05-25-demand-loop, GAME-02, qualification, owned-68000]
actuals:
  tokens: 10920
  tasks: 3
  commits: 8
tech-stack:
  added: []
  patterns: [build-and-confirm-before-qualification, object-bound-history-disposition, address-error-preflight]
key-files:
  created: [.planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-24-SUMMARY.md]
  modified: [tools/mvs/qualify_local_boot.py, tests/mvs/test_mvs_qualification.py, docs/mvs-media.md, docs/rights-inventory.md, tools/public_content.py, tests/workflow/test_public_content.py, experiments/owned_cpu/cpu.c, experiments/owned_cpu/cpu.h, experiments/owned_cpu/source-manifest.json, experiments/owned_cpu/state-inventory.json, tests/owned_cpu/test_semantics.c, .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-VALIDATION.md]
key-decisions:
  - "Require a successful target build and Ninja no-work confirmation before every selected qualification run."
  - "Limit historical privacy dispositions to the five audited plan blobs and the personal-path rule."
  - "Record the first candidate predecrement transfer address (An-4) in the exception frame as an implementation choice; the manuals do not establish word-write ordering."
patterns-established:
  - "Qualification freshness is explicit in reports and can be checked without running a guest."
  - "New tracked plan text is scanned unless its exact blob has an audited history disposition."
requirements-completed: []
coverage:
  - id: D1
    description: Qualification rebuilds the importer and qualifier and refuses stale or failed builds before guest work.
    verification:
      - kind: unit
        ref: tests/mvs/test_mvs_qualification.py#qualifier freshness regressions
        status: pass
      - kind: integration
        ref: ctest --preset sdk-debug -R '^(mvs_import_contract|mvs_import_mutation)$'
        status: pass
      - kind: other
        ref: python3 tools/mvs/qualify_local_boot.py --check-fresh
        status: pass
    human_judgment: false
  - id: D2
    description: Five audited history objects are narrowly dispositioned and new tracked plan text is privacy-checked.
    verification:
      - kind: unit
        ref: tests/workflow/test_public_content.py#test_tracked_plan_text_has_no_unaudited_privacy_finding
        status: pass
      - kind: integration
        ref: python3 -I tools/public_content.py --root . --history-revision HEAD
        status: pass
    human_judgment: false
  - id: D3
    description: Odd-address MOVEM.L transfers enter vector 3 without operand access or register/base mutation.
    verification:
      - kind: unit
        ref: tests/owned_cpu/test_semantics.c#MOVEM.L odd-address regressions
        status: pass
      - kind: integration
        ref: ctest --preset owned-debug --output-on-failure --no-tests=error
        status: pass
      - kind: integration
        ref: ctest --preset sdk-debug -R '^mvs_' --output-on-failure --no-tests=error
        status: pass
      - kind: other
        ref: python3 tools/owned_cpu/inventory.py check --build-dir build/owned-debug
        status: pass
    human_judgment: false
  - id: D4
    description: Validation record captures the prerequisite fixes and preserves C=20 with no new rerun row.
    verification:
      - kind: other
        ref: validation record privacy and rerun-table checks
        status: pass
    human_judgment: false
duration: 15min
completed: 2026-10-13
status: complete
plan_head_before: 09348992f24e90b600ee81d74564dee32bf00f24
plan_head_after: d3806fb8cd6b52e872598408ed5290d2b777c407
commits: 8
---

# Phase 05 Plan 24: Loop Prerequisites Summary

**Selected qualification now verifies fresh binaries, audited plan-history privacy findings are narrowly dispositioned, and odd-address MOVEM.L accesses take the 68000 address-error exception.**

## Performance

- **Duration:** 15 minutes
- **Started:** 2026-10-13T17:04:18Z
- **Completed:** 2026-10-13T17:18:57Z
- **Tasks:** 3
- **Files modified:** 12

## Accomplishments

- The selected-run wrapper builds `mvs_importer` and `mvs_qualify`, verifies both are up to date, reports `qualifier_build`, and exposes `--check-fresh` without starting a guest.
- Five audited plan-text history objects now have exact object-bound dispositions; a regression catches privacy findings in future tracked plan files.
- Odd initial addresses for both admitted MOVEM.L transfer modes enter vector 3 with the expected 50-cycle frame and no transfer-side effects. CPU identity records were refreshed, and the neighboring MOVE.B label now matches its encoding.
- The validation record captures these prerequisites while preserving the halted-loop state: GAME-02 remains Pending, C remains 20, and no rerun row was added.

## Task Commits

1. **Task 1: Qualifier freshness** — `8f726d7` RED, `7e24959` GREEN, `8ad7a4d` rights inventory.
2. **Task 2: Tracked plan-text privacy** — `40c66e7` RED, `a6af286` GREEN.
3. **Task 3: MOVEM.L odd-address exception** — `7c15256` RED, `f7a05b2` GREEN, `d3806fb` validation record.

**Plan metadata:** written after task commits; metadata commit follows self-check.

## Files Created/Modified

- `tools/mvs/qualify_local_boot.py` and `tests/mvs/test_mvs_qualification.py` — enforce and test freshness before selected qualification.
- `docs/mvs-media.md` and `docs/rights-inventory.md` — document freshness behavior and keep the rights row current.
- `tools/public_content.py` and `tests/workflow/test_public_content.py` — exact historical dispositions and future plan-text guard.
- `experiments/owned_cpu/cpu.c`, `cpu.h`, `source-manifest.json`, and `state-inventory.json` — address-error entry and refreshed identity evidence.
- `tests/owned_cpu/test_semantics.c` — test-first postincrement/predecrement regressions and corrected neighbor label.
- `05-VALIDATION.md` — prerequisite and carried-finding record.

## Decisions Made

- Every selected qualification requires both a successful build and a no-work dry run; a dry-run-only command supports preflight checks.
- Historical dispositions apply only to the five audited object IDs and the specific personal-path rule.
- For predecrement MOVEM.L, the frame records An−4, the candidate's first transfer address. This is documented as an implementation choice because the manuals do not establish the order of the two word writes.
- GAME-02 remains Pending: this prerequisite repair does not run a guest or establish qualification.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] Adjusted the audited-disposition reason to pass the public-content gate**
- **Found during:** Task 2
- **Issue:** The initial reason wording itself matched the private-root detector, so the commit failed G3.
- **Fix:** Reworded the reason without embedding the detector pattern; the object IDs, paths, rule scope, and audit result remain unchanged.
- **Files modified:** `tools/public_content.py`
- **Verification:** G3 passed after amending the Task 2 GREEN commit; the 19 public-content tests and full history scan passed.
- **Committed in:** `a6af286`

**Total deviations:** 1 auto-fixed (Rule 1 - Bug). **Impact:** The narrowly audited disposition was preserved while making its explanation pass the same public-content gate.

## Issues Encountered

- Unity's console output is not one of the TDD classifier's native report formats. The actual complete output was mechanically adapted to TAP, with each observed Unity PASS/FAIL result mapped one-to-one; the unchanged raw report was retained temporarily for review. The classifier returned `RED_EVIDENCE_OK` for both planned target failures, and semantic review confirmed they failed on the intended frame-write assertion.
- The first whole-suite run exposed expected stale owned-CPU inventory records while the RED test and CPU source were being changed. The exact identity and hash fields named by `inventory.py check` were refreshed; the final check passed.

## User Setup Required

None.

## Decision for user visibility

The five plan-text objects are `01c43d2ff4a4` (05-21-PLAN.md), `016eafeba35b` (05-22-PLAN.md), `167aa3a8021e` (05-22-PLAN.md), `a39d0178b83c` (05-22-PLAN.md), and `fe678bd5cf7d` (05-22-PLAN.md). A value-free audit verified an empty user component in all five matches. This follows the reversible Phase 04 precedent (`d494fd4`); the historical commits remain intact, no publication occurs in this plan, and nothing is published before 05-17. Deleting the five dispositions before publication remains reversible.

## TDD Gate Compliance

| Task | RED evidence | GREEN | Refactor | Status |
|---|---|---|---|---|
| 1 — qualifier freshness | `8f726d7`; planned target assertions failed; classifier `RED_EVIDENCE_OK` | `7e24959` | Not needed | Pass |
| 2 — plan-text privacy | `40c66e7`; planned target assertion failed; classifier `RED_EVIDENCE_OK` | `a6af286` | Not needed | Pass |
| 3 — MOVEM.L odd address | `7c15256`; both named tests failed only on the planned frame assertion; classifier `RED_EVIDENCE_OK` | `f7a05b2` | Not needed | Pass |

## Verification

- `ctest --preset owned-debug --output-on-failure --no-tests=error` — 65/65 passed.
- `ctest --preset sdk-debug -R '^mvs_' --output-on-failure --no-tests=error` — 9/9 passed.
- `python3 tools/owned_cpu/inventory.py check --build-dir build/owned-debug` — passed.
- `NO_COLOR=1 python3 -m unittest tests.workflow.test_public_content` — 19 tests passed.
- Full history scan, documentation gate, qualifier `--check-fresh`, validation-record privacy check, and G3 all passed.
- The plan did not run a selected guest, modify the rerun table, or change C.

## Next Phase Readiness

05-25 may resume from the repaired committed tree. Its execution still begins with C=20 and the last rerun row `stop after 19 (R23, no run)`; this plan has not qualified a guest or completed Phase 05.

---
*Phase: 05-selected-mvs-boot*
*Completed: 2026-10-13*

## Self-Check: PASSED

The summary exists and all eight task commits are ancestors of the current HEAD.
