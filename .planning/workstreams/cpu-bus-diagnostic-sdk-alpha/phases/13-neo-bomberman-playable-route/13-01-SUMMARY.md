---
phase: 13-neo-bomberman-playable-route
plan: "01"
subsystem: emulation-core
tags: [mc68000, ori, or, cpu, neo-geo, neo-bomberman, ctest, inventory]

# Dependency graph
requires:
  - phase: 11-generic-mvs-media-admission-and-verified-manifests
    provides: admitted generic GNMV v3 Neo Bomberman bundle
  - phase: 12-last-resort-playable-route
    provides: bounded native route probe and first-fault recording pattern
provides:
  - ORI.L #imm,Dn (0x0080-0x0087) in the owned CPU immediate-logic dispatch
  - OR.W (d8,PC,Xn),Dn brief PC-indexed source in the owned CPU OR dispatch
  - exhaustive positive and fail-closed neighbor CTest coverage for both forms
  - native route probes that complete the 3600-frame cap for boot/start and movement/bomb schedules
  - path-free first-fault ledger and native-route summary under ignored build/phase13/
affects: [13-neo-bomberman-playable-route, 14-generalized-cpu-board-coverage]

actuals:
  tokens: 16393
  tasks: 3
  commits: 2

tech-stack:
  added: []
  patterns:
    - route-blocking CPU form implemented with all-destination positive tests and fail-closed neighbors
    - refresh-state-inventory then refresh-manifest ordering for stable hashes
    - first-fault ledger keyed by component/stage/reason/pc/opcode/active_frames for Phase 14

key-files:
  created: []
  modified:
    - experiments/owned_cpu/cpu.c
    - experiments/owned_cpu/cpu.h
    - tests/owned_cpu/test_semantics.c
    - experiments/owned_cpu/CMakeLists.txt
    - experiments/owned_cpu/SUBSET.md
    - tests/owned_cpu/ORACLE.md
    - experiments/owned_cpu/source-manifest.json
    - experiments/owned_cpu/state-inventory.json

key-decisions:
  - "Admit ORI.L #imm,Dn for all eight Dn destinations with 14 clocks, three reads and no writes; An-direct and PC-relative destinations stay invalid and fail-closed."
  - "Repopulate the existing ORI.B/W neighbor control with real ORI.B/W invalid destinations instead of leaving the admitted ORI.L case in it."
  - "The movement/bomb probe reached OR.W (d8,PC,Xn),D2; admit only that exact brief PC-indexed word source and keep OR.B/OR.L PC-indexed, PC displacement, immediate and non-brief extensions closed."
  - "Both native probes reached 3600 active frames, so no further forms were needed (within the plan's three-form bound)."
  - "Keep the first-fault ledger and route summary path-free under ignored build/phase13/ for Phase 14."

patterns-established:
  - "Route-blocking CPU fix: implement the measured form, exhaustively test, register named CTests, update SUBSET/ORACLE, refresh state inventory then source manifest."
  - "PC-indexed source admission reuses resolve_memory_to_register_source_ea and mirrors the existing ADD.B PC-indexed precedent."

requirements-completed: []

coverage:
  - id: D1
    description: "ORI.L #imm,Dn ORs the full 32-bit immediate into Dn, sets N/Z from the result, clears V/C, preserves X and other registers, takes 14 clocks, reads the opcode and both immediate words, and writes nothing."
    requirement: PLAY-04
    verification:
      - kind: unit
        ref: "ctest -R '^owned_cpu_ori_long_immediate_to_data_register$' (tests/owned_cpu/test_semantics.c)"
        status: pass
    human_judgment: false
  - id: D2
    description: "ORI.L An-direct and PC-relative destinations and the ORI.B/W invalid destinations remain fail-closed with no writes."
    requirement: PLAY-04
    verification:
      - kind: unit
        ref: "ctest -R '^owned_cpu_ori_long_immediate_neighbors$' and owned_cpu_semantics ori_byte_immediate_neighbors_stay_unsupported"
        status: pass
    human_judgment: false
  - id: D3
    description: "OR.W (d8,PC,Xn),Dn ORs the brief PC-indexed word source into Dn[15:0], preserves Dn[31:16] and X, sets N/Z, clears V/C, takes 14 clocks, reads three words and writes nothing."
    requirement: PLAY-04
    verification:
      - kind: unit
        ref: "ctest -R '^owned_cpu_or_word_pc_indexed_source$' (tests/owned_cpu/test_semantics.c)"
        status: pass
    human_judgment: false
  - id: D4
    description: "Unadmitted OR.B/OR.L PC-indexed, PC displacement, immediate and full/scaled extension sources remain fail-closed."
    requirement: PLAY-04
    verification:
      - kind: unit
        ref: "ctest -R '^owned_cpu_or_word_pc_indexed_neighbors$'"
        status: pass
    human_judgment: false
  - id: D5
    description: "The boot/start native probe and the movement/bomb full-schedule probe both complete 3600 active frames; the first-fault ledger records both observed pre-fix sites."
    requirement: PLAY-04
    verification:
      - kind: integration
        ref: "build/owned-debug-isolated/mvs_qualify with --active-frames 3600 and the frozen frame-inputs schedule; build/phase13/first-fault-ledger.json"
        status: pass
    human_judgment: false
  - id: D6
    description: "SUBSET.md, ORACLE.md, source-manifest.json, state-inventory.json and cpu.h match the implemented forms; the full owned_cpu suite and inventory check pass."
    requirement: PLAY-04
    verification:
      - kind: other
        ref: "ctest -R '^owned_cpu_' (47 tests) and python3 tools/owned_cpu/inventory.py check --build-dir build/owned-debug-isolated"
        status: pass
    human_judgment: false

# Metrics
duration: ~30min
completed: 2026-12-14
status: complete
---

# Phase 13 Plan 01: ORI.L and PC-indexed OR route blockers Summary

Admitted `ORI.L #imm,Dn` and the brief `OR.W (d8,PC,Xn),Dn` source in the owned MC68000 core, and both native Neo Bomberman probes now reach the 3600-frame cap instead of faulting.

## Performance

- **Duration:** ~30 min
- **Started:** 2026-12-14 (session)
- **Completed:** 2026-12-14
- **Tasks:** 3
- **Files modified:** 8

## Accomplishments

- Implemented `ORI.L #imm,Dn` (`0x0080`-`0x0087`) in the immediate-logic dispatch: 32-bit OR into Dn, N/Z from the result, V/C cleared, X preserved, 14 clocks, three reads and no writes.
- Implemented `OR.W (d8,PC,Xn),Dn` (`0x807b` family) using the shared brief PC-relative source resolver: word OR into Dn[15:0], upper word and X preserved, N/Z set, V/C cleared, 14 clocks, three reads and no writes.
- Added exhaustive positive tests (all Dn destinations / all index registers, address/data index, word and long index) and fail-closed neighbor tests for both forms.
- Repopulated the existing ORI.B/W neighbor control with real ORI.B/W An-direct and PC-relative invalid destinations; the admitted ORI.L case was removed from it.
- Registered four named CTests and refreshed `SUBSET.md`, `ORACLE.md`, `source-manifest.json`, `state-inventory.json` and `cpu.h`.
- Ran both native probes: the boot/start probe and the movement/bomb full-schedule probe each completed 3600 active frames with `start_observed: true`.
- Recorded both observed first-fault sites in the path-free `build/phase13/first-fault-ledger.json` and wrote a path-free `build/phase13/native-route-summary.json`.

## Task Commits

1. **Task 1: ORI.L #imm,Dn and native route past PC 0x2222** — `855f681f` (feat)
2. **Task 2: OR.W PC-indexed source and both probes at the cap** — `2c97be7c` (feat)
3. **Task 3: Full suite, inventory gate and path-free summary** — no tracked changes (verification only; ignored `build/phase13/` output)

## Files Created/Modified

- `experiments/owned_cpu/cpu.c` — ORI.L branch and OR.W PC-indexed source branch.
- `tests/owned_cpu/test_semantics.c` — four new tests plus the repopulated ORI.B/W neighbor control, `RUN_TEST` lines and `--test` dispatch branches.
- `experiments/owned_cpu/CMakeLists.txt` — four named CTests.
- `experiments/owned_cpu/SUBSET.md` — admitted ORI.L and OR.W PC-indexed rows; clarified the OR memory-source PC-relative clause.
- `tests/owned_cpu/ORACLE.md` — timing/flag rows for ORI.L and OR.W PC-indexed; updated ORI.W neighbor reference.
- `experiments/owned_cpu/source-manifest.json`, `experiments/owned_cpu/state-inventory.json`, `experiments/owned_cpu/cpu.h` — refreshed hashes and core identity.

## Decisions Made

- Followed the existing `ANDI.L` and `ADD.B (d8,PC,Xn)` precedents rather than broadening either family beyond the measured form.
- Admitted only the word PC-indexed OR source; byte/long PC-indexed and non-brief extensions stay fail-closed.
- Kept the 3600-frame cap and the frozen `coin@1,start@600` / movement-bomb schedules unchanged.

## Deviations from Plan

None - plan executed as written. The ORI.W ORACLE row now references both the repopulated `ori_byte_immediate_neighbors_stay_unsupported` control and the new `ori_long_immediate_neighbors_stay_unsupported` test so both ORI.W and ORI.L invalid destinations are covered accurately.

## Issues Encountered

- The first version of the OR.W positive test placed the PC-relative source address outside the 512-byte test ROM for the largest positive index. Fixed by using the negative-displacement PC base and even index values that stay in bounds and avoid the program bytes.

## First-Fault Ledger (Phase 14 input)

| Component | Stage | Reason | PC | Opcode | Active frames | Decoded form | Fixed here |
|-----------|-------|--------|----|--------|---------------|--------------|------------|
| main_cpu | execute | internal_failure | 8738 (0x2222) | 129 (0x0081) | 432 | ORI.L #imm,D1 | yes, 13-01-01 |
| main_cpu | execute | internal_failure | 75884 (0x1286c) | 33915 (0x847b) | 1446 | OR.W (d8,PC,Xn),D2 | yes, 13-01-02 |

Both final probes complete 3600 active frames, so no ledger site remains open from these runs.

## Next Phase Readiness

- The bounded Neo Bomberman CPU route blockers are cleared for both the boot/start and movement/bomb native paths.
- The first-fault ledger is complete for Phase 14's generalized coverage and regression work.
- Plan 13-03 can consume the validated movement/bomb schedule offsets; Plan 13-04's foreground run remains gated on a fresh host-availability confirmation.
- `PLAY-04` stays Pending until the actual RetroArch route and phase verification, matching the Phase 12 `PLAY-03` precedent; this plan only clears the native CPU route blockers.

## Self-Check: PASSED

- Created files verified: `build/phase13/first-fault-ledger.json`, `build/phase13/native-route-summary.json`, `build/phase13/native-route-final.json`, `build/phase13/native-route-full-schedule.json` (ignored).
- Commits verified: `855f681f`, `2c97be7c` are ancestors of HEAD.
- Full `owned_cpu_` suite (47 tests) and `inventory.py check` pass.
