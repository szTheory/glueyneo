---
phase: 04-native-playable-continuation
plan: "04"
subsystem: native-state
tags: [C17, MVS, continuation, GZ80, GYM1]

requires:
  - phase: "04-01"
    provides: "Native state v1 API and CPU/RAM transaction boundary"
  - phase: "04-02"
    provides: "Checked canonical Z80 continuation codec"
  - phase: "04-03"
    provides: "Checked canonical YM2610 continuation codec"
provides:
  - "Bounded MVS MSX native continuation with five required canonical sections"
  - "Normalized role-ordered media identity and fail-closed capture eligibility"
  - "Retained destination memory and callback ownership during no-fail restore apply"
affects: ["Phase 04 plans 05-08", "native-state qualification"]

actuals:
  tokens: 37272
  tasks: 2
  commits: 4
commits: 4
plan_head_before: bed14635ec4a3a792962ee2741a25f51968a0138
plan_head_after: b9b863e972212677886df68be150616c4815ddb7

tech-stack:
  added: []
  patterns:
    - "Profile-specific canonical state sections with checked derived capacity"
    - "Stage candidates and destination callbacks before retained-address no-fail apply"
key-files:
  created: []
  modified:
    - CMakeLists.txt
    - src/instance.c
    - src/mvs/mvs_bus.c
    - src/sdk_private.h
    - tests/sdk/test_sdk.c
    - docs/native-state.md
    - docs/state-inventory.md
    - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/04-native-playable-continuation/deferred-items.md
key-decisions:
  - "MVS continuation uses a five-section profile schema and hashes effective media by canonical role, normalized extent, and transformed bytes."
  - "Restore stages chip state and destination callback rebinding, then applies guest bytes into existing destination-owned allocations."
  - "The serialized envelope size is not a staging-memory bound; aggregate C/C++ restore staging remains unmeasured and blocks downstream qualification."
patterns-established:
  - "Reject null capture buffers as INVALID_ARGUMENT even at zero capacity; valid separate output counts are zeroed before operation failures."
  - "Use unchanged CTest JUnit reports for machine-checked TDD RED evidence, then inspect the actual failed assertion."
requirements-completed: []

coverage:
  - id: D1
    description: "A matching loaded MVS instance resumes the tested guest, video, PCM, and deterministic time future while keeping destination SRAM storage and caller buffer ownership stable."
    verification:
      - kind: unit
        ref: "build/sdk-debug/sdk_diagnostic state-machine"
        status: pass
    human_judgment: true
    rationale: "The tested fixture is bounded and aggregate C/C++ restore staging is unmeasured; Phase 04 qualification remains in progress."
  - id: D2
    description: "Normalized MVS identity and capture boundaries reject mismatched media and malformed nested schemas without changing the prior continuation."
    verification:
      - kind: unit
        ref: "build/sdk-debug/sdk_diagnostic state-identity"
        status: pass
    human_judgment: false

duration: 36min
completed: 2026-10-26
status: complete
---

# Phase 04 Plan 04: Native Playable Continuation Summary

**Bounded MVS native snapshots now restore exact fixture guest, video, PCM, and time continuation while retaining destination-owned memory.**

## Performance

- **Duration:** About 36 minutes from the first recorded task RED run; initial context loading preceded that run.
- **Started:** 2026-10-26T00:24:32Z (first recorded RED test run)
- **Completed:** 2026-10-26T01:00:54Z
- **Tasks:** 2
- **Files modified:** 8, including the out-of-scope deferred-test record.

## Accomplishments

- Added the MVS MSX v1 native state profile with CPU, memory, board, sound, and YM2610 sections. Capacity is derived from loaded memory extents and checked nested codec sizes; the public fixture measured 224,113 bytes.
- Restores stage CPU/device state and callback rebinding before applying guest bytes into the destination's existing work, save, palette, and video allocations. Tests verify exact continuation of guest effects, raw video, PCM, and deterministic time, plus backup-RAM address retention and transfer-buffer independence.
- Added canonical MVS media identity and fail-closed capture tests. Role descriptor order and byte-layout selection normalize to the same identity when effective bytes match; changed role bytes, optional audio-BIOS presence, profile/configuration, replay/schema identities, and malformed nested codecs reject without changing captured state.
- Documented section contracts, field ownership, observer reset rules, fixture capacity, and the unmeasured aggregate staging limit.

## Task Commits

1. **Task 1 RED:** `3287992d` — failing public MVS snapshot contract regression.
2. **Task 1 GREEN:** `8db13731` — integrate MVS native state restore.
3. **Task 2 RED:** `69b7ac60` — MVS native state identity and fault-recovery regressions.
4. **Task 2 GREEN:** `b9b863e9` — null-buffer argument validation and state-contract documentation.

## RED / GREEN Evidence

- **Task 1 RED:** CTest target `sdk_state_machine` executed and failed its planned assertion: `gn_state_capacity_v1` returned `GN_STATUS_UNSUPPORTED_PROFILE` (4) for a loaded MVS profile instead of `GN_STATUS_OK` (0). The persisted JUnit record in the ignored build directory was accepted by `gsd_run check tdd-red-evidence` as `RED_EVIDENCE_OK`; semantic inspection confirmed the fixture loaded and the target assertion ran. Task 1 GREEN passed `state-machine` with 2 cases and 40 assertions.
- **Task 2 RED:** CTest target `sdk_state_identity` executed and failed only the intended null-buffer/zero-capacity detail assertion: expected `GN_STATE_REASON_INVALID_ARGUMENT` (1), observed `GN_STATE_REASON_CAPACITY` (7). The unchanged JUnit report was machine-checked as `RED_EVIDENCE_OK`; its console output showed the other identity and raw-fault recovery cases passing. Task 2 GREEN changed the null check and passed `state-identity` with 3 cases and 164 assertions.
- RED evidence records and host-specific JUnit output remain in ignored `build/sdk-debug/` artifacts and are not staged into public history.

## Verification

- `cmake --build --preset sdk-debug` — passed.
- `build/sdk-debug/sdk_diagnostic state-machine` — passed, 2 cases / 40 assertions.
- `build/sdk-debug/sdk_diagnostic state-identity` — passed, 3 cases / 164 assertions.
- `git diff --check` — passed.
- `ctest --preset sdk-debug --no-tests=error --output-on-failure` — 64 of 65 passed. `mvs_synthetic_trace` hit its 60-second timeout. An isolated rerun also timed out; the restricted run printed `/bin/ps: Operation not permitted`, while the elevated isolated rerun omitted that message and still timed out. This test is unrelated to the files changed by this plan and is recorded in `deferred-items.md`; the full suite is not green.

## Files Created/Modified

- `src/instance.c` — profile dispatch, capacity, normalized identity, validation, and retained-address apply for native MVS continuation; null capture buffers fail as `INVALID_ARGUMENT`.
- `src/sdk_private.h` — private state and staging declarations.
- `src/mvs/mvs_bus.c` — private sound-state callback rebind staging helper.
- `CMakeLists.txt` — includes the private MVS state helper in the target.
- `tests/sdk/test_sdk.c` — transaction, continuation, identity, nested codec, boundary, and raw-fault recovery regressions.
- `docs/native-state.md` and `docs/state-inventory.md` — current MVS state contract and source field classification.
- `deferred-items.md` — records the unrelated full-suite timeout and earlier planning check warning.

## Decisions Made

- Use a separate MVS media identity domain and hash role-labelled effective bytes after loader transforms; manifest order and layout selector do not identify guest behavior.
- Preserve the destination image, allocator, media, callbacks, and guest-memory addresses through restore. The apply path does not swap the entire image or retain caller state bytes.
- Keep exact payload capacity distinct from aggregate peak staging. The latter is unmeasured across C and C++ chip staging and remains a downstream qualification blocker.
- Keep all phase requirement IDs pending until the full Phase 04 goal is verified; this plan contributes implementation and tests but does not complete phase-level qualification.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 2 - Missing critical functionality] Added a private MVS sound rebind staging seam.**

- **Found during:** Task 1.
- **Issue:** Destination callback bindings must be prepared before restore apply so commit can remain no-fail while retaining destination ownership.
- **Fix:** Added `gn_mvs_sound_prepare_state_rebind` in `src/mvs/mvs_bus.c` and wired it into the private build target.
- **Files modified:** `src/mvs/mvs_bus.c`, `CMakeLists.txt`, `src/instance.c`, `src/sdk_private.h`.
- **Verification:** `state-machine` passes its callback/ownership and no-fallible-apply observations.
- **Committed in:** `8db13731`.

**2. [Rule 1 - Bug] Corrected null capture buffer detail precedence.**

- **Found during:** Task 2.
- **Issue:** A null buffer with zero capacity was treated like a short non-null buffer and returned reason `CAPACITY`.
- **Fix:** Reject any null capture buffer as `INVALID_ARGUMENT`; the separate valid output count remains zero.
- **Files modified:** `src/instance.c`, `tests/sdk/test_sdk.c`, `docs/native-state.md`.
- **Verification:** The machine-checked RED assertion now passes in `state-identity` (164 assertions).
- **Committed in:** `69b7ac60` and `b9b863e9`.

**Total deviations:** 2 auto-fixed correctness/integration items. No public ABI or architecture change was introduced.

## Issues Encountered

- An early role-swap fixture used equal source bytes for the two roles, so it could not prove that role swaps alter identity. The test now uses distinct role bytes and asserts that they differ before loading the swapped fixture.
- One development test edit briefly had a helper signature mismatch; it was corrected before the final RED run. No compile failure remains.
- Peak aggregate staging allocation across C and C++ YMFM staging was not measurable with the existing test allocator. It is explicitly marked unmeasured and blocking rather than inferred from the envelope size.
- The repeated `mvs_synthetic_trace` timeout is outside this plan's source scope and remains open in `deferred-items.md`.

## Threat Flags

None. The change stays within the plan's caller-bytes-to-decoder and staged-to-live ownership boundaries.

## User Setup Required

None.

## Next Phase Readiness

Plan 04-04 is complete; Phase 04 is still in progress with 4 of 8 plans executed. The tested public MVS fixture has native continuation, but aggregate staging memory, broad compatibility, and the full phase goal remain unqualified. Continue with the next sequential plan under the authorized Phase 04 execution.

---
*Phase: 04-native-playable-continuation*
*Completed: 2026-10-26*

## Self-Check: PASSED

- Summary and all eight plan-owned implementation/documentation files exist.
- All four task commits are ancestors of the measured plan head `b9b863e972212677886df68be150616c4815ddb7`.
- The persisted plan baseline matches the supplied start head, and `git rev-list` measures four task commits before the separate plan metadata commit.

## Same-run follow-up: resolve aggregate timeout

The orchestrator reproduced the 60-second failure, then measured the unchanged
aggregate under a separate 120-second diagnostic bound: exit 0 in 71.513
seconds. This supersedes the initial inference that the timeout was unrelated
to this plan: the new load-time media identity hashing adds work to each content
load. A 64 MiB hash probe took 0.747 CPU seconds in this Debug build. The
aggregate repeated the same checks already required by dedicated CTests.

`mvs_synthetic_trace` now imports and runs its original boot guest once;
callback checks remain in `mvs_callback_contract`, P1/bus-fault checks in
`mvs_boot_checkpoint`, attract/stall checks in `mvs_attract_predicate`, and
media/zoom checks in `mvs_media_contract`. No assertion or dedicated suite was
removed, and all timeouts are unchanged. `docs/testing.md` records that map.

After rebuilding, `ctest --preset sdk-debug --no-tests=error
--output-on-failure` passed **65/65** in 269.42 seconds. The smoke took 0.80
seconds, callback 22.35, boot 37.23, attract 11.40, media 4.07 and board 129.71.
These timings describe this local Debug run, not platform or gameplay
performance qualification. The original failures remain preserved above.
