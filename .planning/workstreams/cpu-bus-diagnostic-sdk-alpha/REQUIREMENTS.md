# Requirements: Glueyneo

**Planning milestone:** v0.2 — Playable continuation and durable saves
**Defined:** 2026-10-25
**Status:** All 16 requirements are satisfied by recorded execution, source-bound delivery and reconciled automated UAT (23/23 effective checks; two historical failures resolved by 07-09). Zero required human checks. The canonical phase-goal report owns its verdict and must pass the installed completion gate before transition; criterion text and ownership are unchanged.
**Core Value:** Trustworthy Neo Geo emulation that other software can embed easily.

## Scope and provenance

The user selected continuation/persistence with AUD-02/03 repairs, then the
existing bounded playable machine through both native and RetroArch consumers.
The user requested independent upstream review and directed us to follow its
synthesized recommendations. The [direction review](../../preparation/2026-10-25-continuation-persistence-direction.md)
and [pinned frontend research](../../preparation/2026-10-25-continuation-frontend-research.md)
record alternatives, primary sources, uncertainty and reopening conditions.
They guide requirements without prescribing downstream APIs, encodings or plans.

In this template, **v1 Requirements** means the current scoped deliverable,
planning v0.2, not a stable 1.0 API. Planning v0.2 is distinct from the published
SDK v0.2.1 package. Public package numbering is decided by the release workflow.
[Archived v0.1 requirements](milestones/v0.1-REQUIREMENTS.md) retain their recorded
acceptance identities. The deferred STATE-01 and SAVE-01 IDs are promoted and
refined here; other category numbering continues without recycling IDs.

The supported denominator is the existing diagnostic and original public
fixture paths plus the already bounded selected-MVS playable scenario, as
explicitly listed by downstream compatibility evidence. This adds no new game,
BIOS, board or memory-card support. Snapshot import requires independently
supplied matching immutable media; it does not redistribute that media.

## v1 Requirements

### Native playable continuation

- [x] **STATE-01**: A native integrator can restore a supported-boundary snapshot into a fresh loaded instance and obtain the same subsequent guest effects, video, PCM and deterministic timing as uninterrupted execution for identical future inputs.
- [x] **STATE-02**: A maintainer can reproduce supported continuation in a fresh process and across distinguishable independent instances, without relying on surviving host pointers, callbacks or hidden process state.
- [x] **STATE-03**: A native integrator receives bounded, actionable rejection of malformed, truncated, oversized or semantically invalid snapshot data without changing the live machine's subsequent continuation or persistence ownership.
- [x] **STATE-04**: An integrator can identify snapshot-format, replay-behavior, durable-save and public-ABI compatibility separately, and incompatible media/profile/configuration or state identities are rejected before live-state mutation.

### Durable MVS backup RAM

- [x] **SAVE-01**: A user can reopen supported MVS backup RAM in a fresh process and a guest demonstrably consumes prior guest writes; this claim is separate from restoring a game position with a snapshot.
- [x] **SAVE-02**: A native host can distinguish current dirty data from stale, duplicate, reordered or foreign-instance/load/restore-branch acknowledgments, so old work cannot mark newer pending data clean.
- [x] **SAVE-03**: A native host has explicit save ownership across reset, failed import/replacement, successful replacement, unload and destruction; reset retains backup RAM and no lifecycle call silently claims a disk commit.
- [x] **SAVE-04**: A user of a small reference host persistence path gets ordered commits to one authoritative save slot; tested write/flush/replacement failures and process interruptions preserve the prior committed save or report a detectable incomplete commit, and never acknowledge uncommitted data as durable.

### RetroArch consumer

- [x] **FRONT-01**: A user of the pinned actual RetroArch configuration can save and restore the existing bounded playable machine through libretro serialization, with continuation and buffer-size behavior matching the supported native contract.
- [x] **FRONT-02**: A user of that frontend can retain supported backup RAM across content restart, while the exposed save-memory buffer remains valid for the frontend's retention period across successful and rejected state loads.
- [x] **FRONT-03**: A frontend user can identify and exercise full historical-SRAM restoration and the frontend's explicit current-SRAM-preservation setting as distinct policies, with exact-continuation and disk-write guarantees stated separately.

### Evidence and bounded repairs

- [x] **EVID-05**: A maintainer can run automated continuation, isolation and import-safety regressions whose negative controls detect meaningful omitted state and whose hostile-input coverage reaches nested chip payloads.
- [x] **EVID-06**: A maintainer gets the documented evidence-validation error for null and other non-object rows, covered by boundary regressions, while invalid evidence continues to fail closed (AUD-02).
- [x] **BUILD-05**: An integrator can install and link an instrumented static SDK consumer on explicitly supported sanitizer toolchains without manually repairing missing sanitizer-runtime link requirements; ordinary packages remain uninstrumented (AUD-03).

### Usable and traceable delivery

- [x] **DOC-03**: An integrator can build and run native continuation and persistence examples and inspect the supported boundaries, lifecycle/rollback policy, compatibility matrix, save-slot ownership and tested host durability/loss-window limits.
- [x] **DEL-06**: An integrator can obtain and consume a source-bound distributable containing the new capabilities through the existing protected release/package workflow, with current-source static/shared consumer evidence and explicit platform/frontend support limits.

## Acceptance interpretation

- STATE-01 includes future-affecting CPU, board, video, Z80, YM2610, timer,
  calendar, clock-carry and PCM conversion state, wherever the supported path
  uses them. It excludes serialized host addresses, active output buffers and
  frontend device queues. Capture is at supported completed-call boundaries,
  without advancing the guest merely to serialize. Field inventories and the
  exact safe boundaries belong to phase discussion/design.
- STATE-04 requires a canonical encoding with explicit byte order independent
  of host struct layout, padding and pointer values. Native exchange claims
  name the build/toolchain/platform combinations actually tested; canonical
  encoding alone does not establish cross-build or cross-platform support.
- Full snapshot restoration intentionally restores historical guest backup RAM.
  SAVE-02 ownership/ACK lineage remains outside guest snapshots. State loading
  itself does no filesystem work; subsequent host publication of restored
  bytes is an explicit documented policy. Native hosts order writes and resolve
  pending work before changing save branch/slot. A rejected stale ACK alone
  cannot undo an obsolete disk write that was already allowed to commit.
- SAVE-04 can use a synchronous reference consumer. It does not require a
  general asynchronous writer framework, multiple concurrent authoritative
  writers, cross-process merging, or a database. Its crash claims name the
  exercised commit stages, OS/filesystem and recovery behavior; process
  interruption is not a universal power-loss proof. Core code remains free of
  filesystem, wall-clock, device and network dependencies.
- FRONT-01 uses a serialization-size bound valid from successful content load
  through unload. FRONT-02 respects the frontend's retained raw pointer and
  external writes, not just guest write hooks. FRONT-03 must not attribute the
  native ACK protocol to RetroArch's conventional SAVE_RAM interface or claim
  exact historical continuation when a frontend deliberately preserves current
  SRAM. Native payloads and frontend file containers remain distinct.
- Native output comparisons and original guest effects establish continuation
  of this emulator, not independent hardware accuracy. Include nontrivial
  audio/timer/filter/interrupt phases, repeated restoration, malformed state,
  allocation failure, old-state-after-new-save and stale-ACK cases. A
  serialize/deserialize byte roundtrip alone is insufficient. Seek zero
  required human UAT for machine-observable criteria; optional brief play is
  distinct from acceptance evidence.
- Use rights-audited original public fixtures for recurring CI. Extend
  continuation evidence locally to the existing selected private MVS scene;
  do not require it to demonstrate an invented save-game feature or publish
  proprietary states/captures. Existing media/audio/gameplay evidence is an
  input baseline, not proof of new snapshot or persistence behavior.
- DEL-06 qualifies the actual intended public source/package, including the
  already approved narrow private-interface ymfm C++ exception and notices.
  Public SDK v0.2.1 and the later local playable tree are different identities.
  Reuse release gates rather than constructing a new release system; no private
  history push or broad new platform qualification is implied.

## v2 Requirements

Deferred beyond this milestone; current-source evidence will select the next
deliverable rather than assigning it phases here.

- **HW-01**: Expand banking/protection/raster/audio/peripheral families from minimal public regressions and explicitly qualified hardware evidence, preserving original slowdown.
- **INTEG-01**: Demonstrate a real Playstead/shared-host consumer, with its process/FFI, save-directory, flush, loss-window and graceful-stop contract qualified in that host's separately authorized scope.
- **PERF-01**: Optimize representative measured workloads with behavior-equivalence evidence and controlled-host budgets before adding architecture-specific acceleration; retain the dormant host-contention seed for a matching milestone.

The earlier interactive PLAY/HOST outline was completed in the separate First
Playable Game workstream; do not recreate it as pending v0.2 requirements.
AUD-01/04 remain deferred as recorded in the [closeout](milestones/v0.1-CLOSEOUT.md#debt-disposition);
AUD-05 is reconciled metadata and AUD-06 remains the historical identity
override, not a repair obligation or fresh-HEAD qualification.

## Out of Scope

| Feature | Reason |
|---------|--------|
| New games/BIOS/board profiles, broad AES support or Neo Geo memory cards | This milestone qualifies restoration/persistence of existing modeled behavior. |
| Capture during active native execution or a host callback | Completed-call snapshots still retain any in-progress secondary-chip microstate; arbitrary capture during execution is outside consumer needs. |
| Rewind, run-ahead, rollback netplay, user replay recording/file ecosystem | State foundations do not qualify these separate features; replay identity here describes continuation semantics. |
| Permanent cross-version ABI/state compatibility or general migration tooling | Admit only explicitly tested compatibility combinations; no accidental blanket promise. |
| New serializer/compression/database dependencies, generic state framework, C rewrite of ymfm | No demonstrated benefit justifies the extra scope or dependency tree. |
| Cloud sync, multi-writer save conflict resolution, distributed persistence | One authoritative host writer per save slot bounds correctness and cost. |
| Guaranteed preservation of newer disk saves under every frontend setting | Intentional guest rollback, frontend policy and host commit guarantees differ. |
| All-device power-loss durability or external emulator save-file interoperability | Requires independent platform/format evidence beyond fresh-process reopening. |
| GUI/shared-host application, native core filesystem/device/network ownership | Existing host/core boundaries remain in force. |
| New performance, original-silicon fidelity or broad platform claims | Require representative measurements and their own tested denominator. |
| Commercial media, game-derived snapshots or private captures in Git/public CI/releases | No established redistribution right; local evidence remains private. |
| Rebuilding frozen evidence or reopening accepted historical source overrides | Preserve failures and recorded identities; repair only the two selected live defects. |

## Traceability

Requirements and roadmap confirmed; all 16 requirements map exactly
once to approved phases. Phase 04 completed all 11 plans and accepted
STATE-01..04/EVID-05 through 5/5 goal verification and 31/31 automated UAT;
Phase 05 satisfies four SAVE requirements and Phase 06 satisfies three FRONT requirements. All four Phase 07 requirements have execution evidence, including executed repair 07-09. Named verify-work has reconciled both existing gap IDs against executed 07-09 and fresh affected checks; the installed goal-verification owner supplies the current verdict before phase transition. Numbering
continues after archived Phase 03 within this workstream; carry
`--ws cpu-bus-diagnostic-sdk-alpha` through all downstream commands.

| Requirement | Phase | Status |
|-------------|-------|--------|
| STATE-01 | Phase 04 | Complete |
| STATE-02 | Phase 04 | Complete |
| STATE-03 | Phase 04 | Complete |
| STATE-04 | Phase 04 | Complete |
| SAVE-01 | Phase 05 | Complete |
| SAVE-02 | Phase 05 | Complete |
| SAVE-03 | Phase 05 | Complete |
| SAVE-04 | Phase 05 | Complete |
| FRONT-01 | Phase 06 | Complete |
| FRONT-02 | Phase 06 | Complete |
| FRONT-03 | Phase 06 | Complete |
| EVID-05 | Phase 04 | Complete |
| EVID-06 | Phase 07 | Complete |
| BUILD-05 | Phase 07 | Complete |
| DOC-03 | Phase 07 | Complete; G-07-1 resolved by 07-09 and fresh automated checks |
| DEL-06 | Phase 07 | Complete; immutable delivery retained; G-07-2 resolved by 07-09 |

**Coverage:**
- v1 requirements: 16 total
- Mapped to phases: 16
- Unmapped: 0
- Duplicate owners: 0

---
*Requirements defined: 2026-10-25*
Current reconciliation (2026-10-30): The [milestone audit](v0.2-MILESTONE-AUDIT.md)
returns `tech_debt`: all 16 requirements and four current phase-goal/UAT gates
pass; independent integration traces all 14 connections and seven flows with
no blocker. Six absent SUMMARY completion claims were manually checked against
current goal/UAT evidence; original dated fields and the 07-01 YAML parser
failure remain preserved as nonblocking metadata debt. All four named UAT
reconciliations are complete with zero required human checks. The saved full
regression is 119/119; this audit checked saved source/log integrity and ran no
emulator campaign. Original failed results remain visible.

The immutable public v0.2.3 delivery remains bound to
`d030ad1125610fb80ed829bdb3157e589289b53b`; local repairs did not republish it.
No requirement wording, acceptance interpretation, phase ownership, release
identity or milestone closure changed. Next is
`$gsd-complete-milestone v0.2 --ws cpu-bus-diagnostic-sdk-alpha` for separate
debt disposition and archival.

*Last updated: 2026-10-30 after the v0.2 milestone audit.*
