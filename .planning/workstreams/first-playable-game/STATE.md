---
gsd_state_version: "1.0"
milestone: first-playable-game
current_phase: 06
current_phase_name: Active Title Control
current_plan: 4 of 4
status: executing
stopped_at: Phase06 Plan04 Task02; current-source frontend causal calibration failed, focused debug required
last_updated: "2026-10-22T19:20:55Z"
state_head: d7471efa
progress:
  total_phases: 4
  completed_phases: 2
  total_plans: 70
  completed_plans: 69
milestone_name: First Playable Game
last_activity: 2026-10-22
last_activity_desc: Current native acceptance passes; complete frontend calibration fails right, projectile, release and combined. CLI false-success repaired and reviewed; public74/74 and sanitizers5/5 pass. Plan04 and Phase06 incomplete.
---

# Project State

## Project Reference

See [PROJECT.md](../../PROJECT.md), [REQUIREMENTS.md](REQUIREMENTS.md),
[ROADMAP.md](ROADMAP.md) and [DEVELOPMENT.md](DEVELOPMENT.md).
**Core value:** Trustworthy Neo Geo emulation that other software can embed easily.
**Current focus:** Phase 06 — Active Title Control

## Current Position

**Phase:**06 (Active Title Control) — EXECUTING,3/4 plans complete.
**Current plan:**06-04; Task01 complete, Task02 incomplete, acceptance-dependent Task03 closeout pending.

Phase05 remains accepted; GAME-03/GAME-04 remain Pending. Plans06-01–03
remain complete. The approved complete-RGB replay oracle at52ac66d8 preserves
actual frontend input/video and establishes correlated image transfer. Native
exact composition and original compositor tests retain renderer-correctness
ownership. No runtime C, adapter, dependency or ABI changed in this continuation.

Fresh current-source native acceptance passes all eight predicates and aggregate
across ten roles/sixty captures. Native calibration retains the six previously
reviewed images exactly. The latest complete frontend calibration also records
ten roles/sixty captures, with current source, sampled-input, replay,
configuration, clean-exit and temporal bindings valid. Composition, left, scene
and scrolling pass; right, projectile, release and combined fail. Aggregate
fails. The frontend contract remains unfrozen; no freeze or acceptance was
attempted from the failed calibration. Earlier failed and incomplete runs,
including the bounded frontend retiming trial, remain preserved independently.
No thresholds, references or native projection were relaxed.

Independent review found that failed calibration could exit zero when its report
was written. RED363d9add and fix76369b56 require a recorded, identity-bound,
exact-pass aggregate; malformed/incomplete results fail. Independent re-review
confirmed the repair and expanded negatives. The CMake source-manifest entry
was refreshed at9b229757. Current public CTest passes74/74 in114.83seconds;
selected ASan/UBSan passes5/5 in147.15seconds. Five post-documentation checks
pass. The local evidence checker passes12/12 integrity checks and explicitly
reports frontend acceptance false. These results do not close the frontend claim.

T-06-12 remains high/open; security consistency passes and require-closed
correctly fails. The owned temporary keep-awake process is stopped. Source
review/disposition, validation and failed checkpoint remain inspectable. No
Plan04 SUMMARY, whole-phase verification, named UAT, Phase07 or shipping is claimed.

## Next Action and Blocker

Pause at this execute checkpoint. Next named command:
`$gsd-debug Phase06 Plan04 frontend causal capture timing --ws first-playable-game`.

Investigate actual sampled input, guest/projectile progression and capture
intervals behind the failed paired causal predicates. Do not reopen the resolved
composition debug merely because this is a frontend failure: current replay
composition passes. Do not infer a renderer or mapping defect from these
results alone. Preserve failed receipts, current identities, thresholds and
native/original renderer evidence. Do not continue timing/golden adjustments,
freeze failed calibration, or advance to verify-work before focused debugging.
See [current checkpoint](phases/06-active-title-control/06-04-CHECKPOINT.md),
[validation](phases/06-active-title-control/06-VALIDATION.md) and
[review dispositions](phases/06-active-title-control/06-REVIEW-DISPOSITION.md).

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

**Last session:**2026-10-22T17:07:39Z.
**Stopped at:**Plan06-04 Task02; oracle debug resolved, fresh execution evidence required.
**Resume file:**[06-04-CHECKPOINT.md](phases/06-active-title-control/06-04-CHECKPOINT.md).
