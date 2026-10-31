# Phase 08 Plan 09 Checkpoint

Date: 2026-10-31
Status: production CLI services still missing; gap replan checked, ready to resume Task 03

## Completed work

Task 08-09-01 is committed as `5a694b07` and `a0d7de49`. Task 08-09-02's
two-child same-run recovery implementation and regression tests are committed
as `6c106df7` and `d17f8a01`. The focused and full Plan 08-09 test suites pass.
No frontend or actual acceptance command was run. The production CLI path
still emits unknown recovery evidence.

## Open decision

Task 08-09-02 must observe a missing-SM1 rejection and then a valid load of the
same original ZIP. The plan permits the failed-load and valid-load child
invocations to differ if both belong to the same orchestrated run (08-09-01),
while the task 2 action also says the valid retry must use the same frontend
lifecycle. The existing frontend load route does not change the running
process's system directory.

User decision: treat the qualification run as the lifecycle and
use two explicitly owned frontend children under one fresh run nonce. Capture
the rejection from the missing-SM1 child; after owned cleanup, launch the valid
child with an explicit valid-BIOS configuration and load the same original ZIP
through the pinned frontend route. Bind both child identities/configurations,
the retry video witness, and unchanged progress/input sentinels to that run.
Keep all frontend activity uninvoked until GUIHOLD is explicitly resumed.

The user selected this two-child design. A same-process retry is not required.
The selected design is implemented in the injected orchestration seam, but the
CLI does not provide real recovery services. `main()` calls
`run_active_scene_frontend(...)` without `phase08_recovery_services`; the
existing `run_mvs_active_scene` owns and reaps its child before returning, and
there is no production notification/retry service factory. A real adapter
therefore needs a new owned frontend lifecycle path. Without it, a later
08-06-02 run cannot produce a recovery pass.

## Execution state

- Both 08-09 task commit sets are present, but 08-09 has no SUMMARY and remains
  incomplete because the production CLI service path is absent.
- Plan 08-10 is complete with a committed summary. Plans 08-11 through 08-13
  remain dependency-gated on 08-09.
- Plan 08-06 task 2 remains held by GUIHOLD. The six Phase 08 requirements
  remain Pending; private acceptance and publication remain incomplete.

## Resume

The requested gaps planning is complete. See
[08-CLI-GAP-PLANNING.md](08-CLI-GAP-PLANNING.md) and
[08-CLI-GAP-CHECK.md](08-CLI-GAP-CHECK.md). Revised 08-09 preserves both
committed tasks and adds Task 03 for the production factory/owned lifecycle.

Next: `$gsd-execute-phase 08 --gaps-only --ws cpu-bus-diagnostic-sdk-alpha`.
Resume 08-09-03; use completed 01/02 tests as regressions, skip completed
08-10, then run dependency-ordered 11–13. The actual missing wiring remains
unfixed until execution. Do not launch frontend/input/focus or phase verification
while 08-06-02 remains under GUIHOLD. No confirmation is needed to keep it held.
