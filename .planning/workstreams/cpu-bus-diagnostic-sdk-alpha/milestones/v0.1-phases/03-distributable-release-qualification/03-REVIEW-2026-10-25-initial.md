---
phase: 03-distributable-release-qualification
reviewed: 2026-10-25T18:56:28Z
depth: standard
files_reviewed: 28
files_reviewed_list:
  - .github/workflows/ci.yml
  - .github/workflows/release.yml
  - README.md
  - CMakeLists.txt
  - .release-please-manifest.json
  - release-please-config.json
  - docs/releasing.md
  - docs/testing.md
  - docs/rights-inventory.md
  - tools/release_manifest.py
  - tools/release_state.py
  - tools/public_content.py
  - tools/sdk_evidence.py
  - tools/verify_sdk.py
  - tools/workflow/ci_policy.py
  - tools/workflow/app_scope.py
  - tools/workflow/release_identity.py
  - tools/workflow/release_build_reuse.py
  - tests/workflow/test_release_recovery.py
  - tests/workflow/test_release_identity.py
  - tests/workflow/test_release_build_reuse.py
  - tests/workflow/test_app_scope.py
  - tests/workflow/test_ci_policy.py
  - tests/workflow/test_public_content.py
  - tests/consumers/test_release_consumer.py
  - tests/consumers/test_exports.py
  - tests/consumers/check_package.py
  - tests/sdk/test_matrix_evidence.py
reviewed_source_revision: fdc241e0f554d61c7a270cad141fd51c2aa2b334
reviewed_docs_revision: d4450a8a65bfe46ec57e017d198ba0c0f71a5c17
docs_parent_revision: fdc241e0f554d61c7a270cad141fd51c2aa2b334
findings:
  critical: 1
  warning: 0
  info: 0
  total: 1
status: issues_found
---

# Phase 03: Code Review Report

**Reviewed:** 2026-10-25T18:56:28Z  
**Depth:** standard  
**Files Reviewed:** 28  
**Status:** issues_found

## Summary

Reviewed the exact public SDK source tree at `fdc241e0f554d61c7a270cad141fd51c2aa2b334` and the public documentation candidate at `d4450a8a65bfe46ec57e017d198ba0c0f71a5c17`, whose parent is the SDK source SHA. The docs commit changes only `README.md`, `docs/releasing.md`, and `docs/testing.md`. One release privacy-gate bypass remains open. No tests or phase verifier were run; the hosted receipts below are recorded evidence, not fresh execution by this review.

The supplied Phase 03 evidence reconciles on its stated scope: main CI run `40222108429` and release run `40222108594` bind to `fdc241e`; the published compiler profiles are GNU 13.3.0, AppleClang 17.0.0.17000013, and MSVC 19.51.36260.0, while CI separately exercises Clang and GCC on Linux. The matrix-command measurements exclude workflow overhead. Recovery run `40220803583` records three passing attempts without claiming a network interruption, and no-op run `40222563029` passed. All nine failed/preflight outcomes remain in the delivery receipt. PROJECT-D-50 authorizes the exact-SHA review path without a second account; the first live fork approval/execution remains unverified. Current STATE still leaves Phase 03 executing pending final hooks and its whole-phase goal verifier.

The security register has 15 planned entries (T-03-01 through T-03-14 plus T-03-SC), all marked closed at the configured ASVS L1 review depth. The register itself disclaims ASVS compliance. The first-time fork event remains deferred and unverified; token scope and post-job revocation were observed, while installation-wide grant and actual one-hour expiry were not. The UNC-path finding below means the zero-open register is not sufficient evidence that its public-content scanner mitigation covers every Windows workspace layout.

## Narrative Findings (AI reviewer)

### Critical Issues

#### CR-01: UNC Windows profile paths evade the release privacy checks

**Severity:** BLOCKER  
**File:** `tools/public_content.py:68-70`; related guard `tools/release_manifest.py:293-297`; current regression scope `tests/workflow/test_public_content.py:168-173`

**Issue:** The Windows personal-path detector recognizes drive-root paths under `Users` and `Documents and Settings`, but has no UNC-path rule. The packaging guard has the same drive-letter-only restriction. The current regression covers drive-letter paths with slash and backslash separators, not UNC roots. For example, a workspace at `\\fileserver\Users\alice\Temp` resolves to a UNC path (`//fileserver/Users/alice/Temp`), so it is not rejected by `workspace_parent`; if MSVC metadata embeds that build path in an archive, `scan_bytes` does not match it either. Prior Windows release attempts demonstrate that compiler output can retain workspace paths. The candidate docs at `d4450a8` say the archive scanner covers custom or network profile layouts (`docs/releasing.md:117-118`), but this UNC form bypasses both checks. This identifies a scanner/control gap; it does not establish that the published v0.2.1 artifacts contain such a path.

**Fix:** Add a bounded UNC Windows profile-path detector and a regression that scans a synthetic archive member containing a UNC user-profile path. Also reject known UNC profile roots in `workspace_parent` before compiling, or narrow the documentation until the scanner covers them. Keep the neutral-workspace and full-archive scan gates in place.

---

_Reviewed: 2026-10-25T18:56:28Z_  
_Reviewer: the agent (gsd-code-reviewer)_  
_Depth: standard_
