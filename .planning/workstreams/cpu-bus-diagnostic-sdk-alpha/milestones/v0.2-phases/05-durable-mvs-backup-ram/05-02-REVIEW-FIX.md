---
phase: 05-durable-mvs-backup-ram
plan: "02"
status: source_findings_fixed
source_head: 46e6242b6915187f287d01d7e4c43e0cf6606fe0
findings_in_scope: 4
fixed: 4
skipped: 0
---

# Plan 05-02 review repairs and post-wave evidence

The [current independent review](05-02-REVIEW.md) is clean at `46e6242b`.
The [initial review](history/05-02-REVIEW-initial.md) and
[first repair review](history/05-02-REVIEW-repair-initial.md) preserve their
findings unchanged. This record supersedes their open source findings;
it does not convert any failed test result into a pass.

| Finding | Correction | Regression | Repair |
|---|---|---|---|
| CR-01 unresolved host work | Both policies require host resolution; discard waives only core dirty state | Checked replace/unload/destroy reject ALLOW_DISCARD with false attestation; final continuation/backing/ACK witnesses | `971028a1` |
| WR-01 input aliases | Validate top-level manifest and region/output overlaps before any output write | Result and detail aliases against manifest and every valid media region preserve inputs and old machine | `971028a1` |
| WR-02 v3 version gate | Match existing v3 wrapper rejection of v1/v2 | Both legacy versions reject without replacement | `971028a1` |
| Repair WR-01 malformed count | Scan min(count, fixed capacity), including malformed oversized counts | Both output kinds against every region at normal count, capacity+1 and SIZE_MAX | `46e6242b` |

The new regression first failed at `save.checked-boundary.unresolved-unload`
(expected INVALID_STATE, observed OK), after the original five lifecycle cases
passed. The failure is preserved in ignored
`build/sdk-debug/05-02-review-red.log`. Tests were repaired to attest resolved
host work before successful explicit core discard, following locked D5-10;
acceptance was not relaxed to permit outstanding publication.

## Post-wave failures and affected reruns

The configured `owned-debug` build passed. Its full CTest run completed
**92/97**, exit 8, **489.27 seconds**. The five failures were:

- `mvs_board_behavior`: timeout at unchanged 180 seconds.
- `sdk_state_exchange`: stale cross-build runner identity.
- `sdk_package_build_shared` and `sdk_package_consumers_shared`: three new
  checked lifecycle exports missing from the exact export contract.
- `owned_cpu_inventory_check`: stale CMake source hash.

Full output and failed-test list are preserved in ignored
`build/owned-debug/05-02-post-wave-full.log` and
`build/owned-debug/05-02-post-wave-failures.log`. This run began at `f6e6b50a`;
repairs were developed during it, so it is not an exact-revision full-suite
qualification of later code. No full-suite green claim is made.

The export allowlist and actual compiled installed consumer were expanded to
all nine save/lifecycle APIs. Parser/unit expectations now require nine too;
the initial partial repair's six-symbol parser failures are retained in the
session record. This bounded package parity work was pulled forward from
05-04 because the new API must not break existing consumers. Other 05-04
recurring qualification work remains pending. The owned CPU manifest refresh
changes only the exact current CMake hash; CPU code, oracle and acceptance
thresholds are unchanged.

Affected checks after repair:

- Debug build and save API/receipt/lifecycle CTests: **3/3 passed**.
- Debug native continuation/control CTests: **2/2 passed**.
- Rebuilt distinct Debug/Release state runners: exchange **1/1 passed**.
- Static/shared package builds and relocated compiled consumers: **4/4 passed**
  (plus sound fixture prerequisite, **5/5** CTests).
- Shared export and runtime closure unit checks: **14/14 passed**.
- Process and documentation checker: **10/10 passed**.
- Owned inventory: **31 fields / 10 compiled sources**, passed.
- Release board test: **1/1 passed**, **32.52 seconds**.
- Independent repair review: all four source findings closed; no new defect or
  gate weakening in final repair diff.

The earlier Debug board retry also timed out at 180.02 seconds. Bounded copied
trace builds under ignored `build/sdk-debug/board-trace/` made forward progress
through PCM, input and IRQ checks at 25/35-second bounds. No assertion failure
was observed, and no source cause is established. Release success cannot
retroactively pass the Debug timeout. A quiet serial Debug rerun retains the
same 180-second limit; its disposition is recorded below.

## Scope and continuation

This closes Plan 05-02 source review, not Phase 05 acceptance. Plans 05-03 and
05-04, SAVE-01–04, host interruption/recovery, and phase-level goal verification
remain pending. No new private gameplay campaign, hardware claim, frontend
persistence qualification or platform qualification was performed.

## Final affected verification and board disposition

The quiet serial aggregate also timed out at 180.02 seconds; it remains a failed
result. The subsequent [bounded harness repair](05-02-BOARD-TIMING.md), committed
as `508c3de6`, preserves all 30 board subchecks across six mandatory semantic
CTest cases, each retaining 180 seconds. All six passed (79.34 elapsed seconds,
152.74 summed seconds, two workers). Registration tests reject dropped or
duplicated subchecks and require every companion case in the MVS lane. The
legacy comprehensive CLI remains available. This establishes current bounded
Debug board assertion coverage; it does not relabel the aggregate or the full
92/97 run as passed. Runtime behavior, SHA/media identities and assertions were
not changed. A source comment was subsequently clarified to match the measured
causal limits; that clarification changes no execution.

At source `508c3de6`, both SDK configurations were rebuilt. The final affected
CTest command selected save API/receipts/lifecycle/process, native continuation,
controls and exchange, static/shared package builds and consumers, plus the
sound prerequisite: **12/12 passed**, 44.11 seconds. API remains 3 cases / 179
assertions; lifecycle now 6 cases / 449 assertions. Candidate OOM remains
14 sites (success at index 15); restore OOM remains 2 C + 1 YM sites. The strict
receipt harness passes three positive cases and detects its named one-shot
negative control. The process/docs checker passed **10/10**, with **157**
documentation assertions. Current matrix controls passed **12/12**, including
missing/duplicate board subcheck mutations; inventory remains 31 fields / 10
compiled sources. Export unit checks passed 14/14. Tests for unaffected behaviors
from the earlier full run were not repeated merely to manufacture a full-suite
green result.

The [board repair review](05-02-BOARD-REVIEW.md) owns the independent assessment
of the partition and mandatory inventory; the [lifecycle review](05-02-REVIEW.md)
owns the source findings at `46e6242b`. Neither is whole-phase verification.
No required human observation remains for this plan's automated claims.
