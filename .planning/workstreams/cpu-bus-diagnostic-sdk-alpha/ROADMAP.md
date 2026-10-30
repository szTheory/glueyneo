# Roadmap: Glueyneo

## Milestones

- ✅ **v0.1 CPU/bus diagnostic SDK alpha** — Phases 01–03, archived 2026-10-25 with explicit identity/debt override; [full roadmap](milestones/v0.1-ROADMAP.md).
- **v0.2 Playable continuation and durable saves** — Phases 04–07; requirements and roadmap approved 2026-10-25; initialization complete.

## v0.2 — Playable continuation and durable saves

## Overview

**APPROVED — 2026-10-25.** The user confirmed all 16 [requirements](REQUIREMENTS.md) and explicitly approved this roadmap. This coarse roadmap first proves complete native playable continuation, then durable MVS backup RAM, then the actual RetroArch consumer, and finally a usable source-bound distributable. Milestone initialization is complete. Phase 04 is complete at source `66004aeb25a28aeb3a572865e7097f24cb4da5fc`: all 11 plans, five requirements, 5/5 goal truths and 31/31 automated UAT checks pass. All four Phase 05 plans have execution summaries and Phase 05 acceptance is recorded. Phase 06 is complete: all five plans / eleven tasks and three FRONT requirements are satisfied by 27/27 goal verification, Nyquist validation, security closure and independent review repairs. Automated [UAT](phases/06-retroarch-continuation-and-save-policies/06-UAT.md) closes 12/12 deliverables on 2026-10-28 with zero required human checks. Phase 07 is complete: all nine plans / eighteen tasks, current 13/13 goal verification and 23/23 effective automated UAT checks pass. Executed repair 07-09 resolves G-07-1/G-07-2; original failed results remain preserved. Protected public v0.2.3 delivery retains its source/artifact identity. Zero required human checks. All four phases and sixteen requirements have historical acceptance. The [v0.2 milestone audit](v0.2-MILESTONE-AUDIT.md) is complete with `gaps_found`: installed freshness gates pass Phase 07 and report Phases 04–06 stale; current coverage is 4/16 versus 16/16 historical acceptance. Integration traces 14/14 seams and 7/7 flows without a broken edge.


**Current continuation — 2026-10-30:** Phase 04 execution resumption is complete
(all 11 plans / 24 tasks; last plan 04-11), with two reproduced in-scope
repairs, clean independent repair review, 29/29 threat closure and fresh
5/5 goal verification. State tests pass 13/13 / 2,619 assertions; current local
private continuation and stable-source sanitizers pass. Current gates pass
Phase 04 (5/16 requirements) and report Phases 05–07 stale; Phase 07 is stale
only for the repaired rights inventory. The earlier audit counts above are
dated evidence, not the current projection. Historical phase/UAT admissions
and immutable v0.2.3 delivery remain source-bound. Next named step:
`$gsd-verify-work 04 --ws cpu-bus-diagnostic-sdk-alpha` for affected automated
UAT reconciliation; after that, resume Phase 05 verification through execute-phase.
No next phase or milestone closeout starts without user continuation.

For archived v0.1, all three phases are complete at their recorded acceptance identities; final executed plan **03-05**. The [closeout](milestones/v0.1-CLOSEOUT.md) records 27/27 requirements, 39 execution-complete plans plus answered checkpoint 01-17, six accepted debt items and the stale Phase 01/02 current-tree projections. This is `override_closeout`, not fresh local-HEAD runtime verification. Public package v0.2.1 remains at its separately tested source.

## Phases

Phase numbering continues after this workstream's Phase 03. Archived sibling First Playable Game Phases 04–07 are separate. These integer phases are milestone work; decimal phases remain available for later urgent insertions.

- [x] **Phase 04: Native playable continuation** - Resume the complete supported machine safely in fresh instances and processes. (completed 2026-10-26)
- [x] **Phase 05: Durable MVS backup RAM** - Reopen guest-consumed saves with nonrewinding ownership and ordered host commits. (completed 2026-10-27)
- [x] **Phase 06: RetroArch continuation and save policies** - Exercise actual frontend state/restart behavior and distinct SRAM policies. (completed 2026-10-27)
- [x] **Phase 07: Usable source-bound SDK delivery** - Nine plans complete, goal 13/13, effective UAT 23/23, zero human checks; v0.2.3 identity retained. (completed 2026-10-29)

## Phase Details

### Phase 04: Native playable continuation

**Goal**: Native integrators can safely resume the existing bounded playable machine with complete deterministic continuation in independently loaded instances and fresh processes.
**Depends on**: Recorded diagnostic and bounded playable source baselines; no earlier v0.2 phase. Archived receipts do not qualify new state behavior.
**Requirements**: STATE-01, STATE-02, STATE-03, STATE-04, EVID-05
**Success Criteria** (what must be TRUE):
  1. An integrator restores a supported completed-call snapshot into a fresh loaded instance with matching independently supplied immutable media; identical future inputs reproduce uninterrupted guest effects, raw video, exact PCM and deterministic time, including nonzero audio/timer/filter phases, clock carry, pending interrupts and future-affecting CPU/board/chip state. Capturing does not advance the guest or emit host output.
  2. A maintainer reproduces that continuation in a fresh process, across distinguishable independent instances and after repeated restores, without surviving host addresses, callbacks, output buffers or hidden process state. Full restoration includes historical guest backup RAM; host persistence ownership never rewinds with it.
  3. An integrator receives bounded actionable rejection for malformed, truncated, oversized, semantically invalid, incompatible or foreign-media snapshots, including nested chip payloads and allocation failures; rejected imports leave subsequent live output, guest state, persistence ownership and retained memory addresses unchanged.
  4. An integrator can distinguish snapshot-format, replay-behavior, durable-save and public-ABI identities. Canonical explicit-byte-order snapshots avoid host struct layout, padding and pointers; incompatible media/profile/configuration/state identities fail before live mutation, and exchange support names only tested build/toolchain/platform combinations.
  5. A maintainer runs automated continuation/isolation/import-safety regressions whose deliberate meaningful state omissions cause observable failures and whose proportionate hostile-input cases reach nested chip state. Rights-audited public fixtures support recurring CI; the existing private MVS scene extends local continuation evidence without publishing its inputs or outputs.

**Plans**: 11/11 plans complete (04-09..04-11 are gap closure for verification gap WR-02)

Plans:
**Wave 1**
- [x] 04-01-PLAN.md — Production diagnostic native continuation tracer, identity and inventory

**Wave 2** *(blocked on Wave 1 completion)*
- [x] 04-02-PLAN.md — Safe canonical Z80 decoder continuation
- [x] 04-03-PLAN.md — Exact YM2610 traversal and wrapper staging

**Wave 3** *(blocked on Wave 2 completion)*
- [x] 04-04-PLAN.md — Complete atomic native playable restoration

**Wave 4** *(blocked on Wave 3 completion)*
- [x] 04-05-PLAN.md — Observable continuation, omission controls and isolation

**Wave 5** *(blocked on Wave 4 completion)*
- [x] 04-06-PLAN.md — Nested hostile import, OOM and bounded minimization

**Wave 6** *(blocked on Wave 5 completion)*
- [x] 04-07-PLAN.md — Fresh processes and bidirectional full-SDK Debug/Release exchange

**Wave 7** *(blocked on Wave 6 completion)*
- [x] 04-08-PLAN.md — Public CI/sanitizers and separate selected private-scene evidence

**Wave 8** *(gap closure; blocked on Wave 7 completion)*
- [x] 04-09-PLAN.md — YM IRQ cross-section relation tracer, WR-03 test-hook guard, ymfm accessor provenance and rights repair

**Wave 9** *(gap closure; blocked on Wave 8 completion)*
- [x] 04-10-PLAN.md — YM timer and busy wrapper/chip relations with persistent negative controls

**Wave 10** *(gap closure; blocked on Wave 9 completion)*
- [x] 04-11-PLAN.md — Relation enforcement map docs, record correction and final verification

### Phase 05: Durable MVS backup RAM

**Goal**: Native hosts retain the modeled MVS backup RAM across fresh processes while preserving explicit save ownership and one ordered authoritative disk history.
**Depends on**: Phase 04
**Requirements**: SAVE-01, SAVE-02, SAVE-03, SAVE-04
**Success Criteria** (what must be TRUE):
  1. An original public guest writes distinct modeled MVS backup-RAM values, a small reference host commits them, and a genuinely fresh process reopens them; subsequent guest execution consumes those values and changes observable output. This proves backup RAM persistence separately from snapshot position restoration and adds no memory-card support or invented private-game save feature.
  2. A native host keeps newer pending data dirty after stale, duplicate, reordered or foreign-instance/load/restore-branch acknowledgments, including write-after-export, old-state-after-new-save and ACK-after-restore/reload cases. Full guest rollback never restores historical host ACK ownership or treats loading state as a disk commit.
  3. A native host can retain backup RAM on reset, recover the prior usable machine and pending ownership after failed import/replacement, and finish saving or explicitly discard pending work before successful replacement, unload or destruction. No lifecycle call silently claims durable completion or performs hidden core filesystem I/O.
  4. A user of the reference host has one ordered writer per authoritative save slot, with pending writes resolved before branch/slot changes. Controlled write, flush, replacement and process-interruption failures preserve the prior committed save or report a detectable incomplete commit, never acknowledge uncommitted bytes, and prevent obsolete allowed writes from landing last. Evidence names exercised stages, OS/filesystem assumptions, recovery and remaining loss windows without a universal power-loss claim.

**Plans**: 4/4 plans complete

Plans:
**Wave 1**
- [x] 05-01-PLAN.md — Production save-only guest/process tracer, immutable original fixture and native contract (Wave 1)

**Wave 2** *(blocked on Wave 1 completion)*
- [x] 05-02-PLAN.md — Native receipts, bounded import rejection and checked lifecycle failure atomicity (Wave 2)

**Wave 3** *(blocked on Wave 2 completion)*
- [x] 05-03-PLAN.md — Ordered host faults, explicit reconciliation and stage-interrupted writer recovery (Wave 3)

**Wave 4** *(blocked on Wave 3 completion)*
- [x] 05-04-PLAN.md — Recurring SDK/CI coverage, measured limits, rights and independent review (Wave 4)

### Phase 06: RetroArch continuation and save policies

**Goal**: Users of the pinned actual RetroArch configuration can resume the bounded playable machine and retain backup RAM with explicit, independently tested frontend SRAM policies.
**Depends on**: Phase 04, Phase 05
**Requirements**: FRONT-01, FRONT-02, FRONT-03
**Success Criteria** (what must be TRUE):
  1. An actual pinned RetroArch user saves and loads the existing bounded playable machine at libretro frame-call boundaries, with subsequent guest effects, raw frames, exact core PCM and deterministic timing matching the native continuation contract. The serialization-size bound stays valid from successful content load through unload, and undersized/boundary buffers behave according to the pinned API.
  2. The frontend retains supported backup RAM across content restart through its conventional loading/autosave/writeback path, including external raw-memory writes. Its retained SAVE_RAM pointer stays valid for the full retention period across successful and rejected state loads; rejection preserves a usable live machine.
  3. A user can exercise full historical-SRAM restoration and the named current-SRAM-preservation setting separately, including relevant load/undo behavior. Evidence identifies which policy permits exact historical continuation, how later frontend disk writes behave, and why the conventional SAVE_RAM interface supplies neither native ACK safety nor strict malformed-save-file/crash-atomic guarantees.
  4. A consumer can distinguish native state payloads from frontend file containers and exact emitted native output from already displayed frames or queued device audio. Actual frontend evidence names its tested configuration; public fixture tests and the existing private MVS scenario remain separate and establish no broader frontend/platform claim.

**Plans**: 5/5 plans complete

Plans:
**Wave 1**
- [x] 06-01-PLAN.md — Direct native GNST and retained SRAM callback contracts

**Wave 2** *(ready after Wave 1 completion)*
- [x] 06-02-PLAN.md — Rejection, OOM, lifetime and isolation at the adapter seam

**Wave 3** *(blocked on Wave 2 completion)*
- [x] 06-03-PLAN.md — Actual frontend save/load with transparent observation and fresh native witness

**Wave 4** *(blocked on Wave 3 completion)*
- [x] 06-04-PLAN.md — Historical/preserve-current SRAM, undo, fresh restart and separate periodic save

**Wave 5** *(blocked on Wave 4 completion)*
- [x] 06-05-PLAN.md — Private continuation, recurring fail-closed verification and source-bound contracts

### Phase 07: Usable source-bound SDK delivery

**Goal**: Integrators can obtain and run a source-bound continuation/persistence SDK through the existing protected delivery workflow, with usable examples and the two selected audit defects repaired.
**Depends on**: Phase 04, Phase 05, Phase 06
**Requirements**: EVID-06, BUILD-05, DOC-03, DEL-06
**Success Criteria** (what must be TRUE):
  1. A maintainer receives the documented evidence-validation error for null and other non-object rows; focused boundary regressions demonstrate the AUD-02 repair while invalid evidence still fails closed.
  2. An integrator installs and links an instrumented static SDK consumer on explicitly supported sanitizer toolchains without manually supplying missing sanitizer-runtime link requirements. Focused AUD-03 package regressions cover final consumer linkage; ordinary packages remain uninstrumented.
  3. An integrator builds and runs native continuation and persistence examples and can inspect supported boundaries, separate compatibility identities/matrix, lifecycle/full-rollback policy, one-writer save-slot ownership and tested host durability/loss-window limits. Examples exercise prior phase capabilities instead of merely compiling unused API calls.
  4. An integrator obtains and consumes the actual intended public-source distributable with current-source static/shared consumer evidence, explicit platform/frontend limits and retained dependency notices, including the approved private-interface ymfm C++ exception. Existing protected release/package gates bind tested source and artifacts; published diagnostic SDK v0.2.1 does not qualify the later local playable tree, and private gameplay history/media/states/captures are not published.

**Plans**: 9/9 plans complete and 18 tasks executed across eight waves. Repair 07-09 passes affected automated checks and focused independent review; named verify-work resolves both original gap IDs. Current goal passes 13/13 and effective UAT 23/23. Protected v0.2.3 delivery is retained.

Plans:
**Wave 1**
- [x] 07-01-PLAN.md — Installed continuation tracer, fresh-process behavioral equality and usable rejection (Wave 1)

**Wave 2** *(blocked on Wave 1 completion)*
- [x] 07-02-PLAN.md — Public persistence guest, sample-owned writer and relocated fresh-reader controls (Wave 2)
- [x] 07-03-PLAN.md — Complete non-object evidence/manifest row guards and exact named cases (Wave 2)

**Wave 3** *(blocked on Wave 2 completion)*
- [x] 07-04-PLAN.md — Conditional static sanitizer usage and real installed C/C++ final consumers (Wave 3)

**Wave 4** *(blocked on Wave 3 completion)*
- [x] 07-05-PLAN.md — Runnable entry guide, separate support matrices and compatibility/ownership contracts (Wave 4)

**Wave 5** *(blocked on Wave 4 completion)*
- [x] 07-06-PLAN.md — Offline archive closure, exact boundary controls and fail-safe routing (Wave 5)

**Wave 6** *(blocked on Wave 5 completion)*
- [x] 07-07-PLAN.md — Complete current rights/source provenance and bounded scanner closure (Wave 6)

**Wave 7** *(blocked on Wave 6 completion)*
- [x] 07-08-PLAN.md — Actual protected public-source/downloaded release qualification inside execute-phase, then verification pause (Wave 7)

**Wave 8 — verified gap closure (2026-10-29)**
- [x] 07-09-PLAN.md — G-07-1/G-07-2: recurring docs contracts, fresh matching save metadata and local verifier rights ancestry. Two tasks, six runtime/harness/metadata files; affected execution checks and focused review pass. No new CI lane or release.

## Evidence and scope boundaries

All success criteria are acceptance requirements, not reported passes. Target **zero required human UAT** for machine-observable criteria in every phase; automate the earliest useful boundary, seam, native/fresh-process, actual frontend and package evidence. Optional brief play is separate from acceptance. No runtime, sanitizer, disk-fault or frontend campaign ran during roadmap creation.

The [direction review](../../preparation/2026-10-25-continuation-persistence-direction.md) and [frontend source review](../../preparation/2026-10-25-continuation-frontend-research.md) inform sequencing; historical shared research and sibling receipts remain provenance. Reuse the C17 core, current pinned chips/private interfaces and small existing verification/release paths. No new serializer/database framework or ymfm rewrite is allocated. Failure to restore complete chip state safely or retain frontend buffer lifetime reopens the decision through the installed workflow rather than weakening the playable-continuation goal.

Requirement ownership is unique; later phases exercise earlier capabilities without owning their requirements again. All 16 approved requirements map exactly once: Phase 04 owns 5, Phase 05 owns 4, Phase 06 owns 3 and Phase 07 owns 4. No approved requirement or acceptance interpretation changes here.

## Progress

**Execution order:** 04 → 05 → 06 → 07, with a user/model pause at each named GSD step and phase boundary. Initialization does not auto-start phase discussion.

| Phase | Milestone | Plans Complete | Status | Completed |
|-------|-----------|----------------|--------|-----------|
| 04. Native playable continuation | v0.2 | 11/11 | Complete    | 2026-10-26 |
| 05. Durable MVS backup RAM | v0.2 | 4/4 | Complete    | 2026-10-27 |
| 06. RetroArch continuation and save policies | v0.2 | 5/5 | Complete    | 2026-10-27 |
| 07. Usable source-bound SDK delivery | v0.2 | 9/9 | Complete    | 2026-10-29 |

**Next step:** `$gsd-execute-phase 04 --ws cpu-bus-diagnostic-sdk-alpha` after user continuation, resuming its verification gates per the installed stale route. The milestone audit is complete with current-verification gaps in Phases 04–06; the progress table above retains their historical admission dates. Phase 07 acceptance is complete after 07-09 and named UAT reconciliation: current goal 13/13, effective UAT 23/23, zero required human checks. Preserve original failures, separately recorded full/targeted regression outcomes and immutable v0.2.3 identities. Do not repeat settled campaigns absent relevant changes or a concrete regression. Apply [standing automated acceptance](../../METHODOLOGY.md#shift-left-verification-and-minimal-human-handoff) and [CI/CD efficiency review](../../METHODOLOGY.md#cicd-efficiency-review) during future steps. Milestone archive and follow-on phase reconciliation have not started.

Phase 04 remains accepted at its recorded native-continuation identity. Phase 05 is accepted by [goal verification](phases/05-durable-mvs-backup-ram/05-VERIFICATION.md) (7/7) and [automated UAT](phases/05-durable-mvs-backup-ram/05-UAT.md) (23/23), with zero required human checks. All four plans, ten tasks, four SAVE requirements and 19 decisions are covered. Validation is Nyquist compliant; all 17 plan threats are closed. The original 105/106 regression and targeted 2/2 manifest repair remain distinct; no new full-suite green claim is made. At Phase 05 acceptance the older release-wide inventory still omitted eleven new source paths; Phase 07 / DEL-06 reconciled current source and rights closure before the v0.2.3 publication.

Do not reopen settled checks without relevant evidence/criteria changes or a regression. Native save ownership and the measured Darwin/APFS process protocol do not qualify actual frontend behavior, other host protocols or physical power loss. Full-history scanning, allocator metadata, compiler frames and RSS retain their recorded limitations.

## Next milestone outline

First Playable Game already completed its separate workstream on 2026-10-24, superseding the old interactive-only outline. Its existing bounded playable machine is an input to v0.2; its archived phases and receipts do not qualify new state behavior. Beyond v0.2, select the next deliverable from measured compatibility, real shared-host consumer needs, and performance evidence. Do not allocate a later milestone during this initialization.

## Revisable longer horizon

Expand board/game/BIOS profiles and protection/raster/audio/peripheral coverage from evidence; demonstrate a real shared-host consumer; optimize measured representative workloads. Preserve hardware slowdown, private media boundaries and distinct ABI/state/replay/save identities. Broad compatibility and performance remain unqualified.
