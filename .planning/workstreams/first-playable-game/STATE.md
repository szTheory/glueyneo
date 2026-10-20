---
gsd_state_version: "1.0"
milestone: first-playable-game
current_phase: 05
current_phase_name: Selected MVS Boot
current_plan: 4 of 4
status: Executing
stopped_at: Completed 05-selected-mvs-boot Plan 05-03; next Plan 05-04
last_updated: "2026-10-20T18:21:38.299Z"
state_head: 07d8a44b9ee9e6723f03a6f8393f877cb5ce2d1b
progress:
  total_phases: 4
  completed_phases: 1
  total_plans: 66
  completed_plans: 65
milestone_name: First Playable Game
last_activity: 2026-10-20
last_activity_desc: Plan 05-03 completed; exact 600-frame native guest observation visibly reaches Metal Slug X title; Plan 05-04 remains
---

# Project State

## Project Reference

See [PROJECT.md](../../PROJECT.md), [REQUIREMENTS.md](REQUIREMENTS.md),
[ROADMAP.md](ROADMAP.md) and [DEVELOPMENT.md](DEVELOPMENT.md).
**Core value:** Trustworthy Neo Geo emulation that other software can embed easily.
**Current focus:** Phase 05 — Selected MVS Boot

## Current Position

**Phase:** 05 (Selected MVS Boot) — EXECUTING
**Current Plan:** 4 of 4
**Status:** EXECUTING — Plan 05-03 complete; Plan 05-04 not started

Phase05 remains incomplete. Plans05-01,05-02 and05-03 are complete; plan05-04
has not started. Native fixed-tile/sprite rendering, shared video consumers,
the approved GNMV v3 path and source-backed CPU continuation repairs are
committed.

The user approved additive GNMV v3 with the exact Y-zoom table and a versioned
native loading path, preserving v1/v2 behavior. A fresh maintained no-input
native guest run requested and completed 600 frames without a runtime failure.
Its exact invocation/frame binding was revalidated and the frame was visually
identified as the Metal Slug X title logo with insert-coin prompt. This is the
native title-rendering prerequisite delivered by Plan05-03, not GAME-02 or
Phase05 acceptance: Plan05-04 still requires actual selected-media frontend
and title evidence. The bounded observation also does not establish active
gameplay or post-boundary stability. Private evidence stays local.

Decision record and continuation:
[05-03-CHECKPOINT.md](phases/05-selected-mvs-boot/05-03-CHECKPOINT.md) and
[05-03-SUMMARY.md](phases/05-selected-mvs-boot/05-03-SUMMARY.md). The next
planned step is [05-04-PLAN.md](phases/05-selected-mvs-boot/05-04-PLAN.md)
under the existing `$gsd-execute-phase 05 --ws first-playable-game` run.

## Established Results and Open Work

- Phase04 accepted 2026-10-12 for its original public fixture, frontend scenario
  and bounded Z80/YM2610 candidate workloads. Its62 live completed plans remain.
- MEDIA-02 Complete; MEDIA-03, MEDIA-04 and GAME-02 Pending until Plan05-04 and
  named verification provide current selected-media frontend evidence.
- Phase06 Active Title Control and Phase07 Sound and Scenario Qualification unstarted.
- The source-qualified unmapped sound-write discard repair is committed at
  `00eeed49f5c5e67c3aef744a37024d8873fc75c0`, with retained synthetic evidence.
- The maintained runner records bounded first-main-or-sound diagnostics and
  source-qualified CPU/board repairs have advanced guest execution to a
  visually recognized native title frame at the 600-frame boundary. Earlier
  unsupported-opcode invocations remain retained as historical development
  evidence and are not confused with the latest successful boundary.
- The older main-bus observation omitted its exact access; its historical
  cause remains unknown and is distinct from the current reproduced constraint.
- Exact older sound-fault and archive causes remain unknown. They do not define
  a current run-permission scheme.
- The prior whole-phase verdict was2/5 truths and2/4 criteria at its recorded
  revision. This plan closeout does not replace the named Phase05 verification;
  Plan05-04 and phase-level verification remain open.
- Existing security record:156 rows,114closed,37high-open,5medium-open.
  This maintenance accepts no risks and changes none of those dispositions.

## Progress

Progress:[███░░░░░░░]25%; one of four phases accepted.
The active plan count includes62 completed Phase04 plans, three completed Phase05
plans and one incomplete Phase05 plan. The38 retired Phase05 plans and33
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

**Last session:** 2026-10-20T18:21:38.004Z
**Stopped at:** Completed 05-selected-mvs-boot Plan 05-03; next Plan 05-04
**Resume file:** .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-04-PLAN.md

## Performance Metrics

| Plan | Duration | Tasks | Files |
|------|----------|-------|-------|
| Phase 05 P01 | 46m | 3 tasks | 8 files |
| Phase 05 P02 | 19m | 1 tasks | 4 files |
| Phase 05 P02 | 6h 51m | 2 tasks | 12 files |
| Phase 05 P03 | 34h 42m elapsed across sessions | 3 tasks | 390 files |

## Decisions

- [Phase 05]: Keep the historical selected-game main-fault access and cause unknown until a new observation establishes them. — The prior observation omitted the exact access and current synthetic diagnosis does not establish a cause.
- [Phase 05]: Keep detailed native fields in ignored local reports; expose only finite generic diagnosis tokens through public_result. — Detailed execution values may disclose private game or device information, while public projection requires bounded generic evidence.
- [Phase 05]: Use the owned-debug incremental build and explicit build, import, guest, output, and report bounds for ordinary local diagnosis. — This makes repeated local diagnosis usable while constraining host time and report size.
- [Phase 05]: Map MVS slot-select writes according to the pinned board handler; in the one-loaded-slot profile, selecting an empty slot preserves the current mapping.
- [Phase 05]: Keep the BIOS request/entry predicate distinct from selected-title, rendered-video and frontend acceptance.
- [Phase 05]: Treat the new BIOS request/entry checkpoint as bounded progress; it does not identify the earlier exact bus access or establish GAME-02.
- [Phase 05]: Add GNMV v3 with the exact Y-zoom role and an additive native loading path; preserve v1/v2 behavior and keep private table bytes out of Git. — The user approved this extension after the current guest exposed visible sprites with fractional Y zoom; no synthesized lookup data is justified.
- [Phase 05]: Additive GNMV v3 carries the exact Y-zoom table through a versioned loader while v1/v2 behavior remains compatible; the invocation-bound 600-frame native guest title is separately visually qualified.

### Blockers

Plan05-03 continues from task05-03-02 under the approved media-contract
extension recorded in [05-03-CHECKPOINT.md](phases/05-selected-mvs-boot/05-03-CHECKPOINT.md).
