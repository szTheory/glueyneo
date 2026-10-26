---
phase: 04
review: 04-REVIEW.md
titles: json
findings:
  - id: WR-01
    severity: warning
    disposition: open
    title: "YM2610 held FM output is restored with no range check"
  - id: WR-02
    severity: warning
    disposition: open
    title: "Cross-section consistency of the YM IRQ line and timers is not validated on restore"
  - id: WR-03
    severity: warning
    disposition: open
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
open: 3
total: 6
---
# Phase 04: Code Review Disposition

| Finding | Severity | Disposition | Source |
|---------|----------|-------------|--------|
| WR-01 | warning | open | - |
| WR-02 | warning | open | - |
| WR-03 | warning | open | - |
| IN-01 | info | deferred | Diagnostic labelling only; statuses are correct. Backlog for a reason/field-code cleanup. |
| IN-02 | info | deferred | Diagnostic labelling only; statuses are correct. Backlog for a reason/field-code cleanup. |
| IN-03 | info | deferred | The only caller guarantees the preconditions via the prior successful rebind; robustness hardening only. |

Dispositions: `open` (recorded, not yet triaged), `fixed`, `skipped`, `deferred`.
Set `deferred` by hand and put the reason in the Source cell; both are preserved. A `|` in the reason is kept as prose and escaped on the next run.
WR-02 was confirmed by code reading on 2026-10-26: `src/instance.c` decodes `sound.ym_irq` independently (lines 3501 and 3522), with only a `<= 1` check, and never compares it with the restored chip IRQ state. It has not been reproduced. WR-01 accepts unreachable but UB-free state; downstream math is int64. WR-03 affects only test-hook builds.
