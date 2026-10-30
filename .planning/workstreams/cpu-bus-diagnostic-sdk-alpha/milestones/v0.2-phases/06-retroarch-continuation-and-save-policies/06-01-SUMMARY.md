---
phase: 06-retroarch-continuation-and-save-policies
plan: "01"
subsystem: libretro
tags: [C17, libretro, GNST, MVS, CTest]
requires:
  - phase: 04-native-playable-continuation
    provides: Native GNST capacity, capture, restore, and continuation witnesses
  - phase: 05-durable-mvs-backup-ram
    provides: Image-owned MVS SRAM storage and lifecycle semantics
provides:
  - Loaded MVS libretro serialization delegates to the native GNST codec
  - A private loaded-MVS SRAM view exposes the retained image allocation
  - Registered MVS state and SRAM callback contracts with original save guest evidence
affects: [Phase 06-02 adapter boundaries, actual RetroArch continuation and SRAM verification]
actuals:
  tokens: 12582
  tasks: 2
  commits: 4
plan_head_before: 6050a8891458126295e2608fb883e5cc5763bc78
plan_head_after: ee014ed2298fe2117e276b5223277b278e369228
tech-stack:
  added: []
  patterns:
    - Cache content-bound native state capacity at successful MVS admission and clear it at unload
    - Keep writable frontend SRAM access behind a private typed view of image-owned storage
key-files:
  created:
    - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/06-retroarch-continuation-and-save-policies/06-01-SUMMARY.md
  modified:
    - src/libretro/libretro_core.c
    - src/instance.c
    - src/sdk_private.h
    - tests/libretro/callback_harness.c
    - CMakeLists.txt
key-decisions:
  - Keep FRONT-01 and FRONT-02 pending until the pinned actual RetroArch continuation and retention behavior is exercised; this plan proves the adapter seam only.
patterns-established:
  - Adapter state captures may use larger frontend buffers but write only the native logical payload; restore requires its exact logical length.
  - SAVE_RAM reports the native image allocation directly and does not claim frontend disk durability.
requirements-completed: [] # FRONT-01/02 remain phase-level requirements; this plan is adapter evidence only.
coverage:
  - id: D1
    description: Loaded MVS state callbacks use the exact native GNST capacity, preserve boundaries, and reproduce continuation without callback side effects.
    requirement: FRONT-01
    verification:
      - kind: integration
        ref: "libretro_mvs_state_contract (179 TAP assertions)"
        status: pass
      - kind: integration
        ref: "libretro_callback and libretro_audio_contract CTests"
        status: pass
      - kind: e2e
        ref: "06-03-SUMMARY.md actual pinned public-state route and 06-05-SUMMARY.md selected private-state route; reconciled in 06-VALIDATION.md"
        status: pass
    human_judgment: false
    rationale: Initial adapter-only residual was closed by later actual frontend continuation evidence; it never required subjective judgment.
  - id: D2
    description: Loaded MVS SAVE_RAM exposes its retained allocation through successful, rejected, external-copy, repeated-copy, and unload paths.
    requirement: FRONT-02
    verification:
      - kind: integration
        ref: "libretro_mvs_save_ram_contract (65 TAP assertions; separate P/Q and repeated-copy denominators)"
        status: pass
      - kind: e2e
        ref: "06-04-SUMMARY.md actual sram-policies and periodic-save routes with fresh frontend readers; reconciled in 06-VALIDATION.md"
        status: pass
    human_judgment: false
    rationale: Initial adapter-only residual was closed by later actual frontend policy, writeback and fresh-restart evidence.
duration: 25min
completed: 2026-10-27
status: complete
metrics:
  files: 5
---

# Phase 06 Plan 01: Direct native GNST and retained SRAM callback contracts Summary

**Loaded MVS libretro callbacks now expose content-bound native GNST continuation and the retained SRAM allocation, with P/Q restoration and callback boundary evidence.**

## Performance

- **Duration:** 24m38s
- **Started:** 2026-10-27T14:15:48Z
- **Completed:** 2026-10-27T14:40:26Z
- **Tasks:** 2/2
- **Files modified:** 5 plan-scoped code files

## Accomplishments

- Cached the exact native MVS GNST capacity after successful load, delegate capture and exact-length restore to the native codec, and reject MVS admission if state capacity or the retained SRAM view cannot be established.
- Added a private loaded-MVS view of the existing image-owned 65,536-byte SRAM allocation. Libretro SAVE_RAM callbacks keep the same pointer and extent through reset and successful or rejected restores, then clear on unload; GNFX remains unsupported with zero/NULL callbacks.
- Added and registered the original save guest fixture writer and two focused CTests. The state case passes 179 assertions, including repeated restore against a separate native witness; the SRAM case passes 65 assertions, including separate external P/Q capture/restore and repeated same-value copy cases.

## Task Commits

1. **Task 1 RED:** `55afff29` — failing MVS GNST and SAVE_RAM callback contracts.
2. **Task 1 GREEN:** `08b8842f` — native-backed MVS save and state callbacks.
3. **Task 2:** `a7940321` — buffer, lifecycle, GNFX, and replacement boundary regressions.
4. **Task 2 follow-up:** `ee014ed2` — repeated same-value frontend SRAM copy regression.

**Plan metadata:** recorded separately after this summary and sequential state updates.

## Files Created/Modified

- `src/libretro/libretro_core.c` — caches MVS state capacity and delegates libretro serialization, restore, and SAVE_RAM callbacks.
- `src/instance.c`, `src/sdk_private.h` — implement and declare a private typed view of retained MVS SRAM.
- `tests/libretro/callback_harness.c` — adds original save guest execution, GNST boundary, callback idempotency, P/Q, repeated-copy, replacement, and GNFX coverage.
- `CMakeLists.txt` — links the original save guest fixture, writes `build/owned-debug/public-save.gnmv`, and registers both bounded MVS callback CTests.

## TDD Evidence

- Task 1 RED evidence is stored in ignored project scratch at `.planning/tmp/06-01-01-red.json`; `gsd_run check tdd-red-evidence ...` returned `RED_EVIDENCE_OK` for the executed `libretro_mvs_state_contract` target. Its intended failures were missing loaded MVS capacity, SAVE_RAM, and state capture/restore; fixture loading and native witness behavior passed.
- Task 1 GREEN is `08b8842f`, with both new MVS CTests passing.
- Task 2 added boundary regressions after Task 1 had implemented the callbacks. The new checks passed without further runtime changes; semantic inspection confirmed the native capture/restore path already met these cases. Task 2 therefore has test-only commits and no separate failing RED run.

## Test Runs

- `cmake --preset owned-debug && cmake --build --preset owned-debug && ctest --preset owned-debug --no-tests=error -R '^libretro_mvs_(state|save_ram)_contract$' --output-on-failure` — passed 2/2 after Task 1.
- `cmake --build --preset owned-debug && ctest --preset owned-debug --no-tests=error -R '^(libretro_callback|libretro_audio_contract|libretro_mvs_state_contract|libretro_mvs_save_ram_contract)$' --output-on-failure --output-junit .planning/tmp/06-01-final.xml` — passed 4/4 on the final code.
- Direct harness runs: `--mvs-state` passed 179 assertions; `--mvs-save-ram` passed 65 assertions. The output separately reports one external P/Q case and one repeated same-value copy case.
- The build generated the original public fixture at `build/owned-debug/public-save.gnmv`; the writer output exists and is non-empty.
- `git diff --check` — passed.

## Decisions Made

- No public mutable SRAM API or second SRAM allocation was introduced; the adapter exposes only the native image-owned buffer through the private typed view.
- FRONT-01 and FRONT-02 remain pending because actual pinned RetroArch continuation, container behavior, cross-restart retention, and frontend save policy were not exercised here. This adapter harness establishes no actual RetroArch or broader platform claim.

## Deviations from Plan

### Auto-fixed test fixture issue

**1. [Rule 1 - Test fixture bug] Keep required Y-zoom and omit optional audio BIOS for the smaller replacement manifest.**
- **Found during:** Task 2 replacement lifecycle regression.
- **Issue:** The first variant generator removed Y-zoom, which the MVS profile requires; the native loader correctly rejected it.
- **Fix:** Rebuilt the seven-region variant by removing optional audio BIOS while retaining required Y-zoom.
- **Files modified:** `tests/libretro/callback_harness.c`.
- **Verification:** Final focused CTest command passed 4/4; replacement load and unload assertions passed.
- **Committed in:** `a7940321` (with a follow-up coverage assertion in `ee014ed2`).

**Total deviations:** 1 auto-fixed test fixture issue.
**Impact on plan:** No runtime scope change; the corrected fixture exercises a valid smaller admitted MVS manifest.

## Issues Encountered

- The capture-blocking-fault size query remains for Plan 06-02, where fault injection is assigned. No fault-path behavior is claimed by this plan.
- The final MVS evidence is a callback harness and native witness, not an actual RetroArch run. FRONT-01/02 remain pending phase-level verification.
- Stub scan found no stubs, placeholders, or TODOs introduced by this plan. The existing unrelated source comment in `src/instance.c` was not changed.
- No new security-relevant surface outside the plan threat model was introduced.

## User Setup Required

None — the callback tests use the original public fixture and local build tools.

## Next Phase Readiness

Plan 06-01 is complete; Phase 06 is not complete. The next planned execution is Plan 06-02 for adapter rejection, OOM, lifetime, and isolation boundaries. Actual RetroArch continuation and SRAM retention/save-policy evidence remains in later Phase 06 plans.

---
*Phase: 06-retroarch-continuation-and-save-policies*
*Plan: 01*
*Completed: 2026-10-27*

## Self-Check: PASSED

- Summary and all five plan-scoped code files exist.
- Task commits `55afff29`, `08b8842f`, `a7940321`, and `ee014ed2` are ancestors of the current HEAD.
- Final focused verification passed 4/4 CTests; the MVS state and SRAM targets report 179 and 65 assertions.
