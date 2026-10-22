# Roadmap: Glueyneo

## Overview

The first-playable-game workstream targets one playable Metal Slug X MVS scenario
in a pinned macOS RetroArch setup, alongside a separate original public fixture.
The diagnostic SDK workstream and its open release qualification remain separate.

The user retired the former development-run permission and recovery process on
2026-10-16. [DEVELOPMENT.md](DEVELOPMENT.md) governs ordinary development iteration.
Historical plans, receipts and routing snapshots are preserved in the
[retired evidence index](retired/2026-10-16-development-workflow/README.md);
they do not supply current executable instructions.

## Milestones

- In progress: First Playable Game, approved2026-10-07; release version unassigned.
- Next outline: snapshots and durable saves, after gameplay evidence and user priorities.
- Longer horizon: additional profiles, measured optimization, platform qualification and shared-host integration.

## Phases

- [x] **Phase 4: Public Playable Tracer** — accepted2026-10-12 for its bounded fixture and dependency workloads.
- [x] **Phase 5: Selected MVS Boot** — accepted 2026-10-20; 4/4 plans and 3/3 UAT checks passed.
- [ ] **Phase 6: Active Title Control** — in progress; Plans06-01–03 complete, Plan04 remains.
- [ ] **Phase 7: Sound and Scenario Qualification** — unstarted.

## Current Position

Phase05 was accepted on 2026-10-20 with four completed plans and
[named UAT](phases/05-selected-mvs-boot/05-UAT.md):3/3 passed, zero issues.
MEDIA-02, MEDIA-03, MEDIA-04 and GAME-02 are Complete.
Current selected-media import/native/frontend/title/identity acceptance passed
through pinned RetroArch. The current whole-phase assessment verifies18/18
truths with no failed behavioral truths and its canonical status is `passed`
after the user confirmed the bound frontend title capture and the scoped
privacy/provenance reviews passed. Current security is16/16 closed; historical
failures and security dispositions remain preserved. Active play and audible
qualification remain later phases.

Phase06 has three completed plans; Plan04 remains incomplete. Fresh native
acceptance passes all eight predicates and aggregate at the current evaluator.
The frontend calibration passed all predicates, was reviewed and frozen; fresh
paired acceptance completed ten roles/sixty captures, then failed combined
movement and aggregate while the other seven predicates passed. Projectile
tracking passed. Only one of two required actor-translation observations
qualified because the final action silhouette produced tied best translations;
the paired input transitions were one successful-video sequence apart although
capture intervals overlapped. Native projection, runtime, schedule, thresholds
and references are unchanged. Preserve both failed acceptance attempts, the
earlier incomplete run and passing calibration. Stop further GUI campaigns
until focused capture-binding/actor-correspondence diagnosis identifies a
materially new repair.

The calibration exit fix (363d9add/76369b56) remains independently reviewed;
9b229757 refreshes the CMake source-manifest record. Fresh owned-debug CTest
passes74/74 in136.40seconds. The selected sdk-asan-ubsan run passes3/4; its
import-contract CTest timed out at180seconds, and serial reproduction confirmed
the 3600-frame qualifier subtest exceeds its unchanged120second subprocess
limit. The private integrity checker validates12/12 and reports acceptance
false; its focused live-failure and mutation regression passes15/15. A positive
acceptance receipt remains unexercised. High T-06-12, Task02, acceptance-
dependent Task03 and whole-phase verification remain open. GAME-03/GAME-04
remain Pending.

Next: `$gsd-debug Phase06 Plan04 combined actor-track capture interval ambiguity --ws first-playable-game`.
After the focused diagnosis, resume with `$gsd-execute-phase 06 --ws first-playable-game`.
No phase completion, named verify-work or Phase07 follows from calibration or a
failed acceptance. See
[checkpoint](phases/06-active-title-control/06-04-CHECKPOINT.md).

Phase05 delivered reliable first-main-or-sound diagnosis, evidence-led coherent CPU/board
behavior, native attract/title video and actual frontend integration checks.
Preserve the criteria below and named workflow pauses. Planning alone did not
establish implementation or acceptance; execution and named UAT did. Do not recreate the
retired lifetime-counter or per-run admission workflow.

## Phase Details

### Phase 4: Public Playable Tracer

**Goal**: A maintainer can rebuild and run an original guest with visible, input-driven behavior through the ordinary native API and an actual pinned RetroArch build, while resolving the selected sound candidates' admission gates before full integration.
**Depends on**: Phases 01/02 provide only bounded CPU/SDK foundations; no dependency on completing sibling Phase 03's hosted-release gate.
**Requirements**: TRAC-01, TRAC-02, TRAC-03, HOST-02, API-05, SND-01, SND-02, QUAL-03
**Success Criteria** (what must be TRUE):
  1. A maintainer can rebuild the original public fixture from tracked, rights-audited source and assets, run it through a C consumer, and see a guest-produced software frame with checked dimensions, format, pitch, and bounds.
  2. A C integrator can advance a bounded frame with explicit sampled input and owned video/audio buffers, capacities, timing and produced-count semantics, progress/stop information, and actionable errors; a controlled input changes the guest and visible output while a wrong-input control fails.
  3. A user can load, run, control, and unload that fixture in an actual pinned macOS RetroArch build with software video, documented controller mapping, and frontend-owned pacing.
  4. A maintainer can reproduce passing admission evidence for the pinned Z80 and private-interface ymfm YM2610 candidates, including license/source/state audits, cycle or clock and interrupt/bus behavior, deterministic timing, continuation and independent-instance evidence, contained C++ failures, and static/shared C-consumer linkage; a failed gate blocks admission and requires bounded replanning rather than phase completion.
  5. An integrator can follow the clean-tree build/install/load procedure for the native library and libretro adapter on the selected macOS configuration and identify exact dependency, compiler, SDK, OS, architecture, and frontend identities plus untested configurations.

**Plans**:62 live completed plans; accepted2026-10-12. See [Phase04 verification](phases/04-public-playable-tracer/04-VERIFICATION.md).

### Phase 5: Selected MVS Boot

**Goal**: A user can load the selected private MVS media and see the guest-executed game reach its attract/start path with a documented, bounded configuration.
**Depends on**: Phase 4's verified native API and fixture foundation, accepted 2026-10-12 for its bounded public fixture and candidate workloads. Game boot, required sound handshakes and selected frontend/hosted evidence remain Phase 5 responsibilities.
**Requirements**: MEDIA-02, MEDIA-03, MEDIA-04, GAME-02
**Success Criteria** (what must be TRUE):
  1. A C integrator can supply immutable normalized cartridge and BIOS regions for the selected MVS profile under explicit lifetimes, layout, byte order, and resource limits.
  2. A user can load the selected unmodified local game and BIOS archives through a documented RetroArch/import path whose bounded archive handling stays outside the native core.
  3. A user gets distinct, actionable missing, incompatible, unsupported, malformed, and limit errors; after a rejected load, valid media can load or the instance can be destroyed safely.
  4. In the selected configuration, the guest reaches the game's attract/start path through the owned 68000 and required MVS banking, protection, timing, interrupts, and sound-CPU handshakes, with source-qualified regression evidence and no canned boot or fabricated handshake.

**Plans**: 4/4 plans complete; 11 tasks in four dependent waves. The revised approach is captured in 05-CONTEXT.md. Prior Phase05 plans remain historical evidence outside active discovery.

Plans:

**Wave 1**

- [x] 05-01-PLAN.md — Reliable first main/sound capture and ordinary bounded diagnosis.

**Wave 2** *(blocked on Wave 1 completion)*

- [x] 05-02-PLAN.md — Evidence-led coherent CPU/board repair and guest continuation.

**Wave 3** *(blocked on Wave 2 completion)*

- [x] 05-03-PLAN.md — Native guest-derived attract/title video shared with libretro.

**Wave 4** *(blocked on Wave 3 completion)*

- [x] 05-04-PLAN.md — Current v2/v3 import/errors and actual selected frontend acceptance evidence.

### Phase 6: Active Title Control

**Goal**: A user can enter and control one stated active Metal Slug X scene with the required visible board behavior.
**Depends on**: Phase 5
**Requirements**: GAME-03, GAME-04
**Success Criteria** (what must be TRUE):
  1. A user can enter the selected active scene in RetroArch and use the documented mapping to move and fire; the effects come from guest execution and emulated input, not title-specific canned output.
  2. A user can see the scene's required graphics, layering, palettes, and scrolling, with the supported scene and unresolved raster/timing behavior stated precisely and original slowdown preserved where modeled.

**Plans**: 3/4 plans executed; ten tasks in four dependent waves. Execution is in progress; named verification remains pending.

Plans:

**Wave 1**

- [x] 06-01-PLAN.md — Additive P1 held controls through native guest and libretro pixels, with lifecycle/isolation controls.

**Wave 2**

- [x] 06-02-PLAN.md — Bounded native schedules, ordinary first-character Mission1 entry and frozen movement/fire/scroll causal pairs.

**Wave 3** *(blocked on Wave 2 completion)*

- [x] 06-03-PLAN.md — Independent composition regressions and coherent MVS frame/event cadence; preserve the 60Hz public fixture.

**Wave 4** *(blocked on Wave 3 completion)*

- [ ] 06-04-PLAN.md — Actual pinned RetroArch sampled-input/video-bound scene proof, public checks and independent review.

All waves retain private media/captures locally. Calibration freezes exact
landmarks, schedules, regions and predicates before fresh paired acceptance;
no plan substitutes BIOS start, synthetic success or screenshot change for
active control. Sound/full scenario qualification remains Phase7.

### Phase 7: Sound and Scenario Qualification

**Goal**: The selected scene has representative guest-driven sound, and clean-tree public checks plus a separate private local run establish the exact native, libretro, and game claims.
**Depends on**: Phase 6 and the sound admission evidence from Phase 4
**Requirements**: API-06, SND-03, SND-04, QUAL-01, QUAL-02, QUAL-04
**Success Criteria** (what must be TRUE):
  1. A maintainer can run a public guest-driven sound fixture through Z80/YM2610 and reproduce non-silent, signal-qualified output with meaningful controls, identifying native chip output separately from resampling and device behavior.
  2. In the pinned RetroArch setup, a user hears representative music and action-triggered effects while moving and firing in the selected scene; machine-observable steps of the exact local boot-to-play scenario are reproducible by automated checks, with only residual subjective or unavailable evidence requiring a human, and missing sound behavior is stated.
  3. A maintainer can repeat and partition the supported fixture workload and interleave or concurrently run distinguishable native instances while matching isolated-baseline guest, video, and audio results at equal emulated boundaries.
  4. A maintainer can run clean-tree, proportionate local and public-CI checks on the public fixture through native and real libretro consumers, comparing frame, input, and audio observations at matching emulated boundaries with documented conversion, and covering lifecycle, malformed inputs, relevant fuzz/sanitizer, and retained diagnostic SDK regressions.
  5. A consumer can identify the exact qualified private scenario, public fixture coverage, oracle ancestry, and unknown or unsupported behavior in current documentation; private media identities and derived evidence stay local, and fixture success, emulator agreement, or BIOS/archive integrity is not presented as broader hardware or game compatibility.

**Plans**: TBD

## Sequencing and Evidence Boundaries

The public fixture and private game establish separate claims. Phase05 includes
boot-required Z80 handshakes; audible qualification belongs to Phase07.
No fake BIOS, fabricated device response or weakened input/boot assertion can
substitute for implemented behavior. Reference-emulator agreement remains
differential evidence rather than original-hardware truth.

Private media, identities, captures and traces stay outside Git, public CI and
releases. Keep source and license provenance, required tests, independent review
and acceptance/release binding to tested revisions. Ordinary development fixes
and useful reruns follow [DEVELOPMENT.md](DEVELOPMENT.md).

## Progress

| Phase | Plans Complete | Status | Completed |
|-------|----------------|--------|-----------|
|4. Public Playable Tracer|62/62|Complete|2026-10-12|
|5. Selected MVS Boot| 4/4 | Complete    | 2026-10-20 |
|6. Active Title Control| 3/4 | In Progress; one plan remains |—|
|7. Sound and Scenario Qualification|0/0|Not started|—|

The38 retired Phase05 plans and33 execution summaries retain historical outcomes;
their count does not establish a completed boot or a current execution backlog.
