---
gsd_state_version: "1.0"
milestone: first-playable-game
current_phase: 05
current_plan: 4 of 4
status: verifying
stopped_at: Completed 05-04-PLAN.md
last_updated: "2026-10-20T21:57:07.998Z"
state_head: c358075a3b6259ffa2e6a2774d31284c859fe533
progress:
  total_phases: 4
  completed_phases: 1
  total_plans: 66
  completed_plans: 66
milestone_name: First Playable Game
last_activity: 2026-10-20
last_activity_desc: Plan 05-04 execution complete; current selected-title acceptance passed, with Phase 05 verification pending.
---

# Project State

## Project Reference

See [PROJECT.md](../../PROJECT.md), [REQUIREMENTS.md](REQUIREMENTS.md),
[ROADMAP.md](ROADMAP.md) and [DEVELOPMENT.md](DEVELOPMENT.md).
**Core value:** Trustworthy Neo Geo emulation that other software can embed easily.
**Current focus:** Phase 05 — Selected MVS Boot

## Current Position

**Phase:** 05
**Current Plan:** 4 of 4
**Status:** Phase complete — ready for verification

Phase05 remains incomplete. Plans05-01,05-02 and05-03 are complete; plan05-04
is in progress and stopped at the actual frontend/title checkpoint. Native
fixed-tile/sprite rendering, shared video consumers, the approved GNMV v3 path
and source-backed CPU continuation repairs are committed.

The user approved additive GNMV v3 with the exact Y-zoom table and a versioned
native loading path, preserving v1/v2 behavior. A fresh maintained no-input
native guest run requested and completed 600 frames without a runtime failure.
Its exact invocation/frame binding was revalidated and the frame was visually
identified as the selected title. This is the native title-rendering
prerequisite delivered by Plan05-03, not GAME-02 or Phase05 acceptance. The
focused repair gates capture on successful video progress and preserves the
initialized logger across frontend metadata probes. Two changed-app runs
exited cleanly and their bound captures were privately inspected as recognizable
selected titles. First OCR passed; second OCR remains unknown. Original black
and crash failures remain preserved. This closes the focused repair, not the
plan or phase. Exact screenshot frame remains unmeasured beyond the successful
video lower bound. Private evidence stays local. See
[05-04-CHECKPOINT.md](phases/05-selected-mvs-boot/05-04-CHECKPOINT.md) for the
repair evidence and remaining plan continuation.

Decision record and continuation:
[05-03-CHECKPOINT.md](phases/05-selected-mvs-boot/05-03-CHECKPOINT.md),
[05-03-SUMMARY.md](phases/05-selected-mvs-boot/05-03-SUMMARY.md), and the
current [05-04-CHECKPOINT.md](phases/05-selected-mvs-boot/05-04-CHECKPOINT.md).
Plan05-04 remains active under the existing
`$gsd-execute-phase 05 --ws first-playable-game` authorization. Resolve its
current checkpoint before the named `$gsd-verify-work 05 --ws
first-playable-game` step.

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
- The historical security record remains 156 rows (114 closed, 37 high-open,
  five medium-open); none of those historical dispositions changed. The current
  Plan05-04 assessment maps 16 applicable findings with one high blocker,
  T-05-169, for the earlier all-black frontend title capture. Its formal
  disposition remains for resumed Plan05-04 execution.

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

**Last session:** 2026-10-20T21:56:13.673Z
**Stopped at:** Completed 05-04-PLAN.md
**Resume file:** None

## Performance Metrics

| Plan | Duration | Tasks | Files |
|------|----------|-------|-------|
| Phase 05 P01 | 46m | 3 tasks | 8 files |
| Phase 05 P02 | 19m | 1 tasks | 4 files |
| Phase 05 P02 | 6h 51m | 2 tasks | 12 files |
| Phase 05 P03 | 34h 42m elapsed across sessions | 3 tasks | 390 files |
| Phase 05 P04 | 210min | 3 tasks | 27 files |

## Decisions

- [Phase 05]: Keep the historical selected-game main-fault access and cause unknown until a new observation establishes them. — The prior observation omitted the exact access and current synthetic diagnosis does not establish a cause.
- [Phase 05]: Keep detailed native fields in ignored local reports; expose only finite generic diagnosis tokens through public_result. — Detailed execution values may disclose private game or device information, while public projection requires bounded generic evidence.
- [Phase 05]: Use the owned-debug incremental build and explicit build, import, guest, output, and report bounds for ordinary local diagnosis. — This makes repeated local diagnosis usable while constraining host time and report size.
- [Phase 05]: Map MVS slot-select writes according to the pinned board handler; in the one-loaded-slot profile, selecting an empty slot preserves the current mapping.
- [Phase 05]: Keep the BIOS request/entry predicate distinct from selected-title, rendered-video and frontend acceptance.
- [Phase 05]: Treat the new BIOS request/entry checkpoint as bounded progress; it does not identify the earlier exact bus access or establish GAME-02.
- [Phase 05]: Add GNMV v3 with the exact Y-zoom role and an additive native loading path; preserve v1/v2 behavior and keep private table bytes out of Git. — The user approved this extension after the current guest exposed visible sprites with fractional Y zoom; no synthesized lookup data is justified.
- [Phase 05]: Additive GNMV v3 carries the exact Y-zoom table through a versioned loader while v1/v2 behavior remains compatible; the invocation-bound 600-frame native guest title is separately visually qualified.
- [Phase 05]: Keep the current actual frontend title predicate failed while its bound capture is black; native title evidence and older frontend observations do not substitute for the current app result.
- [Phase 05]: Keep Phase 05 acceptance and MEDIA-03, MEDIA-04, and GAME-02 requirement closure for the named verify-work step, even though current plan evidence passes.
- [Phase 05]: Preserve the earlier black capture and second debug OCR unknown as historical outcomes; the current-revision acceptance result is independently bound to current local identities.
- [Phase 05]: Keep exact media, app, and capture identities plus derived evidence in ignored local storage; publish only finite generic outcomes.

### Blockers

Plan05-04 remains incomplete at the actual frontend/title checkpoint in
[05-04-CHECKPOINT.md](phases/05-selected-mvs-boot/05-04-CHECKPOINT.md). Resume
the same authorized execution with `$gsd-execute-phase 05 --ws first-playable-game`
to reconcile remaining plan checks, evidence and formal security disposition.
Do not start named verification before completing execution.
