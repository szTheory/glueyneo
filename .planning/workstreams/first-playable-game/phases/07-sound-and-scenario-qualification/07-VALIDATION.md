---
phase: "07"
slug: "sound-and-scenario-qualification"
status: draft
nyquist_compliant: false
wave_0_complete: false
created: "2026-10-23"
---

# Phase 07 — Validation Strategy

Planning contract only. Seven plans define seventeen tasks in six waves; no
sound tests or qualification have run. Preserve failed results and distinguish
proposed test targets from existing infrastructure. All rows below are
draft/unexecuted; flags remain false until execution and the installed audit.

## Test Infrastructure

| Property | Value |
|---|---|
| Framework | Existing CTest, Unity and Python contract tests |
| Config | CMakeLists.txt and CMakePresets.json |
| Configure/build | `cmake --preset owned-debug && cmake --build --preset owned-debug` |
| Existing quick run | `ctest --preset owned-debug -R '^(mvs_board_behavior|mvs_callback_contract|libretro_callback)$' --output-on-failure --no-tests=error` |
| Full suite | `ctest --preset owned-debug --output-on-failure --no-tests=error` |
| Sanitizers | Existing sdk-asan-ubsan preset; select changed seams and report unavailable race checks explicitly |
| Runtime | Unmeasured for new audio tests; Phase06's historical 75-check integration gate took 132.17 seconds, not a Phase07 estimate |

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

Every automated command below is copied from its task, with observable
failure directions in that PLAN. Shell XML entities are rendered as shell
operators here. Configure/build commands are setup, not stand-alone evidence.

| Task | Wave | Requirements | Threat refs | Automated command | Setup / assertion |
|---|---|---|---|---|---|
| 07-01-01 | 1 | SND-03, QUAL-01 | T-07-01 | `cmake --preset owned-debug && cmake --build --preset owned-debug && ctest --preset owned-debug -R '^(mvs_board_behavior\|mvs_callback_contract)$' --output-on-failure --no-tests=error` | Existing target gains original guest-to-PCM tracer, independent tone/key-off controls and event-derived capacity proof before verification. |
| 07-01-02 | 1 | SND-03 | T-07-01 | `python3 tests/audio/test_design_mvs_pcm.py && cmake --build --preset owned-debug && ctest --preset owned-debug -R '^mvs_board_behavior$' --output-on-failure --no-tests=error` | New Python files created by this task; independent response/math precede acceptance, wrong conversion/routing controls discriminate. |
| 07-01-03 | 1 | QUAL-01 | T-07-01, T-07-02, T-07-03 | `cmake --preset sdk-asan-ubsan && cmake --build --preset sdk-asan-ubsan && ctest --preset sdk-asan-ubsan -R '^(mvs_board_behavior\|mvs_callback_contract\|mvs_import_contract\|mvs_failure_diagnostics)$' --output-on-failure --no-tests=error` | Guard bytes, mutation-free preflight rejection, bounded discard, partial progress and stale-PCM lifecycle checks. |
| 07-02-01 | 2 | SND-03, QUAL-01 | T-07-04 | `cmake --preset owned-debug && cmake --build --preset owned-debug && ctest --preset owned-debug -R '^(public_sound_fixture\|libretro_audio_contract\|libretro_callback)$' --output-on-failure --no-tests=error` | This task creates/registers both new sound targets and source-built artifact; Plan01 API/query prerequisite. |
| 07-02-02 | 2 | SND-03, QUAL-01 | T-07-04, T-07-05 | `cmake --build --preset owned-debug && ctest --preset owned-debug -R '^(public_sound_fixture\|libretro_audio_contract\|mvs_callback_contract\|public_guest_contract\|public_guest_trace\|public_guest_negative_left\|public_guest_negative_none)$' --output-on-failure --no-tests=error` | Same-boundary samples/video/input, causal guest controls, full/short/zero batch, fallback and silent GNFX. |
| 07-02-03 | 2 | SND-03, QUAL-01 | T-07-06 | `cmake --build --preset owned-debug && ctest --preset owned-debug -R '^(public_sound_fixture\|public_guest_contract\|public_guest_trace\|public_guest_negative_left\|public_guest_negative_none)$' --output-on-failure --no-tests=error` | Task adds rights/recipe assertions to new fixture consumer; original source ancestry distinct from emulator expectations. |
| 07-03-01 | 3 | API-06, QUAL-01 | T-07-07 | `cmake --preset owned-debug && cmake --build --preset owned-debug && ctest --preset owned-debug -R '^(mvs_board_behavior\|sdk_isolation)$' --output-on-failure --no-tests=error` | Equal actual event boundaries, distinguishable baselines, real overlapping workers, PCM/video/guest equality. |
| 07-03-02 | 3 | API-06, QUAL-01 | T-07-07, T-07-08 | `cmake --preset sdk-asan-ubsan && cmake --build --preset sdk-asan-ubsan && ctest --preset sdk-asan-ubsan -R '^(mvs_board_behavior\|sdk_isolation\|sdk_lifecycle\|mvs_failure_diagnostics)$' --output-on-failure --no-tests=error` | Peer reset/unload/failure/destruction; race availability attempt recorded separately without claiming absent evidence. |
| 07-04-01 | 3 | SND-04, QUAL-02 | T-07-09, T-07-11 | `cmake --preset owned-debug && cmake --build --preset owned-debug && ctest --preset owned-debug -R '^qualification_runner$' --output-on-failure --no-tests=error` | Existing synthetic runner cases extended; creates/tests --sound-contract before private command. |
| 07-04-01 | 3 | SND-04, QUAL-02 | T-07-09, T-07-11 | `python3 tools/mvs/qualify_local_boot.py --active-scene calibrate --scene-contract local/qualification/phase06-contract.json --sound-contract local/qualification/phase07-sound-contract.json` | Execute only; existing ignored selected media/accepted scene contract required. Creates private sound contract/window. Missing inputs block only private lane. |
| 07-04-02 | 3 | SND-03, SND-04 | T-07-09, T-07-11 | `cmake --build --preset owned-debug && ctest --preset owned-debug -R '^(ym2610_admission\|public_sound_fixture\|qualification_runner)$' --output-on-failure --no-tests=error` | Focused required-family original cases, native/converted independent expectations, wrong sample/pitch/pan and timer/bank controls. |
| 07-04-03 | 3 | SND-04, QUAL-02 | T-07-09, T-07-10, T-07-11 | `cmake --build --preset owned-debug && ctest --preset owned-debug -R '^qualification_runner$' --output-on-failure --no-tests=error` | Synthetic stale/mutated/missing/empty/one-frame PCM and causal-control rejection. |
| 07-04-03 | 3 | SND-04, QUAL-02 | T-07-09, T-07-10 | `python3 tools/mvs/qualify_local_boot.py --active-scene native --scene-contract local/qualification/phase06-contract.json --sound-contract local/qualification/phase07-sound-contract.json` | Execute only; freeze sound windows/controls before fresh acceptance; private source/media/evaluator/schedule identities and before/after freshness. |
| 07-05-01 | 4 | SND-04, QUAL-02 | T-07-12, T-07-13, T-07-14 | `python3 tests/libretro/test_retroarch_smoke.py && ctest --preset owned-debug -R '^qualification_runner$' --output-on-failure --no-tests=error` | Synthetic stage/format/route/capture tests precede actual frontend. |
| 07-05-01 | 4 | SND-04, QUAL-02 | T-07-12, T-07-13, T-07-14 | `python3 tools/mvs/qualify_local_boot.py --active-scene frontend --scene-contract local/qualification/phase06-contract.json --sound-contract local/qualification/phase07-sound-contract.json` | Execute only; pinned actual frontend plus ignored scene/sound contracts. Inspect real recorder/driver availability; no config-only playback pass. |
| 07-05-02 | 4 | SND-04, QUAL-02, QUAL-04 | T-07-12, T-07-13 | `python3 tests/libretro/test_frontend_replay.py && ctest --preset owned-debug -R '^(qualification_runner\|qualification_frontend_smoke\|qualification_frontend_replay)$' --output-on-failure --no-tests=error` | Stage-specific muted/disabled controls and stale replay rejection. |
| 07-05-02 | 4 | SND-04, QUAL-02, QUAL-04 | T-07-12, T-07-13 | `python3 tools/mvs/qualify_local_boot.py --active-scene frontend --scene-contract local/qualification/phase06-contract.json --sound-contract local/qualification/phase07-sound-contract.json` | Fresh frozen paired acquisition; actual-route evidence separate from hearing/recognizability; residual remains explicit. |
| 07-06-01 | 5 | QUAL-01 | T-07-15 | `cmake --preset owned-debug && cmake --build --preset owned-debug && ctest --preset owned-debug -R '^sdk_package_(build\|consumers)_(static\|shared)$' --output-on-failure --no-tests=error` | Task creates installed C sound consumer and package dependencies before running; static/shared/relocation and old consumer linkage. |
| 07-06-02 | 5 | QUAL-01 | T-07-16 | `cmake --preset owned-debug && cmake --build --preset owned-debug && ctest --preset owned-debug --output-on-failure --no-tests=error` | Public sound, malformed/lifecycle/fuzz and retained SDK integration; sanitizer focused checks also remain in prior tasks. |
| 07-06-02 | 5 | QUAL-01 | T-07-16 | `python3 tools/verify_playable.py --clean` | Authorized implementation commits must contain new tests before existing committed-source clean snapshot runs. No private inputs. |
| 07-06-02 | 5 | QUAL-01 | T-07-16 | `cmake --preset sdk-asan-ubsan && cmake --build --preset sdk-asan-ubsan && ctest --preset sdk-asan-ubsan -R '^(mvs_audio_call_corpus\|mvs_import_fuzz_corpus)$' --output-on-failure --no-tests=error` | Task creates/registers real native-frame-call corpus before invocation; requires nonzero successful/rejected calls and canary/continuation assertions under sanitizers. |
| 07-07-01 | 6 | QUAL-01, QUAL-04 | T-07-18 | `cmake --preset owned-debug && cmake --build --preset owned-debug && ctest --preset owned-debug -R '^sdk_package_(build\|consumers)_(static\|shared)$' --output-on-failure --no-tests=error && python3 tools/verify_playable.py --check-docs` | Real documented installed static/shared consumer reaches qualified PCM; examples/ownership and exact-text checks agree. |
| 07-07-02 | 6 | QUAL-04 | T-07-17, T-07-18 | `python3 tools/verify_playable.py --check-docs` | Reconciled exact-text validators/examples, independent implementation/security review; no blocked finding silently passed. |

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

- [ ] 07-01-01, 07-02-01/03: Original source-built MVS sound guest and rights/oracle recipe.
- [ ] 07-01-01/02: Independent signal/converter specification fixed before acceptance; 224 taps and research gains are proposals.
- [ ] 07-01-01/03: Native API bounds including all supported event overshoot/carry, failure atomicity, reset and bounded discard.
- [ ] 07-02-01/02: Libretro native parity, batch/fallback and zero/short consumption.
- [ ] 07-03-01/02: Actual-boundary partitions/interleaving/real overlap and lifecycle isolation.
- [ ] 07-04 and 07-05: Private PCM/scenario/frontend evaluator and stale-evidence rejection.
- [ ] 07-06: Static/shared installed C sound consumer, actual native-frame-call corpus and public clean-tree/CI integration.
- [ ] 07-07: Documented installed sound procedure reaches real PCM, exact claims and independent review.

## Planning assumptions and source coverage

07-06-PLAN.md carries the four-source GOAL/REQ/RESEARCH/CONTEXT audit.
It references the seven-plan set; COVERAGE.md records external libretro integration and reasoned opt-outs. Task 07-01-01 freezes response/routing/arithmetic and exact converter parameters before runtime PCM observation and accepts a real passing tracer; 07-01-02 independently rechecks/extracts that contract. Task 07-06-02 creates mvs_audio_call_corpus and requires nonzero successful/rejected gn_mvs_advance_frame_v1 call counts on loaded original MVS instances, preserving import fuzzing separately.
All six requirements and D7-01 through D7-16 have planned implementation.
The spec-less input has seven edges: SND-04 empty/encoding are resolved by
explicit PCM/evidence predicates in Plan05; API-06, SND-03, QUAL-01, QUAL-02,
QUAL-04 remain FIVE flagged unresolved unclassified assumptions. No row is
auto-dismissed or falsely resolved. Three descriptor-less recalled
prohibitions remain flagged-unverified in must_haves.prohibitions (Plans05/06).
Assumption-delta scan detected:false; no database schema files are selected.
No runtime/private/frontend tests ran during planning.

## Manual-Only Verifications

No unconditional manual check is selected. SND-04 explicitly includes hearing
representative music/effects; callback acceptance, nonzero bytes or pre-device
recording alone cannot pass it. Attempt available automated frontend/driver
evidence first. If an actual subjective/device claim remains, retain it as
unknown/human-needed and state the exact limit and minimum purposeful listening
observation. Do not create a mandatory capture subsystem or ceremonial approval.

## Validation Sign-Off

- [ ] Final task-to-test/threat map contains every task.
- [ ] Every task has automated verification or an explicit prior setup dependency.
- [ ] No three consecutive tasks lack automated verification.
- [ ] Every proposed target exists before its verification command runs.
- [ ] No watch-mode flags; bounds and feedback costs measured.
- [ ] Signal parameters/controls fixed before fresh acceptance.
- [ ] Native, adapter, actual frontend and device claims remain distinct.
- [ ] Current relevant source identities and denominators recorded.
- [ ] Set `nyquist_compliant: true` only after the installed validation audit supports it.

**Approval:** Pending execution evidence and validation audit.
