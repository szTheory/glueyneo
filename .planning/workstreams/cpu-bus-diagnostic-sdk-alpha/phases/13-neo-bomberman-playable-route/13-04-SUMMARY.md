---
phase: 13-neo-bomberman-playable-route
plan: "04"
subsystem: emulation-harness
tags: [neo-bomberman, actual-run, retroarch, video-evidence, audio-evidence, deterministic-replay]
dependency_graph:
  requires:
    - phase: 13-neo-bomberman-playable-route
      plan: "03"
      provides: full 3601-mask deterministic replay, first-fault ledger parser and HEAD-built observation core
    - phase: 13-neo-bomberman-playable-route
      plan: "02"
      provides: bounded Neo Bomberman driver and the prepared 3600-frame schedule
    - phase: 13-neo-bomberman-playable-route
      plan: "01"
      provides: ORI.L and PC-indexed OR route blockers cleared, native first-fault ledger
  provides:
    - user-confirmed actual RetroArch route to a controllable in-game playfield with start_observed true
    - coherent 320x224 video evidence (boot, tutorial, story intro and two in-game playfield captures with measurable movement change)
    - non-silent 48 kHz stereo PCM plus advancing chip counters over the in-game sound window
    - path-free actual receipt and evidence summary bound to the prepared primary schedule
    - deterministic replay agreement on schedule, core and content identities with no fault
  affects: [13-neo-bomberman-playable-route, 14-generalized-cpu-board-coverage]

actuals:
  tokens: 4427
  tasks: 3
  commits: 0
  plan_head_before: cc4a1767cc87ba3b6c3cbb8774ac4e3dad21a948
  plan_head_after: ec61849baf0ae079a11bad9ab2733215b1dc3e0c

tech-stack:
  added: []
  patterns:
    - user-confirmed host-readiness record freshness-bound to 10 minutes before any foreground launch
    - one actual process-local BSV route plus one frontend-free deterministic replay bound to the same prepared schedule
    - path-free receipt comparison over canonical schedule/core/content digests

key-files:
  created: []
  modified: []

key-decisions:
  - "The actual run and the deterministic replay both bind to the one prepared 3601-mask schedule and the HEAD-built observation core; no calibration run or calibration schedule was used."
  - "The route schedule was extended from 1800 to 3600 active frames after the verifier found that no capture had landed on a controllable playfield. The extended schedule adds an A press at frame 2000 (skipping the story intro) and moves the movement/bomb windows to 2400/2700/3000, so captures at +3000, +3060 and +3400 land on the Level 1 playfield."
  - "A sixth capture at +3060, immediately after the final right+bomb window, evidences the bomb detonation at the placement position; the +3000/+3400 pair evidences character movement. The earlier passing five-capture run is preserved under build/phase13/superseded/playfield-5captures/ and is not relabeled as current."
  - "The actual run was regenerated after the code-review timing correction (ORI.L #imm,Dn 14 -> 16 MC68000 clocks). The pre-fix actual receipt, captures and replay are preserved under build/phase13/failed-attempts/pre-timing-fix/; the no-playfield attempt is preserved under build/phase13/failed-attempts/attempt-2-no-playfield/. Neither is relabeled as current."
  - "The non-empty PCM recording is the padded56 RIFF/WAVE file under captures/recordings (despite its .mkv name); the 56-byte frontend-audio-callback.wav is the allowed empty startup segment, and the selector requires exactly one non-empty recording."
  - "The full replay produced no fault, so no first-fault site was appended to the Phase 14 ledger."

requirements-completed: [PLAY-04]

coverage:
  - id: D1
    description: "The host was user-confirmed unlocked and available before each launch; the final readiness record was written at 2026-12-15T17:20:52Z and the driver refused launch unless the record was fresh and the session unlocked."
    requirement: PLAY-04
    verification:
      - kind: integration
        ref: "build/phase13/host-readiness.json + qualify_local_neobomberman._load_readiness/_session_screen_locked"
        status: pass
    human_judgment: true
  - id: D2
    description: "One actual RetroArch run reached the Level 1 playfield with start_observed true, six 320x224 RGB captures, an early non-black frame, six distinct captures, a bomb detonation at the placement position at +3060 and a measurable in-game movement change between the +3000 and +3400 playfield captures."
    requirement: PLAY-04
    verification:
      - kind: integration
        ref: "build/phase13/neobombe-actual-receipt.json video predicates + retained playfield captures"
        status: pass
    human_judgment: false
  - id: D3
    description: "The actual run retained non-silent 48 kHz stereo PCM (4,042,063 frames, 6,419,496 nonzero samples, peak 9514) and advancing chip counters over the 2700..3300 origin-relative sound window (601 rows, ADPCM-A register writes 49)."
    requirement: PLAY-04
    verification:
      - kind: integration
        ref: "padded56 WAV parse + frontend_audio_evidence_is_valid + parse_frontend_audio_frames over the retained chip log"
        status: pass
    human_judgment: false
  - id: D4
    description: "The deterministic replay of the same prepared schedule reached schedule-end with 3601/3601 frames, a null fault_line and a 64-hex final-state hash; the actual and replay receipts share schedule/core/content digests (final core 5f7e0d84…)."
    requirement: PLAY-04
    verification:
      - kind: integration
        ref: "tools/mvs/replay_route.py replay -> build/phase13/neobombe-replay.json + evidence-summary assertions"
        status: pass
    human_judgment: false
  - id: D5
    description: "The owned frontend was reaped and no RetroArch process remained after the run or the replay."
    requirement: PLAY-04
    verification:
      - kind: other
        ref: "owned_process_reaped/owned_set_empty in the receipt + retroarch_smoke.refuse_stacked_launch()"
        status: pass
    human_judgment: false

# Metrics
duration: ~10min (gated run + replay)
completed: 2026-12-15
status: complete
---

# Phase 13 Plan 04: Actual Neo Bomberman Route and Deterministic Replay Summary

One user-confirmed actual RetroArch run drove Neo Bomberman through boot, attract/title, tutorial, story intro and coin/start into the Level 1 playfield, with coherent video and representative measured sound, and the deterministic frontend-free replay reproduced the same prepared 3601-mask route with matching core, content and schedule identities.

## Performance

- **Duration:** ~10 min (bounded actual run plus deterministic replay)
- **Started:** 2026-12-15T17:20:52Z (final readiness record)
- **Completed:** 2026-12-15 (session)
- **Tasks:** 3 (checkpoint plus actual run plus replay)
- **Files modified (tracked):** 0
- **Commits (task):** 0; only this summary is a tracked artifact

## Accomplishments

> The verifier rejected the earlier 1800-frame attempt because no capture landed on a controllable playfield: the +900..+1400 captures were tutorial and story-intro screens, and the movement predicate had passed on a scene change. The schedule was extended offline to 3600 frames with an A press at frame 2000 and later movement/bomb windows; the actual route and replay were regenerated on the extended schedule. The rejected attempt remains preserved under `build/phase13/failed-attempts/attempt-2-no-playfield/` and is not relabeled as current.

> The code review also corrected the ORI.L #imm,Dn timing from 14 to 16 MC68000 clocks before the playfield fix. The pre-fix receipt, captures and replay remain preserved under `build/phase13/failed-attempts/pre-timing-fix/`.

- Recorded the user's fresh "unlocked and available" confirmation in `build/phase13/host-readiness.json` at `2026-12-15T17:20:52Z`; the driver re-checked the record age, `_session_screen_locked()` and `refuse_stacked_launch()` before launch.
- Ran the bounded actual route (`qualify_local_neobomberman.py run --ready`) over `build/phase11/neobombe.gnmv` with the HEAD-built observation core and the prepared 3601-mask process-local schedule. The driver exited 0 with `status: pass`.
- Video predicates: `attract_non_black` true, `distinct_captures` 6, `movement_changed` true; six 320x224 RGB captures were retained. The captures at +120 and +400 are the "HOW TO PLAY"/"BOMB SET" tutorial, +1400 is the story intro, and +3000/+3060/+3400 are the Level 1 playfield (HUD, countdown timer, player sprite and enemies). The +3060 capture shows the bomb detonation at the placement position (a transient white burst that whitens the player sprite), and the player sprite is in a different playfield position between the in-game captures.
- Audio predicate: `evidence_valid` true over a non-empty padded56 RIFF/WAVE (4,042,063 stereo frames at 48 kHz, 6,419,496 nonzero samples, peak 9514, 16,168,308 bytes) and `chip_counters_advanced` true over the origin-relative 2700..3300 window (601 rows; chip clocks 81,235,966; ADPCM-A register writes 49; SSG register writes 0; FM key-on writes 0; native nonzero frames 5,074,557).
- `start_observed` true with `active_origin_video_sequence`/`active_origin_sample_sequence` 1384; `active_frames` 3600.
- `owned_process_reaped` and `owned_set_empty` true; `refuse_stacked_launch()` confirmed no frontend remained after both the actual run and the replay.
- Replayed the same schedule with `replay_route.py`: `stop_reason=schedule-end`, `frames_requested`/`frames_executed` 3601, `fault_line=null`, `final_state_sha256=46d55405…`.
- Actual and replay receipts agree on `schedule_sha256=ed37939c…`, `core_sha256=5f7e0d84…` and `content_sha256=a5eaba3d…`; the path-free `build/phase13/neobombe-evidence-summary.json` records both outcomes.
- The replay produced no fault, so `build/phase13/first-fault-ledger.json` was not appended and still carries only the two fixed 13-01 sites.

## Task Commits

No task commit was produced for the evidence itself. Plan 13-04 has `files_modified: []`; the actual-run receipt, captures, WAV, retained logs, replay receipt and evidence summary are all ignored private evidence under `build/phase13/`. The schedule extension was committed as driver/test code in `16b110be` and the rights inventory row was rebound in `ec61849b`; only this SUMMARY.md is a tracked planning artifact.

## Files Created/Modified

Tracked:

- `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/13-neo-bomberman-playable-route/13-04-SUMMARY.md` — this summary.

Private ignored evidence (not tracked, not committed):

- `build/phase13/host-readiness.json` — user-confirmed unlock/availability record (10-minute freshness bound).
- `build/phase13/neobombe-actual-receipt.json` — path-free actual-run receipt with `status: pass`, `start_observed: true`, video/audio predicates, bound identities and cleanup state.
- `build/phase13/neobombe-actual/captures/*.png` — six 320x224 captures plus their active-capture copies; the +3000, +3060 and +3400 frames show the playfield, with the bomb detonation visible at +3060.
- `build/phase13/neobombe-actual/captures/recordings/neobombe-261215-122057.mkv` — the non-empty padded56 RIFF/WAVE recording (16,168,308 bytes) despite the `.mkv` extension.
- `build/phase13/neobombe-actual/captures/frontend-audio-callback.wav` — the allowed empty 56-byte startup segment.
- `build/phase13/neobombe-actual/captures/frontend-process-private.log` — retained chip-frame log used for the sound-window aggregation.
- `build/phase13/neobombe-replay.json` — deterministic replay receipt.
- `build/phase13/neobombe-evidence-summary.json` — path-free comparison of the actual and replay receipts.
- `build/phase13/failed-attempts/pre-timing-fix/` and `build/phase13/failed-attempts/attempt-2-no-playfield/` — preserved earlier failed attempts, not current evidence.
- `build/phase13/superseded/playfield-5captures/` — the earlier passing five-capture run, superseded by the six-capture run that adds the bomb-detonation frame; not current evidence.

## Predicate Results

| Predicate | Required | Observed |
|-----------|----------|----------|
| `status` | pass | pass |
| `start_observed` | true | true |
| `video.attract_non_black` | true | true |
| `video.distinct_captures` | >= 3 | 6 |
| `video.movement_changed` | true | true (between the +3000 and +3400 playfield captures; +3060 shows the bomb detonation) |
| `audio.evidence_valid` | true | true |
| `audio.chip_counters_advanced` | true | true |
| `owned_process_reaped` | true | true |
| `owned_set_empty` | true | true |
| `active_frames` | 3600 | 3600 |
| replay `stop_reason` | schedule-end | schedule-end |
| replay frames | 3601/3601 | 3601/3601 |
| replay `fault_line` | null | null |
| shared identities | equal | equal |

## Decisions Made

- The actual run and the deterministic replay both bind to the one prepared 3601-mask schedule and the HEAD-built observation core. No runtime calibration run or calibration schedule was used.
- The route schedule was extended offline to 3600 active frames after the verifier's playfield finding, rather than weakening the movement predicate or accepting a scene change as gameplay evidence. The A press at frame 2000 skips the story intro; the movement/bomb windows at 2400/2700/3000 and captures at +3000/+3400 sit inside the controllable playfield.
- The prepare-time `neobombe-plan.json` is written before the observation-core rebuild and may carry an earlier core hash; the driver recomputes `core_sha256` from the manifest core at run time, so the actual receipt and the replay agree on `5f7e0d84…`; no predicate was weakened.
- The non-empty PCM is the padded56 RIFF/WAVE recording under `captures/recordings` even though its filename ends in `.mkv`; the selector parsed it by container, not extension, and the 56-byte `frontend-audio-callback.wav` is the allowed empty startup segment.
- The full replay produced no fault, so no site was appended to the Phase 14 first-fault ledger.

## Deviations from Plan

### Auto-fixed Issues

1. **Playfield evidence gap (verifier finding).** The 1800-frame schedule never reached a controllable playfield, so the verifier rejected the movement claim. Fixed by extending `build_route_masks` to 3600 frames with an A press at 2000 and later windows; updated the driver tests (61 passing), re-prepared the schedule (`ed37939c…`), re-ran the deterministic replay and the gated actual route, and retained the rejected attempt under `failed-attempts/attempt-2-no-playfield/`.

### Notes

- **Stale readiness path (expected refusal):** the first launch after the schedule extension was refused with `host readiness is stale` because the readiness record had been written under `local/qualification/phase13/` while the driver reads `build/phase13/host-readiness.json`. The record was rewritten at the expected path and the run proceeded; the refusal demonstrates the freshness gate is fail-closed.
- **Sound window content:** the 2700..3300 window shows ADPCM-A register activity and no FM key-on or SSG writes; the predicate requires at least one register-write class, and the ADPCM-A writes plus advancing chip clocks satisfy it. This is recorded as measured, not as a claim about which synthesis voice dominates the segment.
- **No tracked source diff for evidence:** this plan is evidence-only (`files_modified: []`), so there are no per-task evidence commits. `actuals.tokens` is the measured chars/4 of the tracked diff (this summary); most plan cost was private foreground execution rather than tracked code.

## First-Fault Ledger (Phase 14 input)

The replay reached `schedule-end` with `fault_line: null`, so this plan appended nothing. The ledger retains the two 13-01 native sites, both fixed:

| Component | Stage | Reason | PC | Opcode | Active frames | Decoded form | Fixed here |
|-----------|-------|--------|----|--------|---------------|--------------|------------|
| main_cpu | execute | internal_failure | 8738 (0x2222) | 129 (0x0081) | 432 | ORI.L #imm,D1 | yes, 13-01-01 |
| main_cpu | execute | internal_failure | 75884 (0x1286c) | 33915 (0x847b) | 1446 | OR.W (d8,PC,Xn),D2 | yes, 13-01-02 |

No replay site remains open from this plan.

## Known Stubs

None.

## Threat Flags

None beyond the plan's threat register. T-13-06 is covered by `refuse_stacked_launch`, the owned process group and the post-run empty-set check. T-13-07 is covered by `--max-frames=8192`, 3600 active frames and the 120 s deadline. T-13-08 is covered by ignored `build/phase13/` and `local/qualification/`, path-free receipts and a path-free evidence summary asserted against absolute-path patterns. T-13-09 is covered by the existing bounded PNG/WAV parsers and fail-closed evidence predicates. T-13-SC: no packages were added.

## Next Phase Readiness

- PLAY-04 is satisfied by one actual RetroArch run to the Level 1 playfield plus a matching deterministic replay.
- The actual and replay receipts share the one prepared primary schedule identity; no calibration run or calibration schedule exists.
- All private evidence is retained under ignored `build/phase13/`; no private media, captures or paths were committed.
- Phase 13 has no remaining plans; phase verification can proceed, and the first-fault ledger is ready as Phase 14 input.

## Self-Check: PASSED

- Created files verified: `build/phase13/neobombe-actual-receipt.json`, `build/phase13/neobombe-replay.json`, `build/phase13/neobombe-evidence-summary.json` and the captures/WAV/chip log under `build/phase13/neobombe-actual/` (all ignored).
- The plan's actual-run assertion block, the replay comparison assertion block and the post-run empty-set check all pass.
- The playfield captures at +3000, +3060 and +3400 were inspected; the +3060 frame shows the bomb detonation at the placement position, and the player sprite moves between the in-game captures.
- No owned frontend or test process remains.
- No task commit exists because there is no tracked code diff; this SUMMARY.md is the only tracked artifact.
