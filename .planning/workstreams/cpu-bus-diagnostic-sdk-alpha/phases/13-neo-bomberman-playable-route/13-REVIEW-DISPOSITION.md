---
phase: 13
review: 13-REVIEW.md
titles: json
findings:
  - id: IN-01
    severity: info
    disposition: fixed
    title: "Oracle/spec rows omit the four new ORI.L and OR.W boundary regressions"
  - id: IN-02
    severity: info
    disposition: fixed
    title: "OR.W odd-address preflight overflow leaves stale fault context"
  - id: CR-01
    severity: critical
    disposition: fixed
    title: "`ORI.L #imm,Dn` is timed at 14 clocks instead of the MC68000's 16"
  - id: CR-02
    severity: critical
    disposition: fixed
    title: "Stale root `CMakeLists.txt` digest makes `owned_cpu_inventory_check` fail"
  - id: WR-01
    severity: warning
    disposition: fixed
    title: "`OR.W` fail-closed neighbor test uses `OR.B` opcodes"
  - id: WR-02
    severity: warning
    disposition: fixed
    title: "`_decimal_field` accepts Unicode digits that `int()` rejects"
  - id: WR-03
    severity: warning
    disposition: fixed
    title: "Unexpected exception types can print absolute paths"
  - id: IN-03
    severity: info
    disposition: fixed
    title: "New CPU paths lack fault-boundary regressions"
  - id: IN-04
    severity: info
    disposition: fixed
    title: "Driver suite assumes the source-tree `build/` directory exists"
open: 0
total: 9
recorded: 2026-12-15T03:54:23.011Z
---

# Phase 13: Code Review Disposition

| Finding | Severity | Disposition | Source |
|---------|----------|-------------|--------|
| IN-01 | info | fixed | 13-REVIEW-FIX.md (not in the current review) |
| IN-02 | info | fixed | 13-REVIEW-FIX.md (not in the current review) |
| CR-01 | critical | fixed | 13-REVIEW-FIX.iter2.md (not in the current review) |
| CR-02 | critical | fixed | 13-REVIEW-FIX.iter2.md (not in the current review) |
| WR-01 | warning | fixed | 13-REVIEW-FIX.iter2.md (not in the current review) |
| WR-02 | warning | fixed | 13-REVIEW-FIX.iter2.md (not in the current review) |
| WR-03 | warning | fixed | 13-REVIEW-FIX.iter2.md (not in the current review) |
| IN-03 | info | fixed | 13-REVIEW-FIX.iter2.md (not in the current review) |
| IN-04 | info | fixed | 13-REVIEW-FIX.iter2.md (not in the current review) |

Dispositions: `open` (recorded, not yet triaged), `fixed`, `skipped`, `deferred`.
Set `deferred` by hand and put the reason in the Source cell; both are preserved. A `|` in the reason is kept as prose and escaped on the next run.
Re-running the gate keeps every row it can. A row the current review no longer reports is kept and its Source cell flagged, so a finding does not leave this record silently. ONE exception: when a finding id is REUSED by a different finding, the earlier decision cannot keep a row — the id is taken — and it is dropped. A RECORDED decision (anything but `open`) is named on the console when that happens; a row still at `open` is replaced silently, because `open` records no decision to lose.
