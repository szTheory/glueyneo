---
phase: 08-zip-and-bios-first-play
plan: "14"
subsystem: testing
tags: [install-regression, phase08-gap, completion-bookkeeping, rights-inventory]

# Dependency graph
requires:
  - phase: 08-13
    provides: Registered Phase 08 gap tests and current-source rights controls.
provides:
  - Interrupted-install regression proves the new core identity at CMake's install barrier before retaining the exact info mismatch assertion.
  - Coverage-only Phase 08 completion bookkeeping accepts plans 08-14 and 08-15 while keeping all six requirements Pending.
  - Current byte, digest, and source-revision records for changed Phase 08 gap sources.
affects: [phase-08-verification, frontend-consumer, release-consumer]

# Actuals (#2632), measured from the realized task diff on the chars/4 scale.
actuals:
  tokens: 4558
  tasks: 3
  commits: 4
commits: 4
plan_head_before: 7b00d10a3f784359c8f66831c425ceba3a698115
plan_head_after: 08691fea3d18218dca810b8f5a0449eb5c680261

# Tech tracking
tech-stack:
  added: []
  patterns:
    - Interrupted CMake install tests assert both a real new-library identity and the exact mixed-generation consumer failure.
    - Coverage-only gap plans reconcile with empty requirement and coverage arrays.

key-files:
  created: []
  modified:
    - tests/workflow/test_build_identity.py
    - tools/workflow/phase08_completion.py
    - tests/workflow/test_phase08_completion.py
    - tools/verify_sdk.py
    - tests/workflow/test_phase08_prohibitions.py
    - tests/fixture/rights-manifest.json
    - docs/rights-inventory.md

key-decisions:
  - Revalidated existing task commits and resumed at the remaining provenance task; did not duplicate the already-committed implementation.
  - Updated only the parent rights-inventory row required by the existing repository-inventory control after refreshing the nested manifest.
  - Kept plan coverage empty and all six Phase 08 requirements Pending.

requirements-covered: []
requirements-completed: []

coverage: []

duration: 5m+
started: 2026-10-31T19:42:05Z
completed: 2026-10-31
status: complete
---

# Phase 08 Plan 14: Interrupted Install and Coverage-Only Bookkeeping

**The install-interruption regression now proves the new runtime identity before rejecting a mixed core/info pair, with current rights records and coverage-only bookkeeping.**

## Performance

- **Duration:** About 5 minutes from the earliest retained task commit through focused closeout; executor startup time is unknown.
- **Started:** 2026-10-31T19:42:05Z (first plan task commit)
- **Completed:** 2026-10-31
- **Tasks:** 3
- **Task implementation files modified:** 7
- **Task commits:** 4, including the required parent rights-inventory refresh.

## Accomplishments

- The interrupted-install regression forces an older whole-second destination mtime, proves the installed library bytes and source identity changed at the interruption barrier, and retains the exact `installed info does not match` assertion.
- The completion helper recognizes coverage-only plans through 08-15. Its regression confirms both new plans keep all six requirement checkboxes and traceability rows Pending, with empty summary coverage/completion arrays.
- Refreshed the five current Phase 08 source fingerprints using committed source bytes and revisions. Refreshed the parent rights-inventory entry for the manifest after the existing public inventory control exposed its stale digest.

## Verification

- Interrupted-install regression: 1/1 passed, no skips.
- Coverage-only bookkeeping regression: 1/1 passed, no skips.
- Current-rights and stale-fingerprint controls: 2/2 passed, no skips. The current-rights control also confirmed the outer public inventory validates.
- Direct fingerprint check confirmed byte counts and SHA-256 values for all five changed source files.
- `git diff --check` passed.
- Execute-stage `phase08_completion.py reconcile` and `check` passed for 08-14; the summary records empty requirements-covered and requirements-completed arrays, and all six Phase 08 requirements remain Pending.
- The full frontend suite is intentionally deferred to plan 08-15, after both gap repairs and final source fingerprints.

## Task Commits

1. `5c1604f9` — prove interrupted install replaced runtime.
2. `44129980` — keep coverage-only plans pending.
3. `0b7338e6` — refresh Phase 08 source rights fingerprints.
4. `08691fea` — refresh the outer manifest rights-inventory digest.

## Files Created/Modified

- `tests/workflow/test_build_identity.py` — deterministic installed-core identity check at the interruption barrier.
- `tools/workflow/phase08_completion.py` and `tests/workflow/test_phase08_completion.py` — 08-14/08-15 allowlist and Pending-requirement regression.
- `tools/verify_sdk.py` and `tests/workflow/test_phase08_prohibitions.py` — recurring test registration and current-rights controls.
- `tests/fixture/rights-manifest.json` and `docs/rights-inventory.md` — exact current source fingerprints and parent inventory digest.

## Decisions Made

- The new library's actual source identity and the exact prior-info mismatch are both required at the interruption barrier; an mtime-only or generic nonzero assertion is insufficient.
- Plan execution bookkeeping remains distinct from user-facing Phase 08 requirement completion.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 3 - Blocking] Refreshed the parent public inventory row for the changed rights manifest.**
- **Found during:** Task 3 current-rights validation.
- **Issue:** The test's repository-inventory control rejected the updated nested manifest because `docs/rights-inventory.md` still held its previous byte count, digest, and source revision.
- **Fix:** Updated only the existing manifest row to the exact committed manifest bytes and revision; left unrelated and private-media records unchanged.
- **Files modified:** `docs/rights-inventory.md`.
- **Verification:** The current-rights and stale-fingerprint controls passed after the refresh.
- **Commit:** `08691fea`.

**Total deviations:** 1 necessary source-provenance bookkeeping correction.
**Impact on plan:** The existing current-rights gate now validates the nested fingerprints and the outer public inventory without broadening its scope.

## Issues Encountered

- Two task commits were present before this run's executor began and no summary existed. Both task regressions were rerun successfully; closeout resumed at the remaining fingerprint task. No task changes were duplicated.
- The default sandbox denied the first `.git/index.lock` write. The exact scoped GSD commit succeeded through the authorized repository commit path; no force-stage or hook bypass was used.

## Next Phase Readiness

Plan 08-15 is unblocked and owns G-08-2 plus the single post-repair frontend-suite run. Phase 08 itself remains incomplete: GUIHOLD stays active, actual ZIP scene/sound/notification/retry/sentinel and memory outcomes remain unknown, all six requirements remain Pending, and publication remains at the separate shipping boundary.

## Self-Check: PASSED

The three plan regressions/controls passed with no skips, all five source fingerprints match committed bytes, and the manifest's outer rights row matches its exact current digest. The four task-scoped commits are reachable from the active branch. Execute-stage reconcile/check passed with empty requirement coverage/completion arrays; the phase requirements and GUIHOLD/publication boundaries remain unchanged.

---
*Phase: 08-zip-and-bios-first-play*
*Completed: 2026-10-31*
