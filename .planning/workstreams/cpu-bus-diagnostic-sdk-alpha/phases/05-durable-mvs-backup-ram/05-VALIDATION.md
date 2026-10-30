---
phase: "05"
slug: "durable-mvs-backup-ram"
status: validated
nyquist_compliant: true
wave_0_complete: true
created: "2026-10-26"
---

# Phase 05 — Validation Strategy

This records the validation contract, preserved plan-level evidence and the formal 2026-10-27 validation audit. All four plans and ten tasks have automated behavioral coverage. The installed validate-phase workflow promotes this file to `status: validated` and `nyquist_compliant: true` after fresh save/state/provenance/CI checks. Validation is distinct from the goal-verification and UAT verdicts that own phase acceptance.

## Test Infrastructure

| Property | Value |
|----------|-------|
| Framework | Existing CTest, pinned Unity, C17 SDK and bounded Python subprocess supervisors |
| Config | `CMakeLists.txt`, `CMakePresets.json`, `tools/verify_sdk.py` |
| Quick run | `cmake --preset sdk-debug && cmake --build --preset sdk-debug && ctest --preset sdk-debug --no-tests=error -R '^sdk_save_' --output-on-failure` |
| Full save route | `python3 tools/verify_sdk.py --suite save` |
| Latest save route | 7/7 CTests, 2,265 assertions; 881 direct docs assertions and 20 replay tests / 1,350 assertions; 193.976 seconds |
| Latest state route | `python3 tools/verify_sdk.py --suite state`: 13/13 CTests, 2,619 assertions; 41.552 seconds |

## Sampling Rate

- After each task, run its focused verification command; nonzero exit or zero selected tests is failure.
- After each dependency wave, run the implemented `sdk_save_` group with `--no-tests=error`.
- Before phase verification, run the complete save route and affected existing state/SDK checks, plus independent review of the repair/implementation diff.
- Bound fixture bytes, temporary files, subprocess time/output, emulated work and memory per invocation. No lifetime quotas. Record measured heavy-case cost before CI expansion.

## Per-Task Verification Map

| Task ID | Plan | Wave | Requirement | Threat Ref | Secure Behavior | Test Type | Automated Command | File Exists | Status |
|---------|------|------|-------------|------------|-----------------|-----------|-------------------|-------------|--------|
| 05-01-01 | 05-01 | 1 | SAVE-01..04 | T-05-01..04 | Guest stores, exact save-only commit/import, named causal controls and safe ownership hooks | e2e | `ctest --preset sdk-debug --no-tests=error -R '^sdk_save_process$' --output-on-failure` | Created by 05-01-01 | pass — 1/1 final; 05-01 summary |
| 05-01-02 | 05-01 | 1 | SAVE-01 | T-05-01, T-05-04 | Immutable original guest, reproducible build-local output and rights/oracle ancestry | e2e | `ctest --preset sdk-debug --no-tests=error -R '^sdk_save_process$' --output-on-failure` | Created by 05-01-01 | pass — fixture rights/provenance check; 05-01 summary |
| 05-01-03 | 05-01 | 1 | SAVE-01..04 | T-05-01..03 | Four contract docs match public declarations, actual envelope, ownership transitions/exclusions and host stage trace; omission/contradiction controls fail named docs assertions | integration | `ctest --preset sdk-debug --no-tests=error -R '^sdk_save_process$' --output-on-failure`; `python3 tests/sdk/test_save_process.py --mode docs --runner build/sdk-debug/sdk_save_process` | Process supervisor/runner and docs helper created | pass — 4/4 docs tests; 05-01 summary |
| 05-02-01 | 05-02 | 2 | SAVE-01, SAVE-02 | T-05-05, T-05-07, T-05-08 | Atomic bounds/alias/identity rejection, latest receipts, isolation, exhaustion and stale-clean control | unit/integration | `ctest --preset sdk-debug --no-tests=error -R '^sdk_save_(api|receipts)$' --output-on-failure` | Created by 05-02-01 | pass — required CTests and named stale-clean control; 05-02 summary |
| 05-02-02 | 05-02 | 2 | SAVE-02, SAVE-03 | T-05-05..08 | Reset/watchdog, restore branches, startup gate, checked candidate/OOM atomicity | integration | `ctest --preset sdk-debug --no-tests=error -R '^sdk_save_lifecycle$' --output-on-failure`; `ctest --preset sdk-debug --no-tests=error -R '^sdk_state_(continuation|controls)$' --output-on-failure` | Save target new; state targets tracked | pass — lifecycle and state targets; 05-02 summary |
| 05-03-01 | 05-03 | 3 | SAVE-03, SAVE-04 | T-05-09..13 | Stage fault matrix, post-rename uncertainty, bounded reconciliation and no false ACK | integration/e2e | `ctest --preset sdk-debug --no-tests=error -R '^sdk_save_(process|host_faults)$' --output-on-failure` | Host-fault target created | pass — 18/18 host fault cases; 05-03 summary |
| 05-03-02 | 05-03 | 3 | SAVE-01..04 | T-05-09..13 | Actual killed writers, authoritative-only recovery and obsolete publication barrier control | e2e | `ctest --preset sdk-debug --no-tests=error -R '^sdk_save_(recovery|host_faults|process)$' --output-on-failure` | Recovery target created | pass — 20/20 interruption cases; 05-03 summary |
| 05-04-01 | 05-04 | 4 | SAVE-01..04 | T-05-14, T-05-16 | Exact selected tests, positive assertions, missing/zero/drift/control rejection, API exports and table-family mutation controls | unit/integration | `ctest --preset sdk-debug --no-tests=error -R '^sdk_save_registration$' --output-on-failure`; `python3 tests/consumers/test_exports.py`; `python3 tests/sdk/test_save_registration.py` | Registration/save route and helper created | pass — CTest 1/1; exports 14/14; registration 13/13, 168 assertions |
| 05-04-02 | 05-04 | 4 | SAVE-01..04 | T-05-14..16 | Four docs directly checked against current host/stage/support/identity observations and resource ceilings; omitted/contradictory rows or loss limits fail | integration/e2e | `python3 tools/verify_sdk.py --suite save` | Route wired by 05-04-01; shared exact checker created | pass — 7/7, 2,182 assertions, 881 direct docs checks |
| 05-04-03 | 05-04 | 4 | SAVE-01..04 | T-05-14..16 | Current rights/source ancestry, existing CI parity and independently reviewed implementation | integration/e2e | `python3 tools/verify_sdk.py --suite provenance`; `python3 tools/verify_sdk.py --suite ci-policy`; `python3 tools/verify_sdk.py --suite state` | Existing runner; save route created by 05-04-01 | pass — provenance 4/4, CI 2/2, state 13/13; review dispositions recorded |

Every CTest task command first configures/builds with `cmake --preset sdk-debug && cmake --build --preset sdk-debug`; full commands and immediate observable `<fails_when>` statements are in the PLAN files. `--no-tests=error`, exact selected case sets and positive assertion counts are mandatory. Stage interruption is distinct from assertion failure; negative controls require the intended assertion ID, not a crash/timeout. Native-only CI results outside Darwin explicitly report host qualification unsupported.

## Direct documentation checks

The shared `check_save_contract_docs` validates exact keyed row and cell inventories across all four documents for both portable and measured routes. It covers 13 table families and 52 mutation cases (duplicate, extra, missing and appended contradiction in every family), derives public record layouts from source assertions, and reports file/row/cell diagnostics. The measured Darwin observations are additive; a portable route cannot upgrade host qualification. Final save evidence reports 881 direct documentation assertions, including the API, envelope, ownership, host-order, support and measurement claims.

05-04-01 wires the same helper into --suite save with `require_measured=True`, passing the suite's actual generated results as authority. Its registration regression covers omitted stage, unexecuted-host support, stale identity, understated resource bound and missing loss boundary, each detected at `save.docs-measurements`. 05-04-02 is the first task requiring the final whole suite to pass after final measurements populate the docs; registration/export checks verify task 1 without requiring task 2's unfinished edits to pass. Final suite reports positive docs assertion counts and fails on absent/inconsistent rows, unsupported claims, stale identities or missing loss limitations. Measured elapsed cost is source/config/input-bound history; reruns check declared ceilings rather than exact elapsed equality. Outside Darwin, native-only output stays unsupported for host qualification and cannot silently widen documented support. No new test framework, standalone evidence system or required human check is added.

## Wave 0 Requirements

- [x] Original rights-audited MVS SRAM guest and causal output oracle, generated media only in build output.
- [x] Save API/receipt/lifecycle tests and CTest registrations, added with their production slices.
- [x] Synchronous C reference host, immutable export buffer and deterministic stage/fault seams outside core.
- [x] Bounded writer/reader process supervisor, stage handshakes and named assertion negative controls.
- [x] Save suite integration into existing local verification/CI with measured cost.

These are new artifacts, not standalone scaffolding plans; each owning slice must create them before its verification command runs. Reuse current CTest/Unity infrastructure; no framework installation is needed.

## Manual-Only Verifications

None required for SAVE-01–04's machine-observable scope. Hardware accuracy, physical power-loss survival and untested platform/filesystem support are outside these claims. Execution must record the tested OS/filesystem, source/tool/input identities, commit stages and remaining loss windows; syscall acceptance alone does not qualify recovery.

## Validation Sign-Off

- [x] Final plan task IDs, waves, threat references and commands aligned (planning only).
- [x] Every task has automated verification or an explicit earlier artifact dependency.
- [x] No three consecutive tasks without automated verification.
- [x] All missing test targets are created by named owning tasks.
- [x] No watch-mode flags; bounded time/output/files/emulated work.
- [x] Measured feedback cost recorded.
- [x] `nyquist_compliant: true` after the formal validation audit below.

**Approval:** Formal test-coverage validation passed 2026-10-27. See the audit below for fresh evidence; the Wave 4 section and summaries preserve earlier results. Canonical goal verification and UAT separately determine Phase 05 acceptance.

## Wave 4 execution evidence

- `python3 tools/verify_sdk.py --suite save` passed 7/7 named CTests and 2,182 assertions, including 881 direct documentation checks; the 19-test docs replay passed with 1,308 assertions. Measured critical path: 235.110 seconds. Host qualification is limited to macOS 26.6.2 / Darwin 25.6.0 / APFS, AppleClang 21.0.0.21000101, Debug, sanitizer NONE.
- `python3 tests/sdk/test_save_registration.py` passed 13/13 tests and 168 assertion calls, including 52 exact-table mutation controls and the lifecycle ABI-source regression. `python3 tests/consumers/test_exports.py` passed 14/14.
- `python3 tools/verify_sdk.py --suite provenance` passed 4/4 cases / 143 assertions (139 rights checks); `--suite ci-policy` passed both tests; `--suite state` passed 13/13 / 2,580 assertions in 54.896 seconds.
- Save source identity: `ce644f7208a34527d22075858b31b0f13a8b5f64187225de7c5a8be5c1458ccd`; rights manifest SHA-256: `9bd001e9c55035bebe95eeb7e9a8684681d35e34fff717ee80699ae456b484d1`.
- Prior ASan+UBSan 13/13 and TSan 3/3 evidence remains applicable to unchanged runtime code; the later lifecycle `_Static_assert` adds no runtime behavior. The redundant sanitizer rerun was interrupted before producing a result and is not counted.
- The initial CI-policy receipt check failed because it expected a stale 2,102 / 185 / 209.435-second documentation receipt; constants were refreshed and the final policy check passed. Earlier RED artifacts and the interrupted sanitizer run remain preserved and are not relabeled as passes.
- Independent static review reports no critical/high findings. WR-02 is closed by shared four-document exact validation; the lifecycle-result size warning was fixed by a source `_Static_assert` and a mutation regression. The terminal re-review disposition is recorded in [05-04-REVIEW.md](05-04-REVIEW.md).

Historical execution boundary: Phase 05 was unaccepted at the end of plan execution. Phase goal verification and UAT were not run during plan execution; the current acceptance verdicts are in `05-VERIFICATION.md` and `05-UAT.md` when present.


## Formal Validation Evidence — 2026-10-27

State A audit using the installed `validate-phase` workflow. All four plans,
ten task verify/fails-when contracts, summaries and existing tests were
cross-referenced. SAVE-01, SAVE-02, SAVE-03 and SAVE-04 are **COVERED**; no
missing or partial test coverage was found, so no test-generation agent or
manual-only fallback is required. The 20 summary coverage entries classify
`all_auto_covered: true`, with zero classifier errors or human checkpoints.

Fresh checks at `56c639f2e2fa4165809f8844df72f6fa68fe3a7f`:

- Save: 7/7 named CTests, 2,182 assertions; 881 direct documentation assertions;
  observation replay 19/19 with 1,308 assertions. 164.003864-second critical path.
- State regression: 13/13, 2,580 assertions; 44.611479 seconds.
- Provenance: 4/4, 143 assertions; CI policy sequential rerun: 2/2.
- Public export-contract regressions: 14/14. Registration is included in the
  save suite: 13 methods and 168 assertions, including 52 table mutations.

The seven-case save suite covers all task commands, including API/receipt
rejection, lifecycle/OOM, guest causality, host barriers, 18 syscall faults,
20 process interruptions and four-document exact checks. The existing local
entrypoint and bounded CI lane already run recurring public coverage. Broader
platform/physical-loss claims are excluded; no new CI lane or dependency is
needed. Do not rerun unchanged campaigns solely for planning edits.

The initial CI-policy attempt failed because the orchestrator ran it while
other suites rebuilt the shared SDK tree and temporarily removed the importer.
Its failure receipt remains in `build/phase05-verify-ci-policy.json` and logs;
the sequential rerun passed. The CLI's `--output` writes successful lane files
only for matrix/fuzz/sanitizer, so save/state/provenance results are taken from
actual `SDK_VERIFY` output and preserved raw logs, not nonexistent output files.
No failed test was relabeled and no assertion or acceptance limit was weakened.

## Validation Audit 2026-10-27

| Metric | Count |
|---|---|
| Gaps found | 0 |
| Resolved | 0 |
| Escalated | 0 |

## Regression Gate Repair — 2026-10-27

The configured full owned-debug gate ran 106 tests: 105 passed, with only
`owned_cpu_inventory_check` failing on a stale root CMake source hash. The
current CMake changes are the already-reviewed Phase 05 registrations/timeouts.
Refreshing the source manifest changes exactly that SHA-256; affected inventory
checks then pass 2/2. No behavioral tests or criteria changed. The original
370.12-second failed aggregate remains in `build/phase05-owned-regression.log`.
This is a resolved provenance defect, not a fresh 106/106 aggregate claim.

## Prohibition Coverage Reconciliation — 2026-10-27

Initial independent goal verification passed 7/7 positive truths but identified
two untyped plan prohibitions and overly broad UAT regression wording. The
initial report is preserved unchanged in phase history. The two prohibitions
now name their implemented test tier and existing mutation/rights/scanner
enforcement in 05-01-PLAN.md. Fresh registration passes 13/13 / 168 assertions;
four targeted public-content/release controls pass 4/4, with the plan privacy
control rerun after the plan edit. No criteria or release gate is waived.
UAT now records 23 automated checks, zero human checks; the failed release-wide
rights inventory and original 105/106 regression remain explicitly preserved.

## Current validation reconciliation — 2026-10-30

All four plans / ten tasks remain mapped to automated commands above; the
installed per-summary coverage classifier recognizes all 20 entries as
`all_auto_covered: true`, with no human checkpoint. SAVE-01..04 are COVERED.
Fresh `python3 tools/verify_sdk.py --suite save` at `a5df3c039033dd71a6814a0571941a87c8c17433`
passes 7/7 named CTests / 2,184 assertions, 881 direct documentation checks,
and 19 observation replay tests / 1,308 assertions in 205.457 seconds.
Build preparation was 1.384 seconds. The 18 syscall-fault and 20 actual
writer-interruption cases retain the local Darwin/APFS scope. Fresh provenance
passes 4/4 / 124 assertions. No test generation or manual-only fallback is
required. Raw evidence: ignored `build/phase05-resume-save.log` and
`build/phase05-resume-provenance.log`; earlier results remain preserved.
The save-source digest is `1c40b6dfcbaa3afd9f19c55b718a9b2b734776c8ad830d105a10dc908c97db78`.

## Post-repair validation — 2026-10-30

Fresh settled source at `416cf8603f4ff8675e5c3cf787510b6df78b171d` passes
7/7 save CTests / 2,265 assertions, 881 direct documentation checks, and the
exact 20-method documentation replay / 1,350 assertions (193.976 seconds;
build preparation 1.170 seconds). Explicit prepublication unload/destroy
discard and exact Python method-inventory controls close WR-01/WR-02.
Independent repair review is clean; original review and RED failures remain.
The narrowly corrected immutable-helper-origin validator passes all 49 history
regressions, including forged origin and strict-current-source controls.
At source-identical `f7d9df40` the state suite passes 13/13 / 2,619 assertions
(41.552 seconds), provenance 4/4 / 124 assertions, and CI policy 2/2 routes
(10.669 seconds). All ten tasks / four SAVE requirements retain automated
coverage, with zero manual-only checks. The earlier 14/15 registration error
was stale metadata before source/rights commits; final save registration passes.
Final full regression and goal verification have their own result records.
