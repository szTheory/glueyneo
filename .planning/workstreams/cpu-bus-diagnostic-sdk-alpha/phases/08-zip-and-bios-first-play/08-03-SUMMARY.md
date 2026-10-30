---
phase: 08-zip-and-bios-first-play
plan: "03"
subsystem: libretro-host-loading
tags: [libretro, zip, mvs-bios, c17, ctest, utf8]

# Dependency graph
requires:
  - phase: 08-zip-and-bios-first-play
    provides: Buffer-only selected ZIP normalization with complete MVS role validation
provides:
  - Whole-ZIP libretro loading through BIOS normalization and native MVS admission
  - Deterministic system-first then content-parent BIOS selection with bounded host reads
  - Public callback coverage for VFS/local fallback, legacy memory/fullpath routes, and failure cleanup
affects: [mvs-media, frontend-loading, phase-08]

# Actuals measured from the persisted plan ledger and realized non-planning diff
actuals:
  tokens: 24937
  tasks: 2
  commits: 14
commits: 14
plan_head_before: a08e4f4eb3d80017731cdcf837f81e2c0c22678b2d8
plan_head_after: 066fb86d3bb735a55d85119c8bc5b860fd0bef8b

# Tech tracking
tech-stack:
  added: []
  patterns:
    - Keep whole ZIP reads in the libretro host adapter and pass only normalized role bytes into the native loader.
    - Try the system neogeo.zip before the actual content-parent candidate; an existing invalid candidate stops the lookup.
    - Compile synthetic archive identities only in private test targets; production links the real-identity archive library.

key-files:
  created:
    - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-03-SUMMARY.md
  modified:
    - CMakeLists.txt
    - src/libretro/libretro_core.c
    - tests/libretro/callback_harness.c
    - tests/libretro/state_safety.c
    - tests/mvs/test_mvs.c
    - tools/verify_sdk.py
    - tests/fixture/rights-manifest.json
    - docs/rights-inventory.md

key-decisions:
  - "Keep BIOS selection fixed to the system directory followed by the actual content parent, and never continue after a present candidate fails to read or validate."
  - "Preserve negotiated memory loading and bounded legacy fullpath loading when content overrides or GET_GAME_INFO_EXT are unsupported."
  - "Keep synthetic ZIP identities and parser test hooks out of production targets."

requirements-covered: [LOAD-01, LOAD-03, LOAD-04]
requirements-completed: []

coverage:
  - id: D1
    description: "A whole game ZIP and complete synthetic system BIOS reach native MVS admission and deliver an observable callback frame."
    requirement: LOAD-01
    verification:
      - kind: integration
        ref: "build/phase08-03/task2-required-ctest-final.log — libretro_zip_adapter_contract"
        status: pass
    human_judgment: true
    rationale: "This is a public synthetic adapter witness; it does not establish commercial media acceptance through actual RetroArch."
  - id: D2
    description: "System-first firmware lookup, content-parent fallback, local fallback, and invalid-present stop behavior are covered."
    requirement: LOAD-03
    verification:
      - kind: integration
        ref: "build/phase08-03/task2-required-ctest-final.log — libretro_zip_adapter_contract"
        status: pass
      - kind: integration
        ref: "build/phase08-03/task2-required-ctest-final.log — mvs_callback_contract"
        status: pass
    human_judgment: true
    rationale: "The tests use public fixtures and fake/local host paths; they do not validate the user's actual firmware locations or private media."
  - id: D3
    description: "Bounded path and I/O rejection, recovery, and legacy caller memory/fullpath paths remain covered."
    requirement: LOAD-04
    verification:
      - kind: integration
        ref: "build/phase08-03/task2-required-ctest-final.log — libretro_callback, mvs_callback_contract, libretro_frontend_registration"
        status: pass
    human_judgment: true
    rationale: "Public callback tests do not prove actual frontend failed-load behavior or the full private progress contract."

# Metrics
duration: "at least 36 min from the first task commit; execution start timer was not inherited"
completed: 2026-10-30
status: complete
---

# Phase 08 Plan 03: ZIP and BIOS First Play Summary

**The libretro core now loads whole ZIPs through deterministic BIOS lookup and native MVS admission while preserving bounded fullpath fallbacks.**

## Performance

- **Duration:** At least 36 minutes from the first recorded task commit; the execution start timer was not inherited.
- **Started:** 2026-10-30T21:46:07Z (first task commit; execution began earlier).
- **Completed:** 2026-10-30T22:22:29Z.
- **Tasks:** 2.
- **Files modified:** 8 implementation, test, and provenance files, plus scoped planning records.

## Accomplishments

- A complete frontend ZIP is read through the bounded host adapter, normalized with a complete system BIOS archive, admitted by the existing native MVS loader, and advanced to an observable public frame.
- BIOS lookup tries only system `neogeo.zip`, then the actual content-parent `neogeo.zip`. Missing locations permit the next candidate; a present but invalid or unreadable candidate stops without fallback or role merging.
- The callback matrix covers VFS read/size/seek/close failures, VFS version below 3 and local filesystem fallback, duplicate candidate paths, safe/corrupt extra BIOS members, invalid firmware roles, invalid UTF-8, and overlong paths.
- Negotiated memory loading remains covered, including null-path callers. GNFX and GNMV fullpath loading also pass when content overrides and GET_GAME_INFO_EXT are rejected, with poisoned data pointers and sizes to detect accidental memory-field use.
- Synthetic metadata stays in a private test-only archive target. A Release build configured with tests disabled links the production `glueyneo_libretro` target against the real-identity archive library.

## Task Commits

1. **Task 1: Whole ZIP tracer** — `e1054f66` and `f64fdbd5` (test-first commits), then `d66e451d` (implementation and passing tracer gate).
2. **Task 2: Firmware lookup and legacy fullpath matrix** — `948029fd` (test-only matrix expansion; see TDD deviation below).

The plan ledger measures **14 commits** from `a08e4f4e` through `066fb86d`. The ten additional commits refresh only current first-party source fingerprints and the outer rights-manifest pin: `63e7d063`, `0308b3f7`, `f957b643`, `dfa12006`, `bc1aa058`, `656c4897`, `80df30d8`, `9fdae327`, `c6aa9762`, and `066fb86d`. Historical receipts, third-party identities, fixture ancestry, and the pinned frontend identity were kept unchanged.

## TDD Gate Compliance

- **Task 1 RED/GREEN:** The preserved `build/phase08-03/task1-red-ctest.log` shows the target ZIP adapter contract failing its planned extension, fullpath, override, and admission assertions before implementation. The tracer implementation was committed as `d66e451d`; its focused gate passed, and the final required gate passed again. The raw CTest output is retained; no separate machine-classified RED JSON record was saved.
- **Task 2 test-only deviation:** The new matrix covers behavior implemented by Task 1, so its new cases passed on their first run. The parent explicitly authorized completing this task as a test-only expansion; no artificial regression or empty implementation commit was created. Task 2 therefore has no separate RED/GREEN implementation pair.

## Verification

- `cmake --build --preset owned-debug --target libretro_zip_adapter_test libretro_callback_test mvs_test` — passed.
- `ctest --preset owned-debug -R '^(libretro_callback|mvs_callback_contract|libretro_frontend_registration)$' --output-on-failure --no-tests=error` — passed 4/4. The ZIP adapter contract was selected through the fixture dependency of `libretro_callback`; the three required tests also passed.
- Configured `build/phase08-03/production-no-tests` with `GLUEYNEO_BUILD_TESTS=OFF` and linked `glueyneo_libretro` successfully. The production archive compile command contains no synthetic-identity or SDK test-hook definitions. The build emitted unused-parameter warnings only from the pinned `ymfm` sources.
- `git diff --check`, JSON parsing, source-blob digest checks, and the rights-manifest outer pin checks passed.
- Failed initial build and registration logs are retained under `build/phase08-03/`. The build issues were test-harness helper/include mistakes and were corrected. Registration first reported stale current-source fingerprints, then rejected a noncanonical provenance label; the manifest and exact outer digest were corrected before the passing final gate.

## Files Created/Modified

- `src/libretro/libretro_core.c` and `CMakeLists.txt` — whole-ZIP negotiation, bounded reads, BIOS candidate policy, native archive handoff, and production/test target linkage.
- `tests/libretro/callback_harness.c`, `tests/libretro/state_safety.c`, and `tests/mvs/test_mvs.c` — ZIP-to-frame proof, negotiation and I/O matrix, legacy memory/fullpath cases, and failure recovery assertions.
- `tools/verify_sdk.py` — required callback test registration inventory includes the fixture-backed ZIP contract without widening the frontend smoke selection.
- `tests/fixture/rights-manifest.json` and `docs/rights-inventory.md` — current first-party source hashes and exact committed revision bindings.

## Decisions Made

- System firmware has precedence over content-parent firmware. A present invalid system candidate is actionable failure and must not be shadowed by a later candidate.
- The adapter releases raw ZIP buffers and parser scratch before native copying, and the native runtime remains independent of archive and filesystem APIs.
- Legacy memory and fullpath routes remain available even when optional frontend negotiation callbacks are unsupported.

## Deviations from Plan

### Test and provenance adjustments

**1. Task 2 completed as test-only coverage because Task 1 already supplied the behavior.**

- **Found during:** Task 2 TDD execution.
- **Issue:** The expanded lookup and fallback tests passed against the Task 1 tracer implementation, leaving no genuine planned behavior failure to fix.
- **Fix:** Added assertion-specific coverage without manufacturing a failure or introducing a no-op production change. This follows the parent's explicit direction for the test-only task.
- **Files modified:** `tests/libretro/callback_harness.c`, `tests/mvs/test_mvs.c`.
- **Verification:** The ZIP contract and MVS callback contract passed in the exact required CTest selection.
- **Commit:** `948029fd`.

**2. Refreshed minimal current-source provenance needed by the registration gate.**

- **Found during:** Task 1 and Task 2 registration checks.
- **Issue:** The existing registration verifier binds current source bytes and the outer fixture manifest to committed revisions; implementation and test changes made those source rows stale.
- **Fix:** Updated only current first-party source hashes, lengths, revisions, and the manifest's outer inventory pin. Preserved historical receipts, third-party pins, and exact first-party identity. The verification target required an existing canonical provenance label, which is now used.
- **Files modified:** `tests/fixture/rights-manifest.json`, `docs/rights-inventory.md`.
- **Verification:** Source blobs at the cited task commit and the committed manifest blob match the recorded byte counts and SHA-256 digests; final registration test passed.
- **Commits:** `63e7d063`, `0308b3f7`, `f957b643`, `dfa12006`, `bc1aa058`, `656c4897`, `80df30d8`, `9fdae327`, `c6aa9762`, `066fb86d`.

**Total deviations:** 2 narrowly scoped test/provenance adjustments. Neither changes product scope or relaxes acceptance criteria.

## Issues Encountered and Remaining Evidence Limits

- Initial test builds caught an undeclared helper call and, after a cleanup edit, a missing POSIX `mkdir` declaration. Both were corrected; the final affected-target build passes.
- The selected production BIOS and commercial game payloads remain outside this public synthetic test. Actual pinned RetroArch loading and private playable claims remain pending their separate phase plans; the supplied private board archive's missing SM1 remains unresolved.
- This plan does not complete PLAY-01 or any of the six Phase 08 requirements. No private gameplay, actual frontend acceptance, publication, or shipping evidence is claimed.

## User Setup Required

None for this plan.

## Next Phase Readiness

Plan 08-03 is complete; Phase 08 remains in progress. All six Phase 08 requirement rows remain Pending. The scoped state, roadmap, current plan summary, ignored verification logs, and completion-guard check will be saved before handoff. The parent executor owns the next plan boundary; no next plan or phase was started here.

---
*Phase: 08-zip-and-bios-first-play*
*Completed: 2026-10-30*

## Self-Check: PASSED

- The real plan summary exists at the scoped workstream path.
- All 14 plan commits are ancestors of `HEAD`; the count and both head fields match the persisted plan ledger.
- The final required callback/registration CTest selection and the tests-disabled production link evidence are recorded above.
