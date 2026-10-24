# Plan07-05 tracer checkpoint reconciliation

Task07-05-01 implementation is committed at `2cf07c26`, with RED controls
in `406b2853`, `3db2da3d`, and `8e31f261`. The executor reports146 smoke
tests and `qualification_runner` passing. No task is complete: actual frontend
tracer verification remains pending, and no SUMMARY exists. Phase07 stays4/7.

The first actual frontend command stopped before launch at input preflight;
no current audio/route receipt was produced. Its private incomplete report is
preserved. The initial human-action classification was reconciled by a bounded
read-only host check: `CGPreflightPostEventAccess` returns false inside the
tool sandbox and true outside it. Existing macOS authorization is available;
no permission toggle is needed or was changed. This matches the documented
logged-in/window-server launch-context requirement.

Continue Task07-05-01 with the exact maintained frontend tracer CLI outside
the tool sandbox via authorized per-command escalation, then proceed to Task02
only if its tracer gate passes. Do not mark the task complete from code/tests
alone. Preserve task-owned process cleanup, private ignored evidence, source
freeze during acquisition, and stage/device claim separation. Plans06/07
remain pending. No named verification/UAT/shipping step has started.


## Current blocking-human checkpoint — 2026-10-24

Plan07-05 Task01 remains0/2 tasks complete. Its implementation and regressions
are committed through `49695d6e`; Task02 has not started and no SUMMARY exists.
Plans01–04 remain complete; Phase07 remains incomplete at4/7. Plans06/07
are pending behind the actual frontend tracer.

After the sandbox-only event preflight was resolved, actual host-context runs
launched the pinned frontend but failed verified focus/readback. Tested repairs
commit focus-before-ready (`62caa805`, `a0e4c133`) and PID-scoped AppKit fallback
(`a3e9d3c0`, `49695d6e`). The latest failed tracer exited1 at
`input/foreground-readback-timeout`; Quartz saw one visible owned frontend
window but no foreground ownership. Private failed reports remain ignored.
No source edits occurred during those acquisitions. Task-owned RetroArch was
confirmed stopped after cleanup.

Read-only host classification reports on-console=true, login-done=true and
frontmost-class=loginwindow. The precise lock versus user-switch state remains
unknown. This is a genuine interactive-session precondition, distinct from the
resolved sandbox-only preflight. No credentials were entered and no permission
or session state was changed. Actual audio capture/route checks did not run;
audio/device/recognizable sound claims remain unknown.

Awaiting human action: unlock or switch to the active macOS desktop, leaving
that desktop available for the bounded owned-frontend run, then signal ready.
Do not request or collect credentials. Do not rerun repeatedly while login UI
remains foreground. A fresh checkpoint continuation must verify the recorded
commits and resume Task01's exact actual tracer outside the tool sandbox;
do not recreate the committed code, mark it complete, or write a no-op SUMMARY.
Proceed to Task02 only after the actual tracer gate passes. Continue Plans06/07
after Plan05 is truly complete. The existing full-step authorization persists.

Next workflow command after restoring the interactive desktop:
`$gsd-execute-phase 07 --ws first-playable-game`

Verification: smoke suite runs148 tests with1 skipped; qualification_runner
passed1/1 in231.67 seconds in the executor. The actual tracer remains failed,
not accepted. This checkpoint preserves the completed code and missing physical
precondition; it is not phase acceptance or execution completion.
