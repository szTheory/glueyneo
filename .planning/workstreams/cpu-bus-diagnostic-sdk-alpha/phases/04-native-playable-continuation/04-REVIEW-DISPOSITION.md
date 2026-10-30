---
phase: 04
review: 04-REVIEW.md
titles: json
findings:
  - id: WR-01
    severity: warning
    disposition: deferred
    title: "YM2610 held FM output is restored with no range check"
  - id: WR-02
    severity: warning
    disposition: fixed
    title: "Cross-section consistency of the YM IRQ line and timers is not validated on restore"
  - id: WR-03
    severity: warning
    disposition: fixed
    title: "Test-hook guard macro mismatch silently disables the YM validation-bypass hook"
  - id: IN-01
    severity: info
    disposition: deferred
    title: "Restore reports out-of-domain board/sound fields as `RESERVED`"
  - id: IN-02
    severity: info
    disposition: deferred
    title: "Capture failure reason codes mislabel allocation and encode failures"
  - id: IN-03
    severity: info
    disposition: deferred
    title: "`z80_candidate_state_apply` silently no-ops on precondition failure"
  - id: WR-04
    severity: warning
    disposition: fixed
    title: "Timer scheduling overflow creates a captured state that restore rejects"
  - id: WR-05
    severity: warning
    disposition: fixed
    title: "Hostile-control assertion totals omit executed checks"
open: 0
total: 8
recorded: 2026-10-30T04:12:50.643Z
---

# Phase 04: Code Review Disposition

| Finding | Severity | Disposition | Source |
|---------|----------|-------------|--------|
| WR-01 | warning | deferred | Current independent verifier establishes bounded int64 mixing/filtering and final saturation; no required truth fails. Optional range hardening remains backlog, with no broader semantic-validity claim. (not in the current review) |
| WR-02 | warning | fixed | Plans 04-09/10 add staged IRQ/timer/busy checks and executing hostile/negative controls; current 5/5 goal report and state 13/13 verify closure. (not in the current review) |
| WR-03 | warning | fixed | Plan 04-09 repairs the test guard and one-shot consumption on allocation failure; current admission regression and production symbol exclusion pass. (not in the current review) |
| IN-01 | info | deferred | Diagnostic labelling only; statuses are correct. Backlog for a reason/field-code cleanup. (not in the current review) |
| IN-02 | info | deferred | Diagnostic labelling only; statuses are correct. Backlog for a reason/field-code cleanup. (not in the current review) |
| IN-03 | info | deferred | The only caller guarantees the preconditions via the prior successful rebind; robustness hardening only. (not in the current review) |
| WR-04 | warning | fixed | 04-REVIEW-FIX.md (not in the current review) |
| WR-05 | warning | fixed | 04-REVIEW-FIX.md (not in the current review) |

Dispositions: `open` (recorded, not yet triaged), `fixed`, `skipped`, `deferred`.
Set `deferred` by hand and put the reason in the Source cell; both are preserved. A `|` in the reason is kept as prose and escaped on the next run.
Re-running the gate keeps every row it can. A row the current review no longer reports is kept and its Source cell flagged, so a finding does not leave this record silently. ONE exception: when a finding id is REUSED by a different finding, the earlier decision cannot keep a row — the id is taken — and it is dropped. A RECORDED decision (anything but `open`) is named on the console when that happens; a row still at `open` is replaced silently, because `open` records no decision to lose.
