# Phase 05 Cross-Module Integration Audit

Frozen acceptance source: `770f6164d60da61d14744f9fcfd8f55c38440a3e`, audited 2026-10-15 by an independent integration checker. The orchestrator persists its read-only structured return under the single-writer contract. Previous report is byte-preserved in [history](history/05-INTEGRATION-2026-10-15-pre-32-770f616.md). C46/50, R22 and MAX_RUN_CHUNKS 256 are unchanged; C47 is unspent. Phase 05 remains incomplete.

**New unowned integration defects: none.** The old wrapper blockers and CMake source-manifest identity mismatch are resolved in 05-31, whose focused repair review is clean. Remaining cross-module breaks have existing held owners; the immediate new repository repair is the inventory self-test with its complete identity cascade.

## Connection trace

| Connection | Current direct evidence | Verdict / owner |
|---|---|---|
| Selected archives → bounded importer → GNMV → native qualifier | `tools/mvs/mvs_import.c:525-646` validates the selected set; `:689-740` writes atomically. `tools/mvs/qualify_local_boot.py:713-730` invokes the importer; `tools/mvs/mvs_qualify.c:232-260,383-425` parses, loads and calls gn_run_mvs. | Structurally wired; selected acceptance remains pending. |
| Native diagnostic → wrapper → durable receipt | `qualify_local_boot.py:738-761` requires exit zero for a positive, preserves bounded exit-one native errors and converts decoding failure to uncertain; `:896-910,1033-1037` persist sanitized output atomically. | Wired; both prior CR-31 blockers closed. |
| GNMV → adapter → native MVS instance | `src/libretro/libretro_core.c:131-194` parses normalized GNMV, loads MVS and emits generic malformed rejection; synthetic callback tests cover loading/recovery. | Structural load edge wired; no selected app acceptance. |
| Admitted Z80 → MVS sound CPU | `CMakeLists.txt:126-132` includes the candidate in runtime sources; `src/mvs/mvs_bus.c:303-315,361-409` creates, resets and ticks it. | Structurally wired, synthetic scope only. Audible/game sound remains Phase 07. |
| Adapter → per-frame MVS execution and coin/start | `retro_run` polls Right and calls fixture-only gn_advance_frame (`libretro_core.c:238-260`); `src/instance.c:2337-2345` rejects MVS there. | Broken; existing 05-14 owns frame/coin/start bridge and generated-MVS callback controls. |
| Normalized bundle → selected pinned-app load/input result | Smoke can launch a structurally valid bundle, but selected input and overall result remain unknown (`tests/libretro/retroarch_smoke.py:1015-1020,1065-1066`). Qualifier bundle-output flags remain planned. | Broken / acceptance pending; existing 05-14/15 own the path. |
| Malformed GNMV → actual adapter rejection → app result | Default preflight rejects malformed input (`retroarch_smoke.py:903-911`) before app launch at `:938`. | Broken; 05-15 already requires controlled one-byte-truncated local bundle to reach app, bounded adapter-rejection log and clean exit; strict default preflight retained. No duplicate prompt repair. |
| Admission/combined review → exact-current hosted MVS evidence | `tools/verify_sdk.py:453-471,567-584` records a ten-test local lane with source/importer/output identities; dedicated exact-hosted-MVS checker/receipt route remains pending. | Existing 05-28 central admission/combined review, 05-16 receipt/checker/CI and 05-17 hosted/outgoing evidence. |

## Requirements integration map

| Requirement | Status | Remaining owner / acceptance boundary |
|---|---|---|
| MEDIA-02 | Structurally wired; Complete for normalized contract | No broader media/hardware compatibility inferred. |
| MEDIA-03 | Partial | 05-14 adapter bridge → 05-15 actual selected app. |
| MEDIA-04 | Partial; sanitized wrapper path wired | 05-15 actual-app malformed rejection/recovery. |
| GAME-02 | Partial; no accepted checkpoint | Current gate repair and one bounded diagnostic observation, then eligible 05-28/13 under exact guest conditions. |
| Phase 04 fixture/API/Z80 admission | Consumed at bounded admitted scope | Synthetic controls are not selected game or audible sound evidence. |

No Phase 05 requirement is wholly orphaned from an implementation consumer. Later Phase 06 active control and Phase 07 game sound/combined qualification have no Phase 05 consumer by design. No new external/physical dependency was found; selected app automation remains agent-runnable when implementation prerequisites pass.

## Current route and evidence

Only actual source-qualified R17 protection handoff, R18 attract_start or R19 sustained-progress handoff satisfying unchanged 05-13 conditions can unlock the held chain. Current C46/R22 meets none. Plan 05-31 repairs do not authorize downstream work by themselves.

Fresh security-register consistency passes with 28 blocking rows; require-closed still fails with 28 genuine open threats. This is consistency readiness, not security acceptance. The current self-test at `tools/owned_cpu/inventory.py:503-509` removes bus_cycles but expects reset_signal_events. Current tests do not invoke this self-test. Independent code review identifies one bounded atomic repair: checker, regression test, two source hashes in state-inventory, source-manifest regeneration and dated testing documentation. CPU/state behavior and historical acceptance stay unchanged.

Coordinated root preflight passed three focused MVS CTests, SDK matrix eight tests, evidence 28 cases/62 assertions, pinned source/freshness, Phase 04 docs, full public-content/history (48 rights rows, zero findings), and exact owning G3 (182 segment-3 commits). Coverage classification: 25 summaries, 78 entries, 48 auto-passed, 30 present, zero errors. After security table reconciliation the affected consistency CTest passed 1/1. Full Debug/ASan/TSan matrices were not repeated; 05-31 aggregate receipts remain dated evidence.

The independent trace ran no tests and changed no implementation. No selected import/native call, app launch, hosted action or counter change occurred. Both original archive causes remain independently UNKNOWN. Emulator-source agreement and synthetic controls are not physical hardware or selected-game acceptance.
