---
phase: 06-active-title-control
plan: "03"
subsystem: mvs-frame-composition
tags: [mvs, video, libretro, timing, ctest]
requires: [06-02]
provides:
  - Original guest proof of scenery scrolling under fixed player/projectile and HUD composition.
  - Shared private logical-frame budgeting with per-instance executed-clock carry.
  - Content-specific libretro cadence and explicit AV transition behavior.
affects: [06-04]
actuals:
  tasks: 2
  commits: 4
  plan_head_before: f370ea88594a3fae1d6be334eda99ffa797c5726
  plan_head_after: f917ca4d71d5ce77108ba0bf23a8557a88fbc29c
duration: 37min elapsed including interrupted dispatch and verification
tech-stack:
  added: []
  patterns: [actual-clock frame carry, common run-result finalization, first-run AV notification]
key-files:
  created:
    - .planning/workstreams/first-playable-game/phases/06-active-title-control/06-03-REPAIR-REVIEW.md
  modified:
    - src/instance.c
    - src/sdk_private.h
    - src/libretro/libretro_core.c
    - tools/mvs/mvs_qualify.c
    - tests/mvs/test_mvs.c
    - CMakeLists.txt
    - experiments/owned_cpu/source-manifest.json
    - docs/mvs-media.md
key-decisions:
  - "Keep working snapshot rendering after independent composition checks pass; add no speculative event buffer."
  - "Preserve raw minimum-budget API semantics and share actual-clock carry between logical native and callback frame consumers."
  - "Publish MVS model cadence separately from the 60Hz public fixture; unsupported AV updates leave host pacing unqualified."
  - "Recalibrate an exact visual reference affected by changed enemy animation timing only after direct inspection, preserving the earlier failure and requiring new fresh pairs."
coverage:
  - id: composition-consumers
    requirement: GAME-04
    description: "Original guest scenery/player/projectile/HUD composition agrees through native and callback consumers."
    verification:
      - kind: integration
        ref: "ctest --preset owned-debug -R '^(mvs_board_behavior|mvs_callback_contract)$' --output-on-failure --no-tests=error"
        status: pass
    human_judgment: false
  - id: logical-frame-model
    requirement: GAME-04
    description: "Repeated clocks/events, failed prefix, instance/reset ownership and content cadence match the selected model."
    verification:
      - kind: integration
        ref: "ctest --preset sdk-asan-ubsan -R '^(mvs_board_behavior|mvs_callback_contract)$' --output-on-failure --no-tests=error"
        status: pass
    human_judgment: false
  - id: native-refreshed
    requirement: GAME-03
    description: "All frozen fresh native action/control pairs pass after timing changes."
    verification:
      - kind: integration
        ref: "python3 tools/mvs/qualify_local_boot.py --active-scene native --scene-contract local/qualification/phase06-contract.json"
        status: pass
      - kind: automated_ui
        ref: "python3 -B local/qualification/phase06-current-evidence-check.py"
        status: pass
    human_judgment: false
requirements-completed: []
status: complete
completed: 2026-10-21
---

# Phase 06 Plan 03: Composition and logical frames

Original guest output now proves scrolling scenery beneath stationary player,
projectile and HUD layers through native and callback consumers. Logical-frame
requests carry actual executed-clock excess, and libretro reports the selected
MVS model cadence while preserving the public fixture's 60Hz contract.

## Task commits

1. **Independent composition** — `3f5c7be8`: guest bus writes, three input
   observations, distinct palettes, FIX priority/transparency, exact known pixels
   and full native/callback equality. Added zero-size buffer boundaries alongside
   existing clipping/wrap/zoom checks. Required behavior passed with the existing
   renderer, so no renderer or temporal-event correction was introduced.
2. **Frame and cadence accounting** — `5467936f` reproduces cumulative excess
   and incorrect content FPS; `5863430d` reproduces lost elapsed prefix on a
   deferred IRQ-update failure. `f917ca4d` implements per-instance carry, one
   private frame seam for the maintained runner and adapter, common result
   finalization on execution errors and content-specific AV metadata.

## Evidence

- Final `owned-debug` full build and CTest: **72/72 passed**, 134.73 seconds.
- Final `sdk-asan-ubsan` board/callback selection: **2/2 passed**, 72.72 seconds.
- Focused actual-runtime frame/cadence checks: **2/2 passed**; failed-prefix
  regression: **1/1 passed**. The six registered affected native/callback/fixture
  and error-contract selections passed before the later reviewed prefix repair;
  the final full suite covers all six after that repair.
- Independent composition and timing reviews are clean after the executed-prefix
  finding was repaired and re-reviewed. See [06-03-REPAIR-REVIEW.md](06-03-REPAIR-REVIEW.md).
- All six current-identity native calibration cases completed. T0 and three
  visual-region references match prior inspection. One palette-reference patch
  contains animated enemy feet whose timing changed under the corrected clock
  horizon: direct before/current full-frame and cropped inspection found a small changed
  cluster confined to the feet, with the same palette set.
  The old failing comparison remains local. The same patch, claim, thresholds
  and schedule were retained and its exact calibration digest explicitly updated
  before freezing a new current-identity contract. No acceptance threshold or
  palette implementation was relaxed.
- Final frozen fresh native acceptance: **10/10 invocations completed**;
  **8/8 scene predicates plus aggregate passed**. A separate local verifier
  checked pair/role uniqueness, full frame/capture completion and current
  executable/evaluator/media/configuration/contract identities. Total native
  host verification time was 283.749 seconds; maximum invocation 31.461 seconds,
  within the 120-second per-invocation bound.

## TDD and failure preservation

The executor left an uncommitted composition draft without completion metadata.
After the installed workflow checkpoint and the user's recovery direction,
execution continued inline using that draft. Its existing positive test passed.
The expanded guest initially rewrote white then green scenery every loop,
exposing its own transient palette state; the failed result was retained and the
fixture corrected to write stable green directly. Runtime and expected colors
were unchanged. No artificial RED was claimed for already working rendering.

The frame/FPS regressions genuinely failed their C behavioral assertions before
implementation; complete unittest reports were classified RED_EVIDENCE_OK. Review
then exposed an existing early error return that reported zero clocks after
actual raster progress. A separate chronological regression reproduced this and
was classified RED_EVIDENCE_OK before common result finalization. That repair
preserves actual partial elapsed clocks, instruction count, overshoot, reason and
first-failure detail. The logical consumer resumes with the remaining budget.
All failed records and earlier native outcomes remain local.

## Scope and deviations

The private state/helper and observers retain explicit ownership and deterministic
emulated time. Raw gn_run_mvs remains a minimum-budget API; executed excess is
never hidden from its result. Raster, animation, sound and calendar events advance
once from actual clocks. The source-derived 12MHz/202,752-clock cadence is not a
physical measurement; unsupported AV updates are explicit. The SNK scan was
re-fetched with the existing source hash, and the pinned libretro contract was
inspected for the inside-retro_run notification rule.

The maintained C runner was updated outside the initial plan file list so native
and callback logical frames use the same accounting. The existing original GNFX
builder was linked into the existing consumer test through CMake to verify real
content switches. The owned source manifest was refreshed for the CMake change;
no dependency or public ABI was added. Remaining display-position timer, analog
color and broader raster limits stay explicit in the media guide. Required
selected-scene effects cannot be waived by those limits.

Plan 06-03 is complete. Phase 06 remains in execution: Plan06-04 owns actual pinned
RetroArch controlled-scene evidence and final security/validation integration.
GAME-03/GAME-04 remain pending remaining execution and named verification.

## Self-Check: PASSED

Required sources and review record exist; commits are on the current branch.
Current public, sanitizer and refreshed native evidence pass. Private media,
images, frame identities and reports remain ignored.

## Current coverage reconciliation — 2026-10-23

Only the coverage-routing metadata above was refreshed after Plan04 closeout.
The synthetic seam is machine-observable; the later current strict-equivalent
receipt validates the bounded native/frontend scene and its frozen semantic
reference ancestry. Earlier missing later-plan evidence is therefore no longer
a reason to request human repetition. Historical results and limitations below
remain point-in-time records; no old failure or receipt was changed.
