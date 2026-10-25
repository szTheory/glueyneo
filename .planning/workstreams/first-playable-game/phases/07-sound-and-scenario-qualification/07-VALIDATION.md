---
phase: "07"
slug: "sound-and-scenario-qualification"
status: validated
nyquist_compliant: false
wave_0_complete: true
created: "2026-10-23"
---

# Phase 07 — Validation Strategy

Execution audit: seven plans/seventeen tasks across five waves are complete.
Every development task has passing automated machine evidence. SND-04's physical
audibility/recognition criterion remains one explicit human-only residual, so
`nyquist_compliant` stays false; automated scope is not presented as full
requirement acceptance. No missing automated implementation test was waived.
Original planning versions and unsuccessful execution results remain in history.

## Test Infrastructure

| Property | Value |
|---|---|
| Framework | Existing CTest, Unity and Python contract tests |
| Config | CMakeLists.txt and CMakePresets.json |
| Configure/build | `cmake --preset owned-debug && cmake --build --preset owned-debug` |
| Existing quick run | `ctest --preset owned-debug -R '^(mvs_board_behavior|mvs_callback_contract|libretro_callback)$' --output-on-failure --no-tests=error` |
| Full suite | `ctest --preset owned-debug --output-on-failure --no-tests=error` |
| Sanitizers | Existing sdk-asan-ubsan preset; select changed seams and report unavailable race checks explicitly |
| Runtime | Current owned79/79:178.10s; immutable public61/61:156.147s CTest lane; reviewed visual continuation1312.904s; distinct workloads, not emulator throughput |

## Sampling Rate

- After each task, run its focused automated verification; no three consecutive
  tasks may lack automated checks.
- After each plan wave, run affected integration/regression checks. Run the full
  suite at final integration and before named verification.
- Measure feedback latency during execution. Keep focused public checks within
  a proposed 120-second budget; private bounded frontend campaigns run separately.
- Use checked per-invocation emulated execution/output/resource limits, without
  lifetime quotas or per-run admission machinery.

## Per-Task Verification Map

Commands retain their task failure directions. Source-bound execution outcomes
are in the matching SUMMARY; configure/build alone is not a behavioral pass.
The final full owned79/79 suite and clean public61/61 lane cover current code;
prior sanitizer/native boundaries retain their explicitly recorded identities.
For Plan05, the canonical all-fresh command is shown for reproducibility, but
actual final collection was the reviewed composition of four current actual audio
traces and ten fresh visual roles. It is not mislabeled a canonical14-window run.

| Task | Wave | Requirements | Threat refs | Automated command | Setup / assertion | Machine result |
|---|---|---|---|---|---|---|
| 07-01-01 | 1 | SND-03, QUAL-01 | T-07-01 | `cmake --preset owned-debug && cmake --build --preset owned-debug && ctest --preset owned-debug -R '^(mvs_board_behavior\|mvs_callback_contract)$' --output-on-failure --no-tests=error` | Existing target gains original guest-to-PCM tracer, independent tone/key-off controls and event-derived capacity proof before verification. | pass |
| 07-01-02 | 1 | SND-03 | T-07-01 | `python3 tests/audio/test_design_mvs_pcm.py && cmake --build --preset owned-debug && ctest --preset owned-debug -R '^mvs_board_behavior$' --output-on-failure --no-tests=error` | New Python files created by this task; independent response/math precede acceptance, wrong conversion/routing controls discriminate. | pass |
| 07-01-03 | 1 | QUAL-01 | T-07-01, T-07-02, T-07-03 | `cmake --preset sdk-asan-ubsan && cmake --build --preset sdk-asan-ubsan && ctest --preset sdk-asan-ubsan -R '^(mvs_board_behavior\|mvs_callback_contract\|mvs_import_contract\|mvs_failure_diagnostics)$' --output-on-failure --no-tests=error` | Guard bytes, mutation-free preflight rejection, bounded discard, partial progress and stale-PCM lifecycle checks. | pass |
| 07-02-01 | 2 | SND-03, QUAL-01 | T-07-04 | `cmake --preset owned-debug && cmake --build --preset owned-debug && ctest --preset owned-debug -R '^(public_sound_fixture\|libretro_audio_contract\|libretro_callback)$' --output-on-failure --no-tests=error` | This task creates/registers both new sound targets and source-built artifact; Plan01 API/query prerequisite. | pass |
| 07-02-02 | 2 | SND-03, QUAL-01 | T-07-04, T-07-05 | `cmake --build --preset owned-debug && ctest --preset owned-debug -R '^(public_sound_fixture\|libretro_audio_contract\|mvs_callback_contract\|public_guest_contract\|public_guest_trace\|public_guest_negative_left\|public_guest_negative_none)$' --output-on-failure --no-tests=error` | Same-boundary samples/video/input, causal guest controls, full/short/zero batch, fallback and silent GNFX. | pass |
| 07-02-03 | 2 | SND-03, QUAL-01 | T-07-06 | `cmake --build --preset owned-debug && ctest --preset owned-debug -R '^(public_sound_fixture\|public_guest_contract\|public_guest_trace\|public_guest_negative_left\|public_guest_negative_none)$' --output-on-failure --no-tests=error` | Task adds rights/recipe assertions to new fixture consumer; original source ancestry distinct from emulator expectations. | pass |
| 07-03-01 | 3 | API-06, QUAL-01 | T-07-07 | `cmake --preset owned-debug && cmake --build --preset owned-debug && ctest --preset owned-debug -R '^(mvs_board_behavior\|sdk_isolation)$' --output-on-failure --no-tests=error` | Equal actual event boundaries, distinguishable baselines, real overlapping workers, PCM/video/guest equality. | pass |
| 07-03-02 | 3 | API-06, QUAL-01 | T-07-07, T-07-08 | `cmake --preset sdk-asan-ubsan && cmake --build --preset sdk-asan-ubsan && ctest --preset sdk-asan-ubsan -R '^(mvs_board_behavior\|sdk_isolation\|sdk_lifecycle\|mvs_failure_diagnostics)$' --output-on-failure --no-tests=error` | Peer reset/unload/failure/destruction; race availability attempt recorded separately without claiming absent evidence. | pass |
| 07-04-01 | 3 | SND-04, QUAL-02 | T-07-09, T-07-11 | `cmake --preset owned-debug && cmake --build --preset owned-debug && ctest --preset owned-debug -R '^qualification_runner$' --output-on-failure --no-tests=error` | Existing synthetic runner cases extended; creates/tests --sound-contract before private command. | pass |
| 07-04-01 | 3 | SND-04, QUAL-02 | T-07-09, T-07-11 | `python3 tools/mvs/qualify_local_boot.py --active-scene calibrate --scene-contract local/qualification/phase06-contract.json --sound-contract local/qualification/phase07-sound-contract.json` | Execute only; existing ignored selected media/accepted scene contract required. Creates private sound contract/window. Missing inputs block only private lane. | pass |
| 07-04-02 | 3 | SND-03, SND-04 | T-07-09, T-07-11 | `cmake --build --preset owned-debug && ctest --preset owned-debug -R '^(ym2610_admission\|public_sound_fixture\|qualification_runner)$' --output-on-failure --no-tests=error` | Focused required-family original cases, native/converted independent expectations, wrong sample/pitch/pan and timer/bank controls. | pass |
| 07-04-03 | 3 | SND-04, QUAL-02 | T-07-09, T-07-10, T-07-11 | `cmake --build --preset owned-debug && ctest --preset owned-debug -R '^qualification_runner$' --output-on-failure --no-tests=error` | Synthetic stale/mutated/missing/empty/one-frame PCM and causal-control rejection. | pass |
| 07-04-03 | 3 | SND-04, QUAL-02 | T-07-09, T-07-10 | `python3 tools/mvs/qualify_local_boot.py --active-scene native --scene-contract local/qualification/phase06-contract.json --sound-contract local/qualification/phase07-sound-contract.json` | Execute only; freeze sound windows/controls before fresh acceptance; private source/media/evaluator/schedule identities and before/after freshness. | pass |
| 07-05-01 | 4 | SND-04, QUAL-02 | T-07-12, T-07-13, T-07-14 | `python3 tests/libretro/test_retroarch_smoke.py && ctest --preset owned-debug -R '^qualification_runner$' --output-on-failure --no-tests=error` | Synthetic stage/format/route/capture tests precede actual frontend. | pass; listening criterion separate |
| 07-05-01 | 4 | SND-04, QUAL-02 | T-07-12, T-07-13, T-07-14 | `python3 tools/mvs/qualify_local_boot.py --active-scene frontend --scene-contract local/qualification/phase06-contract.json --sound-contract local/qualification/phase07-sound-contract.json` | Execute only; pinned actual frontend plus ignored scene/sound contracts. Inspect real recorder/driver availability; no config-only playback pass. | pass; listening criterion separate |
| 07-05-02 | 4 | SND-04, QUAL-02, QUAL-04 | T-07-12, T-07-13 | `python3 tests/libretro/test_frontend_replay.py && ctest --preset owned-debug -R '^(qualification_runner\|qualification_frontend_smoke\|qualification_frontend_replay)$' --output-on-failure --no-tests=error` | Stage-specific muted/disabled controls and stale replay rejection. | pass; listening criterion separate |
| 07-05-02 | 4 | SND-04, QUAL-02, QUAL-04 | T-07-12, T-07-13 | `python3 tools/mvs/qualify_local_boot.py --active-scene frontend --scene-contract local/qualification/phase06-contract.json --sound-contract local/qualification/phase07-sound-contract.json` | Fresh frozen paired acquisition; actual-route evidence separate from hearing/recognizability; residual remains explicit. | pass; listening criterion separate |
| 07-06-01 | 4 | QUAL-01 | T-07-15 | `cmake --preset owned-debug && cmake --build --preset owned-debug && ctest --preset owned-debug -R '^sdk_package_(build\|consumers)_(static\|shared)$' --output-on-failure --no-tests=error` | Task creates installed C sound consumer and package dependencies before running; static/shared/relocation and old consumer linkage. | pass |
| 07-06-02 | 4 | QUAL-01 | T-07-16 | `cmake --preset owned-debug && cmake --build --preset owned-debug && ctest --preset owned-debug --output-on-failure --no-tests=error` | Public sound, malformed/lifecycle/fuzz and retained SDK integration; sanitizer focused checks also remain in prior tasks. | pass |
| 07-06-02 | 4 | QUAL-01 | T-07-16 | `python3 tools/verify_playable.py --clean --headless` | Authorized implementation commits must contain new tests before existing committed-source clean snapshot runs. No private inputs. | pass |
| 07-06-02 | 4 | QUAL-01 | T-07-16 | `cmake --preset sdk-asan-ubsan && cmake --build --preset sdk-asan-ubsan && ctest --preset sdk-asan-ubsan -R '^(mvs_audio_call_corpus\|mvs_import_fuzz_corpus)$' --output-on-failure --no-tests=error` | Task creates/registers real native-frame-call corpus before invocation; requires nonzero successful/rejected calls and canary/continuation assertions under sanitizers. | pass |
| 07-07-01 | 5 | QUAL-01, QUAL-04 | T-07-18 | `cmake --preset owned-debug && cmake --build --preset owned-debug && ctest --preset owned-debug -R '^sdk_package_(build\|consumers)_(static\|shared)$' --output-on-failure --no-tests=error && python3 tools/verify_playable.py --check-docs` | Real documented installed static/shared consumer reaches qualified PCM; examples/ownership and exact-text checks agree. | pass |
| 07-07-02 | 5 | QUAL-04 | T-07-17, T-07-18 | `python3 tools/verify_playable.py --check-docs` | Reconciled exact-text validators/examples, independent implementation/security review; no blocked finding silently passed. | pass |

T-07-SC is reserved in every plan: no new dependency install is selected;
any changed package decision invokes the installed legitimacy gate first.
Other threat IDs T-07-01 through T-07-18 are phase-unique. Every command fails
on a nonzero exit and each CTest command uses --no-tests=error; Python checks
must run nonzero test counts. New per-case denominators and durations are
recorded during execution, not asserted from planning.

## Wave 0 Requirements

These are production tracer/expansion tasks across the plans, not a separate
horizontal infrastructure project. The first useful native guest result is
07-01-01, before private report tooling. New sound CTest registrations are
created in 07-02-01; prior tasks extend existing mvs_board_behavior.

- [x] 07-01-01, 07-02-01/03: Original source-built MVS sound guest and rights/oracle recipe.
- [x] 07-01-01/02: Independent signal/converter specification fixed before acceptance;80 taps selected from measured candidates, with scoped source/arithmetic ancestry.
- [x] 07-01-01/03: Native API bounds including all supported event overshoot/carry, failure atomicity, reset and bounded discard.
- [x] 07-02-01/02: Libretro native parity, batch/fallback and zero/short consumption.
- [x] 07-03-01/02: Actual-boundary partitions/interleaving/real overlap and lifecycle isolation.
- [x] 07-04 and 07-05: Private PCM/scenario/frontend evaluator and stale-evidence rejection.
- [x] 07-06: Static/shared installed C sound consumer, actual native-frame-call corpus and public clean-tree/CI integration.
- [x] 07-07: Documented installed sound procedure reaches real PCM, exact claims and independent review.

## Planning assumptions and source coverage

07-06-PLAN.md carries the four-source GOAL/REQ/RESEARCH/CONTEXT audit.
It references the seven-plan set; COVERAGE.md records external libretro integration and reasoned opt-outs. Task 07-01-01 freezes response/routing/arithmetic and exact converter parameters before runtime PCM observation and accepts a real passing tracer; 07-01-02 independently rechecks/extracts that contract. Task 07-06-02 creates mvs_audio_call_corpus and requires nonzero successful/rejected gn_mvs_advance_frame_v1 call counts on loaded original MVS instances, preserving import fuzzing separately.
All six requirements and D7-01 through D7-16 have implemented task coverage.
Planning assumptions remain provenance; the task summaries now identify real
empty/encoding/boundary/malformed/lifecycle, causal, clock, source and route
checks. Descriptor-less prohibitions are verified through absence of false
claims and explicit residuals, rather than treated as automatic acceptance.
The original learning/failed receipts and old validation revision are preserved.
Schema drift found none; codebase drift explicitly skips with no STRUCTURE.md.

## Manual-Only Verifications

| Requirement | Pending observation | Why machine evidence is insufficient | Minimum useful check |
|---|---|---|---|
| SND-04 | Physical audibility and recognizable scene music/firing | Actual recorder is upstream of device flush/mute; byte equality and initialized CoreAudio route cannot establish a listener's semantic judgment | Brief normal-route playback identifying both representative music and firing effects in the already qualified scene |

Available built-in recorder/driver/control evidence was attempted and passed.
No virtual driver, broad system recording or new capture subsystem is selected.
This is the planned residual explicitly authorized by Plan05's classification
task, not a decision to skip an automatable test. Keep it pending for the phase
goal assessment and later named UAT. The duplicate descriptions in Plans05/07
refer to one listening claim; do not ask twice or require replaying machine tests.

## Validation Sign-Off

- [x] Final task-to-test/threat map contains every task.
- [x] Every task has automated verification or an explicit prior setup dependency.
- [x] No three consecutive tasks lack automated verification.
- [x] Every proposed target exists before its verification command runs.
- [x] No watch-mode flags; bounds and feedback costs measured.
- [x] Signal parameters/controls fixed before fresh acceptance.
- [x] Native, adapter, actual frontend and device claims remain distinct.
- [x] Current relevant source identities and denominators recorded.
- [x] Retain `nyquist_compliant: false` while the physical SND-04 criterion is unobserved.

**Audit:**17/17 tasks have automated machine coverage;4 requirements machine-covered; SND-04 and complete QUAL-02 share one planned human-only judgment. No uncovered automated task or unexplained failure remains. Phase/UAT acceptance stays pending.

## Validation Audit

- Automated implementation gaps found:0.
- Planned physical/semantic residuals:1, pending; no generated test can supply the missing judgment.
- Installed workflow audit:status validated; complete task map and source-bound evidence retained; Nyquist/requirement completion not overstated.

## Final execution gate reuse

The final configured owned configure/build/full CTest invocation passed79/79
in178.10s after the last runtime/validator/test repair. This same invocation
serves the Wave5 integration and prior-phase regression gates: it includes
retained diagnostic/CPU/MVS/import/lifecycle/callback/package suites. The SDK
matrix's separate11-test identity/standalone-control script also passes. No
runtime/validator/test source changed afterward; the narrow BIOS wording fix
passed the current docs gate. Repeating the identical green suite for each
administrative record would add no evidence.

The current review and both repaired findings are committed in f640fb4c.
Installed incremental review scope since that commit contains no source files
(`no-task-commits-since`, fallback phase-range also empty); only planning records
changed. The execute:post review hook therefore reuses the clean46-file review
and fixed disposition ledger instead of dispatching an identical review again.
No TDD gate hook is active. Schema drift is clear; codebase drift explicitly
skips because no STRUCTURE.md exists. Security register consistency passes19/19
closed at the configured high threshold.
