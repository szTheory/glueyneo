---
status: resolved
trigger: "Phase 04 STATE-03 aggregate staging and per-import work evidence gap"
created: 2026-10-26
updated: 2026-10-26
---

## Current Focus

hypothesis: Fixed-shape restore already bounds resource use, but existing evidence counts only heap chip allocations and a latency sample.
test: Trace every restore loop/allocation and expose private sizeof-derived budgets with per-call phase accounting.
expecting: No guest-controlled allocation extent, recursion, or execution loop exists in restore.
next_action: None for this gap; independent validation and Phase 04 goal verification passed. See the active Phase 04 UAT before reopening.
bug_class: Bohrbug (deterministic evidence omission)
reasoning_checkpoint:
  hypothesis: Missing aggregate and work accounting causes partial STATE-03 coverage because stack guest staging and fixed reconstruction passes were omitted.
  confirming_evidence:
    - Diagnostic restore stages owned_cpu_state and 4096 RAM bytes on the stack.
    - MVS restore stages owned_cpu_state, board/protocol and sound values on the stack, plus two Z80 objects and one fixed YM object graph.
    - YM import uses a span reader; vectors occur only during capture.
  falsification_test: An import loop/allocation depending on an unchecked guest count would invalidate the fixed-shape proof.
  fix_rationale: Declare storage using concrete sizeof expressions and count per-import admitted schema passes and reconstruction calls, then check every rejection/failure path against those budgets.
  blind_spots: Allocator metadata, compiler-generated stack frames and total process RSS need a separate host/toolchain contract; these are not guest staging objects.
  candidate_causes:
    - code: resource evidence exposes chip heap counters but no aggregate or work model
    - config: an unsupported profile/schema could lack a trusted length gate
  and_gate: no; the supported profiles already gate exact lengths before parsing, so the evidence omission alone explains the partial finding

## Symptoms

expected: Declared and tested aggregate guest staging and deterministic per-import work bounds.
actual: Separate Z80/YM requested-byte measurements and one host latency sample.
errors: No runtime failure reported; Nyquist 04-06-02 partial.
reproduction: Read 04-VALIDATION.md and run sdk_state_oom.
started: Plan 04-06 evidence omitted aggregate stack staging and work accounting.

## Eliminated

- hypothesis: YM import grows a byte vector from untrusted input.
  evidence: state_stage constructs a fixed graph and ymfm_saved_state reads the caller-owned span; capture owns the vector.
  timestamp: 2026-10-26

## Evidence

- timestamp: 2026-10-26
  checked: Initial focused sdk_state_tracer/hostile/oom checks
  found: 3/3 passed; derived diagnostic storage 4576 bytes, MVS conservative storage 13193 bytes; measured chip peaks equal their concrete sizeof graph bounds.
  implication: Fixed-shape source proof and actual failure sweeps agree on the current named build.
- timestamp: 2026-10-26
  checked: Initial state entrypoint and isolated exchange retry
  found: State entrypoint failed 1/13 and exchange retry failed the current-source-content-identity assertion while source/test edits were still in progress. Exact future hashes matched. Failed outputs remain in the ignored build state-exchange-failures directory.
  implication: Rebuild both configurations after the last identity-covered edit; retain the failure rather than relaxing the freshness check.

- timestamp: 2026-10-26
  checked: public diagnostic and MVS restore, Z80 state_stage, YM state_stage and pinned constructors/traversal
  found: Exact supported lengths gate parser work; fixed compile-time arrays and section count bound loops; RAM is copied into retained memory only after fallible staging/rebinding completes.
  implication: A component/phase proof can close the gap without an allocator framework, public API, canonical-byte or acceptance behavior change.

## Resolution

root_cause: Incomplete evidence model omitted stack guest staging and deterministic fixed-schema work.
fix: Added component sizeof-derived guest object storage bounds, per-import fixed-stage/byte-charge and YM consumed-span evidence, measured aggregate assertions on hostile/OOM paths, and corrected six current rights pins to existing exact-byte commits.
verification:
  target_test: { result: pass, suites: "final state 13/13, 2372 assertions, 37.32 seconds" }
  mutation_check: { result: pass, method: "bounded manual missing-YM-work mutant; no Stryker configured", mutant_killed: true }
  no_op_deletion: { result: pass, deletion_justified_by_rca: false, evidence: "additive private evidence; no runtime branch/behavior removed or acceptance assertion weakened" }
  adjacent_tests: { result: pass, suites_run: ["full Debug 74/74, 293.21 seconds", "ASan+UBSan affected 5/5", "TSan isolation 1/1", "rights_revision_errors zero; inventory 94 items pass"] }
  revert_and_reconfirm: { result: pass, bug_returned_on_revert: true, fixed_on_reapply: true, scope: "work accounting omission mutant returns the named 253099 versus238649 evidence failure; restored charge passes" }
  guardrail_verdict: accepted
files_changed: [src/instance.c, src/sdk_private.h, src/chips/z80_candidate.c, src/chips/z80_candidate.h, src/chips/ym2610_candidate.cpp, src/chips/ym2610_candidate.h, tests/fuzz/state_mutation.c, tests/fuzz/state_oom.c, tests/sdk/test_sdk.c, tests/sdk/test_state.c, docs/native-state.md, docs/state-inventory.md, docs/rights-inventory.md]

## Independent acceptance closeout — 2026-10-26

The current Phase 04 goal report verifies STATE-03 after the bounded repair and
subsequent YM relation fixes. Current source `66004aeb25a2` passes state 13/13
(2,580 assertions), full Debug 74/74 and ASan+UBSan/TSan; automated UAT is 31/31.
The original failures and measurements above remain historical. This evidence
omission is resolved; only a changed supported schema/resource claim or a
concrete regression reopens it. Allocator metadata, compiler frames and RSS
remain excluded rather than silently counted as proven bounds.
