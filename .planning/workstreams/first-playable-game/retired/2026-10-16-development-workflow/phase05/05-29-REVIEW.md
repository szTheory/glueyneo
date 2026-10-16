---
phase: 05-selected-mvs-boot
reviewed: 2026-10-14T00:59:16Z
depth: deep
files_reviewed: 18
files_reviewed_list:
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-07-SUMMARY.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-09-SUMMARY.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-VALIDATION.md
  - docs/evidence-schema.md
  - docs/mvs-media.md
  - docs/ownership-and-errors.md
  - docs/rights-inventory.md
  - docs/testing.md
  - src/instance.c
  - src/sdk_private.h
  - tests/mvs/test_mvs.c
  - tests/mvs/test_mvs_qualification.py
  - tests/sdk/test_evidence.py
  - tests/sdk/test_matrix_evidence.py
  - tools/mvs/check_sources.py
  - tools/mvs/qualify_local_boot.py
  - tools/sdk_evidence.py
  - tools/verify_sdk.py
findings:
  critical: 0
  warning: 0
  info: 0
  total: 0
status: clean
review_scope:
  base: a3f30e00580666fdc95dfca5a9eedee64217cadd
  head: af5aacf136237c989ba585e6b7366fe3deef23c5
  base_tree: 1eb84a59f22055b1735d0449e050eb55361c51a7
  head_tree: 4b548a3850ead81c92f0200d9db16a3fae3dda71
  diff_command: git diff --binary --full-index BASE HEAD
  diff_bytes: 123545
  diff_sha256: c8c2bf10f02b60097ad98d0a922ccf1545405469724bb824b24119953658c2ec
---

# Phase 05: Focused Repair Re-Review

**Reviewed:** 2026-10-14T00:59:16Z  
**Depth:** deep  
**Files Reviewed:** 18  
**Status:** clean

## Summary

I independently reviewed only the committed diff `a3f30e00580666fdc95dfca5a9eedee64217cadd..af5aacf136237c989ba585e6b7366fe3deef23c5`. The full-index binary diff is 123,545 bytes with SHA-256 `c8c2bf10f02b60097ad98d0a922ccf1545405469724bb824b24119953658c2ec`; base and head tree hashes are recorded above. The scope contains 18 paths. All uncommitted worktree changes were excluded. Since `docs/rights-inventory.md` has a separate worktree edit, I reviewed its committed head version. `git diff --check BASE HEAD` passed.

No unresolved finding remains in this repair diff. CR-01 (production importer identity), WR-01 (positive calendar commands 4–11), and CR-02 (SDK MVS importer identity before CTest) remain closed. The new SDK producer path removes the platform-configured importer before incremental build and fails if the build does not recreate it. Its regression starts with a same-path substitute and verifies the path is absent during the build and contains rebuilt bytes afterward. The suite matrix calls this build before capturing source/artifact identity, while the CTest before/after mutation control remains.

No tests were run, as instructed. I inspected changed source, tests and contracts, including the exact head version of planning evidence. Historical passes are treated as recorded evidence, not fresh results. No selected-media qualification, app launch, counted run, hosted action, archive diagnostic, or private-media inspection was performed.

## Findings

No Critical, Warning, or Info findings.

## Prior Finding Dispositions

- **CR-01 — resolved:** `ensure_fresh_qualifier()` at `tools/mvs/qualify_local_boot.py:583-606` removes the configured importer before rebuilding and binds freshness to its production path and digest. Selected qualification, `--check-fresh`, and each negative-control import verify those bytes. Same-path mutation controls cover the selected entrypoint (`tests/mvs/test_mvs_qualification.py:448-495`), check-fresh (`515-547`), and negative controls (`549-622`). A mocked freshness string alone is rejected (`497-513`). Synthetic importer handling returns with an explicit synthetic scope before native qualification (`tools/mvs/qualify_local_boot.py:670-673`).
- **WR-01 — resolved:** `tests/mvs/test_mvs.c:1884-1919` tests every command 4–11 from stopped TIME SET state, checks the resumed clock and TP, and advances emulated time. Commands 12–14 have direct no-op/stopped-counter checks at lines 1837–1882. Reset/isolation coverage and the existing field-wise calendar comparison helper remain.
- **CR-02 — resolved:** `ensure_debug_build()` now unlinks the platform-configured importer after configuring and before the incremental build, errors if removal fails, and errors if the build does not recreate the importer (`tools/verify_sdk.py:252-262`). `suite_matrix()` invokes it before `current_identity()` captures the artifact digest (`1105-1112`). The pre-capture regression at `tests/sdk/test_matrix_evidence.py:239-262` checks a preexisting same-path substitute is absent while the mocked build recreates the artifact. The separate during-CTest mutation test remains at lines 336–350. Generated CTest path binding and before/after artifact/source identity checks remain in `tools/verify_sdk.py:377-419, 453-465`. This closes the reviewed pre-capture self-certification gap for the configured build flow.

## Evidence and Control Review

- **Complete source IDs and duplicates:** `tools/mvs/check_sources.py:26-49, 132-156` parses IDs including suffixes, detects duplicate exact IDs and requires the exact requested IDs. `tests/mvs/test_mvs_qualification.py:681-706` covers suffix-only substitution, absent IDs and duplicates while the source digest/excerpt checks remain. No issue found.
- **Importer/zlib closure, identity, stale/dirty controls and compatibility:** `tools/sdk_evidence.py:29-50, 419-435, 515-575` hashes the importer artifact and complete importer/CMake/zlib source, header and license closure, recording dirty-source status. Tests cover stale closure and dirty zlib changes (`tests/sdk/test_evidence.py:144-161`; `tests/sdk/test_matrix_evidence.py:264-334`). Legacy non-MVS identities may still omit the optional MVS proof, with an explicit acceptance control at `tests/sdk/test_evidence.py:135-142`. The measured baseline flow and its source identity semantics are unchanged. No issue found.
- **CTest execution and inventory:** Generated registration is required to bind all three importer-bearing tests to one exact configured binary path. The exact nine active MVS tests remain: `mvs_synthetic_trace`, `mvs_media_contract`, `mvs_import_contract`, `mvs_import_mutation`, `mvs_callback_contract`, `mvs_boot_checkpoint`, `mvs_attract_predicate`, `mvs_board_behavior`, and `mvs_import_fuzz_corpus`. The collector checks the exact names and denominator. No issue found.
- **Output 3:** The implementation and tests retain the bounded S24 ancestry from `neogeo.cpp`, `74259.cpp`, and `ng_memcard.cpp`: address-selected value independent of write data, odd-lane and mirror behavior, reset/reload and instance isolation. The unsupported neighboring output/even-lane cases remain faults, and save-RAM nonmutation is checked. No issue found.
- **Archive case 25-SR-06:** The phase ledger and validation retain the one named diagnostic, no established cause, and UNKNOWN status. There is no exclusion, narrowed assertion or speculative fix. I did not rerun it.
- **Coverage, status and budget:** 05-07 and 05-09 coverage/status schemas reconcile without false acceptance; GAME-02 and MEDIA-03/04 remain pending. The shared rerun table remains byte-identical to the base version (10,243 bytes; SHA-256 `e924fcc608fbf03e175b86926822d5757b222e66e4a543d0800d47cbbb466614`). The stop at R20/C26 remains, and `MAX_RUN_CHUNKS` remains 256. Security audit counts are treated as point-in-time only, not closure evidence. No issue found.

## Routing Recommendation

Clear the focused 05-29 repair-review gate: no Criticals, repair regressions, or gate-weakening Warnings remain in this exact diff. This review does not establish selected-media qualification or phase completion; R20/C26 and the recorded pending requirements remain phase-level open items. No unresolved blocker requires an out-of-scope change.

_Reviewed: 2026-10-14T00:59:16Z_  
_Reviewer: gsd-code-reviewer (final fresh-context focused re-review)_  
_Depth: deep_

## Documentation Scope Addendum (2026-10-14T01:08:46Z)

I separately reviewed the post-code documentation worktree delta against code revision `af5aacf136237c989ba585e6b7366fe3deef23c5`; it is outside the committed code diff and does not change the exact code-scope metadata above. The three reviewed paths are `docs/rights-inventory.md`, `05-GAP-LEDGER.md`, and `05-VALIDATION.md`. Their full-index diff from that code revision is 12,676 bytes, SHA-256 `2cd086c7516ab1f87fc221a999d5bccbfc97d96982e44d4f9348789291e34db8`. `git diff --check` passed for those paths. I did not run tests or qualification commands.

The rights inventory rows at `docs/rights-inventory.md:88-89` match the test files byte-for-byte: `test_mvs.c` is `beeb137d93fccdfa6b50a18c7e08e249bf0d7d6c964519c6cb913733d59e3e81`, and `test_mvs_qualification.py` is `ea85f0a266e17302e5fba3a3e488a5952e4d3fa5dff50cb2b041c79d457c7090`. Both hashes match the worktree files and `git show` at source revision `73fb534a133fc1db73c95b6cd33cda9e2ad5f010`; neither test file changes between that revision and `af5aacf`. The inventory labels them affirmative MIT test sources and describes only original synthetic tests, so the updated source binding is accurate.

The ledger now labels its earlier no-execution command as the plan-start snapshot and explicitly supersedes it with the dated execution disposition (`05-GAP-LEDGER.md:83-102`). That disposition keeps the eight repairs scoped to their stated evidence, preserves archive case 25-SR-06 as UNKNOWN after its one diagnostic, and routes to the revised 05-27 recovery plan. The validation record (`05-VALIDATION.md:1382-1395`) binds its recorded gates to `af5aacf`, states that no selected-media qualification, app, hosted action, private-media inspection, or counted rerun occurred, and preserves R20/C26 with the next counted observation at C27 within C27-C50. I treated these as documented historical results and did not independently rerun them.

The current requirements still mark MEDIA-02 complete and MEDIA-03, MEDIA-04, and GAME-02 pending; the disposition does not imply selected-media acceptance or phase completion. No documentation finding remains, and no unresolved blocking finding requires an out-of-scope change. Routing remains **continue** to the revised 05-27 recovery plan; the focused 05-29 review gate is clear.

