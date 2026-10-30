---
phase: 07-usable-source-bound-sdk-delivery
verified: 2026-10-30T16:41:27Z
status: passed
score: 13/13 consolidated must-haves verified
covered_files:
  - ".github/workflows/ci.yml"
  - ".github/workflows/release.yml"
  - ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/REQUIREMENTS.md"
  - ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/07-usable-source-bound-sdk-delivery/07-01-PLAN.md"
  - ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/07-usable-source-bound-sdk-delivery/07-01-SUMMARY.md"
  - ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/07-usable-source-bound-sdk-delivery/07-02-PLAN.md"
  - ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/07-usable-source-bound-sdk-delivery/07-02-SUMMARY.md"
  - ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/07-usable-source-bound-sdk-delivery/07-03-PLAN.md"
  - ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/07-usable-source-bound-sdk-delivery/07-03-SUMMARY.md"
  - ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/07-usable-source-bound-sdk-delivery/07-04-PLAN.md"
  - ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/07-usable-source-bound-sdk-delivery/07-04-SUMMARY.md"
  - ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/07-usable-source-bound-sdk-delivery/07-05-PLAN.md"
  - ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/07-usable-source-bound-sdk-delivery/07-05-SUMMARY.md"
  - ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/07-usable-source-bound-sdk-delivery/07-06-PLAN.md"
  - ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/07-usable-source-bound-sdk-delivery/07-06-SUMMARY.md"
  - ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/07-usable-source-bound-sdk-delivery/07-07-PLAN.md"
  - ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/07-usable-source-bound-sdk-delivery/07-07-SUMMARY.md"
  - ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/07-usable-source-bound-sdk-delivery/07-08-PLAN.md"
  - ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/07-usable-source-bound-sdk-delivery/07-08-SUMMARY.md"
  - ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/07-usable-source-bound-sdk-delivery/07-09-01-RED-EVIDENCE.json"
  - ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/07-usable-source-bound-sdk-delivery/07-09-PLAN-CHECK.md"
  - ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/07-usable-source-bound-sdk-delivery/07-09-PLAN.md"
  - ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/07-usable-source-bound-sdk-delivery/07-09-REVIEW.md"
  - ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/07-usable-source-bound-sdk-delivery/07-09-SUMMARY.md"
  - ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/07-usable-source-bound-sdk-delivery/07-CONTEXT.md"
  - ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/07-usable-source-bound-sdk-delivery/07-DELIVERY-RECEIPT.json"
  - ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/07-usable-source-bound-sdk-delivery/07-EXECUTION-RESUMPTION.md"
  - ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/07-usable-source-bound-sdk-delivery/07-PATTERNS.md"
  - ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/07-usable-source-bound-sdk-delivery/07-REGRESSION.md"
  - ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/07-usable-source-bound-sdk-delivery/07-RESEARCH.md"
  - ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/07-usable-source-bound-sdk-delivery/07-RESUMPTION-EVIDENCE.json"
  - ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/07-usable-source-bound-sdk-delivery/07-REVIEW-DISPOSITION.md"
  - ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/07-usable-source-bound-sdk-delivery/07-REVIEW.md"
  - ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/07-usable-source-bound-sdk-delivery/07-SECURITY.md"
  - ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/07-usable-source-bound-sdk-delivery/07-UAT.md"
  - ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/07-usable-source-bound-sdk-delivery/07-VALIDATION.md"
  - ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/07-usable-source-bound-sdk-delivery/history/07-VERIFICATION-before-2026-10-30-resumption.md"
  - "CMakeLists.txt"
  - "build/phase07-resumption-2026-10-30/regression-settled.log"
  - "docs/native-save.md"
  - "docs/rights-inventory.md"
  - "tests/consumers/sanitizer_runtime.cpp"
  - "tests/consumers/test_delivery_contract.py"
  - "tests/consumers/test_example_docs.py"
  - "tests/consumers/test_release_consumer.py"
  - "tests/fixture/rights-manifest.json"
  - "tests/sdk/controls.py"
  - "tests/sdk/test_evidence.py"
  - "tests/tools/test_verify_playable.py"
  - "tests/workflow/test_ci_policy.py"
  - "tools/public_content.py"
  - "tools/release_manifest.py"
  - "tools/sdk_evidence.py"
  - "tools/verify_playable.py"
  - "tools/verify_sdk.py"
  - "tools/workflow/ci_policy.py"
covered_digest: "v4:sha256:d85718baea4895bc1b42358d52db5bcbea8b283c082a763e0d8b4966827ba3cb"
behavior_unverified: 0
overrides_applied: 0
decision_coverage:
  honored: 20
  total: 20
  not_honored: []
---

# Phase 07: Usable source-bound SDK delivery — Verification Report

**Phase Goal:** Integrators can obtain and run a source-bound continuation/persistence SDK through the existing protected delivery workflow, with usable examples and the two selected audit defects repaired.
**Verified:** 2026-10-30T16:41:27Z
**Status:** passed
**Verification mode:** Fresh goal verification after the 2026-10-30 execution resumption, using the current source, closed review/security gates, and hash-checked regression evidence. The prior report is preserved at [history/07-VERIFICATION-before-2026-10-30-resumption.md](history/07-VERIFICATION-before-2026-10-30-resumption.md); older pre-07-09 and pre-UAT reports remain in history.

## Goal Achievement

The four roadmap success criteria are covered alongside the nine plans’ 42 declared truths. Closely related truths are consolidated into 13 observable groups; the plan-to-group mapping below keeps the plan detail in scope. The installed artifact query passes all 29 declarations. The 21 declared key links are wired: 12 match the installed literal-path checker, and nine use import aliases, generated CMake exports/subdirectories, a runtime receipt argument, or a workflow-to-script caller edge that was traced manually.

### Observable Truths

| # | Truth | Status | Evidence |
|---|---|---|---|
| 1 | Null, array, string, number, boolean and mixed invalid evidence rows fail with the documented EvidenceError at every protected collection boundary before unsafe operations; empty, singleton and mixed valid/invalid inputs preserve collection rules. | ✓ VERIFIED | tools/sdk_evidence.py guards evidence, identity, importer, manifest and dependency collections before sort/get/hash/set operations. tests/sdk/test_evidence.py exercises all row shapes and first/middle/last positions; the exact named case inventory is required by tools/verify_sdk.py. The two current boundary cases passed: row_shape_matrix_aggregator (76 assertions) and row_shape_manifest_source (74 assertions). |
| 2 | Valid evidence remains canonical and fail-closed: byte/order/cardinality/duplicate semantics, exact integer sizes and digests, and retained failures are not weakened by the AUD-02 repair. | ✓ VERIFIED | The named evidence cases cover canonical-byte preservation, frozen receipt equality, precision boundaries and failure-erasure attempts. The current evidence inventory rejects missing or duplicate cases. WR-01’s separate scalar-field concern remains explicitly deferred and is outside this phase’s selected row-shape repair. |
| 3 | Instrumented static installs propagate only required sanitizer runtime selection to final C and C++ consumers; ordinary NONE static/shared installs remain uninstrumented, and the required toolchain routes exercise both positive and negative link controls. | ✓ VERIFIED | CMakeLists.txt keeps compile instrumentation private and exposes selected runtime usage through the static target. tests/consumers/CMakeLists.txt wires installed C/C++ consumers; tests/sdk/controls.py requires runtime-linked executions, NONE isolation and the removed-usage link failure. tools/verify_sdk.py owns a nonempty exact case inventory. The retained current-main Linux Clang sanitizer producer passed; no instrumented shared-package support is claimed. |
| 4 | An installed C17 continuation example exercises independent instances and a genuinely fresh process, matching guest effects, deterministic time, full video and nontrivial PCM; bounded rejected imports leave later continuation usable. | ✓ VERIFIED | examples/continuation.c uses the public installed API and fixture. Installed consumer CMake and tests/consumers/test_continuation_install.py execute producer/reader processes, compare full traces and exercise rejection/recovery controls. The protected release-consumer evidence includes static and shared routes. |
| 5 | The persistence example exports guest-written SRAM and proves a fresh process consumes reopened bytes before writes can mask the read; the sample-owned writer publishes before ACK and blocks unsafe transitions while work is outstanding or uncertain. | ✓ VERIFIED | examples/persistence.c, examples/persistence_host.c/.h and tests/fixture/public_persistence_guest.c form the real data path. tests/consumers/test_persistence_install.py covers fresh readers, distinct imported values, invalid versus missing slots, discard, faults, uncertain-work barriers and unsupported host outcomes. The supported durable file-commit observation is limited to the tested macOS/APFS route. |
| 6 | Delivered guidance is runnable and keeps package, native exchange, host persistence and frontend matrices/identities separate, documenting compatibility, rewind, single-writer ownership, lifecycle, rollback, explicit discard, no hidden flush and tested sanitizer boundaries. | ✓ VERIFIED | README.md leads to docs/sdk-examples.md. tests/consumers/test_example_docs.py executes the staged guide contract and checks identity/matrix distinctions and ownership barriers. The current --mode contracts route passed 9/9. Recorded guide command executions cover static/shared staged layouts; only named tested frontend/platform rows are claimed. |
| 7 | The intended source and ordinary platform archives contain the complete example/recipe/helper/build/notice closure, build offline after extraction, and reject missing closure, malformed membership, resource-limit overflow and imprecise source identity. | ✓ VERIFIED | tools/release_manifest.py defines curated members and bounds; tests/consumers/test_release_consumer.py extracts real archives, rebuilds source offline, relocates installs and runs both examples. Omission, tamper, extent/member/total-bound, exact commit/digest and integer-size controls are wired into the consumer suite. |
| 8 | Current public-content and rights provenance inventories cover the selected source, history, logs and archives with exact bytes and bounded fail-closed scanners; hashes are not treated as legal permission, and dependency/fixture authorship and notices remain explicit. | ✓ VERIFIED | tools/public_content.py consumes docs/rights-inventory.md and tests/fixture/rights-manifest.json. The current public-content controls passed 27/27; docs provenance gate and stale-revision/current-ancestry regressions passed. The retained receipt explicitly excludes private refs; the scope makes no legal-right inference from a digest or clean scan. |
| 9 | The existing protected workflow published and anonymously verified an actual source-bound SDK release with staged producer and downloaded-consumer evidence, bound to its exact source and artifact identities. | ✓ VERIFIED | The immutable 07-DELIVERY-RECEIPT.json records v0.2.3, source d030ad1125610fb80ed829bdb3157e589289b53b, release run 40959180494, CI run 40959180518, platform/distribution producer rows, downloaded consumer cases and anonymous assets. tools/workflow/release_identity.py, .github/workflows/release.yml and tests/consumers/test_delivery_contract.py implement and verify the protected identity chain. |
| 10 | The delivered source has current-source static/shared consumer evidence and explicit platform/frontend/dependency limits; the old v0.2.1 diagnostic package is not used to qualify later source, and private gameplay history/media/states/captures are excluded. | ✓ VERIFIED | The immutable v0.2.3 receipt binds its public source and assets, current-main checks and named platform consumers; the receipt records its actual scope and the public-history scan excludes private refs. docs/sdk-examples.md and release/rights inventories distinguish tested package/platform rows and preserve notices. The local Plan 09 repair did not republish or alter those receipt bytes. |
| 11 | Strict current-head checks, independent review, scoped delivery authority and bounded existing CI routes remain enforced for the released source; no fresh release or broader platform claim is inferred from the local repair. | ✓ VERIFIED | The receipt binds CI to the same source SHA and records required lanes and artifact evidence. The final independent 07-REVIEW.md is clean across seven changed source/metadata files, including the owned CPU source-manifest digest correction. Review metadata does not claim authenticated review origin or a second-account trial. |
| 12 | Current native-save documentation rows match the final measured save-source identity and observations; local docs CTest and both local/hosted CI-policy routes execute the real contract, rejecting a stale matrix digest and failed child handoff. | ✓ VERIFIED | tools/verify_sdk.py computes save_source_identity as 1c40b6dfcbaa3afd9f19c55b718a9b2b734776c8ad830d105a10dc908c97db78; both docs/native-save.md rows match. CMakeLists.txt registers sdk_example_docs_contracts in the exact five-case sdk-package-docs inventory. Fresh reconciliation logs show contracts 9/9, docs CTest 5/5, policy unit tests 14/14, and default/hosted policy runs passing with six routing/handoff controls each. |
| 13 | The repaired delivery-verifier rights row matches current bytes and an exact committed ancestor; the published v0.2.3 receipt remains immutable and distinct from local repairs, and affected review/goal verification completed without an unobservable human-only criterion. | ✓ VERIFIED | The verifier SHA-256 cfa2f24cee047489de5f9ce4c07255bb905d40068f7769b91be49dcb9b8ded07 matches ancestor 35275041241437baf4d4730903f5203f97ae61a1 and the committed fixture/outer rights entries. Fresh public-content checks pass 27/27, the docs provenance gate passes, and current/stale-revision controls pass 2/2. Receipt bytes remain at SHA-256 b045791bbc8f1d21aff548612d05b498105f21f6540ef2fb6151d83a71f199ee. |

**Score:** 13/13 consolidated truths verified (0 present, behavior-unverified).

**Plan coverage mapping:** 07-01 → truth 4; 07-02 → truth 5; 07-03 → truths 1–2; 07-04 → truth 3; 07-05 → truth 6; 07-06 → truth 7; 07-07 → truth 8; 07-08 → truths 9–11; 07-09 → truths 12–13. These groups cover all 42 plan-declared truth statements. Roadmap criteria 1–4 map to truths 1–2, 3, 4–6 and 7–13 respectively.

### Required Artifacts

The plan frontmatters declare 29 artifacts; each passed existence, substantive-content and wiring inspection. The table groups those artifacts by delivered behavior.

| Artifact group | Expected | Status | Details |
|---|---|---|---|
| examples/continuation.c; tests/consumers/CMakeLists.txt; tests/consumers/test_continuation_install.py | Installed continuation sample and consumer harness | ✓ VERIFIED | Sample is a real public-API caller, wired into installed consumer builds and fresh-process tests. |
| examples/persistence.c; examples/persistence_host.c/.h; tests/fixture/public_persistence_guest.c; tests/consumers/test_persistence_install.py | Persistence example, writer, guest oracle and tests | ✓ VERIFIED | Guest-visible reopened SRAM and publish/ACK state are exercised end to end. |
| tools/sdk_evidence.py; tests/sdk/test_evidence.py; tools/verify_sdk.py | Evidence guards, boundary cases and exact inventory | ✓ VERIFIED | Validators are called by evidence and matrix suites; no empty-success inventory path. |
| CMakeLists.txt; tests/consumers/sanitizer_runtime.cpp; tests/sdk/controls.py | Conditional sanitizer usage and installed C/C++ final-consumer checks | ✓ VERIFIED | Positive and removed-usage negative controls link against installed packages. |
| docs/sdk-examples.md; tests/consumers/test_example_docs.py; docs/native-save.md | Entry guide, contract checks and save support/loss-window contract | ✓ VERIFIED | Guide commands and matrix/source identities are exercised by tests and recurring policy paths. |
| tools/release_manifest.py; tests/consumers/test_release_consumer.py | Curated source/package archive and relocated consumers | ✓ VERIFIED | The manifest is consumed to extract, rebuild, install and run shipped closure. |
| docs/rights-inventory.md; tests/fixture/rights-manifest.json; tools/public_content.py; tests/workflow/test_public_content.py | Rights inventory, fixture ancestry and bounded scanner | ✓ VERIFIED | Scanner reads exact current bytes and provenance rows; missing/stale inputs fail. |
| tests/consumers/test_delivery_contract.py; .github/workflows/release.yml; 07-DELIVERY-RECEIPT.json | Protected delivery, source/artifact verifier and immutable observed receipt | ✓ VERIFIED | Consumer verifier binds producer, live release/CI and anonymous asset evidence to receipt fields. |
| CMakeLists.txt; tools/verify_sdk.py; tests/workflow/test_ci_policy.py; docs/native-save.md; tests/tools/test_verify_playable.py | Plan 09 recurring documentation and current-rights repair | ✓ VERIFIED | Test child is registered, selected, invoked in both policy paths, and checks exact current document/ancestor identities. |

### Key Link Verification

| Plans | From → to | Status | Evidence |
|---|---|---|---|
| 07-01 | tests/consumers/CMakeLists.txt → examples/continuation.c; continuation tests → check_package.py | ✓ WIRED | Installed target build and bounded packaged-process execution use the named sample and helpers. |
| 07-02 | examples/persistence.c → persistence_host.h; guest fixture → persistence consumer tests | ✓ WIRED | Example uses immutable receipt/transition helpers; reopened SRAM drives guest output before initialization writes. |
| 07-03 | evidence tests → sdk_evidence.py; verify_sdk.py → evidence tests | ✓ WIRED | Named assertions invoke production validators; suite requires exact nonempty case inventory. |
| 07-04 | root CMake → consumer CMake; verify_sdk.py → sanitizer controls | ✓ WIRED | Exported target usage reaches installed final links; selected consumer cases execute from the verifier. |
| 07-05 | README.md → docs/sdk-examples.md; guide tests → docs | ✓ WIRED | First-run link resolves to the owning guide; staged command/contract tests read it. |
| 07-06 | release_manifest.py → release consumer; ci_policy.py → verify_sdk.py | ✓ WIRED | Real archive builder output feeds extraction/build/runtime tests. The policy route is wired through .github/workflows/ci.yml classification and verifier lanes, with test_ci_policy.py importing and checking both inventories; it is not a direct module import. |
| 07-07 | public_content.py → rights inventory; scanner tests → public_content.py | ✓ WIRED | Runtime loads the exact inventory; controls mutate real scanner inputs and verify stable failures. |
| 07-08 | release_identity.py → release workflow; workflow → downloaded consumer; delivery verifier → receipt | ✓ WIRED | Workflow invokes identity and package stages; verifier reads live and downloaded fields against the immutable receipt. |
| 07-09 | CMake → docs contract test; policy → bounded docs CLI; save verifier → docs; rights inventory → delivery verifier | ✓ WIRED | Exact 5-test selector, both local/hosted CLI paths, measured save identity, verifier digest and ancestor revision are asserted by current tests. |

The installed key-link query directly matched 12 of 21 declared links. For the other nine, the literal-path matcher does not follow import aliases, generated CMake package exports, file staging, command-line receipt arguments, or a workflow calling a helper in the reverse direction. Manual traces confirmed those edges: the continuation test imports and calls check_package helpers; persistence includes its helper header and stages the guest fixture into the consumer build; evidence tests import sdk_evidence by module alias; installed consumers load the exported target; release tests import release_manifest; CI routes the verifier through the workflow; and the release workflow invokes release_identity while the delivery verifier reads the supplied receipt argument. Plan 07-09's four key links passed the direct query.

### Data-Flow Trace (Level 4)

| Artifact | Data variable | Source | Produces real data | Status |
|---|---|---|---|---|
| Continuation and persistence examples | guest traces, cycles, video, PCM, SRAM observations | Installed emulator API plus public guest fixture and consumer inputs | Yes; outputs depend on guest execution and restored bytes | ✓ FLOWING |
| Native-save support matrix | save source digest and observations | save_source_identity() over declared source paths; recorded fresh process/syscall observations | Yes; docs must equal computed digest and observations | ✓ FLOWING |
| CI docs handoff | child test result and preserved diagnostic | Actual --mode contracts process and bounded subprocess result | Yes; stale-input and child-failure controls assert propagation | ✓ FLOWING |
| Delivery receipt | source SHA, source map, assets, producer jobs, consumer results | Immutable producer record and live verification receipt fields | Yes; exact IDs and artifacts are checked; the source commit object is absent from this local checkout | ✓ FLOWING |
| Rights provenance | current file bytes, digests and source_revision | Worktree bytes and Git ancestor blobs | Yes; digest and ancestor are both checked | ✓ FLOWING |

### Behavioral Spot-Checks

| Behavior | Command or retained producer evidence | Result | Status |
|---|---|---|---|
| Documentation contract is executable | Fresh verify-work run; build/phase07-uat-reconcile-1.log | 9/9 passed in 0.395 s | ✓ PASS |
| Exact policy unit inventory | Fresh verify-work run; build/phase07-uat-reconcile-2.log | 14/14 passed in 0.394 s | ✓ PASS |
| Five-case SDK docs CTest route | Fresh verify-work run; build/phase07-uat-reconcile-3.log | 5/5 passed in 30.278 s | ✓ PASS |
| Current public-content controls | Fresh verify-work run; build/phase07-uat-reconcile-4.log | 27/27 passed in 14.064 s | ✓ PASS |
| Current docs provenance gate | Fresh verify-work run; build/phase07-uat-reconcile-5.log | Phase 04 documentation gate passed in 17.065 s | ✓ PASS |
| Stale/current rights revision controls | Fresh named tests; build/phase07-uat-reconcile-6.log | 2/2 passed in 4.179 s | ✓ PASS |
| Local and hosted docs handoff | Fresh default and --hosted routes; build/phase07-uat-reconcile-7.log and -8.log | Both passed in 16.401/16.329 s; six routing/handoff controls in each | ✓ PASS |
| Row-shape regressions | python3 tests/sdk/test_evidence.py --case row_shape_matrix_aggregator; --case row_shape_manifest_source | 76 and 74 assertions passed | ✓ PASS |
| Affected configured regression cases | Retained build/07-09-targeted-regression.log | 3/3 passed after rebuilding stale state witnesses and correcting the owned source-manifest CMake digest | ✓ PASS |
| Fresh configured full regression after final source pins | `ctest --preset owned-debug` (`build/phase07-resumption-2026-10-30/regression-settled.log`) | 119/119 passed in 516.06 seconds; two workers under the 600-second bound | ✓ PASS |

The earlier configured full regression remains recorded as 116/119 in 437.33 seconds, with its three failing cases subsequently passing the scoped 3/3 repair check. The fresh current 119/119 run is separate evidence and does not erase that outcome. The resumption packet binds 19 logs and 119 source files to local revision `48fb229535c30d65b61cc0192b6511f0a4b836f3`; independent size and SHA-256 checks found no missing or mismatched entries. Its earlier expected failures and interrupted runs remain recorded with their original outcomes. The protected v0.2.3 producer evidence remains retained; this verification did not repeat the release, sanitizer, or private gameplay campaigns.

### Probe Execution

No phase-declared or conventional scripts/*/tests/probe-*.sh probe was found. Probe execution is not applicable.

### Requirements Coverage

| Requirement | Source | Description | Status | Evidence |
|---|---|---|---|---|
| EVID-06 | Plans 07-03; roadmap criterion 1 | Reject non-object evidence rows with stable errors and preserve valid/fail-closed semantics | ✓ SATISFIED | Truths 1–2; named production-validator boundary tests. |
| BUILD-05 | Plan 07-04; roadmap criterion 2 | Installed static sanitizer consumers receive required final-link runtime usage | ✓ SATISFIED | Truth 3; installed C/C++ link controls and ordinary NONE isolation. |
| DOC-03 | Plans 07-05 and 07-09; roadmap criterion 3 | Runnable SDK guidance and honest support/ownership matrices | ✓ SATISFIED | Truths 6 and 12; staged guide, stale-matrix, CTest and both policy routes. |
| DEL-06 | Plans 07-06 through 07-09; roadmap criterion 4 | Source-bound protected delivery with exact archive, provenance and consumer evidence | ✓ SATISFIED | Truths 7–13; immutable receipt, archive/rights controls and downloaded consumers. |

All requirement IDs declared by the plans match the active workstream mapping; no additional Phase 07 requirement is orphaned.

### Decision Coverage

The installed decision-coverage gate evaluated all 20 trackable entries in 07-CONTEXT.md and reports 20 honored, zero not honored. The gate is non-blocking; its complete result is recorded here for drift visibility.

### UAT and Requirement Reconciliation

The retained 07-UAT.md and its supplements record G-07-1 and G-07-2 as resolved by executed 07-09-PLAN.md; the historical effective result is 23/23 satisfied, with zero unresolved issues and zero required human checks. This verification did not run the current named `$gsd-verify-work 07 --ws cpu-bus-diagnostic-sdk-alpha` workflow. That UAT reconciliation remains the next user-controlled step. The four requirements remain marked complete; their wording, ownership, and acceptance criteria did not change.

All nine recorded plan commit windows reconcile at 5, 6, 5, 3, 3, 4, 4, 246, and 7 commits, with each recorded end an ancestor of the current local evidence revision. The coverage classifier reports no malformed summary entries. Its historical 07-04/D3 Linux handoff is not a current human item: UAT row 13 and the retained exact-source hosted 07-08/D2 evidence supersede that earlier unknown. The current phase roadmap commentary still says named verify-work reconciliation is pending; that sentence predates this UAT update and does not override the current row dispositions or fresh command logs.

### Retained Phase Gates

The independent final phase review is clean (seven reviewed files, zero findings); WR-02/WR-03 are fixed and WR-01 remains explicitly deferred by the recorded disposition. Security records 31/31 threats closed, including one accepted low risk. Nyquist validation covers all 18 tasks with no new gaps or escalations. The fresh configured regression is 119/119; the earlier 116/119 failure and interrupted runs remain preserved as distinct historical evidence.

### Anti-Patterns Found

| File | Pattern | Severity | Impact |
|---|---|---|---|
| tests/workflow/test_public_content.py; tools/public_content.py | “placeholder” refers to a synthetic redaction/scanner canary | Info | Test-only wording; not a user-visible stub. |
| tools/verify_sdk.py | Empty selection result | Info | Normal no-selection/report value; called suite paths enforce nonempty inventories. |
| tools/sdk_evidence.py | WR-01 scalar evidence validation gap | Info | Previously deferred and outside the selected AUD-02 non-object-row goal; no new claim or blocker is raised. |

No unreferenced TBD, FIXME or XXX debt marker, empty implementation, hardcoded user-visible empty value, or unimplemented example was found in the phase’s changed runtime/test/metadata files.

### Test Quality Audit

| Test files | Requirement | Active evidence | Skipped / circular review | Assertion strength | Verdict |
|---|---|---|---|---|---|
| tests/consumers/test_continuation_install.py; tests/consumers/test_persistence_install.py | DOC-03 | UAT rows 1–7; installed fresh-process, value-dependent guest reads, fault and recovery controls | No unconditional disabled tests. Trace comparisons prove the specified independent-run consistency, not hardware truth. | Multi-step behavioral/value checks | PASS |
| tests/sdk/test_evidence.py; tests/sdk/test_matrix_evidence.py | EVID-06 | UAT rows 8–10; exact row-shape reasons, canonical-byte and retained-failure controls | No disabled tests or golden generation from the validators | Exact status, error-reason, byte and boundary assertions | PASS |
| tests/consumers/test_exports.py; tests/sdk/controls.py | BUILD-05 | UAT rows 11–13 and 21; installed C/C++ final-link controls and hosted Linux Clang evidence | No disabled tests found | Actual link/run and removed-usage negative controls | PASS |
| tests/consumers/test_example_docs.py; tests/workflow/test_ci_policy.py | DOC-03 | Fresh 9/9 contracts, 14/14 unit controls, five docs CTests, and default/hosted child handoffs | The skip token in test_ci_policy.py is generated as synthetic fixture text, not a disabled test | Exact inventory, stale-input and subprocess failure assertions | PASS |
| tests/consumers/test_release_consumer.py; tests/consumers/test_check_package.py; tests/workflow/test_public_content.py; tests/consumers/test_delivery_contract.py; tests/workflow/test_release_identity.py; tests/tools/test_verify_playable.py | DEL-06 | UAT rows 16–20 and 23; fresh public-content 27/27, docs provenance gate, and named revision controls 2/2 | test_verify_playable.py contains 19 history-gated skip decorators; the relevant current/stale revision tests executed, and archive/rights/receipt controls independently cover DEL-06. Test writes create synthetic inputs and mutations, not expected production goldens. | Exact byte, path, revision, notice, source, receipt and consumer-behavior assertions | PASS |

**Disabled tests on requirements:** No unconditional disabled test was found. Nineteen conditional history guards are present in test_verify_playable.py; the two current/stale revision controls relevant to this reconciliation passed, and no requirement relies solely on a history-guarded case. The single skip marker in test_ci_policy.py is fixture source used to test child discovery.

**Circular patterns detected:** 0. Test fixture writers create malformed, missing, stale, or synthetic input. The continuation trace comparison is the independent-instance/process consistency behavior named by DOC-03; it is not presented as an independent hardware oracle.

**Insufficient assertions:** 0 identified. The mapped evidence includes exact errors/bytes/identities and behavioral consumer outputs; it is not limited to existence or status-only checks.

### Must-Not Prohibitions

All ten test-tier prohibitions declared across the nine plans have enforcement evidence. The table maps each negative control group to the UAT row that records its behavior. For the rights limitations, docs/public-content.md and docs/rights-inventory.md explicitly state that scans and digests do not establish legal permission; public-content outputs retain detector_negative_only, while tests reject missing notices, uninventoried paths and stale bytes. This verifies that the tooling does not report legal permission; it does not claim to adjudicate license scope.

| Plan | Must-not invariant | Enforcement evidence | Status |
|---|---|---|---|
| 07-01 | Example must not require private media or private accessors | Public-only installed example control; UAT rows 1–2; source/archive closure in row 16 | ✓ ENFORCED |
| 07-02 | Malformed data is not silently replaced and uncertain publication is not acknowledged | Invalid-slot, publish-before-ACK and uncertain-transition controls; UAT rows 4–5 | ✓ ENFORCED |
| 07-03 | Failures are not erased and frozen evidence is not rewritten | Erased-failure and frozen-evidence controls; UAT row 10 | ✓ ENFORCED |
| 07-04 | Ordinary packages do not inherit sanitizer runtime needs and archive-only output is not accepted | NONE and removed-runtime-usage link controls plus installed consumers; UAT rows 12–13 and 21 | ✓ ENFORCED |
| 07-05 | Portable success is not represented as universal durability or support | Separate matrix and wrong-claim mutation controls; fresh documentation contracts 9/9 and UAT rows 14–15 | ✓ ENFORCED |
| 07-06 | Digest/scan is not treated as legal permission; shipped source/helper/notices are not omitted | detector_negative_only contract, missing-helper/notice and exact archive-membership negatives; UAT rows 16–17 | ✓ ENFORCED |
| 07-07 | Changed source is not exempted from rights/provenance closure | Complete current-inventory, stale-source, missing-notice and archive rights controls; fresh 27/27 and UAT row 19 | ✓ ENFORCED |
| 07-08 | Private history or stale source identities are not used for publication | Private-ref, stale-source, wrong-download negatives and retained actual protected-delivery receipt; UAT row 20 | ✓ ENFORCED |
| 07-09 | Partial docs refresh or a failed child cannot produce a passing handoff | Stale-matrix, exact denominator, timeout and child-failure controls; fresh five-test CTest and both policy modes | ✓ ENFORCED |
| 07-09 | Local evidence repair does not mutate the released identity or weaken rights provenance | Fresh rights/source checks, current/stale revision pair and unchanged receipt digest; UAT row 23 | ✓ ENFORCED |

**Prohibition disposition:** 10/10 enforced; 0 unverified. No test-tier prohibition is silently counted as passed without named negative or current-state evidence.

### Human Verification Required

None for this goal-backward code verification. No auto-task <human-check> blocks are present in the nine plans. The retained UAT record has 23/23 effective checks and zero human checks; the current named verify-work reconciliation is still pending as the next workflow step and was not run here.

### Limits and Evidence Boundaries

- The public v0.2.3 receipt is unchanged at SHA-256 b045791bbc8f1d21aff548612d05b498105f21f6540ef2fb6151d83a71f199ee and records source d030ad1125610fb80ed829bdb3157e589289b53b. That public Git object is absent from this local checkout. The receipt is the retained publication evidence; no local ancestry or fresh publication claim is made.
- Plan 09 repaired local documentation, policy and provenance gates; it did not publish or mutate the v0.2.3 artifacts.
- Current named verify-work reconciliation is pending as the next user-controlled workflow step; the historical 23/23 UAT record remains retained evidence and was not rerun here.
- Durable host-file commit support is evidenced only for the tested macOS/APFS path. Other hosts remain explicitly unsupported for that protocol, and physical power-loss plus commercial board/game save behavior remain unknown.
- The evidence supports the exact named compilers, platforms, public fixture, package layouts and source identities. It does not establish broad hardware, frontend, commercial-game or additional platform support.

### Gaps Summary

No phase-goal gap was found. The selected audit defects were repaired, the current helper-origin test and full 119/119 regression pass, the independent review and security gates are clear, and all 20/20 context decisions are honored. Earlier 19/21 UAT and 116/119 regression failures remain preserved as historical outcomes. The immutable v0.2.3 receipt remains the publication evidence because its public source commit object is unavailable locally; local repairs do not republish or qualify the release. Current named verify-work reconciliation remains the next workflow step. No later roadmap phase claims these criteria; the installed roadmap contains phases 04–07 only.

---

_Verified: 2026-10-30T16:41:27Z_
_Verifier: gsd-verifier_
