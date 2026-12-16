---
phase: 07-usable-source-bound-sdk-delivery
plan: 07-08
reviewed: 2026-10-29T20:40:38Z
reviewed_commit: da01667821e9249a19abb586b7264e0d6faa4f8f
base_commit: f3806e7b907908fcaf82382a959c72030d110ffc
depth: deep
files_reviewed: 3
files_reviewed_list:
  - tests/consumers/test_release_consumer.py
  - tools/release_manifest.py
  - tests/consumers/test_delivery_contract.py
findings:
  critical: 0
  warning: 0
  info: 0
  total: 0
status: clean
---

# Phase 07 Plan 07-08: CMake compiler identity fix review

**Reviewed:** 2026-10-29T20:40:38Z, during recovery after the fix candidate was created.
**Reviewed commit:** `da01667821e9249a19abb586b7264e0d6faa4f8f`
**Parent:** `f3806e7b907908fcaf82382a959c72030d110ffc`
**Scope:** The one-file diff, its generated compiler identity helper, and the receipt consumer contract.
**Status:** Clean, no findings.

## Summary

The fix addresses the CMake identity mismatch by keeping the generator read from `CMakeCache.txt` while sourcing compiler ID and version from CMake's generated `CMakeCCompiler.cmake`, where those values are available for the affected generator. The result is used for the offline source build and each relocated static/shared consumer build.

## Narrative Findings (AI reviewer)

No findings in the scoped change.

### Verified behavior

- `_consumer_cache_values` reads only `CMAKE_GENERATOR` from the cache and delegates compiler identity to `release_manifest.generated_compiler_identity(cache.parent)`. It therefore does not depend on cache keys that the failing CMake generator omits.
- `verify_downloaded_release` calls the helper after the offline source build and inside both static and shared consumer iterations, then records compiler ID/version for those builds. The receipt validator requires source compiler identity and both static/shared compiler rows.
- The generated-identity helper rejects absent, incomplete, or conflicting compiler metadata with `ReleaseError`; the new regression cases cover a cache containing only the generator and a generated file missing a required identity field. The failure propagates as a nonzero verification result.
- The test uses a generic `/usr/bin/clang` fixture path. The producer result exposes compiler ID/version, not that path, so the fix adds no personal path, account data, or secret to public evidence.

## Review method and limits

Confirmed the exact HEAD and parent, inspected the complete diff and relevant helper/consumer validation code at that commit, and checked the candidate worktree was clean. This review did not run tests, builds, CI, or release workflows, and makes no claim about pre-merge CI results.

---

_Reviewer: gsd-code-reviewer (read-only recovery follow-up)_
