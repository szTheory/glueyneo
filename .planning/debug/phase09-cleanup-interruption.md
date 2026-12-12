---
status: verifying
trigger: First installed interruption handler can abort private continuation cleanup before original owned child is reaped
created: 2026-11-12
updated: 2026-11-12
audit_acknowledged:
  milestone: v0.3
  at: 2026-12-12
  status: verifying
---

## Symptoms

- Read-only fake proof through real main, run_private_state, exporter transaction finally and owner.cleanup confirms first-handler exceptions at initial liveness, fallback preservation entry and fallback liveness skip the owned-group sweep/reap.
- Normal baseline and protected preservation-body neighbor clean up; interrupted cases report blocked_or_unknown and exit1 with one cleanup call, but the original fake child remains live/unreaped with stdin open. No higher finally retries cleanup.
- Source08c route/audio actual campaign completed normally and remains passing at its identity; this defect is demonstrated by fake interruption, not observed leakage in that campaign.

## Current Focus

hypothesis: cleanup's protected region does not encompass all liveness/preservation boundaries; first signal-handler SmokeBlocked escapes before complete bounded original-child teardown
next_action: parent independently reviews frozen outer-finally repair and refreshes source-bound actuals; worker makes no further source edits or frontend runs
test: reproduce original RED and fixed GREEN through real CLI/caller/owner/installed handler with fake processes, no OS signals or process launch
expecting: original interrupted/failed stage and reason remain blocked after stdin closure, owned-group sweep and reap, within original helper bounds

bug_class: Bohrbug at deterministic injected first-handler boundaries
reasoning_checkpoint:
  hypothesis: uncovered owner cleanup liveness and fallback preservation boundaries let the first handler escape before the original child is swept/reaped; nested broad SmokeBlocked catches can also swallow interruption
  confirming_evidence:
    - real CLI/transaction fake audit directly observes live unreaped fake child and open stdin at initial liveness and fallback preservation entry
    - no enclosing caller finally retries owner cleanup; protected preservation body swallows the handler and continues
  falsification_test: real-caller regression with original source completes original-object sweep/reap at each uncovered boundary
  fix_rationale: catch the first interruption across owner cleanup, complete the original bounded close/sweep/reap even if that final attempt is interrupted, then propagate the exact active original failure or cleanup interruption
  blind_spots: deterministic fakes do not establish real host signal occurrence or actual frontend behavior; parent must review/refreeze before new-source actuals
  candidate_causes:
    - code: incomplete exception guard and broad nested SmokeBlocked handlers
    - environment: first SIGTERM/SIGINT/SIGHUP while an owned child remains unreaped
    - config: timeout values might explain delays but cannot explain skipped synchronous cleanup
  and_gate: yes; an unreaped owned child and first-handler invocation at an uncovered boundary jointly trigger the leak

Knowledge-base recall: no MemPalace tool available; existing confirmed audit is the direct known-pattern evidence. Per-test coverage is unavailable, so SBFL is skipped.

## Scope and authority

Worker owns tests/libretro/retroarch_smoke.py, tests/libretro/test_retroarch_smoke.py, docs/frontend-continuation.md, this record and ignored evidence. Preserve catalog/diagnostic edits and all other changes. Parent owns global state/checkpoint/rights/commits/source freeze/witness/manifests/actuals. No native/frontend/Popen launch, real OS signal, focus/input/permission/CUA, pin or acceptance change. No arbitrary PID/bundle cleanup, new lifetime cap or expanded deadline. No user action needed.

## Evidence

- checked: ignored build/phase09/production-cleanup-interruption-audit.md and fake proof log
  found: thirteen fake cases distinguish normal/protected-body cleanup from initial-liveness/fallback-entry/fallback-liveness leaks across SIGTERM/INT/HUP; original source unchanged during audit
  implication: repository cleanup defect confirmed, no guaranteed higher cleanup; moving preservation alone is insufficient

- checked: original audit protected-preservation-body hook
  found: sys._getframe(1) under a mock side effect identifies unittest.mock rather than the preservation helper; original audit did not prove this injection fired
  implication: dated correction appended to ignored audit; raw proof/log preserved; corrected regression walks to the real frame and asserts injection
- checked: final isolated source replay through five regression methods including real CLI/exporter finally/report path, direct owner, all three installed first handlers, final-helper retry boundaries and reaped-owner neighbor
  found: original source RED (38 subcase failures); frozen repaired source GREEN; removing final teardown fails 49 subcases, removing retry fails 12, swallowing preservation interruption fails one; all source replay in isolated modules without tracked-source edits
  implication: regression distinguishes original defect, final teardown, bounded retry and cancellation suppression; exact original exception identity/stage/reason remain the oracle
- checked: first repair verification attempts
  found: initial preservation-body mock-frame hook and second-signal assertion after already-completed reap were incorrect test instrumentation; corrected and rerun; failed logs retained
  implication: final tests assert injected boundaries and emulate second delivery by reading the real installed SIG_IGN disposition, with no OS signal delivery
- checked: source freeze
  found: smoke e5509ebaeffac3ffece27d786639e209d37dffb6f8b7b54e75d4ca0a523cffa3; tests fdae8fded81b04c5d3f3b513477110dcc0c82418143053d4552bddcff90f733f; docs 2a53ee127c54f62352f5cd3d517163b8aa2d898368c196ba1fe99a432ae64c72
  implication: parent notified for independent review; no source edits during review without coordination
- checked: first full affected suites at frozen repair source
  found: 620 tests in 37.577 seconds; one error in preexisting readiness-failure neighbor that patches close_stdin then reads BytesIO.getvalue after the guaranteed original-stream close; one existing skip; all other tests passed
  implication: failed log preserved at build/phase09/cleanup-interruption-full-affected-final.log; parent notified of coordinated test-only correction, runtime/docs unchanged
- checked: coordinated test-only adjustment, isolated causal rerun and full affected suite rerun
  found: test preserves QUIT bytes before actual stream close, asserts closed stdin and original-object final sweep; causal original RED/fixed GREEN and all three unsafe mutants killed again; full suites exit 0, 620 tests in 36.331 seconds, OK (skipped=1)
  implication: all applicable local repair guardrail signals pass; failed logs remain intact; no broader frontend/platform qualification claimed
- checked: final source freeze after full rerun
  found: runtime e5509ebaeffac3ffece27d786639e209d37dffb6f8b7b54e75d4ca0a523cffa3; tests f4c450468cfc5ac3b5888b556b26f75d79b7b6115df134301b76442b99dfd413; docs 2a53ee127c54f62352f5cd3d517163b8aa2d898368c196ba1fe99a432ae64c72; diff whitespace check clean
  implication: ready for parent's independent source review and parent-owned actual refresh; no user action required for this worker handoff
- checked: self-review of exception-capture handoff to final teardown
  found: first handler during cleanup_error bookkeeping could skip sequential final try; deterministic real-CLI trace at capture reproduced RED for all three signals on preserved e5509e source
  implication: parent coordinated runtime/test unfreeze; outer try/finally now guards body/capture/handoff, outer retry propagates exact active failure; six focused tests GREEN, isolated old-gap RED/new GREEN and three unsafe mutants killed at v3 source
- checked: v3 refreeze
  found: runtime 6ff0a626fa7b7172aa4ae9e19466fe5a36e4cb75f010903d9b29bdd4692c9da9; tests cbc8da3e2d04cd363bbf694e60ab66295b7ed1db203c328d7d5e66a5ca9cb061; docs unchanged 2a53ee127c54f62352f5cd3d517163b8aa2d898368c196ba1fe99a432ae64c72
  implication: parent notified for independent review; full affected v3 running; all earlier failed and green logs retained
- checked: complete affected suites at final outer-finally freeze
  found: exit 0, 620 tests in 41.604 seconds, OK (skipped=1); runtime/test/docs hashes unchanged; diff whitespace check clean
  implication: local guardrail accepted at final source; parent notified for independent review and subsequent source-bound actuals; no archive/commit or user confirmation requested by worker

## Resolution

root_cause: live/unreaped original owned child plus first installed-handler interruption at cleanup liveness or fallback-preservation boundaries bypasses teardown; broad nested SmokeBlocked catches can suppress cancellation
fix: outer-finally covers owner cleanup body/error capture/final-teardown handoff, preserves active original exception, always closes original stdin and runs existing bounded original-group sweep/reap, retries final teardown once if interrupted, and propagates first interruption through nested preservation/QUIT catches
oracle_type: specified (original-child ownership, complete teardown and unchanged failed/interrupted outcome)
verification:
  target_test: {result: pass, evidence: build/phase09/cleanup-interruption-causal-fixed-v3.log}
  mutation_check: {result: pass, mutant_killed: "no-final-teardown; no-retry; swallow-preservation-interruption (isolated focused Python mutants; Stryker not configured)"}
  no_op_deletion: {result: pass, deletion_justified_by_rca: false, rationale: "retains existing QUIT/fallback and adds guaranteed final teardown; rethrows errors rather than dropping behavior"}
  adjacent_tests: {result: pass, suites_run: [test_retroarch_smoke, test_lb2_frontend], evidence: build/phase09/cleanup-interruption-full-affected-v3.log, elapsed_seconds: 41.604, existing_skip: 1}
  revert_and_reconfirm: {result: pass, bug_returned_on_revert: true, fixed_on_reapply: true, method: isolated original-source and fixed-source replay; tracked source unchanged}
  guardrail_verdict: accepted
files_changed: [tests/libretro/retroarch_smoke.py, tests/libretro/test_retroarch_smoke.py, docs/frontend-continuation.md]
