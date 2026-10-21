---
phase: 06-active-title-control
plan: "04"
status: incomplete
checkpoint: focused-debug-required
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

## Reproduced remaining failures

1. **Foreground ownership can change during execution.** A private trace confirms
   the freshly owned frontend was foreground for coin/start and a different
   application was foreground before the later scene-entry input. That input
   never appeared in sampled masks; the collector eventually rejected exhausted
   observations. Focus is currently set once before readiness, without later
   readback. Do not infer that submitted keyboard events reached the guest.
2. **The config byte-equality guard rejects a serialized configuration.** A bounded
   private launch/pre-quit/post-quit comparison proves the file expanded before
   quitting while `config_save_on_exit` remained false. All explicitly requested
   non-path settings were preserved. The screenshot destination was abbreviated
   to an equivalent home-relative path; history destination differed and needs
   isolation review. The current byte guard correctly remains a non-pass until
   a reviewed settings/ownership check accounts for observed serialization.
   [Pinned RetroArch quit source](https://github.com/libretro/RetroArch/blob/69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576/retroarch.c#L8578-L8672) respects the false exit-save flag, so the exact
   writer remains unknown; do not claim unconditional exit saving.
3. An earlier calibration stopped with a guest fault before active entry; it
   contained no sampled Coin transition. The trace cannot establish that Coin
   was posted, or identify the guest's first failing operation. Preserve that
   failure separately from the confirmed foreground-loss and serialization cases.

All reports, exact inputs, schedules, hashes, paths and images remain ignored
locally. The second focus probe corrected a syntax error in the first private
read-only probe; its failed readback was not treated as a permission result.
No actual frontend calibration has completed all ten cases, no frontend contract
is frozen, and no fresh frontend aggregate has passed. Final native pairs must
run again after the final canonical contract is frozen. Prior native acceptance
remains its recorded point-in-time evidence.

## Recovery route

The capture synchronization deviation reached the installed automatic-repair
limit after bounded profiling and reviewed repairs. Escalate the remaining
input/configuration issues through the installed debug workflow; this is a
per-repair escalation, not the retired lifetime observation quota. Do not relax
mask, temporal, identity, pixel or aggregate acceptance gates.

Next named command:

`$gsd-debug Phase06 Plan04 frontend focus loss and configuration serialization --ws first-playable-game`

Use the latest ignored config/focus report indexes listed in the private
`phase06-plan04-recovery-index.json`. Diagnose exact foreground transitions and
configuration mutation before choosing a minimal repair. Then rerun focused
regressions and independent review, complete/freeze frontend calibration, and
run ten fresh native plus ten fresh actual frontend cases at the final identity.
Resume `$gsd-execute-phase 06 --ws first-playable-game` to finish Plan04 and
execution gates. Only then propose the separate named
`$gsd-verify-work 06 --ws first-playable-game`.
