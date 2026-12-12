---
status: verifying
trigger: Phase 09 exporter exits during paused manual frame advancement before capture
created: 2026-11-11
updated: 2026-11-11
audit_acknowledged:
  milestone: v0.3
  at: 2026-12-12
  status: verifying
---

## Symptoms

- Expected: pause near sequence3253, advance to unchanged neutral capture3433, save/halt replay, then fresh importer and SRAM policies.
- Actual: at frozen906cc1a2, compatibility/route/paired audio pass and strict-validate. Continuation clears the sparse observation budget, returns from pause wait and enters frame advancement, then send FRAMEADVANCE finds RetroArch exited. No save/import/SRAM proof.
- Evidence: last complete guest/audio sequence3296, no observation X; retained frontend log has localized replay completion and unload. File has3434callback rows. Wrapper128.629s includes cleanup; explicit failure is process exit, not waiter timeout. Owned frontend reaped, source unchanged. Final09-05-CHECKPOINT/current overlay identify current private root.
- History: complete-row waiter and sparse capture/sentinel observation repairs are accepted and intact. They advanced execution to this distinct boundary. Preserve every prior receipt at its own identity.

## Current Focus

bug_class: concurrency
hypothesis: ordinary PAUSE consumes the frontend video-frame cap through cached redraws while host observation/control waits, even though BSV and guest frames are stopped
next_action: parent independently reviews the bounded exporter repair, source-freezes it, refreshes witness/bindings, and runs fresh source-bound actuals; worker must not launch frontend/native checks
test: compare ordinary PAUSE and FRAMEADVANCE-entry special pause under identical delayed observation/control scheduling, preserving capture masks, sentinel and cap
expecting: ordinary pause exits before capture while special pause reaches exact capture/save/halt; falsified if BSV or frontend count advances in special idle pause
reasoning_checkpoint:
  hypothesis: ordinary exporter PAUSE spends its frontend video-frame cap on cached redraws during supervisor delay; entering FRAMEADVANCE special pause prevents those non-guest frames
  confirming_evidence:
    - exact pinned source branches ordinary PAUSE to cached frame callback and increments the same counter used by max-frames; special FRAMEADVANCE idle bypasses rendering
    - transaction-level offline model fails with the exact send-after-exit symptom for every delayed case at original caps; zero-delay neighbors reach exact capture/save/halt
  falsification_test: the delayed source-derived model still exits or advances the guest after replacing initial PAUSE_TOGGLE with FRAMEADVANCE, or exact capture/save/sentinel checks fail
  fix_rationale: use the existing source-defined non-redrawing pause mode before observing the stopped prefix; its one frame consumes the next original prefix mask and the existing exact-row loop handles the remainder
  blind_spots: actual exit trigger/redraw count/command timestamps were not recorded; a new source-bound actual is still necessary. Saved exporter config has VSync true and remains unchanged. Importer/seed ordinary pause intentionally permits hotkey processing; changing them blindly would suppress load/save.
  candidate_causes:
    - code: ordinary pause plus supervisor observation/control delay spends display-frame lifetime while guest/BSV is stopped
    - config: max-frames uses frontend display count, not guest/audio rows; the cap remains unchanged
    - data: finite replay EOF (contradicted by paused-source semantics and missing EOF marker)
    - environment: driver alive/window closure remains unobserved; retained log alone does not identify every possible shutdown trigger
  and_gate: yes; ordinary cached-redraw pause and finite frontend display-frame cap with host delay jointly reproduce the failure; repair removes the cached-redraw condition without changing caps

## Scope and authority

Autonomous scope authorizes in-scope offline harness/test repair and primary-source investigation. Debug worker owns tests/libretro/retroarch_smoke.py, tests/libretro/test_retroarch_smoke.py, directly necessary tests/libretro/test_lb2_frontend.py, this record and ignored diagnostic artifacts. Parent owns source commits/bindings/global state/fresh witness and frontend actuals. No frontend/native qualification launch, focus, OS input/permissions/CUA, media/core/pin change or enlarged cap. Do not add replay padding or change caps on speculation. Review the actual pause/advance lifetime as a whole to avoid another superficial fix. Shared codebase: preserve all others' edits and both accepted repairs. Parent will independently review and run actual proof. No user action needed for this diagnosis.

## Evidence

- timestamp: 2026-11-11
  checked: durable debug knowledge base and installed debugger routing
  found: no matching resolved pause/max-frames pattern; no configured debugger agent skills or project-local skills; no per-test coverage suitable for SBFL
  implication: classify as order/lifetime interaction between external frontend and supervisor; model the source-defined interleaving before repair
- timestamp: 2026-11-11
  checked: retained invocation and actual logs at frozen 906cc1a2 (private current overlay)
  found: wrapper starts 19:59:34 UTC, exporter config/replay written 19:59:57, exporter logs finish 20:01:42; wrapper duration128.629s includes production control and cleanup. Failure is exporter send FRAMEADVANCE at11274, last complete guest3296, replay3434 callback rows, no observation X, no actual EOF marker. No per-command timestamps survive.
  implication: wrapper duration is not evidence of exporter deadline expiration; exact redraw count and command timing were not recorded
- timestamp: 2026-11-11
  checked: exact local primary source RetroArch69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576 (startup log Git69a4f0ea/version1.22.2)
  found: runloop.c5697 reads video_st->frame_count; runloop.h77 exits at max_frames; runloop.c7144-7147 returns PAUSE; runloop.c7326-7327 renders video_driver_cached_frame then skips core_run; gfx/video_driver.c2836-2855 calls frame_cb and4346 increments video frame_count
  implication: ordinary paused redraws consume --max-frames independently of successful guest/audio callback rows
- timestamp: 2026-11-11
  checked: same primary source runloop.c6583-6634,6690-6693,7297-7307,7423-7429; input/bsv/bsvmovie.c968-1056; retroarch.c8242 and tasks/task_movie.c373-397
  found: FRAMEADVANCE latches pauseframeadvance, permits its one core_run, then idle special pause polls/sleeps without cached redraw; BSV next-frame read occurs after core_run only. Shutdown calls movie_stop, which logs localized PlaybackEnded regardless of EOF.
  implication: playback-complete/unload is teardown evidence, not causal EOF. Exact original prefix/sentinel can remain unchanged; enter the cap-preserving special pause before waiting.
- timestamp: 2026-11-11
  checked: agent-authored transaction-level regression, Python3.14 root entrypoint
  found: initial fixture run retained in build/phase09/replay-lifetime-red.log (four missing-timeout fixture errors plus four exact symptom failures); repaired fixture causal run retained in replay-lifetime-red-causal.log,7.259s, four delayed-case failures with RetroArch exited before the stdin command and zero-delay cases succeeding
  implication: exact RED-capable deterministic seam exists before implementation; model covers checkpoint, stable pause, per-frame exact prefix, real atomic save helper, captured sequence and neutral post-halt sentinel at unchanged caps
- timestamp: 2026-11-11
  checked: original full-parser lifetime model after minimal pause-entry repair
  found: all eight capture/delay cases pass in16.352s, retained replay-lifetime-green.log; no frontend launch. After isolating independently covered log syntax parsing from this lifetime model, replay-lifetime-green-optimized.log passes in0.488s command walltime.
  implication: full pause/advance/save/halt mechanism is covered; repeated parsing of the same long synthetic prefix was redundant test cost. Existing complete-row and sparse-observation regressions remain intact.
- timestamp: 2026-11-11
  checked: full offline suites after final implementation and test edits
  found: root-entrypoint test_retroarch_smoke.py345tests in18.419s (wall18.92s), one existing skip; test_lb2_frontend.py234tests in5.428s (wall5.61s), all pass. Logs replay-lifetime-full-smoke.log and replay-lifetime-full-lb2.log retained under build/phase09.
  implication: directly adjacent existing transport/parser/capture/sentinel and LB2 contracts remain green; no frontend/native actual launch occurred
- timestamp: 2026-11-11
  checked: exact initial pause-command reversal and restoration against optimized driving regression
  found: restoring PAUSE_TOGGLE yields four delayed-case send-after-exit failures in0.166s (replay-lifetime-revert-red.log); reapplying FRAMEADVANCE passes all eight cases in0.233s (replay-lifetime-reapply-green.log)
  implication: this transition is causal in the source-derived model; zero-delay cases distinguish lifecycle budget loss from general prefix/save failure
- timestamp: 2026-11-11
  checked: independent final save-transition fault injection, no source edits
  found: omit PAUSE_TOGGLE from the physical stdin payload while reporting nominal full write count; all eight cases fail with missing completed-frame save marker in0.272s (replay-lifetime-save-transition-mutant.log)
  implication: regression observes source-required special-pause exit before real HALT_REPLAY/SAVE_STATE effect; nominal command-write success alone cannot green the test

## Resolution

root_cause: ordinary exporter pause caches display frames against the finite frontend max-frames cap while host observation/control waits; frontend lifetime and guest/BSV lifetime are different counters. This is confirmed in exact pinned source and deterministic model. Original retained exit has no recorded exit-trigger/display-count telemetry, so matching the saved exit to this mechanism remains an inference pending fresh parent actuals.
fix: enter exporter FRAMEADVANCE special pause at existing checkpoint; account for its one next original prefix frame in exact capture checks and advance-step metadata. Keep existing atomic PAUSE_TOGGLE/HALT_REPLAY/SAVE_STATE recovery and every mask/capture/sentinel/cap/config unchanged.
oracle_type: derived (exact pinned RetroArch source state machine plus fixed prefix/capture contract)
files_changed: [tests/libretro/retroarch_smoke.py, tests/libretro/test_retroarch_smoke.py]
verification:
  target_test: {result: pass, cases: eight capture/delay cases, oracle: exact prefix/capture/save/halt/sentinel plus unchanged caps}
  mutation_check: {result: pass, method: scoped manual mutation of changed pause command and independent save-transition fault injection, mutant_killed: true, tool_degradation: Stryker not configured for this Python harness}
  no_op_deletion: {result: pass, deletion_justified_by_rca: true, detail: replace cached-redraw pause with source-defined non-redrawing pause; no guest behavior or checks deleted}
  adjacent_tests: {result: pass, suites_run: [test_retroarch_smoke.py, test_lb2_frontend.py], existing_skip: one smoke skip}
  revert_and_reconfirm: {result: pass, bug_returned_on_revert: true, fixed_on_reapply: true}
  guardrail_verdict: accepted (offline repair only)
  actual_proof: pending parent-owned source-bound frontend actual; original exit trigger and exact display-frame count are unavailable

## Handoff

Offline investigation/repair/tests are complete within delegated scope. Keep status
verifying; do not archive or claim Phase09 completion. The parent owns independent
review, source freeze, witness refresh, fresh bindings and actual qualification.
No user action is needed for this offline repair. Preserve all failed actuals and
all RED/fault-injection logs; do not relabel earlier receipts. Exact implementation
change: initial exporter pause command and its advance-step count only. Prior
complete-row waiter, bounded dense capture/sentinel range, original guest masks,
capture point, hostile sentinel, VSync, every time/frame/log cap, importer/seed
hotkey paths and runtime core remain unchanged.

## Eliminated

- hypothesis: paused runloop itself consumes BSV rows to EOF
  evidence: source calls bsv_movie_next_frame only after core_run; both pause branches skip it. Retained actual has no EOF marker and lacks138 guest rows before replay end. PlaybackEnded is also emitted by unconditional shutdown movie_stop.
  timestamp: 2026-11-11
- hypothesis: the wrapper128.629s proves the exporter exceeded its deadline
  evidence: wrapper includes separate production frontend and cleanup; exporter file timestamps span about105s and reported failure is send-after-exit rather than deadline. Exact command times unavailable.
  timestamp: 2026-11-11

## Primary-source references

All links are immutable upstream source at the exact retained source revision:

- https://github.com/libretro/RetroArch/blob/69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576/runloop.h#L63-L77
- https://github.com/libretro/RetroArch/blob/69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576/runloop.c#L6583-L6634
- https://github.com/libretro/RetroArch/blob/69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576/runloop.c#L6690-L6693
- https://github.com/libretro/RetroArch/blob/69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576/runloop.c#L7297-L7327
- https://github.com/libretro/RetroArch/blob/69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576/gfx/video_driver.c#L2836-L2855
- https://github.com/libretro/RetroArch/blob/69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576/gfx/video_driver.c#L4346
- https://github.com/libretro/RetroArch/blob/69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576/input/bsv/bsvmovie.c#L968-L1056
- https://github.com/libretro/RetroArch/blob/69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576/retroarch.c#L8242
- https://github.com/libretro/RetroArch/blob/69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576/tasks/task_movie.c#L373-L397
