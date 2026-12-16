---
status: resolved
trigger: "Phase06 Plan04 interval-only composition oracle --ws first-playable-game"
created: 2026-10-22
updated: 2026-10-22
---

## Current Focus

hypothesis: Two demonstrated failure mechanisms for the inspected pair — variable host-driven setup input timing changes the later player pose even at equal submitted-video sequences; asynchronous screenshot capture additionally admits different animation phases at one nominal target.
test: Approved isolated replay helper, frontend integration and documentation implemented; focused causal/helper checks, retained six-capture replay and final independent review pass.
expecting: A fixed player golden remains unsuitable without deterministic complete setup and capture, or a changed frontend composition claim.
bug_class: heisenbug-mandelbug
candidate_causes:
  - code: exact player digest indexed by a nominal target while setup sampling and screenshots are host-driven
  - environment: frontend input delivery and asynchronous screenshot completion select different guest boundaries
  - data: actual changed player/composition pixels at equal complete emulated inputs
and_gate: not a necessary conjunction — either demonstrated mechanism can invalidate a fixed nominal-target golden; a repair must address both observed mechanisms or explicitly change that oracle claim
next_action: Pause at the debug boundary. Resume Plan06-04 Task02 with `$gsd-execute-phase 06 --ws first-playable-game`; perform source-current calibration/freeze/acceptance there, without rebinding failed receipts. Plan06-04 and Phase06 remain incomplete.

reasoning_checkpoint:
  hypothesis: A nominal-target golden is invalid because actual input history and screenshot submission can vary; replaying actual sampled inputs and checking complete submitted RGB addresses both demonstrated mechanisms.
  confirming_evidence:
    - Identical-artifact replay matched both inspected original screenshots within their recorded intervals.
    - Equalizing only Coin1 onset matched the paired player crop across the inspected overlapping sequence range.
  falsification_test: A complete correctly bound replay produces no screenshot match inside the admitted interval, or a hostile changed screenshot/history/identity is accepted.
  fix_rationale: Keep actual frontend keyboard/video observations; replace frontend fixed-phase composition with correlated full-frame transfer evidence while retaining native exact composition and original renderer regressions.
  blind_spots: Prior diagnosis covers one pair/range; replay shares renderer ancestry and cannot independently detect a shared renderer error; private ctypes prototype lacks callback/completeness hardening.
  candidate_causes:
    - code: nominal-target fixed dynamic digest
    - environment: sampled setup timing and asynchronous screenshot phase
  and_gate: not a necessary conjunction; either mechanism invalidates the prior golden, and actual-history replay plus interval candidate matching addresses both.

User approved replay-bound oracle implementation at the resumed checkpoint. This supersedes the pending decision below; no repeated approval is needed for this repair. Full calibration/freeze/acceptance remains the later execute step.

### Decision checkpoint

| Alternative | Claim and cost |
|---|---|
| Replay every recorded sampled-input transition through the identical core or a native consumer, then compare complete screenshot RGB against every candidate submission | Approved and implemented. Retains actual frontend input and video. Report all matching submissions; identical repeated frames do not prove a unique sequence. Native exact composition and original compositor regressions own renderer correctness; replay establishes frontend transfer at an admitted matching submission. Source repair is verified; fresh calibration/freeze/acceptance remains execute work. |
| Deterministic complete setup/action scheduling and selected-submission capture in an observation-only adapter mode | Strong temporal alternative without native/public ABI changes, but materially expands the diagnostic path. Scripted adapter input cannot substitute for actual frontend keyboard mapping evidence; retain a separate mapping check. Exact capture provenance alone does not repair differing earlier inputs. |
| Phase-independent actor presence/identity/trajectory oracle | Changes layer coverage most directly and lacks independently justified acceptance boundaries here. Do not implement or weaken the present predicate under routine repair authority. |

No fourth golden, hash tolerance, threshold relaxation, failed-report rebinding or new acceptance is proposed. A replay model shares implementation ancestry and is not independent hardware truth. Before adopting it, demonstrate hostile-frame/missing-candidate/input-history/identity negatives and retain the native layer assertions and original overlap/transparency regressions.

## Symptoms

expected: The frontend composition oracle should consistently validate the supported scene and fail actual composition defects, with capture phase and oracle ancestry explicit.
actual: Latest complete ten-role, sixty-capture calibration passes temporal alignment and all seven causal/scene predicates but fails only the animated player exact crop; the three fixed references match. Paired neutral captures differ despite overlapping successful-video intervals.
errors: Composition and aggregate fail; exact screenshot frame is unknown. No renderer defect is established.
timeline: Repeated complete frontend campaigns at maintained source c31014f8 exposed moving projectile, scenery, timer and finally initial player phase instability. Three prospective calibration-only reference corrections were preserved and failed to establish acceptance; execute escalated at fb518f6d.
reproduction: Read the latest failed calibration through ignored local/qualification/phase06-current-execute-index.json key timer_free_failed_calibration_report; replay its exact player reference and paired neutral captures, then exercise the maintained frontend collector with bounded synthetic and private diagnostics as necessary.

## Evidence

- timestamp: 2026-10-22
  checked: Current canonical STATE, oracle decision, retained execute checkpoint and repository status.
  found: Plans06-01 through06-03 complete;06-04 Task02 and final closeout incomplete. Frontend unfrozen, GAME-03/GAME-04 pending, T-06-12 high-open. No source fix or fourth golden is justified by existing evidence alone.
  implication: This named debug step investigates and repairs the oracle where supported; it does not auto-chain execute, phase verification, UAT or shipping.

- timestamp: 2026-10-22
  checked: Collector, evaluator, libretro adapter and retained current calibration input records.
  found: F8 snapshots bind only a successful-video interval; evaluator nevertheless compares a dynamic player crop to one nominal-target digest. The C adapter submits one frame per retro_run and records every changed sampled mask. First paired origins are equal with matching setup and warmup sample sequences.
  implication: Identical-artifact deterministic callback replay can test byte-level submitted-frame ancestry cheaply before any oracle claim change. SBFL skipped: no failing per-test coverage spectrum; flaky GUI spectrum would not establish causality. Knowledge base has no equal-phase composition resolution.

- timestamp: 2026-10-22
  checked: Identical-artifact replay of two retained runs, full RGB equality over their first capture intervals.
  found: Action screenshot matches three identical submitted frames; control screenshot matches exactly one. No overlapping equal-sequence submissions are identical. Coin1 onset differs, although release, Start and warmup transitions match. Earlier matching-setup shorthand was disproved by complete S records.
  implication: Capture latency is not the sole cause. Test the Coin1 onset difference independently before choosing a correction. Private agent-authored harness/result remain ignored; no renderer or oracle source change.

- timestamp: 2026-10-22
  checked: First counterfactual replay postprocessing.
  found: Emulation completed, but result summarization failed with KeyError because prior JSON sequence keys are strings. No counterfactual verdict or guest failure was established.
  implication: Corrected the private diagnostic lookup and repeat only the bounded counterfactual; original two-run evidence remains unchanged.

- timestamp: 2026-10-22
  checked: Corrected single-variable counterfactual replay through the identical core artifact.
  found: Matching only Coin1 onset makes the player crop match its paired replay at every overlapping exact submitted sequence. Original full-frame screenshots were already matched within their measured intervals.
  implication: Both earlier setup-input variation and asynchronous capture must be handled. Root cause is confirmed; changing oracle claim ownership requires an architecture decision. No public implementation changed, and private harness/results remain ignored.

## Eliminated

- hypothesis: Screenshot latency alone explains the paired player mismatch.
  evidence: Original equal-sequence replay submissions differ; equalizing only the earlier Coin1 onset makes player crops match at every overlapping sequence.
  timestamp: 2026-10-22
- hypothesis: Equal active origins and warmup transitions establish equal complete setup inputs.
  evidence: Complete S records show different Coin1 onset before the shared Start/warmup boundaries.
  timestamp: 2026-10-22

## Resolution

root_cause:
  - Complete host-driven setup inputs differ between nominally paired runs; equal active origins, later warmup inputs and submitted sequences do not imply equal guest state or player pose.
  - Asynchronous frontend screenshots span multiple successful submissions, while the evaluator applies one dynamic player crop digest at a nominal target without exact phase provenance.
fix: Implemented approved correlated complete-RGB frontend transfer oracle using actual recorded sampled inputs, bounded isolated replay and every admitted candidate; native exact composition and original renderer tests remain unchanged. Explicit source-bound policy replaces frontend fixed nominal-target crop digests prospectively.
verification:
  identical_artifact_replay: Two original retained screenshots match complete RGB submissions inside their recorded intervals; one maps to multiple identical submissions and the other uniquely.
  equal_sequence_comparison: Original paired submissions differ across every overlapping candidate sequence.
  counterfactual: Changing only the control Coin1 onset to match its pair reproduces the paired player crop at every overlapping exact sequence; the original control screenshot no longer matches the counterfactual full frames.
  target_test: {result: pass, suites: "21 focused Phase06 tests and 11 replay helper tests"}
  mutation_check: {result: pass, method: "one manually seeded source mutant bypassing complete-RGB mismatch rejection was killed by the driving regression; restored source passes", stryker: "not configured"}
  no_op_deletion: {result: pass, deletion_justified_by_rca: true, rationale: "user approved replacing invalid frontend fixed-phase references with stricter complete RGB transfer; native composition and every causal threshold remain"}
  adjacent_tests: {result: pass, suites_run: "registered native synthetic/import/callback3/3; registered input-observation/frontend-smoke/replay3/3"}
  revert_and_reconfirm: {result: pass, bug_returned_on_revert: true, fixed_on_reapply: true, method: "restored prior frontend fixed-reference behavior causes new integration regression failure; reapplied replay integration passes"}
  independent_review: {result: pass, findings: "positive frozen-calibration fixture and receipt source binding follow-ups repaired; final reviewer reports no new concrete defect"}
  focused_private_diagnostic: {result: pass, captures: 6, scope: "one retained actual frontend invocation; complete RGB matches admitted submissions at final helper source; no fresh acceptance or unique phase claim"}
  public_content: {result: pass, scope: "eight owned changed files; detector negative only, no history/archive scan or new dependency/fixture rights claim"}
  guardrail_verdict: accepted
  limits: Source repair verified. No renderer defect, unique actual screenshot sequence, fresh frontend acceptance, Plan06-04 completion or Phase06 acceptance is established. Changed evaluator/source identities invalidate old source-bound evidence; resumed execute owns fresh qualification.
files_changed:
  - tools/mvs/frontend_replay.py
  - tools/mvs/qualify_local_boot.py
  - tests/libretro/test_frontend_replay.py
  - tests/mvs/test_mvs_qualification.py
  - CMakeLists.txt
  - docs/mvs-media.md
  - .planning/workstreams/first-playable-game/phases/06-active-title-control/06-04-ORACLE-DECISION.md

## Independent Review

Read-only independent review supports the diagnosis for the inspected pair and overlapping sequence range. Complete recorded transitions before the first capture differ only in Coin1 onset; sample/video sequence counts agree in this prefix. The counterfactual does not establish the cause of every historical reference failure.

The current ignored harness was edited from the original two-run replay into the counterfactual. Its original result remains retained, but the current script alone does not reproduce the original loop. Preserve identifiable diagnostic versions before adopting this as reusable qualification machinery. The failed summarizer established neither a guest failure nor a counterfactual verdict.

Recommended replay comparison is a correlated frontend transfer oracle: complete RGB agreement establishes at least one admitted matching submission, not independently correct composition or a unique actual phase. Repeated identical frames must report every match. Keep native composition assertions, original overlap/transparency regressions, actual keyboard mapping evidence and all causal predicates mandatory.

Required negatives before adoption: changed RGB bytes outside existing crops, channel/geometry/pitch errors; matches outside the interval, missing candidates and incomplete generation; duplicate identical matches; malformed or incomplete input history and sample/video divergence; wrong artifact/media/configuration/invocation identities and stale results; callback exceptions, null video, execution failures and truncation. The private ctypes diagnostic needs explicit callback-exception propagation and candidate-completeness checks. Demonstrate that independent composition checks detect a shared renderer defect even when replay transfer agrees.

Historical checkpoint disposition: the user subsequently approved replay-bound oracle implementation. The source repair is verified under the answered checkpoint; no repeated architecture approval is pending.

## Repair Evidence

- timestamp: 2026-10-22
  checked: Approved helper, evaluator integration, registered affected tests and one retained real invocation.
  found: Focused Phase06 integration21/21 and helper10/10 pass; registered input-observation/frontend-smoke/replay checks3/3 pass. Hardened replay matches complete RGB for all six captures in one retained invocation. Prior frontend-reference behavior fails the new regression, reapplied repair passes. No unique phase or new acceptance claimed.
  implication: Independent review requested a positive complete frozen-calibration fixture and explicit receipt-level source binding. The ten-role synthetic fixture now passes real validators and rejects missing/stale replay, failed causal predicates and legacy policy; source-binding hardening is in progress.

- timestamp: 2026-10-22
  checked: Independent review follow-ups and adjacent registered verification.
  found: Added receipt-level helper/collector/evaluator source binding and unavailable-source rejection; all11 helper tests and21 Phase06 tests pass. Registered native synthetic/import/callback checks3/3 pass; existing frontend/input/replay checks3/3 pass. Scoped eight-file public-content detector reports no findings; diff check passes.
  implication: Source binding strengthens standalone retained-receipt validation; review did not establish an aggregate stale-report bypass. No dependencies or imported assets added. Final re-review and current-source private diagnostic remain pending, and all historical failures stay unchanged.

- timestamp: 2026-10-22
  checked: Final source-bound replay diagnostic and independent repair re-review.
  found: All six captures in one unchanged retained invocation match complete RGB at admitted submissions with final helper source binding. Final reviewer found no new concrete correctness/security defect. Post-final-code focused Phase06 tests21/21, helper tests11/11 and affected registered checks3/3 pass; adjacent native checks3/3 pass. The complete-RGB bypass mutant is killed and restored source passes.
  implication: The bounded source repair is resolved. This is not fresh frontend calibration, freeze, acceptance, Plan06-04 completion or Phase06 acceptance.

## Prevention

Investigation cycles: 2. Implementation/review cycles: 2. One counterfactual diagnostic required a rerun after a JSON-key postprocessing failure; the failed result remains retained.

Why not caught: Existing tests checked interval binding and fixed composition separately without exercising variable complete input history against dynamic screenshot phases.

Guard: Full-RGB replay regressions, callback/error/source-binding negatives and a complete ten-role frozen-calibration validator fixture. Native/original composition checks retain independent renderer-correctness ownership.
