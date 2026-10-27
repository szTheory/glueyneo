---
phase: "05"
slug: "durable-mvs-backup-ram"
status: draft
nyquist_compliant: false
wave_0_complete: true
created: "2026-10-26"
---

# Phase 05 — Validation Strategy

This records the validation contract and plan-level execution evidence. All four plans and ten tasks have executed; Phase 05 and SAVE-01–04 remain pending separate phase acceptance. The file remains `status: draft` until the installed validation workflow promotes it. No whole-phase verification or UAT was run during plan execution.

## Test Infrastructure

| Property | Value |
|----------|-------|
| Framework | Existing CTest, pinned Unity, C17 SDK and bounded Python subprocess supervisors |
| Config | `CMakeLists.txt`, `CMakePresets.json`, `tools/verify_sdk.py` |
| Quick run | `cmake --preset sdk-debug && cmake --build --preset sdk-debug && ctest --preset sdk-debug --no-tests=error -R '^sdk_save_' --output-on-failure` |
| Full save route | `python3 tools/verify_sdk.py --suite save` |
| Latest save route | 7/7 CTests, 2,182 assertions; 881 direct docs assertions and 19 replay tests / 1,308 assertions; 235.110 seconds |
| Latest state route | `python3 tools/verify_sdk.py --suite state`: 13/13 CTests, 2,580 assertions; 54.896 seconds |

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
- [ ] `nyquist_compliant: true` only after required validation evidence.

**Approval:** Plan-level evidence is recorded; formal validation and Phase 05 acceptance remain pending. See the Wave 4 execution evidence below and the plan summaries for preserved earlier failures and exact identities.

## Wave 4 execution evidence

- `python3 tools/verify_sdk.py --suite save` passed 7/7 named CTests and 2,182 assertions, including 881 direct documentation checks; the 19-test docs replay passed with 1,308 assertions. Measured critical path: 235.110 seconds. Host qualification is limited to macOS 26.6.2 / Darwin 25.6.0 / APFS, AppleClang 21.0.0.21000101, Debug, sanitizer NONE.
- `python3 tests/sdk/test_save_registration.py` passed 13/13 tests and 168 assertion calls, including 52 exact-table mutation controls and the lifecycle ABI-source regression. `python3 tests/consumers/test_exports.py` passed 14/14.
- `python3 tools/verify_sdk.py --suite provenance` passed 4/4 cases / 143 assertions (139 rights checks); `--suite ci-policy` passed both tests; `--suite state` passed 13/13 / 2,580 assertions in 54.896 seconds.
- Save source identity: `ce644f7208a34527d22075858b31b0f13a8b5f64187225de7c5a8be5c1458ccd`; rights manifest SHA-256: `9bd001e9c55035bebe95eeb7e9a8684681d35e34fff717ee80699ae456b484d1`.
- Prior ASan+UBSan 13/13 and TSan 3/3 evidence remains applicable to unchanged runtime code; the later lifecycle `_Static_assert` adds no runtime behavior. The redundant sanitizer rerun was interrupted before producing a result and is not counted.
- The initial CI-policy receipt check failed because it expected a stale 2,102 / 185 / 209.435-second documentation receipt; constants were refreshed and the final policy check passed. Earlier RED artifacts and the interrupted sanitizer run remain preserved and are not relabeled as passes.
- Independent static review reports no critical/high findings. WR-02 is closed by shared four-document exact validation; the lifecycle-result size warning was fixed by a source `_Static_assert` and a mutation regression. The terminal re-review disposition is recorded in [05-04-REVIEW.md](05-04-REVIEW.md).

Phase 05 remains **unaccepted**. Phase goal verification and UAT are separate workflow work and were not run during plan execution.
