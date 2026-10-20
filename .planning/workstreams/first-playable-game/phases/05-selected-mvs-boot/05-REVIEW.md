---
phase: 05-selected-mvs-boot
reviewed: 2026-10-20T22:15:19Z
depth: standard
files_reviewed: 29
files_reviewed_list:
  - docs/mvs-media.md
  - docs/ownership-and-errors.md
  - docs/rights-inventory.md
  - experiments/owned_cpu/SUBSET.md
  - experiments/owned_cpu/cpu.c
  - experiments/owned_cpu/source-manifest.json
  - experiments/owned_cpu/state-inventory.json
  - include/glueyneo/glueyneo.h
  - src/instance.c
  - src/libretro/libretro_core.c
  - src/mvs/mvs_bus.c
  - src/sdk_private.h
  - tests/consumers/check_package.py
  - tests/consumers/test_exports.py
  - tests/libretro/retroarch_smoke.py
  - tests/libretro/test_retroarch_smoke.py
  - tests/mvs/qualification_failure_driver.c
  - tests/mvs/test_mvs.c
  - tests/mvs/test_mvs_qualification.py
  - tests/owned_cpu/ORACLE.md
  - tests/owned_cpu/test_acceptance.py
  - tests/owned_cpu/test_semantics.c
  - tests/owned_cpu/test_timing.c
  - tests/tools/check_runtime_host.py
  - tests/tools/test_check_runtime_host.py
  - tools/mvs/mvs_import.c
  - tools/mvs/mvs_qualify.c
  - tools/mvs/qualify_local_boot.py
  - tools/owned_cpu/acceptance.py
findings:
  critical: 0
  warning: 2
  info: 0
  total: 2
status: issues_found
---

# Phase 05: Code Review Report

**Reviewed:** 2026-10-20T22:15:19Z
**Depth:** standard
**Files Reviewed:** 29
**Status:** issues_found

## Summary

Reviewed the current implementation across the 29 scoped paths, with the earlier partial phase review and the focused capture-repair review used only as prior review context. The current code has one import-error classification mismatch and one stale documentation contract. No implementation files were changed; no tests were run.

## Narrative Findings (AI reviewer)

### Warnings

#### WR-01: [WARNING] Local ZIP64 extra fields lose the unsupported-feature status

**File:** `tools/mvs/mvs_import.c:494`
**Issue:** `extra_fields_valid()` returns `IMPORT_UNSUPPORTED` for ZIP64 fields, and the central-header path preserves that status at lines 470–471. The local-header compound condition instead maps every non-`IMPORT_OK` result to `IMPORT_MALFORMED`. A selected archive with a ZIP64 extra field only in its local header therefore exits as `malformed` (1), although the documented import contract classifies ZIP64 as `unsupported_feature` (2). This makes the stable exit-code contract depend on which header contains the unsupported field.
**Fix:** Store the local validator result separately and propagate it before checking the remaining local-header consistency conditions; keep malformed extra-field structure mapped to `IMPORT_MALFORMED`.

#### WR-02: [WARNING] Current local-output path contract contradicts the runner

**File:** `docs/mvs-media.md:536-539`
**Issue:** This section says the command writes only `local/qualification/phase05.json`, while `qualify_local_boot.py` generates an invocation-specific report name in `invocation_report_path()` and uses it at launch (`tools/mvs/qualify_local_boot.py:1366-1369, 2250`). The same document correctly describes `phase05-<id>.json` at lines 1409–1412. The conflicting paths leave the documented output contract ambiguous and can send users looking for a file the runner does not create.
**Fix:** Update this earlier contract to use the invocation-specific `phase05-<id>.json` name and align its output description with the later private-report section.

---

_Reviewed: 2026-10-20T22:15:19Z_
_Reviewer: the agent (gsd-code-reviewer)_
_Depth: standard_
