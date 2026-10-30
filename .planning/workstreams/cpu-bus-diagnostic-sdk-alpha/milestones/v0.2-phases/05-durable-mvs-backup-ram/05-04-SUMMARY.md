---
phase: 05-durable-mvs-backup-ram
plan: "04"
subsystem: testing
tags: [C17, CTest, save, provenance, Darwin]
requires:
  - phase: 05-durable-mvs-backup-ram
    provides: Ordered MVS save host, native receipts, checked lifecycle, and process-recovery evidence from 05-03
provides:
  - Fail-closed recurring save verification with exact named cases and positive assertion counts
  - Shared exact contract validation for portable and measured routes across all four save documents
  - Source-bound rights, measured host support, CI parity, and independent review evidence
affects: [05-durable-mvs-backup-ram verification, 06 RetroArch save-policy work]
actuals:
  tokens: 54856
  tasks: 3
  commits: 24
plan_head_before: e5cdb21a298a3f29cf2038358c2e6a6ea132b960
plan_head_after: 7ab1d59e6d1117435098a3c61a6f56b5c23f6e32
tech-stack:
  added: []
  patterns:
    - Shared exact-value/table inventory used by portable and measured verification
    - Save evidence bound to current and immutable source identities
key-files:
  created:
    - tests/sdk/test_save_registration.py
    - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/05-durable-mvs-backup-ram/05-04-REVIEW.md
  modified:
    - tools/verify_sdk.py
    - tests/sdk/test_save_process.py
    - src/instance.c
    - tests/fixture/rights-manifest.json
    - docs/native-save.md
    - docs/native-state.md
    - docs/state-inventory.md
    - docs/ownership-and-errors.md
    - docs/testing.md
    - .github/workflows/ci.yml
    - tests/workflow/test_ci_policy.py
key-decisions:
  - "Portable and Darwin save-document routes share one exact row/cell inventory; measured observations add host evidence without weakening portable checks."
  - "The lifecycle-result record remains an 8-byte ABI v1 type enforced by a compile-time size assertion and checked by the documentation validator."
  - "Phase 05 execution evidence does not accept SAVE-01 through SAVE-04; phase verification remains a separate workflow step."
patterns-established:
  - "Machine-observable save claims map to exact source-bound tables and named mutation controls."
  - "Unsupported host filesystems and physical power-loss behavior remain explicitly unqualified."
requirements-completed: [SAVE-01, SAVE-02, SAVE-03, SAVE-04]
coverage:
  - id: D1
    description: "The focused save route rejects missing, extra, duplicate, zero-assertion, stale-identity, and failed-control evidence."
    requirement: SAVE-01
    verification:
      - kind: integration
        ref: "python3 tools/verify_sdk.py --suite save"
        status: pass
      - kind: unit
        ref: "python3 tests/sdk/test_save_registration.py"
        status: pass
    human_judgment: false
  - id: D2
    description: "Receipt ownership and lifecycle documentation are exact across the native-save, native-state, state-inventory, and ownership/error contracts."
    requirement: SAVE-02
    verification:
      - kind: unit
        ref: "python3 tests/sdk/test_save_registration.py"
        status: pass
      - kind: integration
        ref: "python3 tools/verify_sdk.py --suite save"
        status: pass
    human_judgment: false
  - id: D3
    description: "The measured host protocol identifies tested commit stages, interruption cases, unsupported hosts, and remaining loss boundaries."
    requirement: SAVE-04
    verification:
      - kind: e2e
        ref: "python3 tools/verify_sdk.py --suite save"
        status: pass
      - kind: integration
        ref: "python3 tools/verify_sdk.py --suite provenance"
        status: pass
    human_judgment: false
  - id: D4
    description: "The documented save suite, source identity, rights inventory, and existing CI invocation agree with the final measured receipt."
    requirement: SAVE-03
    verification:
      - kind: integration
        ref: "python3 tools/verify_sdk.py --suite ci-policy"
        status: pass
      - kind: integration
        ref: "python3 tools/verify_sdk.py --suite state"
        status: pass
    human_judgment: false
duration: 140min
completed: 2026-10-26
status: complete
metrics:
  files: 24
---

# Phase 05 Plan 04: Recurring save verification and measured contract Summary

**A source-bound save verification route now checks exact native cases, all four durable-save contracts, rights provenance, and the measured Darwin process protocol.**

## Performance

- **Duration:** 140 minutes from the first recorded task commit
- **Started:** 2026-10-26T21:39:27-04:00 (first task commit; setup preceded this record)
- **Completed:** 2026-10-26T23:59:21-04:00
- **Tasks:** 3/3
- **Files modified:** 24 plan-scoped diff paths, including the independent review record

## Accomplishments

- Added the recurring `--suite save` route with exact required case inventories, positive per-case assertion counts, source/rights identity checks, and explicit unsupported-host outcomes. The existing aggregate and bounded Linux CI lane invoke it.
- Consolidated portable and Darwin documentation checks into one exact-value/table inventory. All four contract documents and 13 table families are checked; registration tests exercise 52 missing, duplicate, extra, and appended-contradiction mutations.
- Bound the final 20-source save closure and measured Darwin/APFS result to identity `ce644f7208a34527d22075858b31b0f13a8b5f64187225de7c5a8be5c1458ccd`; the rights-manifest SHA-256 is `9bd001e9c55035bebe95eeb7e9a8684681d35e34fff717ee80699ae456b484d1`.
- Completed an independent review of the full Phase 05 implementation and repair diff. The terminal report is clean with zero critical, warning, or informational findings.

## Task Commits

Each task and its review-driven repairs were committed atomically. All 24 plan commits, measured from the plan ledger, are grouped below by task responsibility:

1. **Task 1: Make omissions and zero-selected save verification fail closed** — `81e8f701`, `18a57d7e`, `d47403f9`, `f17251b1`, `6b2d238e`, `a6ad1ecd`, `89ce737f`, `5a781f78`, `a73a9f54`.
2. **Task 2: Bind the public contract to measured native and host outcomes** — `c808384f`, `2563f12a`, `0cf2e365`, `ef1edcc6`, `966fc4ad`, `dbc85a6a`, `ec1a9ccd`, `4350d541`, `a1661c18`, `29729478`, `1eb0f368`.
3. **Task 3: Refresh rights, recurring commands and independent review evidence** — `f8108fa9`, `3ea522f1`, `25a24231`, `7ab1d59e`.

**Plan metadata:** written after all 24 task commits; final metadata commit is recorded by the executor.

## Files Created/Modified

- `tools/verify_sdk.py` — registered the fail-closed save verification route and portable exact-contract checks.
- `tests/sdk/test_save_registration.py`, `tests/sdk/test_save_process.py` — tested exact case/document inventories, 52 table-family mutations, measurement claims, and lifecycle ABI-source binding.
- `src/instance.c` — added the fixed 8-byte lifecycle-result ABI assertion.
- `tests/fixture/rights-manifest.json`, `tests/fixture/ORACLE.md` — bound current fixture/assertion sources and documented oracle ancestry.
- `docs/native-save.md`, `docs/native-state.md`, `docs/state-inventory.md`, `docs/ownership-and-errors.md`, `docs/testing.md` — aligned current semantics, measured host scope, loss limits, and repeatable commands.
- `.github/workflows/ci.yml`, `tests/workflow/test_ci_policy.py` — added and verified save-suite parity in the existing CI lane.
- `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/05-durable-mvs-backup-ram/05-04-REVIEW.md` — recorded complete independent review and repair disposition.

## TDD Gate Compliance

- **RED artifact:** `build/sdk-debug/05-04-01-red.json`; `gsd_run check tdd-red-evidence ...` returned `RED_EVIDENCE_OK`.
- **Expected failure:** `test_save_suite_exposes_fail_closed_case_and_measurement_contract` failed because the four save-suite symbols were absent. Semantic inspection confirmed the test was collected and reached its intended assertion; no import, collection, fixture, or syntax failure occurred.
- **GREEN:** `18a57d7e` implemented the route. The final registration harness passes 13/13 tests with 168 assertion calls.
- **Review regression:** the additional lifecycle-size test failed when the source assertion was removed and passes with the `_Static_assert` present (`29729478` RED test; `1eb0f368` fix).

## Verification

- `cmake --build --preset sdk-debug` — passed after the lifecycle ABI assertion was added.
- `python3 tests/sdk/test_save_registration.py` — 13/13 tests, 168 assertion calls; includes all 52 exact-table mutation controls and the lifecycle ABI-source regression.
- `ctest --preset sdk-debug --no-tests=error -R '^sdk_save_registration$' --output-on-failure` — 1/1 CTest passed.
- `python3 tests/consumers/test_exports.py` — 14/14 tests passed.
- `python3 tools/verify_sdk.py --suite save` — 7/7 named CTests, 2,182 assertions, 881 direct documentation assertions; the observation replay passed 19/19 with 1,308 Python assertion calls. Measured critical path: 235.110 seconds.
- `python3 tools/verify_sdk.py --suite provenance` — 4/4 cases and 143 assertions, including 139 rights checks.
- `python3 tools/verify_sdk.py --suite ci-policy` — 2/2 policy and matrix-evidence tests passed after refreshing the receipt values.
- `python3 tools/verify_sdk.py --suite state` — 13/13 CTests, 2,580 assertions, 54.896 seconds.
- `git diff --check` — passed.
- **Measured host:** macOS 26.6.2 / Darwin 25.6.0 / APFS, AppleClang 21.0.0.21000101, Debug, SDK sanitizer NONE. Evidence covers 18 syscall-fault cases and 20 process-interruption cases. Other host commit protocols and physical power-loss behavior remain unqualified.
- **Independent review:** `05-04-REVIEW.md`, reviewed through `7ab1d59e6d1117435098a3c61a6f56b5c23f6e32`; 31 files inspected, zero findings. No tests were run by the reviewer.
- **Sanitizers:** earlier successful evidence after `3ea522f1` records ASan+UBSan 13/13 and TSan 3/3. The runtime implementation and sanitizer-relevant build inputs were unchanged by the later compile-time-only lifecycle size assertion. A redundant sanitizer rerun was interrupted before producing a result and is not counted.

## Decisions Made

- Both portable and measured routes use the same exact contract inventory; measured host observations are additive and cannot turn an unsupported portable-host protocol into a qualification.
- Public record v1 sizes are checked against implementation-level fixed ABI assertions, including the lifecycle result.
- The measured persistence claim remains local Darwin/APFS process-interruption evidence; it does not claim physical power-loss survival or untested platform support.

## Deviations from Plan

### Corrective structural change

Repeated independent review showed that substring-only checks in three supporting documents left WR-02 open. Following the methodology-driven hypothesis change, the checker now derives exact expected rows/cells once and applies that shared inventory to both portable and measured routes. The expanded contract covers 13 table families with 52 missing/duplicate/extra/contradiction mutations; measured comparisons remain additive. The complete repair and clean final disposition are documented in the review report.

### Auto-fixed review issue

**1. [Rule 2 - Missing fixed-ABI guard] Bound lifecycle-result record size to source.**
- **Found during:** Task 3 independent review
- **Issue:** The portable checker assumed an 8-byte record without proving the implementation retained the fixed v1 size.
- **Fix:** Added a compile-time `sizeof` assertion, made the shared checker parse it, and added a regression that removes the assertion and expects rejection.
- **Files modified:** `src/instance.c`, `tests/sdk/test_save_process.py`, `tests/sdk/test_save_registration.py`
- **Verification:** Debug build and `python3 tests/sdk/test_save_registration.py` passed.
- **Commits:** `29729478` (RED test), `1eb0f368` (fix).

**Total deviations:** One structural checker correction and one Rule 2 review fix. No scope expansion beyond save evidence, validation, and documentation.

## Issues Encountered

- The first final CI-policy run rejected stale receipt constants (2,102 assertions / 185 docs checks / 209.435 seconds). The docs and policy fixture were updated to the current measured receipt; the rerun passed 2/2. The failed result is preserved and was not relabeled.
- A redundant sanitizer rerun was interrupted before it emitted a receipt; it is excluded from verification counts. Earlier sanitizer evidence applies to unchanged runtime code, while the new source assertion is compile-time only.
- No new stubs were introduced. The phase summaries retain prior failed aggregate runs and their targeted repairs; this plan does not claim a fresh full-phase suite or phase acceptance.

## User Setup Required

None — no external service or user configuration is required.

## Next Phase Readiness

All four Phase 05 plans are execution-complete. Phase 05 remains **unaccepted**, and SAVE-01 through SAVE-04 remain pending the separate phase-goal verification step. No whole-phase verification, UAT, Phase 06 work, or shipping was started here. After the user continues, the next command is `$gsd-verify-work 05 --ws cpu-bus-diagnostic-sdk-alpha`.

---
*Phase: 05-durable-mvs-backup-ram*
*Completed: 2026-10-26*

## Self-Check: PASSED

- Summary, independent review, and phase validation files exist.
- All 24 listed plan commits are ancestors of HEAD; the measured ledger count is 24.
