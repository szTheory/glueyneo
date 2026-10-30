---
phase: 04-native-playable-continuation
reviewed: 2026-10-30T03:59:44Z
depth: standard
source_commit: 37743c0144b3c9430c1b79d9aec751b930b56327
diff_base: 15d48708ee4e5e72d7331a3fd0d5f39cf0796825
files_reviewed: 19
files_reviewed_list:
  - docs/native-state.md
  - docs/rights-inventory.md
  - docs/state-ym-inventory.md
  - src/chips/ym2610_candidate.cpp
  - src/chips/ym2610_candidate.h
  - src/instance.c
  - src/sdk_private.h
  - tests/chips/check_ym2610.py
  - tests/chips/test_ym2610.c
  - tests/fuzz/state_mutation.c
  - tests/fuzz/state_regressions.json
  - tests/fuzz/test_state_controls.py
  - tests/fuzz/verify_state_controls.py
  - tests/sdk/state_fixture.h
  - tests/sdk/test_state.c
  - tests/workflow/test_public_content.py
  - third_party/ymfm/NOTICE.md
  - third_party/ymfm/src/ymfm_fm.h
  - third_party/ymfm/src/ymfm_opn.h
findings:
  critical: 0
  warning: 2
  info: 0
  total: 2
status: issues_found
---

# Phase 04: Code Review Report

**Reviewed:** 2026-10-30T03:59:44Z
**Depth:** standard
**Files Reviewed:** 19
**Source commit:** `37743c0144b3c9430c1b79d9aec751b930b56327`
**Diff base:** `15d48708ee4e5e72d7331a3fd0d5f39cf0796825`
**Status:** issues_found

## Summary

The review focused on the Phase 04 YM relation repairs, hostile controls, documentation, and current verification reporting. The staged YM IRQ/timer/busy checks and their targeted negative controls are consistent with the inspected source paths. Two defects remain: a timer scheduling overflow can produce a state that capture accepts but restore rejects, and the hostile-control wrapper reports fewer assertions than it executes.

The timer overflow finding is a source-traced boundary case and was not reproduced by running tests. The supplied current verification outcomes were not rerun. The previous 2026-10-26 report is preserved at [history/04-REVIEW-initial-2026-10-26.md](history/04-REVIEW-initial-2026-10-26.md). Its WR-01..03 and IN-01..03 IDs are unchanged; new findings continue at WR-04 and WR-05.

## Narrative Findings (AI reviewer)

### Warnings

#### WR-04: Timer scheduling overflow creates a captured state that restore rejects

**Severity:** WARNING
**File:** `src/chips/ym2610_candidate.cpp:187-194, 638-643`; `third_party/ymfm/src/ymfm_fm.ipp:1500-1513`

**Issue:** If a YM timer is started when `now_` is too close to `UINT64_MAX` to represent its deadline, `ymfm_set_timer` leaves the wrapper's `timer_active` false and returns successfully. ymfm's `update_timer` then unconditionally sets the chip's `m_timer_running` flag. The new wrapper/chip relation check rejects that mismatch during staging, but capture's `measure_state` only traverses/serializes the fields and does not run the relation check. A state accepted at a near-maximum clock can therefore be captured successfully and later rejected by restoring the captured bytes. A forged state can reach this branch: the YM prefix permits `now = total_clocks = UINT64_MAX` with remainder 15; a subsequent Timer A start makes its deadline unrepresentable.

**Reproduction:** Not executed. For a focused regression, capture a reset YM candidate and change its GYM1 prefix fields to `now = UINT64_MAX` (offset 8), `clock_remainder = 15` (offset 42), and `total_clocks = UINT64_MAX` (offset 43). Stage it, write Timer A value registers, then start Timer A through mode register 0x27. Capture again and stage those captured bytes; the final stage should return `INVARIANT` at wrapper flag offset 40, demonstrating the capture/restore mismatch.

**Fix:** Treat an unrepresentable timer deadline as a candidate limit failure so the write does not succeed and state capture is blocked until reset. For example, latch `YM2610_CANDIDATE_LIMIT` in this branch rather than silently returning an inactive wrapper timer.

#### WR-05: Hostile-control assertion totals omit executed checks

**Severity:** WARNING
**File:** `tests/fuzz/verify_state_controls.py:77-94`

**Issue:** The verifier adds only one assertion for each of five negative-control processes, although each process executes multiple `SDK_CHECK_*` assertions (including its precheck and the intentional final rejection). On the successful control paths, the five suites execute 44 SDK assertions in total (7 + 7 + 10 + 10 + 10); the wrapper contributes only 5. The C runner emits the actual per-process `SDK_RESULT` counters, but this verifier discards them and reports `assertions = hostile_assertions + 5`. The resulting `STATE_HOSTILE_RESULT` is consumed downstream as an aggregate assertion count, so current hostile-test evidence understates how many assertions ran.

**Fix:** Parse and validate each negative-control process's `SDK_RESULT`, require its expected intentional failure and single case, and sum its actual `assertions` into the aggregate. Keep the one-case-per-process count or derive it from the same result records.

---

_Reviewed: 2026-10-30T03:59:44Z_
_Reviewer: gsd-code-reviewer_
_Depth: standard_
