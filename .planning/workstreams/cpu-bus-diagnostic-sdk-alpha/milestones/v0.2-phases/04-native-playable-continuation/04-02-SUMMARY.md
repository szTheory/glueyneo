---
phase: 04-native-playable-continuation
plan: "02"
subsystem: native-state
tags:
  - z80
  - canonical-state
  - decoder-continuation
  - staging
dependency_graph:
  requires:
    - 04-01 private native-state contract
  provides:
    - Private versioned Z80 canonical codec and semantic validator
    - Validated staging, destination rebind, and no-allocation apply seams
    - Per-invocation allocation failure evidence and source-derived inventory
  affects:
    - 04-04 whole-MVS staging and atomic application
    - 04-06 nested allocation failure evidence
tech_stack:
  added: []
  patterns:
    - Fixed-width canonical big-endian state encoding
    - Source-derived decoder state relations
    - Parse-before-allocation staging and destination-owned callback rebinding
    - Test-target-only caller-owned allocation failpoints
key_files:
  created:
    - docs/state-z80-inventory.md
  modified:
    - CMakeLists.txt
    - docs/state-inventory.md
    - src/chips/z80_candidate.c
    - src/chips/z80_candidate.h
    - tests/chips/check_z80_source.py
    - tests/chips/test_z80.c
    - third_party/chips/NOTICE.md
decisions:
  - The pinned decoder labels are contiguous from 0 through 1708; reject out-of-domain steps and validate source-derived cross-field relations.
  - Keep callback/userdata outside canonical bytes; bind only a healthy destination before allocation-free application.
  - Compile allocation failpoint hooks only into z80_admission_test.
  - Preserve the vendored decoder unchanged and bind its exact revision and digest in source checks and documentation.
metrics:
  duration: 18m03s
  completed_date: "2026-10-25"
status: complete
actuals:
  tokens: 18572
  tasks: 2
  commits: 4
commits: 4
plan_head_before: c75c155ec7e487932503acb409f1ce48eb4c9370
plan_head_after: 4319f727fbd0284b0004957b19d0c2cbc5dc073a
---

# Phase 04 Plan 02: Canonical Z80 continuation Summary

Added a 76-byte private `GZ80` v1 codec that validates the pinned decoder’s fields, resumes in-flight microinstructions on independently bound buses, and rejects staging failures without changing live candidates.

## Completed Tasks

| Task | Result | Commit |
| --- | --- | --- |
| 04-02-01: Continue a Z80 microinstruction through canonical private state bytes | Complete | `51ee43f1` RED, `7e65218c` GREEN |
| 04-02-02: Prove private Z80 failure cleanup and preserve source ancestry | Complete | `ac30db6c` RED, `4319f727` GREEN |

## Implementation

- Encoded all future-affecting `z80_t` fields, adapter pins, and cycle count as named fixed-width big-endian values. The format is exactly 76 bytes: `GZ80`, version 1, CPU fields, adapter pins, and cycles.
- Added validation for exact length, magic/version, canonical booleans, pin masks and latches, interrupt mode, prefix/index and opcode relations, interrupt/NMI ranges, and decoder step domain. Staging parses and validates before its only allocation; it makes no bus callbacks and runs no CPU ticks.
- Kept bus callbacks and userdata out of the bytes. Rebind takes them from the healthy destination; apply preserves that destination binding and performs no allocation or callback.
- Added 80 live cut-point continuations through DD/FD, DDCB, ED, CB, ordinary instruction, fetch, and HALT microstates. Resumed source and destination executions matched ordered bus traces, bytes, cycles, pins, completion flags, and memory. Separate cases resumed from IM1 step 1642 and NMI step 1674.
- Added 17 malformed format/relationship cases. Allocation tests covered both allocation sites (adapter construction and staged state), one injected failure at each site, successful allocations after the sweep, and zero tracked leaks. Failed staging preserved destination and peer snapshots and future bus/cycle behavior.
- Added the exact field/offset map and validation rules in [`state-z80-inventory.md`](../../../../../docs/state-z80-inventory.md), updated the current state overview and upstream notice, and extended the source checker to derive the decoder label set and verify the unchanged upstream digest.

## TDD Evidence

| Task | RED evidence | GREEN verification |
| --- | --- | --- |
| 04-02-01 | `restore_rejects_decoder_steps_outside_the_pinned_switch`: expected status 5, observed 0 for `UINT16_MAX`; `check tdd-red-evidence` returned `RED_EVIDENCE_OK`. RED commit `51ee43f1`. | Exact focused command passed; implementation commit `7e65218c`. |
| 04-02-02 | `canonical_state_rejects_mismatched_prefix_entry_opcodes`: expected status 5, observed 0 for step 1685 / opcode `0x3e` / index 1; classifier returned `RED_EVIDENCE_OK`. RED commit `ac30db6c`. | Exact focused command and source checker passed; implementation commit `4319f727`. |

Both JUnit reports and classifier records remain under ignored build output: reports at `build/sdk-debug/build/sdk-debug/04-02-{01,02}-red.xml` and records at `build/sdk-debug/04-02-{01,02}-red-evidence.json`.

## Verification

- `cmake --preset sdk-debug && cmake --build --preset sdk-debug && ctest --preset sdk-debug --no-tests=error -R '^z80_admission_contract$' --output-on-failure` — PASS, 1/1 CTest target; direct Unity run: 16 tests, 0 failures, 0 ignored.
- `python3 tests/chips/check_z80_source.py` — PASS; pinned revision `9e88298ce56319953ac7a43213a1120359f7a3a6`, expected SHA-256, 1,709 decoder labels, domain `0..1708`, 0 holes, `GZ80` v1, 76 bytes.
- `ctest --preset sdk-debug --no-tests=error --output-on-failure` — PASS, 63/63; 157.71 seconds.
- `nm build/sdk-debug/libglueyneo.a` check — PASS; test failpoint symbols are absent from the consumer archive. The generated production compile command also has no `Z80_CANDIDATE_TEST_HOOKS` definition.
- Stub scan over changed implementation, test, notice, and inventory files — no TODO/FIXME/placeholder stubs found. No verification was skipped.

## Deviations from Plan

1. **Decoder hole criterion:** The pinned source has no interior step holes: its complete switch domain is contiguous `0..1708`. The checker derives all numeric and named cases and fails if this domain changes. Runtime validation rejects out-of-domain steps and validates source-derived field relations; it does not invent nonexistent interior holes.
2. **Test-only failpoint build wiring:** Added a target-specific compile definition in `CMakeLists.txt` so allocator hooks and their per-call counters exist only in `z80_admission_test`, as the plan requires. The production archive contains no test-hook symbols.
3. **Current inventory cross-reference:** Updated `docs/state-inventory.md` to replace its now-stale “future Z80 schema” description with the current codec contract and link to the detailed inventory.

## Development Failures and Repairs

- The first test build referenced decoder step macros that are private to the implementation translation unit. The test now names the source-verified numeric steps locally; production headers remain private and unchanged in scope.
- An early independent-memory comparison failed because the test destination RAM did not yet contain the source’s checkpoint-time memory bytes. The witness now copies the external memory image at the cut while retaining separate memory and callback bindings.
- The initial IM1 witness expected `iff1` to be cleared at step 1642. Source shows the interrupt-entry case clears it when that step executes, so the capture correctly observes it set immediately before execution; the assertion now reflects that boundary.

## Limits

This implements the private Z80 chip continuation seam only. It does not add MVS board/device state to the public SDK codec, and it does not claim full Z80 instruction coverage or hardware equivalence. Whole-MVS state remains unsupported pending the later chip and board integration plans.

## Self-Check: PASSED

All eight plan implementation/documentation files and this summary exist. The four RED/GREEN task commits are ancestors of the current plan branch HEAD.
