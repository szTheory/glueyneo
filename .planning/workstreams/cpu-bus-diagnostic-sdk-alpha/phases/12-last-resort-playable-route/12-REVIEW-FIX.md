---
phase: 12-last-resort-playable-route
fixed_at: 2026-12-14T22:18:13Z
review_path: .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/12-last-resort-playable-route/12-REVIEW.md
iteration: 2
findings_in_scope: 6
fixed: 6
skipped: 0
status: all_fixed
---

# Phase 12: Code Review Fix Report

**Fixed at:** 2026-12-14T22:18:13Z
**Source review:** `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/12-last-resort-playable-route/12-REVIEW.md`
**Iteration:** 2

**Summary:**
- Findings in scope: 6
- Fixed: 6
- Skipped: 0

## Fixed Issues

### CR-01: WR-04 left `experiments/owned_cpu/source-manifest.json` CMakeLists.txt digest stale

**Files modified:** `experiments/owned_cpu/source-manifest.json`
**Commit:** ba0091bf
**Applied fix:** Regenerated the owned CPU source manifest with `python3 tools/owned_cpu/inventory.py refresh-manifest`; the diff is exactly the `CMakeLists.txt` row, now `sha256: e46b6a1a…99e950` (94,101 bytes). `ctest --test-dir build/owned-debug -R '^owned_cpu_inventory'` passes 2/2 (`owned_cpu_inventory_check` included).

### CR-02: WR-04 left both nested CMakeLists.txt identities stale in `tests/fixture/rights-manifest.json`

**Files modified:** `tests/fixture/rights-manifest.json`, `docs/rights-inventory.md`
**Commits:** e0a6f704 (manifest rows), 91cebf19 (outer rights row)
**Applied fix:** Rebound both CMakeLists.txt identities (`mvs_save_fixture.assertion_sources[0]` and `frontend_continuation.source_files[2]`) to `sha256: e46b6a1a…99e950`, `bytes: 94101`, and `source_revision: 41064c73…bb6a24` — the WR-04 commit, verified as an ancestor of HEAD whose blob hashes to the recorded bytes. The manifest's own outer row in `docs/rights-inventory.md` was rebound in a follow-up commit to the new manifest digest (`f093a60e…ed764753`) and `source_revision: e0a6f704…440644`, the manifest-fix commit, exactly as the 08-16 workflow documents. `verify_playable.fixture_source_identity_errors(ROOT, ROOT, "HEAD")` returns `[]`.

### IN-01: `MANIFEST_ROOT` is now dead code

**Files modified:** `tools/mvs/qualify_local_lastresort.py`
**Commit:** b4cebf98
**Applied fix:** Removed the unreferenced `MANIFEST_ROOT` assignment. Confirmed no other reference in the repository.

### IN-02: `_verify_schedule` re-reads the schedule without re-checking its bound

**Files modified:** `tools/mvs/qualify_local_lastresort.py`, `tests/mvs/test_qualify_local_lastresort.py`
**Commit:** b12c4433
**Status:** fixed: requires human verification
**Applied fix:** `_verify_schedule` now `lstat`s the path and requires a regular, non-symlink, non-empty file no larger than `MAX_SCHEDULE_BYTES` before reading, mirroring `replay_route._read_regular`, so a swap between `load_manifest` validation and this read cannot bypass the 2 MiB bound. Added regressions that an oversized schedule and a symlinked schedule are rejected.

### IN-04: Horizon-boundary test is vacuous for `active_frames=900`

**Files modified:** `tests/mvs/test_qualify_local_lastresort.py`
**Commit:** 89620e12
**Applied fix:** The boundary test now asserts the exact expected event list for each of `{900, 940, 1150, 1190, 1400, 1440}` in addition to the `frame < active_frames` invariant. The `900` case meaningfully asserts that a movement window starting exactly at the horizon emits no event instead of passing a vacuous `all([])`.

### IN-03: Necessity — the 64-byte movement floor can never bind for enforced captures

**Files modified:** `tools/mvs/qualify_local_lastresort.py`
**Commit:** bf719a07
**Status:** fixed: requires human verification
**Applied fix:** Added a comment explaining that the enforced 320x224 capture makes the percentage floor (at least 1,766 bytes) dominate `MOVEMENT_MIN_DIFFERING_BYTES`, which only binds if `CAPTURE_WIDTH`/`CAPTURE_HEIGHT` shrink below the enforced size. The predicate is unchanged; no threshold was weakened.

## Follow-up rebind (not a REVIEW finding)

**File modified:** `docs/rights-inventory.md`
**Commit:** 47b45724
**Applied fix:** Fixing IN-02 and IN-04 changed `tests/mvs/test_qualify_local_lastresort.py`, which is itself a rights-inventory `test-tool` row. Rebound that row to the final test bytes (`sha256: 7feee6a9…099514`) and `source_revision: 89620e12…055a72` (the IN-04 commit, verified to hold those bytes and to be an ancestor of HEAD). Without this, `public_content.validate_repository_inventory()` failed with `rights-digest`.

## Skipped Issues

None.

## Verification

Verification ran in the main checkout (the active workstream config sets `workflow.use_worktrees: false`), so the results are reproducible from this tree.

- `python3 -c 'from tools import public_content; public_content.validate_repository_inventory()'` → `passed=True, items=124, inventory_sha256=73c0ba3f45a59106eec94bba74c57ed158d638149a4f57d917acbf0700fe200d`.
- `python3 -c 'from tools import verify_playable; verify_playable.fixture_source_identity_errors(Path("."), Path("."), "HEAD")'` → `[]`.
- `ctest --test-dir build/owned-debug -R '^owned_cpu_inventory' --output-on-failure` → 2/2 passed.
- `ctest --test-dir build/owned-debug-isolated -R 'mvs_replay_route|mvs_qualify_local_lastresort' --output-on-failure` → 2/2 passed.
- `python3 tests/mvs/test_qualify_local_lastresort.py` → 42 tests, OK.
- `python3 tests/mvs/test_replay_route.py` → 16 tests, OK.
- `python3 tests/libretro/test_retroarch_smoke.py` → 409 tests, OK (1 skipped).
- `python3 tests/libretro/test_frontend_replay.py` → 19 tests, OK.

No pre-existing unrelated planning dirt was staged; each commit lists only the files above. No private media, captures, or absolute paths were added to committed files.

---

_Fixed: 2026-12-14T22:18:13Z_
_Fixer: Claude (gsd-code-fixer)_
_Iteration: 2_
