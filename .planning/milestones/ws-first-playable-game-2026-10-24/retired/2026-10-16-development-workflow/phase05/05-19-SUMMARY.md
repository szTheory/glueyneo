---
phase: 05-selected-mvs-boot
plan: 19
subsystem: owned-cpu
tags: [mc68000, owned-cpu, stack-bank, timing-citations, section-8, baseline-correction, oracle]
status: complete
requires:
  - phase: 05-selected-mvs-boot
    provides: plan 05-11 findings "Stack-bank mirror" and "Older instruction-timing citations"; plan 05-18 Table 8-14 exception baseline
provides:
  - write_address_register() keeps the active banked stack pointer equal to A7 after every address-register write
  - JSR/BSR/RTS push and pop on the active (user or supervisor) stack
  - Every owned-CPU timing citation names its MC68000 Section 8 table and printed page, with a 43-row audit in tests/owned_cpu/ORACLE.md
  - Five test-first clock corrections (Bcc byte/word not taken, DBcc expired, MOVE.B Dn,(xxx).L, MOVEA.L (An)+,An)
  - One recorded selected rerun after the closeout
affects: [05-20, 05-17]
plan_head_before: 48ecf5e561747f05d228861154be16f9af032d4e
plan_head_after: 7447602e3904f8a8100b2602c29e5153f29ab3f7
actuals:
  tokens: 36000
  tasks: 3
  commits: 10
tech-stack:
  added: []
  patterns:
    - "One address-register write helper mirrors A7 into the active bank; restore validation is unchanged and still rejects A7 not equal to the active bank"
    - "Audit table with Section 8 clocks, implemented clocks and counting-fixture tallies; unmodeled prefetch reads named per row"
key-files:
  created: []
  modified:
    - experiments/owned_cpu/cpu.c
    - experiments/owned_cpu/cpu.h
    - experiments/owned_cpu/SUBSET.md
    - experiments/owned_cpu/source-manifest.json
    - experiments/owned_cpu/state-inventory.json
    - tests/owned_cpu/test_state.c
    - tests/owned_cpu/test_semantics.c
    - tests/owned_cpu/ORACLE.md
    - tests/mvs/test_mvs.c
    - docs/mvs-media.md
    - docs/rights-inventory.md
    - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-VALIDATION.md
    - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/deferred-items.md
key-decisions:
  - "Route every address-register write through write_address_register(); keep set_supervisor_stack_pointer only for the RTE frame restore, which runs in supervisor mode before set_supervisor_status."
  - "Push helpers use the active bank because exception entry already sets SR.S before pushing; exception sequencing is unchanged."
  - "Correct the MC68000 Section 8 disagreements found by the audit, including MOVEA.L (An)+,An, which was a Section 8 misreading (Table 8-3 at p. 8-4, 14 clocks) rather than a Section 9 citation."
  - "Model clocks and fixture callback tallies only; Section 8 refill reads the no-prefetch core does not perform are named in the audit rows, not added as callbacks."
requirements-completed: []
coverage:
  - id: D1
    description: "A7 writes keep the active bank consistent for capture/restore and mode switches; JSR/BSR/RTS in user mode move usp; A0-A6 writes leave both banks alone"
    requirement: GAME-02
    verification:
      - kind: unit
        ref: "tests/owned_cpu/test_state.c movea_to_a7_keeps_active_bank_for_capture_and_restore; tests/owned_cpu/test_semantics.c address_register_writes_keep_the_active_stack_bank_consistent via ctest --preset owned-debug and owned-asan-ubsan (65 of 65)"
        status: pass
    human_judgment: false
  - id: D2
    description: "No timing citation points at Section 9; five Section 8 clock disagreements corrected test-first"
    requirement: GAME-02
    verification:
      - kind: unit
        ref: "ctest --preset owned-debug (65 of 65), sdk-debug (52 of 52); citation grep and rights/docs checks; tests/owned_cpu/ORACLE.md Section 8 citation audit"
        status: pass
    human_judgment: false
  - id: D3
    description: "Selected rerun after the closeout recorded without private values"
    requirement: GAME-02
    verification:
      - kind: unit
        ref: "05-VALIDATION.md 'Selected rerun after the correctness closeout' (status unsupported_guest_event, BRA byte displacement)"
        status: pass
    human_judgment: false
---

# Phase 05 Plan 19: Stack-Bank Mirror and Section 8 Citation Audit Summary

Every owned-CPU address-register write now keeps the active banked stack pointer equal to A7, JSR/BSR/RTS use the active stack, and every timing citation names an MC68000 Section 8 table and printed page, with five clock disagreements corrected test-first.

## Performance

Plan start 2026-10-12; ten plan commits plus this summary. Three tasks, each in RED then GREEN order.

## Accomplishments

- Task 1 (tracer): `write_address_register()` mirrors index-7 writes into SSP (SR.S set) or USP; `MOVEA.L Dn,An` went through it first. The RED capture-after-`MOVEA.L Dn,A7` case failed in supervisor and user mode before the helper existed.
- Task 2: all remaining address-register writers (LEA, MOVEA forms, `(An)+` stores/loads, MOVEM, ADDQ.L to An, RTS) and the JSR/BSR push helpers use the helper. A table-driven regression runs 19 instruction classes with A7 and (for the 14 classes with a register field) A3, in supervisor and user mode, checking active and inactive banks and restoring the captured state into a fresh owner. The mechanical check that no decode/execute function assigns `address_registers[...]` directly prints nothing.
- Task 3: re-read Tables 8-1 to 8-14 from the local copy of the official PDF; re-pointed 35 grep lines of citations in `cpu.c` plus the `docs/mvs-media.md` citations; recorded 43 audit rows; corrected five clock values; refreshed identity, rights rows and validation; ran the sanitizer lanes and one selected rerun.

### Audit outcome (which citations changed value)

| Site | Old | New | Section 8 citation |
|---|---:|---:|---|
| Bcc byte, not taken | 6 | 8 | Table 8-9, p. 8-7: 8(1/0) |
| Bcc word, not taken | 10 | 12 | Table 8-9, p. 8-7: 12(2/0) |
| DBcc cc false, counter expired | 16 | 14 | Table 8-9, p. 8-7: 14(3/0) |
| `MOVE.B Dn,(xxx).L` | 12 | 16 | Table 8-2, p. 8-2: 16(3/1) |
| `MOVEA.L (An)+,An` | 14 | 12 | Table 8-3, p. 8-3: 12(3/0) |

The other 29 `cpu.c` rows agree; taken-branch rows (Bcc 10, DBcc not expired 10) did not change. Fixture tallies: reads and writes asserted for the branch and DBcc rows (reads equal Section 8 except the named refill reads), and for the two program-level corrections (6 reads/0 writes; 5 reads/1 write). In `tests/mvs/test_mvs.c` only the three synthetic derivations containing `MOVE.B Dn,(xxx).L` moved (20, 36 and 24 cycles).

## Task Commits

| Step | Commit | Subject |
|---|---|---|
| 1 RED | 12f2d30 | test(05-19): expect MOVEA.L to A7 to update the active stack bank |
| 1 GREEN | 5c40a7f | fix(05-19): mirror A7 writes into the active stack bank |
| 2 RED | d847577 | test(05-19): expect every A-register write to keep the active stack bank |
| 2 GREEN | 3ed3c9d | fix(05-19): route every A-register write and JSR/BSR/RTS stack access through the active bank |
| 3 RED | 0ab8c79 | test(05-19): expect MC68000 Section 8 clocks and bus tallies for Bcc, DBcc, MOVE.B Dn,(xxx).L and MOVEA.L (An)+,An |
| 3 RED (MVS) | 8b0386c | test(05-19): expect corrected MOVE.B Dn,(xxx).L clocks in MVS synthetic programs |
| 3 GREEN | 3068814 | fix(05-19): charge MC68000 Section 8 clocks for Bcc, DBcc, MOVE.B Dn,(xxx).L and MOVEA.L (An)+,An |
| 3 docs | c289134 | docs(05-19): record the Section 8 citation audit and the active stack bank |
| 3 validation | 361788c | docs(05-19): record validation evidence and the selected rerun |
| 3 rights | 7447602 | docs(05-19): refresh rights rows for the audited oracle and MVS test source |

## Verification

- `ctest --preset owned-debug` 65 of 65; inventory check passed; `ctest --preset sdk-debug` 52 of 52; `ctest --preset owned-asan-ubsan` 65 of 65; `ctest --preset sdk-asan-ubsan -R '^mvs_'` 9 of 9; no `runtime error` or AddressSanitizer output.
- `python3 tools/verify_playable.py --check-docs` passed; `python3 -I tools/public_content.py --root . --history-revision HEAD` outcome pass; citation grep clean; the rights row for `tests/owned_cpu/ORACLE.md` matches `shasum -a 256` at HEAD.
- RED evidence (unmodified Unity lines) is recorded in 05-VALIDATION.md "Plan 05-19 correctness closeout".

## Selected rerun

One `qualify_local_boot.py` run on the ignored local media: status `unsupported_guest_event`, first blocking signal `BRA` with an 8-bit displacement, unchanged from 05-18, owned by 05-20 encoding demand. No PCs, words, paths or hashes are recorded. No encoding was added; GAME-02 stays Pending.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] `MOVEA.L (An)+,An` charged 14 instead of Table 8-3's 12**
- **Found during:** Task 3 audit (re-reading Table 8-3 for the MOVE.L rows)
- **Issue:** The site cited Section 8 (Table 8-3, "p. 8-4") but charged 14 clocks; Table 8-3 gives (An)+ to An as 12(3/0) on p. 8-3. It was not on the Section 9 grep list.
- **Fix:** RED regression first (renamed `movea_long_postincrement_loads_address_register_in_12_cycles`, with a 6-read/0-write program tally), then 12 clocks and a corrected citation; listed as an intentional baseline change.
- **Files modified:** experiments/owned_cpu/cpu.c, tests/owned_cpu/test_semantics.c, docs/mvs-media.md
- **Commits:** 0ab8c79, 3068814

**2. [Rule 1 - Bug] Stale Table 7-15 comment on the illegal-instruction path**
- **Found during:** Task 3 audit
- **Issue:** A comment still cited Table 7-15 (62 clocks, 8-bit bus) although plan 05-18 moved the charge to 34.
- **Fix:** Comment re-pointed to Table 8-14, p. 8-11; no behavior change.
- **Commit:** 3068814

**3. [Rule 3 - Blocking] Capture/restore case per class placed in test_semantics.c**
- **Issue:** The plan asked for one capture/restore case per class in `test_state.c`. The table-driven regression in `test_semantics.c` already captures after each instruction and restores into a fresh owner for every class and both modes, so duplicating the table in `test_state.c` would add a second copy of the same encodings.
- **Fix:** `test_state.c` carries the tracer `MOVEA.L Dn,A7` supervisor/user/mode-switch case; every other class is covered by the semantics table including the restore round trip.

**4. [Rule 3 - Blocking] Identity refresh needs a helper beyond `refresh-manifest`**
- **Issue:** As in 05-18, `cpu.h` carries the `cpu.c` SHA-256 and `state-inventory.json` carries its own source hashes; `refresh-manifest` rewrites only `source-manifest.json`.
- **Fix:** A local scratch script recomputed the `cpu.h` define and every `state-inventory.json` source hash, then `refresh-manifest` ran (not committed; same mechanical procedure as 05-18).

### Deferred Issues

- `runtime_writable_storage` still fails under the full `ctest --preset sdk-asan-ubsan` lane (51 of 52) because of ASan's own instrumentation symbols; pre-existing (confirmed at the commit before 05-18), logged in `deferred-items.md`, not touched.

## Authentication gates

None.

## Known Stubs

None.

## Threat Flags

None. The threat register's T-05-62 (single helper, restore validation unchanged, A7/A3 regressions in both modes, sanitizer lane), T-05-63 (each change has a Section 8 citation, a RED regression and an audit row; no assertion relaxed) and T-05-64 (rerun row carries status and mnemonic class only; history scan passed) were applied as planned.

## Self-Check: PASSED

- All ten commits resolve as ancestors of HEAD; `cpu.c` defines `write_address_register` once and the allowed-writer awk check prints nothing; `docs/rights-inventory.md` rows for `tests/owned_cpu/ORACLE.md` and `tests/mvs/test_mvs.c` match the committed files; `tests/owned_cpu/ORACLE.md` has exactly one `## Section 8 citation audit` heading.
