# Phase 08-06-02 Live Execution Notes

Date: 2026-11-10. This is an incomplete diagnostic record; it does not accept
the ZIP route or complete Task 02.

## First actual process-local attempt

- Source HEAD: `e02a869f`.
- Route: one `--frontend-audio-only` ZIP boot, using the frozen 3,600-frame
  schedule. The command returned `active_scene_frontend_incomplete` after
  10.61 seconds. It reached the frontend startup-ready observation, then
  failed while preparing the first Coin replay, before BSV playback, P1 Start,
  the active origin, capture, or audio evidence.
- Cleanup: RetroArch process count was zero both before and after the attempt.
  No OS permission or setting changed.
- Outer incomplete report: `local/qualification/phase08-zip-4c55dcd6c5af181a5b19e67142521845.json`
- Captured CLI output: `build/phase08-06/first-audio-4c55dcd6c5af181a5b19e67142521845/stdout.log`
- Bounded inner trace: `local/qualification/phase06/run-7800c4f86a13446aa3dc5be37e008c6c/frontend-audio-trace.json`
- Inner failure: `SmokeBlocked`, stage `input`, reason `process-local replay exceeds its private byte limit`.
  The outer report used the generic `frontend_input_authority_unavailable`
  label; this failure was not an OS input-permission problem.

## Cause and repair

The private replay cap remains 2 MiB (`2,097,152` bytes). A two-port BSV
record is 260 bytes, plus its 40-byte header. Coin and Start each currently
request 8,192 callback masks, so their files require
`40 + 8,191 * 260 = 2,129,700` bytes, exceeding the cap by 32,548 bytes.

Build each held startup replay from the existing active-frame horizon instead:
3,600 rows plus the neutral bootstrap. Each file is then
`40 + 3,600 * 260 = 936,040` bytes. Keep the 2 MiB cap, 3,600 active frames,
202,752 frame clocks, requested event rows, and per-boot timeout unchanged.
Add a regression that sends both startup programs and the unchanged 3,600-row
active program through `write_private_bsv_replay`, verifies byte bounds and
mask placement, and confirms the dense L3 observation rows. Also classify
process-local ZIP input failures separately from unavailable host keyboard
authority; the existing inner trace retains the bounded concrete reason.

## Repair and verification status

The new focused regression has valid RED evidence at
`local/qualification/08-06-02-RED-EVIDENCE-startup-bsv-size-2beaced6a61c404b8987659d4c623af2.json`.
The bounded startup-mask producer and process-local failure classification are
now implemented in the working tree. Coin, Start and active schedules each pass
through the real private replay writer in the new serializer regression; the
2 MiB limit and active schedule remain unchanged. The full
`test_retroarch_smoke.py` module passed 310 tests with one existing skip in
12.817 seconds. The legacy authority-label and new process-local-label tests
passed together, and the scoped diff check is clean. Independent review found
no issue. The failed report, CLI log and inner trace above remain unchanged.

The parent will commit the reviewed source. After that commit, refresh the
observation-core metadata, rerun the exact Phase 09 pin preflight before and
after the build, and allocate a fresh report path for a justified one-boot
audio-only retry. No visual campaign, audio-control matrix, notification,
retry, sentinel, recovery or accepted RSS result exists yet. Task 02 remains
incomplete and no Phase 08 acceptance claim is complete.
