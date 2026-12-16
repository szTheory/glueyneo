---
phase: 05-selected-mvs-boot
plan: 29
subsystem: testing
tags: [mvs, importer-identity, sdk-evidence, cmake, ctest, provenance]
requires:
  - phase: 05-selected-mvs-boot
    provides: completed 05-24 source/import foundation and the preserved R20/C26 recovery context
provides:
  - Configured MVS importer path and bytes bound across production qualification and SDK evidence
  - Exact required-source IDs, per-instance calendar behavior, and output-3 unlock controls
  - Reviewed 05-29 recovery handoff preserving UNKNOWN archive evidence and pending selected-media requirements
affects: [05-27 recovery, mvs-qualifier, sdk-matrix, public-content-rights]
actuals:
  tokens: 38478
  tasks: 4
  commits: 14
plan_head_before: a3f30e00580666fdc95dfca5a9eedee64217cadd
plan_head_after: 7f8af411057661e00606bdf9e8d2133897d08dfa
commits: 14
tech-stack:
  added: []
  patterns:
    - Production evidence binds the configured executable path and digest after rebuild and before execution.
    - Mutable MVS board state remains per-instance and is checked through explicit test seams.
key-files:
  created:
    - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-29-REVIEW.md
    - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-29-SUMMARY.md
  modified:
    - tools/mvs/qualify_local_boot.py
    - tools/mvs/check_sources.py
    - src/instance.c
    - tests/mvs/test_mvs.c
    - tools/sdk_evidence.py
    - tools/verify_sdk.py
    - docs/rights-inventory.md
    - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-VALIDATION.md
    - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-GAP-LEDGER.md
key-decisions:
  - "Bind production importer execution to the configured rebuilt artifact's path and SHA-256; keep explicit synthetic injection separately labeled."
  - "Preserve 25-SR-06 as UNKNOWN because its single passing diagnostic did not explain the historical failure."
  - "Keep MEDIA-02 accepted, MEDIA-03/MEDIA-04/GAME-02 pending, and route recovery from the real C26 stop to C27."
patterns-established:
  - "Check artifact identity after build and again immediately before production execution."
  - "Record each repair and recovery status without turning synthetic evidence into selected-media acceptance."
requirements-completed: []
coverage:
  - id: D1
    description: Production importer execution and required source IDs are bound to exact, checked identities.
    requirement: MEDIA-03
    verification:
      - kind: integration
        ref: "tests/mvs/test_mvs_qualification.py#ImporterTests.test_selected_qualification_rejects_same_path_byte_substitution; tests/mvs/test_mvs_qualification.py#ImporterTests.test_negative_controls_recheck_identity_before_each_import"
        status: pass
    human_judgment: true
    rationale: Synthetic identity controls do not establish selected-pair identity or the pinned-app import/load/run path; MEDIA-03 remains Pending.
  - id: D2
    description: MVS matrix receipts bind the rebuilt importer artifact and complete importer/zlib source closure.
    verification:
      - kind: integration
        ref: "python3 tools/verify_sdk.py --suite matrix"
        status: pass
    human_judgment: false
  - id: D3
    description: Calendar no-op and resume behavior and the source-qualified per-instance output-3 latch have regression controls.
    requirement: GAME-02
    verification:
      - kind: integration
        ref: "ctest --preset sdk-debug -R '^mvs_board_behavior$' --output-on-failure --no-tests=error"
        status: pass
    human_judgment: true
    rationale: Synthetic controls do not establish selected-guest behavior or hardware truth; GAME-02 remains Pending.
  - id: D4
    description: The eight repair findings, archive uncertainty, rights records, and recovery boundary are explicitly dispositioned.
    verification:
      - kind: other
        ref: "05-29-REVIEW.md; installed 05-07/05-09 coverage classifiers; verify_playable --check-docs; public-content/history scan"
        status: pass
    human_judgment: true
    rationale: The recovery route still requires selected-media and guest evidence in later plans; Phase 05 remains incomplete.
duration: 1h 11m
completed: 2026-10-13
status: complete
---

# Phase 05 Plan 29: Selected MVS Boot Recovery Summary

**Production importer execution and SDK receipts now bind exact artifact/source identities; calendar and output-3 controls are corrected, while selected-media acceptance remains open.**

## Performance

- **Duration:** About 1h 11m from the first atomic task commit; executor preparation preceded that commit.
- **Started:** 2026-10-13T20:01:09-04:00 (first committed task evidence).
- **Completed:** 2026-10-13T21:12:00-04:00 (summary creation; local time).
- **Tasks:** 4/4.
- **Files modified:** 20 plan-owned paths, plus this summary.

## Accomplishments

- Production freshness, selected qualification, and negative controls verify the configured importer path and bytes. Source requirements use exact IDs and reject missing or duplicate IDs.
- SDK MVS receipts bind the rebuilt importer executable and the complete importer/zlib source closure while preserving legacy non-MVS evidence.
- Calendar commands 12–14 preserve stopped TIME_SET state, resume/pulse controls 4–11 remain active, and output-3 unlock state is source-qualified and per-instance.
- All eight 05-29 ledger findings are dispositioned and independently reviewed. The route continues from the recorded R20/C26 stop without adding a run or acceptance claim.

## Task Commits

1. **Task 1 — importer freshness and exact source IDs:** `89a292c`.
2. **Task 2 — calendar state and output-3 behavior:** `a4847b3`, `600ff90`, `415e3b8`, `67c0046`.
3. **Task 3 — SDK importer/source identity:** `dbe654f`, `a732aaf`, `538cce6`.
4. **Task 4 — coverage, rights, and execution evidence:** `38150b3`, `7f8af41`.

The reserved same-run review-fix loop added failing regressions and fixes for **CR-01** (`f08ec0c`, `73fb534`) and **CR-02** (`be56e5e`, `af5aacf`). These changes stayed within the declared paths and planned repair allowance. The separately measured task commits are 14 from `plan_head_before` through `plan_head_after`; this summary is committed separately.

## Execution Evidence

- The owned Debug gate passed **65/65**. `python3 tools/owned_cpu/inventory.py check --build-dir build/owned-debug` passed with 30 owned fields, 10 compiled source files, zero runtime mutable globals, and zero callback-owner mutation.
- The SDK Debug gate passed **17/17** selected MVS/Z80/storage tests, then `python3 tools/verify_sdk.py --suite matrix` passed **45 cases / 1,440 assertions** over 10 lanes with the expected nine MVS CTests. Evidence is bound to source revision `af5aacf136237c989ba585e6b7366fe3deef23c5`.
- Owned ASan/UBSan passed **65/65**; SDK ASan/UBSan passed **51/51** with only the documented `runtime_writable_storage` sanitizer exclusion. There were no sanitizer diagnostics.
- Five focused importer substitution/freshness regressions passed **5/5**. SDK evidence tests passed `test_matrix_evidence.py` and **27 cases / 54 assertions** from `python3 tests/sdk/test_evidence.py --all`. The 103-row source inventory passed with exact required IDs `S1,S2,S3,S4,S5,S6,S7,S24,S24b,S24c,S24d,S24e`.
- The retained archive diagnostic `python3 -m unittest tests.tools.test_verify_playable.ConsumerInputTest.test_tracked_receipt_must_match_its_committed_inventory` passed **1/1**, but did not identify the cause of the earlier failure. 25-SR-06 remains **UNKNOWN**; no archive change, exclusion, narrowed assertion, or repeat run is claimed.
- The 05-07 and 05-09 installed coverage classifiers returned `errors: []` with nonzero deliverables. Human judgment and actual selected-app uncertainty remain explicit; no pending requirement was promoted to complete.
- The two refreshed rights rows match the committed test blobs at source revision `73fb534a133fc1db73c95b6cd33cda9e2ad5f010`. The exact-text documentation gate passed; public-content tests passed **19/19**; the current/history content scan returned `outcome=pass`, `rights.passed=true`, and 46 inventory items.
- The focused independent reviewer recorded **0 Critical, 0 Warning, 0 Info** for the exact code repair diff and completed a clean documentation addendum. The code diff was 123,545 bytes with SHA-256 `c8c2bf10f02b60097ad98d0a922ccf1545405469724bb824b24119953658c2ec`; the later three-path documentation delta was 12,676 bytes with SHA-256 `2cd086c7516ab1f87fc221a999d5bccbfc97d96982e44d4f9348789291e34db8`. See [05-29-REVIEW.md](05-29-REVIEW.md) for exact scope, trees, and dispositions.
- C stayed **26**, the shared rerun table stayed byte-identical to its captured base, and `MAX_RUN_CHUNKS` stayed **256**. No selected-media qualification, app launch, hosted action, private-media inspection, or counted rerun occurred.

## Decisions Made

- Production qualification accepts only the configured importer artifact with verified path and bytes; synthetic importer injection remains test-only and cannot produce a production qualification result.
- Keep the archive failure UNKNOWN absent a discriminating explanation. A later passing diagnostic is not a root-cause fix.
- Route to the revised existing recovery plan from the actual R20/C26 stop. The next observed demand is a counted C27 resume confirmation within C27–C50.

## Deviations from Plan

None. CR-01 and CR-02 were found and fixed through the plan's reserved independent-review repair loop. No dependency, source-set, selected-media, hosted, or private-evidence scope was added.

## Issues Encountered

The first direct invocation `python3 tests/sdk/test_evidence.py` lacked the required `--all` argument and returned usage. The corrected command passed 27 cases / 54 assertions; this was a command correction, not a repository failure. The independent review found two false-identity cases; both received failing tests before their fixes and passed their affected checks afterward.

## User Setup Required

None.

## Next Phase Readiness

**Routing: continue.** Revised plan 05-27 is the next authorized recovery step; it must resume the real C26 boundary with the counted C27 observation inside C27–C50. MEDIA-02 remains accepted. MEDIA-03, MEDIA-04, and GAME-02 remain Pending, and Phase 05 remains In Progress and incomplete.

The next command is `$gsd-execute-phase 05 --gaps-only --ws first-playable-game` after the user continues this GSD step.

---
*Phase: 05-selected-mvs-boot*
*Completed: 2026-10-13*

## Self-Check: PASSED

Both the summary and independent review files exist. All 14 task/documentation commits listed above are ancestors of `plan_head_after`; the persisted plan ledger measures 14 commits from `plan_head_before` through that revision.
