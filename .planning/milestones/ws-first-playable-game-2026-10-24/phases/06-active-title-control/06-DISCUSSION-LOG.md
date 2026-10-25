# Phase 06: Active Title Control - Discussion Log

> **Audit trail only.** Downstream agents use 06-CONTEXT.md for decisions.

**Date:** 2026-10-20
**Areas discussed:** Playable scene and endpoint; controls and player experience;
visible correctness and limitations; proof of active play.

## User Direction

The initial selection offered all four areas. The user chose all and requested
breadth/depth across relevant stakeholder and specialist perspectives, primary
research, adversarial challenge and a coherent recommendation set adopted
without further polling. The user reiterated a preference for small, flat
dependency trees and understandable local/copied implementations when justified.
This is delegated synthesis, not four separately answered multiple-choice loops.

Three independent specialist investigations covered scene/controls,
graphics/timing and evidence/development. The orchestrator inspected current
input/renderer/runner seams, reconciled their recommendations and requested an
independent adversarial review of the resulting context. Roles considered were
player/product usability, frontend integration, hardware/model accuracy, C/API
architecture, deterministic timing, 2D rendering, testing/oracle ancestry,
memory/input safety, privacy/licensing, maintenance and CI/resource cost.
Unrelated language/framework or distributed-system designs did not add value.

## Playable Scene and Endpoint

| Option | Benefit | Cost or failure mode | Selected |
|--------|---------|----------------------|----------|
| Opening Mission 1 on-foot segment through movement, firing and sustained scrolling | Small useful player result, bounded causal checks | Exact landmarks/limits need executable discovery | Yes |
| Stop at start indication or first changed image | Cheap checkpoint | Does not prove active gameplay or required scrolling | No |
| Complete first mission | Broader play coverage | Vehicles/bosses and wider CPU/board demands expand the denominator | No |

**Adopted:** D6-01/02. Use ordinary guest entry and consistent default/first
character. Plan exact landmarks and finite input/observation windows; no RAM
patches, canned starts or save-state bypass. Keep fault-driven coherent repairs
inside small behavior slices. Scene reachability remains unverified.

## Controls and Player Experience

| Option | Benefit | Cost or failure mode | Selected |
|--------|---------|----------------------|----------|
| Only movement/fire lines | Small first diagnostic slice | Incomplete board interface hinders normal selection/aiming/jumping | No, except as development ordering |
| Full digital P1 with one Classic default | Small coherent hardware interface, additive API, established mapping precedent | East-face jump may not suit every player | Yes |
| Full P1 with Modern default | Familiar south-face jump | Different default with no correctness advantage | No; frontend remapping remains available |
| Multiple core mapping presets/macros | More convenience choices | Additional configuration and semantics unnecessary for the selected claim | No |

**Adopted:** D6-03/04/05. Preserve old mask values; add directions and A-D.
RetroPad B/A/Y/X maps to Neo A/B/C/D, Select to Coin1, Start to P1Start.
Transmit held/released/simultaneous lines, including opposing directions, without
inventing title-specific resolution. Test polarity, mirrors/widths, unrelated
bits, lifecycle and instance separation. Actions beyond movement/fire are not
new acceptance requirements just because their board lines exist.

**Research:** Exact pinned FBNeo source distinguishes Classic and Modern;
official Libretro docs place physical bindings/remaps in the frontend. MAME's
joystick implementation supplies model evidence, not physical-board truth.
No code reuse or dependency admission is authorized by these citations.

## Visible Correctness and Limitations

| Option | Benefit | Cost or failure mode | Selected |
|--------|---------|----------------------|----------|
| Existing shared snapshot renderer plus scene-qualified repairs | Reuses owned C and synthetic tests | Temporal writes may invalidate final-state composition | Yes, provisionally |
| Deterministic scanline/event support for demonstrated required effects | Represents changing video state | More event/buffer/reset/continuation complexity | Conditional repair path |
| Full raster/silicon/analog accuracy before active play | Broad theoretical coverage | Disproportionate scope and unavailable physical oracle | No |
| Mask missing effects with overlays or classify them all as limitations | Short path to apparent success | Violates guest-driven required output | No |

**Adopted:** D6-06/07/08. Require visible player/firing, scenery, FIX HUD,
relevant priority/transparency/palettes and multi-observation scrolling.
Keep required temporal behavior in scope; enumerate residual limits honestly.
Investigate the existing 60 Hz advertisement versus modeled ~59.185606 Hz
cadence together with instruction overshoot and event accounting. Preserve
fixture timing and guest slowdown; no host-speed compensation or performance
guarantee. Title rendering alone does not establish this scene's correctness.

**Research:** Pinned MAME models temporal scanline rendering; the current core
uses a final-state snapshot. SNK's scanned specification supplies primary
priority/timer/palette cautions, with scan interpretation caveats. Source-model
agreement is differential evidence and does not establish original silicon.

## Proof of Active Play

| Option | Benefit | Cost or failure mode | Selected |
|--------|---------|----------------------|----------|
| Bounded frame-sampled scripts with causal semantic and visible checkpoints | Repeatable; tests action delivery and result separately | Predicates/observers need negative controls | Yes |
| Pixel-only tracking | Exercises visible behavior without game offsets | Animation, occlusion and camera motion confuse broad comparisons | Use when small validated checks suffice |
| Hash/OCR/BIOS flag alone | Cheap identity or progress signals | Cannot prove player causation, firing or scrolling | No as sole correctness evidence |
| Manual play as primary acceptance | Flexible semantic recognition | Repetitive human work and weak repeatability | Only residual judgment |
| New general evidence/debugger service | Centralized future extensibility | Maintenance and policy surface without demonstrated need | No |

**Adopted:** D6-09 through D6-14. Extend the existing runner, not a new
framework. Use fresh boots and action-omission/reversal/release controls.
No-input animation is expected; LEFT is a real game direction. Distinguish
player screen displacement from world-landmark movement. Check visible firing
away from close-contact melee when proving projectiles. Keep original MVS
synthetic checks distinct from the GNFX marker fixture and the private game.

Actual RetroArch must observe the mapping and effects; native/callback success
does not replace it. Bind screenshots to observed input and successful video
windows, retaining intervals/lower bounds when exact frame identity is unknown.
Optional bounded framebuffer matching is justified only when needed. The
versioned RetroArch screenshot path captures cached video, so sleeps alone
cannot establish the emulated screenshot frame.

Public evidence contains allowed generic outcomes; exact game identities,
observers and captures remain local. No new runtime/test dependency is selected.
Small original guests and existing CTest/runner entrypoints keep costs bounded.
Ordinary reproduce/fix/regression/review iteration remains authorized within
execution; retired lifetime quotas and admission machinery remain retired.

## Confidence, Challenge and Revisit Triggers

High confidence: observed code gaps, additive input architecture, shared renderer
reuse, privacy boundaries and causal-evidence needs. Provisional: exact opening
scene landmarks, game semantics, temporal-video requirements and sufficient
execution bounds. Research/planning must resolve those from current sources and
bounded execution before acceptance. A required scene effect failing under the
snapshot path triggers timing/rendering investigation, not an exemption.

Strongest alternative: a minimal movement/fire diagnostic first, followed by
full P1 and scanline support when evidence warrants. This is compatible with
slice ordering but does not reduce the final scene contract. A whole-mission
goal, complete graphics platform, input preset system or new dependency does
not justify its extra scope today. No game run or runtime acceptance test was
performed in this discussion.

## Agent Discretion

Exact bit assignments, source-qualified register details, schedules, limits,
private observers, checkpoints, synthetic assets, event granularity and commands
remain research/planner choices under 06-CONTEXT.md. Named GSD pauses remain.

## Deferred Ideas

Phase07 audible sound and full scenario qualification; broader games/profiles,
player2, alternate presets, vehicles/bosses/full missions, snapshots/saves,
complete hardware fidelity and representative optimization/platform claims.
No additional product capability was requested.

## Independent Synthesis Review

The evidence specialist independently reviewed the complete context. It found
no acceptance weakening and requested two clarifications, both applied:
private game-state observers are conditional when validated pixels/controls
are insufficient, and privacy restrictions apply to private outputs/identities
rather than banning generic public-safe observer code. No runtime behavior or
private game result was claimed by this document review.
