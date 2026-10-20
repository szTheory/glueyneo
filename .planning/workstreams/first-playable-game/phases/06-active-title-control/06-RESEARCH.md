# Phase 06: Active Title Control — Research

**Researched:** 2026-10-20
**Domain:** C17 MVS input, title-driven guest execution, shared software video, libretro integration, bounded private qualification
**Confidence:** MEDIUM

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions

## Implementation Decisions

The user selected all four areas and explicitly delegated broad specialist
research, adversarial comparison, synthesis and adoption of coherent
recommendations. No additional questionnaire is required for these choices.

### Playable scene and endpoint

- **D6-01:** Target a short opening Mission 1 on-foot segment, entered through
  ordinary boot, coin, start and the normal character-selection path, using the
  default/first character consistently. Demonstrate player movement in both
  horizontal directions, firing and release, combined movement/fire, and
  forward progress far enough for sustained camera/background scrolling. End
  after those effects are established; no boss, vehicle, mission clear or
  full-game proof is required. Research/planning must bind the exact start/end
  landmarks, input schedule, observation windows and finite execution bounds
  before acceptance. This is the selected target, not an assertion that the
  current core can reach it. Do not substitute attract animation or a different
  easier scene silently if the target exposes a material gap.
- **D6-02:** Keep development in a few observable vertical slices: actual
  input-to-guest behavior, active movement/fire, then the scene's coherent
  scrolling/composition and actual frontend proof. Diagnose and repair CPU,
  board, sound-handshake, renderer or harness defects where encountered; do not
  prescribe unsupported opcodes before observing the failure. Carry forward
  coherent instruction-family repairs and first-main-or-sound diagnosis from
  Phase05. Do not create a plan for every new fault.

### Controls and player experience

- **D6-03:** Extend the existing MVS input mask additively with Player 1's four
  digital directions and Neo Geo A-D lines. Preserve existing coin/start
  numeric values and behavior, unsupported-bit rejection and the existing
  setter contract. Keep hardware controls in native code and RetroPad mapping
  in the adapter; do not encode game actions in the machine API. A-D is a small
  coherent board surface, not qualification of every game action or player 2.
- **D6-04:** Use one documented Classic-style default: RetroPad directions map
  to P1 directions; B/A/Y/X map to Neo Geo A/B/C/D; Select inserts Coin1 and
  Start is P1 Start. Advertise meaningful input descriptors, with selected
  game action labels verified during research. Let RetroArch own physical
  device/keyboard bindings and remapping. Do not add a mapping-preset subsystem,
  native keyboard handling, autofire, macros or title-specific input patches.
  FBNeo provides precedent for this mapping, not a correctness oracle.
- **D6-05:** Inputs are sampled digital line state: held, released and
  simultaneous buttons must reach the guest deterministically. Carry raw
  opposing-direction lines unless the selected hardware evidence justifies
  resolution; do not invent last-input-wins or host-time debounce. Test
  active-low bus encoding, applicable access widths/mirrors, unchanged
  unrelated status bits, release/reset/unload behavior and instance-local state
  using original guests. Preserve fixture-specific input behavior separately.

### Visible correctness and timing limits

- **D6-06:** Extend the shared owned C software renderer. Required scene output
  includes the visible player and firing effect, scenery, fixed-layer HUD,
  correct relevant overlap/transparency, palettes and coherent scrolling across
  multiple observations. Implement general cited board behavior rather than
  title-specific drawing, overlays, permissive register fallbacks or canned
  frames. Preserve checked dimensions/pitch/capacity and bounded sprite
  iteration/address arithmetic.
- **D6-07:** Carry the current frame-snapshot renderer forward provisionally.
  It draws spatial scanlines from final video state; this does not model
  video-state changes over visible time. Investigate temporal writes/interrupts
  where they explain a failed scene effect, and add the smallest deterministic
  scanline/event support needed for required output. Do not make complete raster
  accuracy a prerequisite; equally, do not waive required broken composition
  as a generic raster limitation. List residual limitations individually with
  affected observations and evidence. Analog RGB fidelity remains unqualified.
- **D6-08:** Reconcile MVS emulated frame boundaries, instruction overshoot
  accounting and frontend cadence. The inspected model uses 202,752 clocks per
  frame at 12 MHz (about 59.185606 Hz), but the adapter currently advertises
  60 Hz. Source-qualify the chosen model, prove bounded repeated-frame/event
  accounting, and report coherent content-specific timing through libretro;
  preserve the separate public fixture's 60 Hz contract. The arithmetic is
  model-derived, not a physical measurement. Preserve original slowdown where
  modeled; reject overclocking, frame-based game-speed compensation or skipped
  guest work to meet host speed. No performance guarantee is selected.

### Proof of active play and development workflow

- **D6-09:** Extend the maintained native runner with a small bounded
  frame-indexed input sequence and selected checkpoint captures. Support holds,
  releases and combined masks, deterministic ordering, finite execution/output
  bounds and explicit malformed-script errors. Continue beyond the existing
  BIOS P1-start predicate. Reuse the first-fault record; avoid a new debugger,
  trace platform, evidence service or per-run admission system.
- **D6-10:** Separate causal assertions for active player control, firing and
  scrolling. Compare fresh ordinary boots with the same setup and schedules
  differing only in the action under test: omit direction, reverse direction
  where appropriate, omit fire and release controls. No-input still animates;
  LEFT is a valid game input, unlike the old public tracer's ignored-LEFT
  control. Whole-frame change, hashes, OCR, callback counts, BIOS start and
  source-code assertions alone cannot establish these claims. Corroborate
  relevant visible results with controlled sampled-input evidence. Add semantic
  guest/board observations only when validated pixels and controls are
  insufficient, keeping observers outside production game semantics. Choose
  firing windows away from close-contact melee when proving projectiles.
  Distinguish player screen movement from background/camera movement.
- **D6-11:** Use native execution for cheap deterministic diagnosis and exact
  sampled-frame checks, public synthetic guests for independently justified
  input/video regressions, a libretro callback consumer for adapter seams, and
  actual pinned RetroArch for the required interactive result. These establish
  separate claims. The existing public GNFX tracer is not the MVS renderer;
  add original MVS synthetic cases where that seam needs evidence. Select
  representative priority, clipping/wrap, chain/zoom, palette/bank and
  scrolling boundaries according to changed behavior rather than building an
  exhaustive graphics corpus first.
- **D6-12:** Bind frontend evidence to adapter-observed input and successful
  video progress, not host sleeps or keyboard-event submission alone. Keep
  screenshots as lower-bound/interval observations unless an exact submitted
  framebuffer match establishes more. Add small bounded opt-in diagnostics only
  when needed to resolve that binding. Do not require cross-consumer exact-frame
  equality for uncontrolled wall-clock captures. Preserve host ownership of
  pacing and screenshot/input automation. Missing automation authority remains
  a narrow blocker; do not turn unavailable input or an early frontend exit
  into a pass.
- **D6-13:** Automate machine-observable acceptance first and reserve human
  review for residual semantic visual judgment or genuinely unavailable
  evidence. Retain exact code/media/configuration identities, captures and
  derived private diagnostics locally; publish only permitted generic outcomes
  and public build/configuration identities. Keep game/BIOS bytes, private
  probe outputs, exact private-media identities and derived captures out of
  Git and public CI; generic public-safe observer code remains testable. Public
  CI uses original rights-audited fixtures and tests shared seams. Preserve
  failures, unknowns and independent review; synthetic or differential success
  cannot close the private game claim or establish original-hardware truth.
- **D6-14:** Use existing targets, CTest and maintainers' runners; no new runtime
  or test dependency is selected. Prefer a small understandable local module
  or audited copied subset when justified. Copying still requires immutable
  provenance, license/notices, tests and ownership; do not import an emulator
  renderer wholesale. Run focused regressions during repair and applicable
  broader checks at integration/acceptance. DEVELOPMENT.md governs ordinary
  reruns with session/per-invocation resource limits, not lifetime quotas.

### Agent Discretion

Research and planning choose exact landmarks, schedules, limits, checkpoints,
private semantic observers, numeric bit assignments, focused synthetic assets,
event granularity and commands after inspecting current code and sources.
These choices must make the above behavior falsifiable without adding an
architecture framework. Escalate real scope, architecture, security or resource
changes through the installed workflow. Named workflow pauses remain in force.

### Deferred Ideas (OUT OF SCOPE)

Audible music/effects and complete scenario qualification remain Phase07.
Player2, alternate control presets, vehicles/bosses/full missions, additional
titles/profiles, public snapshots/saves, complete raster/silicon fidelity,
GPU/SIMD optimization and broader platform/performance claims are not selected.
Scene-required temporal behavior is in scope rather than automatically
deferred.
</user_constraints>

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|------------------|
| GAME-03 | “A user can enter an active scene and control movement and firing through the documented RetroArch input mapping; results arise from the guest program and emulated machine rather than canned title-specific output.” `[VERIFIED: .planning/workstreams/first-playable-game/REQUIREMENTS.md:40]` | Native input state/API, original-MVS synthetic bus tests, frame-indexed runner extension, causal paired controls, callback adapter tests, and pinned RetroArch observation are mapped below. |
| GAME-04 | “A user can observe the selected active scene's required graphics, layering, palettes, and scrolling, with the supported scene and unresolved raster/timing limitations documented and original hardware slowdown preserved where modeled.” `[VERIFIED: .planning/workstreams/first-playable-game/REQUIREMENTS.md:41]` | Shared snapshot renderer, representative original-MVS pixel regressions, controlled checkpoint captures, frontend evidence boundaries, and source-qualified residual limitations are mapped below. |
</phase_requirements>

## Summary

The main implementation path already exists: MVS controls are per-instance and validated at `gn_set_mvs_inputs`, the shared native/libretro renderer consumes one MVS state, the adapter samples input once before a frame, and the maintained native qualifier already supports bounded coin/start scripts and local captures. The missing slices are concrete: only coin/start are in the public MVS mask and RetroPad adapter; P1 bus reads always return idle controls; the native script ends at a BIOS protocol indication; and actual frontend acceptance reached the selected title but not active play. `[VERIFIED: include/glueyneo/glueyneo.h:31-34; src/instance.c:580-590,983-990,2358-2370; src/libretro/libretro_core.c:286-353; tools/mvs/mvs_qualify.c:19-27,386-427; docs/mvs-media.md:205-239]`

Plan three observable vertical slices: add held digital P1 line state and its active-low MVS bus representation; extend the existing runner and original-MVS synthetic regressions to reach and causally test the selected opening on-foot scene; then repair only scene-observed shared rendering/timing gaps and bind a separate pinned RetroArch run to sampled input and successful video. Do not treat MAME agreement, BIOS-start observation, nonblack output, callback counts, or a whole-frame hash as the private GAME-03/04 oracle. `[VERIFIED: 06-CONTEXT.md:55-123; docs/mvs-media.md:205-239,1189-1221]`

The semantic start/end landmarks, active-play reachability, in-game labels for face-button actions, and whether scene-required video effects depend on temporal writes remain unobserved. Research did not run selected private media or perform game qualification. Bind semantic landmarks at execution with local checkpoints and causal controls; if guest behavior contradicts the proposed scene or exposes a material gap, preserve the result and repair or replan rather than substitute an easier scene. `[VERIFIED: 06-CONTEXT.md:23-28,36-47,157-164; docs/mvs-media.md:221-239]`

**Primary recommendation:** Extend the current C17 input API, bus, adapter, shared renderer and native runner in place; keep game-specific labels and exact scene frame positions provisional until execution evidence establishes them. Use no new dependency. `[VERIFIED: AGENTS.md:7-12; 06-CONTEXT.md:55-123,157-164]`

## Architectural Responsibility Map

| Capability | Primary Tier | Secondary Tier | Rationale |
|------------|-------------|----------------|-----------|
| Digital P1 line state and MVS register behavior | Native core / board | Original-MVS synthetic guest tests | The native API owns held state and address/active-low behavior; tests independently drive guest reads. `[VERIFIED: include/glueyneo/glueyneo.h:249-252; src/instance.c:580-590,983-990,2358-2370]` |
| RetroPad-to-Neo-Geo mapping and descriptors | Libretro adapter | Actual RetroArch | Existing adapter translates Select/Start per `retro_run`; physical-device mapping belongs to the frontend. `[VERIFIED: src/libretro/libretro_core.c:286-311]` `[CITED: https://docs.libretro.com/development/input-api/]` |
| Player movement/fire and scroll causal proof | Native runner and private local observer | Actual RetroArch | Native controls provide exact emulated frame boundaries; frontend proves the selected interactive consumer separately. `[VERIFIED: tools/mvs/mvs_qualify.c:386-427; 06-CONTEXT.md:87-123]` |
| MVS composition, palettes, sprites, FIX and snapshot output | Shared owned renderer | Synthetic MVS tests and frontend callback | One current renderer is called by native and adapter; only guest/video-state issues belong here. `[VERIFIED: src/sdk_private.h:11-18; src/instance.c:3319-3341; src/libretro/libretro_core.c:320-330]` |
| Host pacing, physical controls and screenshots | RetroArch / local qualification harness | Adapter diagnostics | Host owns wall-clock pacing, hardware bindings and screenshot timing; frontend screenshots are not inherently exact emulated-frame evidence. `[CITED: https://docs.libretro.com/development/cores/developing-cores/]` `[CITED: https://github.com/libretro/RetroArch/blob/v1.22.2/tasks/task_screenshot.c]` |

## Project Constraints (from AGENTS.md)

- Keep owned runtime changes in C17 and use the existing target-based CMake, CTest and pinned Unity setup; no package is needed for this phase. `[VERIFIED: AGENTS.md:7,10-11; 06-CONTEXT.md:151-155]`
- Keep the native core free of frontend, host devices, filesystem, network, secrets and wall-clock services. Preserve opaque per-instance state, explicit buffers/ownership/errors and deterministic time. `[VERIFIED: AGENTS.md:8,12; .planning/PROJECT.md:65-69]`
- Keep RetroPad mapping in the libretro adapter and hardware line state in the MVS core. Do not add title-specific core actions, native keyboard input or frontend presets. `[VERIFIED: 06-CONTEXT.md:55-72]`
- Source-qualify behavior, name exact source revision/date and oracle ancestry, and do not treat reference-emulator output as hardware truth. Record residual and unknown behavior. `[VERIFIED: AGENTS.md:17-21; .planning/METHODOLOGY.md:21-46]`
- Add meaningful tests at the changed seams. Preserve failures; reruns diagnose or verify repairs and must not erase outcomes, relax acceptance, or update goldens merely to get green checks. `[VERIFIED: AGENTS.md:18-20,30; .planning/METHODOLOGY.md:66-108]`
- Keep private ROM/BIOS media, hashes, captures, and derived outputs local and ignored. Public regressions use original rights-audited synthetic MVS content. Do not expose machine paths or identities. `[VERIFIED: AGENTS.md:38-42; 06-CONTEXT.md:129-139]`
- Run bounded ordinary development iterations; no lifetime observation quota, finite test slots, per-run admission system, or fresh approval for each run. Keep workflow pauses between GSD steps. `[VERIFIED: AGENTS.md:26-30; .planning/METHODOLOGY.md:68-85]`

## Standard Stack

### Core

| Component | Version / status | Purpose | Recommendation |
|-----------|------------------|---------|----------------|
| Owned native core | C17 | Per-instance P1 line state, active-low bus read and shared MVS renderer | Extend current interfaces and MVS board code; do not route frontend device IDs into the core. `[VERIFIED: AGENTS.md:7-12; include/glueyneo/glueyneo.h:249-252; src/instance.c:2358-2370]` |
| Libretro API | Existing pinned header revision `a3194c18ba65ef89734e1898a2f61403c255d368` | RetroPad sampling, descriptors, content frame and video callback | Use the existing local header; frontend owns physical mapping and cadence. `[VERIFIED: 06-CONTEXT.md:190-203]` `[CITED: https://github.com/libretro/libretro-common/blob/a3194c18ba65ef89734e1898a2f61403c255d368/include/libretro.h]` |
| CMake / CTest / Ninja / Unity | Existing project configuration | Build and test native, MVS and adapter seams | Reuse configured presets and current test target. No install or test-framework migration. `[VERIFIED: AGENTS.md:7; .planning/config.json:20-25; CMakeLists.txt:584-623]` |
| Pinned RetroArch | `1.22.2` | Required selected macOS interactive consumer | Reuse the existing local automation and version check; do not equate test callback output with frontend acceptance. `[VERIFIED: tests/libretro/retroarch_smoke.py:28-33; docs/mvs-media.md:221-239]` |

### Supporting

| Component | Purpose | When to use |
|-----------|---------|-------------|
| `tools/mvs/mvs_qualify.c` | Bounded frame execution and private local checkpoints | Extend for ordered digital input changes and active-scene checkpoints; retain current first-fault reporting. `[VERIFIED: tools/mvs/mvs_qualify.c:19-38,386-427]` |
| `tests/mvs/test_mvs.c` | Original synthetic MVS guest and board regressions | Add input-lane, lifecycle/isolation and renderer tests for changed behaviors. `[VERIFIED: CMakeLists.txt:584-623]` |
| `tests/libretro/callback_harness.c` | Fake libretro callback consumer with native reference | Extend P1 mapping tests without importing GNFX tracer semantics. `[VERIFIED: tests/libretro/callback_harness.c:21-39,69-78,124-139]` |
| `tests/libretro/retroarch_smoke.py` | Actual pinned frontend automation | Reuse for local private content only during the approved execution/verification step. `[VERIFIED: tests/libretro/retroarch_smoke.py:1-3,28-33]` |

**Installation:** None. The phase selects no new runtime or test dependency. `[VERIFIED: 06-CONTEXT.md:151-155]`

## Architecture Patterns

### Guest input to rendered scene

```mermaid
flowchart LR
  Pad[RetroPad sampled by frontend] --> Adapter[libretro adapter: sampled state to MVS mask]
  Adapter --> API[per-instance MVS input state]
  API --> Bus[active-low P1 bus read by guest]
  Bus --> Guest[ordinary guest program and board execution]
  Guest --> State[guest-produced CPU / video state]
  State --> Renderer[shared owned snapshot renderer]
  Renderer --> Callback[libretro software video callback]
  Renderer --> Native[bounded native frame checkpoints]
  Callback --> RA[RetroArch presentation and host-paced capture]
```

`retro_run()` polls input, updates the MVS mask, runs one nominal MVS frame, calls the common renderer and submits a video callback. The callback harness currently validates only the public fixture's RIGHT control, so expand its synthetic guest contract for MVS independently. `[VERIFIED: src/libretro/libretro_core.c:286-330; tests/libretro/callback_harness.c:21-32,69-78,124-139]`

### Input seam and bit assignment

Current API discrete values are exactly:

```c
#define GN_MVS_INPUT_COIN1 UINT32_C(0x00000001)
#define GN_MVS_INPUT_P1_START UINT32_C(0x00000002)
#define GN_MVS_INPUT_SUPPORTED_MASK \
    (GN_MVS_INPUT_COIN1 | GN_MVS_INPUT_P1_START)
```

`[VERIFIED: include/glueyneo/glueyneo.h:31-34]` The setter rejects any bit outside the supported mask, requires a loaded MVS image and stores a changed mask in that instance; it does not merge controls with prior held state. Existing P1 control reads select the high byte of the control word and currently produce `0xff` idle in the control lane. `[VERIFIED: src/instance.c:580-590,983-990,2358-2370]`

**Recommended implementation:** Preserve those quoted coin/start values and add eight unique line bits in the unused low mask positions. Proposed values are UP `0x00000004`, DOWN `0x00000008`, LEFT `0x00000010`, RIGHT `0x00000020`, A `0x00000040`, B `0x00000080`, C `0x00000100`, D `0x00000200`. These values are an agent-discretion proposal, not current API facts; confirm consistency with the next available public ABI/versioning contract before implementation. `[ASSUMED]`

Make the API describe held state: the adapter should send the complete current mask each `retro_run`, so release clears a bit on the next sample. In the bus, combine defined active-low control bits with the existing idle/status values while preserving unrelated DIP/status bits, byte widths and mirrors. Keep opposite directions independently represented unless a source-backed board behavior requires otherwise. Add descriptors using named RetroPad constants from the pinned header; keep physical controls and remapping in RetroArch. `[VERIFIED: include/glueyneo/glueyneo.h:249-252; src/instance.c:580-590,983-990,2358-2370; 06-CONTEXT.md:55-83]` `[CITED: https://docs.libretro.com/development/input-api/]`

**Game labels remain open.** The implementation decision expects meaningful action descriptors, but the research did not run the private scene and did not find primary source evidence establishing which game action each face button produces in the selected revision. Keep board descriptors as Neo Geo A/B/C/D until an authorized local scene observation verifies any “fire”, “jump”, or other game label. D6-04 calls for checking this; do not treat a reference emulator's label as correctness evidence. `[ASSUMED]`

### Active scene landmark and causal schedule

Do not name a numeric frame for active play in the plan: no such frame has been observed. Use a semantic execution-calibrated `T0`: first complete rendered frame after ordinary boot, coin/start and default-first-character selection where the player, live playfield and HUD are simultaneously recognizable and are not an attract, title or character-selection state. Save the relative frame index and local image when that condition is first verified. `[ASSUMED]`

For an initial calibration, use fresh ordinary boots with identical coin/start/character-selection inputs and only one tested action changed between each pair. Suggested relative holds are 30 frames for a short directional/fire response and up to 120 frames for forward-scrolling evidence, with checkpoints at start, 60 and 120. Compare a direction against neutral and its reverse; compare a fire hold against released/no-fire at a visible safe distance; compare combined fire+direction against direction-only; compare forward movement against an identical no-input run to distinguish player movement from camera/background movement. These are candidate windows, not observed game timing. Recalibrate the smallest effective windows during execution without relaxing required effects. `[ASSUMED]` `[VERIFIED: 06-CONTEXT.md:36-47,87-106]`

Set a per-invocation frame ceiling before the first private run. A conservative planning candidate is at most 1,200 frames after BIOS start observation (roughly 20.3 emulated seconds at the modeled frame rate), with at most six selected image checkpoints and the existing host timeout/report limits retained unless execution evidence demonstrates they obstruct the approved scenario. This is a proposed finite development bound, not a performance guarantee or a new lifetime quota. Verify wall time and private output sizes on the first authorized run; retain timeouts and faults as outcomes. `[ASSUMED]` `[VERIFIED: tools/mvs/mvs_qualify.c:19-22; docs/mvs-media.md:1399-1408]`

The current script parser only represents ordered `coin@N,start@N` edges in a 64-frame script and returns at BIOS P1 indication. Quote from its source: `#define MAX_INPUT_SCRIPT_FRAMES 64u` and `#define MAX_VIDEO_ADVANCE_FRAMES UINT32_C(600)`. `[VERIFIED: tools/mvs/mvs_qualify.c:19-22]` The existing 120-second qualifier timeout and 256 one-million-cycle chunks bound host and diagnostic work; active-frame schedule bounds should be explicit and separate rather than expanding an unbounded loop. The in-repo timing model is `#define GN_MVS_LINE_CYCLES UINT64_C(768)`, `#define GN_MVS_FRAME_LINES UINT64_C(264)`, and `#define GN_MVS_FRAME_CYCLES (GN_MVS_LINE_CYCLES * GN_MVS_FRAME_LINES)`. `[VERIFIED: src/instance.c:27-34; docs/mvs-media.md:1399-1408]`

### Frame snapshot, raster timing and frontend cadence

The private renderer is documented as a pure observation of current MVS video state: it neither runs the guest nor advances emulated time. It validates exact `320x224` dimensions, minimum row pitch, size-overflow arithmetic and caller capacity. `[VERIFIED: src/sdk_private.h:11-18; src/instance.c:3319-3341]` This means captures at a scheduled guest frame are deterministic snapshots, while a RetroArch screenshot normally sees a frontend cached frame, not an automatically bound core frame. `[CITED: https://github.com/libretro/RetroArch/blob/v1.22.2/tasks/task_screenshot.c]`

The source register records the MAME model's priority/composition, sprite caps, zoom and palette behaviors at immutable revision `31e52312c59e4d60d70235118bcbccd220f5232e`; these are differential implementation references, not independent hardware truth. Example exact register entries include `MAX_SPRITES_PER_SCREEN = 381`, `MAX_SPRITES_PER_LINE = 96`, and the MAME draw order `m_sprgen->draw_sprites(...); m_sprgen->draw_fixed_layer(...);`. `[VERIFIED: docs/mvs-media.md:1212-1218]` SNK's programming specification is a primary source for board-level architecture; its scanned timing/priority text is hosted by a community archive and should be checked against the scan before using a value to assert implementation behavior. `[CITED: https://www.neogeodev.org/NG.pdf]`

The current adapter's exact timing value is `info->timing.fps = 60.0;`; its frame call uses `#define GN_MVS_FRAME_CYCLES UINT64_C(202752)`. `[VERIFIED: src/libretro/libretro_core.c:19-21,137-145]` The D6 timing decision says 202,752 cycles per modeled frame at 12 MHz gives approximately 59.185606 Hz, while preserving a distinct 60 Hz public fixture. This is arithmetic from a modeled budget, not a measurement. Do not compensate through host pacing, skipped CPU work, frame-rate time scaling or overclocking. `[VERIFIED: 06-CONTEXT.md:99-109; docs/mvs-media.md:194-204]` `[CITED: https://docs.libretro.com/development/cores/developing-cores/]`

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|------------|-------------|-----|
| Physical controller/keyboard mapping | Native keyboard or device subsystem, presets, macros or autofire | RetroArch's physical/remapping support plus one adapter-level RetroPad mapping | Keeps host devices out of the portable core and follows the selected ownership boundary. `[VERIFIED: 06-CONTEXT.md:63-72]` `[CITED: https://docs.libretro.com/guides/input-and-controls/]` |
| Full raster/video event framework | Generic event/timing platform or speculative scanline engine | Current shared snapshot renderer, with the smallest deterministic temporal support demonstrated necessary by the scene | Current renderer is pure snapshot; D6-07 explicitly gates temporal changes on observed required effects. `[VERIFIED: src/sdk_private.h:11-18; 06-CONTEXT.md:88-98]` |
| New qualification/evidence service | Debugger, tracing service, per-run admission or lifetime observation counter | Existing bounded native qualifier and local private outputs | Phase decision explicitly reuses its runner and first-fault record. `[VERIFIED: 06-CONTEXT.md:110-123,151-155; tools/mvs/mvs_qualify.c:19-38]` |
| Whole emulator renderer reuse | MAME renderer import or broad external graphics dependency | Small source-qualified C behavior in the owned renderer plus original-MVS tests | Preserves the small dependency tree and forces license/source ownership for copied code. `[VERIFIED: AGENTS.md:9-11,17; 06-CONTEXT.md:88-98,151-155]` |

## Common Pitfalls

1. **Promoting BIOS handoff to playable acceptance.** The existing progress observer reports a BIOS P1 start indication, not title/game acceptance. Continue controlled execution until the active-scene semantic landmark is visibly established. `[VERIFIED: docs/mvs-media.md:205-220]`
2. **Treating all frame difference as input response.** No-input animation continues. Use paired fresh boots differing only in the tested action, and inspect the relevant player/projectile/landmark regions with a neutral or opposite-action control. `[VERIFIED: 06-CONTEXT.md:87-106]`
3. **Conflating player motion with camera movement.** Track both player position relative to screen and multiple static background landmarks across successive frames. A single frame cannot prove sustained scrolling. `[VERIFIED: 06-CONTEXT.md:36-47,95-106]`
4. **Reusing public GNFX fixture expectations for MVS.** The fixture's RIGHT response and its ignored LEFT control are fixture-specific. Test P1 MVS wiring with original synthetic MVS guests; retain the public fixture contract. `[VERIFIED: 06-CONTEXT.md:77-83,112-119; tests/libretro/callback_harness.c:69-78]`
5. **Assuming frontend key injection or screenshot timing equals guest sampling.** Record adapter-observed mask changes and successful video callbacks. Treat host screenshot as interval/lower-bound evidence unless an exact submitted framebuffer is matched. `[VERIFIED: 06-CONTEXT.md:124-127; src/libretro/libretro_core.c:292-330]` `[CITED: https://github.com/libretro/RetroArch/blob/v1.22.2/tasks/task_screenshot.c]`
6. **Widening held-state or mask behavior accidentally.** Unsupported bits must still fail; changes must stay per-instance; release, reset, successful load and destroy must not leave stale line state. `[VERIFIED: include/glueyneo/glueyneo.h:249-252; src/instance.c:2358-2370; 06-CONTEXT.md:55-83]`
7. **Using MAME as final oracle or a scan as perfect transcription.** Cite exact revision and modeled behaviors, but label differential evidence as such. Check the SNK scan and use selected-game observations only for local game claims. `[VERIFIED: docs/mvs-media.md:1212-1221]` `[CITED: https://www.neogeodev.org/NG.pdf]`
8. **Hiding an early stop, timeout or broken required effect behind a broader bound.** Keep complete frame counts and first-fault/error status, preserve failed artifacts locally, and change a limit only after diagnosis with a stated resource rationale. `[VERIFIED: docs/mvs-media.md:205-218,1399-1408; AGENTS.md:19-20,30]`

## Code Examples

The existing configured commands are sourced verbatim from `.planning/config.json`: `"build_command": "cmake --preset owned-debug && cmake --build --preset owned-debug"` and `"test_command": "ctest --preset owned-debug"`. `[VERIFIED: .planning/config.json:54-55]` The test preset is the full current CTest suite; narrow `ctest -R` selections may be used for focused regression iterations, followed by the configured full command at integration.

Suggested CTest slices for the implementation are `mvs_synthetic_trace`, `mvs_callback_contract`, `mvs_board_behavior`, and the newly extended relevant regression. The existing CMake registrations bind these test names to `mvs_test` or the Python qualification harness. `[VERIFIED: CMakeLists.txt:584-623]` These tests were inspected, not run during research.

For private local execution, reuse the existing `python3 tools/mvs/qualify_local_boot.py` workflow, which already performs identity/freshness checks and local report handling. Extend its schema only as needed for bounded active-frame schedules/checkpoints. Run this only during the authorized execute/verify step; research did not import media or invoke a private game. `[VERIFIED: docs/mvs-media.md:1386-1415]`

## Environment Availability

| Dependency | Required by | Available | Version / observation | Fallback |
|------------|-------------|-----------|-----------------------|----------|
| CMake and Ninja | Existing owned build presets | ✓ | CMake 4.4.3; Ninja 1.13.2; `owned-debug` preset present | None needed. `[VERIFIED: local version/preset probes]` |
| CTest | Unit/integration test execution | ✓ | CTest 4.4.3 | None needed. `[VERIFIED: local version probe]` |
| Python | Existing runner and automation scripts | ✓ | Python 3.14.4 installed; compatibility with every optional tool not asserted | Existing Python scripts remain the path; failures should be diagnosed as part of execution. `[VERIFIED: local version probe]` |
| Pinned RetroArch | Actual frontend consumer proof | ✓ | Application reports `1.22.2`; current source acceptance is Phase05 title/boot, not active play | Use installed app during authorized local execution; no frontend substitute closes GAME-03/04. `[VERIFIED: tests/libretro/retroarch_smoke.py:28-33; docs/mvs-media.md:221-239]` |

No game or BIOS media availability was probed or used in research; this phase's private qualification is reserved for its execution step. No external package is selected, so Package Legitimacy Audit is not applicable. `[VERIFIED: 06-CONTEXT.md:151-155]`

## Validation Architecture

Nyquist validation is enabled: `"nyquist_validation": true`. Security enforcement is enabled at ASVS level `1`. `[VERIFIED: .planning/config.json:20-25,48-50]`

### Test Framework

| Property | Value |
|----------|-------|
| Framework | CMake/CTest with existing Unity-backed `mvs_test` executable and Python qualification contract tests. `[VERIFIED: CMakeLists.txt:584-623]` |
| Config file | CMake presets and test registration in `CMakeLists.txt`. `[VERIFIED: CMakeLists.txt:584-623]` |
| Quick run command | `ctest --preset owned-debug -R '^(mvs_synthetic_trace|mvs_callback_contract|mvs_board_behavior)$'` (targeted recommendation; not run during research). |
| Full suite command | `ctest --preset owned-debug` (configured command). `[VERIFIED: .planning/config.json:54-55]` |
| Build command | `cmake --preset owned-debug && cmake --build --preset owned-debug` (configured command). `[VERIFIED: .planning/config.json:54-55]` |

### Phase Requirements → Test Map

| Req ID | Behavior | Test type | Automated command | File exists? |
|--------|----------|-----------|-------------------|--------------|
| GAME-03 | Additive mask validation, per-instance held/release state, active-low bus values at supported widths/mirrors, no unrelated status changes; original MVS synthetic guest responds to left/right/fire and releases. | Unit + synthetic guest + callback integration | `ctest --preset owned-debug -R '^(mvs_synthetic_trace|mvs_callback_contract|mvs_board_behavior)$'` | `tests/mvs/test_mvs.c`, `tests/libretro/callback_harness.c` exist; extend for MVS controls. `[VERIFIED: CMakeLists.txt:584-623; tests/libretro/callback_harness.c:21-39,69-78]` |
| GAME-03 | Native controlled schedule reaches active play and paired contrasts establish movement, firing/release and combined input; actual frontend observes sampled controls with video progress. | Native local acceptance + frontend smoke, private media only | `python3 tools/mvs/qualify_local_boot.py --acceptance --frontend` after bounded script extension, with selected media configured locally | Runner exists and this is the documented current Phase05 acceptance entrypoint; Phase06 script/assertions need extension. `[VERIFIED: .planning/workstreams/first-playable-game/DEVELOPMENT.md:64-70]` |
| GAME-04 | Synthetic original-MVS assertions cover the changed priority, clipping/wrap, chain/zoom, palette/bank or scroll behavior; native selected-frame checkpoints show required scene composition across multiple observations. | Unit/pixel regression + native local acceptance | Targeted `ctest` slice above; private qualifier only in execution | `tests/mvs/test_mvs.c`, `tools/mvs/mvs_qualify.c` exist; add only changed-behavior regressions and selected checkpoint support. `[VERIFIED: CMakeLists.txt:584-623; tools/mvs/mvs_qualify.c:19-38,386-427]` |
| GAME-04 | Pinned RetroArch presents guest-derived output and its limits distinguish successful callback progress from exact screenshot frame identity. | Actual frontend integration + residual human semantic review if pixel evidence cannot classify scene | Existing frontend smoke with local private content; screenshot review only for unresolved semantics | Automation exists and Phase05 evidence covers title only; active gameplay is not yet accepted. `[VERIFIED: tests/libretro/retroarch_smoke.py:1-3,28-33; docs/mvs-media.md:221-239]` |

### Sampling Rate

- Per task commit: run the focused input/renderer/callback CTest slice above.
- Per wave integration: build `owned-debug`, then run the full `ctest --preset owned-debug` command.
- Phase gate: full public suite plus current-revision bounded private native and actual pinned RetroArch checks for the selected opening scene. Keep machine assertions, visual semantic review, failed/unknown outcomes and private outputs distinct. `[VERIFIED: 06-CONTEXT.md:110-139; AGENTS.md:18-20]`

### Wave 0 Gaps

- Existing test files and registrations cover the required seams. No new framework, dependency or test-file scaffold is required. Add concrete test cases to current targets for eight lines, held/released/simultaneous state, direction opposition, lifecycle/isolation, and changed scene renderer behavior. `[VERIFIED: CMakeLists.txt:584-623; include/glueyneo/glueyneo.h:249-252; 06-CONTEXT.md:77-123]`
- Extend the runner's schedule and checkpoint contract with bounded malformed/order/overflow cases before private runs; current parser handles only the coin/start prelude. `[VERIFIED: tools/mvs/mvs_qualify.c:19-27,318-345,386-427]`
- Exact private scene landmarks, input windows and meaningful action labels are execution calibration, not Wave 0 facts. `[ASSUMED]`

## Security Domain

Security enforcement is enabled and the project uses ASVS level 1 as its configured review baseline. `[VERIFIED: .planning/config.json:48-50]`

### Applicable ASVS Categories

| ASVS category | Applies | Standard control |
|---------------|---------|------------------|
| V2 Authentication | No | No authentication surface is added. |
| V3 Session Management | No | No session or remote user state is added. |
| V4 Access Control | No | No role or access-control surface is added. |
| V5 Input Validation | Yes | Reject unsupported input bits and malformed/unordered/out-of-bound schedule events; preserve checked buffer and size arithmetic. `[VERIFIED: src/instance.c:2358-2370,3319-3341; tools/mvs/mvs_qualify.c:318-345]` |
| V6 Cryptography | No | Do not add cryptography; identity hashes remain evidence labels, not proof of media redistribution rights. `[VERIFIED: AGENTS.md:38-40]` |

### Known Threat Patterns

| Pattern | STRIDE | Mitigation |
|---------|--------|------------|
| Malformed/oversized frame schedule | Tampering / Denial of Service | Checked integer parsing, strictly bounded frames, stable error, no unbounded loop or output. `[VERIFIED: tools/mvs/mvs_qualify.c:318-345]` |
| Unsupported bits or malformed API lifecycle | Tampering | Preserve `GN_STATUS_INVALID_ARGUMENT`/state/profile errors and test that prior held state is not changed by rejected input. `[VERIFIED: src/instance.c:2358-2370]` |
| Oversized/corrupt frame capture arithmetic | Denial of Service / memory safety | Retain checked pitch overflow and output capacity validation. `[VERIFIED: src/instance.c:3335-3341]` |
| Private game/BIOS data or derived diagnostics in public output | Information Disclosure | Keep selected media, captures and derived evidence ignored/local; expose only generic public outcome and public build/config identity. `[VERIFIED: AGENTS.md:38-42; 06-CONTEXT.md:129-139]` |

## State of the Art

| Previous/current approach | Phase06 direction | Impact |
|---------------------------|-------------------|--------|
| Current adapter samples only Select/Coin1 and Start/P1 Start | Extend one whole held-state mask with directions and Neo Geo A-D; keep translation in adapter and active-low semantics in MVS | Guest-visible control without adding host services or title-specific action APIs. `[VERIFIED: src/libretro/libretro_core.c:292-303; 06-CONTEXT.md:55-72]` |
| Native acceptance ends at BIOS P1-start handoff; later no-input capture is bounded separately | Continue deterministic frame-indexed control through the semantic active-scene landmark | Avoid mistaking protocol handoff or attract movement for GAME-03/04. `[VERIFIED: docs/mvs-media.md:205-239; tools/mvs/mvs_qualify.c:386-427]` |
| One final-state frame snapshot | Keep it unless a required effect fails and evidence identifies temporal change as cause | Bounded move toward scene-sufficient behavior without claiming full raster fidelity. `[VERIFIED: src/sdk_private.h:11-18; 06-CONTEXT.md:88-98]` |

## Assumptions Log

| # | Claim | Section | Risk if wrong |
|---|-------|---------|---------------|
| A1 | The next public mask positions can safely be assigned to directions and A-D using the proposed powers-of-two sequence. | Architecture Patterns: Input seam | Public API compatibility; confirm against versioning contract before implementation. |
| A2 | Neo Geo A is the selected revision's fire action and A/B/C/D labels can be mapped to meaningful title actions. | Architecture Patterns: Input seam | Incorrect descriptors and controls; verify from observed active gameplay before publishing semantic labels. |
| A3 | The chosen opening on-foot scene can be reached with the current BIOS/start/character-selection path, and the proposed semantic `T0` is recognizable. | Architecture Patterns: Active scene landmark | Scope reachability or wrong scene classification; prove on execution and preserve failure. |
| A4 | A 30-frame response window and up to 120-frame scrolling window provide useful initial calibration. | Architecture Patterns: Active scene landmark | Missed/ambiguous effects; calibrate with bounded paired runs before acceptance. |
| A5 | A 1,200-frame post-start ceiling and six checkpoints are enough to enter and establish all required effects within the current host timeout. | Architecture Patterns: Active scene landmark | False timeout or excessive work; measure first execution, keep all outputs bounded and use evidence-led revision. |
| A6 | The installed Python 3.14.4 runtime is compatible with every script/optional tool involved. | Environment Availability | Script/runtime compatibility; probe the actual command at execution, without asserting support from absent metadata. |

## Open Questions

1. **What exact frame is the active-scene start and what final observation closes the segment?** Current evidence identifies the target semantically but provides no observed frame indices. Bind `T0` and the end condition during the first bounded local run using player, live HUD and persistent background landmarks; do not fabricate a frame or use the BIOS P1 event.
2. **Which game actions should input descriptors name?** Research inspected primary API and project sources but did not obtain primary evidence of the selected private revision's face-button action labels. Use Neo Geo line names until an authorized scene observation confirms semantic labels.
3. **Does this scene require temporal video writes to show its required layers or palettes?** Current renderer snapshots final state and contains no general raster-time simulation. Add event/scanline support only for a reproducible required scene miss with an explained source/timing model; list unimplemented effects individually.
4. **Does content-specific frame timing need a libretro AV metadata update?** Current MVS budget and adapter FPS differ. Reconcile D6's modeled 202,752/12 MHz budget, frontend callback cadence and existing 60 Hz public fixture during implementation; preserve emulated slowdown and add repeated-frame event-accounting regression.
5. **Are the existing qualifier's current report/capture bounds sufficient for paired active-scene runs?** The source sets a 120-second local qualifier timeout, `256` one-million-cycle prelude chunks and a 64-frame prelude script. The proposed active horizon is unmeasured. Check execution time/output sizes before changing only the necessary per-invocation bound; no lifetime quota applies.

## Sources

### Primary / in-repository (HIGH confidence for current code and project contract)

- `AGENTS.md` — C/host boundaries, evidence, privacy and iteration policy; opened this session.
- `.planning/PROJECT.md`, `.planning/METHODOLOGY.md` — C17 architecture, dependency, adversarial synthesis and evidence rules; opened this session.
- `.planning/config.json` — configured validation, security and build/test commands; opened this session.
- `.planning/workstreams/first-playable-game/{STATE.md,REQUIREMENTS.md,ROADMAP.md,DEVELOPMENT.md}` — active milestone acceptance and phase boundaries; opened this session.
- `.planning/workstreams/first-playable-game/phases/06-active-title-control/06-CONTEXT.md` — locked D6 decisions and execution discretion; opened this session.
- `include/glueyneo/glueyneo.h`, `src/instance.c`, `src/sdk_private.h`, `src/libretro/libretro_core.c` — current input, bus, renderer and adapter implementation.
- `tools/mvs/mvs_qualify.c`, `tests/mvs/test_mvs.c`, `tests/mvs/test_mvs_qualification.py`, `tests/libretro/callback_harness.c`, `tests/libretro/retroarch_smoke.py`, `CMakeLists.txt` — maintained native, synthetic and frontend seams.
- `docs/mvs-media.md` — current Phase05 title acceptance boundaries, bounded runner behavior, private-output policy, pinned MAME differential source register.

### Official / primary external references (CITED; verified 2026-10-20)

- [Libretro Input API](https://docs.libretro.com/development/input-api/) — RetroPad abstraction, core polling and input descriptors; frontend remains responsible for physical device mapping.
- [Libretro core development guide](https://docs.libretro.com/development/cores/developing-cores/) — `retro_run` frame/video callback responsibilities and frontend-paced AV timing.
- [Pinned libretro.h](https://github.com/libretro/libretro-common/blob/a3194c18ba65ef89734e1898a2f61403c255d368/include/libretro.h) — exact header contract and descriptor/constants source for implementation.
- [RetroArch 1.22.2 screenshot path](https://github.com/libretro/RetroArch/blob/v1.22.2/tasks/task_screenshot.c) — screenshot consumes frontend cached video; exact emulated frame is not implicit.
- [SNK Neo Geo specification scan](https://www.neogeodev.org/NG.pdf) — primary-era hardware/software specification; hosted OCR/transcription needs scan review before using values as exact evidence.

## Metadata

**Confidence breakdown:**

- Existing seams and validation design: HIGH — source files and test registrations were opened directly.
- Libretro boundary and host/core ownership: MEDIUM — official documentation and pinned headers support the API split; actual selected active-play behavior remains untested.
- Scene landmark, face-button action labels and initial bounds: LOW — intentionally marked assumed; requires local execution calibration.

**Research date:** 2026-10-20
**Valid until:** 2026-11-19 for stable local architecture; refresh moving Libretro documentation if the pinned API/RetroArch version changes.
