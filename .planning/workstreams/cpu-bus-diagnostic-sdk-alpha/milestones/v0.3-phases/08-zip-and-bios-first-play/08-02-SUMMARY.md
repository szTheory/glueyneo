---
phase: 08-zip-and-bios-first-play
plan: "02"
subsystem: host-media
tags: [zip, c17, zlib, identity, allocation, sanitizer]

# Dependency graph
requires:
  - phase: 08-zip-and-bios-first-play
    provides: Buffer-only C17 archive normalization, complete ZIP validation, and scoped execute completion guard
provides:
  - Full-identity selected ZIP role resolution with required Europe BIOS, SM1, and zoom data
  - Test-only allocation accounting, deterministic allocation failure, and selected-input fuzz controls
  - Source-bound parser limits, stage memory bounds, and measured synthetic-fixture allocator/RSS observations
affects: [mvs-media, host-import, phase-08]

# Actuals measured from the plan ledger and realized diff (#2632, #3968)
actuals:
  tokens: 37264
  tasks: 2
  commits: 4
commits: 4
plan_head_before: c084446344169ba9b68be732deefb083ed9bf0c0
plan_head_after: 62e50dc89774e4e3270a8b440b2d4de4ef81a67a

# Tech tracking
tech-stack:
  added: []
  patterns:
    - Candidate metadata is only a bounded hint; selected payload identity requires actual CRC-32 and pinned SHA-1 validation.
    - Parser allocation hooks and synthetic identities exist only in test binaries.
    - Selected ZIP normalization always emits the complete v3 role set while legacy normalized-format contracts stay intact.

key-files:
  created:
    - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-02-01-red-evidence.json
    - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-02-02-red-evidence.json
    - .planning/debug/phase08-asan-import-contract-timeout.md
  modified:
    - CMakeLists.txt
    - src/host/mvs_archive.c
    - src/host/mvs_archive.h
    - tests/mvs/test_mvs_qualification.py
    - tests/mvs/test_mvs.c
    - tests/mvs/fuzz_import.c
    - docs/mvs-media.md

key-decisions:
  - "Require the selected ZIP path to validate and carry Europe BIOS, SM1 audio BIOS, and the Y-zoom table; keep legacy normalized inputs on their existing contracts."
  - "Bind arbitrary-name synthetic test fixtures to explicit CRC/SHA-1 metadata; a marker alone never admits a renamed payload."
  - "Keep parser counters, allocation failure injection, and test identities out of the production importer and installed core."

requirements-covered: [LOAD-01, LOAD-03, LOAD-04]
requirements-completed: []

coverage:
  - id: D1
    description: "Equivalent reordered, renamed, and deflated selected ZIPs produce identical normalized roles and continue identically after native snapshot restore."
    requirement: LOAD-01
    verification:
      - kind: integration
        ref: "build/phase08-02/asan-balanced-contract/ctest.log — mvs_import_contract (102 cases, passed in 137.47s)"
        status: pass
    human_judgment: true
    rationale: "The importer/native consumer path uses public synthetic fixtures; this does not establish private commercial media acceptance through actual RetroArch."
  - id: D2
    description: "Selected imports require validated main BIOS, SM1, and zoom roles and reject payloads without the expected full identity."
    requirement: LOAD-03
    verification:
      - kind: integration
        ref: "build/phase08-02/asan-balanced-contract/ctest.log — required-role and matching-size/CRC wrong-SHA controls"
        status: pass
    human_judgment: true
    rationale: "Synthetic parser controls do not verify the player's firmware locations or frontend discovery and notification behavior."
  - id: D3
    description: "Hostile selected archives stay within input, expansion, output, candidate, and allocation bounds; failed calls clean up and overlapping calls remain independent."
    requirement: LOAD-04
    verification:
      - kind: integration
        ref: "build/phase08-02/asan-post-split/LastTest.log — mvs_import_fuzz_corpus (passed in 145.20s)"
        status: pass
      - kind: integration
        ref: "build/phase08-02/asan-balanced-contract/ctest.log — mvs_failure_diagnostics (16 cases, passed in 112.12s)"
        status: pass
    human_judgment: true
    rationale: "This plan verifies parser-side refusal and recovery; the full frontend failed-load, subsequent-load, and saved-progress path remains for later phase evidence."

# Metrics
duration: "at least 90 min; execution start timer was not inherited"
completed: 2026-10-30
status: complete
---

# Phase 08 Plan 02: Full-Identity ZIP Roles and Bounded Import Lifecycle Summary

**Selected MSX ZIPs now resolve complete pinned role images, preserve native continuation across equivalent packaging, and expose bounded test-only allocation and concurrency evidence.**

## Performance

- **Duration:** At least 90 minutes from the first recorded task commit; the execution start timer was not inherited by this continuation.
- **Started:** Exact plan start was not retained; first task commit was `2026-10-30T16:03:52-04:00`.
- **Completed:** 2026-10-30T21:35:00Z.
- **Tasks:** 2
- **Files modified:** 10 across the plan, including two RED evidence records and the retained timeout investigation.

## Accomplishments

- Selected ZIP imports identify each role by expanded size, actual CRC-32, and pinned SHA-1, then emit all eight normalized v3 roles only when Europe BIOS, SM1, and zoom data are present. Canonical ZIP and legacy normalized-format behavior stays compatible.
- Equivalent renamed, reordered, and deflated game and BIOS archives produce byte-identical normalized media. A native consumer test captures and restores a real snapshot, then compares subsequent frame, audio, and time results.
- Private test builds now measure parser-owned live/peak allocation, count candidate checks, fail each allocation in turn, retry successfully, and overlap four independent parser calls. Boundary and mutation controls cover inclusive and one-over archive, expansion, and output limits.
- `docs/mvs-media.md` records input/work/output ceilings, normalization and replacement memory bounds, and the limits of the allocator counter and Darwin process high-water measurement.

## Task Commits

1. **Task 1: Load and continue equivalent packaging** — `cce3a409` (RED), `4bef696c` (GREEN).
2. **Task 2: Bound hostile extras, concurrent calls, and replacement allocation** — `df6d375d` (RED), `62e50dc8` (GREEN).

The four task commits are measured from the persisted plan ledger. The plan metadata commit is recorded separately in git history.

## TDD Gate Compliance

- **Task 1 RED:** `08-02-01-red-evidence.json` passed `check tdd-red-evidence` with `RED_EVIDENCE_OK`. The named test ran and failed its planned import-success assertion because the baseline importer rejected the renamed set with exit 9. GREEN is `4bef696c`.
- **Task 2 RED:** `08-02-02-red-evidence.json` passed the same classifier. The named test successfully imported the fixture but failed because allocation and candidate statistics were not yet reported. GREEN is `62e50dc8`.
- Neither task needed a separate refactor commit.

## Verification

- The `sdk-asan-ubsan` configure and build completed. The final affected serial CTest run passed `mvs_import_contract` in 137.47 seconds and `mvs_failure_diagnostics` in 112.12 seconds under their unchanged 180-second limits. Full output is retained in `build/phase08-02/asan-balanced-contract/ctest.log` and `LastTest.log`.
- The required sanitizer fuzz/resource CTest passed in 145.20 seconds, including exact/over-limit controls, full identity checks, allocation-failure/retry, and four-thread isolation. Its output is retained in `build/phase08-02/asan-post-split/LastTest.log`.
- Four focused owned-debug regressions passed in 39.895 seconds, as recorded in the timeout investigation. `git diff --check` passed before commit, and the normal commit completed without bypassing hooks.
- Failed earlier sanitizer runs remain preserved. A broad positive suite exceeded its unchanged cumulative 180-second CTest timeout; the same run also exposed an obsolete missing-zoom negative fixture. The fixture now explicitly derives a legacy v2 input for that legacy contract, while selected ZIP imports continue to require zoom data.

## Files Created/Modified

- `src/host/mvs_archive.c` and `src/host/mvs_archive.h` — full payload identity, required role assignment, checked parser allocation, and private test hooks.
- `tests/mvs/test_mvs_qualification.py`, `tests/mvs/test_mvs.c`, and `tests/mvs/fuzz_import.c` — renamed identity, continuation, limits, retry, mutation, and concurrent-call evidence.
- `CMakeLists.txt` — test-only parser builds with synthetic identities and allocation instrumentation.
- `docs/mvs-media.md` — selected role contract, measured memory bounds, and measurement limitations.
- `08-02-01-red-evidence.json` and `08-02-02-red-evidence.json` — machine-checked RED records.
- `../../../../debug/phase08-asan-import-contract-timeout.md` — retained failed runs, diagnosis, suite partition, and final evidence.

## Decisions Made

- Keep the new selected ZIP route sound-ready only with validated Europe BIOS, SM1, and zoom roles. Do not let a selected ZIP manufacture missing data or weaken the old formats' contracts.
- Keep private synthetic identity and allocation instrumentation behind test-only compilation paths; production still uses pinned source identities and exposes no test acceptance switch.
- Keep every test assertion and the 180-second CTest limits unchanged while distributing expensive diagnostics across existing required CTest modes.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 3 - Blocking issue] Rebalanced sanitizer suite routing without changing test assertions or timeout limits**

- **Found during:** Task 2 verification.
- **Issue:** The cumulative sanitizer positive suite exceeded its 180-second CTest timeout due to several bounded guest-execution cases; repeated runs timed out without showing a native parser defect.
- **Fix:** Moved the allocation/retry/concurrency invocation into the existing sanitizer fuzz/resource mode, then moved the unchanged bounded instruction-budget diagnostic from positive mode to the existing failure-diagnostics mode after timing showed the positive suite still had insufficient headroom. The stale missing-zoom negative now derives a v2 legacy bundle rather than weakening selected ZIP requirements.
- **Files modified:** `tests/mvs/test_mvs_qualification.py`, `.planning/debug/phase08-asan-import-contract-timeout.md`.
- **Verification:** The final contract and failure CTests passed under unchanged limits; the fuzz/resource CTest passed in the retained post-split run.
- **Committed in:** `62e50dc8`.

**Total deviations:** 1 test-harness adjustment for the cumulative sanitizer bound; no product scope or acceptance criterion was relaxed.

## Issues Encountered and Remaining Evidence Limits

- The pre-fix sanitizer positive suite timed out repeatedly at 180 seconds; a bounded direct run completed 103 tests in 226.7 seconds and identified a legacy negative fixture that had become stale after zoom became required on the selected ZIP path. The investigation and failed logs remain in `.planning/debug/phase08-asan-import-contract-timeout.md` and `build/phase08-02/`.
- The debugger's literal rollback/reconfirm experiment was not run. The immediately preceding same-source timeout is retained, so the debugger guardrail is not represented as accepted, archived, or resolved. The post-fix required CTests pass; this pending diagnostic guardrail does not indicate a known current parser defect.
- The supplied private board archive remains recorded as lacking SM1, and its other payload identities have not been established. This plan used synthetic public fixtures; it does not establish private game/BIOS loading, actual RetroArch discovery, sound-ready play, or the full failed-load-then-valid-load progress contract.

## User Setup Required

None for this plan. No private media or firmware was substituted or revalidated.

## Next Phase Readiness

Plan 08-02 is complete. Phase 08 remains in progress; all six phase requirement rows remain Pending, and this plan records only coverage for LOAD-01, LOAD-03, and LOAD-04. The next command is `$gsd-execute-phase 08 --ws cpu-bus-diagnostic-sdk-alpha`, which resumes Phase 08 at plan 08-03. Do not treat this plan as phase acceptance or shipping evidence.

---
*Phase: 08-zip-and-bios-first-play*
*Completed: 2026-10-30*

## Self-Check: PASSED

- The summary, both RED evidence records, debug report, and named implementation/test/documentation files exist.
- All four task commits are ancestors of `HEAD`; measured plan task-commit count is 4, with `plan_head_before` and `plan_head_after` matching the persisted ledger and task commit.
- Both RED evidence records return `RED_EVIDENCE_OK`; final CTest evidence and the intentionally unresolved debugger rollback/reconfirm status are recorded above.

