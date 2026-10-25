# Plan 05-04 checkpoint: execution complete; phase verification pending

**Status:** Plan 05-04 execution is complete. The current selected-media
acceptance command passed every predicate. Phase 05 verification remains a
separate named step.

## Current bound result

The focused debug repair is closed. Capture now waits for the adapter's bounded
720-successful-video-frame checkpoint instead of relying on host delay. Logger
acquisition moved to `retro_init`, so post-load metadata environment probes do
not erase readiness/fault diagnostics. Two changed-app runs emitted all six
checkpoints and exited zero; both bound captures were privately inspected as
recognizable selected titles. First OCR result: pass. Second OCR result:
unknown, retained unchanged. Exact screenshot frame remains unmeasured beyond
the successful-video lower bound. A current-revision
`python3 tools/mvs/qualify_local_boot.py --acceptance --frontend` run then passed
all five predicates and the derived overall acceptance, including selected
import, guest execution, actual frontend, recognizable title and exact identity. Its capture and identity
record remain ignored locally. The earlier black capture and second debug OCR
`unknown` remain preserved. This is completed Plan 05-04 execution evidence,
not Phase 05 acceptance.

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
- The current security register reconciles all 16 rows as closed. Both its
  normal validator and `--require-closed` pass after the current acceptance
  result closed T-05-169.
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
after that correction. This execution then passed current full CTest 67/67,
SDK ASan/UBSan 15/15 and all five selected-acceptance predicates with overall
acceptance `pass`. The earlier
failures and second debug OCR unknown remain preserved. See the
[resolved debug session](../../../../debug/resolved/phase05-retroarch-black.md).

Next user-controlled named command:

`$gsd-verify-work 05 --ws first-playable-game`

Plan05-04 is complete. Phase05 remains incomplete until the separate named
verification step; no Phase06 work or shipping is included here.

## Historical diagnostic route (completed)

The focused repair used this named step and it is resolved:

`$gsd-debug "Phase 05: native title succeeds; current RetroArch capture is black" --ws first-playable-game`

The historical debug report records its original discrepancy and resolution.
The next step is Phase05 verification, not another execution or debug session.
