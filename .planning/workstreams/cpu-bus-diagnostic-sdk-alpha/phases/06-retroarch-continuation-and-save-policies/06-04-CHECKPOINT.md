---
phase: 06-retroarch-continuation-and-save-policies
plan: "04"
status: complete
updated: 2026-10-27T22:48:15Z
tasks_completed: 2
tasks_total: 2
source_head: d4a8d72f
---

# Plan 06-04 technical checkpoint

Plans 06-01 through 06-03 are execution-complete. Plan 06-04 remains
incomplete (0/2 tasks); Plan 06-05 and whole-phase gates have not started.
FRONT-01/02/03 remain open. No phase acceptance or release occurred.

## Preserved implementation and checks

The two owned implementation files remain uncommitted. Their checkpoint
SHA-256 identities are:

| File | SHA-256 |
|---|---|
| `tests/libretro/retroarch_smoke.py` | `d2e508bacbc5613b06e3bb016dca91c599bf4ce01957c67c262471ea8d443e63` |
| `tests/libretro/test_retroarch_smoke.py` | `8cfa8d559a4797264e5876ed01a7fb610a94914d31c6cadac2dd705e3a1b4ad6` |

TDD commits `edf0890d` and `8674c174` are present. No completion summary
exists for this plan. Do not restart or discard these partial edits.

Fresh checkpoint verification: `python3 -m py_compile
tests/libretro/retroarch_smoke.py tests/libretro/test_retroarch_smoke.py`
and `python3 -m unittest discover -s tests/libretro -p
test_retroarch_smoke.py` completed successfully: 200 tests run, one skipped.
This does not pass the actual frontend acceptance gates.

## Current actual failure

On pinned RetroArch 1.22.2, a native Reset action can arrive only after
the bounded wait fails and cleanup releases the held selector. The deadline
log has one epoch; the full log subsequently records Reset after sequence
5248, and the new epoch samples mask 0 rather than held mask 64. That cannot
satisfy reset-under-selector acceptance.

The bounded owned-process sample shows accessibility menu activation nested
inside `NSMenuTrackingSession` while the core continues running. The fresh
read-only GSD debugger confirmed delayed delivery but returned inconclusive
about which cleanup event releases it. Permanent core reset failure, missing
`quit_press_twice=false`, and a proven default/common-mode scheduling mismatch
were ruled out. Do not present the menu-tracking explanation as established
root cause.

Whole-menu enumeration and direct existence/enabled queries also timed out;
those attempts and their bounded samples remain private. Current config
checks require `quit_press_twice=false`. The native menu hierarchy was
inspected live and against pinned source.

Earlier actual policy and periodic-save routes passed at earlier partial
file identities. They remain point-in-time evidence, not current-code plan
coverage. Retain the private reports, including
`sram-policies-escape-a-witness.json`, `periodic-save-seeded-live-update.json`,
and the later native-reset route reports. The executor did not supply a
complete report-path/hash crosswalk at this checkpoint; resolve that from
the private workspace before making any new source-bound claims. Never copy
private logs, states, raw saves or absolute workspace paths into Git.

## Next bounded diagnostic

Keep mask 64 held after the existing Reset click. Inspect whether Command
remains open. If it does, cancel menu tracking without a second Reset,
selector release or Quit. Require the already queued Reset to produce a new
epoch under mask 64, then verify the intended guest state. If the menu is
already closed or the bounded wait still fails, preserve that result and
change the hypothesis rather than extending the timeout.

The executor returned this as a `blocking-human` decision. The orchestrator
classifies the remaining action as an already-authorized technical
diagnostic: no missing credential, physical action, scope/architecture
decision or new publication authority was identified. Existing project
authorization covers routine bounded reproduction and repair within this
execute step. Continue in a fresh executor with this explicit checkpoint;
do not mark it approved human verification or completed work.

Unrelated pre-existing planning/configuration edits and archived handoffs
must remain untouched.

## Server-restart recovery

The continuation executor was interrupted by a server restart after commit
`705774f0` (with `5beffa18` also present). No native agent, RetroArch process,
or `retroarch_smoke.py` runner survived the restart; this was checked through
authorized process enumeration before resuming. No Plan 06-04 summary exists.

The continuation implemented guarded HID menu-dismissal clicks and reported
an actual policy-route pass at an earlier partial source identity, but the
separate periodic route still failed timely reset delivery. Do not count
those results as final current-code coverage.

Last diagnostic: a CUA viewport click released the pending Reset under held
mask 64, while a harness click did not reliably do so. Event-posting trust was
checked in the exact Python subprocess via `CGPreflightPostEventAccess` and
was present. Paused diagnostic handoffs also exceeded their deadlines; those
are inconclusive rather than missing-log evidence. The unresolved hypothesis
is a coordinate/delivery mismatch. CUA window-relative coordinates must not
be copied as hardcoded global screen coordinates. Derive any conversion from
the observed owned frame and primary API contracts, retaining the frontmost
PID guard.

The restart occurred at RED: fresh `py_compile` passes, and the full Python
suite runs 202 tests with exactly one failure and one skip. The failing test
is `test_window_relative_point_maps_through_moved_window_geometry`; the
requested `window_relative_point_to_global` helper does not yet exist. Its
red evidence is `06-04-04-red-window-relative-mapping.json`. Resume from this
point without repeating completed plans or discarding partial edits.

Before committing red-evidence files, sanitize captured unittest tracebacks
and other diagnostics for personal absolute paths. Keep raw originals in the
private workspace and preserve failure meaning, command, outcome and hashes.

## Efficiency steering and current control route

The user's active steering asks to make the RetroArch/UI loop faster and more
token-efficient by reusing prevalidated artifacts, launch configuration and
scoped cleanup. This supersedes the earlier proposed next diagnostic of
repeating native-menu cancellation. After the current owned attempt is cleaned
up, do not retry the full SRAM policy route until the focused control route
passes.

Read-only inspection of the exact pinned RetroArch 1.22.2 binary and its
version-pinned source found built-in stdin commands are available. Use only the
owned child's `stdin=PIPE`, with `stdin_cmd_enable=true` and
`network_cmd_enable=false`; do not use `--command` or open a network listener.
Commands are one newline-terminated token per write and flush. The pinned
parser accepts multiple lines, but command state is a boolean cleared at each
poll, so duplicate hotkey commands queued in one read collapse to one edge.
For repeated menu navigation or frame advance, send one command, allow a poll
and release interval, and require the actual event/observer witness before
continuing.

Pinned reply framing is raw stdout: `VERSION\n` replies with exactly
`1.22.2\n`; initialized `GET_STATUS\n` replies with a newline-terminated
`GET_STATUS PAUSED|PLAYING <system>,<content>,crc32=<hex>`. The contentless
response is `GET_STATUS CONTENTLESS` without a newline. Parse bounded fresh
stdout bytes after the request; do not infer delivery from `write`/`flush`.
Reset and save/load acceptance remains grounded in observer epochs, state
container contents and file identities. Close the menu before stdin SAVE,
LOAD or frame-advance commands because the menu short-circuits normal hotkeys.
Undo-load remains the real RGUI action; this build has no direct
`UNDO_LOAD_STATE` command.

The two focused launches so far both returned the raw `VERSION` response
`1.22.2`. On the second launch, the neutral completed MVS frame was observed;
the subsequent `GET_STATUS` command terminated this exact frontend with exit
code `-11` and zero reply bytes. The attempt ended before Reset. Preserve this
failure and do not send `GET_STATUS` to the pinned build again. For the focused
route, use the neutral guest-frame observer as its running-state witness; the
required pause state remains evidenced through the policy route's actual
observer markers.

The development-only `focused-reset-control` route is limited to one owned
frontend process: handshake/version, neutral startup, held-A RESET, actual
SAVE_STATE witness, normal stdin QUIT/reap, and raw A SRAM writeback. It skips
the production-core smoke, seed transaction, both policy cases and fresh
readers; a pass claims only that focused reset/save/writeback path. It reuses
the built core, observer/witness, selected content and private workspace. A
scoped `OwnedContinuationFrontend` centralizes validated launch, command
handshake/trace, normal quit/reap, bounded failure-log retention and fallback
cleanup. After this focused path passes, use the same stdin reset/save/load
helpers in the required routes, but retain all acceptance-required fresh
processes, policy isolation, periodic before-exit file proof and fresh-reader
consumption.

Latest deterministic check after the stdin controller changes:
`python3 -m py_compile tests/libretro/retroarch_smoke.py
tests/libretro/test_retroarch_smoke.py` and
`python3 -m unittest discover -s tests/libretro -p test_retroarch_smoke.py`
pass (215 tests, one skipped). Current route edits remain uncommitted. Task
count remains 0/2.

The focused route passed in 2.023 seconds. It used one owned RetroArch PID;
the process count was zero before and after. The exact commands were VERSION,
RESET, SAVE_STATE and QUIT. VERSION returned `1.22.2`; RESET created epoch 2
under held mask 64 after startup epoch 1; the actual state contained SRAM A
(the read-before-write guest output was absent because the isolated save
directory began empty); no raw save existed before QUIT; normal stdin QUIT
exited 0 and persisted 65,536 bytes of A. This passes only the focused
reset/save/writeback control, not either full route.

The first full stdin policy attempt reached the final input/pause evidence
check. The four measured guest masks were exactly `[0,64,128,32]`, but there
was no paused post-load snapshot. Its private event sequence was three S
serializations, one R restore, then four F frames. The third S occurred before
R because RetroArch snapshots undo-load history before applying LOAD_STATE;
the prior aggregate `S >= 3` wait returned before the separate post-load save.
The route now waits for one additional S after the R restore and reports the
observed versus expected masks plus paused-state count on failure. The revised
deterministic suite passes; rerun the isolated policy route once to verify this
event-order correction before periodic-save.

## Latest policy attempt and focused-control result

The revised isolated policy run completed in about 48 seconds but still failed
at `continuation-observations`, after it completed the load, pause-state and
frame checks and entered the real RGUI Undo Load action. Its private observer
sequence included the second R marker and subsequent neutral frames; it did
not include the expected S marker for the explicit post-undo SAVE_STATE.
Preserve `sram-policies-stdin-1.json` and `sram-policies-stdin-2.json` with
their private logs. The remaining suspect is the RGUI menu-close to stdin
state-command handoff, not the earlier post-load S ordering. Do not retry a
full policy route until this narrow path has a source-backed correction.

The user authorized a development-only focused Reset/control route and a
shared scoped frontend owner to reduce repeated build, launch and cleanup
work. Exact pinned-source inspection confirms stdin replies are raw stdout;
`VERSION\n` returns `1.22.2\n`. Send one mapped command per write/flush and
wait for a real observer or event witness before dependent operations. The
parser can consume multiple command lines, but mapped command state is a
boolean cleared at each poll, so duplicate commands in one read collapse.
`GET_STATUS` must not be used: the exact pinned frontend exited with `-11`
after receiving it and produced no reply.

The focused route passed in 2.023 seconds with zero pre-existing and remaining
RetroArch processes and one owned process at peak. It performed VERSION,
held-A RESET, actual SAVE_STATE and normal QUIT. The fresh startup frame was
epoch 1; RESET produced epoch 2 under mask 64. The state contained SRAM A;
the initial isolated save directory had no raw guest readback. Normal QUIT
exited 0 and wrote 65,536 bytes of A. This limited result covers only the
focused Reset, state-save and writeback control. It does not cover the two
policy routes, periodic same-process persistence, or fresh-reader acceptance.
The full gates must retain isolated fresh processes and reader consumption.

For the next policy attempt, close the real Undo Load Quick Menu through the
pinned stdin `MENU_TOGGLE` command, permit an input poll, then require the
post-undo native SAVE_STATE event before inspecting its actual state container.
Do not assume an F1 key pulse closed a menu that may still short-circuit
hotkeys. Use the observer state-save marker as the command witness; do not
rely on command write/flush alone. Keep failed route reports and logs private.

Implementation now closes the Undo Load Quick Menu with one stdin
`MENU_TOGGLE`, then waits for a newly appended complete guest audio-frame
observer record before issuing `SAVE_STATE`; the subsequent `S` marker remains
required. The wait uses the appended observer record as evidence that the
frontend completed another input/runloop cycle after the menu command. This
replaces the uncertain F1 pulse only at the actual Undo Load menu handoff.

The focused route was rerun against this current source after the shared-owner
refactor and passed again in 2.028 seconds. It used one owned frontend PID,
with zero RetroArch PIDs before and after; commands were VERSION, RESET,
SAVE_STATE and QUIT. The raw VERSION reply was `1.22.2`; startup epoch 1 and
Reset epoch 2 prove the held mask 64; the actual state contains A; normal QUIT
exited 0 and wrote 65,536 bytes of raw A. Its claim remains limited to this
focused control route.

`OwnedContinuationFrontend` now owns version handshake, validated start,
command trace, normal stdin QUIT/reap and failure-log-preserving fallback
cleanup for the policy writer, periodic writer, seed producer, fresh readers
and focused control. They remain separate frontend processes wherever the
acceptance path requires fresh consumption. Latest deterministic check:
`py_compile` and `unittest discover -s tests/libretro -p
test_retroarch_smoke.py` passed, 219 tests with one skipped. The current full
policy route was rerun after the menu-close correction. It still failed at
`continuation-observations`: actual RGUI Undo Load completed and produced R2,
then the route observed neutral input frames and exit E4 but no post-undo S6
marker. The private report is `sram-policies-stdin-3.json`; its logs remain
under the private work directory. Preserve this as current-source failure
evidence. Do not retry the full policy route until the narrow handoff is
explained and corrected.

## Efficiency steering and pinned stdin session contract

The user requested faster repeated UI/control iterations by reusing built
artifacts and shared launch/cleanup. The selected control path is RetroArch's
compiled stdin command input with `stdin_cmd_enable=true` and
`network_cmd_enable=false`; no UDP or network listener is used. In pinned
source, replies are raw stdout: `VERSION\n` replies `1.22.2\n`. Mapped
commands are boolean state cleared at each input poll, so send and flush only
one mapped command at a time and wait for an actual observer/event witness
before dependent operations. Do not use `GET_STATUS`: this exact installed
binary exited `-11` after that query without a reply.

The development-only `focused-reset-control` route reuses the pinned app,
built core, observer, witness, content and private workspace, with a scoped
`OwnedContinuationFrontend` for identity-checked launch, VERSION handshake,
command trace, normal QUIT/reap and bounded failure cleanup. It skips
production smoke, seed, both policy cases and fresh readers; it claims only
Reset, state-save and normal-exit raw writeback. Required policy and periodic
acceptance still retain separately owned fresh frontend processes and
fresh-reader consumption.

Pinned control-flow analysis found that closing RGUI calls
`retroarch_menu_running_finished(false)`, which sets
`input_driver_flushing_input = 2`; the runloop consumes this over neutral
input polls and blocks hotkey processing while the flush is active. This
matches the observed absence of S6 after MENU_TOGGLE and one guest frame, but
remains a hypothesis until reproduced in a focused Undo Load handoff. Next,
reuse the shared owner and actual observer/file assertions for a single
frontend route: Save A, reset/store B, Save B, Load A, actual RGUI Undo Load,
then a new Save B. Use existing private A/B artifacts; do not rerun producer,
fresh readers, the full policy pair or periodic setup for this narrow check.
Keep required fresh-process acceptance separately unchanged.

## Superseding focused Undo Load diagnosis

The previous “current full policy route has not yet been rerun” note is stale:
the route was rerun once after the stdin MENU_TOGGLE change and failed without
the post-undo SAVE_STATE marker. The prior no-retry warning is superseded by
the focused control result below; earlier route failures remain preserved.

Pinned control-flow analysis of RetroArch source commit
69a4f0ea1e8aaf442ae4858f2e7f2b31a177657 found that the RGUI Undo Load action
in menu/cbs/menu_cbs_ok.c invokes CMD_EVENT_UNDO_LOAD_STATE and then
CMD_EVENT_RESUME. The latter calls retroarch_menu_running_finished(false),
which closes RGUI and sets input_driver_flushing_input to 2. The runloop
decrements this counter on neutral input polls and bypasses hotkey handling
while it remains active. Therefore an extra MENU_TOGGLE after Undo reopened
RGUI, and the following SAVE_STATE was correctly ignored.

The focused route now captures the observer-log byte offset after complete
Undo Load restore payloads have arrived, then requires three distinct,
consecutive neutral MVS audio callbacks appended after that point. It issues a
fresh SAVE_STATE and requires a changed slot-zero RASTATE containing live B
SRAM before normal QUIT. Restore parsing waits for the full chunked state
payload after the early R marker. Command writes alone do not count as
completion.

Latest focused actual result: focused-undo-control-5.json passed in 3.406
seconds under a 15-second deadline. It used one owned RetroArch 1.22.2 PID
(zero before/after), the exact pinned app/core/observed-core/content/witness
hashes, actual A and B state containers, actual Load A and Quick Menu Undo
Load restore payloads, and three neutral callbacks (frames 33–35) after the
Undo action's own resume/close. The new pre-QUIT state contained B guest
readback and B SRAM; normal QUIT exited 0 and wrote 65,536 bytes of raw B
SRAM. This focused route skips producer, policy pair and fresh readers, so its
claim is limited to the menu handoff and live-state control. One full policy
acceptance retry may now use this corrected close path; periodic acceptance
remains separate and still requires fresh-process consumption.

## Corrected full-route reader startup failure

The one full sram-policies acceptance retry after the focused Undo fix passed
the restore-history writer's load/undo path and reached its separate fresh
reader, then failed because that reader sent RESET immediately after launch
and VERSION, before a completed neutral startup guest frame. The private
report is sram-policies-corrected-1.json. Its writer log has two complete
restore payloads and the expected SAVE_RAM size/data queries; its final slot
zero RASTATE and clean-exit raw save both classify as B. The separate reader
log remained at one observation epoch despite thousands of subsequent guest
frames. Preserve this result; it is not full acceptance because the fresh
reader failed and the second policy case did not run.

The shared OwnedContinuationFrontend now owns readiness: ready(invocation_id)
waits for the initial neutral guest frame and opens a readiness gate. Owned
stdin commands and keyboard input fail closed before that gate, except VERSION
and bounded owner cleanup QUIT. Every seed, writer, focused control,
periodic writer and fresh reader now calls the same ready path before input.
On readiness failure the owner is still allowed to send normal stdin QUIT and
reap, then falls back to scoped app quit/process cleanup if needed. The
fresh-reader path still performs reset with neutral mask before its first
state save, preserving read-before-write validation.

The deterministic suite after central readiness and cleanup guards passes:
py_compile plus 222 Python tests, one skipped. This repairs the specific
fresh-reader ordering defect; one full two-policy acceptance retry is now
justified. Its required separate fresh readers remain intact.

## Superseding current-source acceptance and startup-flush diagnosis

After that checkpoint, one full attempt (`sram-policies-state-identity-1.json`)
reached the restore-history reader but again had only one MVS reset epoch after
the neutral-mask RESET. Its source writer completed both reset epochs and the
full undo path; the reader continued neutral guest frames without an epoch.
The isolated zero-mask RESET route with the shared owner passed, suggesting a
startup poll boundary rather than a disabled command or input mapping.

The exact pinned 1.22.2 startup path explains the timing: `tasks/task_content.c`
issues `CMD_EVENT_RESUME` after loading content; `retroarch.c` handles it with
`retroarch_menu_running_finished(false)`, which sets
`input_driver_flushing_input = 2` in `menu/menu_driver.c`. `runloop.c` decrements
that counter only on neutral input polls and clears hotkeys while the flush is
active. The former readiness gate returned after one neutral successful video
callback, so a later RESET could land during the two-poll flush. The shared
`ready()` boundary now requires two distinct completed neutral MVS video
callbacks before enabling commands or keyboard input. The observer sequence
must advance, and all startup samples/videos must remain mask zero.

Focused evidence on current source:

- `focused-neutral-reset-ready2-*.json` (private console result) passed with
  startup epoch 1, neutral video sequences 1 and 4, neutral-mask stdin RESET,
  new epoch 2, one owned frontend process, exit 0, and zero remaining PIDs.
- `focused-fresh-reader-ready2-*.json` passed through the actual shared fresh
  reader helper using a copied, previously frontend-written B SRAM file. It
  read back B with input mask 0 and four neutral input samples before state
  capture, exited 0, and left the raw SRAM digest unchanged.
- `sram-policies-ready2-state-identity-1.json` passed both policies at the
  pinned identities. Restore-history saved A container/MEM hashes
  `78347a08…056209` / `27ef5315…f777066`; the R1 payload matched that exact A
  MEM, and the post-load state file was rewritten with the same byte identity,
  guest/SRAM A. Undo then yielded B, clean exit wrote raw B, and a new reader
  consumed B before writes. Preserve-current used the same exact R1 A payload,
  then produced a changed post-load RASTATE with guest A and current SRAM B;
  Undo/final live capture and a new fresh reader confirmed B. Its unchanged
  hybrid oracle was retained.
- `periodic-save-ready2-1.json` passed independently. With interval 1, the
  same live writer changed the raw save from A SHA
  `5a792691…bbc198` to B SHA `55a6e039…72824` before exit while its PID was
  alive; the A branch save remained unchanged, no restore/undo or external
  writer ran, and a new reader consumed B before writes.
- Latest deterministic verification after the startup-boundary change:
  `py_compile` succeeds; the focused Python suite runs 225 tests with one
  skip and passes.

State-file completion is now tied to the pinned asynchronous save behavior.
`tasks/task_save.c` writes the RASTATE container in chunks and only finishes
the save task after all bytes are written. The shared host helper snapshots
slot identities before the S event and waits for exactly one changed,
complete, bounded RASTATE afterward. Identity includes digest, mtime_ns, size,
device and inode, so an intentionally identical repeated capture is accepted
when its file generation/stat changes. It does not use S alone as file-write
completion. The route binds the first saved A file/MEM to the exact R1 payload
and reports the newly rewritten post-load container/MEM hashes before applying
the unchanged hybrid checks.

The mixed S/R/F observer stream exposed an ordinal bug while checking a later
save event: indexing the full marker list treated an interleaved F record as
the requested S. The selector now indexes only S markers; a regression covers
an interleaved R/F sequence. The earlier failures remain in the private
workspace, including `sram-policies-ready-1.json`,
`sram-policies-state-identity-1.json`, incomplete save tasks and menu/reset
attempts. Do not delete or rewrite those results.

## Plan 06-04 execution closeout

Plan 06-04 is complete (2/2 tasks) at implementation commit `d4a8d72f`.
The focused Python suite passes 225 tests with one existing skip, and
`py_compile` succeeds. Both actual policy routes pass at the pinned RetroArch
1.22.2, core, observer, content and native-witness identities. Restore-history
loads the exact captured A state/MEM, restores A, then Undo Load and clean exit
retain/write B; preserve-current loads the same A payload while retaining B
SRAM, then Undo Load and clean exit retain/write B. Each route proves a new
frontend consumes B before writes. The latter remains a hybrid guarantee, not
exact historical continuation. Periodic save separately changes A to B in the
same live frontend at interval one, before exit, then a fresh reader consumes
B. It performs no state operation or external raw writer.

The shared owner waits for two distinct neutral completed startup frames before
guest input and preserves normal QUIT/reap if readiness fails. Native save
completion is tied to a new, fully parsed RASTATE file identity after the S
event; unchanged guest bytes remain acceptable when the file generation
changes. Earlier failed attempts and crash/reset diagnostics remain preserved.
The precise commands, report identities, source references, test count and
limits are in `06-04-SUMMARY.md`. Plan 06-05 and phase-level gates have not
started.
