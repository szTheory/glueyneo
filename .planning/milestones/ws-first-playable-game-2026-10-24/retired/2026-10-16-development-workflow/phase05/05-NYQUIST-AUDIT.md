# Phase 05 Nyquist and Validation Coverage Audit

Audit target: frozen repository HEAD `c7890c7d0c4bb57749c3a988320eefa8c20fd98c`, reviewed 2026-10-14. Plan 05-29's source repairs are at `af5aacf136237c989ba585e6b7366fe3deef23c5`; its focused repair review is clean. This audit reconciles current validation evidence and its integration coverage. It is not a phase pass, a selected-media qualification, or a hardware-truth claim. Private media identities and derived outputs are excluded.

## Current execution result

Plan 05-27 halted before the first post-repair counted observation at C27. Its required owned Debug gate failed 64/65: `qualification_runner` failed `GuideClaimTest.test_claims_appended_after_the_generated_block_are_rejected` because Git reported an incomplete archive before the expected status-claim error. The cause remains UNKNOWN. No diagnostic rerun, repair, C27 execution, or rerun-table change followed. The actual last row is still R20 / stop after 25 with no run / C26; `MAX_RUN_CHUNKS` is 256.

Other recorded results have narrower scope: the owned-state inventory passed; SDK Debug passed 17/17 selected MVS/Z80/storage tests; `qualify_local_boot.py --check-fresh` passed as a dry check only. Plan 05-29's matrix passed 45 cases / 1,440 assertions, and its ASan/UBSan lanes passed owned 65/65 and SDK 51/51 with the documented `runtime_writable_storage` exclusion, at source revision `af5aacf...`. These pass results do not override the later owned Debug failure, start C27, or establish selected-media acceptance.

## Current findings

| ID | Severity | Finding | Owner and acceptance check |
|---|---|---|---|
| NV-01 | RESOLVED | Coverage-summary schema errors and the zero-deliverable legacy classification recorded in the prior audit are no longer present in the current summaries. | Read-only installed `uat.classify-coverage` queries returned `errors: []` for all 23 extant Phase 05 summaries, including 05-07, 05-09, 05-27 and 05-29. The 05-27 failure and unknown C27 observation remain explicitly `present`; classifier syntax does not close the phase. |
| NV-02 | RESOLVED | The active MVS validation denominator and paths had drifted from the configured test inventory. | `ctest --preset sdk-debug -N -L mvs` listed exactly nine tests, matching the MVS case list in `tools/verify_sdk.py` and the current validation map. Old seven-test receipts remain historical and are not current 9/9 evidence. |
| NV-03 | BLOCKER | MEDIA-03/GAME-02 lack an end-to-end selected-user-flow result: the MVS libretro frame/input edge is absent, and the selected app has no observation. | Existing Plan 05-14 owns GNMV frame/input dispatch; 05-15 owns selected pinned-app load/run/input/reject/unload/exit evidence. Keep both requirements Pending until their exact acceptance checks pass after prerequisites. |
| NV-04 | WARNING / UNKNOWN | The original 25-SR-06 archive-inventory failure remains unexplained. A later 1/1 diagnostic did not establish a cause. | Preserve 25-SR-06 as UNKNOWN. Do not claim a fix, exclusion, or closure from a later green run. |
| NV-05 | BLOCKER / UNKNOWN | Plan 05-27 cannot progress from R20/C26 because its required owned Debug gate failed 64/65 on an archive-completeness error before C27. | The halted 05-27 summary is the current stop record. No repeated archive diagnostic or broad test rerun is authorized by this audit. Root-cause ownership is outside 05-27's declared files; resolve through the current phase closeout/readiness owner before resuming. |
| NV-06 | BLOCKER | The segment-3 CPU implementation tests have citation comments, but their central ORACLE/SUBSET rows, source-manifest identity refresh, stop classification, and combined independent review are still owned by 05-28. | Plan 05-28 is blocked by 05-27. Its exact outputs are the rows for every 05-25/05-27 CPU encoding plus the 05-24 MOVEM odd-address case, refreshed manifest, actual last-row classification, and review from RR_BASE `5784c9b`. Keep the evidence closeout open until those are recorded. |

## Current configured MVS inventory

The dry CTest inventory query listed these nine cases:

```text
mvs_synthetic_trace
mvs_media_contract
mvs_import_contract
mvs_import_mutation
mvs_callback_contract
mvs_boot_checkpoint
mvs_attract_predicate
mvs_board_behavior
mvs_import_fuzz_corpus
```

The same nine names are the configured MVS set in `tools/verify_sdk.py`. `05-VALIDATION.md`'s current MEDIA-03 map includes importer contract/mutation/fuzz plus callback paths; its GAME-02 map includes synthetic trace, boot checkpoint, attract predicate, and board behavior. Those are useful synthetic and contract checks. They do not replace a selected guest observation or the pinned-app path. Use registered importer CTest wrappers with their configured executable and mode; generic direct discovery is not the acceptance path.

The current plan 05-29 matrix result is **45 cases / 1,440 assertions across 10 lanes**, including the nine MVS CTests. The exact result and source identity remain in `05-29-SUMMARY.md`; historical seven-case examples in `05-VALIDATION.md` retain their original scope and revision. Do not relabel a historical denominator as the current inventory or infer selected-app acceptance from either count.

## Oracle ancestry and claim limit

The source-verified attract/start predicate is documented in `docs/mvs-media.md`: S1-S6 cite NeoGeo Development Wiki revisions 9321 and 9154, fetched 2026-10-12; S7 cites the cartridge-window mapping in MAME revision `31e52312c59e4d60d70235118bcbccd220f5232e`, also fetched 2026-10-12. `tools/mvs/check_sources.py` re-fetches the exact source rows and checks excerpts/digests. The Plan 05-29 output-3 controls cite S24-S24e at that same MAME revision, fetched 2026-10-13. These provide community-documentation and reference-emulator ancestry, not a primary SNK specification or hardware observation. Existing owned-68000 oracle rows cite the 1992 M68000 Family Programmer's Reference Manual and MC68000 User's Manual Rev. 9.1; however, 05-28 still owns the central ORACLE/SUBSET transcription for the segment-3 encodings added by 05-25/05-27. Their in-test citations are the current local ancestry, not a completed central evidence catalog. None of these oracle records substitutes for the missing selected rerun.

## Requirement-level validation status

| Requirement | Current automated evidence | Missing validation / status |
|---|---|---|
| MEDIA-02 | Generated manifest/layout/limit checks, native MVS load, per-instance lifecycle and behavior controls | Structural native contract only; accepted for its stated profile. It does not authenticate selected media. |
| MEDIA-03 | Importer contract, mutation and fuzz cases; GNMV native-load and callback rejection/recovery checks; importer executable/source identity controls | No selected pinned-app import/load/run/input/unload/exit observation. MVS `retro_run` dispatch is incomplete. Pending. |
| MEDIA-04 | Synthetic error classes, limits and reject-then-valid recovery; bounded generic messages on GNMV load rejection | No actual selected-app error and recovery observation for the required media/archive cases. Pending. |
| GAME-02 | Synthetic boot/checkpoint/predicate/board regressions; Plan 05-29 calendar and output-3 controls; bounded selected-run history through R20/C26 | No accepted selected attract/start predicate after the Plan 05-29 behavior repairs. C27 did not run because Plan 05-27's owned Debug gate failed. Pending. |

The evidence table keeps a synthetic test's result separate from the selected-input requirement it informs. No green contract, matrix, sanitizer, or classifier result closes MEDIA-03, MEDIA-04, or GAME-02.

## Coverage and handoff graph

The current installed coverage query classified 23 summaries with no schema errors. The 05-27 entry has a passing boundary-record check, a failed owned Debug check, and an unknown C27 qualification; its coverage remains `present` with human judgment. The 05-29 entry keeps MEDIA-03 and GAME-02 coverage `present` for the production-identity and synthetic output-3 controls. Its matrix result is auto-covered only as a matrix deliverable. This is correct partial coverage, not a phase acceptance signal.

The installed Phase 05 plan index reports no ready plans. The intended dependency chain, currently blocked at 05-27, is 05-27 → 05-28 → 05-13 → 05-14 → 05-15 → 05-16 → 05-17. Plan 05-27 is halted before C27, so 05-28 cannot transcribe/review the actual continuation, and 05-13 cannot consume the unchanged R20/C26 row. Existing ownership remains:

- 05-14: native/libretro MVS frame and Select/Start input bridge.
- 05-15: selected pinned-app load/run/input/error/unload/exit evidence.
- 05-16 and 05-17: hosted MVS receipt, public review and publication-bound evidence after the selected path prerequisites.

The 05-27 archive failure names `tools/verify_playable.py` and `tests/tools/test_verify_playable.py` as outside that plan's declared files. The plan halt preserves this boundary. The cause is UNKNOWN; do not invent a repair, rerun the named archive test, increment C, manufacture C27/C35, or treat the prior 05-29 gates as a current aggregate pass. The current `STATE.md` still describes 05-27 as executing; reconcile that tracking record at phase closeout because it conflicts with the halted summary and empty ready-plan index.

## Preserved archive evidence boundary

25-SR-06 remains **UNKNOWN**. Its historical failing case is `ConsumerInputTest.test_tracked_receipt_must_match_its_committed_inventory`; its later single passing diagnostic did not explain the earlier failure. The 05-27 failure is a separately recorded failure in `GuideClaimTest.test_claims_appended_after_the_generated_block_are_rejected`. Both reached an archive-completeness error before the test's expected rejection, but there is no evidence proving a shared cause. Do not collapse the cases, add exclusions, narrow assertions, or turn a later pass into a root-cause claim.

## Checks performed for this audit

- Read the active PROJECT, METHODOLOGY, workstream REQUIREMENTS/ROADMAP/STATE, Phase 05 plans and summaries, current gap ledger, integration report, Nyquist audit and validation map.
- Ran the installed `uat.classify-coverage` query on all 23 extant Phase 05 summaries; all returned `errors: []`.
- Ran `ctest --preset sdk-debug -N -L mvs` as an inventory-only query; it listed nine MVS cases. No CTest test body ran.
- Queried the installed Phase 05 plan index; it reports `ready_plans: []` and 05-28/05-13..17 blocked behind 05-27.
- Reviewed the 05-27 and 05-29 summaries and their bound evidence. No implementation test, archive diagnostic, private selected-media operation, RetroArch launch, selected guest qualification, or hosted action was performed by this audit.
