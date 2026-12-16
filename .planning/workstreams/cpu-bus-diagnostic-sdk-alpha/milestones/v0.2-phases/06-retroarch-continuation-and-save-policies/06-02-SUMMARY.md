---
phase: 06-retroarch-continuation-and-save-policies
plan: "02"
subsystem: testing
tags: [libretro, MVS, GNST, SRAM, allocation-failure]

requires:
  - phase: 06-retroarch-continuation-and-save-policies
    provides: "06-01 cached state capacity, direct callbacks and retained SAVE_RAM contract"
provides:
  - "Direct libretro callback regressions for nested state rejection, allocation failure, fault recovery and retained SRAM"
  - "Quiescent A/B SRAM policy-copy, lifecycle, native-instance and fresh-process evidence"
affects: [06-03, 06-04, libretro-consumer-evidence]

actuals:
  tokens: 18401
  tasks: 2
  commits: 2
commits: 2
plan_head_before: 9a7306523cbb285c96b019eaddc562cbf866fbde
plan_head_after: 986ffaa35c756170883bc8087bdbcfbef00ebc3a

tech-stack:
  added: []
  patterns:
    - "Direct adapter compilation against the existing test runtime keeps restore/fault hooks out of the production ABI"
    - "A/B SRAM policy copies are tested only at ordered quiescent seams"

key-files:
  created:
    - tests/libretro/state_safety.c
  modified:
    - CMakeLists.txt
    - src/libretro/libretro_core.c
    - src/sdk_private.h

key-decisions:
  - "Expose the adapter's instance only through GLUEYNEO_SDK_TEST_HOOKS so per-instance native failpoints exercise the real callback path."
  - "Treat policy-copy cases as seam simulations; they do not establish concurrent threaded autosave/restore safety or actual RetroArch behavior."
  - "Leave FRONT-01, FRONT-02 and FRONT-03 incomplete until later plans exercise the pinned frontend."

patterns-established:
  - "Every injected callback restore failure is checked for unchanged state, future output and retained SRAM."
  - "Fresh adapter processes use distinguishable synthetic media identities and guest-written SRAM values."

requirements-completed: []
coverage:
  - id: D1
    description: "Nested-invalid restore is rejected by the native validator without changing state, SRAM, future raw pixels, exact PCM or cycles."
    verification:
      - kind: integration
        ref: "ctest --preset owned-debug -R '^libretro_mvs_state_rejection$'"
        status: pass
    human_judgment: false
  - id: D2
    description: "Every measured C and YM restore staging allocation failpoint is reached and rejected; fault capture eligibility and reset/restore recovery preserve cached capacity and the SRAM allocation."
    verification:
      - kind: integration
        ref: "libretro_mvs_state_safety_test --state-rejection; C 2/2, YM 38/38"
        status: pass
    human_judgment: false
  - id: D3
    description: "Accepted/rejected restores, both quiescent A/B SRAM policy-copy settings, unload/reload/deinit and independent instances/processes retain their tested boundaries."
    verification:
      - kind: integration
        ref: "ctest --preset owned-debug -R '^libretro_mvs_retention$'"
        status: pass
    human_judgment: false

duration: 32min 24s
completed: 2026-10-27
status: complete
---

# Phase 06 Plan 02: Adapter State Safety and SRAM Retention Summary

**Direct libretro restore checks now cover nested rejection, all measured staging failures and retained SRAM through quiescent lifecycle transitions.**

## Performance

- **Duration:** 32min 24s
- **Started:** 2026-10-27T14:49:07Z
- **Completed:** 2026-10-27T15:21:31Z
- **Tasks:** 2
- **Files modified:** 4 code, test and build files

## Accomplishments

- Added `libretro_mvs_state_safety_test`, compiled directly with the adapter and existing test runtime. The nested YM2610 mutation reaches the native validator and is rejected while adapter and uninterrupted native witness remain aligned on guest state, raw frames, exact PCM and cycles.
- Measured the actual callback restore staging path and injected every reachable allocation failure: **2/2 C allocations and 38/38 YM2610 construction points**. Every injected failure returned false, preserved the state and 65,536-byte SRAM view, and allowed matched future continuation.
- Covered exact/truncated/trailing callback lengths, incompatible state headers, live-view buffer rejection, capture-blocking fault plus restore/reset recovery, repeated restore, both ordered A/B SRAM copy policies, unload/reload/deinit, native A/B isolation and fresh adapter processes.
- Evidence is limited to the synthetic adapter seam. These tests do not complete the actual RetroArch policy requirements or establish safety for simultaneous threaded autosave and restore/undo.

## Verification

- `cmake --preset owned-debug && cmake --build --preset owned-debug && ctest --preset owned-debug --no-tests=error -R '^libretro_mvs_(state_rejection|retention|state_contract|save_ram_contract)$' --output-on-failure` — **4/4 passed**.
- `build/owned-debug/libretro_mvs_state_safety_test --state-rejection` — **5 tests, 906 assertions, zero failures**; measured failpoints **C 2/2, YM 38/38**.
- `build/owned-debug/libretro_mvs_state_safety_test --retention` — **2 tests, 194 assertions, zero failures**.
- `cmake --preset sdk-debug && cmake --build --preset sdk-debug && ctest --preset sdk-debug --no-tests=error -R '^sdk_state_(continuation|controls)$' --output-on-failure` — **2/2 passed**.
- `cmake --preset sdk-asan-ubsan && cmake --build --preset sdk-asan-ubsan --target libretro_mvs_state_safety_test && ctest --preset sdk-asan-ubsan --no-tests=error -R '^libretro_mvs_(state_rejection|retention)$' --output-on-failure` — compiler/linker probe supported the lane; **2/2 passed**.

## Task Commits

1. **Task 1: Reject one nested restore failure and continue through the retained pointer** — `c2f3696b` (`test`).
2. **Task 2: Cover allocation failure, faults, policy copies and independent instances** — `986ffaa3` (`test`).

The measured plan ledger begins at `9a7306523cbb285c96b019eaddc562cbf866fbde` and ends at `986ffaa35c756170883bc8087bdbcfbef00ebc3a`: **2 task commits**. The previously present local ledger contained an older base; it was corrected to the confirmed Plan 06-02 start before measuring.

## Files Created/Modified

- `tests/libretro/state_safety.c` — direct callback rejection, OOM, fault, retention, policy-copy, lifecycle and isolation checks.
- `CMakeLists.txt` — safety executable and bounded CTests.
- `src/libretro/libretro_core.c`, `src/sdk_private.h` — test-hook-only adapter instance accessor for existing per-instance hooks.

## Decisions Made

- Kept access to the adapter's native instance behind `GLUEYNEO_SDK_TEST_HOOKS`; production builds gain no test accessor or failpoint ABI.
- Modeled SRAM policy copies only as ordered, quiescent memory copies and kept actual frontend qualification for later plans.
- Left all three plan requirement IDs open because the tests exercise the adapter seam, not RetroArch itself.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Test fixture sequencing] Reset the guest between A and B writes**
- **Found during:** Task 2
- **Issue:** The first retention run applied the B input after the guest had reached its tail loop, so the intended B SRAM image was never written and eight assertions failed.
- **Fix:** Reset both adapter and native witness between A and B while checking that SRAM A remains intact.
- **Files modified:** `tests/libretro/state_safety.c`
- **Verification:** The final four-test owned-debug run passed 4/4; the retention selection passed 2 tests / 194 assertions.
- **Committed in:** `986ffaa3`

### TDD Assessment

The task 1 behavior test was green on its first valid run. Inspection confirmed the existing callback already delegates to transactional native restore and retains the native SRAM allocation, so no runtime behavior fix was needed. The plan's tracer coverage was added without manufacturing a failing control or changing unrelated runtime code.

**Total deviations:** 1 auto-fixed test-fixture bug; 1 TDD adjustment because the tested runtime behavior already existed. **Impact:** no production behavior or public ABI change; the test evidence now reaches every planned adapter seam.

## Issues Encountered

- The initial task 2 compile caught one unused local counter under `-Werror`; it was removed before verification.
- The initial retention run's eight failures exposed the A/B guest sequencing issue documented above. The failure was preserved in this record, corrected at the fixture boundary, and all affected checks were rerun.

## User Setup Required

None - no external service or package setup is required.

## Next Phase Readiness

Plan 06-02 is complete. Actual RetroArch save/load/undo, frontend memory policy and frontend lifetime behavior remain pending for the later plans; Phase 06 is not complete. Continue with the next authorized Phase 06 execution wave after the workflow boundary.

## Self-Check

## Self-Check: PASSED

- Summary and test artifact exist.
- Both task commits are ancestors of HEAD.
- Measured task commit count matches the two task commits.
- No private absolute paths or email addresses found.
- `git diff --check` passed.

---
*Phase: 06-retroarch-continuation-and-save-policies*
*Completed: 2026-10-27*
