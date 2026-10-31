---
phase: 08-zip-and-bios-first-play
plan: "15"
subsystem: testing
tags: [native-save, source-identity, phase08-gap, frontend-verification]

# Dependency graph
requires:
  - phase: 08-14
    provides: Current Phase 08 gap-source fingerprints and coverage-only plan bookkeeping.
provides:
  - Native-save documentation bound to the current SAVE_SOURCE_PATHS identity and a successful local save-suite observation.
  - Current nested and outer rights records for the changed save documentation and verifier sources.
  - One final frontend-suite run after both gap repairs and their source fingerprint refreshes.
affects: [phase-08-verification, frontend-consumer, native-save-docs]

# Actuals (#2632), measured from the realized task diff on the chars/4 scale.
actuals:
  tokens: 2059
  tasks: 2
  commits: 3
commits: 3
plan_head_before: 4989e91413c3841ec1897485288450854835eb7a
plan_head_after: 2d26e32aa46429e8424627bc98be308fedcc10ca

# Tech tracking
tech-stack:
  added: []
  patterns:
    - Native-save measurements bind the complete source identity and a successful host observation from the same current save-suite run.
    - Current documentation fingerprints are refreshed at each owning nested inventory and at the parent public rights inventory.

key-files:
  created: []
  modified:
    - docs/native-save.md
    - tests/fixture/rights-manifest.json
    - docs/rights-inventory.md

key-decisions:
  - Keep the measured Darwin/APFS pass row tied to the exact current SAVE_SOURCE_PATHS hash and successful save-suite output.
  - Preserve the Non-Darwin host protocol as unsupported and physical power-loss recovery as unknown.
  - Keep empty plan coverage/completion arrays and all six Phase 08 requirements Pending.
  - Close out the pre-existing task commits manually after verifying their current source-bound results; do not duplicate the implementation.

requirements-covered: []
requirements-completed: []

coverage:
  - id: D1
    description: Native-save evidence matches the current source identity and preserves unsupported/unknown boundaries.
    verification:
      - kind: integration
        ref: "python3 tools/verify_sdk.py --suite save"
        status: pass
      - kind: unit
        ref: "python3 tools/verify_sdk.py --suite ci-policy"
        status: pass
    human_judgment: false
  - id: D2
    description: The post-repair frontend suite and current source-rights controls pass after both repairs.
    verification:
      - kind: integration
        ref: "python3 tools/verify_sdk.py --suite frontend"
        status: pass
      - kind: unit
        ref: "tests/workflow/test_phase08_prohibitions.py#Phase08GapRegistrationTests.test_current_rights_cover_gap_source_files"
        status: pass
    human_judgment: false

duration: 15m
started: 2026-10-31T19:51:31Z
completed: 2026-10-31
status: complete
---

# Phase 08 Plan 15: Current Native-Save Evidence and Final Frontend Run

**The measured native-save row now matches a successful current-source observation, and the final frontend checks pass with the original support boundaries intact.**

## Performance

- **Duration:** About 15 minutes from the documentation change through the final frontend logs; executor startup time is unavailable.
- **Started:** 2026-10-31T19:51:31Z (first task commit)
- **Completed:** 2026-10-31
- **Tasks:** 2
- **Files modified:** 3, including the required parent rights-inventory digest update.
- **Task commits:** 3.

## Accomplishments

- Replaced both stale native-save source-identity fields with `082758f4a946abc27766b5b1f44864c76499a1c58884f9489b9086d14d2e7bfe`. The existing save suite reports that same identity with current macOS 26.6.2 / Darwin 25.6.0 / APFS evidence.
- Kept the Non-Darwin host commit protocol outcome `unsupported` and physical power-loss recovery outcome `unknown`; fixture identity, measured host, and recorded limits are unchanged.
- Refreshed the manifest's native-save assertion-source row for `tools/verify_sdk.py`, its frontend source row for `docs/native-save.md`, and the outer public inventory digest for the changed manifest.
- Ran the final frontend suite after both gap repairs and all source fingerprint updates.

## Test Results

- The first `python3 tools/verify_sdk.py --suite save` attempt failed at the save-rights check because the changed `tools/verify_sdk.py` assertion-source row and the edited `docs/native-save.md` frontend-source row were stale. The failure is preserved in `build/sdk-debug/verify-sdk/logs/save-failed.log` and `command-failed-ctest.log`; it was a provenance mismatch, not a save-behavior failure.
- After refreshing those exact source rows and the parent rights row, the focused save-rights test passed 1/1 and the current/stale Phase 08 rights controls passed 2/2.
- The current session's `python3 tools/verify_sdk.py --suite save` run passed 7 cases and 2,265 assertions in 211.513 seconds. It recorded 881 direct documentation assertions and 20 replay tests with 1,350 assertions. The reported identity `082758f4a946abc27766b5b1f44864c76499a1c58884f9489b9086d14d2e7bfe` matches both measured fields.
- The current session's `python3 tools/verify_sdk.py --suite ci-policy` run passed both controls: `tests/workflow/test_ci_policy.py` and `tests/sdk/test_matrix_evidence.py` (36.142 seconds).
- A pre-existing shared-checkout frontend run had CTest/post-CTest logs but no aggregate result attached to this session. During manual safe-resume closeout, one aggregate `python3 tools/verify_sdk.py --suite frontend` run was captured after both repairs and all fingerprints; it passed with 15 CTest cases, 179 aggregate cases, and 1,895 assertions in 415.114 seconds. No further frontend rerun is planned.
- Execute-stage `phase08_completion.py reconcile` and `check` passed for 08-15; this summary has empty requirements-covered and requirements-completed arrays, and all six Phase 08 requirements remain Pending.

## Task Commits

1. `2352f75f` — refresh native-save source measurement.
2. `b078dc73` — bind current save evidence sources.
3. `2d26e32a` — refresh the parent save-manifest rights record.

## Files Created/Modified

- `docs/native-save.md` — current save-source identity in the measured field and matrix row.
- `tests/fixture/rights-manifest.json` — exact committed identity for the native-save document and current verifier assertion source.
- `docs/rights-inventory.md` — exact outer digest and revision for the updated manifest.

## Decisions Made

- The save-suite source identity is accepted only with the matching successful host measurement; a digest by itself is not save evidence.
- The documented support boundary still distinguishes local process-interruption evidence from unmeasured physical power loss and unsupported non-Darwin host commit behavior.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 3 - Blocking] Refreshed the native-save verifier source row as well as the planned documentation row.**
- **Found during:** Task 1 save-suite verification.
- **Issue:** The first save-suite run found `tools/verify_sdk.py` stale in `mvs_save_fixture.assertion_sources`; plan 08-14 had changed this verifier while refreshing only its frontend source row. The edited native-save document also needed its committed frontend-source identity before the save-rights gate could pass.
- **Fix:** Updated those two existing rows to exact committed bytes/revisions, then refreshed the manifest's parent row in `docs/rights-inventory.md`.
- **Verification:** Focused save-rights and current/stale controls passed; the full save suite then passed with matching current identity.
- **Commits:** `b078dc73`, `2d26e32a`.

**2. [Rule 3 - Blocking] Reordered the source-bound measurement after the necessary inventory commits.**
- **Found during:** Task 1.
- **Issue:** The save suite validates committed source ancestry and checked-head bytes, so its first run could not pass until the planned Task 2 fingerprints were current.
- **Fix:** Preserved the failing run, committed the measured documentation and exact inventory rows, then reran the same save suite successfully before CI-policy and frontend verification.
- **Verification:** Successful save-suite result above; the full frontend suite ran once after all source rows were current.

**Total deviations:** 2 narrow provenance/order corrections required by the existing fail-closed source validators.
**Impact on plan:** No host support, acceptance threshold, suite selection, private-media record, or release boundary changed.

## Issues Encountered

- The first save-suite run exposed the stale source rows described above; its failed result remains preserved. The focused repairs and passing rerun close that machine issue.
- The execute safe-resume check found committed Plan 08-15 task changes without a summary. The committed diffs were inspected and the current save, CI-policy, and frontend suites were run before manual closeout; the implementation was not duplicated.
- One aggregate frontend rerun was needed to obtain a result in the active session because the earlier shared-checkout run only had stage logs. The additional run passed; do not repeat it unless relevant source or acceptance criteria change.

## Next Phase Readiness

Both diagnosed machine evidence defects are repaired. The enabled standard incremental code review covered the eight files changed by plans 08-14 and 08-15 and found no new issues; see [08-REVIEW.md](08-REVIEW.md). Phase 08 itself remains incomplete: GUIHOLD remains active, actual ZIP scene/sound/notification/retry/sentinel/memory outcomes remain unknown, all six requirements remain Pending, and release publication remains at the separate shipping boundary. The next named phase-acceptance step must reconcile current evidence without starting a GUI or publication action.

## Self-Check: PASSED

Both native-save measured fields equal the current `SAVE_SOURCE_PATHS` identity and the successful save report; unsupported and unknown rows retain their outcomes. The save, CI-policy, and final frontend evidence is current to the committed fingerprints. Execute reconciliation/check preserves empty plan coverage/completion arrays and all six Phase 08 requirements Pending.

---
*Phase: 08-zip-and-bios-first-play*
*Completed: 2026-10-31*
