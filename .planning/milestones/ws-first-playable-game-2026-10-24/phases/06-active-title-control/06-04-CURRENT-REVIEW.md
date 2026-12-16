---
phase: "06"
plan: "04"
reviewed: 2026-10-22T02:22:32Z
depth: deep
files_reviewed: 7
status: issues_found
findings:
  blocker: 0
  warning: 1
  total: 1
---

# Plan 06-04 current source review

Reviewed the current C adapter/input path, frame and buffer arithmetic, bounded
observation protocol, frontend process/log handling, qualification identity and
freeze checks, and the related mutation tests. The review is source-only: no
tests or private frontend/media runs were performed by this reviewer. It does
not establish GAME-03/GAME-04 acceptance or close the Plan04 security rows.

## Warning

### WR-01: Frontend output files have no enforced write-size bound

**Files:** `tests/libretro/retroarch_smoke.py:1895`, `tests/libretro/retroarch_smoke.py:2021`

**Issue:** The active-scene runner directs both child output channels to regular
files, but the 16 MiB check in `MVSObservationCollector.drain` limits only bytes
read from stderr and does not limit bytes written to either file. The `finally`
path copies the complete stdout file, and `retain_frontend_logs` copies the
complete stderr file without checking its size. An early child exit is also
checked before the collector scans the log, so a noisy failing process can reach
the unbounded copies directly. A runaway or unusually verbose frontend can
therefore consume unbounded disk space within the host timeout, despite the
T-06-13 log-collection limit.

**Reproduction:** Run the active-scene launcher with a child that writes more
than 16 MiB to stdout and exits before its first observation drain. The run
fails as incomplete, then retains and duplicates the full stdout file. Also
exercise early exit after writing an oversized stderr log; the first collector
drain rejects the exited process before applying its scan cap, after which log
retention copies the full stderr file.

**Fix:** Send the non-authoritative mirrored stdout to `DEVNULL` or a bounded
diagnostic slice. Drain stderr continuously through a bounded pump/sink so the
observation protocol remains live and the child cannot block on a full pipe;
stop accepting evidence and terminate the owned process when its byte budget is
exhausted. Bound any retained prefix/tail and have cleanup refuse oversized
sources instead of copying them. This also keeps early-exit cleanup bounded.

## Reviewed areas with no additional confirmed finding

- The opt-in C records use fixed numeric fields, saturating cycle accumulation,
  and a terminal exhaustion record. The normal adapter build remains separate
  from the diagnostics-enabled test build.
- The host parser validates record ordering, masks, counters, terminal
  exhaustion, invocation identity, log replacement/truncation, and capture
  intervals before evidence reaches the qualifier.
- Frontend core freshness is checked around binary identity reads; frozen
  evidence revalidates the calibration report, current evaluator/collector/core
  identities, masks, invocation set, captures and bounded temporal windows.
- Public active-scene CLI results contain finite outcomes rather than private
  media identities, local paths, capture bytes or raw observation records.

These source checks do not prove actual frontend behavior. The current
foreground failures and other incomplete outcomes remain as recorded in the
phase checkpoint and private execution evidence.

---

_Reviewer: independent source/security review_
_Depth: deep_

## Repair re-review

**Re-reviewed source identity:** `c31014f8dc026be33c1cf3b039b3ac47da5b22da` (`HEAD`, 2026-10-22). This addendum preserves the initial finding above.

- **WR-01 disposition — fixed at `16a2bd829b11d8665c21b3a216dc0c7220243537`.** The active runner now discards mirrored stdout via `DEVNULL`, continuously drains stderr through a nonblocking bounded sink, latches overflow, and copies only bounded log prefixes (`tests/libretro/retroarch_smoke.py:475-542, 808-851, 1992-2008`). Cleanup caps retained output even when the child exits before observation polling. The synthetic coverage reviewed in `tests/libretro/test_retroarch_smoke.py:923-977, 1011-1045` exercises exact-limit and limit-plus-one output, inherited writer cleanup, bounded retained files, and early noisy exit on both channels.
- **WR-02 — transient first-fault masking regression, fixed at `c31014f8dc026be33c1cf3b039b3ac47da5b22da`.** The first cap repair allowed cleanup's overflow exception to replace an earlier active-scene failure, losing its original reason and process readbacks. Current code stores the primary exception before cleanup and, when the bounded output check also fails, retains the primary `SmokeBlocked` and appends a 256-character `secondary_output_failure`; a clean-body output failure still raises and remains non-passing (`tests/libretro/retroarch_smoke.py:2097-2136`). The regression at `tests/libretro/test_retroarch_smoke.py:978-1009` forces overflow before a synthetic primary observation failure and checks preservation of reason, readbacks, incomplete status, and bounded secondary detail. The early-exit noisy-child test now checks that output overflow remains represented in the diagnostic.

The repair worker reported 48 focused tests passing with one existing skip and a clean diff check; the parent separately reported registered CTest 4/4, public full checks 73/73, and five native checks passing against this repair identity. This reviewer did not run those tests. No confirmed open finding remains in the reviewed output-bound and dual-fault cleanup path at the source identity above. This is a source-level disposition only: it does not establish a fresh private calibration, frontend acceptance, GAME-03/GAME-04 acceptance, or closure of security rows T-06-11/12/13. Parent-run current-revision checks and calibration remain separate evidence.
