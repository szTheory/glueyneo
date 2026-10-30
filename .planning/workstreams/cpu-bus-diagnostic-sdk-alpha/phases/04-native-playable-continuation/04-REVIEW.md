---
phase: 04-native-playable-continuation
reviewed: 2026-10-30T04:10:54Z
depth: standard
source_commit: cea9fd6c3210e1d4e47a61db935a9bb7d8be9cc5
diff_base: 37743c0144b3c9430c1b79d9aec751b930b56327
files_reviewed: 7
files_reviewed_list:
  - src/chips/ym2610_candidate.cpp
  - tests/chips/test_ym2610.c
  - tests/chips/check_ym2610.py
  - tests/fuzz/verify_state_controls.py
  - tests/fuzz/test_state_controls.py
  - docs/state-ym-inventory.md
  - docs/rights-inventory.md
findings:
  critical: 0
  warning: 0
  info: 0
  total: 0
status: clean
---

# Phase 04: Code Review Report

**Reviewed:** 2026-10-30T04:10:54Z
**Depth:** standard
**Files Reviewed:** 7
**Source commit:** `cea9fd6c3210e1d4e47a61db935a9bb7d8be9cc5`
**Diff base:** `37743c0144b3c9430c1b79d9aec751b930b56327`
**Status:** clean

## Summary

This is a focused re-review of the seven repair-scope files listed above. The timer overflow and hostile-control denominator findings from the previous report are closed with the repairs and regression evidence below. I found no new defects in this repair diff. The earlier report was preserved at [history/04-REVIEW-resumption-2026-10-30.md](history/04-REVIEW-resumption-2026-10-30.md); the initial report remains at [history/04-REVIEW-initial-2026-10-26.md](history/04-REVIEW-initial-2026-10-26.md).

I reviewed the current code and the supplied repair evidence; I did not rerun tests. The stated CTest, Python, rights, and source-scan results are evidence for this exact repair run, not independent hardware truth.

## Narrative Findings (AI reviewer)

### Closed findings from the previous report

#### WR-04 — CLOSED: Timer scheduling overflow

**File:** `src/chips/ym2610_candidate.cpp:187-194`; regression in `tests/chips/test_ym2610.c:116-229`

The timer callback now latches `YM2610_CANDIDATE_LIMIT` when the deadline is zero or cannot fit in the wrapper clock, instead of returning success with mismatched chip and wrapper timer flags. The failed candidate refuses state sizing and capture until reset; reset clears the latch and resets the chip. This is fail-stop behavior rather than rollback of the in-progress ymfm register write: the partial chip mutation cannot be captured as valid continuation state, and reset restores a usable candidate.

The supplied pre-fix run reproduced the prior success-then-invalid-state behavior. The post-fix run reports `write=6, size=6, capture=6` (LIMIT), zero measured/written bytes, and reset recovery. The regression also stages a timer deadline exactly equal to `UINT64_MAX`, confirming that the representable boundary remains valid. The targeted admission and YM state checks passed 2/2. This evidence closes WR-04; the post-fix reproduction did not attempt staging after the size failure.

#### WR-05 — CLOSED: Hostile-control assertion denominator

**File:** `tests/fuzz/verify_state_controls.py:36-137, 140-189`; regression in `tests/fuzz/test_state_controls.py:40-107`

The verifier now parses and validates each process's `SDK_RESULT`, checks that emitted case and assertion record counts equal their reported denominators, validates the expected single failing assertion in each negative control, and aggregates the reported assertion totals. The regression covers missing and extra case lines, inconsistent denominators, malformed/duplicate result records, and extra failures.

Count semantics are now consistent: the hostile matrix contributes 43 cases and 1,041 assertions; five negative controls contribute one case each and 7, 7, 10, 10, and 10 assertions. The aggregate is therefore 48 cases and 1,085 assertions. The previous 1,046 total counted only one assertion per negative-control process. Supplied verification reports the Python reporter suite 4/4 and hostile output 48/1,085.

No new Critical, Warning, or Info findings were identified in the repair scope.

---

_Reviewed: 2026-10-30T04:10:54Z_
_Reviewer: gsd-code-reviewer_
_Depth: standard_
