---
status: diagnosed
trigger: "Investigate issue G-08-2 from the active Phase 08 UAT. Find the root cause only; do not fix source or docs."
created: 2026-10-31T18:10:04Z
updated: 2026-10-31T18:13:56Z
audit_acknowledged:
  milestone: v0.3
  at: 2026-12-12
  status: diagnosed
---

## Current Focus

hypothesis: The native-save measured row is stale because its source/build identity was recorded at f364a455 while two members of the identity-bound source set (`CMakeLists.txt` and `tools/verify_sdk.py`) changed afterward; `docs/native-save.md` retained the old value, so current source validation rejects that row.
test: Reproduce using `python3 tests/consumers/test_example_docs.py --mode contracts`; compare the exact current `save_source_identity()` and each matrix predicate; recompute the identity from the commit that last edited the matrix row.
expecting: The three child errors should all come from the same measured-row identity predicate; the matrix hash should match f364a455's source inputs but not current inputs, while unsupported and unknown rows still match.
test_prediction: The measured identity predicate will be false for current source and true for f364a455; the two boundary-row predicates will be true in both; the current docs child will report 6 passes / 3 errors.
falsification_test: A current identity match or a measured-row hash that does not match its last documentation-update commit would disprove the stale-measurement mechanism.
bug_class: bohrbug (the source-bound validator is reported to fail deterministically)

reasoning_checkpoint:
  hypothesis: The native-save measured row remained at identity `02192...` after source inputs in `SAVE_SOURCE_PATHS` changed, so three validator entry points now reject the same stale row.
  confirming_evidence:
    - "Current `save_source_identity()` is `30cb4b...`; native-save row still contains `02192...`."
    - "The measured Darwin/APFS/pass predicate is false; the Non-Darwin/unsupported and physical-power-loss/unknown predicates are both true."
    - "Recomputing at the last row-update commit f364a455 yields exactly `02192...`; only `CMakeLists.txt` and `tools/verify_sdk.py` changed among identity-bound paths by the current code head."
  falsification_test: "A current identity match or a mismatch already present at f364a455 would disprove this stale-after-update explanation; neither occurred."
  candidate_causes:
    - "code: identity-bound `CMakeLists.txt` and `tools/verify_sdk.py` bytes changed after the recorded measurement."
    - "data: `docs/native-save.md` kept the previously measured identity instead of a measurement matching current source."
    - "environment: a different host could fail the Darwin/APFS predicate; ruled out here because the row still names Darwin 25.6.0/APFS and only its source digest predicate is false."
  and_gate: "yes — current validation fails only when identity-bound source changes have occurred and the documented measured row has not been refreshed. Either condition alone would not produce this mismatch."
  missing_invariant: "Whenever any byte in `SAVE_SOURCE_PATHS` changes, the current measured save identity in `docs/native-save.md` must be regenerated from a successful matching save observation before that source state is accepted; keep the unsupported and unknown rows intact."
next_action: Return the confirmed root cause and missing invariant to the caller; do not modify source or documentation.

## Symptoms

expected: `python3 tools/verify_sdk.py --suite ci-policy` passes its required documentation contracts.
actual: The current-source command failed quickly. It launched `tests/workflow/test_ci_policy.py`; the nine-test documentation-contract child reported three errors, including: "native persistence matrix lost its measured host, unsupported, or unknown row" from `test_example_docs.py validate_evidence_matrices`. The standalone release-doc inventory test passed 1/1, so do not conflate it with the native-save matrix issue.
errors: SDK_VERIFY reported outcome=fail, suite=ci-policy. The direct run output and preserved SDK verifier log are available. This failure occurred after current Plan 08-13 code at 2a8d9b747b090bfea3001bae46031797eefd9dd6; HEAD b96c78d319f9c5c1db140ca55fc42c09c514e8bf adds only the Plan 08-13 summary document.
reproduction: Test 24 in `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-UAT.md`: `python3 tools/verify_sdk.py --suite ci-policy`. 31 public-content tests and player-docs check passed separately. Use the smallest reproducer; do not repeat the full wrapper unless needed.
started: Reproduced in the verify-work turn on 2026-10-31.

## Eliminated

- hypothesis: The unsupported or unknown native-save boundary row is absent or mislabeled.
  evidence: The current parser's exact predicates for Non-Darwin/unsupported and physical power-loss/unknown both evaluated true; the measured row alone failed.
  timestamp: 2026-10-31T18:11:55Z
- hypothesis: The three errors are three independent documentation defects.
  evidence: All three stack traces reach the same `validate_evidence_matrices` line 381 and raise the identical native-save matrix error before their tests can exercise distinct contracts.
  timestamp: 2026-10-31T18:11:55Z
- hypothesis: The current matrix hash exactly matches the pre-Plan-08-13 code head.
  evidence: That source snapshot computes to `65f4e426...`, not the documented `02192...`; the actual row-update commit was located at f364a455.
  timestamp: 2026-10-31T18:11:55Z
- hypothesis: A release-document inventory regression causes this failure.
  evidence: The separate release documentation inventory test passed 1/1 per the current UAT; the reproduced errors are native-save identity assertions in `test_example_docs.py`.
  timestamp: 2026-10-31T18:11:55Z

## Evidence

- timestamp: 2026-10-31T18:10:04Z
  checked: `.planning/debug/knowledge-base.md` and available MemPalace tools
  found: No MemPalace tools are available in this session. The knowledge base has no semantically or keyword-matching prior case for current documentation-contract/native-persistence evidence-matrix validator failures.
  implication: No prior root-cause candidate is surfaced; proceed from the current UAT and source.

- timestamp: 2026-10-31T18:11:55Z
  checked: First read-only Python identity/predicate probe
  found: The helper import stopped before evaluation because this ad hoc command had not added `tests/consumers` to `sys.path`, which is needed for the test module's `check_package` import.
  implication: No bug hypothesis was tested by that failed probe; rerun with the contract runner's import path.

- timestamp: 2026-10-31T18:11:55Z
  checked: Minimal contract CLI (`python3 tests/consumers/test_example_docs.py --mode contracts`) and focused read-only matrix identity predicates
  found: The child deterministically ran 9 contract tests, with exactly 3 errors and 6 passes. All three errors are the same `validate_evidence_matrices` failure at line 381 (`test_separate_support_matrices`, `test_independent_compatibility_identities`, `test_frontend_operation_limits`). Current `save_source_identity()` is `30cb4b381e545ca9a71caa6b7e21ad676f2fe9eeca8e993f70a32cbb522bbb0d`; the measured Darwin/APFS row still contains `02192dddecc15c938c799d4debfe03f850a0ef401e5024b92809ee55a1d5f41d`. Its Darwin/APFS/pass predicate is false, while the Non-Darwin/unsupported and physical-power-loss/unknown predicates are both true. The saved CI-policy failure log shows the same three errors. This confirms the issue is one stale measured-row identity repeated by three tests, not three independent documentation contracts or missing boundary rows.
  implication: The documented native-save measurement row fails because its exact measured source identity is stale; compare its last matching source snapshot to the current one.

- timestamp: 2026-10-31T18:11:55Z
  checked: Historical identity recomputation at the pre-Plan-08-13 code head `e585c9a` and diff to current Plan 08-13 code head
  found: The pre-Plan-08-13 identity is `65f4e4260885a98306990ae8baf2b06d4d7dbdf73baa127dc0101563f9e85423`, not the documented `02192...`; its `SAVE_SOURCE_PATHS` set is unchanged, and only `tools/verify_sdk.py` among those inputs changed from that head through `2a8d9b7`. The straightforward claim that the matrix hash was measured exactly at the pre-Plan-08-13 head is false.
  implication: The matrix hash was already from an earlier point than Plan 13. Establish its actual documentation-update baseline before assigning the stale identity to one specific intervening edit.

- timestamp: 2026-10-31T18:12:30Z
  checked: Last native-save matrix identity update commit f364a455 and changed identity inputs through `2a8d9b7`
  found: Recomputing the current `SAVE_SOURCE_PATHS` formula from f364a455 yields `02192dddecc15c938c799d4debfe03f850a0ef401e5024b92809ee55a1d5f41d`, exactly the value still recorded in `docs/native-save.md`. From f364a455 to `2a8d9b7`, `CMakeLists.txt` and `tools/verify_sdk.py` are the only changed files in the unchanged identity-bound path set. `docs/native-save.md` is not changed in that range. The current calculated identity is `30cb4b381e545ca9a71caa6b7e21ad676f2fe9eeca8e993f70a32cbb522bbb0d`.
  implication: The old hash was a valid measurement for f364a455 and became stale as the identity-bound source set changed; no missing host/unsupported/unknown row or release inventory issue explains the failure.

## Resolution

root_cause: "A stale native-save measurement: docs/native-save.md still records the save source identity that matches f364a455 (`02192...`), although identity-bound CMakeLists.txt and tools/verify_sdk.py bytes changed afterward and the current source identity is `30cb4b...`; the measured row therefore fails while the unsupported and unknown rows remain valid. The required contributing conditions are changed identity-bound source bytes and no matching documentation refresh."
fix: Not applied (root-cause-only mode).
verification: "Confirmed by the minimal 9-test documentation-contract child (6 pass, 3 errors, all three at the same matrix validator assertion), direct per-row predicate evaluation, and identity recomputation at f364a455 versus the current code head."
files_changed: [.planning/debug/phase08-ci-policy-docs.md]
