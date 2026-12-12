---
status: verifying
trigger: Paired action/omission audio startup alignment diverges by one frame
created: 2026-11-11
updated: 2026-11-11
audit_acknowledged:
  milestone: v0.3
  at: 2026-12-12
  status: verifying
---

## Symptoms

- Frozenf3ee8962 compatibility actual67.613s and recovered strict validation pass; fresh route53.729s plus strict and audio prepare pass.
- Paired audio fails closed after147.197s: task01-parent-baseline-alignment-differs. Both child routes individually pass; source unchanged and every post-stage process set empty. No audio finalization/strict, continuation or policies ran.
- Both children report active start3,393 and parent baseline3,032. Action manual steps8 versus omission9; first step guest3,025 versus3,024; paused guest3,024 versus3,023; paused video3,024 versus3,022. Private failed receipt/outputs identify all exact fields.
- Expected: matched setup and upstream guest input history precede the intentionally different action/omission window. Incidental host scheduling must not change START release or any required paired baseline.

## Current Focus

bug_class: concurrency (host pause completion order versus guest progress)
hypothesis: exact equality of asynchronous neutral-pause transport facts rejects equivalent BSV setup; the continuous fixed-row BSV independently fixes all input release rows
next_action: parent independently reviews the settled diff, refreshes source bindings and runs fresh ordered frontend actuals; worker performs no launches, commits or archive
test: completed isolated HEAD RED, fixed focused GREEN, full affected suites, explicit unsafe-seam mutants and static diff checks
expecting: generated repair is ready for parent acceptance; source-qualified actual paired audio and later continuation remain pending and are not inferred from Python checks
reasoning_checkpoint:
  hypothesis: task01_baseline_alignment compares host scheduling metadata as guest identity, even though both children run identical fixed-row BSV prefixes
  confirming_evidence:
    - retained selector BSV digests/schedules and all selector event rows match; BSVRouteInputs.set_mask is validation-only and selector replay runs continuously to natural EOF
    - all3392 pre-active rows match exactly including masks, elapsed cycles, callback counts and chip fields; all2750938 stereo frames of setup PCM match exactly
    - real alignment permits variable bounded neutral-pause positions then steps to3032; child strict validation already enforces every neutral alignment row
  falsification_test: differing pause latency changes any setup mask/cycle/chip/count/PCM byte, or the actual paired wiring sends HALT before selector EOF
  fix_rationale: retain individual strict alignment validation and all transport facts, compare guest-coordinate invariants across children, and require complete reopened setup rows/raw PCM equality rather than treating asynchronous transport facts as machine identity
  blind_spots: no frontend launch allowed for this worker; parent owns refreshed source-bound actual evidence
  candidate_causes:
    - code: broad paired identity comparison includes asynchronous pause metadata
    - code: HALT releases START early in generic compatibility startup (absent from LB2 paired lane)
    - environment: host scheduling varies valid pause completion by one frame
    - data: shifted selector bytes or divergent sampled/callback history
  and_gate: yes; valid host latency differs and paired code wrongly promotes its transport metadata into guest identity

## Scope and authority

Worker owns tests/libretro/retroarch_smoke.py, tests/libretro/test_retroarch_smoke.py, directly required tools/mvs/qualify_local_lb2.py and tests/libretro/test_lb2_frontend.py plus this record/ignored diagnostics. Parent owns commits/global planning/source bindings/witness/frontend actuals and any runtime C changes. Shared codebase: preserve others and all accepted fixes. No frontend/native launch, foreground/input/permissions/CUA, core/profile/pacing/cap change. Do not waive exact baseline comparison based on matching end coordinates; prove upstream guest input/state equivalence first. If setup is not explicitly frozen, distinguish host bookkeeping from behavioral setup by primary contract, rather than inventing a new target. Any necessary actual evidence gets fresh roots and original strict validators. No user action needed for this in-scope diagnosis.

## Evidence

- checked: Phase09 Plan09-05, run_route startup/selector wiring and BSVRouteInputs
  found: both children use identical continuous input-only BSV, natural EOF at3392; adapter set_mask never mutates the replay and no selector HALT is sent. Generic smoke START/HALT startup is a separate compatibility consumer.
  implication: this3022 neutral pause cannot change START release in the paired LB2 lane.
- checked: retained failed action/omission complete owned logs and validated recording extraction
  found: rows1..3392 exactly equal including all masks, elapsed_cycles, audio_frames and chip fields; full pre-active PCM equals across2750938 stereo frames. Only pause guest/video, first step and step count differ in alignment.
  implication: observed failure is transport metadata equality; matching end coordinates alone were not used to infer upstream equivalence.
- checked: debug KB and localization
  found: no matching resolved pattern; SBFL skipped because no per-test coverage. Concurrency atomicity/order/deadlock checklist finds variable completion ordering feeding broad equality, no shared read-modify-write or deadlock.
  implication: deterministic latency differentiation is the useful experiment.
- checked: causal regression on unchanged runtime and isolated HEAD restore
  found: real run_route startup, all14 selector events, actual replay encoder/CLI argument, independent BSV decoder, real neutral-pause waiter and real baseline alignment produce identical complete setup history for pause1/2; strict paired validator fails task01-parent-baseline-alignment-differs. Baseline RED and isolated original-HEAD restore RED are retained in build/phase09/paired-start-alignment.
  implication: the broad transport equality is causally sufficient; no guessed runtime or START fix is needed.
- checked: repaired focused regression and independent negatives
  found: four focused tests pass; changed early START, elapsed cycles, chip clock and redistributed setup callback counts fail the new history gate; changed first/last setup PCM bytes fail the new PCM gate; malformed schema/step arithmetic/baseline still fail child strict validation.
  implication: acceptance requires complete input/time/chip/count/raw PCM agreement, not matching end coordinates or weakened status evidence.
- checked: full LB2 suite
  found:242 tests pass in6.931s; initial smoke invocation used module notation incompatible with its local import path, then corrected to the existing script entrypoint. No frontend/native launch occurred.
  implication: affected route/audio/continuation/native negative controls remain green; smoke suite is pending.
- checked: full smoke suite and final focused fixed reapplication
  found:364 smoke tests pass in19.307s with one existing original-callback-trace/local-integration skip. Final four focused tests pass in1.496s. git diff --check is clean. Full suites ran once after the source change; no duplicate broad reruns were needed.
  implication: adjacent smoke, native/input/audio/continuation controls are preserved. This is generated harness evidence, not actual frontend qualification.
- checked: three isolated seam mutants
  found: deleting setup-history comparison or setup-PCM comparison makes its dedicated negative regression fail because no QualificationError is raised; mutating BSVRouteInputs neutral release to HALT_REPLAY makes the real startup regression fail guest-frame-input-sequence-diverged at the first selector row. Each mutant is killed; settled source is untouched by isolated module execution.
  implication: new gates and actual BSV startup wiring are independently exercised; early release cannot be hidden by matching end coordinates.
- checked: complete paired consumer/ancestry audit and cost
  found: alignment field consumers are producer, child strict validator and paired validator only. task01_audio_start_binding reopens source-qualified parent identity/receipt/captures; child strict validation binds exact selector timeline, actual replay bytes, natural EOF and native compatibility witnesses through the existing separate gates. The paired fix retains all14 alignment fields and each child's schema/arithmetic/neutral checks. Only ten invariant fields are compared across children; four valid variable pause transport facts remain individually checked and retained.
  implication: no schema migration, core/pin/config/pacing/cap/input/window/native/control change. Complete pre-active comparison excludes active_start exactly and ties PCM boundary to sum(audio_frames) for rows1..active_start-1. Active-window count-distribution policy is unchanged. No new files or frontend work; memoryview avoids copying setup PCM, retaining first recording (about12MB max by existing frame/audio caps) plus its parsed setup rows until the second comparison. Memory/runtime delta is an estimate, not a benchmark.

## Eliminated

- hypothesis: paired setup HALT releases START on a varying row
  evidence: paired route is continuous fixed-row BSV, not generic _run_process_local_startup; all actual masks and setup PCM match.
- hypothesis: differing BSV bytes or sampled setup/callback history causes this mismatch
  evidence: selector digests/schedules and all complete setup rows and PCM match exactly.

## Resolution

root_cause: valid host-dependent neutral-pause completion changes four transport facts; paired strict validation incorrectly compares those facts as guest identity despite identical fixed-row continuous BSV input histories and setup outputs
fix: retain each child's exact alignment schema/arithmetic/neutral-row contract and ten shared guest-coordinate fields; additionally compare every pre-active setup row and complete raw PCM prefix tied to cumulative callback counts
oracle_type: specified (Plan09-05 requires identical setup apart from selected action, fixed selector/input timeline, exact PCM and independent native controls)
verification:
  target_test: {result: pass, log: build/phase09/paired-start-alignment/fixed-green.log, tests: 4, seconds: 1.496}
  mutation_check: {result: pass, tool: isolated Python module seam mutants, stryker: skipped because no Python Stryker configuration exists, mutant_killed: true, log: build/phase09/paired-start-alignment/mutants.json, mutants: [history-gate-deleted, pcm-gate-deleted, selector-release-halts-replay]}
  no_op_deletion: {result: pass, deletion_justified_by_rca: true, detail: replaces host transport equality with ten guest invariants plus complete setup rows and raw PCM equality; no input/output/native assertion removed}
  adjacent_tests: {result: pass, suites_run: [tests/libretro/test_lb2_frontend.py, tests/libretro/test_retroarch_smoke.py], logs: [build/phase09/paired-start-alignment/lb2-suite.log, build/phase09/paired-start-alignment/smoke-suite.log], results: [242 pass in6.931s, 364 pass with1 existing skip in19.307s]}
  revert_and_reconfirm: {result: pass, bug_returned_on_revert: true, fixed_on_reapply: true, method: execute original HEAD module in isolated process; do not mutate shared source, red_logs: [build/phase09/paired-start-alignment/baseline-red.log, build/phase09/paired-start-alignment/revert-red.log], green_log: build/phase09/paired-start-alignment/fixed-green.log}
  static_diff: {result: pass, command: git diff --check}
  guardrail_verdict: accepted (bounded harness repair only)
  actual_frontend: pending parent independent review/source freeze/fresh ordered actuals; no native or frontend launched by worker
files_changed: [tools/mvs/qualify_local_lb2.py, tests/libretro/test_lb2_frontend.py]

Code references: tools/mvs/qualify_local_lb2.py:1229 producer; :1308 existing child contract; :9008 invariant fields; :9071 exact setup interval. tests/libretro/test_lb2_frontend.py:6723 actual startup model; :6901 causal regression; :6924 input/cycle/chip/count controls; :6954 first/last setup PCM controls; :6986 schema/arithmetic/baseline controls.

Session remains verifying, unarchived and uncommitted. No user action is needed: parent owns independent review, binding refresh and actual qualification. No phase or milestone completion is claimed. Retained failed actuals are unchanged and remain failed.
