# Phase 05 Nyquist and Validation Coverage Audit

Audit target: frozen source `bd8736b1b0e06ea25392916d1c58d6c0ea090ab5`, workstream `first-playable-game`. This is a planning/evidence audit; it is not a claim that the phase or its selected-media requirements are complete. Private input identities, paths, media bytes, and guest-specific details are intentionally excluded.

## Finding summary

| ID | Severity | Finding | Owner and acceptance check |
|---|---|---|---|
| NV-01 | WARNING | The summary coverage classifier does not give a complete, uniformly valid requirement map: one legacy summary has zero classified cases, and one current-format summary has an invalid `verification.kind`. | Recovery plan 05-29: make the affected evidence parse under the installed schema and keep selected-app uncertainty represented as `present`/human judgment. Re-run `uat.classify-coverage` on each changed summary and confirm no errors and no accidental auto-coverage of pending requirements. |
| NV-02 | WARNING | Active validation recipes and recorded test denominators have drifted from the frozen CTest inventory. Several recorded 7-test MVS commands are historical, while the current inventory is 9 tests. Some requirement recipes omit relevant current test names. | Recovery plan 05-29: reconcile active map commands and exact denominator with `tools/verify_sdk.py` and `ctest --preset sdk-debug -N -L mvs`; retain dated old receipts as historical and label their revision/scope. Confirm there are exactly 9 configured MVS cases and that matrix inventory matches them. |
| NV-03 | BLOCKER | MEDIA-03 and GAME-02 remain without end-to-end selected-user-flow validation: synthetic tests prove contracts, but MVS `retro_run` still reaches the fixture-only frame API and the selected pinned-app path is unobserved. | Existing owners 05-14 and 05-15. 05-14 must test GNMV load → MVS frame/input callbacks; 05-15 must execute selected-app load/run/input/unload/exit under its exact precondition. Keep requirements Pending until their acceptance evidence exists. |
| NV-04 | WARNING | The first archive-inventory regression failure (25-SR-06) remains unexplained. Later passing runs do not identify its cause and do not justify a fix claim. | Keep UNKNOWN in 05-29/review ledger unless the original failure is reproduced and root-caused with a discriminating regression. The retained regression should still pass in focused verification; a pass alone does not close the historical unknown. |
| NV-05 | BLOCKER | The demand-loop scheduler cannot progress from its current halted state by executing the pending plans unchanged. | Recovery graph in 05-INTEGRATION.md: retain 05-26 halted, perform 05-29 recovery, revise pending 05-27 to resume actual C26 with C27–C50 (24 remaining slots), then 05-28. Do not synthesize C35 or reset the counter. 05-13 is gated by the last rerun row and cannot start from R20/C26. |

## Classifier coverage

Ran the installed classifier for each of the 21 existing Phase 05 summaries:

```text
node <installed-gsd-core>/bin/gsd-tools.cjs query uat.classify-coverage --summary <summary-path> --ws=first-playable-game
```

Five summaries report `all_auto_covered=true` (05-12, 05-18, 05-19, 05-24, 05-26). Fifteen current-format summaries retain `present` coverage, which is appropriate for partial work, human judgments, or unresolved selected behavior; it is not itself a failure. One summary, 05-07, is legacy mode with `total=0`, so the classifier cannot measure its requirement coverage. Its narrative explicitly says GAME-02 remains Pending; do not infer closure from plan-level metadata.

05-09 has one schema error: D3 uses `verification[0].kind: command`, which the installed schema rejects. Its local negative-control command passed, but the entry also has `human_judgment: true` and records that actual pinned-app behavior was not observed. Repair the kind to a supported value that reflects the evidence type, retain that judgment, and keep the app-flow coverage `present`/unknown. A schema correction must not convert this row into selected-app proof.

05-09's summary frontmatter includes `requirements-completed: [MEDIA-02, MEDIA-03, MEDIA-04]`, while its narrative and canonical Phase 05 REQUIREMENTS/STATE keep MEDIA-03 and MEDIA-04 pending. Treat the frontmatter as plan metadata, not authoritative requirement closure; reconcile active status and wording in the current requirement/validation ledger without erasing historical evidence.

## Current test inventory and stale denominators

The frozen SDK-debug CTest inventory (`ctest --preset sdk-debug -N -L mvs`) lists these nine cases:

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

`tools/verify_sdk.py`'s exact MVS case list matches that inventory. The current denominator is 9. Existing seven-case receipts in `05-VALIDATION.md` accurately describe their historical test selection/revisions, but they are stale as a statement of the full current MVS inventory and cannot be used as current 9/9 evidence. Label them historical; record new focused results at the actual tested revision.

The active requirement map needs a path/name reconciliation:

- MEDIA-03 currently lists importer, mutation, callback, and `libretro_callback` checks. Add or explicitly disposition the current `mvs_import_fuzz_corpus` case where relevant, and keep the manual selected-app observation separate from generated-input tests.
- GAME-02 currently points to `mvs_synthetic_trace` and `mvs_boot_checkpoint`; include the current `mvs_attract_predicate` contract where it is relevant, while stating that these synthetic tests do not qualify the selected guest.
- `05-VALIDATION.md` contains older 7/7 sanitizer and matrix examples. They are not evidence for the current 9-case denominator or for the selected app. Preserve their provenance, then record exact current test names rather than using a broad `-R '^mvs_'` result as if it were a requirements verdict.

The importer Python tests are configured through CTest wrappers that pass required `--importer` and `--mode positive|mutation` arguments. Direct generic discovery or calling the harness without its configured mode is command misuse and yields synthetic setup failures; it is not a repository defect. Use the registered `mvs_import_contract` and `mvs_import_mutation` tests. The generic-discovery failures and the earlier CTest regexp that selected no tests are not product regressions and must not be entered as such.

## Requirement-level validation status

| Requirement | Current automated evidence | Missing validation / status |
|---|---|---|
| MEDIA-02 | Generated manifest, structural layout/limits, native load and per-instance behavior checks | Structural contract only; selected identity is outside this claim. Requirement remains at its canonical accepted status. |
| MEDIA-03 | Selected importer contract/mutation tests and GNMV callback load/rejection tests | No complete selected pinned-app import/load/run/input/unload/exit observation; adapter MVS frame dispatch is unfinished in 05-14. Pending. |
| MEDIA-04 | Distinct structural error classes, limits, recovery, and generated callback rejection/reload cases | Selected content identity and complete actual-consumer error path remain unqualified. Pending. |
| GAME-02 | Synthetic guest/checkpoint and predicate unit/integration cases; bounded selected-run evidence is recorded | No accepted selected attract/start predicate. Current shared loop remains halted at R20/C26. Pending. |

The mapping must distinguish a useful synthetic test from an acceptance test for the selected input. No green synthetic rerun or app-independent callback test closes MEDIA-03, MEDIA-04, or GAME-02.

## Scheduler and handoff audit

- 05-26 is explicitly `halted` with `Routing: replan-required (WR-01)`. Its recorded repair is limited to WR-02; WR-01 remains open. The shared loop's last row is `stop after 25 (R20, no run)` at C26. The existing output-3 implementation attempt was withdrawn because it conflicts with an existing MVS test expectation. No selected guest rerun followed that row.
- Existing 05-27 requires the missing 05-25 R23 handoff at C35 and a 05-26 `Routing: continue` summary. Neither exists. Its precondition cannot be satisfied by the current history. Preserve that historical absence; revise the pending plan only after a recovery stop is produced.
- 05-28 depends on 05-27, so it cannot classify or independently review a result before the revised 05-27 completes.
- 05-13 depends on 05-28 and reads the final row of the shared rerun table. Its accepted branches are specific handoffs/completion outcomes; R20/C26 is not one. Do not run it, or mark it not-required, from the current row.
- Correct recovery is one 05-29 plan after a fresh whole-phase verifier and reconciled gap ledger, followed by a pending-plan revision of 05-27 to resume at C26 and use only C27–C50. Keep 05-28 afterward. This retains the total C50 bound and 24 remaining slots and preserves all prior halted records. A behavior-changing repair must reserve its confirmation run inside those slots.
- Once the actual shared loop yields a qualifying 05-13 handoff, execute the existing 05-13 → 05-14 → 05-15 dependency chain. Plan 05-14 already owns the native adapter bridge; do not add a duplicate bridge repair.

## 25-SR-06 evidence boundary

`25-SR-06` remains **UNKNOWN**: the original archive-inventory regression failure was not explained. Subsequent passing focused or broad runs show only that those reruns passed; they do not establish why the first run failed or what fixed it. Preserve the no-fix claim unless a reproduction/root-cause and discriminating regression are obtained. Current focused test passes, if any, are current-run verification only.

## Checks performed for this audit

- Verified `HEAD` equals `bd8736b1b0e06ea25392916d1c58d6c0ea090ab5`.
- Ran `node .../gsd-tools.cjs query uat.classify-coverage` on all 21 Phase 05 summaries; inspected detailed results for 05-07, 05-09, and 05-26.
- Ran `ctest --preset sdk-debug -N -L mvs`; confirmed 9 registered MVS tests.
- Inspected the `tools/verify_sdk.py` exact MVS inventory, Phase 05 validation map and requirement state, halted 05-26 record, pending 05-27/05-28/05-13 dependencies and preconditions, and 05-14/05-15 existing ownership.
- No runtime test suite, private selected-media operation, frontend launch, guest qualification, or hosted action was performed by this audit.
