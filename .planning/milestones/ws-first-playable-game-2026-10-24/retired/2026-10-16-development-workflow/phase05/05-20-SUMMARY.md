---
phase: 05-selected-mvs-boot
plan: 20
subsystem: owned-cpu
tags: [mc68000, owned-cpu, encoding-demand, selected-rerun, handoff, section-8]
status: complete
requires:
  - phase: 05-selected-mvs-boot
    provides: plan 05-19 corrected Section 8 baseline, write_address_register() and the BRA byte stop
provides:
  - Seven demand-driven owned 68000 encodings (BRA.B, MOVE.B Dn,Dn, ADDI.W #imm,Dn, ANDI.W #imm,Dn, OR.L Dm,Dn, MOVE.L #imm,(An), CLR.B (xxx).L), each test-first with a Section 8 clock, bus-tally regression and neighbor control
  - Plan 05-20 rerun table with rerun 0 to 7 and a stop classification
  - A recorded handoff to plan 05-12 for the REG_DIPSW input/DIP read
affects: [05-12, 05-13, 05-17]
plan_head_before: 0dbf05afeca965931a64a37922ba1bebba5a9e21
plan_head_after: 363b17b1c8bbfa25e07281fc75b3caf9199cbe4f
actuals:
  tokens: 14100
  tasks: 3
  commits: 25
tech-stack:
  added: []
  patterns:
    - "RED commit, then GREEN commit (cpu.c, SUBSET.md, ORACLE.md, identity), then a validation-only boundary commit per encoding"
    - "Unobserved-neighbor control table per encoding; an older control is moved, never weakened, when its encoding becomes admitted"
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
  - "Admit BRA.B with any nonzero displacement byte, including 0xff read as -1 like the existing Bcc byte form; BRA.W and BSR.B stay unsupported."
  - "OR.L Dm,Dn costs 8 clocks: Table 8-4 gives 6(1/0)+ for long op<ea>,Dn and footnote ** raises the base to 8 for register direct."
  - "Classify the rerun 7 stall as a 05-12 handoff (REG_DIPSW read served from program bytes) on scratch evidence, instead of widening this plan to src/instance.c."
requirements-completed: []
coverage:
  - id: D1
    description: "Seven observed owned-CPU encodings with PRM and Section 8 citations, result/CCR/clock/bus-tally regressions and neighbor controls"
    requirement: GAME-02
    verification:
      - kind: unit
        ref: "tests/owned_cpu/test_semantics.c via ctest --preset owned-debug (65 of 65), owned-asan-ubsan (65 of 65), inventory check pass"
        status: pass
    human_judgment: false
  - id: D2
    description: "Rerun table 0-7 and stop classification: first blocking signal after the CPU demand is the REG_DIPSW read, handed to 05-12"
    requirement: GAME-02
    verification:
      - kind: other
        ref: "05-VALIDATION.md 'Plan 05-20 reruns'"
        status: pass
    human_judgment: true
    rationale: "The handoff owner rests on an uncommitted scratch experiment (all-ones DIP byte), which a reader must judge; the owning plan 05-12 will confirm or refute it with its own regression."
duration: ~45min
completed: 2026-10-12
---

# Phase 05 Plan 20: Demand-Driven Owned 68000 Encodings Summary

Seven selected-guest-demanded 68000 encodings were added test-first on the Section 8 baseline; the eighth qualification run no longer stopped at an encoding but at the BIOS repeating its memory test because the `$300001` DIP byte is unmodeled, which is recorded as a handoff to plan 05-12.

## Performance

Plan start 2026-10-12; 25 plan commits (7 RED, 1 extra RED correction, 7 GREEN, 8 record/closeout, 2 docs) plus this summary. Counted reruns C = 7 of the allowed 16.

## Accomplishments

- Rerun 0 (uncounted) confirmed the plan-start stop at `BRA` with an 8-bit displacement, unchanged from 05-19.
- Each of seven encodings was implemented only after a recorded rerun stopped exactly at it, with a `test(05-20)` RED commit (Unity line `Expected 8 Was 6` on the new regression), a `feat(05-20)` commit and a `docs(05-20): record rerun <k>` boundary.
- Rerun 7 ended `guest_instruction_budget_exhausted` (256 of 256 chunks, `TRACE_OVERFLOW`, no interrupt, mask 7). Per-chunk scratch sampling showed the BIOS alternating its work-RAM and backup-RAM memory-test passes; the only polled input was `$300001` REG_DIPSW. A scratch run answering that byte with all ones left the repeat and stopped at `LEA (d16,PC),An`. Owner: 05-12 (handoff).

### Rerun table (counted total C in the last column)

| Rerun | Added encoding | Citation | Next first blocking signal | Owner | C |
|---:|---|---|---|---|---:|
| 0 | none | n/a | `BRA` byte displacement | 05-20 | 0 |
| 1 | `BRA.B` nonzero displacement, 10 clocks | PRM p. 4-55 / Table 8-9 p. 8-7 | `MOVE.B` Dn to Dn | 05-20 | 1 |
| 2 | `MOVE.B` Dn,Dn, 4 | PRM pp. 4-116 to 4-118 / Table 8-2 p. 8-2 | `ADDI.W #imm,Dn` | 05-20 | 2 |
| 3 | `ADDI.W #imm,Dn`, 8 | PRM pp. 4-9 to 4-10 / Table 8-5 p. 8-5 | `ANDI.W #imm,Dn` | 05-20 | 3 |
| 4 | `ANDI.W #imm,Dn`, 8 | PRM pp. 4-18 to 4-19 / Table 8-5 p. 8-5 | `OR.L` Dm,Dn | 05-20 | 4 |
| 5 | `OR.L` Dm,Dn, 8 | PRM pp. 4-150 to 4-151 / Table 8-4 p. 8-4 (**) | `MOVE.L #imm,(An)` | 05-20 | 5 |
| 6 | `MOVE.L #imm,(An)`, 20 | PRM pp. 4-116 to 4-118 / Table 8-3 p. 8-3 | `CLR.B (xxx).L` | 05-20 | 6 |
| 7 | `CLR.B (xxx).L`, 20 | PRM pp. 4-73 to 4-74 / Table 8-6 p. 8-6 + Table 8-1 p. 8-2 | REG_DIPSW input/DIP read (budget stall) | 05-12 handoff | 7 |

## Task Commits

| Step | Subject |
|---|---|
| B0 | docs(05-20): record rerun 0 |
| 1-7 | per encoding, see `git log --grep='(05-20)'` (subjects `test(05-20): rerun <k> RED ...`, `feat(05-20): rerun <k> ...`, `docs(05-20): record rerun <k>` for k = 1..7) |
| 7 extra | test(05-20): rerun 7 RED correct neighbor control and write-fault setup |
| closeout | docs(05-20): record stop classification, sanitizer closeout and encodings; docs(05-20): refresh rights row for the extended oracle |

## Verification

- `ctest --preset owned-debug` 65 of 65 and `inventory.py check` pass; `ctest --preset sdk-debug -R '^mvs_'` 9 of 9.
- `ctest --preset owned-asan-ubsan` 65 of 65 and `ctest --preset sdk-asan-ubsan -R '^mvs_'` 9 of 9, no `runtime error` or AddressSanitizer output.
- `ctest --preset sdk-debug -R '^(qualification_runner|runtime_writable_storage|runtime_writable_storage_audit)$'` 3 of 3; `verify_playable.py --check-docs` passes; `public_content.py --history-revision HEAD` outcome `pass`; the ORACLE.md rights row matches `shasum -a 256` and its last-changing commit.
- `grep -c "MAX_RUN_CHUNKS 256u" tools/mvs/mvs_qualify.c` prints 1.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] BRA citation page**
- **Found during:** rerun 3 (reading the PRM page footers while citing ADDI)
- **Issue:** the BRA entry was cited as pp. 4-54 to 4-55, but 4-54 is the previous page's footer; the entry is on p. 4-55 only.
- **Fix:** corrected in cpu.c, SUBSET.md, ORACLE.md and the rerun table in the rerun 4 GREEN commit.
- **Commit:** the `feat(05-20): rerun 4` commit.

**2. [Rule 3 - Blocking] Extra RED commit for rerun 7**
- **Issue:** the old `CLR.B (xxx).L` neighbor control in `clr_neighbors_stay_unsupported` and a write-fault setup in the new test (the fail counter was armed relative to zero) had to change; both are test-only.
- **Fix:** a second `test(05-20): rerun 7 RED ...` commit before the GREEN commit; the control moved to `CLR.B (xxx).W`, verified RED against the pre-implementation `cpu.c`.

**3. [Rule 3 - Blocking] Identity refresh helper**
- **Issue:** as in 05-18 and 05-19, `cpu.h` and `state-inventory.json` carry source hashes that `refresh-manifest` does not rewrite; a scratch script recomputed them before every GREEN commit (not committed).
- **Note:** the inventory check reports a stale test-source record at each RED commit and passes at each GREEN commit.

**4. [Plan wording] PRM copy**
- The official PRM PDF was fetched into the ignored `local/sources/` (never committed) to cite printed pages.

**Total deviations:** 4 (1 bug in a citation, 2 blocking, 1 note). **Impact:** none on behavior.

### Deferred Issues

- `runtime_writable_storage` still fails under the full `ctest --preset sdk-asan-ubsan` lane (ASan instrumentation symbols); pre-existing, in `deferred-items.md`, not touched.
- The odd-address (address error) branch of `MOVE.L #imm,(An)` is copied from the already-tested `(An)+` form and has no dedicated regression; the next plan touching this encoding should add one.

## Authentication gates

None.

## Known Stubs

None.

## Threat Flags

None. T-05-65 (narrow decode, citations, neighbor controls, sanitizer lane, identity refresh), T-05-66 (rows carry mnemonic/size/EA class, status, owner and counts only; history scan passed) and T-05-67 (bound of 16 not extended, 7 used, `MAX_RUN_CHUNKS` unchanged) were applied as planned.

## Stop classification

Last row: not `attract_start`. First blocking signal is the `$300001` REG_DIPSW input/DIP read (budget stall, not a CPU encoding), owner plan 05-12, row type `handoff`. GAME-02 stays Pending. Next: `/gsd-execute-phase 05 --gaps-only --ws first-playable-game` runs plan 05-12 (precondition branch (b)); plan 05-12's own work will model the DIP byte and rerun.

## Self-Check: PASSED

- All 25 plan commits are ancestors of HEAD; `cpu.c`, `SUBSET.md`, `ORACLE.md`, `test_semantics.c`, `docs/mvs-media.md`, `docs/rights-inventory.md` and `05-VALIDATION.md` exist and carry the seven encodings; the rights row for `tests/owned_cpu/ORACLE.md` matches the committed file.
