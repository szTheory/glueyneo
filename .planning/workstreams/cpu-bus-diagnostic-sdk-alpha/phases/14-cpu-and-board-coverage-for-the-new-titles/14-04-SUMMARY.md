---
phase: 14-cpu-and-board-coverage-for-the-new-titles
plan: "04"
subsystem: emulation-core
tags: [mc68000, movea, suba, ctest, rights-inventory, fixture-manifest, path-free-evidence, cleanup]

# Dependency graph
requires:
  - phase: 14-cpu-and-board-coverage-for-the-new-titles
    provides: exact MOVE.W/EORI.L/CMP.B admissions, the closed path-free first-fault ledger, and the all-title 3600-frame native coverage receipts from 14-01 through 14-03
provides:
  - full owned-CPU, MVS qualification-tool and MOVEA.W/SUBA.L regression gates passing at the final phase-14 tree
  - rebound fixture manifest root CMakeLists.txt identities and rebound rights inventory rows, including the new Last Blade driver test row and the manifest self-row
  - both rights gates passing without a waiver
  - preserved path-free private evidence under ignored build/phase14/ and removed disposable scratch
affects: [phase-14-verification, 15-regression-controls-and-official-v0-4-release]

actuals:
  tokens: 3157
  tasks: 3
  commits: 5
  plan_head_before: 015599f41dafcde47ca15de4f0a2e67f5c046cf8
  plan_head_after: 403d728f017ba33fcb7c58e27f0c3a564e8110e3

tech-stack:
  added: []
  patterns:
    - close-out gate order: run the owned-CPU and MVS suites, then rebind fixture identities, then rebind the rights inventory, then re-run both rights gates
    - rights-row revisions must name the commit whose blob holds the recorded bytes, not merely the commit that first added the path
    - path-free audit over tracked phase-14 files and build/phase14/*.json before completion

key-files:
  created: []
  modified:
    - tests/fixture/rights-manifest.json
    - docs/rights-inventory.md
    - tests/mvs/test_qualify_local_lastblad.py

key-decisions:
  - "Cite the last-change commit for the new Last Blade test rights row: the fixture identity gate requires the cited revision's blob to hold the recorded digest, so 837f568c (add) was replaced by e66a22f4 (last edit) and then 800957f7 after the path-free fix."
  - "Replace the synthetic /Users/... negative-case literals with a non-personal absolute path (/srv/...) so the tracked test source is path-free while the absolute-path refusal behavior is unchanged."
  - "Keep every receipt, ledger, discovery summary, coverage summary and failed attempt under ignored build/phase14/; remove only regenerable __pycache__ directories."
  - "Record the known pre-existing isolated-preset libretro_frontend_registration failure and the mvs_import_fuzz_corpus timeout as limits, not phase regressions; neither selector was used for the phase gate."

patterns-established:
  - "Rights cascade close-out: fixture rebind commit H1, inventory rebind citing H1 and the committed ORACLE/test digests, then both gates; a cited row is corrected by re-committing, never by waiving."
  - "Path-free tracked evidence: scan the phase-14 tracked sources and every build/phase14 JSON receipt for absolute private paths, and require no tracked .gnmv/.zip/.bin media."

requirements-completed: [CPU-01]

coverage:
  - id: D1
    description: "The full owned-CPU CTest set, the MVS qualification-tool set, the MOVEA.W/SUBA.L regression controls and the owned-CPU inventory check pass at the final phase-14 tree."
    requirement: CPU-01
    verification:
      - kind: unit
        ref: "ctest --test-dir build/owned-debug-isolated -R '^owned_cpu_' --no-tests=error"
        status: pass
      - kind: integration
        ref: "ctest --test-dir build/owned-debug-isolated -R '^mvs_qualify_local_' --no-tests=error"
        status: pass
      - kind: unit
        ref: "ctest --test-dir build/owned-debug-isolated -R '^owned_cpu_(semantics|suba_)' --no-tests=error"
        status: pass
      - kind: unit
        ref: "python3 tools/owned_cpu/inventory.py check --build-dir build/owned-debug-isolated"
        status: pass
    human_judgment: false
  - id: D2
    description: "The fixture manifest root CMakeLists.txt rows match the committed 14-01 bytes and revision; the rights inventory has a rebound ORACLE row, an affirmative MIT row for the Last Blade driver test and a manifest self-row citing H1; both rights gates pass."
    requirement: CPU-01
    verification:
      - kind: integration
        ref: "public_content.validate_repository_inventory()"
        status: pass
      - kind: integration
        ref: "verify_playable.fixture_source_identity_errors(Path('.'), Path('.'), 'HEAD')"
        status: pass
    human_judgment: false
  - id: D3
    description: "All phase-14 receipts, ledgers, summaries and failed attempts are preserved under ignored build/phase14/; no mvs_qualify process remains; tracked phase-14 files and build/phase14 JSON receipts contain no absolute private path; no media binary is tracked."
    requirement: CPU-01
    verification:
      - kind: other
        ref: "path-free tracked evidence and media/process audit command"
        status: pass
    human_judgment: false

duration: 5min
completed: 2026-12-15
status: complete
---

# Phase 14 Plan 04: Regression, inventory and rights cascade Summary

**All owned-CPU, MVS qualification-tool and MOVEA.W/SUBA.L regression gates pass, both rights gates accept the rebound fixture manifest and inventory, and the phase-14 evidence tree is path-free and preserved.**

## Performance

- **Duration:** ~5 min
- **Started:** 2026-12-15T20:03:55Z
- **Completed:** 2026-12-15T20:08:54Z
- **Tasks:** 3/3
- **Files modified:** 3 tracked

## Accomplishments

- Ran the full `^owned_cpu_` suite (63/63 passing), the `^mvs_qualify_local_` set (3/3), the `owned_cpu_semantics` and four `suba_*` regression controls (5/5), and the owned-CPU inventory check (`PASS: 32 owned fields; 10 compiled source files; runtime mutable globals=0; callback owner mutation=0`).
- Rebound both root `CMakeLists.txt` rows in `tests/fixture/rights-manifest.json` to the committed `8910584f…` digest, 94,627 bytes and revision `837f568c` (the 14-01 driver CTest registration), committed as H1 `b9ea4d59`.
- Rebound the `tests/owned_cpu/ORACLE.md` row to `1919413a…`, 278,490 bytes and revision `39c92b9f`; added an affirmative MIT `test-tool` row for `tests/mvs/test_qualify_local_lastblad.py`; rebound the manifest self-row to `6af88f16…` and H1.
- Both rights gates pass: `validate_repository_inventory()` reports 126 items and `fixture_source_identity_errors(..., "HEAD")` returns no errors, with no waiver or relaxed row.
- Confirmed the recorded `MOVEA.W`/`SUBA.L` rows and tests are unchanged from HEAD; the known pre-existing isolated-preset `libretro_frontend_registration` failure and the `mvs_import_fuzz_corpus` timeout were recorded rather than treated as phase regressions.
- Preserved all 12 `build/phase14/*.json` receipts/ledgers/summaries, removed 19 regenerable `__pycache__` directories, and confirmed no `mvs_qualify` process remains, no media binary is tracked and the working tree contains only pre-existing unrelated changes.

## Task Commits

Each task was committed atomically:

1. **Task 14-04-01: Run the full owned-CPU, MVS and regression-control gates** - verification only; no tracked changes
2. **Task 14-04-02: Rebind the fixture manifest and rights inventory in cascade order** - `b9ea4d59` (chore, H1), `b6488721` (docs), `9bf26b93` (docs, gate correction)
3. **Task 14-04-03: Remove disposable output and audit private evidence** - `800957f7` (test, path-free fix), `403d728f` (docs, row refresh)

**Plan metadata:** SUMMARY/STATE/ROADMAP committed separately.

## Files Created/Modified

- `tests/fixture/rights-manifest.json` - both root `CMakeLists.txt` rows rebound to the committed phase-14 digest, byte count and revision.
- `docs/rights-inventory.md` - ORACLE row rebound; affirmative MIT row added for the Last Blade driver test; manifest self-row rebound to H1; test row digest/revision refreshed after the path-free fix.
- `tests/mvs/test_qualify_local_lastblad.py` - synthetic `/Users/...` negative-case literals replaced with a non-personal absolute path; refusal behavior unchanged.

Private ignored evidence (not tracked): all 12 files under `build/phase14/` (coverage summary, discovery summary, closed first-fault ledger, discovery rounds, final/prefix/control receipts) remain in place.

## Decisions Made

- The new test rights row cites the last-change commit rather than the adding commit because the fixture identity gate verifies the cited revision's blob against the recorded digest.
- The path-free audit treats absolute-path literals in negative tests as findings; the test now uses `/srv/...`, which still triggers the production `^/` refusal.
- Cleanup removed only regenerable `__pycache__`; no evidence file, schedule copy or receipt was deleted.
- The broad `^mvs_` selector and the full `owned-debug-isolated` preset were deliberately not used as gates, matching the plan's recorded limits.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 3 - Blocking] Rights row revision must hold the recorded bytes**
- **Found during:** Task 14-04-02, first rights-gate run
- **Issue:** The plan asked for the new test row's `source_revision` to be the commit that added the file (`837f568c`), but `fixture_source_identity_errors` requires the cited revision's blob to match the recorded digest. The file was later edited in `e66a22f4`.
- **Fix:** Cited `e66a22f4` (then `800957f7` after the path-free fix), re-committed the row, and re-ran both gates.
- **Files modified:** `docs/rights-inventory.md`
- **Verification:** `fixture_source_identity_errors` returns no errors; `validate_repository_inventory` passes 126 items.
- **Committed in:** `9bf26b93`, `403d728f`

**2. [Rule 3 - Blocking] Path-free audit rejected synthetic absolute-path test literals**
- **Found during:** Task 14-04-03, path-free scan
- **Issue:** `tests/mvs/test_qualify_local_lastblad.py` used `/Users/someone/private` in two negative tests, matching the audit's absolute-path regex.
- **Fix:** Replaced both literals with `/srv/someone/private`; the production `_contains_absolute_path` still matches the leading `/`, so both refusal tests still pass. Refreshed the inventory digest/revision for the changed file.
- **Files modified:** `tests/mvs/test_qualify_local_lastblad.py`, `docs/rights-inventory.md`
- **Verification:** `mvs_qualify_local_lastblad` passes; the path-free scan and both rights gates pass.
- **Committed in:** `800957f7`, `403d728f`

---

**Total deviations:** 2 auto-fixed (2 blocking)
**Impact on plan:** Both were required for the rights/path-free gates. No admitted row, CTest, acceptance criterion or evidence file was removed or relaxed.

## Issues Encountered

- The known pre-existing `libretro_frontend_registration` failure under `owned-debug-isolated` and the `mvs_import_fuzz_corpus` 180-second timeout were not run as phase gates; both are recorded here as limits rather than regressions. No attempt was made to "fix" them in this plan.

## Known Stubs

None.

## Threat Flags

None - the plan changed only rights/fixture records and a test literal; no new network, auth or filesystem trust boundary was introduced.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

- Phase 14's CPU/board coverage, inventory and public rights records are mutually consistent at `403d728f` (plus this metadata commit).
- CPU-01 is complete: all three titles reached 3600/3600 bounded native active frames, the ledger is closed, and the regression/inventory/rights cascade passes.
- Phase 15 can re-prove MSX/LB2 routes, state/continuation and isolation as regression controls before the official v0.4 release.
- `build/phase14/` remains the private path-free evidence tree; no task-owned process remains.

---
*Phase: 14-cpu-and-board-coverage-for-the-new-titles*
*Completed: 2026-12-15*

## Self-Check: PASSED

- Created files exist: `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/14-cpu-and-board-coverage-for-the-new-titles/14-04-SUMMARY.md`.
- Task commits are ancestors of HEAD: `b9ea4d59`, `b6488721`, `9bf26b93`, `800957f7`, `403d728f`.
- Verification: 63/63 owned-CPU, 3/3 MVS qualification-tool, 5/5 regression-control CTests and the inventory check pass; both rights gates pass; path-free/media/process audit passes.
