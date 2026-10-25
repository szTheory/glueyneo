---
phase: 07-sound-and-scenario-qualification
verified: 2026-10-25T02:08:14Z
status: passed
score: 9/9 must-haves verified
covered_files:
  - .github/workflows/ci.yml
  - .planning/workstreams/first-playable-game/REQUIREMENTS.md
  - .planning/workstreams/first-playable-game/ROADMAP.md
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
  - .planning/workstreams/first-playable-game/phases/07-sound-and-scenario-qualification/07-CONTEXT.md
  - .planning/workstreams/first-playable-game/phases/07-sound-and-scenario-qualification/07-REVIEW-DISPOSITION.md
  - .planning/workstreams/first-playable-game/phases/07-sound-and-scenario-qualification/07-REVIEW.md
  - .planning/workstreams/first-playable-game/phases/07-sound-and-scenario-qualification/07-SECURITY.md
  - .planning/workstreams/first-playable-game/phases/07-sound-and-scenario-qualification/07-UAT.md
  - .planning/workstreams/first-playable-game/phases/07-sound-and-scenario-qualification/07-VALIDATION.md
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
covered_digest: "v3:sha256:bb0ec7830533f86af470b509f8bedf3bf755e93a6e74a9354ea9335c37f39438"
behavior_unverified: 0
overrides_applied: 0
decision_coverage:
  honored: 16
  total: 16
  not_honored: []
---

# Phase 07: Sound and Scenario Qualification Verification Report

**Phase Goal:** The selected scene has representative guest-driven sound, and clean-tree public checks plus a separate private local run establish the exact native, libretro, and game claims.
**Verified:** 2026-10-25T02:08:14Z
**Status:** passed
**Re-verification:** No — the prior report had no `gaps:` section, so this regeneration used initial-mode must-have derivation.

## Goal Achievement

### Observable Truths

| # | Truth | Status | Evidence |
|---|---|---|---|
| 1 | A public source-built guest produces signal-qualified native PCM through the ordinary Z80/YM2610 path, with independent expected controls and conversion documented separately from frontend behavior. | ✓ VERIFIED | The 80-tap converter/reference, original GNMV guest, source-derived SSG period and ADPCM-B action controls are present. Native and adapter tests assert real samples, counts, video and input at matching boundaries; wrong command, pitch/pan, sample and key-off controls discriminate. |
| 2 | A user hears representative game music and action-triggered effects while controlling the selected scene through the pinned RetroArch route. | ✓ VERIFIED | The user-authorized normal/action frontend-audio-only run passed capture, route, adapter delivery and complete PCM replay; a separate listening observation directly confirmed both recognizable music and firing effects. The ignored local receipt binds that answer to the run, trace and source identities; those private identifiers remain unpublished. |
| 3 | Repeated, supported-boundary, interleaved and genuinely concurrent native instances match isolated guest, video and audio baselines, and lifecycle transitions preserve the peer. | ✓ VERIFIED | The fresh owned CTest run passed 79/79, including `mvs_board_behavior` and `sdk_isolation`. These tests compare actual boundaries and distinct streams; the earlier focused TSan result remains scoped to its recorded run. |
| 4 | Public clean-tree checks exercise real native and libretro consumers, malformed/lifecycle cases, fuzz/sanitizer routes and retained SDK regressions. | ✓ VERIFIED | The fresh owned run passed 79/79. The immutable public-core-headless receipt at source e6c9fa66 passed 61/61 CTests, static/shared installed consumers and chip linkage; its frontend status is explicitly not-run. Current source-bound docs tests also pass. |
| 5 | Current documentation identifies the exact private scene and public fixture, source/oracle ancestry, unsupported coverage and unknowns without publishing private evidence or claiming broad hardware/game compatibility. | ✓ VERIFIED | Reviewed edits to `docs/audio-contract.md` and `docs/mvs-media.md` now point to the bound listening observation, retain recorder/device limits, and keep exact private identities and outputs local. The 61-item rights inventory and clean independent implementation/security review preserve the claim boundaries. |
| 6 | The additive native API enforces its capacity/preflight contract, bounded discard, exact progress and lifecycle behavior while old frame layouts and GNFX behavior retain regression coverage. | ✓ VERIFIED | gn_mvs_advance_frame_v1 validates sizes, bounds, geometry and buffer overlap before guest mutation; tests compare rejected continuation, delivered/discarded output, partial failure, reset/reload and the unchanged legacy path. |
| 7 | The actual selected-scene audio route and causal controls are current-source-bound, and frontend observations distinguish native, adapter, recorder and route stages. | ✓ VERIFIED | Four current audio-control traces revalidated through the unchanged full runner; normal/omission/muted/disabled controls and input histories pass. Ten fresh visual roles and 60 captures pass the visual and aggregate predicates. This is a reviewed custom composition of acquired audio plus fresh visuals, not one simultaneous 14-window campaign. |
| 8 | Empty/malformed audio, frame encoding, alignment and stale or changed replay evidence cannot pass the machine sound criteria. | ✓ VERIFIED | Synthetic qualification and replay tests cover missing, zero, truncated, wrong-format/stage, stale, muted and disabled-route cases; PCM framing is explicit stereo S16 at 48 kHz. Current music/fire/release and aggregate predicates pass. |
| 9 | The documented installed C procedure reaches actual signal-qualified PCM through relocated static and shared packages. | ✓ VERIFIED | The executable recipe is checked against tests/consumers/sound_consumer.c and run by static/shared relocated consumers. It loads generated fixture data, calls the public frame API, asserts signal controls and compares output with a fresh native reference. |

**Score:** 9/9 observable truths verified.

The reported intermittent slowdown under heavy concurrent development load has
no measured attribution or performance qualification. It does not change the
bounded sound or scenario claims above.

### Prohibition Verification

| Must-not claim | Status | Evidence |
|---|---|---|
| Present public synthetic or correlated emulator agreement as selected-game or original-silicon sound qualification. | ✓ VERIFIED | Fixture-family scope and model ancestry are explicit in current docs; scene evidence is separately described; the independent review found no overstated claim. |
| Publish commercial-media-derived PCM, features, identities, captures or reports as public fixture evidence. | ✓ VERIFIED | The public fixture is generated from tracked original source; rights checks cover 61 candidates. Private captures and derived evidence remain outside tracked/public artifacts. |
| Convert absent device or subjective evidence into a claim that a user heard recognizable music and firing effects. | ✓ VERIFIED | A bound direct listening observation is now present. The current docs identify it separately from recorder and route measurements; the report makes no claim from the upstream PCM alone. |

### Required Artifacts

| Artifact | Expected | Status | Details |
|---|---|---|---|
| include/glueyneo/glueyneo.h | Additive frame/audio API | ✓ VERIFIED | Public structs/functions, format, size, capacity and ownership contract are substantive. |
| tests/mvs/test_mvs.c | Native sound, boundary and lifecycle assertions | ✓ VERIFIED | Guest-to-PCM, preflight, exact-boundary, error, reset and legacy regressions are wired into mvs_board_behavior. |
| docs/audio-contract.md | Conversion and API contract | ✓ VERIFIED | Arithmetic, routing, bounds, delay, discard and consumer recipe are documented and checked; the new listening statement is linked to UAT and limited to the observed setup. |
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
| docs/mvs-media.md | Exact scenario and support limits | ✓ VERIFIED | Describes the selected scenario, supported behavior and unknowns; links the user observation without broadening compatibility or performance claims. |
| 07-UAT.md | Bound user-listening acceptance evidence | ✓ VERIFIED | All 24 rows pass, including the single listening result; the ignored mode-0600 receipt is bound to the run, and no private identifiers are copied here. |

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
| docs/audio-contract.md | 07-UAT.md | Current listening result | ✓ WIRED | Relative link leads to the durable UAT observation and scope. |
| docs/mvs-media.md | 07-UAT.md | Current listening result | ✓ WIRED | Relative link leads to the durable UAT observation and compatibility limits. |

### Data-Flow Trace (Level 4)

| Artifact | Data variable | Source | Produces real data | Status |
|---|---|---|---|---|
| Native fixture consumer | PCM/video | Generated original guest → Z80/YM2610 execution → gn_mvs_advance_frame_v1 | Yes; source-derived signal assertions and controls pass | ✓ FLOWING |
| Libretro adapter | Submitted PCM | Same native frame result buffer → one batch or per-sample callback | Yes; exact native/adapter byte/count comparison passes | ✓ FLOWING |
| Installed C consumer | PCM trace | Generated public fixture → installed library → caller-owned buffers | Yes; real static/shared consumers pass semantic checks and transfer comparison | ✓ FLOWING |
| Private scene evaluator and listener | Machine audio/visual predicates plus direct listening observation | Selected-scene inputs through native/frontend execution; listener observation bound separately to the normal/action run | Yes within the exact local setup; machine fields do not infer audibility or recognition | ✓ FLOWING, bounded human evidence |

### Behavioral Spot-Checks

| Behavior | Evidence | Result | Status |
|---|---|---|---|
| Native API, public fixture, callback, malformed calls, isolation, package consumers and qualification runner | Fresh `ctest --preset owned-debug`: 79/79 passed in 219.51 seconds; `qualification_runner` completed within the run | Full owned integration green | ✓ PASS |
| Public clean-tree native/install path | Immutable receipt at public source e6c9fa66: 61/61 CTest, static/shared packages and chip/linkage checks pass; scope public-core-headless; frontend not-run | Public checks pass within stated scope | ✓ PASS |
| Selected-scene frontend machine sound and visual predicates | Four audio-control traces revalidated; normal/omission/muted/disabled-stage checks pass; ten fresh visual roles, 60 captures, eight visual predicates plus aggregate pass | Current machine-observable route passes; acquisition is a custom audio-plus-fresh-visual composition | ✓ PASS |
| Bound normal/action listening observation | The user confirmed recognizable music and firing effects after the normal-route audio-only run; local receipt binding and trace integrity checked | Physical audibility and recognition established for this observed setup | ✓ PASS |
| Current documentation and public claim checks | `python3 -B tests/tools/test_verify_playable.py`: 183 tests passed; `python3 tools/verify_playable.py --check-docs`: exit 0 | Updated scenario/audio claims and executable-doc checks agree | ✓ PASS |
| Focused sanitizer scope | Previously recorded Plan03 ASan/UBSan and TSan checks and Plan06 ASan/UBSan corpus pass at their recorded source scopes | No broad or fresh full-milestone sanitizer claim | ✓ PASS, BOUNDED |

The fresh CTest run and documentation checks were already in progress under
the authorized verification step; no second suite or listening run was started.

### Probe Execution

| Probe | Command | Result | Status |
|---|---|---|---|
| None declared or found for this phase | Not applicable | This is not a probe-driven migration phase | N/A |

### Requirements Coverage

| Requirement | Source Plan | Status | Evidence |
|---|---|---|---|
| API-06 | 07-01, 07-03, 07-06 | ✓ SATISFIED | Actual-boundary partitions, distinct interleaved streams, real worker overlap and lifecycle continuation pass. |
| SND-03 | 07-01, 07-02, 07-04 | ✓ SATISFIED | Original public guest drives signal-qualified Z80/YM2610 output; native/adapter conversion and controls are distinguished. |
| SND-04 | 07-04, 07-05, 07-07 | ✓ SATISFIED | Machine music/fire/release and route controls pass; the bound user listening observation confirms audible, recognizable music and firing effects in the observed setup. |
| QUAL-01 | 07-01, 07-02, 07-03, 07-06, 07-07 | ✓ SATISFIED | Current owned suite, immutable public clean-source lane, installed consumers, call/import corpora, and focused sanitizer/SDK regressions pass. |
| QUAL-02 | 07-04, 07-05 | ✓ SATISFIED | Boot-to-scene, movement/fire/scroll and machine sound predicates pass in the pinned setup; the same bound listening observation closes the remaining criterion. |
| QUAL-04 | 07-02, 07-05, 07-07 | ✓ SATISFIED | Current docs state exact scenario, fixture families, oracle ancestry, unknowns and private/public evidence boundaries. |

The phase REQUIREMENTS.md rows remain Pending; this report assesses evidence and does not change requirement acceptance state. No Phase07 requirement is orphaned from its plans.

### Decision Coverage

All trackable CONTEXT.md decisions are honored by shipped artifacts (16/16; no unhonored decisions).

### Test Quality Audit

| Test area | Linked requirements | Assessment |
|---|---|---|
| Native conversion and guest sound | SND-03, QUAL-01 | Active value/behavior assertions include independent response math, source-derived period, exact counts, wrong-signal controls and key-off/release. |
| Native isolation and lifecycle | API-06, QUAL-01 | Active multi-step tests compare actual clocks, distinct PCM/video and continuation across overlap/reset/failure/reload/destruction. |
| Libretro and private replay | SND-04, QUAL-02 | Callback counts prove transfer only; current frontend traces/replay add stage, input, route and freshness checks. The distinct direct listening observation supplies the physical/semantic evidence for this setup. |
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

None. The listening residual is closed by the bound user observation. The reported host-load slowdown is not measured and is not presented as a performance result or compatibility claim.

### Gaps Summary

All nine roadmap and plan truths pass. The direct user observation closes the only physical/semantic residual; it is tied to the normal/action run and is not inferred from the upstream recorder. The selected-scene machine acquisition remains a reviewed custom composition, not one simultaneous fourteen-window campaign. Public snapshot, platform, hardware-fidelity and performance limits remain as documented.

### Changed Documentation Review

The focused review of the two current documentation edits found no unsupported
claim or privacy leak. Both link to UAT, limit the listening claim to the
observed normal-route setup, and keep recorder evidence distinct from device
output. The host-load slowdown is explicitly unmeasured. The existing
46-file independent implementation/security review remains clean with zero
open findings; no runtime or test source changed in this assessment.

---

_Verified: 2026-10-25T02:08:14Z_
_Verifier: the agent (gsd-verifier)_
