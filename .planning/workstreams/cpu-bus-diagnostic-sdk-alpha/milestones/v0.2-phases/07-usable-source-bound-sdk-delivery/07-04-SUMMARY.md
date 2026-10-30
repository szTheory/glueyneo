---
phase: 07-usable-source-bound-sdk-delivery
plan: "04"
subsystem: testing
tags: [cmake, sanitizer, installed-consumers, clang]
requires:
  - phase: 07-02
    provides: Relocated installed package consumer controls and public fixture workload
  - phase: 07-03
    provides: Exact source-bound evidence inventory and row validation
provides:
  - Instrumented static SDK exports only sanitizer runtime final-link usage
  - Relocated C17 and C++17 sanitizer consumers with removed-usage negative controls
  - Exact ASan+UBSan, TSan and ordinary NONE installed-consumer evidence
affects: [07-05, BUILD-05, linux-clang-sanitizer]
actuals:
  tokens: 19988
  tasks: 2
  commits: 3
plan_head_before: feffce1f6542a9ea304abb330c72072f230cfd52
plan_head_after: 239bbf40d4ec79954801bdff53a7d305795e0610
tech-stack:
  added: []
  patterns:
    - Propagate only the selected sanitizer runtime link option from instrumented static exports; keep instrumentation and policy flags private.
    - Require distinct build prefixes and exact positive installed consumer inventories per sanitizer mode.
key-files:
  created:
    - tests/consumers/sanitizer_runtime.cpp
  modified:
    - CMakeLists.txt
    - tests/consumers/CMakeLists.txt
    - tests/sdk/controls.py
    - tests/consumers/test_exports.py
    - tools/verify_sdk.py
    - docs/testing.md
    - .github/workflows/ci.yml
key-decisions:
  - Keep sanitizer interface usage conditional on an instrumented static package; ordinary NONE packages remain clean.
  - Reuse the existing linux-clang-sanitizer CI lane and require both installed modes there; local AppleClang evidence does not substitute for Linux.
  - Keep instrumented shared package behavior outside this plan's support claim.
patterns-established:
  - Installed sanitizer claims require relocated final C and C++ links and workloads, not archive creation or header smoke tests.
  - A copied install with only exported runtime usage removed must fail both language links on sanitizer runtime references.
requirements-completed: []
coverage:
  - id: D1
    description: Instrumented static packages deliver runtime-only sanitizer link usage to relocated C17 and C++17 consumers without consumer compile instrumentation.
    verification:
      - kind: integration
        ref: "python3 tools/verify_sdk.py --suite sanitizer (AppleClang installed C/C++ routes)"
        status: pass
    human_judgment: false
  - id: D2
    description: Ordinary NONE static/shared installs remain uninstrumented, and removing runtime usage makes both instrumented consumer links fail for the expected symbols.
    verification:
      - kind: integration
        ref: "python3 tools/verify_sdk.py --suite sanitizer (ordinary NONE and removed-runtime controls)"
        status: pass
      - kind: integration
        ref: "python3 tests/consumers/check_package.py --suite consumers"
        status: pass
      - kind: integration
        ref: "python3 tests/consumers/check_package.py --suite docs"
        status: pass
    human_judgment: false
  - id: D3
    description: The named Linux Clang CI lane establishes required ASan+UBSan and TSan installed C/C++ results.
    requirement: BUILD-05
    verification:
      - kind: integration
        ref: "python3 tools/verify_sdk.py --suite sanitizer --lane linux-clang-sanitizer"
        status: unknown
    human_judgment: true
    rationale: The named Linux Clang runner was not available in this local execution; AppleClang results cannot establish its required capability.
duration: 37min
completed: 2026-10-28
status: complete
---

# Phase 07 Plan 04: Installed Sanitizer Consumer Summary

**Instrumented static SDKs now export only runtime link selection, with relocated C/C++ sanitizer consumers and exact per-mode evidence enforcement.**

## Performance

- **Duration:** 37 minutes (approximate active execution window)
- **Started:** 2026-10-28T16:04:00Z
- **Completed:** 2026-10-28T16:41:00Z
- **Tasks:** 2
- **Files modified:** 8

## Accomplishments

- Added a separate C++17 loaded-media consumer and verified relocated C17/C++17 static consumers link and run through the installed target's sanitizer runtime usage, without handwritten consumer flags.
- Added ASan+UBSan and TSan controls with isolated prefixes, per-case compiler/linker/platform identity, denominators and outcomes. Each mode also verifies ordinary NONE static/shared consumers and a removed-runtime-usage control that fails both language links for sanitizer symbols.
- Bound the exact two-mode/four-case inventory into `verify_sdk.py` and the existing named Linux Clang sanitizer lane. Updated the testing contract while leaving Linux capability pending.

## Task Commits

1. **Task 1: Link and run instrumented installed C and C++ chip consumers** — `9941e0e8` (RED tests), `21e6d4bd` (implementation).
2. **Task 2: Preserve NONE, qualify separate sanitizer modes and wire exact evidence** — `239bbf40` (implementation and evidence controls).

Plan metadata closeout is committed separately with this summary and active workstream state.

## Files Created/Modified

- `CMakeLists.txt` — Conditional static sanitizer runtime link interface; private compile and policy flags remain private.
- `tests/consumers/CMakeLists.txt` — Distinct loaded C++ consumer and source-aware optional consumer targets.
- `tests/consumers/sanitizer_runtime.cpp` — C++17 public-media workload with output parity checks.
- `tests/sdk/controls.py` — Relocated instrumented and NONE consumer builds, runs, negative control, and exact case records.
- `tests/consumers/test_exports.py` — Runtime-only export and inventory boundary regressions.
- `tools/verify_sdk.py` — Exact installed sanitizer evidence validation and lane aggregation.
- `docs/testing.md` — Conditional export contract, measured local rows and limitations.
- `.github/workflows/ci.yml` — Clarified the existing lane's installed-consumer verification step.

## Verification

- Task 1 RED evidence failed at C/C++ final links before the runtime usage fix; the post-commit tracer rerun passed 15 export tests and the installed ASan+UBSan route.
- Task 2 RED evidence failed because the exact installed inventory validator was absent; `check tdd-red-evidence` accepted both task RED records.
- `python3 tests/consumers/test_exports.py` — 18 tests passed; `python3 -m py_compile tests/sdk/controls.py tools/verify_sdk.py` passed.
- `python3 tools/verify_sdk.py --suite sanitizer` — passed on AppleClang 21.0.0.21000101, Debug, arm64 / Darwin 25.6.0. Existing ASan+UBSan tests passed 13/13 (579,607 assertions); TSan passed 3/3 (97 assertions). Installed controls passed 8/8 rows and 316 assertions (4 cases / 158 assertions per mode). Aggregate: 26 cases and 580,020 assertions. The current report is bound to revision `239bbf40d4ec79954801bdff53a7d305795e0610` and relevant source hash `ff93a3020178fe885829f8ff7333af2c1c881d50791c8cbd6ec0719d403b8e88`.
- `python3 tests/consumers/check_package.py --suite consumers` — 3/3 tests passed, including relocated static/shared C/C++ consumers.
- `python3 tests/consumers/check_package.py --suite docs` — 3/3 tests passed, including static/shared compiled examples and README links/commands.
- `git diff --check` — passed. Host process-memory sampling remains explicitly unsupported because process listing is denied.

## Decisions Made

- Keep ordinary NONE static/shared target exports free of sanitizer flags and keep the selected sanitizer runtime option conditional on the instrumented static target.
- Treat the existing named Linux Clang job as the required BUILD-05 support anchor; do not infer Linux support from local AppleClang results.
- Do not qualify instrumented shared package behavior or runtime redistribution.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 3 - Blocking issue] Make staged consumer targets conditional on their source files**
- **Found during:** Task 2 package/docs regression.
- **Issue:** The docs-only package stage omits the continuation and persistence source files, while the shared consumer CMake project declared those targets unconditionally; the first docs-suite run failed at configure time.
- **Fix:** Declare optional continuation, persistence and loaded-media C++ targets only when their source files are present. Full consumer stages still include and build their targets.
- **Files modified:** `tests/consumers/CMakeLists.txt`.
- **Verification:** Re-ran consumers and docs package suites; each passed 3/3. The failed initial docs-stage run is retained in the execution log.
- **Committed in:** `239bbf40`.

**Total deviations:** 1 auto-fixed (Rule 3 - blocking issue).
**Impact on plan:** The fix lets minimal documentation/package staging configure while retaining the full installed consumer matrix when sources are supplied.

## Issues Encountered

- The per-plan ledger file contained a stale 07-03 base (`cc4aa4e3`). It was corrected to the verified 07-04 start revision `feffce1f`; measured plan commits are three task commits.
- The named Linux Clang lane was not run locally. BUILD-05 remains pending until that lane provides current-source passing results; DOC-03 remains pending and was outside this plan.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

Plan 07-04 execution is complete, but Phase 07 remains incomplete. The named Linux Clang sanitizer lane still needs to establish BUILD-05; DOC-03 remains pending. Plan 07-05 remains the next phase plan after the user continues the workflow.

---
*Phase: 07-usable-source-bound-sdk-delivery*
*Completed: 2026-10-28*

## Self-Check: PASSED

- Summary and all eight declared task artifacts exist.
- Task commits `9941e0e8`, `21e6d4bd` and `239bbf40` are ancestors of the plan head.
- The measured plan ledger spans `feffce1f6542a9ea304abb330c72072f230cfd52` to `239bbf40d4ec79954801bdff53a7d305795e0610`, counting three task commits.
