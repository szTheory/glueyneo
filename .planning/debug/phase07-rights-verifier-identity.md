---
status: resolved
trigger: "G-07-2: Local current-source rights inventory and full CI-policy handoff fail after the separate post-release receipt-verifier repair. Diagnose only."
created: 2026-10-29
updated: 2026-10-30T02:46:19.743690+00:00
---

## Current Focus

hypothesis: Confirmed and repaired by executed Phase 07 plan 07-09.
next_action: None for G-07-2; named verify-work reconciled the gap from fresh affected checks.

## Historical diagnosis focus — superseded

hypothesis: CONFIRMED — commit 35275041 changed the verifier bytes but left its owned rights row at the pre-repair digest and source revision
test: completed read-only all-row byte comparison, exact local Git ancestry/blob checks and single-row in-memory correction
expecting: diagnosis returned to the parent; no runtime, test, inventory, release or receipt edits in this task
next_action: parent routes G-07-2 to bounded gap planning; update only the verifier inventory row's digest and source_revision during execution, then rerun affected existing controls
bug_class: Bohrbug (reported deterministic SHA mismatch)
mode: find_root_cause_only
candidate_causes: ["data: stale inventory digest/source revision", "code: incorrect digest validation", "environment: different checkout bytes or missing history"]
and_gate: "no; one omitted metadata refresh is sufficient; code correctly rejects changed bytes"
known_pattern_candidate: "Audit packaging and reference boundaries explicitly — manually maintained identities can omit changed source; test against actual bytes"
sbfl: skipped; no per-test coverage ranking exists for the supplied red logs; direct hash mismatch localizes the row

## Symptoms

expected: Current rights inventory has exact digest and provenance closure; mandatory public-content and CI-policy handoff pass.
actual: Public-content controls run 27 tests with two rights-digest errors; full CI-policy handoff propagates those errors.
errors: tests/consumers/test_delivery_contract.py current SHA-256 cfa2f24cee047489de5f9ce4c07255bb905d40068f7769b91be49dcb9b8ded07 differs from inventoried d348f69736237aa56febc2664f7b1d67ca56f6bf2fdae742d8b15ab03b79a89a.
reproduction: python3 tests/workflow/test_public_content.py; python3 tests/workflow/test_ci_policy.py. Existing logs: build/phase07-uat-public-content-red.log and build/phase07-uat-ci-policy.log.
started: After private post-publication verifier repair commit 35275041241437baf4d4730903f5203f97ae61a1.

## Eliminated

- hypothesis: digest checker or environment selects incorrect bytes
  evidence: Both old and new revisions resolve as ancestors of HEAD; old revision hashes exactly to the recorded digest, repair revision hashes exactly to the current file; working test and metadata files are clean.
  timestamp: 2026-10-30T01:13:00Z
- hypothesis: fixture metadata also needs an identity refresh for this verifier-only repair
  evidence: Recursive inspection of tests/fixture/rights-manifest.json finds no path reference to the changed verifier or docs/rights-inventory.md; docs/history-allowlist.json has no such path row either.
  timestamp: 2026-10-30T01:13:00Z

## Evidence

- timestamp: 2026-10-29T00:00:00Z
  checked: Phase 07 UAT test 19 and G-07-2
  found: Two local rights-digest failures are already reproduced; live receipt verification separately passes and required human checks are zero.
  implication: Diagnose only the local metadata boundary; do not rerun release campaigns or republish v0.2.3.

- timestamp: 2026-10-30T01:09:06Z
  checked: docs/rights-inventory.md:28-42,81; tools/public_content.py:467-483,602-609
  found: Owned rows require an ancestor repository revision whose path blob equals the recorded digest; row 81 records the old digest at d8b1b56f. The byte checker compares that row directly with working-tree file bytes and raises rights-digest.
  implication: A digest-only edit is insufficient for provenance even if it makes the byte-only gate pass.
- timestamp: 2026-10-30T01:09:06Z
  checked: git show 35275041; 07-DELIVERY-RECEIPT.json:3304-3309; supplied red logs
  found: Repair commit changes only tests/consumers/test_delivery_contract.py (84 insertions, 13 deletions), adding exact profile/runner matrix job binding, duplicate rejection and a missing local commit variable. Receipt separately fingerprints this private post-publication verifier at the new digest. Public-content failures are two callers of the same inventory validator; CI policy propagates those failures.
  implication: These are one local metadata defect, not independent release, consumer or CI routing failures.
- timestamp: 2026-10-30T01:13:00Z
  checked: Read-only Python probe of all 116 inventory rows, local Git blobs and merge-base ancestry
  found: Sole byte mismatch is tests/consumers/test_delivery_contract.py. d8b1b56f17294809a70bb277dc3bb49b1ab6d297 holds d348f69736237aa56febc2664f7b1d67ca56f6bf2fdae742d8b15ab03b79a89a; 35275041241437baf4d4730903f5203f97ae61a1 holds cfa2f24cee047489de5f9ce4c07255bb905d40068f7769b91be49dcb9b8ded07. Both commits are ancestors of HEAD; current file last changed at the repair commit.
  implication: The source ancestry is available and unambiguous; missing history and nondeterministic behavior are ruled out.
- timestamp: 2026-10-30T01:13:00Z
  checked: In-memory counterfactual using public_content.validate_inventory; verify_playable.py:1928-1931
  found: Original inventory raises rights-digest. Updating only the target digest makes all 116 byte rows pass but old revision does not hold the new digest. Updating digest plus source_revision to 35275041 makes all byte rows pass and cited blob match. No repository content was modified by the probe.
  implication: Smallest consistent repair changes two fields of one inventory row; no gate weakening, source alteration, new infrastructure, fixture or allowlist rewrite is required.
- timestamp: 2026-10-30T01:13:00Z
  checked: tests/workflow/test_public_content.py:67-76,426-449; tests/tools/test_verify_playable.py:2174-2241; tests/workflow/test_ci_policy.py:268-272; tools/verify_sdk.py:3050-3054; .github/workflows/ci.yml:170-188
  found: Existing actual-tree controls already catch the stale digest, a synthetic changed-byte negative guards fail-closed behavior, RightsRevisionTest.test_g4wr_04_stale_revision_is_rejected covers stale source provenance, and mandatory local/hosted public-content routes consume these controls.
  implication: Reuse affected routes; no additional recurring test or CI lane is needed for this defect class.
- timestamp: 2026-10-30T01:13:00Z
  checked: 07-DELIVERY-RECEIPT.json:73,607-613,3304-3309; test_delivery_contract.py:983-989
  found: Source correspondence reads immutable local_revision b4cd0b59f4a05943c799bfcd9e4a8f4a7565f424 and maps the published old verifier digest. Separate verification_tool metadata names repair revision 35275041 and new digest. A direct attempt to read this path from public commit d030ad11 in the local object database failed; the bounded probe was rerun successfully without that unsupported local-public-object assumption.
  implication: Preserve immutable public v0.2.3 source, artifacts, mapping and historical scans; this diagnosis does not reverify public assets or justify republishing. The local lookup failure does not invalidate the separately supplied passing live verification.

## Resolution

root_cause: The private post-publication verifier repair 35275041241437baf4d4730903f5203f97ae61a1 changed tests/consumers/test_delivery_contract.py without refreshing its docs/rights-inventory.md:81 digest and source_revision. The local byte gate correctly rejects the sole stale row and mandatory CI-policy handoff propagates that rejection.
fix: Not applied (diagnose-only). Change the row sha256 to cfa2f24cee047489de5f9ce4c07255bb905d40068f7769b91be49dcb9b8ded07 and source_revision to 35275041241437baf4d4730903f5203f97ae61a1. No fixture metadata, allowlist, receipt source mapping or public release changes are required for this row-only repair.
verification: Existing red logs retained. Read-only counterfactual isolates one mismatch among 116 rows and proves corrected digest plus ancestor revision are consistent. Execute python3 tests/workflow/test_public_content.py and python3 tests/workflow/test_ci_policy.py after the actual repair; validate committed provenance with the existing --check-docs/qualification_runner route after committing metadata. No heavy history/release campaign or human UAT was run or is required by this diagnosis.
oracle_type: specified (inventory digest and ancestor/blob contract)
files_changed: []

## Executed resolution — 2026-10-30

Plan `07-09-PLAN.md` and matching SUMMARY execute the repair. Fresh verification
passes contracts 9/9, CI-policy regressions 14/14, package docs 5/5, public-content
27/27, provenance negatives 2/2, docs gate, and both actual CI-policy modes.
`07-UAT.md` retains the original failure and marks G-07-2 resolved by that plan.
The prior diagnose-only resolution below/above remains historical. No human UAT
or new release is required. Reopen only for the affected evidence/criteria changes
or a concrete regression recorded as a new finding; administrative edits do not reopen it.
