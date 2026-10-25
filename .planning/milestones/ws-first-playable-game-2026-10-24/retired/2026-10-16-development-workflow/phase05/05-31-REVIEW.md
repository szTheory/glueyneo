---
phase: 05-selected-mvs-boot
plan: 31
reviewed: 2026-10-15T14:16:11Z
source_revision: b764c223533ddb5467551486f4cddb6c497ad9fc
review_base: 7cc236495c5da51fbf70b759b1b08bc807cbb33a
depth: deep
files_reviewed: 6
files_reviewed_list:
  - docs/mvs-media.md
  - docs/rights-inventory.md
  - docs/testing.md
  - experiments/owned_cpu/source-manifest.json
  - tests/mvs/test_mvs_qualification.py
  - tools/mvs/qualify_local_boot.py
findings:
  critical: 0
  warning: 0
  info: 0
  total: 0
status: clean
---

# Phase 05 Plan 05-31 Repair Review

**Reviewed:** 2026-10-15T14:16:11Z  
**Depth:** deep  
**Source revision:** `b764c223533ddb5467551486f4cddb6c497ad9fc`  
**Review range:** `7cc236495c5da51fbf70b759b1b08bc807cbb33a..b764c223533ddb5467551486f4cddb6c497ad9fc`, plus staged and worktree deltas

## Summary

The changed source, test, manifest, and rights/documentation files have no open code-review findings. The three frozen repair gaps are resolved in the reviewed diff. The full plan cannot proceed to a selected observation: the required owned-CPU self-test and three aggregate CTest gates fail on pre-existing, out-of-scope consistency defects. The correct routing is **halt before C47**; the last shared row remains C46/R22 and no selected launcher ran.

## Narrative Findings (AI reviewer)

No actionable finding remains in the reviewed source diff. The frozen gap dispositions are:

| Finding ID | Review disposition | Evidence |
|---|---|---|
| G-05-R31-01 | **CLEAR for the manifest change; plan acceptance blocked by an unrelated required self-test.** The manifest refresh changes only the `CMakeLists.txt` record to the actual current source SHA-256 (`fa9d01ea9081cb3c475a68253b6e64ad51ea91c51b58bedf16c2cb4864648540`). All 38 closure paths, order, other metadata, and other file records match the pre-refresh capture. Current `inventory.py check` passes 31 fields and 10 compiled sources. The required self-test fails before later mutation controls because `run_self_test` removes the actual final `bus_cycles` entry but expects the obsolete `reset_signal_events` error (`tools/owned_cpu/inventory.py:503-509`). This file is outside the plan's six repair paths; do not treat the self-test as passing. | `local/qualification/05-31-task2-snapshot/`, `05-31-task2-self-test.json`, manifest comparison, `tools/owned_cpu/inventory.py:503-509` |
| G-05-R31-02 | **CLEAR.** `run_selected_qualification` now requires return code 0 before positive acceptance. Only exit 1 plus a decoded object with exact status `native_execution_error` reaches the existing validator; `safe_result` retains only the allowlisted error schema, and host-owned attempt state is merged last. Exit 9 and signal `-15` return generic failure with no checkpoint or guest-progress field. The existing exit-1 control still checks both zero-progress and completed-instruction progress. Both new/extended controls are registered in the positive suite. | `tools/mvs/qualify_local_boot.py:738-761`, `tests/mvs/test_mvs_qualification.py:476-495,573-595`, configured `mvs_import_contract` log |
| G-05-R31-03 | **CLEAR.** Actual subprocess text decoding errors on either stdout or stderr are caught after launcher entry and return generic `native_qualification_failed` with `qualification_invocation_state: uncertain`. `main()` then persists the host-owned result through the existing atomic writer. The registered synthetic child emits invalid byte `0xff` on each stream and verifies one launcher call, exact durable sanitized JSON, no raw byte, and no temporary path. | `tools/mvs/qualify_local_boot.py:738-763,896-910,1022-1037`, `tests/mvs/test_mvs_qualification.py:497-571` |

## Entry, history, and range verification

The immutable entry JSON SHA-256 is `2fd9cc2b5c1ddd6853c974eb2097794cc1f72711f9b42d7923410e1e699e75df`; its checksum-record SHA-256 is `18ab9dffa6dee4eaef8182d444af8ce0f1e3f7ebe783531dff35bbca61d6c65e`. All 14 checksum-bound snapshots verify and are read-only. The entry records `REPAIR_BASE=7cc236495c5da51fbf70b759b1b08bc807cbb33a`, its tree identity, index digest, and six repair-path blob identities. Task 1's durable precondition evidence records those six paths clean at entry; each declared blob matches its path at the entry commit, and the captured tree matches the base tree. The entry capture is timestamped `2026-10-15T09:15:12-04:00`, before the first repair commit `b194b357` at `09:35:50-04:00`; the base is an ancestor of that commit and current HEAD.

The reviewed committed range changes the six declared nonplanning repair paths plus the two expected planning evidence files (`05-VALIDATION.md` and `deferred-items.md`). No staged or worktree delta exists in the six source paths; the current unrelated planning worktree changes are outside this review range. The complete current validation file starts with the byte-identical captured pre-plan validation file, preserving the original C1-C46 table and prior text. Captured 05-21, 05-27, and 05-30 plans/receipts match their entry snapshots byte-for-byte; both 05-27 history files also match their captured snapshots. The archived 05-27/05-30 outcomes and both original archive `UNKNOWN` dispositions remain unchanged. No row was added, and the last shared row remains C46/R22 `native_execution_error`.

The manifest's only record difference is `CMakeLists.txt` (old SHA-256 `25cc6cf4216e374b032e8a37215e3f00f9fefbb7d4bee0a393f9ec66330ed465`, current SHA-256 `fa9d01ea9081cb3c475a68253b6e64ad51ea91c51b58bedf16c2cb4864648540`). The owned CPU implementation/header, state inventory, historical acceptance receipt, and timing test bytes match the entry. The rights row for `tests/mvs/test_mvs_qualification.py` matches both its current file SHA-256 and the committed blob at `b194b357805b180ae3ea84d0f8aa29bb406a48cf`; the source commit precedes the separate rights refresh commit.

## Current gate outcomes and routing

- **Owned Debug:** 65/66; the sole failed test is `planning_security_register_consistency`. The retained archive-capture directory has zero files.
- **Owned CPU inventory:** `inventory.py check` passes; the required `inventory.py self-test` fails on the stale expected field described under G-05-R31-01, before reaching its later mutation controls.
- **SDK Debug selection:** 18/18 configured CTests pass, including all 10 configured MVS cases and the selected Z80/storage cases. The positive importer suite ran 38 tests, failure diagnostics ran 8, and mutation controls ran 23. SDK matrix/evidence checks pass with 28 cases and 62 assertions; qualifier freshness passes.
- **Source checks:** the required S25/S25b/S25c/S25d/S25e MVS source gate and the Z80 source check pass.
- **Owned ASan/UBSan:** 65/66; the only failure is `planning_security_register_consistency`.
- **SDK ASan/UBSan:** 52/53; the only failure is the same security-register check.
- **SDK MVS/Z80 TSan:** 16/16 pass with no skipped tests and no unsupported-signal result.
- **Docs, rights, public content/history:** pass; all 48 rights rows validate, including the changed qualification-test binding.
- **Strict G3:** pass after the final gate-evidence commit: 177 segment-3 commits, 196 media digests, 49 media names, and zero guest PCs.

The aggregate failure is from unchanged `05-SECURITY.md`: its frontmatter declares 28 open threats while 27 rows satisfy `block_on` (`05-SECURITY.md:5,14`; captured failure at `local/qualification/05-31-owned-debug.log:95`, repeated in both sanitizer logs). This planning register is outside the repair-path allowance. Neither this mismatch nor the stale self-test expectation is a defect in the reviewed code diff, but both are unmet required gates.

**Routing: halt.** No C47 attempt or native selected-media launcher occurred. Keep C46/R22, the original table, and the archive `UNKNOWN` records unchanged. A separately authorized correction of the inventory self-test expectation and security-register count, followed by fresh current-source gates and review, is the next discriminator. This code review does not complete Phase 05 or GAME-02 and does not ready 05-28 or 05-13..17.

---

_Reviewed: 2026-10-15T14:16:11Z_  
_Reviewer: gsd-code-reviewer (independent same-run review)_  
_Depth: deep_
