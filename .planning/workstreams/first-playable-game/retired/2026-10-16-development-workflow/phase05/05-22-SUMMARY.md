---
phase: 05-selected-mvs-boot
plan: 22
subsystem: mvs-demand-loop
tags: [mvs, owned-68000, demand-loop, reg-status-a, selected-rerun, replan-required, r23]
status: stopped-replan-required
requires:
  - phase: 05-selected-mvs-boot
    provides: plan 05-21 R20 stop row (E2 entry, EORI.B #imm,Dn, C 9)
provides:
  - "Ten guest-demanded items, each test-first with a PRM page, a Section 8 table citation, tallies and unobserved-neighbor controls: EORI.B #imm,Dn; LSR.B #n,Dn; MOVE.B #imm,Dn; EOR.B Dm,Dn; AND.B Dm,Dn; SUBI.B #imm,Dn; CMPI.L #imm,(xxx).L; LEA (xxx).W,An; ADD.B (An)+,Dn (nine owned-68000 encodings) and the REG_STATUS_A byte read at $320001"
  - "REG_STATUS_A: coin, service and unused bits constant, 4-slot sense bit 0, uPD4990A time pulse and data out read live from the per-instance calendar pins (sources S22 and continuation rows, mirror 0x01fffe)"
  - "Three controls moved to still-unsupported neighbors without weakening any assertion (test_timing.c EORI.B array, EORI.B entries of the ANDI.B and ORI.B tables, SUBI.B entry of the EORI.B table)"
  - "Rerun rows 10-19, a resume-confirmation row and the R23 total-bound stop row in the shared '### Rerun table'; '### Plan 05-22 precondition' and '### Plan 05-22 in-plan review' in 05-VALIDATION.md"
affects: [05-23, 05-13, next-gap-round]
plan_head_before: 301eb6010775f8cd6ccaac3bfb498c57113b8c8e
plan_head_after: b30f4129bc5d9a0bcdfc3648268e7fa61b57f570
actuals:
  tokens: 40000
  tasks: 3
  commits: 34
tech-stack:
  added: []
  patterns:
    - "RED commit (regression fails with the kept failure line), GREEN commit, validation-only boundary commit per counted rerun"
    - "Status register byte read live from per-instance device pins; no input pressed, no host input"
key-files:
  created: []
  modified:
    - experiments/owned_cpu/cpu.c
    - experiments/owned_cpu/cpu.h
    - experiments/owned_cpu/source-manifest.json
    - experiments/owned_cpu/state-inventory.json
    - tests/owned_cpu/test_semantics.c
    - tests/owned_cpu/test_timing.c
    - src/instance.c
    - tests/mvs/test_mvs.c
    - docs/mvs-media.md
    - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-VALIDATION.md
key-decisions:
  - "E2 entry ran from iteration 10: EORI.B #imm,Dn admitted with its three controls moved test-first; the R20 cause was removed by declaring tests/owned_cpu/test_timing.c."
  - "REG_STATUS_A is the low byte of the pinned MAME AUDIO_COIN port for the selected set (neogeo input ports): bits 0-4 high with nothing pressed, bit 5 low, bit 6 time pulse, bit 7 data out; the sound reply byte at $320000 stays a recorded fault until demanded (R11)."
  - "R23 total bound reached: counted reruns 20 of 20 with a continue row (SUBQ.L #n,Dn, R1 kind cpu) still first; recorded as the no-run row 'stop after 19 (R23, no run)'."
requirements-completed: []
coverage:
  - id: D1
    description: "Nine owned-68000 encodings demanded by the selected run, each with PRM and Section 8 citations, bus tallies and neighbor controls"
    requirement: GAME-02
    verification:
      - kind: unit
        ref: "ctest --preset owned-debug (65 of 65), owned-asan-ubsan (65 of 65), inventory.py check"
        status: pass
    human_judgment: false
  - id: D2
    description: "REG_STATUS_A byte read with calendar pins, mirrors, isolation, reset and fault controls"
    requirement: GAME-02
    verification:
      - kind: integration
        ref: "mvs_test --board-behavior via ctest --preset sdk-debug (18 of 18), sdk-asan-ubsan (51 of 51)"
        status: pass
      - kind: other
        ref: "python3 -I tools/mvs/check_sources.py --doc docs/mvs-media.md --require S1,S20,S21,S22,S9 (89 rows ok)"
        status: pass
    human_judgment: false
  - id: D3
    description: "Selected rerun reaches attract_start"
    requirement: GAME-02
    verification: []
    human_judgment: true
    rationale: "Not achieved: the total bound stopped the loop at SUBQ.L #n,Dn (R23). GAME-02 stays Pending until a replan or 05-13 records the two-run completion."
duration: 59min
completed: 2026-10-13
---

# Phase 5 Plan 22: Demand loop segment 2 Summary

**Nine owned-68000 encodings (starting with `EORI.B #imm,Dn` and its moved controls) and the REG_STATUS_A byte read were added test-first from ten counted selected reruns, then the shared bound of 20 was reached while `SUBQ.L #n,Dn` was still the first blocking signal (R23).**

## Performance

- **Duration:** 59 min
- **Started:** 2026-10-13T12:50:16Z
- **Completed:** 2026-10-13
- **Tasks:** 3 (Task 1 and Task 2 ran iterations 10-19 in one loop, Task 3 reviewed and ran the sanitizers)
- **Files modified:** 10 (9 outside `.planning`)

## Accomplishments

- E2 entry confirmed (last row: 05-21 `stop after 9 (R20, no run)`, C 9). Iteration 10 admitted `EORI.B #imm,Dn` and moved the three controls it would flip; the loop then moved the guest through `LSR.B`, `MOVE.B #imm,Dn`, a byte read at `$320001` (REG_STATUS_A), `EOR.B Dm,Dn`, `AND.B Dm,Dn`, `SUBI.B`, `CMPI.L #imm,(xxx).L`, `LEA (xxx).W,An` and `ADD.B (An)+,Dn`.
- Each encoding has a failing-first regression (result, every CCR flag, Section 8 clocks, `memory_bus` tallies) and an unobserved-neighbor table that still returns `OWNED_CPU_UNSUPPORTED_OPCODE` with no side effect.
- REG_STATUS_A wires the uPD4990A time pulse and data out (kept as state by 05-21) to bits 6 and 7 of the status byte, with 10 fetched S-rows (S22 family) re-checked by `check_sources.py`.
- Last rerun-table row: `stop after 19 (R23, no run)`, row type `replan-required` (R23), C 20, naming `SUBQ.L #n,Dn` (R1, kind `cpu`).

## Task Commits

1. **P:** `d12fe7d` (precondition, E2 run)
2. **Rerun 10 `EORI.B #imm,Dn`:** `e38633a` (RED), `ab620f2` (GREEN), resume confirmation row `7768642`, row `2b3cda1`
3. **Rerun 11 `LSR.B #n,Dn`:** `cee783c`, `07aefb2`, `239c9fa`
4. **Rerun 12 `MOVE.B #imm,Dn`:** `643485f`, `0f827d3`, `b6e683a`
5. **Rerun 13 io REG_STATUS_A:** `e59ab26`, `da18f3e`, `da79f6d`
6. **Rerun 14 `EOR.B Dm,Dn`:** `31a691e`, `0480f5d`, `b350a3a`
7. **Rerun 15 `AND.B Dm,Dn`:** `92a483d`, `47a5a4d`, `5625422`
8. **Rerun 16 `SUBI.B #imm,Dn`:** `bb59ad0`, `ee0998c`, `5b52af8`
9. **Rerun 17 `CMPI.L #imm,(xxx).L`:** `b95f313`, `5551e54`, `27571c2`
10. **Rerun 18 `LEA (xxx).W,An`:** `f5be21e`, `1a7cfba`, `fdbde22`
11. **Rerun 19 `ADD.B (An)+,Dn`:** `cb9adc1`, `6c4730d`, `4393f10`
12. **R23 stop row:** `76e219e`
13. **Task 3 closeout:** `b30f412`

## Files Created/Modified

- `experiments/owned_cpu/cpu.c` - nine added decode entries with PRM and Section 8 comments
- `experiments/owned_cpu/cpu.h`, `source-manifest.json`, `state-inventory.json` - regenerated core identity per GREEN
- `tests/owned_cpu/test_semantics.c`, `tests/owned_cpu/test_timing.c` - regressions, neighbor tables, three moved controls
- `src/instance.c` - REG_STATUS_A byte read; `tests/mvs/test_mvs.c` - `check_status_a` in the board-behavior groups
- `docs/mvs-media.md` - REG_STATUS_A table row and text, sources S22-S22j
- `05-VALIDATION.md` - rerun rows 10-19, R23 stop row, precondition note, in-plan review

## Decisions Made

See `key-decisions`. The `GN_MVS_CALENDAR_EPOCH` seed is unchanged and defined only in `src/sdk_private.h`.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] RED test mistake corrected in GREEN (rerun 13)**
- **Found during:** rerun 13 GREEN
- **Issue:** the REG_STATUS_A regression issued a strobe before clocking the command bits, which executed REGISTER HOLD and raised the time pulse; its citation comment named S22-S22f although the rows run to S22j.
- **Fix:** removed the stray strobe and corrected the comment in the GREEN commit.
- **Files modified:** `tests/mvs/test_mvs.c`
- **Committed in:** `da18f3e`

**2. [Rule 1 - Process] Stale qualifier binary spent one counted rerun**
- **Found during:** rerun 10
- **Issue:** `qualify_local_boot.py` runs the already built `build/sdk-debug/mvs_qualify` and does not rebuild it; the first run after the `EORI.B` GREEN used the pre-GREEN binary and re-observed the entry item.
- **Fix:** recorded honestly as the counted `resume confirmation after rerun 9` row (C 10, commit `7768642`) and built the sdk-debug preset before every later run. Row 10 therefore has C 11, as the plan allows.
- **Verification:** counter check prints `C ok: 20` over all rows.

**3. [Rule 4 - stop table R23] Total bound reached**
- **Found during:** rerun 19
- **Issue:** after counted rerun 19 the first blocking signal is `SUBQ.L #n,Dn` (R1, kind `cpu`) with C 20.
- **Fix:** no qualification run started at C 20; recorded the no-run row `stop after 19 (R23, no run)`.

**Total deviations:** 3 (1 test-bug fix, 1 process loss of one counted run, 1 stop-table stop). **Impact:** none on correctness; the stop is the plan's own R23 outcome.

## Issues Encountered

- The independent reviewer subagent the plan asks for could not be spawned from the executor's tools; the review is a documented self-review with `open: independent reviewer` carried forward (05-21 finding, still open) for the orchestrator or 05-23.
- `inventory.py refresh-manifest` rewrites only the manifest; the `cpu.h` and `state-inventory.json` hashes were refreshed by a small scratch script each GREEN (as in 05-21).

## Known Stubs

None. REG_STATUS_A coin, service and sense bits are constants by design (no input is pressed, no host input); documented in `docs/mvs-media.md`.

## Threat Flags

None beyond the plan's register: the new read surface is the existing `$300000-$3fffff` I/O window (`$320001` byte only); the word read at `$320000` and the byte read at `$320000` remain recorded faults.

## Next Phase Readiness

GAME-02 stays Pending. The loop stopped at R23 with `SUBQ.L #n,Dn` (owned-68000 encoding, kind `cpu`) as the first blocking signal; 20 of the shared 20 counted reruns are spent. Plan 05-23 handles stop classification for both segments. Open items for it: independent reviewer (carried from 05-21), `move_byte_postincrement_neighbors_stay_unsupported` label mismatch, `MOVEM.L` odd-address status (05-21 finding 7), and rebuilding `build/sdk-debug` before any further qualification run.

## Self-Check: PASSED

- Created files exist: this SUMMARY and all modified files listed above.
- Commits reachable from HEAD: `d12fe7d`, `ab620f2`, `da18f3e`, `6c4730d`, `76e219e`, `b30f412`.
- Counter check prints `C ok: 20`; control check prints `control check ok`; content gate G exits 0 over all 73 loop commits.
