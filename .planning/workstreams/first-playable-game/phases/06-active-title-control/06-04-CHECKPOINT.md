---
phase: 06-active-title-control
plan: "04"
status: incomplete
checkpoint: foreground-recovered-historical-cause-unknown
source_head: 3544057a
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

At the preceding debug boundary no frontend calibration had completed ten cases.
The continuation below records the later complete calibration and its failed
projectile predicates. The frontend contract remains unfrozen, and no fresh
frontend aggregate has passed. Final native pairs must
run again after the final canonical contract is frozen. Prior native acceptance
remains its recorded point-in-time evidence.

## Execute continuation after the host debug step

The user resumed the execute step. Current native source identity was rebound
without changing the frozen scene origin or native schedule. One actual frontend
calibration completed ten invocations and sixty valid capture intervals; sampled
input traces and temporal alignment passed. Scene, left, right and scroll
predicates passed. Projectile, combined and release predicates failed;
composition remained unknown, and the overall verdict failed. This is a complete
failed calibration, not frozen acceptance. The report remains private.

Only capture windows were retimed within the existing schedule compatibility
bound to observe short projectile flight; controls and pixel thresholds stayed
unchanged. The next attempt stopped on its third invocation at input acquisition.
Subsequent attempts retained incomplete reports and unknown predicates.

The continuation added bounded foreground PID readback polling and deferred
initial activation until the first guest key after READY. RED/GREEN commits are
`541287c1`/`82165a1b` and `4fc99825`/`23c1d836`. The standalone frontend suite
reported132 tests with one existing callback-executable skip. Independent focused
review found no confirmed runtime defect; a stale context-entry docstring was
corrected at closeout. Direct child-exit and persistent Carbon-error polling
coverage were noted as nonblocking review gaps, not proven defects.

The latest actual attempt still failed foreground acquisition after READY.
Controlled checks reported an alive owned process, successful activation request
acknowledgment and a nonmatching foreground PID. System Events, AppKit and
LaunchServices attempts did not establish foreground ownership. The cause is
unresolved: a locked desktop or missing authorization has not been established.
A later read-only desktop accessibility check succeeded and the app inventory
showed RetroArch stopped; that does not prove that a newly launched owned window
can become foreground. No input/capture assertion is approved by this check.

Fresh registered affected CTest passed4/4 in31.55 seconds at the final behavioral
source. Earlier full public and sanitizer receipts remain point-in-time evidence;
whole-phase hooks, security closure and goal verification have not run for this
incomplete plan. No SUMMARY is created. All failed reports and exact local
identities remain private and retained.

## Recovery route

### Current bounded debug evidence

Two bounded source-bound owned launches completed under the unchanged maintained
implementation during focused debug. The first completed in53.36s; independent
Carbon and System Events observations agreed that the newly owned frontend
acquired foreground. The second completed in52.34s through the direct maintained
path without those probes or an extra focus wrapper. Both validated all requested
complete sampled masks, six capture intervals and the exact configuration guard.
The second retained247 observations. These diagnostics exercised the
READY/acquisition/prelude path used by calibration; they did not evaluate the
retimed frontend schedule or gameplay predicates.

Current foreground acquisition is therefore available. The historical failure's
cause remains unknown, and no runtime/test repair was applied in this debug step.
Earlier failures remain retained. Do not attribute recovery to a lock, permission
change, timing probe or code fix. The unresolved debug record is
[phase06-owned-foreground.md](../../../../debug/phase06-owned-foreground.md).
Independent focused review found no confirmed code defect or divergence in the
shared launch/acquisition path. It confirmed that a single-scene result does not
establish ordered multi-case calibration or acceptance.

The current two-run checker passed all eight checks for each invocation. Direct
frontend Python tests ran132 cases with one helper skip. Registered frontend
CTest passed1/1 in9.11s after building its existing original-guest helper target;
the preceding missing-helper failure is retained. Private-path and runner CTest
checks passed individually within a combined command whose120s outer cap then
expired before the frontend check completed. Do not label that combined command
a passing suite. No maintained runtime or test source changed.

The historical route below records why debugging began. The user selected saving
the debug session unresolved; it remains at the active path for later investigation.
The next named command is
`$gsd-execute-phase 06 --ws first-playable-game` to resume incomplete Plan04.
On recurrence, capture independent foreground/process observations during the
failing invocation before changing activation logic. Preserve the PID guard,
configuration equality and all causal/pixel/identity/temporal criteria.

### Historical route into this debug step

Plan06-04 and Phase06 remain incomplete, with Plans01–03 complete. The executor
returned a blocking-human precondition checkpoint because the owned frontend
could not acquire foreground input. Its suggested unlocked-desktop explanation
remains a hypothesis; do not present it as a measured cause or ask for a blanket
approval to override failed PID readback. The installed execute-phase checkpoint
contract requires surfacing this gate rather than auto-approving it.

After repeated focus repairs did not restore the actual path, the concrete next
named step is bounded diagnosis:

`$gsd-debug Phase06 Plan04 owned frontend foreground acquisition --ws first-playable-game`

Distinguish the current host/session condition from an automation defect using
one bounded owned launch before repeating a full calibration. Preserve the
foreground check, all causal/pixel/identity/temporal criteria and failed results.
When focus is established, resume execute-phase to finish frontend calibration,
freeze exact reviewed references, run fresh native and actual frontend pairs at
the final canonical identity, and finish execution gates. Named verify-work,
Phase07 and shipping remain unstarted.
