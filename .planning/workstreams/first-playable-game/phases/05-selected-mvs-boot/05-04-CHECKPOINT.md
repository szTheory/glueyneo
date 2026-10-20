# Plan 05-04 checkpoint: focused frontend capture repair closed

**Status:** Plan 05-04 is incomplete. The current selected-media frontend/title
acceptance closeout remains pending, so this checkpoint does not substitute for its
required outcome, a completed plan summary, Phase 05 verification, or GAME-02
acceptance.

## Current bound result

The focused debug repair is closed. Capture now waits for the adapter's bounded
720-successful-video-frame checkpoint instead of relying on host delay. Logger
acquisition moved to `retro_init`, so post-load metadata environment probes do
not erase readiness/fault diagnostics. Two changed-app runs emitted all six
checkpoints and exited zero; both bound captures were privately inspected as
recognizable selected titles. First OCR result: pass. Second OCR result:
unknown, retained unchanged. Exact screenshot frame remains unmeasured beyond
the successful-video lower bound. This is debug evidence, not completed plan,
GAME-02, or phase acceptance. Raw captures and identities remain ignored locally.

## Preserved pre-repair failures

The pre-repair bounded run through the installed pinned RetroArch route reported
selected import `pass`, native guest `pass`, selected identity `pass`, actual
frontend load/frame/exit `pass`, recognizable title `fail`, and overall
acceptance `fail`. The app log contained the expected load marker, the process
exited with code zero, and reported software-frame geometry was 320x224. The
capture made through the existing software screenshot hotkey was all black.
Its frame boundary is unmeasured. Raw captures, identities, command arguments,
and reports remain under ignored local storage and are not included here.

A separate native no-input run reached its 600-frame boundary and produced a
recognizable title frame. That boundary includes the BIOS checkpoint prelude and
is not equivalent to RetroArch's screenshot timing. A headless libretro
consumer also completed 600 `retro_run` calls with 600 valid 320x224 video
callbacks and a clean unload; that test does not establish the nonblack content
seen by RetroArch.

Earlier bounded frontend routes are retained as failures: RetroArch's software
automatic screenshot path crashed in its screenshot conversion code; the
documented GPU screenshot route exited cleanly but returned an all-black
capture; the current normal-quit software-hotkey route also exited cleanly with
an all-black capture. No further capture-mode attempts are planned without a
new, evidence-based diagnosis. A prior live title observation and an older
capture are historical corroboration only; neither is bound to the latest
runtime/capture and neither establishes this acceptance result.

## Checks and review

- The full owned-debug public CTest suite passed 67/67 before the final
  test-observation wording and SDK-sanitizer harness corrections. The affected
  current frontend smoke test passed 1/1 after those changes.
- The final current SDK ASan/UBSan filter passed 15/15, including the board,
  importer contract/mutation/failure, consumer, public-guest, and fuzz-corpus
  cases. The temporary importer now uses `GLUEYNEO_SDK_SANITIZER`, matching the
  configuration of the linked zlib archive.
- Independent review found no actionable implementation findings and confirmed
  that manual visual review cannot override a black frame, fault, or identity
  failure.
- The current security register reconciles 16 rows with one blocking high
  finding, T-05-169. Its normal validator passes; `--require-closed` correctly
  remains blocked by that single open finding.
- The public-content scanner passed on changed public files and task history
  since the plan base with zero findings; the private-path sink regressions
  passed 32/32.
- The privacy audit found no captures, screenshots, recordings, media archives,
  or private reports staged or present in task history. Local capture, report,
  and JUnit destinations are ignored. The three protected user-edited planning
  files remain byte-identical and unstaged.

## Debug closeout and continuation

The repair passed focused CTest 3/3 and Python smoke regressions 93/93. Recorded
earlier evidence includes ASan/UBSan callbacks 2/2, logger revert/reconfirm,
independent rereview without remaining findings, and full CTest 67/67 begun
before the final incremental-log-reader correction; affected checks were rerun
after that correction. Original failures above and the second OCR unknown are
preserved. No further machine repeat or human checkpoint is needed for this
focused repair. See the [resolved debug session](../../../../debug/resolved/phase05-retroarch-black.md).

Next user-controlled named command:

`$gsd-execute-phase 05 --ws first-playable-game`

Resume remaining Plan05-04 checks, evidence reconciliation and formal security
disposition. Plan05-04 and Phase05 remain incomplete. No summary or named
verification was produced by this debug closeout. Once execution is complete,
pause before `$gsd-verify-work 05 --ws first-playable-game`.

## Historical diagnostic route (completed by this repair)

Recommended next named step, after this execution checkpoint:

`$gsd-debug "Phase 05: native title succeeds; current RetroArch capture is black" --ws first-playable-game`

This opens a focused diagnosis of the discrepancy below. It does not restart
planning or qualification accounting. After the repair, resume the existing
Phase05 execute step; named verification still follows completed execution.

Resume Plan 05-04 within the same authorized execute step. First distinguish
core video output from the frontend's screenshot/presentation path using the
existing libretro callback and frontend seams on the same selected runtime:
measure a bounded private pixel summary at `retro_video_refresh` and compare it
with the already-retained black screenshot, without publishing pixel data. If
the callback frame is nonblack, investigate RetroArch's software presentation
and screenshot conversion path; if the callback itself is black, compare its
MVS renderer state and start/frame schedule with the passing native title
boundary. Preserve the present black result and fault/load checks. Make a
specific code or test change before another actual app run, then bind any new
capture to that exact invocation. Do not mark the title predicate as unknown or
resolve it manually while the current explicit black-frame failure remains.

After this plan actually meets its title criterion and remaining plan checks,
the next named GSD step is
`$gsd-verify-work 05 --ws first-playable-game`. Phase 06 and shipping remain
unstarted.
