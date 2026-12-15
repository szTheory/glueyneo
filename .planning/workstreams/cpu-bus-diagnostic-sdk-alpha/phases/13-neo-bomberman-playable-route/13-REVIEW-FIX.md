---
phase: 13-neo-bomberman-playable-route
fixed_at: 2026-12-15T03:27:10Z
review_path: .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/13-neo-bomberman-playable-route/13-REVIEW.md
iteration: 1
findings_in_scope: 9
fixed: 9
skipped: 0
status: all_fixed
---

# Phase 13: Code Review Fix Report

**Fixed at:** 2026-12-15T03:27:10Z
**Source review:** `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/13-neo-bomberman-playable-route/13-REVIEW.md`
**Iteration:** 1

**Summary:**
- Findings in scope: 9
- Fixed: 9
- Skipped: 0

`workflow.use_worktrees` is `false` in `.planning/config.json`, so this run
edited and committed in the main checkout as the workflow specifies for that
opt-out. Pre-existing unrelated planning dirt was not staged. The actual
RetroArch receipt and replay under `build/phase13/` were not touched or
relabelled; the orchestrator re-runs the gated actual route.

## Fixed Issues

### CR-01: `ORI.L #imm,Dn` is timed at 14 clocks instead of the MC68000's 16

**Files modified:** `experiments/owned_cpu/cpu.c`, `experiments/owned_cpu/CMakeLists.txt`, `experiments/owned_cpu/SUBSET.md`, `tests/owned_cpu/ORACLE.md`, `tests/owned_cpu/test_semantics.c`
**Commit:** `dce8e881`
**Applied fix:** Charged 16 clocks in the preflight and `*cycles`, renamed the
regression to `ori_long_immediate_to_data_register_ors_all_destinations_in_16_cycles`,
updated its run budget/elapsed assertion, the `--test` dispatch string, the
registered CTest command, and the SUBSET/ORACLE rows. The comments now state
that the pinned Musashi 14-clock column is the 68010.

### CR-02: Stale root `CMakeLists.txt` digest makes `owned_cpu_inventory_check` fail

**Files modified:** `experiments/owned_cpu/cpu.h`, `experiments/owned_cpu/source-manifest.json`, `experiments/owned_cpu/state-inventory.json`
**Commit:** `60d48d9c`
**Applied fix:** Ran `refresh-state-inventory` and `refresh-manifest`. The root
`CMakeLists.txt` row now records `c04042ebb29a57d7258e066c9b2fceb794dffcf8203f7eb2fe23e91eb27a02b5`,
and the `cpu.h` core identity plus state-inventory source hashes match the
edited sources. `inventory.py check --build-dir build/owned-debug` passes.

### WR-01: `OR.W` fail-closed neighbor test uses `OR.B` opcodes

**Files modified:** `tests/owned_cpu/test_semantics.c`
**Commit:** `65f7fae3`
**Applied fix:** Changed the four mislabeled cases to `0x807a` (`OR.W d16(PC)`),
`0x807c` (`OR.W #imm`), and `0x807b` with full-format (`0x0100`) and scaled
(`0x0200`) extensions. The test now exercises the new branch and its
brief-format guard.

### WR-02: `_decimal_field` accepts Unicode digits that `int()` rejects

**Files modified:** `tools/mvs/qualify_local_neobomberman.py`, `tests/mvs/test_qualify_local_neobomberman.py`
**Commit:** `92a4407f`
**Applied fix:** Decimal fields now use `re.fullmatch(r"[0-9]{1,10}", value)`.
The fault-line byte-length check maps `UnicodeEncodeError` to
`NeoBombermanError("invalid first fault line")`. Added regressions for a
Unicode digit (`U+00B2`) and a lone surrogate.

### WR-03: Unexpected exception types can print absolute paths

**Files modified:** `tools/mvs/qualify_local_neobomberman.py`, `tests/mvs/test_qualify_local_neobomberman.py`
**Commit:** `80edb82b`
**Applied fix:** Added a final `except Exception` in `main` that prints only
`type(error).__name__`. Added a regression injecting `KeyError` and
`RuntimeError` with `/Users/...` messages and asserting no path or traceback
reaches stderr.

### IN-01: `"schema": true` is accepted as schema 1

**Files modified:** `tools/mvs/qualify_local_neobomberman.py`, `tests/mvs/test_qualify_local_neobomberman.py`
**Commit:** `faaafd18`
**Applied fix:** The manifest and schedule validators now require
`type(document.get("schema")) is int`. Added boolean-schema regressions for
both documents.

### IN-02: Accepted capture-frame counts cannot produce a passing receipt

**Files modified:** `tools/mvs/qualify_local_neobomberman.py`, `tests/mvs/test_qualify_local_neobomberman.py`
**Commit:** `17200432`
**Applied fix:** Tightened the manifest bound to `3 <= len(capture_frames) <= 6`
and added a two-frame rejection case.

### IN-03: New CPU paths lack fault-boundary regressions

**Files modified:** `tests/owned_cpu/test_semantics.c`, `experiments/owned_cpu/CMakeLists.txt`
**Commit:** `eeb8af6d`
**Applied fix:** Added and registered four tests:
`ori_long_immediate_counter_overflow_follows_both_extension_words`,
`ori_long_immediate_extension_fault_is_atomic`,
`or_word_pc_indexed_odd_source_takes_vector_three`, and
`or_word_pc_indexed_extension_fault_and_preflight_are_atomic`.

### IN-04: Driver suite assumes the source-tree `build/` directory exists

**Files modified:** `tests/mvs/test_qualify_local_neobomberman.py`
**Commit:** `1fb55928`
**Applied fix:** Added `_temporary_build_directory()`, which creates
`ROOT/build` with `mkdir(parents=True, exist_ok=True)`, and routed every test
temp directory through it (including the `mkdtemp` output root).

## Rights cascade

**Commit:** `7d3fc5e8`

Updated `docs/rights-inventory.md` digests, byte counts and source revisions
for `tests/owned_cpu/ORACLE.md` (last changed in `dce8e881`) and
`tests/mvs/test_qualify_local_neobomberman.py` (last changed in `1fb55928`).
`tests/fixture/rights-manifest.json` was not changed.

## Verification

Verification ran in the main checkout (no worktree was created).

- `ctest --test-dir build/owned-debug -R '^owned_cpu_'`: 51/51 passed,
  including `owned_cpu_inventory_check`.
- `python3 tests/mvs/test_qualify_local_neobomberman.py`: 61 tests passed.
- `python3 -I tools/owned_cpu/inventory.py check --build-dir build/owned-debug`: PASS.
- `python3 -c 'from tools import public_content; public_content.validate_repository_inventory()'`: passed (125 items).
- `verify_playable.fixture_source_identity_errors(Path("."), Path("."), "HEAD")`: `[]`.
- `verify_playable.rights_revision_errors(Path("."), Path("."), "HEAD")`: `[]`.
- Rebuilt the observation Release core
  (`build/local-frontend-observations-release/glueyneo_libretro.dylib`, SHA-256
  `4ece1128ac57e370871ebcfab0cca689db517c860db764500e0fdba5e8976f9c`) and the
  plain Release core (`build/owned-release/glueyneo_libretro.dylib`, SHA-256
  `c7d106c34f77d1ddaeaec20ea4a7f7ee916e13171070e4eb67cf2a6ab4d59dfe`).
- Native boot/start probe (`--input-script coin@1,start@600 --active-frames 3600`):
  `start_observed: true`, `active_frames_completed: 3600`,
  `first_unsupported_event: null`.
- Native full-schedule probe (same plus the frozen movement/bomb
  `--frame-inputs`): `start_observed: true`, `active_frames_completed: 3600`,
  `first_unsupported_event: null`.
- No RetroArch launch was performed.

---

_Fixed: 2026-12-15T03:27:10Z_
_Fixer: Claude (gsd-code-fixer)_
_Iteration: 1_
