---
phase: 06-active-title-control
plan: "04"
status: incomplete
checkpoint: host-debug-complete-resume-execution
source_head: 9f4bce03
requirements_completed: []
---

# Phase 06 Plan 04 execution checkpoint

Plans 06-01, 06-02 and 06-03 are complete. Plan 06-04 is incomplete;
GAME-03/GAME-04 remain pending. No Plan04 SUMMARY or whole-phase completion
claim is created. Named verification, Phase07 and shipping have not started.

## Implemented and checked

Task06-04-01 has the opt-in original guest → sampled complete mask → guest
pixels → successful video → strict collector/binder chain. Diagnostics remain
OFF by default. Independent adapter, collection and binding reviews are recorded
in [06-04-REPAIR-REVIEW.md](06-04-REPAIR-REVIEW.md).

Task06-04-02 has actual frontend dispatch, calibration/freeze validation and
fresh paired acceptance tooling. Config launch snapshots and bounded immutable
PNG snapshots are committed. The final focused frontend CTest passed; its31
focused cases include the original C trace and changing/stale/truncated/CRC,
chunk ordering, cleanup and identity controls. A bounded actual diagnostic
captured all six frames within the existing per-capture width bound and sampled every
scheduled complete mask. This is exploratory evidence, not paired acceptance.

Task06-04-03 current-source full public integration passed73/73 in126.93 seconds,
recorded in VALIDATION.md. Earlier affected
SDK sanitizer checks passed5/5 with no diagnostic. Later changes affect only
host Python; they do not change those tested C runtime paths. Final whole-phase
hooks and goal verification await completion of the private acceptance task.

## Retained failures and completed host repair

1. **Foreground ownership can change during execution.** A private trace confirms
   the freshly owned frontend was foreground for coin/start and a different
   application was foreground before the later scene-entry input. That input
   never appeared in sampled masks; the collector eventually rejected exhausted
   observations. The diagnosed implementation set focus once before readiness,
   without later readback. The repaired active lane checks ownership before
   presses, reacquires foreground when needed, reasserts held state and targets
   the live child PID. Failed readback remains an explicit non-pass.
2. **The config byte-equality guard rejects a serialized configuration.** A bounded
   private launch/pre-quit/post-quit comparison proves the file expanded before
   quitting while `config_save_on_exit` remained false. All explicitly requested
   non-path settings were preserved. The screenshot destination was abbreviated
   to an equivalent home-relative path; history destination differed and needs
   isolation review. Focused debug identified the startup asset-extraction
   completion callback as the unconditional save path. Unused extraction is now
   disabled; explicit playlist and built-in directories prevent legacy history
   migration. Requested destinations are validated before hash projection, and
   the strict byte guard remains unchanged.
   [Pinned RetroArch quit source](https://github.com/libretro/RetroArch/blob/69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576/retroarch.c#L8578-L8672) respects the false exit-save flag, so the exact
   observed writer was independent of exit saving; the original failed evidence
   remains retained.
3. An earlier calibration stopped with a guest fault before active entry; it
   contained no sampled Coin transition. The trace cannot establish that Coin
   was posted, or identify the guest's first failing operation. Preserve that
   failure separately from the confirmed foreground-loss and serialization cases.

All reports, exact inputs, schedules, hashes, paths and images remain ignored
locally. The second focus probe corrected a syntax error in the first private
read-only probe; its failed readback was not treated as a permission result.
The final source-bound host diagnostic completed in 54.63 seconds: intentional
foreground loss was recovered, every scheduled mask was sampled and six captures
passed the existing bounds with exact configuration bytes preserved. A separate
effective-setting serialization probe preserved all 38 requested settings.
Affected registered CTest passed4/4; the standalone frontend suite ran130 tests
with one expected callback-executable skip. Two original-source behavioral
regressions fail before the repair and pass after it. Independent final focused
review found no confirmed defects. This closes only the measured host defects;
no user visual signoff or gameplay acceptance occurred.

A later manager check retained three affected tests passing and one frontend
test failure: the timeout-cleanup fixture had not started before its operational
deadline. A deterministic delayed-start reproduction exposed the test's missing
readiness precondition; the original manager child delay versus early-exit cause
remains unknown. The test now bounds startup separately, deliberately starts
slowly, and still requires the unchanged real timeout and absence of survivors.
Removing readiness fails its regression. The final fresh affected CTest passed4/4
in32.56 seconds, separately from the retained failed result. This test-only change
does not alter the source-bound actual frontend diagnostic.

No actual frontend calibration has completed all ten cases, no frontend contract
is frozen, and no fresh frontend aggregate has passed. Final native pairs must
run again after the final canonical contract is frozen. Prior native acceptance
remains its recorded point-in-time evidence.

## Recovery route

The focused debug repair is complete for the measured host defects. Its public
regressions, actual pinned-frontend diagnostic and independent review are
recorded in the debug session and [repair review](06-04-REPAIR-REVIEW.md).
Do not relax mask, temporal, identity, pixel or aggregate acceptance gates.

Next named command:

`$gsd-execute-phase 06 --ws first-playable-game`

Resume Plan04 by completing/freezing frontend calibration, then run ten fresh
native plus ten fresh actual frontend cases at the final identity and finish
the remaining execution gates. Failed diagnostics remain preserved; the host
repair does not substitute for these acceptance cases. This command is proposed,
not started by the debug step. Only after Plan04 execution completes propose the separate named
`$gsd-verify-work 06 --ws first-playable-game`.
