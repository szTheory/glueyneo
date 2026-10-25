---
phase: "03"
slug: "distributable-release-qualification"
# status lifecycle: draft (seeded by plan-phase) → validated (set by validate-phase §6)
status: validated
nyquist_compliant: true
wave_0_complete: true
created: "2026-10-06"
---

# Phase 03 — Validation Strategy

> Per-phase validation contract for feedback sampling during execution. IDs and waves match the Phase 03 plans. Missing test files are created first in their named task before the behavior is implemented; hosted receipts now come from the actual public release workflow and anonymous downloads.

---

## Test Infrastructure

| Property | Value |
|----------|-------|
| **Framework** | CTest integrated with CMake; Python standard-library controlled collectors and scanner tests |
| **Config file** | `CMakePresets.json` (schema `2`; CMake floor `3.20`) |
| **Quick run command** | `python3 tests/workflow/test_ci_policy.py` |
| **Full suite command** | `python3 tools/verify_sdk.py` (all phase selectors and verifier suites) |
| **Estimated runtime** | Largest focused suite: 6.507 seconds; five other focused suites completed in a 4.7-second parallel batch. The latest local SDK matrix subset took 2.96 seconds and consolidated local suite took 20.359 seconds; hosted CI run elapsed 108 seconds. |

---

## Sampling Rate

- **After every task commit:** Run the focused new suite for the changed behavior and its existing relevant CTest/package suite.
- **After every plan wave:** Run `python3 tools/verify_sdk.py` plus workflow static validation and changed-path-classifier fixtures.
- **Before `$gsd-verify-work`:** Full local current-revision evidence must be green; all exercised matrix lanes must have positive denominators; downloaded release assets must pass digest, offline rebuild, relocation, and consumer checks.
- **Max feedback latency:** Measure focused and full-suite durations during implementation; preserve an explicit measured budget rather than inventing one.

---

## Per-Task Verification Map

| Task ID | Plan | Wave | Requirement | Threat Ref | Secure Behavior | Test Type | Automated Command | File Exists | Status |
|---------|------|------|-------------|------------|-----------------|-----------|-------------------|-------------|--------|
| 03-01-T1 | 03-01 | 1 | BUILD-03, DEL-03/04 | T-03-01 | Offline source rebuild and relocated real consumer from release bytes | Package integration | `python3 tests/consumers/test_release_consumer.py` | ✅ | ✅ green; actual hosted Windows archive suite11/11; public release3-platform consumers |
| 03-01-T2 | 03-01 | 1 | BUILD-03 | T-03-01 | All three shared formats enforce exact exports | Export integration | `python3 tests/consumers/test_exports.py` | ✅ | ✅ green (12 tests) |
| 03-02-T1 | 03-02 | 1 | DEL-05 | T-03-03/04 | Bounded redacted scan of tree/history/log/archive | Security controls | `python3 tests/workflow/test_public_content.py` | ✅ | ✅ green (17 tests) |
| 03-02-T2 | 03-02 | 1 | DEL-05 | T-03-05 | Inventory and notice gate rejects unapproved bytes | Security controls | `python3 tests/workflow/test_public_content.py` | ✅ | ✅ green (17 tests) |
| 03-03-T1 | 03-03 | 2 | BUILD-04 | T-03-07 | Exact identities/outcomes and positive denominators | Evidence validation | `python3 tests/sdk/test_matrix_evidence.py` | ✅ | ✅ green |
| 03-03-T2 | 03-03 | 2 | DEL-01/02 | T-03-06/08 | Unknown diff runs all; empty/missing lane fails aggregate; PR read-only | Workflow controls | `python3 tests/workflow/test_ci_policy.py` | ✅ | ✅ green |
| 03-04-T1 | 03-04 | 3 | DEL-03 | T-03-09 | Wrong/incomplete draft and retry cannot publish | State-machine integration | `python3 tests/workflow/test_release_recovery.py` | ✅ | ✅ green; current release-recovery discovery49/49 |
| 03-04-T2 | 03-04 | 3 | DEL-04 | T-03-10/11 | Downloaded digests and real consumer precede publish | Package integration | `python3 tests/consumers/test_release_consumer.py` | ✅ | ✅ green; all3 actual hosted download/offline/relocated consumers |
| 03-05-T1 | 03-05 | 4 | DEL-02 | T-03-12/14 | Stale SHA/review and unsupported claim fail | Workflow controls | `python3 tests/workflow/test_ci_policy.py` | ✅ | ✅ green |
| 03-05-T2 | 03-05 | 4 | DEL-02/03/04/05 | T-03-13 | Configured fork safeguards; protected merge/App/recovery/release receipts (live fork deferred perD50) | Hosted integration | Release40222108594; CI40222108429; retries40220803583 and40222563029 | ✅ receipt documented | ✅ green; public release and anonymous-byte receipts retained |

### Current audit evidence (2026-10-07)

Focused suites were rerun at working-tree source revision `2c1b40bc27980da6d3d29fd3ef42436ce8e6b8e1`: release consumer 5/5, exports 12/12, public-content 17/17, matrix-evidence controls passed, CI-policy controls passed, and release-recovery 10/10. These checks cover local behavior; they do not replace hosted release events.

The working-tree public-content scan passed with no findings: 99 source files / 2,173,339 bytes, 1,168 reachable history objects / 30,489,834 bytes, and 21 affirmative rights-inventory entries. This is detector-negative-only; no release archives or CI logs were supplied.

The current PR-head CI run [37618668537](https://github.com/szTheory/glueyneo/actions/runs/37618668537) passed at exact SHA `2c1b40bc27980da6d3d29fd3ef42436ce8e6b8e1`: six matrix lanes, public-content, and `ci-policy`. GitHub timestamps record 108 seconds run elapsed and 2.72 summed job-wall minutes; no billing estimate is inferred.

The post-review local SDK matrix subset passed at source revision `2c1b40bc27980da6d3d29fd3ef42436ce8e6b8e1` with documentation/planning edits in the working tree and relevant-source digest `7dbfb63af99aaa240e3c4dfed75731b296c77652fd2c9f3b973ff92afa272fef`: 36 cases, 1,440 assertions, and nine lane executions in 2.960 seconds. Identity was AppleClang 21.0.0.21000101, macOS arm64 (`Darwin-26`), CMake 4.4.3, Ninja 1.13.2, Debug/NONE; this local run does not extend hosted or platform-range claims.

The consolidated `python3 tools/verify_sdk.py` run also passed at source revision `2c1b40bc27980da6d3d29fd3ef42436ce8e6b8e1` and the same relevant-source digest. It recorded 73 lane executions, 1,154,997 assertions, and 20.359 seconds, including ASan/UBSan 8/8 and TSan 2/2. The refreshed `evidence/sdk/verification.json` has SHA-256 `a36b2885cd506c1692def371bb930f0f48485ba2d4dcb1d4435948c66625e9cf`. One libFuzzer dimension remains unsupported and four dimensions remain unknown as recorded in the receipt; this local SDK result does not qualify hosted release behavior.

After correcting `docs/testing.md`, `python3 tests/workflow/test_public_content.py` passed 17/17 and the bounded scan passed with no findings (99 source files / 2,174,290 bytes; 1,168 available history objects / 30,489,834 bytes; 21 rights-inventory items). `python3 tests/workflow/test_ci_policy.py` also passed its conservative-classification and aggregate controls.

The configured regression command `ctest --preset owned-debug --output-on-failure` completed with 12/13 passing. The sole failure was the previously recorded frozen Phase 01 `owned_cpu_inventory_check`: its source manifest and hashes are stale for later CMake, preset, and experiment-source changes. Phase 02 records this limitation in `02-VERIFICATION.md`; the baseline was preserved, and this result is not reported as a passing regression gate.

---

## Test-first task prerequisites

The summaries record explicit RED/GREEN evidence for Plans 03-01 and 03-02, and a TDD red-phase failure followed by passing recovery tests for 03-04. Plan 03-03 and Plan 03-05 summaries record passing controls but do not preserve a per-task RED receipt; this audit does not infer one from a green result.

- [x] 03-01-T1/T2 release-consumer and export controls have recorded RED/GREEN evidence.
- [x] 03-02-T1/T2 scanner canaries and rights controls have recorded RED/GREEN evidence.
- [ ] 03-03-T1/T2 matrix and classifier RED receipts are not recorded in the summaries.
- [ ] 03-04-T1/T2 recovery and downloaded-byte controls have passing results; only the recovery suite's RED phase is explicitly recorded.
- [ ] 03-05-T1 current-SHA policy RED receipt is not recorded; 03-05-T2 requires external hosted evidence.

These are evidence-record gaps, not observed test failures. TDD mode was disabled for phase-level enforcement.

---

## Manual-Only Verifications

None required for the active Phase03 acceptance contract. PROJECT-D-50 defers the first live fork event as unverified; it is not a second-account or UAT prerequisite. All active7 requirements have objective automated evidence. Do not reopen accepted checks for optional play, historical RED receipts or administrative status updates.

## Current audit evidence (2026-10-25)

At released public source `fdc241e0f554d61c7a270cad141fd51c2aa2b334`, CI40222108429 passes7 evidence lanes and1,159,842 total checks (1,159,040 matrix assertions plus802 content-input checks), including lifecycle, boundary, isolation, installed C/C++ consumers, fuzz and sanitizer evidence. Release40222108594 passes3 fresh SDK builds and3 actual downloaded offline/relocated static/shared consumers before publication. All5 anonymous published downloads match the separately retained trusted manifest. Fresh local macOS rebuild/consumers pass; full selected public history and4 archives scan with0 findings/77 rights rows. Native partial-state recovery, completed-stage and consumer-only reruns pass; the published no-op40222563029 passes. Current exact-source release recovery tests were rerun49/49 in7.540s. Exact identities/digests and all failures are in `03-DELIVERY-RECEIPT.json` and `03-PUBLISHED-*.json`.

The earlier manual-only hosted row is resolved by these live automated receipts. Historical2026-10-07 observations below and in `03-VALIDATION-2026-10-07.md` remain dated evidence. Missing historical RED receipts are not fabricated; TDD mode is disabled and they do not represent missing automated behavioral coverage. No implementation gap or missing test was found during this audit, so the validate-phase no-gap path requires no auditor or new tests.

---

## Validation Sign-Off

- [x] All plan tasks have `<automated>` verify steps or documented external evidence dependencies.
- [x] Sampling continuity: no 3 consecutive tasks without automated verify.
- [ ] Per-task RED receipts are incomplete for 03-03 and 03-05 and partial for 03-04; no missing automated tests were found.
- [x] No watch-mode flags.
- [x] Focused feedback latency and consolidated local-suite duration measured.
- [x] Task IDs, plan assignments, waves, and threat references reconciled to final plans.
- [x] `nyquist_compliant: true`: all active requirements have passing automated controls and live delivery evidence. Historical RED chronology remains incomplete, with TDD enforcement disabled.

**Approval:** validated2026-10-25 — all active requirements covered; no required manual UAT. Historical RED chronology is retained without inventing evidence.

## Validation Audit 2026-10-07

| Metric | Count |
|---|---|
| Gaps found | 1 |
| Resolved | 0 |
| Escalated | 1 |

## Validation Audit 2026-10-25

| Metric | Count |
|---|---|
| Gaps found | 0 |
| Resolved | 1 |
| Escalated | 0 |

## Current regression disposition

`03-REGRESSION-RECEIPT.json` records a fresh released-source diagnostic matrix pass (43cases/1,440assertions/10lanes). The configured root CTest also ran:75/79 initially passed in209.14s; the README phrase regression and stale archived-workstream/security-row bookkeeping were repaired and all3 focused checks pass. The sole remaining frozen Phase01 source-manifest mismatch is the already-disclosed pre-admission historical baseline, not a runtime regression or current SDK oracle; it remains preserved and is not claimed green. No accepted hardware/FPG UAT or frozen source qualification is reopened. Exact released-source CI and real downloaded consumers are the current delivery acceptance evidence.

## Validation Audit 2026-10-25

| Metric | Count |
|---|---|
| Gaps found | 0 |
| Resolved | 0 |
| Escalated | 0 |

## Automated UAT repair evidence (2026-10-25)

The existing requirement-to-task map remains covered. Repair source `70820d656b1b052ad8b4175449cd0de7e3c42575` passes release-consumer14/14, bounded content controls21/21, both CI-policy groups, recovery49/49, exports12/12, App-scope6/6, focused native SDK8/8 and actionlint. Real and modeled no-privilege symlink checks each pass3/3 without skips. See `03-UAT-AUTOMATION.json` for exact bytes, measured durations and preserved failures. The existing public-content local/CI selector now runs its controlled scanner regressions before the actual bounded scan; no new CI lane. The broader private local-source/history smoke is an expected rejection, not a release qualification. The published SDK identity and three-platform evidence remain unchanged.
