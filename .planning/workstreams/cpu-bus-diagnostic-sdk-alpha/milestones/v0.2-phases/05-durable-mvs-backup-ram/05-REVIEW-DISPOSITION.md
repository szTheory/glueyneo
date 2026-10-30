---
phase: 05
review: 05-REVIEW.md
titles: json
findings:
  - id: WR-01
    severity: warning
    disposition: fixed
    title: "Explicit discard is blocked before the first publish attempt"
  - id: WR-02
    severity: warning
    disposition: fixed
    title: "Save evidence accepts a reduced Python test inventory"
open: 0
total: 2
recorded: 2026-10-30T12:31:12.643Z
---

# Phase 05: Code Review Disposition

| Finding | Severity | Disposition | Source |
|---------|----------|-------------|--------|
| WR-01 | warning | fixed | 05-RESUME-REVIEW-FIX.md; independently verified in 05-RESUME-REPAIR-REVIEW.md |
| WR-02 | warning | fixed | 05-RESUME-REVIEW-FIX.md; independently verified in 05-RESUME-REPAIR-REVIEW.md |

Dispositions: `open` (recorded, not yet triaged), `fixed`, `skipped`, `deferred`.
Set `deferred` by hand and put the reason in the Source cell; both are preserved. A `|` in the reason is kept as prose and escaped on the next run.
Re-running the gate keeps every row it can. A row the current review no longer reports is kept and its Source cell flagged, so a finding does not leave this record silently. ONE exception: when a finding id is REUSED by a different finding, the earlier decision cannot keep a row — the id is taken — and it is dropped. A RECORDED decision (anything but `open`) is named on the console when that happens; a row still at `open` is replaced silently, because `open` records no decision to lose.
