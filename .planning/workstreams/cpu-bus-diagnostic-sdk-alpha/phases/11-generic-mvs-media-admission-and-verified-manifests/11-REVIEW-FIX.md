---
phase: 11-generic-mvs-media-admission-and-verified-manifests
fixed_at: 2026-12-14T17:52:54Z
review_path: /Users/jon/projects/glueyneo/.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/11-generic-mvs-media-admission-and-verified-manifests/11-REVIEW.md
iteration: 2
findings_in_scope: 5
fixed: 5
skipped: 0
status: all_fixed
---

# Phase 11: Code Review Fix Report

**Fixed at:** 2026-12-14T17:52:54Z
**Source review:** `/Users/jon/projects/glueyneo/.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/11-generic-mvs-media-admission-and-verified-manifests/11-REVIEW.md`
**Iteration:** 2

**Summary:**
- Findings in scope: 5 (IN-01 through IN-05; `fix_scope: all`)
- Fixed: 5
- Skipped: 0

All five info findings targeted the single test function `check_generic_capacity_rejection` in `tests/mvs/test_mvs.c` and were intertwined (IN-02's positive control reuses IN-01's named fixture sizes). They were applied and committed as one atomic test change. The plan/summary supersession note was committed separately.

## Fixed Issues

### IN-01: `valid_bytes` manually coupled to the sprites size; comment overstated the maximum

**Files modified:** `tests/mvs/test_mvs.c`
**Commit:** `2283a962`
**Applied fix:** Replaced the single `valid_bytes = 0x300000u` with named fixture sizes (`valid_program`, `valid_samples`, `valid_sprites`, `replacement_program`, `replacement_samples`, `replacement_sprites`) and derived `valid_bytes` as their maximum. The comment now says the buffer covers the largest region in this fixture, not the "largest valid role." A future size increase can no longer silently undersize the shared `calloc` source buffer.

### IN-02: Rejection sweep had no positive replacement control

**Files modified:** `tests/mvs/test_mvs.c`
**Commit:** `2283a962`
**Applied fix:** After the post-sweep preservation assertions, the test now loads a second, differently sized valid generic manifest (`replacement_program`/`replacement_samples`/`replacement_sprites`) on the same loaded instance, asserts `GN_STATUS_OK`, and re-asserts the generic profile/configuration. This runs last because it replaces the live image and its work RAM, so the preserved-image assertions above are not invalidated.

### IN-03: The valid load never asserted the resulting profile

**Files modified:** `tests/mvs/test_mvs.c`
**Commit:** `2283a962`
**Applied fix:** Immediately after the initial valid load, the test queries `gn_state_compatibility_v1` and asserts `profile_id == GN_MVS_PROFILE_GENERIC` and `configuration_id == 2u`, making the "loaded generic v3 image" premise explicit rather than implicit in the manifest argument.

### IN-04: Save-RAM snapshot was all-zero; comment understated the reachable unlock path

**Files modified:** `tests/mvs/test_mvs.c`
**Commit:** `2283a962`
**Applied fix:** The test now unlocks save RAM through the `0x3a001d` latch write (word_offset 14, MAME's save-RAM unlock gate), writes a non-zero byte at `0xd00000`, reads it back, and only then takes the save-RAM snapshot. The after-sweep assertion now also reads `0xd00000` and compares all 64 KiB, so the content check can detect a mutation rather than only a non-zero-write over a zero baseline. The comment describes the unlock path.

### IN-05: Work-RAM witness sampled two of 65,536 bytes

**Files modified:** `tests/mvs/test_mvs.c`
**Commit:** `2283a962`
**Applied fix:** The test snapshots the full 64 KiB work-RAM window (all 32,768 words via `gn_test_mvs_read_work_ram`) before the rejection sweep and compares every word afterward, instead of sampling only `0x100000` and `0x10ffff`. The endpoint reads remain as explicit sentinel checks.

## Documentation Supersession

**Files modified:** `11-01-PLAN.md`, `11-01-SUMMARY.md`
**Commit:** `c40ba5a5`
**Applied change:** Annotated the stale plan acceptance wording that still named the removed `gn_mvs_audio_capacity_v1` assertion and the `0xd00000` work-RAM sentinel, marking it superseded by the implemented test and the SUMMARY. The SUMMARY records the five hardening fixes, the new witnesses, and the verification command. This is documentation-only; it does not change production code, profile limits, state identity, or the private-media policy.

## Verification

- Tier 1: re-read the modified function and confirmed surrounding code intact.
- Tier 2: `cmake --build --preset owned-debug-isolated --target mvs_test` succeeded, then `ctest --preset owned-debug-isolated -R '^mvs_generic_profile_contract$' --output-on-failure --no-tests=error` passed (4.35 s).
- Broader regression: `ctest --preset owned-debug-isolated -R '^(mvs_media_contract|mvs_lb2_profile_contract|mvs_generic_profile_contract)$' --output-on-failure --no-tests=error` passed 3/3 (7.34 s).

Verification ran in the main checkout (`workflow.use_worktrees=false`), so the build artifacts under `build/owned-debug-isolated/` are reproducible from this tree.

No source files were left in a broken state, and no uncommitted changes from this session remain.

---

_Fixed: 2026-12-14T17:52:54Z_
_Fixer: Claude (gsd-code-fixer)_
_Iteration: 2_
