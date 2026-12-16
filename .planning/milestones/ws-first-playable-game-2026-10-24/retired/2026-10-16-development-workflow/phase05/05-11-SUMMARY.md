---
phase: 05-selected-mvs-boot
plan: 11
subsystem: owned-cpu
tags: [mc68000, owned-cpu, decode, oracle, handoff, replan-required]
requires:
  - phase: 05-selected-mvs-boot
    provides: plan 05-10 handoff naming the MOVE.L An,(d16,An) decode defect as the first blocker
provides:
  - Decode repair so MOVE.L An,(d16,An) no longer executes as MOVEA.L An,An
  - Twelve guest-demanded owned 68000 encodings, each test-first with Motorola citations, flag/clock/bus-count regressions and unsupported-neighbor controls
  - Refreshed owned CPU identity (cpu.h core identity, state inventory, source manifest)
  - Twelve recorded selected reruns with the exact next blocking encoding (BRA, byte displacement)
  - Settled source finding for exception-entry timing (Table 7-15 is the 8-bit bus table; Table 8-14 is the MC68000 table)
affects: [05-12, 05-13, 05-17]
plan_head_before: bf15e02a2b45ef8a915cbbd4059c6418bbf4b705
plan_head_after: ef9434a58294e82678ab7f36f5a4ed0661fcee0a
actuals:
  tokens: 25200
  tasks: 3
  commits: 27
tech-stack:
  added: []
  patterns:
    - "Observed-encoding-only decode: each branch matches the exact mnemonic/size/EA class the guest executed and a table-driven neighbor control proves the rest still returns OWNED_CPU_UNSUPPORTED_OPCODE"
    - "Fail-closed extension words: MOVEA.L (d8,PC,Xn),An rejects extension bits 10-8 so scale and full-format words are not silently accepted"
key-files:
  created: []
  modified:
    - experiments/owned_cpu/cpu.c
    - experiments/owned_cpu/cpu.h
    - experiments/owned_cpu/SUBSET.md
    - experiments/owned_cpu/source-manifest.json
    - experiments/owned_cpu/state-inventory.json
    - tests/owned_cpu/test_semantics.c
    - tests/owned_cpu/ORACLE.md
    - docs/mvs-media.md
    - docs/rights-inventory.md
    - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-VALIDATION.md
key-decisions:
  - "Admit only the exact encodings the guest was observed to execute (twelve), each with a neighbor that still faults; ADDQ and LSL accept their quick-count operand range because the count is an operand, not a separate encoding."
  - "Stop after the 12-rerun bound with the next blocker still an owned-CPU encoding (BRA, byte displacement): record replan-required for the next gap round instead of widening this plan."
  - "Do not change the exception-entry baseline (64/72/94/62 are the 8-bit-bus Table 7-15 numbers; the MC68000 values are Table 8-14: 40/44/50/34). The correction needs undeclared tests and the 05-10 frame-phase expectations, so it is a recorded open baseline item."
  - "Move two older neighbor controls (MOVE.L An,Dn and MOVE.W (An)+,Dn) to still-unsupported encodings because those encodings are now admitted; no assertion was relaxed."
requirements-completed: []
coverage:
  - id: D1
    description: "MOVEA.L An,An decode no longer swallows MOVE.L An,(d16,An); the store executes in 16 clocks with correct flags and bus counts"
    requirement: GAME-02
    verification:
      - kind: unit
        ref: "tests/owned_cpu/test_semantics.c#move_long_address_register_to_displacement_stores_in_16_cycles (ctest --preset owned-debug)"
        status: pass
    human_judgment: false
  - id: D2
    description: "Eleven further guest-demanded encodings (CLR.B, TST.B, ADDQ.B, CMPA.L, MOVE.L An,Dn, MOVE.B (An)+,Dn, CMPI.B, LSL.W, MOVEA.L (d8,PC,Xn),An, JSR (An), MOVE.W (An)+,Dn) with result, flag, clock and bus-count assertions"
    requirement: GAME-02
    verification:
      - kind: unit
        ref: "tests/owned_cpu/test_semantics.c (one test per encoding); ctest --preset owned-debug and owned-asan-ubsan, 65 of 65"
        status: pass
    human_judgment: false
  - id: D3
    description: "Every added encoding has an unobserved-neighbor control returning OWNED_CPU_UNSUPPORTED_OPCODE"
    requirement: GAME-02
    verification:
      - kind: unit
        ref: "tests/owned_cpu/test_semantics.c (*_neighbors_stay_unsupported tables)"
        status: pass
    human_judgment: false
  - id: D4
    description: "Identity, MVS lanes, sanitizer lanes, docs gate and public-content history gate at the final commit"
    requirement: GAME-02
    verification:
      - kind: integration
        ref: "python3 tools/owned_cpu/inventory.py check; ctest --preset sdk-debug -R '^mvs_' (9 of 9); ctest --preset sdk-asan-ubsan -R '^mvs_' (9 of 9); python3 tools/verify_playable.py --check-docs; python3 -I tools/public_content.py --root . --history-revision HEAD (pass)"
        status: pass
    human_judgment: false
  - id: D5
    description: "Selected guest reaches attract/start"
    requirement: GAME-02
    verification: []
    human_judgment: true
    rationale: "Not reached. The private selected media cannot run in public CI; the twelfth recorded rerun still stops at an unsupported owned-CPU encoding (BRA, byte displacement), so GAME-02 stays Pending."
duration: about 2h 10m (start time was not recorded at the start of execution)
completed: 2026-10-12
status: complete
---

# Phase 05 Plan 11: Owned 68000 encodings demanded by the selected boot Summary

**The decode defect that restarted the BIOS is fixed and twelve guest-demanded 68000 encodings are implemented test-first with Motorola citations, but the 12-rerun bound ends with the guest stopped at an unsupported BRA (byte displacement), so GAME-02 stays Pending and the next round is a gap plan.**

GAME-02 stays Pending. `requirements-completed` is empty on purpose: this plan advances the requirement but does not satisfy it, and REQUIREMENTS.md was intentionally not updated.

## Performance

- **Duration:** about 2h 10m (start time not recorded at the start of execution)
- **Completed:** 2026-10-12T20:40Z (SUMMARY write)
- **Tasks:** 3 (Task 1 tracer, Task 2 loop of eleven repeats, Task 3 closeout)
- **Files modified:** 10 (0 created)

## Accomplishments

- **Decode repair.** The `MOVEA.L An,An` branch used mask `0xf0f8`, which ignores the destination register's top mode bit, so `MOVE.L An,(d16,An)` (destination mode 101) ran as a register copy: it clobbered the base register, desynchronized the PC, and the displacement word later decoded as a reserved EORI that raised vector 4 and restarted the BIOS. The mask is now `0xf1f8`.
- **Twelve encodings, each only after a rerun stopped at it:** `MOVE.L An,(d16,An)`, `CLR.B (d16,An)` (reads before it writes, PRM CLR note), `TST.B (xxx).L`, `ADDQ.B #1..8,(xxx).L`, `CMPA.L (xxx).L,An`, `MOVE.L An,Dn`, `MOVE.B (An)+,Dn` (A7 steps by two), `CMPI.B #imm,Dn`, `LSL.W #1..8,Dn`, `MOVEA.L (d8,PC,Xn),An` (brief extension word only), `JSR (An)`, `MOVE.W (An)+,Dn`. Clocks, page-cited sources and flag rules are in `docs/mvs-media.md` ("Owned 68000 encodings added for the selected boot"), `ORACLE.md` and `SUBSET.md`.
- **Neighbor controls.** Every encoding has a table-driven control proving other sizes, other EA modes or other mnemonics of the family still end as `OWNED_CPU_UNSUPPORTED_OPCODE`, and where relevant that no write or read side effect happened.
- **Identity.** `cpu.h` core identity, `state-inventory.json` and `source-manifest.json` were refreshed after every encoding; `inventory.py check` passes (30 fields, 10 compiled sources, 0 mutable globals).
- **Exception-entry finding settled with the primary source** (see Decisions and Deviations).
- **Reruns.** Twelve recorded reruns (`05-VALIDATION.md` "Plan 05-11 reruns"); the last stops at `BRA` with an 8-bit displacement, which the owned branch guard (conditions 2-15) does not admit. No sound, I/O, calendar or protection demand appeared.

## Task Commits

Each encoding is a RED/GREEN pair (RED: failing regression; GREEN: implementation plus rows and identity).

1. **Task 1 (tracer), decode repair + MOVE.L An,(d16,An):** `8ee2192` (test), `9d282e3` (feat)
2. **Task 2, repeated per encoding:**
   - CLR.B (d16,An): `5f21558`, `e9d0685`
   - TST.B (xxx).L: `68b34ce`, `b4099c9`
   - ADDQ.B #n,(xxx).L: `eae7c44`, `6ba0479`
   - CMPA.L (xxx).L,An: `0613a26`, `99e18ac`
   - MOVE.L An,Dn: `259c4ea`, `3118968`
   - MOVE.B (An)+,Dn: `119aabd`, `f37905a`
   - CMPI.B #imm,Dn: `3ce2cb0`, `8c2330a`
   - LSL.W #n,Dn: `406af22`, `1769b55`
   - MOVEA.L (d8,PC,Xn),An: `1e54d01`, `b5f5e72`
   - JSR (An): `53a470e`, `9b43df2`
   - MOVE.W (An)+,Dn: `95da559`, `fa89add`
3. **Task 3 closeout:** `5bb6c9c` (docs, encodings list and exception-table finding), `7656ac7` (docs, rights row alone), `ef9434a` (docs, validation log)

**Plan metadata:** the commit that adds this file, then the state and roadmap commit.

## Selected rerun (public values only)

After rerun 12 the runner status is `unsupported_guest_event` with the first unsupported event being `BRA` (byte displacement, PC-relative). Because the status is not a budget exhaustion there is no stall-diagnosis block, so `diagnosis.attract_rejection` does not exist for these reruns and the sourced predicate contract was not touched. `MAX_RUN_CHUNKS 256u` is unchanged and no PC was special-cased.

## Decisions Made

- Admit only observed encodings, with the quick-count operand range for `ADDQ`/`LSL` and all register numbers for the register fields; neighbors are controlled, not implemented.
- Stop at the 12-rerun bound and record `replan-required` (next: `/gsd-plan-phase 05 --ws first-playable-game --gaps`) rather than keep implementing past the bound. Plans 05-12 and 05-13 will find their preconditions unmet until the CPU gaps close.
- Leave the exception-entry baseline unchanged (see below) and track it explicitly.
- Fail closed on `(d8,PC,Xn)` extension words with bits 10-8 set (scale or full-format words are not MC68000 encodings).

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] Two older neighbor controls became admitted encodings**
- **Found during:** Task 2 (MOVE.L An,Dn and MOVE.W (An)+,Dn)
- **Issue:** `movea_long_address_register_to_address_register_uses_4_cycles` used `MOVE.L An,Dn` and `move_word_address_indirect_to_data_register_uses_8_cycles` used `MOVE.W (An)+,Dn` as "still unsupported" controls; both are now demanded and admitted.
- **Fix:** moved each control to a still-unsupported neighbor (`MOVE.L (An),Dn`, `MOVE.W -(An),Dn`); no assertion was weakened.
- **Files modified:** `tests/owned_cpu/test_semantics.c`
- **Commits:** `259c4ea`, `fa89add`

**2. [Rule 1 - Bug] A MOVE.B neighbor control exercised an already-admitted encoding**
- **Found during:** Task 2 (reviewing the MOVE.W (An)+,Dn control set)
- **Issue:** the `MOVE.B (xxx).L,D1` control ran an existing encoding to completion and only passed because a later zero word faulted, so it proved nothing.
- **Fix:** replaced it with an illegal-size encoding that genuinely faults.
- **Commit:** `95da559`

**3. [Rule 2 - Missing critical] Shared ADDQ/SUBQ byte arithmetic**
- **Found during:** ADDQ.B #n,(xxx).L
- **Issue:** copying the flag logic into a second branch would have split overflow/carry rules across two places.
- **Fix:** extracted `addsubq_byte()`; the earlier `(d16,An)` branch keeps its behavior (flags still commit only after a successful write).
- **Commit:** `6ba0479`

**4. [Rule 1 - Bug] Operand address in the new MOVEA (d8,PC,Xn) test**
- **Issue:** the second case placed data at the wrong address (arithmetic slip in the test).
- **Fix:** corrected the address before the GREEN commit; the implementation was unchanged.
- **Commit:** `b5f5e72`

### Findings recorded, not fixed (out of scope or undeclared files)

- **Exception-entry timing table (the plan's open finding).** Re-fetched UM Rev. 9.1 (official NXP PDF, 2,318,145 bytes). Section 7 is "8-Bit Instruction Execution Times" (MC68008, and MC68HC001/MC68EC000 in 8-bit mode); Table 7-15 (printed p. 7-11) reset 64, interrupt 72, address/bus error 94, illegal/privilege/TRAP 62. Section 8 is the 16-bit MC68000 set; Table 8-14 (printed p. 8-11) reset 40, interrupt 44(5/3) with a 4-clock acknowledge assumption, address/bus error 50, illegal/privilege/TRAP/trace 34. The earlier "correction" attributing Table 7-15 to an "MC68000 column" is contradicted by the source. Baseline not changed here (undeclared tests and the 05-10 frame-phase expectations depend on it); recorded in `ORACLE.md` ("Finding 2026-10-12"), `docs/mvs-media.md` and `05-VALIDATION.md`. `interrupts_taken` keys on the autovector, not the charge, so it stays consistent either way.
- **Section 9 citations.** Many pre-existing clock comments cite UM Section 9 (MC68010). One spot check agrees; the rest are unchecked.
- **Stack-bank mirror.** Pre-existing instructions that write A7 (MOVEA, LEA) do not update the banked `ssp`/`usp` used by state capture and restore validation. The two postincrement encodings added here do mirror it.

**Total deviations:** 4 auto-fixed (3 bug, 1 missing-critical), 3 findings recorded. **Impact:** none on scope; the findings are handed to the next gap plan.

## Authentication Gates

None.

## Issues Encountered

- The TDD RED classifier (`gsd check tdd-red-evidence`) does not parse Unity output and `workflow.tdd_mode` is false for this project; RED evidence is the unmodified Unity failure line of the named test plus a manual semantic assessment (the run ended at the unsupported opcode instead of completing the instruction), recorded in `05-VALIDATION.md`. Each GREEN has a preceding `test(05-11)` commit.
- The twelfth rerun is not `attract_start`: the guest still needs at least the `BRA` byte-displacement encoding and whatever follows.

## Known Stubs

None. (No placeholder or empty-data paths were added.)

## Threat Flags

None. The added decode paths are the ones the plan's threat register (T-05-47) already covers; no new network, auth, file or trust-boundary surface was introduced.

## Next Phase Readiness

- Plan 05-11 is complete as written, but phase 05 is not complete and GAME-02 is Pending.
- Next GSD command: `/gsd-plan-phase 05 --ws first-playable-game --gaps` to plan the continuing owned-CPU demand (starting at `BRA` byte displacement), the exception-entry baseline correction and the A7 stack-bank mirror. Plans 05-12 and 05-13 would find no demand of their own until then.

## Self-Check: PASSED

Created/modified files exist on disk; all 27 plan commits are ancestors of HEAD (`plan_head_before` `bf15e02`, `plan_head_after` `ef9434a`); owned-debug, owned-asan-ubsan, sdk-debug and sdk-asan-ubsan MVS lanes, the inventory check, `--check-docs` and the public-content history gate pass.
