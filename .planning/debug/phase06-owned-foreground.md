---
status: complete
trigger: "Phase06 Plan04 owned frontend foreground acquisition --ws first-playable-game"
created: 2026-10-21
updated: 2026-10-23
---

## Current Disposition — 2026-10-23

Investigation complete; the old execution route below is superseded by
[Phase06 automated UAT](../workstreams/first-playable-game/phases/06-active-title-control/06-UAT.md).
All four plans, 18/18 phase-goal truths and 9/9 machine-covered UAT checks
passed. The current strict receipt validates all eight predicates and aggregate;
security has zero blocking open findings. The accepted source/criteria scope
needs no new campaign, labeling, manual confirmation or unchanged debug rerun.
Next named step: `$gsd-discuss-phase 07 --ws first-playable-game`; pause there.

This closes the investigation's routing, not every historical causal question.
No fix to the original silhouette metric, explanation of all older acquisition
failures, general stability or optional manual-play wrapper repair is claimed.
The retained failures, diagnoses and unknowns below remain point-in-time evidence.
Reopen only for a concrete new regression or relevant evidence/criteria change.

## Historical Focus

hypothesis: The latest three recurrent acquisitions failed because macOS idle lock restricted permitted foreground applications to loginwindow.
test: Correlate retained failure readbacks and report times with bounded historical session lock/unlock logs; compare restored current path.
expecting: Explicit lock and permitted-foreground transitions must encompass all three failures; the process name alone does not prove session lock.
bug_class: Heisenbug-Mandelbug — latest recurrence depends on host idle-lock state.
candidate_causes: [code — activation/readback disagreement, environment — desktop session unavailable, config — launch changes active-window behavior]
and_gate: no — the observed system foreground restriction alone explains the latest three failures; no co-occurring activation defect is required.
next_action: Hand the independently reviewed environmental diagnosis to the manager; the next named step is $gsd-execute-phase 06 --ws first-playable-game for current-source calibration/freeze and paired acceptance.

## Symptoms

expected: The fresh owned RetroArch child acquires foreground after READY, and scheduled keys appear in sampled complete input masks.
actual: Later execution attempts fail owned foreground acquisition after READY despite an alive child and successful activation request acknowledgment.
errors: Input acquisition ends with SmokeBlocked; incomplete frontend reports retain unknown predicates. Exact private diagnostics remain ignored locally.
timeline: Earlier source-bound diagnostic completed with intentional focus displacement/recovery. One later ten-case calibration completed but failed gameplay predicates; subsequent attempts failed foreground acquisition. Bounded readback polling and deferred activation did not restore the actual path.
reproduction: Use the maintained Phase06 owned frontend path under the current private scene contract. Begin with one bounded diagnostic; do not repeat a full ten-case calibration merely to reproduce focus failure.

## Evidence

- timestamp: 2026-10-21
  checked: The three latest retained fresh acceptance failures and bounded historical session logs.
  found: Each retained preactivation readback names the same foreground process. Read-only process identity maps that live process to loginwindow. Session logs explicitly record idle screen-saver launch, screen lock enabled and loginwindow made the only permitted foreground app before the first retained failure report was written. All three failure report times fall after that transition; no intervening unlock appears in the bounded failure window. The first case began before locking; the next two cases began while locked.
  implication: The latest recurrence has direct environmental cause evidence, beyond an inferred desktop-lock explanation. Raw process identities, timestamps and log extracts remain ignored. Earlier underdetermined historical failures remain separate.

- timestamp: 2026-10-21
  checked: Resumed bounded current-source unwrapped owned frontend diagnostic in the logged-in escalated command context.
  found: Complete in 60.02 seconds without focus wrapper or extra activation. The maintained build path was invoked; artifact modification time predates the invocation, so the artifact was not rebuilt. No full calibration or contract refresh ran; frozen native/frontend evidence remains stale after the evaluator freshness repair.
  implication: Recurrence is intermittent. This success neither identifies the failure cause nor establishes current gameplay acceptance.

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
  found: At that revision, all eight checks passed for both invocations: source identity, configuration hash/destinations, complete sampled inputs, captures, host duration and observation bounds. Private checker is local/qualification/phase06-owned-foreground-check.py; report indexes are retained beside it. An initial checker failed on an optional diagnostic field absent from the first report; correcting the checker to default that nonbehavioral field left all behavior checks unchanged and passing. These historical source matches are point-in-time evidence, not current-source matches.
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

- timestamp: 2026-10-21
  checked: Final private read-only ancestry/result checker and manager-coordinated independent evidence review.
  found: Thirteen checks passed and the reviewer independently reproduced them. Log process identity and boot identity match; explicit lock/foreground restriction precedes the retained failure report write times and unlock follows them. Individual activation events have no wall timestamps; filesystem report write times supply the timing ancestry. Current complete input/configuration/source/capture checks passed. The existing core artifact predates this invocation, confirming the maintained build was an artifact no-op.
  implication: Latest-three environmental diagnosis is supported; no repository repair or historical acceptance claim follows. No semantic recall tool is available; the knowledge-base fallback supplied no matching locked-session cause.

## Eliminated

- hypothesis: The latest three failures require a repository activation or configuration defect.
  evidence: The exact foreground PID matches the system process whose contemporaneous logs explicitly restrict foreground ownership during screen lock. All three failure report times precede the unlock transition. The unchanged maintained current-source path completes after the session is restored; no activation or configuration change was needed.
  timestamp: 2026-10-21

- hypothesis: Foreground acquisition is persistently unavailable in the current logged-in host context.
  evidence: Two current actual invocations acquired input and completed with complete sampled masks and clean exit.
  timestamp: 2026-10-21
- hypothesis: Independent pre-acquisition System Events probing is necessary for the current successful launch.
  evidence: Unwrapped maintained invocation also completed without the probe or focus wrapper.
  timestamp: 2026-10-21

## Resolution

disposition: DIAGNOSED — latest recurrent failures have an independently reviewed environmental cause. Phase06 Plan04 remains incomplete. No fix or new human verification request is manufactured for machine-observed recovery.
root_cause: For the latest three fresh frontend failures, macOS idle screen lock made loginwindow the only permitted foreground application. An alive RetroArch child and an acknowledged activation request cannot acquire foreground under that restriction. Earlier historical failures and the separate unexpected-mask failure retain unknown causes.
fix: No repository repair justified. The host session was subsequently restored independently, and the unchanged current maintained path completed. No unlocking, security-setting change, idle-prevention assertion, extra waits or PID bypass was applied.
verification:
  historical_session_ancestry: lock and explicit foreground restriction precede latest retained failure report write times; same process and boot identity; unlock occurs afterward; individual activation events lack wall timestamps
  current_actual_recovery: one complete unwrapped current-source invocation in 60.02 seconds; clean exit; 246 observations; six bounded captures
  private_checker: thirteen checks passed, including three failure ancestry checks, complete current sampled inputs, configuration bytes/destinations and source identity
  independent_review: LOOKS_GOOD; reviewer reproduced thirteen checks and verified process/boot identity plus lock/unlock ancestry
  gameplay_acceptance: not evaluated; saved native/frontend contracts and receipts remain stale after evaluator freshness repair
  fix_acceptance_guardrail: not applicable — environmental diagnosis; no source fix
files_changed: [.planning/debug/phase06-owned-foreground.md, .planning/workstreams/first-playable-game/STATE.md, .planning/workstreams/first-playable-game/DEVELOPMENT.md, .planning/workstreams/first-playable-game/ROADMAP.md, .planning/workstreams/first-playable-game/phases/06-active-title-control/06-04-CHECKPOINT.md]
prevention: Preserve the owned-PID guard and exact configuration/input/capture criteria. Use an available interactive session for actual frontend evidence; on recurrence inspect contemporaneous session state rather than adding activation retries. A locked session remains unavailable, never a pass. Older unexplained failures remain unknown.
