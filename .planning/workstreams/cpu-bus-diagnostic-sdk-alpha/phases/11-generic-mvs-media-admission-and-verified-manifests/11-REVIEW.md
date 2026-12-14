---
phase: 11-generic-mvs-media-admission-and-verified-manifests
reviewed: 2026-12-14T17:31:03Z
depth: standard
files_reviewed: 1
files_reviewed_list:
  - tests/mvs/test_mvs.c
findings:
  critical: 0
  warning: 2
  info: 3
  total: 5
  necessity: 0
status: issues_found
---

# Phase 11: Code Review Report

**Reviewed:** 2026-12-14T17:31:03Z
**Depth:** standard
**Files Reviewed:** 1
**Status:** issues_found

## Summary

Reviewed the 38-line extension of `check_generic_capacity_rejection` (`tests/mvs/test_mvs.c:560-638`). The new block loads a valid generic v3 image, plants a work-RAM sentinel, runs the existing over-capacity/format rejection sweep, and asserts the sentinel and audio-capacity result afterward.

Correctness checks that pass:

- **Sentinel address is valid.** `0x100000` is the first byte of the 64 KiB work-RAM window (`src/mvs/mvs_bus.c:271-276`, `src/instance.c:2965-2967`), and `gn_write8`/`gn_read8` route it to `gn_mvs_bus_write8`/`gn_mvs_bus_read8` (`src/instance.c:1491-1495`, `1657+`). The initial readback at lines 585-587 confirms the write landed.
- **The valid manifest is admissible.** BIOS/fixed/audio-program/audio-BIOS/Y-zoom are exact; program `0x100000` is even and within `GN_MVS_PROGRAM_BYTES`; samples `0x100000` and sprites `0x300000` are within their generic maxima (`src/instance.c:79-109`). The loader copies at most `0x300000` bytes per region, exactly matching the `calloc` buffer.
- **Resource lifetime is balanced.** `valid` is allocated once (line 565), used only as the loader's copy source, and freed on the single exit path (line 636); the instance is destroyed after it. There is no early return or double free. The only leak path is an assertion abort, which terminates the process.
- **No regression to the MSX/LB2 exact-size assertions.** Lines 616-624 are unchanged; MSX program `0x400000` and LB2 samples `0xa00000` still violate their exact-size contracts independently of the loaded profile (`src/instance.c:2909-2936`). `ctest -R '^(mvs_media_contract|mvs_lb2_profile_contract|mvs_generic_profile_contract)$'` passes (3/3, ~11 s).

The defects below are test-quality issues: the preservation evidence is narrower than the "live machine" claim, and one of the two witnesses cannot fail.

## Critical Issues

None.

## Warnings

### WR-01: Audio-capacity preservation assertion is vacuous

**File:** `tests/mvs/test_mvs.c:588-590`, `tests/mvs/test_mvs.c:631-634`
**Issue:** `gn_mvs_audio_capacity_v1` returns the compile-time constant `GN_MVS_AUDIO_CAPACITY_FRAMES_V1` (812) for any loaded supported profile (`src/instance.c:6467-6477`, `include/glueyneo/glueyneo.h:406`). It never derives the value from the loaded samples/audio regions. Consequently `capacity_after == capacity_before` cannot detect any mutation or rebinding of the sound/media state; it only proves the image pointer is still non-NULL and the profile is still supported, which the sentinel read at lines 628-630 already establishes. The phase summary and coverage item D2 present this as evidence that "audio capacity survives," which overstates what the assertion proves.
**Fix:** Replace the capacity comparison with a witness that depends on the loaded image, or narrow the claim. For example, capture `gn_private_mvs_save_ram_view(instance, &save_ram_before, &save_ram_size_before)` before the sweep and assert the same pointer and size afterward (the pattern already used at `tests/mvs/test_mvs.c:7319-7356`), and/or read a sound-visible register/reply that would change if the sound subsystem were rebound to a new image.

### WR-02: Preservation witness covers one work-RAM byte, not the live machine state

**File:** `tests/mvs/test_mvs.c:578-587`, `tests/mvs/test_mvs.c:626-630`
**Issue:** The only positive witness is a single byte at `0x100000`. The sentinel does catch a full image replacement because `gn_initialize_candidate` zeroes work RAM on every candidate build (`src/instance.c:2264`), but it does not witness the rest of the live machine: CPU state, palette RAM, save-RAM ownership/receipt state, or sound state. A rejected-replacement regression that partially mutated or rebound any of those while leaving work RAM untouched would pass. The existing PCM lifecycle test uses `gn_private_mvs_save_ram_view` pointer identity plus save-ownership checks to prove the same image object and save state survive (`tests/mvs/test_mvs.c:7319-7356`); this test does not.
**Fix:** Before the rejection sweep, capture the save-RAM pointer and size from `gn_private_mvs_save_ram_view`; after the sweep, assert both are unchanged (same image object) in addition to the sentinel. Optionally plant sentinels at a second work-RAM offset to reduce the chance of a coincidental match.

## Info

### IN-01: `valid_bytes` is manually coupled to the sprites size; comment overstates the maximum

**File:** `tests/mvs/test_mvs.c:562-566`
**Issue:** `valid_bytes = 0x300000u` is silently coupled to the chosen sprites size `0x300000u` passed at line 574. The comment calls `0x300000` the "Largest valid role (sprites)", but the generic sprites maximum is `GN_MVS_SPRITES_BYTES` = `0x3000000` (`include/glueyneo/glueyneo.h:77`); `0x300000` is merely the largest size chosen for this fixture. If a future edit raises the chosen samples/program/sprites size without raising `valid_bytes`, the loader's copy reads past the `calloc` buffer.
**Fix:** Define the chosen sizes once (e.g., `valid_program`, `valid_samples`, `valid_sprites`) and derive `valid_bytes` as their maximum, or share a named constant between the buffer allocation and the manifest construction. Reword the comment to say "largest region in this fixture," not "largest valid role."

### IN-02: Rejection sweep has no positive replacement control

**File:** `tests/mvs/test_mvs.c:592-624`
**Issue:** The sweep now runs against an instance that already holds a generic machine. Today `gn_build_mvs_candidate` ignores the loaded image (`src/instance.c:3069-3081`), so the `GN_STATUS_INVALID_MEDIA` assertions are still specific to the size/format rules. But the test has no positive control: if the loader ever rejected every replacement while a machine is loaded (a plausible future regression), all seven assertions and the MSX/LB2 exact-size controls would still pass for the wrong reason.
**Fix:** After the sentinel/capacity post-check, reload the valid generic manifest (or a second valid generic manifest) and assert `GN_STATUS_OK`, proving replacements are still accepted and the rejections are capacity-driven. Alternatively, keep the MSX/LB2 exact-size controls on a fresh instance so they remain isolated from the loaded-machine path.

### IN-03: The valid load never asserts the resulting profile

**File:** `tests/mvs/test_mvs.c:571-576`
**Issue:** The test asserts only `gn_load_mvs_v3(...) == GN_STATUS_OK`; it never asserts that the loaded machine is actually the generic profile. The "loaded generic v3 image" premise is therefore implicit in the manifest argument rather than verified.
**Fix:** Query `gn_state_compatibility_v1` after the load and assert `profile_id == GN_MVS_PROFILE_GENERIC` (and the expected configuration id), as `check_lb2_zip_normalizes_and_loads` does at `tests/mvs/test_mvs.c:470-475`.

---

_Reviewed: 2026-12-14T17:31:03Z_
_Reviewer: Claude (gsd-code-reviewer)_
_Depth: standard_
