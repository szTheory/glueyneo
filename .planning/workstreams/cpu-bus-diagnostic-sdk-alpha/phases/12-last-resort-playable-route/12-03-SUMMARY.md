---
phase: 12-last-resort-playable-route
plan: "03"
subsystem: qualification-harness
tags: [last-resort, actual-frontend, process-local-input, video-capture, pcm, deterministic-replay, host-unlock]

# Dependency graph
requires:
  - phase: 12-last-resort-playable-route
    plan: "01"
    provides: CMP.W/L An,Dn and a cleared native route
  - phase: 12-last-resort-playable-route
    plan: "02"
    provides: repaired replay callback, rebuilt observation core, bounded Last Resort driver
  - phase: 11-generic-mvs-media-admission-and-verified-manifests
    provides: admitted generic GNMV v3 Last Resort bundle
provides:
  - one actual RetroArch Last Resort run to a controllable in-game state
  - five 320x224 captures with distinct frames and measurable movement
  - non-silent 48 kHz stereo PCM and advancing chip counters in the in-game window
  - deterministic 1801-mask replay to schedule-end with no first fault
  - path-free actual, replay and comparison receipts under ignored build/phase12/
affects: [12-last-resort-playable-route, 13-neo-bomberman-playable-route]

actuals:
  tokens: 0
  tasks: 3
  commits: 3

tech-stack:
  added: []
  patterns:
    - VERSION plus equal exact audio-row snapshots as a pause witness that avoids the pinned GET_STATUS crash
    - origin-relative sound window over per-frame chip deltas
    - bounded actual run with preserved failed attempts

key-files:
  created: []
  modified:
    - tools/mvs/qualify_local_lastresort.py
    - tests/mvs/test_qualify_local_lastresort.py
    - tests/libretro/retroarch_smoke.py
    - tests/libretro/test_retroarch_smoke.py
    - tests/fixture/rights-manifest.json
    - docs/rights-inventory.md

key-decisions:
  - "Use the process-local startup contract (Coin/Start + neutral origin) and replay the prepared movement windows as origin-relative events; the input_replay branch needs a previously recorded origin and cannot consume a cold 1801-mask schedule."
  - "Acknowledge the private pause with VERSION plus two equal exact audio-row snapshots because pinned RetroArch v1.22.2 command_get_status dereferences a NULL core_info->system_id for a core without an info entry."
  - "Aggregate the retained per-frame chip deltas across the origin-relative sound window; the rows are deltas, not cumulative counters."
  - "Report the plan's pass status token in the receipt."

patterns-established:
  - "Actual-run predicate repair: inspect the retained log semantics before encoding a first-vs-last comparison, then preserve every incomplete attempt."

requirements-completed: []

coverage:
  - id: D1
    description: "One actual RetroArch run advances Last Resort through boot, coin/start and into the active scene."
    requirement: PLAY-03
    verification:
      - kind: integration
        ref: "build/phase12/lastresort-actual-receipt.json start_observed=true, active_frames=1800"
  - id: D2
    description: "Captured video is coherent: 320x224, non-black, five distinct frames, measurable movement."
    requirement: PLAY-03
    verification:
      - kind: integration
        ref: "build/phase12/lastresort-actual-receipt.json video"
  - id: D3
    description: "Captured sound is representative: valid non-silent PCM and advancing chip counters in the in-game window."
    requirement: PLAY-03
    verification:
      - kind: integration
        ref: "build/phase12/lastresort-actual-receipt.json audio"
  - id: D4
    description: "The deterministic replay reaches schedule-end with no fault and shares the actual identities."
    requirement: PLAY-03
    verification:
      - kind: integration
        ref: "build/phase12/lastresort-replay.json and build/phase12/lastresort-evidence-summary.json"

duration: unknown
completed: 2026-12-14
---

# Phase 12 Plan 03: Actual Last Resort route and deterministic replay

## Performance

- **Duration:** one gated session with four bounded actual launches (three
  harness repairs, one passing run) plus one replay
- **Tasks:** 3/3
- **Files modified:** 6 tracked (4 source/test, 2 rights records)

## Accomplishments

- The actual RetroArch run completed 1800 active frames after the P1 start was
  observed at video/sample sequence 1383.
- Five 320x224 captures were distinct; the attract/early frame was non-black and
  the in-game captures after the Right+fire window changed measurably.
- The recorded WAV passed the 48 kHz stereo non-silent predicate. Over the
  origin-relative window (601 rows) the chip totals were 81,235,968 clocks, 49
  FM key-ons, 14 SSG register writes, 591 ADPCM-A register writes and 4,862,349
  native non-zero frames.
- The frontend process was reaped, the owned process set was empty, and a
  post-run stacked-launch check passed.
- The frontend-free replay of the same 1801-mask schedule on the same core and
  bundle reached `schedule-end` with `fault_line: null` and final state
  `a924a00b...`; the actual and replay receipts share the same
  `schedule_sha256`, `core_sha256` and `content_sha256`.

## Files Created/Modified

- `tools/mvs/qualify_local_lastresort.py` — added `route_events`, corrected the
  actual-run invocation to the process-local startup contract, aggregated the
  origin-relative chip window, added origin/start fields and the `pass` token.
- `tests/mvs/test_qualify_local_lastresort.py` — added route-event and chip
  window tests (27 total).
- `tests/libretro/retroarch_smoke.py` — replaced the GET_STATUS pause
  acknowledgment with VERSION plus exact audio-row stability.
- `tests/libretro/test_retroarch_smoke.py` — rewrote the pause-helper test for
  the new contract.
- `tests/fixture/rights-manifest.json`, `docs/rights-inventory.md` — refreshed
  fingerprints and source revisions.

Private ignored evidence: `build/phase12/lastresort-actual-receipt.json`,
`build/phase12/lastresort-replay.json`,
`build/phase12/lastresort-evidence-summary.json`, the captures and WAV under
`build/phase12/lastresort-actual/`, and the preserved attempts under
`build/phase12/failed-attempts/`.

## Decisions & Deviations

1. **Input mechanism.** The plan prescribed `input_replay={"masks": masks,
   "origin": 1}`. That branch requires a previously recorded origin whose P1
   start precedes it; a cold 1801-mask schedule cannot satisfy it (attempt 1
   timed out waiting for `P`). The run now uses the process-local startup
   contract for Coin/Start and passes the prepared movement transitions as
   origin-relative events. The prepared 1801-mask schedule remains the single
   digest source for the receipt and the replay.
2. **Pause acknowledgment.** Pinned RetroArch v1.22.2
   `command_get_status` copies `core_info->system_id` without a NULL check; this
   private core has no core-info entry, so GET_STATUS segfaults the frontend
   (attempt 2; crash report faulting thread in `command_get_status`). The helper
   now proves the stdin pipe is serviced with VERSION and proves the paused
   runloop with two equal exact audio-row snapshots.
3. **Chip predicate.** The retained rows are per-frame deltas, not cumulative
   counters, so the plan's first-vs-last comparison is not satisfiable (attempt
   3). The predicate now sums the deltas over the origin-relative in-game
   window and requires positive clocks, at least one key/SSG/ADPCM write and
   positive native non-zero frames.
4. **Status token.** The receipt now reports `status: pass` as the plan's
   acceptance requires (attempt 4 produced the retained passing receipt).

Every failed or incomplete attempt was preserved under
`build/phase12/failed-attempts/`; no predicate was weakened and no cap changed.

## Issues Encountered

The three deviations above were harness/contract mismatches discovered by the
actual run, not schedule timing failures. No calibration schedule was needed.

## User Setup Required

The user confirmed the Mac was unlocked and available before the gated run. The
readiness record `build/phase12/host-readiness.json` was written within the
10-minute freshness bound immediately before each launch.

## Next Phase Readiness

Phase 12 execution is complete; phase verification (code review, security,
Nyquist/validation and goal verification) and the `PLAY-03` promotion remain.
Phase 13 can reuse the process-local startup, capture and chip-window patterns
for Neo Bomberman.
