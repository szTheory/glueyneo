---
status: verifying
trigger: Phase 09 exporter cannot reach fixed pause target within overall deadline
created: 2026-11-11
updated: 2026-11-11
audit_acknowledged:
  milestone: v0.3
  at: 2026-12-12
  status: verifying
---

## Symptoms

- Sourcec34bed43 strict compatibility/route/audio pass. External unrelated RetroArch instance closed naturally; a new resume wrapper finalized and strict-validated the preserved audio without rewriting the original failed wrapper.
- Fresh continuation fails before pause at its first target-row wait. Target3,253;2,731complete rows/lastseq2,731;15,105reads; entry budget116,048ms. Frontend remained live until deadline; final log2,733rows. No incomplete-tail/EOF/observation exhaustion evidence. Owned cleanup complete, workspace owner released.
- Expected: original fixed input/capture schedule must reach its existing checkpoints with VSyncON and all original caps. Never skip rows, shorten schedule or enlarge caps to qualify it.

## Current Focus

hypothesis: target waits unnecessarily detach the whole validated row history on every below-target poll; removing those duplicate copies reduces a measured deterministic host cost without explaining the historical timeout
next_action: parent independently reviews the settled two-file offline diff, freezes source and refreshes only stale bindings before its authorized bounded actual acceptance; retain all prior failed roots and this session in verifying status
test: completed baseline RED/fixed GREEN/isolated revert RED/reapply GREEN; all targeted safety tests, supplemental mutants, paired same-scale reader and real target-loop measurements, full root-entrypoint smoke/LB2 and diff checks pass
expecting: parent acceptance evidence is still needed; this verified deterministic host-work reduction does not prove the historical timeout repaired or complete Phase 09

reasoning_checkpoint:
  hypothesis: PrivateFrontendFrameRows.read copies every cached row and nested chip dict on every poll because its interface always returns detached history, even when the target waiter needs only count and last sequence
  confirming_evidence:
    - full file-backed baseline measured 6.458 CPU seconds in reader self time dominated by its history-copy loop
    - direct source trace shows cached target waiter calls read before comparing len(rows), and read unconditionally copies all prior rows
    - parent's bounded background frontend diagnostic reached target under unchanged settings; this does not prove the historical failure cause
  falsification_test: an instrumented baseline target wait that grows 0, 1, partial 2, then 3 complete rows must detect history iteration before target 2; if it does not, the selected copy hypothesis is wrong
  fix_rationale: preserve every validated file read and parse, expose validated count/last sequence without copying, and detach history only on return; direct read callers keep existing detached behavior
  blind_spots: synthetic arrival timing excludes simultaneous frontend contention and cannot verify historical deadline repair; parent owns actual acceptance
  candidate_causes:
    - code - unconditional repeated whole-history detached copying is measured and selected for narrow repair
    - environment - guest CPU and shared-host scheduling may contribute to the historical deadline miss
    - config - VSync/frontend behavior remains a historical candidate, outside repair scope
    - data - history growth amplifies repeat copying at 3,253 rows and 15,105 polls
  and_gate: no for duplicate-copy cost itself, which reproduces offline; unresolved for historical timeout and no complete historical causal set claimed

bug_class: bohrbug (selected repeated-copy cost reproduces deterministically offline)
historical_failure_class: heisenbug-mandelbug (host-throughput/deadline sensitivity; complete cause remains unproven)
candidate_causes: code - repeated full-prefix IO and detached copies; config - frontend VSync/background pacing; environment - native Debug guest CPU throughput; data - 3,253-row scale
and_gate: unresolved; native cost plus frontend-specific overhead may combine, but a historical causal set is not confirmed

## Evidence

- 2026-11-11: MemPalace tool/CLI unavailable; keyword KB fallback found no matching throughput resolution. SBFL skipped: no failing per-test coverage spectrum. Existing 361-poll benchmark measured 11.486s full reparsing vs 0.567s incremental reading, but omits full growth/15,105-poll cost. Existing 13.880s native witness covered only 1,214 input samples at an earlier source, so cannot establish current 3,253-row throughput. Exact overlay, failure receipt and invocation match current symptom; failed actual remains untouched.
- 2026-11-11: Exact current private diagnostic confirms 116,048ms entry budget, target3,253,15,105reads,lastcomplete2,731. Final owned log parses2,733 complete rows with newline and no pending tail; it cannot reconstruct historical row-arrival times. Current exporter config explicitly retains video_vsync=true and video_driver=gl. Neither that setting nor background behavior is by itself proof of the delay's cause.
- 2026-11-11: Full actual PrivateFrontendFrameRows.read benchmark used15,105 file-backed polls with linear growth0..3,253,334,485final bytes from a prior retained complete exporter. Every read includes bounded regular-file/identity checks, full-prefix byte read/comparison and detached top-level/chip copies. Profiled total9.833529s wall/9.578371s CPU; unprofiled8.093091s wall/7.994888s CPU. cProfile: reader7.549s cumulative,6.458s self (principally copies); safe-file read0.683s; numeric parse0.136s. Synthetic linear arrival is representative scale, not a reconstruction of historical arrivals. File append producer cost is included; sleep, liveness checks, frontend callbacks and contention from a simultaneous frontend are excluded. This does not establish the actual waiter's total CPU cost or causal contribution.
- 2026-11-11: First owned native slice used current Debug sdk_state_process and accepted current normalized media bundle. It was killed/reaped only by its own supervisor at30.004079s hard timeout,28.748203s child user/0.519534s system. Sampling emitted no profile in sandbox; read-only ps was denied. Failed slice and empty logs remain preserved. No unrelated process was signalled.
- 2026-11-11: A second slice was justified because the first measured only a lower bound and sampling was unavailable. Parent concurred with <=60s native authority. Narrow per-command escalation permitted owned-PID sampling. Second native local-export completed/pass in48.906809s wall,46.500884s child user/1.264436s system (child usage includes sample helper). Sample ran5s at1ms, starting about2s after launch;4,144main-thread samples. Approximately3,318(80.1%) samples are guest frame-budget execution; major call sites are sound catchup1,449 and main CPU1,412; rendering accounts for roughly700samples, witness observation roughly120. Top leaf counts execute_one555,z80_tick325,sprite-line draw194,sound advance151. This early interval is not a whole-run distribution. Debug cache/generated flags contain -g and no optimization option. Sampled native run includes test-hook/witness overhead and excludes RetroArch, VSync, GL, frontend log callbacks and actual supervisor contention.
- 2026-11-11: Final input comparison corrected an initial overstatement: native diagnostic used3,253 accepted route masks plus4neutral future masks, while the continuation prepends a neutral bootstrap callback. Actual failed2,733 masks equal the prefix of [0]+native route masks, not native masks directly (first nonzero actual537/native536). Native is representative same-route/media with one-row phase shift, NOT exact continuation reproduction. No further run was made. Its synthetic4neutral suffix is diagnostic only; no continuation/state-equivalence acceptance claim follows.
- 2026-11-11: Native runner and bundle digests match before/after each slice; identifiers, complete argv, exact schedules, timings and private sample are retained under ignored owner-only build/phase09/export-progress-offline/. Native result reports frozen c34bed43 source, Debug, sanitizerNONE. No tracked runtime/harness/test files changed; no tests/builds/frontend actuals, focus, OS input, permission settings, C/profile/pin/pacing changes, commits or archive occurred.
- 2026-11-11: Parent selected only the measured Python duplicate-copy remedy after its independent frontend profile. Agent-authored specified-oracle regression grows a real file through empty, singleton, partial second row, and three complete rows plus partial fourth. Baseline fails at singleton history iteration below target 2. Every poll must still perform real file/identity/prefix checks; final return must retain all complete overshoot and isolate nested aliases. Next: implement count/last-sequence progress plus detached snapshot and rerun this exact test.
- 2026-11-11: Fixed LiveAudioFrameSnapshotTests pass all 25 tests in 0.193s. New checks cover below-target file rewrite/truncation/replacement/symlink/malformed/unavailable/byte ceiling, 8,191/8,192/8,193 frame boundaries and unrelated lines at the ceiling, and cached timeout/exit last-valid diagnostics without extra reads/copies. No detached copy occurs below target; one return copy includes all complete overshoot and leaves nested chip evidence unaliased. Direct read retains its existing detached snapshot behavior. Full suites and benchmarks remain pending.
- 2026-11-11: Isolated original source module and settled fixed module ran the exact same agent-authored driving regression: baseline RED, fixed GREEN, semantic revert RED, reapply GREEN. Each RED has one specified assertion failure on singleton history copying, with no import/setup error. This avoids stashing/reverting shared worktree edits or any previously accepted repair. Logs copy-repair-{baseline-red,fixed-green,revert-red,reapply-green}.log retain all outcomes.
- 2026-11-11: Paired measurements use the same retained real owned-log prefix (334,485 bytes), linearly grown from 0 through 3,253 complete rows over 15,105 actual file-backed polls. Producer appends, regular-file/identity/bounded-read/full-prefix checks and final complete detached snapshot are included. Unprofiled reader baseline10.496281s wall/10.224698s CPU versus fixed progress+snapshot1.070817/0.925176; real target waiter baseline15.099255/14.427562 versus fixed1.358067/1.276650. Profiled reader baseline20.322028/18.370227 versus fixed2.461520/1.892171; profiled target waiter baseline21.540441/19.266154 versus fixed2.243391/1.926897. cProfile counts confirm BOTH variants retain15,105 read_frontend_log calls and3,253 appended numeric parses; each fixed variant performs exactly ONE detached snapshot. These are sequential single-pair measurements, not a randomized/stability performance study; host variation is possible. Target loop uses the real waiter with only liveness always-live and clock/sleep dependencies simulated. No sleeps, live frontend contention or scheduling are measured; synthetic linear arrivals do not reconstruct the historical failure.
- 2026-11-11: Full settled root-entrypoint smoke suite passes364 tests in22.891s (23.408228s supervisor wall), one existing integration skip; full LB2 suite passes238 tests in6.523s (6.649329s supervisor wall). Per-suite hard timeout90s; no timeout or failure. Expected argparse-negative output remains in the LB2 log. Smoke source, smoke test and unchanged LB2 test SHA256 match before/after all full checks. Three supplemental manual mutants are killed by the driving test: duplicate copies below target, truncated overshoot, nested chip aliases. Stryker is unavailable/unconfigured for this Python/C repository and is explicitly skipped rather than silently passed.
- 2026-11-11: git diff --check passes. Only owned smoke harness/test files changed; LB2 test did not need edits. Initial read-only profile-count extraction passed a Path to pstats.Stats and failed with TypeError; rerun with str(path) succeeded and saved copy-repair-profile-counts.json without rerunning any measurement. No native/frontend launch, focus, OS input/permissions/CUA, runtime/pacing/settings/cap/pin changes, commits, archive, global-planning edits or Phase09 completion occurred during the selected repair.

## Eliminated

- hypothesis: existing suffix-only 361-poll benchmark establishes full exporter supervisor cost
  evidence: full-scale15,105poll benchmark costs8.093s unprofiled and exposes detached-copy work omitted by that argument
  timestamp: 2026-11-11
- hypothesis: current timeout is another incomplete-tail or replay-EOF condition
  evidence: exact private diagnostic stops at2,731 below target3,253 with frontend live; final log2,733complete rows has no pending-tail/exhaustion evidence
  timestamp: 2026-11-11
- hypothesis: measured native schedule is an exact reproduction of fresh exporter masks
  evidence: fresh exporter includes an additional neutral bootstrap callback; exact comparison found a one-row shift
  timestamp: 2026-11-11

## Resolution

root_cause: selected deterministic host-work defect is unconditional detached whole-history copying below target; historical throughput failure remains unresolved and substantial guest CPU work is not a proven complete historical explanation
fix: separate validated count/last-sequence progress from a detached snapshot; cached target waiter validates each poll and returns one full detached snapshot at target, preserving overshoot; direct read behavior and all safety checks remain intact
oracle_type: specified - no history copying below target, exact complete overshoot, detached nested evidence, unchanged fail-closed file/record/limit and last-valid deadline/exit diagnostics
files_changed: [tests/libretro/retroarch_smoke.py, tests/libretro/test_retroarch_smoke.py, this debug record; ignored diagnostic scripts/artifacts]
verification:
  target_test: {result: pass, baseline_red: true, fixed_green: true, complete_overshoot: true, nested_alias_isolation: true, below_target_copies: 0, target_return_copies: 1}
  mutation_check: {result: skipped, reason_if_skipped: Python/C repository has no configured Stryker runner, supplemental_manual_mutants_killed: 3, supplemental_total: 3}
  no_op_deletion: {result: pass, deletion_justified_by_rca: true, explanation: duplicate detached copies below target are removed by moving the existing copy loop to snapshot; every file/parse/limit check and complete return remains}
  adjacent_tests: {result: pass, suites_run: [root-entrypoint test_retroarch_smoke.py, root-entrypoint test_lb2_frontend.py], smoke_tests: 364, smoke_seconds: 22.891, smoke_existing_skips: 1, lb2_tests: 238, lb2_seconds: 6.523, source_identity_stable: true}
  revert_and_reconfirm: {result: pass, bug_returned_on_revert: true, fixed_on_reapply: true, method: isolated original and fixed modules; shared worktree and accepted prior fixes never reverted}
  guardrail_verdict: accepted
  guardrail_scope: selected offline copy-cost repair only; historical timeout acceptance pending
  reader: paired actual full file-backed safe IO/prefix workloads and real target waiter each retain15105 reads and3253 numeric parses; fixed detached snapshot count1
  native: first30s timeout preserved; second<=60s native slice completed/pass with immutable input/runner identity and owned5s sample; one-row comparability limitation explicit
  frontend_actual_acceptance: pending parent; historical deadline repair unproven, no further native or frontend run by repair worker
  status: verifying; offline repair complete for parent review, no resolved/archive or Phase09 completion claim

## Commands and retained detail

- `/opt/homebrew/opt/python@3.14/bin/python3.14 -B build/phase09/export-progress-offline/measure_reader.py` (profiled full reader run).
- Same command with `--unprofiled` (instrumentation-free full reader timing).
- `/opt/homebrew/opt/python@3.14/bin/python3.14 -B build/phase09/export-progress-offline/measure_native.py` (first30s failed slice).
- Same command with `--profile`, narrowly escalated for native owned-process sampling (second60s hard-bound slice). Complete native argv, identities, schedule and sampler status are in each private native-invocation/result JSON and stdout/sample files. First artifacts were not overwritten.
- `/opt/homebrew/opt/python@3.14/bin/python3.14 -B tests/libretro/test_retroarch_smoke.py LiveAudioFrameSnapshotTests.test_incremental_target_wait_detaches_all_rows_only_once_at_target` (original RED then fixed GREEN; same regression also captured through isolated modules below).
- `/opt/homebrew/opt/python@3.14/bin/python3.14 -B tests/libretro/test_retroarch_smoke.py LiveAudioFrameSnapshotTests` (targeted safety regression).
- `/opt/homebrew/opt/python@3.14/bin/python3.14 -B build/phase09/export-progress-offline/measure_copy_repair.py` (paired reader/progress and real target-loop measurements, profile/unprofiled, causal reconfirm; copy-repair-results.json and per-mode .prof/profile text plus RED/GREEN logs).
- `/opt/homebrew/opt/python@3.14/bin/python3.14 -B build/phase09/export-progress-offline/verify_copy_repair.py` (supplemental mutants and two bounded full suites; exact source identities/argv/timings in copy-repair-verification.json).
- Full root suite commands executed by that supervisor: `/opt/homebrew/opt/python@3.14/bin/python3.14 -B -m unittest discover -s tests/libretro -p test_retroarch_smoke.py` and the same with `-p test_lb2_frontend.py`.
- Implementation: tests/libretro/retroarch_smoke.py waiter3343, read_progress4056, snapshot4082, legacy read4089. Regressions: tests/libretro/test_retroarch_smoke.py no-copy/overshoot/alias8357, below-target negatives8445, frame ceilings8484, cached diagnostics8504. Detached full snapshot is the existing row/chip copy loop; direct read callers and uncached waiters retain their behavior.
- Parent acts next. No user confirmation is needed for the routine remaining diagnosis. Preserve checkout and ignored evidence. Context can be cleared; resume from this Current Focus. Historical failure and Phase09 remain unresolved.

## Scope and authority

Current selected repair authority supersedes earlier diagnostic-run permission: offline Python harness/test repair and benchmarks only; NO further native or frontend launches/profiles. Worker owns this record, ignored profiling artifacts and in-scope tests/libretro harness/tests. Parent owns independent review, commits/source bindings/global planning/witness and actual frontend acceptance. No focus/OS input/permissions/CUA, runtime C, VSync/core/media/pin/cap/poll interval/guest change. Preserve all private evidence outside Git, all failed results, unrelated edits and accepted prior fixes. Session remains verifying because historical cause/actual acceptance are pending; no user checkpoint is needed for the completed offline scope. Parent acts next.
