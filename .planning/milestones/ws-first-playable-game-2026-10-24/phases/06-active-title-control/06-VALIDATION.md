---
phase: "06"
slug: "active-title-control"
status: validated
nyquist_compliant: true
wave_0_complete: true
created: "2026-10-20"
---

# Phase 06 — Validation Strategy

Execution is in Plan 04 after committed Plans 01–03. Four dependent plans contain
ten tasks. Existing CTest/Unity and Python unittest infrastructure now includes
the original guest observation/collector chain. The current Plan04 private
receipt is established. The task-to-test audit has no uncovered requirement;
whole-phase goal assessment and named acceptance remain separate.

## Test Infrastructure

| Property | Value |
|---|---|
| Framework | Existing CTest/Unity C consumers and Python unittest |
| Config file | CMakeLists.txt; CMakePresets.json |
| Quick run command | `cmake --build --preset owned-debug && ctest --preset owned-debug -R '^(mvs_board_behavior|mvs_media_contract|mvs_callback_contract)$' --output-on-failure --no-tests=error` |
| Full suite command | `cmake --preset owned-debug && cmake --build --preset owned-debug && ctest --preset owned-debug --output-on-failure --no-tests=error` |
| Measured runtime | Plan04 full owned-debug run: 74/75; the sole failure was the stale generated CMake source digest. After the maintained manifest refresh, the affected inventory gate passed 1/1. The full suite was not repeated after this metadata-only change. No guest performance claim. |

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
| 06-04-01 | 4 | GAME-03/04 | `ctest --preset owned-debug -R '^(mvs_input_observations|mvs_callback_contract|qualification_frontend_smoke)$' --output-on-failure --no-tests=error` | Real original guest callback path through bounded mask/video records to capture-interval binder; missing/stale controls reject | T-06-11, T-06-12, T-06-13 |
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

Affected sanitizers: `cmake --preset sdk-asan-ubsan && cmake --build --preset sdk-asan-ubsan && ctest --preset sdk-asan-ubsan -R '^(mvs_board_behavior|mvs_callback_contract|mvs_input_observations|mvs_import_contract|mvs_failure_diagnostics)$' --output-on-failure --no-tests=error`.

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
- Current calibrated horizon:3600active frames,64events,six captures,4096script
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
- [x] No three consecutive implementation tasks without automated feedback.
- [x] Missing test cases are introduced before their acceptance command is used.
- [x] No watch-mode commands or zero-test success.
- [x] Current-revision public and private outcomes recorded separately.
- [x] Plan04 validation execution and closeout evidence recorded; phase-level compliance remains for named verification.

**Approval:** Plan04 execution evidence recorded; named phase verification pending.

## Current execution evidence

- Final current-source owned-debug configure/build and full CTest: **73/73 passed**, 138.26 seconds after the final host repair. The four affected registered checks passed **4/4**, 32.00 seconds, including the mandatory original C trace in the frontend collector test.
- Selected sdk-asan-ubsan configure/build and five CTests passed **5/5**, 168.38 seconds, with no sanitizer diagnostic. This run preceded the host-only output repairs; owned runtime C is unchanged. It does not sanitize Python.
- Independent current source review found unbounded active stdout/stderr retention. RED4812002b and fix16a2bd82 enforce bounded stderr, discard mirrored stdout and cap retention. A dual-fault diagnostic regression was reproduced by c8162da3 and fixed by c31014f8. Final standalone focused group ran48 tests, one existing helper skip, OK. Registered checks supply the original C trace. Both findings are independently re-reviewed and fixed in the current disposition record.
- Fresh native calibration preserved all six previously reviewed captures exactly. Current native acceptance completed ten unique pair/role invocations and sixty captures; all eight predicates plus aggregate passed. Its retained contract snapshot has the same native projection as the current contract; later frontend metadata does not rewrite that receipt. Invocation durations were28.60–33.03 seconds, not an emulator performance qualification.
- Two frontend calibrations crossed collector source changes during the repairs and were rejected as incomplete. Their original reports remain private and unchanged. The final current-source calibration completed ten unique roles and sixty captures with temporal alignment and all eight predicates plus aggregate passing. Four exact current reference captures were inspected before the contract was frozen; controls, regions and thresholds were retained.
- Fresh frozen frontend acceptance completed seven cases, then failed owned foreground acquisition in the eighth. The retained readback names a live sole owned RetroArch child and loginwindow as the other foreground owner. Read-only console state confirms locked; a lock/foreground-restriction transition precedes the failure report write time by about five seconds. The report has no individual activation-event wall timestamp. Aggregate acceptance is incomplete; partial cases are not stitched into a pass.
- After documentation changes, package-documentation and security-consistency/mutation CTests passed5/5 in4.61seconds. The existing Phase04 `--check-docs` gate also passed; it is not Phase06 acceptance. Six existing original MIT test-source rights rows were refreshed to exact committed blobs; all50 inventory items validate with licenses/notices unchanged.
- Working-tree publication paths plus current phase documents were scanned (146files, about7.2MB). The sole match is the ctypes process-serial buffer declaration in the foreground-readback helper, not a literal machine identifier. Source inspection dispositions this detector false positive; no clean automated scanner result is claimed. The separate all-ref history scan exceeded its512MiB bound and remains unavailable. No bound, detector, license or history rule was relaxed; publication/history qualification remains a later step.
- T-06-11 privacy and T-06-13 resource mitigations are closed from current checks/review; T-06-12 remains high-open pending full actual frontend acceptance. Consistency validation does not satisfy require-closed.
- Plan04 Task02 remains incomplete; Task03 final integration closeout and whole-phase Nyquist/security/goal-verification hooks remain pending. No Plan04 SUMMARY or Phase06 acceptance is claimed. The user restored the unlocked interactive session and a new complete acceptance is running; no unchanged source fix was imposed. Preserve all older unexplained failures separately.

See [06-04-CHECKPOINT.md](06-04-CHECKPOINT.md) for continuation and
[06-REVIEW.md](06-REVIEW.md) for independent source-review provenance.


### Later oracle and prerequisite findings

After user-restored session availability, all ten frontend roles and sixty
captures completed. Seven scene/control predicates passed; composition and
aggregate failed at one moving projectile-region exact hash. Read-only replay
passed ten of eleven current source/protocol/identity/configuration/native
checks and failed the frontend pixel replay. That failed check is retained;
no aggregate acceptance is inferred.

The independent review and prospective correction are recorded in
[06-04-ORACLE-DECISION.md](06-04-ORACLE-DECISION.md). One calibration-only fixed
HUD-label reference replaces the temporally unstable crop with a narrower
HUD/FIX layer claim. Other references, minimum counts, thresholds, controls,
projectile predicates and native projection remain unchanged. New frontend
calibration/freeze/acceptance is required; no existing failed receipt passes
retroactively. That calibration completed one case, then stopped during a
second confirmed lock. Frontend remains unfrozen. The requested bounded
keep-awake/manual-availability choice has not been applied.

The qualification-runner regression passed1/1 in137.56seconds after the rights
inventory refresh. Named whole-phase hooks remain pending Plan04 completion.

### Current continuation

Fresh owned-debug configure/build and full CTest passed **73/73** in
**118.44seconds**. Fresh sdk-asan-ubsan configure/build and the five selected
board, callback, input-observation, import and failure CTests passed **5/5** in
**153.69seconds**, with no sanitizer diagnostic. These runs follow the final
source repairs; no runtime, collector or evaluator source changed during this
continuation. They do not establish private frontend acceptance or sanitize
Python. Current documentation/security checks are included in the public suite.

A complete frontend calibration after the fixed HUD reference passed all causal
predicates but failed moving scenery exact pixels. Independent calibration-only
review selected the same scenery region in its neutral control. A new full
calibration then passed ten roles/sixty captures, temporal alignment and all
predicates. The parent inspected all four exact reference captures before
freezing. Fresh complete acceptance passed all causal predicates but failed only
the HUD palette crop's timer area; the other three exact references matched.
Both failed campaigns remain preserved. No aggregate acceptance is inferred.

Independent follow-up review supports a timer-free neutral HUD palette region,
static across six calibration captures and retaining thirty-three colors against
the unchanged eight-color floor. The parent inspected its exact capture. The
fixed HUD label and neutral scenery are also static in their calibration
contexts; the player reference is only an initial layer snapshot. All counts,
thresholds, controls and causal predicates remain unchanged. Another exact
reference mismatch requires focused capture-binding debugging rather than
another golden adjustment. See the expanded oracle decision.

The first calibration of this third prospective correction stopped before
captures while the session was locked. The user restored the session; approved
bounded keep-awake is active before a new full calibration. Native read-only
replay still validates current identities, unchanged native projection,
ten-role/sixty-capture denominator and pixel predicates. Frontend qualification,
T-06-12 closure, Task03 final closeout and whole-phase hooks remain pending.


### Final current result and escalation

After unlock and approved bounded keep-awake, the latest complete calibration
finished ten roles and sixty captures. Temporal alignment and all seven causal/
scene predicates passed; composition and aggregate failed only the animated
initial player snapshot. All three fixed references matched. Independent review
confirms current identities and supports phase ambiguity under exact-frame-
unknown screenshots: paired neutral captures differ at the same nominal target
inside overlapping intervals. This is a failed complete calibration, not frozen
acceptance. Stop further reference repairs and use focused capture-binding/oracle
debugging after three prospective corrections. No runtime or evaluator source
changed. The owned keep-awake process is stopped; no frontend child remains.

The fresh public73/73 and selected sanitizer5/5 results above remain current.
Frontend remains unfrozen, T-06-12 high-open and Plan04 incomplete. Nyquist
compliance, final security closure and whole-phase goal verification remain
pending; no failed composition check is reclassified as manual-only or passed.
Concrete next named command:
`$gsd-debug Phase06 Plan04 interval-only composition oracle --ws first-playable-game`.


### Final Plan 04 current-revision reconciliation — 2026-10-23

This section supersedes the preceding continuation status for the current
receipt and Plan04 closeout. Earlier failed, incomplete and rejected campaigns
remain retained as historical evidence; this reconciliation does not erase or
reclassify them.

- `python3 -B local/qualification/phase06-current-evidence-check.py` returned
  `evidence_valid` with `frontend_acceptance_established=true`. The exact strict
  receipt validates its parent, current source/configuration identities,
  producer proof and report binding. All eight original predicates and the
  aggregate pass for ten frontend roles and sixty captures. No criterion,
  region, schedule, threshold or frozen contract changed. Private report,
  receipt and capture identities remain local.
- The accepted scene remains the first character on foot at the opening of
  Mission1: horizontal movement, firing away from melee, release, combined
  direction/fire, and a short sustained camera/background-scroll segment.
  Classic mapping is Up/Down/Left/Right to P1 directions, RetroPad B/A/Y/X to
  Neo Geo A/B/C/D, Select to Coin1 and Start to P1 Start. Only Neo Geo A was
  observed as firing; other title-specific button actions remain unqualified.
- Source-qualified cadence remains 202,752 MVS clocks per nominal frame from
  the documented 24 MHz master clock, 12 MHz 68000 clock and 264 x 768 CPU
  clocks per frame. Host pacing is distinct. Screenshot intervals remain
  bounded observations; exact submitted capture frames are unresolved. This
  evidence is not analog RGB, performance, general stability, physical-board
  truth or full-game compatibility. Audible sound remains Phase07.
- `cmake --preset owned-debug` and `cmake --build --preset owned-debug` passed.
  The full registered suite ran 75 tests: 74 passed and only
  `owned_cpu_inventory_check` failed because the tracked CMake source digest was
  stale after the new CTest registration. The maintained manifest refresh
  updated that digest; the affected inventory gate then passed 1/1. All other
  74 checks passed in that full run. The entire 75-test suite was not repeated
  after this metadata-only refresh.
- The 3,600-frame guest/capture boundary is a separate ordinary-build CTest and
  passed 1/1 in 18.61 seconds, asserting all requested/completed frames, input
  masks and captures at frames 0 and 3599. The original 120-second subprocess
  timeout was retained. The bounded sanitizer selection passed 5/5 in 87.30
  seconds without diagnostics. It retains real short guest pixels, malformed
  inputs and over-limit rejection; the 3,600-frame workload is not claimed as
  ASan/UBSan-covered. The original sanitizer timeout is recorded as resource
  diagnosis, not a sanitizer fault.
- Independent source review found no critical, warning or informational
  findings. The separate documentation, source-manifest and security
  disposition review is recorded in the final review artifact. Security
  consistency and require-closed gates are reported with the closeout checks.
- The separate named `$gsd-verify-work 06 --ws first-playable-game` remains
  pending. This plan-level reconciliation does not mark GAME-03/GAME-04 or
  Phase06 accepted.


### Current post-fix execution — 2026-10-22

Fresh native acceptance passed all eight predicates and aggregate. The current
frontend calibration passed all eight predicates and aggregate before the
contract was frozen.
Fresh paired frontend acceptance then passed seven predicates and failed
combined movement and aggregate. The combined projectile track passed; movement
produced one qualifying actor-translation observation where two are required.
At the final held target, the control translation was observable while the
action silhouette yielded tied best translations and remained ambiguous. The
input transitions were one successful-video sequence apart and capture
intervals overlapped. No schedule, threshold, region, reference, source or
oracle was changed after the failure; no further GUI campaign is planned in
this execution. Failed runs remain private and indexed, including both complete
acceptance attempts and the earlier incomplete report.

Fresh owned-debug configure/build and full CTest passed74/74 in136.40seconds.
The selected sdk-asan-ubsan command passed3/4 tests: board behavior, failure
diagnostics and callback contract passed without sanitizer diagnostics;
`mvs_import_contract` reached its180second CTest timeout. Serial isolation
reproduced the precise cause: its 3600-frame qualifier subprocess exceeded the
existing120second per-process bound. The timeout was not increased. No C,
collector or evaluator source changed during these checks.

The private integrity checker validates12/12 current native/frontend identity,
replay, denominator and pixel-integrity checks, and reports
`frontend_acceptance_established=false` with no acceptance receipt. Its focused
regression passes15/15: the latest failed report replays with valid capture
integrity but cannot establish acceptance; capture hash, interval and replay
mutations are rejected. Synthetic malformed-receipt cases are labeled and
exercise only rejection branches. Independent follow-up review confirmed the
15/15 regression and current index. A positive acceptance validation remains
unexercised because there is no passing receipt.

T-06-12 remains high/open, and the `--require-closed` gate remains blocked.
GAME-03/GAME-04 remain Pending. Plan04 Task02 and acceptance-dependent Task03
are incomplete. No Plan04 SUMMARY, Phase06 acceptance or named verify-work is
created. Continue with focused capture-binding/actor-correspondence diagnosis;
do not start another frontend run until that diagnosis supplies a materially
new repair candidate.

## Validation Audit 2026-10-23

| Metric | Count |
|---|---|
| Gaps found | 0 |
| Resolved | 0 |
| Escalated | 0 |

## Post-manifest-refresh full-suite rerun — 2026-10-23

After the maintained owned-CPU source manifest was refreshed, the final
post-wave integration rerun executed
`ctest --preset owned-debug --output-on-failure --no-tests=error` and exited
0: **75/75 tests passed** in **138.72 seconds**. `qualification_runner` took
138.71 seconds; `mvs_import_max_horizon` passed in 19.19 seconds. The owned-debug
build reported no work. This supersedes the earlier 74/75 suite outcome only
for current integration status; the original stale-manifest failure remains
recorded above. The separate selected ASan/UBSan result remains 5/5 without
diagnostics, and the 3,600-frame test is still ordinary-build-only.
