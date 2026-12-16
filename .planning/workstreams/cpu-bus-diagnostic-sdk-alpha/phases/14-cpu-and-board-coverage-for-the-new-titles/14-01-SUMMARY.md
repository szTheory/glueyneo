---
phase: 14-cpu-and-board-coverage-for-the-new-titles
plan: "01"
subsystem: emulation-core
tags: [mc68000, move, pc-indexed, absolute-long, cpu, neo-geo, the-last-blade, ctest, inventory, first-fault-ledger]

# Dependency graph
requires:
  - phase: 11-generic-mvs-media-admission-and-verified-manifests
    provides: admitted generic GNMV v3 The Last Blade bundle
  - phase: 13-neo-bomberman-playable-route
    provides: bounded native route probe and the path-free first-fault ledger pattern
provides:
  - exact MOVE.W (d8,PC,Xn),(xxx).L (opcode 0x33FB) in the owned CPU word-MOVE dispatch
  - positive, neighbor, odd-source, odd-destination and extension/counter boundary CTests
  - refreshed SUBSET/ORACLE rows and owned-CPU source/state identities
  - tools/mvs/qualify_local_lastblad.py with prepare/native/replay ledger subcommands and unit tests
  - path-free build/phase14 first-fault ledger seeded with the fixed 0x2D1E site and the next open site
affects: [14-02-bounded-discovery-loop, 14-03-final-all-title-receipts, 14-04-regression-inventory-rights]

actuals:
  tokens: 19687
  tasks: 3
  commits: 4

tech-stack:
  added: []
  patterns:
    - exact-opcode admission for a PC-indexed source that is not a data-alterable memory EA, with a dedicated executor instead of widening the shared predicate
    - native mvs_qualify JSON receipt mapped into the shared first-fault ledger schema with a path-free digest
    - refresh-state-inventory then refresh-manifest after every tracked owned-CPU source or root CMakeLists change

key-files:
  created:
    - tools/mvs/qualify_local_lastblad.py
    - tests/mvs/test_qualify_local_lastblad.py
  modified:
    - experiments/owned_cpu/cpu.c
    - experiments/owned_cpu/cpu.h
    - tests/owned_cpu/test_semantics.c
    - experiments/owned_cpu/CMakeLists.txt
    - experiments/owned_cpu/SUBSET.md
    - tests/owned_cpu/ORACLE.md
    - experiments/owned_cpu/source-manifest.json
    - experiments/owned_cpu/state-inventory.json
    - CMakeLists.txt

key-decisions:
  - "Admit only exact opcode 0x33FB, not a masked family: exact equality keeps MOVE.W abs.W (0x31FB), byte (0x13FB) and invalid destination registers (0x35FB/0x37FB) closed (D-02)."
  - "Route the PC-indexed source through the read-only memory-to-register resolver in a dedicated executor; is_data_alterable_memory_ea is not widened, so unrelated instructions do not silently admit PC-relative modes."
  - "Preflight the 26-clock STEP_INSTRUCTION before the source extension fetch, matching the shared MOVE family rather than the OR.W resolve-first order; the atomicity test pins this."
  - "Treat the 26(5/1) timing as a manual UM Rev. 9.1 Table 8-2 derivation in ORACLE until confirmed, per RESEARCH A2."
  - "Record the pre-fix site as fixed and the post-fix site as open in build/phase14/first-fault-ledger.json; the discovery loop belongs to plan 14-02."
  - "Leave requirements-completed empty: CPU-01 spans plans 14-01 through 14-04, so it is not complete after this plan."

patterns-established:
  - "Exact-form CPU admission: exact predicate, dedicated executor reusing existing resolvers, positive/neighbor/boundary CTests, SUBSET/ORACLE row, inventory refresh."
  - "Native receipt to ledger: validate native_failure with safe_native_failure, map component/stage/reason/pc/opcode/active_frames/underlying_status, append a path-free site with a receipt digest."

requirements-completed: []

coverage:
  - id: D1
    description: "MOVE.W (d8,PC,Xn),(xxx).L (0x33FB) executes with 26 clocks, five ordered word reads, one word write, N/Z from the copied word, V/C clear, X preserved and unchanged registers across Dn.W/Dn.L/An.W/An.L indexes and positive/negative d8."
    requirement: CPU-01
    verification:
      - kind: unit
        ref: "ctest --test-dir build/owned-debug-isolated -R '^owned_cpu_move_word_pc_indexed_to_absolute_long$'"
        status: pass
    human_judgment: false
  - id: D2
    description: "Every neighbor encoding (0x13FB, 0x33FA, 0x31FB, 0x30BB, 0x317B and a non-brief extension) returns OWNED_CPU_UNSUPPORTED_OPCODE with zero cycles, instructions and writes and unchanged state; odd source/destination enter vector 3 in order; extension failure and counter preflight are atomic."
    requirement: CPU-01
    verification:
      - kind: unit
        ref: "ctest --test-dir build/owned-debug-isolated -R '^owned_cpu_move_word_pc_indexed_'"
        status: pass
    human_judgment: false
  - id: D3
    description: "SUBSET.md, ORACLE.md, source-manifest.json, state-inventory.json and cpu.h match the implemented form and the refreshed identities pass the inventory check."
    requirement: CPU-01
    verification:
      - kind: unit
        ref: "python3 tools/owned_cpu/inventory.py check --build-dir build/owned-debug-isolated"
        status: pass
    human_judgment: false
  - id: D4
    description: "The bounded native The Last Blade schedule no longer stops at PC 0x2D1E with opcode 0x33FB; it now starts and completes 314 active frames before a new site at PC 0x4A44E / opcode 0x0A80, recorded as open."
    requirement: CPU-01
    verification:
      - kind: integration
        ref: "build/owned-debug-isolated/mvs_qualify build/phase11/lastblad.gnmv --input-script coin@1,start@600 --active-frames 3600"
        status: pass
    human_judgment: false
  - id: D5
    description: "The bounded Last Blade driver and its unit tests exist; prepare writes a no-launch path-free plan; record-native-fault maps a native receipt, records nothing for clean success and fails closed on malformed schemas, unknown tokens and bad dispositions; the ledger is path-free."
    requirement: CPU-01
    verification:
      - kind: unit
        ref: "ctest --test-dir build/owned-debug-isolated -R '^mvs_qualify_local_lastblad$'"
        status: pass
    human_judgment: false

duration: 12min
completed: 2026-12-15
status: complete
---

# Phase 14 Plan 01: First observed The Last Blade CPU form and coverage harness Summary

**Admitted exact `MOVE.W (d8,PC,Xn),(xxx).L` (0x33FB) with a 26-clock executor, five CTests and refreshed identities, then advanced the native The Last Blade schedule past PC 0x2D1E into a new recorded open site.**

## Performance

- **Duration:** ~12 min
- **Started:** 2026-12-15T14:23Z (pre-fix receipt capture)
- **Completed:** 2026-12-15T14:34Z
- **Tasks:** 3/3
- **Files modified:** 11 tracked (2 created, 9 modified)

## Accomplishments

- Captured the pre-fix native receipt: `start_observed: false`, `active_frames_completed: 0`, `first_unsupported_event.pc` 11550 (0x2D1E), `opcode` 13307 (0x33FB), underlying `owned_cpu_unsupported_opcode`.
- Implemented the exact form with a dedicated predicate/executor, reusing `resolve_memory_to_register_source_ea` and `resolve_data_alterable_memory_ea` and leaving `is_data_alterable_memory_ea` unchanged.
- Added five named CTests: positive parameterized over Dn.W/Dn.L/An.W/An.L and signed d8, neighbor closure, odd source, odd destination, and extension-fault/counter-preflight atomicity.
- Refreshed SUBSET/ORACLE rows and the source/state identities; the full owned-CPU suite (56 tests) passes.
- Added `tools/mvs/qualify_local_lastblad.py` and 15 unit tests; registered `mvs_qualify_local_lastblad`.
- Reran the bounded native schedule: it now starts, completes 314 active frames, and faults at a new site (PC 304206 / 0x4A44E, opcode 2688 / 0x0A80). Both sites are in the path-free `build/phase14/first-fault-ledger.json` (fixed and open).

## Task Commits

Each task was committed atomically:

1. **Task 14-01-01: Admit the exact form end-to-end** - `bcebd048` (feat)
2. **Task 14-01-02: Positive, neighbor and boundary matrix** - `f6382ea9` (test)
3. **Task 14-01-03: Last Blade driver and seeded ledger** - `837f568c` (feat)
4. **Bookkeeping: refresh source manifest for the driver CTest** - `5694db37` (chore)

**Plan metadata:** SUMMARY/STATE/ROADMAP committed separately.

## Files Created/Modified

- `experiments/owned_cpu/cpu.c` - exact `0x33FB` predicate, 26-clock executor, word-family dispatch branch.
- `experiments/owned_cpu/cpu.h`, `state-inventory.json`, `source-manifest.json` - refreshed owned-CPU identities.
- `tests/owned_cpu/test_semantics.c` - five new tests plus dispatch/full-suite registration.
- `experiments/owned_cpu/CMakeLists.txt` - five named CTests.
- `experiments/owned_cpu/SUBSET.md` - admitted row with closed-neighbor list.
- `tests/owned_cpu/ORACLE.md` - 26(5/1) timing/access row with all five regression names.
- `tools/mvs/qualify_local_lastblad.py` - private prepare/native/replay driver.
- `tests/mvs/test_qualify_local_lastblad.py` - 15 schedule/prepare/mapping/refusal tests.
- `CMakeLists.txt` - `mvs_qualify_local_lastblad` CTest.

## Decisions Made

- Exact opcode equality rather than a mask, so abs.W/byte/invalid-destination neighbors stay fail-closed (D-02).
- Dedicated executor keeps the PC-indexed source out of the shared data-alterable predicate.
- Preflight before the source extension fetch, matching the MOVE family; the atomicity test asserts only the opcode read occurs on counter overflow.
- `requirements-completed` left empty because CPU-01 spans plans 14-01 through 14-04 (matching the Phase 13 pattern where only the final plan marks the requirement).

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] Odd-EA tests asserted zero writes**
- **Found during:** Task 14-01-02
- **Issue:** The odd source/destination tests compared `write_attempts` before/after, but an address-error exception entry itself writes the 7-word stack frame, so the count changed.
- **Fix:** Removed the total-write assertion and instead assert the odd source is never read and the odd destination is never written, while still pinning the vector-3 entry, PC and fault context.
- **Files modified:** `tests/owned_cpu/test_semantics.c`
- **Verification:** All five `owned_cpu_move_word_pc_indexed_*` CTests pass; full owned-CPU suite passes.
- **Committed in:** `f6382ea9` (Task 2 commit)

**2. [Rule 3 - Blocking] Root `CMakeLists.txt` is a tracked owned-CPU source record**
- **Found during:** Task 14-01-03 verification
- **Issue:** Adding the `mvs_qualify_local_lastblad` CTest changed the root `CMakeLists.txt`, which the owned-CPU `source-manifest.json` records; `inventory.py check` then failed with `stale source manifest record: CMakeLists.txt`.
- **Fix:** Ran `refresh-state-inventory` then `refresh-manifest` and committed the refreshed `source-manifest.json`.
- **Files modified:** `experiments/owned_cpu/source-manifest.json`
- **Verification:** `inventory.py check` passes.
- **Committed in:** `5694db37` (bookkeeping commit)

---

**Total deviations:** 2 auto-fixed (1 bug, 1 blocking)
**Impact on plan:** Both were required for correctness and the inventory gate. No scope creep; no acceptance criteria were relaxed.

## Issues Encountered

- The native discovery advanced farther than expected: The Last Blade now reaches `start_observed: true` and completes 314 active frames before a new fault. That new site (PC 0x4A44E, opcode 0x0A80) is recorded as `open`/`pending` for plan 14-02; it was not decoded or implemented here.

## Known Stubs

None.

## Threat Flags

None - the new surface is the existing guest opcode path and a path-free local ledger; no new network, auth or filesystem trust boundary was added.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

- Plan 14-02 can decode and admit the next observed site (PC 0x4A44E, opcode 0x0A80) using the same exact-form pattern and ledger driver.
- `build/phase14/lastblad-prefix-01.json`, `lastblad-discovery-01.json` and `first-fault-ledger.json` are preserved under ignored `build/phase14/` and are path-free.
- CPU-01 remains open until the discovery loop, final all-title receipts and the inventory/rights cascade complete.

---
*Phase: 14-cpu-and-board-coverage-for-the-new-titles*
*Completed: 2026-12-15*

## Self-Check: PASSED

- Created files exist: `tools/mvs/qualify_local_lastblad.py`, `tests/mvs/test_qualify_local_lastblad.py`.
- Task commits are ancestors of HEAD: `bcebd048`, `f6382ea9`, `837f568c`, `5694db37`.
- Verification: five `owned_cpu_move_word_pc_indexed_*` CTests pass, `mvs_qualify_local_lastblad` passes, the owned-CPU inventory check passes, the native receipt advanced past PC 0x2D1E, and the ledger is path-free.
