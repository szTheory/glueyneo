---
phase: "06"
slug: "active-title-control"
status: draft
nyquist_compliant: false
wave_0_complete: false
created: "2026-10-20"
---

# Phase 06 — Validation Strategy

Finalized planning contract; no implementation or private qualification has run.
Four dependent plans contain ten tasks. Compliance flags remain false until
execution produces evidence; existing registered tests need new cases, not a new framework.

## Test Infrastructure

| Property | Value |
|---|---|
| Framework | Existing CTest/Unity C consumers and Python unittest |
| Config file | CMakeLists.txt; CMakePresets.json |
| Quick run command | `cmake --build --preset owned-debug && ctest --preset owned-debug -R '^(mvs_board_behavior|mvs_media_contract|mvs_callback_contract)$' --output-on-failure --no-tests=error` |
| Full suite command | `cmake --preset owned-debug && cmake --build --preset owned-debug && ctest --preset owned-debug --output-on-failure --no-tests=error` |
| Estimated runtime | Unmeasured for new tests; measure on execution, target focused feedback under 30 seconds excluding compilation |

## Sampling Rate

- After each task change, run its focused automated command before claiming success.
- At integration, run the full owned-debug suite and affected sanitizer regressions.
- Before named verify-work, require current-revision phase evidence and independent review.
- Private invocations have finite emulated frame, host timeout and output bounds; timeouts are non-passes. There is no lifetime run quota.

## Per-Task Verification Map

Every command below runs from the repository root after the task's build.
All CTest commands append `--output-on-failure --no-tests=error`; nonzero exit,
missing selected tests or absent expected results are non-passes. Private
commands are introduced by Plan02 and run only during authorized execution.

| Task | Wave | Requirement | Automated test selection / private command | Expected evidence | Threat Ref |
|---|---|---|---|---|---|
| 06-01-01 | 1 | GAME-03 | `ctest --preset owned-debug -R '^(mvs_board_behavior|mvs_callback_contract)$' --output-on-failure --no-tests=error` | Original guest RIGHT versus neutral changes exact bus/pixels in native and callback consumers | T-06-01, T-06-03 |
| 06-01-02 | 1 | GAME-03 | `ctest --preset owned-debug -R '^(mvs_board_behavior|mvs_media_contract|mvs_callback_contract|libretro_callback|public_guest_negative_left)$' --output-on-failure --no-tests=error` | Eight lines, widths/mirrors, held/release/opposition, rejected mutation, reset/reload/isolation; GNFX unchanged | T-06-01, T-06-02 |
| 06-02-01 | 2 | GAME-03/04 | `ctest --preset owned-debug -R '^(mvs_import_contract|mvs_failure_diagnostics)$' --output-on-failure --no-tests=error` | Real original-guest scheduled captures; strict malformed/order/overflow/limit and safe-output controls | T-06-04, T-06-05, T-06-06 |
| 06-02-02 | 2 | GAME-03/04 | `ctest --preset owned-debug -R '^(mvs_board_behavior|mvs_synthetic_trace|mvs_attract_predicate|sdk_run)$' --output-on-failure --no-tests=error`; `python3 tools/mvs/qualify_local_boot.py --active-scene calibrate --scene-contract local/qualification/phase06-contract.json` | Source-qualified repair regressions plus invocation-bound live first-character Mission1 T0; no BIOS-only success | T-06-05, T-06-06 |
| 06-02-03 | 2 | GAME-03/04 | `ctest --preset owned-debug -R '^(mvs_import_contract|mvs_failure_diagnostics)$' --output-on-failure --no-tests=error`; native command below | Frozen fresh paired movement/fire/release/combined/scroll and visible-scene predicates; stale/missing/ambiguous controls reject | T-06-06, T-06-07 |
| 06-03-01 | 3 | GAME-04/03 | `ctest --preset owned-debug -R '^(mvs_board_behavior|mvs_callback_contract|mvs_media_contract)$' --output-on-failure --no-tests=error`; native command below | Independent original shared-renderer pixels, buffer/address boundaries, required scene composition and conditional temporal regression | T-06-08, T-06-09 |
| 06-03-02 | 3 | GAME-04/03 | `ctest --preset owned-debug -R '^(mvs_board_behavior|mvs_callback_contract|public_guest_contract|libretro_callback)$' --output-on-failure --no-tests=error`; native command below | Repeated executed-clock/event/carry accounting, model MVS cadence and unchanged GNFX60Hz | T-06-10 |
| 06-04-01 | 4 | GAME-03/04 | `ctest --preset owned-debug -R '^(mvs_callback_contract|qualification_frontend_smoke)$' --output-on-failure --no-tests=error` | Real original guest callback path through bounded mask/video records to capture-interval binder; missing/stale controls reject | T-06-11, T-06-12, T-06-13 |
| 06-04-02 | 4 | GAME-03/04 | `ctest --preset owned-debug -R '^(mvs_import_contract|mvs_failure_diagnostics|qualification_frontend_smoke|mvs_callback_contract)$' --output-on-failure --no-tests=error`; frontend command below | Actual pinned app/current identities, sampled masks, successful-video intervals, required paired active play/composition and safe lifecycle | T-06-11, T-06-12, T-06-13 |
| 06-04-03 | 4 | GAME-03/04 | Full suite and affected sanitizer commands below; `python3 tests/tools/check_security_register.py first-playable-game --require-closed --phase 06` | Current public/private outcomes, independent review and evidence-linked closed phase register; named verification remains separate | T-06-01–T-06-13, T-06-SC |

Native command: `python3 tools/mvs/qualify_local_boot.py --active-scene native --scene-contract local/qualification/phase06-contract.json`.

Frontend command: `python3 tools/mvs/qualify_local_boot.py --active-scene frontend --scene-contract local/qualification/phase06-contract.json`.

Each private command rejects missing/stale contract identity, absent required
observations, first fault, timeout or any required non-pass predicate with
nonzero exit. A zero producer exit alone does not satisfy the task. Calibration
exits zero only when a bound semantic T0 has been established; it does not
grant acceptance. Changed runtime invalidates prior paired acceptance;
recalibrate only where needed, freeze, then run fresh pairs.

Plan02 completes all required native predicates before Plan03 begins. Tasks
06-02-02/03 own demonstrated scene-required renderer and temporal repairs,
with original guest regressions and the existing board/callback/media test
selections before fresh acceptance. Plan03 adds independent composition
coverage and repeated-frame/cadence evidence; any later runtime change requires
current code-identity rebinding, necessary recalibration, freezing and fresh
pairs. No Plan02 acceptance depends on Plan03 implementation.

Full integration: `cmake --preset owned-debug && cmake --build --preset owned-debug && ctest --preset owned-debug --output-on-failure --no-tests=error`.

Affected sanitizers: `cmake --preset sdk-asan-ubsan && cmake --build --preset sdk-asan-ubsan && ctest --preset sdk-asan-ubsan -R '^(mvs_board_behavior|mvs_callback_contract|mvs_import_contract|mvs_failure_diagnostics)$' --output-on-failure --no-tests=error`.

Configure/build/test nonzero exits, zero/missing tests, sanitizer diagnostics
or an open/missing security register prevent integration completion. Existing
CTest timeouts include 60 and180seconds; measure focused feedback rather than
claiming the new workload already completes under30seconds.

## Unresolved Probe and Calibration Assumptions

- GAME-03: `category: unclassified`, `status: unresolved`, `verification: null`, probe `unclassified — review manually`.
- GAME-04: identical unresolved/unclassified/null-verification probe state.
- Edge coverage remains applicable2/resolved0/unresolved2/unclassified2.
  Neither row is auto-resolved by planner-authored tests.
- Seven recalled product-intent prohibitions across the four plans are
  descriptor-less `projectProhibitions` projections and remain
  flagged-unverified. No `check_*` descriptors are invented.
- A1 bit allocation is chosen explicitly in Plan01; A2 action labels,
  A3 scene reachability, A4 windows and A5 limit sufficiency require bounded
  execution calibration; A6 Python compatibility requires real runner tests.
- Semantic T0 is live first-character player+HUD+playfield after ordinary
  selection; the endpoint follows both directions, projectile/release,
  combined input and sustained camera/background scrolling. Exact frames,
  regions and predicates are frozen locally before fresh acceptance.
- Start calibration with1200active frames,64events,six captures,4096script
  bytes and the existing120second native timeout/report cap. These bound each
  invocation, not lifetime development; measured recalibration preserves all
  failures and never weakens final effects.

## Wave 0 Requirements

- Extend existing original MVS guests and consumer tests alongside the first implementation of each behavior; no test framework installation.
- Extend the maintained native script parser and its Python regression tests for bounded held-mask schedules and malformed input.
- Add focused original renderer/timing regression cases at the shared MVS seam as changed behavior requires.
- Extend actual RetroArch automation with observed input/video progress binding; private captures and media-derived results remain ignored/local.
- Newly introduced test commands must be registered in the same plan that uses them, with explicit nonzero/zero-test failure behavior.

## Manual-Only Verifications

No machine-observable criterion is assigned to a person by default. After trying the current automated native/callback/actual frontend route, residual semantic visual judgment or unavailable physical evidence may remain human-needed. State that narrow claim explicitly; do not ask for confirmation of measured results. Exact scene landmarks and response windows require bounded execution calibration before acceptance; no frame index is asserted here.

## Validation Sign-Off

- [x] Finalized task map and existing CTest selections grounded in CMakeLists.txt; new private flags explicitly owned by Plan02/04.
- [ ] No three consecutive implementation tasks without automated feedback.
- [ ] Missing test cases are introduced before their acceptance command is used.
- [ ] No watch-mode commands or zero-test success.
- [ ] Current-revision public and private outcomes recorded separately.
- [ ] Validation execution complete; only then set compliance fields based on evidence.

**Approval:** Finalized planning map; execution and named phase verification pending.
