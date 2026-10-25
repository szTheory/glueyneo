---
phase: 05-selected-mvs-boot
plan: "02"
subsystem: mvs-core
tags: [C17, MVS, 68000, CMake, CTest]
requires:
  - phase: 04-public-playable-tracer
    provides: [Owned C17 core and bounded synthetic MVS test infrastructure]
provides:
  - Source-qualified owned-68000 instruction and effective-address slices selected from captured events
  - Guest-driven MVS banking, released-input, video-register and sound-path regressions
  - Bounded BIOS request/entry checkpoint evidence with private details retained locally
affects: [05-selected-mvs-boot, owned-cpu-subset, local-mvs-diagnostics]
actuals:
  tokens: 370097
  tasks: 2
  commits: 141
  plan_head_before: 88bb8c9ba5a434a260d8ae2fa23c0c0a29e7aaa1
  plan_head_after: 37a88978711570acc674acc268223c5e1d16e9e1
tech-stack:
  added: []
  patterns:
    - Evidence-selected CPU families keep size, mode, flags, timing, ordered bus effects and unsupported neighbors explicit
    - Guest-generated board controls validate both accepted lanes and fail-closed neighboring accesses
key-files:
  created: []
  modified:
    - docs/mvs-media.md
    - experiments/owned_cpu/SUBSET.md
    - experiments/owned_cpu/cpu.c
    - src/instance.c
    - src/mvs/mvs_bus.c
    - tests/mvs/qualification_failure_driver.c
    - tests/mvs/test_mvs.c
    - tests/mvs/test_mvs_qualification.py
    - tests/owned_cpu/ORACLE.md
    - tests/owned_cpu/test_semantics.c
    - tools/mvs/mvs_qualify.c
    - tools/mvs/qualify_local_boot.py
key-decisions:
  - "Accept MVS selectors only within the six-entry range; empty slots preserve the one loaded mapping."
  - "Keep the BIOS request/entry predicate distinct from selected-title, rendered-video and frontend acceptance."
  - "Retain private first-fault details in ignored local reports and expose only the validated generic public projection."
  - "Treat the new BIOS request/entry checkpoint as bounded progress; it does not identify the earlier exact bus access or establish GAME-02."
requirements-completed: [MEDIA-02]
coverage:
  - id: D1
    description: "Evidence-selected CPU and MVS board behavior has original guest-driven regressions, source-qualified expected results and fail-closed neighboring cases."
    verification:
      - kind: integration
        ref: "ctest --preset owned-debug -R '^(owned_cpu_semantics|owned_cpu_faults|mvs_board_behavior|mvs_boot_checkpoint|mvs_attract_predicate|mvs_failure_diagnostics|mvs_media_contract)$' --output-on-failure --no-tests=error"
        status: pass
      - kind: integration
        ref: "ctest --preset owned-asan-ubsan -R '^(owned_cpu_semantics|owned_cpu_faults|mvs_board_behavior)$' --output-on-failure --no-tests=error"
        status: pass
    human_judgment: false
  - id: D2
    description: "The bounded private native run reaches the title-independent BIOS request/entry predicate; this does not establish selected-title or frontend acceptance."
    verification:
      - kind: e2e
        ref: "bounded private runner safe projection: status=attract_start, guest_executed=true; exit 0"
        status: pass
    human_judgment: false
  - id: D3
    description: "First-fault and scripted-frame diagnostics preserve validated generic failure classification while dropping private execution details from public output."
    verification:
      - kind: integration
        ref: "mvs_failure_diagnostics and mvs_media_contract within the focused owned-debug CTest group"
        status: pass
    human_judgment: false
metrics:
  duration: 6h 51m
  completed: 2026-10-19
  status: complete
---

# Phase 05 Plan 02: Selected MVS Boot Summary

**Source-qualified 68000 and MVS board slices now pass guest-driven regressions and reach the BIOS request/entry checkpoint.**

## Performance

- **Duration:** 6h 51m wall elapsed from the original plan start.
- **Started:** 2026-10-19T00:25:59Z.
- **Completed:** 2026-10-19T07:16:32Z.
- **Tasks:** 2/2.
- **Production and test files modified:** 12.
- **Measured plan commits:** 141 from `88bb8c9` through `37a8897`; the ledger includes the earlier partial/halt records and incremental TDD/source commits. The final summary and state metadata commit is separate.
- **Actual diff estimate:** 1,480,388 diff characters / 4 = 370,097 tokens across the 12 plan implementation files, measured from the persisted plan base. This is the same chars/4 scale as the plan estimate.

## Accomplishments

- Added bounded MVS slot selection and bank handling. Selectors outside the six-slot range fail closed; with one loaded slot, selecting an empty slot keeps the active mapping. Guest tests cover word and byte-lane behavior.
- Added the evidence-selected owned-68000 instruction/addressing slices with register, flag, timing, fetch/order, alignment, exception and unsupported-neighbor coverage. Explicit sign-extension helpers keep CPU and expected-address math defined under C17.
- Reconciled MVS board behavior against pinned source and original guests: released P1/P2 idle reads, P2 banking, video-register mirrors and byte lanes, bounds faults, and the source-backed sound command/device path. No response was fabricated.
- Corrected native and Python qualification handling for first-instruction faults, main-bus callback faults and scripted-frame faults. Generic reports now retain consistent completed-instruction progress and failure classification while excluding private details from public projection.
- Updated the owned CPU subset/oracle and MVS behavior/source matrix, including the 0x20000 video-register mirror and the mapped upper alias/out-of-range boundary.
- The latest bounded private run exited 0; its safe projection is `status=attract_start`, `guest_executed=true`, invocation attempted. This is the title-independent BIOS request/entry predicate only. It is not a rendered-title, selected-frontend or Phase 05 acceptance result.

## Task Commits

- **Task 1:** RED `a4bb79b`; GREEN `04fcc34`.
- **Task 2:** Incremental TDD/source commits culminate in `37a8897` (`fix(05-02): complete source-qualified CPU and MVS slice`).

The earlier partial summary and halt records remain in commit history as failure history; this final summary supersedes their halted status without erasing their reports or failed assertions.

## Test Evidence

- `cmake --build --preset owned-debug` — passed; Ninja reported no work.
- Focused owned-debug group (`owned_cpu_semantics`, `owned_cpu_faults`, `mvs_board_behavior`, `mvs_boot_checkpoint`, `mvs_attract_predicate`, `mvs_failure_diagnostics`, `mvs_media_contract`) — passed 7/7.
- Focused owned-asan-ubsan group (`owned_cpu_semantics`, `owned_cpu_faults`, `mvs_board_behavior`) — passed 3/3.
- The maintained bounded local runner exited 0; its invocation-specific ignored report was checked through the safe projection above.
- Independent scoped review — clean, zero findings across 12 implementation/test/documentation files. The reviewed implementation diff hash is `746ea5182cf324eb9eeb6d4644f062ca8656a89baa84a316c58d48825925fdda`; the committed tree matches that review snapshot.
- `git diff --check` and staged diff checks — passed.

## Causal Hypotheses and Limits

The slot-select behavior matched the pinned MVS handler: an existing slot changes selection, while an empty slot does not replace the loaded mapping. Subsequent private first-event evidence selected legal CPU operations and address modes that were missing from the owned subset; each addition was tested against the MC68000 Programmer's Reference Manual/User's Manual timing tables and existing fetch, bus and exception helpers. Board-window conclusions are emulator-differential evidence against the pinned MAME source, not hardware truth.

An early coarse event classification suggested a sound-CPU bus path. The captured diagnostic flow and subsequent CPU/board regressions instead support the staged CPU and MVS-window work recorded here. The exact access from the earlier retained main-bus fault remains unknown; this run does not retroactively identify it. No raw private tuple, opcode, address, media identity or local path is included here.

## Deviations from Plan

### Auto-fixed correctness and review findings

1. **Task 2 — repaired the synthetic address-error control.** The vector helper accepts a byte offset, so the vector-3 case now uses the table offset rather than the vector number. The expected architectural exception assertions remain intact.
2. **Task 2 — fixed test-only undefined/out-of-bounds behavior.** Added explicit sign-extension math to expected effective addresses and corrected a stack fixture extent found by ASan; an already-supported instruction was also removed from the unsupported-neighbor list.
3. **Task 2 — aligned failure diagnostics with their validated contract.** First-instruction faults now report consistent zero completed-instruction progress; guest bus callback faults and scripted-frame faults preserve their generic guest-fault classification and diagnostic tuple.
4. **Task 2 — matched pinned MVS byte-lane behavior.** P2 selector and video-register high-byte writes now follow the documented callback lane behavior; low-byte-only video writes and out-of-range video reads still fail closed. Documentation and boundary tests now agree on the 0x20000 mirror.

These are in-scope correctness repairs under the executor's automatic-fix rules. The initial failing vector assertion and sanitizer finding remain documented here and their local reports remain ignored; they were fixed and rerun rather than discarded or relaxed.

**Total deviations:** 4 correctness fixes. No new dependency, framework or runtime was added.

## Requirements and Readiness

- **MEDIA-02:** remains complete from 05-01; no status change was needed here.
- **GAME-02:** remains pending. This plan reaches and verifies a BIOS request/entry checkpoint but does not establish the selected title's attract/rendered behavior.
- Phase 05 remains incomplete; plans 05-03 and 05-04 have not run. No frontend, selected-title visual or audible acceptance is claimed.

## User Setup Required

None.

## Self-Check: PASSED

- The implementation commit `37a8897` is present and is the measured plan head after production changes.
- The independent review artifact is retained at `05-02-REVIEW.md`.
- All stated focused test commands and the bounded local result were observed on the final implementation tree.
