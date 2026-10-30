---
phase: 04-native-playable-continuation
reviewed: 2026-10-26T00:00:00Z
depth: standard
files_reviewed: 49
files_reviewed_list:
  - .github/workflows/ci.yml
  - CMakeLists.txt
  - CMakePresets.json
  - docs/native-state.md
  - docs/rights-inventory.md
  - docs/state-inventory.md
  - docs/state-ym-inventory.md
  - docs/state-z80-inventory.md
  - docs/testing.md
  - experiments/owned_cpu/cpu.c
  - experiments/owned_cpu/cpu.h
  - experiments/owned_cpu/source-manifest.json
  - experiments/owned_cpu/state-inventory.json
  - include/glueyneo/glueyneo.h
  - src/chips/ym2610_candidate.cpp
  - src/chips/ym2610_candidate.h
  - src/chips/z80_candidate.c
  - src/chips/z80_candidate.h
  - src/instance.c
  - src/mvs/mvs_bus.c
  - src/sdk_private.h
  - tests/chips/check_ym2610.py
  - tests/chips/check_z80_source.py
  - tests/chips/test_z80.c
  - tests/cmake/test_state_test_metadata.py
  - tests/consumers/check_package.py
  - tests/consumers/test_exports.py
  - tests/fuzz/minimize.py
  - tests/fuzz/state_mutation.c
  - tests/fuzz/state_oom.c
  - tests/fuzz/state_regressions.json
  - tests/fuzz/verify_state_controls.py
  - tests/sdk/state_process.c
  - tests/sdk/test_sdk.c
  - tests/sdk/test_state.c
  - tests/sdk/test_state_exchange.py
  - third_party/chips/NOTICE.md
  - third_party/ymfm/NOTICE.md
  - third_party/ymfm/src/ymfm.h
  - third_party/ymfm/src/ymfm_adpcm.cpp
  - third_party/ymfm/src/ymfm_adpcm.h
  - third_party/ymfm/src/ymfm_fm.h
  - third_party/ymfm/src/ymfm_fm.ipp
  - third_party/ymfm/src/ymfm_opn.cpp
  - third_party/ymfm/src/ymfm_opn.h
  - third_party/ymfm/src/ymfm_ssg.cpp
  - tools/mvs/qualify_local_state.py
  - tools/public_content.py
  - tools/verify_sdk.py
findings:
  critical: 0
  warning: 3
  info: 3
  total: 6
status: issues_found
---

# Phase 04: Code Review Report

**Reviewed:** 2026-10-26
**Depth:** standard
**Files Reviewed:** 49

## Summary

Runtime code (state capture/restore in `src/instance.c`, the Z80 and YM2610 candidate codecs, the ymfm checked save/restore patches, `mvs_bus.c` rebind, and the public header) was read in full against the diff. I found no memory-safety defect, integer overflow or failure-path leak in the capture/restore paths.

Checked and found sound:
- Section-size arithmetic is overflow-checked.
- Every parse and staging step completes before the first live mutation.
- The failure paths free `staged_z80`, `staged_ym` and `replacement_z80`.
- Both 64-bit PCM filter accumulators stay inside `int64_t` even with forged histories (80 taps, Q30 coefficients).
- `pcm_output_phase < 125` cannot index the coefficient table out of bounds, because the phase is always re-wrapped to 0..11 before the filter reads it.
- The hard-coded protocol offset `bytes + 135u` matches the board layout (89 fixed bytes + 46 calendar bytes).

No critical issues. The remaining defects are all validation-completeness gaps for forged state, plus test-hook and diagnostics inconsistencies. Test and tool code was only skimmed.

## Warnings

### WR-01: YM2610 held FM output is restored with no range check

**File:** `src/chips/ym2610_candidate.cpp:608` (`chip.save_restore_held_output`), `third_party/ymfm/src/ymfm_opn.h:672-676`
**Issue:** `save_restore_held_output()` restores `m_last_fm.data[]` (int32, two channels) with no `state.require(...)`. Live values are always passed through `clamp16()` in `clock_fm_and_adpcm()` (ymfm_opn.cpp:2208), so they lie in [-32768, 32767]. The SSG held output was bounded in commit 7bff1e76. The FM held value was not, and is copied unchanged into `output->data[0..1]` by `ym2610::generate` (ymfm_opn.cpp:2139).

A forged state can therefore inject values up to INT32_MIN/MAX into the audio path. `gn_mvs_pcm_push` computes in int64 and then narrows to int32 (`mixed_left`), so this is not UB there. The result is a non-physical PCM history that the 80-tap filter then saturates. It violates the "unreachable states are rejected" contract that the other ymfm `require()` additions enforce.

The restored `pcm_history` and `pcm_right_history` values in `gn_state_decode_mvs_sound` (`src/instance.c:3511-3518`) have the same gap. They are accepted as arbitrary int32, though live values are bounded by roughly +/-32767*2.

**Fix:** In `save_restore_held_output`, add after the save/restore:
```cpp
for (int i = 0; i < 2; i++)
    state.require(m_last_fm.data[i] >= -32768 && m_last_fm.data[i] <= 32767);
```
In `gn_state_decode_mvs_sound`, reject any `pcm_history` or `pcm_right_history` element with `|x| > 65534`.

### WR-02: Cross-section consistency of the YM IRQ line and timers is not validated on restore

**File:** `src/instance.c:3522-3526` and `4115-4131`; `src/chips/ym2610_candidate.cpp:571-585`
**Issue:** `sound.ym_irq` is restored from the sound section and the YM chip's internal `m_irq_state` from the YM section, each validated only in isolation. ymfm invokes the IRQ callback only when the chip's IRQ state changes. A forged envelope with `ym_irq == 1` and a YM section whose `m_irq_state == 0` is accepted. The Z80 INT line (`z80_candidate_tick(..., sound->ym_irq != 0, ...)`, `mvs_bus.c:942`) then stays asserted until the next real 0->1->0 transition, which may never come.

The same holds for the candidate-level `timer_active_[]` and `timer_due_[]` (restored in `restore_clock`) versus the chip's `m_timer_running[]`. The only relation checked is `timer_due > now`. A mismatch yields a timer that never fires or never re-arms.

This is not memory-unsafe, but it lets a "validated" restore install an unreachable, permanently wedged sound subsystem. That contradicts the doc's claim of "invalid nested chip relations fail closed" (`docs/native-state.md`, MVS capture/restore paragraph).

**Fix:** After `ym2610_candidate_state_stage` succeeds, expose the chip's IRQ state and per-timer running flags through a small accessor and require `sound_state.ym_irq == chip_irq` and `timer_active[i] == m_timer_running[i]`. Reject with `GN_STATE_REASON_CPU_STATE` otherwise. Also add a regression mutation to `tests/fuzz/state_mutation.c`.

### WR-03: Test-hook guard macro mismatch silently disables the YM validation-bypass hook

**File:** `src/chips/ym2610_candidate.cpp:922` versus `:21-22` and `:1000`
**Issue:** `bypass_next_state_validation` is declared and set under `GLUEYNEO_YM2610_TEST_HOOKS || GLUEYNEO_SDK_TEST_HOOKS` (lines 21-22 and 1000). It is consumed in `ym2610_candidate_state_stage` under `YM2610_CANDIDATE_TEST_HOOKS || GLUEYNEO_SDK_TEST_HOOKS`. `YM2610_CANDIDATE_TEST_HOOKS` is defined nowhere in the repository. In a build with only `GLUEYNEO_YM2610_TEST_HOOKS` (`ym2610_admission_test`, CMakeLists.txt:527), calling `ym2610_candidate_test_bypass_next_state_validation()` is a silent no-op, so any test relying on the bypass passes or fails for the wrong reason.

The flag is also a `thread_local` that is not cleared when `allocation_point()` throws before it is consumed, so the next unrelated stage call on that thread can skip validation.

**Fix:** Use the same macro condition in both places. Reset the flag at function entry:
```cpp
#if defined(GLUEYNEO_YM2610_TEST_HOOKS) || defined(GLUEYNEO_SDK_TEST_HOOKS)
    const bool bypass = std::exchange(bypass_next_state_validation, false);
    ...
    if (bypass) { *staged = candidate; return YM2610_CANDIDATE_OK; }
#endif
```

## Info

### IN-01: Restore reports out-of-domain board/sound fields as `RESERVED`

**File:** `src/instance.c:3969-3981` and `4236-4238`
**Issue:** `gn_state_decode_board` and `gn_state_decode_mvs_sound` fail for many causes: out-of-range `program_bank`, calendar BCD, protocol event kind, `pcm_output_phase`, and so on. All are reported as `GN_STATE_REASON_RESERVED`, which `docs/native-state.md` defines as "nonzero reserved field". `field` is always 0 and `offset` points at the section start, so callers get no usable diagnostic. In the diagnostic-profile path, `bad_field` is set only for the reserved bytes, so a CPU domain failure is reported separately as `CPU_STATE`. The MVS CPU path always uses `CPU_STATE`, which makes the behavior inconsistent between profiles.
**Fix:** Add a dedicated reason such as `GN_STATE_REASON_RANGE` (appending to the enum keeps ABI v1 stable) or document that `RESERVED` is a catch-all. Return the failing field index from the decoders.

### IN-02: Capture failure reason codes mislabel allocation and encode failures

**File:** `src/instance.c:3836-3850`
**Issue:** A `gn_allocate` failure for the staging buffer and any `gn_state_encode_mvs_image` failure (YM, Z80 or capacity mismatch) are all reported as `GN_STATE_REASON_CPU_STATE` with section `MVS_SOUND`. The doc table defines `CPU_STATE` as "CPU capture or semantic CPU relation is invalid". The status is correct (`OUT_OF_MEMORY`, `CPU_FAILURE`, `INVALID_STATE`), but the detail record misleads diagnostics.
**Fix:** Use `GN_STATE_REASON_INVALID_STATE` for OOM and internal-mismatch cases, or add a resource/internal reason.

### IN-03: `z80_candidate_state_apply` silently no-ops on precondition failure

**File:** `src/chips/z80_candidate.c:541-553`
**Issue:** The function returns `void` and returns without effect if `rebind_target != destination`, `bus_failed` is set or `bus == NULL`. The only caller (`src/instance.c:4047`) relies on the preceding `z80_candidate_state_rebind` having succeeded. If a future caller skips that step, restore would install a freshly reset Z80 and report success.
**Fix:** Return `z80_candidate_status` and have `gn_state_restore_mvs` check it, or assert the precondition.

---

_Reviewed: 2026-10-26_
_Reviewer: Claude (gsd-code-reviewer)_
_Depth: standard_
