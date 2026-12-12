---
phase: 08-zip-and-bios-first-play
plan: "11"
subsystem: testing
tags: [node-test, python-unittest, prohibition-enforcement, synthetic-fixtures, zip, firmware]

# Dependency graph
requires:
  - phase: 08-09
    provides: ZIP recovery and interruption contracts used by the content-aware controls.
  - phase: 08-10
    provides: Runner observation contracts used by the same-run ZIP and sound controls.
provides:
  - Five isolated Node test targets, each bound to one Phase 08 prohibition.
  - A Python owner with production-validator checks, paired synthetic subjects, and cross-target mutation controls.
affects: [08-12, 08-13, phase-08-verification]

# Actuals (#2632), measured on the estimate's chars/4 scale over the realized plan diff.
actuals:
  tokens: 8340
  tasks: 2
  commits: 5
commits: 5
plan_head_before: 4f80a04739c7a333c3dcb615d6cbfb3be26d695e
plan_head_after: 87aea3b680ba3cc94e68538bcbdca942612ea7ca

# Tech tracking
tech-stack:
  added: []
  patterns:
    - Node built-in tests invoke a bounded Python evaluator with argument arrays and no shell.
    - Each adapter hardcodes one mapped subject key and registers exactly one semantic test.
key-files:
  created:
    - tests/workflow/phase08-prohibition-scope.test.cjs
    - tests/workflow/phase08-prohibition-privacy.test.cjs
    - tests/workflow/phase08-prohibition-firmware.test.cjs
    - tests/workflow/phase08-prohibition-actual-zip.test.cjs
    - tests/workflow/phase08-prohibition-publication.test.cjs
    - tests/workflow/test_phase08_prohibitions.py
    - tests/workflow/fixtures/phase08-prohibitions-clean.json
    - tests/workflow/fixtures/phase08-prohibitions-violation.json
  modified: []
key-decisions:
  - Keep all five enforcement targets independent so one prohibition's failure cannot satisfy another target's fail-first evidence.
  - Reuse the production documentation, privacy, firmware-import, ZIP-recovery, and delivery validators behind one Python owner.
  - Keep both subject maps synthetic and leave original plan projection wiring to 08-12.
  - Preserve actual ZIP acceptance, public delivery, and all six allocated requirements as pending evidence.
patterns-established:
  - Each target accepts only its hardcoded key from a finite subject map and validates evaluator identity before test registration.
  - Cross-key mutation controls prove that a foreign prohibition violation keeps the selected target green.

requirements-covered: [LOAD-01, LOAD-03, LOAD-04, PLAY-01, DEL-07, DOC-04]
requirements-completed: []

coverage:
  - id: D1
    description: Five isolated prohibition targets use paired synthetic subjects and independent mutation controls.
    verification:
      - kind: unit
        ref: "node --test tests/workflow/phase08-prohibition-*.test.cjs (five explicit targets)"
        status: pass
      - kind: unit
        ref: "tests/workflow/test_phase08_prohibitions.py#test_prohibition_targets_are_isolated"
        status: pass
      - kind: integration
        ref: "gsd-tools check prohibition-enforcement (five temporary direct descriptors)"
        status: pass
    human_judgment: false

duration: 14m
completed: 2026-10-31
status: complete
---

# Phase 08 Plan 11: ZIP and BIOS First Play Summary

**Five isolated Node targets now bind each ZIP/BIOS prohibition to a content-aware Python check and paired synthetic controls.**

## Performance

- **Duration:** 14 minutes
- **Started:** 2026-10-31T15:52:04Z
- **Completed:** 2026-10-31T16:05:46Z
- **Tasks:** 2
- **Files modified:** 8 planned test and fixture paths

## Accomplishments

- Added five single-test Node adapters for bounded scope, privacy, firmware selection, actual ZIP evidence, and publication status.
- Reused the existing production validators and test helpers through a Python owner that evaluates only the selected subject.
- Added clean and violation subject maps plus controls showing all five foreign-key mutations remain green on another target.
- Verified all five installed direct descriptors independently: each was located, passed on its clean fixture, and proved fail-first with its own violation fixture.
- Kept projection metadata, actual frontend acceptance, qualifying publication, and requirement admission outside this plan.

## Task Commits

1. **Task 1 RED:** `0c93ddbc` — `test(08-11): add failing bounded-scope prohibition check`
2. **Task 1 GREEN:** `5596d97c` — `feat(08-11): add content-aware prohibition evaluators`
3. **Task 2 RED:** `9523c5d6` — `test(08-11): assert prohibition target isolation`
4. **Task 2 GREEN:** `baf0f3dd` — `feat(08-11): add isolated prohibition adapters`

**Plan metadata:** `87aea3b6` — `docs(08-11): complete prohibition enforcement plan`

## Test Results

- Tracer target: Node `1/1` passed; the six explicit Python owner cases passed with no skips.
- Full Task 2 command: all five Node targets passed (`5/5`); the two explicit Python isolation and malformed-subject cases passed with no skips.
- Installed direct-descriptor enforcement: all five targets returned green with `located=true`, `failFirst=true`, `passed=true`, and `failFirstProof=violation-fixture`.
- The RED evidence classifier accepted both named failures: Task 1's bounded-compatibility assertion and Task 2's explicit missing-target assertion (`RED_EVIDENCE_OK`).
- No RetroArch, focus, input, gameplay, shipping, or publication action was performed.

## Files Created

- `tests/workflow/phase08-prohibition-scope.test.cjs` — bounded compatibility target.
- `tests/workflow/phase08-prohibition-privacy.test.cjs` — public output privacy target.
- `tests/workflow/phase08-prohibition-firmware.test.cjs` — explicit firmware target.
- `tests/workflow/phase08-prohibition-actual-zip.test.cjs` — same-run actual ZIP evidence target.
- `tests/workflow/phase08-prohibition-publication.test.cjs` — staging versus publication target.
- `tests/workflow/test_phase08_prohibitions.py` — content-aware owners and isolation controls.
- `tests/workflow/fixtures/phase08-prohibitions-clean.json` — synthetic clean subjects.
- `tests/workflow/fixtures/phase08-prohibitions-violation.json` — synthetic violating subjects.

## Decisions Made

- Each Node target uses its own hardcoded key, exact named test, bounded subprocess, finite evaluator outcome, and setup-error checks.
- The fixtures contain synthetic evidence only; they do not include commercial ROMs, firmware, private captures, or real identities.
- The six requirements are covered by this plan's enforcement infrastructure but remain incomplete until separate current acceptance evidence is recorded.
- 08-12 remains responsible for wiring the original prohibition projections; 08-13 remains responsible for recurring registration and current-source rights checks.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 2 - Missing critical test behavior] Make a missing adapter fail as a named isolation assertion**
- **Found during:** Task 2 RED evidence
- **Issue:** The prewritten isolation test called `read_text()` on each target directly, so the not-yet-created adapters raised `FileNotFoundError` instead of a named assertion that could establish valid semantic RED evidence.
- **Fix:** Added an explicit target-file assertion before reading the file, keeping setup failures distinct from the selected isolation test failure.
- **Files modified:** `tests/workflow/test_phase08_prohibitions.py`
- **Verification:** GSD classified the missing-target assertion as `RED_EVIDENCE_OK`; the exact Task 2 green command then passed the five Node targets and both Python controls.
- **Committed in:** `9523c5d6` (Task 2 RED commit)

**Total deviations:** 1 auto-fixed (Rule 2)
**Impact on plan:** The correction stayed within the eight declared paths and made missing-target evidence fail closed. Original projections and runtime code were unchanged.

## Issues Encountered

- The first Task 1 RED attempt failed during evaluator setup because its Python import path did not include the repository tools. The import path was corrected, the invalid attempt was retained as local ignored evidence, and the named semantic RED was rerun and accepted by the GSD classifier.
- The first Task 1 GREEN run exposed three mutation-control mismatches with existing helpers: the incompatible SM1 control needed the helper's unsupported-size input, the stale-identity mutation needed a distinct retry-child identity, and the temporary receipt root needed symlink resolution. Those controls were aligned with their production validators, after which the exact tracer verification passed.
- The post-commit tracer feedback command was rerun after Task 2 had started rather than at the Task 1 boundary. Its exact Node/Python verification passed before plan closure; all five installed descriptor controls also passed.
- The literal `placeholder` segment in the violation fixture is a synthetic personal-path sentinel for the privacy detector, not an implementation stub.

## User Setup Required

None — no external service or runtime configuration is needed.

## Next Phase Readiness

Plan 08-11 is complete, but Phase 08 is not. 08-12 can now wire these isolated targets into the original prohibition projections. 08-06's actual ZIP scene, sound, notification, retry, sentinel, and memory acceptance remains under GUIHOLD; publication and anonymous-download proof remain pending. All six allocated requirements stay Pending.

Recommended next command: `$gsd-execute-phase 08 --wave 10 --ws cpu-bus-diagnostic-sdk-alpha`.

## Self-Check: PASSED

The summary exists and all four Task commits are ancestors of the plan's recorded head.

---
*Phase: 08-zip-and-bios-first-play*
*Completed: 2026-10-31*
