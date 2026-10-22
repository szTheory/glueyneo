---
gsd_state_version: "1.0"
milestone: first-playable-game
current_phase: 06
current_phase_name: Active Title Control
current_plan: 4 of 4
status: executing
stopped_at: Phase06 Plan04 Task02; causal capture debug calibration passes, frontend freeze and fresh acceptance pending
last_updated: "2026-10-22T19:57:29Z"
state_head: 52c69d1b
progress:
  total_phases: 4
  completed_phases: 2
  total_plans: 70
  completed_plans: 69
milestone_name: First Playable Game
last_activity: 2026-10-22
last_activity_desc: Bounded frontend retiming passes all eight predicates and aggregate in one current-source calibration; integrity12/12 and independent review pass. Frontend unfrozen; acceptance false. Plan04 and Phase06 incomplete.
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
configuration, clean-exit and temporal bindings valid. After focused debugging,
all eight predicates and aggregate pass in one prospectively retimed calibration.
Serial screenshot acquisition had delayed action onset and undersampled required
projectile and actor observations. A single-role fire probe distinguished the
acquisition problem before the affected full calibration. Independent review
confirmed all paired controls and actual interval bounds. This result establishes
the measured campaign, not general timing robustness. The frontend remains
unfrozen; semantic review, freeze and fresh paired acceptance remain pending.
Earlier failed/incomplete runs and the unsuccessful retiming trial remain
preserved. Native schedule, thresholds, references and runtime sources are unchanged.

Independent review found that failed calibration could exit zero when its report
was written. RED363d9add and fix76369b56 require a recorded, identity-bound,
exact-pass aggregate; malformed/incomplete results fail. Independent re-review
confirmed the repair and expanded negatives. The CMake source-manifest entry
was refreshed at9b229757. Current public CTest passes74/74 in114.83seconds;
selected ASan/UBSan passes5/5 in147.15seconds. Five post-documentation checks
pass. The local evidence checker passes12/12 integrity checks and explicitly
reports frontend acceptance false. Debug additionally passed focused public
callback/smoke/replay CTest3/3 and Phase06 Python22/22. A separate ignored checker
incorrectly equated native and frontend schedule identities; its reviewed repair
passes10/10 policy/identity/boundary cases, with revert/reapply confirmation.
These results do not close the frontend acceptance claim.

T-06-12 remains high/open; security consistency passes and require-closed
correctly fails. The owned temporary keep-awake process is stopped. Source
review/disposition, validation and failed checkpoint remain inspectable. No
Plan04 SUMMARY, whole-phase verification, named UAT, Phase07 or shipping is claimed.

## Next Action and Blocker

Pause at the debug boundary. Next named command:
`$gsd-execute-phase 06 --ws first-playable-game`.

Resume Plan06-04 Task02 with exact-current-capture review, frontend freeze and
fresh complete paired acceptance at the reviewed schedule. Preserve failed
receipts and current native/original renderer evidence. No runtime or mapping
defect was demonstrated. The earlier transient binding AttributeError remains
unexplained; later success does not establish its repair. Task02 and Task03
closeout remain incomplete; do not advance to verify-work or Phase07.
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

**Last session:**2026-10-22T19:57:29Z.
**Stopped at:**Plan06-04 Task02; reviewed causal timing calibration passes, frontend remains unfrozen and fresh acceptance is pending.
**Resume file:**[06-04-CHECKPOINT.md](phases/06-active-title-control/06-04-CHECKPOINT.md).
