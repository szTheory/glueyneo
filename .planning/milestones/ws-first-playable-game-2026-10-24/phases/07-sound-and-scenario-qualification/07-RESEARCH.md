<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions

The user explicitly selected consideration of all relevant areas and delegated
specialist research, adversarial comparison, synthesis and adoption of coherent
recommendations. These decisions do not require another questionnaire. The
next named GSD step still requires the user's continuation.

- **D7-01:** Retain the admitted pinned C Z80 and C++14 ymfm YM2610 behind its
  private C interface. Extend the existing board/sound path instead of replacing
  chips or importing a complete emulator/audio framework. Own the small sound
  transport, mixing and conversion code in C by default. No new dependency is
  selected; justify an audited copied subset or package only against a concrete
  correctness/maintenance gap, including its full dependency, license and
  ownership costs.
- **D7-02:** Make bounded guest-produced sound available through an ordinary
  native C API used by both native consumers and the libretro adapter. Select
  an additive, separate or versioned contract during research/planning; preserve
  the layout of existing unsized public frame structs rather than extending
  them in place. Private chip hooks alone
  cannot close native consumer requirements. Use signed-16 interleaved stereo
  at 48 kHz for the shared consumer output, and retain native chip-output
  observations for qualification without exposing ymfm types publicly.
  Preserve existing GNFX v1's silent output, reset-per-frame and 60 Hz semantics;
  sound is an additional original fixture capability, not an undocumented
  change to the accepted tracer.
- **D7-03:** Advance Z80, YM timers/IRQ, sample generation and conversion from
  actual emulated elapsed clocks in the existing deterministic scheduler.
  Persist fractional clock/sample phase, filter history and any pending output
  per instance across calls and video frames. Do not reset sound each frame,
  round to a constant per-frame sample count, double-clock catch-up, change guest
  speed to meet device demand or use host time in native code. Document the
  clock model and output-delay convention separately from physical-board truth.
- **D7-04:** Specify channel routing, relative gains, rounding, clipping,
  conversion delay and anti-alias behavior. Choose the smallest understandable
  deterministic converter that passes justified signal and continuity checks;
  neither naive decimation nor a large audio library is accepted by default.
  Preserve distinct YM L/R and SSG contributions as supported by the cited
  model; do not invent analog-board fidelity. Fix exact arithmetic, filter
  parameters and tolerances before acceptance; preserve failures rather than
  moving thresholds or blessing the implementation's own first output.
- **D7-05:** Define caller ownership, capacity units, produced counts,
  no-output/discard behavior, partial-progress/error behavior and reset/unload
  semantics explicitly. Reject invalid requests before mutation, check size
  arithmetic, and never silently truncate samples in the qualified path.
  Execution-only callers must have a documented bounded policy; absence of an
  audio consumer cannot create an unbounded queue or freeze chip time. Capacity
  bounds must include sample carry, conversion history/delay and supported CPU
  overshoot. Exercise zero/exact/short capacities and failures without leaking
  stale output. Libretro should use bounded batch delivery with its supported
  per-sample fallback; test short/zero callback consumption and define the
  response without unbounded retries or extra guest execution. The frontend
  continues to own devices, host pacing and any device-rate adjustment.
- **D7-06:** Add a tiny original source-built MVS sound workload using the
  production main-CPU command/latch, Z80, YM ports/timers and sample-ROM paths.
  Its minimal first-party launch/BIOS substitute must be explicitly fixture
  setup with original bytes; it establishes no SNK BIOS compatibility. Native
  and libretro consumers use the same generated artifact and input schedule.
  Include enough guest/video/input landmarks to correlate sound with guest
  actions through the shared machine path. Keep the existing silent tracer as
  a separate regression. Reuse current C fixture generation and synthetic MVS
  builders; no full homebrew toolchain is selected.
- **D7-07:** Demonstrate a sustained signal and an input/command-triggered burst
  with reproducible onset, duration and release/silence controls. Assert
  justified signal properties at native-chip and converted-consumer boundaries:
  sample counts/time, non-DC variation, expected tone/band/envelope or original
  sample behavior, channel routing, bounded amplitude/clipping and continuity.
  Exact sample comparisons can prove repeatability and transfer, but hashes,
  nonzero counts and RMS alone cannot prove correct sound. Use wrong/omitted
  commands, silence/key-off, changed pitch/pan and absent/wrong sample data as
  appropriate controls that distinguish plausible wrong implementations.
- **D7-08:** Select focused FM/SSG and ADPCM-A/B routing/decoder cases according
  to the public fixture and observed scene's actual workload. Use original
  public bytes and reuse existing admission cases where they directly cover the
  behavior. Integrate the families needed by the selected scene; unused
  families may retain only their bounded admission evidence or explicit unknown
  status. Do not assume which family makes music or effects, or require all four
  families solely because the chip provides them. These are small falsifiable
  component/seam cases, not a
  complete YM2610 conformance matrix or a requirement for every family in one
  elaborate guest. Keep fixture expectations, primary chip documentation and
  emulator-derived differential expectations separately identified.
- **D7-09:** Keep the accepted first-character Mission1 opening, entered through
  ordinary boot/coin/start/character selection. Establish representative
  sustained music plus action-triggered firing effects during the controlled
  movement/fire/scroll segment. Movement need not itself make a sound. Preserve
  original slowdown where modeled; no host-generated soundtrack, register
  replay replacing guest execution, title-specific patches or easier-scene
  substitution. State missing voices/effects/families precisely; representative
  sound does not mean every effect or a full music/chip catalog.
- **D7-10:** Extend the maintained runner and accepted scenario bindings with
  private PCM and useful first-fault sound diagnostics. Compare otherwise
  matched ordinary runs with controlled fire omission/release and a common
  pre-action history. Bind audio windows to actual sampled input and emulated
  progress, and distinguish firing from unrelated music, enemies or game-state
  divergence. Freeze schedules, alignment rules, signal features, controls and
  thresholds before fresh acceptance. A whole-recording difference or changed
  waveform cannot alone establish a firing effect; use corroborating validated
  guest/chip events and independent expectations when signal isolation is
  insufficient. Keep any game-semantic evaluator outside the production core.
- **D7-11:** Establish separate evidence for native chip output, converted native
  PCM, adapter submission/processed frames, actual pinned RetroArch receipt and
  its enabled playback path. Use the actual frontend and normal content path;
  the callback harness remains a distinct seam test. Prefer existing frontend
  recording/diagnostics when available, record the stage captured and its
  relation to emulated time, and keep screenshots/host captures interval-based
  unless exact equality is demonstrated. Inspect the pinned build's real
  recorder availability and audio-driver state; configuration text alone
  cannot establish active playback. Include appropriate muted/disabled-route
  controls whose expected outcome depends on the observed stage.
- **D7-12:** Automate all reasonably machine-observable sound/scenario checks
  first. A callback count, accepted batch or pre-device WAV does not prove
  device output, recognizable music/effects or that a user heard them. Use
  already-available process-scoped OS evidence if it resolves a real remaining
  claim; do not make a virtual driver, broad system recording, permission
  change or a new capture subsystem a default prerequisite. If an actual
  subjective/device claim remains, state the automated route attempted, its
  precise limit and the minimum purposeful listening observation needed.
  Keep that claim unknown/human-needed until adequate evidence exists; do not
  silently weaken SND-04 to non-silent bytes. No ceremonial confirmation,
  repeated labeling or mandatory unchanged playthrough is selected. If machine
  evidence adequately covers the agreed criterion, PROJECT-D-45 closes it.
- **D7-13:** Qualify repeated runs, supported execution partitions, interleaved
  instances and genuinely concurrent distinguishable native instances against
  their isolated baselines. Use the same inputs at the same emulated boundaries;
  compare actual cumulative execution time, guest observations, video and
  concatenated audio samples/counts after documented conversion. Equal requested
  cycle budgets are insufficient when instruction overshoot differs. Preserve
  valid execution/event boundaries and test nontrivial clock/sample remainders,
  timer/bank transitions and converter history. Concurrent tests need actual
  overlap, separate instances and caller buffers; do not claim shared-instance
  thread safety, libretro reentrancy or public restored snapshots.
- **D7-14:** Include callback userdata, chip state, clocks, mixer/converter,
  pending samples and failure state in the mutable-state audit. Prove reset,
  unload/reload, failed-load recovery and destroying one instance cannot leak
  samples or disturb another. Use focused boundary/property checks and existing
  ASan/UBSan/available race checks for changed seams; unavailable sanitizers stay
  explicit. No intra-machine threading, global execution lock or speculative
  concurrency framework is selected.
- **D7-15:** Extend existing CMake/CTest and local verification entrypoints.
  Public clean-tree checks use only rights-audited original fixtures and compare
  native and real libretro C-consumer frame/input/audio at matching boundaries,
  including documented conversion. Retain actual pinned RetroArch smoke as a
  separate frontend claim, static/shared installed C-consumer linkage after
  audio integration, lifecycle/malformed-input/fuzz regressions and diagnostic
  SDK checks. Exercise cold paths that catch distinct packaging/startup faults;
  avoid multiplying every test across every build/sanitizer. Add CI coverage
  for recurring fault value, measure cost before extra lanes, and keep private
  game runs outside public CI.
- **D7-16:** Record exact relevant source/dependency/tool/configuration/input
  identities, oracle ancestry, assertion denominators and explicit
  pass/fail/skipped/unsupported/unknown outcomes. Bind private replay to the
  current core, relevant evaluator/source identities, frontend/configuration,
  media and schedule; reject stale or changed-during-run evidence using the
  maintained freshness path. Keep private media identities,
  game-derived PCM/features/goldens/captures/traces and reports local and ignored;
  publish only permitted generic outcomes and public build/configuration
  identities. Document the exact qualified scenario, fixture scope, missing
  sound behavior, timing/conversion limits and untested configurations.
  Emulator agreement is differential evidence, not silicon truth. Run current
  affected regressions, independent review and required acceptance checks after
  changes; preserve old failures without rerunning unrelated accepted work for
  administrative changes. DEVELOPMENT.md governs ordinary repairs/reruns with
  per-invocation/session resource bounds, without lifetime quotas or per-run
  admission/publication machinery.

### Agent Discretion

Research/planning selects the exact additive native API, fixture envelope and
original programs/assets, conversion algorithm/constants, focused family cases,
scenario windows/controls, finite execution/output limits and commands. Choose
these from inspected source and useful executable evidence; do not manufacture
faults or numerical goldens during discussion. Escalate real scope, architecture,
security or resource changes through the installed workflow. No new named GSD
step, phase, shipping or milestone is started by these decisions.

### Deferred Ideas (OUT OF SCOPE)

Public snapshots/restored continuation, durable saves, full-game/additional
profiles, broad platform/performance claims, chip replacement/C rewrite, generic
audio/plugin frameworks, intra-machine threading and analog/silicon-perfect sound
remain outside this phase. Optional OS capture is a tool choice for a
demonstrated residual, not a new product or mandatory infrastructure project. No
new unrelated capability was requested.
</user_constraints>

# Phase 07: Sound and Scenario Qualification — Research

**Researched:** 2026-10-23
**Domain:** Deterministic native audio API, YM2610 output conversion, public fixture and bounded private scenario evidence
**Confidence:** MEDIUM

## Summary

Phase 07 should add a separate bounded MVS frame/audio entry point while retaining the existing GNFX frame contract unchanged. Put clock advancement, chip sample capture, mixing, and conversion in the per-instance native machine; return caller-owned S16 stereo at 48 kHz; have libretro consume that same API output. Add an original guest fixture that traverses the main-CPU sound command path, Z80, YM ports and sample ROM. Keep private Mission1 sound qualification in the maintained local runner and distinguish chip samples, converted PCM, adapter acceptance, RetroArch recording and device playback. `[VERIFIED: include/glueyneo/glueyneo.h:251-265,285-307; src/mvs/mvs_bus.c:556-635; src/libretro/libretro_core.c:430-551; phase context D7-02,D7-06,D7-09,D7-11]`

The main phase risk is the oracle, not a library choice. Existing YM admission and component tests do not establish which sound families the selected scene uses or whether a frontend recording reached the device. Freeze converter arithmetic and independent signal thresholds from a separate coefficient/reference calculation before acceptance. Treat the proposed 224-tap converter below as a design candidate; no coefficient table, measured response, playback observation or sound acceptance exists yet. `[VERIFIED: tests/chips/test_ym2610.c:65-70; third_party/ymfm/NOTICE.md:1-3,33-59; phase requirements SND-03,SND-04; ASSUMED: proposed converter parameters pending independent derivation]`

**Primary recommendation:** Add `gn_mvs_advance_frame_v1` with separate versioned request/result structs, caller-owned bounded video/audio buffers, and per-instance rational 12/125 conversion state. Keep the old unsized structs and GNFX v1 behavior intact. Pair focused native signal properties and native/libretro parity with separate private scenario and actual pinned RetroArch evidence. `[ASSUMED: recommended API names and contract shape]`

## Architectural Responsibility Map

| Capability | Primary Tier | Secondary Tier | Rationale |
|---|---|---|---|
| MVS clock/sound execution and conversion | Native machine/core | — | Existing MVS sound scheduler advances from emulated main cycles and owns the chip instance. `[VERIFIED: src/mvs/mvs_bus.c:556-635; src/sdk_private.h:14, sound state definition]` |
| Public audio delivery | Native C API | libretro adapter | Native consumers need audio without private chip hooks; adapter should forward the same PCM contract. `[CITED: 07-CONTEXT.md D7-02; VERIFIED: include/glueyneo/glueyneo.h:251-265]` |
| Audio device, pacing and playback | RetroArch/frontend | local qualification tools | Device behavior and host pacing remain outside core; recorder data may be captured before device flush. `[CITED: 07-CONTEXT.md D7-05,D7-11; CITED: https://github.com/libretro/RetroArch/blob/v1.22.2/audio/audio_driver.c]` |
| Public fixture and consumer parity | CMake/CTest test tier | libretro callback harness | Existing original fixture generators, MVS synthetic builders and consumer tests provide the extension pattern. `[VERIFIED: CMakeLists.txt:493-558,587-661,959-991]` |
| Private game scenario evidence | Maintained local runner | pinned RetroArch diagnostics | Private media-derived PCM and reports stay local and ignored. `[CITED: 07-CONTEXT.md D7-10,D7-16; VERIFIED: tools/mvs/qualify_local_boot.py]` |

## Phase Requirements

| ID | Description | Research Support |
|---|---|---|
| API-06 | A maintainer can repeat and partition the supported fixture workload and run distinguishable native instances interleaved and concurrently while matching isolated-baseline guest, video, and audio results at equal emulated boundaries. This is native-instance evidence, not a claim of libretro frontend reentrancy or public snapshot compatibility. `[VERIFIED: REQUIREMENTS.md, API-06]` | Compare actual cumulative emulated clocks, guest/video observations and concatenated audio after conversion; include nontrivial clock/sample remainder and separate-instance concurrent overlap. `[CITED: 07-CONTEXT.md D7-13,D7-14]` |
| SND-03 | A maintainer can run a guest-driven public sound fixture through the Z80/YM2610 path and reproduce non-silent, signal-qualified output with justified expected controls, distinguishing native chip timing/output from adapter resampling and frontend audio-device behavior. `[VERIFIED: REQUIREMENTS.md, SND-03]` | Original MVS guest fixture, component-to-consumer signal properties, controls and explicit boundaries for chip output, PCM, adapter and frontend. `[CITED: 07-CONTEXT.md D7-06,D7-07,D7-11]` |
| SND-04 | A user hears representative game music and action-triggered effects while controlling the selected Metal Slug X scene in the pinned RetroArch setup; evidence identifies the covered scenario and any missing sound behavior. `[VERIFIED: REQUIREMENTS.md, SND-04]` | Maintain matched fire omission/release controls and inspect actual pinned build recorder/audio-driver state; recording alone is not playback proof. `[CITED: 07-CONTEXT.md D7-09,D7-10,D7-11,D7-12]` |
| QUAL-01 | A maintainer can run clean-tree automated native and libretro-consumer checks using only the public fixture, covering equivalent frame/input/audio observations for the same guest/input sequence at matching emulated boundaries (accounting for documented audio conversion), lifecycle and malformed-input boundaries, relevant fuzz/sanitizer regressions, and retained diagnostic-SDK regressions through proportionate local/CI entrypoints. `[VERIFIED: REQUIREMENTS.md, QUAL-01]` | Extend existing CMake/CTest fixture, callback and SDK consumer targets; use public original fixture bytes and matching execution boundaries. `[VERIFIED: CMakeLists.txt:493-558,587-661,959-991; CITED: 07-CONTEXT.md D7-15]` |
| QUAL-02 | A maintainer can reproduce a private local qualification scenario from boot through active movement, firing, scrolling, and sound in the actual pinned RetroArch build, retaining exact private media identities and derived evidence locally and publishing only permitted generic outcomes and public build/configuration identities. Machine-observable checks are automated; only residual subjective or unavailable evidence needs a human. `[VERIFIED: REQUIREMENTS.md, QUAL-02]` | Use `tools/mvs/qualify_local_boot.py` and pinned frontend smoke path; bind private sound windows to existing input/time evidence and keep media outputs ignored. Do not execute selected media as part of planning. `[VERIFIED: tools/mvs/qualify_local_boot.py; CITED: 07-CONTEXT.md D7-10,D7-11,D7-12,D7-16]` |
| QUAL-04 | A consumer can identify the exact qualified game scenario, public-fixture coverage, remaining unknown/unsupported behavior, and oracle ancestry in current documentation; emulator agreement, BIOS/archive integrity, and fixture success are not presented as broader hardware or game compatibility. `[VERIFIED: REQUIREMENTS.md, QUAL-04]` | Update the current sound and scenario documentation with covered families, source/oracle ancestry, measured conversion limits and unsupported claims. `[CITED: 07-CONTEXT.md D7-16; VERIFIED: docs/mvs-media.md]` |

## Project Constraints (from AGENTS.md)

- Keep owned runtime in C17; the only selected C++ runtime exception is pinned C++14 ymfm behind its private C interface. `[CITED: AGENTS.md; VERIFIED: third_party/ymfm/NOTICE.md:1-3]`
- Keep native core independent of frontend, filesystem, audio device, network, secrets and wall clock. Use per-instance state, explicit buffer ownership, errors and deterministic time. `[CITED: AGENTS.md]`
- Audit mutable globals, callbacks, initialization races and state; a context parameter alone does not establish reentrancy. `[CITED: AGENTS.md]`
- Use small target-based CMake/CTest patterns and existing pinned Unity; prefer explicit checked integer behavior, byte order and resource limits. `[CITED: AGENTS.md; VERIFIED: CMakeLists.txt]`
- Preserve emulated hardware slowdown; do not pace core execution to device demand. `[CITED: AGENTS.md; 07-CONTEXT.md D7-03,D7-05]`
- Tie behavioral claims to primary sources, exact revisions, oracle ancestry and tests; do not infer hardware truth from emulator agreement. `[CITED: AGENTS.md; 07-CONTEXT.md D7-16]`
- Keep private ROM/BIOS, captures and derived outputs out of Git/public CI; do not put personal absolute paths, account identifiers or secrets in tracked docs. `[CITED: AGENTS.md]`
- Update current docs with behavior, preserve failed evidence and pause at the GSD workflow boundary; do not start execution, verification or the next phase in this research artifact. `[CITED: AGENTS.md; phase context]`

## Standard Stack

| Component | Current source | Use in this phase |
|---|---|---|
| Owned runtime | C17, target-based CMake, CTest | MVS API, scheduler integration, mixer/converter and test fixtures. `[CITED: AGENTS.md; VERIFIED: CMakeLists.txt]` |
| Z80 | Vendored C candidate, revision `9e88298ce56319953ac7a43213a1120359f7a3a6` | Existing guest sound command CPU path; do not replace it. `[VERIFIED: third_party/chips/NOTICE.md:1-10]` |
| YM2610 | Vendored ymfm subset, revision `81aec25ccbb98f4873a255f7551ac4dadac59b4a`, C++14 behind private C interface | Existing per-instance chip/timer/sample generator. `[VERIFIED: third_party/ymfm/NOTICE.md:1-3,33-59]` |
| libretro ABI | Vendored header revision `2b96a82bd8479bb3547d271e1eefadc82dd2161e` | Batch audio and per-sample fallback from shared PCM. `[VERIFIED: third_party/libretro/NOTICE.md:1-8]` |
| Tests | Existing CTest/Unity and C consumer harnesses | Add targeted tests to current test infrastructure; no package installation is recommended. `[VERIFIED: CMakeLists.txt:493-558,587-661,959-991; CITED: AGENTS.md]` |

No new package or framework is justified. The owned converter’s coefficient generation can be an offline development/reference script, but the production path should use a checked-in fixed table or a small deterministic integer design with documented provenance; do not add a runtime DSP dependency. `[ASSUMED: implementation choice; decision is delegated]`

## Architecture Patterns

### Data flow

```text
MVS guest 68000 command/latch
  -> per-instance sound command and Z80 execution
  -> YM2610 clock/timer/IRQ and native L/R + SSG samples
  -> per-instance C channel mix and rational-rate converter
  -> additive native MVS frame/audio API (caller-owned bounded buffers)
       -> native C consumer
       -> libretro adapter -> batch callback / per-sample fallback
                              -> RetroArch recorder -> device route
```

Core clocks must be the sole native time source. Frontend pacing and device-rate adjustment begin after the API boundary. RetroArch v1.22.2’s inspected callback path records converted samples before output flush, so a WAV/recorder artifact proves recorder receipt only, not device playback. `[VERIFIED: src/mvs/mvs_bus.c:556-635; CITED: https://github.com/libretro/RetroArch/blob/v1.22.2/audio/audio_driver.c]`

### Recommended API shape

Use a new MVS-specific call such as `gn_mvs_advance_frame_v1` with separate request/result structs, rather than adding fields to the existing unsized `gn_frame_request`/`gn_frame_result`. Include input, video format/dimensions/pitch/capacity, S16 interleaved stereo 48 kHz output pointer/capacity in frames, and result counts plus actual emulated progress/stop status. Validate format, pointers, checked size arithmetic and all capacities before mutating the instance. `audio=NULL, capacity=0` should explicitly mean discard PCM while still clocking chips/converter without retaining an unbounded queue. Do not silently truncate; define short capacity as an error with no guest progress for this frame operation. `[ASSUMED: proposed names and detailed error semantics; CONTEXT.md D7-02,D7-05 lock only additive/versioned bounded API and behavior requirements]`

The existing `gn_advance_frame` contract is GNFX-only, resets its fixture guest each frame, returns zero audio and operates at 60 Hz; preserve its layout and semantics. MVS currently exposes `gn_mvs_run` and input setter, while frame rendering is private. `[VERIFIED: include/glueyneo/glueyneo.h:251-265,285-307; src/sdk_private.h:20-24; src/instance.c:3500-3575]`

### Clock and capacity rule

The board path currently advances sound from actual main-CPU clocks, carries the divide-by-three remainder for Z80 timing and invokes YM before the Z80 tick; generated chip samples are discarded. ymfm MAX emits one output point each 16 chip clocks, so its selected 8 MHz clock model yields 500,000 source frames/second. The target ratio is exactly `48000 / 500000 = 12 / 125`; retain rational phase and filter history per instance, and derive produced count from actual elapsed clocks plus the prior phase. These are implementation-model facts, not original-board timing proof. `[VERIFIED: src/mvs/mvs_bus.c:556-635; third_party/ymfm/NOTICE.md:33-59; third_party/ymfm/src/ymfm_opn.h:603-653; CITED: pinned ymfm README above]`

Nominal 202,752 MVS frame clocks produce 811.008 output frames before carry, but the CMake/libretro buffer is currently only 800 frames. Do not simply raise it to 812: supported instruction overshoot, carried converter phase/delay and API video/audio atomicity determine the safe bound. First establish the maximum supported 68000 overshoot at a valid operation boundary, then checked-compute/document a capacity bound that includes filter delay/carry. `[VERIFIED: src/sdk_private.h:14; src/libretro/libretro_core.c:21,37,430-522; DERIVED from 202752*48000/12000000; cap bound unresolved]`

### Converter proposal — design values, not measured acceptance

Recommended candidate: mix YM outputs before resampling as `L=(2*FM_L + SSG)/4` and `R=(2*FM_R + SSG)/4`; use 64-bit accumulators, symmetric round-to-nearest ties-away-from-zero for division and Q30 convolution, then clamp to signed 16-bit. The shared gain leaves headroom for the three modeled sources and puts mono SSG in both channels while retaining distinct FM L/R. Exact mix scale remains a design proposal to validate against the chip interface range and synthetic clipping/control cases. `[CITED: pinned ymfm interface/source; ASSUMED: mix formula, rounding and output policy]`

Candidate resampler: rational 12/125, 12 polyphase branches, 224 taps per branch, fixed Q1.30 coefficients from a windowed-sinc low-pass with 18 kHz cutoff and Kaiser beta 7.857; target passband through 12 kHz and stopband from 24 kHz. A full phase table is 12×224 = 2,688 coefficients, about 10.5 KiB at 32 bits; two output channels require about 2×48,000×224 = 21.5 million multiply-accumulates/second. These are arithmetic/design estimates, not measured runtime performance or a demonstrated frequency response. Derive coefficients independently and measure their response before fixing tolerances or accepting 224 taps. `[ASSUMED: all filter parameters, response goals and cost estimate; no coefficient table or profile measured]`

The 224-tap candidate has a deliberate cost: roughly 10.5 KiB of coefficient storage and 21.5M MAC/s for both channels. A linear or box interpolator, or direct decimation, is smaller and cheaper but has less control over attenuation and can alias; do not reject it on rhetoric—compare candidates using the same independent passband/alias tests and representative measured core cost. Choose the shortest filter that meets frozen signal tolerances and available performance budget. The phase discussion rejects naive decimation by default and delegates “smallest converter that passes”; this is the remaining coefficient decision, not an accepted design fact. `[ASSUMED: comparative engineering rationale; needs execution measurements]`

Proposed independent signal tests should include (1) exact sample-count and split/whole continuity checks over at least one second at 500 kHz input, with 48,000 output frames; (2) impulse response, DC and channel isolation/mix tests; (3) synthetic tones in passband and stopband with independently computed expected frequency/attenuation; and (4) bounded clipping, zero/key-off, burst onset/release and changed pitch/pan controls through guest commands. A candidate starting target is passband magnitude within ±1 dB through 12 kHz and ≥40 dB attenuation for a 30 kHz source’s 18 kHz alias; these numeric thresholds are proposals only and must be checked against independently generated coefficients/reference results before becoming acceptance criteria. Do not bless output produced by the implementation as its own golden. `[CITED: 07-CONTEXT.md D7-04,D7-07; ASSUMED: numeric thresholds pending independent response calculation]`

## Component Responsibilities and Files

| File/module | Planned responsibility |
|---|---|
| `include/glueyneo/glueyneo.h` | Add public versioned MVS frame/audio structs and function declaration; preserve existing struct layouts. `[VERIFIED: current header lines 206-265,285-307; ASSUMED: proposed new symbols]` |
| `src/sdk_private.h`, instance implementation in `src/instance.c` | Per-instance converter/mixer phase and history; validate and implement bounded MVS frame call using actual execution progress. `[VERIFIED: src/sdk_private.h; src/instance.c:2880-2910,3500-3575]` |
| `src/mvs/mvs_bus.c` and `src/chips/ym2610_candidate.{h,cpp}` | Preserve current clock order; retain emitted chip triplets through an instance-owned callback/sink, without exposing ymfm types. `[VERIFIED: src/mvs/mvs_bus.c:556-635; src/chips/ym2610_candidate.h:74-79]` |
| New `src/audio/` C module (or nearest established core module) | Deterministic mix, rational converter, checked count/capacity helpers and reset lifecycle. Confirm final directory against local layout when planning. `[ASSUMED: file placement]` |
| `src/libretro/libretro_core.c` | Forward native PCM through bounded batch and supported sample fallback; replace/derive the fixed 800-frame buffer only after proven upper bound and handle callback short/zero return. `[VERIFIED: src/libretro/libretro_core.c:21,37,430-551; CITED: pinned libretro header]` |
| `tests/fixture/`, `tests/mvs/`, `tests/chips/`, `tests/libretro/` | Add original guest command fixture, independent chip/converter signal tests, frame/capacity/lifecycle tests and native/libretro parity at matching boundaries. `[VERIFIED: CMakeLists.txt:493-558,587-661]` |
| `tools/mvs/mvs_qualify.c`, `tools/mvs/qualify_local_boot.py` | Collect private PCM and causally aligned first-fault sound observations; keep reports and media-derived output ignored. `[VERIFIED: source paths exist; CITED: 07-CONTEXT.md D7-10,D7-16]` |
| `docs/mvs-media.md`, public fixture oracle/rights docs, SDK/audio contract docs | Document source ancestry, converter convention/latency, rights, scenario coverage, limits and test contract; reconcile historical sound-status claims. `[VERIFIED: canonical paths in 07-CONTEXT.md]` |

## Alternatives Considered

| Alternative | Why not the default | Reconsider when |
|---|---|---|
| Add audio fields to existing public frame structs | They are currently unsized public structs; changing layout would break existing C consumers. `[VERIFIED: include/glueyneo/glueyneo.h:206-242; CITED: 07-CONTEXT.md D7-02]` | Never for this phase; use separate/versioned contract. |
| Make consumers convert the native chip stream independently | Duplicates conversion policy and consumer evidence and leaves a raw chip ABI decision; current requirement selects shared 48 kHz S16 stereo. `[CITED: 07-CONTEXT.md D7-02; ASSUMED: integration tradeoff]` | Concrete consumer needs arbitrary rate or demonstrates shared converter is inadequate. |
| Linear interpolation / box filter / decimation | Lower cost, but must prove the same frozen anti-alias and signal behavior. `[ASSUMED: tradeoff to evaluate against response tests]` | Prefer if it meets required independent response with materially lower cost. |
| New full audio/emulator dependency | Adds size, state/lifecycle and licensing surface without established gap; phase explicitly defaults to owned small C transport. `[CITED: 07-CONTEXT.md D7-01; CITED: AGENTS.md]` | Only with measured correctness/maintenance gap and full dependency/licensing review. |
| Use recorder WAV as device playback proof | RetroArch v1.22.2 records before driver flush, so file presence does not show that audio reached output device. `[CITED: https://github.com/libretro/RetroArch/blob/v1.22.2/audio/audio_driver.c]` | Combine with actual driver state or appropriate process-scoped OS evidence; human listening only for genuinely subjective residual. |

## Don't Hand-Roll

| Problem | Avoid | Use instead |
|---|---|---|
| YM2610 behavior and register/timer/sample generation | New chip emulator or local ymfm fork | Existing pinned ymfm instance behind current private C interface; preserve upstream license and pin. `[VERIFIED: third_party/ymfm/NOTICE.md:1-3,33-59]` |
| Z80 execution | New CPU path | Existing pinned C Z80 through current MVS bus. `[VERIFIED: third_party/chips/NOTICE.md:1-10; src/mvs/mvs_bus.c]` |
| Build/test harness | New framework/package | Existing CMake/CTest and Unity targets. `[VERIFIED: CMakeLists.txt]` |
| Audio device/pacing | Core-owned host device API or wall clock | Libretro/host frontend; native core only returns deterministic bounded PCM. `[CITED: AGENTS.md; 07-CONTEXT.md D7-05]` |

**Key insight:** the hard-to-replace work is causal signal qualification and exact bounded state transfer across API/frontend seams. Reusing existing chip/CPU pins and test structure concentrates new implementation in a small converter and a first-party guest fixture. `[VERIFIED: inspected source and phase contract]`

## Common Pitfalls

1. **Frame-rate rounding or catch-up changes sound timing.** At the current nominal MVS frame budget, output is not an integer number of 48 kHz frames. Advance only from actual emulated clocks and persist fractional phase/history; compare at actual cumulative boundaries. `[VERIFIED: src/sdk_private.h:14; DERIVED; CITED: D7-03,D7-13]`
2. **Output capacity silently drops samples.** The current 800-frame libretro array is below nominal need. Include actual CPU overshoot and conversion carry/delay in the bound; prevalidate and never truncate. `[VERIFIED: src/libretro/libretro_core.c:21,37; DERIVED; CITED: D7-05]`
3. **YM callback data is accidentally shared or lost.** Store capture and converter state per instance; audit userdata, lifecycle and error state, and test destruction/reset isolation. `[VERIFIED: third_party/ymfm/NOTICE.md:38-59; CITED: D7-13,D7-14]`
4. **Only nonzero/hash/RMS is asserted.** Such signals can pass with wrong routing, pitch, DC, noise or unrelated music. Require independent frequency/envelope/routing/control assertions at chip and converted boundaries. `[CITED: 07-CONTEXT.md D7-07]`
5. **Fixture bypasses production guest path.** Direct register tests help isolate chip behavior but do not prove main CPU command/latch, Z80, bus or sample-ROM delivery. Keep component tests and a small guest-driven public fixture. `[VERIFIED: tests/chips/test_ym2610.c:65-70; CITED: D7-06]`
6. **Batch callback acceptance is equated with playback.** Record the observed stage; inspect actual pinned RetroArch binary build and active driver state. Config text and pre-flush WAV are not device proof. `[CITED: RetroArch source above; D7-11,D7-12]`
7. **Fixture family is guessed.** Do not assert ADPCM or FM/SSG scene coverage before evidence of workload; choose cases from the fixture and observed scene, leaving unsupported families explicit. `[CITED: 07-CONTEXT.md D7-08,D7-09]`

## Validation Architecture

Nyquist validation is enabled. Use existing CMake/CTest entrypoints and add focused targets; these commands/targets are already present unless marked Wave 0. `[VERIFIED: .planning/config.json; CMakeLists.txt; CMakePresets.json]`

| Property | Value |
|---|---|
| Framework | CTest plus existing Unity C tests; no new framework. `[VERIFIED: CMakeLists.txt]` |
| Config | `CMakeLists.txt`, `CMakePresets.json`. `[VERIFIED: files opened]` |
| Build | `cmake --preset owned-debug && cmake --build --preset owned-debug` (existing project command). `[VERIFIED: .planning/config.json]` |
| Existing suite | `ctest --preset owned-debug` (existing project command). `[VERIFIED: .planning/config.json]` |
| Sanitizer route | `ctest --preset sdk-asan-ubsan -R '<focused test regex>'` only if corresponding preset is available in target environment; add phase-specific tests to established sanitizer route. `[VERIFIED: CMakePresets.json; test addition is proposed]` |

| Requirement | Behavior and test seam | Automated command/target | Status |
|---|---|---|---|
| API-06 | Same actual cumulative emulated boundaries: repeated/partitioned run, interleaved and overlapping separate native instances; compare guest/video/audio and remainders. | Wave 0 target proposal: `mvs_audio_instance`; full `ctest --preset owned-debug`. | **Wave 0 proposed**; existing MVS and SDK isolation tests do not cover converter state. |
| SND-03 | Original guest sound command fixture; independent chip and PCM tone/routing/count/continuity/control assertions; native/libretro parity. | Wave 0 target proposals: `public_sound_fixture`, `audio_converter`, `libretro_audio_contract`. | **Wave 0 proposed**; existing fixture is silent, chip test is component-level. |
| SND-04 | Controlled private selected-scene fire omission/release plus normal pinned RetroArch content route; recorder and driver stage identified. | Existing maintained route: `python3 tools/mvs/qualify_local_boot.py --acceptance --frontend` (actual media run only in authorized execute step); actual RetroArch smoke remains separate. | Script exists; do not run during planning; sound assertions need extension. |
| QUAL-01 | Clean-tree public original fixture, native/libretro C consumers, capacity/lifecycle/fuzz/sanitizer/SDK regression and static/shared linkage. | `ctest --preset owned-debug`; existing `sdk_package_build_static`, `sdk_package_consumers_static`, `sdk_package_build_shared`, `sdk_package_consumers_shared`; `python3 tools/verify_playable.py --clean --check-docs`; `python3 tools/verify_sdk.py`. | Existing targets/scripts present; new audio cases are Wave 0. |
| QUAL-02 | Private local replay, input/time-bound sound windows, exact local evidence and actual frontend. | Existing `python3 tools/mvs/qualify_local_boot.py --acceptance --frontend`; inspect real pinned RetroArch recorder/driver state during authorized qualification. | Existing route; sound evidence/actual current app state unobserved. |
| QUAL-04 | Current docs state exact fixture/scenario/family/oracle boundaries and missing behavior. | `python3 tools/verify_playable.py --check-docs` and review updated audio/scenario docs. | Existing docs validator; content updates proposed. |

**Wave 0 gaps:** add an original public MVS sound fixture plus rights/oracle recipe; standalone deterministic converter test vectors/reference; MVS frame API zero/exact/short capacity, failure atomicity and lifecycle tests; sound-aware libretro batch/fallback harness including zero/short processed counts; native partition/interleave/true-overlap instance test that compares actual cumulative emulated boundaries. Reuse current harnesses and fixture generators rather than introducing infrastructure. `[VERIFIED: existing paths and CMake targets; proposed tests are gaps]`

**Early useful end-to-end tracer:** implement one API frame call and a tiny original fixture that sends one command through the real main CPU latch/Z80/YM path, emits a known sustained tone plus a command-controlled burst, and reports actual clocks, native chip samples and converted count. Feed its same bytes/input schedule to the libretro callback harness and compare at matched boundaries. This should expose the API, clock, capacity, family and converter seams before adding the broader private scenario. The tone’s precise registers/frequency must be sourced and fixed by the fixture author; do not create an acceptance golden from implementation output. `[ASSUMED: proposed vertical tracer; based on D7-06,D7-07]`

## Environment Availability

| Dependency | Required by | Available in inspection environment | Version/status | Fallback |
|---|---|---|---|---|
| CMake/Ninja/Clang | Build and CTest | Yes | CMake 4.4.3; Ninja 1.13.2; Apple clang 21.0.1. `[VERIFIED: command probes in this session]` | — |
| Python | Existing verification scripts | Yes | Python 3.14.4. `[VERIFIED: command probe]` | — |
| ffmpeg | Optional local media/tool diagnostics | Yes | Available; version not recorded because not needed to plan the API. `[VERIFIED: command probe]` | — |
| Pinned RetroArch bundle | QUAL-02 | Bundle version 1.22.2 is available in this environment; no app was launched. `[VERIFIED: read-only bundle metadata probe; path intentionally omitted]` | Actual recorder compiled/available and active audio driver are unknown; verify during authorized qualification. | Existing callback harness proves adapter behavior only; does not replace actual frontend evidence. |
| OS audio capture/device evidence | Residual playback claim only | Not probed | Unknown; do not add as prerequisite absent a demonstrated residual. `[CITED: 07-CONTEXT.md D7-12]` | Narrow human observation only if machine evidence cannot establish agreed criterion. |

## Security Domain

The native core has no auth/session, network, filesystem or device boundary in this phase. Applicable controls are checked input validation and resource arithmetic, memory-safe buffer handling, error containment across the C/C++ boundary, and keeping private media-derived diagnostics out of tracked/public artifacts. This phase does not add credentials or host service access. `[CITED: AGENTS.md; VERIFIED: public API and source boundaries]`

| ASVS 5.0 area | Applies | Phase control |
|---|---|---|
| V2 Validation and Business Logic | Yes | Validate version, formats, pointers, capacities and checked arithmetic before state mutation; reject invalid/short requests explicitly. `[CITED: https://github.com/OWASP/ASVS/blob/master/5.0/en/0x05-For-Users-Of-4.0.md; D7-05]` |
| V15 Secure Coding and Architecture | Yes | Per-instance state, ownership, concurrency/lifecycle tests, and no C++ exception escaping the private C boundary. `[CITED: AGENTS.md; third_party/ymfm/NOTICE.md]` |
| Authentication, sessions, access control, cryptography | No | No such surface is introduced in this native audio work. `[VERIFIED: inspected phase scope and API]` |
| File handling / network / web API | No in core | Fixture generation and private media import remain in external tools/frontends; core consumes already loaded bounded media. `[CITED: AGENTS.md; REQUIREMENTS.md MEDIA-02/03]` |

## Assumptions Log

| # | Claim | Section | Risk if wrong |
|---|---|---|---|
| A1 | Separate `gn_mvs_advance_frame_v1` request/result structs are the best additive public API and short output capacity should reject before progress. | Recommended API shape | API may need a different explicit partial-progress/discard contract; must be settled in plan with existing call semantics. |
| A2 | A 12/125, 224-tap, 12-phase Q1.30 Kaiser-windowed sinc candidate with 18 kHz cutoff and stated test bands is a useful first converter design. | Converter proposal | Coefficient response/cost may fail target or allow a simpler filter; none are measured yet. |
| A3 | Proposed `L=(2*FM_L+SSG)/4`, `R=(2*FM_R+SSG)/4` preserves useful balance/headroom. | Converter proposal | Relative gain may distort candidate output; validate with independent chip range and signal tests. |
| A4 | Fixture music/effect family usage can be established from authorized scene run and fixture rather than assumed. | Fixture and private qualification | May expose additional family integration; keep unneeded families explicitly unknown. |
| A5 | Existing pinned RetroArch bundle has usable recorder and active device path. | Environment/QUAL-02 | Not established by metadata; inspect actual installed binary and driver during authorized qualification. |
| A6 | Numeric response targets ±1 dB through 12 kHz and ≥40 dB alias rejection at the stated case are practical frozen criteria. | Converter proposal | Independent coefficient calculation may show targets need principled revision before acceptance. |

## Planning Dispositions and Execution Validations

The planning method for each item below is **RESOLVED** by the named tasks. Measurement outcomes remain **UNKNOWN / not executed**; these are planned evidence validations, not unresolved preplanning design choices or additional permission gates. No runtime qualification is claimed here.

1. **Selected-scene YM family usage — planning RESOLVED; observed families UNKNOWN.** Existing chip admissions/component tests do not identify the families producing the scene’s music and firing effect. Tasks **07-04-01/02** use the maintained private runner and guest/chip observations during authorized execution to classify actual usage, then cover the union of scene and fixture families with focused cases. Unused families retain bounded admission evidence or explicit unknown status per D7-08; no private media is run during planning. `[VERIFIED: tests/chips/test_ym2610.c:65-70; CITED: D7-08,D7-09]`
2. **Converter selection — planning RESOLVED; measured response/cost UNKNOWN.** The 224-tap candidate remains unmeasured, with no accepted coefficient table or filter length claimed. Tasks **07-01-01/02** freeze independent frequency criteria, exact arithmetic, routing/gains, tolerances and the selected coefficient design before observing runtime PCM, using independent derivation and analytic response comparisons. They then measure signal behavior and scalar cost against those frozen criteria and compare simpler candidates, preserving failures and requiring fresh acceptance after any justified design change per D7-04. `[ASSUMED: candidate response/cost; planned independent derivation and validation]`
3. **Overshoot and output capacity — planning RESOLVED; proved numeric bound UNKNOWN.** Nominal frame math is insufficient. Tasks **07-01-01/03** enumerate supported ordinary-instruction, exception, reset and idle event excess; derive the capacity bound from actual execution carry and clock/sample/conversion remainders, including pending output if retained; and prove checked preflight rejection before mutation with exact-bound and short-capacity cases. Filter history/delay is accounted for under the chosen streaming convention before public buffer requirements are fixed. `[VERIFIED: src/instance.c:2880-2910; planned bound and preflight proof]`
4. **Actual RetroArch recorder and audio driver — planning RESOLVED; installed-runtime capability/state UNKNOWN.** Task **07-05-01** probes the actual pinned installed binary and runtime during authorized qualification for recorder availability and the active audio driver. Source features and configuration text alone cannot establish these facts; captured recorder stage, frontend receipt and enabled output route remain distinct per D7-11. `[CITED: RetroArch v1.22.2 source; D7-11]`
5. **Audible and recognizable representative sound — planning RESOLVED; claim outcome UNKNOWN.** Task **07-05-02** first attempts the machine-observable route, including appropriate muted/disabled-route controls and already-available process-scoped evidence when useful. If that evidence cannot establish audible/recognizable playback, it retains the precise automated-route limitation and minimum purposeful listening observation as unknown/human-needed per D7-12. Adequate machine evidence may close the agreed criterion under PROJECT-D-45; callback counts, accepted batches or pre-device PCM alone cannot substitute for it or weaken SND-04. `[CITED: D7-12]`

## Sources

### Primary local sources

- `AGENTS.md`, `.planning/PROJECT.md`, `.planning/METHODOLOGY.md`, `.planning/preparation/README.md`, `.planning/preparation/DECISIONS.md` — engineering constraints and decision ancestry.
- `.planning/workstreams/first-playable-game/{STATE,ROADMAP,REQUIREMENTS,DEVELOPMENT}.md`; `phases/07-sound-and-scenario-qualification/07-CONTEXT.md`; `phases/06-active-title-control/06-CONTEXT.md` and `06-UAT.md` — current scope, requirements, accepted scene and locked decisions.
- `include/glueyneo/glueyneo.h`, `src/instance.c`, `src/sdk_private.h`, `src/mvs/mvs_bus.c`, `src/libretro/libretro_core.c` — existing contracts, progress, clock and adapter path.
- `third_party/chips/NOTICE.md`, `third_party/ymfm/NOTICE.md`, `third_party/libretro/NOTICE.md` — exact pins, licenses and dependency scope.
- `CMakeLists.txt`, `CMakePresets.json`, `tests/fixture/`, `tests/mvs/`, `tests/chips/`, `tests/libretro/`, `tools/mvs/`, `tools/verify_playable.py`, `tools/verify_sdk.py` — reusable tests, fixtures and qualification entrypoints.

### External primary sources

- [ymfm README at vendored commit](https://github.com/aaronsgiles/ymfm/blob/81aec25ccbb98f4873a255f7551ac4dadac59b4a/README.md) and [YM2610 interface at vendored commit](https://github.com/aaronsgiles/ymfm/blob/81aec25ccbb98f4873a255f7551ac4dadac59b4a/src/ymfm_opn.h) — dependency clock/sample API and output structure. `[CITED]`
- [libretro header at vendored commit](https://github.com/libretro/libretro-common/blob/2b96a82bd8479bb3547d271e1eefadc82dd2161e/include/libretro.h) — callback format and batch return semantics. `[CITED]`
- [RetroArch v1.22.2 audio driver](https://github.com/libretro/RetroArch/blob/v1.22.2/audio/audio_driver.c) — recorder/flush ordering. `[CITED]`
- [MAME Neo Geo clock source at recorded revision](https://github.com/mamedev/mame/blob/31e52312c59e4d60d70235118bcbccd220f5232e/src/mame/snk/neogeo.h) — differential clock model only; not hardware measurement. `[CITED]`
- [OWASP ASVS v5 migration notes](https://github.com/OWASP/ASVS/blob/master/5.0/en/0x05-For-Users-Of-4.0.md) — current category restructuring relevant to the security table. `[CITED]`

## Metadata

**Confidence breakdown:**

- Standard stack: HIGH — existing pins and build/test targets read directly from repository sources.
- Architecture: HIGH — native scheduler and adapter boundaries verified in code; recommended new API shape remains an assumption.
- Converter: LOW/MEDIUM — ratio and candidate cost are derived from inspected clock model, but filter parameters, quality and performance are not measured.
- Qualification: MEDIUM — maintained fixture, local runner and RetroArch source route exist; actual current device/recorder state and game-family use remain unknown.

**Research date:** 2026-10-23
**Valid until:** 2026-11-22 for stable in-repo architecture; recheck installed frontend/audio-driver state at qualification time.
