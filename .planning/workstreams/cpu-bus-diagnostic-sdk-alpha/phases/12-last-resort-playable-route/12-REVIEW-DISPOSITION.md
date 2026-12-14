---
phase: 12
review: 12-REVIEW.md
titles: json
findings:
  - id: CR-01
    severity: critical
    disposition: fixed
    title: "WR-04 left `experiments/owned_cpu/source-manifest.json` CMakeLists.txt digest stale"
  - id: CR-02
    severity: critical
    disposition: fixed
    title: "WR-04 left both nested CMakeLists.txt identities stale in `tests/fixture/rights-manifest.json`"
  - id: IN-01
    severity: info
    disposition: fixed
    title: "`MANIFEST_ROOT` is now dead code"
  - id: IN-02
    severity: info
    disposition: fixed
    title: "`_verify_schedule` re-reads the schedule without re-checking its bound"
  - id: IN-04
    severity: info
    disposition: fixed
    title: "Horizon-boundary test is vacuous for `active_frames=900`"
  - id: IN-03
    severity: info
    disposition: fixed
    title: "Necessity — the 64-byte movement floor can never bind for enforced captures"
  - id: CR-03
    severity: critical
    disposition: fixed
    title: "Stale rights digest/revision for `tests/mvs/test_replay_route.py`"
  - id: WR-01
    severity: warning
    disposition: fixed
    title: "`attract_non_black` dead check for RGB captures"
  - id: WR-02
    severity: warning
    disposition: fixed
    title: "Uncaught `SmokeBlocked` traceback"
  - id: WR-03
    severity: warning
    disposition: fixed
    title: "Event emitted exactly at the `active_frames` horizon"
  - id: WR-04
    severity: warning
    disposition: fixed
    title: "Driver tests not registered with CTest/CI"
  - id: IN-05
    severity: info
    disposition: fixed
    title: "Manifest negative tests passed for the wrong reason without the pinned bundle"
  - id: IN-06
    severity: info
    disposition: fixed
    title: "`OSError` messages could carry absolute paths to stderr"
  - id: IN-07
    severity: info
    disposition: fixed
    title: "Vacuous `PrepareTests` no-launch assertion"
open: 0
total: 14
recorded: 2026-12-14T22:27:55.334Z
---

# Phase 12: Code Review Disposition

| Finding | Severity | Disposition | Source |
|---------|----------|-------------|--------|
| CR-01 | critical | fixed | 12-REVIEW-FIX.md (not in the current review) |
| CR-02 | critical | fixed | 12-REVIEW-FIX.md (not in the current review) |
| IN-01 | info | fixed | 12-REVIEW-FIX.md (not in the current review) |
| IN-02 | info | fixed | 12-REVIEW-FIX.md (not in the current review) |
| IN-04 | info | fixed | 12-REVIEW-FIX.md (not in the current review) |
| IN-03 | info | fixed | 12-REVIEW-FIX.md (not in the current review) |
| CR-03 | critical | fixed | 12-REVIEW-FIX.iter2.md (not in the current review) |
| WR-01 | warning | fixed | 12-REVIEW-FIX.iter2.md (not in the current review) |
| WR-02 | warning | fixed | 12-REVIEW-FIX.iter2.md (not in the current review) |
| WR-03 | warning | fixed | 12-REVIEW-FIX.iter2.md (not in the current review) |
| WR-04 | warning | fixed | 12-REVIEW-FIX.iter2.md (not in the current review) |
| IN-05 | info | fixed | 12-REVIEW-FIX.iter2.md (not in the current review) |
| IN-06 | info | fixed | 12-REVIEW-FIX.iter2.md (not in the current review) |
| IN-07 | info | fixed | 12-REVIEW-FIX.iter2.md (not in the current review) |

Dispositions: `open` (recorded, not yet triaged), `fixed`, `skipped`, `deferred`.
Set `deferred` by hand and put the reason in the Source cell; both are preserved. A `|` in the reason is kept as prose and escaped on the next run.
Re-running the gate keeps every row it can. A row the current review no longer reports is kept and its Source cell flagged, so a finding does not leave this record silently. ONE exception: when a finding id is REUSED by a different finding, the earlier decision cannot keep a row — the id is taken — and it is dropped. A RECORDED decision (anything but `open`) is named on the console when that happens; a row still at `open` is replaced silently, because `open` records no decision to lose.
