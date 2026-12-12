# Roadmap: Glueyneo

## Milestones

- ✅ **v0.1 CPU/bus diagnostic SDK alpha** — Phases 01–03, archived 2026-10-25; [full roadmap](milestones/v0.1-ROADMAP.md).
- ✅ **v0.2 Playable continuation and durable saves** — Phases 04–07, 29 plans, archived 2026-10-30; [full roadmap](milestones/v0.2-ROADMAP.md).
- ✅ **v0.3 Ordinary ZIP play and libfuturo readiness** — Phases 08–10, 25 plans, shipped 2026-12-12; [full roadmap](milestones/v0.3-ROADMAP.md) · [requirements](milestones/v0.3-REQUIREMENTS.md) · [audit](milestones/v0.3-MILESTONE-AUDIT.md).
- 🚧 **v0.4 Broad MVS compatibility** — approved scope (five phases A–E); not yet initialized. Run `/gsd-new-milestone` to plan it.

## Phases

<details>
<summary>✅ v0.3 Ordinary ZIP play and libfuturo readiness (Phases 08–10) — SHIPPED 2026-12-12</summary>

- [x] Phase 08: ZIP and BIOS first play (16/16 plans) — completed 2026-12-11
- [x] Phase 09: Last Blade 2 and safe progress (6/6 plans) — completed 2026-12-12
- [x] Phase 10: Downloaded player proof and libfuturo handoff (3/3 plans) — completed 2026-12-12

All 12 requirements are Complete; the milestone audit is `tech_debt` with no blocking gaps. See the archived roadmap and audit for full phase detail, evidence identities and declared limits.

</details>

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
