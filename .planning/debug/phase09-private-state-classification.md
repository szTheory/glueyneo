---
status: verifying
trigger: Fresh private continuation state rejected for missing expected public save-guest effects
created: 2026-11-12
updated: 2026-11-12
audit_acknowledged:
  milestone: v0.3
  at: 2026-12-12
  status: verifying
---

## Symptoms

- Frozen ca2cfcff compatibility, route and paired audio plus strict validators pass; fresh continuation fails after115.357s, stage state-container, because actual process-local state lacks expected save-guest effects.
- Failed private result retains .state and unclassified GNST; exporter save_private_process_local_state call fails at line3431 via11678. No app remains; policies/final validators did not start. No unchanged retry.

## Current Focus

hypothesis: private LB2 callers inherit public-fixture SRAM classification defaults; the private policy path additionally reuses public-only seeding and lacks SRAM-aware independent history
bug_class: Bohrbug (deterministic content-role contract mismatch)
next_action: parent independently reviews the integrated frozen native/frontend/doc repair, resolves findings, then commits and refreshes witness/source manifests before fresh actuals; worker implementation and offline evidence are complete
test: parse retained container/GNST without guest execution, use held-out synthetic realcaller/helper regression, distinguish public checks from private independent prefix/suffix/SRAM proof requirements
expecting: implementation-ready bounded repair or explicit material contract decision, preserving all envelope/frame/input/guest/video/PCM/time and public save-fixture gates
candidate_causes:
  - code: generic transport helper inherits a fixture-only classification default; private policy orchestrator reuses a public-only seed contract
  - data: malformed/truncated or wrong-profile saved payload could explain classification failure, but retained complete LB2 envelope and differential first-party fixtures distinguish it
  - environment: frontend file publication or exit before save could explain missing state, but stable retained container and completed-frame save event contradict that explanation for this failure
and_gate: immediate rejection requires both private content without public markers and default public validation; no frontend timing condition is needed; policy history gaps are separate latent source-level defects

## Scope and authority

Integrated repair authorized after read-only diagnosis. Native worker owns tests/sdk/state_process.c, tests/sdk/test_state_exchange.py, tools/mvs/frontend_replay.py and tests/libretro/test_frontend_replay.py. Frontend worker owns tests/libretro/retroarch_smoke.py, tests/libretro/test_retroarch_smoke.py, tools/mvs/qualify_local_lb2.py and tests/libretro/test_lb2_frontend.py. Coordinator owns docs/frontend-continuation.md, this record and ignored coordination evidence. Preserve all other edits. Root owns runtime/public ABI, CMake, fixtures, global planning, rights, commits, final source freeze, manifests and actuals. No native private-game replay/frontend launch/OS signals/focus/input or pin changes. Public synthetic native tests are permitted only in the isolated preset with at most two build jobs and original execution bounds; the native worker serializes shared build use. No fabricated public effects, external frontend SRAM writes or acceptance waiver. Preserve every failed receipt. No user action needed.

## Agreed implementation design

- Private exporter, effective-policy and post-suffix saves explicitly select private classification; public A/B checks remain strict for their fixture role.
- A separately identified public GNMV guest writer uses a controlled content/save basename and the owned policy scratch destination. Only frontend guest execution and normal frontend writeback create its raw save; the harness does not copy, rename or patch frontend SRAM. An optional known-input branch checks the complete incoming SRAM, six documented fixture writes and raw read-before-write values, strict public output markers and complete final guest/disk SRAM. Legacy public writer checks remain unchanged.
- The internal reset-prefix witness accepts an optional exact65536-byte initial SRAM input before the first guest frame, admitted only for the existing LB2 prefix mode. Existing requests and public formats remain unchanged. A separate optional internal suffix output captures final native state after all four suffix frames.
- Independent histories receive actual public writer A before reset-prefix execution. Current B is reproduced from independently validated known bytes and the exact declared neutral importer startup history. Historical and current SRAM must differ. Historical/hybrid expectations are constructed at restore time and executed through the fixed suffix; no subject-derived or post-suffix SRAM substitution is permitted.
- All guest/video/raw PCM/count/time/raw state/writeback and per-child bounds remain required. Successful compilation and public synthetic tests are development evidence only; fresh private actual acceptance remains open.

## Evidence

- checked: integrated native internal protocol and public synthetic guest histories
  found: exact optional initial SRAM is installed before the first frame; optional final native state follows the fixed suffix or existing bounded neutral tail. Public controls demonstrate seed-dependent non-SRAM guest history and suffix SRAM mutation; malformed inputs and five independently compiled source-copy mutants reject. The final targeted SDK CTest and replay Python suite pass at development-only uncommitted source.
  implication: internal history primitives are independently exercised without private game replay, public format changes or frontend execution. Detailed raw evidence and identities stay in ignored build/phase09/native-seeded-history-audit.md.
- checked: integrated synthetic real private policy transaction and helper paths
  found: both policies pass with non-public GNST through the real save helper, separately modeled public writer, independent seeded reset and neutral startup histories, restore-boundary historical/hybrid construction, fixed suffix and neutral exit writeback. Subject startup/effective snapshots are rejected as independent witness inputs. Seven isolated source-copy role/history mutants are killed; final affected smoke/LB2 suites pass with one existing skip, and identity/history receipt mutations reject.
  implication: caller roles and complete history ordering are tested; independent review and source-bound actuals remain required. Initial mutant survival exposed fake data retaining public marker bytes; the fake was strengthened and all failures/corrections are retained in ignored build/phase09/seeded-frontend-history-report.md.

- checked: retained failed actual container, unclassified payload, native source encoder, saved event
  found: complete RASTATE/MEM and structurally complete LB2 GNST with expected neutral save boundary; exact retained payload equality; both public A/B signature classifiers return None
  implication: immediate rejection is public-fixture content classification, not evidence of missing actual save; full native validity/restore/suffix/policy acceptance remain unknown
- checked: ignored synthetic real-transaction/real-helper differential probes with external/native subprocess launch poisoned
  found: non-public synthetic LB2 rejects on default, identical bytes reach exact-boundary checks with explicit private classification, both public A/B cases retain default acceptance, missing completed-frame marker still rejects; real policy caller passes selected private content into public A seeder
  implication: confirmed deterministic caller-role mismatch with positive and negative controls; no source or actual execution required
- checked: all public/private seeder callers and independent policy witness construction
  found: legacy public policy and periodic lanes legitimately need strict A/B; private policy seeding passes LB2 to that guest-specific protocol, and reset-prefix witness lacks initial SRAM while hybrid suffix is assembled after default execution
  implication: do not remove public checks or substitute host SRAM writes; separate correctly identified public frontend writer from private LB2 lifecycle and extend bounded internal witness input before first frame/boundary

- checked: all five save_private_process_local_state call sites and policy seed call chain
  found: exporter, effective-policy and post-suffix private saves inherit require_public_sram=True; importer startup explicitly passes False; shared SRAM seeder requires public A/B marker writes/readback but receives selected private content from private policy transaction
  implication: classification is fixture-specific despite generic private helper name; policy seeding is a separate caller-role mismatch, not repaired by changing the three save arguments
- checked: existing exporter regression and native reset-prefix source
  found: exporter regression mocks public classifiers to A; native schedule flag 2 starts freshly loaded LB2 BIOS state and accepts no initial SRAM argument
  implication: existing tests conceal content-role mismatch; seeded actual policy witnesses also require explicit SRAM-aware independent reset history before they can prove equality
- checked: available coverage and prior knowledge base
  found: no applicable known resolution or per-test failing/passing coverage spectrum exists for this retained failure
  implication: use direct deterministic differential reproduction rather than SBFL; no actual rerun is authorized

- checked: parent actual report
  found: state-container classification failure after compatibility/route/audio successes, .state and GNST retained, empty post-run process set
  implication: actual continuation and policies remain unknown, root holds retries pending diagnosis

## Resolution

root_cause: private LB2 exporter/effective-policy/post-suffix calls inherit public A/B fixture classification; private policies additionally pass private content to public-only seed orchestration and compare against independent histories that omit initial SRAM/boundary-time hybrid execution
fix: explicit private classification at the three private saves; separately identified public frontend writer with exact incoming/write/readback validation; seed before independent reset execution; independent neutral startup/current state; historical/hybrid restore boundary followed by real suffix and neutral exit history; bounded internal initial-SRAM and final-state witness options, with legacy requests and public formats retained
verification: retained-byte read-only diagnosis, synthetic real transaction/helper private/public controls, full independent history/receipt mutations, public native consumption/mutation/invalid-protocol tests, targeted SDK CTest and replay Python suite pass. Seven frontend source-copy mutants and five separately compiled native mutants reject. Final affected smoke/LB2 suites pass. Independent review and fresh actual import/suffix/policies remain pending; historical NULL branch remains unknown.
files_changed: [tests/sdk/state_process.c, tests/sdk/test_state_exchange.py, tests/libretro/retroarch_smoke.py, tests/libretro/test_retroarch_smoke.py, tools/mvs/qualify_local_lb2.py, tests/libretro/test_lb2_frontend.py, docs/frontend-continuation.md]

## Review handoff

Detailed development evidence and final source identities are in ignored
build/phase09/native-seeded-history-audit.md and
build/phase09/seeded-frontend-history-report.md. The original failed actual
and original source-bound parent results remain unchanged. Public native runs
used the isolated preset, targeted builds with at most two jobs and original
execution bounds; the shared build was serialized. The development binary
is not a replacement for the final committed witness or private acceptance.
No private native replay, frontend launch, user input, permission, pin, public
runtime/ABI/state-format or Git change occurred in this implementation task.
