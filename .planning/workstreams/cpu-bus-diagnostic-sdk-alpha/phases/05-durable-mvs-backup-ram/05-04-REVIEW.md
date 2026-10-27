---
phase: 05-durable-mvs-backup-ram
reviewed: 2026-10-27T03:57:09Z
depth: deep
files_reviewed: 31
files_reviewed_list:
  - .github/workflows/ci.yml
  - CMakeLists.txt
  - CMakePresets.json
  - docs/native-save.md
  - docs/native-state.md
  - docs/ownership-and-errors.md
  - docs/state-inventory.md
  - docs/testing.md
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
findings:
  critical: 0
  warning: 0
  info: 0
  total: 0
status: clean
---

# Phase 05: Independent Implementation Review

**Reviewed:** 2026-10-27T03:57:09Z  
**Depth:** deep  
**Files Reviewed:** 31  
**Status:** clean

## Summary

Reviewed the complete Phase 05 implementation and repair diff from `941bd335576292861aa6473669b0651022f61ffa` through HEAD `7ab1d59e6d1117435098a3c61a6f56b5c23f6e32`, including the final `docs/native-save.md`, `docs/testing.md`, `tests/fixture/rights-manifest.json`, and `tests/workflow/test_ci_policy.py` bytes now committed at that HEAD. The 31-file review inventory contains all 29 in-scope Phase 05 changed paths plus the two unchanged save-identity inputs `tests/sdk/test_support.h` and `tests/fixture/public_sound_guest.c`. This includes the runtime/API, host writer, process/native tests, shared portable/Darwin contract validator, 13 normative table families, all 52 missing/duplicate/extra/contradiction mutation controls, rights/source inventory, four contract documents, build/CTest registration, verifier, sanitizer timeout updates, CI policy and CI invocation. Unrelated `README.md` and other non-Phase-05 changes in the broad range were excluded. Read the four plan/summaries and phase context/source-audit artifacts for scope. No tests were run during this static review.

The three prior blockers are repaired: failed pre-rename publication retains the host transition barrier unless the caller explicitly allows discard; the latest successful maximum-sequence receipt remains ACKable after a failed overflow export; and POSIX headers are guarded from unsupported-host builds. Assertion reporting and Python harness identity binding are also repaired. The reopened portable-documentation finding is fixed: both the portable and measured routes call the shared validator, which validates all four contract documents and their 13 normative table families; the 52 controls cover missing, duplicate, extra and contradictory rows. The previous lifecycle-result ABI-size warning is now fixed by a source `_Static_assert`, parser binding and negative control that removes the assertion. The source/rights closure covers all 20 declared inputs: current hashes and immutable Git blobs match, and recomputed identity `ce644f7208a34527d22075858b31b0f13a8b5f64187225de7c5a8be5c1458ccd` matches `docs/native-save.md`, `docs/testing.md`, and the refreshed rights manifest. The final docs/CI-policy refresh is internally consistent on the recorded 2,182 assertions, 235.110-second critical path and 1,308 Python assertion calls; `tests/workflow/test_ci_policy.py` expects the same updated values. Current Darwin measurements preserve bounded process/fault cases, named host/build identity, unsupported-host wording and pending physical-loss limits. No findings remain.

## Narrative Findings (AI reviewer)

### Prior finding dispositions

- **CR-01 — fixed.** `tests/sdk/save_host.c:346-348` retains `active` when commit returns `SAVE_HOST_NOT_COMMITTED`; `:378-381` blocks transitions while commit failed, and `:432-463` permits clearing that barrier only through a successful explicit `ALLOW_DISCARD` unload/destroy.
- **CR-02 — fixed.** `src/instance.c:4899-4903` preserves ACK eligibility for the current valid receipt at `UINT64_MAX`; `tests/sdk/test_save.c:891-908` checks failed next export and successful ACK of that receipt.
- **CR-03 — fixed.** `tests/sdk/save_host.c:8-15` places POSIX implementation headers under the Darwin feature guard; `CMakeLists.txt:962-977` still compiles the portable stub on other platforms.
- **WR-01 — fixed.** The save Python harnesses emit explicit assertion-method counts (`tests/sdk/test_save_process.py:132-140, 2129-2134`; `tests/sdk/test_save_registration.py:29-38, 441-446`); `tools/verify_sdk.py:478-490` cross-checks the test count against unittest output and requires positive assertions.
- **WR-03 — fixed.** `tools/verify_sdk.py:65-76` binds the implementation, host/test harnesses, build registration, fixture and oracle sources in `SAVE_SOURCE_PATHS`; `:856-879` requires exact rights-path closure and matches current plus immutable Git bytes. `suite_save()` records and checks source and rights-manifest identities before and after execution (`:1645-1648, 1712-1718`).
- **WR-02 — fixed.** `_portable_save_docs_counts()` and Darwin `check_save_docs()` both call `check_save_contract_docs()` (`tools/verify_sdk.py:1579-1611, 1689-1690`). That shared checker validates all four documents and rejects exact table-family row/cell mismatches; `tests/sdk/test_save_registration.py:309-407` enumerates 13 families and applies four mutation classes to each. The specific prior omission/duplicate/extra/contradiction controls for the three supporting documents also remain at `:189-307`.
- **WR-04 — fixed.** `src/instance.c:3035-3036` now asserts `sizeof(gn_mvs_save_lifecycle_result_v1) == 8u`; `tests/sdk/test_save_process.py:1515-1528` derives the documented size from that source assertion, and `tests/sdk/test_save_registration.py:121-133` verifies the size and rejects source with the assertion removed.

## Final disposition

All prior findings CR-01/02/03 and WR-01/02/03/04 are fixed. The final review covers current HEAD `7ab1d59e6d1117435098a3c61a6f56b5c23f6e32`; the documentation, rights manifest, and CI-policy bytes reviewed immediately before commit match this revision. **Terminal disposition: clean; no remaining findings.**

---

_Reviewed: 2026-10-27T03:57:09Z_  
_Reviewer: the agent (gsd-code-reviewer)_  
_Depth: deep_
