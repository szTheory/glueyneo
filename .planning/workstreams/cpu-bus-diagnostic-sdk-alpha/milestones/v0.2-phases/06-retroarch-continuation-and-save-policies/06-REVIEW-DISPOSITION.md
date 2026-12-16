---
phase: 06
review: 06-REVIEW.md
titles: json
findings:
  - id: CR-01
    severity: critical
    disposition: fixed
    title: "Shell injection in fresh-process test helper"
  - id: WR-01
    severity: warning
    disposition: fixed
    title: "Documented private route does not build its required observed core"
  - id: WR-02
    severity: warning
    disposition: fixed
    title: "Phase provenance and frontend identity omit changed implementation and witness sources"
  - id: CR-02
    severity: critical
    disposition: fixed
    title: "Private-scene provenance accepts unrecognized identifiers"
  - id: WR-03
    severity: warning
    disposition: fixed
    title: "Provenance mutation cases stop at the outer HEAD pin"
  - id: CR-04
    severity: critical
    disposition: fixed
    title: "Unrecognized frontend-record fields can carry private identifiers"
  - id: CR-05
    severity: critical
    disposition: fixed
    title: "Duplicate JSON keys bypass the private-scene allowlist"
open: 0
total: 7
unparsed: 0
recorded: 2026-10-28T01:07:05.108Z
---

# Phase 06: Code Review Disposition

| Finding | Severity | Disposition | Source |
|---------|----------|-------------|--------|
| CR-01 | critical | fixed | `89252154`; independently closed in `06-REVIEW-REPAIR.md` and `06-REVIEW-CLOSURE.md` |
| WR-01 | warning | fixed | `54781ab7` plus duplicate-command repair `61bfea85`; independently closed in `06-REVIEW-CLOSURE.md` |
| WR-02 | warning | fixed | `b3ddb9f2`; independently closed in `06-REVIEW-REPAIR.md` and `06-REVIEW-CLOSURE.md` |

| CR-02 | critical | fixed | `06-REVIEW-RESUMPTION-CLOSURE.md`; source repairs and exact rule/duplicate-key regressions |
| WR-03 | warning | fixed | `06-REVIEW-RESUMPTION-CLOSURE.md`; source repairs and exact rule/duplicate-key regressions |
| CR-04 | critical | fixed | `06-REVIEW-RESUMPTION-CLOSURE.md`; source repairs and exact rule/duplicate-key regressions |
| CR-05 | critical | fixed | `06-REVIEW-RESUMPTION-CLOSURE.md`; source repairs and exact rule/duplicate-key regressions |

The installed record-builder initially did not recognize the original report's
fourth-level finding headings. These three rows were reconciled explicitly
against the unchanged original report, the fix report and the independent
closure review. No finding is omitted or accepted without repair.

Dispositions: `open` (recorded, not yet triaged), `fixed`, `skipped`, `deferred`.
Set `deferred` by hand and put the reason in the Source cell; both are preserved. A `|` in the reason is kept as prose and escaped on the next run.
Re-running the gate keeps every row it can. A row the current review no longer reports is kept and its Source cell flagged, so a finding does not leave this record silently. ONE exception: when a finding id is REUSED by a different finding, the earlier decision cannot keep a row — the id is taken — and it is dropped. A RECORDED decision (anything but `open`) is named on the console when that happens; a row still at `open` is replaced silently, because `open` records no decision to lose.

2026-10-30 resumption: CR-02/WR-03 and residual CR-04/CR-05 were reproduced, repaired, tested, and independently closed. Both intermediate failure reports remain alongside the clean additive closure. No finding was waived.
