---
phase: 07-usable-source-bound-sdk-delivery
plan: "05"
subsystem: documentation
tags: [sdk, cmake, ctest, support-matrices, compatibility]
requires:
  - phase: 07-01
    provides: Installed SDK examples and source-bound build/consumer evidence
  - phase: 07-04
    provides: Installed sanitizer consumer controls and the pending Linux Clang lane
provides:
  - Runnable static/shared source-bound SDK entry guide with staged command verification
  - Separate package, native state, host persistence, and frontend operation evidence matrices
  - Exact compatibility, SRAM ownership, discard, and unresolved-work contracts with mutation checks
affects: [07-06, 07-07, 07-08, sdk-documentation, build-05]
actuals:
  tokens: 4210
  tasks: 2
  commits: 3
  plan_head_before: dd81af914ab8c86902bac63f48c078651114d4f2
  plan_head_after: 75fe018fc4c5dc93db8aa7c161f7b669097963f4
tech-stack:
  added: []
  patterns:
    - Execute exact delivered guide commands from staged static and shared package layouts with network access blocked.
    - Keep each support claim with its owner's source, build, platform, operation, and result identity.
key-files:
  created:
    - docs/sdk-examples.md
    - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/07-usable-source-bound-sdk-delivery/deferred-items.md
  modified:
    - README.md
    - CMakeLists.txt
    - tests/consumers/CMakeLists.txt
    - tests/consumers/check_package.py
    - tests/consumers/test_example_docs.py
    - docs/testing.md
    - docs/native-state.md
    - docs/native-save.md
    - docs/frontend-continuation.md
key-decisions:
  - Keep source provenance separate from package, ABI, GNST, replay, media, profile/configuration, and durable-save compatibility identities.
  - Preserve only observed support rows; the Linux Clang installed sanitizer result remains unknown and BUILD-05 pending.
  - Preserve the broad save-doc rights failure and defer full first-party fingerprint reconciliation to 07-07.
requirements-completed: [DOC-03]
coverage:
  - id: D1
    description: The staged static/shared SDK entry guide builds and runs continuation and persistence examples with explicit failure and ownership guidance.
    requirement: DOC-03
    verification:
      - kind: integration
        ref: "python3 tests/consumers/test_example_docs.py --mode commands (28 commands, 12 result records, 143 assertions)"
        status: pass
      - kind: integration
        ref: "python3 tests/consumers/check_package.py --case docs-readme (62 assertions); sdk-package-docs CTest registration (4 tests listed)"
        status: pass
    human_judgment: false
  - id: D2
    description: Four separately owned support matrices and independent compatibility/lifecycle contracts reject unsupported claims through mutations.
    requirement: DOC-03
    verification:
      - kind: unit
        ref: "python3 tests/consumers/test_example_docs.py --mode contracts (3/3 tests; 13 mutation controls)"
        status: pass
      - kind: unit
        ref: "python3 tests/consumers/test_exports.py (18/18 tests)"
        status: pass
    human_judgment: false
metrics:
  duration: 26min
  completed: 2026-10-28
  status: complete
---

# Phase 07 Plan 05: Usable Source-Bound SDK Delivery Summary

**A runnable SDK entry guide and four independently owned evidence matrices now constrain package, state, persistence, and frontend claims to observed identities.**

## Performance

- **Duration:** 26 minutes
- **Started:** 2026-10-28T16:42:41Z
- **Completed:** 2026-10-28T17:09:05Z
- **Tasks:** 2
- **Files modified:** 11

## Accomplishments

- Added a README-routed guide for staged static/shared builds, installed consumers, fresh-process continuation, portable state, host persistence, and explicit failure/discard handling. Its commands ran with blocked network access, exact shipped closure checks, and missing-helper/unsafe-slot controls.
- Added separate package, native `GNST`, native `GNSV` host-persistence, and pinned frontend operation matrices with exact source/artifact/platform/configuration identities and all five outcome states.
- Added independent package/ABI/format/replay/profile/media/durable-save identity contracts and mutations for package/SHA coupling, ownership, discard, SRAM rewind, unresolved work, and unsupported frontend operations.

## Task Commits

1. **Task 1 RED: executable guide regression** — `8bbe9e1a` (`test`)
2. **Task 1: runnable source-bound SDK guide** — `197810eb` (`docs`)
3. **Task 2: evidence matrices and safety contracts** — `75fe018f` (`docs`)

The plan commit count is measured from `dd81af914ab8c86902bac63f48c078651114d4f2`, the verified 07-04 closeout; a stale `.git` plan-start ledger was not used.

## Files Created/Modified

- `docs/sdk-examples.md`, `README.md` — entry guide and first-run link.
- `CMakeLists.txt`, `tests/consumers/CMakeLists.txt` — bounded CTest registration and source-tree fixture/example lookup for the exact documented consumer command.
- `tests/consumers/check_package.py`, `tests/consumers/test_example_docs.py` — staged documentation closure, exact command execution, support matrix and mutation contracts.
- `docs/testing.md`, `docs/native-state.md`, `docs/native-save.md`, `docs/frontend-continuation.md` — separate support and compatibility owners.
- `deferred-items.md` — preserved broad rights-provenance observation for 07-07 reconciliation.

## Decisions Made

- Local guide success describes the exact staged AppleClang run; it does not imply a hosted Linux sanitizer result or broaden v0.2.1's diagnostic-only package claim.
- Package release, public ABI, `GNST`, replay, profile/configuration, normalized media, and `durable_save_id` remain independently governed identities. Source hashes are provenance, not import gates.
- Full historical SRAM rewind is reserved for explicit older `GNST` restore. Host ACK does not rewind guest SRAM; discard does not ACK or flush; unresolved receipts block the listed transitions.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 3 - Blocking] Made the source-tree guide command resolve its example and fixture closure.**

- **Found during:** Task 1 command verification.
- **Issue:** The exact documented `cmake -S tests/consumers` command could not see examples and fixture sources when run from a source checkout because the staged layout and source-tree layout differ.
- **Fix:** `tests/consumers/CMakeLists.txt` now selects the staged local paths when present and otherwise resolves the existing source-tree example and fixture paths.
- **Files modified:** `tests/consumers/CMakeLists.txt`.
- **Verification:** `python3 tests/consumers/test_example_docs.py --mode commands` passed for static and shared variants.
- **Committed in:** `197810eb`.

**2. [Rule 3 - Blocking] Used the native-save owner documentation checker independently of the stale cross-phase rights aggregate.**

- **Found during:** Task 2 contract verification.
- **Issue:** `tools/verify_sdk.py::_portable_save_docs_counts()` fails first on the stale `CMakeLists.txt` fingerprint in the Phase 06 rights manifest; temporarily rebinding that row exposed an already-stale `include/glueyneo/glueyneo.h` fingerprint.
- **Fix:** Kept the rights manifest and broad validator unchanged, ran `check_save_contract_docs()` directly with the exact existing native-save documentation contract, and logged the full inventory reconciliation for 07-07.
- **Files modified:** `tests/consumers/test_example_docs.py`, `deferred-items.md`.
- **Verification:** The focused `--mode contracts` owner checks pass; the broader failure remains preserved and is not reported as passing.
- **Committed in:** `75fe018f`.

**Total deviations:** 2 blocking adaptations. Both were limited to making the planned guide and matrix checks executable while preserving existing rights and support limits.

## Issues Encountered

- The stale Phase 06 first-party rights fingerprints prevent the broad save-doc aggregate from passing after the required Phase 07 CMake registration. No manifest rows were changed. The exact observation and next required reconciliation are recorded in `deferred-items.md` for 07-07.
- No stubs or placeholders were found in the created or modified plan files.

## Verification

- `python3 tests/consumers/test_example_docs.py --mode commands` — pass; 28 commands, 12 result records, 143 assertions, including static/shared staged layouts and negative controls.
- `python3 tests/consumers/check_package.py --case docs-readme` — pass; 62 assertions.
- `cmake -S . -B /tmp/glueyneo-07-05-registration ... && ctest ... -N -L sdk-package-docs --no-tests=error` — pass; four registered tests listed, including `sdk_example_docs`.
- `python3 tests/consumers/test_example_docs.py --mode contracts` — pass; 3/3 tests and 13 mutation controls.
- `python3 tests/consumers/test_exports.py` — pass; 18/18 tests.
- Local AppleClang 21 arm64 ASan+UBSan and TSan evidence remains as recorded in 07-04; the Linux Clang hosted sanitizer row is `unknown` and **BUILD-05 remains pending** until its exact hosted result in 07-08.

## Next Phase Readiness

Plan 07-05 is complete. Phase 07 remains in progress; subsequent plans were not started here. BUILD-05 is a machine-automatable hosted evidence dependency, not a user UAT request.

## Self-Check: PASSED

- Summary, guide, support-matrix documents, consumer validators, and required CMake files exist.
- Task commits `8bbe9e1a`, `197810eb`, and `75fe018f` are ancestors of the current HEAD.
