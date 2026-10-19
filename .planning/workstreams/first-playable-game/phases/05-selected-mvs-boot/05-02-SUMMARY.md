---
phase: 05-selected-mvs-boot
plan: "02"
subsystem: mvs-core
tags: [C17, MVS, 68000, CMake, CTest]
requires:
  - phase: 04-public-playable-tracer
    provides: [Owned C17 core and bounded synthetic MVS test infrastructure]
provides:
  - Source-qualified synthetic coverage for bounded MVS slot selection
  - Partial evidence-selected 68000 shift and address-register load work; task 2 remains incomplete
affects: [05-selected-mvs-boot, owned-cpu-subset, local-mvs-diagnostics]
actuals:
  tokens: 5592
  tasks: 1
  commits: 2
  plan_head_before: 88bb8c9ba5a434a260d8ae2fa23c0c0a29e7aaa1
  plan_head_after: 04fcc34cf219904318d9d9e86adb3d65c065c50a
tech-stack:
  added: []
  patterns:
    - Guest-driven slot-select register testing with fail-closed unsupported values
    - Evidence-selected CPU slices keep adjacent unsupported forms explicit
key-files:
  created: []
  modified:
    - src/instance.c
    - tests/mvs/test_mvs.c
    - experiments/owned_cpu/cpu.c
    - tests/owned_cpu/test_semantics.c
key-decisions:
  - "Treat MVS slot-select writes 0 through 5 according to the pinned board handler; with one loaded slot, empty slots preserve the active mapping."
  - "Use original synthetic regressions for CPU behavior and retain unsupported neighbors; do not infer hardware truth from emulator output."
requirements-completed: []
coverage:
  - id: D1
    description: "Synthetic guest slot selection accepts bounded selectors and leaves out-of-range writes fail-closed."
    verification:
      - kind: integration
        ref: "ctest --preset owned-debug -R '^(owned_cpu_semantics|owned_cpu_faults|mvs_board_behavior|mvs_boot_checkpoint)$' --output-on-failure --no-tests=error"
        status: pass
    human_judgment: false
  - id: D2
    description: "Private guest continuation crossed the initial board event and the first added CPU form; subsequent boot blockers remain."
    verification:
      - kind: e2e
        ref: "python3 tools/mvs/qualify_local_boot.py"
        status: fail
    human_judgment: true
    rationale: "The bounded local run still returns a later unsupported guest event; no boot or attract acceptance was established."
metrics:
  duration: 19m
  completed: 2026-10-19
  status: halted
---

# Phase 05 Plan 02: Selected MVS Boot Summary

**The synthetic MVS slot-select write now preserves the one-slot mapping, and the bounded guest advances to later unsupported CPU instructions; plan 05-02 remains halted.**

## Performance

- **Duration:** 19m
- **Started:** 2026-10-19T00:25:59Z
- **Stopped:** 2026-10-19T00:45:12Z
- **Tasks:** 1/2 complete
- **Files modified:** 4
- **Plan commits measured at summary time:** 2 (`88bb8c9` through `04fcc34`)

## Accomplishments

- Task 1 added a synthetic guest regression for MVS slot-select writes. Values in the six-slot range are accepted; selecting empty slots leaves the single loaded cartridge mapping unchanged, and an out-of-range selector remains a bus fault. The implementation cites the pinned MAME board handler as emulator-differential evidence.
- The post-fix local run executed beyond the original board event. A later bounded 68000 logical shift form was added with register, flag, cycle, and unsupported-neighbor checks. Its CPU suite passed before the next CPU case was added.
- A further address-register load form was reproduced from the next local event and has a RED regression, but its current synthetic address-error control is misconfigured. This work remains uncommitted and unreviewed.

## Task Commits

Task 1 completed atomically:

- `a4bb79b` — `test(05-02): add failing slot-select guest coverage`
- `04fcc34` — `fix(05-02): accept bounded MVS slot selection`

Task 2 has no commit because its integrated verification is incomplete. Its current changes are limited to `experiments/owned_cpu/cpu.c` and `tests/owned_cpu/test_semantics.c`.

## Automated Validation

- `cmake --build --preset owned-debug` — passed after the current CPU edits.
- `ctest --preset owned-debug -R '^(owned_cpu_semantics|owned_cpu_faults|mvs_board_behavior|mvs_boot_checkpoint)$' --output-on-failure --no-tests=error` — passed 4/4 after the slot-select repair and before the later task 2 CPU changes.
- `ctest --preset owned-debug -R '^owned_cpu_semantics$' --output-on-failure --no-tests=error` — passed 1/1 after the logical shift change; the later integrated run reports 177 Unity cases with one failure in the address-error assertion described below.
- `ctest --preset owned-debug -R '^(owned_cpu_faults|mvs_board_behavior|mvs_boot_checkpoint)$' --output-on-failure --no-tests=error` — passed 3/3 on the current source.
- `git diff --check -- src/instance.c tests/mvs/test_mvs.c experiments/owned_cpu/cpu.c tests/owned_cpu/test_semantics.c` — passed.
- `gsd-tools check tdd-red-evidence` accepted both task 2 RED records (`05-02-02-red.json` and `05-02-02-red-movea.json`) with `RED_EVIDENCE_OK`. They and run outputs remain under ignored local qualification output.

## Local Continuation Evidence

The maintained `python3 tools/mvs/qualify_local_boot.py` run after task 1 returned 1 after guest execution crossed the first main-CPU bus-write event and reached a later unsupported instruction. After the shift implementation, the same bounded runner again returned 1 after reaching another unsupported main-CPU instruction. The private report retains the exact tuple under ignored local output; no PC, opcode, address, or media identity is included here. Sound-handshake, BIOS handoff, attract, and rendered-title criteria remain unverified.

## TDD Evidence

- The logical word-right-shift regression first failed before implementation. `gsd-tools check tdd-red-evidence local/qualification/05-02-02-red.json --ws=first-playable-game --raw` returned `RED_EVIDENCE_OK`. The first implementation run failed because an older `lsl_neighbors_stay_unsupported` case still expected that encoding to reject; after removing the stale negative vector, `ctest --preset owned-debug -R '^owned_cpu_semantics$' --output-on-failure --no-tests=error` passed 1/1 (175 Unity cases).
- The next regression also failed before implementation, and `gsd-tools check tdd-red-evidence local/qualification/05-02-02-red-movea.json --ws=first-playable-game --raw` returned `RED_EVIDENCE_OK`. Its first build attempt did not reach tests because the test named a nonexistent status enum; that assertion was changed to the core's host-callback failure status. The first green attempt then failed state restoration because the fixture altered address-register state inconsistently; changing the stack-register value to even did not fix it, so the test now preserves the captured address registers.
- The latest build succeeds, but the current `ctest --preset owned-debug -R '^owned_cpu_semantics$' --output-on-failure --no-tests=error` still fails: 177 Unity cases ran, with one assertion at the synthetic address-error control. `set_vector` expects the vector table byte offset, and existing tests configure vector 3 with offset 12; the new test currently passes 3, so the observed target remains zero. No production behavior is claimed from this failing address-error assertion.
- Post-slot task 1 verification passed 4/4 (`owned_cpu_semantics`, `owned_cpu_faults`, `mvs_board_behavior`, `mvs_boot_checkpoint`). With current task 2 edits, `ctest --preset owned-debug -R '^(owned_cpu_faults|mvs_board_behavior|mvs_boot_checkpoint)$' --output-on-failure --no-tests=error` passed 3/3. The bounded local runner returned 1 after each of its two continuation runs; both recorded guest execution and a later unsupported instruction event.
- The vector-argument correction and subsequent test/runner reruns are deferred because execution reached its per-task auto-fix limit. The failing reports remain preserved under ignored local output.

## Causal Hypotheses and Falsifiers

- **Initial event:** the implementation omitted the MVS slot-select write at I/O control offset `0x10`. The pinned MAME source (`31e52312c59e4d60d70235118bcbccd220f5232e`, `src/mame/snk/neogeo.cpp`, `mvs_state::io_control_w`) sets a slot index only when that slot exists. With this one-cartridge profile, selecting an empty slot must not replace the current mapping. Synthetic writes to valid selectors with an unchanged program window and an invalid selector that still faults test that hypothesis.
- **Subsequent CPU events:** the later event classes select narrow 68000 decoder additions rather than a guessed board response. CPU claims use the Motorola M68000 Family Programmer's Reference Manual operation descriptions already cited by the owned CPU oracle and the Motorola/NXP M68000 User's Manual, Ninth Edition. Its official [PDF](https://www.nxp.com/docs/en/reference-manual/MC68000UM.pdf) gives register byte/word shift timing in Table 8-7 (printed p. 8-6) and long MOVE timing in Table 8-3 (printed p. 8-3). These are CPU reference claims, not evidence of selected-title compatibility.
- No sound or board-handshake hypothesis was tested after the second CPU event. The next private run after a passing address-register regression is the falsifier for whether the CPU blocker was crossed; later sound behavior still needs guest-generated tests and source-qualified wrong-order controls.

## Issues and Deferred Work

- Task 2 is incomplete. The address-register implementation and tests are uncommitted, its integrated CPU suite is failing at the incorrectly indexed synthetic vector control, and no independent review has been performed.
- The planned board/sound audit, guest-generated handshake controls, `docs/mvs-media.md` update, and `tests/owned_cpu/ORACLE.md` update remain undone. No sound shortcut or synthesized acknowledgement was added.
- `GAME-02` remains pending. This plan establishes no full-title, BIOS-handoff, attract, frontend, or rendered-title acceptance. `MEDIA-02` was already completed by plan 05-01 and is not re-marked here.
- Execution stopped at the installed per-task auto-fix limit. Preserve the failing test and local reports, correct the vector-offset argument in the next authorized execution turn, then continue the plan's source review and private continuation checks.

## Threat Coverage

The slot selector stays bounded to the pinned six-entry range, and invalid values continue to fail closed. CPU regressions cover selected register results, flags, timing, ordered reads, address errors, and unsupported neighbors. No new trust boundary, endpoint, file access, or dependency was added. Task 2's integrated review and full threat mitigation verification remain open.

## Self-Check: PASSED

- `05-02-SUMMARY.md` exists at the active workstream phase path.
- Task commits `a4bb79b` and `04fcc34` are ancestors of the current HEAD.
