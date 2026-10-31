# Phase 08 Plan 09 Checkpoint

Date: 2026-10-31
Status: awaiting a design decision at task 08-09-02

## Completed work

Task 08-09-01 is committed as `5a694b07` and `a0d7de49`. The owned-window
notification observer, same-run report validation, ZIP configuration identity
fix, and 22 focused non-GUI recovery/route tests are present. No frontend was
launched. The current qualification and report paths reject missing or
substituted notification evidence.

## Open decision

Task 08-09-02 must observe a missing-SM1 rejection and then a valid load of the
same original ZIP. The plan permits the failed-load and valid-load child
invocations to differ if both belong to the same orchestrated run (08-09-01),
while the task 2 action also says the valid retry must use the same frontend
lifecycle. The existing frontend load route does not change the running
process's system directory.

Recommended interpretation: treat the qualification run as the lifecycle and
use two explicitly owned frontend children under one fresh run nonce. Capture
the rejection from the missing-SM1 child; after owned cleanup, launch the valid
child with an explicit valid-BIOS configuration and load the same original ZIP
through the pinned frontend route. Bind both child identities/configurations,
the retry video witness, and unchanged progress/input sentinels to that run.
Keep all frontend activity uninvoked until GUIHOLD is explicitly resumed.

Alternative: require rejection and retry in one process, which needs a live
system-directory change or a different frontend recovery mechanism and may
require revising the plan's current architecture and scope.

## Execution state

- Task 08-09-02 implementation and test changes are uncommitted in
  `tools/mvs/qualify_local_boot.py`, `tests/mvs/test_mvs_qualification.py`,
  `tests/libretro/retroarch_smoke.py`, and
  `tests/libretro/test_retroarch_smoke.py`.
- Plan 08-09 has no SUMMARY yet and is incomplete. Do not re-dispatch from a
  fresh phase invocation without reconciling its existing task commits.
- Plan 08-10 has not started. Plans 08-11 through 08-13 remain dependency-gated.
- Plan 08-06 task 2 remains held by GUIHOLD. The six Phase 08 requirements
  remain Pending; private acceptance and publication remain incomplete.

## Resume

After the user chooses the retry lifecycle, continue plan 08-09 from task
08-09-02 with a fresh `gsd-executor` and the completed-task table from this
checkpoint. Then execute plan 08-10 and the newly ready gap plans in dependency
order. Do not start GUI work or phase verification while 08-06 task 2 remains
held.
