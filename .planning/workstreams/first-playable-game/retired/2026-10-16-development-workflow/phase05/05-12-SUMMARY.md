---
phase: 05-selected-mvs-boot
plan: 12
subsystem: mvs-io
tags: [mvs, reg-dipsw, io-status, selected-rerun, replan-required, bus-fault]
status: stopped-replan-required
requires:
  - phase: 05-selected-mvs-boot
    provides: plan 05-20 handoff for the REG_DIPSW input/DIP read
provides:
  - REG_DIPSW read at $300001 (mask 0x01ff7e) returning the cited all-switches-off default 0xff
  - Cartridge P2 program window bounded to $200000-$2fffff, so $300000 and above fault unless a register is cited
  - io-status case group in mvs_test --board-behavior with mirror, determinism and four out-of-subset fault controls
  - Sources S18-S20c in docs/mvs-media.md and the "Input, status and calendar" section
  - Plan 05-12 reruns record with the precondition branch, rerun 1 and the stop classification
affects: [05-13, 05-17, next-gap-round]
plan_head_before: 569533e1dcff19d67ca83665d0797b2e52a7fdb0
plan_head_after: 0b66e76e2b54b0acc4c3d90a03f886cc06badcf1
actuals:
  tokens: 9000
  tasks: 2
  commits: 6
tech-stack:
  added: []
  patterns:
    - "RED commit (value assertion fails), GREEN commit, then a validation-only boundary commit"
    - "I/O address served by a cited register or recorded as a bus fault; no blanket program-byte default"
key-files:
  created: []
  modified:
    - src/instance.c
    - src/mvs/mvs_bus.c
    - src/sdk_private.h
    - tests/mvs/test_mvs.c
    - docs/mvs-media.md
    - docs/rights-inventory.md
    - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-VALIDATION.md
key-decisions:
  - "Precondition branch (b): the last 05-20 row is a handoff for REG_DIPSW, so the sound handshake is recorded as not demanded and Task 1 (Z80 integration) is not run."
  - "REG_DIPSW default is 0xff because every pinned MAME DSW switch default is its Off/Normal position; the scratch all-ones answer is adopted only because those cited defaults produce it."
  - "End the program window at $2fffff (MAME cart space) so no I/O address is silently answered from program bytes."
  - "LEA (d16,PC),An is an owned-CPU encoding that 05-12 does not own and no later plan owns: replan-required, GAME-02 Pending."
requirements-completed: []
coverage:
  - id: D1
    description: "REG_DIPSW default and I/O fault controls, test-first, with MAME source and wiki oldid citations"
    requirement: GAME-02
    verification:
      - kind: unit
        ref: "mvs_board_behavior io-status group via ctest --preset sdk-debug (9 of 9 mvs_), asan-ubsan (15 of 15 mvs_/z80_admission)"
        status: pass
    human_judgment: false
  - id: D2
    description: "Selected rerun after the register: the memory-test repeat is gone and the first blocking signal is LEA (d16,PC),An, an owned-CPU encoding"
    requirement: GAME-02
    verification:
      - kind: other
        ref: "05-VALIDATION.md 'Plan 05-12 reruns'"
        status: pass
    human_judgment: false
duration: ~35min
completed: 2026-10-12
---

# Phase 05 Plan 12: REG_DIPSW and I/O Fault Boundary Summary

REG_DIPSW at `$300001` now returns the cited all-switches-off default `0xff` and I/O addresses no longer fall through to cartridge program bytes; the selected boot leaves its memory-test repeat and stops at the owned-CPU encoding `LEA (d16,PC),An`, which this plan does not own (replan-required).

## Performance

Six plan commits plus this summary. One counted rerun C = 1 of the allowed 12 (rerun 0 uncounted).

## Precondition and Task 1

The last "Plan 05-20 reruns" row is a `handoff` to 05-12 for the `$300001` REG_DIPSW read (branch (b)). No `$320000` access, sound-reply polling or calendar access was observed, so "sound handshake not demanded at this point" is recorded with that row reference. Task 1 was not run: no `src/mvs/mvs_sound.c`, no Z80 link into the runtime, `tests/chips/Z80-ADMISSION.md` unchanged. The Z80 claim boundary is therefore unchanged.

## Accomplishments

- RED `cc9c187`: added a `gn_test_mvs_read_bus8` test hook (test builds only) and the `io-status` group; it failed on the REG_DIPSW value assertion because the byte was served from program bytes.
- GREEN `7f11214`: `gn_read8` serves `(address & ~0x01ff7e) == 0x300001` as `0xff`, and `mvs_bus.c` ends the P2 program window at `$2fffff`.
- Rerun 1 of the selected media: `unsupported_guest_event` at `LEA (d16,PC),An`, the same encoding the 05-20 scratch run predicted. The `$300001` poll and the memory-test repeat are gone.
- Docs: new section "Input, status and calendar", claim-table row, "Cartridge program windows" mapping corrected, fetched source rows S18, S18b, S19-S19g, S20, S20b, S20c (`check_sources.py` reports 58 rows ok).

### Register implemented

| Register | Address (mask) | Value | Citation |
|---|---|---|---|
| REG_DIPSW | `$300001` (mirror `0x01ff7e`) | `0xff` | MAME 31e52312 `neogeo.cpp` DSW port defaults (lines 1814-1836), `in0_edge_r` (899-902), read handler and mirror (1581-1583); wiki "Memory mapped registers" oldid 9288 (address, decode mask `$FE0081`, active low). Evidence class: reference emulator differential plus community documentation, not hardware truth |

### Rerun table

| Rerun | Added | Status after | Next first blocking signal | Owner | Row type | C |
|---:|---|---|---|---|---|---:|
| 0 | none | `guest_instruction_budget_exhausted` | `$300001` REG_DIPSW served from program bytes | 05-12 | handoff (from 05-20) | 0 |
| 1 | REG_DIPSW default; P2 window bound | `unsupported_guest_event` | `LEA (d16,PC),An` (owned-CPU encoding) | no remaining plan (05-11/05-20 loop) | `replan-required` | 1 |

## Task Commits

| Step | Subject |
|---|---|
| precondition | docs(05-12): record precondition branch (b) and rerun 0 |
| RED | test(05-12): rerun 1 RED REG_DIPSW default and I/O fault controls |
| GREEN | feat(05-12): rerun 1 REG_DIPSW default and bound the P2 window |
| record | docs(05-12): record rerun 1, REG_DIPSW sources and stop classification |
| closeout | docs(05-12): refresh rights row for the io-status test source; docs(05-12): record sanitizer, matrix and rights closeout |

## Verification

- `ctest --preset sdk-debug -R '^(mvs_|z80_admission|qualification_runner|runtime_writable_storage|runtime_writable_storage_audit)'` 18 of 18; `tests/sdk/test_matrix_evidence.py` and `tools/verify_sdk.py --suite matrix` pass (package consumers included).
- `ctest --preset sdk-asan-ubsan -R '^(mvs_|z80_admission)'` 15 of 15, no sanitizer output.
- `verify_playable.py --check-docs` and `public_content.py --history-revision HEAD` pass after the rights row refresh; no host clock call under `src/`.
- `MAX_RUN_CHUNKS 256u` unchanged; no PC special-cased; no golden or budget changed.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 3 - Blocking] Test hook for byte reads**
- **Issue:** the owned CPU has no `MOVE.B (xxx).L,Dn`, so a guest cannot read `$300001` as a byte.
- **Fix:** added `gn_test_mvs_read_bus8` (declared in `src/sdk_private.h`, defined in `src/instance.c`, test hooks only) mirroring the existing word hook.
- **Commit:** `cc9c187`.

**2. [Rule 2 - Missing critical] Bound the P2 program window**
- **Issue:** the old window `address >= 0x200000` served program bytes for all of `$300000-$3fffff`, a blanket default that hid every I/O register; the plan requires out-of-subset I/O reads to fault.
- **Fix:** end the window at `$2fffff` (MAME cart space) in `src/mvs/mvs_bus.c`.
- **Commit:** `7f11214`.

**3. [Plan wording] Source line numbers in a code comment**
- **Issue:** the GREEN commit cited MAME lines 1725 and 1713-1736 for the cart-space comment; the correct lines are 1728 and 1709-1736. Corrected in the record commit `992a7f6`.

**Total deviations:** 3. **Impact:** none on behavior beyond the intended fault boundary.

### Deferred Issues

- `runtime_writable_storage` fails under the full `ctest --preset sdk-asan-ubsan` lane (ASan instrumentation symbols); pre-existing, in `deferred-items.md`, not touched.
- `ctest --preset sdk-tsan -R '^(mvs_|z80_admission)'`: `mvs_import_contract` and `mvs_import_mutation` fail to link their test importer (`___tsan_func_entry` undefined in the prebuilt zlib archive); 13 of 15 pass. The failing files are untouched by this plan; not verified against the base revision, recorded for the owner of the importer tests.
- Not implemented because not demanded: `$300000` P1 inputs, `$340000`, `$380000` system status, `$320000` sound latch pair, uPD4990A calendar. Each faults with a recorded address until a rerun reaches it.

## Authentication gates

None.

## Known Stubs

None.

## Threat Flags

None. T-05-34 and T-05-36 not applicable (no Z80 integration was run); T-05-35 applied (constant per instance, grep gate shows no host clock under `src/`); T-05-37 applied (rows carry register names, addresses and counts only; history scan passed).

## Stop classification

Last row: not `attract_start`. First blocking signal `LEA (d16,PC),An`, an owned-CPU encoding. Owners of CPU encodings (05-11, 05-20) are earlier plans of this round and complete; no later plan owns them and 05-12 may not edit `experiments/owned_cpu/`. Row type `replan-required`, GAME-02 Pending. Plan 05-13 and later plans must not start in this run (their precondition reads this row). Next: `/gsd-plan-phase 05 --ws first-playable-game --gaps`.

## Self-Check: PASSED

- All six plan commits are ancestors of HEAD; `src/instance.c`, `src/mvs/mvs_bus.c`, `src/sdk_private.h`, `tests/mvs/test_mvs.c`, `docs/mvs-media.md`, `docs/rights-inventory.md` and `05-VALIDATION.md` carry the changes; the rights row for `tests/mvs/test_mvs.c` matches `shasum -a 256` and its last-changing commit.
