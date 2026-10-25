---
phase: 05-selected-mvs-boot
reviewed: 2026-10-20T22:21:22Z
depth: standard
files_reviewed: 2
files_reviewed_list:
  - tools/mvs/mvs_import.c
  - tests/mvs/test_mvs_qualification.py
findings:
  critical: 0
  warning: 0
  info: 0
  total: 0
status: clean
---

# Phase 05: Final Focused Code Review Follow-up

**Reviewed:** 2026-10-20T22:21:22Z
**Depth:** standard
**Files Reviewed:** 2
**Status:** clean

## Summary

All targeted files meet quality standards; no current findings remain. The parser validates each complete extra-field list before returning `unsupported_feature` for ZIP64. Regressions cover ZIP64 in both headers, local-only ZIP64, central-only ZIP64, and ZIP64 followed by an incomplete trailing field header. The local-header status mismatch and the documentation warning WR-02 are fixed as recorded below and in the prior follow-up.

The central-only fixture is isolated correctly: `mutate_local_zip64_extra_to_opaque()` locates the requested member through its central record, changes only the local extra-field identifier after verifying the local ZIP64 field shape, and leaves the central ZIP64 field unchanged (`tests/mvs/test_mvs_qualification.py:269-287`). Its selected-import case expects `unsupported_feature` (`tests/mvs/test_mvs_qualification.py:3273-3278`).

The supplied focused CTest result was `mvs_import_mutation` passed 1/1 after this test-only change. I did not rerun tests.

## Narrative Findings (AI reviewer)

### Prior finding dispositions

#### WR-01: [WARNING] Local ZIP64 extra fields lose the unsupported-feature status — FIXED

**Evidence:** `extra_fields_valid()` remembers ZIP64 and continues validating field headers and declared lengths until the entire list is consumed (`tools/mvs/mvs_import.c:215-227`). The selected importer now propagates the local validator result separately from local-header consistency failures (`tools/mvs/mvs_import.c:490-496`). The local-only regression makes the central field opaque and asserts `unsupported_feature` (`tests/mvs/test_mvs_qualification.py:250-265, 3274-3275`).

#### WR-02: [WARNING] Current local-output path contract contradicts the runner — FIXED

**Evidence:** As established in the prior focused follow-up, the docs describe invocation-specific `phase05-<id>.json` output consistently (`docs/mvs-media.md:536-540, 1386-1415`), matching the runner's UUID-suffixed report path (`tools/mvs/qualify_local_boot.py:1366-1369, 2244-2250`).

#### WR-03: [WARNING] A malformed extra-field tail after ZIP64 is reported as unsupported — FIXED

**Evidence:** The shared validator returns malformed for an incomplete trailing field header, even after encountering ZIP64, and returns unsupported only after validating the complete list (`tools/mvs/mvs_import.c:218-227`). The selected-import case appends a one-byte tail after ZIP64 and expects `malformed` (`tests/mvs/test_mvs_qualification.py:147-152, 3266-3278`).

#### WR-04: [WARNING] Central-only ZIP64 lacks an isolated regression — FIXED

**Evidence:** The new mutation changes only the local ZIP64 field identifier, preserving the recognized central ZIP64 field. The case list now separately checks both-header ZIP64, local-only ZIP64, central-only ZIP64, and the malformed-tail archive (`tests/mvs/test_mvs_qualification.py:269-287, 3273-3278`).

---

_Reviewed: 2026-10-20T22:21:22Z_
_Reviewer: the agent (gsd-code-reviewer)_
_Depth: standard_
