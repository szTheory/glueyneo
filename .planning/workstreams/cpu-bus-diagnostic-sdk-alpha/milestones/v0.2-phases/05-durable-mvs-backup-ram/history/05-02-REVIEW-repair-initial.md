---
phase: 05-durable-mvs-backup-ram
plan: "02"
reviewed: 2026-10-26T23:45:38Z
depth: deep
base_sha: f6e6b50a331f8c487f1af33063c6077e8ac114f8
reviewed_sha: 971028a1f8550b486489a696ca0a13cecbecfb5e
files_reviewed: 9
files_reviewed_list:
  - docs/native-save.md
  - docs/ownership-and-errors.md
  - include/glueyneo/glueyneo.h
  - src/instance.c
  - tests/consumers/check_package.py
  - tests/consumers/test_exports.py
  - tests/sdk/save_fixture.c
  - tests/sdk/save_fixture.h
  - tests/sdk/test_save_lifecycle.c
findings:
  critical: 0
  warning: 1
  info: 0
  total: 1
status: issues_found
---

# Phase 05 Plan 02: Repair Review

**Review range:** `f6e6b50a331f8c487f1af33063c6077e8ac114f8..971028a1f8550b486489a696ca0a13cecbecfb5e`
**Original report:** `05-02-REVIEW.md` remains unchanged.
**Depth:** deep
**Status:** issues_found

## Summary

The repair fixes the original host-work barrier and v3 version-gate findings. It also prevents checked-load outputs from overlapping the top-level manifest or any described region source when the region count is within capacity. The new alias scan is skipped for an oversized `region_count`, leaving one malformed-input alias case that can still modify caller media before the loader rejects the manifest.

The package export contract now includes all nine save APIs, and its compiled consumer source calls the three checked lifecycle APIs as well as the six save APIs. No additional export-contract defect was found.

**Validation:** Read-only review of the exact repair diff, surrounding source, API docs, and test assertions. `git diff --check f6e6b50a331f8c487f1af33063c6077e8ac114f8..971028a1f8550b486489a696ca0a13cecbecfb5e` passed. The parent reported focused SDK tests 5/5, process/docs checks 10/10, and export checks 14/14; those commands were not rerun during this review because build trees are in use by the parent.

**Original finding status:** CR-01 repaired; WR-02 repaired; WR-01 substantially repaired with the residual below.

## Warnings

### WR-01 (residual): Oversized region counts bypass nested alias validation

**Classification:** WARNING
**File:** `src/instance.c:5034-5047`
**Issue:** Nested source overlap checks run only when `manifest->region_count <= GN_MVS_V3_MAX_REGIONS`. If the count exceeds capacity (including `SIZE_MAX`) while one of the physically present first eight region source spans overlaps `out_result` or `detail`, this branch skips the check, then clears the output at lines 5045-5047. Candidate validation later rejects the oversized count, but the caller's source bytes have already been overwritten. This contradicts the new comment at lines 5021-5022 and the documented behavior in `docs/native-save.md` that every source-region alias is rejected before outputs are written.
**Fix:** Scan the source ranges for `min(manifest->region_count, GN_MVS_V3_MAX_REGIONS)` descriptors before writing outputs. Add result/detail overlap cases for each of the first eight source regions with an oversized count, including `SIZE_MAX`, and assert rejection leaves source bytes unchanged.

---

_Reviewed: 2026-10-26T23:45:38Z_
_Reviewer: the agent (gsd-code-reviewer)_
_Depth: deep_
