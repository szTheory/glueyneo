---
gsd_state_version: "1.0"
milestone: first-playable-game
current_phase: 06
current_phase_name: Active Title Control
current_plan: 4 of 4
status: executing
stopped_at: Phase06 Plan04 Task02; static-reference calibration needs session unlock
last_updated: "2026-10-22T03:19:38Z"
state_head: c31014f8
progress:
  total_phases: 4
  completed_phases: 2
  total_plans: 70
  completed_plans: 69
milestone_name: First Playable Game
last_activity: 2026-10-21
last_activity_desc: Native acceptance current; complete frontend acceptance failed moving exact-pixel reference. Prospective fixed HUD reference independently reviewed, new calibration interrupted by lock; frontend unfrozen. Public73/73 and applicable runtime sanitizer5/5 pass.
---

# Project State

## Project Reference

See [PROJECT.md](../../PROJECT.md), [REQUIREMENTS.md](REQUIREMENTS.md),
[ROADMAP.md](ROADMAP.md) and [DEVELOPMENT.md](DEVELOPMENT.md).
**Core value:** Trustworthy Neo Geo emulation that other software can embed easily.
**Current focus:** Phase06 — Active Title Control.

## Current Position

**Phase:**06 (Active Title Control) — EXECUTING,3/4 plans complete.
**Current plan:**06-04; Task01 complete, Task02 incomplete, Task03 final closeout pending.

Phase04 was accepted2026-10-12 for its original fixture/frontend and bounded
Z80/YM2610 candidate workloads. Phase05 was accepted2026-10-20:4/4 plans,
18/18 whole-phase truths,3/3 named UAT checks and16/16 current security rows
closed. MEDIA-02/03/04 and GAME-02 are Complete. See current
[05-UAT.md](phases/05-selected-mvs-boot/05-UAT.md) and
[05-VERIFICATION.md](phases/05-selected-mvs-boot/05-VERIFICATION.md).
Earlier black captures, OCR unknowns, faults and historical security rows remain
history; they are not current permissions or current acceptance evidence.

Phase06 Plans01–03 establish the original synthetic input seam, ordinary native
first-character opening Mission1 on-foot segment, composition and actual-clock
frame carry, error prefixes and MVS-specific frontend cadence. Their committed
summaries and repair reviews retain exact scope and earlier check results.

Plan04's current source preserves owned-PID input, exact configuration bytes,
complete sampled masks, successful-video intervals and current artifact/source
freshness. The latest execute continuation repaired unbounded active output
(4812002b/16a2bd82), then first-fault masking during coincident output failure
(c8162da3/c31014f8), with focused regressions and independent re-review. No
runtime C or dependency change was made in this continuation.

Current fresh native calibration preserves all six reviewed captures exactly;
ten unique native pair/role invocations and sixty captures pass all eight
predicates plus aggregate. The retained native contract snapshot has the same
native projection as the current contract. Two frontend calibrations crossing
collector source changes were rejected and preserved. Final current-source
frontend calibration completed ten roles/sixty captures with temporal and all
scene predicates passing; four exact captures were inspected before freezing.

Fresh frozen frontend acceptance completed seven cases, then failed owned
foreground acquisition in case eight. The sole owned child was alive; readable
foreground belonged to loginwindow. Current console state reports locked, and
session logs show lock/foreground restriction about five seconds before the
failure report write time. Individual activation-event wall timestamps are not
available. Aggregate acceptance remains incomplete. Do not stitch partial runs
or change criteria. Earlier unrelated failures retain unknown causes.

Final full owned-debug checks passed73/73 in138.26seconds; final affected four
registered checks passed4/4 in32.00seconds. Five selected ASan/UBSan runtime
checks passed5/5 in168.38seconds before host-only repairs; runtime C is unchanged.
The standalone focused group ran48tests with one helper skip; registered
frontend checks include the mandatory original C trace. Canonical independent
[review](phases/06-active-title-control/06-REVIEW.md) and
[disposition](phases/06-active-title-control/06-REVIEW-DISPOSITION.md) record both
findings fixed and no confirmed open source-review finding. T-06-11 privacy and
T-06-13 resource mitigations are closed; high T-06-12 remains open pending full
actual frontend acceptance. Whole-phase hooks and goal verification remain pending.

## Next Action and Blocker

After unlock, full frontend acceptance completed ten roles/sixty captures;
seven scene/control predicates passed but composition failed only its moving
projectile crop. Independent review found exact-frame pixels unsuitable for
this interval-only capture. One fixed HUD-label reference was selected from
calibration evidence and directly inspected. Its claim is HUD/FIX overlay,
not exact frontend projectile-layer pixels or standalone transparency proof.
All other references, counts, thresholds, schedules and projectile predicates
remain unchanged. Native contract projection equality was verified.

Frontend is now **unfrozen**. The new calibration completed one case before
macOS locked again during case two. The user was asked to unlock and choose a
30-minute-bounded keep-awake process or manual availability; none was applied.
Wait for restoration, then complete new calibration, four exact-capture reviews,
freeze and fresh complete acceptance. No stale/failed receipt is rewritten.
See [oracle decision](phases/06-active-title-control/06-04-ORACLE-DECISION.md)
and [checkpoint](phases/06-active-title-control/06-04-CHECKPOINT.md).

Task02 and Task03 final closeout remain incomplete; no Plan04 SUMMARY,
GAME-03/GAME-04 completion or Phase06 acceptance is claimed. Whole-phase hooks,
named verify-work, Phase07, shipping and release remain unstarted. At a new
named boundary: `$gsd-execute-phase 06 --ws first-playable-game`.

## Decisions and Continuity

- Use DEVELOPMENT.md; retired admission/publication/lifetime-run policies are historical.
- Keep owned runtime C17 and the approved private ymfm exception; no dependency changes here.
- Keep Coin1/Start masks1/2, direction/A–D bits2–9 and Classic RetroPad B/A/Y/X→A/B/C/D; RetroArch owns physical remapping.
- Preserve GNMVv3 exact Y-zoom role and additive loading while keeping v1/v2 behavior.
- Keep BIOS/P1-start progress, native scene proof, actual frontend acceptance and sound separate.
- Retain private identities/captures locally and expose only finite generic outcomes.
- Preserve modeled slowdown and source/oracle limits; no hardware, analog RGB, performance or full-game claim.
- Pause after named GSD steps. No push, publication or release occurred here.

Unrelated configuration/preparation edits and the older untracked Plan02
handoff/checkpoint remain untouched and unstaged. Detailed prior decisions and
failed results remain in their committed artifacts and the
[retired evidence index](retired/2026-10-16-development-workflow/README.md).

## Performance Metrics

| Plan | Duration | Tasks | Files |
|------|----------|-------|-------|
| Phase 05 P01 | 46m | 3 tasks | 8 files |
| Phase 05 P02 | 19m | 1 tasks | 4 files |
| Phase 05 P02 | 6h 51m | 2 tasks | 12 files |
| Phase 05 P03 | 34h 42m elapsed across sessions | 3 tasks | 390 files |
| Phase 05 P04 | 210min | 3 tasks | 27 files |
| Phase 06 P01 | 17m | 2 tasks | 6 files |
| Phase 06 P02 | Across retained sessions and recovery | 3 tasks | See summary |

## Session

**Last session:**2026-10-22T03:19:38Z.
**Stopped at:**Plan06-04 Task02; prospective reference calibration needs unlock.
**Resume file:**[06-04-CHECKPOINT.md](phases/06-active-title-control/06-04-CHECKPOINT.md).
