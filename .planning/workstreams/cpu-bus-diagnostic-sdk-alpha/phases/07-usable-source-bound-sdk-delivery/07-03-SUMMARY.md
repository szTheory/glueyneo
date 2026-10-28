---
phase: 07-usable-source-bound-sdk-delivery
plan: "03"
subsystem: testing
tags: [python, sdk-evidence, json-validation, tdd]
requires:
  - phase: 07-01
    provides: Source-bound SDK evidence identities and named control harness
provides:
  - Object-shape guards for matrix, identity, importer and fixture-manifest rows
  - Exact verifier inventory for every named evidence control
  - Stable row error documentation with canonical integer and frozen-receipt controls
affects: [07-04, 07-05, 07-08, EVID-06]
actuals:
  tokens: 14246
  tasks: 2
  commits: 5
plan_head_before: 82b5349a3ba675ab5f4a5b7e9d69494536f05ade
plan_head_after: 7e05283eb1b4e55ad70ac5fbdc92e215f865965c
tech-stack:
  added: []
  patterns:
    - Validate JSON collection row objects before sorting, lookup, hashing or scenario comparison
    - Keep stable collection-specific EvidenceError reasons and exact named verifier inventory
key-files:
  created: []
  modified:
    - tools/sdk_evidence.py
    - tests/sdk/test_evidence.py
    - tests/sdk/test_matrix_evidence.py
    - tools/verify_sdk.py
    - docs/evidence-schema.md
key-decisions:
  - Validate every collection member before operations that assume row fields, preserving existing container, order, cardinality and duplicate reasons.
  - Keep source sizes as exact positive JSON integers, without float coercion or a 2**53 limit; preserve the frozen SDK receipt bytes.
  - Bind every named evidence case to unique verifier test names and result IDs, failing on missing or duplicate inventory.
patterns-established:
  - Malformed rows report their documented EvidenceError reason through the actual validator entry point.
  - Canonical valid manifest bytes and retained historical evidence are checked as unchanged inputs.
requirements-completed: [EVID-06]
coverage:
  - id: D1
    description: Matrix, source, Unity, runtime artifact and importer row boundaries reject all JSON non-object forms with stable reasons and keep valid/order/duplicate controls.
    requirement: EVID-06
    verification:
      - kind: unit
        ref: "python3 tests/sdk/test_evidence.py --all (matrix, identity and importer named row controls)"
        status: pass
      - kind: unit
        ref: "python3 tests/sdk/test_matrix_evidence.py"
        status: pass
    human_judgment: false
  - id: D2
    description: Manifest source, dependency, dependency-file and fixture rows reject malformed members before unsafe operations and preserve collection-specific boundary reasons.
    requirement: EVID-06
    verification:
      - kind: unit
        ref: "python3 tests/sdk/test_evidence.py --all (manifest row, cardinality and exact-reason controls)"
        status: pass
    human_judgment: false
  - id: D3
    description: The verifier requires its exact unique control inventory; canonical size encoding and frozen evidence remain unchanged while erased failures still reject.
    requirement: EVID-06
    verification:
      - kind: unit
        ref: "tests/sdk/test_evidence.py#test_verifier_requires_exact_unique_case_inventory"
        status: pass
      - kind: integration
        ref: "python3 tools/verify_sdk.py --suite evidence"
        status: pass
    human_judgment: false
duration: 21min
completed: 2026-10-28
status: complete
---

# Phase 07 Plan 03: Evidence Row Validation Summary

**SDK evidence validators now reject malformed matrix, identity and fixture-manifest rows before row operations, with stable errors, exact integer encoding and a fail-closed named control inventory.**

## Performance

- **Duration:** 21 minutes (approximate active execution window)
- **Started:** 2026-10-28T15:43:00Z
- **Completed:** 2026-10-28T16:04:00Z
- **Tasks:** 2
- **Files modified:** 5

## Accomplishments

- Added guards before matrix, identity, importer and manifest row sorting, lookup and comparison. Every non-object JSON form, including boolean and fractional numbers, is exercised in singleton, homogeneous and mixed first/middle/last positions with exact error reasons.
- Preserved the existing empty, cardinality, ordering, duplicate and mismatch controls. Source-size canonicalization round-trips values around `2**53` exactly and rejects zero, negative, boolean and fractional values.
- Bound all 40 named evidence and baseline cases to unique verifier test names and case IDs. Added canonical input and frozen-receipt checks; the archived `evidence/sdk/verification.json` digest remains unchanged.
- Documented the stable row-error matrix and guard precedence in `docs/evidence-schema.md`.

## Task Commits

1. **Task 1: Reject malformed identity/matrix rows before unsafe operations** — `24550bbc` (RED tests), `ad4db5b0` (RED identity/importer expansion), `0c22e9d9` (implementation).
2. **Task 2: Cover manifest collections and bind the exact case inventory** — `e0f39419` (RED tests), `7e05283e` (implementation and schema documentation).

Plan metadata closeout is committed separately with this summary and active workstream state.

## Files Created/Modified

- `tools/sdk_evidence.py` — Pre-operation matrix, identity, importer and manifest collection guards with stable rejection reasons.
- `tests/sdk/test_evidence.py` — Named hostile row vectors, manifest cardinality controls, precision boundaries, canonical/frozen input and inventory controls.
- `tests/sdk/test_matrix_evidence.py` — Matrix aggregator row-shape and valid-order/duplicate controls.
- `tools/verify_sdk.py` — Exact all-case inventory checks and unique CTest/result ID enforcement.
- `docs/evidence-schema.md` — Row validation error matrix, precedence and integer-precision contract.

## Verification

- `python3 tests/sdk/test_evidence.py --all` — 40 named cases, 782 assertions, pass.
- `python3 tests/sdk/test_matrix_evidence.py` — 15 tests, pass.
- `python3 tools/verify_sdk.py --suite evidence` — 33 generated controls, 768 assertions, pass after Wave 2 source changes settled.
- `gsd-tools.cjs check tdd-red-evidence` accepted both task RED records as `RED_EVIDENCE_OK`; the implementation commits followed their failing target assertions.
- `git diff --check` — pass.

## Decisions Made

- Keep error reasons collection-specific and validate every member before any row operation that assumes object shape.
- Preserve arbitrary positive integer sizes exactly; reject non-integer and non-positive JSON values without introducing an upper size bound.
- Treat the verifier's test names, case keys and emitted result IDs as one exact inventory; missing or duplicate entries fail closed.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 2 - Missing critical validation] Reject duplicate Unity dependency file paths**
- **Found during:** Task 2 (manifest collection validation).
- **Issue:** Building the existing dependency inventory as a dictionary could collapse duplicate file paths and accept a repeated row.
- **Fix:** Check path uniqueness before comparing the dependency inventory; report `manifest-dependency`.
- **Files modified:** `tools/sdk_evidence.py`, `tests/sdk/test_evidence.py`.
- **Verification:** The named duplicate dependency-file control rejects, and the full evidence controls pass.
- **Committed in:** `7e05283e`.

**Total deviations:** 1 auto-fixed (Rule 2).
**Impact on plan:** The added guard closes a correctness gap in the exact pinned-file inventory; no schema version, dependency or historical receipt changed.

## Issues Encountered

- The initial RED runs exposed `AttributeError` during manifest row sorting and dependency/fixture member access, and showed the verifier had no exact inventory gate. The guards and inventory checks resolved those target failures.
- The first canonical-byte assertion assumed the newline was outside `canonical_bytes`; the existing helper already includes the final newline. The assertion now compares its output directly to the frozen manifest bytes.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

EVID-06 is complete. Phase 07 remains in progress; plan 07-04 is next. DOC-03 remains Pending until the later documentation and all-example coverage plan, as required by the active workstream decision.

---
*Phase: 07-usable-source-bound-sdk-delivery*
*Completed: 2026-10-28*

## Self-Check: PASSED

- All five owned implementation/test/documentation files and this summary exist.
- All five task commits are ancestors of the current HEAD.
- The changed-file stub-pattern scan found no TODO, FIXME, placeholder, skipped-test or unrun-verify entries.
