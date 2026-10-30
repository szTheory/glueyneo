---
phase: 06-retroarch-continuation-and-save-policies
reviewed: 2026-10-30T15:08:37Z
depth: standard
files_reviewed: 21
reviewed_commit: 55b1983ae4bf06aaf24ede7ccd1a34cfb7d93a7c
diff_base: 08c210924f757e35df2c7e77efe90660da1b231c
files_reviewed_list:
  - .github/workflows/ci.yml
  - CMakeLists.txt
  - docs/first-playable-build.md
  - docs/frontend-continuation.md
  - docs/native-save.md
  - docs/native-state.md
  - docs/testing.md
  - src/instance.c
  - src/libretro/libretro_core.c
  - src/sdk_private.h
  - tests/fixture/rights-manifest.json
  - tests/libretro/callback_harness.c
  - tests/libretro/frontend_observer_test.py
  - tests/libretro/retroarch_smoke.py
  - tests/libretro/state_safety.c
  - tests/libretro/test_frontend_registration.py
  - tests/libretro/test_frontend_replay.py
  - tests/libretro/test_retroarch_smoke.py
  - tests/sdk/state_process.c
  - tools/mvs/frontend_replay.py
  - tools/verify_sdk.py
findings:
  critical: 1
  warning: 1
  info: 0
  total: 2
status: issues_found
---

# Phase 06: Code Review Report

**Reviewed:** 2026-10-30T15:08:37Z
**Depth:** standard  
**Files Reviewed:** 21  
**Status:** issues_found

## Summary

Reviewed the 21 scoped files at commit `55b1983ae4bf06aaf24ede7ccd1a34cfb7d93a7c`. The three findings in the prior report remain repaired: child processes are launched without a shell, both private frontend command docs include their opt-in build prerequisites, and the frontend source inventory includes the implementation and witness sources. This pass found a private-scene metadata disclosure gap and provenance mutation checks that reject before reaching their intended guards. The phase record reports the focused frontend suite passing 9/9 CTests; this review did not rerun broad suites.

## Narrative Findings (AI reviewer)

### Critical Issues

#### CR-02: Private-scene provenance accepts unrecognized identifiers

**Classification:** BLOCKER  
**File:** `tools/verify_sdk.py:1267-1273`

**Issue:** The private-scene check requires the expected status flags, then relies on `_frontend_private_manifest_safe` to reject a small set of path patterns and keys containing digest markers. It does not enforce an allowed field set or constrain the free-form `rights_basis` value. A new field such as `scene_identifier` with private content metadata therefore passes this gate; a focused call to the helper with that extra field returned `True`. A manifest containing an unrecognized private-scene identifier can consequently pass the frontend provenance check once its tracked manifest pins are current.

**Fix:** Require the exact public metadata schema and validate each value, including a fixed public `rights_basis`. Reject unknown fields before scanning values. Add a mutation case for an unrecognized identifier and assert that it is rejected by this check.

```python
allowed_fields = {
    "status", "rights_basis", "content_bytes_committed",
    "state_captures_committed", "identity_hashes_published", "public_ci_inputs",
}
if set(private_scene) != allowed_fields:
    raise VerificationError("private-scene metadata schema changed")
```

### Warnings

#### WR-03: Provenance mutation cases stop at the outer HEAD pin

**Classification:** WARNING  
**File:** `tests/libretro/test_frontend_registration.py:297-343`

**Issue:** Each mutation is passed to `validate_frontend_phase_provenance(candidate, ROOT)`, but the first operation in that validator calls `fixture_source_identity_errors` with the mutated object. That helper compares the object against the checked-in HEAD manifest and returns immediately when they differ (`tools/verify_playable.py:2066-2068`). A focused omitted-source mutation was rejected with the generic message `fixture rights manifest differs from the checked head`, before the missing-source, privacy, ancestry, or history rules ran. The mutation loop therefore does not prove those individual guards reject their targeted mutations.

**Fix:** Separate the phase manifest schema/privacy checks from the live HEAD pin check and run the mutation cases against that pure validator. Keep a separate test for the current manifest's checked-HEAD identity, or construct a temporary checked fixture that matches each mutation. Assert the expected rule-specific rejection so an unrelated early failure cannot satisfy the control.

---

_Reviewed: 2026-10-30T15:08:37Z_
_Reviewer: the agent (gsd-code-reviewer)_  
_Depth: standard_
