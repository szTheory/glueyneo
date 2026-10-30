---
status: resolved
trigger: "G-07-1: Automated contracts run 9 tests with 3 native persistence matrix errors."
created: 2026-10-30T01:07:45Z
updated: 2026-10-30T02:46:19.743690+00:00
---

## Current Focus

hypothesis: Confirmed and repaired by executed Phase 07 plan 07-09.
next_action: None for G-07-1; named verify-work reconciled the gap from fresh affected checks.

## Historical diagnosis focus — superseded

hypothesis: Confirmed: the last measurement refresh omitted the duplicate support-matrix digest; recurring verification excludes the separate contract mode.
test: Completed bytecode-disabled in-memory original-versus-single-digest replacement and traced local/hosted selection.
expecting: A separate gap-execution step reconciles both identity occurrences and makes contracts recurring, without changing immutable publication evidence.
next_action: Return G-07-1 diagnosis to verify-work orchestrator for a separate named gap-planning/execution step; do not implement repairs in this session.
bug_class: bohrbug
candidate_causes:
  - data: A manually maintained support-matrix digest is stale.
  - code: The checker derives the wrong identity or parses the wrong table.
  - config: Recurring verification omits contract mode.
  - environment: Host-specific identity differences affect validation.
and_gate: No for the immediate failure: the stale support-row digest alone triggers it. Omitted recurring contract coverage independently explains escape and must be addressed to prevent recurrence.
reasoning_checkpoint:
  hypothesis: Partial refresh of duplicate provenance fields causes the current source-bound matrix predicate to reject.
  confirming_evidence:
    - Git commit 950a712d changes only measurement row 307; matrix row 351 remains at d292aa6f's prior digest.
    - Current computed digest equals row 307; changing only row 351 in memory changes rejection to 28 passing matrix checks.
  falsification_test: If replacing only the stale matrix digest still rejected validation, the single-datum diagnosis would be false. The counterfactual passed.
  fix_rationale: Reconcile both provenance fields after final covered source changes, then execute the existing contract class recurrently so future partial updates fail automatically.
  blind_spots: No fresh host persistence campaign or released-archive inspection was performed; diagnosis concerns current repository documentation and test selection only.
  candidate_causes:
    - data: Stale duplicated matrix identity (confirmed).
    - code: Wrong digest algorithm or table parser (eliminated by deterministic digest and single-value counterfactual).
    - config: Contracts class omitted from local/hosted routes (confirmed escape mechanism).
    - environment: Host-dependent hash or a runtime persistence failure (not needed for this content-only predicate).
  and_gate: No for direct failure; omission of recurring coverage is a separate prevention defect, not required to trigger the predicate.

## Symptoms

expected: Current native persistence documentation and its independently owned support matrix agree with passing source-bound observations.
actual: The contracts route runs 9 tests with 3 native persistence matrix errors.
errors: native persistence matrix lost its measured host/unsupported/unknown row
reproduction: python3 tests/consumers/test_example_docs.py --mode contracts
started: Observed during Phase 07 verify-work at local evidence revision 328b565f582c8f264abc94977dbc0cf833b71300.

## Eliminated

- hypothesis: The measured host, unsupported or unknown row was removed.
  evidence: All three rows exist at docs/native-save.md:351-353; only the measured source digest fails its predicate.
  timestamp: 2026-10-30T01:07:45Z
- hypothesis: The computed identity is host-dependent or the checker selects the wrong table.
  evidence: Hash input is sorted relative paths plus file hashes; current digest equals measurement row. Replacing only one stale digest in the in-memory support table makes all 28 checks pass.
  timestamp: 2026-10-30T01:07:45Z

## Evidence

- timestamp: 2026-10-30T01:07:45Z
  checked: Active UAT, project methodology, debug knowledge base and configured debugger skills.
  found: G-07-1 is an automated documentation-contract failure, distinct from G-07-2 rights inventory. Existing packaging-boundary KB entry suggests checking manually maintained identities; no exact prior resolution found. No project-local or configured debugger skills were present.
  implication: Diagnose only; preserve existing failing log and immutable v0.2.3 receipt; no human verification or new runtime campaign is needed.

- timestamp: 2026-10-30T01:07:45Z
  checked: build/phase07-uat-contracts.log; tests/consumers/test_example_docs.py:370-381,1617,1667,1686.
  found: Nine tests ran with three errors; all three enter validate_evidence_matrices and reject the native persistence matrix before their mutation controls.
  implication: One shared deterministic predicate explains the three failures; this is not three independent runtime persistence defects.

- timestamp: 2026-10-30T01:07:45Z
  checked: docs/native-save.md:307,351-353; tools/verify_sdk.py:2788-2794; Git commits d292aa6f and 950a712d.
  found: Measurement row contains 6edad1e8ee45bac773828de90525da8c91f856f75e20498c7e23c267537c9da7, but passing matrix row contains 77b3323df7080b5291fab164236483c052787f61d33dd06ae87b45a8728feb0c. Unsupported and unknown rows remain present. 950a712d changed only the measurement row from 77b332 to 6edad; the matrix row last changed in d292aa6f.
  implication: Partial synchronization of duplicate provenance fields is directly visible in Git; hash calculation uses sorted relative paths and file bytes, not host-specific paths/time.

- timestamp: 2026-10-30T01:07:45Z
  checked: CMakeLists.txt:1708-1722; tools/verify_sdk.py:193-196; tests/consumers/test_example_docs.py:1726-1736; repository callers.
  found: sdk_example_docs selects only --mode commands; contracts selects a distinct unittest class. No other code or hosted workflow invokes contracts. Existing exact docs inventory contains only the command-mode CTest.
  implication: Running all registered CTests or the existing docs suite cannot detect this mismatch. SBFL skipped: no per-test coverage was supplied; exact source and Git deltas localize the fault without a new campaign.

- timestamp: 2026-10-30T01:07:45Z
  checked: python3 -B in-memory original-versus-single-value counterfactual.
  found: Computed digest is 6edad1e8ee45bac773828de90525da8c91f856f75e20498c7e23c267537c9da7. Original rejects with the recorded matrix error; one replacement of 77b3323df7080b5291fab164236483c052787f61d33dd06ae87b45a8728feb0c in a copied document returns 28 passing matrix checks. No documents were written.
  implication: Causal sufficiency is established without changing production files or rerunning a host campaign.

- timestamp: 2026-10-30T01:07:45Z
  checked: .github/workflows/ci.yml:114,150-161,210-221; tools/verify_sdk.py:2672-2681,2860-2873; tools/workflow/ci_policy.py:108-118,237-249; tests/sdk/test_save_process.py:1985-2037; release-consumer callers at 819 and 1085.
  found: Hosted matrix runs runtime/example lanes and installed consumers, save route validates measurement inventory, release consumers call --mode commands, and public-content discovers only test_public_content.py. Markdown-only edits select public-content; the always-running ci-policy job runs tests/workflow/test_ci_policy.py --hosted, which does not invoke contracts.
  implication: Add a cheap contract handoff to the existing local/hosted CI-policy entrypoint as well as CTest registration; putting it only into matrix/package routes would still miss docs-only CI.

- timestamp: 2026-10-30T01:07:45Z
  checked: SAVE_SOURCE_PATHS in tools/verify_sdk.py:70-84.
  found: CMakeLists.txt and tools/verify_sdk.py are themselves save-source identity inputs; documentation is not.
  implication: Adding CTest registration or exact docs inventory changes the digest. Perform identity reconciliation only after final harness edits, validate actual covered evidence, then update both documentation occurrences together.

## Resolution

root_cause: Partial synchronization of duplicated save-source provenance. Commit 950a712d refreshed docs/native-save.md:307 to current 6edad1e8ee45bac773828de90525da8c91f856f75e20498c7e23c267537c9da7 but omitted the independently owned passing support row at line 351, which retains 77b3323df7080b5291fab164236483c052787f61d33dd06ae87b45a8728feb0c. The existing matrix predicate correctly rejects this mismatch. Recurring local CTest and hosted CI select only commands mode, allowing the partial refresh to escape.
fix: Not applied (find_root_cause_only). Minimal direction is to reconcile the support row with the final valid source-bound measurement, preserve host/unsupported/unknown boundaries, and make the existing contracts class part of recurring local and hosted routes. Preserve v0.2.3 source d030ad1125610fb80ed829bdb3157e589289b53b and its immutable receipt.
verification: Existing retained red log is 9 tests / 3 errors. Read-only counterfactual rejects original and passes 28 checks with the sole stale digest replaced. Git/source tracing proves the refresh omission and missing recurring mode. No runtime regression or published-package claim was requalified.
files_changed: []
oracle_type: specified
recurrence_guard_direction:
  - Add a targeted contract negative that changes only the passing matrix digest while leaving the measured row correct and asserts rejection; keep positive baseline and unsupported/unknown controls.
  - Register a distinct sdk_example_docs_contracts CTest under sdk-package-docs with --mode contracts, and update tools/verify_sdk.py PACKAGE_CASES docs exact inventory/registration evidence accordingly.
  - Add a bounded execution of the existing --mode contracts CLI to tests/workflow/test_ci_policy.py's local and --hosted entrypoint, already run by the always-running ci-policy job, so Markdown-only changes are covered without another CI lane or build campaign.
  - Assert the recurring route's exact child argv/CTest membership; prove the stale-digest mutation fails through that entrypoint, then run the repaired contracts and affected documentation/CI-policy checks at the final revision.

## Executed resolution — 2026-10-30

Plan `07-09-PLAN.md` and matching SUMMARY execute the repair. Fresh verification
passes contracts 9/9, CI-policy regressions 14/14, package docs 5/5, public-content
27/27, provenance negatives 2/2, docs gate, and both actual CI-policy modes.
`07-UAT.md` retains the original failure and marks G-07-1 resolved by that plan.
The prior diagnose-only resolution below/above remains historical. No human UAT
or new release is required. Reopen only for the affected evidence/criteria changes
or a concrete regression recorded as a new finding; administrative edits do not reopen it.
