---
phase: 11-generic-mvs-media-admission-and-verified-manifests
reviewed: 2026-12-14T17:58:26Z
depth: standard
files_reviewed: 1
files_reviewed_list:
  - tests/mvs/test_mvs.c
findings:
  critical: 0
  warning: 0
  info: 0
  total: 0
  necessity: 0
status: clean
---

# Phase 11: Code Review Report

**Reviewed:** 2026-12-14T17:58:26Z
**Depth:** standard
**Files Reviewed:** 1
**Status:** clean

## Summary

Final re-review of `check_generic_capacity_rejection` (`tests/mvs/test_mvs.c:560-726`) after `2283a962`, with the documentation supersession in `c40ba5a5`. All five prior info findings (IN-01..IN-05) are correctly and completely resolved, and no new defect was introduced. Each fix was verified against the current source rather than taken from the fix report.

- **IN-01 resolved.** The fixture region sizes are named (`valid_program/samples/sprites`, `replacement_program/samples/sprites`) and `valid_bytes` is derived from their maximum (`tests/mvs/test_mvs.c:565-577`). The comment now correctly says the shared buffer must cover the largest single region in this fixture, not the largest valid role. `build_size_test_manifest` copies each region from the same `dummy`/`valid` base (`tests/mvs/test_mvs.c:544-557`; `src/instance.c:2987-3005`), so max-not-sum is the right bound. The derived maximum (0x300000) covers the largest positive-control region (sprites 0x300000) with no over-read.
- **IN-02 resolved.** A valid replacement with different program/sample sizes is loaded on the already-loaded instance and asserted `GN_STATUS_OK` plus generic profile/configuration (`tests/mvs/test_mvs.c:708-720`). It runs last, after every preservation assertion, so it cannot mask a preservation failure. `gn_load_mvs_regions` builds and commits a fresh candidate (`src/instance.c:3069-3081`), so the control genuinely exercises the loaded-machine replacement path rather than a first-load shortcut.
- **IN-03 resolved.** The initial load now queries `gn_state_compatibility_v1` and asserts `profile_id == GN_MVS_PROFILE_GENERIC` and `configuration_id == 2u` (`tests/mvs/test_mvs.c:590-597`). `gn_mvs_state_configuration` returns `GN_STATE_MVS_CONFIGURATION_V1` (2) for generic (`src/instance.c:60-66`, `4606-4611`), so the constant is correct.
- **IN-04 resolved.** Save RAM is unlocked by the address-selected latch write at `0x3a001d` (word_offset 14, `word_offset & 7 == 6`), a non-zero byte is stored at `0xd00000`, read back, and only then snapshotted (`tests/mvs/test_mvs.c:617-643`). The write path confirms the unlock is address-driven and value-independent (`src/instance.c:1691-1694`, `1771-1794`) and the save-RAM store is gated on that flag (`src/instance.c:1809-1818`). The read path returns the stored payload byte (`src/mvs/mvs_bus.c:154-158`), so the `0x5a` read-back proves the byte actually landed. The snapshot is therefore non-vacuous: a zeroing or partial mutation is now observable, and pointer/size identity is asserted separately (`tests/mvs/test_mvs.c:698-706`).
- **IN-05 resolved.** The full 64 KiB work-RAM window is snapshotted as 32,768 big-endian words before the sweep and compared word-for-word afterward (`tests/mvs/test_mvs.c:624-633`, `682-688`). The snapshot is fully initialized (`gn_initialize_candidate` zeroes work RAM, `src/instance.c:2264`), the reader is bounds-checked and side-effect free (`src/instance.c:2709-2721`), and the last word at `0x10fffe` is in range for the 0x10000-byte window. The two endpoint sentinel reads remain as explicit checks.

No new bug was introduced. The snapshot/save-RAM allocations are freed on the normal path, `save_ram_before` is not dereferenced after the positive control frees the old image, and all post-sweep bus reads occur after the work-RAM comparison so the comparison is not polluted by read-side protocol tracing.

Verification run: `cmake --build --preset owned-debug-isolated --target mvs_test`, then `ctest --preset owned-debug-isolated -R '^(mvs_media_contract|mvs_lb2_profile_contract|mvs_generic_profile_contract)$' --output-on-failure --no-tests=error` — 3/3 passed (7.31 s wall). The test target compiles with `-UNDEBUG` (`CMakeLists.txt:996-1000`), so the assertions are active in every preset. No source files were modified.

The prior residual documentation note is also closed: `11-01-PLAN.md:75-76,108` now marks the removed `gn_mvs_audio_capacity_v1` assertion and the mistaken `0xd00000` work-RAM sentinel as superseded, and `11-01-SUMMARY.md:166-176` records all five hardening changes.

## Critical Issues

None.

## Warnings

None.

## Info

None.

---

_Reviewed: 2026-12-14T17:58:26Z_
_Reviewer: Claude (gsd-code-reviewer)_
_Depth: standard_
