---
gsd_state_version: "1.0"
milestone: v0.2
milestone_name: Playable continuation and durable saves
current_phase: 04
current_phase_name: Native playable continuation
status: executing
stopped_at: Completed 04-04-PLAN.md
last_updated: "2026-10-26T01:01:32.242Z"
last_activity: 2026-10-25
last_activity_desc: Phase 04 execution started
state_head: b9b863e972212677886df68be150616c4815ddb7
progress:
  total_phases: 4
  completed_phases: 0
  total_plans: 8
  completed_plans: 4
  percent: 0
---

# Project State

## Project Reference

See: .planning/PROJECT.md (updated 2026-10-25)

**Core value:** Trustworthy Neo Geo emulation that other software can embed easily.
**Current focus:** Phase 04 — Native playable continuation
**Last completed milestone:** v0.1 — CPU/bus diagnostic SDK alpha, `override_closeout`.

## Current Position

Phase: 04 (Native playable continuation) — EXECUTING
Plan: 5 of 8
Status: Ready to execute
Last activity: 2026-10-26 — Completed Phase 04 Plan 04

Progress: [░░░░░░░░░░] 0% — 0/4 v0.2 phases complete

## Performance Metrics

- v0.2 plans completed: 0; execution time and average duration: not applicable.
- Phase 04: 8 plans / 17 tasks / 7 waves; later phase plan counts remain TBD. No execution trend yet.
- v0.1 historical accounting remains in [MILESTONES.md](MILESTONES.md): 39 execution-complete plans plus answered checkpoint 01-17; final executed plan 03-05.

**Per-Plan Metrics:**

| Plan | Duration | Tasks | Files |
|------|----------|-------|-------|
| Phase 04 P01 | 32min | 3 tasks | 14 files |
| Phase 04 P02 | 18m03s | 2 tasks | 8 files |
| Phase 04 P03 | 37m32s | 2 tasks | 18 files |
| Phase 04 P04 | 36m | 2 tasks | 8 files |

## Accumulated Context

### Decisions

Decisions and source identities are in [PROJECT.md](../../PROJECT.md) and [closeout](milestones/v0.1-CLOSEOUT.md). Resolved v0.1 execution blockers are historical; no owner/account wait or required human UAT remains for that archived scope. Candidate receipt remains `unqualified`; original-silicon saved PC remains unknown. Current local HEAD is not qualified by the old Phase 01/02 reports.

The user selected native and RetroArch continuation for the existing bounded playable machine, durable MVS backup RAM, and AUD-02/03 repairs. On 2026-10-25 the user requested independent upstream research and directed us to follow synthesized recommendations. The [direction review](../../preparation/2026-10-25-continuation-persistence-direction.md) and [frontend primary-source review](../../preparation/2026-10-25-continuation-frontend-research.md) record that research, alternatives and limits. Full-state loads rewind guest backup RAM; host persistence ownership never rewinds. Native ACK safety and frontend SAVE_RAM policy need separate evidence. No new runtime or durability claim is qualified.

Planning v0.2 is distinct from public package v0.2.1. The user explicitly confirmed all 16 requirements on 2026-10-25 (requirements commit `ac83a74c`) and then approved the four-phase roadmap; requirement text and acceptance interpretation are unchanged. Phases 04–07 continue this workstream after Phase 03, independently of sibling archived numbering. Phase 04 owns native continuation/safety, Phase 05 durable backup RAM, Phase 06 actual RetroArch policies, and Phase 07 usable source-bound delivery with bounded AUD-02/03 repairs. Phase 04 has eight checked plans; plans 04-01 through 04-04 have executed, while all five Phase 04 requirements remain pending until the phase goal is verified. The shared PROJECT.md/config and frozen v0.1 archive remain outside this planning edit. Use the dated source reviews and current Phase 04 research; retain historical shared research unchanged.

Machine-observable acceptance targets zero required human UAT in all phases. Plan-level automated evidence now covers the bounded native diagnostic and MVS state slices; no complete v0.2 phase-level machine claim is qualified yet. Phase verification still requires complete nonzero audio/timer/filter state, fresh-process/isolation, and nested hostile-input/atomic rejection evidence. Guest SRAM rolls back in full snapshots; native ACK ownership does not. Ordered host disk commits and retained frontend SAVE_RAM pointers need their own evidence; frontend preserve-current-SRAM policy and device queues cannot inherit exact native continuation guarantees.
- [Phase 04]: Native continuation discussion complete; follow P04-C-01-20 in phases/04-native-playable-continuation/04-CONTEXT.md: healthy raw/frame capture including STOP, caller buffers, independent compatibility identities, bounded nested validation and atomic retained-memory commit. No runtime qualification yet.
- [Phase 04 planning baseline, superseded by plan 04-04]: Diagnostic v1 began with only diagnostic CPU and mapped RAM. Plan 04-04 integrates bounded MVS MSX state; the current schema, implementation limits, and outstanding qualification are described in the native-state contract.
- [Phase 04]: Media, format, replay, ABI, profile, and configuration identities have independent meanings; durable-save identity remains unsupported.
- [Phase 04]: State application preserves destination host bindings and clears only observation history whose observer contract permits it.
- [Phase 04]: The pinned Z80 step labels are contiguous 0..1708; reject out-of-domain steps and source-derived cross-field violations.
- [Phase 04]: Keep callbacks and userdata out of canonical bytes; rebind only a healthy destination before allocation-free apply.
- [Phase 04]: Compile allocation failpoint hooks only into z80_admission_test with caller-owned per-invocation counters.
- [Phase 04]: Keep floooh/chips z80.h unchanged at its pinned revision and verify the digest with generated-step inventory.
- [Phase 04 planning baseline, superseded by plan 04-04]: Keep GYM1 v1 as a private checked YM continuation seam; plan 04-04 integrates it with MVS board state into the bounded native profile.
- [Phase 04]: Persist held YM2610 FM output and SSG resampler output/phase because both affect subsequent samples.
- [Phase 04]: Keep YMFM allocation fault injection test-only and fail the C boundary without crossing C++ exceptions.
- [Phase 04]: MVS continuation uses a five-section profile schema and hashes effective media by canonical role, normalized extent, and transformed bytes.
- [Phase 04]: Restore stages chip state and destination callback rebinding, then applies guest bytes into existing destination-owned allocations.
- [Phase 04]: Aggregate C/C++ MVS restore staging remains unmeasured and blocks downstream qualification; serialized size is not a memory cap.

### Pending Todos

Plan 04-04 is complete; current position is plan 5 of 8, ready to execute. The existing Phase 04 authorization continues sequentially. Aggregate MVS restore staging remains unmeasured and blocks downstream qualification. AUD-02/03 are mapped to Phase 07 via EVID-06/BUILD-05 and remain unrepaired. The other accepted audit dispositions remain historical/deferred below.

### Blockers/Concerns

- The released unsigned SDK is v0.2.1 at `fdc241e0f554d61c7a270cad141fd51c2aa2b334`; the local v0.1 planning tag and later private gameplay/audio tree are distinct identities.
- Do not force stale fingerprints green, replay the finite silicon search or relabel historical failures as passes.
- Live fork execution remains deferred/unverified under PROJECT-D-50; installation-wide App grants and actual expiry remain unmeasured. Public state/persistence, broad compatibility and gameplay performance remain unqualified.
- Complete chip restoration, safe nested import and stable frontend buffer lifetime remain implementation risks, not measured failures. Existing MVS backup RAM does not add memory cards; public fixture/private scenario evidence must stay separate. Reconcile old PR #2 against intended public source during shipping rather than carrying private history forward.
- Peak aggregate MVS restore staging across C and C++ chip candidates remains unmeasured and blocks downstream qualification.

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

Last session: 2026-10-26T01:01:32.228Z
Stopped at: Completed 04-04-PLAN.md
Resume file: None

## Operator Next Steps

`$gsd-execute-phase 04 --ws cpu-bus-diagnostic-sdk-alpha`

Phase 04 Plan 04-04 is complete; Phase 04 remains in progress with 4/8 plans executed, and Plan 04-05 is next. Bounded MVS native state now restores the tested public fixture. Peak aggregate restore staging remains unmeasured and blocks downstream qualification; the full 65-test sdk-debug run had one unrelated `mvs_synthetic_trace` timeout recorded in the phase deferred-items file. The current Phase 04 execution is authorized to continue sequentially. Resume an interrupted run with `$gsd-execute-phase 04 --ws cpu-bus-diagnostic-sdk-alpha`.
