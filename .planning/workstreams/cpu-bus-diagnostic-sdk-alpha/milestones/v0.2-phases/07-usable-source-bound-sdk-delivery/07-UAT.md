---
status: complete
phase: 07-usable-source-bound-sdk-delivery
source: [07-01-SUMMARY.md, 07-02-SUMMARY.md, 07-03-SUMMARY.md, 07-04-SUMMARY.md, 07-05-SUMMARY.md, 07-06-SUMMARY.md, 07-07-SUMMARY.md, 07-08-SUMMARY.md]
started: 2026-10-30T01:04:49.339345Z
updated: 2026-10-30T02:45:04.470Z
evidence_revision: ba31e1a1d7baa0328564328231fd9646cb431243
original_evidence_revision: 328b565f582c8f264abc94977dbc0cf833b71300
supplemental_source: [07-09-SUMMARY.md]
published_source_revision: d030ad1125610fb80ed829bdb3157e589289b53b
required_human_checks: 0
---

## Current Test

[testing complete]

## Tests

### 1. 07-01 — An installed C17 consumer captures and restores a source-derived MVS state between independent owners and proves guest tone, fire, release, elapsed cycles, complete video, and PCM.
expected: An installed C17 consumer captures and restores a source-derived MVS state between independent owners and proves guest tone, fire, release, elapsed cycles, complete video, and PCM.
result: pass
source: automated
coverage_id: 07-01/D1
source_summary: 07-01-SUMMARY.md
requirement: DOC-03
commands: ["python3 tests/consumers/test_continuation_install.py --variant static --mode instance", "tracer feedback rerun: python3 tests/consumers/test_continuation_install.py --variant static --mode instance"]

### 2. 07-01 — Static and shared installed consumers exchange state across fresh processes, reject truncated and foreign-media state without mutating future continuation, and detect omitted restore, wrong input, and corrupted trace.
expected: Static and shared installed consumers exchange state across fresh processes, reject truncated and foreign-media state without mutating future continuation, and detect omitted restore, wrong input, and corrupted trace.
result: pass
source: automated
coverage_id: 07-01/D2
source_summary: 07-01-SUMMARY.md
requirement: DOC-03
commands: ["ctest --preset owned-debug --no-tests=error -R '^sdk_example_continuation_(static|shared)$' --output-on-failure"]

### 3. 07-02 — Installed static/shared portable samples prove guest consumption after a fresh-process reopen and detect wrong or omitted imports.
expected: Installed static/shared portable samples prove guest consumption after a fresh-process reopen and detect wrong or omitted imports.
result: pass
source: automated
coverage_id: 07-02/D1
source_summary: 07-02-SUMMARY.md
requirement: DOC-03
commands: ["tests/consumers/test_persistence_install.py#test_portable_fresh_process_consumes_save", "tests/consumers/test_persistence_install.py#test_omitted_and_wrong_import_are_detected"]

### 4. 07-02 — The sample-owned writer publishes on the observed Darwin/APFS host before ACK, refuses invalid/repeated slots, and reopens read-only.
expected: The sample-owned writer publishes on the observed Darwin/APFS host before ACK, refuses invalid/repeated slots, and reopens read-only.
result: pass
source: automated
coverage_id: 07-02/D2
source_summary: 07-02-SUMMARY.md
requirement: DOC-03
commands: ["NO_COLOR=1 python3 tests/consumers/test_persistence_install.py --variant static --mode full"]

### 5. 07-02 — Fault injection covers every publication stage, leaves failed or uncertain receipts unacknowledged, and makes discard explicit without flushing.
expected: Fault injection covers every publication stage, leaves failed or uncertain receipts unacknowledged, and makes discard explicit without flushing.
result: pass
source: automated
coverage_id: 07-02/D3
source_summary: 07-02-SUMMARY.md
commands: ["NO_COLOR=1 python3 tests/consumers/test_persistence_install.py --variant static --mode faults"]

### 6. 07-02 — Static, shared and fault routes are exact and unique; staged sources and moved runtime paths are verified outside the original build/install trees.
expected: Static, shared and fault routes are exact and unique; staged sources and moved runtime paths are verified outside the original build/install trees.
result: pass
source: automated
coverage_id: 07-02/D4
source_summary: 07-02-SUMMARY.md
commands: ["ctest --preset owned-debug --no-tests=error -R '^sdk_example_persistence_(static|shared|faults)$' --output-on-failure", "tests/consumers/test_persistence_install.py#test_exact_persistence_membership", "tests/consumers/test_persistence_install.py#test_relocated_examples"]

### 7. 07-02 — Result validation requires positive assertion counts, explicit unsupported reasons, and rejects portable or unsupported outcomes that claim durable host publication.
expected: Result validation requires positive assertion counts, explicit unsupported reasons, and rejects portable or unsupported outcomes that claim durable host publication.
result: pass
source: automated
coverage_id: 07-02/D5
source_summary: 07-02-SUMMARY.md
commands: ["tests/consumers/test_persistence_install.py#test_wrong_host_claim"]

### 8. 07-03 — Matrix, source, Unity, runtime artifact and importer row boundaries reject all JSON non-object forms with stable reasons and keep valid/order/duplicate controls.
expected: Matrix, source, Unity, runtime artifact and importer row boundaries reject all JSON non-object forms with stable reasons and keep valid/order/duplicate controls.
result: pass
source: automated
coverage_id: 07-03/D1
source_summary: 07-03-SUMMARY.md
requirement: EVID-06
commands: ["python3 tests/sdk/test_evidence.py --all (matrix, identity and importer named row controls)", "python3 tests/sdk/test_matrix_evidence.py"]

### 9. 07-03 — Manifest source, dependency, dependency-file and fixture rows reject malformed members before unsafe operations and preserve collection-specific boundary reasons.
expected: Manifest source, dependency, dependency-file and fixture rows reject malformed members before unsafe operations and preserve collection-specific boundary reasons.
result: pass
source: automated
coverage_id: 07-03/D2
source_summary: 07-03-SUMMARY.md
requirement: EVID-06
commands: ["python3 tests/sdk/test_evidence.py --all (manifest row, cardinality and exact-reason controls)"]

### 10. 07-03 — The verifier requires its exact unique control inventory; canonical size encoding and frozen evidence remain unchanged while erased failures still reject.
expected: The verifier requires its exact unique control inventory; canonical size encoding and frozen evidence remain unchanged while erased failures still reject.
result: pass
source: automated
coverage_id: 07-03/D3
source_summary: 07-03-SUMMARY.md
requirement: EVID-06
commands: ["tests/sdk/test_evidence.py#test_verifier_requires_exact_unique_case_inventory", "python3 tools/verify_sdk.py --suite evidence"]

### 11. 07-04 — Instrumented static packages deliver runtime-only sanitizer link usage to relocated C17 and C++17 consumers without consumer compile instrumentation.
expected: Instrumented static packages deliver runtime-only sanitizer link usage to relocated C17 and C++17 consumers without consumer compile instrumentation.
result: pass
source: automated
coverage_id: 07-04/D1
source_summary: 07-04-SUMMARY.md
commands: ["python3 tools/verify_sdk.py --suite sanitizer (AppleClang installed C/C++ routes)"]

### 12. 07-04 — Ordinary NONE static/shared installs remain uninstrumented, and removing runtime usage makes both instrumented consumer links fail for the expected symbols.
expected: Ordinary NONE static/shared installs remain uninstrumented, and removing runtime usage makes both instrumented consumer links fail for the expected symbols.
result: pass
source: automated
coverage_id: 07-04/D2
source_summary: 07-04-SUMMARY.md
commands: ["python3 tools/verify_sdk.py --suite sanitizer (ordinary NONE and removed-runtime controls)", "python3 tests/consumers/check_package.py --suite consumers", "python3 tests/consumers/check_package.py --suite docs"]

### 13. 07-04 — The named Linux Clang CI lane establishes required ASan+UBSan and TSan installed C/C++ results.
expected: The named Linux Clang CI lane establishes required ASan+UBSan and TSan installed C/C++ results.
result: pass
source: automated
coverage_id: 07-04/D3
source_summary: 07-04-SUMMARY.md
requirement: BUILD-05
commands: ["python3 tests/consumers/test_delivery_contract.py --mode verify --receipt .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/07-usable-source-bound-sdk-delivery/07-DELIVERY-RECEIPT.json"]
evidence: The historical unknown/human flag is superseded by 07-08/D2 and current-main CI 40959180518 at public source d030ad1125610fb80ed829bdb3157e589289b53b. Fresh live receipt validation passes and binds all seven required lanes, including linux-clang-sanitizer; no manual judgment remains.

### 14. 07-05 — The staged static/shared SDK entry guide builds and runs continuation and persistence examples with explicit failure and ownership guidance.
expected: The staged static/shared SDK entry guide builds and runs continuation and persistence examples with explicit failure and ownership guidance.
result: pass
source: automated
coverage_id: 07-05/D1
source_summary: 07-05-SUMMARY.md
requirement: DOC-03
commands: ["python3 tests/consumers/test_example_docs.py --mode commands (28 commands, 12 result records, 143 assertions)", "python3 tests/consumers/check_package.py --case docs-readme (62 assertions); sdk-package-docs CTest registration (4 tests listed)"]

### 15. 07-05 — Four separately owned support matrices and independent compatibility/lifecycle contracts reject unsupported claims through mutations.
expected: Four separately owned support matrices and independent compatibility/lifecycle contracts reject unsupported claims through mutations.
result: issue
source: automated
coverage_id: 07-05/D2
source_summary: 07-05-SUMMARY.md
requirement: DOC-03
commands: ["python3 tests/consumers/test_example_docs.py --mode contracts"]
reported: "Automated check: 9 tests ran; 3 errors report native persistence matrix lost its measured host, unsupported, or unknown row."
severity: major
evidence: Current computed and measured save-source identity is 6edad1e8ee45bac773828de90525da8c91f856f75e20498c7e23c267537c9da7; the support matrix retains 77b3323df7080b5291fab164236483c052787f61d33dd06ae87b45a8728feb0c.

### 16. 07-06 — Extracted source and SDK archives contain runnable guide, continuation, persistence, recipe, helper, and notice closure.
expected: Extracted source and SDK archives contain runnable guide, continuation, persistence, recipe, helper, and notice closure.
result: pass
source: automated
coverage_id: 07-06/D1
source_summary: 07-06-SUMMARY.md
requirement: DOC-03
commands: ["tests/consumers/test_release_consumer.py#ReleaseConsumerTests.test_release_archive_rebuilds_offline_and_relocates_consumers"]

### 17. 07-06 — Archive limits and release/download identity reject boundary, malformed-row, digest, commit, size, and tamper cases.
expected: Archive limits and release/download identity reject boundary, malformed-row, digest, commit, size, and tamper cases.
result: pass
source: automated
coverage_id: 07-06/D2
source_summary: 07-06-SUMMARY.md
commands: ["tests/consumers/test_release_consumer.py#ArchiveMemberBoundaryTests", "tests/consumers/test_release_consumer.py#ReleaseManifestBoundaryTests"]

### 18. 07-06 — New runtime paths enter source identity and full CI routing, and recurring example inventories cannot be empty or partial.
expected: New runtime paths enter source identity and full CI routing, and recurring example inventories cannot be empty or partial.
result: pass
source: automated
coverage_id: 07-06/D3
source_summary: 07-06-SUMMARY.md
requirement: EVID-06
commands: ["tests/workflow/test_ci_policy.py#ExampleRoutingTests", "tools/verify_sdk.py#suite_evidence (33 cases, 768 assertions, committed source 9c0fb45, clean relevant tree)", "tools/verify_sdk.py#run_existing_ctest(examples) (5/5 named cases)"]
evidence: Fresh routing-only unittest discovery passes 2/2; current evidence inventory passes 33 cases / 769 assertions and five exact continuation/persistence CTests pass. Full CI-policy failure is deduplicated under G-07-2, not treated as a routing pass.

### 19. 07-07 — Current rights inventory and extracted source/SDK archives have exact path, digest, notice, and source provenance closure.
expected: Current rights inventory and extracted source/SDK archives have exact path, digest, notice, and source provenance closure.
result: issue
source: automated
coverage_id: 07-07/D1
source_summary: 07-07-SUMMARY.md
commands: ["python3 tests/workflow/test_public_content.py", "python3 tests/workflow/test_ci_policy.py"]
reported: "Automated check: public-content controls run 27 tests with 2 rights-digest errors; full CI-policy handoff fails on those same controls."
severity: major
evidence: The sole mismatched inventory row is tests/consumers/test_delivery_contract.py; current SHA-256 cfa2f24cee047489de5f9ce4c07255bb905d40068f7769b91be49dcb9b8ded07 differs from recorded d348f69736237aa56febc2664f7b1d67ca56f6bf2fdae742d8b15ab03b79a89a. This is local post-release evaluation tooling; immutable published assets remain separately verified.

### 20. 07-08 — An integrator can download and consume the current source-bound v0.2.3 package through the protected release route.
expected: An integrator can download and consume the current source-bound v0.2.3 package through the protected release route.
result: pass
source: automated
coverage_id: 07-08/D1
source_summary: 07-08-SUMMARY.md
requirement: DEL-06
commands: ["Release workflow 40959180494: staged and anonymous-published Linux/macOS/Windows consumer artifacts", "tests/consumers/test_delivery_contract.py --mode verify --receipt .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/07-usable-source-bound-sdk-delivery/07-DELIVERY-RECEIPT.json"]

### 21. 07-08 — An instrumented static SDK consumer links on the required Linux Clang sanitizer lane while ordinary static/shared package consumers pass.
expected: An instrumented static SDK consumer links on the required Linux Clang sanitizer lane while ordinary static/shared package consumers pass.
result: pass
source: automated
coverage_id: 07-08/D2
source_summary: 07-08-SUMMARY.md
requirement: BUILD-05
commands: ["Current-main CI 40959180518: linux-clang-sanitizer lane and 7-lane aggregate"]

### 22. 07-09 — Stale save matrices and failed contract children fail recurring local and hosted documentation routes.
expected: Exactly five package-docs tests include contracts; stale-matrix, child failure, timeout and denominator controls reject; both real CI-policy modes pass with current save-source identity.
result: pass
source: automated
coverage_id: 07-09/D1
source_summary: 07-09-SUMMARY.md
requirement: DOC-03
commands: ["python3 tests/consumers/test_example_docs.py --mode contracts", "python3 -m unittest discover -s tests/workflow -p test_ci_policy.py", "ctest --preset owned-debug --parallel 1 --no-tests=error -L '^sdk-package-docs$' --output-on-failure", "python3 tests/workflow/test_ci_policy.py", "python3 tests/workflow/test_ci_policy.py --hosted"]
evidence: Fresh runs pass 9/9 contracts, 14/14 unit controls, 5/5 CTests and both full policy modes (six routing/handoff controls each). Final save-source digest remains 1c40b6dfcbaa3afd9f19c55b718a9b2b734776c8ad830d105a10dc908c97db78; prior final-source save observations remain applicable.

### 23. 07-09 — Current rights provenance resolves to committed ancestors and immutable delivery bytes remain unchanged.
expected: Current-tree public-content/provenance controls and stale-revision negatives pass; the published delivery receipt retains its original digest.
result: pass
source: automated
coverage_id: 07-09/D2
source_summary: 07-09-SUMMARY.md
requirement: DEL-06
commands: ["python3 tests/workflow/test_public_content.py", "python3 tools/verify_playable.py --check-docs", "python3 tests/tools/test_verify_playable.py RightsRevisionTest.test_g4wr_04_stale_revision_is_rejected RightsRevisionTest.test_g4wr_04_repository_rights_revisions_resolve", "SHA-256 assertion for 07-DELIVERY-RECEIPT.json"]
evidence: Fresh public-content controls pass 27/27, the documentation gate passes, provenance negatives pass 2/2, and immutable receipt SHA-256 remains b045791bbc8f1d21aff548612d05b498105f21f6540ef2fb6151d83a71f199ee.

## Summary

total: 23
passed: 21
issues: 2
resolved_issues: 2
unresolved_issues: 0
effective_passed: 23
pending: 0
skipped: 0
blocked: 0
required_human_checks: 0

## Gaps

- gap_id: G-07-1
  truth: "Current native persistence documentation and its independently owned support matrix agree with passing source-bound observations."
  status: resolved
  resolved_by: 07-09-PLAN.md
  resolved_at: 2026-10-30
  reason: "Automated contracts run 9 tests with 3 native persistence matrix errors."
  severity: major
  test: 15
  root_cause: "Partial metadata refresh 950a712d updated the measured save-source row but left the support matrix at the older d292aa6f identity; recurring CTest/CI runs guide commands without the contract mode."
  artifacts:
    - path: docs/native-save.md
      issue: "Measured row uses 6edad1e8 while the passing support matrix retains 77b3323d."
    - path: tests/consumers/test_example_docs.py
      issue: "Correct contract-mode current-identity assertion fails, but no recurring entrypoint invokes it."
    - path: CMakeLists.txt
      issue: "sdk_example_docs selects --mode commands only."
  missing:
    - "Reconcile documented current-source rows from actual passing observations after final harness changes."
    - "Run contract mode through the existing local/CI documentation route with exact inventory and stale-row mutation coverage."
  debug_session: .planning/debug/phase07-save-matrix-identity.md
- gap_id: G-07-2
  truth: "Local current-source rights inventory and full CI-policy handoff pass after the separate post-release receipt-verifier repair."
  status: resolved
  resolved_by: 07-09-PLAN.md
  resolved_at: 2026-10-30
  reason: "Automated public-content controls have 2 rights-digest errors; full CI-policy handoff fails on the same stale verifier row."
  severity: major
  test: 19
  root_cause: "Private post-publication verifier repair 35275041 changed the file but retained its older d8b1b56f rights digest/source_revision; the existing fail-closed content gate correctly rejects it."
  artifacts:
    - path: docs/rights-inventory.md
      issue: "The tests/consumers/test_delivery_contract.py row predates repair 35275041."
  missing:
    - "Bind both digest and source_revision to the exact current verifier blob, preserving immutable public release and receipt correspondence."
    - "Rerun existing actual-tree rights, source-provenance and full CI-policy checks; no new lane is needed."
  debug_session: .planning/debug/phase07-rights-verifier-identity.md

## Original diagnosis evidence — superseded by reconciliation below

PROJECT-D-45 is reaffirmed by the user's current shift-left request: automate all
machine-observable acceptance with existing unit, seam, integration, end-to-end,
installed-consumer and smoke routes. Add recurring coverage to existing local/CI
entrypoints only where its fault value justifies the cost. No human approval or
ceremonial summary confirmation can make either failing machine check pass.

The installed coverage classifier returned 21 entries: 20 automatic and one old
Linux-sanitizer handoff, with zero malformed entries. That handoff is superseded
by 07-08/D2 and exact hosted producer evidence. All eight bounded plan commit
windows match their recorded counts (5, 6, 5, 3, 3, 4, 4, 246), and every recorded
end is an ancestor of the evidence revision. The original canonical goal report
passes 8/8 at covered digest
`v4:sha256:f312752779e91875ac1cf37d38f5d6ed7d8ad277aae31869087e2c09cbb9f172`;
it predates these two fresh UAT failures and does not override them.

Fresh checks at local revision `328b565f582c8f264abc94977dbc0cf833b71300`:

| Command / route | Actual result |
|---|---|
| `python3 tools/verify_sdk.py --suite evidence` | PASS; 33 generated cases, 769 assertions, 2.632166 s; relevant source SHA-256 `57f2e5a3f5dcfa34d316d60395c39d86b11d8f07f8f99f7b88dcf6877a934865`; relevant tree clean |
| `python3 tests/sdk/test_evidence.py --all` | PASS; 40 named cases, 783 assertions |
| `python3 tests/sdk/test_matrix_evidence.py` | PASS; 20 tests |
| `python3 tests/consumers/test_exports.py` | PASS; 18 tests |
| `ctest --preset owned-debug --parallel 1 --no-tests=error -R '^sdk_example_(continuation_(static|shared)|persistence_(static|shared|faults)|docs)$' --output-on-failure` | PASS; 6/6, 55.02 s; static/shared fresh-process continuation, persistence, faults and 28-command guide |
| `python3 tests/consumers/test_delivery_contract.py --mode unit` | PASS; 29/29 |
| `python3 tests/consumers/test_delivery_contract.py --mode verify --receipt .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/07-usable-source-bound-sdk-delivery/07-DELIVERY-RECEIPT.json` | PASS; public v0.2.3 source `d030ad1125610fb80ed829bdb3157e589289b53b`, 6 platform rows / 78 cases / 7 producer jobs / 5 public assets |
| `python3 -m unittest discover -s tests/workflow -p test_ci_policy.py` | PASS; 2 routing tests; this is distinct from the full policy CLI |
| `python3 tests/consumers/test_example_docs.py --mode contracts` | FAIL; 9 tests, 3 errors; G-07-1 |
| `python3 tests/workflow/test_public_content.py` | FAIL; 27 tests, 2 errors; G-07-2 |
| `python3 tests/workflow/test_ci_policy.py` | FAIL; required public-content handoff rejects the same G-07-2 inventory mismatch |

The live receipt SHA-256 remains
`b045791bbc8f1d21aff548612d05b498105f21f6540ef2fb6151d83a71f199ee`.
Published package identity, 223-path source correspondence, broader 227-file
source scan and selected-public-history scan remain separate. Review provenance
is content-only (`origin_authenticated: false`); no live fork trial is claimed.
The protected release is not being republished by this verification step.

Local logs are ignored `build/phase07-uat-*.log`; classification and check metadata
are `build/phase07-uat-coverage.json` and `build/phase07-uat-checks.json`. Preserve
these failures and the original 115/118 aggregate plus scoped repair results in
07-REGRESSION.md. No second full-suite, sanitizer or GUI campaign is claimed.

Remaining required human observation: **none**. The remaining work is bounded
repository evidence/contract repair. Close G-07-1/G-07-2 only after their executed
gap plan and affected automated checks pass; then use the installed reconciliation
path on resume rather than generating duplicate gap plans. Reopen a settled row
only for changed relevant implementation/assertion bytes, inputs, environment,
acceptance criteria or a concrete regression; administrative edits alone do not
reopen it. Rerun only affected checks. Native host-file persistence remains the
tested macOS/APFS scope; portable consumers cover the three published profiles.
Hardware fidelity, physical power loss, wider compatibility and overlapping
threaded frontend operations remain unqualified.

## Diagnosis disposition

Both independent diagnostics found bounded repository evidence defects, not a
new runtime or published-asset failure. A read-only single-variable replacement
of the stale save-matrix hash passes all 28 matrix assertions. A read-only
inventory counterfactual confirms exactly one mismatched row among 116 and
requires both its SHA-256 and cited Git revision to match. No fixture metadata
or history-allowlist edit is required solely for G-07-2. Neither counterfactual
is an applied fix or a green repository claim.

The unchanged full policy failure is deduplicated under G-07-2. The 07-04/D3
historical Linux handoff is closed by hosted evidence and must not create a
third gap. Preserve the immutable delivery receipt, public package/source,
source correspondence, retained failures and original oracle scope. Gap repair
execution and current-source goal re-verification remain separate from this
verify-work diagnosis/planning step.

## Historical diagnosis/planning boundary — superseded by reconciliation below

`07-09-PLAN.md` is the single two-task, six-file repair for G-07-1/G-07-2,
with `gap_closure: true`, both `gap_ids`, and no required human checkpoint.
Installed `plan-gap-closure` frontmatter and plan-structure checks pass. Independent
`07-09-PLAN-CHECK.md` passes with zero blockers/warnings after portable-path and
threat-ID repairs; original review is retained in
`history/07-09-PLAN-CHECK-round1.md`.

The verify-work diagnosis/planning step is complete. Plan 07-09 is **not executed**;
Phase 07 remains **incomplete** with two real machine failures. No runtime,
test-harness, rights or contract fix was applied in this step. Next command:

`$gsd-execute-phase 07 --gaps-only --ws cpu-bus-diagnostic-sdk-alpha`

After execution and current goal verification, resume `$gsd-verify-work 07 --ws cpu-bus-diagnostic-sdk-alpha`; the installed gap reconciliation must resolve
these existing IDs from their executed plan/SUMMARY instead of creating duplicate
plans. Neither an old passed verdict nor an automation request resolves a failed
check. No further workflow or release was started here.

The installed verification-status owner now returns `stale` after the additive
07-09 acceptance artifacts were created, with route `execute-phase`. The old
8/8 report is retained unmodified as point-in-time evidence; no digest was
hand-refreshed and no passing report was fabricated. The already named gaps-only
execution is the concrete route to repair and current goal re-verification.
The installed complete-session verb recorded definitive results for all 21 rows;
its local commit attempt returned `staging_failed` under the read-only Git sandbox.
Diagnosis state and all step artifacts are committed together by the orchestrator.

## Verification reconciliation — 2026-10-30

Reconciled G-07-1 and G-07-2 through executed `07-09-PLAN.md` and matching
`07-09-SUMMARY.md`, after fresh affected checks at local revision `ba31e1a1d7baa0328564328231fd9646cb431243`.
Rows 15 and 19 retain their original `result: issue` and failure details. Their
gap records now identify the executed resolution; rows 22/23 cover both repair
deliverables. Effective acceptance is **23/23**, with **zero unresolved issues**
and **zero required human checks**. The original 19/21 result and failed logs
remain intact as historical evidence. No unchanged release, sanitizer, frontend
or private-scene campaign was repeated.

All nine bounded plan commit windows reconcile (5, 6, 5, 3, 3, 4, 4, 246, 7);
every recorded end is an ancestor of this revision. The installed classifier
reads 23 coverage entries with zero format errors. Its one historical Linux
human/unknown flag remains superseded by 07-08/D2 and the retained exact-source
hosted evidence, as already established in row 13. Current canonical goal
verification passes **13/13** through the installed status owner. Existing
security closes 31/31 threats and Nyquist evidence is present; verify:post skips
already-produced reports. The verify:pre API hook reports a layout-based skip
(no flat `.planning/phases`); it is not claimed as an API-coverage measurement.

Fresh serial checks (logs `build/phase07-uat-reconcile-1.log` through `-8.log`):

| Command | Result | Seconds |
|---|---|---|
| `python3 tests/consumers/test_example_docs.py --mode contracts` | PASS | 0.395 |
| `python3 -m unittest discover -s tests/workflow -p test_ci_policy.py` | PASS | 0.394 |
| `ctest --preset owned-debug --parallel 1 --no-tests=error -L ^sdk-package-docs$ --output-on-failure` | PASS | 30.278 |
| `python3 tests/workflow/test_public_content.py` | PASS | 14.064 |
| `python3 tools/verify_playable.py --check-docs` | PASS | 17.065 |
| `python3 tests/tools/test_verify_playable.py RightsRevisionTest.test_g4wr_04_stale_revision_is_rejected RightsRevisionTest.test_g4wr_04_repository_rights_revisions_resolve` | PASS | 4.179 |
| `python3 tests/workflow/test_ci_policy.py` | PASS | 16.401 |
| `python3 tests/workflow/test_ci_policy.py --hosted` | PASS | 16.329 |

Local result metadata is `build/phase07-uat-reconciliation-checks.json`; classifier
output is `build/phase07-uat-reconciliation-coverage.json`. Relevant implementation,
assertion, fixture and native-save source bytes are unchanged by this named
verification. Prior final-source save observations in 07-09-SUMMARY remain valid;
no fresh 119-test full-suite green is claimed. Public v0.2.3 remains bound to
`d030ad1125610fb80ed829bdb3157e589289b53b` with its unchanged receipt and assets.
The public commit is unavailable as a local Git object; no fresh local/public
ancestry or live release requalification is claimed.

CI/CD efficiency disposition: the repair adds a bounded contract child to the
existing always-running CI-policy entrypoint and five-case docs CTest inventory,
covering docs-only changes without a new lane or build. The direct local contract
check takes 0.395 s; complete local/hosted policy checks take 16.401/16.329 s.
These are local command measurements, not hosted runner-minutes or a measured
speedup. Existing CI cancels obsolete runs, classifies changes fail-closed and
bounds matrix parallelism to two; release build-reuse controls remain intact.
No hosted timing breakdown is present in the retained receipt. Retain those
limits until actual run/step timing and memory evidence justifies a change;
inspect duplicate preparation on the next observed CI/CD run. Do not rerun a
release or add caching/jobs solely for speculative savings. Standing procedure:
[METHODOLOGY.md](../../../../METHODOLOGY.md#cicd-efficiency-review).

Standing PROJECT-D-45 applies to future GSD steps without another policy
interview or ceremonial approval. Reopen only affected claims after changed
relevant implementation/assertions, inputs, environment, acceptance criteria or
a concrete regression. Administrative continuity/policy edits alone do not
reopen UAT. Optional play remains feedback. Hardware fidelity, physical power
loss, wider platforms and overlapping frontend operations remain unqualified.
The next named step after Phase 07 acceptance is `$gsd-audit-milestone --ws cpu-bus-diagnostic-sdk-alpha`; it has not started.


Canonical freshness handling: completing UAT changes a covered acceptance artifact,
so the installed status owner correctly returns `stale` until its verifier
reassesses this reconciliation. Verify-work invokes that owner within this
already authorized step. Review, security/Nyquist and regression dispositions
retain their final execution identities: no runtime, test assertion or configured
gate input changed here. Under PROJECT-D-45 and METHODOLOGY, reuse those passing
unchanged campaigns and assess only the changed UAT/requirement dispositions
with the fresh focused checks above; do not launch another full suite, source
review, sanitizer or security campaign for administrative reconciliation.
The verifier owns the new report and CLI fingerprint; no orchestrator digest
refresh or status-only pass is permitted.
