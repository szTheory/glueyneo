# Phase 05 Cross-Module Integration Audit

Audit target: frozen repository HEAD `c7890c7d0c4bb57749c3a988320eefa8c20fd98c` in workstream `first-playable-game`, reviewed on 2026-10-14. The implementation repairs from Plan 05-29 are at source revision `af5aacf136237c989ba585e6b7366fe3deef23c5`; Plan 05-29's recorded closeout is `7f8af411057661e00606bdf9e8d2133897d08dfa`, and the current state record is `1971f14fd6815747e4f51cc2f7f710eedf7bc2e2`. This audit checks the integration edges and their evidence. It does not establish GAME-02, MEDIA-03, MEDIA-04, or original-silicon behavior.

## Current execution closeout — 2026-10-14

Plan 05-29 completed its eight bounded repairs and its focused independent repair review recorded 0 Critical, 0 Warning, and 0 Info findings. It bound production importer use to the configured rebuilt executable and source closure, corrected the calendar/output-3 controls, and reconciled the current validation map. Those changes did not include a selected-media qualification, app launch, hosted run, or guest rerun.

Plan 05-27 recorded the actual E4 recovery boundary at R20/C26, then halted before C27. Its required owned Debug gate failed 64/65: `qualification_runner` failed `GuideClaimTest.test_claims_appended_after_the_generated_block_are_rejected` because Git archive completeness failed before the expected status-claim rejection. The cause is UNKNOWN. No diagnostic rerun, code change, C27 qualification, or rerun-table update followed. Inventory passed; SDK Debug passed 17/17 selected MVS/Z80/storage tests; `qualify_local_boot.py --check-fresh` passed as a dry freshness check only. The earlier Plan 05-29 matrix result (45 cases / 1,440 assertions) and sanitizers (owned 65/65; SDK 51/51 with the documented `runtime_writable_storage` exclusion) remain evidence at source revision `af5aacf...`; they do not make the later failed owned Debug gate green or establish selected-media behavior.

The shared rerun table is still byte-identical to its recorded base: last row R20, stop after 25 with no run, C26; `MAX_RUN_CHUNKS` remains 256. The earlier 25-SR-06 failure in `ConsumerInputTest.test_tracked_receipt_must_match_its_committed_inventory` is a separate preserved UNKNOWN. No evidence explains either archive-completeness failure, and a later passing run does not resolve either one.

| Current cross-module gate | Recorded result | What it establishes |
|---|---|---|
| Owned CPU Debug | **FAIL, 64/65** in 05-27; named archive-completeness failure above | The required pre-C27 gate did not pass; the guest loop did not resume. |
| Owned-state inventory | PASS: 30 fields, 10 compiled sources, zero runtime mutable globals or callback-owner mutation | Recorded source/state inventory only. |
| SDK Debug selected tests | PASS, 17/17 MVS/Z80/storage tests | Synthetic SDK and board regressions; no selected guest or RetroArch acceptance. |
| Qualifier freshness | PASS for `--check-fresh` | Dry freshness only; no importer execution or guest observation. |
| Plan 05-29 matrix | PASS, 45 cases / 1,440 assertions at `af5aacf...` | Prior source-bound matrix evidence; not a C27 observation or an all-gates pass after 05-27. |
| Plan 05-29 ASan/UBSan | PASS, owned 65/65 and SDK 51/51, with the documented storage exclusion | Prior source-bound sanitizer evidence; the excluded lane remains disclosed. |

The installed phase-plan index for Phase 05 reports `ready_plans: []`; 05-28 and 05-13 through 05-17 remain incomplete behind 05-27. `STATE.md` still says 05-27 is executing, which conflicts with the halted 05-27 summary and the empty ready-plan index. This audit follows the halted summary and does not edit tracking state.

## Connection trace

| Expected connection | Evidence at frozen source | Status | Owner / acceptance check |
|---|---|---|---|
| Selected archives → bounded importer → normalized GNMV bundle | `tools/mvs/mvs_import.c` dispatches `--selected` to `mvs_import_selected_memory`; `tools/mvs/qualify_local_boot.py` rebuilds/checks the configured importer, invokes it, and passes its bundle to `mvs_qualify`. The generated importer contract/mutation/fuzz cases exercise synthetic inputs. | WIRED structurally | MEDIA-03 remains pending. Plan 05-29 proves production executable/source identity, not selected-pair identity or app behavior. |
| Normalized bundle → native MVS load and bounded guest qualifier | `tools/mvs/mvs_qualify.c` parses the bundle, calls `gn_load_mvs`, then `gn_run_mvs` up to `MAX_RUN_CHUNKS` and checks the source-qualified attract/start predicate. The actual shared loop remains at R20/C26; Plan 05-27 halted before its counted C27 resume observation. | WIRED technically; outcome blocked/incomplete | GAME-02 remains pending. The owned Debug failure must be resolved through the current closeout/readiness owner before a guest observation can resume. No new plan is authorized by this audit. |
| Segment-3 CPU test citations → central ORACLE/SUBSET/source inventory | 05-25/05-27 added owned-CPU behavior and citation comments. Plan 05-28 is still blocked and owns the corresponding `tests/owned_cpu/ORACLE.md` and `experiments/owned_cpu/SUBSET.md` rows, source-manifest refresh, actual stop classification, and combined independent review. | **BROKEN — BLOCKER** for evidence closeout | 05-28 after 05-27. Do not describe the segment-3 oracle transcription or combined review as complete. |
| Libretro GNMV load → native MVS instance | `src/libretro/libretro_core.c:138-189` parses the GNMV header/regions, creates an instance, calls `gn_load_mvs`, and emits bounded load/rejection messages. `src/instance.c:1517` owns native MVS loading. Callback tests cover generated load rejection and recovery. | WIRED structurally | MEDIA-03/04 acceptance still needs the actual selected-app path in 05-15. |
| Libretro `retro_run` → MVS frame execution and frontend input → MVS input state | `src/libretro/libretro_core.c:233-257` polls only the Right direction and unconditionally calls `gn_advance_frame`. `src/instance.c:1977` returns `GN_STATUS_UNSUPPORTED_PROFILE` unless the loaded profile is the public fixture. The adapter never calls `gn_run_mvs` or an MVS input API. On this path it sends a NULL video frame and returns. | **BROKEN — BLOCKER** | Plan 05-14 owns the bridge. Its callback acceptance must load a generated GNMV, advance one documented MVS frame, map Select/Start, and check safe frame/log behavior. Do not duplicate this repair. |
| Completed MVS adapter → selected pinned RetroArch load/run/input/unload/exit | Phase 04's accepted app receipt covers the GNFX fixture only. There is no selected-MVS app receipt; the frame/input bridge is not yet implemented, so the app cannot complete the selected flow. | **BROKEN — BLOCKER** | Plan 05-15 owns the selected app observation after 05-14 and its exact precondition. Keep private media identities and derived output local. |
| MVS rejection/error → recovery in the consumer | Importer and callback tests exercise synthetic malformed/unsupported inputs and reject-then-valid recovery. `retro_load_game` maps load failures to fixed generic messages and unloads a failed native instance. The selected app's distinct user-visible errors and recovery have not been observed. | PARTIAL; E2E path **BROKEN — BLOCKER** | MEDIA-04 remains pending; Plan 05-15 owns actual-app malformed-load rejection and clean exit evidence. |

## Requirements integration map

| Requirement | Integration path | Status | Issue / boundary |
|---|---|---|---|
| MEDIA-02 | `gn_mvs_manifest` → `gn_load_mvs` → per-instance normalized MVS state; generated structural and lifecycle tests | WIRED / Complete | Contract is accepted for the documented profile and limits. It does not authenticate selected media or qualify a game/BIOS pair. |
| MEDIA-03 | selected importer → GNMV → native MVS load → libretro MVS frame/input → pinned app | PARTIAL; end-to-end path **BROKEN — BLOCKER** | Importer and load edges exist. The adapter frame/input edge is absent (05-14); selected app observation is absent (05-15). |
| MEDIA-04 | importer/parser error classes → wrapper diagnostics → libretro load rejection/recovery | PARTIAL; selected consumer path **BROKEN — BLOCKER** | Generated structural failures and recovery controls exist; selected-app error display/recovery remains unobserved (05-15). |
| GAME-02 | selected import → native MVS guest run → source-qualified attract/start predicate → reconciled CPU/source evidence | PARTIAL; acceptance **BLOCKED — BLOCKER** | Last demand row is still R20/C26. The first required post-05-29 C27 observation did not run because the owned Debug gate failed. Plan 05-28's segment-3 ORACLE/SUBSET transcription and combined review are also still pending. No selected predicate was accepted. |
| API-05 (Phase 04) | GNFX fixture → `gn_advance_frame` → libretro fixture `retro_run` | WIRED / Complete in fixture scope | The accepted frame contract does not provide an MVS frame/input path. Its deliberate Phase 05 gap is assigned to 05-14. |
| HOST-02 (Phase 04) | GNFX fixture → actual pinned RetroArch receipt | WIRED / Complete in fixture scope | This receipt is not evidence for selected GNMV load/run/input; 05-15 owns that separate flow. |

### Requirements without a current Phase 05 consumer

| Requirement | Assigned phase | Current cross-phase state |
|---|---|---|
| SND-01 / SND-02 | Phase 04 | Candidate admissions cover bounded synthetic workloads. A selected boot handshake would be demand-gated in segment 3, which did not resume; no selected-workload sound integration is claimed. |
| GAME-03 / GAME-04 | Phase 06 | No Phase 05 consumer is expected until the selected attract/start path is accepted and active-scene work begins. |
| API-06 / SND-03 / SND-04 / QUAL-01 / QUAL-02 / QUAL-04 | Phase 07 | Future snapshot, sound, qualification, and claim-documentation scope; Phase 07 has not started, so there are no current Phase 05 consumer edges to verify. |

The intended attract/start predicate's oracle is bounded in `docs/mvs-media.md`: S1-S6 are community-documentation excerpts from NeoGeo Development Wiki revision IDs 9321 and 9154; S7 is the cartridge-window differential at pinned MAME revision `31e52312c59e4d60d70235118bcbccd220f5232e`. `tools/mvs/check_sources.py` verifies the stored excerpts and raw digests. Plan 05-29's output-3 control uses S24-S24e from that same pinned MAME revision (`neogeo.cpp`, `74259.cpp`, and `ng_memcard.cpp`), as reference-emulator evidence. The 05-25/05-27 owned-CPU tests carry manual citations in their test comments, while 05-28 still owns central ORACLE/SUBSET transcription for segment 3. These sources and regressions are not physical-board measurements or hardware truth. No selected guest ran after the 05-29 output-3 change, so its test oracle does not become selected-media acceptance.

No orphaned export was found in the selected importer/native-load chain: the importer is consumed by the local qualifier, and native MVS load/run are consumed by the qualifier and synthetic tests. The MVS run API is not consumed by the libretro adapter, which is the specific broken edge. Sound-handshake work remains demand-gated because 05-27 never resumed.

## Current dependency and ownership boundary

The actual path is now:

```text
05-29 repair and focused review complete
                  │
                  ▼
05-27 halted before C27 at owned-debug 64/65
                  │
                  ▼
05-28 blocked ──► 05-13 blocked ──► 05-14 adapter bridge
                                      │
                                      ▼
                                  05-15 selected pinned-app flow
                                      │
                                      ▼
                                  05-16/05-17 hosted/public receipts
```

Do not synthesize the absent C27 run or move the counter. Do not start 05-28 or 05-13 from the unchanged R20/C26 row. The 05-27 archive-completeness failure is an unresolved verification/tooling blocker; its summary names `tools/verify_playable.py` and `tests/tools/test_verify_playable.py` as outside 05-27's declared repair files. Root cause is UNKNOWN, so this audit assigns no speculative fix and requests no repeated diagnostic. The existing 05-14/15 owners remain the concrete product changes; 05-16/17 remain downstream hosted/public receipt owners and cannot produce a receipt for an uncompleted selected flow.

## Acceptance boundary

- The selected importer, native MVS loader, and local bounded qualifier are structurally connected. Plan 05-29 tightened artifact and source identity and controls without qualifying selected media.
- The GNMV libretro load edge exists, but `retro_run` still uses the fixture-only frame API and has no MVS input mapping. This is a BLOCKER for a selected RetroArch flow.
- The current demand loop did not resume after the Plan 05-29 repairs because the required Plan 05-27 owned Debug gate failed before C27. No selected attract/start result exists at this closeout.
- Phase 04 fixture acceptance remains intact and separate. No GAME-02, MEDIA-03, MEDIA-04, selected-app, hosted-receipt, or hardware-truth completion claim is made.
