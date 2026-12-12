---
status: verifying
trigger: Phase 09 fresh continuation replay reaches EOF before live pause snapshot
created: 2026-11-11
updated: 2026-11-11
audit_acknowledged:
  milestone: v0.3
  at: 2026-12-12
  status: verifying
---

## Symptoms

- Expected: process-local exporter pauses before the fixed neutral capture, saves state, exits, and a distinct importer proves continuation before SRAM policies run.
- Actual: current source-bound continuation failed after 125.690 seconds at observations; no state export or importer ran. Policies and final validators stayed gated.
- Error: frontend exited before the live audio-frame snapshot was accepted.
- Evidence: exporter logs have 3,434 complete audio rows, followed by orderly replay EOF and core unload. Pause target 3,253; capture 3,433. Existing frame/time caps and VSync remain unchanged.
- Timeline: fresh compatibility, route, and paired audio passed at source 06104553; this fresh continuation attempt failed. Historical failures remain immutable.
- Reproduction: existing Phase 09 continuation wrapper with current_overlay.txt. Do not repeat an unchanged actual. Saved root: build/phase09/continuation-policies-e45b5257d0a54019aefdfe2b8f802741/ (confirm invocation/latest root against current checkpoint).

## Current Focus

bug_class: concurrency
hypothesis: the row waiter withholds a complete target prefix while an unrelated later log line remains partial, so the caller cannot issue PAUSE_TOGGLE before replay EOF
next_action: parent reviews the two-file repair, freezes source/witness/manifests and runs a fresh source-bound continuation; no unchanged actual retry or Phase 09 completion claim
test: return complete requested prefix with an incomplete later row, then issue PAUSE_TOGGLE before another read can reach replay EOF
expecting: target prefix accepted immediately, incomplete required row still buffered, malformed complete rows rejected and overshoot exposed to exact caller
candidate_causes: code (moving-tail snapshot requirement); data (finite replay/partial append); environment (delayed command handling or observer scheduling); config (wrong replay/capture coordinates)
and_gate: yes — complete target rows must coexist with an incomplete later append; finite replay EOF turns observer starvation into this observed exit
reasoning_checkpoint:
  hypothesis: waiting for all log bytes to end on newline prevents a complete checkpoint prefix from returning, postponing PAUSE_TOGGLE until finite replay exits
  confirming_evidence:
    - retained traceback is pre-pause waiter -> snapshot reader -> child-exited guard, with 3434 contiguous complete audio rows retained after exit
    - deterministic new regression fails on unchanged harness with the same snapshot-exited error after a complete target and partial next row
  falsification_test: returning the complete target prefix must permit PAUSE_TOGGLE before a second read; if not, this mechanism is insufficient
  fix_rationale: check the requested boundary using already-validated complete lines, instead of imposing quiescence on an unrelated future append; retain full snapshot waiting for callers requiring exact quiescent rows
  blind_spots: historical actual snapshots/interleavings were not recorded; real frontend scheduling, pause handling and source-bound continuation remain parent-owned actual proof
  candidate_causes:
    - code: observer waits on future partial append despite complete target
    - data: finite replay with incomplete later log append
    - environment: delayed observer or command processing can also cause overshoot independently
    - config: wrong capture index or caps contradicted by fixed prefix length and row sequence
  and_gate: yes — code moving-tail wait plus partial append creates starvation; finite replay converts it to observed EOF failure

## Evidence

- timestamp: 2026-11-11
  checked: retained invocation and completion records, current overlay, exporter traceback
  found: latest actual is continuation-policies-e45b5257d0a54019aefdfe2b8f802741 at source 06104553, 125.690s; current_task03_run.txt points at older de35787 source e11d5684. Current overlay matches e45b5257. Traceback is at the pre-pause wait_for_private_frontend_frame_rows call, not paused-state acceptance.
  implication: diagnose the pre-command observer, preserve both failures; the pointer file is stale and parent owns global bookkeeping
- timestamp: 2026-11-11
  checked: read_live_frontend_audio_frame_snapshot, wait_for_private_frontend_frame_rows, log writer, final exporter log
  found: parse_live_frontend_audio_frame_snapshot already validates every complete row and separates partial tail, but snapshot reader retries whenever any tail is partial; waiter cannot inspect target count until snapshot returns. Exporter has contiguous rows 1..3434 then replay EOF; PAUSE_TOGGLE is only issued after row waiter returns.
  implication: an order-violation candidate exists without malformed replay or capture coordinates; complete target must be usable before later partial append finishes
- timestamp: 2026-11-11
  checked: knowledge base, agent skills, project skills and existing timings
  found: MemPalace CLI unavailable; keyword fallback has no direct snapshot/EOF match. No injected agent/project skills found. Existing focused-suite timing estimate is ~19s smoke/~5s LB2; no per-test coverage spectrum, so SBFL skipped. Concurrency checklist finds order violation; no shared read-modify-write or lock cycle.
  implication: use bounded deterministic observer/control scheduling tests, no frontend or host input required
- timestamp: 2026-11-11
  checked: new test_complete_checkpoint_allows_pause_before_partial_tail_reaches_eof on unchanged runtime
  found: deterministic RED, SmokeBlocked frontend exited before the live audio frame snapshot was accepted; complete target was present before a subsequent observer read simulated finite producer completion
  implication: precise observer/control order reproduces cheaply without changing replay padding. Initial module invocation needed the script entry point because this suite imports retroarch_smoke from its directory; corrected command runs the intended test.
- timestamp: 2026-11-11
  checked: complete retained latest exporter log with parse_frontend_audio_frames
  found: 3434 contiguous valid rows from 1 through 3434, last sampled mask 32, replay EOF marker present
  implication: completed target rows were available by replay completion; malformed completed rows are ruled out, but historical live byte interleavings were not captured
- timestamp: 2026-11-11
  checked: focused regression, runtime-only revert/reapply, complete smoke and LB2 suites
  found: initial RED 0.003s; runtime-only revert RED 0.002s with the same snapshot-exited exception; reapply GREEN 0.000s. Focused class GREEN 11 cases 0.004s. Full smoke GREEN 343 cases in 14.721s (one existing skip), LB2 GREEN 238 cases in 4.240s. git diff --check clean for changed code/test files. No frontend, build, OS input or foreground action performed.
  implication: removing the moving-tail dependency is causally sufficient for deterministic scheduling reproduction, with adjacent harness behavior intact

## Eliminated

- hypothesis: replay prefix length or malformed completed audio rows caused this failure
  evidence: final retained log parses contiguous 1..3434, expected capture/pause coordinates are 3433/3253, and deterministic correct rows reproduce the same observer exit
  timestamp: 2026-11-11

## Resolution

root_cause: target-row waiter invokes a whole-tail snapshot before checking the target, so complete target rows plus a partial later append can withhold the pause request until finite replay EOF
oracle_type: specified — process-local row target must be met only by complete valid rows; future incomplete rows must not delay the control handoff
fix: target-row waiter parses validated complete lines directly, returning complete target/overshoot rows despite an incomplete later line; exact quiescent snapshot reader is unchanged. Fixed masks, dual-port replay bytes, capture rows, VSync, frame/time caps, cleanup and state protocol are unchanged.
verification:
  target_test: {result: pass, test: LiveAudioFrameSnapshotTests.test_complete_checkpoint_allows_pause_before_partial_tail_reaches_eof}
  mutation_check: {result: skipped, reason_if_skipped: no Stryker configuration for this Python suite; runtime restoration explicitly exercised by revert_and_reconfirm}
  no_op_deletion: {result: pass, deletion_justified_by_rca: true, explanation: replace inappropriate whole-tail wait with strict complete-line parsing; preserve all complete-row validation and overshoot visibility}
  adjacent_tests: {result: pass, suites_run: [test_retroarch_smoke.py, tests.libretro.test_lb2_frontend], smoke_seconds: 14.721, lb2_seconds: 4.240, smoke_existing_skips: 1}
  revert_and_reconfirm: {result: pass, bug_returned_on_revert: true, fixed_on_reapply: true}
  guardrail_verdict: accepted
  scope: offline deterministic observer/control repair only; actual source-bound frontend continuation/policies unverified and parent-owned
files_changed: [tests/libretro/retroarch_smoke.py, tests/libretro/test_retroarch_smoke.py]
recurrence_guard: complete-target/partial-tail pause-ordering regression plus incomplete-target, malformed-complete-row, overshoot, process-exit and deadline neighbors
why_not_caught: previous regression covered an incomplete required target, but did not cover a complete requested prefix followed by an incomplete later append
status_note: offline repair complete; session deliberately remains verifying until parent-owned actual proof. No archive, commit or global planning update by debug worker.

## Scope and authority

The autonomous run authorizes in-scope harness/test repairs, local verification and independent review. Parent owns source commits, source freeze, pin/witness refresh and actual frontend reruns. Debug worker owns only tests/libretro/retroarch_smoke.py, tests/libretro/test_retroarch_smoke.py, directly required LB2 test changes and this debug record. No frontend, focus, OS input, CUA, permission changes, resource-cap changes or remote writes in the offline repair. Preserve all unrelated edits and private evidence. No commits by debug worker. Native runtime source and media bytes remain unchanged.
