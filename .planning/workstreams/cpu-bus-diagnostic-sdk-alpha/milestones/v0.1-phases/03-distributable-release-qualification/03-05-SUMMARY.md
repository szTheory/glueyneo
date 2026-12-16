---
phase: 03-distributable-release-qualification
plan: 05
subsystem: release-qualification
tags: [github-actions, branch-protection, release-app, sdk-delivery]
status: complete
completed: 2026-10-25
requires:
  - phase: 03-distributable-release-qualification
    provides: Complete source/SDK archive, content scanner, matrix, draft and consumer gates
provides:
  - Protected exact-SHA reviewed merges and observed repository-scoped App event authority
  - Live partial-draft recovery, stage and consumer-only native reruns without rebuilding
  - Published unsigned v0.2.1 SDK and anonymous hash-verified public downloads
  - Offline rebuild and relocated static/shared consumers on Linux, macOS and Windows
requirements-completed: [BUILD-04, DEL-01, DEL-02, DEL-03, DEL-04, DEL-05]
key-files:
  created: [tools/workflow/release_identity.py, tools/workflow/release_build_reuse.py, tools/workflow/app_scope.py, tests/workflow/test_release_identity.py, tests/workflow/test_release_build_reuse.py, tests/workflow/test_app_scope.py]
  modified: [.github/workflows/ci.yml, .github/workflows/release.yml, tools/release_manifest.py, tools/release_state.py, tools/workflow/ci_policy.py, tests/workflow/test_release_recovery.py, tests/workflow/test_ci_policy.py, tests/consumers/test_release_consumer.py, docs/releasing.md, docs/testing.md]
key-decisions:
  - PROJECT-D-50 permits independent exact-SHA GSD review with protected current-head checks; live fork execution remains deferred/unverified.
  - Trusted stage jobs download/hash draft bytes; read-only consumers receive verified artifacts and execute without App secrets.
  - Recovery reuses verified original build artifacts only after origin checks and byte-identical trusted manifest comparison.
  - Publish the repaired patch source with current workflow tree; retain the original v0.2.0 draft unchanged and unpublished.
coverage:
  - id: D1
    requirement: DEL-02
    description: Current-head checks and independent review precede protected expected-head merges.
    human_judgment: false
    verification:
      - kind: integration
        ref: 03-DELIVERY-RECEIPT.json protected repairs and final PR9
        status: pass
      - kind: unit
        ref: tests/workflow/test_ci_policy.py
        status: pass
  - id: D2
    requirement: BUILD-04
    description: Exercised compiler/SDK/OS identities are recorded at the released source.
    human_judgment: false
    verification:
      - kind: integration
        ref: 03-PUBLISHED-CI-AGGREGATE.json at fdc241e0f554d61c7a270cad141fd51c2aa2b334
        status: pass
  - id: D3
    requirement: DEL-01
    description: Always-started required CI aggregate has positive denominators and measured matrix cost.
    human_judgment: false
    verification:
      - kind: integration
        ref: https://github.com/szTheory/glueyneo/actions/runs/40222108429
        status: pass
  - id: D4
    requirement: DEL-03
    description: App draft/recovery/retry and final publication are observed with scoped authority and revocation.
    human_judgment: false
    verification:
      - kind: integration
        ref: 03-DELIVERY-RECEIPT.json held_retry_qualification and publication
        status: pass
  - id: D5
    requirement: DEL-04
    description: All five anonymous public downloads match the trusted workflow manifest; real consumers pass.
    human_judgment: false
    verification:
      - kind: integration
        ref: 03-PUBLISHED-DOWNLOADS.json and 03-PUBLISHED-LOCAL-CONSUMER.json
        status: pass
  - id: D6
    requirement: DEL-05
    description: Released tree/history/archives and retained notices pass bounded content/rights checks.
    human_judgment: false
    verification:
      - kind: integration
        ref: 03-PUBLISHED-CONTENT.json
        status: pass
---

# Phase 03 Plan 05: Qualified diagnostic SDK delivery

**Plan03-05 Tasks1 and2 are complete. The unsigned [v0.2.1 SDK](https://github.com/szTheory/glueyneo/releases/tag/v0.2.1) is published at exact source `fdc241e0f554d61c7a270cad141fd51c2aa2b334`. Phase completion awaits the execute workflow's final hooks and goal verifier.**

## Delivery evidence

- Final version PR9 head `fbce9f172d4ec8bd836086e427c22e376ed54857` passed independent review and CI40220831567, then merged through protection to `fdc241e0`. Release40222108594 built fresh SDKs, staged all5 assets, re-downloaded and checked their hashes, executed offline source rebuild plus relocated static/shared consumers on Linux x86_64, macOS arm64 and Windows x86_64, scanned public contents, revalidated the complete draft and published it. All required jobs and final release-policy passed.
- Main CI40222108429 at that same source passed7 evidence lanes:1,159,040 matrix assertions plus802 content-input checks =1,159,842 total checks; no issues. The downloaded aggregate ZIP and internal canonical digest were independently verified. Matrix cold-build maximum42.427865s, critical path72.156s, sum3.5422573 runner-minutes; these exclude other workflow job overhead and are not billing or gameplay performance claims.
- All5 public assets returned HTTP200 without authentication. The published manifest matches the separately retained trusted workflow manifest byte for byte; all4 archive sizes/digests match. Fresh local macOS offline rebuild and static/shared relocated diagnostic consumers passed from those public bytes.
- The exact public release tree, available selected history and all4 downloaded archives passed the bounded scanner:0 findings and77 rights-inventory rows. Detector-negative results do not prove absence of all secrets or establish rights beyond the explicit inventory. Immutable upstream copyright-contact dispositions remain narrow and unchanged.

## Recovery and repaired seams

The original `v0.2.0` source `be43c513...` remains a held, unpublished qualification fixture. An authorized maintainer seeded1/5 expected assets from scanned, digest-verified CI bytes; the App resumed only the4 missing uploads. This is real partial-state recovery, not a claimed mid-upload network failure. Run40220803583 then passed a full held qualification, a native completed-stage rerun, and a native consumer-only rerun using prior successful stage artifact outputs. All5 asset identities stayed unchanged; no SDK rebuild or publication occurred.

Hosted execution found and fixed draft-list visibility, compiler-identity parsing, Windows profile-based temporary paths, CLI snapshot wrapper handling, retry artifact naming, complete-draft empty upload loops, read-only draft visibility and implicit skipped-dependency conditions. Actual CLI/Bash/API and job-policy regressions were added. Strict privacy scanning and acceptance criteria were preserved. All9 failed/preflight outcomes remain in [the delivery receipt](03-DELIVERY-RECEIPT.json); the resolved Windows debug journal retains both failed generator-only attempts and the neutral-workspace repair.

## Governance, unknowns and scope

PROJECT-D-50 was explicitly approved on2026-10-25. Exact-head independent GSD review plus protected current-head checks satisfy this solo-maintainer release policy. No protection bypass or second-account approval was used. Native auto-merge was observed on PR5; subsequent clean PRs used protected expected-head squash merges after native auto-merge reported a clean-status response.

The first live fork event is deferred/unverified, with configured first-time approval and read-only/no-secret boundaries retained. Effective App tokens were observed scoped exactly to this repository and revoked after trusted jobs. One-hour lifetime is the API contract, not a measured expiry; the installation-wide grant was not inspected. These are narrow disclosed limitations, not new human UAT tasks. No Workflows:write grant was added; the repaired patch target carries the current workflow tree.

Only the isolated public diagnostic source and reviewed public branches were released. The newer local gameplay/audio implementation and private refs were not published or qualified by this SDK. Broad hardware/game/BIOS/platform/performance and persistence claims remain outside this release.

## Task commits and historical evidence

Original Task1 policy commit `c43e402d444b8b25b2eef3fed515145c3f0ae545` remains valid. Task2's protected public PRs5–13, exact reviewed heads, merges, CI and release runs are enumerated in [03-DELIVERY-RECEIPT.json](03-DELIVERY-RECEIPT.json); the final version merge is `fdc241e0`. Root backports end at `8d702c2c` before evidence closeout. Prior halted summaries and pending staffing statements are retained in [dated history](03-05-HISTORY-2026-10-25.md), superseded by PROJECT-D-50 and these observed results.

No required human verification remains for this plan. Continue only the final hooks and goal verification within the authorized execute step; pause before the next named workflow.
