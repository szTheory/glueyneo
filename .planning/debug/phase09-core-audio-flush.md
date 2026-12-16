---
status: verifying
trigger: Phase 09 paused frontend leaves an incomplete core audio record in process log
created: 2026-11-11
updated: 2026-11-11
audit_acknowledged:
  milestone: v0.3
  at: 2026-12-12
  status: verifying
---

## Symptoms

- Frozenf97e1061 compatibility/route/paired audio pass strict actuals. Continuation special pause holds, then exact audio snapshot waits until its fixed deadline.
- New private diagnostic establishes a55-byte pending core/audio record with only3numeric fields,3,291complete rows. Reader correctly refuses it. No save/import/SRAM proof. All failure data preserved; frontend reaped.
- Expected: every counted audio record must be complete and validated. A paused producer must not strand required evidence behind buffering. Never drop/count the fragment.

## Current Focus

bug_class: bohrbug (buffer occupancy determines the exact split; paused producer makes missing flush deterministic)
hypothesis: continuation readers use the buffered macOS stdout mirror instead of the owned flushed logfile, so a special pause strands already-produced audio rows
next_action: parent independently reviews the eight source substitutions and tests, freezes reviewed source, refreshes witness/bindings, allocates fresh manifests and runs ordered bounded actuals
test: offline controls complete; fresh actual pause/capture/restore/suffix and both SRAM policies remain parent-owned and unverified
expecting: parent accepts only fresh source-bound actual evidence; do not relabel historical failures or mark Phase09 complete from offline results
reasoning_checkpoint:
  hypothesis: continuation audio evidence stalls because process-output.log is the unflushed stdout mirror while retroarch.log is flushed after each core log callback
  confirming_evidence:
    - Pinned runloop.c libretro_log_cb routes INFO to RARCH_LOG_OUTPUT_V; verbosity.h aliases it to RARCH_LOG_V; macOS verbosity.c printf stdout lacks fflush, while owned fp fprintf/vfprintf is followed by fflush.
    - _start_continuation_frontend redirects stdout and stderr directly to process-output.log; no BoundedFrontendLog pump is involved. Its MVS collector already reads retroarch.log.
    - Exact retained diagnostic prefix has 3291 complete rows and 55-byte row3292 fragment; its digest matches that byte prefix of retained process-output.log. Owned logfile contains the complete exact row3292. Both final logs contain 3296 rows after cleanup; final files alone do not prove historical pause-time counts.
  falsification_test: a deterministic paused-producer transaction reading the owned flushed path must complete exact masks/capture/sentinel while the original mirrored path blocks; otherwise source selection alone is insufficient
  fix_rationale: use the already-owned per-message flushed logger for continuation audio evidence and retain process output for command replies; preserve parser, masks, captures, bounds, source/config bindings and save checks
  blind_spots: no fresh frontend actual is authorized to this worker; historical owned logfile was retained after cleanup, so pause-time equivalence must be established prospectively by the parent
  candidate_causes:
    - code: live audio callers use process-output.log although continuation MVS evidence uses owned retroarch.log
    - environment: macOS stdout redirected to a regular file is buffered and logger does not flush it
    - data: truncated/malformed core audio generation (disfavored by full matching row after flush)
  and_gate: yes; wrong evidence source and unflushed producer mirror combine with special pause; selecting flushed source removes the harness dependency without changing producer or guest

## Scope and authority

Offline in-scope harness/test repair is authorized. Worker owns tests/libretro/retroarch_smoke.py, tests/libretro/test_retroarch_smoke.py, directly required tests/libretro/test_lb2_frontend.py, this record and ignored diagnostic artifacts. Parent owns commits/source bindings/global planning/witness/actuals. No frontend/native launch, focus/OS input/permissions/CUA, core/media/pin changes or cap relaxation. Preserve previous repairs and failures; shared codebase, no revert of others. Audit the evidence source and buffering first: nonblocking BoundedFrontendLog pump uses os.read and flushes each chunk, so its behavior alone does not establish producer stdio flushing. Compare the owned frontend log already used by MVSObservationCollector with the process stderr mirror; do not assume they contain different or complete audio without checking. Controlled advancement is only a candidate if source-backed accounting retains every exact guest input and capture/sentinel bound. No user action needed for this diagnosis.

## Evidence

- 2026-11-11: KB reviewed; no matching resolved audio-mirror buffering case. MemPalace unavailable. No project skills directories or configured agent skills. SBFL skipped: no per-test coverage spectrum. Existing timing evidence is smoke 25.7s and LB2 24.8s; use a narrow exporter reproduction before the two root suites.
- 2026-11-11: Common-pattern scan matched Async/Timing and Environment/Config. Traced complete relevant logger, startup, snapshot, row-waiter, pause, active-scene and continuation functions. Active-scene lane disables file logging and drains authoritative stderr with BoundedFrontendLog, so it must retain its existing process_log source.
- 2026-11-11: Exact current overlay points to ignored current-20261111T204419Z-dd035c90b745 allocation. Its private result identifies snapshot failure with 338440 process-output bytes, 3291 complete audio rows and a 55-byte core audio fragment. The retained prefix's tail digest matches the diagnostic. Both final logs contain 3296 valid rows; owned retroarch.log includes complete row3292. Failed invocation remains untouched.
- 2026-11-11: Pinned primary source local copy: runloop.c INFO logger callback, verbosity.h aliases, verbosity.c RARCH_LOG_V macOS mirror and fp flush establish the buffering boundary. Continuation stdout+stderr go directly to a file; active-scene stderr pump is a separate route. Official immutable fetch verification pending.
- 2026-11-11: Official immutable raw GitHub fetch matches all local bytes: verbosity.c SHA256 bc2dc982e94d2a1fb595cf8eb2dda2bcfcb15f051bb03079b60ec3839f6a3fb8; verbosity.h 63bb7ad6fa0af3532dd893890a40fb23255c95137dd38459aa3b73efb610dd2e; runloop.c 0a7414cce55674b37a2c08f371b95b1533b83d895bf3d1083d7fc48fb1e8c657. The browser fetch returned cache misses; bounded urllib fetch succeeded. References: https://github.com/libretro/RetroArch/blob/69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576/verbosity.c#L304-L346, verbosity.h#L235, runloop.c#L907-L909.
- 2026-11-11: Baseline RED: root-entrypoint unittest discovery, InputOnlyReplayTests.test_fresh_exporter_pause_advance_save_lifetime_preserves_frontend_cap, 0.520s; both new buffered-mirror cases (capture181/182) fail with live audio snapshot fixed-boundary deadline. Only test changed. After eight continuation-source substitutions, original exporter suite passes in1.111s; source-distinguishing SRAM seed test passes in0.010s.
- 2026-11-11: Extended the same real-transaction model through fresh importer and four fixed suffix frames. First test-development run failed in1.785s with five mock TypeErrors (new importer passes poll_interval keyword to old lambda). Corrected only test-double kwargs handling; settled holistic test passes in1.955s, including incomplete owned baseline/row, wrong suffix mask and suffix overshoot negatives. This was a regression-fixture defect, not an actual frontend result. No frontend/native actual invoked.
- 2026-11-11: Real buffered-file controls cover mirror splits at1,55,last-byte, hold remaining core row bytes in a live BufferedWriter and assert exact owned-log rows without flushing/advancing mirror. After explicit teardown flush both files match, demonstrating why final-file equality cannot establish pause-time equivalence. Test passed in0.005s.
- 2026-11-11: Causal/source-binding matrix retained at build/phase09/core-audio-flush-offline/run-cf7511a1ed2c45048b30085579ad706d/results.json. It executes root-entrypoint subprocesses with60s command timeouts against isolated in-memory module variants while leaving shared source unchanged. All-eight source reversal restores failure in2.162s; all eight individual source mutations are killed (1.931–2.827s each), with intended fixed-boundary/source-binding failures and no incidental TypeErrors. Fixed reapplication passes the three driving tests in2.451s. Stryker is not configured for this Python repository; this explicit scoped mutation matrix supplies the signal without adding a dependency.
- 2026-11-11: Full root-entrypoint smoke passes in24.477s wall (350 tests, one existing original-callback-trace integration skip); full LB2 contract suite passes in8.067s wall (238 tests). Commands use /opt/homebrew/opt/python@3.14/bin/python3.14 -B -m unittest discover -s tests/libretro -p test_retroarch_smoke.py or test_lb2_frontend.py. Captured logs and exact commands/identities remain under the ignored matrix directory. Both source and test SHA256 remain equal to the frozen inputs throughout and after verification; git diff --check passes. No tests/libretro/test_lb2_frontend.py edit was necessary.
- 2026-11-11: Diff reviewed for behavior deletion: exactly eight existing audio-read source arguments changed plus one source-grounded comment; no parser, mask, frame count, timing/capture/sentinel, state/save, source/config identity, cap or active-scene stderr behavior changed. Holistic test asserts all exact counts share the collector's owned logfile and preserves exact exporter prefix/save/sentinel, four importer suffix masks and original caps; negative evidence cannot cause blind additional steps. Initial transient fixture failures and baseline RED are retained in this session; matrix baseline and mutant failure logs remain immutable ignored artifacts.

## Eliminated

- hypothesis: BoundedFrontendLog reader buffers until 64KiB and strands data
  evidence: pump uses nonblocking os.read and flushes each retained chunk; failing continuation launch does not use this pump at all
  timestamp: 2026-11-11

## Resolution

root_cause: continuation audio readers consumed the unflushed macOS stdout mirror instead of the owned per-message-flushed RetroArch logfile; special pause stopped producer callbacks while the mirror retained a partial row
oracle_type: derived (pinned logger flush semantics plus existing exact guest input/capture/save contract)
fix: bind all eight seed/exporter/importer exact audio snapshot/wait calls to the same owned logfile as their MVS collector; preserve process output for command replies and active-scene authoritative stderr
verification:
  target_test: {result: pass, evidence: "real exporter/parser/pause/save/sentinel and importer four-frame suffix; seed source binding; real buffered files"}
  mutation_check: {result: pass, method: "eight individually reversed source arguments in isolated modules", mutant_killed: "8/8", stryker: "unavailable/unconfigured for Python; no dependency added"}
  no_op_deletion: {result: pass, deletion_justified_by_rca: false, evidence: "source argument substitutions only; all guest/accounting/strictness gates retained"}
  adjacent_tests: {result: pass, suites_run: ["root smoke 24.477s wall", "root LB2 8.067s wall"], existing_skip: "original callback trace requires separate local integration command"}
  revert_and_reconfirm: {result: pass, bug_returned_on_revert: true, fixed_on_reapply: true, method: "isolated source variants preserve shared working tree"}
  guardrail_verdict: accepted
  scope: "offline repair only; fresh frontend/native actuals, independent parent review, freeze/witness/bindings and final acceptance remain pending"
files_changed: [tests/libretro/retroarch_smoke.py, tests/libretro/test_retroarch_smoke.py]

## Handoff

Session remains verifying. No commit, archive, global planning edit or Phase09 completion was performed. Parent is the next actor and owns independent review, source freeze, fresh witness/bindings/manifests and ordered actuals. No user input is needed for this offline result. Preserve the current checkout and ignored source/command/failure artifacts. Existing failed actual invocation is unchanged; selecting the correct log is the candidate actual remedy supported by pinned logger semantics and causal offline controls, not a claim of fresh game continuation or policy acceptance.
