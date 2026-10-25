---
phase: 05-selected-mvs-boot
plan: "01"
subsystem: mvs-diagnostics
tags: [C17, CMake, CTest, Python, MVS]
requires:
  - phase: 04-public-playable-tracer
    provides:
      - Owned C17 core and bounded synthetic MVS test infrastructure
provides:
  - Per-instance first main-or-sound failure detail with exact typed tuple validation
  - Separate bounded local diagnostic reports and privacy-filtered public projection
  - Ordinary incremental owned-debug qualification runs with time and output bounds
affects: [05-02-selected-game-execution, local-mvs-diagnostics, phase-05-verification]
actuals:
  tokens: 28731
  tasks: 3
  commits: 7
  plan_head_before: dc63be84f9491dee0cb4ecde2ce08ba08431e608
  plan_head_after: 321a50ef9f9dd6ede97bc2deae6f3583548fdb2e
tech-stack:
  added: []
  patterns:
    - Exact component-stage-reason-site-cause-status and bus-detail validation at native and Python boundaries
    - Bounded invocation-specific local reports published atomically without overwriting earlier evidence
key-files:
  created: []
  modified:
    - src/sdk_private.h
    - src/instance.c
    - src/mvs/mvs_bus.c
    - tools/mvs/mvs_qualify.c
    - tools/mvs/qualify_local_boot.py
    - tests/mvs/qualification_failure_driver.c
    - tests/mvs/test_mvs_qualification.py
    - docs/mvs-media.md
key-decisions:
  - "Keep the historical selected-game main-fault access and cause unknown until a new observation establishes them."
  - "Keep detailed native fields in ignored local reports; expose only finite generic diagnosis tokens through public_result."
  - "Use the owned-debug incremental build and explicit build, import, guest, output, and report bounds for ordinary local diagnosis."
requirements-completed: [MEDIA-02]
coverage:
  - id: D1
    description: "The first main or sound native failure is retained per instance with explicit validity, ordered precedence, reset, and isolation behavior."
    verification:
      - kind: integration
        ref: "ctest --preset owned-debug -R '^(mvs_failure_diagnostics|mvs_media_contract)$' --output-on-failure --no-tests=error"
        status: pass
    human_judgment: false
  - id: D2
    description: "Malformed or contradictory private details are rejected before the generic public diagnostic projection."
    verification:
      - kind: unit
        ref: "tests/mvs/test_mvs_qualification.py#test_native_failure_schema_rejects_empty_extra_and_invalid_tokens"
        status: pass
      - kind: unit
        ref: "tests/mvs/test_mvs_qualification.py#test_public_failure_projection_removes_private_execution_detail"
        status: pass
    human_judgment: false
  - id: D3
    description: "The maintained local runner performs bounded ordinary development attempts and retains invocation-specific failure evidence."
    verification:
      - kind: integration
        ref: "ctest --preset owned-debug -R '^(mvs_import_contract|mvs_import_mutation)$' --output-on-failure --no-tests=error"
        status: pass
      - kind: other
        ref: "python3 tools/mvs/qualify_local_boot.py --check-fresh"
        status: pass
    human_judgment: false
duration: 46m
completed: 2026-10-19
status: complete
---

# Phase 05 Plan 01: Selected MVS Boot Summary

**Typed first-failure diagnostics now survive native capture and safe projection, while the local selected-media runner preserves bounded, invocation-specific reports.**

## Performance

- **Duration:** 46m
- **Started:** 2026-10-18T23:39:18Z (execution-state timestamp)
- **Completed:** 2026-10-19T00:20:05Z (verified source commit)
- **Tasks:** 3/3
- **Files modified:** 8
- **Tested source identity:** `321a50ef9f9dd6ede97bc2deae6f3583548fdb2e` (plan base `dc63be84f9491dee0cb4ecde2e08ba08431e608`)
- **Measured diff:** 114,925 characters / 4 = 28,731 actual tokens; 7 commits from the plan ledger.

## Accomplishments

- Main, sound, board, and timing failures retain per-instance, first-event diagnostics with explicit unknown values and exact component/stage/reason/site/cause/status and bus-operation relationships.
- Native output and the Python sanitizer reject contradictory tuples, invalid scalar types and ranges, extra fields, and private text; the generic public projection omits cycle, instruction, PC, opcode, bus and identity details.
- The local wrapper uses an ordinary incremental `owned-debug` build, checks executable identity, bounds host time and output, and preserves private failure/interruption reports with unique names and atomic no-overwrite publication.
- The executed-opcode validity bit now stays true for opcode `0x0000` when an instruction completed.
- Current documentation explains the command, limits, local/private fields, public projection, uncertainty and unsupported acceptance boundary.

## Task Commits

1. **Task 1: Capture typed first main and sound failures** — `3fe0c08` (RED tests), `7f8fb1a` (implementation).
2. **Task 2: Prove precedence, reset and isolation** — `93d7863` (RED tests), `db297f9` (implementation).
3. **Task 3: Keep bounded local diagnosis usable** — `7a857c4` and `bb90e59` (RED tests), `321a50e` (implementation and docs).

The plan ledger measures 7 commits from `dc63be84f9491dee0cb4ecde2e08ba08431e608` through tested commit `321a50ef9f9dd6ede97bc2deae6f3583548fdb2e`. The separate summary/state/roadmap metadata commit follows this summary.

## Files Created/Modified

- `src/sdk_private.h`, `src/instance.c`, and `src/mvs/mvs_bus.c` — private failure fields, capture, first-event ownership, and sound cause/status propagation.
- `tools/mvs/mvs_qualify.c` and `tools/mvs/qualify_local_boot.py` — native and Python exact tuple validation, safe public projection, bounded invocations and durable local reports.
- `tests/mvs/qualification_failure_driver.c` and `tests/mvs/test_mvs_qualification.py` — synthetic precedence, reset, isolation, privacy, timeout, concurrency, and zero-opcode regressions.
- `docs/mvs-media.md` — maintained local command, resource bounds, privacy and uncertainty contract.

## TDD Evidence

- Task 1 RED is recorded in ignored `local/qualification/05-01-01-red.json`; `check tdd-red-evidence` returned `RED_EVIDENCE_OK`, and the named main/sound detail test failed on the planned missing fields. Its GREEN implementation is `7f8fb1a`.
- Task 2 RED is recorded in ignored `local/qualification/05-01-02-red.json`; the named precedence test failed because the main-first competing case was not implemented. Its GREEN implementation is `db297f9`.
- Task 3 RED is recorded in ignored `local/qualification/05-01-03-red.json`; the target freshness test showed that the old implementation removed existing binaries before its mocked build. Its GREEN implementation is `321a50e`.
- The review regressions were also run RED before implementation: the 11-test failure suite reported five planned assertion failures across contradictory tuples and zero-opcode validity. After the fix, `mvs_failure_diagnostics` passed. The independent code-review re-review found no remaining findings.

## Automated Validation

On tested source identity `321a50e`:

- `cmake --build --preset owned-debug` — passed; Ninja reported no remaining work on the final post-commit run.
- `ctest --preset owned-debug -R '^(mvs_failure_diagnostics|mvs_import_contract|mvs_import_mutation)$' --output-on-failure --no-tests=error` — 3/3 tests passed.
- `ctest --preset owned-debug -R '^mvs_media_contract$' --output-on-failure --no-tests=error` — 1/1 test passed.
- `python3 tools/mvs/qualify_local_boot.py --check-fresh` — printed `qualifier fresh`; this checked tool identity and did not import media or run a guest.
- `git diff --check` — passed.

The first compile after tuple-validation edits caught a `-Wlogical-op-parentheses` warning promoted to an error; grouping the status alternatives fixed it, and the build plus all scoped tests then passed. Task 3's recorded RED and the review RED failures were expected test-first failures, not skipped tests. No selected commercial game or frontend execution was part of this plan.

## Threat Coverage

| Threat | Coverage in this plan |
| --- | --- |
| T-05-157 — tampering with first-failure ownership | First-event orderings, reset, unload/reload and distinguishable instance isolation tests; exact native tuple validation. |
| T-05-158 — information disclosure through diagnostics | Hostile token/text tests and a separate finite public projection; detailed values remain in ignored local output. |
| T-05-159 — denial of service in local diagnosis | Build/import/native timeouts, bounded output and reports, interruption receipts, distinct concurrent outputs and immutable-input checks. |

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 2 — Missing critical correctness] Reject contradictory native failure tuples**
- **Found during:** Independent review after Task 3.
- **Issue:** Scalar-valid records could combine incompatible stage, site, status and bus details and still reach the public projection.
- **Fix:** Added matching tuple validation to the native formatter and Python sanitizer, with synthetic malformed-record regressions.
- **Files modified:** `tools/mvs/mvs_qualify.c`, `tools/mvs/qualify_local_boot.py`, `tests/mvs/test_mvs_qualification.py`.
- **Verification:** Failure suite and the exact scoped CTest group passed; independent re-review found no further issues.
- **Committed in:** `321a50e`.

**2. [Rule 1 — Bug] Preserve zero-valued executed opcode validity**
- **Found during:** Independent review after Task 3.
- **Issue:** The record inferred opcode validity from nonzero opcode value, although `0x0000` is a supported instruction and one instruction had completed.
- **Fix:** Set opcode validity from completed-instruction evidence and test a synthetic main BIOS containing `0x0000`.
- **Files modified:** `src/instance.c`, `tests/mvs/test_mvs_qualification.py`.
- **Verification:** Synthetic zero-opcode failure test passed in `mvs_failure_diagnostics`.
- **Committed in:** `321a50e`.

**Total deviations:** 2 correctness fixes discovered during independent review. Both directly strengthen planned diagnostic integrity and stay within plan scope.

## Issues Encountered

The first compile of the new native tuple checks failed under `-Werror` because one boolean expression needed explicit parentheses. That was fixed immediately; the final build and four required MVS CTest targets pass. No auth gates, skipped tests or unrun plan verifications remain.

## User Setup Required

None.

## Requirements and Next Plan Readiness

MEDIA-02 remains complete. MEDIA-04 and GAME-02 remain pending; this plan delivered diagnosis and runner infrastructure without selected-game or frontend acceptance. Plan 05-01 is complete, while Phase 05 remains incomplete with plans 05-02 through 05-04 outstanding. Do not interpret these synthetic diagnostics as selected-title compatibility evidence.

---
*Phase: 05-selected-mvs-boot*
*Completed: 2026-10-19*

## Self-Check: PASSED

All eight changed source/test/documentation files and this summary exist, and all seven task commits are ancestors of tested source commit `321a50e`.
