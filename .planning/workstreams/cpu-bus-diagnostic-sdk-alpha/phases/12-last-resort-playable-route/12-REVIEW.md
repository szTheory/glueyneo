---
phase: 12-last-resort-playable-route
reviewed: 2026-12-14T22:26:18Z
depth: standard
files_reviewed: 17
files_reviewed_list:
  - CMakeLists.txt
  - docs/rights-inventory.md
  - experiments/owned_cpu/CMakeLists.txt
  - experiments/owned_cpu/SUBSET.md
  - experiments/owned_cpu/cpu.c
  - experiments/owned_cpu/cpu.h
  - experiments/owned_cpu/source-manifest.json
  - experiments/owned_cpu/state-inventory.json
  - tests/fixture/rights-manifest.json
  - tests/libretro/retroarch_smoke.py
  - tests/libretro/test_retroarch_smoke.py
  - tests/mvs/test_qualify_local_lastresort.py
  - tests/mvs/test_replay_route.py
  - tests/owned_cpu/ORACLE.md
  - tests/owned_cpu/test_semantics.c
  - tools/mvs/qualify_local_lastresort.py
  - tools/mvs/replay_route.py
findings:
  critical: 0
  warning: 0
  info: 0
  total: 0
  necessity: 0
status: clean
---

# Phase 12: Code Review Report (iteration 3)

**Reviewed:** 2026-12-14T22:26:18Z
**Depth:** standard
**Files Reviewed:** 17
**Status:** clean

## Summary

Final iteration-3 re-review after the iteration-2 fixes in commits `ba0091bf..47b45724`. I verified the CR-01/CR-02 rebinds and the four IN fixes against the actual committed bytes and re-ran the gates rather than trusting the fix report. All checks pass; no actionable finding remains.

## Narrative Findings (AI reviewer)

No bugs, security defects, or quality regressions found in this iteration.

### Verified fixes

- **CR-01 (owned CPU manifest):** `experiments/owned_cpu/source-manifest.json` now records `CMakeLists.txt` as `sha256: e46b6a1a…99e950`, matching the checked-head blob (`e46b6a1a…99e950`, 94,101 bytes). `python3 tools/owned_cpu/inventory.py check --build-dir build/owned-debug` and `--build-dir build/owned-debug-isolated` both print `PASS: 32 owned fields; 10 compiled source files; runtime mutable globals=0; callback owner mutation=0`.
- **CR-02 (fixture rights manifest):** both nested `CMakeLists.txt` identities (`mvs_save_fixture.assertion_sources[0]` and `frontend_continuation.source_files[2]`) record `sha256: e46b6a1a…99e950`, `bytes: 94101`, `source_revision: 41064c73…bb6a24`. `41064c73` resolves, is an ancestor of HEAD, and its `CMakeLists.txt` blob hashes to `e46b6a1a…99e950`. `verify_playable.fixture_source_identity_errors(ROOT, ROOT, "HEAD")` returns `[]`, and the `test_copied_documentation_includes_nested_manifest_sources` verifier test passes.
- **Outer rights row:** `docs/rights-inventory.md:122` records the current manifest digest `f093a60e…ed764753` at `source_revision: e0a6f704…440644`; that commit is an ancestor of HEAD and its manifest blob hashes to the recorded digest.
- **`tests/mvs/test_qualify_local_lastresort.py` row:** records `sha256: 7feee6a9…099514` at `source_revision: 89620e12…055a72`; the cited blob hashes to the current bytes and is an ancestor of HEAD.
- **IN-01:** `MANIFEST_ROOT` is gone from `tools/mvs/qualify_local_lastresort.py`; no repository reference remains.
- **IN-02:** `_verify_schedule` now `lstat`s, requires a regular non-symlink non-empty file within `MAX_SCHEDULE_BYTES`, then reads, mirroring `replay_route._read_regular`. Oversized and symlinked schedule regressions pass.
- **IN-03:** the movement-floor rationale is documented at `tools/mvs/qualify_local_lastresort.py:396-398`; the predicate is unchanged.
- **IN-04:** `test_route_events_never_target_the_horizon` now asserts the exact event list for each of `{900, 940, 1150, 1190, 1400, 1440}`; the `900` case meaningfully asserts an empty list.

### Gate results (independently reproduced)

- `public_content.validate_repository_inventory()` → `passed=True, items=124`; a direct SHA-256 comparison of all 124 inventory rows against the working tree reports zero mismatches.
- `verify_playable.fixture_source_identity_errors(ROOT, ROOT, "HEAD")` → `[]`.
- `python3 tests/mvs/test_qualify_local_lastresort.py` → 42 tests OK.
- `python3 tests/mvs/test_replay_route.py` → 16 tests OK.
- `ctest --test-dir build/owned-debug-isolated -R "mvs_replay_route|mvs_qualify_local_lastresort"` → 2/2 passed.
- Full iteration-2 change set is exactly the five expected files; the working tree is clean for every in-scope path.

### Checked and not actionable

- `tools/cpu/source-manifest.json` still records an older `CMakeLists.txt` digest. It is the historical Musashi-candidate provenance record, is not a rights-inventory row, and is not wired into any CTest or CI lane; it is intentionally historical, not a live regression.
- `_verify_schedule`'s `lstat`-then-`read_bytes` leaves the same inherent TOCTOU window as the established `replay_route._read_regular` pattern it mirrors; the requested read-time bound is present and this matches the project's accepted pattern.

---

_Reviewed: 2026-12-14T22:26:18Z_
_Reviewer: Claude (gsd-code-reviewer)_
_Depth: standard_
