---
gsd_state_version: "1.0"
milestone: first-playable-game
current_phase: 05
current_plan: 4 of 4
status: verifying
stopped_at: Phase 05 execution complete; 4/4 plans; awaiting named UAT
last_updated: "2026-10-20T22:34:47.338Z"
state_head: 843cdb8515d7b752eaffa6893c3cc5143f398ff2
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
**Status:** Execution complete — awaiting named UAT; phase not accepted

Phase05 remains unaccepted; all four plans are complete. Current actual
RetroArch selected import/native/frontend/title/identity acceptance passed. Native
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
and crash failures remain preserved. Plan05-04 subsequently completed its
acceptance and security closeout. Exact screenshot frame remains unmeasured beyond the successful
video lower bound. Private evidence stays local. See
[05-04-CHECKPOINT.md](phases/05-selected-mvs-boot/05-04-CHECKPOINT.md) for the
repair evidence and completed plan closeout.

Decision record and continuation:
[05-03-CHECKPOINT.md](phases/05-selected-mvs-boot/05-03-CHECKPOINT.md),
[05-03-SUMMARY.md](phases/05-selected-mvs-boot/05-03-SUMMARY.md), and the
current [05-04-CHECKPOINT.md](phases/05-selected-mvs-boot/05-04-CHECKPOINT.md).
The current [whole-phase assessment](phases/05-selected-mvs-boot/05-VERIFICATION.md)
verifies18/18 truths with no failed behavioral truths and returns `human_needed`.
All plans are summarized; do not re-execute them. Next:
`$gsd-verify-work 05 --ws first-playable-game`, using the persisted
[UAT items](phases/05-selected-mvs-boot/05-UAT.md).

## Established Results and Open Work

- Phase04 accepted 2026-10-12 for its original public fixture, frontend scenario
  and bounded Z80/YM2610 candidate workloads. Its62 live completed plans remain.
- MEDIA-02 Complete; MEDIA-03, MEDIA-04 and GAME-02 have supported execution
  evidence and remain Pending until named UAT closes phase acceptance.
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
- The prior2/5-truth verdict is historical. The current whole-phase assessment
  verifies18/18 truths; its remaining UAT items concern semantic visual review
  and explicit privacy/provenance prohibition limits, not an implementation gap.
- The historical security record remains 156 rows (114 closed, 37 high-open,
  five medium-open); none of those historical dispositions changed. The current
  Plan05-04 assessment has16/16 applicable findings closed; normal and
  `--require-closed` validation pass. The final importer repair rereview is clean.

## Progress

Progress:[███░░░░░░░]25%; one of four phases accepted.
The active plan count includes62 completed Phase04 plans and four completed Phase05
plans. The38 retired Phase05 plans and33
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

**Last session:** 2026-10-20T22:34:46.750Z
**Stopped at:** Phase 05 execution complete; 4/4 plans; awaiting named UAT
**Resume file:** .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-UAT.md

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
- [Phase 05, historical black-capture result]: A black bound capture fails its title predicate; native title evidence and older frontend observations cannot override it. The later independently bound current acceptance passed.
- [Phase 05]: Keep Phase 05 acceptance and MEDIA-03, MEDIA-04, and GAME-02 requirement closure for the named verify-work step, even though current plan evidence passes.
- [Phase 05]: Preserve the earlier black capture and second debug OCR unknown as historical outcomes; the current-revision acceptance result is independently bound to current local identities.
- [Phase 05]: Keep exact media, app, and capture identities plus derived evidence in ignored local storage; publish only finite generic outcomes.

### Blockers

No implementation blocker remains in the current assessment. Phase05 awaits
the separate named UAT step: `$gsd-verify-work 05 --ws first-playable-game`.
Do not advance to Phase06 or restart completed plans from historical routing.
