---
phase: 05-durable-mvs-backup-ram
plan: "01"
subsystem: persistence
tags: [C17, MVS, SRAM, GNSV, CMake, CTest, fixture-provenance]

requires:
  - phase: 04-native-playable-continuation
    provides: bounded MVS MSX runtime, SRAM backing and snapshot lifecycle
provides:
  - Caller-owned MVS save API and canonical 65,632-byte GNSV transfer format
  - Instance-owned save lineage, latest-receipt ACK checks and startup import gate
  - Exited-writer/fresh-reader host witness, reproducible guest recipe and semantic docs checks
affects: [05-02, 05-03, 05-04, native-save-consumers]

# Implementation/artifact diff chars/4, from execution base 0e0a75f to task HEAD.
actuals:
  tokens: 38160
  tasks: 3
  commits: 818
plan_head_before: dc63be84f9491dee0cb4ecde2ce08ba08431e608
plan_head_after: e1ae5bd517672e38fdf0d5c44303c9bb69802dcd

tech-stack:
  added: []
  patterns: [instance-owned nonserialized persistence lineage, copied caller-owned transfers, synchronous host commit with unresolved-outcome barrier]

key-files:
  created:
    - tests/sdk/save_process.c
    - tests/sdk/test_save_process.py
    - tests/fixture/public_save_guest.c
    - docs/native-save.md
  modified:
    - include/glueyneo/glueyneo.h
    - src/instance.c
    - CMakeLists.txt
    - tests/fixture/rights-manifest.json
    - tests/fixture/ORACLE.md
    - docs/native-state.md
    - docs/state-inventory.md
    - docs/ownership-and-errors.md

key-decisions:
  - "Durable save ID 1 identifies only implemented MVS MSX SRAM; diagnostic and unsupported profiles remain ID 0, separate from snapshot, replay, media and ABI identities."
  - "Save lineage and receipt consumption belong to the instance outside guest snapshots; caller-issued scopes must not be reused during a host slot lifetime."
  - "The Darwin host ACKs only after the complete checked temp-write, file-sync/close, rename and directory-sync/close sequence; post-rename uncertainty blocks transitions."
  - "The public guest is a first-party emulator persistence witness, not hardware-truth or private-game evidence."

patterns-established:
  - "Export copies canonical bytes and does not clear dirty state; only the latest unconsumed receipt may be acknowledged."
  - "A fresh process proves durability through guest reads before guest writes, with no snapshot handoff."
  - "Documentation tables are checked against headers, codec bytes, state observations and host-stage traces."

# The plan's slice is implemented; SAVE-01..04 remain phase-level requirements and are not accepted here.
requirements-completed: []
coverage:
  - id: D1
    description: "MVS SRAM uses a caller-owned canonical GNSV transfer with instance-owned lineage and guarded import/ACK behavior."
    requirement: SAVE-02
    verification:
      - kind: integration
        ref: "cmake --preset sdk-debug && cmake --build --preset sdk-debug && ctest --preset sdk-debug --no-tests=error -R '^sdk_save_process$' --output-on-failure"
        status: pass
    human_judgment: false
  - id: D2
    description: "One immutable guest writes asymmetric input-selected SRAM values that fresh processes read after writer exit; no-import and wrong-value controls fail at save.guest-output."
    requirement: SAVE-01
    verification:
      - kind: e2e
        ref: "cmake --preset sdk-debug && cmake --build --preset sdk-debug && ctest --preset sdk-debug --no-tests=error -R '^sdk_save_process$' --output-on-failure"
        status: pass
    human_judgment: false
  - id: D3
    description: "The extracted first-party guest recipe preserves the pre-extraction media identity and has rights and oracle ancestry recorded."
    requirement: SAVE-03
    verification:
      - kind: e2e
        ref: "python3 tests/sdk/test_save_process.py --mode docs --runner build/sdk-debug/sdk_save_process"
        status: pass
    human_judgment: false
  - id: D4
    description: "Native save, state, ownership and error contracts are checked against API declarations, exported bytes, lifecycle observations and the successful host-stage order."
    requirement: SAVE-04
    verification:
      - kind: unit
        ref: "python3 tests/sdk/test_save_process.py --mode docs --runner build/sdk-debug/sdk_save_process"
        status: pass
    human_judgment: false

duration: 43min
completed: 2026-10-26
status: complete
---

# Phase 05 Plan 01: Durable MVS Backup RAM Summary

**A guest-written 64 KiB MVS SRAM image now crosses a checked GNSV transfer and ordered host commit into a fresh reader process.**

## Performance

- **Duration:** 43 minutes (execution start `2026-10-26T21:24:09Z`; task implementation and verification finished by `2026-10-26T22:07:31Z`)
- **Tasks:** 3/3
- **Implementation files modified:** 12

## Accomplishments

- Added the sized public save records and functions, exact GNSV v1 envelope, per-instance lineage/receipt handling, startup import gate and lifecycle guards. The envelope is 96 bytes of header plus 65,536 bytes of SRAM, 65,632 bytes total.
- Added a bounded synchronous host runner and independent writer/reader process orchestration. Both input-selected values are guest-read into an observable before new stores; absent-import and wrong-valid-value controls fail specifically at `save.guest-output`.
- Extracted the guest recipe into first-party C, documented source/oracle rights and added direct semantic checks across the public header, codec, ownership transitions, serialized-field inventory and host syscall order.

## Evidence and identities

- `sdk_save_process` final CTest run passed **1/1** selected test in **10.94 seconds** with the exact planned configure/build/CTest command. No tests were deselected by the regex; CTest selected test 41.
- `python3 tests/sdk/test_save_process.py --mode docs --runner build/sdk-debug/sdk_save_process` passed all **4** process tests and emitted: `SAVE_DOCS {"save.docs-api":57,"save.docs-contradiction":3,"save.docs-envelope":12,"save.docs-host-order":11,"save.docs-measurements":9,"save.docs-missing":1,"save.docs-ownership":32,"save.docs-require-measured-block":1}`. All four in-memory mutations were detected at their expected assertion.
- `git diff --check` passed. The existing `tests/fixture/check_fixture.py --source tests/fixture/public_guest.c --artifact build/sdk-debug/public-playable.bin --rights tests/fixture/rights-manifest.json` rights/provenance check passed.
- Pre-extraction GNMV identity: **67,108,976 bytes**, SHA-256 `9cefb11420e190f5902e8861f5becda1c63c7ccd988118d7d93dc814a1b36690`. Post-extraction bytes matched; A/B values share the same media identity.
- Guest generator `tests/fixture/public_save_guest.c`: 6,353 bytes, SHA-256 `af74e58521d294c324c9510a2fba7432cbfcf57f2489f26c7d7045db5868734d`, revision `70c302daa25b7db0cb2851bd86c111092f76dcb4`. Runner and assertions: `tests/sdk/save_process.c`, 30,512 bytes, SHA-256 `2b0a3a09b0629683eda24d26edce0de982d0a0209ceec170c7f0958e9052f538`, same revision. The process supervisor identity at that revision is recorded in `tests/fixture/rights-manifest.json`.
- Rights/oracle document hash: `d064f0e2e27af282e40b2091729db3d774d2276b44e9aed09c872709104bea26`. The extracted recipe derives from the tracked `public_sound_guest.c` at `a0dd7db5ee217da35f167ba5df2ef24b1eaa0a08`; the original in-runner recipe was introduced at `988572fd4f4fd2b191d173cd4f9ba477b1e3366e`.
- Bounded implementation limits are 15 seconds per child, 1 MiB captured output per child, eight guest frames per invocation, two live instances, one 65,632-byte authoritative save plus at most one temporary per slot, and a 60-second single-processor CTest. These are configured ceilings, not measured worst-case resource claims.
- TDD evidence is preserved under ignored `build/sdk-debug/05-01-task1-red.json` and `build/sdk-debug/05-01-task2-red.json`; both classifiers returned `RED_EVIDENCE_OK`. Task 1's reader observed `000000000000` instead of `123456789abc`. Task 2's accepted RED was the missing `--write-fixture` mode (exit 2); the three existing tests passed. A prior malformed test assertion raised `TypeError`; it was fixed before accepting RED and its original output is preserved in `build/sdk-debug/05-01-task2-test-harness-error.json`.
- `actuals.tokens` measures 152,641 Unicode diff characters / 4 across the 12 implementation/artifact files, from execution base `0e0a75f2` through task HEAD. The required persistent plan ledger is based at `dc63be84`; its prescribed `git rev-list` measurement is **818** commits. The six plan-owned task commits are listed below. The ledger baseline predates the current execution base, so the measured 818 must not be read as the number of 05-01 task commits.

## Task Commits

1. **Task 1: Persist one guest-written value through an exited writer and fresh reader** — `1881fdf5` (RED), `988572fd` (GREEN).
2. **Task 2: Make the exact guest recipe reproducible and rights-auditable** — `b3c28b55` (RED), `70c302da` (GREEN), `c7e9d0e3` (rights/oracle documentation).
3. **Task 3: Publish the native save ownership contract beside the working slice** — `e1ae5bd5`.

The final plan metadata commit is recorded in the execution completion result.

## Files Created/Modified

- `include/glueyneo/glueyneo.h`, `src/instance.c` — public API and per-instance save ownership/codec.
- `CMakeLists.txt`, `tests/sdk/save_process.c`, `tests/sdk/test_save_process.py` — runnable process witness and semantic contract checks.
- `tests/fixture/public_save_guest.c`, `tests/fixture/rights-manifest.json`, `tests/fixture/ORACLE.md` — reproducible guest, provenance, rights and oracle boundaries.
- `docs/native-save.md`, `docs/native-state.md`, `docs/state-inventory.md`, `docs/ownership-and-errors.md` — current native save, snapshot and ownership contracts.
- `deferred-items.md` — records one unrelated configure warning without changing its source.

## Decisions Made

- Durable save ID 1 identifies only the implemented MVS MSX SRAM medium; diagnostic and unsupported profiles remain ID 0. Snapshot, replay, media and ABI identities remain independent.
- Save lineage is nonserialized instance state. The host supplies a fresh nonzero 16-byte scope and retains each export until the exact latest receipt is acknowledged.
- The Darwin host's ACK is last. After rename, any sync/close/ACK error leaves outcome unresolved and blocks further state/slot/scope transitions.
- The public fixture is emulator-only persistence evidence, not a hardware oracle or a private-game feature claim.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] Corrected a malformed fixture-identity test assertion.**
- **Found during:** Task 2, while establishing RED evidence.
- **Issue:** The first test-harness run raised `TypeError` before reaching the intended missing-generator failure.
- **Fix:** Corrected the assertion, preserved the failed harness output, then reran the test and accepted only the intended exit-2 `--write-fixture` failure as RED.
- **Files modified:** `tests/sdk/test_save_process.py`.
- **Verification:** `RED_EVIDENCE_OK`; the complete docs-mode test run passed all four tests.
- **Committed in:** `70c302da`.

**Total deviations:** 1 auto-fixed Rule 1 test-harness bug. No architecture or planned runtime scope changed.

## Issues Encountered

- The configure command printed a nonfatal, pre-existing `planning_security_register_consistency` warning because `.planning/workstreams/first-playable-game` is absent. It is outside this active workstream and was left untouched; it is recorded in `deferred-items.md`.
- The persistent commit ledger predates this execution base. The prescribed measured count is retained as 818 and is explicitly distinguished from the six task commits above.
- No authentication gates or unrun plan verifications.

## User Setup Required

None - no external service configuration required.

## Next Plan Readiness

Plan 05-01 is complete. The workstream is updated to Plan 05-02; Phase 05 remains in progress, SAVE-01..04 remain pending phase-level acceptance, and no phase acceptance was performed here.

---
*Phase: 05-durable-mvs-backup-ram*
*Plan: 01*
*Completed: 2026-10-26*

## Self-Check: PASSED

- Summary file exists at the expected active-workstream path.
- All six task commits are ancestors of the current HEAD.

## Post-wave independent review and repairs

The original implementation summary above remains tied to its recorded task identities. Independent review found four issues, then two follow-up warnings; all six are resolved by the clean review at code `f1de5bc37c3735b7996cb269a8ce9e8358f93469`. Original reports are preserved under `history/05-REVIEW-initial.md` and `history/05-REVIEW-iteration-2.md`; `05-REVIEW-FIX.md` records exact repair commits, failures, commands and limitations.

- `5afb0ed5`: non-Darwin unsupported host stub and explicit CTest skip; source inventory refreshed. MSVC itself remains unverified.
- `a54ae11d`: distinct missing first save versus invalid/unreadable existing save, with zero-SRAM startup regression.
- `4a4848c1`: immutable unresolved transaction retention, transition gate, explicit durable retry and deliberate discard.
- `24a94769`: bounded concurrent output capture with overflow termination/reaping and timeout regressions.
- `addbfef0`: six public save exports and relocated static/shared consumer calls. This narrow integration repair pulls necessary wiring forward from 05-04 without executing that plan.
- `82fd428b`: intentional MVS durable-save ID expectation 1; diagnostic remains 0.
- `935adde9`: observation capacity cannot prevent repeated sync retry/ACK; eight failed attempts then successful ninth tested.
- `f1de5bc3`: nonblocking authoritative open and explicit real-FIFO rejection before timeout.

The configured post-wave `owned-debug` build passed. Its full CTest run exited 8 with 89/94 passing in 410.72 seconds; the unchanged log remains `build/sdk-debug/05-01-wave-tests.log`. Failed rows were MVS identity, stale peer build freshness, stale source inventory and two shared-package export checks. After actual repairs and fresh Debug/Release/owned builds at `82fd428b`, the affected rerun passed 8/8 including all five failed rows and a fixture dependency. Unchanged expensive gameplay campaigns were not repeated. Final host-only repairs at `f1de5bc3` passed process/docs 10/10 plus 150 documentation assertions and targeted CTest 1/1.

Plan 05-01 / wave 1 is complete; Phase 05 remains incomplete (1/4 plans), and SAVE-01–04 remain pending. The installed `execute-phase/steps/ready-wave-gate.md` disallows dispatching plans that lacked predecessor completion at invocation initialization. Thus 05-02–04 were not started. Next: `$gsd-execute-phase 05 --ws cpu-bus-diagnostic-sdk-alpha`, selecting 05-02. This gate is workflow routing, not a new permission requirement for routine development runs.
