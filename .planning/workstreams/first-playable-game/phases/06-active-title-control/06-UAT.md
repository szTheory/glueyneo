---
status: complete
phase: 06-active-title-control
source: [06-01-SUMMARY.md, 06-02-SUMMARY.md, 06-03-SUMMARY.md, 06-04-SUMMARY.md]
started: 2026-10-23T19:36:15Z
updated: 2026-10-23T19:46:55.014Z
---

## Current Test

[testing complete]

## Tests

### 1. The complete P1 held mask reaches active-low native MVS reads and a guest-written pixel response through native and callback consumers.
expected: The complete P1 held mask reaches active-low native MVS reads and a guest-written pixel response through native and callback consumers.
result: pass
source: automated
coverage_id: D1
summary: 06-01-SUMMARY.md
requirement: GAME-03
verification:
  - ctest --preset owned-debug -R '^(mvs_board_behavior|mvs_callback_contract)$' --output-on-failure --no-tests=error
  - ctest --preset owned-debug -R '^(mvs_board_behavior|mvs_media_contract|mvs_callback_contract|libretro_callback|public_guest_negative_left)$' --output-on-failure --no-tests=error

### 2. The ordinary selected native segment completes all frozen action/control pairs.
expected: The ordinary selected native segment completes all frozen action/control pairs.
result: pass
source: automated
coverage_id: native-causal-segment
summary: 06-02-SUMMARY.md
requirement: GAME-03
verification:
  - python3 tools/mvs/qualify_local_boot.py --active-scene native --scene-contract local/qualification/phase06-contract.json
  - python3 -B local/qualification/phase06-current-evidence-check.py

### 3. Multiple native observations preserve required player, firing, HUD, scenery, palette/layer references and coherent background translation.
expected: Multiple native observations preserve required player, firing, HUD, scenery, palette/layer references and coherent background translation.
result: pass
source: automated
coverage_id: native-composition
summary: 06-02-SUMMARY.md
requirement: GAME-04
verification:
  - ctest --preset owned-debug --output-on-failure --no-tests=error
  - python3 -B local/qualification/phase06-current-evidence-check.py

### 4. Original guest scenery/player/projectile/HUD composition agrees through native and callback consumers.
expected: Original guest scenery/player/projectile/HUD composition agrees through native and callback consumers.
result: pass
source: automated
coverage_id: composition-consumers
summary: 06-03-SUMMARY.md
requirement: GAME-04
verification:
  - ctest --preset owned-debug -R '^(mvs_board_behavior|mvs_callback_contract)$' --output-on-failure --no-tests=error

### 5. Repeated clocks/events, failed prefix, instance/reset ownership and content cadence match the selected model.
expected: Repeated clocks/events, failed prefix, instance/reset ownership and content cadence match the selected model.
result: pass
source: automated
coverage_id: logical-frame-model
summary: 06-03-SUMMARY.md
requirement: GAME-04
verification:
  - ctest --preset sdk-asan-ubsan -R '^(mvs_board_behavior|mvs_callback_contract)$' --output-on-failure --no-tests=error

### 6. All frozen fresh native action/control pairs pass after timing changes.
expected: All frozen fresh native action/control pairs pass after timing changes.
result: pass
source: automated
coverage_id: native-refreshed
summary: 06-03-SUMMARY.md
requirement: GAME-03
verification:
  - python3 tools/mvs/qualify_local_boot.py --active-scene native --scene-contract local/qualification/phase06-contract.json
  - python3 -B local/qualification/phase06-current-evidence-check.py

### 7. Sampled complete input masks and successful video progress bind original guest output to bounded frontend capture intervals.
expected: Sampled complete input masks and successful video progress bind original guest output to bounded frontend capture intervals.
result: pass
source: automated
coverage_id: sampled-input-video-binding
summary: 06-04-SUMMARY.md
requirement: GAME-03
verification:
  - ctest --preset owned-debug -R '^(mvs_input_observations|mvs_callback_contract|qualification_frontend_smoke)$' --output-on-failure --no-tests=error

### 8. Current strict-equivalent producer evidence passes all eight original selected-scene predicates and aggregate.
expected: Current strict-equivalent producer evidence passes all eight original selected-scene predicates and aggregate.
result: pass
source: automated
coverage_id: strict-frontend-scene
summary: 06-04-SUMMARY.md
requirement: GAME-03
verification:
  - python3 -B local/qualification/phase06-current-evidence-check.py

### 9. Selected composition, maximum-horizon execution, sanitizer boundaries and the closed security register have automated evidence and independent review.
expected: Selected composition, maximum-horizon execution, sanitizer boundaries and the closed security register have automated evidence and independent review.
result: pass
source: automated
coverage_id: bounded-composition-and-closeout
summary: 06-04-SUMMARY.md
requirement: GAME-04
verification:
  - ctest --preset sdk-asan-ubsan -R '^(mvs_board_behavior|mvs_callback_contract|mvs_input_observations|mvs_import_contract|mvs_failure_diagnostics)$' --output-on-failure --no-tests=error
  - ctest --preset owned-debug -R '^mvs_import_max_horizon$' --output-on-failure --no-tests=error
  - python3 -B tests/tools/check_security_register.py first-playable-game --require-closed --phase 06

## Summary

total: 9
passed: 9
issues: 0
pending: 0
skipped: 0
blocked: 0

## Verification Evidence

- Checkout: `4fb7da12bd9d1f1ebf06115c656270d38813a5a0`; owned runtime/test sources unchanged during this UAT.
- OpenGSD runtime identity: `@opengsd/gsd-core` 1.18.0.
- Four summary commit windows reconcile exactly (4, 67, 4 and 64); every recorded after-commit is an ancestor of HEAD.
- All four `uat.classify-coverage` results are coverage mode, all automated, with no errors or human-only entries.
- `cmake --build --preset owned-debug`: exit 0, no pending work.
- `ctest --preset owned-debug --output-on-failure --no-tests=error`: exit 0; 75/75 passed in 132.17 seconds. Maximum-horizon check passed in 19.11 seconds.
- `cmake --build --preset sdk-asan-ubsan`: exit 0, no pending work.
- `ctest --preset sdk-asan-ubsan -R '^(mvs_board_behavior|mvs_callback_contract|mvs_input_observations|mvs_import_contract|mvs_failure_diagnostics)$' --output-on-failure --no-tests=error`: exit 0; 5/5 passed in 89.49 seconds, without sanitizer diagnostics. The full 3,600-frame horizon remains ordinary-build-only.
- `python3 -B local/qualification/phase06-current-evidence-check.py`: exit 0; `evidence_valid`, current original-strict equivalent-producer receipt valid, frontend acceptance established, all eight predicates and aggregate pass. This revalidates retained actual frontend execution; it does not claim a new GUI campaign.
- Retained native fresh-pair execution and current frontend proof remain distinct evidence paths. Private media identities, reports and captures remain local.
- `python3 -B tests/tools/check_security_register.py first-playable-game --require-closed --phase 06`: exit 0; zero blocking open threats.
- `python3 -B tools/verify_playable.py --check-docs`: exit 0; Phase04 documentation gate passed. This gate is not represented as Phase06 behavioral proof.
- Canonical `verification.status` remains `passed`; existing phase-goal assessment is 18/18.
- The declared `api-coverage.verify-pre` hook returned `block: false`, `passed: true`, with its layout-skip message (no root `.planning/phases` directory); no external API claim depends on this skipped detection.
- No cold-start service test applies to the modified native-core deliverables.
- Unrelated configuration/preparation edits and untracked prior checkpoint/handoff files are untouched.

## Gaps

None identified in the bounded acceptance scope. The optional manual-play input-change guard remains an existing usability issue outside the accepted strict automated path.

## Acceptance Boundary

All four plans are executed. Nine behavioral checks pass from automated evidence;
there is no residual human-only criterion. On 2026-10-23 the user reaffirmed
PROJECT-D-45: close machine-covered UAT without a redundant summary confirmation.
The prior pending item 10 was an administrative approval prompt, not a behavioral
check. It is withdrawn rather than recorded as a fabricated human pass or skipped
acceptance criterion. The nine original automated results and evidence are intact.

The standing project rule in [METHODOLOGY.md](../../../../METHODOLOGY.md#shift-left-verification-and-minimal-human-handoff)
supersedes the installed all-auto confirmation prompt. The installed completion
predicate passed all nine checks with canonical verification required and no
blockers; `phase.complete` completed Phase06, updated both requirements and
selected Phase07 as the next phase. Preserve named GSD pauses:
Phase07 discussion/planning/execution and shipping require their own user direction.

This UAT is closed for its covered source, environment and acceptance scope.
Do not reopen it for administrative document changes
or request another unchanged gameplay run. The next step is
`$gsd-discuss-phase 07 --ws first-playable-game`.

## Follow-up verification

The prior verify-work invocation ran the recorded full public and selected sanitizer
suites. This continuation changes planning documents only; it does not claim a new
75-test or five-test run. The current strict receipt was revalidated again as
`evidence_valid`, with all eight predicates and aggregate passing, and the current
security register again reports zero blocking open threats. Current workflow
completion predicates and affected documentation gates decide closure below.
