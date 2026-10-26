---
phase: "05"
slug: "durable-mvs-backup-ram"
status: draft
nyquist_compliant: false
wave_0_complete: false
created: "2026-10-26"
---

# Phase 05 — Validation Strategy

This is a planning contract, not execution evidence. SAVE-01–04 remain pending.
Final planning map: four plans, ten tasks, four serial dependency waves. Every new target is created by its owning slice before verification; none is reported as executed here.

## Test Infrastructure

| Property | Value |
|----------|-------|
| Framework | Existing CTest, pinned Unity, C17 SDK and bounded Python subprocess supervisors |
| Config | `CMakeLists.txt`, `CMakePresets.json`, `tools/verify_sdk.py` |
| Quick run | `cmake --preset sdk-debug && cmake --build --preset sdk-debug && ctest --preset sdk-debug --no-tests=error -R '^sdk_save_' --output-on-failure` |
| Full suite | `python3 tools/verify_sdk.py --suite save` (created by 05-04-01); affected accepted snapshot route remains `python3 tools/verify_sdk.py --suite state` |
| Runtime | Unmeasured for new tests; target focused checks below 30 seconds, measure during execution |

## Sampling Rate

- After each task, run its focused verification command; nonzero exit or zero selected tests is failure.
- After each dependency wave, run the implemented `sdk_save_` group with `--no-tests=error`.
- Before phase verification, run the complete save route and affected existing state/SDK checks, plus independent review of the repair/implementation diff.
- Bound fixture bytes, temporary files, subprocess time/output, emulated work and memory per invocation. No lifetime quotas. Record measured heavy-case cost before CI expansion.

## Per-Task Verification Map

| Task ID | Plan | Wave | Requirement | Threat Ref | Secure Behavior | Test Type | Automated Command | File Exists | Status |
|---------|------|------|-------------|------------|-----------------|-----------|-------------------|-------------|--------|
| 05-01-01 | 05-01 | 1 | SAVE-01..04 | T-05-01..04 | Guest stores, exact save-only commit/import, named causal controls and safe ownership hooks | e2e | `ctest --preset sdk-debug --no-tests=error -R '^sdk_save_process$' --output-on-failure` | No; 05-01-01 creates | unexecuted |
| 05-01-02 | 05-01 | 1 | SAVE-01 | T-05-01, T-05-04 | Immutable original guest, reproducible build-local output and rights/oracle ancestry | e2e | `ctest --preset sdk-debug --no-tests=error -R '^sdk_save_process$' --output-on-failure` | No; 05-01-01 creates | unexecuted |
| 05-01-03 | 05-01 | 1 | SAVE-01..04 | T-05-01..03 | Four contract docs match public declarations, actual envelope, ownership transitions/exclusions and host stage trace; omission/contradiction controls fail named docs assertions | integration | `ctest --preset sdk-debug --no-tests=error -R '^sdk_save_process$' --output-on-failure`; `python3 tests/sdk/test_save_process.py --mode docs --runner build/sdk-debug/sdk_save_process` | Process supervisor/runner created by 05-01-01; docs mode/helper created by this task | unexecuted |
| 05-02-01 | 05-02 | 2 | SAVE-01, SAVE-02 | T-05-05, T-05-07, T-05-08 | Atomic bounds/alias/identity rejection, latest receipts, isolation, exhaustion and stale-clean control | unit/integration | `ctest --preset sdk-debug --no-tests=error -R '^sdk_save_(api|receipts)$' --output-on-failure` | No; 05-02-01 creates | unexecuted |
| 05-02-02 | 05-02 | 2 | SAVE-02, SAVE-03 | T-05-05..08 | Reset/watchdog, restore branches, startup gate, checked candidate/OOM atomicity | integration | `ctest --preset sdk-debug --no-tests=error -R '^sdk_save_lifecycle$' --output-on-failure`; accepted `^sdk_state_(continuation|controls)$` group | Save target new; state targets tracked | unexecuted |
| 05-03-01 | 05-03 | 3 | SAVE-03, SAVE-04 | T-05-09..13 | Stage fault matrix, post-rename uncertainty, bounded reconciliation and no false ACK | integration/e2e | `ctest --preset sdk-debug --no-tests=error -R '^sdk_save_(process|host_faults)$' --output-on-failure` | Host-fault target created by this task | unexecuted |
| 05-03-02 | 05-03 | 3 | SAVE-01..04 | T-05-09..13 | Actual killed writers, authoritative-only recovery and obsolete publication barrier control | e2e | `ctest --preset sdk-debug --no-tests=error -R '^sdk_save_(recovery|host_faults|process)$' --output-on-failure` | Recovery target created by this task | unexecuted |
| 05-04-01 | 05-04 | 4 | SAVE-01..04 | T-05-14, T-05-16 | Exact selected tests, positive assertions, missing/zero/drift/control rejection, API exports and five measured-document mutation controls | unit/integration | `ctest --preset sdk-debug --no-tests=error -R '^sdk_save_registration$' --output-on-failure`; `python3 tests/consumers/test_exports.py` | Registration/save route new; export tests tracked; docs helper from 05-01-03 | unexecuted |
| 05-04-02 | 05-04 | 4 | SAVE-01..04 | T-05-14..16 | Four docs directly checked against current host/stage/support/identity observations and resource ceilings; omitted/contradictory rows or loss limits fail | integration/e2e | `python3 tools/verify_sdk.py --suite save` | Route wired by 05-04-01; check_save_docs from 05-01-03 | unexecuted |
| 05-04-03 | 05-04 | 4 | SAVE-01..04 | T-05-14..16 | Current rights/source ancestry, existing CI parity and independently reviewed implementation | integration/e2e | `python3 tools/verify_sdk.py --suite provenance`; `--suite ci-policy`; `--suite save`; `--suite state` | Existing runner; save route created by 05-04-01 | unexecuted |

Every CTest task command first configures/builds with `cmake --preset sdk-debug && cmake --build --preset sdk-debug`; full commands and immediate observable `<fails_when>` statements are in the PLAN files. `--no-tests=error`, exact selected case sets and positive assertion counts are mandatory. Stage interruption is distinct from assertion failure; negative controls require the intended assertion ID, not a crash/timeout. Native-only CI results outside Darwin explicitly report host qualification unsupported.

## Direct documentation checks

05-01-03 adds `--mode docs` and `check_save_docs(root, observations, require_measured=False)` inside the existing process supervisor. The direct command above follows the explicitly named sdk_save_process CMake target and sdk-debug output path. `SAVE_DOCS` must report positive claim and control counts for `save.docs-api`, `save.docs-envelope`, `save.docs-ownership` and `save.docs-host-order`; required-row omission and value/order contradiction controls report `save.docs-missing`/`save.docs-contradiction` only after their intended assertion detects them. Controls remove an API row, alter a length, reverse a lifecycle ownership effect and move ACK ahead of namespace completion. All four contract documents are checked; no frozen prose/hash golden is used. Missing rows and contradictions include file/row/expected/observed diagnostics, not a generic successful process result.

05-04-01 wires the same helper into --suite save with `require_measured=True`, passing the suite's actual generated results as authority. Its registration regression covers omitted stage, unexecuted-host support, stale identity, understated resource bound and missing loss boundary, each detected at `save.docs-measurements`. 05-04-02 is the first task requiring the final whole suite to pass after final measurements populate the docs; registration/export checks verify task 1 without requiring task 2's unfinished edits to pass. Final suite reports positive docs assertion counts and fails on absent/inconsistent rows, unsupported claims, stale identities or missing loss limitations. Measured elapsed cost is source/config/input-bound history; reruns check declared ceilings rather than exact elapsed equality. Outside Darwin, native-only output stays unsupported for host qualification and cannot silently widen documented support. No new test framework, standalone evidence system or required human check is added.

## Wave 0 Requirements

- [ ] Original rights-audited MVS SRAM guest and causal output oracle, generated media only in build output.
- [ ] Save API/receipt/lifecycle tests and CTest registrations, added with their production slices.
- [ ] Synchronous C reference host, immutable export buffer and deterministic stage/fault seams outside core.
- [ ] Bounded writer/reader process supervisor, stage handshakes and named assertion negative controls.
- [ ] Save suite integration into existing local verification/CI with measured cost.

These are new artifacts, not standalone scaffolding plans; each owning slice must create them before its verification command runs. Reuse current CTest/Unity infrastructure; no framework installation is needed.

## Manual-Only Verifications

None required for SAVE-01–04's machine-observable scope. Hardware accuracy, physical power-loss survival and untested platform/filesystem support are outside these claims. Execution must record the tested OS/filesystem, source/tool/input identities, commit stages and remaining loss windows; syscall acceptance alone does not qualify recovery.

## Validation Sign-Off

- [x] Final plan task IDs, waves, threat references and commands aligned (planning only).
- [ ] Every task has automated verification or an explicit earlier artifact dependency.
- [ ] No three consecutive tasks without automated verification.
- [ ] All missing test targets are created by named owning tasks.
- [ ] No watch-mode flags; bounded time/output/files/emulated work.
- [ ] Measured feedback cost recorded.
- [ ] `nyquist_compliant: true` only after required validation evidence.

**Approval:** Pending execution evidence; planning review does not establish passing runtime behavior.
