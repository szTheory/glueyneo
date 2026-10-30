---
phase: "06"
slug: "retroarch-continuation-and-save-policies"
status: validated
nyquist_compliant: true
wave_0_complete: true
created: "2026-10-27"
validated: "2026-10-30"
---

# Phase 06 — Validation Strategy

## Security follow-up correction

The initial coverage audit did not exercise serializable private identifiers
at the CLI output boundary. Independent security review subsequently found
T-06-15; that original finding is preserved in `06-SECURITY.md` history.
Repair `5a986979` adds seven synthetic real-main cases for success, blocked/
failure, internal exceptions and untrusted statuses, checking public output
and intact owner-only reports. Independent focused re-verification passes
7/7; the post-repair smoke suite runs 232 tests with one existing skip, and
the frontend suite passes 9/9 CTests plus registration/export controls.
Docs/provenance controls pass at the repaired bytes. This supplies the missing
output-boundary evidence without retrospectively claiming it was present in
the initial audit or rerunning unrelated frontend/native campaigns.

This is the executed validation map for Phase 06. It establishes automated
coverage for all eleven plan tasks and the three owned requirements; it does
not accept the phase or close FRONT-01–03. Phase-level review, security, and
goal reconciliation remain with the verifier.

## Test Infrastructure

| Property | Value |
|----------|-------|
| Framework | C17, Unity, CMake/CTest, and Python standard-library tests |
| Config | `CMakePresets.json`, `CMakeLists.txt` |
| Recurring command | `python3 tools/verify_sdk.py --suite frontend` |
| Current result | PASS in 31.132 s: 9/9 required CTests, 15 registration tests / 106 assertions, 14 public-export tests / 120 total registration-plus-export assertions |
| Measured environment | macOS arm64, AppleClang 21.0.0.21000101, CMake 4.4.3, Ninja 1.13.2, Debug |
| Current source | HEAD `630ad2696aa764bf084b8ab0a16326539a983c66`; frontend source identity `2d37692b9616f4d53502b329ef0f20cb4336d40e0d1bc3e357a2fe90a72f8766` |
| Pinned frontend | RetroArch 1.22.2, upstream `69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576`; executable SHA-256 `ed90b54434a2899de0ddbfed59f335255fb462c8691bd970a1a761ebb5656d65` |
| Current build artifacts | Production core `ed37df1c62da39259d0922c6a255e487f5237dd6b006bf7c1c4dca126fc514fa`; observer core `01ec5aaa13d42ac49b35adaf3085f8ca8cf06d06a872b821553ab440c1b63c32`; native witness `c19fd6ae6839cad7559af8ee9243847fcea97f67992d92c6a3b82929b51e2743` |

The recurring suite builds once, checks exact nonempty CTest membership, runs
the nine named public frontend cases sequentially, checks registration
mutations, and verifies the unchanged export contract. Its required CTest
selection is `libretro_callback`, `libretro_audio_contract`,
`libretro_mvs_state_contract`, `libretro_mvs_save_ram_contract`,
`libretro_mvs_state_rejection`, `libretro_mvs_retention`,
`libretro_frontend_observer`, `qualification_frontend_smoke`, and
`libretro_frontend_registration`.

Additional current checks run during this audit:

- `python3 -m unittest discover -s tests/libretro -p test_frontend_replay.py` — 16 tests passed.
- `python3 -m unittest discover -s tests/libretro -p test_retroarch_smoke.py` — 228 tests passed with one environment-guarded skip. The recurring CTest runs this same suite with `GLUEYNEO_MVS_OBSERVATION_TEST` set to the built observation harness; the nine-target recurring suite passed.
- `python3 tests/libretro/test_frontend_registration.py --build-dir build/owned-debug --mode docs` — 5 documents, 10 mutation controls, 76 assertions passed.
- `python3 tests/libretro/test_frontend_registration.py --build-dir build/owned-debug --mode provenance` — 13 source files, 7 mutation controls, 32 assertions passed.
- `python3 tests/consumers/test_exports.py` — 14 tests passed.

## Per-Task Verification Map

Every task has an automated behavior check that can fail on an omitted state,
wrong callback boundary, incorrect policy, stale/missing test registration,
mislabelled claim, or failed provenance check. Existing tests cover all tasks;
no new test file was needed. `python3 tools/verify_sdk.py --suite frontend`
passed at the current source identity and includes the listed CTest tests.

| Task ID | Requirement | Test type and observable behavior | Automated command actually run | Current test / evidence | Status |
|---|---|---|---|---|---|
| 06-01-01 | FRONT-01/02 | Integration: native GNST state through libretro; copied P is captured before guest execution, Q is written, restore exposes P through the retained pointer and matches guest/native continuation. | `python3 tools/verify_sdk.py --suite frontend` (9/9 CTests). | `callback_harness.c`: `libretro_mvs_state_contract`, `libretro_mvs_save_ram_contract`. | COVERED |
| 06-01-02 | FRONT-01/02 | Integration: exact and undersized buffers, canaries, unsupported/unloaded paths, fixed size and no callback/time side effects. | `python3 tools/verify_sdk.py --suite frontend` (9/9 CTests). | `callback_harness.c`: `libretro_callback`, `libretro_audio_contract`, `libretro_mvs_state_contract`, `libretro_mvs_save_ram_contract`. | COVERED |
| 06-02-01 | FRONT-01/02/03 | Integration: nested malformed payload reaches rejection; live state and retained SRAM remain usable through matched future execution. | `python3 tools/verify_sdk.py --suite frontend` (9/9 CTests). | `state_safety.c`: `libretro_mvs_state_rejection`, `libretro_mvs_retention`. | COVERED |
| 06-02-02 | FRONT-01/02/03 | Integration: reached C/YM allocation failures, fault/recovery, A/B copy policy, lifecycle, independent instances and fresh processes. | `python3 tools/verify_sdk.py --suite frontend` (9/9 CTests). | `state_safety.c`: both safety CTests and both 06-01 contract CTests; the plan summary records reached allocation counts and its supported ASan/UBSan run. | COVERED |
| 06-03-01 | FRONT-01 | Actual UI/integration: pinned RetroArch saves A/B states, loads A, and a fresh native witness matches four observed post-load inputs, frames, PCM and cycles. | `python3 tools/verify_sdk.py --suite frontend`; actual `public-state` route command is recorded below. | `libretro_frontend_observer`; current actual route passed with current production/observer/witness/content identities. | COVERED |
| 06-03-02 | FRONT-01 | Unit/integration: malformed RASTATE, output/input/cycle mutations, wrong restore boundary, swallowed load and unsafe preflight fail their intended assertions. | `python3 -m unittest discover -s tests/libretro -p test_retroarch_smoke.py`; `python3 -m unittest discover -s tests/libretro -p test_frontend_replay.py`. | 228 smoke tests passed with one environment-guarded skip in the direct invocation; 16 replay tests passed. The recurring CTest sets the smoke harness environment and passed. | COVERED |
| 06-04-01 | FRONT-02/03 | Actual UI/integration: historical restore and preserve-current hybrid differ as specified; Undo Load restores B; normal-exit writeback is consumed before guest writes by a fresh frontend. | The actual `sram-policies` route command is recorded below; current witness replay was run as `frontend-import <retained bundle> <GNST> <GNFI> <new GNFO>` for each retained policy state. | Retained actual route passed. Both current replays passed 10 assertions / 4 frames and emitted byte-identical witness traces; parser and policy controls passed. | COVERED |
| 06-04-02 | FRONT-02/03 | Actual UI/integration: separate periodic save changes A→B before exit and a fresh process consumes B; unsupported mixed restore/undo/autosave routes fail closed. | The actual `periodic-save` route command is recorded below; `python3 -m unittest discover -s tests/libretro -p test_retroarch_smoke.py`. | Retained actual route passed on matching current RetroArch/core/observer/content identities; operation-matrix negative controls passed. The route uses actual file transition and guest read, not native continuation output. | COVERED |
| 06-05-01 | FRONT-01 | Actual UI/integration: selected private scene state is restored against a fresh native witness; private bytes and paths remain outside the repository. | `python3 -m unittest discover -s tests/libretro -p test_frontend_replay.py`; `python3 -m unittest discover -s tests/libretro -p test_retroarch_smoke.py`; retained current-witness replay via `frontend-import <bundle> <GNST> <GNFI> <new GNFO>`. | Retained actual route passed. Current witness reproduced the retained trace byte-for-byte and matched report masks/cycles: 10 assertions, 4 frames, 811,018 cycles. Private paths and data are omitted. | COVERED |
| 06-05-02 | FRONT-01/02/03 | Integration: all nine CTests are required; missing, empty, stale or misclassified registrations and prohibited dependency/route mutations fail. | `python3 tools/verify_sdk.py --suite frontend`. | 9/9 CTests; registration 15 tests / 106 assertions; public exports 14 tests passed. | COVERED |
| 06-05-03 | FRONT-01/02/03 | Unit/documentation: format, SRAM policy, output boundary, platform claim and source-provenance mislabels fail the owning contract checks. | `python3 tests/libretro/test_frontend_registration.py --build-dir build/owned-debug --mode docs`; same command with `--mode provenance`; `python3 tests/consumers/test_exports.py`. | Docs 76 assertions / 10 mutation controls; provenance 32 assertions / 7 controls; exports 14 tests passed. | COVERED |

The direct callback and safety contracts complement the actual frontend routes.
In particular, the external P/Q alias case proves memory visibility through the
adapter; the separate actual SRAM policy and fresh-reader route proves frontend
writeback and guest consumption. Neither result substitutes for the other.

## Requirement and Goal Coverage

| Claim | Status | Current evidence |
|---|---|---|
| FRONT-01: actual pinned state load resumes the bounded machine at callback boundaries with fixed size and native continuation behavior. | COVERED | Current actual `public-state` route passed: A state restored from RASTATE MEM, four post-load masks `[0, 64, 128, 32]`, current native witness passed 10 assertions over 4 frames / 811,010 cycles. Adapter buffer boundaries and observer transparency passed in the recurring suite. |
| FRONT-02: SAVE_RAM pointer survives accepted/rejected loads and content restart retains guest-consumed backup RAM. | COVERED | Adapter retained-pointer, rejection and OOM tests passed. Actual historical/preserve-current policy route and separate periodic route each showed fresh-process guest consumption; current-witness replays matched both retained policy-state traces. |
| FRONT-03: historical SRAM and preserve-current SRAM are distinct policies with separate continuation/disk guarantees. | COVERED | Actual policy evidence distinguishes restored A from the current-SRAM hybrid B, includes Undo Load and later writeback/fresh read, and withholds exact-history equality for the hybrid. Operation-matrix controls reject the unsupported combined route. |
| Roadmap criterion 1: actual state continuation, output/time comparison, loaded-content size and buffer limits. | COVERED | Current actual public-state transaction plus adapter CTests, observer transparency and mutation controls. The save guest is silent/black in the measured continuation; nonzero raw PCM/video transparency is independently tested with the supplementary sound fixture. |
| Roadmap criterion 2: frontend SRAM startup/writeback, external writes and fresh restart. | COVERED | P/Q retained alias test plus actual A/B policy writeback and fresh frontend guest-read evidence; periodic save has its own live-writer/fresh-reader route. |
| Roadmap criterion 3: load/undo policies, later frontend writes and honest guarantee labels. | COVERED | Actual historical/hybrid routes, Undo Load, periodic route separation, docs and mislabel mutation controls. |
| Roadmap criterion 4: payload/container/output distinctions and exact tested frontend identity. | COVERED | Bounded RASTATE MEM parser/control tests; raw observed callback comparisons; source-bound current report; docs/provenance checks; private scene evidence stays local. |

## Threat and Prohibition Coverage

| Threats / prohibition group | Enforcement evidence | Status |
|---|---|---|
| T-06-01–03: malformed callback data, output buffer writes, retained SRAM alias | Callback canaries, exact-length cases, P/Q capture/restore and guest/native continuation checks. | COVERED |
| T-06-04–06: nested rejection, staging OOM, memory retention and instance isolation | Reached failpoint checks, future-output comparison, pointer/canary lifetime and A/B isolation tests. | COVERED |
| T-06-07–10: bounded parser, causal operation identity, safe UI ownership, transparent observer | Parser bounds/mutation suite, actual pinned route identity checks, fail-closed preflight, observer production-byte comparison and deliberate mutations. | COVERED |
| T-06-11–14: A/B policy, unsupported concurrency, periodic save timing, raw SRAM limits | Actual separate state and periodic routes, matrix rejection controls, fresh guest readback, and explicit non-ACK/non-crash-atomic contract tests. | COVERED |
| T-06-15: private media, states, captures, report paths | Private-route and public-report sanitizer tests; current private evidence and revalidation outputs remain outside Git. | COVERED |
| T-06-16–17: no missing/stale route or test, no mislabelled contract, no unsupported dependency/API/writer/permission growth | Exact nine-test registration and zero-selection controls, docs/provenance mutations, export checks, dependency-surface and route-matrix assertions. | COVERED |

## Actual Frontend Route Results

Actual routes use isolated directories outside Git, one frontend process at a
time, network command input disabled, a normal QUIT/reap path and per-child
timeouts. No private workspace path or private content/state identity is stored
in this file.

| Route | Command | Scope and result |
|---|---|---|
| `public-state` | `python3 tests/libretro/retroarch_smoke.py --retroarch "$GLUEYNEO_RETROARCH_APP" --core build/owned-debug/glueyneo_libretro.dylib --observed-core build/owned-debug/glueyneo_libretro_observed.dylib --content build/owned-debug/public-save.gnmv --witness build/owned-debug/sdk_state_process --continuation-route public-state --report "$GLUEYNEO_FRONTEND_WORK/public-state.json" --timeout 45` | PASS on 2026-10-28. Current report identities match the built binaries and fixture. Three state captures; slot A restored after distinguishable B; four post-load frames matched masks `[0, 64, 128, 32]`; current witness passed 10 assertions / 4 frames / 811,010 cycles / 224,113 state bytes. Production-core control unloaded cleanly. |
| `sram-policies` | `python3 tests/libretro/retroarch_smoke.py --retroarch "$GLUEYNEO_RETROARCH_APP" --core build/owned-debug/glueyneo_libretro.dylib --observed-core build/owned-debug/glueyneo_libretro_observed.dylib --content build/owned-debug/public-save.gnmv --witness build/owned-debug/sdk_state_process --continuation-route sram-policies --report "$GLUEYNEO_FRONTEND_WORK/sram-policies.json" --timeout 45` | Retained actual route PASS on the pinned frontend and matching production/observer/content artifacts. Current native witness replays of both exact retained state/input pairs passed 10 assertions / 4 frames / 811,012 cycles and produced byte-identical traces. Historical mode restores A; preserve-current retains B and is explicitly hybrid. |
| `periodic-save` | `python3 tests/libretro/retroarch_smoke.py --retroarch "$GLUEYNEO_RETROARCH_APP" --core build/owned-debug/glueyneo_libretro.dylib --observed-core build/owned-debug/glueyneo_libretro_observed.dylib --content build/owned-debug/public-save.gnmv --witness build/owned-debug/sdk_state_process --continuation-route periodic-save --report "$GLUEYNEO_FRONTEND_WORK/periodic-save.json" --timeout 45` | Retained actual route PASS on the same frontend/production/observer/content identities. Reported A→B raw-file change while the owned writer was alive; a distinct fresh process read B before writes. This route's causal oracle is the actual file transition plus guest read, not a native state witness. |
| `private-state` | `python3 tests/libretro/retroarch_smoke.py --retroarch "$GLUEYNEO_RETROARCH_APP" --core build/owned-debug/glueyneo_libretro.dylib --observed-core build/owned-debug/glueyneo_libretro_observed.dylib --content "$GLUEYNEO_PRIVATE_MVS_BUNDLE" --private-contract "$GLUEYNEO_PRIVATE_SCENE_CONTRACT" --witness build/owned-debug/sdk_state_process --continuation-route private-state --report "$GLUEYNEO_FRONTEND_WORK/private-state.json" --timeout 45` | Retained actual route PASS. Revalidation against current native witness used the retained, report-bound GNST/GNFI and matching local normalized media. The current witness passed 10 assertions / 4 frames / 811,018 cycles / 1,159,964 trace bytes and exactly reproduced the retained GNFO; masks and cycle deltas matched the private report. No private values are published. |

The earlier private report's witness binary identity is no longer the current
build identity. The current witness was executed against the retained private
GNST/GNFI and reproduced its trace byte-for-byte; the old witness hash is not
claimed as current. The successful public-state route was also run again with
the current witness. Public policy report witness outputs were similarly
reconciled from retained GNST/GNFI/GNFO. Historical failed UI attempts remain
separate from the final passing reports and are not rewritten or counted as
passes.

## Scope Limits and Manual-Only Verifications

No required human UAT remains for these machine-observable criteria. The
supported actual frontend claim is limited to the measured macOS arm64 host,
RetroArch 1.22.2 pin, listed current artifacts and the tested public/private
inputs. The production smoke's selected-game classification remains unknown;
this phase does not claim game recognition. The public save guest produces
silent PCM and black pixels in its measured continuation; the sound fixture
separately supplies nonzero raw callback transparency evidence. No display,
device-queue, hardware-accuracy, broader platform, crash-atomicity, native ACK,
or simultaneous threaded autosave/restore guarantee is made. Phase 07's
release-wide rights inventory and SDK delivery remain outside this validation.

## Validation Sign-Off

- [x] All eleven tasks have a passing automated behavioral command.
- [x] All tests and actual routes named above were executed or their retained state/output was freshly reconciled with the current witness.
- [x] The exact nine-test frontend membership and zero-selection controls pass.
- [x] State and periodic-save routes respect the tested operation matrix.
- [x] Exact callback output observation, nonzero transparency evidence and deliberate mutation controls pass.
- [x] Private state, report, and capture paths remain outside tracked files.
- [x] Resource bounds and recurring-suite critical path were recorded.

**Nyquist disposition:** compliant for all eleven Phase 06 execution tasks.
This is validation coverage only; the phase itself remains unaccepted until the
orchestrator completes the separate review, security, regression and goal
verification gates.

## Code Review Repair Coverage

The original independent review and first focused rereview are preserved in
`06-REVIEW.md` and `06-REVIEW-REPAIR.md`. All three findings are repaired and
independently closed by `06-REVIEW-CLOSURE.md` at `61bfea85`. The shell-free
child launcher has a real executable-path regression; the frontend registration
run passes sixteen tests / 148 assertions and fourteen export tests. The final
documentation checks pass 88 assertions / sixteen omission controls, including
both observed-core build recipes. Provenance checks pass 58 assertions across
twenty sources / 26 mutation controls. Windows process creation remains
unexercised on this macOS arm64 host. These focused repairs do not change the
core or require repeating the retained actual private-scene campaign.

## Configured Cross-Phase Regression Gate

The configured `ctest --preset owned-debug` run completed all 112 tests in
334.89 seconds: 107 passed, five failed. The failed result is retained at
`build/phase06-regression.log`; it is not relabelled green. Two failures were
stale source identities in the process/exchange witness binaries. The save
rights checker found four phase-changed source records needing current byte
counts, digests and immutable revisions; the owned-CPU inventory found the
changed CMake digest. The new security register used `closed — accepted` where
its existing validator accepts the controlled status `closed` (the separate
`accept` disposition and prior acceptance provenance are retained).

After those metadata repairs and sequential Debug/Release witness rebuilds,
the exact five failing CTests passed 5/5 in 20.50 seconds:
`sdk_state_process`, `sdk_state_exchange`, `sdk_save_registration`,
`planning_security_register_consistency`, and `owned_cpu_inventory_check`.
The rerun is retained at `build/phase06-regression-repair.log`. No runtime code,
test oracle, golden output or acceptance criterion was changed for this gate.
No new 112/112 aggregate is claimed; the original full-run result and targeted
repair are separate evidence. Phase 07's release-wide inventory debt remains.

## Validation Audit 2026-10-28

| Metric | Count |
|---|---|
| Gaps found | 0 |
| Resolved | 11 |
| Escalated | 0 |

## Validation Audit 2026-10-28

| Metric | Count |
|---|---|
| Gaps found | 1 |
| Resolved | 1 |
| Escalated | 0 |

## Freshness Revalidation — 2026-10-30

This run refreshes the public automated evidence after the Phase 06 goal
verifier's source revision, `318e314a`. The earlier infrastructure table and
actual-route rows above are retained snapshots from their recorded runs; this
section supersedes their source/test freshness only. No earlier actual
RetroArch observation is presented as a new run.

### Changed source and test surface

The relevant runtime deltas are limited to explicit 8-bit mask expressions in
`src/instance.c` and a local observation-buffer parameter rename in
`src/libretro/libretro_core.c`. The changed decode mask is exercised by the
current callback/state-safety tests. The callback harness, state-safety tests,
frontend registration/smoke tests, and recurring verifier also changed since
the prior goal-verification source revision, so their public recurring route
was rerun.

### Current commands

| Command | Result | Evidence |
|---|---|---|
| `python3 tools/verify_sdk.py --suite frontend` | PASS, 65.428 s critical path; 9/9 CTests, 16 registration tests / 154 assertions, 18 public-export tests. Current host: macOS arm64, AppleClang 21.0.0.21000101, CMake 4.4.3, Ninja 1.13.2, Debug. Source revision `55b1983ae4bf06aaf24ede7ccd1a34cfb7d93a7c`; frontend source identity `938de525bb729dcfe0e58fec9b319dca733cd8bc5642aae843efd701bc464e4a`. | `build/sdk-debug/verify-sdk/logs/frontend-ctest.log`; current `SDK_VERIFY` result from the command. |
| `python3 tests/libretro/test_frontend_registration.py --build-dir build/owned-debug --mode docs` | PASS, 5 documents, 88 assertions, 16 mutation controls. | Command output. |
| `python3 tests/libretro/test_frontend_registration.py --build-dir build/owned-debug --mode provenance` | PASS, 21 source files, 60 assertions, 27 mutation controls. | Command output. |
| `python3 -m unittest discover -s tests/libretro -p test_frontend_replay.py` | PASS, 16 tests. | Command output. |
| `python3 -m unittest discover -s tests/libretro -p test_retroarch_smoke.py` | PASS, 232 tests, one environment-guarded skip in the direct invocation. The recurring CTest run supplies the observer harness and passed the same suite with all 232 tests. | Direct command output and `build/sdk-debug/verify-sdk/logs/frontend-ctest.log`. |

All eleven task rows remain COVERED by executable behavior checks. No new test
file was needed because the existing callback, state-safety, actual-route
control, parser/replay, registration, documentation, and provenance tests
already target the planned behavior and passed at the current source identity.

### Route freshness limit and separate phase gate

The local RetroArch app/work directory and private-scene inputs are unavailable
in this checkout, so `public-state`, `sram-policies`, `periodic-save`, and
`private-state` were not relaunched. Their prior source-bound observations stay
historical; this audit claims only the current public regression results above.
The modified restore mask is directly covered through the refreshed native
callback/state-safety suite, and the adapter observation edit is a local name
change. No runtime failure was observed.

The installed `verification.status` query reports `06-VERIFICATION.md` as
stale because covered files changed after its recorded source revision. This
Nyquist audit does not regenerate that separate goal report. The installed
status query routes that remaining gate to
`$gsd-execute-phase 06 --ws cpu-bus-diagnostic-sdk-alpha`.

**Nyquist disposition:** compliant for all eleven Phase 06 plan tasks at
`55b1983ae4bf06aaf24ede7ccd1a34cfb7d93a7c`; actual frontend route freshness
remains historical, and the separate goal-verification report remains stale.

## Validation Audit 2026-10-30

| Metric | Count |
|---|---|
| Gaps found | 0 |
| Resolved | 11 |
| Escalated | 0 |

## Settled-source repair validation — 2026-10-30

Independent execution review exposed a private metadata schema gap and
negative controls that short-circuited at the checked-HEAD pin. The original
and follow-up findings are preserved in the review/resumption reports. Both
repairs now have independently clean closure and focused automated evidence.
The exact raw JSON duplicate-key check also runs in the live wrapper, even
when its caller previously parsed the object with a permissive parser.

This supersedes the pre-repair command counts above for the affected public
checks. Settled source `be1bf0f6` passes the frontend suite: 9/9 CTests,
20 registration tests and 202 aggregate assertions, with 18 public-export
tests; critical path 75.574 seconds. Docs pass 88 assertions / 16 mutations;
frontend provenance passes 70 assertions / 37 rule-specific mutations across
21 sources. Full provenance passes 4 cases / 124 assertions.
`06-RESUMPTION-EVIDENCE.json` records exact identities and checked log hashes.
No native runtime, actual frontend controller or private scenario changed
in this repair; earlier measured frontend routes remain retained evidence,
not newly observed routes. Goal verification remains the following required
execution action, and named verify-work remains a separate user boundary.

Settled save remeasurement passes: 7/7 CTests / 2,265 assertions, 20
documentation observation methods / 1,350 assertions, and 881 documentation
checks. Elapsed 207.61 seconds, within the existing 900-second suite bound.
The current save source identity matches both measured guide rows. This is
current Darwin/APFS process-protocol evidence only; physical power loss,
non-Darwin host durability and broader frontend races remain unqualified.
The three original broad-regression failures are repaired by the settled
3/3 rerun; their original logs remain preserved.
