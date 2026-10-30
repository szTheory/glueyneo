---
phase: 07-usable-source-bound-sdk-delivery
plan: "09"
subsystem: source-bound-sdk-evidence
tags: [gap-closure, docs-contracts, save-evidence, rights-provenance]
dependency_graph:
  requires: [07-08]
  provides: [G-07-1, G-07-2, DOC-03, DEL-06]
  affects: [sdk-ci-policy, native-save-docs, fixture-rights]
tech_stack:
  added: []
  patterns: [bounded-CTest-contract-route, fail-closed-policy-child, source-bound-measurements]
key_files:
  created:
    - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/07-usable-source-bound-sdk-delivery/07-09-01-RED-EVIDENCE.json
    - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/07-usable-source-bound-sdk-delivery/07-09-REVIEW.md
  modified:
    - CMakeLists.txt
    - tools/verify_sdk.py
    - tests/workflow/test_ci_policy.py
    - docs/native-save.md
    - docs/rights-inventory.md
    - tests/fixture/rights-manifest.json
decisions:
  - Keep unsupported non-Darwin host commit behavior and unknown physical power-loss evidence as separate matrix outcomes.
coverage:
  - id: D1
    description: Stale matrix identities and failed documentation children fail the exact recurring local and hosted routes.
    requirement: DOC-03
    verification:
      - kind: integration
        ref: "python3 -m unittest discover -s tests/workflow -p test_ci_policy.py (14/14); local and hosted test_ci_policy.py CLI (pass); sdk-package-docs CTest (5/5)"
        status: pass
      - kind: integration
        ref: "python3 tools/verify_sdk.py --suite save (7 CTest cases / 2184 assertions; observations 19 tests / 1308 assertions); test_example_docs.py --mode contracts (9/9)"
        status: pass
    human_judgment: false
  - id: D2
    description: Current rights bytes resolve to matching committed ancestors while immutable delivery evidence remains unchanged.
    requirement: DEL-06
    verification:
      - kind: integration
        ref: "test_public_content.py (27/27); verify_playable.py --check-docs (pass); targeted RightsRevisionTest (2/2); immutable receipt SHA-256 assertion (pass)"
        status: pass
    human_judgment: false
metrics:
  duration: "30 minutes"
  completed_date: 2026-10-30
  tasks: 2
  files: 8
  status: complete
  commits: 7
  plan_head_before: 6e617cf8a9e0c3375c4164b70abe9318f1d173c7
  plan_head_after: e4690f73564a24a84d8b7d352cf9e6dd3a7d8738
status: complete
actuals:
  tokens: 8221
  tasks: 2
  commits: 7
---

# Phase 07 Plan 09: Source-Bound Documentation Contracts Summary

Recurring documentation checks now reject a stale native-save matrix through CTest and both CI-policy paths, with current save and rights identities bound to committed source bytes.

## Coverage

| Gap / requirement | Implemented evidence | Current result |
|---|---|---|
| G-07-1 / DOC-03 / D7-06, D7-07, D7-14 | `sdk_example_docs_contracts` is part of the exact five-test `sdk-package-docs` inventory; `PACKAGE_CASES["docs"]` matches it. CI-policy runs the bounded `--mode contracts` child before local and hosted paths diverge. Regression coverage uses a valid copied baseline, mutates only the matrix digest, runs the real contracts CLI in an isolated process, and verifies failure propagation, timeout handling, redaction, and preservation-error handling. | Stale matrix failed in both policy modes before reconciliation. Current docs CTest passed 5/5; local and hosted policy paths pass. |
| G-07-2 / DEL-06 / D7-17 | The delivery verifier rights row now binds SHA-256 `cfa2f24cee047489de5f9ce4c07255bb905d40068f7769b91be49dcb9b8ded07` to ancestor `35275041241437baf4d4730903f5203f97ae61a1`. The current fixture manifest and outer rights row bind the final harness and documentation bytes. | Public-content inventory and existing stale-revision/current-ancestry regressions pass. |
| D7-16 / D7-19 | The immutable 07 delivery receipt remains byte-for-byte unchanged. | Receipt remains SHA-256 `b045791bbc8f1d21aff548612d05b498105f21f6540ef2fb6151d83a71f199ee` (149,341 bytes). |
| D7-20 | Focused independent review covers CTest registration, package selection, policy handoff, stale-matrix regression, timeout and privacy behavior. | [07-09-REVIEW.md](07-09-REVIEW.md) is clean / PASS. No human checkpoint was required for this plan. |

## Fresh Save Evidence

The final harness source identity from `save_source_identity()` is `1c40b6dfcbaa3afd9f19c55b718a9b2b734776c8ad830d105a10dc908c97db78`. Both measured and passing support-matrix rows in `docs/native-save.md` use this value.

The final Darwin/APFS observation recorded macOS 26.6.2 / Darwin 25.6.0, AppleClang 21.0.0.21000101, Debug with SDK sanitizer NONE, fixture SHA-256 `af74e58521d294c324c9510a2fba7432cbfcf57f2489f26c7d7045db5868734d` at 67,108,976 bytes, the eight-stage publication trace, 18 syscall-fault cases, and 20 process-interruption cases. The observation replay ran 19 tests with 1,308 assertions. Non-Darwin host commit protocol remains `unsupported`; physical power-loss and commercial board/game save behavior remain `unknown`.

The final `python3 tools/verify_sdk.py --suite save` run passed 7 CTest cases with 2,184 assertions and 881 direct documentation assertions. Its critical path was 199.341 seconds; final observation-output SHA-256 was `41707b7efba406fa47dc46bd078648250c210d7007d85c0986b9cb2873e2b971`, and CTest-output SHA-256 was `da7a48f5b8016bdd4c4793cca69e9aa6a7e8becddd95532dac42be497c92ecaa`.

## Verification

| Command | Result |
|---|---|
| `python3 -m unittest discover -s tests/workflow -p test_ci_policy.py` | 14/14 passed, including exact docs inventory and stale-matrix child controls. |
| `cmake --preset owned-debug && ctest --preset owned-debug --show-only=json-v1 -L '^sdk-package-docs$'` | JSON listed exactly five docs tests; `sdk_example_docs_contracts` selects `--mode contracts`, uses label `sdk-package-docs`, and has a 120-second timeout. |
| `python3 tests/sdk/test_save_registration.py` | 14 tests / 170 assertions passed with current manifest and rights ancestry. |
| `python3 tools/verify_sdk.py --suite save` | 7 cases / 2,184 CTest assertions passed; 19 observation tests / 1,308 assertions passed. |
| `python3 tests/consumers/test_example_docs.py --mode contracts` | 9/9 passed. |
| `ctest --preset owned-debug --parallel 1 --no-tests=error -L '^sdk-package-docs$' --output-on-failure` | 5/5 passed, including the new contracts test. |
| `python3 tests/workflow/test_public_content.py` | 27/27 passed. |
| `python3 tools/verify_playable.py --check-docs` | Passed. |
| `python3 tests/tools/test_verify_playable.py RightsRevisionTest.test_g4wr_04_stale_revision_is_rejected RightsRevisionTest.test_g4wr_04_repository_rights_revisions_resolve` | 2/2 passed. |
| `python3 tests/workflow/test_ci_policy.py` | Passed; 27 public-content control cases and 1,753 assertion calls. |
| `python3 tests/workflow/test_ci_policy.py --hosted` | Passed; same docs handoff executes before hosted aggregation. |

## Retained Failures and Release Boundaries

- The three pre-existing phase-07 red logs were not modified: `phase07-uat-contracts.log` SHA-256 `b23554ecf415d2a73845a65e12048f85edc71dfec796cf8d2bd1275d2fad5793`; `phase07-uat-public-content-red.log` `3ccaf9b0190a333a2be5d0a85b4f0d3845fea6abf8e341de7d2ea25a0092baaa`; `phase07-uat-ci-policy.log` `9967615f8c52b6ff9d098920468e0b126f35542ba4e68eaba7441d41e9dc43a8`.
- Before provenance reconciliation, the save suite first failed because the fixture manifest still named pre-harness CMake and verifier bytes. `save-failed.log` SHA-256 `e1bedfc6fbd5f4e2407b85a39af0586c62de8ed792226011d385321255e034f8`; failed CTest output SHA-256 `06d9b2aff8c6616cedd27d5c9cc6176bfbc975930fddbfac1840e9a0f83fc47b`.
- With manifest checks fixed, a fresh route rejected the old documented source digest `6edad1e8…c7da7` against observed `1c40b6df…c97db78`. The rejection is retained in `save-doc-freshness-failed.log` SHA-256 `0d00501a904da93f55de12aa024581ecad4c592670532eebf222812b823c5325`; its observation record is retained in `save-doc-observations.json` SHA-256 `285b2c4e373f4a5f693246c9dcffef91e66918484b8548652cc95ca61f21ed89`.
- Both CI-policy modes rejected the stale matrix before documentation reconciliation. The child log is retained as `ci-policy-docs-contracts-stale-matrix-failure.log` SHA-256 `544677ae7757b18fd8f91d37f8bce8f732ef8f2db4aa1e3db7ecda883c882070`.
- The existing public v0.2.3 receipt and source identity were not edited or republished. The receipt records public source SHA `d030ad1125610fb80ed829bdb3157e589289b53b` and its prior public-ref scan. That commit object is not available in this local Git checkout, so this plan does not claim a fresh local ancestry check for it. Published assets remain outside this local evidence repair.

## Deviations from Plan

**1. [Rule 1 - Privacy regression] Removed a scanner-triggering absolute-path literal from the synthetic redaction canary.**
- **Found during:** 07-09-01 independent review.
- **Issue:** The test source itself contained a personal-path pattern, so the existing public-content scanner blocked it.
- **Fix:** Construct the POSIX-form canary from separate components at runtime; preserve the runtime redaction assertion without changing scanner dispositions.
- **Files modified:** `tests/workflow/test_ci_policy.py`.
- **Commit:** `6faa2d36`.

**2. [Rule 2 - Failure handling] Keep log-preservation errors inside the bounded redacted CI-policy failure path.**
- **Found during:** 07-09-01 independent review.
- **Issue:** An `OSError` while preserving child output could mask the child failure with an uncaught traceback.
- **Fix:** Treat output preservation as best-effort, keep the child failure fatal, and report only bounded redacted diagnostics; add a mocked preservation-error regression.
- **Files modified:** `tests/workflow/test_ci_policy.py`.
- **Commit:** `6faa2d36`.

No stubs were introduced. No dependency, CI lane, release artifact, version, history allowlist, or scanner disposition changed.

## Final Review Repair — WR-02

The execute:post six-file review found that script-mode CI did not run the new
handoff regression class and accepted any positive contracts-child count.
Commit `2522c235` adds wrong-denominator cases (1/8/10) that failed three times
before repair; `build/07-09-wr02-red.log` preserves that result. Commit `c1532ee1`
requires exactly nine contract tests and runs both routing/handoff classes in
`main()` before local/hosted divergence. The actual default and hosted CLI logs
(`build/07-09-wr02-policy.log`, `build/07-09-wr02-hosted.log`) each report six
routing/handoff controls and a passing full policy result; unittest discovery
remains 14/14. The child count is an explicit maintained inventory: changing the
contract test set must update the expected denominator and affected controls.

Only `tests/workflow/test_ci_policy.py` changed in this repair. It is outside
`SAVE_SOURCE_PATHS` and has no fixture-manifest or rights-row hash reference;
recomputed save identity remains `1c40b6dfcbaa3afd9f19c55b718a9b2b734776c8ad830d105a10dc908c97db78`.
Fresh persistence observations above therefore retain their covered inputs.
No observation was invented or repeated solely for planning edits.


## Gap Repair 07-09 — Configured Regression Gate

The configured `ctest --preset owned-debug` ran all 119 registered tests under
the 600-second installed supervisor. The preserved full result is **116/119**
in **437.33 seconds**, in `build/07-09-phase-regression.log`. Three failures:

- `sdk_state_process`: the owned-debug witness retained an older source-content
  identity. Reconfigured/rebuilt the affected target after final fixture metadata.
- `sdk_state_exchange`: the SDK Debug/Release witnesses had different stale
  source-content coverage. Reconfigured/rebuilt `sdk_state_process` for both
  existing full-SDK presets; no runtime or acceptance assertion changed.
- `owned_cpu_inventory_check`: its existing CMake source row still fingerprinted
  pre-registration bytes. The sole mismatching row was updated to the actual
  committed CMake file; all other source rows and semantics were retained.

The targeted serial rerun of these three exact CTests passed **3/3 in 19.64 s**
(`build/07-09-targeted-regression.log`). The manifest check also separately passed
31 owned fields / 10 compiled sources / zero mutable globals and callback owner
mutation. The 116 unchanged full-run passes plus these three current targeted
passes cover all 119 registered tests; **no second full-run green is claimed**.
The initial failures and their state-exchange JSON evidence remain preserved.

The additional inventory edit is an in-scope source-metadata repair under the
execute deviation rule, not a golden/criterion change. The policy-only WR-02
repair and this inventory correction do not change `SAVE_SOURCE_PATHS` or the
final observed save digest. Fresh save evidence in 07-09-SUMMARY.md remains
applicable. No new sanitizer, GUI, private scenario or release campaign ran.

## Reopening Triggers

| Coverage | Reopen when |
|---|---|
| G-07-1 / DOC-03 | The guide contract assertions, save-source inputs, native-save identity cells, CTest registration/package selector, or CI-policy subprocess/timeout/error behavior changes; a concrete regression appears in local or hosted execution. |
| G-07-2 / DEL-06 | Delivery-verifier bytes or source revision changes; the committed rights row, fixture manifest, or byte/ancestor verification criteria change. |
| D7-16 / D7-19 | Receipt bytes, published source/assets, or the receipt’s source correspondence change. |

Administrative edits alone do not reopen settled evidence. The whole phase remains subject to its orchestrator-owned security/validation reconciliation and goal verification; this plan does not start `$gsd-verify-work 07 --ws=cpu-bus-diagnostic-sdk-alpha`.

## Self-Check: PASSED

- The summary and focused review artifacts exist at their phase paths.
- All seven task commits are ancestors of the current branch; no task commit deleted a tracked file.
- The final save identity matches both native-save rows, the final manifest binds the committed document bytes, and the rights row cites the exact delivery-verifier digest and revision.
- The immutable delivery receipt remains at the required SHA-256.
