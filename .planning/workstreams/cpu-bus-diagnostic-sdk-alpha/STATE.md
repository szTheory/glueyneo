---
gsd_state_version: "1.0"
milestone: v0.2
milestone_name: Playable continuation and durable saves
current_phase: 05
current_phase_name: Durable MVS backup RAM
status: executing
stopped_at: Completed 05-01-PLAN.md
last_updated: "2026-10-26T22:08:35.889Z"
last_activity: 2026-10-26
last_activity_desc: Phase 05 execution started
state_head: e1ae5bd517672e38fdf0d5c44303c9bb69802dcd
progress:
  total_phases: 4
  completed_phases: 1
  total_plans: 15
  completed_plans: 12
  percent: 25
---

# Project State

## Project Reference

See: .planning/PROJECT.md (updated 2026-10-26)

**Core value:** Trustworthy Neo Geo emulation that other software can embed easily.
**Current focus:** Phase 05 — Durable MVS backup RAM
**Last completed milestone:** v0.1 — CPU/bus diagnostic SDK alpha, `override_closeout`.

## Current Position

Phase: 05 (Durable MVS backup RAM) — EXECUTING
Plan: 2 of 4
Status: Ready to execute
Last activity: 2026-10-26 — Phase 05 execution started

Progress: [███░░░░░░░] 25% — 1/4 v0.2 phases complete

## Performance Metrics

- v0.2 plans executed: 11; Phase 04 accepted on 2026-10-26. Per-plan durations are recorded below.
- Phase 04: 11 plans / 24 tasks executed, including all three gap-closure plans; goal verification 5/5 and automated UAT 31/31 pass. Phase 05 has four plans / ten tasks in four serial waves, none executed; Phases 06–07 plan counts remain TBD.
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
| Phase 04 P08 | 79m | 2 tasks | 22 files |
| Phase 04 P09 | 19m19s | 3 tasks | 13 files |
| Phase 04 P10 | 31m | 2 tasks | 15 files |
| Phase 04 P11 | 28m | 2 tasks | 6 files |
| Phase 05 P01 | 43min | 3 tasks | 12 files |

## Accumulated Context

### Decisions

Decisions and source identities are in [PROJECT.md](../../PROJECT.md) and [closeout](milestones/v0.1-CLOSEOUT.md). Resolved v0.1 execution blockers are historical; no owner/account wait or required human UAT remains for that archived scope. Candidate receipt remains `unqualified`; original-silicon saved PC remains unknown. Current local HEAD is not qualified by the old Phase 01/02 reports.

The user selected native and RetroArch continuation for the existing bounded playable machine, durable MVS backup RAM, and AUD-02/03 repairs. On 2026-10-25 the user requested independent upstream research and directed us to follow synthesized recommendations. The [direction review](../../preparation/2026-10-25-continuation-persistence-direction.md) and [frontend primary-source review](../../preparation/2026-10-25-continuation-frontend-research.md) record that research, alternatives and limits. Full-state loads rewind guest backup RAM; host persistence ownership never rewinds. Native ACK safety and frontend SAVE_RAM policy need separate evidence in Phases 05–06; native continuation alone is accepted in Phase 04.

Planning v0.2 is distinct from public package v0.2.1. The user explicitly confirmed all 16 requirements on 2026-10-25 (requirements commit `ac83a74c`) and then approved the four-phase roadmap; requirement text and acceptance interpretation are unchanged. Phases 04–07 continue this workstream after Phase 03, independently of sibling archived numbering. Phase 04 owns native continuation/safety, Phase 05 durable backup RAM, Phase 06 actual RetroArch policies, and Phase 07 usable source-bound delivery with bounded AUD-02/03 repairs. All eleven Phase 04 plans have executed; Phase 04 and STATE-01..04/EVID-05 are accepted at source `66004aeb25a28aeb3a572865e7097f24cb4da5fc` by the current goal report and automated UAT. The named Debug/Release matrix in the 04-07 summary is limited to one executed Darwin arm64 compiler pair. Shared PROJECT.md now reflects Phase 04 acceptance; unrelated config edits and the frozen v0.1 archive remain untouched. Use the dated source reviews and current Phase 04 research; retain historical shared research unchanged.

PROJECT-D-45 targets zero required human UAT in all phases and was reaffirmed on 2026-10-26. Phase 04 closes all 31 UAT rows automatically, including nonzero audio/timer/filter state, fresh-process/isolation, nested hostile-input/atomic rejection and the selected local scene. The current [UAT](phases/04-native-playable-continuation/04-UAT.md) records commands, covered identity and reopening triggers. Do not request confirmation or repeat unchanged campaigns; rerun only affected checks after relevant implementation/input/environment/criteria changes or a concrete regression. Guest SRAM rolls back in full snapshots; native ACK ownership does not. Ordered host disk commits and retained frontend SAVE_RAM pointers need their own evidence; frontend preserve-current-SRAM policy and device queues cannot inherit exact native continuation guarantees.
- [Phase 04]: Native continuation discussion complete; follow P04-C-01-20 in phases/04-native-playable-continuation/04-CONTEXT.md: healthy raw/frame capture including STOP, caller buffers, independent compatibility identities, bounded nested validation and atomic retained-memory commit. The bounded native scope is now accepted; wider machine support is not claimed.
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
- [Phase 04]: Fixed-profile guest staging-object and deterministic work-charge bounds are validated; allocator metadata, compiler stack frames and RSS are explicitly unmeasured.
- [Phase 04]: Native restore compares sound.ym_irq with staged YM chip IRQ before callback rebind, preserving existing CPU_STATE/MVS_SOUND error fields.
- [Phase 04]: The hooks-only state-validation bypass is consumed at state-stage entry so allocation failure cannot leave it armed.
- [Phase 04]: Derive timer and busy bounds from the pinned YM2610 source using 24 operators and maximum prescale 6.
- [Phase 04]: Keep the A5 active-timer repair isolated to a dedicated state fixture variant.
- [Phase 04]: Use a distinct one-shot SDK test-hook field to bypass only the YM IRQ cross-section relation.
- [Phase 04]: Bind rights rows to exact project commits and keep the final inventory refresh separate from code commits.
- [Phase 05]: D5-01–19 in phases/05-durable-mvs-backup-ram/05-CONTEXT.md govern save-only canonical medium, host-scope ACK provenance, additive save/discard lifecycle and synchronous ordered commits with uncertain-outcome barriers. Research, pattern mapping and plans 05-01–04 are complete. Independent revised plan check passed; its initial four-warning report is preserved under phase history. Two file-scope advisories are accepted with honest 12/14-path lists, at most five files per task and serial ownership. Documentation tasks now directly check their semantic/measured contracts. Planning coverage is 4/4 requirements and 19/19 decisions; the two spec-less unclassified assumptions and descriptorless prohibitions remain explicitly flagged. No Phase 05 runtime acceptance or plan execution is claimed.
- [Phase 05]: Durable save ID 1 identifies only MVS MSX SRAM; diagnostic and unsupported profiles remain ID 0, independent from snapshot, replay, media and ABI identities.
- [Phase 05]: Save lineage is nonserialized instance state; callers provide fresh nonzero 16-byte scopes, and only the latest unconsumed receipt can be ACKed.
- [Phase 05]: On Darwin, host ACK follows checked temp write, file sync/close, rename and directory sync/close; post-rename errors remain unresolved and block transitions.
- [Phase 05]: The first-party guest fixture is emulator-only persistence evidence and does not assert hardware truth or private-game behavior.

### Pending Todos

Phase 04 is complete: all 11 plans, five requirements, goal verification 5/5 and
31/31 automated UAT rows pass. No human check remains for that scope. Fresh
Debug CTest 74/74, state 13/13 (2,580 assertions), ASan+UBSan 10/10, TSan 3/3
(579,076 aggregate assertions), CI policy 2/2, current-source rights/content and
private selected-scene continuation (31 assertions/four frames) pass.

Next named step: `$gsd-execute-phase 05 --ws cpu-bus-diagnostic-sdk-alpha`.
Do not start it until the user continues. Plans 05-01 through 05-04 cover the
guest/process tracer, native receipts/lifecycle, host faults/recovery and recurring
verification/measured contracts. Durable backup RAM and actual frontend
policies remain unqualified; AUD-02/03 remain Phase 07. Full-history content
scanning remains deferred at `history-total-limit`.

### Blockers/Concerns

- The released unsigned SDK is v0.2.1 at `fdc241e0f554d61c7a270cad141fd51c2aa2b334`; the local v0.1 planning tag and later private gameplay/audio tree are distinct identities.
- Do not force stale fingerprints green, replay the finite silicon search or relabel historical failures as passes.
- Live fork execution remains deferred/unverified under PROJECT-D-50; installation-wide App grants and actual expiry remain unmeasured. Phase 04 native state is accepted at its recorded identity; persistence, broad compatibility and gameplay performance remain unqualified.
- Complete native chip restoration and safe nested import pass the bounded Phase 04 checks; actual frontend retained-buffer lifetime still needs Phase 06 evidence. Existing MVS backup RAM does not add memory cards; public fixture/private scenario evidence must stay separate. Reconcile old PR #2 against intended public source during shipping rather than carrying private history forward.
- Guest staging-object/work-charge bounds cover the fixed diagnostic and MVS schemas. Allocator metadata, compiler-generated frames and RSS remain outside the claim. The selected local scene passed current continuation; wider profiles remain unqualified.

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

Last session: 2026-10-26T22:08:35.721Z
Stopped at: Completed 05-01-PLAN.md
Resume file: None

All 11 Phase 04 plans, including final plan 04-11, are complete. The independent
current verdict supersedes the preserved initial failed report; WR-02 and WR-03
are closed by the executed repairs and current regressions. Historical RED,
rights and freshness failures remain in their original records. WR-01 remains
nonblocking range hardening with bounded arithmetic, as assessed by the verifier.
The earlier private-config unavailability is superseded by this runtime's pass.
Unrelated pre-existing workspace changes remain unstaged.

## Operator Next Steps

`$gsd-execute-phase 05 --ws cpu-bus-diagnostic-sdk-alpha`

Phase 04 is **complete**. No mandatory human UAT, unchanged repair replay or new
Phase 04 gap plan remains. Preserve the source-bound scope in 04-UAT.md and
04-VERIFICATION.md. Phase 05 planning is complete through plan 05-04, with
independent [plan verification](phases/05-durable-mvs-backup-ram/05-PLAN-CHECK.md)
and 23/23 requirement/decision items covered. Phase 05 itself is **incomplete**:
0/4 plans executed, SAVE-01–04 pending, validation strategy draft. Pause here
for the user and model checkpoint before execution. Research's disposable
filesystem probe establishes syscall acceptance/ordinary reopen only, not
crash recovery or durable-save acceptance. The execution plans target zero
required human UAT through causal guest, native boundary and host recovery
checks; measured support/loss windows remain to be established there.
