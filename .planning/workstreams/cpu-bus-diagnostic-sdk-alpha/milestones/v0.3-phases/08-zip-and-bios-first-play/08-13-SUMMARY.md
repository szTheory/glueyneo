---
phase: 08-zip-and-bios-first-play
plan: "13"
subsystem: testing
tags: [phase08-registration, test-evidence, rights-inventory, frontend, release-consumer]

# Dependency graph
requires:
  - phase: 08-09
    provides: Production ZIP recovery CLI/lifecycle cases and exact source symbols.
  - phase: 08-10
    provides: Recovery observation and configuration-identity regression cases.
  - phase: 08-11
    provides: Five isolated prohibition targets and semantic tests.
  - phase: 08-12
    provides: Existing isolated enforcement projections and fail-first evidence.
provides:
  - Exact recurring registration for recovery, prohibition, and Node semantic tests.
  - Current byte-bound rights and public-content source classification for Phase 08 gap sources.
  - Checked non-GUI handoff with full-suite failures preserved and actual/publication holds unchanged.
affects: [phase-08-verification, frontend-consumer, release-consumer]

# Actuals (#2632), measured from the realized task diff on the chars/4 scale.
actuals:
  tokens: 11459
  tasks: 2
  commits: 17
commits: 17
plan_head_before: e585c9a75174f893d67fbf784ce9728a3247090b
plan_head_after: 2a8d9b747b090bfea3001bae46031797eefd9dd6

# Tech tracking
tech-stack:
  added: []
  patterns:
    - Existing recurring collectors require exact named methods, positive counts and assertion denominators with no skips.
    - Current public-source records bind exact bytes and rights without changing immutable historical qualification rows.

key-files:
  created:
    - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-13-REVIEW.md
    - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/deferred-items.md
  modified:
    - tools/verify_sdk.py
    - tools/public_content.py
    - tests/workflow/test_phase08_prohibitions.py
    - tests/libretro/test_frontend_registration.py
    - tests/libretro/test_retroarch_smoke.py
    - tests/fixture/rights-manifest.json
    - docs/rights-inventory.md

key-decisions:
  - Require each new and retained recovery/Node case by exact test identity, with its own positive denominator and no-skips evidence.
  - Refresh only current-source byte and rights identities; retain historical qualification records and provenance unchanged.
  - Keep implementation-repaired status separate from GUIHOLD actual ZIP acceptance, all six Pending requirements, and unpublished delivery.

requirements-covered: [LOAD-01, LOAD-03, LOAD-04, PLAY-01, DEL-07, DOC-04]
requirements-completed: []

coverage:
  - id: D1
    description: Existing frontend/release consumers enforce every registered recovery and prohibition test identity.
    verification:
      - kind: unit
        ref: "tests/workflow/test_phase08_prohibitions.py#Phase08GapRegistrationTests"
        status: pass
      - kind: integration
        ref: "tools.verify_sdk.run_frontend_workflow_controls; 61 cases, 1,243 assertions, zero skips"
        status: pass
    human_judgment: false
  - id: D2
    description: Current rights and public-content inventories cover the final Phase 08 gap source bytes.
    verification:
      - kind: unit
        ref: "tests/workflow/test_phase08_prohibitions.py#test_current_rights_cover_gap_source_files and #test_missing_or_stale_gap_fingerprint_refused"
        status: pass
      - kind: integration
        ref: "python3 tools/verify_playable.py --check-docs; python3 tests/workflow/test_public_content.py"
        status: pass
    human_judgment: false

duration: 1h05m+
completed: 2026-10-31
status: complete
---

# Phase 08 Plan 13: ZIP and BIOS First Play Summary

**Exact recovery, prohibition and rights evidence is now registered in existing consumers, with full-suite failures and held acceptance kept explicit.**

## Performance

- **Duration:** At least 1h05m, measured from the first retained TDD evidence through final metadata commit; executor startup time was not retained.
- **Started:** 2026-10-31T16:34:00Z (earliest retained TDD evidence)
- **Completed:** 2026-10-31T17:39:00Z
- **Tasks:** 2
- **Task implementation files modified:** 7
- **Task commits:** 17, measured from the persisted plan ledger.

## Accomplishments

- Registered exact recovery, interruption, prohibition and five Node semantic test identities in the existing frontend/release-consumer collectors. The collectors reject missing, duplicate, skipped, zero-denominator and unrelated substitute results.
- Added regression controls for exact registration, missing/duplicate/skipped output, current rights coverage, stale or omitted fingerprints, and normalized Node command labels.
- Refreshed the actual current-source rights and public-content inventories for the final gap source bytes and original synthetic fixture subjects. No exemption or invented ancestry was added; historical qualification rows remain intact.
- Completed deep independent review with zero remaining findings.
- Preserved implementation-repaired status separately from actual ZIP acceptance held under GUIHOLD and publication/anonymous-download proof pending.

## Verification

- TDD began with the two named `Phase08GapRegistrationTests` RED cases. The validated RED receipts show failures against missing recovery identities; `gsd_run check tdd-red-evidence` accepted the evidence. Both exact cases passed after registration changes.
- The two current-rights regressions passed (2/2, no skips). `python3 tools/verify_playable.py --check-docs` passed. `python3 tests/workflow/test_public_content.py` passed all 31 tests (31/31, no skips).
- All five prohibition enforcement projections passed with their own located target, one named clean test and fail-first violation evidence.
- The direct registered workflow-control stage passed all 61 exact cases with 1,243 assertions and zero skips: full modules `test_build_identity.py` (11 tests), `test_phase08_completion.py` (17), and `test_phase08_prohibitions.py` (13); the two selected recovery modules (7 and 8 named cases); and five isolated Node semantic cases.
- The frontend CTest boundary passed 15/15 tests in 269.42 seconds; registration controls reported 23 tests and 314 assertions. The full `python3 tools/verify_sdk.py --suite frontend` command was run twice sequentially and failed both times in the unchanged `InterruptedBuildIdentityTests.test_interrupted_install_refuses_mixed_identity` test: the expected mismatch assertion did not raise. The standalone full module passed 11/11, and the direct complete registered workflow-control stage passed 11/11 for that module. Both full-suite failures are retained in the ignored verification logs and recorded in [deferred-items.md](./deferred-items.md); no green full frontend-suite claim is made.
- `python3 tools/verify_sdk.py --suite release-consumer` passed 37 cases and 37 assertions in 78.00 seconds, including all three required interrupted staging tests.
- Independent review: [08-13-REVIEW.md](./08-13-REVIEW.md), deep review, clean, zero findings.

## Task Commits

The plan ledger measures 17 task commits. Each was committed atomically:

1. `fbb55494` — add failing exact gap-registration controls.
2. `a0a30f00` — register and enforce Phase 08 gap suites.
3. `d4a746ce` — refresh Phase 08 source fingerprints.
4. `60563d1e` — bind current Phase 08 rights inventory.
5. `fd75d513` — repair current source identity bindings.
6. `7da66c1f` — bind repaired fixture source manifest.
7. `943cc559` — bind the current smoke-helper disposition.
8. `4ec505e4` — bind the updated content scanner.
9. `9de4dd24` — bind the current scanner manifest.
10. `2db5ab0a` — make recovery and Node evidence portable.
11. `8f9f2bfe` — bind the repaired frontend suite.
12. `27169c3c` — bind repaired frontend sources.
13. `2b11dce0` — rebind nested SDK source identity.
14. `5d29f5fa` — bind the nested source refresh.
15. `5a1280e6` — register the current completion gap case.
16. `7961f30c` — bind the completed verifier inventory.
17. `2a8d9b74` — finish the exact source inventory.

## Files Created/Modified

- `tools/verify_sdk.py` — exact recovery/Node selectors, counts, no-skip validation, and portable Node report labels.
- `tools/public_content.py` — first-party source and fixture classification with the current smoke-helper digest.
- `tests/workflow/test_phase08_prohibitions.py` — named registration and rights regressions.
- `tests/libretro/test_frontend_registration.py` — complete recurring registration expectations.
- `tests/libretro/test_retroarch_smoke.py` — repository-root import and robust fake stderr descriptor handling for CTest-discovered recovery cases.
- `tests/fixture/rights-manifest.json` and `docs/rights-inventory.md` — final current bytes, rights and source inventory.
- `08-13-REVIEW.md` — independent review result; `deferred-items.md` — preserved out-of-scope full-suite failure.

## Decisions Made

- Exact intended test identities and their positive denominators are the recurring evidence contract; class discovery or a green subset cannot replace them.
- Current source fingerprints were refreshed only where current bytes had changed. No historical claim, qualification baseline, or source ancestry was rewritten.
- Non-GUI regression evidence does not promote actual GUI acceptance, any Phase 08 requirement, or a release/publication claim.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 3 - Blocking] Expanded the existing frontend-registration expectations for new registered collectors.**
- **Found during:** Task 08-13-01.
- **Issue:** The registered module owner enforced only its earlier expected methods after new recovery and completion cases were added.
- **Fix:** Added the exact methods to the full registration inventory and retained full-module totals.
- **Files modified:** `tests/libretro/test_frontend_registration.py`, `tools/verify_sdk.py`.
- **Verification:** Exact registration cases, full frontend registration controls, and direct workflow controls passed.
- **Commits:** `a0a30f00`, `5a1280e6`.

**2. [Rule 1 - Bug] Corrected current public-content dispositions and identities for changed current-source bytes.**
- **Found during:** Task 08-13-02.
- **Issue:** Existing current-source rows for a smoke helper, source inventory, and nested SDK inputs did not match the current exact bytes.
- **Fix:** Refreshed only current fingerprints and the precise existing path disposition; left historical evidence unchanged.
- **Files modified:** `tools/public_content.py`, `tools/verify_sdk.py`, `tests/fixture/rights-manifest.json`, `docs/rights-inventory.md`.
- **Verification:** Current rights regressions, docs gate and public-content tests passed.
- **Commits:** `943cc559`, `4ec505e4`, `9de4dd24`, `fd75d513`, `7da66c1f`, `2b11dce0`, `5d29f5fa`, `7961f30c`, `2a8d9b74`.

**3. [Rule 3 - Blocking] Repaired the CTest-discovered recovery test harness and portable report label.**
- **Found during:** Task 08-13-01 verification and independent review.
- **Issue:** CTest discovery lacked the repository root on Python’s import path; one fake child wrote through a file object as if it were an integer descriptor; and a Node report exposed a machine-local executable path.
- **Fix:** Added the repository root for test imports, accepted either integer/file descriptors in the fake, and normalized the report label while still invoking the resolved Node executable.
- **Files modified:** `tests/libretro/test_retroarch_smoke.py`, `tools/verify_sdk.py`, `tests/workflow/test_phase08_prohibitions.py`.
- **Verification:** Frontend CTest passed 15/15, direct workflow controls passed, and independent review confirmed the report fix.
- **Commits:** `2db5ab0a`, `8f9f2bfe`, `27169c3c`.

**Total deviations:** 3 auto-fixed in-scope issues; no architecture or dependency changes.
**Impact on plan:** Exact registered evidence and current-source provenance are complete. A pre-existing intermittent full frontend-suite failure is retained separately and is not described as a pass.

## Deferred Issues

- The two full frontend-suite attempts failed in the unchanged build-identity interruption test despite its standalone and direct registered-module runs passing. The exact failure and its evidence are in [deferred-items.md](./deferred-items.md). No source change was made outside this plan’s scope.
- The existing Plan 08-01 vendored-YMFM warning entry in `deferred-items.md` remains preserved and unchanged.

## User Setup Required

None. No GUI, input, focus, release dispatch, push or publication action was performed.

## Phase Status and Handoff

Plan 08-13’s non-GUI registration and rights work is complete. Phase 08 itself remains incomplete: GUIHOLD is active, actual 08-06-02 scene/sound/notification/retry/sentinel/memory acceptance remains unknown, and all six allocated requirements remain Pending. Publication and anonymous-download proof remain separately pending. The original [08-VERIFICATION.md](./08-VERIFICATION.md) `gaps_found` verdict is unchanged; its remaining acceptance claims must not be promoted by this plan.

The next named GSD command is `$gsd-verify-work 08 --ws cpu-bus-diagnostic-sdk-alpha`. It is a separate phase acceptance step; GUIHOLD remains in force, and actual frontend claims cannot pass without explicit resume and the existing 08-06-02 evidence. No verification, GUI action or later phase was started here. The user acts next at that named workflow boundary.

The GSD `state.advance-plan` handler declined to advance because the held 08-06 plan has no complete summary. This is expected: the active state remains at Plan 13 of 13 with 12 of 13 plans complete, the stopped-at field records 08-13, and the phase stays in progress.

## Self-Check: PASSED

The summary, independent review and phase deferred-items file exist. All 17 task commit hashes are ancestors of the current plan head, and the persisted ledger measures 17 commits from `e585c9a75174f893d67fbf784ce9728a3247090b` through `2a8d9b747b090bfea3001bae46031797eefd9dd6`. The initial `08-VERIFICATION.md` still reads `gaps_found` and is byte-unchanged by this plan. The six allocated requirements remain Pending; execute-mode Phase 08 reconcile/check passed with `requirements-completed: []`. `git diff --check` found no whitespace errors. The full frontend-suite failures remain explicitly recorded rather than reported as green.

---
*Phase: 08-zip-and-bios-first-play*
*Completed: 2026-10-31*
