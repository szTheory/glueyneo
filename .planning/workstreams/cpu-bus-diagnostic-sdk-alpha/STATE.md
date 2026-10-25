---
gsd_state_version: "1.0"
milestone: v0.2
milestone_name: Playable continuation and durable saves
status: planning
last_updated: "2026-10-25T21:13:13Z"
last_activity: 2026-10-25
progress:
  total_phases: 4
  completed_phases: 0
  total_plans: 0
  completed_plans: 0
  percent: 0
---

# Project State

## Project Reference

See: .planning/PROJECT.md (updated 2026-10-25)

**Core value:** Trustworthy Neo Geo emulation that other software can embed easily.
**Current focus:** v0.2 — Playable continuation and durable saves; all 16 requirements and the four-phase roadmap approved. Initialization complete; Phase 04 discussion is next.
**Last completed milestone:** v0.1 — CPU/bus diagnostic SDK alpha, `override_closeout`.

## Current Position

Phase: 04 (Native playable continuation), first of 4 v0.2 phases; not started
Plan: None created; 0 implementation plans executed
Status: Ready to plan
Last activity: 2026-10-25 — User approved the roadmap; milestone initialization complete with 16/16 requirements mapped to Phases 04–07. Pause before Phase 04 discussion.

Progress: [░░░░░░░░░░] 0% — 0/4 v0.2 phases complete

## Performance Metrics

- v0.2 plans completed: 0; execution time and average duration: not applicable.
- Phases 04–07: 0 plans created, counts TBD; no execution trend yet.
- v0.1 historical accounting remains in [MILESTONES.md](MILESTONES.md): 39 execution-complete plans plus answered checkpoint 01-17; final executed plan 03-05.

## Accumulated Context

### Decisions

Decisions and source identities are in [PROJECT.md](../../PROJECT.md) and [closeout](milestones/v0.1-CLOSEOUT.md). Resolved v0.1 execution blockers are historical; no owner/account wait or required human UAT remains for that archived scope. Candidate receipt remains `unqualified`; original-silicon saved PC remains unknown. Current local HEAD is not qualified by the old Phase 01/02 reports.

The user selected native and RetroArch continuation for the existing bounded playable machine, durable MVS backup RAM, and AUD-02/03 repairs. On 2026-10-25 the user requested independent upstream research and directed us to follow synthesized recommendations. The [direction review](../../preparation/2026-10-25-continuation-persistence-direction.md) and [frontend primary-source review](../../preparation/2026-10-25-continuation-frontend-research.md) record that research, alternatives and limits. Full-state loads rewind guest backup RAM; host persistence ownership never rewinds. Native ACK safety and frontend SAVE_RAM policy need separate evidence. No new runtime or durability claim is qualified.

Planning v0.2 is distinct from public package v0.2.1. The user explicitly confirmed all 16 requirements on 2026-10-25 (requirements commit `ac83a74c`) and then approved the four-phase roadmap; requirement text and acceptance interpretation are unchanged. Phases 04–07 continue this workstream after Phase 03, independently of sibling archived numbering. Phase 04 owns native continuation/safety, Phase 05 durable backup RAM, Phase 06 actual RetroArch policies, and Phase 07 usable source-bound delivery with bounded AUD-02/03 repairs. No phase plan or implementation exists for v0.2. The shared PROJECT.md/config and frozen v0.1 archive remain outside this roadmap edit. Skip duplicate generic ecosystem research; use the two dated source reviews and retain historical shared research unchanged.

Machine-observable acceptance targets zero required human UAT in all phases; no v0.2 machine claim has passing evidence yet. Require complete nonzero audio/timer/filter state, fresh-process/isolation and nested hostile-input/atomic rejection evidence. Guest SRAM rolls back in full snapshots; native ACK ownership does not. Ordered host disk commits and retained frontend SAVE_RAM pointers need their own evidence; frontend preserve-current-SRAM policy and device queues cannot inherit exact native continuation guarantees.

### Pending Todos

No active execution todo. AUD-02/03 are mapped to Phase 07 via EVID-06/BUILD-05 and remain unrepaired. The other accepted audit dispositions remain historical/deferred below.

### Blockers/Concerns

- The released unsigned SDK is v0.2.1 at `fdc241e0f554d61c7a270cad141fd51c2aa2b334`; the local v0.1 planning tag and later private gameplay/audio tree are distinct identities.
- Do not force stale fingerprints green, replay the finite silicon search or relabel historical failures as passes.
- Live fork execution remains deferred/unverified under PROJECT-D-50; installation-wide App grants and actual expiry remain unmeasured. Public state/persistence, broad compatibility and gameplay performance remain unqualified.
- Complete chip restoration, safe nested import and stable frontend buffer lifetime remain implementation risks, not measured failures. Existing MVS backup RAM does not add memory cards; public fixture/private scenario evidence must stay separate. Reconcile old PR #2 against intended public source during shipping rather than carrying private history forward.

## Deferred Items

User accepted all six milestone-audit dispositions on 2026-10-25; original findings are preserved. Zero scanner acknowledgment markers were needed. [Detailed dispositions](milestones/v0.1-CLOSEOUT.md#debt-disposition).

| Category | Item | Status | Deferred At | Milestone |
|----------|------|--------|-------------|-----------|
| milestone_audit | AUD-01 frozen trace prose | Deferred; existing correction retained | 2026-10-25 | v0.1 |
| milestone_audit | AUD-02 null evidence rows | Phase 07 / EVID-06; unrepaired | 2026-10-25 | v0.1 |
| milestone_audit | AUD-03 sanitizer static-package linkage | Phase 07 / BUILD-05; unrepaired | 2026-10-25 | v0.1 |
| milestone_audit | AUD-04 runner labels | Deferred future receipt improvement | 2026-10-25 | v0.1 |
| milestone_audit | AUD-05 summary metadata | Reconciled; historical omission retained | 2026-10-25 | v0.1 |
| milestone_audit | AUD-06 stale phase/source identities | Explicit archival override | 2026-10-25 | v0.1 |

## Session Continuity

Last session: 2026-10-25
Stopped at: v0.2 milestone initialization complete after requirements and roadmap approval; coverage 16/16; pause before Phase 04 discussion.
Resume file: None

## Operator Next Steps

`$gsd-discuss-phase 04 --ws cpu-bus-diagnostic-sdk-alpha`

The initialization step is complete. Pause here for user direction/model selection; do not start discussion automatically. Phase 04 is incomplete and has no plan. No discuss/plan/execute step has started. Do not rerun the milestone switch or reopen the v0.1 archive.
