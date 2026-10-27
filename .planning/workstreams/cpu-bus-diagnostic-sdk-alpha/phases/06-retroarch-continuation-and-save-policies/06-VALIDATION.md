---
phase: "06"
slug: "retroarch-continuation-and-save-policies"
status: draft
nyquist_compliant: false
wave_0_complete: false
created: "2026-10-27"
---

# Phase 06 — Validation Strategy

This is a planning contract, not an execution result. Task IDs and new commands
are finalized with the plans; no runtime acceptance is asserted here.

## Test Infrastructure

| Property | Value |
|----------|-------|
| Framework | Existing C17, Unity, CMake/CTest and Python standard-library helpers |
| Config | `CMakePresets.json`, `CMakeLists.txt` |
| Quick run command | `cmake --preset owned-debug && cmake --build --preset owned-debug && ctest --preset owned-debug --no-tests=error --output-on-failure -R '^(libretro_callback|libretro_audio_contract)$'` |
| Full adapter suite | Existing callback tests plus explicitly registered Phase 06 state/SRAM/helper tests; exact selectors finalized in plans |
| Actual frontend suite | Extend existing isolated smoke runner; new transaction mode must be implemented before invocation |
| Estimated runtime | Unmeasured for new tests; measure during implementation. Bound each subprocess and emulated run. |

## Sampling Rate

- After each behavioral task, run its focused automated check and negative controls.
- Run affected adapter integration checks after a plan; serialize shared-build writers.
- Run actual frontend state/policy transactions after their complete route exists.
- Before acceptance, require current directly mapped evidence for FRONT-01–03 and
  all four roadmap criteria. Missing host capabilities remain blocked/unknown.
- Keep accepted Phase 04/05 campaigns closed unless a relevant change or regression
  requires their affected checks. Administrative edits alone do not reopen them.

## Per-Task Verification Map

All commands run from repository root. New tests/modes are created and registered
by the task that first selects them; all CTest invocations use --no-tests=error.
The required-membership guard is implemented in 06-05-02; before it exists,
executors explicitly confirm the listed names from CTest registration. No result
is a planning-time pass. ASVS1/high-block threats are mapped below.

| Task ID | Plan | Wave | Requirement | Threat ref | Secure behavior | Test type | Exact automated command | File existence at planning | Status |
|---|---|---|---|---|---|---|---|---|---|
| 06-01-01 | 06-01 | 1 | FRONT-01/02 | T-06-01–03, T-06-SC | Bounded buffer/native staging/private SRAM alias; external P copy→GNST capture→Q copy→restore P through original pointer and guest/native continuation | unit/integration | <code>cmake --preset owned-debug && cmake --build --preset owned-debug && ctest --preset owned-debug --no-tests=error -R '^libretro_mvs_(state&#124;save_ram)_contract$' --output-on-failure</code> | `src/libretro/libretro_core.c` (exists)<br>`src/instance.c` (exists)<br>`src/sdk_private.h` (exists)<br>`tests/libretro/callback_harness.c` (exists)<br>`CMakeLists.txt` (exists) | pending |
| 06-01-02 | 06-01 | 1 | FRONT-01/02 | T-06-01–03, T-06-SC | Bounded buffer/native staging/private SRAM alias | unit/integration | <code>ctest --preset owned-debug --no-tests=error -R '^(libretro_callback&#124;libretro_audio_contract&#124;libretro_mvs_state_contract&#124;libretro_mvs_save_ram_contract)$' --output-on-failure</code> | `src/libretro/libretro_core.c` (exists)<br>`tests/libretro/callback_harness.c` (exists) | pending |
| 06-02-01 | 06-02 | 2 | FRONT-01/02/03 | T-06-04–06, T-06-SC | Reached OOM/reject/retention/isolation | unit/integration | <code>cmake --preset owned-debug && cmake --build --preset owned-debug && ctest --preset owned-debug --no-tests=error -R '^libretro_mvs_(state_rejection&#124;retention)$' --output-on-failure</code> | `tests/libretro/state_safety.c` (to create)<br>`CMakeLists.txt` (exists) | pending |
| 06-02-02 | 06-02 | 2 | FRONT-01/02/03 | T-06-04–06, T-06-SC | Reached OOM/reject/retention/isolation | unit/integration | <code>cmake --build --preset owned-debug && ctest --preset owned-debug --no-tests=error -R '^libretro_mvs_(state_rejection&#124;retention&#124;state_contract&#124;save_ram_contract)$' --output-on-failure</code> | `tests/libretro/state_safety.c` (to create)<br>`CMakeLists.txt` (exists)<br>`src/libretro/libretro_core.c` (exists)<br>`src/instance.c` (exists)<br>`src/sdk_private.h` (exists) | pending |
| 06-03-01 | 06-03 | 3 | FRONT-01 | T-06-07–10, T-06-SC | MEM bounds, safe preflight, raw causal observation | integration + e2e/automated_ui where actual | <code>cmake --preset owned-debug && cmake --build --preset owned-debug && ctest --preset owned-debug --no-tests=error -R '^libretro_frontend_observer$' --output-on-failure</code> | `src/libretro/libretro_core.c` (exists)<br>`tests/libretro/callback_harness.c` (exists)<br>`tests/sdk/state_process.c` (exists)<br>`tests/libretro/retroarch_smoke.py` (exists)<br>`CMakeLists.txt` (exists) | pending |
| 06-03-02 | 06-03 | 3 | FRONT-01 | T-06-07–10, T-06-SC | MEM bounds, safe preflight, raw causal observation | integration + e2e/automated_ui where actual | <code>python3 -m unittest discover -s tests/libretro -p test_retroarch_smoke.py</code> | `tests/libretro/retroarch_smoke.py` (exists)<br>`tests/libretro/test_retroarch_smoke.py` (exists) | pending |
| 06-04-01 | 06-04 | 4 | FRONT-02/03 | T-06-11–14, T-06-SC | Policy/matrix/restart/before-exit assertions | integration + e2e/automated_ui where actual | <code>python3 -m unittest discover -s tests/libretro -p test_retroarch_smoke.py</code> | `tests/libretro/retroarch_smoke.py` (exists)<br>`tests/libretro/test_retroarch_smoke.py` (exists) | pending |
| 06-04-02 | 06-04 | 4 | FRONT-02/03 | T-06-11–14, T-06-SC | Policy/matrix/restart/before-exit assertions | integration + e2e/automated_ui where actual | <code>python3 -m unittest discover -s tests/libretro -p test_retroarch_smoke.py</code> | `tests/libretro/retroarch_smoke.py` (exists)<br>`tests/libretro/test_retroarch_smoke.py` (exists) | pending |
| 06-05-01 | 06-05 | 5 | FRONT-01/02/03 | T-06-15–17, T-06-SC | Private-local, membership, provenance/claim limits | integration + e2e/automated_ui where actual | <code>python3 -m unittest discover -s tests/libretro -p 'test_frontend_replay.py' && python3 -m unittest discover -s tests/libretro -p test_retroarch_smoke.py</code> | `tests/libretro/retroarch_smoke.py` (exists)<br>`tests/libretro/test_retroarch_smoke.py` (exists)<br>`tools/mvs/frontend_replay.py` (exists) | pending |
| 06-05-02 | 06-05 | 5 | FRONT-01/02/03 | T-06-15–17, T-06-SC | Private-local, membership, provenance/claim limits | integration + e2e/automated_ui where actual | <code>cmake --preset owned-debug && cmake --build --preset owned-debug && ctest --preset owned-debug --no-tests=error -R '^libretro_frontend_registration$' --output-on-failure && python3 tools/verify_sdk.py --suite frontend</code> | `tools/verify_sdk.py` (exists)<br>`tests/libretro/test_frontend_registration.py` (to create)<br>`CMakeLists.txt` (exists)<br>`.github/workflows/ci.yml` (exists)<br>`docs/testing.md` (exists) | pending |
| 06-05-03 | 06-05 | 5 | FRONT-01/02/03 | T-06-15–17, T-06-SC | Private-local, membership, provenance/claim limits | integration + e2e/automated_ui where actual | <code>python3 tests/libretro/test_frontend_registration.py --build-dir build/owned-debug --mode docs && python3 tests/libretro/test_frontend_registration.py --build-dir build/owned-debug --mode provenance && python3 tests/consumers/test_exports.py</code> | `docs/frontend-continuation.md` (to create)<br>`docs/first-playable-build.md` (exists)<br>`docs/native-state.md` (exists)<br>`docs/native-save.md` (exists)<br>`tests/fixture/rights-manifest.json` (exists) | pending |

The 06-01-01 external-write case must capture copied P before guest execution,
establish different destination Q, restore P through the original retained
pointer and prove guest-consumed P plus fresh-native continuation equality.
Report its nonzero case count separately from guest-written A/B snapshots.
Link that seam result to 06-04-01's actual policy writeback/fresh-restart
assertions: snapshot visibility and frontend disk consumption are separate
required legs of D6-06, and neither closes the other.

## Actual route commands and prerequisites

The actual commands below are mandatory acceptance checks in addition to each
task's fast command. Unit/seam success cannot close their actual route.
GLUEYNEO_RETROARCH_APP names the exact pinned app; GLUEYNEO_FRONTEND_WORK is an
isolated private output directory outside Git. No path values are printed.
Each child uses --timeout 45, scoped cleanup and safe process/UI preflight;
route orchestration bounds all children/files/output and records measured cost.
A denied process enumeration or UI permission is blocked/unknown, not manual UAT.

Generate public fixture after 06-01 implementation:
<code>build/owned-debug/libretro_callback_test --write-save-fixture build/owned-debug/public-save.gnmv</code>

| Task | Requirement | Threat ref | Type | Exact command | File/prerequisite state | Status |
|---|---|---|---|---|---|---|
| 06-03-01/02 | FRONT-01 | T-06-07–10 | automated_ui/e2e | <code>python3 tests/libretro/retroarch_smoke.py --retroarch "$GLUEYNEO_RETROARCH_APP" --core build/owned-debug/glueyneo_libretro.dylib --observed-core build/owned-debug/glueyneo_libretro_observed.dylib --content build/owned-debug/public-save.gnmv --witness build/owned-debug/sdk_state_process --continuation-route public-state --report "$GLUEYNEO_FRONTEND_WORK/public-state.json" --timeout 45</code> | source exists; CLI/observed target/witness mode created 06-03-01; host preflight pending | pending |
| 06-04-01 | FRONT-02/03 | T-06-11/14 | automated_ui/e2e | <code>python3 tests/libretro/retroarch_smoke.py --retroarch "$GLUEYNEO_RETROARCH_APP" --core build/owned-debug/glueyneo_libretro.dylib --observed-core build/owned-debug/glueyneo_libretro_observed.dylib --content build/owned-debug/public-save.gnmv --witness build/owned-debug/sdk_state_process --continuation-route sram-policies --report "$GLUEYNEO_FRONTEND_WORK/sram-policies.json" --timeout 45</code> | source exists; route created same task; actual safe host required | pending |
| 06-04-02 | FRONT-02/03 | T-06-12/13 | automated_ui/e2e | <code>python3 tests/libretro/retroarch_smoke.py --retroarch "$GLUEYNEO_RETROARCH_APP" --core build/owned-debug/glueyneo_libretro.dylib --observed-core build/owned-debug/glueyneo_libretro_observed.dylib --content build/owned-debug/public-save.gnmv --witness build/owned-debug/sdk_state_process --continuation-route periodic-save --report "$GLUEYNEO_FRONTEND_WORK/periodic-save.json" --timeout 45</code> | source exists; separate periodic route created same task | pending |
| 06-05-01 | FRONT-01 | T-06-15 | automated_ui/e2e | <code>python3 tests/libretro/retroarch_smoke.py --retroarch "$GLUEYNEO_RETROARCH_APP" --core build/owned-debug/glueyneo_libretro.dylib --observed-core build/owned-debug/glueyneo_libretro_observed.dylib --content "$GLUEYNEO_PRIVATE_MVS_BUNDLE" --private-contract "$GLUEYNEO_PRIVATE_SCENE_CONTRACT" --witness build/owned-debug/sdk_state_process --continuation-route private-state --report "$GLUEYNEO_FRONTEND_WORK/private-state.json" --timeout 45</code> | route/flag created same task; matching existing authorized private media/scene plus actual host required | pending |

## Dependency and source audit

Five plans/eleven tasks execute in waves 1→2→3→4→5. Shared adapter/CMake/smoke
files and rebuilt outputs serialize these plans. A task's output feeds its
successor; public helper work continues independently of an unavailable actual
host. Complete source/goal/requirement/research/D6-01–16 audit and five-edge
no-silent-drop accounting live in 06-05-PLAN.md. COVERAGE.md records decided
libretro/frontend API scope. No ORM/database schema push applies.

All six grouped prohibitions carry verification: test and named creation tasks;
their runtime enforcement is pending. Existing project C/Python enforcement is
used per explicit D6-14, without adding Node/ESLint just for GSD descriptors.
Native Phase04/05 acceptance and unchanged campaigns remain closed; preserve
historical 105/106 and repaired 2/2 separately. Phase07 release-wide eleven-path
inventory/examples/AUD repairs/delivery are not allocated here.


## Wave 0 Requirements

- Extend the existing callback harness with supported MVS state/SRAM contracts;
  retain unsupported GNFX opt-out checks.
- Add bounded RASTATE MEM extraction, causal output comparison and negative controls
  in the existing frontend tools. These are test helpers, not production codecs.
- Add actual save/load/undo and fresh-process persistence modes and their parser,
  preflight, configuration and evidence tests; preserve a production-core smoke.
- Register public fixture tests in existing CTest/CI tiers and enforce exact
  required membership. New target names and CLI flags must appear in plan artifacts.
- No new runtime or test dependency is authorized or required.

## Actual Frontend Operation Matrix

| Route | Periodic autosave | Required evidence |
|-------|-------------------|-------------------|
| Historical state load/undo (`block_sram_overwrite=false`) | `autosave_interval=0`; ordinary startup/exit SRAM enabled | Actual transaction plus independently aligned guest, raw video, exact core PCM and emulated timing |
| Current SRAM preservation (`block_sram_overwrite=true`) | `autosave_interval=0`; ordinary startup/exit SRAM enabled | Distinct A/B guest values, load/undo policy and later writeback/restart |
| Periodic save and fresh restart | Nonzero interval; no restore/undo or unsynchronized external writes | Observable disk update before exit; fresh frontend guest consumption |

Threaded autosave concurrent with restore/undo is unsupported for the existing
pin. Passing separate routes is not evidence for that combination. Raw SRAM
does not acquire native GNSV receipt/ACK or crash-atomic guarantees.

## Manual-Only Verifications

None required. All acceptance behaviors have automated checks. Host process/UI
permissions are preconditions: try available authorized mechanisms, record an
actual blocker narrowly, and continue independent work. Do not turn missing
access into a human acceptance test or a pass. Private scene evidence stays local.

## Validation Sign-Off

- [ ] Every task has an automated command with an observable failure direction.
- [ ] Every new test/CLI is implemented and registered before use.
- [ ] No three consecutive tasks lack automated feedback.
- [ ] Required test membership and zero-selection behavior fail closed.
- [ ] State and periodic-save routes respect the supported operation matrix.
- [ ] Exact output observation has transparency and deliberate-mutation controls.
- [ ] No watch-mode flags; resource bounds and measured cost recorded.
- [ ] `nyquist_compliant: true` only after the installed validation audit.

**Approval:** Pending execution and validation; planning does not qualify behavior.
