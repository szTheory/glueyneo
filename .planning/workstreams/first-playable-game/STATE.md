---
gsd_state_version: "1.0"
milestone: first-playable-game
current_phase: 05
current_phase_name: Selected MVS Boot
current_plan: 3 of 4
status: Executing
stopped_at: "05-03 architecture decision approved; resumed task 05-03-02"
last_updated: "2026-10-20T15:47:42Z"
state_head: f82c0106d67517f524c8616f3c9c8ee2dc2660c9
progress:
  total_phases: 4
  completed_phases: 1
  total_plans: 66
  completed_plans: 64
milestone_name: First Playable Game
last_activity: 2026-10-20
last_activity_desc: GNMV v3 approval implemented and tested; guest produces a partial frame then stops at unsupported CPU form; selected title unproven
---

# Project State

## Project Reference

See [PROJECT.md](../../PROJECT.md), [REQUIREMENTS.md](REQUIREMENTS.md),
[ROADMAP.md](ROADMAP.md) and [DEVELOPMENT.md](DEVELOPMENT.md).
**Core value:** Trustworthy Neo Geo emulation that other software can embed easily.
**Current focus:** Phase 05 — Selected MVS Boot

## Current Position

**Phase:** 05 (Selected MVS Boot) — EXECUTING
**Current Plan:** 3 of 4
**Status:** EXECUTING — the zoom-table media-contract decision is approved

Phase05 remains incomplete. Plans05-01 and05-02 are complete; plan05-03 is
executing and05-04 has not started. Native fixed-tile rendering, shared video
consumers and source-backed CPU continuation repairs are committed.

The user approved additive GNMV v3 with the exact Y-zoom table and a versioned
native loading path, preserving v1/v2 behavior. A fresh v3-path guest invocation
now produces a partial guest-derived frame and reports fractional-Y sprites,
then stops at an unsupported main-CPU `SUB.W Dn,(d16,An)` form. The partial frame
is not a recognizable selected attract/title screen; selected-title, frontend
and GAME-02 acceptance remain unproven. Private evidence remains local.

Decision record and continuation:
[05-03-CHECKPOINT.md](phases/05-selected-mvs-boot/05-03-CHECKPOINT.md).
Execution resumed at task 05-03-02 under `$gsd-execute-phase 05 --ws first-playable-game`.
Old plans and sessions remain historical evidence, not run permissions.

## Established Results and Open Work

- Phase04 accepted 2026-10-12 for its original public fixture, frontend scenario
  and bounded Z80/YM2610 candidate workloads. Its62 live completed plans remain.
- MEDIA-02 Complete; MEDIA-03, MEDIA-04 and GAME-02 Pending.
- Phase06 Active Title Control and Phase07 Sound and Scenario Qualification unstarted.
- The source-qualified unmapped sound-write discard repair is committed at
  `00eeed49f5c5e67c3aef744a37024d8873fc75c0`, with retained synthetic evidence.
- The maintained runner records bounded first-main-or-sound diagnostics and
  source-qualified CPU/board repairs have advanced guest initialization.
  The latest observation is the fractional-Y rendering rejection above; it
  does not establish a selected title or a completed game boot.
- The older main-bus observation omitted its exact access; its historical
  cause remains unknown and is distinct from the current reproduced constraint.
- Exact older sound-fault and archive causes remain unknown. They do not define
  a current run-permission scheme.
- The prior whole-phase verdict was2/5 truths and2/4 criteria at its recorded
  revision. No current phase-goal verification or new acceptance occurred.
- Existing security record:156 rows,114closed,37high-open,5medium-open.
  This maintenance accepts no risks and changes none of those dispositions.

## Progress

Progress:[███░░░░░░░]25%; one of four phases accepted.
The active plan count includes62 completed Phase04 plans, two completed Phase05
plans and two incomplete Phase05 plans. The38 retired Phase05 plans and33
execution summaries are retained as history; they did not establish boot acceptance.

## Decisions and Continuity

[DEVELOPMENT.md](DEVELOPMENT.md) supersedes the retired run-accounting,
publication/admission and recovery routing policy. Required evidence and named GSD
workflow pauses remain. There is no lifetime development-run quota to extend.

The user's three unrelated config/preparation edits remain unstaged and
byte-identical. Current execution includes committed runtime repairs and private
local diagnosis; no push, publication or release occurred.

[Retired evidence index](retired/2026-10-16-development-workflow/README.md).

## Session

**Last session:** 2026-10-20T15:47:42Z
**Stopped at:** 05-03 architecture decision approved; resumed task 05-03-02
**Resume file:** .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-03-CHECKPOINT.md

## Performance Metrics

| Plan | Duration | Tasks | Files |
|------|----------|-------|-------|
| Phase 05 P01 | 46m | 3 tasks | 8 files |
| Phase 05 P02 | 19m | 1 tasks | 4 files |
| Phase 05 P02 | 6h 51m | 2 tasks | 12 files |

## Decisions

- [Phase 05]: Keep the historical selected-game main-fault access and cause unknown until a new observation establishes them. — The prior observation omitted the exact access and current synthetic diagnosis does not establish a cause.
- [Phase 05]: Keep detailed native fields in ignored local reports; expose only finite generic diagnosis tokens through public_result. — Detailed execution values may disclose private game or device information, while public projection requires bounded generic evidence.
- [Phase 05]: Use the owned-debug incremental build and explicit build, import, guest, output, and report bounds for ordinary local diagnosis. — This makes repeated local diagnosis usable while constraining host time and report size.
- [Phase 05]: Map MVS slot-select writes according to the pinned board handler; in the one-loaded-slot profile, selecting an empty slot preserves the current mapping.
- [Phase 05]: Keep the BIOS request/entry predicate distinct from selected-title, rendered-video and frontend acceptance.
- [Phase 05]: Treat the new BIOS request/entry checkpoint as bounded progress; it does not identify the earlier exact bus access or establish GAME-02.
- [Phase 05]: Add GNMV v3 with the exact Y-zoom role and an additive native loading path; preserve v1/v2 behavior and keep private table bytes out of Git. — The user approved this extension after the current guest exposed visible sprites with fractional Y zoom; no synthesized lookup data is justified.

### Blockers

Plan05-03 continues from task05-03-02 under the approved media-contract
extension recorded in [05-03-CHECKPOINT.md](phases/05-selected-mvs-boot/05-03-CHECKPOINT.md).
