---
phase: 06-active-title-control
reviewed: 2026-10-22T18:41:04Z
reviewed_revision: 7b6635a7dd483e31985613c1aec245f72ab03337
depth: deep
files_reviewed: 9
files_reviewed_list:
  - CMakeLists.txt
  - experiments/owned_cpu/source-manifest.json
  - src/libretro/libretro_core.c
  - tests/libretro/retroarch_smoke.py
  - tests/libretro/test_frontend_replay.py
  - tests/libretro/test_retroarch_smoke.py
  - tests/mvs/test_mvs_qualification.py
  - tools/mvs/frontend_replay.py
  - tools/mvs/qualify_local_boot.py
findings:
  critical: 1
  warning: 0
  info: 0
  total: 1
status: issues_found
---

# Phase 06: Code Review Report

**Reviewed:** 2026-10-22T18:41:04Z
**Depth:** deep
**Files Reviewed:** 9
**Status:** issues_found

## Summary

This current deep review is tied to revision `7b6635a7dd483e31985613c1aec245f72ab03337` and covers the nine paths listed above. It traced sampled-input RGB replay through the observation collector, frontend evaluator, frozen-evidence validator, libretro adapter and focused tests. The owned CPU source-manifest entry matches the current `CMakeLists.txt` bytes, including the replay test registration. One blocking CLI result bug remains: frontend calibration can exit successfully when its aggregate predicate fails.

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

### Critical Issues

#### CR-01: Failed frontend calibration exits successfully

**Classification:** BLOCKER

**File:** `tools/mvs/qualify_local_boot.py:4178, 4183-4185, 4752-4754`

**Issue:** `run_active_scene_frontend` sets `calibration_outcome` to `incomplete` when the aggregate predicate fails, but can still return `active_scene_frontend_calibration_recorded` when identities and temporal bounds pass. The CLI fallback for frontend calibration checks only that status and `private_identity_recorded`, so it exits 0 despite a failed or unknown calibration. A focused mocked invocation of this state returned exit code 0. This makes the command's success signal disagree with its evidence; the later freeze gate rejects the incomplete contract.

**Fix:** Return success only when calibration outcome is "captures_ready" and the aggregate predicate is "pass"; otherwise exit nonzero. Preserve the report for diagnosis.

## Historical Findings (fixed at the recorded source identities)

### Warnings (resolved)

#### WR-01: Active frontend output and retained log copies were unbounded

**Classification:** WARNING (resolved)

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

**Classification:** WARNING (resolved)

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

## Current source coverage

- **Input, parser and bounds:** The C adapter retains fixed-size observation records, monotonic sampled-mask/video counters, saturating cycle accumulation, checked pixel format/geometry and callback failure latching. The host collector and replay helper enforce invocation/order checks, record/byte/frame/interval limits, child completion and finite error projection.
- **Replay and causal binding:** Replay binds validated sampled history, current helper/collector/evaluator identities, core and bundle digests, configuration, and capture hashes/intervals. It reruns the same C core in a bounded child and requires full RGB equality for each capture. Existing event, mask, scene and paired causal predicates remain in the evaluator; the public CLI emits finite status/predicate fields.
- **Tests and manifest:** Focused tests cover hostile histories, interval boundaries, PNG integrity, callback failures, repeated matches, child timeout/output bounds and an original compiled C callback fixture. The current owned CPU manifest digest matches `CMakeLists.txt` after the replay test registration.

## Prior consolidated source coverage (reviewed at c31014f8)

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

## Prior verification and limits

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

## Current verification

- `python3 -B -m unittest discover -s tests/libretro -p test_frontend_replay.py`: 11/11 passed.
- `python3 -B -m unittest discover -s tests/libretro -p test_retroarch_smoke.py`: 141 tests, one skipped, all others passed.
- A focused mocked CLI reproduction confirmed the incomplete-calibration exit-code bug. This source review did not inspect private media, captures, reports or local identities.

_Reviewed: 2026-10-22T18:41:04Z_
_Reviewer: independent source review (gsd-code-reviewer)_
_Depth: deep_

## CLI exit-status fix follow-up

Reviewed the in-progress `tools/mvs/qualify_local_boot.py` blob
`6dfbe2c6de62028f4d9047f9f97e58c99a7d602e` against the regression test at
`tests/mvs/test_mvs_qualification.py` blob
`3db91be6479e96f1f6ef9c91f16be6aa580de2ff` (HEAD `363d9add`). The original
CR-01 behavior is corrected: calibration and normal frontend acceptance now
exit 0 only for the expected recorded status, `private_identity_recorded is
True`, and a dictionary predicate result whose aggregate is exactly `pass`.
The normal frozen-acceptance branch retains its prior predicate; the focused
dispatch, calibration, and frozen-acceptance tests passed (3/3). A synthetic
mocked CLI matrix also passed for incomplete-with-pass, fail, unknown, null,
list, absent predicates (all nonzero), and passing calibration (zero). No
private qualification was run.

### WR-03: Calibration exit regression omits malformed predicate cases

**Classification:** WARNING

**File:** `tests/mvs/test_mvs_qualification.py:3123-3138`

**Issue:** The regression covers a failed predicate, incomplete status with an
unknown predicate, and a passing calibration, but it does not lock down the
malformed or absent predicate cases. The current CLI rejects those payloads,
confirmed through mocked invocations, but a later relaxation could restore a
false-success path without failing this regression.

**Fix:** Add table cases for missing `predicate_results`, `None` or a
non-dictionary value, and incomplete status paired with `overall: pass`; each
should expect exit code 1.

### WR-03 disposition (resolved)

The regression now covers incomplete status with a passing aggregate, a null
aggregate, a list predicate payload, and absent predicates, all expecting exit
1. The focused calibration-exit test passed. This disposition is against test
blob `cd698a910ac9ffdd5a54d3f0e82b411ae00727ed` and source blob
`6dfbe2c6de62028f4d9047f9f97e58c99a7d602e`; no private qualification was run.
