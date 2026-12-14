---
phase: 12-last-resort-playable-route
plan: "01"
subsystem: emulation-core
tags: [mc68000, cmp, cpu, neo-geo, last-resort, ctest, inventory]

# Dependency graph
requires:
  - phase: 11-generic-mvs-media-admission-and-verified-manifests
    provides: admitted generic GNMV v3 Last Resort bundle and verified manifest
provides:
  - CMP.W An,Dn (0xB048) and CMP.L An,Dn (0xB088) in the owned CPU dispatch
  - 64-pair positive CTest coverage plus fail-closed byte/unadmitted neighbors
  - path-free native-route receipt and first-fault ledger under build/phase12/
affects: [13-neo-bomberman-playable-route, 14-generalized-cpu-board-coverage]

actuals:
  tokens: 9459
  tasks: 3
  commits: 1

tech-stack:
  added: []
  patterns:
    - focused route-blocking CPU form with exhaustive positive and neighbor tests
    - refresh-state-inventory then refresh-manifest ordering for stable hashes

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
  - "Implement only the measured An-direct word/long forms; byte An-direct (0xB008) stays invalid and unadmitted sources stay fail-closed."
  - "Rerun the native route after the fix instead of assuming further gaps; it completed all 3600 active frames, so no additional forms were admitted."
  - "Keep the first-fault ledger path-free and under ignored build/phase12/ for Phase 14."

patterns-established:
  - "Route-blocking CPU fix: implement, exhaustively test, register named CTests, update SUBSET/ORACLE, refresh state inventory then source manifest."

requirements-completed: []

coverage:
  - id: D1
    description: "CMP.W An,Dn and CMP.L An,Dn compute Dn minus An at width, set N/Z/V/C, preserve X and operands, take 4/6 clocks, read one opcode word and write nothing."
    requirement: PLAY-03
    verification:
      - kind: unit
        ref: "ctest -R '^owned_cpu_cmp_(word|long)_an_to_dn$' (tests/owned_cpu/test_semantics.c)"
        status: pass
    human_judgment: false
  - id: D2
    description: "Invalid CMP.B An,Dn and unadmitted CMP source encodings remain fail-closed."
    requirement: PLAY-03
    verification:
      - kind: unit
        ref: "ctest -R '^owned_cpu_cmp_an_direct_neighbors$'"
        status: pass
    human_judgment: false
  - id: D3
    description: "Native Last Resort route no longer stops at PC 0x9D42 with opcode 0xB088 and completes 3600 active frames."
    requirement: PLAY-03
    verification:
      - kind: integration
        ref: "build/owned-debug-isolated/mvs_qualify build/phase11/lresort.gnmv --input-script coin@1,start@600 --active-frames 3600"
        status: pass
    human_judgment: false
  - id: D4
    description: "SUBSET.md, ORACLE.md, source-manifest.json and state-inventory.json match the implemented forms; no tracked document mislabels 0xB088."
    requirement: PLAY-03
    verification:
      - kind: other
        ref: "python3 tools/owned_cpu/inventory.py check --build-dir build/owned-debug-isolated"
        status: pass
    human_judgment: false
  - id: D5
    description: "Every observed first-fault site is recorded path-free for Phase 14 in build/phase12/first-fault-ledger.json."
    requirement: PLAY-03
    verification:
      - kind: other
        ref: "python3 assertion over build/phase12/native-route-final.json and build/phase12/first-fault-ledger.json"
        status: pass
    human_judgment: false

duration: ~10min
completed: 2026-12-14
status: complete
---

# Phase 12 Plan 01: CMP.W/L An,Dn and Last Resort fault clearance Summary

**Admitted `CMP.W An,Dn` (0xB048) and `CMP.L An,Dn` (0xB088) in the owned MC68000 core, clearing the sole measured Last Resort CPU blocker so the native route now completes 3600 active frames.**

## Performance

- **Duration:** ~10 min
- **Started:** 2026-12-14T19:37:58Z (plan base commit)
- **Completed:** 2026-12-14T19:47Z
- **Tasks:** 3 (Task 2 and Task 3 were verification-only; no source change)
- **Files modified:** 8 tracked

## Accomplishments
- Implemented `CMP.W An,Dn` and `CMP.L An,Dn` with destination-minus-source N/Z/V/C, preserved X and operands, 4/6 clocks, one opcode-word read and zero writes.
- Kept invalid `CMP.B An,Dn` (0xB008) and unadmitted CMP source encodings fail-closed with explicit neighbor controls.
- Native route (`coin@1,start@600`, 3600 active frames) advanced from a fault at PC `0x9D42`/opcode `0xB088` after 1600 frames to completing all 3600 frames.
- Refreshed SUBSET/ORACLE and inventory records so the admitted subset, oracle rows and source hashes match the implementation.

## Task Commits

Each task was committed atomically where it produced tracked changes:

1. **Task 1: Implement CMP.W/L An,Dn and prove the native route clears PC 0x9D42** - `5fc8dc08` (feat)
2. **Task 2: Fix forward any further route-blocking form and record every first-fault site** - no commit (route already completed; only ignored build/phase12/ receipts written)
3. **Task 3: Run the full owned CPU suite and inventory/docs consistency gate** - no commit (verification only)

**Plan metadata:** committed separately after this summary (docs: complete 12-01 plan)

## Files Created/Modified
- `experiments/owned_cpu/cpu.c` - added 0xB048/0xB088 dispatch using `set_compare_flags`
- `experiments/owned_cpu/cpu.h` - refreshed `OWNED_CPU_STATE_CORE_IDENTITY_SHA256` via inventory tool
- `tests/owned_cpu/test_semantics.c` - 64-pair word/long positive tests, byte/unadmitted neighbor control, `--test` dispatch and full-suite registration
- `experiments/owned_cpu/CMakeLists.txt` - named CTests `owned_cpu_cmp_word_an_to_dn`, `owned_cpu_cmp_long_an_to_dn`, `owned_cpu_cmp_an_direct_neighbors`
- `experiments/owned_cpu/SUBSET.md` - admitted `CMP.W/L An,Dn`, kept byte An-direct invalid
- `tests/owned_cpu/ORACLE.md` - new timing/flag row for the An-direct forms; updated neighbor-test description
- `experiments/owned_cpu/source-manifest.json` - refreshed source hashes
- `experiments/owned_cpu/state-inventory.json` - refreshed core identity and source hashes

## Decisions Made
- Admit only the measured word/long An-direct forms; do not broaden the subset beyond this route (D-03).
- Do not raise the 3600-frame cap or alter the `coin@1,start@600` schedule (D-03).
- Record the pre-fix fault site (component `main_cpu`, stage `execute`, reason `internal_failure`, PC 40258, opcode 45192, 1600 active frames) and the post-fix completion in the Phase 14 ledger (D-04).

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 3 - Blocking] Refreshed `cpu.h` state core identity**
- **Found during:** Task 1 inventory refresh
- **Issue:** `refresh-state-inventory` rewrites `OWNED_CPU_STATE_CORE_IDENTITY_SHA256` in `cpu.h` to match the edited runtime; `cpu.h` was not in the plan's `files_modified`.
- **Fix:** Ran `refresh-state-inventory` (writes `cpu.h` + `state-inventory.json`) then `refresh-manifest` last so the manifest hashes final bytes.
- **Files modified:** `experiments/owned_cpu/cpu.h`, `experiments/owned_cpu/state-inventory.json`, `experiments/owned_cpu/source-manifest.json`
- **Verification:** `python3 tools/owned_cpu/inventory.py check --build-dir build/owned-debug-isolated` passes.
- **Committed in:** `5fc8dc08`

**2. [Rule 2 - Missing Critical] Kept the banked A7 state invariant in the new tests**
- **Found during:** Task 1 test development
- **Issue:** The new tests set `address_registers[7]` for source-register coverage; `owned_cpu_restore_state` rejects a state whose A7 differs from the active stack bank (`ssp` while supervisor).
- **Fix:** Set `before.usp`/`before.ssp` to the A7 test value before restore.
- **Files modified:** `tests/owned_cpu/test_semantics.c`
- **Verification:** Both 64-pair tests pass.
- **Committed in:** `5fc8dc08`

**3. [Rule 1 - Bug] Corrected the private pre-fix README mislabel**
- **Found during:** Task 1 documentation check
- **Issue:** `local/qualification/broad-mvs-2026-12-11/README.md` labeled opcode `0xB088` as `CMP.L (A0),D0`; it is `CMP.L A0,D0` (EA mode 1, An-direct).
- **Fix:** Added a dated supersession note; the historical receipt itself is preserved.
- **Files modified:** ignored private README (not committed)
- **Verification:** No tracked document mislabels `0xB088`.

---

**Total deviations:** 3 (1 blocking, 1 missing critical, 1 bug). No scope creep; all necessary for a consistent, truthful inventory and tests.

## Issues Encountered
- Initial inventory refresh order (manifest before state inventory) produced stale `cpu.h`/`state-inventory.json` hashes. Re-running `refresh-manifest` after `refresh-state-inventory` resolved it; the check now passes.

## Requirement Status

`PLAY-03` is shared by plans 12-01, 12-02 and 12-03 and is **not** marked complete here. This plan clears the CPU blocker and proves the native route; the actual RetroArch boot/attract/start route with video/PCM evidence remains for plans 12-02/12-03 and phase verification. REQUIREMENTS.md keeps `PLAY-03` Pending.

## User Setup Required
None - no external service configuration required. Private media stays under ignored `local/` and `build/phase11/`.

## Next Phase Readiness
- The owned CPU no longer blocks the Last Resort route at PC `0x9D42`.
- First-fault ledger for Phase 14: `build/phase12/first-fault-ledger.json` (path-free, ignored).
- Remaining phase 12 work: the bounded actual RetroArch route with coherent video and representative PCM evidence (gated on host-session availability).

---
*Phase: 12-last-resort-playable-route*
*Completed: 2026-12-14*

## Self-Check: PASSED

- SUMMARY file exists at `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/12-last-resort-playable-route/12-01-SUMMARY.md`
- Task commit `5fc8dc08` is an ancestor of HEAD
- All eight modified tracked files exist
