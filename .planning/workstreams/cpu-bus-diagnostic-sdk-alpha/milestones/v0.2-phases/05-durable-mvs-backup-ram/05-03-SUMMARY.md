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
  - Fresh-reader rejection regressions for malformed authoritative saves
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
  - Post-rename unresolved work independently blocks all six transitions after active/publication flags clear.
  - A fresh process reads only the authoritative target and ignores orphan temporary files, including a complete pre-rename envelope.
requirements-covered: [SAVE-01, SAVE-02, SAVE-03, SAVE-04]
coverage:
  - id: D1
    description: The private host adapter preserves an uncertain immutable transaction and ACKs only after a complete successful retry protocol.
    requirement: SAVE-04
    verification:
      - kind: e2e
        ref: "ctest --preset sdk-debug --no-tests=error -R '^sdk_save_(recovery|host_faults|process|barriers)$' --output-on-failure"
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
        ref: "ctest --preset sdk-debug --no-tests=error -R '^sdk_save_(recovery|host_faults|process|barriers)$' --output-on-failure"
        status: pass
    human_judgment: false
  - id: D4
    description: Six host barriers reject transitions during publication and post-rename uncertainty; the bypass control independently detects an obsolete A write after B.
    requirement: SAVE-02
    verification:
      - kind: e2e
        ref: tests/sdk/test_save_process.py#test_host_barriers_serialize_old_a_before_restored_branch_b
        status: pass
      - kind: e2e
        ref: tests/sdk/test_save_process.py#test_obsolete_publication_control_fails_disk_latest_branch
        status: pass
      - kind: e2e
        ref: tests/sdk/test_save_process.py#test_unresolved_post_rename_transaction_blocks_all_transitions
        status: pass
    human_judgment: false
  - id: D5
    description: Lifecycle and save-scope transitions are rejected while the host transaction is active or unresolved.
    requirement: SAVE-03
    verification:
      - kind: integration
        ref: tests/sdk/test_save_process.py#test_unresolved_post_rename_transaction_blocks_all_transitions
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
  - id: D8
    description: Fresh readers reject truncated, trailing-byte, bad-digest and media-incompatible authoritative targets before guest work and never treat them as missing.
    requirement: SAVE-01
    verification:
      - kind: e2e
        ref: tests/sdk/test_save_process.py#test_invalid_authoritative_targets_fail_before_guest_and_are_not_missing
        status: pass
      - kind: integration
        ref: "python3 tests/sdk/test_save_process.py --mode docs --runner build/sdk-debug/sdk_save_process"
        status: pass
    human_judgment: false
  - id: D9
    description: Retry preserves and republishes the exact immutable envelope, validates the full digest, and succeeds in a fresh reader.
    requirement: SAVE-04
    verification:
      - kind: e2e
        ref: tests/sdk/test_save_process.py#test_uncertain_retry_republishes_retained_transaction_through_full_protocol
        status: pass
      - kind: integration
        ref: "ctest --preset sdk-debug --no-tests=error -R '^sdk_save_(process|host_faults|recovery|barriers)$' --output-on-failure"
        status: pass
    human_judgment: false
actuals:
  tokens: 33609.5
  tasks: 2
  commits: 14
commits: 14
plan_head_before: adccef37eea3e0df68c92819e072f85784001b4f
plan_head_after: d69073164c0af6d95f00e38349bb494c26874e09
metrics:
  duration: 45min
  completed: 2026-10-26
  files: 6
duration: 45min
completed: 2026-10-26
status: complete
---

# Phase 05 Plan 03: Durable MVS Backup RAM Summary

**A private Darwin save host retries the exact retained envelope through the full `F_FULLFSYNC`/rename protocol, blocks active and unresolved transitions, rejects malformed authoritative saves, and passes a 20-case fresh-reader interruption matrix.**

## Performance

- **Duration:** about 45 minutes; exact executor start was not retained. The first RED artifact was recorded at 2026-10-26 20:15:57 America/New_York.
- **Started:** before 2026-10-26T20:15:57-04:00
- **Completed:** 2026-10-26T20:55:34-04:00
- **Tasks:** 2/2
- **Files modified:** 6
- **Actuals:** 134,438 realized diff characters / 4 = 33,609.5 tokens; 14 commits measured from `plan_head_before` through the review-repair record. The original two plan tasks remain complete; review RED/GREEN commits are itemized below.

## Accomplishments

- Extracted the host commit path into private `save_host.c`/`.h`; the native API and guest/envelope identities did not change. Explicit retry republishes the retained immutable bytes through exclusive temp creation, complete write, `F_FULLFSYNC`, checked close, rename, directory `fsync`/close, then ACK.
- Added checked host wrappers for restore, save-scope renewal, slot change, transaction replacement, unload, and destroy. Each rejects a transition while the publication is active or unresolved.
- Made unresolved work a distinct tested barrier state: after a post-rename error, the transaction is inactive and no publication is in flight, but unresolved remains set until explicit resolution. The gate probes all six transitions and verifies destroy preserves the owner.
- Added an exact retained-envelope retry oracle and fresh-reader validation. The test captures all 65,632 bytes before failure, compares every byte and the whole-envelope SHA-256 after retry, and validates the embedded digest.
- Added four fresh-reader malformed-authoritative cases: truncated, trailing byte, bad digest, and media-incompatible. Wrong-size files fail in the host reader; the exact-size invalid envelopes fail core import before guest work.
- Added parent-controlled live-writer stage gates and 20 process-interruption cases: ten publication stages across absent first-create and A-to-B replacement. Before rename, the prior target is unchanged; a complete B temp remains an orphan and is ignored by a distinct fresh reader. At/after rename, fresh startup observes B on the tested filesystem.
- Added ordered restored-branch coverage and an obsolete-publication negative control. All six barriers reject while paused; bypassing them deliberately lands A after B and fails `save.disk-latest-branch`, while the stale ACK is still rejected.
- Updated `docs/native-save.md` with the measured stage count and the limits of this local process-interruption evidence. The broader `interrupted_commit_recovery` and physical behavior claims remain pending.

## Verification

- `cmake --preset sdk-debug && cmake --build --preset sdk-debug` — passed; all 38 build steps completed.
- `ctest --preset sdk-debug --no-tests=error -R '^sdk_save_(process|host_faults|recovery|barriers)$' --output-on-failure` — 4/4 targets passed: recovery 40.52 s, host faults 25.19 s, process 16.99 s, barriers 5.42 s; total 88.14 s. Every target retains its 60-second cap.
- Host fault matrix — 18/18 cases across nine syscall stages and first-create/replacement; short-write/EINTR and false-ACK controls passed.
- Recovery matrix — 20/20 cases across ten stages and two starting histories. The separate barrier partition passes 4/4 methods, including the in-flight gate, the post-rename unresolved gate, and the independent obsolete-write control.
- `ctest --preset sdk-debug --no-tests=error -R '^sdk_save_receipts$' --output-on-failure` — 1/1 passed; retains the Plan 05-02 stale-cleaning negative control.
- `python3 tests/sdk/test_save_process.py --mode docs --runner build/sdk-debug/sdk_save_process` — 19/19 tests passed in 84.32 seconds; `SAVE_DOCS` contract and mutation checks passed (174 reported checks: API 62, contradiction 3, envelope 12, host order 48, measurements 11, missing 3, ownership 34, require-measured block 1).
- Both task RED artifacts were classified `RED_EVIDENCE_OK`: Task 1 had 9 passing and one intended failing assertion before implementation; Task 2 had one intended failing stage-gate assertion. Each task has separate RED and GREEN commits.
- The three review-fix RED artifacts for WR-01 through WR-03 were classified `RED_EVIDENCE_OK`; their target assertions failed before each repair and passed in the final suites. Exact test commits, logs, and repair dispositions are in [05-03-REVIEW-FIX.md](05-03-REVIEW-FIX.md).

## TDD Evidence and Task Commits

| Task | RED commit and evidence | GREEN commit and evidence |
|---|---|---|
| 05-03-01: bounded reconciliation | `62834e54` — retained RED JSON; 10 tests, 9 pass and the full-protocol retry assertion fails as intended. | `e51eefef` — bounded host adapter and protocol tests; covered by final process, fault, and docs verification above. |
| 05-03-02: interruption and barriers | `11767f72` — retained RED JSON; stage gate fails because the real writer does not yet notify after close. | `fee87e31` — stage pipes, fresh-reader matrix, six barriers, disk-latest control, and contract updates; final recovery and docs runs pass. |

The 20 recovery cases are: `temp-created`, `partial-write`, `write`, `file-fullfsync`, `file-close`, `rename`, `directory-fsync`, `directory-close`, `protocol-complete`, and `ack`, each for a first save and an A-to-B replacement.

The post-review cycles are: `e2090803` → `eda9b79e` for unresolved barriers,
`5ee3b6b1` → `27d187c1` for exact retry bytes, and `efca9c3b` → `0c729429`
for malformed authoritative targets. `b06ec817` removes machine-specific
filesystem identifiers. The original plan's four task commits remain identified
above; the summary frontmatter commit count is measured from the preserved plan
ledger through `d6907316`.

## Files Created/Modified

- `tests/sdk/save_host.c`, `tests/sdk/save_host.h` — private Darwin publication transaction and guarded host transitions.
- `tests/sdk/save_process.c` — stage notification gates, recovery/order controls, and observations.
- `tests/sdk/test_save_process.py` — bounded parent supervision, fault and interruption matrices, fresh-reader assertions, and docs checks.
- `CMakeLists.txt` — serialized process, host-fault, recovery, and barrier CTest targets; the 20-case recovery matrix is isolated to stay below the 60-second cap.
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
- The review repair retained three failing RED reports and three failed docs-contract runs; the final docs run passes 19/19. The failure reasons and log paths are listed in [05-03-REVIEW-FIX.md](05-03-REVIEW-FIX.md).
- The parent’s inherited full-suite run was 102/104 (exit 8, 420.50 seconds): the owned CPU inventory digest was stale and the SDK state-exchange peers were built before the new source identity. The final integration results and both preserved failure runs are reconciled in the repair record; the inventory and fresh-peer exchange now pass their affected reruns.

## Post-Review Repair

The independent review findings and their repair commits/evidence are recorded in [05-03-REVIEW-FIX.md](05-03-REVIEW-FIX.md). The machine-specific device and mount paths have been removed. The original and focused reports are preserved under `history/`; independent re-review closes all original findings. RR-01 was corrected in `404367e6` and separately confirmed by the reviewer. The [current review](05-03-REVIEW.md) has no open findings. Phase 05 acceptance remains pending; SAVE-01–04 were not marked accepted.

## Self-Check: PASSED

- The six original plan artifacts, this summary, and `05-03-REVIEW-FIX.md` exist.
- The four original task commits and all seven review-repair commits are ancestors of HEAD.
- The persisted plan ledger measures 14 commits through `d6907316`; the summary update itself is the final documentation commit.
- Targeted CTest passed 4/4 and the final process/docs contract passed 19/19 with all `SAVE_DOCS` checks passing.
- Phase 05 and SAVE-01 through SAVE-04 remain pending phase acceptance.



## Final wave evidence

The configured owned-debug build passed. Its initial full suite was 102/104
(exit 8, 420.50 seconds); the stale CMake source-manifest record and peer source
identity failures are preserved. After repairs, 10/11 affected checks passed
(98.49 seconds), including all seven save targets and the refreshed inventory;
exchange alone failed after an overlapping docs-checker edit. With source fixed
and both SDK peers refreshed, exchange passed 1/1 (16.58 seconds). Final docs
passed 19/19 (87.77 seconds), all 174 reported contract checks. This is a full
baseline plus affected reruns, not a claim of a new full-suite green run.

The installed ready-wave gate selected 05-03 at invocation start and deferred
05-04 because it lacked predecessor completion evidence. Execution stops here
with 3/4 plans complete. Next: `$gsd-execute-phase 05 --ws cpu-bus-diagnostic-sdk-alpha`.
