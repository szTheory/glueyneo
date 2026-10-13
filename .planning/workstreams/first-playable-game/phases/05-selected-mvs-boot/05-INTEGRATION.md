# Phase 05 Cross-Module Integration Audit

Audit target: frozen source `bd8736b1b0e06ea25392916d1c58d6c0ea090ab5` in workstream `first-playable-game`. This report follows the current Phase 05 requirement state and distinguishes connections that are structurally present from user-visible behavior that remains unfinished. It makes no claim that GAME-02, MEDIA-03, or MEDIA-04 is complete.

## Result

The selected-media path is connected from the importer through the native MVS loader and bounded qualifier. The live frontend load path also reaches `gn_load_mvs`. The current frontend frame path then calls `gn_advance_frame`, which rejects the MVS profile; therefore a selected bundle can load but cannot yet execute through `retro_run`, and frontend input is not delivered to MVS. This is a **BLOCKER** for the selected RetroArch flow. It is already owned by pending plans 05-14 and 05-15, so it is not a new repair request. Phase 04's accepted GNFX fixture path remains in its existing scope.

## Connection trace

| Expected connection | Evidence at frozen source | Status | Owner / acceptance check |
|---|---|---|---|
| Selected archive inputs → bounded importer → normalized GNMV bundle | `tools/mvs/mvs_import.c`: `main` dispatches `--selected` to `mvs_import_selected_memory`, then publishes the normalized bundle. Generated-input contract and mutation tests exercise this route through configured CTest wrappers. | WIRED structurally | Existing MEDIA-03/04 work. Preserve failure classes and valid-import recovery; use the configured `mvs_import_contract` and `mvs_import_mutation` CTest entries. |
| Local qualification wrapper → importer → native qualifier → manifest load → bounded MVS execution → attract/start predicate | `tools/mvs/qualify_local_boot.py` invokes the selected importer and `mvs_qualify`; `tools/mvs/mvs_qualify.c` calls `gn_load_mvs`, then `gn_run_mvs` and the sourced predicate path. The latest recorded selected execution did not establish the predicate; the demand loop stopped at R20/C26. | WIRED, outcome incomplete | GAME-02 remains Pending. Recovery must preserve the current stop and require a fresh, bounded result; no budget increase or inferred success. |
| Libretro GNMV load → native MVS instance | `src/libretro/libretro_core.c:131-189` parses a GNMV bundle and calls `gn_load_mvs`; native MVS ownership and load are implemented in `src/instance.c`. Callback tests cover load rejection/recovery with generated fixtures. | WIRED structurally | Pending actual-app evidence in 05-15. Generated callback tests do not establish selected-media app behavior. |
| Libretro `retro_run` → MVS frame execution and frontend input → MVS input state | `src/libretro/libretro_core.c:233-257` routes every run through `gn_advance_frame`; `src/instance.c:1960` rejects non-fixture profiles. The adapter does not yet route joypad input to `gn_set_mvs_inputs` or MVS frames to `gn_run_mvs`. Existing `tests/mvs/test_mvs.c` callback group tests load/unload/recovery but does not run a loaded MVS instance through `retro_run`. | **BROKEN — BLOCKER** | Already owned by 05-14. Acceptance: callback-level test loads generated GNMV, drives a run, proves one documented MVS frame advances through the MVS API, checks Select/Start input mapping and safe black-frame callback, and checks the generic progress log behavior. Do not add a duplicate repair plan. |
| Completed native/frontend bridge → selected pinned-app import, run, input, unload, exit | Existing generated smoke checks validate pre-launch input shapes and callback contracts. The selected app flow remains unknown; it is agent-runnable after the native and adapter preconditions, under METHODOLOGY's automated checkpoint preflight. | **BROKEN — BLOCKER** for the full user flow | Already owned by 05-15 after its exact precondition. Acceptance: use the functioning pinned app setup and record load, stable presentation, input response, unload, and normal exit without adding private identity/media data to tracked evidence. |

## Requirement integration map

| Requirement | Integration path | Status | Issue / boundary |
|---|---|---|---|
| MEDIA-02 | `gn_mvs_manifest` → `gn_load_mvs` → per-instance MVS state and generated contract tests | WIRED | Current structural contract is accepted. It does not authenticate a selected cartridge or BIOS revision. |
| MEDIA-03 | selected importer → GNMV → libretro MVS load → frontend run | PARTIAL; end-to-end path **BROKEN** | Import and native load are connected. MVS `retro_run` currently dispatches to the fixture-only frame API, and actual pinned-app observation is outstanding. Pending owners: 05-14/05-15. |
| MEDIA-04 | importer/parser error classes → wrapper tokens → libretro load diagnostics and recovery | PARTIAL | Synthetic structural failures and reject-then-valid recovery are covered. Selected-pair identity/compatibility and complete actual-consumer error behavior remain unqualified. Do not turn a successful synthetic rerun into selected identity evidence. |
| GAME-02 | selected import → native load/run → source-qualified attract/start predicate | WIRED technically; acceptance flow **BROKEN/INCOMPLETE** | The selected run has not reached the accepted predicate. Last shared demand-loop stop is R20 at C26; latest status is not success. Preserve Pending until the requirement's bounded and repeatability criteria are met. |
| API-05 (Phase 04 contract) | public fixture → `gn_advance_frame` → frontend fixture frame | WIRED within accepted fixture scope | MVS rejection does not invalidate the accepted Phase 04 fixture contract. It does expose the planned missing MVS adapter bridge in 05-14. |
| HOST-02 (Phase 04 app fixture) | Phase 04 GNFX fixture → pinned frontend smoke | Existing accepted scope | It is not evidence for selected MVS load/run/input. Do not expand its receipt to cover MEDIA-03. |

No unowned cross-module orphan was found in the selected importer/native-load path. The missing frontend MVS run/input edge is a known, explicitly planned deliverable, and the selected guest predicate remains a separate unresolved requirement. Sound-CPU integration is demand-gated by the current loop and is not an orphan defect absent an observed handshake demand.

## Recovery and dependency DAG

Keep historical halted records intact. The 05-26 summary remains `halted` with `Routing: replan-required (WR-01)`. Do not manufacture the absent 05-25 R23/C35 handoff or rewrite the R20/C26 row.

Recommended sequence after the required fresh whole-phase verifier and reconciled gap ledger:

```text
fresh verifier + reconciled gap ledger
                  │
                  ▼
05-29 recovery plan: actionable repository fixes + focused independent review
                  │
                  ▼
revise pending 05-27: resume actual shared counter at C26; continue only C27..C50
                  │
                  ▼
05-28: classify the actual stop and perform its independent review
                  │
                  ▼
05-13 only if the last rerun-table row satisfies its exact guest precondition
                  │
                  ▼
05-14 MVS frontend frame/input bridge → 05-15 actual pinned-app flow
```

05-29 should cover WR-01's freshness/custom-importer gate, the R20 output-3 test-ownership conflict, the actionable coverage/schema/path reconciliation, and a focused independent review. Preserve 25-SR-06 as UNKNOWN unless the original failure is explained with evidence; green reruns are not a fix claim. Revise the *pending* 05-27 entry to use the observed C26 state and the remaining 24 counter slots, including any required post-repair confirmation inside that bound. Do not reset/rebase C or edit the halted 05-26 history. Keep 05-28 dependent on the revised 05-27 and make it classify the actual last row. 05-13's precondition reads the last rerun row; the present R20/C26 row does not qualify, so it must not run until the revised loop yields one of its explicitly accepted handoffs. After that, retain 05-14 then 05-15 ownership for the adapter and actual app checks.

## Acceptance boundary

- Current frontend GNMV loading is a proven structural link; current MVS `retro_run` is not wired to execute MVS.
- Synthetic importer, callback, and native qualifier tests do not establish selected-app behavior or GAME-02.
- Phase 04 fixture acceptance remains unchanged.
- No GAME-02, MEDIA-03, or MEDIA-04 completion claim is made by this audit.
