# Phase 06: Active Title Control - Context

**Gathered:** 2026-10-20
**Status:** Ready for planning

<domain>
## Phase Boundary

Deliver GAME-03 and GAME-04: enter and control one stated active Metal Slug X
scene in the selected MVS configuration and pinned macOS RetroArch, with
guest-driven movement, firing, required graphics, layering, palettes and
scrolling. Phase05 boot/title acceptance is established; do not replay its
completed plans or confuse a BIOS start indication with active gameplay.

Representative audible sound, the full scenario qualification and broader
instance/audio equivalence remain Phase07. Sound/CPU/board corrections needed
to run this scene belong here; an audible-sound prerequisite does not.
Full-game, additional profiles, snapshots and hardware-perfect fidelity remain
outside this phase. Nothing in this discussion establishes implemented active
play or a new compatibility claim.
</domain>

<decisions>
## Implementation Decisions

The user selected all four areas and explicitly delegated broad specialist
research, adversarial comparison, synthesis and adoption of coherent
recommendations. No additional questionnaire is required for these choices.

### Playable scene and endpoint

- **D6-01:** Target a short opening Mission 1 on-foot segment, entered through
  ordinary boot, coin, start and the normal character-selection path, using
  the default/first character consistently. Demonstrate player movement in
  both horizontal directions, firing and release, combined movement/fire,
  and forward progress far enough for sustained camera/background scrolling.
  End after those effects are established; no boss, vehicle, mission clear
  or full-game proof is required. Research/planning must bind the exact
  start/end landmarks, input schedule, observation windows and finite execution
  bounds before acceptance. This is the selected target, not an assertion
  that the current core can reach it. Do not substitute attract animation or a
  different easier scene silently if the target exposes a material gap.
- **D6-02:** Keep development in a few observable vertical slices: actual
  input-to-guest behavior, active movement/fire, then the scene's coherent
  scrolling/composition and actual frontend proof. Diagnose and repair CPU,
  board, sound-handshake, renderer or harness defects where encountered; do
  not prescribe unsupported opcodes before observing the failure. Carry
  forward coherent instruction-family repairs and first-main-or-sound
  diagnosis from Phase05. Do not create a plan for every new fault.

### Controls and player experience

- **D6-03:** Extend the existing MVS input mask additively with Player 1's
  four digital directions and Neo Geo A-D lines. Preserve existing coin/start
  numeric values and behavior, unsupported-bit rejection and the existing
  setter contract. Keep hardware controls in native code and RetroPad mapping
  in the adapter; do not encode game actions in the machine API. A-D is a small
  coherent board surface, not qualification of every game action or player 2.
- **D6-04:** Use one documented Classic-style default: RetroPad directions
  map to P1 directions; B/A/Y/X map to Neo Geo A/B/C/D; Select inserts Coin1
  and Start is P1 Start. Advertise meaningful input descriptors, with selected
  game action labels verified during research. Let RetroArch own physical
  device/keyboard bindings and remapping. Do not add a mapping-preset subsystem,
  native keyboard handling, autofire, macros or title-specific input patches.
  FBNeo provides precedent for this mapping, not a correctness oracle.
- **D6-05:** Inputs are sampled digital line state: held, released and
  simultaneous buttons must reach the guest deterministically. Carry raw
  opposing-direction lines unless the selected hardware evidence justifies
  resolution; do not invent last-input-wins or host-time debounce. Test
  active-low bus encoding, applicable access widths/mirrors, unchanged unrelated
  status bits, release/reset/unload behavior and instance-local state using
  original guests. Preserve fixture-specific input behavior separately.

### Visible correctness and timing limits

- **D6-06:** Extend the shared owned C software renderer. Required scene
  output includes the visible player and firing effect, scenery, fixed-layer
  HUD, correct relevant overlap/transparency, palettes and coherent scrolling
  across multiple observations. Implement general cited board behavior rather
  than title-specific drawing, overlays, permissive register fallbacks or
  canned frames. Preserve checked dimensions/pitch/capacity and bounded sprite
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
  relevant visible results with controlled sampled-input evidence. Add
  semantic guest/board observations only when validated pixels and controls
  are insufficient, keeping observers outside production game semantics.
  Choose firing windows away from close-contact melee when proving projectiles.
  Distinguish player screen movement from background/camera movement.
- **D6-11:** Use native execution for cheap deterministic diagnosis and exact
  sampled-frame checks, public synthetic guests for independently justified
  input/video regressions, a libretro callback consumer for adapter seams, and
  actual pinned RetroArch for the required interactive result. These establish
  separate claims. The existing public GNFX tracer is not the MVS renderer;
  add original MVS synthetic cases where that seam needs evidence. Select
  representative priority, clipping/wrap, chain/zoom, palette/bank and scrolling
  boundaries according to changed behavior rather than building an exhaustive
  graphics corpus first.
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
  Git and public CI; generic public-safe observer code remains testable. Public CI uses
  original rights-audited fixtures and tests shared seams. Preserve failures,
  unknowns and independent review; synthetic or differential success cannot
  close the private game claim or establish original-hardware truth.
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
</decisions>

<canonical_refs>
## Canonical References

### Scope, current acceptance and policy
- `AGENTS.md` — C/host boundaries, evidence, privacy and workflow pauses.
- `.planning/PROJECT.md` — project goals and owned-core/dependency policy.
- `.planning/METHODOLOGY.md` — specialist synthesis, adversarial review and automated evidence.
- `.planning/workstreams/first-playable-game/REQUIREMENTS.md` — GAME-03/04 and acceptance boundaries.
- `.planning/workstreams/first-playable-game/ROADMAP.md` — Phase06/07 allocation.
- `.planning/workstreams/first-playable-game/STATE.md` — current phase and handoff.
- `.planning/workstreams/first-playable-game/DEVELOPMENT.md` — development policy; its execution-stage Phase05 status prose is superseded by current STATE and completed UAT.
- `.planning/workstreams/first-playable-game/RESEARCH.md` — milestone research, not implementation evidence.
- `.planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-CONTEXT.md` — coherent repairs and existing diagnosis policy.
- `.planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-UAT.md` — current boot/title acceptance, superseding older pending-status narratives.
- `.planning/preparation/README.md` and `.planning/preparation/DECISIONS.md` — dated provenance only.

### Implementation and reusable evidence
- `include/glueyneo/glueyneo.h` and `src/instance.c` — input API, per-instance state, bus, scheduler and shared renderer.
- `src/sdk_private.h`, `src/mvs/mvs_bus.c` and `src/mvs/mvs_protocol.c` — private observation, board/protocol boundaries.
- `src/libretro/libretro_core.c` — current coin/start mapping, video callbacks and AV metadata.
- `tools/mvs/mvs_qualify.c` and `tools/mvs/qualify_local_boot.py` — bounded native scripts, private/public reports and frontend qualification.
- `tests/mvs/test_mvs.c` and `tests/mvs/test_mvs_qualification.py` — original MVS synthetic and runner checks.
- `tests/libretro/callback_harness.c` and `tests/libretro/retroarch_smoke.py` — callback consumer and actual frontend automation; public-tracer semantics are not game controls.
- `tests/fixture/ORACLE.md`, `tests/owned_cpu/ORACLE.md` and `experiments/owned_cpu/SUBSET.md` — fixture/oracle ancestry and CPU limits.
- `docs/mvs-media.md` — pinned input/video/timing source register and modeled limitations.
- `docs/first-playable-build.md`, `tools/verify_playable.py` and `CMakeLists.txt` — existing build/test/consumer integration.
- `docs/public-content.md` and `docs/rights-inventory.md` — private evidence and copying obligations.

### External references inspected 2026-10-20
- `https://docs.libretro.com/development/input-api/` — official RetroPad abstraction and frontend callback ownership; moving documentation, pin actual header for implementation.
- `https://docs.libretro.com/guides/input-and-controls/` — physical/controller/core remapping separation; moving official documentation.
- `https://github.com/libretro/libretro-common/blob/a3194c18ba65ef89734e1898a2f61403c255d368/include/libretro.h` — existing pinned API contract; inspect callback/descriptor requirements before implementation.
- `https://github.com/libretro/RetroArch/blob/v1.22.2/tasks/task_screenshot.c` — pinned-version cached-video screenshot path; no implicit emulated-frame identity.
- `https://github.com/libretro/FBNeo/blob/2dbbac7623fbae1c7894a6437769e8a3adb78610/src/burner/libretro/retro_input.cpp` — Classic numbered input mapping and FIRE01-04 macros; UI precedent, not admitted code or hardware truth.
- `https://www.neogeodev.org/NG.pdf` — SNK programming specification scan, printed Hardware pp.4-6 and10: priority, timer interrupts and visible-period palette cautions. Primary document hosted by a community archive; transcription/scan interpretation needs checking before exact implementation assertions.
- `https://github.com/mamedev/mame/blob/31e52312c59e4d60d70235118bcbccd220f5232e/src/mame/snk/neogeo_spr.cpp` — sprite decoding and temporal scanline rendering; differential reference, not independent silicon evidence.
- `https://github.com/mamedev/mame/blob/31e52312c59e4d60d70235118bcbccd220f5232e/src/mame/snk/neogeo_spr.h` — raw modeled frame/line constants.
- `https://github.com/mamedev/mame/blob/31e52312c59e4d60d70235118bcbccd220f5232e/src/mame/snk/neogeo_v.cpp` — palette/composition model; differential evidence.
- `https://github.com/mamedev/mame/blob/31e52312c59e4d60d70235118bcbccd220f5232e/src/mame/snk/neogeo.cpp` — input and timer model; differential evidence.
- `https://github.com/mamedev/mame/blob/31e52312c59e4d60d70235118bcbccd220f5232e/src/devices/bus/neogeo_ctrl/joystick.cpp` — active-low joystick model; differential evidence rather than physical measurement.

Citation does not admit copied code, a fixture or a dependency. Preserve exact
source/claim ancestry in implementation tests. Hardware-perfect timing and
selected-scene sufficiency remain unestablished until appropriate evidence.
</canonical_refs>

<code_context>
## Existing Code Insights

- At discussion baseline `cd2d7a8f`, `gn_set_mvs_inputs` accepts only coin/start;
  P1 control reads return idle `0xff`. Directions/A-D require real bus changes.
- The native runner's coin/start script ends at a BIOS P1-start indication;
  its existing video continuation uses no input. Neither establishes active play.
- Native and libretro share `gn_private_mvs_render_frame`: 320x224 software
  pixels, backdrop, sprite ordering/zoom and FIX overlay with capacity checks.
  It reads final video state; temporal raster correctness is not implied.
- MVS execution uses a nominal 202,752-clock frame while libretro advertises
  60 Hz. The public fixture has its own 200,000-clock/60 Hz contract.
- Opaque instance state, explicit media/buffer ownership, first-fault reporting,
  pinned source records and original synthetic MVS builders are reusable.
- Extend current native/core/adapter tests at their actual seams. The GNFX
  marker fixture's renderer and reset-per-frame behavior are separate from MVS.
</code_context>

<specifics>
## Synthesis and Confidence

Player usability favors a short recognizable scene and complete P1 controls;
hardware/C architecture favors additive line state and a single shared model;
rendering/timing review requires temporal limitations and coherent pacing;
test/oracle review requires causal controls; security/licensing/operations favor
bounded existing runners, original public cases and private captures. No new
dependency or general framework earns its cost here.

Confidence is high in the inspected input/renderer/pacing gaps and the evidence
boundaries. Confidence in the proposed opening scene's sufficiency is provisional:
actual guest execution must establish reachability, required temporal behavior,
firing semantics and useful landmarks. Change a causal hypothesis when evidence
contradicts it; do not loosen acceptance to preserve a preferred design.
</specifics>

<deferred>
## Deferred Ideas

Audible music/effects and complete scenario qualification remain Phase07.
Player2, alternate control presets, vehicles/bosses/full missions, additional
titles/profiles, public snapshots/saves, complete raster/silicon fidelity,
GPU/SIMD optimization and broader platform/performance claims are not selected.
Scene-required temporal behavior is in scope rather than automatically deferred.
</deferred>

---
*Phase: 06-active-title-control*
*Context gathered: 2026-10-20*
