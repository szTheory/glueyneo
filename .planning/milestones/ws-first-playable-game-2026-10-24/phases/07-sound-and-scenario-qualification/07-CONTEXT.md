# Phase 07: Sound and Scenario Qualification - Context

**Gathered:** 2026-10-23
**Status:** Ready for planning

<domain>
## Phase Boundary

Deliver API-06, SND-03, SND-04, QUAL-01, QUAL-02 and QUAL-04: representative
guest-driven sound in the already-selected first-character Mission1 opening
segment, an original public sound fixture, deterministic native-instance and
consumer equivalence, and precisely bounded public/private qualification.

Carry forward Phase06's accepted movement, firing, release, combined controls,
composition and scrolling. Integrating sound must preserve those behaviors;
administrative edits alone do not reopen their completed UAT. Sound changes
require the affected current-revision integration/regression checks. This
discussion establishes decisions, not implemented sound or phase acceptance.

Keep the pinned MVS/macOS RetroArch configuration, owned C17 runtime and
admitted private-interface ymfm exception. No full-game, additional-platform,
silicon-fidelity, public snapshot/save, release-version or sibling v0.1
completion claim is selected.
</domain>

<decisions>
## Implementation Decisions

The user explicitly selected consideration of all relevant areas and delegated
specialist research, adversarial comparison, synthesis and adoption of coherent
recommendations. These decisions do not require another questionnaire. The
next named GSD step still requires the user's continuation.

### Continuous native sound and frontend delivery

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

### Original public sound fixture and independent signal expectations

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
  public bytes and reuse existing admission cases where they directly cover
  the behavior. Integrate the families needed by the selected scene; unused
  families may retain only their bounded admission evidence or explicit unknown
  status. Do not assume which family makes music or effects, or require all four
  families solely because the chip provides them. These are small falsifiable
  component/seam cases, not a
  complete YM2610 conformance matrix or a requirement for every family in one
  elaborate guest. Keep fixture expectations, primary chip documentation and
  emulator-derived differential expectations separately identified.

### Selected-scene music, effects and actual frontend evidence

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

### Deterministic isolation and proportionate qualification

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
</decisions>

<canonical_refs>
## Canonical References

### Current scope and policy
- `AGENTS.md` — native/host boundary, evidence, privacy and workflow pauses.
- `.planning/PROJECT.md` — goals, PROJECT-D-45 and the PROJECT-D-48 exception.
- `.planning/METHODOLOGY.md` — specialist/adversarial synthesis and minimal human handoff.
- `.planning/workstreams/first-playable-game/REQUIREMENTS.md` — six pending Phase07 requirements and acceptance contract.
- `.planning/workstreams/first-playable-game/ROADMAP.md` — Phase07 allocation and fixed scenario scope.
- `.planning/workstreams/first-playable-game/STATE.md` — current routing/session.
- `.planning/workstreams/first-playable-game/DEVELOPMENT.md` — ordinary development/rerun policy; historical sections are provenance.
- `.planning/workstreams/first-playable-game/RESEARCH.md` — accepted milestone research, not implementation evidence.
- `.planning/workstreams/first-playable-game/phases/06-active-title-control/06-CONTEXT.md` — selected scene, input and temporal binding decisions.
- `.planning/workstreams/first-playable-game/phases/06-active-title-control/06-UAT.md` — accepted visual/control scope and covered identities.
- `.planning/workstreams/first-playable-game/phases/04-public-playable-tracer/04-VERIFICATION.md` — bounded fixture and chip admissions.
- `.planning/preparation/README.md` and `.planning/preparation/DECISIONS.md` — dated provenance and decision ancestry.

### Runtime, consumers and reusable evidence
- `include/glueyneo/glueyneo.h`, `src/instance.c` and `src/sdk_private.h` — ordinary native contracts, instance state and frame progress.
- `src/mvs/mvs_bus.c` — actual Z80/YM command/timer/sample path; currently discards generated samples.
- `src/chips/z80_candidate.c`, `src/chips/ym2610_candidate.h` and `src/chips/ym2610_candidate.cpp` — admitted interfaces, callback limits, native output and failure containment.
- `third_party/chips/NOTICE.md`, `third_party/ymfm/NOTICE.md` and `third_party/libretro/NOTICE.md` — current exact pins and source/state inventories; these supersede stale pin mentions in old contexts.
- `src/libretro/libretro_core.c` and `third_party/libretro/libretro.h` — AV metadata, content paths, callback formats/processed counts and buffer limits.
- `tests/chips/test_z80.c`, `tests/chips/test_ym2610.c` and `tests/chips/Z80-ADMISSION.md` — bounded component cases; not game sound evidence.
- `tests/fixture/public_guest.c`, `tests/fixture/ORACLE.md` and `tests/fixture/rights-manifest.json` — silent GNFX recipe, independent expectations and rights/generation pattern.
- `tests/mvs/test_mvs.c` and `tests/sdk/test_sdk.c` — original MVS synthetic cases and native isolation patterns.
- `tests/libretro/callback_harness.c` and `tests/libretro/retroarch_smoke.py` — adapter consumer and actual frontend paths, with distinct claims.
- `tools/mvs/mvs_qualify.c` and `tools/mvs/qualify_local_boot.py` — maintained native/private scenario runners and evidence separation.
- `CMakeLists.txt`, `tools/verify_playable.py` and `tools/verify_sdk.py` — existing clean-tree, consumer and diagnostic entrypoints.
- `docs/mvs-media.md` — source-qualified board clock model and current limitations; historical sound-status rows require reconciliation when behavior changes.
- `docs/first-playable-build.md`, `docs/ownership-and-errors.md`, `docs/public-content.md` and `docs/rights-inventory.md` — consumer, ownership, privacy and copying duties.

### External primary implementation references inspected 2026-10-23
- [Pinned ymfm README](https://github.com/aaronsgiles/ymfm/blob/81aec25ccbb98f4873a255f7551ac4dadac59b4a/README.md) and [YM2610 interface](https://github.com/aaronsgiles/ymfm/blob/81aec25ccbb98f4873a255f7551ac4dadac59b4a/src/ymfm_opn.h) — dependency's C++14 requirement, native generation/rate conversion, MAX-fidelity clock/16 and separate output channels; establishes implementation behavior, not silicon fidelity.
- [Current vendored libretro header](https://github.com/libretro/libretro-common/blob/2b96a82bd8479bb3547d271e1eefadc82dd2161e/include/libretro.h) — S16 stereo and batch processed-frame contract. Use this actual pin; earlier contexts' a3194c1 reference is not the vendored revision.
- [Official core-development guidance](https://docs.libretro.com/development/cores/developing-cores/) — frontend ownership, batching and no general libretro thread-safety guarantee; moving documentation, actual header/build pins govern qualification.
- [RetroArch v1.22.2 audio driver](https://github.com/libretro/RetroArch/blob/v1.22.2/audio/audio_driver.c) and [WAV recorder](https://github.com/libretro/RetroArch/blob/v1.22.2/record/drivers/record_wav.c) — recording occurs before device flush, so a recording/returned batch count cannot prove device playback. A tag/source feature does not prove availability in the installed binary; record its actual build identity.
- [Pinned MAME Neo Geo clocks](https://github.com/mamedev/mame/blob/31e52312c59e4d60d70235118bcbccd220f5232e/src/mame/snk/neogeo.h) — selected differential clock model; not original-board measurement. Follow the existing source register in `docs/mvs-media.md` for ancestry.
- [Zilog Z80 CPU manual](https://www.zilog.com/docs/z80/z80cpu_um.pdf), UM008001-1000 — primary CPU timing/interrupt reference; not qualification of the selected game driver.
- [Clang ThreadSanitizer](https://clang.llvm.org/docs/ThreadSanitizer.html) — race detector's purpose and support constraints; neither availability nor a clean result proves all instance behavior.

No external source is admitted as copied code or a fixture merely by citation.
Exact implementation references, source dates and test-oracle ancestry must be
retained when deriving behavioral assertions.
</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets and Patterns
- At discussion baseline `adac7ea7`, `gn_mvs_sound_advance` clocks YM output before
  each Z80 bus edge but discards samples. Clock remainder, callbacks, RAM and
  command/reply state are already tied to one machine.
- The private YM wrapper emits int32 L/R/SSG triplets at its selected MAX fidelity:
  8 MHz / 16 = 500 kHz. Its admission API and existing tests provide bounded
  native-signal observations, not ready-to-play 48 kHz output.
- `gn_advance_frame` accepts GNFX only and reports zero audio frames. The MVS
  libretro branch uses native MVS execution/private video and returns without
  audio delivery. New native sound and adapter plumbing need real consumer proof.
- The adapter's 800-frame buffer belongs to the silent 60 Hz tracer assumption.
  At nominal MVS 202,752 clocks / 12 MHz, 48 kHz corresponds to 811.008 output
  frames per video frame before execution overshoot/delay. This is derived model
  arithmetic, not a measured capacity bound; planning must establish a safe bound.
- Existing synthetic MVS programs, public fixture generation, chip tests,
  callback consumers, scenario replay and SDK isolation avoid a new test stack.

### Integration Points
- Keep sound production in the shared native machine, conversion state with the
  instance and host files/devices/pacing in runners/RetroArch.
- Extend maintained evidence paths with bounded sound observations. Reuse input,
  actual-clock/video interval and source/configuration bindings; do not build
  another per-run permission or publication controller.
- Keep private scenario output separate from public fixture oracles, and update
  affected docs/validators together when the sound contract changes.
</code_context>

<specifics>
## Synthesis, Tradeoffs and Confidence

Player usability favors representative sound in the same working scene. C/API
and integrator concerns favor one deterministic 48 kHz consumer contract over
requiring every host to mix/resample a high-rate three-channel chip stream.
Hardware/audio concerns retain chip-domain expectations, timing ancestry and
explicit conversion limits. Security, licensing and maintenance favor existing
pins, original fixture bytes, checked buffers and a small owned converter.
Testing/operations favor causal controls, distinct consumers and targeted CI.

The strongest alternative is native-rate output with host-side conversion; it
preserves maximum host flexibility but duplicates conversion policy and evidence
across consumers. Reconsider only for a concrete integrator requirement or a
demonstrated quality/maintenance failure of the shared converter. No public raw
chip ABI or arbitrary-rate negotiation is required now.

Adversarial constraints reject noise/DC passing as music, unrelated action passing
as firing sound, truncation hidden by nonzero output, frame-rounding drift,
sample/history leakage across instances, replay from stale sources, recording
mistaken for device playback and synthetic success mistaken for game support.
Use independently justified expectations, controls and current covered identities
to catch these errors; do not accumulate evidence machinery without fault value.

Confidence is high in the inspected delivery/capacity gaps and scope boundaries;
medium in selected conversion and fixture sufficiency until executable evidence;
and unresolved for actual game-driver family use, semantic sound qualification
and installed frontend/device observations. Reopen a recommendation when traces,
signal tests, build constraints or a real consumer need contradict its assumptions.
Further discussion research stops once these risks have concrete validation paths;
research/planning owns the remaining implementation questions.
</specifics>

<deferred>
## Deferred Ideas

Public snapshots/restored continuation, durable saves, full-game/additional
profiles, broad platform/performance claims, chip replacement/C rewrite, generic
audio/plugin frameworks, intra-machine threading and analog/silicon-perfect sound
remain outside this phase. Optional OS capture is a tool choice for a demonstrated
residual, not a new product or mandatory infrastructure project. No new unrelated
capability was requested.
</deferred>

---
*Phase: 07-sound-and-scenario-qualification*
*Context gathered: 2026-10-23*
