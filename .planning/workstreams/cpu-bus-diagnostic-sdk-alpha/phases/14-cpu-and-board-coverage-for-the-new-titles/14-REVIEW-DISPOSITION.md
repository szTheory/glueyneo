---
phase: 14
review: 14-REVIEW.md
titles: json
findings:
  - id: WR-01
    severity: warning
    disposition: fixed
    title: "`decoded_form` is stored without a path-free check"
  - id: WR-02
    severity: warning
    disposition: fixed
    title: "Recording the same receipt twice appends a duplicate ledger site"
  - id: WR-03
    severity: warning
    disposition: fixed
    title: "`set_disposition` can invert an already-closed site"
  - id: WR-04
    severity: warning
    disposition: fixed
    title: "The already-closed guard rejects replay-sourced sites with no disposition key"
  - id: IN-01
    severity: info
    disposition: open
    title: "`record-replay-fault` loses the bounded failure token"
  - id: IN-02
    severity: info
    disposition: open
    title: "TOCTOU between `lstat` and `read_bytes`"
  - id: IN-03
    severity: info
    disposition: open
    title: "Ledger writes are non-atomic"
  - id: IN-04
    severity: info
    disposition: open
    title: "`note`/`decoded_form` length is unbounded relative to the ledger cap"
  - id: IN-05
    severity: info
    disposition: open
    title: "Dead base-update branches in the new MOVE.W executor"
  - id: IN-06
    severity: info
    disposition: open
    title: "The path-free regex misses embedded absolute paths under unlisted roots"
  - id: IN-07
    severity: info
    disposition: open
    title: "Duplicate no-op and clean no-op are indistinguishable on the CLI"
  - id: IN-08
    severity: info
    disposition: open
    title: "`record_native_fault` docstring no longer matches its behavior"
  - id: IN-09
    severity: info
    disposition: open
    title: "`PHASE14_ROOT` is unused"
  - id: IN-10
    severity: info
    disposition: open
    title: "WR-02's dedupe key includes the receipt digest, so a same-selector re-observation with different bytes still creates an ambiguous duplicate"
open: 10
total: 14
recorded: 2026-12-15T21:00:00Z
---

# Phase 14: Code Review Disposition

| Finding | Severity | Disposition | Source |
|---------|----------|-------------|--------|
| WR-01 | warning | fixed | d36bb69b (path-free decoded_form) |
| WR-02 | warning | fixed | c249944c (duplicate recording no-op) |
| WR-03 | warning | fixed | db6b5109 (refuse closed-site rewrite) |
| WR-04 | warning | fixed | a670258e (replay-sourced site closure; re-review follow-up) |
| IN-01 | info | open | out of fix scope (info-only convergence) |
| IN-02 | info | open | out of fix scope |
| IN-03 | info | open | out of fix scope |
| IN-04 | info | open | out of fix scope |
| IN-05 | info | open | out of fix scope |
| IN-06 | info | open | out of fix scope |
| IN-07 | info | open | out of fix scope |
| IN-08 | info | open | out of fix scope |
| IN-09 | info | open | out of fix scope |
| IN-10 | info | open | out of fix scope |

Dispositions: `open` (recorded, not yet triaged), `fixed`, `skipped`, `deferred`. The four warning-tier findings were fixed and re-reviewed to convergence; the ten info-tier findings remain open by scope and do not block the phase.
