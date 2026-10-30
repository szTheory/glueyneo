---
phase: 04
source_commit: 06c29b5d
review_commit: cea9fd6c
status: fixed
---

# Phase 04 execution-resumption repairs

These bounded repairs were made inside the authorized execute step after the
current-source review. All 11 existing plans remain execution-complete; no new
phase or compatibility scope was introduced.

## Fixed Issues

### WR-04: Timer scheduling overflow creates a captured state that restore rejects

Before repair, the admission reproducer at `now = total_clocks = UINT64_MAX`
reported successful timer start, size and capture, then restore returned
`INVALID_ARGUMENT` / `INVARIANT` at wrapper timer flag offset 40. The new test
failed with expected LIMIT (6), observed OK (0): 10 tests, one failure.

`ymfm_set_timer` now latches the existing LIMIT failure when the deadline cannot
be represented. The write, state sizing and capture report LIMIT until reset.
The regression verifies reset recovery and accepts a represented Timer A
deadline exactly at UINT64_MAX. No saturation, wrap or hardware timing claim.
Targeted admission/YM CTest passes 2/2, with ten named admission cases. The
original runtime failure is preserved here; raw local logs remain ignored.

### WR-05: Hostile-control assertion totals omit executed checks

Before repair, the hostile matrix contributed 43 cases / 1,041 assertions and
the five negative-control processes contributed 44 assertions (7+7+10+10+10).
The supervisor reported 48 cases / 1,046 assertions, counting only five control
assertions. It now validates each result and emitted case/assertion denominator,
requires exactly the intended failing assertion, and sums actual counters.
The corrected real supervisor reports 48 / 1,085. Four Python tests cover the
reporting contract and malformed, missing, duplicate or extra failure records.
The integrated state suite passes 13 CTests / 2,619 assertions; the +39 change
is denominator correction, not newly added SDK assertions.

## Repair Review

Independent focused review at `cea9fd6c` reports zero new findings and closes
both warnings. Original reports remain in `history/`; prior WR-01 and Info
backlog dispositions remain separate. Updated rights hashes cite repair
commit `06c29b5d`; current rights-revision and source-only scans report zero
errors/findings.

## Verification Run Dispositions

The first sanitizer run returned `source identity changed while installed
sanitizer controls were running`: provenance was committed during that run.
Its failed local result is retained at `build/phase04-resumption/sanitizer.log`.
It does not qualify sanitizer behavior; rerun against a stable source is required.

Phase 04 is the first phase in current milestone v0.2, so the prior-phase
regression gate has no earlier v0.2 phase to execute. Archived v0.1 results stay
historical. Current state and affected sanitizer checks remain required.

No hosted CI/CD run was launched by this invocation. Hosted timing data is
unavailable for this local repair; no measured hosted speedup is claimed.
The integrated local state run took 53.59 seconds; its cold-build segment was
3.12 seconds. Reused entrypoints and a bounded focused repair review avoid
repeating unrelated gameplay and package campaigns.

## Stable-source sanitizer result — 2026-10-30

`python3 tools/verify_sdk.py --suite sanitizer` returned exit 0 and an SDK_VERIFY
pass at source `cee23b84b828840857235c0ee051651668c3d9c1`, in 164.47 seconds.
ASan+UBSan passed 13 tests, TSan passed three, and all eight installed consumer
cases passed; two additional native-audio call checks passed. The aggregate
records 26 lane executions / 580,059 assertions, no failed or unsupported
sanitizer lanes. This supersedes the refused changing-identity attempt without
discarding it. The local display wrapper then tried to read an output file
that this CLI writes only for lane receipts/failures, and raised FileNotFoundError;
that postprocessing error is separate from the underlying successful command.
The preserved SDK_VERIFY stdout was parsed and checked directly; its local
summary is `build/phase04-resumption/sanitizer-stable-summary.json`. No test
rerun or acceptance relaxation was used to repair the display error.
