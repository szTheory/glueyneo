# Phase 05 Cross-Module Integration Audit

Frozen acceptance source: `1e331a206e86f908119bb1048513ac1d228f93e3`, audited 2026-10-15 by an independent integration checker. The orchestrator persists its read-only structured return under the single-writer contract. This supersedes the prior C26/c7890c7 integration routing, retained in Git. Current position is **C46/50, R22**; 05-30 halted 2/3 before C47. Phase 05 remains incomplete.

## Connection trace

| Connection | Current direct evidence | Verdict / owner |
|---|---|---|
| Selected archives → bounded importer → normalized GNMV | `tools/mvs/mvs_import.c:525` validates selected archives; its CLI writes the normalized bundle atomically at lines 725–740. | Structurally wired; selected acceptance remains pending. |
| GNMV → native qualifier → MVS load/run | `tools/mvs/qualify_local_boot.py:713` invokes the importer and native qualifier; `tools/mvs/mvs_qualify.c:232` parses, loads and invokes `gn_run_mvs` (402–426). `include/glueyneo/glueyneo.h:77` documents copied region ownership. | Structurally wired. No selected call after the 05-30 gate failure. |
| Native first failure → bounded JSON → wrapper | `src/instance.c:235`, `tools/mvs/mvs_qualify.c:204`, `tools/mvs/qualify_local_boot.py:509` expose, serialize and validate the private record. | Wired with two current wrapper blockers below. |
| Libretro GNMV load → native MVS instance | `src/libretro/libretro_core.c:138` parses GNMV, creates/loads an instance and emits bounded rejection messages. | Load edge wired. |
| Libretro frame/input → MVS execution | `retro_run` at `src/libretro/libretro_core.c:238` polls Right and calls fixture-only `gn_advance_frame`; `src/instance.c:2337` rejects MVS there. `tests/libretro/callback_harness.c:124` exercises GNFX. | **Broken**; existing 05-14 owns MVS frame/coin/start/input and generated-MVS callback controls. |
| Qualifier bundle output → selected pinned-app smoke | Qualifier parser at `tools/mvs/qualify_local_boot.py:978` lacks bundle-output flags; `tests/libretro/retroarch_smoke.py:1015` injects Right and marks input unknown, and line 1065 forces selected-MVS overall unknown. | **Broken**; existing 05-15 owns output flags, scripted input and MVS load/start-log classification. |
| Malformed GNMV → actual adapter rejection → app exit | `tests/libretro/retroarch_smoke.py:903` rejects malformed GNMV before `run_smoke` launches the app at line 938. | **Broken**; clarify existing 05-15's controlled malformed-app route while retaining strict default preflight. A harness-only refusal does not satisfy actual adapter rejection. |
| Segment-3 citations → central CPU/admission evidence | Source comments exist; central ORACLE/SUBSET transcription, source-manifest refresh and combined review are pending. | Existing 05-28 owns this after an accepted unchanged 05-13 precondition; halted 05-30 supplies none. |

## Actionable repair findings

- **CR-31-01 — BLOCKER:** `run_selected_qualification` parses native stdout at lines 745–747 without checking the process exit before accepting attract/start. Independent synthetic reproduction returns `attract_start` for valid positive JSON and exit 9. Require zero exit for a positive checkpoint; preserve legitimate nonzero execution-error diagnostics. A nonzero exit still consumes the attempt.
- **CR-31-02 — BLOCKER:** `text=True` at lines 740–741 can raise `UnicodeDecodeError`; neither launch nor JSON handlers catch it. Independent reproduction confirms a post-launch exception before `main` writes the receipt. Return a sanitized failed/uncertain receipt and conservatively consume the slot. The integration checker initially rated this Warning from source inspection; the independent reproduced review and budget consequence support Blocker. This is one finding, not two severity variants.
- **Source-manifest prerequisite:** current `owned_cpu_inventory_check` rejects the changed `CMakeLists.txt` identity. 05-30 ownership excluded the manifest, so no refresh occurred. Explicitly own and justify the identity update in one bounded repair; do not waive the gate or imply CPU behavior changed.

## Requirements integration map

| Requirement | Status | Remaining owner / acceptance boundary |
|---|---|---|
| MEDIA-02 | Complete for the normalized structural contract | No new media or hardware compatibility is inferred. |
| MEDIA-03 | Partial; end-to-end broken | 05-14 adapter bridge → 05-15 selected app path. |
| MEDIA-04 | Partial; selected consumer path broken | Current wrapper repairs, then 05-15 actual malformed-load rejection/recovery. |
| GAME-02 | Partial; selected checkpoint unaccepted | Required gates and one discriminating observation, then eligible 05-28/05-13 closeout under unchanged guest preconditions. |
| API-05 / HOST-02 (Phase 04) | Complete for accepted GNFX fixture scope | That receipt does not establish selected GNMV frame/input or app behavior. |

05-16/17 retain hosted/outgoing/current-revision receipt ownership. Phase 06 active-scene and Phase 07 sound/combined qualification have no current Phase 05 consumer by design. These existing implementation owners are not duplicate immediate repair tasks. No new external/physical dependency was found; the selected app lane remains agent-runnable when its implementation prerequisites pass.

## Evidence and limits

Coordinated root preflight at the frozen source configured/built the existing SDK targets and passed two focused diagnostic/NMI CTests, exact ten-case inventory enumeration, SDK matrix eight tests, evidence 28 cases/62 assertions, Phase 04 documentation and full public-content/history scan (48 rights rows, zero findings). The owned inventory still fails. The previous owned Debug 65/66 remains a failed receipt; no full suite or sanitizer aggregate was rerun in this batch.

The independent integration audit inspected source and ran no tests. Its findings agree with the independent code review's synthetic reproductions; no selected import/native call, app launch, hosted action, source fix or counter change occurred. Both original archive causes remain independently UNKNOWN. Emulator-source agreement and synthetic controls are not physical hardware or selected-game acceptance.
