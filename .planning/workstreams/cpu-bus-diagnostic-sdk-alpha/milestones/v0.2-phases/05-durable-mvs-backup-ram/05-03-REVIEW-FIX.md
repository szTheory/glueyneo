---
phase: 05-durable-mvs-backup-ram
plan: "03"
type: review-fix
review_source: history/05-03-REVIEW-initial.md
status: closed
---

# Phase 05 Plan 03 Review Repair Record

The original [independent review](history/05-03-REVIEW-initial.md) is preserved. This record
maps each finding to its repair commits and fresh evidence. The fixes are
implemented, tested and independently re-reviewed; the [current disposition](05-03-REVIEW.md) closes all findings.
Phase 05 and SAVE-01 through SAVE-04 remain unaccepted.

## Finding dispositions

| Finding | Disposition | Repair | Evidence |
|---|---|---|---|
| CR-01 | Closed by independent re-review | Removed the block-device and mount paths from `05-03-SUMMARY.md`; retained macOS/Darwin, local APFS, and `F_FULLFSYNC` evidence. | `b06ec817`; summary privacy scan and `git diff --check` pass. |
| WR-01 | Closed by independent re-review | Added a pipe gate after post-rename failure has set `unresolved`; commit leaves `active=0`, `publication_in_flight=0`, and `unresolved=1`. All six transition wrappers are probed there, and destroy must preserve the owner pointer. | RED `e2090803` (`RED_EVIDENCE_OK`); GREEN `eda9b79e`; final `sdk_save_barriers` and docs suites pass. |
| WR-02 | Closed by independent re-review | Captured the exact 65,632-byte export before failure; after retry, compare every byte and whole-envelope SHA-256, validate the envelope digest, then import with a distinct fresh reader. | RED `5ee3b6b1` (`RED_EVIDENCE_OK`); GREEN `27d187c1`; process, docs, and fresh-reader checks pass. |
| WR-03 | Closed by independent re-review | Fresh readers reject truncated, trailing-byte, bad-digest, and media-incompatible authoritative files before guest output. Host-size-invalid files are distinguished from exact-size files rejected by core import. None is treated as missing or as a zero baseline. | RED `efca9c3b` (`RED_EVIDENCE_OK`); GREEN `0c729429`; all four cases pass in process and docs suites. |

The retry state change makes the unresolved predicate independently necessary:
the barrier test observes an inactive transaction with no publication in flight
while unresolved work remains. Reconciliation explicitly reactivates the owner
only for the bounded publication attempt and returns it to inactive afterward.

## Fresh verification

- `cmake --preset sdk-debug` and `cmake --build --preset sdk-debug` — passed.
- `ctest --preset sdk-debug --no-tests=error -R '^sdk_save_(process|host_faults|recovery|barriers)$' --output-on-failure` — 4/4 targets passed in 88.14 seconds. `sdk_save_recovery` (20 interruption cases) took 40.52 seconds; `sdk_save_barriers` took 5.42 seconds; host faults took 25.19 seconds; process took 16.99 seconds. Each retained its 60-second cap.
- `python3 tests/sdk/test_save_process.py --mode docs --runner build/sdk-debug/sdk_save_process` — 19/19 tests passed in 84.32 seconds. `SAVE_DOCS` passed with counts: API 62, contradiction 3, envelope 12, host order 48, measurements 11, missing 3, ownership 34, require-measured block 1.
- The WR-01 gate records `active=0`, `publication_in_flight=0`, `unresolved=1`, `barrier_mask=63`, and `destroy_owner_preserved=1` before the parent terminates the paused writer.
- The retry check compares the exact 65,632-byte transfer and its digest with the final authoritative file, validates the embedded digest, and verifies the same SRAM bytes through a distinct reader process.
- The malformed-target matrix has four named cases. Truncated and trailing-byte files return host `invalid`; bad-digest and media-incompatible files are host-readable by size, then fail core import visibly. No guest-output or save observation is emitted.
- The APFS device and mount identifiers no longer appear in the tracked plan summary. `F_FULLFSYNC` remains recorded as command 51.

## Preserved failed runs

The three RED runs are intentional TDD evidence and are preserved with
`RED_EVIDENCE_OK` records under ignored `build/sdk-debug/05-03-review-WR0*-red.*`
files. Three documentation-check attempts also remain preserved:

1. `05-03-review-docs-final.log`: 19 tests passed; the checker selected the new malformed-target table as the host-order table after a section was inserted above it.
2. `05-03-review-docs-rerun.log`: 19 tests passed; a new prose check referenced its normalized document variable before initialization.
3. `05-03-review-docs-final-rerun.log`: 19 tests passed; the exact phrase check did not allow the byte count between “entire immutable” and “envelope”.

The table was moved after the host-order tables, the normalization was moved
before use, and the wording was clarified. The final `05-03-review-docs-final-pass.log`
records 19/19 tests and passing `SAVE_DOCS` checks. No acceptance assertion,
timeout, fixture, or matrix denominator was relaxed.

The parent’s inherited full-suite baseline was 102/104 at exit 8 (420.50
seconds). Its two failures were the stale `owned_cpu_inventory_check` source
manifest digest and `sdk_state_exchange` peer-build source identity. The parent
owns the refreshed manifest and fresh peer-build rerun; this bounded repair did
not repeat the full suite or claim those integration checks resolved. Save
process, host-fault, and recovery targets passed in that baseline and in the
fresh targeted run above.

## Scope and limitations

The new behavior is private test-harness coverage; native save bytes, public ABI,
and core filesystem independence are unchanged. Evidence remains limited to the
local Darwin/APFS process-interruption path. It does not establish power-loss
survival, other filesystem behavior, MSVC execution, physical-board behavior,
or game-save truth. `source-manifest.json` and workstream STATE/REQUIREMENTS were
left to the parent owner. The original review report remains unmodified.

## Repair commits

| Commit | Change |
|---|---|
| `b06ec817` | Redact machine-specific filesystem paths in summary |
| `e2090803` | RED test for post-rename unresolved barriers |
| `eda9b79e` | GREEN unresolved-state transition barrier |
| `5ee3b6b1` | RED full-envelope retry oracle |
| `27d187c1` | GREEN immutable-export capture |
| `efca9c3b` | RED malformed authoritative targets |
| `0c729429` | GREEN fresh-reader rejection and isolated barrier CTest |


## Final independent review and integration closeout

The focused independent re-review closed CR-01 and WR-01–03. Its additional
RR-01 documentation ambiguity was corrected in `404367e6` with a corresponding
checker assertion; the reviewer separately confirmed those two hunks introduce
no regression or weakened gate. Both historical reports remain verbatim under
`history/`; the current phase-root review is the disposition authority.

After the repair, all seven save targets, state process/registration and the
owned inventory passed in the 11-target integration run (10/11, 98.49 seconds).
The remaining exchange failure was a freshness assertion after the parent
changed the docs checker during exchange. It is preserved separately from the
initial 102/104 full-suite baseline. After freezing the source and rebuilding
both SDK Debug/Release peers, `ctest --preset sdk-debug --no-tests=error -R
'^sdk_state_exchange$' --output-on-failure` passed 1/1 in 16.58 seconds. This
closes both baseline failures without claiming a new full-suite green run.

The final `python3 tests/sdk/test_save_process.py --mode docs --runner
build/sdk-debug/sdk_save_process` run passed 19/19 in 87.77 seconds and all
174 reported `SAVE_DOCS` checks after the last wording/checker change. The
source manifest generator changed only the current CMake digest, and its
CTest check passed at the repaired configuration. Drift hooks reported no
schema drift; codebase drift was skipped because no structure map exists.

Ignored evidence logs: `build/sdk-debug/05-03-post-wave-build.log`,
`05-03-post-wave-tests.log`, `05-03-post-repair-tests.log`,
`05-03-final-docs.log`, and `05-03-exchange-final.log`. The failed baseline and
intermediate freshness run are retained, never rewritten as passes. Phase 05
and SAVE-01–04 remain unaccepted; 05-04 is the next ready plan.
