---
phase: 09-last-blade-2-and-safe-progress
plan: "06"
subsystem: testing
tags: [retroarch, libretro, continuation, restore-marker, qualification]

requires:
  - phase: 09-last-blade-2-and-safe-progress
    provides: "09-05 process-local continuation transport and the measured 1b83e438 observation failure"
provides:
  - "Live fresh-importer restore-marker observation on the flushed owned logfile"
  - "Restore boundary from the synchronous continuation R marker plus the last pre-pause MVS video record"
  - "Generated positive, buffered-mirror, old-failure control, channel-identity and ordinal regressions"
  - "Independent review disposition and measured observation-channel documentation"
affects: [09-last-blade-2-and-safe-progress, 10]

actuals:
  tokens: 9200
  tasks: 3
  commits: 19

tech-stack:
  added: []
  patterns:
    - "Read a paused frontend's synchronous core marker from the flushed owned logfile, not the buffered macOS stdout mirror"
    - "Bind a restore marker to a pre-pause video boundary and to the payload at the same restore ordinal"

key-files:
  created: []
  modified:
    - tests/libretro/retroarch_smoke.py
    - tests/libretro/test_retroarch_smoke.py
    - docs/frontend-continuation.md
    - tests/fixture/rights-manifest.json
    - docs/rights-inventory.md

key-decisions:
  - "The pinned RetroArch 1.22.2 macOS build writes log lines to buffered stdout and flushes the owned logfile per message; the live wait reads the logfile, and process-output.log stays final evidence."
  - "A paused importer cannot emit an MVS R video record; the restore boundary uses the synchronous continuation R marker plus the last pre-pause MVS video record."
  - "The post-exit parser's duplicate same-boundary pre-restore S is preserved as a blocker, not relaxed inside this bounded observation repair."

requirements-completed: []

coverage:
  - id: D1
    description: "Live fresh-importer restore-marker observation and source-supported restore boundary"
    verification:
      - kind: unit
        ref: "tests/libretro/test_retroarch_smoke.py#ContinuationRestoreBoundaryTests"
        status: pass
    human_judgment: false
  - id: D2
    description: "Independent review of the changed observation transport"
    verification:
      - kind: manual_procedural
        ref: "build/phase09/09-06-independent-review/codex6.out (final disposition APPROVE)"
        status: pass
    human_judgment: false
  - id: D3
    description: "Ordered actual re-acquisition on the repaired source"
    verification:
      - kind: e2e
        ref: "python3 tools/mvs/qualify_local_lb2.py --mode continuation"
        status: fail
    human_judgment: true
    rationale: "The observation repair advanced past the prior failure, but the post-exit parser rejects a pre-existing duplicate same-boundary pre-restore capture. A human must authorize the next bounded parser repair."
  - id: D4
    description: "Measured observation-channel and actual-outcome documentation"
    verification:
      - kind: other
        ref: "python3 tools/verify_playable.py --check-docs"
        status: pass
    human_judgment: false

duration: 1h 15m
completed: 2026-12-11
status: halted
---

# Phase 09 Plan 06: Fresh importer restore observation repair Summary

**The paused fresh importer now observes its synchronous continuation R restore marker live and derives its boundary from that marker plus the last pre-pause video record; the actual continuation run advanced past the previous capture-evidence failure and stopped at a pre-existing post-exit parser duplicate-capture limitation.**

## Performance

- **Duration:** ~1h 15m
- **Started:** 2026-12-11
- **Completed:** 2026-12-11
- **Tasks:** 3 attempted (2 complete, 1 blocked at actual re-acquisition)
- **Files modified:** 5 (3 declared, plus rights provenance rebinds)

## Accomplishments

- The fresh importer no longer waits for an MVS `R` video callback that a paused frontend cannot emit. It waits for the core's synchronous `continuation R <size> <completed_frames> <executed_cycles>` marker and binds the restore boundary to that marker plus the last pre-pause MVS video record.
- The live wait reads the owned logfile, which the pinned frontend flushes after each log message. The child's macOS stdout mirror is fully buffered and is retained as final evidence only; a marker present only in that mirror does not satisfy the live wait.
- The restore payload and pre-suffix frame guard are bound to the same verified channel identity and restore ordinal; replacement, truncation, missing-path and non-regular/oversized channels fail closed.
- Generated regressions cover the live marker arriving during the wait, the buffered-mirror-only control, the old paused/MVS-R failure, boundary derivation, prior-restore fail-fast, identity binding and channel pins.
- Independent Codex review ran six passes; accepted findings (buffered channel, marker/payload ordinal, identity binding, missing bound path) were fixed and the final disposition is APPROVE.
- The ordered actual re-acquisition at `5eca318c` passed isolated witness refresh, its public diagnostic metadata, input compatibility, route and matched audio with all strict validators. Continuation advanced past the previous `frontend exited before capture evidence` failure.

## Task Commits

1. **Task 1: Observe the fresh importer restore marker** - `a93bd06e` (fix), with review-fix commits `1d23ef3b`, `64329a1f`, `4eaa8f96`, `40f9555c`, `5c33e16c` and rights rebinds.
2. **Task 2: Independent review and measured documentation** - `1d23ef3b` (fix/docs), review-fix and rights-rebind commits through `5eca318c`.
3. **Task 3: Re-acquire actual evidence** - `6d5a726c` (docs actual-outcome record) plus rights rebinds.

**Plan metadata:** committed separately after this SUMMARY.

## Files Created/Modified

- `tests/libretro/retroarch_smoke.py` - Live marker wait, restore-boundary derivation, identity-bound bounded reads, payload ordinal.
- `tests/libretro/test_retroarch_smoke.py` - Positive/negative/control regressions, channel and ordinal pins, model updates.
- `docs/frontend-continuation.md` - Measured observation channel, boundary derivation, unchanged limits and actual outcome.
- `tests/fixture/rights-manifest.json`, `docs/rights-inventory.md` - Provenance rebinds for the changed files.

## Decisions Made

- **Live channel:** the pinned RetroArch 1.22.2 macOS `verbosity.c` writes log output through `printf` to fully buffered stdout and flushes the owned logfile after each message. The plan's premise that `process-output.log` is the unbuffered channel was inverted by the pinned source; the independent review confirmed this. The live wait uses the flushed logfile and retains `process-output.log` as final evidence.
- **Restore boundary:** the MVS `R` record is a successful-video callback and cannot occur while paused. The boundary is the continuation `R` record (positive executed cycles, completed frames, payload size) plus the last pre-pause MVS video record.
- **Blocker boundary:** the post-exit parser rejects a duplicate pre-restore `S` at the same guest boundary (the explicit startup save plus RetroArch's undo-load capture). This is a pre-existing parser limitation exposed by the repair; it is preserved rather than relaxed inside this bounded plan.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] The plan's unbuffered process-output premise was inverted**
- **Found during:** Task 1 measurement and Task 2 review.
- **Issue:** Pinned RetroArch 1.22.2 on macOS writes log lines to buffered stdout (`printf`, no flush) and flushes the owned logfile per message; `process-output.log` strands a paused tail. The existing `buffered_mirror` regression already encoded this.
- **Fix:** Live marker and frame-guard reads use the flushed owned logfile; `process-output.log` remains final evidence. The plan's headline truth (observe the marker while alive) is preserved.
- **Files modified:** `tests/libretro/retroarch_smoke.py`, `tests/libretro/test_retroarch_smoke.py`, `docs/frontend-continuation.md`
- **Verification:** Generated controls plus the independent review's final APPROVE.
- **Committed in:** `a93bd06e`, `1d23ef3b`

**2. [Rule 2 - Missing Critical] Marker/payload and identity binding**
- **Found during:** Task 2 independent review.
- **Issue:** An earlier `R`/payload could satisfy a later marker, and the identity check and read were separate, allowing a replacement race.
- **Fix:** Capture the prior-restore count, require a new marker, read the payload at the same ordinal, return the identity of the descriptor that supplied the bytes, and fail closed on missing/replaced/truncated channels.
- **Files modified:** `tests/libretro/retroarch_smoke.py`, `tests/libretro/test_retroarch_smoke.py`
- **Verification:** Focused regressions and the final APPROVE.
- **Committed in:** `64329a1f`, `4eaa8f96`, `40f9555c`, `5c33e16c`

**3. [Rule 3 - Blocking] Owner-only catalog check required umask 077**
- **Found during:** Task 3 first actual attempt.
- **Issue:** RetroArch inherited the caller's umask 022 and created `core_info.cache` group/world-readable, which the existing owner-only catalog check rejected at stage `identity`.
- **Fix:** Re-ran the ordered campaign under umask 077 with fresh no-replace roots; the failed umask-022 receipt is preserved.
- **Files modified:** none (execution context only)
- **Verification:** The re-run passed compatibility, route and audio.

## Issues Encountered

The Task 3 continuation stage failed after 127 s at `continuation-observations` with `continuation records are malformed` (`invalid capture boundary`). The retained importer log contains two pre-restore `continuation S` records at the same guest boundary (`224113 6 1216516`): the explicit startup save and RetroArch's undo-load capture. The post-exit parser requires strictly advancing captures and rejects the duplicate. This is a pre-existing parser limitation, not a failure to observe the restore marker; the run reached the post-exit parser only because the repair worked. The failed receipt, private result and 3.1 MB retained log are preserved. No SRAM policy or final no-launch validator ran.

## Blocker and Next Steps

- **Blocker:** duplicate same-boundary pre-restore `continuation S` in the fresh importer log; the strict post-exit parser rejects it.
- **Next bounded repair:** recognize the undo-load capture (or avoid it) with a generated regression and independent review, then re-run the ordered actual re-acquisition from input compatibility.
- **Status:** Plan 09-06 requirements stay empty. FRONT-04 and Phase 09 remain incomplete. Phase 08 publication and Phase 10 dependencies are unchanged.

## Self-Check: PASSED

- Created/modified files exist and are committed.
- Full `test_retroarch_smoke` suite: 402 tests pass (1 skipped).
- `python3 tools/verify_playable.py --check-docs`: Phase 04 documentation gate passed.
- Independent review final disposition: APPROVE.
- No frontend process remains after the actual run.
