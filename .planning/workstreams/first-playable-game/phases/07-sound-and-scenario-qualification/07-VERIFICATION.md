---
phase: 07-sound-and-scenario-qualification
verified: 2026-10-25T00:24:59Z
status: human_needed
score: 8/9 must-haves verified
covered_files:
  - .github/workflows/ci.yml
  - .planning/workstreams/first-playable-game/phases/07-sound-and-scenario-qualification/07-01-PLAN.md
  - .planning/workstreams/first-playable-game/phases/07-sound-and-scenario-qualification/07-01-SUMMARY.md
  - .planning/workstreams/first-playable-game/phases/07-sound-and-scenario-qualification/07-02-PLAN.md
  - .planning/workstreams/first-playable-game/phases/07-sound-and-scenario-qualification/07-02-SUMMARY.md
  - .planning/workstreams/first-playable-game/phases/07-sound-and-scenario-qualification/07-03-PLAN.md
  - .planning/workstreams/first-playable-game/phases/07-sound-and-scenario-qualification/07-03-SUMMARY.md
  - .planning/workstreams/first-playable-game/phases/07-sound-and-scenario-qualification/07-04-PLAN.md
  - .planning/workstreams/first-playable-game/phases/07-sound-and-scenario-qualification/07-04-SUMMARY.md
  - .planning/workstreams/first-playable-game/phases/07-sound-and-scenario-qualification/07-05-PLAN.md
  - .planning/workstreams/first-playable-game/phases/07-sound-and-scenario-qualification/07-05-SUMMARY.md
  - .planning/workstreams/first-playable-game/phases/07-sound-and-scenario-qualification/07-06-PLAN.md
  - .planning/workstreams/first-playable-game/phases/07-sound-and-scenario-qualification/07-06-SUMMARY.md
  - .planning/workstreams/first-playable-game/phases/07-sound-and-scenario-qualification/07-07-PLAN.md
  - .planning/workstreams/first-playable-game/phases/07-sound-and-scenario-qualification/07-07-SUMMARY.md
  - CMakeLists.txt
  - docs/audio-contract.md
  - docs/first-playable-build.md
  - docs/mvs-media.md
  - docs/ownership-and-errors.md
  - docs/public-content.md
  - docs/rights-inventory.md
  - experiments/owned_cpu/source-manifest.json
  - experiments/owned_cpu/state-inventory.json
  - include/glueyneo/glueyneo.h
  - src/chips/ym2610_candidate.cpp
  - src/chips/ym2610_candidate.h
  - src/instance.c
  - src/libretro/libretro_core.c
  - src/mvs/mvs_bus.c
  - src/sdk_private.h
  - tests/audio/test_design_mvs_pcm.py
  - tests/chips/check_ym2610.py
  - tests/chips/test_ym2610.c
  - tests/consumers/CMakeLists.txt
  - tests/consumers/check_package.py
  - tests/consumers/sound_consumer.c
  - tests/consumers/test_playable_install.py
  - tests/fixture/ORACLE.md
  - tests/fixture/public_sound_guest.c
  - tests/fixture/rights-manifest.json
  - tests/fixture/test_public_sound_guest.c
  - tests/libretro/callback_harness.c
  - tests/libretro/retroarch_smoke.py
  - tests/libretro/test_frontend_replay.py
  - tests/libretro/test_retroarch_smoke.py
  - tests/mvs/fuzz_import.c
  - tests/mvs/test_mvs.c
  - tests/mvs/test_mvs_qualification.py
  - tests/sdk/test_matrix_evidence.py
  - tests/sdk/test_sdk.c
  - tests/tools/test_verify_playable.py
  - third_party/ymfm/src/ymfm_opn.cpp
  - third_party/ymfm/src/ymfm_opn.h
  - tools/audio/design_mvs_pcm.py
  - tools/mvs/frontend_replay.py
  - tools/mvs/mvs_qualify.c
  - tools/mvs/qualify_local_boot.py
  - tools/sdk_evidence.py
  - tools/verify_playable.py
  - tools/verify_sdk.py
covered_digest: "v3:sha256:476fbd0ef19c481ae846973f8865702cfe679eae5b65bbfe5e2d4120ae064648"
behavior_unverified: 0
overrides_applied: 0
decision_coverage:
  honored: 16
  total: 16
  not_honored: []
human_verification:
  - test: "Briefly listen through the normal enabled route during the already-qualified scene, including representative music and a firing effect."
    expected: "Both the scene music and action-triggered effect are physically audible and recognizable while controlling the selected scene."
    why_human: "The captured PCM is upstream of device flush/mute, and route initialization plus byte-exact replay cannot establish speaker audibility or semantic recognition."
---

# Phase 07: Sound and Scenario Qualification Verification Report

**Phase Goal:** The selected scene has representative guest-driven sound, and clean-tree public checks plus a separate private local run establish the exact native, libretro, and game claims.
**Verified:** 2026-10-25T00:24:59Z
**Status:** human_needed
**Re-verification:** No — initial verification.

## Goal Achievement

### Observable Truths

| # | Truth | Status | Evidence |
|---|---|---|---|
| 1 | A public source-built guest produces signal-qualified native PCM through the ordinary Z80/YM2610 path, with independent expected controls and conversion documented separately from frontend behavior. | ✓ VERIFIED | The 80-tap converter/reference, original GNMV guest, source-derived SSG period and ADPCM-B action controls are present. Native and adapter tests assert real samples, counts, video and input at matching boundaries; wrong command, pitch/pan, sample and key-off controls discriminate. |
| 2 | A user hears representative game music and action-triggered effects while controlling the selected scene through the pinned RetroArch route. | ⚠️ UNCERTAIN — human listening required | Current machine evidence passes music/fire/release and route controls, but no process-scoped speaker capture or listening judgment proves audibility or recognition. |
| 3 | Repeated, supported-boundary, interleaved and genuinely concurrent native instances match isolated guest, video and audio baselines, and lifecycle transitions preserve the peer. | ✓ VERIFIED | The final owned CTest log records mvs_board_behavior and sdk_isolation passing. These tests compare actual boundaries and distinct streams; the earlier focused TSan result remains scoped to its recorded run. |
| 4 | Public clean-tree checks exercise real native and libretro consumers, malformed/lifecycle cases, fuzz/sanitizer routes and retained SDK regressions. | ✓ VERIFIED | The final owned run is 79/79. The immutable public-core-headless receipt at source e6c9fa66 is pass with 61/61 CTest records, static/shared installed consumers and chip linkage; its frontend status is explicitly not-run. |
| 5 | Current documentation identifies the exact private scene and public fixture, source/oracle ancestry, unsupported coverage and unknowns without publishing private evidence or claiming broad hardware/game compatibility. | ✓ VERIFIED | Current docs distinguish SSG/ADPCM-B fixture coverage, the first-character Mission1 opening scene, native PCM, adapter transfer, recorder/route and unheard claims. The 61-item rights inventory, public docs gate and clean independent review preserve the limits. |
| 6 | The additive native API enforces its capacity/preflight contract, bounded discard, exact progress and lifecycle behavior while old frame layouts and GNFX behavior retain regression coverage. | ✓ VERIFIED | gn_mvs_advance_frame_v1 validates sizes, bounds, geometry and buffer overlap before guest mutation; tests compare rejected continuation, delivered/discarded output, partial failure, reset/reload and the unchanged legacy path. |
| 7 | The actual selected-scene audio route and causal controls are current-source-bound, and frontend observations distinguish native, adapter, recorder and route stages. | ✓ VERIFIED | Four current audio-control traces revalidated through the unchanged full runner; normal/omission/muted/disabled controls and input histories pass. Ten fresh visual roles and 60 captures pass the visual and aggregate predicates. This is a reviewed custom composition of acquired audio plus fresh visuals, not one simultaneous 14-window campaign. |
| 8 | Empty/malformed audio, frame encoding, alignment and stale or changed replay evidence cannot pass the machine sound criteria. | ✓ VERIFIED | Synthetic qualification and replay tests cover missing, zero, truncated, wrong-format/stage, stale, muted and disabled-route cases; PCM framing is explicit stereo S16 at 48 kHz. Current music/fire/release and aggregate predicates pass. |
| 9 | The documented installed C procedure reaches actual signal-qualified PCM through relocated static and shared packages. | ✓ VERIFIED | The executable recipe is checked against tests/consumers/sound_consumer.c and run by static/shared relocated consumers. It loads generated fixture data, calls the public frame API, asserts signal controls and compares output with a fresh native reference. |

**Score:** 8/9 observable truths verified; the remaining truth is present in machine evidence but awaits the stated human listening judgment.

### Prohibition Verification

| Must-not claim | Status | Evidence |
|---|---|---|
| Present public synthetic or correlated emulator agreement as selected-game or original-silicon sound qualification. | ✓ VERIFIED | Fixture-family scope and model ancestry are explicit in current docs; scene evidence is separately described; the independent review found no overstated claim. |
| Publish commercial-media-derived PCM, features, identities, captures or reports as public fixture evidence. | ✓ VERIFIED | The public fixture is generated from tracked original source; rights checks cover 61 candidates. Private captures and derived evidence remain outside tracked/public artifacts. |
| Convert absent device or subjective evidence into a claim that a user heard recognizable music and firing effects. | ✓ VERIFIED | Current docs and outcome summaries state physical audibility/recognition as unknown; this report preserves the same residual. |

### Required Artifacts

| Artifact | Expected | Status | Details |
|---|---|---|---|
| include/glueyneo/glueyneo.h | Additive frame/audio API | ✓ VERIFIED | Public structs/functions, format, size, capacity and ownership contract are substantive. |
| tests/mvs/test_mvs.c | Native sound, boundary and lifecycle assertions | ✓ VERIFIED | Guest-to-PCM, preflight, exact-boundary, error, reset and legacy regressions are wired into mvs_board_behavior. |
| docs/audio-contract.md | Conversion and API contract | ✓ VERIFIED | Arithmetic, routing, bounds, delay, discard and consumer recipe are documented and checked. |
| tests/fixture/public_sound_guest.c | Original normalized sound fixture source | ✓ VERIFIED | CMake builds a generated GNMV artifact from tracked source for native and adapter tests. |
| tests/fixture/test_public_sound_guest.c | Native consumer with independent signal controls | ✓ VERIFIED | Verifies fixture recipe, output and wrong-behavior controls. |
| tests/libretro/callback_harness.c | Real C adapter consumer and PCM comparison | ✓ VERIFIED | Calls the adapter, compares native samples/video and covers full/short/zero/over-reported/fallback/absent callback outcomes. |
| tests/sdk/test_sdk.c | Concurrent native instance evidence | ✓ VERIFIED | Public API calls use distinct handles and compare overlapping stream results with isolated baselines. |
| tools/mvs/mvs_qualify.c | Bounded local native sound evidence | ✓ VERIFIED | Emits bounded observations from actual native execution behind a private local route. |
| tools/mvs/qualify_local_boot.py | Scenario and frontend evidence evaluator | ✓ VERIFIED | Calls built native/frontend paths, binds source/inputs and keeps private evidence local. |
| tests/mvs/test_mvs_qualification.py | Synthetic bounds, freshness and causal controls | ✓ VERIFIED | Covers malformed/stale and negative controls; the full qualification runner passes. |
| tests/libretro/retroarch_smoke.py | Actual frontend recorder and route observation | ✓ VERIFIED | Distinguishes recorder capture from active route/device claims. |
| tools/mvs/frontend_replay.py | Current-source replay validation | ✓ VERIFIED | Revalidates stage, inputs, sources and replay alignment through the maintained evaluator. |
| tests/consumers/sound_consumer.c | Installed C API consumer | ✓ VERIFIED | C17 static/shared consumer produces semantic sound assertions and trace output. |
| tools/verify_playable.py | Public clean-tree/docs runner | ✓ VERIFIED | Builds clean-source packages and checks docs/consumer recipe; headless receipt does not assert frontend evidence. |
| tests/consumers/test_playable_install.py | Installed output comparison | ✓ VERIFIED | Runs actual consumer and compares its output against the current native reference. |
| docs/mvs-media.md | Exact scenario and support limits | ✓ VERIFIED | Describes selected scenario, supported behavior and explicit unknowns. |

The installed artifact checker marked all declared plan artifacts substantive. Each is also wired through the links below or its executable test/consumer path.

### Key Link Verification

Some automated link checks rejected ordinary include, CMake target, binary invocation, or documented-command relationships because their string scan expected a literal target path. Manual source/build tracing confirms these links:

| From | To | Via | Status | Details |
|---|---|---|---|---|
| src/mvs/mvs_bus.c | src/sdk_private.h | Per-instance chip capture and converter state | ✓ WIRED | Source includes the private state definition and reads/writes its per-instance sound fields. |
| src/instance.c | include/glueyneo/glueyneo.h | Validated frame API/result | ✓ WIRED | Public declarations and implementation signatures match. |
| src/libretro/libretro_core.c | include/glueyneo/glueyneo.h | Native frame API instead of duplicate conversion | ✓ WIRED | Adapter queries capacity and calls gn_mvs_advance_frame_v1; the callback gets that call's produced buffer. |
| CMakeLists.txt | tests/fixture/public_sound_guest.c | Shared generated artifact | ✓ WIRED | Custom fixture target feeds native fixture and libretro audio CTests. |
| tests/sdk/test_sdk.c | src/instance.c | Distinct handles, buffers and overlap | ✓ WIRED | SDK test target links the runtime and invokes the public frame API on separate instances. |
| tests/mvs/test_mvs.c | src/mvs/mvs_bus.c | Clock/remainder and sound continuation | ✓ WIRED | Native tests drive real machine execution and compare PCM/state at supported actual-clock checkpoints. |
| tools/mvs/qualify_local_boot.py | tools/mvs/mvs_qualify.c | Maintained local native evaluator | ✓ WIRED | Python selects/builds the mvs_qualify target and invokes its executable. |
| tests/chips/test_ym2610.c | src/chips/ym2610_candidate.cpp | Candidate family/timer/bank cases | ✓ WIRED | C harness compiles against candidate declarations and links through the CMake-built wrapper. |
| tools/mvs/qualify_local_boot.py | tests/libretro/retroarch_smoke.py | Actual frontend route | ✓ WIRED | Maintained evaluator imports/invokes the smoke and collection route. |
| tools/mvs/frontend_replay.py | tools/mvs/qualify_local_boot.py | Replay identities and sampled inputs | ✓ WIRED | Replay evaluation uses the current qualification contracts and source bindings. |
| tests/consumers/CMakeLists.txt | include/glueyneo/glueyneo.h | Installed target and additive symbols | ✓ WIRED | find_package imports Glueyneo::glueyneo; installed sound consumer includes the public header. |
| .github/workflows/ci.yml | tools/verify_playable.py | Public-only CI entrypoint | ✓ WIRED | CI uses the shared public verification entrypoint. |
| docs/first-playable-build.md | tests/consumers/test_playable_install.py | Installed consumer recipe | ✓ WIRED | The guide names the audio-contract procedure and its executable consumer. |
| tools/verify_playable.py | docs/audio-contract.md | Exact-text/docs recipe checks | ✓ WIRED | Doc tests copy and mutate the audio contract and consumer recipe to prove the check rejects stale instructions. |

### Data-Flow Trace (Level 4)

| Artifact | Data variable | Source | Produces real data | Status |
|---|---|---|---|---|
| Native fixture consumer | PCM/video | Generated original guest → Z80/YM2610 execution → gn_mvs_advance_frame_v1 | Yes; source-derived signal assertions and controls pass | ✓ FLOWING |
| Libretro adapter | Submitted PCM | Same native frame result buffer → one batch or per-sample callback | Yes; exact native/adapter byte/count comparison passes | ✓ FLOWING |
| Installed C consumer | PCM trace | Generated public fixture → installed library → caller-owned buffers | Yes; real static/shared consumers pass semantic checks and transfer comparison | ✓ FLOWING |
| Private scene evaluator | Machine audio/visual predicates | Local media and sampled inputs through actual native/frontend execution | Yes for supported machine evidence; physical audibility remains unobserved | ✓ FLOWING, HUMAN RESIDUAL |

### Behavioral Spot-Checks

| Behavior | Evidence | Result | Status |
|---|---|---|---|
| Native API, public fixture, callback, malformed calls, isolation, package consumers and qualification runner | Final owned CTest log: 79/79 in 178.10 seconds; mvs_board_behavior, sdk_isolation, mvs_audio_call_corpus, both relocated package consumers and qualification_runner pass | Full owned integration green | ✓ PASS |
| Public clean-tree native/install path | Immutable receipt at public source e6c9fa66: 61/61 CTest, static/shared packages and chip/linkage checks pass; scope public-core-headless; frontend not-run | Public checks pass within stated scope | ✓ PASS |
| Selected-scene frontend machine sound and visual predicates | Four audio-control traces revalidated; normal/omission/muted/disabled-stage checks pass; ten fresh visual roles, 60 captures, eight visual predicates plus aggregate pass | Current machine-observable route passes; acquisition is a custom audio-plus-fresh-visual composition | ✓ PASS |
| Focused sanitizer scope | Previously recorded Plan03 ASan/UBSan and TSan checks and Plan06 ASan/UBSan corpus pass at their recorded source scopes | No broad or fresh full-milestone sanitizer claim | ✓ PASS, BOUNDED |

No suite or game acquisition was rerun during this goal assessment; the retained final owner log and current receipt are the execution evidence.

### Probe Execution

| Probe | Command | Result | Status |
|---|---|---|---|
| None declared or found for this phase | Not applicable | This is not a probe-driven migration phase | N/A |

### Requirements Coverage

| Requirement | Source Plan | Status | Evidence |
|---|---|---|---|
| API-06 | 07-01, 07-03, 07-06 | ✓ SATISFIED | Actual-boundary partitions, distinct interleaved streams, real worker overlap and lifecycle continuation pass. |
| SND-03 | 07-01, 07-02, 07-04 | ✓ SATISFIED | Original public guest drives signal-qualified Z80/YM2610 output; native/adapter conversion and controls are distinguished. |
| SND-04 | 07-04, 07-05, 07-07 | ? NEEDS HUMAN | Machine music/fire/release and route controls pass; actual audibility and semantic recognition remain unknown. |
| QUAL-01 | 07-01, 07-02, 07-03, 07-06, 07-07 | ✓ SATISFIED | Current owned suite, immutable public clean-source lane, installed consumers, call/import corpora, and focused sanitizer/SDK regressions pass. |
| QUAL-02 | 07-04, 07-05 | ? NEEDS HUMAN | Boot-to-scene, movement/fire/scroll and machine sound predicates pass in the pinned setup; the same SND-04 listening residual remains. |
| QUAL-04 | 07-02, 07-05, 07-07 | ✓ SATISFIED | Current docs state exact scenario, fixture families, oracle ancestry, unknowns and private/public evidence boundaries. |

The phase REQUIREMENTS.md rows remain Pending; this report assesses evidence and does not change requirement acceptance state. No Phase07 requirement is orphaned from its plans.

### Decision Coverage

All trackable CONTEXT.md decisions are honored by shipped artifacts (16/16; no unhonored decisions).

### Test Quality Audit

| Test area | Linked requirements | Assessment |
|---|---|---|
| Native conversion and guest sound | SND-03, QUAL-01 | Active value/behavior assertions include independent response math, source-derived period, exact counts, wrong-signal controls and key-off/release. |
| Native isolation and lifecycle | API-06, QUAL-01 | Active multi-step tests compare actual clocks, distinct PCM/video and continuation across overlap/reset/failure/reload/destruction. |
| Libretro and private replay | SND-04, QUAL-02 | Callback counts prove transfer only; current frontend traces/replay add stage, input, route and freshness checks. They do not prove speaker output. |
| Installed consumers and docs | QUAL-01, QUAL-04 | Actual static/shared installed C consumers execute signal controls; exact docs checks bind commands to that consumer. |

No test generates its expected sound values by running the system under test. Installed-reference equality is a transfer/parity assertion only; independent signal assertions carry the public sound oracle. One POSIX-only sanitizer-configuration test in test_mvs_qualification.py is conditionally skipped on Windows; it runs on the selected macOS host and is not sole coverage for any requirement.

**Disabled requirement tests:** None on the selected host. **Circular expected-value patterns:** None. **Insufficient assertions:** None identified for the scoped behaviors.

### Prohibition Checks

All three plan prohibitions are supported by current source, rights, docs, private-output separation and independent review evidence. The report itself contains no private media identity, capture, derived signal, output hash or local absolute path.

### Anti-Patterns Found

| File | Line | Pattern | Severity | Impact |
|---|---:|---|---|---|
| src/instance.c | 866 | Comment mentions a TODO in the pinned reference source for calendar interrupt-output commands 12–14 | ℹ️ Info | Documents an unrelated unmodeled RTC behavior; it is not a placeholder in the sound path and does not block this phase. |

No unreferenced TBD/FIXME/XXX markers or stub implementations were found in the reviewed phase files. Empty-list branches are guarded no-result cases in source/qualification scanners, not hardcoded rendered data or missing implementations.

### Human Verification Required

#### 1. Listen for representative music and firing effects

**Test:** Briefly listen through the normal enabled route during the already-qualified selected scene, including representative music and a firing effect.
**Expected:** Both the scene music and action-triggered effect are physically audible and recognizable while controlling the scene.
**Why human:** The recorder is upstream of device flush/mute. Exact PCM, an initialized route and machine controls cannot prove what reaches a listener or whether the sounds are recognizable.

### Gaps Summary

No implementation, artifact, wiring, data-flow or public-check blocker was found. The machine-observable portion of the private scenario passes with explicit stage and source boundaries. Phase acceptance remains human-needed because physical audibility and recognition have not been established. That one listening item is the same residual described by Plan05 and Plan07; it does not represent two separate checks. The selected-scene acquisition is a reviewed custom composition, so no single simultaneous 14-window campaign is claimed.

---

_Verified: 2026-10-25T00:24:59Z_
_Verifier: the agent (gsd-verifier)_
