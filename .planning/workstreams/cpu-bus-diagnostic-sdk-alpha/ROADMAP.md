# Roadmap: Glueyneo

## Milestones

- ✅ **v0.1 CPU/bus diagnostic SDK alpha** — Phases 01–03, archived 2026-10-25; [full roadmap](milestones/v0.1-ROADMAP.md).
- ✅ **v0.2 Playable continuation and durable saves** — Phases 04–07, 29 plans, archived 2026-10-30; [full roadmap](milestones/v0.2-ROADMAP.md).
- ✅ **v0.3 Ordinary ZIP play and libfuturo readiness** — Phases 08–10, 25 plans, shipped 2026-12-12; [full roadmap](milestones/v0.3-ROADMAP.md) · [requirements](milestones/v0.3-REQUIREMENTS.md) · [audit](milestones/v0.3-MILESTONE-AUDIT.md).
- 🚧 **v0.4 Broad MVS compatibility** — Phases 11–15 approved 2026-12-12; in progress.

## Phases

<details>
<summary>✅ v0.3 Ordinary ZIP play and libfuturo readiness (Phases 08–10) — SHIPPED 2026-12-12</summary>

- [x] Phase 08: ZIP and BIOS first play (16/16 plans) — completed 2026-12-11
- [x] Phase 09: Last Blade 2 and safe progress (6/6 plans) — completed 2026-12-12
- [x] Phase 10: Downloaded player proof and libfuturo handoff (3/3 plans) — completed 2026-12-12

All 12 requirements are Complete; the milestone audit is `tech_debt` with no blocking gaps. See the archived roadmap and audit for full phase detail, evidence identities and declared limits.

</details>

## v0.4 — Broad MVS compatibility

**Milestone goal:** Broaden ordinary MVS compatibility beyond the accepted MSX/LB2 controls by admitting and proving additional ordinary sets (Last Resort, Neo Bomberman, The Last Blade) through the generic variable-size media profile, while retaining MSX/LB2 as regression controls and shipping an official v0.4 release.

**Depends on:** accepted v0.3 Phases 08–10.

### Phase 11: Generic MVS media admission and verified manifests

- [ ] Admit variable-size program/sample/sprite roles within board capacities with exact BIOS/fixed/audio/zoom roles.
- [ ] Verify manifests for Last Resort, Neo Bomberman and The Last Blade; reject ambiguity/conflicts without mutation.
- [ ] Keep the selected MSX and LB2 profiles accepted.

**Plans:** 1/1 plans complete

Plans:
- [x] 11-01-PLAN.md — Verify and complete generic MVS media admission and verified manifests

### Phase 12: Last Resort playable route

- [ ] Actual RetroArch bounded boot/attract/start route to a controllable first playable state with video and representative sound.

**Plans:** 3/3 plans complete

Plans:
**Wave 1**
- [x] 12-01-PLAN.md — Implement CMP.W/L An,Dn and prove the native route advances past PC 0x9D42

**Wave 2** *(blocked on Wave 1 completion)*
- [x] 12-02-PLAN.md — Fix the replay harness, rebuild the observation core, and add the bounded Last Resort driver

**Wave 3** *(blocked on Wave 2 completion)*
- [x] 12-03-PLAN.md — Gated actual RetroArch route with video/audio evidence and deterministic replay

### Phase 13: Neo Bomberman playable route

- [ ] Actual RetroArch bounded boot/attract/start route to a controllable first playable state with video and representative sound.

**Plans:** 4/4 plans complete

Plans:
**Wave 1**
- [x] 13-01-PLAN.md — Implement ORI.L #imm,Dn and clear the measured Neo Bomberman first fault

**Wave 2** *(blocked on Wave 1 completion)*
- [x] 13-02-PLAN.md — Add the bounded Neo Bomberman driver, CTest registration, HEAD Release rebuilds and short replay

**Wave 3** *(blocked on Wave 2 completion)*
- [x] 13-03-PLAN.md — Full 1801-mask deterministic replay, replay-fault ledger parser and rights cascade

**Wave 4** *(blocked on Wave 3 completion)*
- [x] 13-04-PLAN.md — Gated actual RetroArch route with video/audio evidence and deterministic replay

### Phase 14: CPU and board coverage for the new titles

- [ ] Implement and regression-test the owned CPU/board behavior the new titles require, including the recorded `MOVEA.W`/`SUBA.L` coverage and first-fault sites.

**Plans:** 4/4 plans complete

Plans:
**Wave 1**
- [x] 14-01-PLAN.md — Admit `MOVE.W (d8,PC,Xn),(xxx).L`, add the Last Blade driver, and seed the first-fault ledger

**Wave 2** *(blocked on Wave 1 completion)*
- [x] 14-02-PLAN.md — Bounded discovery loop with fixed-or-deferred ledger closure

**Wave 3** *(blocked on Wave 2 completion)*
- [x] 14-03-PLAN.md — Final all-title native coverage receipts and path-free summary

**Wave 4** *(blocked on Wave 3 completion)*
- [x] 14-04-PLAN.md — Regression, inventory and rights cascade with private-evidence cleanup

### Phase 15: Regression controls and official v0.4 release

**Goal:** Re-prove the accepted MSX/LB2 routes, state/continuation contracts and per-instance isolation as regression controls, then publish the official v0.4 release from tested source with exact delivered artifacts, anonymous-download verification and the delivered-byte public route.

- [ ] Re-prove MSX/LB2 routes, state/continuation and isolation as regression controls.
- [ ] Publish the official v0.4 release from tested source with exact delivered artifacts, anonymous-download verification and the delivered-byte public route.

**Plans:** 3/5 plans executed

Plans:
**Wave 1**
- [x] 15-01-PLAN.md — Merge main, update the official-release boundary docs and rights identities, and add the `Release-As: 0.4.0` commit

**Wave 2** *(blocked on Wave 1 completion)*
- [x] 15-02-PLAN.md — Build frozen-HEAD controls, allocate fresh manifests, and re-prove the MSX route and state/continuation

**Wave 3** *(blocked on Wave 2 completion)*
- [x] 15-03-PLAN.md — Re-prove LB2 route/audio/continuation/policies and per-instance isolation

**Wave 4** *(blocked on Wave 3 completion)*
- [ ] 15-04-PLAN.md — Protected PR, full CI at the tested head, no-bypass merge and the milestone-merge no-op

**Wave 5** *(blocked on Wave 4 completion)*
- [ ] 15-05-PLAN.md — Merge the 0.4.0 release PR, stage, verify, publish and anonymously verify the delivered bytes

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
