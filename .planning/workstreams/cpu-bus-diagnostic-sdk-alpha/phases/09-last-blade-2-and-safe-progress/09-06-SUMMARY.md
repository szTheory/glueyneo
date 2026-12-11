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
  tokens: 16000
  tasks: 3
  commits: 40
  plan_head_before: 3bc59ab8e0375064a465c587adcb01593b015d24
  plan_head_after: 10bd19e76e9e0e43f9828f92861e3c385bed2078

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
  - "The post-exit parser now accepts exactly one identical pre-restore load-undo capture at the same boundary; the continuation actual and its strict validator pass on the repaired source."
  - "The SRAM restore-history policy stage exposes a separate seed-path limitation: the live audio-frame snapshot rejects the guest-reset sequence restart at audio-frames; preserved as the remaining blocker, not relaxed."
  - "The reset-epoch rebind (93cdb60e) keys the restart on the record's reset flag, but the real seed log restarts the sequence with reset=0 after [Core] Réinitialisation; the policies failure is unchanged at 23d9ad5e and remains the precise blocker."
  - "The sequence-reset repair (72c47332) detects the seed audio epoch from the sequence returning to 1 without requiring the reset flag; it remains unvalidated by an actual policy run because the 5a1290eb campaign stopped earlier at the continuation per-step frame-row wait."
  - "At 5a1290eb the continuation exporter log contains contiguous audio sequences 1..3424 with no reset; the fixed 2-second per-step FRAMEADVANCE waiter did not observe row 3425 while the process stayed alive. This is a timing miss in the existing waiter, not the sequence-reset parser."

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
        ref: "python3 tools/mvs/qualify_local_lb2.py --mode continuation at 23d9ad5e (pass 109.198 s; strict validator pass 3.336 s)"
        status: pass
      - kind: e2e
        ref: "python3 tools/mvs/qualify_local_lb2.py --mode policies at 23d9ad5e (fail 16.838 s at audio-frames: inconsistent chip frame record; real post-reset row carries reset=0)"
        status: fail
      - kind: e2e
        ref: "python3 tools/mvs/qualify_local_lb2.py --mode input-compatibility/route/audio at 5a1290eb (pass 43.740 s + 0.210 s, 47.058 s + 0.241 s, 140.147 s + 2.015 s; prepare 0.278 s, finalize 2.023 s)"
        status: pass
      - kind: e2e
        ref: "python3 tools/mvs/qualify_local_lb2.py --mode continuation at 5a1290eb (fail 63.686 s at observations: process-local input rows did not reach their fixed boundary; target 3425, complete 3424)"
        status: fail
    human_judgment: true
    rationale: "Input compatibility, route and matched audio pass with strict validators at 5a1290eb. Continuation then fails before pause/state save: the fixed 2-second per-step FRAMEADVANCE waiter observes 3424 of 3425 required rows while the exporter process remains alive; the log has contiguous sequences 1..3424 and no reset. Policies and all five final no-launch validators did not run. The 72c47332 sequence-reset repair is therefore still unvalidated at the actual policy level. A human must authorize a further bounded review/repair of the per-step frame-row wait (or a justified re-run) before continuation, policies and the five final validators can pass."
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

**The paused fresh importer observes its synchronous continuation R restore marker live and derives its boundary from that marker plus the last pre-pause video record. The actual campaign passes input compatibility, route and matched audio with strict validators at 5a1290eb, then stops at the continuation per-step frame-row wait (3,424 of 3,425 rows in the fixed 2-second budget); the sequence-reset seed-audio repair remains unvalidated because policies and all five final validators did not run.**

## Performance

- **Duration:** ~1h 30m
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
- The post-exit parser repair (`c6746028`, regression `2524a856`, provenance rebinds) accepts exactly one identical pre-restore load-undo capture at the same boundary.
- The ordered actual re-acquisition at `5eca318c` passed isolated witness refresh, its public diagnostic metadata, input compatibility, route and matched audio with all strict validators. Continuation advanced past the previous `frontend exited before capture evidence` failure.
- The repaired-source re-run at `6e245e30` passed isolated witness refresh with pin preflight before/after, fresh no-replace manifest allocation, input compatibility (43.9 s), route (47.6 s) and matched audio (139.8 s) with all strict validators, then continuation (105.6 s) and its strict validator (2.3 s). The exporter exited before the fresh importer and the imported container and restored payload matched the capture.
- The SRAM `restore-history` policy stage then failed after 15.5 s at `audio-frames` with `inconsistent chip frame record`: the seed frontend log restarts its audio-frame sequence at 1 after the guest reset, and the live snapshot reader rejects the restart. The failure is preserved; no policy validator or final no-launch validator ran.
- The reset-epoch rebind (`93cdb60e`, with rights rebinds `5d44152a`/`23d9ad5e`) was re-run at `23d9ad5e` on 2026-12-11. The isolated witnesses were refreshed with pin preflight before and after, fresh no-replace manifests were allocated, and the prelaunch guard passed. Input compatibility (43.933 s + 0.313 s strict), route (47.857 s + 0.460 s strict), prepare (0.511 s), matched audio (141.730 s), finalize (2.885 s) and strict audio validator (2.646 s), and continuation (109.198 s + 3.336 s strict) all passed. Policies then failed after 16.838 s at `audio-frames` with `inconsistent chip frame record`. The precise cause is measured: the real seed log restarts its audio sequence at 1 after `[INFO] [Core] Réinitialisation.`, but the post-reset row's `reset` field is `0`; the rebind's `current_epoch_only` restart requires `reset == 1`, so it does not fire. No policy strict validator or final no-launch validator ran.
- The sequence-reset repair (`72c47332`) removed the `reset == 1` requirement and detects the epoch restart from the sequence returning to 1. The ordered re-acquisition at `5a1290eb` on 2026-12-11 refreshed the isolated witnesses with pin preflight before/after (`build/phase09/witness-refresh-09-06-3c4520c0404d43f8add1a579694c47ee/`), allocated fresh no-replace manifests (`local/qualification/phase09/current-20261211T190345Z-dcb75d9917c8.env`) and passed the prelaunch guard (`build/phase09/prelaunch-guard-09-06-c2b7add2385549c0bc4cf65432aedca7/`). Input compatibility (43.740 s + 0.210 s strict), route (47.058 s + 0.241 s strict), prepare (0.278 s), matched audio (140.147 s), finalize (2.023 s) and strict audio validator (2.015 s) all passed. Continuation then failed after 63.686 s at `observations` with `process-local input rows did not reach their fixed boundary`: the exporter log had 3,424 complete rows (sequences 1..3,424, no reset), the per-step waiter required row 3,425, and it did not arrive within the fixed 2-second step budget while the process stayed alive. Policies and all five final validators did not run; the sequence-reset repair remains unvalidated at the actual policy level.

## Task Commits

1. **Task 1: Observe the fresh importer restore marker** - `a93bd06e` (fix), with review-fix commits `1d23ef3b`, `64329a1f`, `4eaa8f96`, `40f9555c`, `5c33e16c` and rights rebinds.
2. **Task 2: Independent review and measured documentation** - `1d23ef3b` (fix/docs), review-fix and rights-rebind commits through `5eca318c`.
3. **Task 3: Re-acquire actual evidence** - `6d5a726c` (docs actual-outcome record), then the post-exit parser repair `c6746028`, generated regression `2524a856`, and provenance rebinds `03f399d9`/`5a6094d9`/`8a351d7f`/`6e245e30`, followed by the repaired-source re-run recorded here.
4. **Task 3 reset-epoch rebind and re-run** - `93cdb60e` (fix) with provenance rebinds `5d44152a`/`23d9ad5e`, then the ordered re-acquisition at `23d9ad5e` recorded here.
5. **Task 3 sequence-reset rebind and re-run** - `72c47332` (fix) with provenance rebinds `a2fcccc8`/`5a1290eb`, then the ordered re-acquisition at `5a1290eb` recorded here. The actual-outcome record is `4295fc9d`, with provenance rebinds `a3594f3d`/`10bd19e7`.

**Plan metadata:** committed separately after this SUMMARY. The measured plan commit count from ledger base `3bc59ab8` to HEAD `10bd19e7` is 40.

## Files Created/Modified

- `tests/libretro/retroarch_smoke.py` - Live marker wait, restore-boundary derivation, identity-bound bounded reads, payload ordinal.
- `tests/libretro/test_retroarch_smoke.py` - Positive/negative/control regressions, channel and ordinal pins, model updates.
- `docs/frontend-continuation.md` - Measured observation channel, boundary derivation, unchanged limits and actual outcome.
- `tests/fixture/rights-manifest.json`, `docs/rights-inventory.md` - Provenance rebinds for the changed files.

## Decisions Made

- **Live channel:** the pinned RetroArch 1.22.2 macOS `verbosity.c` writes log output through `printf` to fully buffered stdout and flushes the owned logfile after each message. The plan's premise that `process-output.log` is the unbuffered channel was inverted by the pinned source; the independent review confirmed this. The live wait uses the flushed logfile and retains `process-output.log` as final evidence.
- **Restore boundary:** the MVS `R` record is a successful-video callback and cannot occur while paused. The boundary is the continuation `R` record (positive executed cycles, completed frames, payload size) plus the last pre-pause MVS video record.
- **Blocker boundary:** the post-exit parser rejects a duplicate pre-restore `S` at the same guest boundary (the explicit startup save plus RetroArch's undo-load capture). This is a pre-existing parser limitation exposed by the repair; it is preserved rather than relaxed inside this bounded plan.
- **Sequence-reset epoch:** the live audio snapshot now treats a return to sequence 1 as the guest-reset epoch boundary for live baseline callers, without requiring the record's `reset` flag. Full-log evidence callers stay strict. This is source-supported by the measured `reset=0` ordering, but it has not yet been validated by an actual policy run because the `5a1290eb` campaign stopped at the continuation per-step frame-row wait.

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

The earlier Task 3 continuation stage at `5eca318c` failed after 127 s at `continuation-observations` with `continuation records are malformed` (`invalid capture boundary`). The retained importer log contains two pre-restore `continuation S` records at the same guest boundary (`224113 6 1216516`): the explicit startup save and RetroArch's undo-load capture. The post-exit parser required strictly advancing captures and rejected the duplicate. That was a pre-existing parser limitation, not a failure to observe the restore marker. The parser repair `c6746028` now accepts exactly one identical load-undo capture at the same boundary, and the repaired-source continuation actual plus its strict validator pass.

The repaired-source re-run at `6e245e30` then reached the SRAM policies stage. `--mode policies` failed after 15.5 s at `audio-frames` with `inconsistent chip frame record`. The private result and seed log show the cause: the `restore-history` seed frontend emits seven audio-frame records (sequences 1-7), then `[Core] Réinitialisation`, then a new audio-frame sequence beginning at 1. The live snapshot reader parses the whole log from sequence 1 and rejects the restart. The failed receipt, private result and retained seed log are preserved (seed log sha256 `aaa86a00...`); no policy strict validator or final no-launch validator ran.

The `5a1290eb` re-run then stopped earlier, at the continuation per-step frame-row wait, before pause or state save. The wrapper `build/phase09/continuation-policies-sampled-76b322713f314d7d81282013400f2096/` records `continuation` exit 1 after 63.686 s and an empty frontend set. The private result (`.../fresh-state-private/phase09-continuation-9527328bc7de42e6ae68c41d/result.json`) records stage `observations`, reason `process-local input rows did not reach their fixed boundary`, with `target_audio_frame_rows: 3425`, `complete_audio_frame_rows: 3424`, `last_complete_audio_sequence: 3424`, `row_wait_entry_budget_ms: 1999`, and `row_wait_reads: 281`. The retained exporter log ends at `mvs V 3424`; sequences are contiguous 1..3424 with no reset, so the sequence-reset parser is not implicated. The process remained alive during the wait. Policies and all five final no-launch validators did not run.

## Blocker and Next Steps

- **Continuation:** accepted at `23d9ad5e`; at `5a1290eb` it failed earlier at `observations` in the fixed 2-second per-step `FRAMEADVANCE` wait (3,424 of 3,425 rows). The failure and all raw evidence are preserved.
- **Blocker:** the `5a1290eb` continuation exporter did not produce row 3,425 within the existing per-step budget while the process stayed alive. The log has contiguous sequences 1..3,424 and no reset; this is a timing miss in the existing waiter, not the sequence-reset parser. The `72c47332` sequence-reset repair therefore remains unvalidated at the actual policy level.
- **Next bounded action:** a human must authorize either (a) a bounded review/repair of the per-step frame-row wait, or (b) a justified re-run under the unchanged schedule and caps. Do not raise `CONTINUATION_IMPORT_FRAME_CEILING` or any other bound, change inputs/VSync/no-focus rules, or weaken a strict validator. After a passing continuation, re-run policies and all five final validators in dependency order.
- **Status:** Plan 09-06 requirements stay empty. FRONT-04 and Phase 09 remain incomplete. Phase 08 publication and Phase 10 dependencies are unchanged.

## Self-Check: PASSED

- Created/modified files exist and are committed.
- Full `test_retroarch_smoke` suite: 407 tests pass (1 skipped) at `5a1290eb`.
- Isolated witness refresh at `5a1290eb`: pass with pin preflight before/after and validated metadata (`build/phase09/witness-refresh-09-06-3c4520c0404d43f8add1a579694c47ee/`; source content `21a8a924...`, Debug, sanitizer NONE).
- Fresh no-replace overlay: `local/qualification/phase09/current-20261211T190345Z-dcb75d9917c8.env`.
- Prelaunch guard at `5a1290eb`: pass (available/on-console/unlocked, zero RetroArch, strict manifests, empty roots, pins) — `build/phase09/prelaunch-guard-09-06-c2b7add2385549c0bc4cf65432aedca7/`.
- `python3 tools/verify_playable.py --check-docs`: Phase 04 documentation gate passed after the actual-outcome record and provenance rebinds.
- Independent review final disposition: APPROVE (observation transport); the reset-epoch and sequence-reset repairs are recorded with their measured limitations.
- Actual re-acquisition at `5a1290eb`: input compatibility, route and matched audio pass with strict validators; continuation fails at `observations` in the fixed 2-second per-step wait (3,424 of 3,425 rows) with the exact failure preserved; policies and all five final validators did not run.
- No frontend process remains after the actual run.
