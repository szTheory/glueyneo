---
status: abandoned
trigger: "Phase06 Plan04 owned frontend foreground acquisition --ws first-playable-game"
created: 2026-10-21
updated: 2026-10-21
---

## Current Focus

hypothesis: Historical owned foreground failure is not reproduced under the current unchanged implementation; its initiating condition remains unknown.
test: Two bounded actual invocations completed, including one without any diagnostic focus wrapper. Independent review and focused registered CTest completed.
expecting: Current machine-observable recovery can be reported narrowly; neither a root-cause claim nor a repair claim follows from unchanged successful code.
bug_class: Heisenbug-Mandelbug — earlier owned acquisition succeeded; later attempts fail under unresolved host conditions.
candidate_causes: [code — activation/readback disagreement, environment — desktop session unavailable, config — launch changes active-window behavior]
and_gate: yes — an activation implementation may fail only under a particular host session condition.
next_action: Saved unresolved by the user’s Step3e disposition. Resume historical investigation only through $gsd-debug continue phase06-owned-foreground; the next development step is $gsd-execute-phase 06 --ws first-playable-game to resume incomplete Plan04.

## Symptoms

expected: The fresh owned RetroArch child acquires foreground after READY, and scheduled keys appear in sampled complete input masks.
actual: Later execution attempts fail owned foreground acquisition after READY despite an alive child and successful activation request acknowledgment.
errors: Input acquisition ends with SmokeBlocked; incomplete frontend reports retain unknown predicates. Exact private diagnostics remain ignored locally.
timeline: Earlier source-bound diagnostic completed with intentional focus displacement/recovery. One later ten-case calibration completed but failed gameplay predicates; subsequent attempts failed foreground acquisition. Bounded readback polling and deferred activation did not restore the actual path.
reproduction: Use the maintained Phase06 owned frontend path under the current private scene contract. Begin with one bounded diagnostic; do not repeat a full ten-case calibration merely to reproduce focus failure.

## Evidence

- timestamp: 2026-10-21
  checked: Phase06 Plan04 checkpoint and current workstream state at 3544057a.
  found: Plans01–03 complete; Plan04 incomplete. Latest focus repairs are 82165a1b and 23c1d836. Actual foreground still failed; focused CTest passed4/4. No locked-desktop or missing-authorization cause established.
  implication: Preserve failed evidence and PID readback; debug foreground acquisition without claiming gameplay acceptance.

- timestamp: 2026-10-21
  checked: One source-bound current owned launch in logged-in escalated context, with independent readbacks immediately before and after acquisition.
  found: Complete invocation in 53.36 seconds; activation took 0.172 seconds. Carbon and System Events agreed that another application was foreground before acquisition and the owned frontend afterward. Six captures were retained and the maintained exact-configuration guard passed.
  implication: Current foreground acquisition is available. This does not explain earlier failures; the pre-probe adds timing and must be removed for a discriminating follow-up.

- timestamp: 2026-10-21
  checked: Knowledge-base fallback and available localization inputs.
  found: Prior startup and configuration bugs are candidates only; current startup/configuration succeeded. No semantic recall tool is present. No failing/pass per-test coverage spectrum exists for the host failure.
  implication: SBFL skipped; use differential current-path observation, preserving historical failed reports.

- timestamp: 2026-10-21
  checked: Unwrapped invocation of run_mvs_active_scene with the native right/action schedule and the maintained READY, owned-PID acquisition and complete-mask prelude.
  found: Complete in 52.34 seconds, clean exit, 247 observations and six captures. No independent readback, extra activation or focus wrapper ran. Both invocations used unchanged maintained host source identities and preserved exact configuration bytes; all requested masks validated and capture intervals remained within the existing bound.
  implication: Extra diagnostic probing was not necessary for current acquisition. The calibration outer loop uses this same acquisition/prelude path; these single-scene diagnostics do not establish the retimed frontend schedule or gameplay predicates.

- timestamp: 2026-10-21
  checked: Read-only private checker against both observations and current sources.
  found: Source identity, configuration hash/destinations, complete sampled inputs, captures, host duration and observation bounds all passed for both invocations. Private checker is local/qualification/phase06-owned-foreground-check.py; report indexes are retained beside it. An initial checker failed on an optional diagnostic field absent from the first report; correcting the checker to default that nonbehavioral field left all behavior checks unchanged and passing.
  implication: Current recovery is measurable and reproducible without modifying maintained behavior. Historical failure evidence remains intact.

- timestamp: 2026-10-21
  checked: Existing Python frontend regression suite.
  found: python3 -B tests/libretro/test_retroarch_smoke.py ran 132 tests in 7.933 seconds, OK with one skipped native-helper check.
  implication: Existing focused acquisition/configuration regressions remain green; no new test can honestly reproduce the historical host failure yet.

- timestamp: 2026-10-21
  checked: Historical failed collector identity against committed sources.
  found: The retained failure matches 23c1d836 collector bytes. Current 3544057a differs only in the HeldMVSKeys docstring explaining deferred acquisition; executable behavior is identical. Current recovery uses the current exact source identities, not a substituted historical identity.
  implication: A raw hash discrepancy is explained by documentation bytes and provides no causal repair attribution.

- timestamp: 2026-10-21
  checked: Registered qualification tests in the local frontend build.
  found: A combined invocation hit its 120-second outer cap after qualification_private_paths passed in 0.32 seconds and qualification_runner passed in 118.82 seconds; no combined-suite pass is claimed. A separate frontend run failed because mvs_observations_test had not been built in this frontend-only tree. Built that registered target with two jobs, then qualification_frontend_smoke passed 1/1 in 9.11 seconds with the native helper enabled. Earlier timeout and missing-helper failure remain recorded here.
  implication: The local test setup failure was corrected without a source change; focused registered tests are now individually passing. This is regression evidence, not historical foreground-cause evidence.

- timestamp: 2026-10-21
  checked: Manager-coordinated independent source/evidence review.
  found: Reviewer reported no confirmed code defect, the same maintained launch/prelude path and no settings divergence; supported current recovery only and left multi-case gameplay qualification unverified.
  implication: No speculative repair, archive, phase completion, frontend freeze or gameplay acceptance is warranted.

## Eliminated

- hypothesis: Foreground acquisition is persistently unavailable in the current logged-in host context.
  evidence: Two current actual invocations acquired input and completed with complete sampled masks and clean exit.
  timestamp: 2026-10-21
- hypothesis: Independent pre-acquisition System Events probing is necessary for the current successful launch.
  evidence: Unwrapped maintained invocation also completed without the probe or focus wrapper.
  timestamp: 2026-10-21

## Resolution

disposition: ABANDONED — user selected the recommendation to save unresolved and resume Phase06 execution. Retained at this active path for later investigation; no resolved archive.
root_cause: Unknown; retained historical failure is not reproduced in the current unchanged implementation.
fix: None; no speculative runtime or test modification applied.
verification:
  actual_recovery: two complete bounded launches, one independently observed and one unwrapped
  private_checker: all eight checks passed for each invocation
  registered_frontend_test: qualification_frontend_smoke 1/1 passed in 9.11 seconds after building its registered helper
  retained_setup_failures: combined CTest outer timeout; frontend helper absent before target build
  independent_review: no confirmed defect; current recovery only
  gameplay_acceptance: not evaluated; frontend contract remains unfrozen
  fix_acceptance_guardrail: not applicable — no confirmed cause or applied fix
files_changed: [.planning/debug/phase06-owned-foreground.md]
prevention: Preserve the owned-PID guard, exact configuration checks and failed observations. Require in-invocation foreground/process evidence on recurrence before another activation repair; retain historical root cause as unknown.
