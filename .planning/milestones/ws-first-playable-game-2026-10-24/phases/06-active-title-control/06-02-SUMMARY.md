---
phase: 06-active-title-control
plan: "02"
subsystem: native-active-scene
tags: [mvs, cpu, native, causal-evidence, cmake, ctest]
requires: [06-01]
provides:
  - Bounded frame-indexed held inputs and invocation-bound guest captures.
  - Ordinary first-character opening Mission 1 on-foot native scene.
  - Frozen fresh native action/control pairs for movement, fire, release, combined input and scroll.
affects: [06-03, 06-04]
actuals:
  tasks: 3
  commits: 67
  plan_head_before: 0b1434aec8d144c4496019988b84ae8a72ef473f
  plan_head_after: 893c5caeae1b81bb5e6e6ab6ba4683420f1360ee
tech-stack:
  added: []
  patterns: [bounded native schedules, frozen causal contrasts, explicit evidence identity]
key-files:
  created:
    - .planning/workstreams/first-playable-game/phases/06-active-title-control/06-02-REPAIR-REVIEW.md
  modified:
    - tools/mvs/mvs_qualify.c
    - tools/mvs/qualify_local_boot.py
    - tests/mvs/qualification_failure_driver.c
    - tests/mvs/test_mvs_qualification.py
    - src/instance.c
    - experiments/owned_cpu/cpu.c
    - experiments/owned_cpu/SUBSET.md
    - tests/owned_cpu/test_semantics.c
    - tests/owned_cpu/ORACLE.md
    - docs/mvs-media.md
key-decisions:
  - "Use a measured finite active-frame horizon while retaining per-process time, input, capture and output bounds."
  - "Require multiple causal observations and explicit reviewed region references; ambiguous tracking remains unknown."
  - "Keep exact private identities and all failed exploratory outcomes local; native success does not establish frontend play."
coverage:
  - id: native-causal-segment
    requirement: GAME-03
    description: "The ordinary selected native segment completes all frozen action/control pairs."
    verification:
      - kind: integration
        ref: "python3 tools/mvs/qualify_local_boot.py --active-scene native --scene-contract local/qualification/phase06-contract.json"
        status: pass
      - kind: automated_ui
        ref: "python3 -B local/qualification/phase06-current-evidence-check.py"
        status: pass
    human_judgment: false
  - id: native-composition
    requirement: GAME-04
    description: "Multiple native observations preserve required player, firing, HUD, scenery, palette/layer references and coherent background translation."
    verification:
      - kind: integration
        ref: "ctest --preset owned-debug --output-on-failure --no-tests=error"
        status: pass
      - kind: automated_ui
        ref: "python3 -B local/qualification/phase06-current-evidence-check.py"
        status: pass
    human_judgment: false
requirements-completed: []
status: complete
completed: 2026-10-21
---

# Phase 06 Plan 02: Native active scene

Ordinary first-character selection reaches the opening on-foot scene. Fresh
native action/control pairs establish both horizontal directions, projectile
travel and release, combined movement/fire, background scroll and the required
visible scene composition within the qualified bounded segment.

## Execution and recovery

This plan spans retained implementation commits and an explicitly authorized
in-place recovery. The original executor stopped without a summary; recovery
reconciled its code, source identities, failed checks and semantic scene
observations and preserved the earlier execution record. The earlier candidate
was tutorial output, and a later candidate was character selection. Both remain
historical non-acceptance evidence. Direct image inspection established the
ordinary first-character opening scene and safe-distance projectile window.
Exact inputs, images, hashes and local run identities remain ignored.

## Changes and commits

- Task 1: the maintained C runner applies complete held masks at active frame
  indices, captures only completed frames, validates finite schedules and safe
  local paths, and preserves requested/completed work and first-failure detail.
  The original guest proves held/released pixel changes. Initial tracer:
  `d1bd5d36` / `7456ed39`; calibration and boundary corrections are retained in
  subsequent plan commits. Recovery adds configurable bounded capture windows
  (`c49e7a54`, `336f36a9`) and the reviewed active error-report repair (`acb56d1d`, `90047768`,
  `1c1df716`, `893c5cae`).
- Task 2: source-qualified CPU continuation added coherent required ORI, MOVE,
  MOVEA, DIVS and observed arithmetic/bit/shift families; mapped coin-counter
  continuation and delayed input polling are covered by original guests.
  Principal implementation commits include `65001e9c`, `a1212d09`, `b926ad8f`,
  `85679f97` and `979d1da6`. NEG memory widths/EAs, flags, table cycles,
  alignment, callback and counter boundaries have dedicated regressions.
  CPU source/state inventories and manifest were refreshed through maintained
  tools; `8be0c512` reconciles admitted DIVS/ASR documentation.
- Task 3: paired fresh boots bind evaluator, importer, executable, media,
  configuration, complete held inputs and checkpoint images. Frozen predicates
  use tracked actor displacement, separated outward projectile trajectories,
  post-release actor and projectile checks, matched combined controls,
  coherent background translation, and distinct reviewed layer/palette region
  references. Critical hardening: `f6fc7814`, `97b8f4ea`, `336f36a9`,
  `ef06f6fa` and `ffcccecd`. These are scoped emulator regression oracles,
  not physical-board truth.

## Evidence

- `cmake --build --preset owned-debug`: exit 0, no pending build work after
  the affected targets were rebuilt.
- `ctest --preset owned-debug --output-on-failure --no-tests=error`:
  **72/72 passed**, 135.58 seconds, after the final runner/projection repairs.
- Final focused active-error regression: **1/1 passed**; registered import and
  failure-diagnostics checks: **2/2 passed**, 33.50 seconds.
- CPU semantics under `owned-asan-ubsan`: **1/1 passed** after the final CPU
  repair. CPU runtime and its test bytes are unchanged by later harness fixes.
- Fresh final calibration: every requested active frame and all six captures
  completed; current T0 image and all reviewed region references remain
  identical to the inspected evidence. The frozen current-identity contract
  validates. A local helper initially failed its host import path before
  freezing or guest execution; that outcome is retained and the project-root
  import path corrected for the successful invocation.
- Final frozen native acceptance: **10/10 fresh invocations completed**;
  **8/8 scene predicates plus aggregate passed**. A separate local verifier
  checked pair/role uniqueness, complete requested frames/captures and current
  executable/evaluator/media/configuration/contract identities. Total native
  host time was 295.534 seconds; maximum invocation was 33.571 seconds within
  the 120-second bound. This is measured local execution time, not a performance
  qualification.

Independent review covered the retained CPU additions, C runner/coin-counter
continuation and the recovery's CPU/evidence repairs. Findings were repaired
and re-reviewed; the detailed record is [06-02-REPAIR-REVIEW.md](06-02-REPAIR-REVIEW.md).
No broad core/platform, analog RGB, audible sound, full-game or performance
qualification follows from these checks.

## TDD and preserved failures

Chronological failing assertions and classified RED records accompany the
critical predicate repairs, release-absence guard and active error-report
repair. Exact complete reports remain local. A missing actor originally hid a
remaining projectile; the new release control reproduces it and the guard now
requires the actor in every release observation. Composition-reference reuse,
noncausal background pixels, wrong combined controls and zero/untimed minima
also received rejecting mutation controls.

The initial configurable-window test failed in parser/signature setup and is
INVALID_RED. Its corrected assertion was later replayed against retained
pre-change source and classified RED_EVIDENCE_OK after an implementation draft;
that replay does not establish chronological TDD. Both outcomes are preserved.
Earlier malformed delayed-poll fixtures and failed bounded guest continuations
remain historical evidence. The initial full-suite identity failures were
stale hashes, not absent reset-signal state; maintained inventory refresh
repaired identities without removing fields or failed results.

## Deviations and limits

The initial active horizon was insufficient for the ordinary selected scene.
Measured finite extensions retain a 3,600-frame per-invocation horizon, six
captures, 64 input events, a 120-second native timeout and the report byte cap.
Capture windows were calibrated from actual observation; no run-count quota or
new dependency was introduced. The wider CPU/test/inventory and harness fixes
were necessary demonstrated blockers within the authorized development step.
An unfrozen playfield color-diversity hypothesis exceeded the observed scene;
its failed calibration is retained and it was adjusted before freezing. Exact
reviewed visual references, causal effects and fresh pairs establish acceptance;
color count alone does not establish palette correctness.

GAME-03/GAME-04 remain pending the remaining plans and named verification.
Plan 06-02 is complete; Phase 06 remains in execution. Plan 06-03 expands
independent composition boundaries and reconciles repeated-frame/cadence
accounting. Plan 06-04 owns actual pinned RetroArch controlled-scene evidence.

## Self-Check: PASSED

Required tracked sources/review record exist, current public and native checks
pass, and plan commits are on the current branch. No private output is tracked.

## Current coverage reconciliation — 2026-10-23

Only the coverage-routing metadata above was refreshed after Plan04 closeout.
The synthetic seam is machine-observable; the later current strict-equivalent
receipt validates the bounded native/frontend scene and its frozen semantic
reference ancestry. Earlier missing later-plan evidence is therefore no longer
a reason to request human repetition. Historical results and limitations below
remain point-in-time records; no old failure or receipt was changed.
