---
phase: 05-selected-mvs-boot
reviewed: 2026-10-15T15:03:46Z
depth: deep
source_revision: 770f6164d60da61d14744f9fcfd8f55c38440a3e
diff_base: 1e331a206e86f908119bb1048513ac1d228f93e3
files_reviewed: 10
files_reviewed_list:
  - docs/mvs-media.md
  - docs/rights-inventory.md
  - docs/testing.md
  - experiments/owned_cpu/source-manifest.json
  - experiments/owned_cpu/state-inventory.json
  - tests/mvs/test_mvs_qualification.py
  - tests/owned_cpu/test_inventory.py
  - tools/mvs/qualify_local_boot.py
  - tools/owned_cpu/inventory.py
  - tools/public_content.py
findings:
  critical: 1
  warning: 0
  info: 0
  total: 1
status: issues_found
---

# Phase 05: Code Review Report

**Reviewed:** 2026-10-15T15:03:46Z
**Depth:** deep
**Source revision:** `770f6164d60da61d14744f9fcfd8f55c38440a3e`
**Review range:** `1e331a206e86f908119bb1048513ac1d228f93e3..770f6164d60da61d14744f9fcfd8f55c38440a3e`, plus staged and worktree deltas

## Summary

The changed wrapper now rejects positive `attract_start` output from any nonzero exit while preserving the bounded exit-1 `native_execution_error` path. It also turns subprocess text-decoding failures after launcher entry into a sanitized `uncertain` result that `main()` persists. The two new synthetic regressions are registered in the positive importer suite. I found no reopened wrapper defect among the two blockers from the previous closeout report.

One required owned-CPU inventory gate still has an actionable false-failing mutation expectation. `run_self_test()` removes `bus_cycles` but expects the missing-field error for `reset_signal_events`; it stops before the remaining self-test controls. The 05-31 summary records this failure, and the unchanged current preflight still reports it. Phase 05 remains incomplete at C46/R22; no selected observation or acceptance outcome follows from this review.

The source diff contains six non-planning paths. The staged source diff is empty. Three pre-existing unrelated worktree planning edits were excluded. I also inspected the current inventory checker, its direct controls, state/source identities, and rights-candidate rules to identify the complete repair ownership. I did not run tests, a full aggregate gate, or selected media.

## Narrative Findings (AI reviewer)

### CR-01: Required inventory self-test expects the wrong missing field — BLOCKER

**File:** `tools/owned_cpu/inventory.py:507-509`

**Issue:** The current final entry in `inventory["fields"]` is `bus_cycles`, so `missing.pop()` removes that field. `field_errors()` then reports `missing field inventory entry: bus_cycles`, but `expect_named()` is asked to find `missing field inventory entry: reset_signal_events` and raises `InventoryError`. The required `inventory.py self-test` therefore exits unsuccessfully before running the extra-field, state-record, hash, global, callback, and manifest controls at lines 511-558. `tests/owned_cpu/test_inventory.py` tests `field_errors()` with `reset_signal_events` removed by name, but does not invoke `run_self_test()`, so it does not catch this command-level defect.

**Fix:** Remove a named field explicitly (for example, filter out the `reset_signal_events` row and retain its matching expected error), or derive the expected missing name from the row actually removed. Add a regression that invokes `run_self_test()` on the current inventory so the command reaches all later controls. Update the hashes for `tools/owned_cpu/inventory.py` and `tests/owned_cpu/test_inventory.py` in `experiments/owned_cpu/state-inventory.json`, then regenerate `experiments/owned_cpu/source-manifest.json`; its closure also hashes the changed files and `state-inventory.json`. Update the dated current-gate note in `docs/testing.md` with the repaired result. The `docs/rights-inventory.md` table needs no new row: the owned CPU manifest binds the checker, and the exact `tests/owned_cpu/test_inventory.py` path is already in `TEST_SOURCE_PATHS`, so the rights scanner does not classify it as a separate rights candidate. Preserve the existing CMake manifest record and leave CPU/header/state behavior and `acceptance-results.json` unchanged.

## Reconciled Prior Findings

| Finding | Disposition at this revision |
|---|---|
| CR-31-01 — nonzero native exit could accept `attract_start` | **Closed.** `qualify_local_boot.py:751-756` accepts nonzero output only for exit 1 with a decoded object whose status is exactly `native_execution_error`; `safe_result()` still validates the error fields. `test_nonzero_native_positive_is_rejected` covers zero, exit 9, and signal `-15`, and the existing exit-1 diagnostic controls remain registered. |
| CR-31-02 — invalid UTF-8 could escape before receipt persistence | **Closed.** `qualify_local_boot.py:740-744,757-761` catches launch/result `UnicodeError`, records `uncertain`, and returns the generic failure. The registered subprocess regression exercises invalid bytes on both stdout and stderr and asserts the durable redacted report. |
| 05-30 CR-01 — non-object JSON could discard the attempt | **Closed.** The non-object JSON controls still assert a generic failure and retained invocation state. |
| 05-30 WR-03 — stale qualification-test rights digest | **Closed.** The current rights row binds the qualification test digest and immutable source revision. |
| Earlier WR-01 — native failure stage/progress lost; WR-02 — stale C27 handoff | **Closed at their recorded scopes** by the native diagnostic path and resume supersession notice documented in the 05-30 review. |

No unchanged advisory-only finding was promoted into a new repair. The original archive-capture causes remain independently UNKNOWN.

## Current Gate and Ownership Boundary

The frozen 05-31 receipt records the owned inventory `check` passing for 31 fields and ten compiled sources, but the required self-test failing on the stale `bus_cycles`/`reset_signal_events` expectation. The root preflight at `770f616` likewise reports the inventory check passing, the self-test failing, the focused three MVS CTests passing, and current docs/content history passing. These results do not waive the failure or authorize C47.

The concurrent security audit owns the separate `05-SECURITY.md` count discrepancy. Its concrete format cause is blank lines that split the GFM table before T-05-96/T-05-97; the parser consequently omits rows including T-05-101. That reconciliation is not a second code-review finding here. The required security and inventory gates must both be current and passing before the selected observation boundary can advance.

The previous report snapshot was preserved byte-for-byte at [history/05-CLOSEOUT-REVIEW-2026-10-15-770f616-point-in-time.md](history/05-CLOSEOUT-REVIEW-2026-10-15-770f616-point-in-time.md), SHA-256 `09fcc77e585246d854c417bd690f17be8f30265d836c2eb704eea4ba1dafded7`. Phase 05 and GAME-02 remain incomplete; the original rerun table stays at C46/R22 and no C47 attempt is claimed.

---

_Reviewed: 2026-10-15T15:03:46Z_
_Reviewer: the agent (gsd-code-reviewer)_
_Depth: deep_
