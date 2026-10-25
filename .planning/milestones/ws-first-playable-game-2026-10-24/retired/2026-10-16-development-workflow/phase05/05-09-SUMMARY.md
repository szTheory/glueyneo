---
phase: 05-selected-mvs-boot
plan: 09
subsystem: mvs-media
tags: [mvs, importer, error-taxonomy, libretro, negative-controls, recovery]
requires:
  - phase: 05-selected-mvs-boot
    provides: plan 05-08 qualifier, selected importer and wrapper
provides:
  - Split selected-import status taxonomy with stable exit codes and generic action messages
  - Wrapper import_error_class token and --negative-controls local mode
  - Bounded generic Libretro load/rejection log lines through the optional log interface
  - Documented "MVS import and load errors" table
affects: [05-15, 05-17]
status: complete
plan_head_before: d494fd4b0229bd33d5b789ef6fcff41f071cb7d8
plan_head_after: 475faf58c37905aecf90eb91cddca888957fca12
actuals:
  tokens: 11200
  tasks: 3
  commits: 6
tech-stack:
  added: []
  patterns:
    - "Importer exit code is the failure class; the wrapper stores a fixed token from the code, never stderr"
    - "Test-only allocation-failure seam compiled only into the identity-free test importer"
key-files:
  created: []
  modified:
    - tools/mvs/mvs_import.c
    - tools/mvs/qualify_local_boot.py
    - tests/mvs/test_mvs_qualification.py
    - src/libretro/libretro_core.c
    - tests/mvs/test_mvs.c
    - docs/ownership-and-errors.md
    - docs/mvs-media.md
    - docs/rights-inventory.md
    - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-VALIDATION.md
key-decisions:
  - "Exit codes 8 to 12 are appended (missing input, unsupported set, BIOS missing, BIOS incompatible, output failed); codes 1 to 7 keep their canonical-mode meaning and IMPORT_PROFILE is no longer returned by the selected mode."
  - "The BIOS archive is verified before the game archive so a missing or wrong BIOS is reported as such regardless of the game archive."
  - "A frontend refusing XRGB8888 is logged as native load rejected; the adapter's four rejection lines are the only ones emitted."
requirements-completed: [MEDIA-02]
coverage:
  - id: D1
    description: "Every selected failure cause has its own exit code, exact generic message, no output file and a following valid import (13 cases, plus memory and output classes)"
    requirement: MEDIA-04
    verification:
      - kind: integration
        ref: "ctest --preset sdk-debug -R '^mvs_import_mutation$' (tests/mvs/test_mvs_qualification.py#test_selected_import_classes_are_distinct_actionable_and_recoverable, #test_selected_memory_and_output_failures_have_their_own_classes, #test_selected_missing_input_is_distinct_from_limit)"
        status: pass
    human_judgment: true
    rationale: "These generated error-class controls do not establish selected-media identity or the complete pinned-app error flow; MEDIA-04 remains Pending."
  - id: D2
    description: "Adapter emits one fixed log line per GNMV load, retains no instance on rejection, and the next valid load succeeds"
    requirement: MEDIA-04
    verification:
      - kind: integration
        ref: "ctest --preset sdk-debug -R '^mvs_callback_contract$' (check_callbacks)"
        status: pass
    human_judgment: true
    rationale: "The generated callback rejection/recovery contract does not cover actual selected-media loading; MEDIA-04 remains Pending."
  - id: D3
    description: "Local negative controls on the selected pair classify to six pairwise-distinct tokens and a positive import, recorded as tokens only"
    requirement: MEDIA-03
    verification:
      - kind: integration
        ref: "python3 tools/mvs/qualify_local_boot.py --negative-controls; tests/mvs/test_mvs_qualification.py#test_negative_controls_derive_classify_and_clean_up"
        status: pass
    human_judgment: true
    rationale: "Actual pinned RetroArch import/load of the selected pair is not observed here; it is plan 05-15."
---

# Phase 05 Plan 09: Import and Load Error Taxonomy Summary

Selected-media failures now carry one distinct exit code, generic message and user action each through the importer, wrapper and Libretro adapter, rejected imports and loads leave no partial state, and the selected pair has local-only derived negative controls classified to six distinct tokens.

## What was built

- **Importer (`tools/mvs/mvs_import.c`).** `IMPORT_MISSING_INPUT` (an absent or unreadable path) is separate from `IMPORT_LIMIT` (over 96 MiB). `IMPORT_UNSUPPORTED_SET`, `IMPORT_BIOS_MISSING`, `IMPORT_BIOS_INCOMPATIBLE` and `IMPORT_OUTPUT` replace the single shared profile status and the shared exit code 1. `--selected` returns the status as its exit code with one fixed generic message (some with an action hint such as supplying the Europe MVS v2 BIOS archive). The canonical six-role mode and its exit codes 1 to 7 are unchanged.
- **Wrapper (`tools/mvs/qualify_local_boot.py`).** `import_error_class` maps the importer exit code to a fixed token; stderr is still discarded. `--negative-controls` imports the selected pair, derives six controls under ignored `local/qualification/`, removes each copy after its run, and writes only `{control: token}` plus `positive_import` to `local/qualification/phase05-negative.json`. It exits 0 only when the positive import and every control match.
- **Adapter (`src/libretro/libretro_core.c`).** The optional log interface is obtained in `retro_set_environment`. A GNMV load logs `glueyneo: MVS bundle loaded` or exactly one of `... rejected: malformed`, `unsupported profile`, `native load rejected`, `allocation failed`. No instance is retained on rejection. GNFX is unchanged and no archive code was added (D-04).
- **Docs.** `docs/ownership-and-errors.md` "MVS import and load errors" lists each class with cause and action; `docs/mvs-media.md` points to it.

## Evidence

- `ctest --preset sdk-debug -R '^(mvs_|qualification_runner$|libretro_callback$)'`: 10 of 10 passed at the final code commit (9 of 9 for `^(mvs_|libretro_callback$)` at the task commits).
- RED recorded in `beb2191`: the new mutation cases failed on the planned exit-code assertions (set and BIOS causes shared one status, ZIP64 extras reported as a limit, no allocation seam) and the callback contract aborted at the first expected log line. The task 1 case first failed on exit code 1 versus the new missing-input code.
- `python3 tools/mvs/qualify_local_boot.py --negative-controls` (freshly produced report; exit 0): positive import `imported`; `missing_input`, `unsupported_set`, `bios_incompatible`, `decompress_failed`, `limit_exceeded`, `malformed`, all distinct. `git status --porcelain local/` printed nothing.
- `python3 tools/verify_playable.py --check-docs`: passed. `python3 -I tools/public_content.py --root . --history-revision HEAD`: outcome `pass`, zero findings.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 2 - Missing critical] Distinct class for failed atomic publish**
- **Found during:** Task 1
- **Issue:** A failed publish returned exit 1, the same code as a malformed archive, violating the plan's rule that no class is shared by two causes.
- **Fix:** Added `IMPORT_OUTPUT` (exit 12) with its own message, wrapper token and test.
- **Files modified:** `tools/mvs/mvs_import.c`, `tools/mvs/qualify_local_boot.py`, tests, docs.
- **Commit:** `bc0f7f9`

**2. [Rule 1 - Bug] ZIP64 and structural directory errors mis-classed in the selected parser**
- **Found during:** Task 2 (RED showed ZIP64 extra reported as a limit)
- **Issue:** A ZIP64 extra field reported `limit`; multi-disk, corrupt directory offsets and an entry count over 64 shared one status.
- **Fix:** ZIP64 and multi-disk report `unsupported_feature`; bad offsets or sizes report `malformed`; more than 64 entries reports `limit_exceeded`.
- **Commit:** `2230db2`

**3. [Rule 3 - Blocking] BIOS archive verified before the game archive**
- **Found during:** Task 2
- **Issue:** With game verification first, a wrong BIOS could only be reached after the synthetic game passed the pinned identity, which the production importer can never accept for synthetic media, so `bios_incompatible` was untestable with the production importer.
- **Fix:** The expansion and identity loop visits the BIOS archive first. Documented in the error table.
- **Commit:** `2230db2`

**4. [Rule 2 - Missing critical] Test-only allocation-failure seam**
- **Found during:** Task 2
- **Issue:** The `memory` class had no way to be exercised through the CLI.
- **Fix:** `MVS_IMPORT_TEST_FAIL_ALLOC=bundle` is honored only when built with `MVS_IMPORT_TEST_IDENTITIES`, the identity-free test importer; the shipping importer does not compile it.
- **Commit:** `2230db2`

**Total deviations:** 4 auto-fixed (2 Rule 2, 1 Rule 1, 1 Rule 3). **Impact:** the exit-code table grew by one class beyond the plan's nine and the BIOS-first ordering is part of the contract; the canonical mode and MEDIA-02 contract tests are unchanged and passed.

## Known limits

- The adapter's `allocation failed` line has no automated fault-injection test (the allocator seam covers the native library, not the adapter). Memory exhaustion on the real pair was not exercised.
- MEDIA-04's selected-pair consumer evidence is local-only automated evidence; the actual RetroArch load of the selected pair is pending plan 05-15. The MEDIA-03 and MEDIA-04 rows in `05-VALIDATION.md` stay Pending.
- The history allowlist is regenerated once by plan 05-17; rights rows for the two changed test files were refreshed here (`475faf5`).

## Known Stubs

None.

## Threat Flags

None. The new test-only environment seam is absent from the shipping importer; stderr, log lines and reports contain only fixed strings and class tokens (T-05-28 through T-05-30 mitigated as planned).

## TDD Gate Compliance

Task 2 (`tdd="true"`): RED `beb2191` (`test(05-09)`) precedes GREEN `2230db2` (`feat(05-09)`); no refactor commit. Task 1 was a tracer committed once after observing its RED locally; Task 3 was a non-TDD auto task.

## Self-Check: PASSED

## Coverage reconciliation — 2026-10-13

The invalid `command` verification kind was normalized to the installed `integration` kind. All three deliverables retain passing historical checks, but each stays routed to human review because the receipt does not establish the selected pinned-app path. `requirements-completed` now retains only MEDIA-02; MEDIA-03 and MEDIA-04 remain Pending. D3's human judgment and pinned-app uncertainty are preserved. Original commands, counts, revisions, and outcomes are unchanged.
