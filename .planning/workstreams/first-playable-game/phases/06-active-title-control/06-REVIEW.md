---
phase: 06-active-title-control
reviewed: 2026-10-22T02:47:58Z
reviewed_revision: c31014f8dc026be33c1cf3b039b3ac47da5b22da
depth: deep
files_reviewed: 7
files_reviewed_list:
  - src/instance.c
  - src/libretro/libretro_core.c
  - tests/mvs/test_mvs.c
  - tests/libretro/retroarch_smoke.py
  - tests/libretro/test_retroarch_smoke.py
  - tools/mvs/qualify_local_boot.py
  - tests/mvs/test_mvs_qualification.py
findings:
  critical: 0
  warning: 2
  info: 0
  total: 2
status: issues_found
---

# Phase 06: Code Review Report

**Reviewed:** 2026-10-22T02:47:58Z
**Depth:** deep
**Files Reviewed:** 7
**Status:** issues_found; all confirmed findings are fixed at the reviewed source identity.

## Summary

This consolidated execute-step review covers Phase 06 Plans 01–04. The current
source pass reviewed the seven paths listed above at `c31014f8`; the relevant C
and native qualification code is unchanged in this closeout. Prior independent
Plan 02 and Plan 03 repair reviews are retained as coverage evidence rather than
re-counted as files in this seven-file source pass. A later documentation-only
edit updates the output-limit paragraph in `docs/mvs-media.md`; it is outside
this source file count, and no runtime source changed after the reviewed
identity.

The review history recorded two warnings in the active frontend output path:
unbounded output/retention, then a first-fault masking regression introduced by
its repair. Both have focused regressions and are fixed by `16a2bd82` and
`c31014f8`, respectively. No confirmed code-review finding remains open at the
reviewed identity. The phase security register and frontend acceptance state
remain separate gates.

## Narrative Findings (AI reviewer)

### Warnings

#### WR-01: Active frontend output and retained log copies were unbounded

**File:** `tests/libretro/retroarch_smoke.py:1895, 1904, 2019` (pre-fix source at `4812002b43f1afb301ca65cea7247218775b09cf`'s parent)

**Issue:** The active runner directed stdout and stderr to regular files, then
copied their full contents into retained private logs. The observation collector's
scan limit applied only after polling; early process exit could bypass that
scan before retention. A noisy child could therefore grow the temporary and
retained files beyond the stated output budget.

**Fix:** Commit `16a2bd829b11d8665c21b3a216dc0c7220243537` sends mirrored stdout
to `DEVNULL`, continuously drains stderr through a nonblocking bounded sink,
latches overflow as failure, and caps retained log prefixes. Regressions in
`tests/libretro/test_retroarch_smoke.py` cover exact-limit and limit-plus-one
output, inherited-writer cleanup, bounded retained files, and early noisy exit
on both channels. The repair worker reported 48 focused tests passing with one
existing skip and a clean diff check.

#### WR-02: Output-overflow cleanup replaced the original failure diagnostic

**File:** `tests/libretro/retroarch_smoke.py:2096-2123` (pre-fix source at `16a2bd829b11d8665c21b3a216dc0c7220243537`)

**Issue:** The active-scene handler saved a primary `SmokeBlocked` reason and
process readbacks, then re-raised it. Cleanup could subsequently raise a new
overflow or retention `SmokeBlocked`, masking the first failure and discarding
its readbacks. The run still failed, but its diagnostic no longer described
the primary fault.

**Fix:** Commit `c31014f8dc026be33c1cf3b039b3ac47da5b22da` tracks the primary
exception through cleanup. When output handling also fails, it preserves the
original incomplete result and adds a bounded `secondary_output_failure`; an
output failure after an otherwise successful body still raises and remains
non-passing. `test_output_overflow_preserves_primary_failure_and_process_readbacks`
reproduces the coincident faults and checks the original reason, readbacks,
incomplete status, and bounded secondary detail.

## Consolidated source coverage

- **Plan 01 input seam:** The current pass checked active-low P1 input decoding,
  complete held-mask behavior, callback mapping, instance/lifecycle behavior,
  and the original guest tests. It establishes the synthetic input seam only.
- **Plan 02 native and owned CPU work:** The independent [Plan 02 repair
  review](06-02-REPAIR-REVIEW.md) covers the bounded native runner and error
  reporting, private evidence projection, owned CPU continuation additions,
  source/state inventory and manifest repair, and causal-scene validation
  repairs. It reports no remaining issue in its reviewed repair scopes.
- **Plan 03 composition and timing:** The independent [Plan 03 repair
  review](06-03-REPAIR-REVIEW.md) covers original-guest compositor checks,
  frame-clock carry and partial-execution reporting, content cadence and AV
  transitions. Its timing finding was repaired and independently re-reviewed.
- **Plan 04 host evidence:** The current pass cross-checked bounded observation
  parsing, process ownership and cleanup, fresh identity/freeze checks, and
  public/private result projection alongside the two output-path findings
  above. The [Plan 04 repair review](06-04-REPAIR-REVIEW.md) retains its
  separate binding and execution follow-up record.

## Verification and limits

The parent reported current-revision registered CTest 4/4 in 32.00 seconds and
the public full suite 73/73 in 138.26 seconds after `c31014f8`. The parent also
reported five runtime ASan checks 5/5 in 168.38 seconds **before** the
host-only output repairs; the runtime C sources are unchanged by those repairs,
so this is runtime coverage, not a post-host-repair sanitizer run. This reviewer
did not execute these checks.

The parent reports fresh native action/control evidence with 10 roles and 60
captures, with eight scene predicates and the aggregate passing. The current
frontend calibration also completed 10 roles and 60 captures with temporal and
scene predicates passing, then was frozen after four direct capture
inspections. Fresh frontend acceptance is still ongoing. These execution
reports are not this reviewer's private runs and do not constitute a frontend
acceptance claim.

At report time, `06-SECURITY.md` still lists T-06-11, T-06-12 and T-06-13 as
open pending their requirement-specific integration and acceptance evidence.
This review closes no security-register row and makes no GAME-03/GAME-04
acceptance, hardware-truth, broad compatibility, analog-video, sound, or
performance claim.

---

_Reviewed: 2026-10-22T02:47:58Z_
_Reviewer: independent source review_
_Depth: deep_
