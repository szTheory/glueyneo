---
phase: 05-durable-mvs-backup-ram
plan: "02"
reviewed: 2026-10-26T23:40:21Z
depth: deep
files_reviewed: 12
files_reviewed_list:
  - CMakeLists.txt
  - docs/native-save.md
  - docs/ownership-and-errors.md
  - include/glueyneo/glueyneo.h
  - src/instance.c
  - src/sdk_private.h
  - tests/sdk/save_controls.py
  - tests/sdk/save_fixture.c
  - tests/sdk/save_fixture.h
  - tests/sdk/test_save.c
  - tests/sdk/test_save_lifecycle.c
  - tests/sdk/test_save_process.py
findings:
  critical: 1
  warning: 2
  info: 0
  total: 3
status: issues_found
---

# Phase 05 Plan 02: Code Review Report

**Review range:** `767be303ab5db6fb5ff0b0b407fb6e593a739a63..be9b6323a1a39e52485e7070996de83d1a56751e`
**Metadata HEAD:** `f6e6b50a331f8c487f1af33063c6077e8ac114f8` (reviewed source files are unchanged from `be9b6323a1a39e52485e7070996de83d1a56751e`)
**Depth:** deep
**Files Reviewed:** 12
**Status:** issues_found

## Summary

Reviewed the Plan 05-02 diff, surrounding MVS load/save implementation, public API contracts, lifecycle tests, negative-control harness, CMake registration, and the active Phase 05 decisions. The checked lifecycle path currently permits teardown or replacement while host file work is explicitly unresolved. The new checked loader also has two input-validation gaps: it mutates aliased input before rejecting it and does not preserve the existing v3-only version gate.

**Validation:** Read-only diff/source/document/test-assertion inspection. Builds and tests were not run because the parent is running the owned-debug post-wave gate. The pass/fail claims in `05-02-SUMMARY.md` were not independently rerun here.

**Known limitations:** This review is limited to Plan 05-02. It does not qualify host filesystem recovery, Windows/MSVC portability, broader machine compatibility, or hardware behavior.

## Critical Issues

### CR-01: ALLOW_DISCARD bypasses the unresolved host-work barrier

**Classification:** BLOCKER (Critical)
**File:** `src/instance.c:5007-5012`
**Issue:** `gn_mvs_lifecycle_policy_check` checks `host_work_resolved` only for `REQUIRE_RESOLVED`. As a result, `gn_unload_checked_v1`, `gn_destroy_checked_v1`, and `gn_load_mvs_v3_checked_v1` accept `ALLOW_DISCARD` with `host_work_resolved == 0`. A concrete sequence is: the host has an export whose rename/sync result is still uncertain, then calls checked unload or replacement with `ALLOW_DISCARD, 0`; the transition succeeds while an older writer may still publish that slot later. This violates D5-10's requirement that unresolved host work reach a known outcome before teardown/discard and the public header's description of `ALLOW_DISCARD` as dropping pending core SRAM. The lifecycle test currently asserts this behavior at `tests/sdk/test_save_lifecycle.c:386-415` and `:558-564`.
**Fix:** Require the host attestation for either policy, and let `ALLOW_DISCARD` waive only the core-dirty check. A host that chooses to abandon an uncertain transaction should first resolve that policy decision and pass the resolved attestation.

```c
if (host_work_resolved == 0u)
    return gn_mvs_save_fail(detail, GN_MVS_SAVE_REASON_HOST_WORK_PENDING,
                            GN_SAVE_FIELD_LIFECYCLE, 0u,
                            GN_STATUS_INVALID_STATE);
if (policy == GN_MVS_SAVE_LIFECYCLE_REQUIRE_RESOLVED &&
    instance->mvs_save.dirty != 0u)
    return gn_mvs_save_fail(detail, GN_MVS_SAVE_REASON_HOST_WORK_PENDING,
                            GN_SAVE_FIELD_LIFECYCLE, 0u,
                            GN_STATUS_INVALID_STATE);
```

Update the lifecycle tests and `docs/native-save.md` so explicit core discard is tested with resolved host work, and unresolved host work is rejected for both policies.

## Warnings

### WR-01: Checked load writes outputs before validating all input aliases

**Classification:** WARNING
**File:** `src/instance.c:5024-5034, 5043-5046`
**Issue:** The function clears `out_result` and `detail` before checking whether they overlap the manifest. If either output aliases the manifest, it corrupts that input and only then returns `GN_STATUS_INVALID_ARGUMENT`. It also checks overlap only against the top-level manifest, not the `source` ranges referenced by its region descriptors; an output placed over a mutable ROM source can therefore overwrite bytes before candidate construction and load modified media. This defeats the checked loader's invalid-input atomicity and the existing no-alias handling pattern for save records.
**Fix:** Validate the manifest and bounded region descriptors first, reject output/detail overlap with the manifest and every valid region source span, and only initialize outputs after all alias checks pass. Add a regression that proves rejected top-level alias input stays unchanged and nested source alias is rejected before any source byte changes.

### WR-02: Checked v3 load accepts legacy manifest versions

**Classification:** WARNING
**File:** `src/instance.c:5043-5046` (shared validation at `src/instance.c:2795-2815`)
**Issue:** `gn_load_mvs_v3_checked_v1` passes `manifest->version` directly to `gn_build_mvs_candidate`. That builder accepts manifest versions 1 and 2 when the role count matches the legacy layout. The existing `gn_load_mvs_v3` wrapper explicitly rejects every version other than `GN_MVS_MANIFEST_VERSION_ZOOM` at `src/instance.c:2977-2984`, and the public header describes GNMV v3 as the `gn_mvs_manifest_v3` path. Therefore a v3-typed manifest carrying a valid v1/v2 role set loads through the checked API even though the corresponding v3 API rejects it.
**Fix:** Apply the same `manifest->version == GN_MVS_MANIFEST_VERSION_ZOOM` check in the checked wrapper before calling the shared candidate builder, and add cases proving v1 and v2 are rejected without replacing the live image.

---

_Reviewed: 2026-10-26T23:40:21Z_
_Reviewer: the agent (gsd-code-reviewer)_
_Depth: deep_
