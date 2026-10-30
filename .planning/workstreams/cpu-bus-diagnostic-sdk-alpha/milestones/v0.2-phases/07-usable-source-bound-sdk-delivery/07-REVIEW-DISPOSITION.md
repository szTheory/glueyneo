---
phase: 07
review: 07-REVIEW.md
titles: json
findings:
  - id: WR-01
    severity: warning
    disposition: deferred
    title: "Boolean values satisfy numeric evidence fields"
  - id: WR-02
    severity: warning
    disposition: fixed
    title: "CI does not execute the new handoff regression controls"
  - id: WR-03
    severity: warning
    disposition: fixed
    title: "The helper-origin regression accepts an incomplete origin set"
open: 0
total: 3
recorded: 2026-10-30T16:21:53.302Z
---

# Phase 07: Code Review Disposition

| Finding | Severity | Disposition | Source |
|---------|----------|-------------|--------|
| WR-01 | warning | deferred | Pre-existing numeric-schema debt; `validate_case_record` AST is identical at phase base `bedabdedd0f365060db69c4a17ce0f314fd3ad70` and current HEAD (AST SHA-256 `943f4fc99c0fe6172f576dd554239a79c7fcdb882c08df963a9babf263f4ece0`). AUD-02 selects collection row guards and preserves existing scalar policy. Actual producer counts are integers, and live delivery checks bind their exact jobs/bytes. Follow up with explicit bool rejection and boundary regressions in a separate scoped evidence-schema repair; no claim that arbitrary malformed scalar evidence is rejected. (not in the current review) |
| WR-02 | warning | fixed | `2522c235` RED wrong-count cases and `c1532ee1` GREEN: both CLI modes execute six routing/handoff controls, require exactly nine child tests, and fail on an unsuccessful regression suite. Discovery 14/14 and actual default/hosted routes pass; focused independent follow-up recorded in 07-REVIEW.md. (not in the current review) |

| WR-03 | warning | fixed | Exact helper origin path set and required section enforced by `6442f088`/`692f08fe`; focused missing/duplicate and missing-section RED failures are retained. Final focused and 59-case provenance tests pass; independent closure is recorded in current `07-REVIEW.md`, with both initial reviews retained under history. |

Dispositions: `open` (recorded, not yet triaged), `fixed`, `skipped`, `deferred`.
Set `deferred` by hand and put the reason in the Source cell; both are preserved. A `|` in the reason is kept as prose and escaped on the next run.
Re-running the gate keeps every row it can. A row the current review no longer reports is kept and its Source cell flagged, so a finding does not leave this record silently. ONE exception: when a finding id is REUSED by a different finding, the earlier decision cannot keep a row — the id is taken — and it is dropped. A RECORDED decision (anything but `open`) is named on the console when that happens; a row still at `open` is replaced silently, because `open` records no decision to lose.
