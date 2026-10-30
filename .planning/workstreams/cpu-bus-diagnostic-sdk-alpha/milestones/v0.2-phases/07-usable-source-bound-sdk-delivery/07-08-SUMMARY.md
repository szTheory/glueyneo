---
phase: 07-usable-source-bound-sdk-delivery
plan: "08"
subsystem: release-delivery
tags: [CMake, C17, SDK, GitHub-Actions, Release-Please, source-archive, consumer-verification]
requires:
  - phase: 04-native-playable-continuation
    provides: Bounded continuation APIs and exact behavioral consumers
  - phase: 05-durable-mvs-backup-ram
    provides: Durable MVS persistence APIs and installed host consumer
  - phase: 06-retroarch-continuation-and-save-policies
    provides: Explicit frontend boundary and save-policy limits
provides:
  - Published, source-bound Glueyneo SDK v0.2.3 with Linux x86_64, macOS arm64, and Windows x86_64 packages
  - Producer-derived receipt with staged and anonymous-published consumer evidence, public source mapping, and current live verification
  - Exact platform-job-name and runner binding in the private receipt verifier
affects: [delivery, release-verification, BUILD-05, DEL-06]
actuals:
  tokens: 217355 # chars/4 over committed plan changes plus the receipt, summary, and workstream metadata updates.
  tasks: 2
  commits: 246
commits: 246
plan_head_before: fcbd6e45659033565e128bd2eee40bfb9ed58b63
plan_head_after: 35275041241437baf4d4730903f5203f97ae61a1
tech-stack:
  added: []
  patterns:
    - Current-source Release Please version authority and protected staged/published delivery
    - Receipt evidence is copied from actual producer artifacts and checked against live GitHub APIs and anonymous bytes
    - Platform job identity is the exact workflow key, profile, and configured runner
key-files:
  created:
    - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/07-usable-source-bound-sdk-delivery/07-DELIVERY-RECEIPT.json
    - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/07-usable-source-bound-sdk-delivery/07-08-SUMMARY.md
  modified:
    - tests/consumers/test_delivery_contract.py
    - .github/workflows/release.yml
    - tools/workflow/release_identity.py
    - tests/consumers/test_release_consumer.py
    - docs/rights-inventory.md
    - tests/fixture/rights-manifest.json
    - .planning/PROJECT.md
    - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/STATE.md
    - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/ROADMAP.md
    - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/REQUIREMENTS.md
key-decisions:
  - "Release Please remains the sole package-version authority; v0.2.3 is bound to public main commit d030ad1125610fb80ed829bdb3157e589289b53b."
  - "Keep the post-publication receipt-verifier repair identified separately from the immutable source/artifact mapping; it does not require another package version."
  - "Record native host-file persistence as supported on the tested macOS runner and unsupported on Linux and Windows; portable native continuation and portable persistence consumers pass on all three profiles."
  - "Keep the archive correspondence count of 223 SOURCE_PATHS entries distinct from the 227-file broader public repository content scan."
patterns-established:
  - "For each staged/published profile, validate the exact GitHub matrix job name including the configured runner and require a unique live job."
  - "Keep verification-tool revision metadata separate from the public package source revision."
requirements-completed: [DEL-06]
coverage:
  - id: D1
    description: "An integrator can download and consume the current source-bound v0.2.3 package through the protected release route."
    requirement: DEL-06
    verification:
      - kind: integration
        ref: "Release workflow 40959180494: staged and anonymous-published Linux/macOS/Windows consumer artifacts"
        status: pass
      - kind: integration
        ref: "tests/consumers/test_delivery_contract.py --mode verify --receipt .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/07-usable-source-bound-sdk-delivery/07-DELIVERY-RECEIPT.json"
        status: pass
    human_judgment: false
  - id: D2
    description: "An instrumented static SDK consumer links on the required Linux Clang sanitizer lane while ordinary static/shared package consumers pass."
    requirement: BUILD-05
    verification:
      - kind: integration
        ref: "Current-main CI 40959180518: linux-clang-sanitizer lane and 7-lane aggregate"
        status: pass
    human_judgment: false
duration: "28h 36m elapsed from first plan commit, including hosted release waits and restart recovery"
completed: 2026-10-29
status: complete
---

# Phase 07 Plan 08: Usable Source-Bound SDK Delivery Summary

**Published and verified SDK v0.2.3 from protected source commit `d030ad1`, with six staged/published platform consumer rows and 78 required consumer cases passing.**

## Performance

- **Elapsed:** 28h 36m from the first recorded plan commit to plan close-out; this includes hosted runner waits and recovery after the server restart. Active coding time was not separately measured.
- **Started:** 2026-10-28T18:25:06Z
- **Completed:** 2026-10-29T23:00:58Z
- **Tasks:** 2/2
- **Files changed by the plan:** 89, including the receipt, summary, current project overview, and three workstream state documents.
- **Measured plan commits before metadata close-out:** 246 (`fcbd6e45659033565e128bd2eee40bfb9ed58b63` through `35275041241437baf4d4730903f5203f97ae61a1`).

## Accomplishments

- Published the Release Please-selected v0.2.3 at tag `v0.2.3`, bound to protected public main commit `d030ad1125610fb80ed829bdb3157e589289b53b`. PR #18's exact version-only head was `3adbc31713bf6c86d26f2fc0dfca56790d1ce2bf`, with tree `b984e9eb9f5d076d54aed3bf7aa41f20db641f7a`; it merged at 2026-10-29T21:36:11Z. The release published at 2026-10-29T22:02:15Z.
- The successful release workflow was run `40959180494` (attempt 1). All three staged-download and all three anonymous-published consumer jobs passed, with exact producer names including runner labels. Every profile passed downloaded asset/hash checks, offline source build, 28 documented commands/12 result records, static and shared diagnostic/C consumers, continuation and portable persistence. MacOS also passed static/shared fresh-process host persistence; host-file persistence is recorded unsupported on Linux and Windows.
- Exact main CI run `40959180518` passed all seven lanes, including `linux-clang-sanitizer`, and its aggregate reports 1,163,145 assertions. This closes BUILD-05. The live delivery verifier reports 6 platform rows, 78 case rows, 7 producer jobs, and 5 public assets (four release archives plus the manifest).
- Verified package archives and SHA-256 values:

  | Asset | Size | SHA-256 |
  | --- | ---: | --- |
  | `glueyneo-sdk-0.2.3-linux-x86_64.tar.gz` | 1,259,953 | `095da7d0d4513f8b165b2079b861c7cb37a0bb0d20308a0ee524fdb755f52c59` |
  | `glueyneo-sdk-0.2.3-macos-arm64.tar.gz` | 983,124 | `45a6ec090b50d6f073b470ba8d9aad0c88cceda87f151675a017c0a2d36afbf8` |
  | `glueyneo-sdk-0.2.3-windows-x86_64.tar.gz` | 1,116,730 | `bb82d94719d76c8de42d8f959e7bdc3c06ca8e4aeacdd17f5676c90bd54597eb` |
  | `glueyneo-source-0.2.3.tar.gz` | 2,214,761 | `7904e59543022a5a8af162d5e199b35fa99a57778072d9db579ec4c6b7999027` |

- Recorded exact source correspondence for 223 paths expanded from `release_manifest.SOURCE_PATHS`: private source revision `b4cd0b59f4a05943c799bfcd9e4a8f4a7565f424` to PR #18 tree/public tree `b984e9eb9f5d076d54aed3bf7aa41f20db641f7a`, with mapping digest `bca8a7d2884721d30b133ff575b989bc31a6bb46a46fae6da18b05ea7af7621b`. The broader public-content report separately covers 227 source files / 11,724,040 bytes and 116 rights entries. The selected-revision history scan covers 1,611 files / 47,021,837 bytes; four archives and six workflow logs were scanned. No private refs were pushed.
- Read-only public ref enumeration recorded `refs/heads/main` and `refs/tags/v0.2.3` as the selected release refs. Existing `agent-phase05-06-task3` and `phase-03-release-qualification` branches and older v0.2.0–v0.2.2 tags remain listed separately; this plan did not modify them.
- Closed the original v0.2.2 qualification failure without losing it. Release run `40946530525` failed the downloaded offline consumer because that generator did not expose compiler identity in the cache. The v0.2.2 draft/tag at `f3806e7` remained unpublished, and its redundant retry `40954960578` was cancelled after its unchanged candidate was recognized as the same failure. PR #17 fixed identity collection from generated CMake metadata and merged as `1f9db03`; its exact candidate `da01667821e9249a19abb586b7264e0d6faa4f8f` received a clean independent code review and `SECURED` security review. PR #18 then advanced the Release Please version to 0.2.3.
- The first real receipt verification exposed a verifier expectation mismatch: the receipt accurately retained producer job names such as `verify-downloaded-release (linux-x86_64, ubuntu-24.04)`, while the private checker expected the shorter name without runner. After fixing this, the live path exposed an undefined `commit` local at its public merge-commit query. The private-only fix binds that query to the already validated source commit, matches all six exact profile/runner names, and rejects wrong profile/runner names and duplicate live matrix names. The verifier repair is commit `35275041241437baf4d4730903f5203f97ae61a1`, file SHA-256 `cfa2f24cee047489de5f9ce4c07255bb905d40068f7769b91be49dcb9b8ded07`; the receipt records it under `verification_tool` separately from the immutable public source mapping. Independent read-only review of that exact repair found no findings.
- Final verification passed: 29 delivery-contract unit tests and the live receipt command. Receipt SHA-256 is `b045791bbc8f1d21aff548612d05b498105f21f6540ef2fb6151d83a71f199ee`. Review records explicitly retain `origin_authenticated: false` and `verification_scope: content-only`; PROJECT-D-50 accepts independent exact-SHA review with current-head checks and zero GitHub account approvals, so no cryptographic-origin or account-approval claim is made.

## Task Commits

The plan ledger measures 246 per-task commits. The source compiler-identity correction is `b4cd0b59f4a05943c799bfcd9e4a8f4a7565f424`; exact review records for PR #17 and PR #18 are retained in this phase directory. The final private receipt-verifier repair is `35275041241437baf4d4730903f5203f97ae61a1` (`fix(07-08): bind delivery evidence to exact matrix jobs`). The final metadata commit follows this summary and is not included in the measured `commits` count above.

## Files Created/Modified

- `07-DELIVERY-RECEIPT.json` — observed producer, source correspondence, staged/published artifact, consumer, rights/content, current GitHub and anonymous-download evidence for v0.2.3; includes the separate private verifier revision.
- `tests/consumers/test_delivery_contract.py` — exact profile/runner job mapping, unique live-name selection, duplicate-name rejection, and validated source-commit binding for the live merge query.
- `.github/workflows/release.yml`, release identity and consumer tests, `docs/rights-inventory.md`, and `tests/fixture/rights-manifest.json` — current protected delivery gates, offline/source identity checks, and rights/provenance coverage.
- `07-08-CMAKE-IDENTITY-FIX-CODE-REVIEW.md`, `07-08-CMAKE-IDENTITY-FIX-SECURITY-REVIEW.md`, `07-08-RELEASE-0.2.3-CODE-REVIEW.md`, and `07-08-RELEASE-0.2.3-SECURITY-REVIEW.md` — exact candidate reviews and their scope/timing.

## Decisions Made

- Release Please remains the version authority; the actual package is v0.2.3 at `d030ad1`.
- The receipt verifier is evaluation tooling. Its post-publication repair is identified separately; the public package source identity and 223-path correspondence remain pinned to the actually released source.
- The public artifact qualifies static/shared consumers and portable continuation/persistence on Linux x86_64, macOS arm64, and Windows x86_64. The host file-commit persistence route is evidenced on macOS only; no Linux or Windows support claim is made for it.
- Zero GitHub account approvals are intentional per PROJECT-D-50. Independent review content is reported with content-only provenance, not cryptographic authentication.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] Bind receipt verification to actual runner-qualified matrix names**
- **Found during:** Task 07-08-02, after the v0.2.3 package was published and downloaded.
- **Issue:** The verifier expected matrix names without the runner label although GitHub's producer rows included the configured runner.
- **Fix:** Require exact distribution/profile/runner names in both producer selection and live validation; reject wrong or duplicated matrix names. Bind the final merge API lookup to the validated `source.commit` after the live path exposed an undefined local.
- **Files modified:** `tests/consumers/test_delivery_contract.py`.
- **Verification:** RED targeted tests reproduced the mismatch; targeted regressions and all 29 unit tests pass; the final live receipt check passes. Independent review of exact commit `3527504` found no findings.
- **Committed in:** `35275041241437baf4d4730903f5203f97ae61a1`.

**2. [Rule 3 - Blocking] Repair CMake compiler identity for downloaded source builds**
- **Found during:** Task 07-08-02, first v0.2.2 staged-download qualification.
- **Issue:** The selected generator omitted compiler ID/version from the expected cache fields, so valid downloaded source and installed consumers could not be qualified.
- **Fix:** Obtain the compiler identity from the generated CMake metadata, retain the generator from its existing cache source, and repeat the existing protected release route under Release Please version 0.2.3.
- **Files modified:** `tests/consumers/test_release_consumer.py`, `tools/release_manifest.py`, `tests/consumers/test_delivery_contract.py`, plus the recorded rights/provenance files.
- **Verification:** Exact PR #17 source review/security review, current main CI, and all staged and anonymous-published consumer profiles pass. The initial v0.2.2 failure and cancelled redundant retry remain recorded above.
- **Committed in:** public squash merge `1f9db03c67f1bc52cabb3adf0c4ac1c3f22baeb6`.

**Total deviations:** 2 auto-fixed issues. Both were required to qualify the actual downloaded source/package; no release authority or acceptance criteria were weakened.

## Issues Encountered

- The v0.2.2 downloaded consumer gate failed before publication. The failure was preserved; the corrected source proceeded through a new Release Please version and complete gates.
- The first receipt verification stopped on exact producer-name disagreement; the next exposed an undefined live-lookup variable. Both were fixed in private verifier code, and the final receipt and producer evidence were not rewritten to mask either result.
- An initial local git index write was blocked by the sandbox's read-only `.git` rule. The narrowly scoped authorized local commit succeeded through the approved escalation path; no private branch or history was pushed.

## Threat Surface Scan

No new network endpoint, credential path, authorization flow, file trust boundary, or schema trust boundary was added. The live verifier continues to use the existing read-only GitHub API and producer artifact paths; the repair narrows exact job identity checks.

## User Setup Required

None.

## Next Phase Readiness

Plan 07-08 and DEL-06 are execution-complete. BUILD-05 is complete from the exact hosted Linux Clang sanitizer result. EVID-06 and DOC-03 were already complete. Phase 07 itself remains **pending named goal verification**; the next command after user continuation is `$gsd-verify-work 07 --ws cpu-bus-diagnostic-sdk-alpha`. No verify-work, ship, or next-phase workflow was started here.

## Self-Check: PASSED

- Receipt and summary paths exist, and the final receipt check passed live producer/API and anonymous-byte verification.
- Plan commit range is measured from `fcbd6e45659033565e128bd2eee40bfb9ed58b63` to `35275041241437baf4d4730903f5203f97ae61a1` before this metadata close-out.
- Public source remains bound to `d030ad1125610fb80ed829bdb3157e589289b53b`; the verifier repair remains separately identified as private tooling.

---
*Phase: 07-usable-source-bound-sdk-delivery*
*Completed: 2026-10-29*
