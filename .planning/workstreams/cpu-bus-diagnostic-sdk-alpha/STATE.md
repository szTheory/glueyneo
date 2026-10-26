---
gsd_state_version: "1.0"
milestone: v0.2
milestone_name: Playable continuation and durable saves
current_phase: 04
current_phase_name: Native playable continuation
status: Plans complete — Phase 04 verification pending
stopped_at: Completed 04-11-PLAN.md; ready for Phase 04 verification
last_updated: "2026-10-26T18:48:21.830Z"
last_activity: 2026-10-26
last_activity_desc: Phase 04 plan 04-11 completed
state_head: 792061e0baaedc7bca7d1700a360f45cee232d55
progress:
  total_phases: 4
  completed_phases: 0
  total_plans: 11
  completed_plans: 11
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
Plan: 11 of 11
Status: Plans complete — Phase 04 verification pending
Last activity: 2026-10-26 — Phase 04 plan 04-11 completed

Progress: [░░░░░░░░░░] 0% — 0/4 v0.2 phases complete

## Performance Metrics

- v0.2 plans completed: 7; execution time: 220m07s; average duration: 31m27s.
- Phase 04: 9 plans / 20 tasks / 8 waves executed. Plans 04-10 and 04-11 plus phase-level verification remain. Later phase plan counts remain TBD.
- v0.1 historical accounting remains in [MILESTONES.md](MILESTONES.md): 39 execution-complete plans plus answered checkpoint 01-17; final executed plan 03-05.

**Per-Plan Metrics:**

| Plan | Duration | Tasks | Files |
|------|----------|-------|-------|
| Phase 04 P01 | 32min | 3 tasks | 14 files |
| Phase 04 P02 | 18m03s | 2 tasks | 8 files |
| Phase 04 P03 | 37m32s | 2 tasks | 18 files |
| Phase 04 P04 | 36m | 2 tasks | 8 files |
| Phase 04 P05 | 20m32s | 2 tasks | 8 files |
| Phase 04 P06 | 56m | 2 tasks | 27 files |
| Phase 04 P07 | 20m | 2 tasks | 8 files |
| Phase 04 P07 | 20m | 2 tasks | 8 files |
| Phase 04 P08 | 79m | 2 tasks | 22 files |
| Phase 04 P09 | 19m19s | 3 tasks | 13 files |
| Phase 04 P10 | 31m | 2 tasks | 15 files |
| Phase 04 P11 | 28m | 2 tasks | 6 files |

## Accumulated Context

### Decisions

Decisions and source identities are in [PROJECT.md](../../PROJECT.md) and [closeout](milestones/v0.1-CLOSEOUT.md). Resolved v0.1 execution blockers are historical; no owner/account wait or required human UAT remains for that archived scope. Candidate receipt remains `unqualified`; original-silicon saved PC remains unknown. Current local HEAD is not qualified by the old Phase 01/02 reports.

The user selected native and RetroArch continuation for the existing bounded playable machine, durable MVS backup RAM, and AUD-02/03 repairs. On 2026-10-25 the user requested independent upstream research and directed us to follow synthesized recommendations. The [direction review](../../preparation/2026-10-25-continuation-persistence-direction.md) and [frontend primary-source review](../../preparation/2026-10-25-continuation-frontend-research.md) record that research, alternatives and limits. Full-state loads rewind guest backup RAM; host persistence ownership never rewinds. Native ACK safety and frontend SAVE_RAM policy need separate evidence. No new runtime or durability claim is qualified.

Planning v0.2 is distinct from public package v0.2.1. The user explicitly confirmed all 16 requirements on 2026-10-25 (requirements commit `ac83a74c`) and then approved the four-phase roadmap; requirement text and acceptance interpretation are unchanged. Phases 04–07 continue this workstream after Phase 03, independently of sibling archived numbering. Phase 04 owns native continuation/safety, Phase 05 durable backup RAM, Phase 06 actual RetroArch policies, and Phase 07 usable source-bound delivery with bounded AUD-02/03 repairs. All eight Phase 04 plans have executed; Phase 04 itself and all five of its requirements remain pending until the phase goal is verified. The named Debug/Release matrix in the 04-07 summary is limited to one executed Darwin arm64 compiler pair. The shared PROJECT.md/config and frozen v0.1 archive remain outside this planning edit. Use the dated source reviews and current Phase 04 research; retain historical shared research unchanged.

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
- [Phase 04]: Plan 04-06 measured public-fixture restore staging at 2 Z80 allocation sites / 208 requested bytes and 38 YM construction points / 6,632 requested bytes. These figures exclude allocator metadata and stack use and do not establish broader profile or release limits.
- [Phase 04]: Keep omission mutations in copied state buffers and verify them through the public restore API; test-only board observations remain private to test builds.
- [Phase 04]: Keep allocation failpoints test-only and scoped to the target instance or current YM import invocation.
- [Phase 04]: Measure actual restore staging sites and requested bytes rather than deriving a memory bound from encoded length.
- [Phase 04]: Record source revision and source-content hashes as build freshness/provenance; keep native import gates on schema, profile, configuration and normalized media identity.
- [Phase 04]: Register cross-build CTest only when both full-SDK Debug and Release runners exist; resolve and reject identical paths before execution, with no recursive build.
- [Phase 04]: Reuse existing CI runner lanes and preserve fail-safe full verification for unknown paths.
- [Phase 04]: Keep selected-scene continuation evidence local and bind it to current source, media, and configuration identities.
- [Phase 04]: Report requested-byte measurements separately from aggregate peak memory and leave unmeasured staging/decode bounds open.
- [Phase 04]: Native restore compares sound.ym_irq with staged YM chip IRQ before callback rebind, preserving existing CPU_STATE/MVS_SOUND error fields.
- [Phase 04]: The hooks-only state-validation bypass is consumed at state-stage entry so allocation failure cannot leave it armed.
- [Phase 04]: Derive timer and busy bounds from the pinned YM2610 source using 24 operators and maximum prescale 6.
- [Phase 04]: Keep the A5 active-timer repair isolated to a dedicated state fixture variant.
- [Phase 04]: Use a distinct one-shot SDK test-hook field to bypass only the YM IRQ cross-section relation.
- [Phase 04]: Bind rights rows to exact project commits and keep the final inventory refresh separate from code commits.

### Pending Todos

Plan 04-08 is complete; Phase 04 remains incomplete pending phase-level verification. All five Phase 04 requirements remain pending until the phase goal is verified. Plan 04-06 measured actual C/C++ restore allocation sites on the synthetic public fixture; allocator metadata, stack usage and broader profile limits remain outside that measurement. Plan 04-07 adds fresh-process evidence and one named Debug/Release continuation pair; it does not establish broader platform or package support. Plan 04-08 adds public state CI/sanitizer and private selected-scene continuation evidence, with aggregate staging/decode bounds still open. AUD-02/03 are mapped to Phase 07 via EVID-06/BUILD-05 and remain unrepaired. The other accepted audit dispositions remain historical/deferred below.

### Blockers/Concerns

- The released unsigned SDK is v0.2.1 at `fdc241e0f554d61c7a270cad141fd51c2aa2b334`; the local v0.1 planning tag and later private gameplay/audio tree are distinct identities.
- Do not force stale fingerprints green, replay the finite silicon search or relabel historical failures as passes.
- Live fork execution remains deferred/unverified under PROJECT-D-50; installation-wide App grants and actual expiry remain unmeasured. Public state/persistence, broad compatibility and gameplay performance remain unqualified.
- Complete chip restoration, safe nested import and stable frontend buffer lifetime remain implementation risks, not measured failures. Existing MVS backup RAM does not add memory cards; public fixture/private scenario evidence must stay separate. Reconcile old PR #2 against intended public source during shipping rather than carrying private history forward.
- Peak heap staging is measured for the synthetic public fixture; allocator overhead, stack use and selected local MVS profile limits remain to be closed by later Phase 04 verification.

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

Last session: 2026-10-26T18:47:46.791Z
Stopped at: Completed 04-11-PLAN.md; ready for Phase 04 verification
Resume file: None

Resume reconciliation: 9 of 11 plans have summaries; 04-10 and 04-11 remain planned gap-closure executions. Phase verification remains `gaps_found` (4/5; STATE-03 partial, WR-02). Plan 04-09 completed its YM IRQ relation, WR-03 hook, and rights repair. No interrupted agent, outstanding async manifest or pending todo was found. The working tree additionally contains a modified `.planning/config.json` beyond the handoff's unrelated file list; preserve it and all pre-existing changes. The installed runtime warns that changed model configuration has not been baked into the static Codex agent files. The structured handoff has been consumed; the phase checkpoint retains its detailed constraints.

## Operator Next Steps

`$gsd-execute-phase 04 --gaps-only --ws cpu-bus-diagnostic-sdk-alpha`

`$gsd-execute-phase 04 --gaps-only --ws cpu-bus-diagnostic-sdk-alpha`

Phase 04 remains incomplete: 9/11 plans are executed and phase verification reports `gaps_found` (4/5; STATE-03 partial, WR-02). Continue the two serial gap plans, 04-10 and 04-11. Plan 04-09 enforced the YM IRQ relation, repaired WR-03, and reconciled source rights. Plan 04-11 must add a dated correction for historical 04-08 false rights-pass claims and run the full-history public-content scan; preserve historical summaries and the recorded baseline drift. Confirm fixture assumption A5 at the start of the next plan. A missing private-scene configuration must be recorded as blocked, not passed. After 04-11, pause before phase verification and do not start Phase 05. The 04-09 targeted hostile, OOM, admission, inventory, and source-scan checks passed.
