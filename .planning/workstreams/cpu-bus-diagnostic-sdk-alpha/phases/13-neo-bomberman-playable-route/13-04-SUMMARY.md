---
phase: 13-neo-bomberman-playable-route
plan: "04"
subsystem: emulation-harness
tags: [neo-bomberman, actual-run, retroarch, video-evidence, audio-evidence, deterministic-replay]
dependency_graph:
  requires:
    - phase: 13-neo-bomberman-playable-route
      plan: "03"
      provides: full 1801-mask deterministic replay, first-fault ledger parser and HEAD-built observation core
    - phase: 13-neo-bomberman-playable-route
      plan: "02"
      provides: bounded Neo Bomberman driver and the prepared 1801-mask schedule
    - phase: 13-neo-bomberman-playable-route
      plan: "01"
      provides: ORI.L and PC-indexed OR route blockers cleared, native first-fault ledger
  provides:
    - user-confirmed actual RetroArch route to a controllable in-game state with start_observed true
    - coherent 320x224 video evidence (early non-black frame, 5 distinct captures, measurable movement change)
    - non-silent 48 kHz stereo PCM plus advancing chip counters over the in-game sound window
    - path-free actual receipt and evidence summary bound to the prepared primary schedule
    - deterministic replay agreement on schedule, core and content identities with no fault
  affects: [13-neo-bomberman-playable-route, 14-generalized-cpu-board-coverage]

actuals:
  tokens: 3439
  tasks: 3
  commits: 0
  plan_head_before: cc4a1767cc87ba3b6c3cbb8774ac4e3dad21a948
  plan_head_after: cc4a1767cc87ba3b6c3cbb8774ac4e3dad21a948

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
  - "The actual run and the deterministic replay both bind to the one prepared 1801-mask schedule and the HEAD-built observation core; no calibration run or calibration schedule was used."
  - "The actual run was regenerated after the code-review timing correction (ORI.L #imm,Dn 14 -> 16 MC68000 clocks). The pre-fix actual receipt, captures and replay are preserved under build/phase13/failed-attempts/pre-timing-fix/; the final receipt and replay agree on core 5f7e0d84…."
  - "The non-empty PCM recording is the padded56 RIFF/WAVE file under captures/recordings (despite its .mkv name); the 56-byte frontend-audio-callback.wav is the allowed empty startup segment, and the selector requires exactly one non-empty recording."
  - "The full replay produced no fault, so no first-fault site was appended to the Phase 14 ledger."

requirements-completed: [PLAY-04]

coverage:
  - id: D1
    description: "The host was user-confirmed unlocked and available before each launch; the final readiness record was written at 2026-12-15T05:07:04Z and the driver refused launch unless the record was fresh and the session unlocked."
    requirement: PLAY-04
    verification:
      - kind: integration
        ref: "build/phase13/host-readiness.json + qualify_local_neobomberman._load_readiness/_session_screen_locked"
        status: pass
    human_judgment: true
  - id: D2
    description: "One actual RetroArch run reached a controllable in-game state with start_observed true, five 320x224 XRGB8888 captures, an early non-black frame, five distinct captures and a measurable in-game movement change."
    requirement: PLAY-04
    verification:
      - kind: integration
        ref: "build/phase13/neobombe-actual-receipt.json video predicates"
        status: pass
    human_judgment: false
  - id: D3
    description: "The actual run retained non-silent 48 kHz stereo PCM (2,580,627 frames, 3,500,502 nonzero samples, peak 6468) and advancing chip counters over the 900..1500 origin-relative sound window."
    requirement: PLAY-04
    verification:
      - kind: integration
        ref: "padded56 WAV parse + frontend_audio_evidence_is_valid + parse_frontend_audio_frames over the retained chip log"
        status: pass
    human_judgment: false
  - id: D4
    description: "The deterministic replay of the same prepared schedule reached schedule-end with 1801/1801 frames, a null fault_line and a 64-hex final-state hash; the actual and replay receipts share schedule/core/content digests (final core 5f7e0d84…)."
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
duration: ~8min (gated run + replay)
completed: 2026-12-14
status: complete
---

# Phase 13 Plan 04: Actual Neo Bomberman Route and Deterministic Replay Summary

One user-confirmed actual RetroArch run drove Neo Bomberman through boot, attract/title, coin/start and into a controllable in-game state with coherent video and representative measured sound, and the deterministic frontend-free replay reproduced the same prepared 1801-mask route with matching core, content and schedule identities.

## Performance

- **Duration:** ~8 min (bounded actual run plus deterministic replay)
- **Started:** 2026-12-15T02:28:03Z (readiness record)
- **Completed:** 2026-12-14 (session)
- **Tasks:** 3 (checkpoint plus actual run plus replay)
- **Files modified (tracked):** 0
- **Commits (task):** 0; only this summary is a tracked artifact

## Accomplishments

> The code review corrected the ORI.L #imm,Dn timing from 14 to 16 MC68000 clocks after the first actual run. The final actual route was re-run on the corrected core; the pre-fix receipt, captures and replay remain preserved under `build/phase13/failed-attempts/pre-timing-fix/` and are not relabeled as current.

- Recorded the user's fresh "unlocked and available" confirmation in `build/phase13/host-readiness.json` at `2026-12-15T02:28:03Z`; the driver re-checked the record age, `_session_screen_locked()` and `refuse_stacked_launch()` before launch.
- Ran the bounded actual route (`qualify_local_neobomberman.py run --ready`) over `build/phase11/neobombe.gnmv` with the HEAD-built observation core and the prepared 1801-mask process-local schedule. The driver exited 0 with `status: pass`.
- Video predicates: `attract_non_black` true, `distinct_captures` 5, `movement_changed` true; five 320x224 XRGB8888 captures were retained.
- Audio predicate: `evidence_valid` true over a non-empty padded56 RIFF/WAVE (2,580,627 stereo frames at 48 kHz, 3,500,502 nonzero samples, peak 6468) and `chip_counters_advanced` true over the origin-relative 900..1500 window (601 rows; chip clocks 81,235,964; SSG register writes 326; ADPCM-A register writes 51; native nonzero frames 4,234,893).
- `start_observed` true with `active_origin_video_sequence`/`active_origin_sample_sequence` 1382; `active_frames` 1800.
- `owned_process_reaped` and `owned_set_empty` true; `refuse_stacked_launch()` confirmed no frontend remained after both the actual run and the replay.
- Replayed the same schedule with `replay_route.py`: `stop_reason=schedule-end`, `frames_requested`/`frames_executed` 1801, `fault_line=null`, `final_state_sha256=65c6929c…`.
- Actual and replay receipts agree on `schedule_sha256=8c0a6b26…`, `core_sha256=115b40ad…` and `content_sha256=a5eaba3d…`; the path-free `build/phase13/neobombe-evidence-summary.json` records both outcomes.
- The replay produced no fault, so `build/phase13/first-fault-ledger.json` was not appended and still carries only the two fixed 13-01 sites.

## Task Commits

No task commit was produced. Plan 13-04 has `files_modified: []`; the actual-run receipt, captures, WAV, retained logs, replay receipt and evidence summary are all ignored private evidence under `build/phase13/`. Only this SUMMARY.md is a tracked artifact.

## Files Created/Modified

Tracked:

- `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/13-neo-bomberman-playable-route/13-04-SUMMARY.md` — this summary.

Private ignored evidence (not tracked, not committed):

- `build/phase13/host-readiness.json` — user-confirmed unlock/availability record (10-minute freshness bound).
- `build/phase13/neobombe-actual-receipt.json` — path-free actual-run receipt with `status: pass`, `start_observed: true`, video/audio predicates, bound identities and cleanup state.
- `build/phase13/neobombe-actual/captures/*.png` — five 320x224 captures plus their active-capture copies.
- `build/phase13/neobombe-actual/captures/recordings/neobombe-261214-212804.mkv` — the non-empty padded56 RIFF/WAVE recording (10,325,808 bytes) despite the `.mkv` extension.
- `build/phase13/neobombe-actual/captures/frontend-audio-callback.wav` — the allowed empty 56-byte startup segment.
- `build/phase13/neobombe-actual/captures/frontend-process-private.log` — retained chip-frame log (344,761 bytes) used for the sound-window aggregation.
- `build/phase13/neobombe-replay.json` — deterministic replay receipt.
- `build/phase13/neobombe-evidence-summary.json` — path-free comparison of the actual and replay receipts.

No failed-attempt directory was created; the first primary attempt passed.

## Predicate Results

| Predicate | Required | Observed |
|-----------|----------|----------|
| `status` | pass | pass |
| `start_observed` | true | true |
| `video.attract_non_black` | true | true |
| `video.distinct_captures` | >= 3 | 5 |
| `video.movement_changed` | true | true |
| `audio.evidence_valid` | true | true |
| `audio.chip_counters_advanced` | true | true |
| `owned_process_reaped` | true | true |
| `owned_set_empty` | true | true |
| `active_frames` | 1800 | 1800 |
| replay `stop_reason` | schedule-end | schedule-end |
| replay frames | 1801/1801 | 1801/1801 |
| replay `fault_line` | null | null |
| shared identities | equal | equal |

## Decisions Made

- The actual run and the deterministic replay both bind to the one prepared 1801-mask schedule and the HEAD-built observation core. No runtime calibration run or calibration schedule was used.
- The prepare-time `neobombe-plan.json` carried core hash `8d7865…`, written before the 13-02 observation-core rebuild. The driver recomputes `core_sha256` from the manifest core at run time, so the actual receipt and the replay agree on `115b40ad…`; no predicate was weakened.
- The non-empty PCM is the padded56 RIFF/WAVE recording under `captures/recordings` even though its filename ends in `.mkv`; the selector parsed it by container, not extension, and the 56-byte `frontend-audio-callback.wav` is the allowed empty startup segment.
- The full replay produced no fault, so no site was appended to the Phase 14 first-fault ledger.

## Deviations from Plan

### Auto-fixed Issues

None.

### Notes

- **Stale prepare-time core hash (expected):** `build/phase13/neobombe-plan.json` records the pre-rebuild core hash `8d7865…`. The 13-02 rebuild produced `115b40ad…`, which matches the 13-03 replay receipt and the current actual/replay receipts. The driver derives receipt identities at run time, so this does not affect acceptance.
- **Recording container vs extension (informational):** the non-empty PCM recording is named `neobombe-261214-212804.mkv` but is a valid padded56 RIFF/WAVE; the plan's audio predicate is satisfied by the retained PCM and chip log.
- **No tracked source diff:** this plan is evidence-only (`files_modified: []`), so there are no per-task code commits. `actuals.tokens` is the measured chars/4 of the tracked diff (this summary); most plan cost was private foreground execution rather than tracked code.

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

None beyond the plan's threat register. T-13-06 is covered by `refuse_stacked_launch`, the owned process group and the post-run empty-set check. T-13-07 is covered by `--max-frames=8192`, 1800 active frames and the 120 s deadline. T-13-08 is covered by ignored `build/phase13/` and `local/qualification/`, path-free receipts and a path-free evidence summary asserted against absolute-path patterns. T-13-09 is covered by the existing bounded PNG/WAV parsers and fail-closed evidence predicates. T-13-SC: no packages were added.

## Next Phase Readiness

- PLAY-04 is satisfied by one actual RetroArch run to a controllable in-game state plus a matching deterministic replay.
- The actual and replay receipts share the one prepared primary schedule identity; no calibration run or calibration schedule exists.
- All private evidence is retained under ignored `build/phase13/`; no private media, captures or paths were committed.
- Phase 13 has no remaining plans; phase verification can proceed, and the first-fault ledger is ready as Phase 14 input.

## Self-Check: PASSED

- Created files verified: `build/phase13/neobombe-actual-receipt.json`, `build/phase13/neobombe-replay.json`, `build/phase13/neobombe-evidence-summary.json` and the captures/WAV/chip log under `build/phase13/neobombe-actual/` (all ignored).
- The plan's actual-run assertion block, the replay comparison assertion block and the post-run empty-set check all pass.
- No owned frontend or test process remains.
- No task commit exists because there is no tracked code diff; this SUMMARY.md is the only tracked artifact.
