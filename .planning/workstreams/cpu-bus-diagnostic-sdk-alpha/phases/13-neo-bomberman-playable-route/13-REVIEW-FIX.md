---
phase: 13-neo-bomberman-playable-route
fixed_at: 2026-12-15T03:49:05Z
review_path: .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/13-neo-bomberman-playable-route/13-REVIEW.md
iteration: 2
findings_in_scope: 2
fixed: 2
skipped: 0
status: all_fixed
---

# Phase 13: Code Review Fix Report

**Fixed at:** 2026-12-15T03:49:05Z
**Source review:** `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/13-neo-bomberman-playable-route/13-REVIEW.md`
**Iteration:** 2

**Summary:**
- Findings in scope: 2
- Fixed: 2
- Skipped: 0

`workflow.use_worktrees` is `false` in `.planning/config.json`, so this run
edited and committed in the main checkout. Pre-existing unrelated planning dirt
was not staged. The actual RetroArch receipt and replay under `build/phase13/`
were not modified or relabelled, and no RetroArch launch was performed.

## Fixed Issues

### IN-01: Oracle/spec rows omit the four new ORI.L and OR.W boundary regressions

**Files modified:** `tests/owned_cpu/ORACLE.md`, `experiments/owned_cpu/SUBSET.md`, `docs/rights-inventory.md`, `experiments/owned_cpu/source-manifest.json`, `experiments/owned_cpu/state-inventory.json`, `experiments/owned_cpu/cpu.h`
**Commits:** `1aa495be` (rows), `a47c6af3` (rights/manifest rebind)
**Applied fix:** The `ORI.L #imm,Dn` and `OR.W (d8,PC,Xn),Dn` rows in both
`ORACLE.md` and `SUBSET.md` now cite
`ori_long_immediate_counter_overflow_follows_both_extension_words`,
`ori_long_immediate_extension_fault_is_atomic`,
`or_word_pc_indexed_odd_source_takes_vector_three` and
`or_word_pc_indexed_extension_fault_and_preflight_are_atomic`, in the same
style as the sibling `ANDI.L`/`SUBI.L` rows. The rights-inventory row for
`tests/owned_cpu/ORACLE.md` was rebound to its new digest
`e45af92d…f1b1ee`, 274638 bytes and source revision
`1aa495bedf146006e057a9888758d3d54f229d81`. The owned_cpu state inventory
and source manifest were refreshed; `cpu.h` carries the new `cpu.c` core
identity.

### IN-02: OR.W odd-address preflight overflow leaves stale fault context

**Files modified:** `experiments/owned_cpu/cpu.c`, `tests/owned_cpu/test_semantics.c`
**Commit:** `604db866`
**Applied fix:** On the `OR.W (d8,PC,Xn),Dn` odd effective-address path,
`cpu->fault_pc` and `cpu->instruction_register` are now assigned before the
address-exception `preflight_event`, matching the generic memory-source
branches. A `COUNTER_OVERFLOW` from that preflight now reports the faulting PC
and opcode instead of stale or zero context. The
`or_word_pc_indexed_extension_fault_and_preflight_are_atomic` regression gained
an odd-source case with `total_cycles = UINT64_MAX - 49`; it asserts
`fault_pc = 0x0100`, `instruction_register = 0x807b`, no operand read, and
untouched Dn/SR/PC. The case was confirmed red on the pre-fix source
(`Expected 0x00000100 Was 0x00000000`) and green after the fix.
**Status:** fixed (regression-verified). The change is diagnostic-only — guest
state is untouched on the overflow path — so the fault-context semantics are
pinned by the new regression rather than by a hardware claim.

## Verification

Verification ran in the main checkout (no worktree was created).

- Rebuilt `build/owned-debug`, `build/owned-debug-isolated`,
  `build/local-frontend-observations-release` and `build/owned-release` from
  the edited sources.
- `ctest --test-dir build/owned-debug -R '^owned_cpu_'`: 51/51 passed,
  including `owned_cpu_inventory_check`.
- `python3 tests/mvs/test_qualify_local_neobomberman.py`: 61 tests passed.
- `python3 -I tools/owned_cpu/inventory.py check --build-dir build/owned-debug`:
  PASS (32 owned fields, 10 compiled sources).
- `public_content.validate_repository_inventory()`: passed.
- `verify_playable.fixture_source_identity_errors(Path("."), Path("."), "HEAD")`:
  `[]`.
- `verify_playable.rights_revision_errors(Path("."), Path("."), "HEAD")`: `[]`.
- Deterministic 1801-mask replay on the rebuilt observation core
  (`build/local-frontend-observations-release/glueyneo_libretro.dylib`,
  SHA-256 `5f7e0d840bce0dacfaee207202c6b0a714dc28ba9e60b10938b5191d36a9c579`)
  over `build/phase11/neobombe.gnmv` and
  `build/phase13/neobombe-schedule.json`, written to
  `build/phase13/neobombe-replay-fixed-core.json`:
  `stop_reason = schedule-end`, `frames_requested`/`frames_executed` 1801,
  `fault_line = null`, `final_state_sha256 =
  65c6929c20d8a826a72e11fcbadcbb14b448127cb18df7c7976da5f30a0eb8d1`.
  The receipt's `core_sha256`, `content_sha256`
  (`a5eaba3d81fbef5a3a8f5459aa38ec7fd42e976d9064227edec5b9c339df9999`) and
  `schedule_sha256`
  (`8c0a6b267a2b3f16e49915226b636c4055b6f4d24aa1e7b8b53a387878caff29`)
  match the rebuilt core and frozen inputs.
- Plain Release core `build/owned-release/glueyneo_libretro.dylib` SHA-256:
  `cebebb02eb3cf024d509aa861ddf972ce8b6214a6dbf5d0b7d013a993cd3bfb0`.
- No RetroArch launch was performed; the existing actual receipt/replay were
  not touched.

---

_Fixed: 2026-12-15T03:49:05Z_
_Fixer: Claude (gsd-code-fixer)_
_Iteration: 2_
