---
status: resolved
trigger: "Phase06 Plan04 frontend focus loss and configuration serialization --ws first-playable-game"
created: 2026-10-21
updated: 2026-10-21
workstream: first-playable-game
phase: 06-active-title-control
plan: "04"
---

## Current Focus

timeout_reasoning_checkpoint:
  hypothesis: The orphan-cleanup test starts its three-second operational timeout before its fake frontend exists, so delayed driver startup causes a missing-fixture failure without exercising frontend cleanup.
  confirming_evidence:
    - Ordinary isolated test passes in3.072 seconds.
    - Injecting four seconds before driver imports deterministically produces TimeoutExpired and missing-fixture assertion in3.007 seconds; no fake frontend starts.
  falsification_test: With the fake PID readiness barrier reached before communicate timeout begins, the fake still never starts or survives the real outer timeout.
  fix_rationale: Bound fixture startup separately, wait for actual fake PID readiness before the unchanged three-second communicate timeout, and retain actual timeout/non-orphan/whole-test bounds. Deliberate slow startup keeps the regression meaningful on fast hosts.
  blind_spots: The manager failure did not retain the temporary child output, so its exact initial startup delay versus early-exit cause cannot be reconstructed. It exposed this independently reproducible precondition race.
  candidate_causes:
    - code: test timeout begins before fixture readiness
    - environment: scheduling/import startup can exceed three seconds under contention
  and_gate: Yes; the missing-fixture race requires pre-readiness timing plus delayed startup. No actual orphan-cleanup failure has been observed.

reasoning_checkpoint:
  hypothesis: Startup asset extraction saves configuration unconditionally; default playlist-directory migration replaces the requested history path; global keyboard events lose the one-time foreground target.
  confirming_evidence:
    - Pinned menu_driver.c bundle_decompressed invokes CMD_EVENT_MENU_SAVE_CURRENT_CONFIG without exit-save condition; actual four-second startup A/B rewrites 114459 bytes with extraction enabled and preserves 1389 exact launch bytes when disabled.
    - Pinned configuration.c migration overwrites history path when directory is default; retained serialized history differs from requested path.
    - Actual PID trace shows owned frontend foreground initially and another process before missing mask; HeldMVSKeys focuses once and uses global HID posting.
  falsification_test: With extraction disabled the bytes still expand; explicit history directory still resolves outside owned directory; owned-target posting/readback still sends a scheduled key to another PID.
  fix_rationale: Disable unused extraction, configure owned playlist directories, retain byte-identity guard, and bind every active key event to the live child with verified foreground ownership before presses.
  blind_spots: Other macOS environments are untested; external focus changes during held keys can still invalidate sample evidence and must remain non-passes.
  candidate_causes:
    - code: global event routing and one-time focus assumption
    - config: implicit extraction and playlist migration defaults
    - environment: external foreground change after launch
  and_gate: Yes for focus loss: external foreground change plus global routing; config writer and history migration are separate defects.

hypothesis: Confirmed host defects repaired: one-time global keyboard targeting, extraction-triggered config saving and default playlist migration.
test: Final affected CTest and deterministic readiness-barrier mutation passed after the test-only repair; measured host closure remains narrow.
expecting: Preserve narrow host-repair scope; fresh frozen paired scene acceptance remains in resumed execution.
bug_class: Concurrency (external foreground ownership); deterministic startup config writer and playlist migration.
next_action: Debug repair resolved and archived; resume Phase06 Plan04 with `$gsd-execute-phase 06 --ws first-playable-game` when the user continues. Plan04 and Phase06 remain incomplete.
SBFL: skipped; no failing per-test coverage spectrum, actual host reproduction retained.
known_pattern_candidate: Frontend probes depend on real host behavior; test target ownership rather than infer it.

## Symptoms

Terminal manager verification: affected CTest passed4/4 in33.05 seconds after the final test repair; all13 source-bound manifest checks passed. Exact host source matches the actual diagnostic, protected unrelated files remain byte-identical, scoped independent review is LOOKS_GOOD, and no RetroArch process remains. Closure uses measured host evidence; no user visual signoff or gameplay acceptance occurred. The failed intermediate result remains retained below.

expected: A fresh owned RetroArch instance samples every scheduled complete mask, produces bounded scene captures, preserves requested effective settings and keeps all private outputs within owned ignored destinations.
actual: Confirmed foreground loss before a later scene-entry mask; the mask was not sampled. A separate successful input/capture pilot failed the exact launch-config byte guard after RetroArch expanded the file before exit. History path differed from the requested destination.
errors: Collector exhausted bounded observations in the focus-loss case; exact configuration-identity guard rejected rewritten bytes in the successful capture pilot. Earlier guest fault before active entry remains a separate unclassified failure.
timeline: Reproduced during Phase06 Plan04 execution; current checkpoint source is 9f4bce03 and documentation checkpoint is 16a9be4b. Public checks passed 73/73; private frontend calibration and acceptance remain incomplete.
reproduction: Read the current Plan04 checkpoint and ignored phase06-plan04-recovery-index.json, focus-pilot2 and config-pilot indexes. Use bounded actual frontend diagnostics after source investigation; never stack frontend processes or reuse a failed result as a pass.

These symptoms are carried from the completed preceding execute checkpoint and the user's explicit request to debug them. They do not require the user to restate machine-observed evidence.

## Evidence

- timestamp: 2026-10-21
  checked: Deterministic timeout-readiness reproduction, repair and final fresh registered tests
  found: Injected four-second pre-import driver delay produced genuine outer TimeoutExpired then the same missing-fixture assertion in3.007 seconds. Ordinary original isolated test passed3.072 seconds. Test-only repair waits up to10 seconds for actual fixture PID readiness before unchanged three-second operational timeout; deliberately3.25-second startup keeps the regression deterministic. Removing that readiness barrier fails with one assertion in3.009 seconds; repaired case passes6.374 seconds. Final fresh affected CTest passed4/4 in32.56 seconds, with qualification_frontend_smoke passing9.46 seconds.
  implication: The test had a reproducible precondition race, rather than an observed orphan-cleanup failure. The exact manager-run startup delay versus early-exit cause remains unknown because its temporary child output was not retained. That failed3-pass/1-fail run remains preserved separately; the final fresh pass does not erase it. No host source changed after actual diagnostic binding.

- timestamp: 2026-10-21
  checked: Manager fresh affected CTest after routing-only changes
  found: Three tests passed; qualification_frontend_smoke failed test_outer_timeout_leaves_no_fake_frontend_behind because its PID fixture file did not exist after a three-second outer timeout. Suite took41.909 seconds and importer52.76 seconds versus earlier shorter runs. Complete failure log copied to ignored local storage.
  implication: Host repair evidence remains intact, but terminal closure is suspended pending classification of the timeout-test failure. Slow scheduling is a hypothesis, not yet a confirmed cause.

- timestamp: 2026-10-21
  checked: Final source-bound repaired frontend diagnostic and final affected tests
  found: Actual diagnostic completed in 54.63 seconds with forced different foreground before mask64, recovered owned foreground and all expected samples. Four scheduled event latenesses were 28/20/2/2 callbacks (limit64); six capture widths were 8/6/8/6/6/6 (limit12), with 238 records (limit256). Exact config bytes and destination-validated identity projection passed. Current host source hashes match recorded probe hashes. Elevated process enumeration found no remaining RetroArch instance.
  implication: Direct pinned-environment repair evidence is complete for these host defects. This single development case does not satisfy paired scene acceptance, paired-union bounds or frozen calibration.

- timestamp: 2026-10-21
  checked: Final public affected tests and behavior-level source swap
  found: Registered affected CTest passed4/4 in34.04 seconds; standalone frontend suite ran130 tests in4.379 seconds with one expected callback-executable skip. Two behavior regressions fail exact original source with two assertion failures and pass repaired source with zero errors. Original-module/repaired-module swap avoids touching unrelated working-tree edits.
  implication: Tests discriminate the delivery/config mechanisms. Registered CTest exercises the callback producer omitted in standalone mode.

- timestamp: 2026-10-21
  checked: Repaired actual pinned frontend with intentional foreground interruption
  found: First repaired invocation completed in 53.44 seconds with six captures; intentional focus loss before a later mask was observed and owned foreground was recovered. Strict launch-byte guard passed. A final source-bound rerun follows added destination validation.
  implication: The repair directly addresses observed host delivery and startup config failures without claiming scene acceptance.

- timestamp: 2026-10-21
  checked: Independent effective-setting serialization probe
  found: A throwaway invocation deliberately enabled the identified extraction writer to serialize runtime settings. All 38 requested settings, including six playlist directories and history/capture/save/cache/log destinations, preserved their requested semantics after path expansion.
  implication: Explicit directory settings prevent legacy migration outside owned destinations. Normal repaired invocations disable extraction and still require exact bytes.

- timestamp: 2026-10-21
  checked: Public regression A/B and focused registered CTest
  found: Original source fails five new tests (two assertion failures, three unavailable-new-interface errors); repaired source passes all five. Held-mask loss regression specifically fails original behavior on missing reacquisition. Registered affected tests passed 4/4 before final path-validation changes; rerun underway.
  implication: Added regressions discriminate original behavior; registered callback producer supplies the otherwise optional standalone case.

- timestamp: 2026-10-21
  checked: Exact RetroArch 69a4f0 source and fresh bounded startup A/B
  found: Asset extraction completion saves regardless of exit-save flag. Disabling extraction preserves exact launch bytes; original enabled startup expands the config. Private probe and results retained locally.
  implication: Prevent unused extraction rather than weakening the configuration identity guard.

- timestamp: 2026-10-21
  checked: Phase06 Plan04 execution checkpoint
  found: One-time focus has no later ownership readback. Private config snapshots show expansion before quit with config_save_on_exit false; screenshot path is equivalent after expansion but history destination differs.
  implication: Diagnose delivery ownership and the exact configuration mutation separately; do not label all differences harmless serialization or blame exit saving without evidence.

## Eliminated

- hypothesis: The false config_save_on_exit setting alone prevents all configuration writes.
  evidence: Launch/pre-quit/post-quit private snapshots retain false while configuration expands before quit.

## Resolution

root_cause:
  - Asset extraction completion saves configuration independently of config_save_on_exit.
  - Default playlist-directory migration replaces a history-path-only request.
  - Global keyboard posting depends on one-time foreground acquisition despite later external focus loss.
  - Outer-timeout regression starts its operational deadline before fake frontend readiness, so delayed startup can fail without exercising cleanup.
fix: Disable unused extraction, isolate all built-in playlist directories, validate owned destinations before canonicalization, and post active input to the live owned child with foreground readback and held-state reassertion on reacquisition. Separately bound timeout-test fixture startup before the unchanged real cleanup timeout; require deliberately delayed startup, actual TimeoutExpired and no surviving frontend.
verification:
  target_test: {result: pass, tests: owned foreground recovery and isolated startup configuration}
  mutation_check: {result: skipped, reason_if_skipped: no Stryker configured or installed for this Python host harness, supplemental_manual_mutation: readiness barrier removal fails one assertion and repaired case passes}
  no_op_deletion: {result: pass, deletion_justified_by_rca: true, detail: no behavior deletion; unused asset extraction disabled to prevent its demonstrated unconditional save}
  adjacent_tests: {result: pass, suites_run: [mvs_import_contract, mvs_failure_diagnostics, qualification_frontend_smoke, mvs_callback_contract], registered: 4/4, final_seconds: 32.56, retained_intermediate_manager_result: 3 pass and 1 fail}
  revert_and_reconfirm: {result: pass, bug_returned_on_revert: true, fixed_on_reapply: true, method: exact-original and repaired source modules swapped in isolated test runner; two behavioral assertions fail then pass}
  actual_frontend: {result: pass, seconds: 54.63, captures: 6, record_count: 238, maximum_capture_width: 8, maximum_mask_lateness: 28, forced_foreground_loss: true, exact_config_guard: pass}
  effective_settings: {result: pass, requested_settings: 38, method: separate throwaway extraction-enabled runtime serialization}
  guardrail_verdict: accepted
files_changed: [tests/libretro/retroarch_smoke.py, tests/libretro/test_retroarch_smoke.py, tools/mvs/qualify_local_boot.py, tests/mvs/test_mvs_qualification.py, docs/mvs-media.md, .planning/workstreams/first-playable-game/phases/06-active-title-control/06-04-REPAIR-REVIEW.md, .planning/workstreams/first-playable-game/phases/06-active-title-control/06-04-CHECKPOINT.md, .planning/workstreams/first-playable-game/STATE.md]
oracle_type: specified (owned delivery/destination contract), derived (pinned frontend source paths), implicit (clean process completion is supplementary only)

## Specialist Review

Mapped Python specialist skill: none (unavailable in installed skill catalog).
Independent focused reviewer accepted the source-grounded direction and required all six playlist directories to be isolated. Its initial diff review also required destination validation before hash projection; that validation and default/outside/duplicate negatives were added. Final independent diff review: LOOKS_GOOD, no confirmed defects. The independent reviewer confirmed scoped privacy and diff checks clean; the manager still owns its final terminal check.

## Closure scope

The manager confirmed machine-observable host-defect closure from the measured
diagnostics, public regressions and independent review. No redundant visual
approval is required for those measured outcomes under AGENTS.md/METHODOLOGY.md.
No user visual signoff occurred. This closure does not accept gameplay, complete
Plan04/Phase06, freeze calibration or close GAME-03/GAME-04. Failed evidence is
preserved. STATE.md and the Plan04 checkpoint route to
`$gsd-execute-phase 06 --ws first-playable-game`; that command has not been run.
The session is marked resolved in place for the manager's archival/commit work.

## Prevention

- Why not caught: synthetic launch tests assumed disabling exit-save covered every writer; path projection hid destination differences; input tests assumed a one-time foreground target remained owned.
- Branching why-chain: fresh sparse config defaults enable extraction, extraction completion unconditionally saves, so exit-save alone cannot preserve bytes. A history file setting without its directory takes the legacy migration branch, so every built-in directory must be explicit. External foreground change plus global HID routing loses the intended process, so posting must address the child and readback must distinguish failure from another owner.
- Recurrence guards: ActiveSceneObservationTests owned-target/reacquisition/readback/exited-child tests, exact rewrite rejection and explicit-directory config test; ImporterTests destination canonicalization test with default/outside/duplicate negatives. Existing bounded sampled-mask and capture oracles remain unchanged.
- Timeout-fixture recurrence guard: OuterTimeoutTest deliberately delays startup beyond its operational timeout, waits for bounded actual PID readiness, then requires genuine timeout and disappearance. Removing the readiness barrier is a killed manual mutation. Original manager failure and exact-trigger uncertainty remain retained.
- Limits: only the pinned macOS frontend was exercised. Carbon readback availability elsewhere remains unknown and fails closed. External focus changes while keys remain held can still invalidate observed samples; no uninterrupted-input or general platform claim is made. Plan04, calibration freeze, paired acceptance and Phase06 completion remain pending.

## Verification commands and retained local indexes

- `ctest --preset owned-debug -R '^(mvs_import_contract|mvs_failure_diagnostics|qualification_frontend_smoke|mvs_callback_contract)$' --output-on-failure --no-tests=error`
- `python3 -B -m unittest discover -s tests/libretro -p test_retroarch_smoke.py`
- Ignored local indexes/results: `local/qualification/phase06-repaired-host-probe-index.json`, `local/qualification/phase06-config-isolation-probe.json`, `local/qualification/phase06-effective-path-probe.json`, `local/qualification/phase06-host-regression-ab.json`.
- `git diff --check` passed; preservation manifest confirms all three unrelated protected files remain byte-identical. No commits or publication performed by the investigator.
- Final manager read-only manifest check: `python3 -B local/qualification/phase06-final-host-repair-check.py` prints only finite booleans and exits nonzero on any failed source binding, preservation, actual diagnostic, bounds, destination/settings, regression A/B or incomplete-plan check. All twelve checks passed after the routing-only continuation. No additional code edits or frontend invocations were needed.
- Subsequent manager check retained3/4 passing plus one timeout-fixture failure. After the test-only readiness repair, the same affected CTest command passed4/4 in32.56 seconds. `python3 -B local/qualification/phase06-timeout-readiness-ab.py` records barrier-removed failure and repaired pass; original delayed-start reproduction and manager log remain ignored. No actual frontend rerun was needed because host source hashes remain unchanged.

## Required reading and boundaries

- `.planning/PROJECT.md`
- `.planning/METHODOLOGY.md`
- `.planning/workstreams/first-playable-game/STATE.md`
- `.planning/workstreams/first-playable-game/DEVELOPMENT.md`
- `.planning/workstreams/first-playable-game/phases/06-active-title-control/06-04-CHECKPOINT.md`
- `.planning/workstreams/first-playable-game/phases/06-active-title-control/06-04-REPAIR-REVIEW.md`
- `.planning/workstreams/first-playable-game/phases/06-active-title-control/06-04-PLAN.md`
- Ignored `local/qualification/phase06-plan04-recovery-index.json` and its focus/config diagnostic indexes.

This authorized debug step finds, repairs, tests and independently reviews these defects. It does not complete Plan04, run named phase verification or start Phase07. Preserve all failed evidence and all private media-derived material locally. Complete/freeze calibration and fresh paired acceptance belong to the resumed execute step. Existing unrelated working-tree edits and historical untracked handoffs must remain unchanged. Run the supplied root pin before edits and commits. No push or publication is authorized by this debug step.
