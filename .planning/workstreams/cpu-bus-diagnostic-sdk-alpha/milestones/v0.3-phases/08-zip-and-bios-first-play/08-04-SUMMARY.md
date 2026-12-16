---
phase: 08-zip-and-bios-first-play
plan: "04"
subsystem: libretro recovery and progress retention
tags: [libretro, zip, bios, notifications, save-ram, continuation, ctest, asan, ubsan]
requires:
  - phase: 08-03
    provides: Whole-ZIP admission and deterministic system-first BIOS lookup
provides:
  - Fixed privacy-safe frontend load notifications with extended, ordinary, and log fallback
  - Same-lifecycle malformed-ZIP recovery through valid GNFX, GNMV, and test ZIP frame/audio callbacks
  - Native rejected-replacement SRAM pointer, bytes, pending receipt, and future-continuation witness
  - Frontend sentinel-file coverage and precise unloaded-machine/save-association documentation
affects: [08-05, 08-06, 08-08, libretro-errors, continuation, rights-inventory]
actuals:
  tokens: 11135
  tasks: 2
  commits: 3
plan_head_before: 6a894815ab3f9fd249e464dd0072598227d078d9
plan_head_after: 8882bf0a35d29225a02790573027540162fddbf0
tech-stack:
  added: []
  patterns: [Negotiated Libretro notification fallback, Native receipt and pointer retention on rejected replacement, Isolated frontend progress sentinels]
key-files:
  created: [.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-04-SUMMARY.md]
  modified: [src/libretro/libretro_core.c, tests/libretro/callback_harness.c, tests/libretro/state_safety.c, tests/mvs/test_mvs.c, docs/ownership-and-errors.md, docs/frontend-continuation.md]
key-decisions:
  - Prefer the negotiated extended message route, then ordinary SET_MESSAGE, while preserving the fixed error log.
  - Keep native atomic replacement and frontend unload-before-load recovery as separate promises.
  - Defer current-source rights fingerprint reconciliation to 08-08; leave the manifest and historical/third-party rows untouched here.
patterns-established:
  - Fixed messages contain recovery guidance, never selected paths, archive members, bytes, or private hashes.
  - A rejected native candidate must preserve SRAM ownership, pending ACK eligibility, and future outputs against a peer.
requirements-covered: [LOAD-04, LOAD-03]
requirements-completed: []
duration: 21m
completed: 2026-10-30
status: complete
---

# Phase 08 Plan 04: ZIP and BIOS first play Summary

**Failed ZIP/BIOS loads now report a fixed recovery message and can be followed by valid media in the same frontend process, while native rejected replacement retains the live machine and pending save ownership.**

## Performance

- **Duration:** 21 minutes
- **Started:** 2026-10-30 22:26:09 UTC
- **Completed:** 2026-10-30 22:47:31 UTC
- **Tasks:** 2
- **Files modified:** 6

## Accomplishments

- The adapter negotiates Libretro message interface version 1 and prefers extended notifications, falls back to ordinary messages, and retains fixed error logging. Load errors map to bounded cause/firmware-role guidance without paths or archive content. The first runtime fault notifies once and keeps the existing stopped/fault behavior.
- The callback harness rejects a malformed ZIP, then successfully loads GNFX, GNMV, and the private test ZIP and proves actual subsequent video and PCM delivery. It covers ordinary-message, rejected-extended, and log-only routes.
- Native invalid replacement preserves the SRAM pointer and bytes plus an outstanding save receipt that remains ACK-eligible. Following video, audio, and elapsed-cycle results match an independent peer.
- Isolated sentinel SRAM, state, and input-archive files remain byte-identical through missing firmware, malformed ZIP, restore allocation failures, both existing SRAM state-load policies, unload, retry, and valid load. Documentation now distinguishes frontend unloaded-machine behavior from native atomic replacement and describes path-based frontend save association without promising migration.

## Verification

- Task 1 tracer verification passed: serial `owned-debug` build and `libretro_callback`, its required `libretro_zip_adapter_contract` fixture, `libretro_mvs_state_rejection`, and `libretro_mvs_retention` CTests.
- Task 2 focused `owned-debug` verification passed: `mvs_media_contract`, `libretro_callback`, `libretro_mvs_state_rejection`, and `libretro_mvs_retention` (five tests including the ZIP setup fixture).
- The required `sdk-asan-ubsan` preset configured and built serially; all five required CTests passed with no sanitizer findings.
- An optional provenance check did not pass; see **Deferred Items**. It is not reported as a CTest or sanitizer pass.

## Task Commits

1. **Task 1 RED:** `edc106dfefd18264043061cf162a0599a5e2e392` — `test(08-04): cover actionable notification fallback and ZIP retry`
2. **Task 1 implementation:** `416ff889993164f593c83dcf9a7d11cc68f974a2` — `feat(08-04): notify and recover from frontend load failures`
3. **Task 2 witnesses and docs:** `8882bf0a35d29225a02790573027540162fddbf0` — `test(08-04): prove progress retention across failed loads`

## Files Modified

- `src/libretro/libretro_core.c` — negotiated fixed notification fallback and once-only runtime fault notification.
- `tests/libretro/callback_harness.c` — failed ZIP recovery, notification route, frame/audio, and file-sentinel checks.
- `tests/libretro/state_safety.c` — runtime notification count and isolated sentinels around allocation failures and both SRAM policies.
- `tests/mvs/test_mvs.c` — SRAM pointer/content and pending receipt survival across invalid native replacement, followed by peer comparison.
- `docs/ownership-and-errors.md` and `docs/frontend-continuation.md` — error-reporting and frontend/native ownership boundaries.

## TDD Gate Compliance

Task 1 used a committed RED test followed by the implementation commit. Task 2 only expands tests around already-existing atomic rejection behavior; no artificial RED run or runtime change was introduced for that test-only scope.

## Deviations from Plan

- The persisted GSD ledger location under `.git` was not writable in the default sandbox. The plan base was recorded in ignored `build/phase08-04/plan-head-before.txt`; task commits were created through the authorized escalation path with normal hooks. No unrelated dirty paths were staged.
- The optional `python3 tools/verify_sdk.py --suite provenance` check failed because the saved rights manifest no longer verifies the checked-head source bytes/history after current source edits. Per the 08-08 ownership boundary, the manifest was left unchanged for final current-source reconciliation.

## Deferred Items

08-08 should refresh only the affected current first-party source rows, their exact source revisions, and the outer inventory pin: `src/libretro/libretro_core.c`, `tests/libretro/callback_harness.c`, `tests/libretro/state_safety.c`, `tests/mvs/test_mvs.c`, `docs/frontend-continuation.md`, and `docs/ownership-and-errors.md`. Historical results, third-party identities, and the manifest were not edited in this plan.

Exact optional failure:

```text
SDK_VERIFY {"detail":"save rights manifest: embedded source history or checked-head bytes are unverified","outcome":"fail","schema":"sdk-verify-failure/v1","source_revision":null,"stage":"provenance","suite":"provenance"}
```

The ignored local record is `build/phase08-04/task2-provenance-failure.log`. Other failed development runs and the initial RED evidence remain under `build/phase08-04/`.

## Issues Encountered

The first notification regression run exposed test setup and capitalization assumptions; the harness was corrected and its focused and tracer checks passed. The runtime notification test then established that the injected fault is reported as a fixed frame-advance failure for this path; the assertion now checks that actual result.

## Known Stubs

None introduced by this plan.

## Threat Flags

None. The changes add no runtime filesystem, network, or trust-boundary surface; temporary files are confined to CTest-owned working directories.

## Self-Check: PASSED

- Summary exists at the scoped Phase 08 path.
- All three task commits are ancestors of the recorded plan head.
- All six requirements remain Pending; this summary covers `LOAD-04` and `LOAD-03` only.

## Next Phase Readiness

Plan 08-04 is complete; Phase 08 remains in progress and no Phase 08 requirement is accepted as complete. The next plan remains 08-05. Final rights-source reconciliation belongs to 08-08; no private gameplay or shipping claim is made here.

---
*Phase: 08-zip-and-bios-first-play*
*Completed: 2026-10-30*
