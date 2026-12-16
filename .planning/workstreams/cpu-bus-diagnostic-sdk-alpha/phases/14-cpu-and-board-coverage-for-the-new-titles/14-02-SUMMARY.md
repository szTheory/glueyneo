---
phase: 14-cpu-and-board-coverage-for-the-new-titles
plan: "02"
subsystem: emulation-core
tags: [mc68000, eori, cmp, pc-indexed, cpu, neo-geo, the-last-blade, discovery-loop, first-fault-ledger, ctest]

# Dependency graph
requires:
  - phase: 14-cpu-and-board-coverage-for-the-new-titles
    provides: exact MOVE.W (d8,PC,Xn),(xxx).L admission and the seeded path-free first-fault ledger from 14-01
provides:
  - exact EORI.L #imm,Dn (0x0A80 family) with a 16-clock executor and four CTests
  - exact CMP.B (d8,PC,Xn),Dn (0xBC3B family) with a 14-clock executor and three CTests
  - bounded discovery loop closed after three rounds and two forms with 3600 clean active frames
  - set_disposition and the set-disposition CLI for path-free ledger closure
  - closed path-free first-fault ledger and path-free discovery summary under ignored build/phase14/
affects: [14-03-final-all-title-receipts, 14-04-regression-inventory-rights]

actuals:
  tokens: 22479
  tasks: 2
  commits: 2
  plan_head_before: 3d1500ac88d74e2e8e406943cc1eb5092822fa52
  plan_head_after: e66a22f490fe1949857d94e6bec5dae863cbf037

tech-stack:
  added: []
  patterns:
    - bounded fault-driven discovery: run, decode, admit only the observed instruction form, add positive/neighbor/boundary CTests, refresh identities, rerun
    - exact instruction-form family admission keyed on the Dn field while keeping every unobserved EA and size fail-closed
    - single-site ledger disposition closure with bounded reads, exact selector matching and path-free writes

key-files:
  created: []
  modified:
    - experiments/owned_cpu/cpu.c
    - experiments/owned_cpu/cpu.h
    - tests/owned_cpu/test_semantics.c
    - tests/owned_cpu/test_timing.c
    - experiments/owned_cpu/CMakeLists.txt
    - experiments/owned_cpu/SUBSET.md
    - tests/owned_cpu/ORACLE.md
    - experiments/owned_cpu/source-manifest.json
    - experiments/owned_cpu/state-inventory.json
    - tools/mvs/qualify_local_lastblad.py
    - tests/mvs/test_qualify_local_lastblad.py

key-decisions:
  - "Admit EORI.L #imm,Dn as opcode family 0x0A80 with all Dn destinations; the observed 0x0A80 is D0 and the Dn field is the same instruction form, matching the EORI.B/EORI.W and ORI.L admissions. An-direct, PC-relative and reserved-size neighbors stay fail-closed."
  - "Admit CMP.B (d8,PC,Xn),Dn as the exact mask 0xF1FF == 0xB03B; the observed 0xBC3B is D6. The PC brief-index source reuses resolve_memory_to_register_source_ea and is_data_alterable_memory_ea is not widened."
  - "Follow the shared CMP memory order for the new CMP form: resolve the brief extension, then preflight the 14-clock event, then read the byte. The atomicity test pins overflow after the extension fetch."
  - "Byte CMP has no odd-address fault; the boundary test proves an odd source byte is read and covers extension-fault and counter-overflow atomicity instead of a vector-3 case."
  - "Close the 14-01 open site at PC 0x4A44E through set-disposition in task 14-02-02 rather than appending a duplicate; append the newly observed PC 0x6A4C0 site as fixed in task 14-02-01."
  - "Keep requirements-completed empty: CPU-01 spans plans 14-01 through 14-04 and is not complete after this plan."

patterns-established:
  - "Bounded discovery loop: at most four additional forms, eight native runs and 300 seconds per run; every observed site is fixed with tests or deferred with a receipt digest and reason."
  - "Ledger closure: set_disposition selects exactly one site by pc/opcode or board component/stage/reason/active_frames, sets a boolean fixed_here and one of fix/deferred_reason, and writes path-free JSON."
  - "Neighbor maintenance: when a previously-unimplemented form becomes admitted, the stale unsupported assertion is replaced by a still-closed neighbor rather than weakening the test."

requirements-completed: []

coverage:
  - id: D1
    description: "EORI.L #imm,Dn (0x0A80 family) XORs all 32 immediate bits into Dn in 16 clocks with three ordered word reads, no writes, N/Z from the result, V/C clear and X preserved for all D0-D7."
    requirement: CPU-01
    verification:
      - kind: unit
        ref: "ctest --test-dir build/owned-debug-isolated -R '^owned_cpu_eori_long_immediate_to_data_register$'"
        status: pass
    human_judgment: false
  - id: D2
    description: "EORI.L neighbors (An-direct, d16(PC), reserved size 3) stay OWNED_CPU_UNSUPPORTED_OPCODE with zero writes and unchanged state; extension-fault and counter-overflow boundaries are atomic after both immediate words."
    requirement: CPU-01
    verification:
      - kind: unit
        ref: "ctest --test-dir build/owned-debug-isolated -R '^owned_cpu_eori_long_immediate_(neighbors|counter_overflow|extension_fault)$'"
        status: pass
    human_judgment: false
  - id: D3
    description: "CMP.B (d8,PC,Xn),Dn (0xBC3B family) compares the byte at the brief PC-indexed source against Dn[7:0] in 14 clocks with opcode/extension word reads plus one byte read, correct N/Z/V/C, X preserved and both operands unchanged across index classes and signed d8."
    requirement: CPU-01
    verification:
      - kind: unit
        ref: "ctest --test-dir build/owned-debug-isolated -R '^owned_cpu_cmp_byte_pc_indexed_source$'"
        status: pass
    human_judgment: false
  - id: D4
    description: "CMP.B neighbors (CMP.W/L PC-indexed, d16(PC), invalid byte An-direct, full-format and scaled extensions) stay fail-closed; an odd source byte is read normally and extension/counter boundaries are atomic."
    requirement: CPU-01
    verification:
      - kind: unit
        ref: "ctest --test-dir build/owned-debug-isolated -R '^owned_cpu_cmp_byte_pc_indexed_(neighbors|boundaries)$'"
        status: pass
    human_judgment: false
  - id: D5
    description: "The bounded The Last Blade discovery loop used three rounds (02-04) and two additional forms, then completed 3600 active frames with start_observed true and no unsupported event; every ledger site is fixed or deferred."
    requirement: CPU-01
    verification:
      - kind: integration
        ref: "build/owned-debug-isolated/mvs_qualify build/phase11/lastblad.gnmv --input-script coin@1,start@600 --active-frames 3600"
        status: pass
    human_judgment: false
  - id: D6
    description: "set_disposition and the set-disposition CLI close exactly one site, refuse missing/ambiguous/unknown/absolute-path updates, and keep the ledger and discovery summary path-free; the owned-CPU semantics and suba_ regression controls pass."
    requirement: CPU-01
    verification:
      - kind: unit
        ref: "ctest --test-dir build/owned-debug-isolated -R '^(mvs_qualify_local_lastblad|owned_cpu_(semantics|suba_))'"
        status: pass
    human_judgment: false

duration: 14min
completed: 2026-12-15
status: complete
---

# Phase 14 Plan 02: Bounded The Last Blade Discovery Loop Summary

**Admitted exact `EORI.L #imm,Dn` (0x0A80) and `CMP.B (d8,PC,Xn),Dn` (0xBC3B), then reached a clean 3600-frame The Last Blade active window with every ledger site closed and path-free.**

## Performance

- **Duration:** ~14 min
- **Started:** 2026-12-15T19:39Z (first discovery round)
- **Completed:** 2026-12-15T19:53Z
- **Tasks:** 2/2
- **Files modified:** 11 tracked
- **Native discovery rounds:** 3 (rounds 02, 03, 04), each `timeout 300`
- **Additional forms implemented:** 2 of the declared cap of 4

## Accomplishments

- Ran the bounded native schedule from the 14-01 open site. Round 02 reproduced PC `0x4A44E` / opcode `0x0A80`; round 03 advanced to PC `0x6A4C0` / opcode `0xBC3B`; round 04 completed 3600/3600 active frames with `start_observed: true` and no unsupported event.
- Decoded and admitted `EORI.L #imm,Dn` (family `0x0A80`, observed at D0) with a 16-clock executor, all-Dn coverage and four named CTests.
- Decoded and admitted `CMP.B (d8,PC,Xn),Dn` (family `0xBC3B`, observed at D6) with a 14-clock executor, brief PC-index reuse and three named CTests.
- Kept every unobserved EA and size fail-closed: EORI.L An-direct/PC-relative/reserved-size and CMP.W/L PC-indexed, `(d16,PC)`, invalid byte An-direct and full/scaled extensions all return `OWNED_CPU_UNSUPPORTED_OPCODE` with no side effects.
- Added `set_disposition` and the `set-disposition` CLI; closed the 14-01 open site with an exact form/task fix note and a `fixed_here: true` boolean.
- Refreshed the owned-CPU state inventory and source manifest after each form; the inventory check passes with 32 owned fields and 10 compiled source files.
- Wrote a path-free `build/phase14/discovery-summary.json` recording 3 rounds, 2 forms, 0 deferred sites, `cap_reached: false`, the final 3600-frame receipt status, and 64-hex ledger/core digests.

## Task Commits

Each task was committed atomically:

1. **Task 14-02-01: Run the bounded discovery loop and fix or record each observed site** - `39c92b9f` (feat)
2. **Task 14-02-02: Close the ledger, prove the deferred dispositions, and write the discovery summary** - `e66a22f4` (feat)

**Plan metadata:** SUMMARY/STATE/ROADMAP committed separately.

## Files Created/Modified

- `experiments/owned_cpu/cpu.c` - `EORI.L #imm,Dn` branch and dedicated `CMP.B (d8,PC,Xn),Dn` predicate/executor.
- `tests/owned_cpu/test_semantics.c` - four EORI.L tests and three CMP.B PC-indexed tests, plus stale-neighbor updates.
- `tests/owned_cpu/test_timing.c` - replaced the now-admitted EORI.L D0 unsupported control with the still-unimplemented EORI.W-to-SR form.
- `experiments/owned_cpu/CMakeLists.txt` - seven named CTests.
- `experiments/owned_cpu/SUBSET.md` - EORI.L and CMP.B PC-indexed rows; EORI.B/W neighbor wording updated.
- `tests/owned_cpu/ORACLE.md` - EORI.L and CMP.B PC-indexed timing/access rows; EORI.W neighbor wording updated.
- `experiments/owned_cpu/cpu.h`, `state-inventory.json`, `source-manifest.json` - refreshed identities after each form.
- `tools/mvs/qualify_local_lastblad.py` - `set_disposition`, `set-disposition` CLI and optional decoded-form update.
- `tests/mvs/test_qualify_local_lastblad.py` - nine disposition closure/refusal tests.

Private ignored evidence (not tracked): `build/phase14/lastblad-round-02.json` through `lastblad-round-04.json`, `build/phase14/first-fault-ledger.json`, and `build/phase14/discovery-summary.json`.

## Decisions Made

- **EORI.L Dn family:** the observed opcode `0x0A80` is D0, but the Dn field is the instruction form, so D0-D7 share the admission, matching the EORI.B/EORI.W and ORI.L precedents. No other EAs are admitted.
- **CMP.B PC-index family:** the observed opcode `0xBC3B` is D6; the mask `0xF1FF == 0xB03B` varies only the Dn field. The brief PC-index source reuses `resolve_memory_to_register_source_ea`; `is_data_alterable_memory_ea` is unchanged.
- **CMP ordering:** the new form follows the shared CMP memory order (extension, preflight, operand read). The boundary test pins counter overflow after the extension fetch.
- **Byte boundary:** CMP.B has no odd-address fault, so the boundary test proves an odd source byte is read and separately covers extension-fault and counter-overflow atomicity.
- **Ledger closure:** the pre-existing 0x0A80 site was closed through `set-disposition`; the new 0x6A4C0 site was appended as fixed from its pre-fix round-03 receipt. No duplicate site was created.
- **Requirements:** `requirements-completed` stays empty because CPU-01 spans plans 14-01 through 14-04.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] Stale unsupported-neighbor assertions after admissions**
- **Found during:** Task 14-02-01
- **Issue:** Three existing controls asserted forms that are now admitted: `eori_word_immediate_neighbors_stay_unsupported` listed `EORI.L #imm,D0`; `cmp_byte_address_indirect_neighbors_stay_unsupported` listed `CMP.B (d8,PC,Xn),D0`; `test_timing.c` asserted `EORI.L #imm,D0` was unimplemented.
- **Fix:** Replaced each stale entry with a still-closed neighbor: EORI.L An-direct for the word test, CMP.W/L PC-indexed only for the CMP neighbor test, and the still-unimplemented EORI.W-to-SR form for the timing control. No admitted row, CTest or acceptance criterion was removed or relaxed.
- **Files modified:** `tests/owned_cpu/test_semantics.c`, `tests/owned_cpu/test_timing.c`
- **Verification:** The full `owned_cpu_` suite and `owned_cpu_timing` pass; the `suba_*` and `owned_cpu_semantics` controls pass.
- **Committed in:** `39c92b9f`

**2. [Rule 2 - Missing critical functionality] `set_disposition` needed to update the decoded form**
- **Found during:** Task 14-02-02
- **Issue:** The 14-01 open site carried `decoded_form: "pending"`; the plan's `set_disposition` contract named disposition, fix/deferred reason and `fixed_here`, but not the decoded form, so a closed site would still read `pending`.
- **Fix:** Added an optional `decoded_form` argument (and `--decoded-form` CLI flag) that rewrites the site's decoded form when supplied.
- **Files modified:** `tools/mvs/qualify_local_lastblad.py`, `tests/mvs/test_qualify_local_lastblad.py`
- **Verification:** `mvs_qualify_local_lastblad` passes, including the fixed-closure test that asserts the decoded form is updated.
- **Committed in:** `e66a22f4`

---

**Total deviations:** 2 auto-fixed (1 bug, 1 missing critical functionality)
**Impact on plan:** Both were required for correctness and did not change the discovery caps, schedule, admitted subset or acceptance criteria.

## Issues Encountered

- The bounded loop needed three rounds rather than the maximum eight and two forms rather than the maximum four. The declared cap was not reached, so no site was deferred and no `declared_form_cap_reached` reason was needed.
- Round 03's pre-fix receipt showed a watchdog reset count of 1; the CPU fault was still `owned_cpu_unsupported_opcode` with zero unmapped writes, and the final round-04 receipt completed cleanly. This was treated as board observation, not a board component fault, so no board behavior was added.

## Known Stubs

None.

## Threat Flags

None - the new surface is the existing guest opcode path and the path-free local ledger/driver; no new network, auth or filesystem trust boundary was added.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

- Plan 14-03 can run the final all-title receipts. The Last Blade now completes its bounded 3600-frame active window with no fault; Last Resort and Neo Bomberman remain the clean positive controls.
- `build/phase14/first-fault-ledger.json` is closed: 0x2D1E/0x33FB fixed (14-01), 0x4A44E/0x0A80 fixed (14-02 task 01), 0x6A4C0/0xBC3B fixed (14-02 task 01). No site remains `open`.
- `build/phase14/discovery-summary.json` records 3 rounds, 2 additional forms, 0 deferred sites, `cap_reached: false` and the 64-hex ledger/core digests; it is path-free.
- CPU-01 remains open until the final all-title receipts and the inventory/rights cascade complete.

---

*Phase: 14-cpu-and-board-coverage-for-the-new-titles*
*Completed: 2026-12-15*

## Self-Check: PASSED

- Created file exists: `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/14-cpu-and-board-coverage-for-the-new-titles/14-02-SUMMARY.md`.
- Task commits are ancestors of HEAD: `39c92b9f`, `e66a22f4`.
- Private evidence exists: `build/phase14/first-fault-ledger.json`, `build/phase14/discovery-summary.json`, `build/phase14/lastblad-round-04.json`.
- Verification: owned-CPU + driver CTests pass; inventory check passes; the ledger has no `open` site; the discovery summary is path-free with 3 rounds, 2 forms and `cap_reached: false`; round 04 completed 3600/3600 active frames.
