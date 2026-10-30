# Phase 05 plan 02 — bounded board-test harness repair

Date: 2026-10-26. Source baseline: `46e6242b`; this repair changes test grouping,
registration, the required test inventory and the owned manifest's CMake row.
No runtime, state/media identity, public API or acceptance assertion changed.

The earlier full Debug gate's 92/97 result and the subsequent quiet serial
`mvs_board_behavior` timeout at its unchanged 180-second limit remain failed
results in the review repair evidence. The prior Release aggregate passed in
32.52 seconds. This focused repair does not rerun or replace that full gate.

## Diagnosis and alternatives

The aggregate dispatched 30 substantial board subchecks. A copied test/runtime
probe under ignored `build/sdk-debug/board-trace/` demonstrated forward progress
and repeated 66,977,792-byte canonical media hashes. In its PCM subcheck, 20
hashes consumed 23.691726 CPU seconds of 24.375 CPU seconds: **97.20%**. The
probe stopped at its explicit 70-second child bound after 54 observed hashes;
that bounded diagnostic is not a passing aggregate run.

Comparison against `767be303` confirms the candidate extraction already had
the same single canonical-media identity call after candidate initialization.
The evidence supports an aggregate harness resource-bound mismatch in Debug,
with repeated whole-media identity work a directly measured contributor. It
does not establish that hashing alone explains every second of the historical
timeouts: host conditions and aggregate resource lifetime were not held constant
across those runs. The new partition timing sum is below 180 seconds, so it
must not be presented as a proof that aggregate CPU work always exceeds 180.

Raising timeouts would weaken the child bound. Caching identities or changing
SHA would alter runtime behavior and require additional identity/ownership
analysis. Six semantic test partitions preserve the behavior coverage and
existing 180-second bound while releasing each process's resources between
groups. This is a harness repair, not a hardware or performance qualification.

## Repair and regression

- `mvs_board_behavior` runs core behavior; five required companion cases cover
  I/O, calendar, sound, cartridge and video. The legacy `--board-behavior` CLI
  still executes all six groups.
- All 30 original subchecks occur once across the six partitions. The matrix
  registration regression checks the exact subcheck set, uniqueness, aggregate
  dispatch, individual CLI/CTest mapping and required lane membership. Missing
  and duplicate subcheck mutations are rejected. These structural checks are
  harness evidence; executable subcheck assertions supply board evidence.
- The required MVS lane expands from 16 to 21 cases. Its existing hardcoded
  16-case positive control initially failed after that expansion; the explicit
  expected denominator was updated to 21 and the complete script rerun.

## Current focused verification

`cmake --preset sdk-debug` and
`cmake --build --preset sdk-debug --target mvs_test -j 2` passed.

`ctest --test-dir build/sdk-debug -R '^mvs_board_' --output-on-failure -j 2`:

| Case | Result | Wall seconds |
| --- | --- | ---: |
| mvs_board_behavior | pass | 44.18 |
| mvs_board_io | pass | 39.32 |
| mvs_board_calendar | pass | 34.09 |
| mvs_board_sound | pass | 9.54 |
| mvs_board_cartridge | pass | 7.08 |
| mvs_board_video | pass | 18.54 |

**6/6 passed**, 152.74 summed test seconds and 79.34 elapsed seconds, with at
most two test workers. Live CTest JSON inspection confirms exactly six board
registrations, each labeled `mvs`, each retaining `TIMEOUT=180`.

`python3 tests/sdk/test_matrix_evidence.py`: **12/12 unittest checks passed**,
plus its positive/negative matrix and sanitizer script controls.
`python3 tools/owned_cpu/inventory.py check --build-dir build/owned-debug`:
passed, 31 fields, 10 compiled sources, zero runtime mutable globals/callback
owner mutations. `git diff --check` passed.

Fixture preparation overhead was measured separately using a copied current
test with an early diagnostic-only exit immediately after the existing ZIP
build/import/free preparation. Six serial preparations took 0.228023 CPU
seconds and 0.251674 wall seconds total (0.040403–0.044454 wall seconds each),
including child startup/teardown in the wall measurement. The partitioned lane
performs that preparation six times rather than once. These local diagnostics
do not establish general throughput, memory, cross-platform or gameplay claims.

Phase 05 remains in progress; this is an in-scope plan 02 review repair, not a
new GSD workflow step or phase acceptance.
