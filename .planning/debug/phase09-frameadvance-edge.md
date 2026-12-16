---
status: verifying
trigger: Phase 09 consecutive FRAMEADVANCE fails to produce next exact guest row
created: 2026-11-11
updated: 2026-11-11
audit_acknowledged:
  milestone: v0.3
  at: 2026-12-12
  status: verifying
---

## Symptoms

- Frozen89f8c782 compatibility/route/paired audio pass strict actuals. Continuation accepts stable special-pause snapshot from the flushed owned log, then a later per-step wait reaches its fixed two-second boundary while the frontend remains live.
- Exact failure: wait_for_private_frontend_frame_rows at exporter line11309, target paused_at+1. No save/import/SRAM policy. Cleanup reaped frontend. Retained final owned log has3,357complete audio rows,150MVS records, noX; latest sparse MVS sample/video3,328. Teardown replay messages do not establish cause.
- Expected: each process-local step corresponds to exactly one unchanged prefix row, with acknowledged transition before another command. Never count/drop missing evidence or enlarge caps.

## Current Focus

hypothesis: the overall invocation deadline may expire inside a later per-step wait; naive command coalescing conflicts with the core input poll before audio publication
bug_class: concurrency (candidate ordering violation; source trace testing can eliminate it)
next_action: parent independently reviews settled source, freezes approved revision, refreshes source-bound witnesses/manifests and owns fresh ordered actuals within existing limits
test: distinguish release-edge loss from exhausted overall budget without launching a frontend
expecting: never add a query barrier unless source-order model reproduces the lost edge; preserve every original cap

reasoning_checkpoint:
  hypothesis: row-wait diagnostic omission prevents distinguishing exhausted invocation budget from a full2s missing-row timeout
  confirming_evidence:
    - retained failure result contains no target/count/budget despite exporter ending approximately120s after creation
    - three new offline diagnostic tests fail because SmokeBlocked.diagnostic is None
  falsification_test: existing waiter already emits target, lastvalid count and entry budget without a postexit/deadline read
  fix_rationale: attach bounded integer facts from the last valid live read; this repairs observability only and does not assert the runtime timeout is fixed
  blind_spots: actual command arrival and perstep timing are unrecorded; frontend/runtime root cause remains unknown
  candidate_causes:
    - code: missing timeout diagnostic
    - environment: host scheduling or emulation performance consumes120s invocation budget
    - code: exceptional input-block path could skip a release poll (unconfirmed)
  and_gate: no for the missing diagnostic; runtime cause remains open and is not collapsed

performance_reasoning_checkpoint:
  hypothesis: reparsing every old numeric audio row on every poll adds avoidable host CPU cost during the long exporter prefix and180-step capture approach
  confirming_evidence:
    - retained3357-row parse costs32.7ms per call
    - retained-row benchmark3253..3433 with361polls parses118663162bytes in11.486s wall/11.151sCPU; prefix-checked candidate parses337822bytes in0.567s wall/0.552sCPU
  falsification_test: same-row same-file incremental benchmark saves no material CPU or fails exact equivalence/corruption controls
  fix_rationale: one exporter-local reader rechecks bounded file identity and every old byte, while fully validating each newly completed numeric line; no guest/control/cap change
  blind_spots: synthetic host-cost measurement does not prove the historical overall-timeout cause or guarantee actual host speed
  candidate_causes:
    - code: duplicate numeric parsing of unchanged evidence
    - environment: variable frontend/core execution or host scheduling can independently exhaust invocation budget
  and_gate: no for measured duplicate-work cost; historical timeout remains open

pause_reasoning_checkpoint:
  hypothesis:0.25s unchanged sparse V can falsely acknowledge pause while guest rows continue, because V is emitted only every32frames
  confirming_evidence:
    - helper compares only latest V; source sparse cadence32frames exceeds0.25s at60Hz
    - asynchronous exporter/importer model exposes in-flight frame crossing the old stability boundary
    - pinned command_get_status1034-1074 reads pause flag during command poll, before a potentially in-flight core finishes
  falsification_test: a still-running sparse-V source cannot make old helper return within0.25s (counterexample tests it)
  fix_rationale: require two sequential PAUSED query replies with identical complete audio-row snapshots between/after them; second reply cannot occur in first drained poll and necessarily follows any in-flight core publication
  blind_spots: no historical per-step timing; repairing false pause does not attribute actual3357-row timeout
  candidate_causes:
    - code: treating sparse V stability as exact pause evidence
    - config: deliberately sparse bounded observation cadence
  and_gate: yes; sparse cadence plus too-short V-only interval jointly permit false pause, preserved cadence requires source-supported acknowledgment instead

## Evidence

- checked: Initial debug KB, project instructions, bounded repair contract, configured debugger skills
  found: No semantic tool available and no matching prior resolution; no configured debugger skills emitted. Project skill directories absent. Existing async/state pattern is a candidate only. SBFL unavailable (no per-test coverage ranking for this timing failure).
  implication: Use direct primary-source ordering evidence and deterministic offline model.
- checked: Pinned upstream runloop.c fetched at69a4f and local reference tree
  found: Download and cached runloop.c sha256 both0a7414cce55674b37a2c08f371b95b1533b83d895bf3d1083d7fc48fb1e8c657. command.c155-163 sets boolean command flags. input/input_driver.c6421-6425 clears those flags before command polling. runloop.c6583-6602 detects rising edge and stores old_frameadvance.
  implication: Two writes alone do not prove separate hotkey edges, but audio ordering must be traced too.
- checked: Core/runloop publication and polling order
  found: src/libretro/libretro_core.c1318 polls before input-state and audio row1459. RA runloop.c4591/4606 poll for late/normal;8060-8067 handles early;8083-8085 only fallback late if not already polled. Next runloop_check_state collects command flags at5644, updates old_frameadvance at6602, then pause-polls at6692. A completed audio row follows the core poll that cleared prior FRAMEADVANCE, so naive next-command-before-release hypothesis is not established and normal path contradicts it.
  implication: Do not add a speculative query barrier. Audit exceptional input-block/menu paths and overall deadline before attribution.
- checked: Pinned stdin query parser lifecycle
  found: command_stdin_poll302-342 calls read_stdin once before parsing. POSIX stdin_stream.c128-141 drains reads BEFORE parsing/reply; command_parse_msg172 onward parses only that buffer. stdin_command_reply293-294 flushes reply. A second query written after first reply cannot join same poll, but extra polls alone are not a diagnosis.
  implication: Sequential queries could bound a release barrier if needed; source proof and causal need remain distinct.
- checked: Retained failing actual metadata
  found: current-20261111T211336Z-6d6aed23a1d5-audio/fresh-state-private/phase09-continuation-74adcec6e81147bbbb65bca0/result.json invocation a63eb6a6dfcf9cf2869c7922 failed exporter11309. Wrapper continuation-policies-b8d0d6b9283c440ab8ba0bad6b4aa605 reports149.6s overall. Exporter config birth/mtime16:23:13; teardown output16:25:13, approximately120s matching owner timeout. Retained log3357 rows; no per-step target/budget history.
  implication: A per-step generic timeout does not establish a full2s wait or lost command. Overall-budget exhaustion is a live alternative; timestamps support but do not prove it.
- checked: Narrow retained-log parse cost
  found: Python3.14 parsed3357 complete rows20times in0.654s,32.7ms per full prefix. This is an isolated measured cost, not retained actual CPU timing.
  implication: Repeated full-prefix parsing is a measurable budget contributor; quantify before proposing optimization.
- checked: Diagnostic regression before implementation
  found: three tests produce four failures and one error because row-wait diagnostic is None; retained /private/tmp/phase09-rowdiag-red.log. No frontend launched.
  implication: Diagnostic-only RED established; it does not reproduce the runtime timeout.
- checked: Per-invocation row reuse performance comparison
  found: build/phase09/frameadvance-edge-row-benchmark.json records361polls of3253..3433 retained-derived numeric rows. Baseline11.486s wall/11.151sCPU,361parse calls/118663162bytes; candidate0.567s wall/0.552sCPU,181parse calls/337822bytes. Both3433complete rows; files read fully and previous prefix compared each call. No frontend/guest launched.
  implication: Material measured host-work reduction; no attribution of retained actual failure. Parent authorized measured duplicate-work remedy.
- checked: Diagnostic-only repair focused checks
  found:18live snapshot/row tests passed after diagnostic fields added; previous RED retained. Last valid count/sequence/entrybudget/readcount cannot trigger an afterexit/deadline diagnostic read.
  implication: Observability omission repaired; no runtime fixed claim.

- checked: Source-faithful asynchronous command lifecycle
  found: Exporter captures181/3433 plus separate4-row importer suffix use queued pipe writes, separate runloop-check/core-poll/audio-publication phases and stored old_frameadvance; real parser/waiters/save/sentinel code passes. The4-step seed-order control also passes with old last-key still true at publication; deliberately omitting the source-required core poll loses command2 and reaches the unchanged2s boundary.
  implication: Normal pinned core poll-before-row ordering contradicts the original rapid-consecutive-command hypothesis. Do not add an unsupported per-step query/sleep.
- checked: Sparse-video pause counterexample and repair
  found: Old helper returns latestV32 after0.275s while modeled guest remains running; next sparse V lies at0.533s. New helper requires separately polled PAUSED replies plus unchanged complete owned audio snapshots; in-flight, still-running/falsePAUSED, resumed, partial required row, exited and expired/late-reply controls pass.
  implication: Confirmed false pause mechanism repaired independently of the unknown historical3357-row timeout cause.
- checked: All directly affected pause consumers
  found: Seed, exporter, importer and process-local active Start-release startup now use the acknowledged helper. Active registration's subsequent count could be read before in-flight row publication, so a universal composite failclosed proof was not established cheaply; the same narrow owned query interface was added instead. Only the explicitly legacy keyboard continuation retains its old V stability helper; no keyboard/OS path expanded. Normal4-step suffix and seed rowwaits keep original control/caps and owned runtime-log bindings.
  implication: No known sparse-V false pause remains in the process-local consumers. Source/input bindings require parent refresh before actuals.
- checked: Fix guardrail controls
  found: build/phase09/frameadvance-edge-guardrails/result.json and per-control logs record original HEAD row waiter RED/fixed GREEN; old sparse pause policy RED/fixed GREEN; unsafe identity/prefix-reader mutant killed/fixed GREEN. No Stryker configuration exists; explicit Python seam mutants were used instead. Diff adds acknowledgment, bounded diagnostics and validated parsing reuse; no masks, capture/sentinel, core, pins, resource caps or guest time were removed/relaxed.
  implication: Offline causal controls establish these harness repairs; parent review and actual workflow verification remain required.
- checked: Settled final full suites and whitespace check
  found: /opt/homebrew/opt/python@3.14/bin/python3.14 -B tests/libretro/test_retroarch_smoke.py passed360tests in22.138s with1existing skip; full test_lb2_frontend.py passed234tests in6.177s; git diff --check passed. Logs: build/phase09/frameadvance-edge-smoke-settled.log and frameadvance-edge-lb2-settled.log. Smoke source sha25695ae3ecf5e860cbe8b50adc8625d9e844b3798dd84b9e81875442b567ef5a5ed; smoke test source fee45cb0166a961655fee6cc3c5fd1752923a01824416a46605971450d2849d8. test_lb2_frontend.py unchanged.
  implication: Settled offline checks establish parser/command/mask/capture/sentinel/seed/suffix regression preservation at these file identities. Parent owns independent review and actual confirmation; no Phase09 completion or frontend claim added.
- checked: Failed development invocations retained in session transcript
  found: Initial diagnostic tests failed on absent diagnostic; incremental-reader test failed on absent class; new-pause tests failed on absent helper. First async lifetime run failed missing save marker because mocked event waiter returned before queued commands; following run failed suffix schedule because fixture used absolute row2 instead of acknowledged suffix baseline. These fixture issues were corrected, every failed actual directory remained untouched, and all final suites pass.
  implication: Offline test setup failures are distinguished from historical actual failures and not relabeled as actual root causes.

## Eliminated

- hypothesis: A completed owned core audio row can precede the source-required core input poll, causing the next normally ordered FRAMEADVANCE to coalesce before release
  evidence: Core and pinned source poll before publication; separate asynchronous exporter/suffix/seed model succeeds while last-key remains true at publication. The coalescing appears only when the required core poll is deliberately omitted.
  timestamp: 2026-11-11

## Primary sources and claim limits

- [Pinned command flag assignment and parser](https://github.com/libretro/RetroArch/blob/69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576/command.c#L151):155-163 flag map,170-179 buffered message parsing,302-342 stdin poll; query reply fflush at293-294; status pause flag1048-1052.
- [Pinned POSIX read_stdin](https://github.com/libretro/RetroArch/blob/69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576/libretro-common/streams/stdin_stream.c#L128):128-141 drains reads before command parsing/replies, so postreply query2 cannot join query1's poll.
- [Pinned command-state clearing](https://github.com/libretro/RetroArch/blob/69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576/input/input_driver.c#L6416):6421-6425 clears flags before poll;6085-6089 also has a blocked-input early return. That exceptional path is not modeled as normal operation, so this is not a generalized frontend claim or proof of the historical command timing.
- [Pinned runloop last-key/pause order](https://github.com/libretro/RetroArch/blob/69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576/runloop.c#L6583):6583-6602 rising edge/old key,6690-6693 pause poll;4591/4606/8060-8085 late/normal/early core poll variants;7326 cached redraw remains unchanged.
- Local owned core src/libretro/libretro_core.c:1318 input poll,1459 audio row after completed guest/video/audio delivery. Source-derived offline model is not hardware truth or fresh actual qualification.

## Resolution

root_cause: Historical runtime timeout remains unproven (overall120s budget is supported by retained timestamps; no per-step target/budget history). Confirmed separate harness defects are sparse-V-only false pause acknowledgment, repeated numeric parsing of unchanged prefix, and absent last-valid timeout facts.
fix: Two separately polled PAUSED replies with unchanged exact owned-audio rows at all process-local pause consumers; one exporter-local reader rechecks bounded file identity and every previous byte while parsing newly completed rows; row-wait errors retain target/last-complete sequence/count, entry budget and read count privately.
oracle_type: derived (pinned command/runloop/core ordering and frozen exact row/mask/capture/sentinel contracts)
files_changed: [tests/libretro/retroarch_smoke.py, tests/libretro/test_retroarch_smoke.py]
verification:
  target_tests: pass (real exporter/parser/atomic save/sentinel/importer suffix; source-ordered seed; pause/row diagnostics/reader boundaries)
  mutation_check: explicit Python identity/prefix mutant killed; Stryker unavailable/not configured
  no_op_detector: pass (adds source-supported acknowledgment and validation; no deleted acceptance behavior)
  adjacent_tests: pass (settled root smoke360tests22.138s,1existing skip; LB2234tests6.177s)
  revert_reconfirm: pass (old HEAD row waiter and old pause policy reproduce diagnostic/false-pause failures; restored implementation passes)
  guardrail_verdict: accepted for offline harness repair; independent parent review and actual confirmation still pending
  actual_workflow: not run by this worker; parent owns fresh actuals, source freezes, witnesses and bindings

## Handoff

Source is settled; status stays verifying, not resolved. Parent is next actor for independent review, source freeze and fresh bound actuals. No user input/action is needed for this offline handoff. No frontend/native actual, focus/input/permission action, pin/cap/core/media change, commit or archive was performed. Context can be cleared after preserving this checkout and the ignored build/phase09 benchmark/guardrail/final-suite artifacts; all retained actual directories remain unchanged.

## Scope and authority

Offline in-scope harness/test repair is authorized. Worker owns tests/libretro/retroarch_smoke.py, tests/libretro/test_retroarch_smoke.py, directly necessary tests/libretro/test_lb2_frontend.py, this record and ignored diagnostics. Parent owns commits/source bindings/global planning/witness/actuals. No frontend/native qualification, focus/OS input/permissions/CUA, core/media/pin changes or cap relaxation. Preserve all prior repairs and failed actuals; shared codebase, no revert of others. Audit directly affected exporter, short suffix and seed command consumers together. Add bounded private target/last-complete-row diagnostics using last valid read if needed; never read after exit/deadline merely for a diagnostic. No user action needed.
