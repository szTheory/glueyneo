---
phase: 05-selected-mvs-boot
plan: 21
subsystem: mvs-demand-loop
tags: [mvs, owned-68000, demand-loop, upd4990a, calendar, selected-rerun, replan-required, r20]
status: stopped-replan-required
requires:
  - phase: 05-selected-mvs-boot
    provides: plan 05-12 stop at LEA (d16,PC),An and the 05-20 encoding baseline
provides:
  - "Nine guest-demanded items, each test-first with a PRM page, a Section 8 table citation, tallies and unobserved-neighbor controls: LEA (d16,PC),An; CMPM.B (Ay)+,(Ax)+; MOVE.L Dm,Dn; MOVEM.L list,-(An); MOVE.B (Ay)+,(Ax)+; MOVE.L Dn,(An)+; ANDI.B #imm,Dn; ORI.B #imm,Dn (eight owned-68000 encodings) and the uPD4990A calendar control byte at $380051"
  - "Per-instance uPD4990A model (serial command register, 48-bit shift register, time counter, time and data-out pulse timers) advanced only from executed 68000 clocks and seeded from GN_MVS_CALENDAR_EPOCH (emulator choice, not hardware, not host time)"
  - "Sources S21-S21u in docs/mvs-media.md and the calendar subsection of Input, status and calendar"
  - "'## Plan 05-21 reruns' rerun table (rerun 0 through 9 plus the R20 stop row), stop classification and in-plan review in 05-VALIDATION.md"
affects: [05-22, 05-23, 05-13, next-gap-round]
plan_head_before: 5322a20a0bbb81c3f08218270f6eb77207cac953
plan_head_after: 88df4a90da236a534535c40439f2ec937bee42bb
actuals:
  tokens: 24948
  tasks: 3
  commits: 32
tech-stack:
  added: []
  patterns:
    - "RED commit (regression fails with the kept failure line), GREEN commit, validation-only boundary commit per counted rerun"
    - "Calendar as a delimited section of src/instance.c with state in src/sdk_private.h; chip ticks derived from executed clocks as 128/46875 per clock with a carried integer remainder"
key-files:
  created: []
  modified:
    - experiments/owned_cpu/cpu.c
    - experiments/owned_cpu/cpu.h
    - experiments/owned_cpu/source-manifest.json
    - experiments/owned_cpu/state-inventory.json
    - tests/owned_cpu/test_semantics.c
    - src/instance.c
    - src/sdk_private.h
    - tests/mvs/test_mvs.c
    - docs/mvs-media.md
    - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-VALIDATION.md
key-decisions:
  - "The selected run is past the 05-12 stop: rerun 0 still showed LEA (d16,PC),An, and rerun 1 reached CMPM.B; counted reruns 1-9 advanced the guest through eight encodings and the calendar control byte."
  - "The whole uPD4990A command set that the single control byte can select is modeled in one iteration (hold, shift, time set, time read, pulse modes), because a write-only sink would be uncited; the unmodeled test-mode command is a recorded bus fault."
  - "The power-on calendar is 2000-01-01 00:00:00 with weekday nibble 0 (encoding not sourced); a watchdog soft reset leaves the calendar running, load and gn_reset restore the seed."
  - "R20 stop at the tenth item: EORI.B #imm,Dn cannot be admitted without changing the valid-but-unimplemented control in tests/owned_cpu/test_timing.c, which this plan does not declare. The RED regression was withdrawn by a revert commit so the branch stays green."
requirements-completed: []
coverage:
  - id: D1
    description: "Eight owned-68000 encodings demanded by the selected run, each with PRM and Section 8 citations, bus tallies and neighbor controls"
    requirement: GAME-02
    verification:
      - kind: unit
        ref: "ctest --preset owned-debug (65 of 65), owned-asan-ubsan (65 of 65), inventory.py check"
        status: pass
    human_judgment: false
  - id: D2
    description: "uPD4990A control byte at $380051 with seed, serial protocol, timers, isolation and fault controls"
    requirement: GAME-02
    verification:
      - kind: integration
        ref: "mvs_test --board-behavior groups calendar and calendar-timing via ctest --preset sdk-debug (52 of 52), sdk-asan-ubsan (51 of 51)"
        status: pass
      - kind: other
        ref: "python3 -I tools/mvs/check_sources.py --doc docs/mvs-media.md --require S1,S21,S9,S20 (79 rows ok)"
        status: pass
    human_judgment: false
  - id: D3
    description: "Selected rerun reaches attract_start"
    requirement: GAME-02
    verification: []
    human_judgment: true
    rationale: "Not achieved: the run stops at EORI.B #imm,Dn (R20). GAME-02 stays Pending until 05-13 records the two-run completion."
duration: 82min
completed: 2026-10-12
---

# Phase 5 Plan 21: Demand loop segment 1 Summary

**Eight owned-68000 encodings and the uPD4990A calendar control byte were added test-first from nine counted selected reruns, then the loop stopped at R20 because the next encoding (`EORI.B #imm,Dn`) would flip a control in the undeclared `tests/owned_cpu/test_timing.c`.**

## Performance

- **Duration:** 82 min
- **Started:** 2026-10-12T22:14:48Z (approximate, first rerun)
- **Completed:** 2026-10-12
- **Tasks:** 3 (Task 1 and Task 2 ran the loop through rerun 9, Task 3 reviewed and ran the sanitizers)
- **Files modified:** 10 (9 outside `.planning`)

## Accomplishments

- Past the 05-12 stop: rerun 0 reported `LEA (d16,PC),An` again, rerun 1 onward moved the guest through `CMPM.B`, `MOVE.L Dm,Dn`, `MOVEM.L list,-(An)`, `MOVE.B (Ay)+,(Ax)+`, `MOVE.L Dn,(An)+`, `ANDI.B #imm,Dn`, a byte write at `$380051` (calendar) and `ORI.B #imm,Dn`.
- Each encoding has a failing-first regression (result, every CCR flag, Section 8 clocks, `memory_bus` tallies) and an unobserved-neighbor table that still returns `OWNED_CPU_UNSUPPORTED_OPCODE` with no side effect; three older controls moved to still-unsupported neighbors without weakening them.
- The uPD4990A model implements the serial command register, shift register, time counter with carry, time-pulse and data-out timers and the test-mode fault. State is per instance, seeded from `GN_MVS_CALENDAR_EPOCH` and advanced only by executed clocks (one second is exactly 12,000,000 clocks). Its two output pins are not wired to the status register because no run has read them yet.
- Last rerun table row: `replan-required` (R20), with the exact file and control named. The R23 handoff to 05-22 did not trigger (C = 9 of 10).

## Task Commits

1. **Task 1: rerun 0, `LEA (d16,PC),An`** - `f07f867` (test RED), `9c7597e` (feat), `dad77b0` (docs row 1); rerun 0 row `562dc60`
2. **Task 2: reruns 2-9** - per rerun test RED, feat and docs row:
   - 2 `CMPM.B`: `2d8d393`, `aac5360`, `24ee9f6`
   - 3 `MOVE.L Dm,Dn`: `16bfd1f`, `a05df01`, `977dea9`
   - 4 `MOVEM.L list,-(An)`: `07f9df2`, `6a1ffc1`, `826a0ab`
   - 5 `MOVE.B (Ay)+,(Ax)+`: `d05bee3`, `e225b27`, `57d4b36`
   - 6 `MOVE.L Dn,(An)+`: `8a59924`, `9d242b9`, `307b49d`
   - 7 `ANDI.B #imm,Dn`: `37297f6`, `ef1cab3`, `c24d977`
   - 8 calendar `$380051`: `ab6dd02`, `e8e77d5`, `152e329`
   - 9 `ORI.B #imm,Dn`: `8ce824e`, `22a23ea`, `b46461d`
   - 10 `EORI.B #imm,Dn` (stopped): RED `1d778a5`, revert `38b2bd4`, stop row `3f1aefd`
3. **Task 3: in-plan review and sanitizer closeout** - `88df4a9`

**Plan metadata:** the SUMMARY and state commit that follows this file.

## Files Created/Modified

- `experiments/owned_cpu/cpu.c` - eight added decode entries with PRM and Section 8 comments
- `experiments/owned_cpu/cpu.h`, `source-manifest.json`, `state-inventory.json` - regenerated core identity
- `tests/owned_cpu/test_semantics.c` - regressions, neighbor tables, A7 bank rows
- `src/instance.c`, `src/sdk_private.h` - uPD4990A section, `GN_MVS_CALENDAR_EPOCH`, test-only hooks `gn_test_mvs_write_bus8` and `gn_test_mvs_calendar`
- `tests/mvs/test_mvs.c` - `calendar` and `calendar-timing` board-behavior groups
- `docs/mvs-media.md` - sources S21-S21u and the calendar subsection
- `05-VALIDATION.md` - rerun table, stop classification, review

## Decisions Made

See `key-decisions`. The `GN_MVS_CALENDAR_EPOCH` seed is an emulator choice, not hardware and not host time.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 3 - Blocking] Test hooks added in the calendar RED commit**
- **Found during:** Task 2, rerun 8
- **Issue:** the calendar regression needs a bus-write hook and a calendar accessor to compile; the plan's RED set is the test file alone.
- **Fix:** the RED commit also adds the two test-only hooks and an unused zero state in `src/instance.c` and `src/sdk_private.h`; the behavior arrived in GREEN. The kept failure is the guest write faulting (`gn_run_mvs == GN_STATUS_OK` assertion).
- **Files modified:** `src/instance.c`, `src/sdk_private.h`, `tests/mvs/test_mvs.c`
- **Committed in:** `ab6dd02`

**2. [Rule 1 - Bug] Two RED test mistakes corrected in GREEN**
- **Found during:** rerun 3 and rerun 8
- **Issue:** the `MOVE.L Dm,Dn` RED encoded one case with a predecrement destination (opcode 0x2705 is `-(An)`); the calendar timing RED ignored the carried sub-tick remainder when predicting the first pulse toggle.
- **Fix:** corrected the case and recomputed the expectation with the integer chip-tick arithmetic. Both are test-only changes inside the GREEN commits.
- **Files modified:** `tests/owned_cpu/test_semantics.c`, `tests/mvs/test_mvs.c`
- **Committed in:** `a05df01`, `e8e77d5`

**3. [Rule 4 - stop table R20] EORI.B stop**
- **Found during:** rerun 10 GREEN
- **Issue:** admitting `EORI.B #imm,Dn` fails `illegal_eori_byte_reserved_ea_enters_vector_four` in `tests/owned_cpu/test_timing.c`, whose `valid_but_unimplemented` control is `EORI.B #imm,D0`. The file is not declared by this plan and the plan forbids editing an undeclared file.
- **Fix:** withdrew the RED by `git revert` (`38b2bd4`) and recorded the R20 stop row; no restriction of the register field was used to dodge the control.
- **Verification:** owned-debug 65 of 65 after the revert; inventory check passed.

---

**Total deviations:** 3 (1 blocking-hook scaffold, 1 test-bug fix pair, 1 stop-table stop). **Impact:** none on correctness; the stop is the plan's own R20 outcome.

## Issues Encountered

- The independent reviewer subagent the plan asks for in Task 3 could not be spawned from the executor's tools; the review is a documented self-review with `open: independent reviewer` recorded for the orchestrator or 05-23.
- `inventory.py refresh-manifest` rewrites only the manifest; `cpu.h` and `state-inventory.json` hashes were refreshed by a small scratch script each iteration.

## Known Stubs

None. The calendar output pins (data out, time pulse) are state without a status-register reader by design (demand-only); recorded in `docs/mvs-media.md`.

## Threat Flags

None beyond the plan's register: the new write surface is the existing `$380000` I/O window; test mode is a recorded fault, not a sink.

## Next Phase Readiness

GAME-02 stays Pending. The replan must declare `tests/owned_cpu/test_timing.c`, move its `EORI.B #imm,D0` control to a still-unsupported neighbor such as `EORI.B #imm,(An)` without weakening it, then add `EORI.B #imm,Dn` test-first and continue the loop from rerun 10. Counted reruns used: 9 of the shared 20.

## Self-Check: PASSED

- Created files exist: this SUMMARY, and all modified files listed above.
- Commits reachable from HEAD: `f07f867`, `9c7597e`, `e8e77d5`, `22a23ea`, `38b2bd4`, `88df4a9`.
- Content gate G exits 0 over all 32 loop commits.
