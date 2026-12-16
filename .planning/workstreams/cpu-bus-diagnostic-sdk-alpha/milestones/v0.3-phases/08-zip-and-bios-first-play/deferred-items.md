# Deferred items

- During Plan 08-01's tests-disabled production build, existing unused-parameter
  warnings appeared in vendored YMFM sources. The build succeeded; these
  third-party warnings are outside that plan's archive work and were left
  unchanged.

## Phase 08 Plan 13

- **Found:** 2026-10-31, during the full frontend suite.
- **Issue:** Two sequential `python3 tools/verify_sdk.py --suite frontend` runs passed CTest 15/15 and then failed the existing `test_build_identity.py` module at `InterruptedBuildIdentityTests.test_interrupted_install_refuses_mixed_identity`: the expected installed-info/runtime identity mismatch was not raised. The test file is unchanged by Plan 08-13. An isolated module run passed 11/11; the complete registered workflow-control stage also passed 61 cases, 1,243 assertions, and zero skips. The full-run failure remains recorded in `build/phase08-13/frontend-suite-final.log` and `build/sdk-debug/verify-sdk/logs/test_build_identity.py.log`.
- **Handling:** Preserved the full-suite failure and did not alter this unrelated test or weaken its expected result. Investigate its run-context sensitivity before relying on a future full frontend-suite result; no current pass is claimed for the two full frontend attempts.
- **Scope:** Pre-existing workflow test behavior outside the Plan 08-13 changes.
