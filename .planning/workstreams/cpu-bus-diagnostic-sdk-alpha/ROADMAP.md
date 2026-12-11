# Roadmap: Glueyneo

## Milestones

- ✅ **v0.1 CPU/bus diagnostic SDK alpha** — Phases 01–03, archived 2026-10-25 with explicit identity/debt override; [full roadmap](milestones/v0.1-ROADMAP.md).
- ✅ **v0.2 Playable continuation and durable saves** — Phases 04–07, 29 plans complete, archived 2026-10-30 with approved nonblocking debt and scanner acknowledgments; [full roadmap](milestones/v0.2-ROADMAP.md).
- 📋 **v0.3 Ordinary ZIP play and libfuturo readiness** — Phases 08–10 approved 2026-10-30; Plan 08-06 execution completed on current source 450f88ae. Phase 08 remains incomplete pending phase-level gates; bounded frontend work was explicitly resumed on 2026-11-10.

## Current position

**Current authority/routing (2026-11-10):** the user explicitly resumed Phase 08
diagnostics/tests and authorized bounded Phase 08/09 frontend tests, including
owned-PID activation when needed, for the autonomous v0.3 run. This supersedes
historical GUIHOLD/diagnostic-deferral and single-activation wording below;
do not ask again for these actions. Preserve existing caps, isolation, inputs,
acceptance criteria and PID guards. No phase or requirement is completed by this
authorization. Use `$gsd-autonomous --ws cpu-bus-diagnostic-sdk-alpha` after context
reset to continue Phases 08–10 and milestone lifecycle; backlog 999.1 is excluded.
Current evidence/remaining defects and the full authority record are in STATE.

Current execution (2026-11-11): Phase 08's fresh `3eea675d` cold ZIP
scene/audio/recovery/memory proof passes strict validation. DOC-04's stale
player guidance is repaired, reviewed and checked; current goal verification
passes 41/42 must-haves, with only DEL-07 live publication/anonymous-download
proof unmet. Coverage is compliant, authored security threats are closed and
review is clean. Phase 08 remains incomplete; publication is a distinct shipping
boundary, not a source implementation gap. It remains owned by Phase 08 and is
not deferred to Phase 10.

**Independent continuation:** Phase 09 already depends on the implemented local
ZIP/BIOS loader, not the publication event. Its approved dependency is None.
Under METHODOLOGY's forward-progress rule, continue Plan 09-05's fresh ordered
actual modes using preserved local core/media pins while keeping Phase 08's
publication gap open. No requirement or phase is skipped or silently accepted.
Phase 10 still depends on accepted Phases 08 and 09; its DEL-08 delivered-byte
proof cannot replace DEL-07. Backlog 999.1 remains outside this run.

All four v0.2 phases are complete; final executed plan **07-09**. All 16 requirements and current goal/UAT gates passed before archival. [Closeout](milestones/v0.2-CLOSEOUT.md) records the five approved scanner acknowledgments, ten deferred audit items, source identities and evidence limits. No runtime or package qualification is added by archival. Public SDK v0.2.3 remains separately bound to its immutable delivered source.

**Completed workflow:** `$gsd-new-milestone --ws cpu-bus-diagnostic-sdk-alpha`.
The owner selected ordinary ZIP/BIOS loading for personal RetroArch gaming,
with Last Blade 2 as the new target, then a libfuturo consumer handoff (Playstead
remains longer-term). The installed state switch
started planning v0.3. The user approved all [12 requirements](REQUIREMENTS.md)
on 2026-10-30; they are mapped exactly once below. The user also approved this
roadmap on 2026-10-30. Milestone initialization is complete; numbering continues
after 07. Phase 08 discussion/planning and non-GUI gap execution are complete.
Plan 08-06 execution is complete; Phase 08 remains unaccepted pending its
phase-level gates.

[Archive index](milestones/README.md) · [Current state](STATE.md) · [v0.2 requirements](milestones/v0.2-REQUIREMENTS.md).

## v0.3 — Ordinary ZIP play and libfuturo readiness

**Milestone goal:** A player can install the intended core, load an admitted
ordinary game ZIP and BIOS in RetroArch, play the selected Metal Slug X scene
and Last Blade 2 P1 match route, and use the declared progress policy. A
source-linked provider handoff then enables separately scoped libfuturo work.

**Granularity:** coarse; three complete delivery boundaries. These are goals
and acceptance criteria, not detailed implementation plans. The current
requirements and their acceptance interpretation remain authoritative.

## Phases

- [x] **Phase 08: ZIP and BIOS first play** - Make the selected Metal Slug X ZIP usable in RetroArch with validated BIOS discovery, clear failures, an installable release and first-play instructions. (completed 2026-12-11)
- [ ] **Phase 09: Last Blade 2 and safe progress** - Support both selected archive layouts and a genuine Last Blade 2 profile with P1 match play and fresh-process continuation.
- [ ] **Phase 10: Downloaded player proof and libfuturo handoff** - Prove the complete delivered-artifact player route and supply the core-side consumer contract.

## Phase Details

### Phase 08: ZIP and BIOS first play

**Goal**: A player can install the intended core and use ordinary ZIP/BIOS loading for the accepted Metal Slug X opening scenario, with useful instructions and recoverable errors.
**Depends on**: Archived Phase 07 source-bound delivery and the accepted selected Metal Slug X baseline; no earlier v0.3 phase.
**Requirements**: LOAD-01, LOAD-03, LOAD-04, PLAY-01, DEL-07, DOC-04
**Success Criteria** (what must be TRUE):
  1. A player selects the admitted Metal Slug X ZIP through normal RetroArch Load Content without manual extraction or GNMV conversion; the matching native profile receives validated board/BIOS files from documented deterministic locations, and missing or incompatible firmware is explained.
  2. The ordinary ZIP route preserves the accepted opening scenario's movement, actions, scrolling/composition and representative sound in actual RetroArch.
  3. Malformed/oversized archives, unknown or ambiguous sets, missing dependencies and first runtime faults produce actionable messages; rejected native replacements preserve the loaded machine, and a valid frontend load can follow a failed load without changing existing saved progress or input archives.
  4. Through the separately invoked qualifying shipping step, a player can obtain a source-bound release with the correct platform core and matching core information, identify its release/source relationship and install it without building the SDK.
  5. A player can follow the short current README and linked first-play guide for installation, BIOS placement, supported ZIP loading, controls, SRAM/state distinctions and failure recovery.
**Plans**: All 8 original plans and gap Plans 08-09 through 08-15 have completed execution summaries, including Plan 06 at 2/2 tasks; gap Plan 08-16 (G-08-3) is planned. Phase acceptance and all six Phase 08 requirements remain pending for phase-level gates.
**UI hint**: no

Plans:
**Wave 1**
- [x] 08-01-PLAN.md — Extract the shared bounded host parser while keeping executable import usable.

**Wave 2** *(blocked on Wave 1 completion)*
- [x] 08-02-PLAN.md — Validate aliases, unique normalized identity, continuation and resource bounds.

**Wave 3** *(blocked on Wave 2 completion)*
- [x] 08-03-PLAN.md — Load whole ZIPs through frontend negotiation and deterministic BIOS discovery.

**Wave 4** *(blocked on Wave 3 completion)*
- [x] 08-04-PLAN.md — Deliver actionable failures, safe retry and retained native/progress ownership.

**Wave 5** *(blocked on Wave 4 completion)*
- [x] 08-05-PLAN.md — Install matched core information/build identity and useful first-play guidance.

**Wave 6** *(blocked on Wave 5 completion)*
- [x] 08-06-PLAN.md — Complete the fresh current-source ZIP scene/audio campaign and same-source recovery evidence; retain earlier failures as history.
- [x] 08-07-PLAN.md — Prepare source-bound player artifacts through the existing protected delivery pipeline.

**Wave 7** *(depends on completed 08-07; independent of held 08-06)*
- [x] 08-08-PLAN.md — Close public source/rights, CI/sanitizer and package checks; preserve separate shipping.

**Wave 8** *(after Wave 7; independent work)*
- [x] 08-09-PLAN.md — Wire the production CLI to the owned two-child notification/retry lifecycle; retain completed Tasks 01/02.
- [x] 08-10-PLAN.md — Test interrupted identity and info generation and staging.

**Wave 9** *(after completed Wave 8)*
- [x] 08-11-PLAN.md — Implement isolated prohibition enforcement controls.

**Wave 10** *(blocked on Wave 9)*
- [x] 08-12-PLAN.md — Attach each prohibition to its verified control.

**Wave 11** *(blocked on Wave 10)*
- [x] 08-13-PLAN.md — Register recurring checks and reconcile source and rights inventory.

**Wave 12** *(after completed Wave 11)*
- [x] 08-14-PLAN.md — Stabilize the interrupted-install regression and refresh its rights fingerprint (G-08-1).

**Wave 13** *(blocked on Wave 12)*
- [x] 08-15-PLAN.md — Regenerate current native-save evidence and verify both repairs together (G-08-2).

**Wave 14** *(after completed Wave 13)*
- [x] 08-16-PLAN.md — Refresh the current rights/provenance manifests and prove the verifier-facing gates (G-08-3).

### Phase 09: Last Blade 2 and safe progress

**Goal**: A player can load the selected Last Blade 2 ZIP into its genuine machine profile, play a bounded P1 match route and restore a supported position across a fresh RetroArch process while existing profiles remain usable.
**Depends on**: None. Use the ZIP/BIOS loader already in the repository.
**Requirements**: LOAD-02, PLAY-02, FRONT-04, STATE-05
**Success Criteria** (what must be TRUE):
  1. Both selected Metal Slug X and Last Blade 2 ZIP layouts load without archive renaming or rebuilding, including verified renamed members and unambiguous extra revisions in merged archives; ambiguous or incompatible inputs reject explicitly.
  2. In actual RetroArch, the admitted Last Blade 2 set advances through title/start and character selection into an active match, with P1 movement and attacks, coherent video and representative sound through its genuine profile rather than a relabeled MSX machine.
  3. A Last Blade 2 player saves and restores a supported position in actual RetroArch, including a fresh process, with subsequent guest/video/audio/time behavior matching the declared continuation and SRAM policy.
  4. A host can identify the new board/media/configuration and separate state, replay, save and ABI compatibility; wrong-game or incompatible restoration rejects without mutation, while valid older snapshots remain restorable under the declared SRAM policy.
  5. Existing selected-profile, GNFX and GNMV loading/progress behavior and per-instance isolation remain valid; historical-SRAM and preserve-current-SRAM behavior remain distinct from native receipt ownership and frontend raw SAVE_RAM.
**Plans**: 5/6 plans executed across 5 waves. Plan 09-04's offline docs/validator work, independent review and full public CTest gate are complete. At `1fb03578` on 2026-12-11, the ordered actual re-acquisition passed isolated witness refresh with pin preflight before/after, input compatibility, route and matched audio with strict validators, and the continuation actual plus its strict validator (117.041 s + 2.341 s), exercising the repaired bounded suffix deadline. The policies stage then cleared the sequence-reset `audio-frames` stage but failed after 105.793 s at `continuation-witness`: the `restore-history` importer startup-history native `local-export` with the current SRAM produced no full raw frame at the capture boundary (`capture-boundary-has-full-raw-frame observed=0`; 0 cycles/video/audio/state bytes), so the independent reset-prefix result was missing. The `preserve-current` policy, the policies strict validator and the five final no-launch validators did not run. The exact failure is preserved and the next bounded action needs human authorization: review/repair that startup-history witness or justify a re-run under the unchanged schedule and caps. FRONT-04 and Phase 09 remain incomplete.
Plans:
- [x] 09-06-PLAN.md

**Wave 1**
- [x] 09-01-PLAN.md — Prove one genuine LB2 match route end to end.

**Wave 2** *(blocked on Wave 1 completion)*
- [x] 09-02-PLAN.md — Preserve state compatibility and independent-instance behavior.

**Wave 3** *(complete; offline scope per D9-06)*
- [x] 09-03-PLAN.md — Implement and verify continuation/policy tooling offline; actual FRONT-04 remains open.

**Wave 4** *(complete; OFFLINE ONLY)*
- [x] 09-04-PLAN.md — Offline docs/privacy and source-bound validator implementation, independent review, and full public CTest gate complete (140/140).

**Wave 5** *(depends on 09-04; actual acceptance in progress)*
- [ ] 09-05-PLAN.md — Refresh current-source route/audio and prove actual fresh-process continuation under both SRAM policies.

**Current route:** Complete Phase 08 aggregation and its installed Nyquist, security, review/disposition and fresh-verifier gates. Then freeze/review shared helpers, refresh Phase 09 Task 01, and continue Tasks 02/03 under their existing limits. The retained [Task 01 report](phases/09-last-blade-2-and-safe-progress/09-05-01-INPUT-COMPATIBILITY.md) binds its actual pass; it does not qualify subsequent helper revisions. Bounded frontend tests and owned-PID activation remain authorized for this autonomous run. Keep before/after process-set guards and cleanup; CUA app/path binding and OS permission changes remain outside this route. Phase 10 depends on accepted Phases 08 and 09.
**UI hint**: no

### Phase 10: Downloaded player proof and libfuturo handoff

**Goal**: A maintainer can reproduce the exact release-to-install-to-RetroArch player path, and a libfuturo integrator can consume the working core's source-linked provider handoff with remaining consumer and contract-extension work explicit.
**Depends on**: Phase 08, Phase 09
**Requirements**: DEL-08, HOST-01
**Success Criteria** (what must be TRUE):
  1. A maintainer reproduces release acquisition, download verification, installation and actual RetroArch public-fixture startup, delivered input, audio, progress and orderly exit using the exact delivered artifacts and recorded source/configuration identities.
  2. Separately bound private evidence covers the admitted commercial ZIP/BIOS loading scope on the claimed frontend; public fixture results, dynamic-link metadata and build-tree runs are not substituted for that evidence, and unavailable outcomes remain explicit.
  3. A libfuturo integrator can follow a source-linked handoff for immutable artifact acquisition/layout, admitted content/BIOS, inputs, errors, lifecycle and progress policies; the remaining libfuturo adapter/registration, BIOS and multi-region load extension, input ports, cadence and save-topology work, and paired launch/play/return acceptance are identified as separately scoped consumer work.
**Plans**: TBD
**UI hint**: no

## Ownership and delivery seams

These phases add no owned GUI. Existing RetroArch interactions, actionable
diagnostic copy and player documentation remain in scope; they do not require
a separate visual-design workflow.

Each requirement has one final owner in the phase detail above and the
[traceability table](REQUIREMENTS.md#traceability). Later maintenance of an
earlier capability is a dependency obligation, not a second requirement owner:

- Phase 08 must deliver real selected Metal Slug X ZIP normalization and
  validated BIOS loading, including its needed archive-layout behavior. Phase
  09 owns final acceptance of the requirement covering **both** games' selected
  layouts; this does not defer the first game's working loader to Phase 09.
- Phase 08 owns the installable matched core metadata, useful source-bound
  artifact and initial player documentation. Keep those accurate as Phase 09
  adds Last Blade 2. Phase 10 owns complete delivered-byte route evidence and
  the provider handoff, not the first opportunity to play or obtain a release.
- Phase 08 includes an early qualifying release at its **separately invoked
  shipping boundary** through the existing protected route. Phase completion,
  verification and shipping retain their named workflow pauses; this roadmap
  neither publishes nor automatically starts shipping or another phase.
- Phase 09 extends loading errors, resource bounds and compatibility handling
  coherently to the new profile. Archive/profile recognition, native runtime,
  frontend continuation and delivered-artifact evidence are separate claims;
  none substitutes for another. Refine implementation and exact bounded match
  checkpoints in discussion/planning, without inventing plan counts here.

## Prerequisites and acceptance limits

The selected Last Blade 2 payload integrity is unverified; only candidate
directory metadata and upstream/source evidence have been inspected. No Last
Blade 2 gameplay has occurred. Phase 08's fresh source-bound Plan 08-06 campaign
and same-source recovery pass are recorded in the [summary](phases/08-zip-and-bios-first-play/08-06-SUMMARY.md)
and [live execution notes](phases/08-zip-and-bios-first-play/08-06-02-LIVE-EXECUTION.md).
Plan 08-06 execution is complete, but Phase 08 is not: all six requirements
remain Pending until installed phase-level gates, and DEL-07 remains Pending
for separate publication evidence. Earlier GUIHOLD, timeout and unknown-result
statements below are preserved history and superseded by the explicit resume
and fresh receipt. The selected MSX baseline inputs and pinned firmware roles
remain the accepted private evidence; no new firmware acquisition is needed.


Keep bounded ZIP32 stored/DEFLATE handling, whole-archive frontend handoff,
validated payload identities and explicit refusals. Host-side archive and
filesystem work must leave the deterministic native core independent of I/O
and host time. New profile extents/resource accounting, board/protection
dispatch, CPU/video/audio behavior and serialized capacity need coherent
evidence. Preserve GNFX/GNMV and the current MSX baseline, rejected-import
atomicity, per-instance isolation and existing save/state policies. State,
replay, durable-save and public ABI identifiers remain separate; no relabeling
old snapshots or disabling support to conceal gaps.

Reuse existing CI/release consumers, exact intended-publication source,
current-revision protected checks, rights/notices, complete staged manifests,
isolated downloaded consumers and anonymous published-download verification.
Actual frontend acceptance starts with the existing macOS arm64 environment;
no broad platform claim follows. Commercial inputs, BIOS, payload identities,
personal absolute paths, captures, saves and raw outputs remain private and
outside public CI. Optional brief play feedback does not become recurring
owner UAT. Public v0.2.3 and local source retain different identities.

The scoped [state](STATE.md) records inherited debt and local prerequisites.
Design evidence: [ZIP/profile discovery](../../preparation/2026-10-30-zip-profile-discovery.md),
[delivery/host discovery](../../preparation/2026-10-30-player-delivery-host-discovery.md),
[scope review](../../preparation/2026-10-30-gaming-scope-review.md).

## Progress

**Approved execution order:** 08 → 09 → 10, with named workflow
boundaries preserved. All 15 Phase 08 plan executions are complete, including
Plan 08-06; gap plans 08-09 through 08-15 are complete. Phase 08 remains
incomplete until its installed phase-level gates pass.

| Phase | Milestone | Plans Complete | Status | Completed |
|-------|-----------|----------------|--------|-----------|
| 08. ZIP and BIOS first play | v0.3 | 16/16 | Complete    | 2026-12-11 |
| 09. Last Blade 2 and safe progress | v0.3 | 5/6 | Wave 4 offline acceptance complete (140/140; review clear); at 23d9ad5e continuation and its strict validator pass, SRAM restore-history policies still fail at audio-frames (post-reset row reset=0; preserved); FRONT-04 pending | - |
| 10. Downloaded player proof and libfuturo handoff | v0.3 | 0/TBD | Not started | - |

**Coverage:** 12/12 approved requirements mapped exactly once; no orphans or
duplicates. Requirements and roadmap approval are complete. Phase 08 Plan 06
execution passed; all phase acceptance and delivery gates remain pending.

## Approval and next action

**Current routing (2026-11-11):** continue the authorized autonomous run
through independent Phase 09 Plan 09-05 actual qualification. Refresh the
isolated witness metadata after the final report commit, check immutable pins,
strict-load fresh no-replace manifests, then run compatibility → route → matched
audio → fresh continuation → both SRAM policies and all five raw validators.
All normal runs remain background-only. Phase 08 is ready for its separate
DEL-07 shipping step (`$gsd-ship 08 --ws cpu-bus-diagnostic-sdk-alpha`); do not
publish or generate a new implementation gap plan merely to clear that gate.
The current [goal report](phases/08-zip-and-bios-first-play/08-VERIFICATION.md)
and [STATE](STATE.md) own exact remaining work. Phase 10 remains blocked by its
real delivery/phase prerequisites. No new phase or milestone scope is added.

### Historical Phase 08 routing

The user approved the roadmap on 2026-10-30. Discussion/planning, original
non-GUI execution/review, and gap plans 08-09 through 08-15 are saved. Plans
01–05 and 07–15 have complete summaries; Plan 06 remains partial under GUIHOLD.
No non-GUI gap plan remains. Plan 09's production
two-child recovery service and CLI/report regressions are complete.
Earlier source/rights, frontend, save, sanitizer, package-consumer and
documentation gates remain tied to the revision recorded in [execution
validation](phases/08-zip-and-bios-first-play/08-EXECUTION-VALIDATION.md).
Plan 08-13 registered the new Plan 08-09 Python sources/tests and refreshed
current-source rights evidence; its summary is saved.
The [goal assessment](phases/08-zip-and-bios-first-play/08-VERIFICATION.md)
and [scoped state](STATE.md) own remaining gaps and routing.

The production CLI recovery replan and independent checking are complete:
[planning rationale](phases/08-zip-and-bios-first-play/08-CLI-GAP-PLANNING.md),
[passed review](phases/08-zip-and-bios-first-play/08-CLI-GAP-CHECK.md). No new
plan was added; 08-09 is implemented and summarized, and 08-13 registered its
new tests and current source/rights identity.

The next named command is
`$gsd-verify-work 08 --ws cpu-bus-diagnostic-sdk-alpha`.
It resolves the two repaired machine-observable rows from the current save,
CI-policy and frontend results without asking the user to confirm them.
GUIHOLD remains until explicit user resume; this command does not launch a
frontend or send input/focus. All six Phase 08 requirements stay Pending;
DEL-07 still requires separate qualifying publication and anonymous downloads.
Phase 08 remains incomplete; shipping and Phase 09 do not start here.

## Next milestone outline

Actual libfuturo launch/play/progress/return is the preferred next consumer
deliverable, separately owned and scoped in libfuturo after the core path is
useful. A reproduced personal-gaming or pacing blocker is the competing
priority. The [rolling product roadmap](PRODUCT-ROADMAP.md) owns horizons,
alternatives and promotion triggers; no later milestone is allocated.

## Revisable longer horizon

Expand board/game/BIOS profiles and protection/raster/audio/peripheral coverage from evidence; demonstrate a real shared-host consumer; optimize measured representative workloads. Preserve hardware slowdown, private media boundaries and distinct ABI/state/replay/save identities. Broad compatibility and performance remain unqualified.

## Backlog

### Phase 999.1: Long-term C path for the YM2610 sound dependency (BACKLOG)

**Goal:** Keep C as the user's preferred language for owned runtime code while
retaining the one approved, isolated C++14 `ymfm` sound dependency behind its
private C interface. The user considers C++ compiler support broadly mature,
accepts this isolated best-in-class sound dependency, and does not want C++ to
spread through owned runtime code. Do not port it now: the work could be
substantial. At a future milestone, reconsider a gradual strangler-style C
replacement only if a concrete portability problem appears and evidence
justifies its correctness and maintenance cost.
The original C candidate was not admitted because its shared mutable state,
global callbacks and state coupling made isolated instances and state handling
hard to establish. A future replacement must show that it solves the concrete
portability problem enough to justify re-proving behavior. Preserve the current
private C boundary and do not silently change YMFM-bound save-state meaning.
**Requirements:** Only the YM2610 dependency is in scope. Compare maintained
options and a local C implementation against the actual issue that triggered
reconsideration. Any replacement must cover FM/SSG/ADPCM register and audio
behavior, timing, reset/IRQ behavior, independent instances, error paths,
consumer builds, and compatible state continuation; retain license and source
provenance. Prefer a gradual replacement behind the private C interface when
that provides a safe migration path. Porting remains optional unless the
identified issue cannot be addressed while keeping the dependency isolated.
**Plans:** 0 plans

Plans:
- [ ] TBD (promote with $gsd-review-backlog when ready)
