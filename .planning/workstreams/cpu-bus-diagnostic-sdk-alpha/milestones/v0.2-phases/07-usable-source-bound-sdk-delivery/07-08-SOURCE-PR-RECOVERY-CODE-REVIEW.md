---
phase: 07-usable-source-bound-sdk-delivery
plan: 07-08
reviewed: 2026-10-29T20:23:51Z
reviewed_commit: 69755898ecd5557a3cc7bc712c6fca02e4a5ee4e
base_commit: 691b3cada9041e6e24006a4089916717c995a1df
depth: deep
files_reviewed: 8
files_reviewed_list:
  - .github/workflows/release.yml
  - tools/workflow/release_identity.py
  - tests/consumers/test_delivery_contract.py
  - tests/consumers/test_release_consumer.py
  - tools/release_state.py
  - tools/release_manifest.py
  - .release-please-manifest.json
  - CHANGELOG.md
findings:
  critical: 0
  warning: 0
  info: 0
  total: 0
status: clean
---

# Phase 07 Plan 07-08: Source-bound delivery code review

**Reviewed:** 2026-10-29T20:23:51Z, during recovery after both PRs were merged. This is a fresh review record, not a pre-merge review or approval.
**Depth:** Deep review of the Phase 07-08 release, packaging, receipt, and source-identity path.
**Files reviewed:** 8
**Status:** Clean, no findings.

## Commit and tree identity

The final Release Please PR is #16, based on `691b3cada9041e6e24006a4089916717c995a1df`, with head `69755898ecd5557a3cc7bc712c6fca02e4a5ee4e`. Its exact one-commit delta changes only `.release-please-manifest.json` from `0.2.1` to `0.2.2` and adds the generated `0.2.2` changelog entry. Its merge commit is `f3806e7b907908fcaf82382a959c72030d110ffc`; both the PR head and merge commit have tree `bfa825653a8356cbc62628d5b7a1ac67c053a952`. PR #16 is the version-authority metadata delta, not the source-code PR.

The underlying source-code PR is #15: its actual base is `b6319a251c535e24d214745396ca7e8e1fb92177`, its candidate head is `2174d48042a9484de7f10e5d24b353ab12871b17`, and the squash merge is `691b3cada9041e6e24006a4089916717c995a1df`. The candidate and squash merge have the same tree, `9b1150bb83ed688a43b4fa33adb5575745cd1e77`. Comparing PR #15 against `691b` would be empty; `b6319a..2174d` is the actual source-PR delta. That PR delta contains 173 files and 215 commits. The interrupted executor reported that the exact `2174` candidate had received a clean source review, but the original reviewer output was not recoverable. This recovery review independently rechecked the delivery-critical path against that immutable tree and reviewed the final `697` metadata tree directly; it does not claim to repeat a line-by-line review of every Phase 04-06 runtime file.

## Summary

The reviewed delivery path has no confirmed correctness, security, or maintainability finding.

## Narrative Findings (AI reviewer)

No findings in the scoped delivery surface.

- Release execution is restricted to `main`; source selection is tied to the full workflow commit, root Release Please version and tag. Existing draft recovery rejects a mismatched source, and publication requires the selected source to equal the workflow commit.
- Build, stage, publish, and read-only consumer jobs keep separate permissions. The App-token creation requests the current repository explicitly; platform consumer jobs do not receive publishing secrets or write permission.
- The staged path checks complete archive identity and bytes before downloaded source is rebuilt offline. Each named platform result records exact static/shared consumers, named cases, toolchain identity, and the current producer job/run. The post-publication path repeats anonymous asset downloads and consumer checks; the release policy fails unless the required stages and platform results succeed.
- The receipt verifier binds PR head and merge tree, source-map rows, source archive bytes, manifests, uploaded producer artifacts, completed workflow jobs, required CI, and anonymous public asset bytes. Missing or duplicated platform/case rows, stale identities, mismatched bytes, and nonpositive scan/case counts are rejected.
- The `697` version bump leaves the reviewed workflow and consumer code unchanged; the final tree identity confirms the release source is the reviewed source tree plus the Release Please metadata delta.

## Non-finding disposition

The receipt reader uses Python's standard `json.loads`, which applies last-key-wins to duplicate object keys; `tools/release_state.py` has a stricter duplicate-key hook. The receipt validator applies all structural checks to the decoded object and then compares its selected values against live GitHub, workflow-artifact, manifest, and anonymous-download evidence. No way for duplicate keys to bypass those checks or alter the observed delivery was demonstrated in this contract, so this is recorded as optional parser hardening rather than a review finding. The receipt remains local content-only evidence; this review does not claim cryptographic authentication of the report's origin.

## Review method and limits

Reviewed the immutable PR #15 and PR #16 identities and source trees through read-only GitHub APIs and the exact local public-source checkout. No tests, builds, workflows, or Git mutations were run for this review. This recovery pass is scoped to the Phase 07-08 delivery path and does not claim to repeat a line-by-line review of unrelated Phase 04-06 runtime changes.

---

_Reviewed during recovery after PR #15 and PR #16 merged._
_Reviewer: gsd-code-reviewer (independent recovery review)_
