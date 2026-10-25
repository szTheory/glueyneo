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
- [x] **Phase 6: Active Title Control** — accepted 2026-10-23; 4/4 plans, 18/18 goal truths and 9/9 automated UAT checks passed.
- [ ] **Phase 7: Sound and Scenario Qualification** — in progress; 7/7 plans executed, Phase07 incomplete.

## Current Position

Phase05 was accepted on 2026-10-20 with four completed plans and
[named UAT](phases/05-selected-mvs-boot/05-UAT.md):3/3 passed, zero issues.
MEDIA-02, MEDIA-03, MEDIA-04 and GAME-02 are Complete.
Current selected-media import/native/frontend/title/identity acceptance passed
through pinned RetroArch. The current whole-phase assessment verifies18/18
truths with no failed behavioral truths and its canonical status is `passed`
after the user confirmed the bound frontend title capture and the scoped
privacy/provenance reviews passed. Current security is16/16 closed; historical
failures and security dispositions remain preserved. That Phase05 evidence
established boot/title behavior; Phase06 adds the bounded active-play scope
below. Audible qualification remains Phase07 work.

Phase06 execution is complete across all four plans. The current original-strict
frontend receipt validates all eight predicates and aggregate; private native
and actual pinned RetroArch evidence remain separate from public fixture tests.
The named verify-work rerun passed75/75 in132.17seconds. The affected
ASan/UBSan selection passed5/5 in89.49seconds; the3600-frame execution is
covered separately in the ordinary suite, without claiming sanitizer coverage
of that full horizon. Initial timeout and stale-manifest failures are preserved.
Security reports zero blocking open threats; independent reviews are clean.

The whole-phase [goal assessment](phases/06-active-title-control/06-VERIFICATION.md)
passes18/18 must-haves at its covered source identities. Named
[UAT](phases/06-active-title-control/06-UAT.md) accepted Phase06 and
GAME-03/GAME-04 on 2026-10-23: 9/9 checks passed from automated evidence, zero
issues and zero required human actions. PROJECT-D-45 closes machine-covered
UAT directly; no approval-summary prompt or gameplay retry remains.
The optional manual-play input-count guard remains an open usability issue;
its retired wrapper is not the accepted evidence path. No savestate support,
audible sound, universal stability or hardware-truth claim follows.

Phase07 discussion and planning are complete: seven checked plans contain
17 tasks across five waves. Plans07-01–07 are complete. Plan07-06 delivers relocated C sound
consumers, bounded native-call coverage and explicit clean headless integration;
its false dependency on desktop evidence was removed. Plan07-04 repaired compact
audio-bank addressing and passed frozen private native music, fire, and release
checks after rerunning the accepted visual predicates. Frontend device playback
and remaining phase criteria are not qualified. Plan07-05 is now complete:
four actual audio controls pass the repaired common input history and exact
common music; an independently reviewed custom continuation revalidates those
traces before ten fresh visual roles/60 captures. All visual and causal
music/fire/release predicates pass. Physical audibility/recognizable sound remain
unknown. Plan07-07 documentation and review are complete. All17 tasks are executed;
final execution gates are complete. Goal verification is human_needed8/9,
with one physical/recognizable music/fire judgment pending. Next is
`$gsd-verify-work 07 --ws first-playable-game`; no GUI is queued. Pause before named
verification or shipping. Older failed campaigns and
superseded routes remain in the committed checkpoints, debug records and
[validation history](phases/06-active-title-control/06-VALIDATION.md).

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

**Plans**: 4/4 plans complete; ten tasks in four dependent waves. Goal verification passed18/18; named automated UAT passed9/9 on 2026-10-23.

Plans:

**Wave 1**

- [x] 06-01-PLAN.md — Additive P1 held controls through native guest and libretro pixels, with lifecycle/isolation controls.

**Wave 2**

- [x] 06-02-PLAN.md — Bounded native schedules, ordinary first-character Mission1 entry and frozen movement/fire/scroll causal pairs.

**Wave 3** *(blocked on Wave 2 completion)*

- [x] 06-03-PLAN.md — Independent composition regressions and coherent MVS frame/event cadence; preserve the 60Hz public fixture.

**Wave 4** *(blocked on Wave 3 completion)*

- [x] 06-04-PLAN.md — Actual pinned RetroArch sampled-input/video-bound scene proof, public checks and independent review.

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

**Plans**: 7/7 plans executed; Plans07-01 through07-07 are complete.
All17 execution tasks are complete across five waves. Goal verification is
human_needed8/9. Named verify-work closes23 automated coverage rows and retains
one physical listening blocker, deduplicated across SND-04/QUAL-02. Phase07
acceptance is incomplete; do not repeat closed campaigns without relevant new
evidence. See07-UAT.md for the durable disposition.

Plans:

**Wave 1**

- [x] 07-01-PLAN.md — Wave 1: Original guest-to-native PCM, additive bounded API and independent conversion contract.

**Wave 2**

- [x] 07-02-PLAN.md — Wave 2: Source-built sound fixture, native/libretro parity and callback controls.

**Wave 3** *(complete)*

- [x] 07-03-PLAN.md — Wave 3: Actual-boundary determinism, overlapping native instances and lifecycle isolation.
- [x] 07-04-PLAN.md — Wave 3: Private native sound windows, workload-driven chip cases and causal freshness checks.

**Wave 4** *(complete)*

- [x] 07-05-PLAN.md — Wave4: Actual recorder/route controls and complete PCM replay; ten fresh visual roles and causal music/fire/release pass. Physical audibility/recognizable sound remain explicitly unknown.

- [x] 07-06-PLAN.md — Wave 4: Installed C consumers, bounded native-call corpus and public clean-tree/CI integration.

**Wave 5** *(complete; phase awaits one listening judgment)*

- [x] 07-07-PLAN.md — Wave 5: Executable installed-consumer instructions, exact claims and independent repair review.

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
|6. Active Title Control| 4/4 | Complete    | 2026-10-23 |
|7. Sound and Scenario Qualification|7/7|Execution complete; goalhuman_needed8/9; UAT23 automated passes, one physical blocker|—|

The38 retired Phase05 plans and33 execution summaries retain historical outcomes;
their count does not establish a completed boot or a current execution backlog.
