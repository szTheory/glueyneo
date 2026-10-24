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


## Latest continuation attempt — 2026-10-24

Plan07-05 remains 0/2 tasks complete; Task02 has not started and no SUMMARY
exists. Phase07 remains incomplete at 4/7 plans. The historical Phase06 scene
contract remains unchanged. Task01's current-core identity repair is committed
in `3c286447` (RED regression) and `e2f0faf5` (source fix). The repair keeps the
accepted frontend version, executable and bundle pinned while checking the
actual core against the current source snapshot; the actual audio invocation
must also match the visual-run frontend identity.

Verification after that repair: the RetroArch smoke suite ran 148 tests:
147 passed and 1 skipped; `qualification_runner` passed 1/1 in 142.09 seconds. Three focused
current-core, frozen-replay and stale-runtime regressions passed. No private
capture or report was staged.

The next strict-horizon retry completed seven of eight attempted actual visual
cases out of ten required, with six bound captures per completed case;
source, sampled input, replay and interval checks
passed. The eighth case stopped during initial focus after the first video
callback: input stage, owned frontend foreground was not verified, three
observations, no ready event, no game keydown and no capture. The task-owned
process was confirmed stopped. Audio trace stayed `not-run`; callback capture,
active route, audibility and recognizable sound remain unknown. The prior
retry's right/control capture ended 4 emulated frames beyond the immutable
window after a target 10 frames before its boundary; this failure is preserved.
The later seven passing cases show that the fixed horizon is achievable, so no
post-horizon allowance or interval clamping was introduced.

Read-only host classification after the latest run reports login UI in front;
whether that means a locked session or a user switch is unknown. No credentials,
permissions or session settings were entered or changed. Do not begin another
GUI acquisition while login UI remains in front. Resume after the user unlocks
or switches to the active desktop and signals `ready`; all existing step
authorization persists. Each input transition still requires verified
ownership of the task-launched frontend PID.

User observations during earlier live attempts: the user reported hearing
sound during the first actual window and reported markedly smoother graphics
and audio on a later retry. Neither was paired with a machine audio receipt or
active-route record. The private reports contain guest video/cycle counters,
but no host frame timestamps; performance cause and measured host pacing remain
unknown.

Next workflow command after restoring an available interactive desktop:
`$gsd-execute-phase 07 --ws first-playable-game`


## Inline continuation and audio-first repair — 2026-10-24

The user restored desktop availability, changed the monitor inactivity setting,
and authorized completing Phase07 execution inline. Generic host preflight
reported an interactive desktop and existing event access. No permissions or
session settings were changed by the agent. The exact maintained frontend CLI
then completed eight of ten required visual cases with six bound captures each:
right, left, fire and combined, each action/control. Their source, input, replay
and strict horizon checks passed. The ninth case (scroll/action) failed before
readiness, input transitions or captures with owned foreground unverified.
Post-run read-only classification again showed login UI; its cause remains
unknown. The frontend process slot was confirmed clear after cleanup. The failed
private campaign remains preserved; audio was not run and no acceptance follows.

The runner's visual-first ordering unnecessarily deferred the first audio tracer
until ten visual boots completed. Regression `aaf43548` fails because that tracer
is never reached after a visual-prefix failure. Repair `07bc1dee` performs the
bounded audio trace first and stops on an unavailable/failed audio trace. A
passing trace still runs the entire existing visual campaign; audio alone cannot
pass visual acceptance. No predicate, threshold, capture interval, schedule or
historical contract changed. The regression is in the existing public positive
selection. The same maintained CLI is the resume route.

A broader Phase07 synthetic selection also exposed a stale test fixture that
omitted the explicit non-reset state while expecting CPU-cycle progress. Its
failure is retained in the execution record. Test-only repair `af819ed6` supplies
the current schema and asserts that missing/reset states cannot qualify progress;
no runtime/classifier behavior changed. The focused selection passes14/14 and
`mvs_import_contract` passes1/1 in16.47seconds. The ordering repair separately
passed the RetroArch smoke suite (148 run,147 pass,1 skip) and
`qualification_runner` (1/1 in135.82seconds).

The desktop-restoration question is pending. Do not launch GUI acquisition while
login UI is frontmost. After restoration, resume Task01 through the exact CLI
above; its first acquisition is now the audio trace. Keep sources frozen during
acquisition, and preserve every failed report. Plan05 remains0/2 tasks complete,
with no SUMMARY; Phase07 remains4/7. Task02 and Plans06/07 remain pending. User
reports of hearing sound and improved smoothness remain observations from earlier
attempts; no measured performance cause or current machine audio receipt is claimed.
