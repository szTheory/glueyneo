---
status: verifying
trigger: Phase 09 fresh continuation exporter exhausts fixed observation cap
created: 2026-11-11
updated: 2026-11-11
audit_acknowledged:
  milestone: v0.3
  at: 2026-12-12
  status: verifying
---

## Symptoms

- Expected: complete per-frame input/audio evidence and sparse MVS observations support exact pause/capture/state export within the unchanged core observation cap.
- Actual: source 01c61b47 continuation advances beyond the repaired row waiter, then fails at pause collection with observation emission budget exhausted.
- Evidence: exactly 1,024 MVS records (B1/S15/V1005/R1/P1/X1); exhaustion at sequence1,972, exporter retained3,286 audio rows. No state save/import or SRAM policies ran. Owned frontend reaped. Failed roots and receipts remain private and immutable; latest checkpoint/current overlay identify them.
- Cause candidate: fresh exporter calls write_private_bsv_replay with default full-prefix dense L3, requesting a video observation every frame. Other long process-local paths already use bounded dense_ranges.
- Reproduction: offline decode frozen long-prefix BSV and count required sparse/dense observations, then source-bound actual after parent review/freeze. No unchanged actual retry.

## Current Focus

hypothesis: fresh exporter inherits a short-replay dense default that exceeds the core observation budget for a long LB2 prefix
bug_class: Bohrbug
next_action: parent independently reviews the exporter/test diff, freezes source/witness/manifests and runs fresh source-bound continuation followed by gated SRAM policies and validators
test: deterministic exporter wiring/budget regression with long prefix, exact capture coverage and unchanged game masks/two-port evidence
expecting: fail baseline dense schedule; bounded sparse schedule passes without raising core/log/frame/time caps or weakening complete audio and exact state/capture/sentinel proof
reasoning_checkpoint:
  hypothesis: the long fresh exporter requests optional L3 video on every callback because it omits dense_ranges at the writer call
  confirming_evidence:
    - the transaction passes the full expected prefix plus one nonneutral sentinel without dense_ranges
    - the writer defaults L3 to every callback; the core emits V whenever L3 is requested and reserves the final fixed-cap slot for X
    - the retained actual failed at exactly 1024 records while the separate per-frame audio stream continued
  falsification_test: decoding the real transaction output shows bounded L3 or the budget regression stays green on the unchanged exporter
  fix_rationale: explicitly request only the exact capture callback and sentinel; sample changes, transition videos, periodic videos and R/P remain automatic, and per-frame audio is independent of L3
  blind_spots: offline encoding cannot prove actual frontend pause/save/load timing or selected-game state/SRAM outcomes
  candidate_causes:
    - code: exporter omitted bounded observation ranges
    - config: core record cap is intentionally fixed at 1024, not an accidental configuration reduction
    - data: long valid prefix exposes the dense default's scaling defect
    - environment: host timing cannot explain deterministic encoded L3 on every row
  and_gate: no; the omitted schedule alone explains scaling beyond the supported long prefix; input length is a valid trigger, not another defect

## Eliminated

- hypothesis: collector loses records or applies an accidental smaller budget
  evidence: retained log has exactly the core's 1024-record limit and explicit X exhaustion marker; collector correctly rejects it
  timestamp: 2026-11-11
- hypothesis: optional L3 is necessary for complete audio/input evidence
  evidence: core note_mvs_sample emits S on changes independently; per-frame audio logger has no L3 condition and its separate 8192 frame bound is unchanged
  timestamp: 2026-11-11

## Evidence

- timestamp: 2026-11-11
  checked: role references, project rules, knowledge base and prior regression timing
  found: no configured agent/project skills or matching KB resolution; no per-test coverage spectrum so SBFL skipped. Prior suites measured 14.721s smoke and 4.240s LB2; planned offline process-local checks have the same scope. No MemPalace tool is available.
  implication: deterministic regression plus direct core-emission contract provides the narrow causal experiment; no frontend or foreground work is needed
- timestamp: 2026-11-11
  checked: writer, fresh exporter, importer suffix, SRAM seed and production-control consumers
  found: exporter alone inherits dense default for a multi-thousand-frame prefix. Import suffix has six callback rows; seed replay has 260 callback rows and executes only three branch steps before halt, then a two-row neutral replay. Production control has no replay. Existing active-route programs already pass bounded ranges.
  implication: preserve the short dense default and change only the fresh exporter caller shared by continuation and both SRAM policies
- timestamp: 2026-11-11
  checked: agent-authored regression through real transaction, work-tree creation and BSV writer, stopping before launch
  found: baseline RED in 0.414s; eight non-short subcases fail the unchanged 1024 bound (3433 capture row gives conservative 3609 record upper bound); encoded masks and keyed two-port transport remain correct
  implication: missing exporter schedule is reproduced through actual wiring, including both SRAM policies and 1023/1024/1025 and 3432/3433/3434 boundaries
- timestamp: 2026-11-11
  checked: fixed focused regression and adjacent suites
  found: focused GREEN in 0.556s. LB2 GREEN (238 cases, 6.107s). Smoke launched from tests/libretro failed one existing Phase08 relative-report-path test (344 cases, 16.483s, one existing skip); its report path is local/qualification relative to cwd, so the documented root script invocation is required. No failure in changed path.
  implication: preserve this invocation failure; rerun smoke from repository root without changing that unrelated test or relaxing its assertion
- timestamp: 2026-11-11
  checked: repository-root smoke entrypoint and exact source-only causal revert/reapply
  found: root smoke GREEN (344 cases, 15.728s, one existing skip). Recompiled only the exporter function in an isolated Python process with the writer call restored to baseline: RED, eight failing subcases in 0.491s. Recompiled the exact fixed function in that same process: GREEN in 0.466s. Shared on-disk files were untouched throughout the causal check.
  implication: invocation failure is attributable to cwd, and exporter schedule alone is causally sufficient for this deterministic budget regression; prior partial-tail parser repair remains unchanged
- timestamp: 2026-11-11
  checked: complete runtime/test diff, independent core emission conditions and adjacent consumer bounds
  found: runtime diff is only exporter L3 scheduling. Capture and fail sentinel are both explicit; all keyed input bits on both ports decode unchanged. Synthetic 3433 capture prefix uses two dense requests and a conservative 178-record bound versus baseline 3433 dense requests. Importer frame cap is 256 with a six-row suffix; seed's 260-row replay plus sparse periodic/transition rows fits 1024 even if all its rows execute, and normal control halts after three branch steps. Production control has no replay and uses the ordinary core. Complete per-frame audio logger, strict parser, capture/save markers, imported MEM equality, independent reset-prefix/suffix witness, continuation alignment and all SRAM comparisons are unchanged.
  implication: no additional directly affected long dense consumer requires repair before parent review; actual frontend behavior and source-bound state/SRAM proof remain unverified

## Resolution

root_cause: fresh exporter's long valid prefix inherits the writer's all-rows dense L3 default because the caller omits dense_ranges, exhausting the intentional 1024 MVS-record cap before capture
oracle_type: specified — fixed MVS observation budget, exact capture/sentinel rows and unchanged two-port masks
fix: pass explicit dense_ranges covering capture_sequence and capture_sequence+1 only at the fresh exporter writer; preserve short defaults, complete audio rows, collectors, cap and state/SRAM protocol
files_changed: [tests/libretro/retroarch_smoke.py, tests/libretro/test_retroarch_smoke.py]
verification:
  target_test: {result: pass, test: InputOnlyReplayTests.test_fresh_exporter_wires_bounded_capture_observations_for_long_prefix, seconds: 0.556}
  mutation_check: {result: skipped, reason_if_skipped: no Stryker configuration for Python suite; exact baseline schedule restored in isolated source-only causal check}
  no_op_deletion: {result: pass, deletion_justified_by_rca: true, explanation: remove optional redundant full-prefix dense V requests only; retain exact capture/sentinel V and automatic S/transition/periodic/R/P observations plus complete independent audio}
  adjacent_tests: {result: pass, suites_run: [test_retroarch_smoke.py, tests.libretro.test_lb2_frontend], smoke_seconds: 15.728, lb2_seconds: 6.107, smoke_existing_skips: 1, invocation_failure_retained_above: true}
  revert_and_reconfirm: {result: pass, bug_returned_on_revert: true, fixed_on_reapply: true, method: isolated in-memory compilation of exact exporter function with only writer call reverted; shared source never reverted, red_seconds: 0.491, green_seconds: 0.466}
  guardrail_verdict: accepted
  scope: offline observation schedule and exporter-wiring proof only; no frontend/native launch, foreground action, pin/media/core/cap change, commit or archive
recurrence_guard: real transaction/writer test decodes full two-port replay for long prefix, 1024 threshold neighbors, capture neighbors and both SRAM policy callers; checks conservative observation bound and exact capture/sentinel L3
why_not_caught: existing budget tests covered active-route bounded helper schedules but not the fresh exporter's writer call, which retained the dense short-replay default
status_note: offline repair only; keep verifying until parent-owned source-bound frontend continuation and SRAM policy proof

## Scope and authority

Existing autonomous scope authorizes offline in-scope harness/test repair. Debug manager/worker owns only tests/libretro/retroarch_smoke.py, tests/libretro/test_retroarch_smoke.py, directly necessary tests/libretro/test_lb2_frontend.py and this record. Parent owns all commits, source bindings, global state, witness refresh and frontend actuals. No frontend launch, focus, OS input/permissions/CUA, media/core modification or cap change. Preserve other edits; this is a shared codebase. Previous replay-pause repair remains accepted and must not be reverted. No commits by worker. Audit the directly affected continuation/export/import/SRAM consumers for equivalent budget constraints before source freeze; avoid broad unrelated tours.
