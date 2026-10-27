---
phase: 05-durable-mvs-backup-ram
plan: "03"
subsystem: durable-mvs-backup-ram
tags: [native-mvs-save, darwin, apfs, f-fullfsync, process-recovery]
requires:
  - phase: "05-02"
    provides: [save receipt lineage, authoritative slot baseline, original guest fixture]
provides:
  - Private C host transaction adapter with bounded full-protocol reconciliation
  - Pipe-gated Darwin writer interruption matrix with fresh-reader disk oracles
  - Host transition barriers and an independent obsolete-publication control
affects: ["05-04", SAVE-01, SAVE-02, SAVE-03, SAVE-04]
tech-stack:
  added: []
  patterns:
    - Private synchronous Darwin file-commit adapter outside the native ABI
    - Explicit parent-controlled stage pipes, bounded output capture, child reaping
key-files:
  created: [tests/sdk/save_host.c, tests/sdk/save_host.h]
  modified:
    - CMakeLists.txt
    - docs/native-save.md
    - tests/sdk/save_process.c
    - tests/sdk/test_save_process.py
key-decisions:
  - Keep filesystem operations and host transaction ownership in the private SDK witness; the native core remains filesystem-independent.
  - Retry uncertain work only by republishing the retained immutable export through the complete sync/close/rename protocol before ACK.
  - Scope interruption evidence to the tested local Darwin/APFS syscall stages; process kills do not establish power-loss survival.
patterns-established:
  - Host transitions reject restore, scope renewal, slot/content replacement, unload, and destroy while file publication is active or unresolved.
  - A fresh process reads only the authoritative target and ignores orphan temporary files, including a complete pre-rename envelope.
requirements-completed: [SAVE-01, SAVE-02, SAVE-03, SAVE-04]
coverage:
  - id: D1
    description: The private host adapter preserves an uncertain immutable transaction and ACKs only after a complete successful retry protocol.
    requirement: SAVE-04
    verification:
      - kind: e2e
        ref: "ctest --preset sdk-debug --no-tests=error -R '^sdk_save_(recovery|host_faults|process)$' --output-on-failure"
        status: pass
      - kind: unit
        ref: tests/sdk/test_save_process.py#test_uncertain_retry_republishes_retained_transaction_through_full_protocol
        status: pass
    human_judgment: false
  - id: D2
    description: Eighteen pre/post-rename host fault cases preserve or report disk history and never falsely ACK.
    requirement: SAVE-04
    verification:
      - kind: integration
        ref: tests/sdk/test_save_process.py#test_syscall_fault_matrix_preserves_authoritative_history
        status: pass
      - kind: integration
        ref: tests/sdk/test_save_process.py#test_false_ack_control_fails_when_published_bytes_are_readable
        status: pass
    human_judgment: false
  - id: D3
    description: Ten writer stages across first-create and A-to-B replacement produce 20 fresh-reader recovery cases; a complete B orphan is never promoted.
    requirement: SAVE-01
    verification:
      - kind: e2e
        ref: tests/sdk/test_save_process.py#test_killed_stage_writers_recover_only_authoritative_target
        status: pass
      - kind: e2e
        ref: "ctest --preset sdk-debug --no-tests=error -R '^sdk_save_(recovery|host_faults|process)$' --output-on-failure"
        status: pass
    human_judgment: false
  - id: D4
    description: Six host barriers reject transitions during publication, and the bypass control independently detects an obsolete A write after B.
    requirement: SAVE-02
    verification:
      - kind: e2e
        ref: tests/sdk/test_save_process.py#test_host_barriers_serialize_old_a_before_restored_branch_b
        status: pass
      - kind: e2e
        ref: tests/sdk/test_save_process.py#test_obsolete_publication_control_fails_disk_latest_branch
        status: pass
    human_judgment: false
  - id: D5
    description: Lifecycle and save-scope transitions are rejected while the host transaction is active or unresolved.
    requirement: SAVE-03
    verification:
      - kind: integration
        ref: tests/sdk/test_save_process.py#test_host_barriers_serialize_old_a_before_restored_branch_b
        status: pass
    human_judgment: false
  - id: D6
    description: The save contract documents the measured interruption scope and keeps broader recovery and physical behavior claims pending.
    requirement: SAVE-04
    verification:
      - kind: integration
        ref: "python3 tests/sdk/test_save_process.py --mode docs --runner build/sdk-debug/sdk_save_process"
        status: pass
    human_judgment: false
  - id: D7
    description: Receipt controls retain the Plan 05-02 stale-clean negative control alongside the new host controls.
    requirement: SAVE-02
    verification:
      - kind: integration
        ref: "ctest --preset sdk-debug --no-tests=error -R '^sdk_save_receipts$' --output-on-failure"
        status: pass
    human_judgment: false
actuals:
  tokens: 28779.5
  tasks: 2
  commits: 4
commits: 4
plan_head_before: adccef37eea3e0df68c92819e072f85784001b4f
plan_head_after: fee87e3128eca7f94783fb1f75d8110093a5be59
metrics:
  duration: 45min
  completed: 2026-10-26
  files: 6
duration: 45min
completed: 2026-10-26
status: complete
---

# Phase 05 Plan 03: Durable MVS Backup RAM Summary

**A private Darwin save host now retries retained data through the full `F_FULLFSYNC`/rename protocol, blocks in-flight transitions, and passes a 20-case fresh-reader interruption matrix.**

## Performance

- **Duration:** about 45 minutes; exact executor start was not retained. The first RED artifact was recorded at 2026-10-26 20:15:57 America/New_York.
- **Started:** before 2026-10-26T20:15:57-04:00
- **Completed:** 2026-10-26T20:55:34-04:00
- **Tasks:** 2/2
- **Files modified:** 6
- **Actuals:** 115,118 realized diff characters / 4 = 28,779.5 tokens; 4 task commits measured from `plan_head_before`.

## Accomplishments

- Extracted the host commit path into private `save_host.c`/`.h`; the native API and guest/envelope identities did not change. Explicit retry republishes the retained immutable bytes through exclusive temp creation, complete write, `F_FULLFSYNC`, checked close, rename, directory `fsync`/close, then ACK.
- Added checked host wrappers for restore, save-scope renewal, slot change, transaction replacement, unload, and destroy. Each rejects a transition while the publication is active or unresolved.
- Added parent-controlled live-writer stage gates and 20 process-interruption cases: ten publication stages across absent first-create and A-to-B replacement. Before rename, the prior target is unchanged; a complete B temp remains an orphan and is ignored by a distinct fresh reader. At/after rename, fresh startup observes B on the tested filesystem.
- Added ordered restored-branch coverage and an obsolete-publication negative control. All six barriers reject while paused; bypassing them deliberately lands A after B and fails `save.disk-latest-branch`, while the stale ACK is still rejected.
- Updated `docs/native-save.md` with the measured stage count and the limits of this local process-interruption evidence. The broader `interrupted_commit_recovery` and physical behavior claims remain pending.

## Verification

- `cmake --preset sdk-debug && cmake --build --preset sdk-debug` — passed; all 38 build steps completed.
- `ctest --preset sdk-debug --no-tests=error -R '^sdk_save_(recovery|host_faults|process)$' --output-on-failure` — 3/3 CTest targets passed: recovery 55.10 s, host faults 23.37 s, process 10.29 s; total 88.76 s.
- Host fault matrix — 18/18 cases across nine syscall stages and first-create/replacement; short-write/EINTR and false-ACK controls passed.
- Recovery matrix — 20/20 cases across ten stages and two starting histories; four recovery test methods passed, including stage notification, six barriers, and the independent obsolete-write control.
- `ctest --preset sdk-debug --no-tests=error -R '^sdk_save_receipts$' --output-on-failure` — 1/1 passed; retains the Plan 05-02 stale-cleaning negative control.
- `python3 tests/sdk/test_save_process.py --mode docs --runner build/sdk-debug/sdk_save_process` — 17/17 tests passed; `SAVE_DOCS` contract and mutation checks passed (170 reported checks across API, envelope, ownership, host-order, and measurement categories).
- Both task RED artifacts were classified `RED_EVIDENCE_OK`: Task 1 had 9 passing and one intended failing assertion before implementation; Task 2 had one intended failing stage-gate assertion. Each task has separate RED and GREEN commits.

## TDD Evidence and Task Commits

| Task | RED commit and evidence | GREEN commit and evidence |
|---|---|---|
| 05-03-01: bounded reconciliation | `62834e54` — retained RED JSON; 10 tests, 9 pass and the full-protocol retry assertion fails as intended. | `e51eefef` — bounded host adapter and protocol tests; covered by final process, fault, and docs verification above. |
| 05-03-02: interruption and barriers | `11767f72` — retained RED JSON; stage gate fails because the real writer does not yet notify after close. | `fee87e31` — stage pipes, fresh-reader matrix, six barriers, disk-latest control, and contract updates; final recovery and docs runs pass. |

The 20 recovery cases are: `temp-created`, `partial-write`, `write`, `file-fullfsync`, `file-close`, `rename`, `directory-fsync`, `directory-close`, `protocol-complete`, and `ack`, each for a first save and an A-to-B replacement.

## Files Created/Modified

- `tests/sdk/save_host.c`, `tests/sdk/save_host.h` — private Darwin publication transaction and guarded host transitions.
- `tests/sdk/save_process.c` — stage notification gates, recovery/order controls, and observations.
- `tests/sdk/test_save_process.py` — bounded parent supervision, fault and interruption matrices, fresh-reader assertions, and docs checks.
- `CMakeLists.txt` — serialized process, host-fault, and recovery CTest targets.
- `docs/native-save.md` — measured interruption evidence and limits.

## Platform and Limits

The run used macOS 26.6.2 (build 25G83) and Darwin 25.6.0 with a local journaled APFS filesystem. The active macOS SDK declares `F_FULLFSYNC` as command 51, and the real writer reached and passed that stage. The supervisor permits one child, a 15-second stage deadline, and 1 MiB captured output per stream.

These results cover process termination on this local Darwin/APFS path. They do not establish power-loss survival, device failure behavior, hostile-directory safety, multi-writer conflict handling, other filesystem behavior, MSVC execution, or hardware/game-save truth. Phase 05 and SAVE-01 through SAVE-04 remain pending phase acceptance; this summary records plan-scoped evidence only. No requirement was marked complete.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 3 - Blocking verification] Split process and recovery test selection.**
- **Found during:** Task 2 verification
- **Issue:** The first combined CTest attempt let `sdk_save_process` select the newly added 20-case recovery matrix and exceeded its 60-second limit.
- **Fix:** Kept the planned `sdk_save_recovery` target separate and excluded its four methods from process mode. Final CTest passed with recovery at 55.10 seconds and process at 10.29 seconds.
- **Files modified:** `CMakeLists.txt`, `tests/sdk/test_save_process.py`
- **Committed in:** `fee87e31`

**2. [Rule 1 - Documentation-check bug] Normalize prose wrapping and derive the recovery measurement.**
- **Found during:** Task 2 docs-contract verification
- **Issue:** The checker compared an exact phrase across Markdown line wrapping and compared the measured count `20` to its descriptive table value.
- **Fix:** Normalize whitespace for prose assertions and derive the expected stage/scenario description from the observed 20-case matrix; no acceptance criteria changed.
- **Files modified:** `tests/sdk/test_save_process.py`
- **Committed in:** `fee87e31`

**3. [Rule 2 - Missing verification documentation] Record the tested interruption boundary.**
- **Found during:** Task 2
- **Issue:** `docs/native-save.md` still marked process-interruption recovery as pending and lacked the observed host barrier and disk-oracle limits.
- **Fix:** Document the exercised kill stages, complete orphan rejection, six transition barriers, tested APFS scope, and explicit non-claims while leaving broad recovery pending.
- **Files modified:** `docs/native-save.md`
- **Committed in:** `fee87e31`

**Total deviations:** 3 auto-fixed (Rule 1: 1; Rule 2: 1; Rule 3: 1). No architectural changes or acceptance relaxations.

## Issues Encountered

- The first process CTest selection timed out at 60.01 seconds; after isolating recovery tests, the required three-target CTest command passed. The initial output and later pass are retained under `build/sdk-debug/05-03-plan-verification*.log` where available.
- The docs-contract run exposed three checker/document mismatches: the required six-barrier phrase was absent, a prose assertion crossed a newline, and the checker expected only the count rather than the descriptive measurement. Each run is retained in `build/sdk-debug/05-03-save-docs-contract*.log`; the final 17-test run passes.
- Earlier Task 1/2 development logs retain the initial retry-stage, syscall-alias, and restored-state-oracle failures and their repairs. No golden, assertion threshold, or failure outcome was discarded.

## Post-Review Repair

The independent review findings and their repair commits/evidence are recorded in [05-03-REVIEW-FIX.md](05-03-REVIEW-FIX.md). The machine-specific device and mount paths have been removed; Phase 05 acceptance remains pending.

## Self-Check: PASSED

- All six plan files and the summary exist.
- All four task commits are ancestors of HEAD; the measured plan commit count is 4.

