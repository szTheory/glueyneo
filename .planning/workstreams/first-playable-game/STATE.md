---
gsd_state_version: "1.0"
milestone: first-playable-game
current_phase: 06
current_phase_name: Active Title Control
current_plan: 4 of 4
status: executing
stopped_at: Phase 06 Plan 04 incomplete; latest foreground failures diagnosed as idle lock; prior acceptance evidence stale
last_updated: "2026-10-22T01:34:00Z"
state_head: 1b075c25
progress:
  total_phases: 4
  completed_phases: 2
  total_plans: 70
  completed_plans: 69
milestone_name: First Playable Game
last_activity: 2026-10-21
last_activity_desc: Plans01–03 complete; Plan04 incomplete. Latest three foreground failures traced to idle screen lock; unchanged bounded current-source acquisition succeeded. Prior evaluator-bound acceptance evidence remains stale. Resume execute-phase after debug boundary.
---

# Project State

## Project Reference

See [PROJECT.md](../../PROJECT.md), [REQUIREMENTS.md](REQUIREMENTS.md),
[ROADMAP.md](ROADMAP.md) and [DEVELOPMENT.md](DEVELOPMENT.md).
**Core value:** Trustworthy Neo Geo emulation that other software can embed easily.
**Current focus:** Phase 06 — Active Title Control

## Current Position

**Phase:** 06 (Active Title Control) — EXECUTING
Current Plan: 4 of 4
**Status:** Executing Phase 06

Phase05 was accepted on 2026-10-20 with all four plans complete, 18/18
whole-phase truths and 3/3 named UAT checks passed. The user confirmed the bound
actual RetroArch title capture. The approved GNMV v3 zoom-table path preserves
v1/v2 behavior. Earlier black captures, crashes, OCR unknowns and historical
security dispositions remain retained. Current acceptance is owned by
[05-UAT.md](phases/05-selected-mvs-boot/05-UAT.md) and
[05-VERIFICATION.md](phases/05-selected-mvs-boot/05-VERIFICATION.md).

Phase06 has four dependent plans and ten tasks. Plans06-01,06-02 and06-03 are complete.
Plan06-01 proves the original synthetic input seam. The recovered
[Plan06-02 summary](phases/06-active-title-control/06-02-SUMMARY.md) establishes
the ordinary first-character opening Mission 1 on-foot native segment: ten
fresh action/control invocations completed and all eight scene predicates plus
the aggregate passed on current identities. The final public suite passed72/72;
CPU semantics passed ASan/UBSan1/1. Runtime/harness findings were repaired and
independently re-reviewed. Exact private evidence and failed outcomes remain local.

Plan06-03 added independent composition and actual-clock frame accounting,
including error prefixes and MVS-specific frontend cadence. Its final public
checks passed72/72 and SDK sanitizers2/2; refreshed native invocations passed.

Plan06-04 Task01 is complete. The latest continuation retained private preflight
failure reasons and independent process/foreground readbacks, including at
observation failure. Freeze and frozen acceptance now verify the exact calibrated
core artifact rather than rebuilding it. These host-only changes have focused
regression evidence; independent review is recorded at closeout. Earlier failed
reports and sandboxed attempts remain preserved. The latest resumed diagnosis
below adds direct session evidence; no persistent keyboard-permission failure
was established.

Before the final freshness repair, frontend calibration completed ten fresh invocations and sixty
captures with temporal alignment passing. Exact current capture references and
review yielded all nine evaluated predicates passing; the frontend contract is
saved as frozen. Final native acceptance at that then-current contract identity completed
ten unique pair/role invocations, sixty captures and all nine predicates passing.
Those results are historical after the subsequent evaluator change, and do not
qualify the repaired source. The private evidence remains unchanged.

Three fresh frozen-contract frontend acceptance attempts were incomplete: the
first completed six invocations before failure; the next two failed immediately.
In-run readbacks showed a live owned child, exactly that RetroArch process, and
a different readable foreground PID. The resumed debug identifies that process
as loginwindow and correlates all three retained failure report write times
with an explicit idle-lock restriction allowing only loginwindow foreground.
The logs record a later unlock. One unchanged current-source bounded diagnostic
then completed in 60.02 seconds with 246 observations, six captures and all 13
private ancestry/result checks passing. No activation/timing repair, security
change or bypass was applied. A separate unscheduled-input
failure remains retained and unexplained. The focused Python group ran36 tests
with one existing helper skip; affected registered CTest passed4/4 before the
freshness repair. No current
full-integration/security closeout or Plan04 SUMMARY is claimed.

Independent review found that binary hashing alone could accept a core built
before a runtime source edit. The reviewed repair checks the Ninja target graph
without rebuilding, before and after artifact hashing, and fails closed on
pending work, errors or changing bytes. A real temporary-build regression edits
a runtime input while preserving the artifact bytes and requires both freeze
and acceptance rejection. Independent re-review found no confirmed findings.
This evaluator change invalidated prior native/frontend evidence. Current
acceptance is unavailable; the subsequent single-scene acquisition diagnostic
does not refresh any acceptance contract or receipt.

Task02 remains incomplete; Task03 is pending. GAME-03/GAME-04, Phase06 acceptance,
named verify-work, Phase07 and shipping remain pending. See the current
[Plan04 checkpoint](phases/06-active-title-control/06-04-CHECKPOINT.md).

The next named step is
`$gsd-execute-phase 06 --ws first-playable-game` after the debug boundary.
Resume current-source calibration/freeze and paired acceptance in an available
interactive session. The latest three foreground failures have a demonstrated
environmental cause; older historical failures remain unexplained. No runtime
repair was justified, and no stale receipt was rebound.

## Established Results and Open Work

- Phase04 accepted 2026-10-12 for its original public fixture, frontend scenario
  and bounded Z80/YM2610 candidate workloads. Its62 live completed plans remain.
- MEDIA-02, MEDIA-03, MEDIA-04 and GAME-02 Complete after named UAT.
- Phase06 Active Title Control is in progress with 3/4 plans executed; Phase07 Sound and Scenario Qualification is unstarted.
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
  verifies18/18 truths; named UAT closed its semantic visual and scoped
  privacy/provenance reviews with3/3 passed and zero issues.
- The historical security record remains 156 rows (114 closed, 37 high-open,
  five medium-open); none of those historical dispositions changed. The current
  Plan05-04 assessment has16/16 applicable findings closed; normal and
  `--require-closed` validation pass. The final importer repair rereview is clean.

## Progress

Progress:[█████░░░░░] 50%; two of four phases accepted.
The active plan count includes62 completed Phase04 plans, four completed Phase05
plans, three completed Phase06 plans and one pending Phase06 plan. The38 retired Phase05 plans and33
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

**Last session:** 2026-10-22T01:34:00Z
**Stopped at:** Phase06 Plan04 incomplete; latest foreground failures diagnosed as idle lock; prior acceptance evidence stale
**Resume file:** None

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
- [Phase 06]: Preserve Coin1=1 and P1 Start=2; assign P1 direction and A-D lines mask bits 2-9 for active-low bus bits 0-7.
- [Phase 06]: Map RetroPad B/A/Y/X to Neo Geo A/B/C/D and keep frontend physical remapping with RetroArch.
- [Phase 06]: Keep the public synthetic guest-to-pixel result as input-seam evidence; GAME-03 gameplay and title action labels remain pending.

### Blockers

Plan06-04 lacks current successful native/frontend acceptance. Calibration,
freeze and native pairs passed at the earlier identity; the freshness repair
changed the evaluator and left those results stale. No new acceptance campaign ran.
Three fresh frontend acceptance attempts failed owned foreground acquisition.
In-invocation readbacks and contemporaneous session logs establish idle-lock
foreground restriction for the latest three failures. A later unchanged bounded
acquisition succeeded; earlier failures retain unknown causes. Task03
public/security/documentation/review closeout remains pending.
Preserve PID ownership, configuration equality and causal/pixel/identity/temporal
criteria. See [06-04-CHECKPOINT.md](phases/06-active-title-control/06-04-CHECKPOINT.md).
