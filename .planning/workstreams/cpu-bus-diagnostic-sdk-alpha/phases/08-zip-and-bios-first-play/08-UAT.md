---
status: diagnosed
phase: 08-zip-and-bios-first-play
source:
  - 08-01-SUMMARY.md
  - 08-02-SUMMARY.md
  - 08-03-SUMMARY.md
  - 08-04-SUMMARY.md
  - 08-05-SUMMARY.md
  - 08-06-SUMMARY.md
  - 08-07-SUMMARY.md
  - 08-08-SUMMARY.md
  - 08-09-SUMMARY.md
  - 08-10-SUMMARY.md
  - 08-11-SUMMARY.md
  - 08-12-SUMMARY.md
  - 08-13-SUMMARY.md
started: 2026-10-31T18:01:05Z
updated: 2026-10-31T18:14:42Z
---

## Current Test

[testing complete]

## Tests

### 1. Importer contract feeds the native path
expected: The existing importer contract normalizes media accepted by the current native path.
result: pass
source: automated
coverage_id: D1
evidence: 08-01-SUMMARY.md, owned-debug importer/media/synthetic-trace CTests and tests-disabled production build.

### 2. Malformed ZIP structures fail deterministically
expected: Malformed and unsupported ZIP structures receive bounded refusals before member selection.
result: pass
source: automated
coverage_id: D2
evidence: 08-01-SUMMARY.md, archive-mutation and importer mutation/failure CTests.

### 3. Coverage does not complete pending requirements
expected: Phase completion reconciliation records plan coverage while all six Phase 08 requirements remain Pending.
result: pass
source: automated
coverage_id: D3
evidence: 08-01-SUMMARY.md and current phase completion regression coverage.

### 4. Equivalent ZIPs retain normalized identity and continuation
expected: Reordered, renamed, and deflated selected ZIPs produce identical normalized roles and continue identically after native snapshot restore.
result: pass
source: automated
coverage_id: D1
reconciled_from_human_judgment: true
evidence: 08-02-SUMMARY.md, mvs_import_contract passed 102 cases.

### 5. ZIP admission requires the selected BIOS roles
expected: Selected imports require validated main BIOS, SM1, and zoom roles, and reject payloads without the expected full identity.
result: pass
source: automated
coverage_id: D2
reconciled_from_human_judgment: true
evidence: 08-02-SUMMARY.md, required-role and matching-size/CRC/wrong-SHA controls.

### 6. Hostile ZIP inputs stay within resource bounds
expected: Hostile selected archives stay within input, expansion, output, candidate, and allocation bounds; failed calls clean up and overlapping calls remain independent.
result: pass
source: automated
coverage_id: D3
reconciled_from_human_judgment: true
evidence: 08-02-SUMMARY.md, fuzz corpus and failure-diagnostics controls.

### 7. Whole ZIP content reaches native admission and the callback seam
expected: A whole game ZIP and complete synthetic system BIOS reach native MVS admission and deliver an observable callback frame.
result: pass
source: automated
coverage_id: D1
reconciled_from_human_judgment: true
evidence: 08-03-SUMMARY.md, libretro_zip_adapter_contract.

### 8. BIOS lookup follows the declared search order
expected: System-first firmware lookup, content-parent fallback, local fallback, and invalid-present stop behavior are covered.
result: pass
source: automated
coverage_id: D2
reconciled_from_human_judgment: true
evidence: 08-03-SUMMARY.md, libretro_zip_adapter_contract and mvs_callback_contract.

### 9. Bounded callback and legacy loading paths remain covered
expected: Bounded path and I/O rejection, recovery, and legacy caller memory/fullpath paths remain covered.
result: pass
source: automated
coverage_id: D3
reconciled_from_human_judgment: true
evidence: 08-03-SUMMARY.md, libretro_callback, mvs_callback_contract, and libretro_frontend_registration.

### 10. Failed loads preserve ownership and recover through fixed notifications
expected: Fixed notification fallbacks explain load failures, a malformed ZIP can be followed by valid content, and rejected native replacement preserves SRAM ownership and continuation.
result: pass
source: automated
evidence: 08-04-SUMMARY.md and current focused Phase08 headless regressions.

### 11. Synthetic ZIP route and recovery evidence fail closed
expected: Synthetic ZIP route tests bind current importer/configuration evidence and refuse completion when notification, retry, sentinel, scene, sound, or memory evidence is unknown.
result: pass
source: automated
evidence: 08-06-SUMMARY.md, 08-09-SUMMARY.md, and 29 focused headless Phase08 tests run during this UAT.

### 12. Libretro identity, extensions, and firmware metadata agree
expected: Runtime identity, extension declarations, and firmware metadata describe the same Libretro build.
result: pass
source: automated
coverage_id: D8-15
reconciled_from_human_judgment: true
evidence: 08-05-SUMMARY.md and current frontend registration controls.

### 13. First-play documentation covers install and recovery
expected: README and the first-play guide explain source install, the selected ZIP/BIOS route, controls, saves, and common recovery.
result: pass
source: automated
coverage_id: D8-16
reconciled_from_human_judgment: true
evidence: python3 tools/verify_playable.py --check-docs passed during this UAT.

### 14. Player archive works after relocation
expected: The platform player archive contains the exact install files and loads its relocated real core with matching system information.
result: pass
source: automated
coverage_id: D1
reconciled_from_human_judgment: true
evidence: 08-07-SUMMARY.md and the passing release-consumer suite.

### 15. Release inventory binds player archives and digest sidecars
expected: The protected release inventory and consumer evidence carry player archives and digest sidecars while preserving historical receipts.
result: pass
source: automated
coverage_id: D2
reconciled_from_human_judgment: true
evidence: 08-07-SUMMARY.md, delivery-contract unit tests, and release-identity tests.

### 16. Release documentation describes source and publication boundaries
expected: Release documentation explains archive contents, source binding, and the separate publication boundary.
result: pass
source: automated
coverage_id: D3
reconciled_from_human_judgment: true
evidence: tests.workflow.test_ci_policy.ExampleRoutingTests.test_exact_docs_inventory passed during this UAT.

### 17. ZIP recovery CLI emits same-run identity-bound evidence
expected: The ordinary ZIP CLI constructs the production recovery factory and writes identity-bound two-child evidence through the real report path.
result: pass
source: automated
coverage_id: D1
evidence: 08-09-SUMMARY.md and current Phase08RecoveryCliTests/Phase08RecoveryLifecycleTests.

### 18. Interrupted generated identity is rejected or safely retried
expected: Interrupted generated identity/install results are rejected or preserved until a clean retry.
result: pass
source: automated
coverage_id: D1
evidence: 08-10-SUMMARY.md, isolated InterruptedBuildIdentityTests passed 11/11; the full-suite failure is recorded separately in Test 25.

### 19. Interrupted player staging never exposes a partial archive
expected: Interrupted player staging does not publish a partial final archive, and a clean archive passes the relocated real-core consumer.
result: pass
source: automated
coverage_id: D2
evidence: 08-10-SUMMARY.md and the passing release-consumer suite.

### 20. Prohibition targets have independent mutation controls
expected: Five isolated prohibition targets use paired synthetic subjects and independent mutation controls.
result: pass
source: automated
coverage_id: D1
evidence: 08-11-SUMMARY.md, isolated Node and Python controls.

### 21. Original prohibitions have isolated clean and violation evidence
expected: Five original prohibitions have isolated target/key projections and installed clean/violation evidence.
result: pass
source: automated
coverage_id: D1
evidence: 08-12-SUMMARY.md, installed prohibition enforcement checks.

### 22. Existing consumers require registered recovery and prohibition tests
expected: Frontend and release consumers enforce every registered recovery and prohibition test identity.
result: pass
source: automated
coverage_id: D1
evidence: 08-13-SUMMARY.md, 61 cases and 1,243 assertions with zero skips.

### 23. Current rights inventory covers Phase 08 source bytes
expected: Current rights and public-content inventories cover the final Phase 08 source files.
result: pass
source: automated
coverage_id: D2
evidence: 08-13-SUMMARY.md; python3 tests/workflow/test_public_content.py passed 31/31 during this UAT.

### 24. Current CI policy and documentation contracts pass
expected: The current source-bound CI-policy suite and required documentation contracts pass without skips or errors.
result: issue
reported: "python3 tools/verify_sdk.py --suite ci-policy failed in the documentation-contract child: the native persistence matrix is missing its measured-host, unsupported, or unknown row. The child reported three errors."
severity: major
evidence: Current-source command run during this UAT; failure output retained by the SDK verifier.

### 25. Full frontend SDK suite passes as one coherent run
expected: python3 tools/verify_sdk.py --suite frontend completes after CTest with all current build-identity and workflow tests passing.
result: issue
reported: "Two sequential Plan 08-13 runs passed CTest 15/15, then failed InterruptedBuildIdentityTests.test_interrupted_install_refuses_mixed_identity because the expected mismatch assertion did not raise. The isolated module passed 11/11 and registered workflow controls passed 61 cases/1,243 assertions."
severity: major
evidence: 08-13-SUMMARY.md and deferred-items.md; no relevant code changed after the recorded runs.

### 26. Actual pinned RetroArch ZIP scene and recovery acceptance
expected: The actual ZIP route produces accepted scene, sound, visible notification, retry, sentinel, and memory evidence.
result: skipped
reason: Explicit GUIHOLD remains active. No frontend, input, focus, or capture action is authorized until the user explicitly resumes the hold.

### 27. Published release is anonymously downloadable and installable
expected: The exact published release downloads without credentials and its platform core and system information match the staged source-bound artifacts.
result: blocked
blocked_by: release-build
reason: This is a separate shipping boundary. No publication or anonymous live-download check was started during verify-work.

## Summary

total: 27
passed: 23
issues: 2
pending: 0
skipped: 1
blocked: 1

## CI/CD Efficiency Review

- No hosted GitHub Actions run was started or observed during this UAT; hosted job timings, queue waits, and runner-minutes are unavailable.
- The local CI-policy command failed in under one second, so it is a fast feedback gate; its documentation-contract failure is retained as Test 24.
- The latest recorded sanitizer CTest campaign was serial and took 499.21 seconds locally (08-08-SUMMARY.md). Existing two-job build bounds and serialized shared build outputs remain in force. No safe parallelism or cache savings are measured; revisit if a hosted run exposes a critical-path bottleneck and isolated test output/resource evidence supports a bounded change.

## Verification Reconciliation

- Current HEAD is b96c78d319f9c5c1db140ca55fc42c09c514e8bf. The code-bearing Phase 08 plan head is 2a8d9b747b090bfea3001bae46031797eefd9dd6; the later current commit adds the Plan 08-13 summary document only. The focused headless, docs, public-content, and CI-policy checks above were run after that summary commit.
- Summary commit claims with bounded plan windows reconcile for 08-01, 08-02, and 08-06 through 08-13. Legacy summaries 08-03, 08-04, and 08-05 have no bounded after-head claim; their recorded commit counts are warnings, not mismatches.
- The current 08-VERIFICATION.md still says gaps_found and predates Plans 08-09 through 08-13. Phase implementation remains incomplete because 08-06-02 is held by GUIHOLD. Do not promote actual gameplay or publication claims from synthetic tests.
- No unchanged long sanitizer or complete frontend campaign was replayed. The existing frontend-suite failures remain open and are routed to diagnosis.

## Gaps

- gap_id: G-08-1
  truth: "The full frontend SDK suite passes as one coherent current-source run, including interrupted build-identity assertions."
  status: failed
  reason: "Automated full-suite evidence: two sequential frontend-suite runs failed at InterruptedBuildIdentityTests.test_interrupted_install_refuses_mixed_identity although the isolated module and exact registered controls passed."
  severity: major
  test: 25
  root_cause: "The interruption test did not guarantee that CMake replaced the installed core before its barrier. When the rebuilt library had the same size and fell in the same whole-second mtime bucket, CMake treated it as up-to-date, leaving the old core and info files consistent. A controlled single-test reproduction confirmed the timestamp-granularity condition; retained full-suite logs omit original mtimes, so they do not prove the two original runs hit it."
  artifacts:
    - path: tests/workflow/test_build_identity.py
      issue: "The test expects a mixed generation at the interruption barrier without first establishing that the core install step replaced the prior identity."
    - path: CMakeLists.txt
      issue: "The generated install rule relies on CMake's timestamp comparison for the installed library."
  missing:
    - "Before asserting an interrupted mixed install, establish that the installed core was replaced with the new identity or make its mtime strictly newer at CMake's comparison granularity."
  debug_session: .planning/debug/phase08-frontend-suite-order.md

- gap_id: G-08-2
  truth: "The current CI-policy gate passes its documentation contracts for the native persistence support matrix."
  status: failed
  reason: "Automated current-source check failed because the native persistence matrix lacks the required measured-host, unsupported, or unknown row; the documentation-contract child reported three errors."
  severity: major
  test: 24
  root_cause: "The docs/native-save.md measured source identity is stale. Its recorded value matches the SAVE_SOURCE_PATHS inputs at commit f364a455, but subsequent changes to CMakeLists.txt and tools/verify_sdk.py changed the current identity. The unsupported and unknown rows are present and pass their predicates."
  artifacts:
    - path: docs/native-save.md
      issue: "The measured native-save row records an identity from an older source state."
    - path: CMakeLists.txt
      issue: "A source input covered by SAVE_SOURCE_PATHS changed after the documented measurement."
    - path: tools/verify_sdk.py
      issue: "The verifier source is included in the measured identity inputs and changed after the documented measurement."
    - path: tests/consumers/test_example_docs.py
      issue: "The evidence-matrix contract rejects the stale measured identity."
  missing:
    - "Regenerate the native-save measurement from matching save evidence and update its documented source identity while preserving the passing unsupported and unknown rows."
  debug_session: .planning/debug/phase08-ci-policy-docs.md
