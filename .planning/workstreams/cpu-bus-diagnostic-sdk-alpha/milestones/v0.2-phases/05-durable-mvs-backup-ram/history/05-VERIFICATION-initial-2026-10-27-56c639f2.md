---
phase: 05-durable-mvs-backup-ram
verified: 2026-10-27T12:03:02Z
status: human_needed
score: "7/7 must-haves verified"
covered_files:
  - .github/workflows/ci.yml
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/05-durable-mvs-backup-ram/05-01-PLAN.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/05-durable-mvs-backup-ram/05-01-SUMMARY.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/05-durable-mvs-backup-ram/05-02-PLAN.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/05-durable-mvs-backup-ram/05-02-SUMMARY.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/05-durable-mvs-backup-ram/05-03-PLAN.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/05-durable-mvs-backup-ram/05-03-SUMMARY.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/05-durable-mvs-backup-ram/05-04-PLAN.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/05-durable-mvs-backup-ram/05-04-REVIEW.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/05-durable-mvs-backup-ram/05-04-SUMMARY.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/05-durable-mvs-backup-ram/05-ACCEPTANCE-EVIDENCE.json
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/05-durable-mvs-backup-ram/05-CONTEXT.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/05-durable-mvs-backup-ram/05-REVIEW-DISPOSITION.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/05-durable-mvs-backup-ram/05-SECURITY.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/05-durable-mvs-backup-ram/05-SOURCE-AUDIT.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/05-durable-mvs-backup-ram/05-UAT.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/05-durable-mvs-backup-ram/05-VALIDATION.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/05-durable-mvs-backup-ram/deferred-items.md
  - CMakeLists.txt
  - docs/native-save.md
  - docs/native-state.md
  - docs/ownership-and-errors.md
  - docs/state-inventory.md
  - docs/testing.md
  - experiments/owned_cpu/source-manifest.json
  - include/glueyneo/glueyneo.h
  - src/instance.c
  - src/sdk_private.h
  - tests/consumers/check_package.py
  - tests/consumers/test_exports.py
  - tests/fixture/ORACLE.md
  - tests/fixture/public_save_guest.c
  - tests/fixture/public_sound_guest.c
  - tests/fixture/rights-manifest.json
  - tests/sdk/save_controls.py
  - tests/sdk/save_fixture.c
  - tests/sdk/save_fixture.h
  - tests/sdk/save_host.c
  - tests/sdk/save_host.h
  - tests/sdk/save_process.c
  - tests/sdk/test_save.c
  - tests/sdk/test_save_lifecycle.c
  - tests/sdk/test_save_process.py
  - tests/sdk/test_save_registration.py
  - tests/sdk/test_support.h
  - tests/workflow/test_ci_policy.py
  - tools/sdk_evidence.py
  - tools/verify_sdk.py
covered_digest: "v3:sha256:e4ac7fbd19a0e825fa78c26be3b7cd81fbbbf6143124799e3c61bcd2e0ba9559"
behavior_unverified: 0
overrides_applied: 0
decision_coverage:
  honored: 19
  total: 19
  not_honored: []
unverified_prohibitions:
  - statement: "MUST NOT publish commercial media, user saves or private derived outputs as public persistence evidence."
    declared_status: unresolved
    verification_tier: unspecified
    disposition: "unverified-prohibition — human review recommended"
  - statement: "MUST NOT present intentional historical-SRAM rollback as preservation of newer disk history, or process interruption as universal power-loss survival."
    declared_status: unresolved
    verification_tier: unspecified
    disposition: "unverified-prohibition — human review recommended"
deferred:
  - truth: "The release-wide rights inventory does not yet list eleven Phase 05 save source paths."
    addressed_in: "Phase 07 / DEL-06"
    evidence: "Phase 07 owns the source-bound public delivery; deferred-items.md explicitly requires reconciling the global inventory before publication."
human_verification:
  - test: "Resolve the Plan 05-01 prohibition on publishing commercial media, user saves or private derived outputs as public evidence. Decide whether its current evidence is sufficient or it must remain open until the global rights inventory is repaired."
    expected: "Record an explicit verification tier and disposition; keep Phase 07 / DEL-06 as a delivery gate for the eleven-path global inventory omission."
    why_human: "The plan marks this prohibition unresolved and supplies no verification tier. Its author-owned rights boundary cannot be classified or closed by inference, although the phase-specific 20-source rights check passed."
  - test: "Resolve the Plan 05-01 prohibition on overstating intentional SRAM rollback or process-interruption evidence. Decide whether the current automated documentation checks are sufficient and assign a verification tier."
    expected: "Record an explicit tier and disposition consistent with the checked contract: intentional rollback may replace newer disk history, and process interruption does not establish physical power-loss survival."
    why_human: "The plan marks this prohibition unresolved and supplies no verification tier. Automated tests check the current wording and behavior, but cannot assign the missing author-owned risk classification."
---

# Phase 05: Durable MVS Backup RAM Verification Report

**Phase Goal:** Native hosts retain the modeled MVS backup RAM across fresh processes while preserving explicit save ownership and one ordered authoritative disk history.

**Verified:** 2026-10-27T12:03:02Z  
**Status:** human_needed  
**Re-verification:** No — initial verification

## Goal Achievement

### Observable Truths

| # | Truth | Status | Evidence |
|---|---|---|---|
| 1 | The same original guest writes distinct modeled MVS SRAM values; a writer exits, a fresh reader imports only the save file, and guest reads change observable output before new writes. | ✓ VERIFIED | `tests/sdk/test_save_process.py::test_guest_output_uses_value_from_previous_process` asserts writer exit before reader launch, distinct PIDs, equal media identity, six SRAM offsets, and guest output for A and B. The no-import and wrong-valid-value controls fail at `save.guest-output`. The current `sdk_save_process` CTest passed 11 Python tests / 276 assertions in `build/sdk-debug/verify-sdk/logs/save.log` (SHA-256 `51240b1ea4947d9ddd04201c663982bc8bfded7f130ebe32371555ec707076cb`). |
| 2 | Stale, duplicate, reordered, foreign, recreated-address, old-state and restore-branch acknowledgments cannot clean newer pending SRAM; lineage exhaustion does not suppress guest stores. | ✓ VERIFIED | `src/instance.c` keeps save ownership on `gn_instance` and calls mutation/restore hooks from guest write and state-commit paths. `tests/sdk/test_save.c` exercises receipt ordering, A-B-A, foreign/recreated instances, restore and exhaustion; the stale-clean control requires `save.pending-newer`. `sdk_save_receipts` and the current state suite pass. |
| 3 | Reset retains backup RAM; rejected imports/replacements preserve a usable old machine and its ownership; successful lifecycle transitions require host resolution or explicit discard and make no durability claim. | ✓ VERIFIED | `tests/sdk/test_save_lifecycle.c` covers reset/watchdog, startup-import closure, rejected import, equal-byte restore, checked discard, candidate/OOM failure atomicity and backing-address retention: 6 cases / 449 assertions passed. `tests/sdk/save_host.c` wraps restore, scope renewal, slot/replacement, unload and destroy with its unresolved-work barrier. No filesystem code is in the native core. |
| 4 | The reference host maintains one ordered authoritative file history, reports pre-rename versus post-rename outcomes truthfully, retries the retained bytes through the full protocol before ACK, and recovers only from the authoritative target. | ✓ VERIFIED | `tests/sdk/save_host.c` performs exclusive temp creation, complete writes, `F_FULLFSYNC`, checked close, rename, directory `fsync`/close, then ACK. The 18-case fault matrix and 20 actual process interruptions pass; fresh readers ignore orphan temps. The separate `sdk_save_barriers` CTest passed in the current-source `ctest --preset owned-debug` log, test #49 (5.15 s), covering the six transition barriers and obsolete-publication control. Qualification is macOS 26.6.2 / Darwin 25.6.0 / APFS only; physical power loss and other host protocols remain unqualified. |
| 5 | The native save surface transfers only the modeled 65,536-byte MVS SRAM in a bounded caller-owned envelope with a save identity separate from snapshot/media/ABI identities; unsupported profiles remain explicit and the core performs no file I/O. | ✓ VERIFIED | `include/glueyneo/glueyneo.h` declares sized query/export/import/ACK and checked lifecycle records; `src/instance.c` validates and copies a 96-byte header plus 65,536-byte payload (65,632 total). Diagnostic/unsupported identities remain unsupported. Four-document semantic checks compare declarations, encoded bytes, ownership and host ordering. |
| 6 | Malformed or aliased transfers reject atomically; counter exhaustion preserves pending state and guest-store success. | ✓ VERIFIED | `tests/sdk/test_save.c` covers envelope field/digest/length/media errors, pointer overlap/bounds, counter limits and scope renewal. `tests/sdk/test_save_lifecycle.c` checks continuation, SRAM bytes, backing address and receipt eligibility after failed candidate/state work. The API, receipts and lifecycle CTests passed with positive assertion counts. |
| 7 | The recurring save route fails closed on missing/extra/zero tests, failed controls or stale source evidence, while current docs and rights/oracle claims agree with the measured implementation. | ✓ VERIFIED | `tools/verify_sdk.py --suite save` passed its 7 required named CTests / 2,182 assertions, 881 direct documentation assertions, and 19 observation replays / 1,308 assertions. `tests/sdk/test_save_registration.py` passed 13 tests / 168 assertions including 52 table mutations. Provenance passed 4/4 / 143 assertions (139 rights); exports 14/14; sequential CI policy 2/2. All 19 trackable CONTEXT decisions are honored. |

**Score:** 7/7 must-haves verified; 0 behavior-unverified truths.

The four roadmap success criteria are rows 1–4. Rows 5–7 add distinct plan must-haves; overlapping plan statements are merged into the roadmap truth they refine.

### Decision Coverage

All trackable CONTEXT.md decisions are honored by shipped artifacts. The installed decision-coverage check reports 19/19 honored, 0 not honored.

## Deferred Items

| # | Item | Addressed In | Evidence |
|---|---|---|---|
| 1 | The release-wide rights inventory omits eleven Phase 05 source paths. The standalone public-content scan failed with `rights-path-set`; this is not a global publication pass or rights waiver. | Phase 07 / DEL-06 | `deferred-items.md` assigns the inventory reconciliation before public source/package delivery. Phase 07 owns the source-bound distributable and its delivery gates. The Phase 05-specific 20-source rights closure passed 139 assertions. |

## Required Artifacts

| Artifact | Expected | Status | Details |
|---|---|---|---|
| `tests/sdk/save_process.c` | Runnable native writer/reader host witness | ✓ VERIFIED | Uses public save APIs, reports guest output and ownership observations. |
| `tests/sdk/test_save_process.py` | Fresh-process, fault, interruption and docs supervisor | ✓ VERIFIED | Real process separation, named causal controls, bounded stage handshakes and semantic document checks. |
| `tests/fixture/public_save_guest.c` | Reproducible original save-only guest | ✓ VERIFIED | Tracked first-party C recipe; rights and oracle ancestry are recorded. |
| `docs/native-save.md` | Current medium, ownership and measured-host contract | ✓ VERIFIED | Checked against the header, codec bytes, ownership observations and host trace. |
| `tests/sdk/test_save.c` | API/receipt/exhaustion regressions | ✓ VERIFIED | Substantive guest and malformed-buffer cases; registered in CTest. |
| `tests/sdk/test_save_lifecycle.c` | Lifecycle and failure-atomicity regressions | ✓ VERIFIED | Substantive transition, OOM and continuation witnesses; registered in CTest. |
| `src/sdk_private.h` | Private test-only save ownership hooks | ✓ VERIFIED | Hook declarations remain outside the public installed ABI. |
| `tests/sdk/save_host.c` | Synchronous commit/recovery implementation | ✓ VERIFIED | Real staged file operations, explicit outcomes and bounded reconciliation. |
| `tests/sdk/save_host.h` | Host transaction/outcome contract | ✓ VERIFIED | Private host state and stage vocabulary; not part of the public ABI. |
| `tools/verify_sdk.py` | Focused save verification route | ✓ VERIFIED | Exact required cases, positive denominators, source/rights identities, measured host qualification. |
| `tests/sdk/test_save_registration.py` | Fail-closed route and documentation regressions | ✓ VERIFIED | Missing/extra/zero/control/source-drift and table mutations are exercised. |

The installed artifact query passed all 13 declarations across the four plans; the table above lists the 11 distinct artifacts.

## Key Link Verification

| From | To | Via | Status | Details |
|---|---|---|---|---|
| `src/instance.c` | `include/glueyneo/glueyneo.h` | Public save API implementation | WIRED | The implementation includes the public header and defines its declared save and checked-lifecycle functions. |
| `tests/sdk/save_process.c` | `src/instance.c` | Public API through the linked SDK test library | WIRED | The runner calls query/export/import/ACK; CMake links it to `glueyneo_test`. |
| `tests/sdk/test_save_process.py` | `tests/sdk/save_process.c` | Child process runner | WIRED | The supervisor launches separate writer and reader processes and asserts exit/PID ordering. |
| `src/instance.c` | `tests/sdk/test_save.c` | Test calls public API in the linked implementation | WIRED | CTest target links `sdk_save_test` to the SDK test library; assertions cover guest mutations and receipts. |
| `src/instance.c` | `tests/sdk/test_save_lifecycle.c` | Test calls checked lifecycle/state API | WIRED | Registered `sdk_save_lifecycle` uses the candidate/restore implementation and backing witnesses. |
| `tests/sdk/save_host.c` | `include/glueyneo/glueyneo.h` | Export/receipt then ACK | WIRED | Host retains copied bytes and calls `gn_mvs_save_ack_v1` only after file and namespace stages. |
| `tests/sdk/test_save_process.py` | `tests/sdk/save_process.c` | Stage pipes and process termination | WIRED | Stage callbacks gate actual C syscalls; parent kills and reaps the writer before fresh-reader recovery. |
| `tests/sdk/save_host.c` | `tests/sdk/save_process.c` | Host transition wrappers | WIRED | The runner calls host wrappers for restore, scope/slot/replacement, unload and destruction. |
| `tools/verify_sdk.py` | `CMakeLists.txt` | Save label and required CTest case set | WIRED | `sdk-save` selection and exact native/Darwin inventories are enforced. |
| `.github/workflows/ci.yml` | `tools/verify_sdk.py` | Existing CI lane | WIRED | Existing Linux lane invokes `python3 tools/verify_sdk.py --suite save`; policy parity passed. |
| `tests/fixture/rights-manifest.json` | `tests/fixture/public_save_guest.c` | Fixture source identity and rights ancestry | WIRED | Current and immutable source identities are included in the phase-specific 20-source closure. |

The installed key-link heuristic reported several source-to-test links as “target not referenced”; direct source and CMake inspection confirms the test executables link and exercise the implementation. These are verified manually, not counted from the heuristic.

## Data-Flow Trace (Level 4)

| Artifact | Data | Source | Produces real data | Status |
|---|---|---|---|---|
| `tests/fixture/public_save_guest.c` → `src/instance.c` | MVS SRAM bytes | Guest byte/word stores through the actual emulated MVS write path | Yes | FLOWING |
| `src/instance.c` → `tests/sdk/save_host.c` | Canonical 65,632-byte envelope and receipt | Public export into a caller-owned buffer | Yes | FLOWING |
| `tests/sdk/save_host.c` → authoritative slot | Immutable exported bytes | Real temp-file write, file sync, rename and directory sync | Yes | FLOWING |
| Fresh `tests/sdk/save_process.c` → guest output | Imported SRAM values | Exact authoritative file read, validated baseline import, guest read before write | Yes | FLOWING |

The tested flow is a real local file, not a mock or static fallback. The native core itself remains filesystem-independent.

## Behavioral Spot-Checks

These results come from preserved current-source command outputs; no full suite was rerun during this verification.

| Behavior | Command | Result | Status |
|---|---|---|---|
| A/B save survives writer exit and fresh guest consumes it | `python3 tools/verify_sdk.py --suite save` | `sdk_save_process` passed 11 methods / 276 assertions; raw save log SHA-256 matches `05-ACCEPTANCE-EVIDENCE.json`. | ✓ PASS |
| Current receipt order, malformed API input and lifecycle ownership | `python3 tools/verify_sdk.py --suite save` | API 3 cases / 179 assertions; receipts 3 positive cases / 130 assertions plus named `save.pending-newer` control; lifecycle 6 cases / 449 assertions. | ✓ PASS |
| Host syscall failures and false-ACK control | `python3 tools/verify_sdk.py --suite save` | 18 fault cases; host-fault CTest 4 methods / 460 assertions. | ✓ PASS |
| Actual writer interruption and authoritative-target recovery | `python3 tools/verify_sdk.py --suite save` | 20 process interruptions; recovery CTest 1 method / 520 assertions, across first-create and replacement. | ✓ PASS |
| Six transition barriers and obsolete-publication control | `ctest --preset owned-debug` (preserved `build/phase05-owned-regression.log`) | `sdk_save_barriers`, test #49, passed in 5.15 s at the recorded source. The aggregate failed 105/106 only on the stale owned-CPU CMake hash. | ✓ PASS (named test) |
| Accepted snapshot behavior after save integration | `python3 tools/verify_sdk.py --suite state` | 13/13 CTests, 2,580 assertions, 44.611479 s; embedded output identity `cf1a236057743bf8f1e24c1ff2b12399db22e59f9653016a5543f6ea29797492`. | ✓ PASS |
| Rights/provenance and test exports | `python3 tools/verify_sdk.py --suite provenance`; `python3 tests/consumers/test_exports.py` | Provenance 4/4 / 143 assertions (139 rights); exports 14/14. | ✓ PASS |
| CI route parity | `python3 tools/verify_sdk.py --suite ci-policy` | Sequential rerun passed 2/2; initial shared-build race failure is preserved and not relabeled. | ✓ PASS (rerun) |
| Full configured owned-debug regression after manifest repair | `ctest --preset owned-debug` | Initial run was 105/106, exit 8, 370.12 s. The only failure was the stale `CMakeLists.txt` source-manifest hash; the manifest-only repair changed no runtime/test bytes and the affected inventory checks passed 2/2. No fresh 106/106 aggregate is claimed. | ⚠️ PARTIAL (preserved failure; targeted repair verified) |
| Release-wide public-content path inventory | `python3 tools/public_content.py --json build/phase05-verification-public-content.json` | Failed `rights-path-set`: eleven Phase 05 source paths are missing from the global documentation inventory. This is deferred to Phase 07 / DEL-06 before publication; phase-specific rights checks pass. | ⚠️ DEFERRED |

Fresh sanitizer execution is not claimed. Earlier sanitizer evidence is historical and remains bound to its recorded source/configuration.

## Requirements Coverage

| Requirement | Source Plan | Description | Status | Evidence |
|---|---|---|---|---|
| SAVE-01 | 05-01, 05-02, 05-03, 05-04 | Fresh-process guest consumption of prior guest writes, separate from snapshot restoration | ✓ SATISFIED | Causal A/B writer-exit/fresh-reader tests, named no-import/wrong-value controls and 20 stage interruptions. |
| SAVE-02 | 05-01, 05-02, 05-03, 05-04 | Nonrewinding ownership and stale/foreign/reordered ACK rejection | ✓ SATISFIED | Receipt tests, counter-exhaustion checks, restore branches, stale-clean and obsolete-disk controls. |
| SAVE-03 | 05-01, 05-02, 05-03, 05-04 | Explicit save ownership across reset, import, replacement, unload and destruction | ✓ SATISFIED | Lifecycle/OOM witnesses and host barriers; no hidden core filesystem I/O or false durability result. |
| SAVE-04 | 05-01, 05-03, 05-04 | One ordered reference-host slot with truthful commit, fault and recovery outcomes | ✓ SATISFIED | 18 syscall faults, full-protocol retry, 20 fresh-process interruptions, measured Darwin/APFS limits. |

Orphaned requirement check: none. REQUIREMENTS.md assigns Phase 05 only SAVE-01 through SAVE-04, and all four are declared by phase plans.

## Anti-Patterns Found

| File | Line | Pattern | Severity | Impact |
|---|---:|---|---|---|
| `src/instance.c` | 959 | Pre-existing TODO for RTC serial commands 12–14, which have no effect in the pinned reference source | Warning | Unrelated to backup RAM/save behavior; does not affect any Phase 05 truth. No `TBD`, `FIXME` or `XXX` debt markers, save stubs, or disconnected data paths were found. |
| `05-UAT.md` | 196–209 | UAT row 21 says the full owned-debug gate passed / 21 of 21 passed, but its recorded aggregate is 105/106 with exit 8 | Warning | Preserve the failure. After the single manifest-hash repair, the two affected inventory checks passed; no post-repair 106/106 claim is available. This mismatch is not counted as a failed Phase 05 roadmap truth. |

## Test Quality Audit

| Test File | Linked Requirement | Active Evidence | Skipped | Circular | Assertion Level | Verdict |
|---|---|---|---:|---|---|---|
| `tests/sdk/test_save_process.py` | SAVE-01, SAVE-03, SAVE-04 | Process 11 methods; host faults 4; recovery 1; barriers test passed separately | 0 in Darwin run | No | Behavioral values, PIDs, file bytes and named controls | PASS |
| `tests/sdk/test_save.c` / `tests/sdk/save_controls.py` | SAVE-01, SAVE-02 | API 3 cases; receipts 3 positive cases plus stale-clean control | 0 | No | Value and multi-step behavioral assertions | PASS |
| `tests/sdk/test_save_lifecycle.c` | SAVE-02, SAVE-03 | 6 cases / 449 assertions | 0 | No | Continuation, SRAM, backing and receipt witnesses | PASS |
| `tests/sdk/test_save_registration.py` | SAVE-01–04 | 13 methods / 168 assertions; 52 contract-table mutations | 0 | No | Exact source, expected-set and document-cell assertions | PASS |

Disabled-test scan: no requirement-proving test is disabled. The single conditional `self.skipTest` covers POSIX FIFO absence on unsupported hosts; the FIFO case passed on this Darwin run. Write-operation matches create process input, malformed save files, or bounded output-flood data; none writes expected emulator output from the system under test. Expected guest values are explicit fixture/test values, not a captured emulator result. No circular expected-data generation found. No test-quality blocker.

## Human Verification Required

All user-visible and machine-observable Phase 05 success criteria have automated evidence. These two review items are not functional UAT; they resolve plan-authored prohibitions that were intentionally left without a verification tier.

### 1. Resolve the public-evidence rights prohibition

**Test:** Decide whether the current phase-specific rights/provenance evidence is enough to resolve the prohibition, or whether it remains open until Phase 07 / DEL-06 closes the release-wide path inventory.

**Expected:** Record an explicit verification tier and disposition. Keep the global inventory repair as a pre-publication gate.

**Why human:** Plan 05-01 marks the prohibition `unresolved` and omits `verification`; the phase-specific 20-source check passed, but the release-wide path scan failed for eleven new paths.

### 2. Resolve the rollback and loss-claim prohibition

**Test:** Decide whether the current semantic documentation checks and measured fault/interruption results resolve the prohibition against overstating historical rollback or physical power-loss behavior.

**Expected:** Record an explicit verification tier and disposition consistent with the checked contract: intentional rollback can replace newer disk history, and process interruption does not prove physical power-loss survival.

**Why human:** Plan 05-01 marks this prohibition `unresolved` and omits `verification`; tests verify current wording and outcomes but cannot assign the missing risk-classification tier.

## Gaps Summary

The four roadmap success criteria and all four SAVE requirements are verified by current-source behavior and direct file-flow evidence. No implementation truth failed, no behavior-dependent truth lacks a passing test, and no artifact is missing, stubbed or unwired. The final verdict remains `human_needed` because Plan 05-01 retains two untyped, unresolved prohibition entries; they are surfaced above rather than silently treated as passed. The unrelated release-wide rights-path omission is explicitly deferred to Phase 07 / DEL-06. The 105/106 owned-debug result and the inaccurate UAT row are disclosed without claiming a clean aggregate.

---

_Verified: 2026-10-27T12:03:02Z_  
_Verifier: the agent (gsd-verifier)_
