---
status: verifying
trigger: "Phase08 retained acceptance rejects one owned process RSS sampler with invalid_owned_process_readback"
created: 2026-11-11
updated: 2026-11-11
audit_acknowledged:
  milestone: v0.3
  at: 2026-12-12
  status: verifying
---

## Current Focus

hypothesis: macOS can report teardown RSS zero before waitid reports child exit, making immediate repeated exit checks insufficient.
test: Final exact-file smoke and Last Blade 2 helper contract suites, baseline/repaired class comparison, and bounded real-child probes.
expecting: Only positively confirmed exit-adjacent zero readbacks preserve prior positive samples.
next_action: Parent integrates independent review, then refreshes source-bound manifests and acquires fresh campaign evidence; retain original campaign memory failure as unknown.
bug_class: concurrency

reasoning_checkpoint:
  hypothesis: macOS teardown can zero RSS before waitid(WEXITED|WNOHANG|WNOWAIT) reports exit; consecutive immediate checks therefore falsely classify an exit-adjacent readback as invalid live data.
  confirming_evidence:
    - Direct ps probe reproduced failure in one of 120 tiny owned children with one prior valid sample.
    - All immediate exit checks were false after the zero ps row; failed report retained privately in ignored build output.
  falsification_test: A zero readback for an owned child that remains live past the grace must still fail, and changed start identity must fail even if the child exits.
  fix_rationale: Wait at most 50 ms for positive non-reaping exit evidence, rather than interpreting zero as valid RSS or treating unknown liveness as exit. Continue measurement through cleanup.
  blind_spots: Historical campaign has no failure timestamp; exact historical cause remains unknown. Teardown longer than the small bound still fails safely.
  candidate_causes:
    - code: Immediate repeated liveness checks do not allow time for exit notification after RSS teardown.
    - environment: macOS ps and waitid expose different lifecycle boundaries.
    - data: Genuine zero RSS or changed PID start identity would be invalid and must remain failures.
  and_gate: Yes; the demonstrated race requires kernel teardown RSS timing plus sampler timing in that interval. The code remedy handles the boundary conservatively.

## Symptoms

expected: Every actual campaign child has strictly owned positive RSS measurements without sampling failure.
actual: Scene campaign and cleanup pass, but one of fourteen sampler records is unavailable after hundreds of positive samples.
errors: invalid_owned_process_readback; aggregate memory_high_water unknown
reproduction: Retained full cold Phase08 campaign; no full campaign rerun authorized for this diagnosis.
started: Current retained campaign.

## Eliminated

## Evidence

- checked: Delegated authority and workstream rules.
  found: Local short-lived owned-child investigation and narrow sampler/test repair are authorized; no RetroArch launches or acceptance relaxation.
  implication: Keep raw diagnostics ignored and all retained failures intact.
- checked: Debug knowledge base.
  found: No RSS sampler resolution matches this symptom. Per-test coverage spectrum unavailable; concurrency investigation uses lifecycle ordering instead.
  implication: Test competing causes directly.
- checked: Complete sampler and retained raw report.
  found: The failed source is scene invocation index 8, scroll/action, completed with frontend exit 0 and 293 prior valid samples. Its recorded start/end timestamps are null. Sampler retains no failure timestamp or ps row.
  implication: Historical failure cannot establish exact timing, but failure branch requires parsed numeric zero RSS because split fields guarantee nonempty process start.
- checked: Lifecycle ordering.
  found: Sampling continues while frontend cleanup requests QUIT and waits/reaps. Three non-reaping exit checks can all run before kernel exit notification even if ps sees teardown RSS zero. Existing shutdown test mocks the third check true and does not exercise delayed notification.
  implication: Concurrency atomicity/order issue is plausible; deadlock not implicated. Need direct host evidence before repair.
- checked: Bounded 120-child direct-ps probe.
  found: Every child produced a zero teardown row; one hit invalid_owned_process_readback after a positive sample while all three exit checks remained false. The failed sample completed about 4 ms after its positive predecessor; diagnostics are in ignored build/phase08-06/rss-exit-probe.json.
  implication: The race mechanism is directly reproduced without RetroArch. It does not retrospectively establish the original campaign failure timing.
- checked: RED/GREEN deterministic regressions.
  found: Old class fails delayed-exit preservation and incorrectly excuses zero plus changed identity when immediate exit is then seen. Repaired class passes all 12 focused cases, including grace neighbors at 49/51 ms and live zero with and without prior samples.
  implication: The repair waits only for a same-start child with prior positive measurements and fails safely beyond the bound.
- checked: Full smoke helper suite and first repaired direct-ps probe.
  found: 338 tests pass with one preexisting skip in 15.468 seconds. Repaired direct-ps probe completed 120 children with zero failures; no extended grace case occurred in that sample.
  implication: Adjacent helper behavior is covered; real-child sample alone does not exercise the rare race window.
- checked: Revert-and-reconfirm without editing the shared worktree.
  found: Ignored build/phase08-06/rss-class-reconfirm.py loads the original HEAD class in memory. Both driving cases fail against baseline and pass with repaired class. Logs are rss-reconfirm-baseline.log and rss-reconfirm-repaired.log in the same ignored directory.
  implication: This exact repair changes both observed lifecycle behaviors; no unrelated source edits or temporary Git mutations were used.
- checked: Repaired bounded real-child probes.
  found: Initial 120 and expanded 600 tiny owned-child trials produced zero sampler failures and each child was reaped. All trials saw zero teardown RSS, but none needed an extended exit wait. Private rows/check timings remain in rss-exit-probe-green.json and rss-exit-probe-green-expanded.json.
  implication: Diagnostic stability evidence is limited; repaired trials did not independently exercise the original narrow race window. Deterministic regressions establish the bounded behavior.
- checked: Final exact-file regression runs.
  found: Final smoke suite passes 339 tests with one existing skip in 18.710 seconds; Last Blade 2 helper suite passes 234 tests in 4.440 seconds. Diff whitespace check passes. No frontend was launched.
  implication: Shared helper contracts remain intact. Original private campaign remains failed/unknown and requires fresh acquisition after review/source binding.

## Resolution

root_cause: Demonstrated sampler defect is immediate classification of zero RSS before the owned child's exit becomes waitable. Exact historical campaign timing is unknown.
fix: Check established start identity before zero handling; allow up to 50 ms for positive non-reaping exit confirmation after same-start zero readback. Otherwise retain invalid failure. Never count zero as a measurement.
verification:
  target_test: {result: pass, cases: 13, seconds: 0.291}
  mutation_check: {result: skipped, reason_if_skipped: "No Stryker configured for this Python harness; baseline/repaired class ablation recorded separately."}
  no_op_deletion: {result: pass, deletion_justified_by_rca: true, explanation: "Zero is never counted. Only same-start exit positively observed within 50 ms preserves prior samples; live, late and changed-start negatives still fail."}
  adjacent_tests:
    result: pass
    suites_run:
      - "python3.14 -B -m unittest discover -s tests/libretro -p test_retroarch_smoke.py: 339 tests, one existing skip, 18.710 s"
      - "python3.14 -B tests/libretro/test_lb2_frontend.py: 234 tests, 4.440 s"
    environment: "Established Homebrew Python 3.14 and bounded explicit PATH; logs in ignored build/phase08-06/rss-sampler-{smoke,lb2}-final.log."
  revert_and_reconfirm: {result: pass, bug_returned_on_revert: true, fixed_on_reapply: true, method: "Isolated baseline/repaired class load; no shared worktree revert."}
  guardrail_verdict: accepted
  acceptance_limit: "Development repair only. Exact original campaign timing unknown; original retained report is unchanged. Phase acceptance remains pending fresh source-bound evidence and parent review."
files_changed: [tests/libretro/retroarch_smoke.py, tests/libretro/test_retroarch_smoke.py]
oracle_type: specified
