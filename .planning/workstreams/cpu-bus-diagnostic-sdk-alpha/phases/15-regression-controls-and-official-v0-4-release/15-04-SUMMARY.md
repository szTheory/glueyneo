---
phase: 15-regression-controls-and-official-v0-4-release
plan: 04
subsystem: release-controls
tags: [ci, protected-merge, code-review, aggregate, public-content, release-no-op, release-please]

requires:
  - phase: 15-01
    provides: frozen control HEAD and the official-release boundary
  - phase: 15-02
    provides: LB2 route/audio and continuation controls
  - phase: 15-03
    provides: LB2 policies, isolation and sanitizer controls
provides:
  - a protected normal merge of the tested milestone tree to main
  - a green required ci-policy aggregate bound to the tested head
  - an independent GSD code review and merge-readiness receipt bound to the tested head
  - a verified milestone-merge release no-op (should_build=false, release-policy pass)
  - an open Release Please 0.4.0 release PR with a 0.4.0 manifest
affects: [15-05]

actuals:
  tokens: 0
  tasks: 3
  commits: 11
  plan_head_before: b13a4bd4cfbdbecc103d7424b51002e976e7499c
  plan_head_after: 93935191cb9bc7d98098bad630f7935811f7bd43
  merge_commit: 9679fa52f14d6d03216d7e24d58b1ef2a3670873

tech-stack:
  added: []
  patterns:
    - Bind the matrix-log scan to the producer receipt's exact delta base
    - Fetch full history only in the aggregate job that proves delta ancestry
    - Gate POSIX-only calls on a single platform constant
    - Rebind manifest, inventory and history allowlist in cascade order

key-files:
  created:
    - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/15-regression-controls-and-official-v0-4-release/15-REVIEW.md
    - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/15-regression-controls-and-official-v0-4-release/15-REVIEW-DISPOSITION.md
  modified:
    - .github/workflows/ci.yml
    - tools/workflow/ci_policy.py
    - tools/mvs/qualify_local_lb2.py
    - tools/verify_sdk.py
    - tests/workflow/test_ci_policy.py
    - CMakeLists.txt
    - docs/testing.md
    - docs/native-save.md
    - tests/fixture/rights-manifest.json
    - docs/rights-inventory.md
    - docs/history-allowlist.json

key-decisions:
  - "The independent review found two blocking ci-policy defects that the matrix could not reveal: the depth-1 checkout omitted the PR base, and the matrix-log scan check still required the retired selected-revision mode. Both were fixed and covered by tests before merging."
  - "The Windows os.fchmod finding was real only for Python <=3.12; the hosted 3.13 lane passed. Both calls are now gated on POSIX_PERMISSION_BITS."
  - "CR-04 (delta blob bodies and commit-message bodies excluded from the PR-time scan) is the user-approved bounded scope; the release-time reachable-blob scan is the compensating control and the residual risk is recorded in the PR body."
  - "The sanitizer corpus bound was raised to 900 s (wrapper 960 s) after a 600.12 s hosted timeout, with the corpus and assertions unchanged."
  - "The repository allows only squash merges and requires linear history, so the plan's normal merge needed a temporary, user-approved settings change. Merge commits were enabled and linear history disabled only for the merge; both settings and the strict ci-policy/enforce-admins protection were restored immediately after."
  - "The post-merge planning artifacts are held for a single follow-up planning commit rather than a separate full-matrix PR."

patterns-established:
  - "Aggregate binding: the matrix-log scan must name the same history base as the delivered-source producer receipt, and the aggregate rejects any other base."
  - "Portability gate: every POSIX-only permission call is behind POSIX_PERMISSION_BITS rather than relying on the interpreter version."
  - "Merge-policy transparency: a temporary repository-settings change is recorded with before/after values and restored in the same step."

status: complete
---

# Phase 15 Plan 04: Protected merge and milestone-merge release no-op

## What happened

The milestone branch was carried through the protected PR to main at a tested
head, after the full hosted matrix and the required aggregate were green, an
independent GSD code review was resolved, and a merge-readiness receipt bound
both to that head. The milestone-merge release run was a verified no-op, and
Release Please opened the 0.4.0 release PR.

## CI lineage

- Run `49903987977` at `b13a4bd4`: classify, public-content, linux-gcc,
  linux-clang, linux-clang-sanitizer, linux-clang-fuzz, macOS and windows-msvc
  passed; `ci-policy` failed. Its own log showed the matrix-log scan step
  exiting 2 on the missing PR base and the aggregate rejecting
  `matrix_logs_verified=false`.
- Run `49913811352` at `a5337c0c`: Windows passed and the sanitizer lane hit the
  600 s `mvs_import_fuzz_corpus` bound at 600.12 s; the run was cancelled as
  superseded.
- Run `49919858646` at `93935191`: every lane and `ci-policy` passed. The
  `ci-aggregate.json` artifact reported `outcome: pass`, `lane_count: 7`,
  `assertion_count: 1,163,835`, `source_revision: 93935191...`, and the
  public-content receipt reported `assertion_count: 1765` with
  `matrix_logs_verified: true`.

## Independent review

`15-REVIEW.md` and `15-REVIEW-DISPOSITION.md` record 4 Critical, 7 Warning and
8 Info findings at the reviewed head. The three code Criticals are resolved:

- CR-01: `ci-policy` now checks out full history so the delta base exists.
- CR-02: the matrix-log scan is bound to the producer receipt's exact
  `history_base`, with a stale-base negative test.
- CR-03: both `os.fchmod` calls are gated on POSIX permission bits.

CR-04 and the warnings are dispositioned with evidence. The final review
outcome at `93935191` is pass-with-findings, with no open finding.

## Merge

- Tested head: `93935191cb9bc7d98098bad630f7935811f7bd43`.
- Merge commit: `9679fa52f14d6d03216d7e24d58b1ef2a3670873`.
- The tested head is an ancestor of the merge commit and the two trees are
  identical.
- The merge was a normal merge commit through the protected PR; no squash,
  rebase, admin override or check bypass was used.
- Repository settings were temporarily adjusted with explicit approval because
  the repository allows only squash merges and requires linear history. After
  the merge, `allow_merge_commit` returned to false, `required_linear_history`
  to true, and strict `ci-policy` with enforce-admins was preserved.

## Milestone-merge release run

Run `49931349105` at `9679fa52`:

- `release-control` passed and resolved the manifest to version `0.2.3`, tag
  `v0.2.3`, `should_build=false`.
- `build-release`, `verify-downloaded-release`, `stage-release`,
  `publish-release` and `verify-published-release` were skipped.
- `release-policy` reported `outcome: pass`, `issues: []`,
  `should_build: false`, `source_commit: null`.

## Release PR

Release Please opened PR #20, `chore(main): release 0.4.0`, with head
`.release-please-manifest.json` exactly `{".": "0.4.0"}`. It is not merged by
this plan.

## Deferred

The CI-efficiency observations and deferred optimizations are recorded in the
workstream `STATE.md` ("Deferred CI optimization — 2026-12-16"). The
post-merge planning artifacts (this summary, the review and disposition, and
the STATE update) are held for a single follow-up planning commit.
