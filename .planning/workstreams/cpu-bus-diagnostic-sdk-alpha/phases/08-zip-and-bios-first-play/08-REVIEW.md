---
phase: 08-zip-and-bios-first-play
reviewed: 2026-10-31T03:01:54Z
depth: standard
files_reviewed: 47
files_reviewed_list:
  - .github/workflows/release.yml
  - CMakeLists.txt
  - README.md
  - cmake/GlueyneoBuildIdentity.cmake
  - cmake/glueyneo_build_identity.h.in
  - docs/first-play.md
  - docs/frontend-continuation.md
  - docs/mvs-media.md
  - docs/native-save.md
  - docs/ownership-and-errors.md
  - docs/releasing.md
  - docs/rights-inventory.md
  - src/host/mvs_archive.c
  - src/host/mvs_archive.h
  - src/libretro/glueyneo_libretro.info
  - src/libretro/libretro_core.c
  - tests/consumers/check_package.py
  - tests/consumers/test_check_package.py
  - tests/consumers/test_delivery_contract.py
  - tests/consumers/test_release_consumer.py
  - tests/fixture/rights-manifest.json
  - tests/libretro/callback_harness.c
  - tests/libretro/retroarch_smoke.py
  - tests/libretro/state_safety.c
  - tests/libretro/test_frontend_registration.py
  - tests/libretro/test_frontend_replay.py
  - tests/libretro/test_retroarch_smoke.py
  - tests/mvs/fuzz_import.c
  - tests/mvs/test_mvs.c
  - tests/mvs/test_mvs_qualification.py
  - tests/sdk/test_matrix_evidence.py
  - tests/workflow/test_build_identity.py
  - tests/workflow/test_ci_policy.py
  - tests/workflow/test_phase08_completion.py
  - tests/workflow/test_public_content.py
  - tests/workflow/test_release_identity.py
  - tests/workflow/test_release_recovery.py
  - tools/mvs/frontend_replay.py
  - tools/mvs/mvs_import.c
  - tools/mvs/qualify_local_boot.py
  - tools/public_content.py
  - tools/release_manifest.py
  - tools/release_state.py
  - tools/sdk_evidence.py
  - tools/verify_playable.py
  - tools/verify_sdk.py
  - tools/workflow/phase08_completion.py
findings:
  critical: 1
  warning: 4
  info: 0
  total: 5
status: issues_found
---

# Phase 08: Code Review Report

**Reviewed:** 2026-10-31T03:01:54Z  
**Depth:** standard  
**Files Reviewed:** 47  
**Status:** issues_found

## Summary

Reviewed all 47 files in the explicit Phase 08 execution diff, focusing on changed hunks and the parser, frontend-load, qualification, build-identity, and delivery-verification call chains. Found one blocker and four warnings. The parser and current security repairs did not yield another independently supported defect in this review.

Actual private ZIP/BIOS gameplay, visible notification presentation, retry/sentinel behavior, and actual memory high-water remain unverified under GUIHOLD. Existing recorded gate summaries are historical to their recorded source; this review did not rerun tests or treat them as current evidence. Phase acceptance and publication therefore remain pending.

## Narrative Findings (AI reviewer)

## Critical Issues

### CR-01: Failed shipping proof can leave DEL-07 marked Complete

**BLOCKER**

**File:** tools/workflow/phase08_completion.py:440-472

**Issue:** When shipping verification fails, reconcile prepares DEL-07=Pending, but it validates the existing summary before writing any changes. A malformed summary raises at line 466, so the requirements file is left unchanged; with the default mode, a missing summary can also fail during the initial path check before verification. A rejected or missing delivery receipt can therefore leave the canonical requirement marked Complete. Shipping does not update summary fields, so an unrelated summary parse failure must not suppress this safety demotion.

**Fix:** For a failed shipping proof, atomically persist the DEL-07 demotion to the already-validated requirements path under the lock, independently of summary contents, then return the original shipping error. Retain safe-path checks and do not modify the summary.

## Warnings

### WR-01: An unused adjacent BIOS path can prevent use of a valid system BIOS

**WARNING**

**File:** src/libretro/libretro_core.c:1135-1143

**Issue:** After the selected ZIP and system BIOS candidate are available, the loader constructs the content-parent BIOS candidate before it reads either candidate. If the selected game path is valid within GN_FRONTEND_PATH_MAX but appending neogeo.zip to its parent exceeds that bound, this branch rejects the load immediately—even when the higher-priority system candidate is valid and readable. The existing positive control confirms the ordinary system-candidate path succeeds (tests/libretro/callback_harness.c:1298-1312); no invalid-present-system behavior needs to change.

**Fix:** Read a valid system candidate first. Construct and validate the content-parent candidate only if the system candidate is absent or unavailable and fallback is needed; report the path error if that required fallback cannot be represented.

### WR-02: The ZIP qualifier cannot record a passing notification observation

**WARNING**

**File:** tools/mvs/qualify_local_boot.py:6532-6542

**Issue:** Every ZIP qualification run sets notification_outcome to unknown, while _phase08_zip_acceptance_complete requires it to equal pass. There is no supported qualifier input or observation path that can provide a pass value, so this route can never emit a complete acceptance report even after all other predicates and memory evidence pass. The unknown value correctly avoids claiming unverified GUI behavior, but it also leaves no way to record a future verified observation.

**Fix:** Connect completion to a notification observation bound to the same frontend/input/configuration evidence, using an actual capture or an explicit witnessed result. Keep absent or unverified observations incomplete; do not infer pass from callback tests or allow an unbound free-form value.

### WR-03: New source changes lack current rights and provenance closure

**WARNING**

**File:** tests/fixture/rights-manifest.json:561-617

**Issue:** The current source inventory has no affirmative rows for the new cmake/GlueyneoBuildIdentity.cmake implementation or tests/workflow/test_build_identity.py controls. Its records for subsequently changed Phase 06 and security-repair files also retain earlier byte digests/source bindings. The rights contract requires current digests and immutable source ancestry (docs/rights-inventory.md:3-7, 28-35), so the public-source gate cannot establish complete current-source rights/provenance coverage for this revision.

**Fix:** Add affirmative original-MIT records for the new files, refresh the changed-file byte digests and source bindings to the current reviewed revision, then rerun the existing source/provenance gate.

### WR-04: New build-identity and completion regressions are outside recurring test execution

**WARNING**

**File:** tools/verify_sdk.py:3223-3277

**Issue:** The newly added tests/workflow/test_build_identity.py and tests/workflow/test_phase08_completion.py controls are included in source/provenance inventories but are not run by suite_frontend, which the recurring frontend CI lane invokes. The release-recovery suite only discovers test_release_*.py, so it also excludes test_phase08_completion.py. The new incremental Git/build identity and failed-proof demotion guarantees can regress without failing the existing recurring lane.

**Fix:** Invoke both test files once in an existing recurring suite (the frontend lane is the relevant current lane), require positive test/assertion counts, and keep the controls within its current job rather than adding a duplicate job.

---

_Reviewed: 2026-10-31T03:01:54Z_  
_Reviewer: the agent (gsd-code-reviewer)_  
_Depth: standard_

