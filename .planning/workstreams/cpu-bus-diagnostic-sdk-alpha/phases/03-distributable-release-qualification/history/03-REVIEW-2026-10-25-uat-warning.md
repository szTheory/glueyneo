---
phase: 03-distributable-release-qualification
reviewed: 2026-10-25T19:35:33Z
depth: standard
files_reviewed: 5
files_reviewed_list:
  - docs/testing.md
  - tests/consumers/test_release_consumer.py
  - tests/workflow/test_ci_policy.py
  - tests/workflow/test_public_content.py
  - tools/verify_sdk.py
findings:
  critical: 0
  warning: 1
  info: 0
  total: 1
status: issues_found
---

# Phase 03: Code Review Report

**Reviewed:** 2026-10-25T19:35:33Z
**Depth:** standard
**Files Reviewed:** 5
**Status:** issues_found

## Summary

Reviewed the uncommitted repair diff against base `636f9c3893bab895b997f4a2817e4d237848d41d` in the five files listed above. The scanner-control gate runs before the production content scan and checks for a positive unittest denominator. One warning remains: the release fixture copier checks only whether the final path component is a symlink, so a symlinked ancestor can redirect the bytes copied into the fixture.

The published unsigned v0.2.1 source remains bound to `fdc241e0f554d61c7a270cad141fd51c2aa2b334`; this review does not requalify that release or claim the newer working tree is releasable. The accepted CR-01 disposition from the prior whole-release review is preserved at [the prior review](history/03-REVIEW-2026-10-25-before-uat.md) and is not reopened.

## Scope, Evidence, and Limits

**Scope:** The five-file uncommitted diff only; no historical phase changes or unchanged release findings were re-reviewed.

**Evidence supplied for this repair:** release-consumer 12/12 (33.59 s), public-content controls 21/21, both CI-policy groups, release recovery 49/49, exports 12/12, App scope 6/6, native SDK 8/8, and `actionlint` passed. These results were supplied with the review task and were not rerun here. The wrapper smoke in an isolated all-tracked local tree ran the controls and then correctly refused the two unchanged private-history findings in `experiments/actor_anchor/human_landmark_task.py` and `tests/libretro/retroarch_smoke.py`; those paths are outside the released-source qualification, and scanner limits were not weakened. Initial failures and the cancelled oversized fixture attempt remain retained.

**Limit:** This is a code review, not a new release qualification. The smoke failure above means the broader local all-history scan is not reported as passing.

## Narrative Findings (AI reviewer)

### Warnings

#### WR-01: Ancestor symlinks can redirect fixture reads outside the checkout

**Severity:** WARNING
**File:** `tests/consumers/test_release_consumer.py:42-46`
**Issue:** `original.is_symlink()` checks only the final component. If a tracked directory such as `src` is replaced in the working tree by a symlink, `source / relative` can resolve through that ancestor to an external regular file. The leaf check passes and `shutil.copy2` copies those external bytes into the temporary release source tree. This can make the consumer test build bytes that are not in the tracked distributable source and contradicts the documented exclusion of local qualification data.
**Fix:** Reject symlinks in every component from `source` through `original` before copying, and add a regression where a tracked directory is replaced by a symlink to a directory containing a matching file. Keep copying current working-tree bytes for regular tracked paths.

---

_Reviewed: 2026-10-25T19:35:33Z_
_Reviewer: the agent (gsd-code-reviewer)_
_Depth: standard_

