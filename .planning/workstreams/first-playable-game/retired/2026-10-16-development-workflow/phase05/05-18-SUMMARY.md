---
phase: 05-selected-mvs-boot
plan: 18
subsystem: owned-cpu
tags: [mc68000, owned-cpu, exception-timing, baseline-correction, oracle, diagnostic]
status: complete
requires:
  - phase: 05-selected-mvs-boot
    provides: plan 05-11 finding that the implemented exception clocks were the 8-bit-bus Table 7-15 numbers
provides:
  - Owned CPU charges the MC68000 Table 8-14 clocks through named constants (reset 40, interrupt 44, address/bus error 50, illegal/privilege/TRAP 34)
  - Public 12-instruction diagnostic oracle of 172 guest cycles through gn_run, the example, the fuzz driver, the consumer package check, the evidence tooling and fixtures/diagnostic/manifest.json
  - One current contract for exception-entry clocks with the 2026-10-09 sections marked superseded and a 161-row changed-expectation table
  - One recorded selected rerun after the correction
affects: [05-19, 05-20, 05-17]
plan_head_before: 18e78b234d554b5c43ed9be31b5c46f8714112f6
plan_head_after: c186556cc468dba96e54866b7a5fcc1d939fa5ef
actuals:
  tokens: 21500
  tasks: 3
  commits: 9
tech-stack:
  added: []
  patterns:
    - "Test-first intentional baseline change: expectation-only RED commits, then constant GREEN commits, then derived digests and manifest regenerated only after the freshly built runner matches the hand-derived tuple"
key-files:
  created:
    - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/deferred-items.md
  modified:
    - experiments/owned_cpu/cpu.c
    - experiments/owned_cpu/cpu.h
    - experiments/owned_cpu/SUBSET.md
    - experiments/owned_cpu/source-manifest.json
    - experiments/owned_cpu/state-inventory.json
    - tests/owned_cpu/test_timing.c
    - tests/owned_cpu/test_faults.c
    - tests/owned_cpu/test_state.c
    - tests/owned_cpu/test_cold.c
    - tests/owned_cpu/test_diagnostic.c
    - tests/owned_cpu/test_semantics.c
    - tests/owned_cpu/negative_timing.py
    - tests/owned_cpu/ORACLE.md
    - tests/sdk/test_sdk.c
    - tests/sdk/controls.py
    - tests/sdk/test_evidence.py
    - tests/sdk/ORACLE.md
    - examples/diagnostic.c
    - tools/diagnostic/main.c
    - tests/fuzz/sdk_mutation.c
    - tests/consumers/check_package.py
    - fixtures/diagnostic/manifest.json
    - tools/sdk_evidence.py
    - tools/verify_sdk.py
    - tests/mvs/test_mvs.c
    - docs/mvs-media.md
    - docs/rights-inventory.md
    - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-VALIDATION.md
key-decisions:
  - "Correct the exception-entry baseline in one intentional, cited, test-first change (UM Rev. 9.1 Section 8 Table 8-14 printed p. 8-11) rather than carrying the 8-bit-bus Table 7-15 numbers; every changed expectation equals the documented per-event delta."
  - "Model clocks only: Table 8-14 read/write bus-cycle counts add no core counter, state field or identity input."
  - "Leave the arbitrary seeded total-cycle counter (64, derived 68) and the arbitrary 120/76 split requests in the SDK media tests unchanged; they are not reset charges."
  - "No MVS board expectation containing an interrupt-entry total changed; only the 15 reset-only budget runs moved."
requirements-completed: []
coverage:
  - id: D1
    description: "Reset recovery is 40 clocks everywhere it is observed; the public diagnostic run is 172 cycles (40 + 132) with boundaries 40, 44, 52, 72, 76, 92, 100, 120, 124, 140, 148, 168, 172"
    requirement: GAME-02
    verification:
      - kind: unit
        ref: "ctest --preset owned-debug (65 of 65) and ctest --preset sdk-debug (52 of 52); python3 tools/sdk_evidence.py --verify-manifest; python3 tools/verify_sdk.py --suite evidence"
        status: pass
    human_judgment: false
  - id: D2
    description: "Interrupt 44, address/bus error 50 and illegal/privilege/TRAP 34 through named constants at every preflight and charge site; the negative control reads Expected 49 Was 50"
    requirement: GAME-02
    verification:
      - kind: unit
        ref: "tests/owned_cpu/test_timing.c, test_faults.c, test_state.c, test_semantics.c via ctest --preset owned-debug and owned-asan-ubsan (65 of 65 each)"
        status: pass
    human_judgment: false
  - id: D3
    description: "The 2026-10-09 oracle/subset sections are superseded and docs/mvs-media.md states the corrected baseline in force"
    requirement: GAME-02
    verification:
      - kind: unit
        ref: "python3 tools/verify_playable.py --check-docs; python3 -I tools/public_content.py --root . --history-revision HEAD (outcome pass)"
        status: pass
    human_judgment: false
  - id: D4
    description: "Selected rerun after the correction recorded without private values"
    requirement: GAME-02
    verification:
      - kind: unit
        ref: "05-VALIDATION.md 'Selected rerun after the correction' (status unsupported_guest_event, BRA byte displacement)"
        status: pass
    human_judgment: false
---

# Phase 05 Plan 18: Exception-Entry Baseline Correction Summary

The owned 68000 now charges the MC68000 16-bit-bus Table 8-14 clocks (reset 40, interrupt 44, address/bus error 50, illegal/privilege/TRAP 34) instead of the 8-bit-bus Table 7-15 numbers, as one test-first, cited baseline change across the CPU, tests, example, fuzz driver, evidence tooling and fixture manifest.

## Performance

Plan start 2026-10-12; nine plan commits plus this summary. Executed in the resumable steps of the plan (1a, 1b, 1c, 1d, 2a, 2b, 3).

## Accomplishments

- Re-read Table 7-15 (64/72/94/62, 8-bit bus) and Table 8-14 (40/44/50/34, MC68000) from a locally fetched copy of the official PDF (ignored `local/sources/`) before any edit.
- Step 1a/1b/1c: reset-dependent expectations moved by -24 per reset event in RED, `RESET_EVENT_CYCLES` became 40, then diagnostic output digests and `fixtures/diagnostic/manifest.json` were regenerated only after the freshly built runner reported the hand-derived 172 tuple.
- Step 2a/2b: interrupt, address-error and instruction-exception expectations moved by -28, -44 and -28 per event in RED; `EXCEPTION_IRQ_CYCLES`, `EXCEPTION_ADDRESS_ERROR_CYCLES` and `EXCEPTION_INSTRUCTION_CYCLES` replaced every literal 72/94/62 in `cpu.c`.
- Task 3: dated "Exception-entry baseline correction" sections in `tests/owned_cpu/ORACLE.md` (with the 161-row changed-expectation table), `tests/sdk/ORACLE.md` and `experiments/owned_cpu/SUBSET.md`; the 2026-10-09 sections are marked superseded; `docs/mvs-media.md` states the corrected baseline; rights rows refreshed; sanitizer lanes run; one selected rerun recorded.

## Task Commits

| Step | Commit | Subject |
|---|---|---|
| 1a RED | 5f58e10 | test(05-18): expect MC68000 Table 8-14 reset recovery of 40 clocks |
| 1b GREEN | 89e278f | fix(05-18): charge MC68000 Table 8-14 reset recovery of 40 clocks |
| 1c | 679f953 | chore(05-18): regenerate diagnostic digests and manifest |
| 2a RED | b663605 | test(05-18): expect MC68000 Table 8-14 exception-entry clocks |
| 2a RED (derived total) | 24f8673 | test(05-18): expect derived address-error total of 54 clocks |
| 2b GREEN | f50d868 | fix(05-18): charge MC68000 Table 8-14 exception constants |
| 3 docs | 9e2be4c | docs(05-18): record the exception-entry baseline correction |
| 3 validation | 6fd8ed5 | docs(05-18): record validation evidence and the selected rerun |
| 3 rights | c186556 | docs(05-18): refresh rights rows for the corrected baseline |

## Verification

- `ctest --preset owned-debug` 65 of 65; inventory check passed; `ctest --preset sdk-debug` 52 of 52; `ctest --preset owned-asan-ubsan` 65 of 65.
- `python3 tools/sdk_evidence.py --verify-manifest`, `tools/verify_sdk.py --suite evidence` and `--suite matrix`, `tools/verify_playable.py --check-docs` and `tools/public_content.py` (history revision HEAD, outcome pass, no findings) pass.
- RED evidence: before the reset constant changed, `sdk_diagnostic` failed (`Expected 12 Was 10:sdk.run.instructions`, `Expected 40 Was 64:sdk.boundary.elapsed-this-call`); before the exception constants changed, owned-debug failed `Expected 34 Was 62`, `Expected 50 Was 94`, `Expected 44 Was 72` among others.

## Selected rerun

Selected rerun ran on the ignored local media (one `qualify_local_boot.py` run): status `unsupported_guest_event`, first blocking signal `BRA` with an 8-bit displacement, unchanged from the end of 05-11 and owned by the next gap plan (05-20 encoding demand). No PCs, words, paths or hashes are recorded. No encoding was added; GAME-02 stays Pending.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] Missed derived total in the exception RED commit**
- **Found during:** Step 2b verification (owned-debug after the constants changed)
- **Issue:** `odd_reset_vectors_and_odd_store_are_explicit` asserted a derived total of 98 (MOVEQ 4 + address error 94) that the literal-based sweep did not catch.
- **Fix:** Corrected to 54 in its own `test(05-18)` commit (24f8673) before the GREEN commit, so RED-before-GREEN history still holds; the row is in the ORACLE table.
- **Files modified:** tests/owned_cpu/test_semantics.c
- **Commit:** 24f8673

**2. [Rule 3 - Blocking] Identity refresh needs more than `refresh-manifest`**
- **Found during:** Step 1b
- **Issue:** `inventory.py refresh-manifest` only rewrites `source-manifest.json`; `cpu.h` carries the `cpu.c` SHA-256 and `state-inventory.json` carries its own source hashes, so the inventory check stayed red.
- **Fix:** Updated the `cpu.h` core identity and the `state-inventory.json` source hashes from the current files, then refreshed the manifest (same mechanical procedure as earlier plans' "refresh identity" steps).
- **Files modified:** experiments/owned_cpu/cpu.h, state-inventory.json, source-manifest.json
- **Commits:** 89e278f, f50d868, 9e2be4c

### Deferred Issues

- `runtime_writable_storage` fails under `ctest --preset sdk-asan-ubsan` (51 of 52 pass) because the audit lists AddressSanitizer's own instrumentation symbols as writable runtime storage; it passes in sdk-debug and is unrelated to this plan. Logged in `deferred-items.md`; not fixed (scope boundary). The earlier closeout ran that lane as `-R '^mvs_'` only.

## Authentication gates

None. The MC68000 manual PDF was fetched anonymously into the ignored `local/sources/` directory and not committed.

## Known Stubs

None.

## Threat Flags

None. No new endpoints, auth paths or trust-boundary file access.

## Self-Check: PASSED

- All nine commits resolve as ancestors of HEAD; `cpu.c` defines `RESET_EVENT_CYCLES UINT64_C(40)`, `EXCEPTION_IRQ_CYCLES UINT64_C(44)`, `EXCEPTION_ADDRESS_ERROR_CYCLES UINT64_C(50)` and `EXCEPTION_INSTRUCTION_CYCLES UINT64_C(34)`; `fixtures/diagnostic/manifest.json` contains `"values":[10,4663,1,172,172,0,12,302,1]`.
