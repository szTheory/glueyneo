---
gsd_state_version: "1.0"
milestone: first-playable-game
current_phase: 05
current_phase_name: Selected MVS Boot
current_plan: 2 of 4
status: executing
stopped_at: Halted 05-02 after task 1; task 2 remains open at the synthetic vector assertion
last_updated: "2026-10-19T00:46:39.588Z"
state_head: 04fcc34cf219904318d9d9e86adb3d65c065c50a
progress:
  total_phases: 4
  completed_phases: 1
  total_plans: 66
  completed_plans: 64
milestone_name: First Playable Game
last_activity: 2026-10-16
last_activity_desc: Phase 05 research and four plans checked; no emulator execution
---

# Project State

## Project Reference

See [PROJECT.md](../../PROJECT.md), [REQUIREMENTS.md](REQUIREMENTS.md),
[ROADMAP.md](ROADMAP.md) and [DEVELOPMENT.md](DEVELOPMENT.md).
**Core value:** Trustworthy Neo Geo emulation that other software can embed easily.
**Current focus:** Phase 05 — Selected MVS Boot

## Current Position

**Phase:** 05 (Selected MVS Boot) — EXECUTING
**Current Plan:** 2 of 4
**Status:** Ready to execute

Phase05 remains incomplete. Research, pattern mapping and independent plan
checking are complete for plans05-01 through05-04 (11 tasks, four waves).
Start with [05-01-PLAN.md](phases/05-selected-mvs-boot/05-01-PLAN.md): reliable
first-main-or-sound diagnosis through the maintained runner. Subsequent plans
cover evidence-selected CPU/board continuation, shared native attract/title video,
and current v2 import/errors with actual selected frontend proof.

Next command:

`$gsd-execute-phase 05 --ws first-playable-game`

All four requirements and D5-01 through D5-07 are covered. No implementation,
game/frontend run or phase acceptance occurred during planning. The historical
main-fault cause remains unknown; no CPU repair is prescribed before diagnosis.
Old plans and sessions stay outside active discovery and supply no run permissions.

## Established Results and Open Work

- Phase04 accepted 2026-10-12 for its original public fixture, frontend scenario
  and bounded Z80/YM2610 candidate workloads. Its62 live completed plans remain.
- MEDIA-02 Complete; MEDIA-03, MEDIA-04 and GAME-02 Pending.
- Phase06 Active Title Control and Phase07 Sound and Scenario Qualification unstarted.
- The source-qualified unmapped sound-write discard repair is committed at
  `00eeed49f5c5e67c3aef744a37024d8873fc75c0`, with retained synthetic evidence.
- The last private selected-game observation reported a main-bus access fault.
  Its exact access was omitted, so its cause remains unknown. Game boot and
  post-repair continuation are unverified.
- The prospective first-main-or-sound capture has reviewed synthetic evidence;
  integration into a maintained developer runner remains future implementation work.
- Exact older sound-fault and archive causes remain unknown. They do not define
  a current run-permission scheme.
- The prior whole-phase verdict was2/5 truths and2/4 criteria at its recorded
  revision. No current phase-goal verification or new acceptance occurred.
- Existing security record:156 rows,114closed,37high-open,5medium-open.
  This maintenance accepts no risks and changes none of those dispositions.

## Progress

Progress:[███░░░░░░░]25%; one of four phases accepted.
The active plan count includes62 completed Phase04 plans and four unstarted Phase05 plans. The38 retired Phase05 plans and33
execution summaries are retained as history; they did not establish boot acceptance.

## Decisions and Continuity

[DEVELOPMENT.md](DEVELOPMENT.md) supersedes the retired run-accounting,
publication/admission and recovery routing policy. Required evidence and named GSD
workflow pauses remain. There is no lifetime development-run quota to extend.

The user's three unrelated config/preparation edits remain outside this planning step.
No runtime, private-media, frontend, hosted, push or release action occurred.

[Retired evidence index](retired/2026-10-16-development-workflow/README.md).

## Session

**Last session:** 2026-10-19T00:46:39.533Z
**Stopped at:** Halted 05-02 after task 1; task 2 remains open at the synthetic vector assertion
**Resume file:** .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-02-PLAN.md

## Performance Metrics

| Plan | Duration | Tasks | Files |
|------|----------|-------|-------|
| Phase 05 P01 | 46m | 3 tasks | 8 files |
| Phase 05 P02 | 19m | 1 tasks | 4 files |

## Decisions

- [Phase 05]: Keep the historical selected-game main-fault access and cause unknown until a new observation establishes them. — The prior observation omitted the exact access and current synthetic diagnosis does not establish a cause.
- [Phase 05]: Keep detailed native fields in ignored local reports; expose only finite generic diagnosis tokens through public_result. — Detailed execution values may disclose private game or device information, while public projection requires bounded generic evidence.
- [Phase 05]: Use the owned-debug incremental build and explicit build, import, guest, output, and report bounds for ordinary local diagnosis. — This makes repeated local diagnosis usable while constraining host time and report size.
- [Phase 05]: Map MVS slot-select writes according to the pinned board handler; in the one-loaded-slot profile, selecting an empty slot preserves the current mapping.

### Blockers

- 05-02 task 2 is incomplete: current owned_cpu_semantics run fails at the synthetic vector assertion; fix helper byte offset, verify the CPU regression, review integrated changes, then resume bounded guest continuation.
