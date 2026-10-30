---
phase: 07-usable-source-bound-sdk-delivery
plan: "02"
subsystem: persistence
tags: [C17, installed-SDK, native-save, APFS, CMake, CTest]
requires:
  - phase: 07-01
    provides: Relocated installed-consumer and public recipe staging patterns
provides:
  - Installed portable C17 persistence sample with fresh-process public guest-consumption proof
  - Provenance-tracked sample-owned Darwin/APFS writer with explicit reopen and discard paths
  - Recurring static, shared and writer-fault CTest acceptance routes
affects: [07-03, 07-04, 07-05, DOC-03]
actuals:
  tokens: 27597
  tasks: 3
  commits: 6
plan_head_before: 01a067ba55b97fdef00ab8fca6b10dcde91dd5b6
plan_head_after: 0db8a58286b412c3fb7f523238a69fad30ecffd4
tech-stack:
  added: []
  patterns:
    - Sample-local audited copy retains source revision, MIT origin, owner and drift-review responsibility
    - Portable native-save outcomes remain distinct from qualified host-file publication outcomes
    - Installed consumers run from copied source and relocated package trees with bounded child output and deadlines
key-files:
  created:
    - examples/persistence.c
    - examples/persistence_host.c
    - examples/persistence_host.h
    - tests/fixture/public_persistence_guest.c
  modified:
    - tests/consumers/CMakeLists.txt
    - tests/consumers/check_package.py
    - tests/consumers/test_persistence_install.py
    - CMakeLists.txt
key-decisions:
  - Keep the accepted shared writer unchanged and own the documented copy in the installed sample.
  - Emit separate portable and host persistence result rows; only verified Darwin/APFS publication can claim a durable host-file commit.
  - Keep DOC-03 Pending until its documentation and all-example coverage is complete in later Phase 07 work.
patterns-established:
  - Fresh-process portable save reads are checked through value-dependent public guest output, with wrong-save and omitted-import controls.
  - Host ACK follows the full ordered publication; uncertainty remains unacknowledged and blocks transitions until explicit resolution.
  - CTest route membership and positive result denominators are checked exactly, including the relocated shared runtime.
requirements-completed: [DOC-03] # Plan requirement ID; this plan proves only its synchronous writer/idempotency subset.
coverage:
  - id: D1
    description: Installed static/shared portable samples prove guest consumption after a fresh-process reopen and detect wrong or omitted imports.
    requirement: DOC-03
    verification:
      - kind: integration
        ref: "tests/consumers/test_persistence_install.py#test_portable_fresh_process_consumes_save"
        status: pass
      - kind: integration
        ref: "tests/consumers/test_persistence_install.py#test_omitted_and_wrong_import_are_detected"
        status: pass
    human_judgment: false
  - id: D2
    description: The sample-owned writer publishes on the observed Darwin/APFS host before ACK, refuses invalid/repeated slots, and reopens read-only.
    requirement: DOC-03
    verification:
      - kind: integration
        ref: "NO_COLOR=1 python3 tests/consumers/test_persistence_install.py --variant static --mode full"
        status: pass
    human_judgment: false
  - id: D3
    description: Fault injection covers every publication stage, leaves failed or uncertain receipts unacknowledged, and makes discard explicit without flushing.
    verification:
      - kind: integration
        ref: "NO_COLOR=1 python3 tests/consumers/test_persistence_install.py --variant static --mode faults"
        status: pass
    human_judgment: false
  - id: D4
    description: Static, shared and fault routes are exact and unique; staged sources and moved runtime paths are verified outside the original build/install trees.
    verification:
      - kind: integration
        ref: "ctest --preset owned-debug --no-tests=error -R '^sdk_example_persistence_(static|shared|faults)$' --output-on-failure"
        status: pass
      - kind: integration
        ref: "tests/consumers/test_persistence_install.py#test_exact_persistence_membership"
        status: pass
      - kind: integration
        ref: "tests/consumers/test_persistence_install.py#test_relocated_examples"
        status: pass
    human_judgment: false
  - id: D5
    description: Result validation requires positive assertion counts, explicit unsupported reasons, and rejects portable or unsupported outcomes that claim durable host publication.
    verification:
      - kind: unit
        ref: "tests/consumers/test_persistence_install.py#test_wrong_host_claim"
        status: pass
    human_judgment: false
duration: 39min
completed: 2026-10-28
status: complete
---

# Phase 07 Plan 02: Installed Persistence Example Summary

**Relocated static/shared C17 persistence consumers now prove fresh-process guest reads, with a sample-owned Darwin/APFS writer that ACKs only after ordered publication.**

## Performance

- **Duration:** 39 minutes
- **Started:** 2026-10-28T15:02:22Z
- **Completed:** 2026-10-28T15:41:16Z
- **Tasks:** 3
- **Files modified:** 8

## Accomplishments

- Added a portable public-output persistence recipe using a 67,108,976-byte fixture; two distinct saved values produce distinct observations in fresh processes, and wrong-save/omitted-import controls detect the missing data.
- Added a provenance-tracked sample-owned writer for Darwin/APFS with checked publication ordering, explicit reopen and discard, invalid/repeated slot rejection, retained uncertain work, and a test-only fault seam absent from the normal binary.
- Registered recurring static, shared and fault CTest routes. Relocated consumer source and runtime loading, exact route membership, positive result counts, and portable/host claim separation are enforced.

## Task Commits

1. **Task 1: Portable public guest-consumption sample** — `5646f94d` (test), `ff2a136b` (feat)
2. **Task 2: Sample-owned authoritative writer** — `f9e0c44a` (test), `2f268cb6` (feat)
3. **Task 3: Relocated static/shared and host-specific acceptance** — `d36463ce` (test), `0db8a582` (feat)

Plan metadata closeout is committed separately with the summary, workstream state/roadmap, and the preserved DOC-03 Pending correction.

## Files Created/Modified

- `examples/persistence.c` — Public C17 portable and host persistence CLI, bounded guest work and public observation rows.
- `examples/persistence_host.c`, `examples/persistence_host.h` — Sample-owned ordered writer, provenance and test-only fault instrumentation.
- `tests/fixture/public_persistence_guest.c` — Original guest variant whose startup reads saved SRAM before writer initialization.
- `tests/consumers/CMakeLists.txt` — Installed normal and fault sample targets.
- `tests/consumers/check_package.py` — Stages the copied helper and validates persistence result records.
- `tests/consumers/test_persistence_install.py` — Fresh-process, host/fault, negative-claim, relocation and bounded-loader supervisors.
- `CMakeLists.txt` — Static, shared and faults CTest registrations.

## Verification

- `NO_COLOR=1 python3 tests/consumers/test_persistence_install.py --variant static --mode full` — 11 tests, 363 assertions, pass.
- `NO_COLOR=1 python3 tests/consumers/test_persistence_install.py --variant shared --mode full` — 11 tests, 385 assertions, pass; relocated dylib confirmed from the runtime loader trace.
- `NO_COLOR=1 python3 tests/consumers/test_persistence_install.py --variant static --mode faults` — 4 tests, 202 assertions, pass; all nine writer stages exercised.
- `NO_COLOR=1 cmake --preset owned-debug && cmake --build --preset owned-debug && ctest --preset owned-debug --no-tests=error -R '^sdk_example_persistence_(static|shared|faults)$' --output-on-failure` — 3/3 CTests pass.
- `python3 -m py_compile tests/consumers/check_package.py tests/consumers/test_persistence_install.py` and `git diff --check` — pass.

## Task TDD Evidence

Each `tdd="true"` task has a committed failing test before implementation and a subsequent passing implementation commit. The runtime RED classifier returned `RED_EVIDENCE_OK` for `build/tdd-evidence/07-02-01-red.json`, `07-02-02-red.json`, and `07-02-03-red.json`. The task 1 tracer rerun passed before expansion; the complete static/shared/fault acceptance routes now pass together.

## Decisions Made

- Keep `tests/sdk/save_host.c` and its header unchanged. The sample owns a small copied helper tied to source revision `a73a9f543d8743896a5e4b7d2b28d0189f3e94c8`, with MIT origin and explicit drift-review ownership in its header.
- Treat portable serialization as native persistence only. A durable host-file result requires successful Darwin/APFS ordered publication and ACK; a reader reports a read-only reopen.
- Keep DOC-03 unchecked and Pending. This plan covers the synchronous writer/idempotency subset; the full documentation and all-example requirement remains for later Phase 07 work, including 07-05.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] Corrected the public guest recipe's read/write sequence.**
- **Found during:** Task 1
- **Issue:** The initial guest control flow used an incorrect branch displacement and attempted SRAM writes before unlocking the modeled SRAM window.
- **Fix:** Corrected the branch target and performed the required SRAM unlock before the bounded write sequence.
- **Files modified:** `tests/fixture/public_persistence_guest.c`
- **Verification:** Static portable fresh-process consumer and omitted/wrong-import controls pass.
- **Committed in:** `ff2a136b`

**2. [Rule 3 - Blocking issue] Linked and staged the helper in the installed consumer target.**
- **Found during:** Task 2
- **Issue:** The new sample-owned helper needed explicit target linkage and a separate fault-enabled executable for the same production code path.
- **Fix:** Added normal/fault sample targets and their test-only compile definition; centralized exact helper-source staging in `stage_consumer_project` during Task 3.
- **Files modified:** `tests/consumers/CMakeLists.txt`, `tests/consumers/check_package.py`, `tests/consumers/test_persistence_install.py`
- **Verification:** Normal-symbol exclusion, static/shared full routes and the complete fault route pass.
- **Committed in:** `2f268cb6`, `0db8a582`

**3. [Rule 1 - Bug] Kept shared-loader diagnostics inside bounded capture.**
- **Found during:** Task 3
- **Issue:** The first shared CTest attempt exceeded the 64 KiB merged-output cap because Darwin's loader trace is verbose.
- **Fix:** Drained stdout and stderr separately, bounded retained output, scanned the loader trace while draining, and confirmed the relocated runtime path without retaining the whole trace.
- **Files modified:** `tests/consumers/test_persistence_install.py`
- **Verification:** Shared full route passes and proves the moved dylib was loaded; final three-route CTest passes 3/3.
- **Committed in:** `0db8a582`

**Total deviations:** 3 auto-fixed issues (2 Rule 1, 1 Rule 3)
**Impact on plan:** Required for the public guest oracle, installed helper closure and bounded shared-loader verification. No shared writer, ABI or dependency scope was added.

## Issues Encountered

The first static full-route run exposed two test-harness mistakes: portable rows do not carry a host receipt-ACK field, and the relocation probe passed a value outside the sample's accepted A/B CLI values. Both were corrected and the route passed on rerun. The first exact CTest run preserved a shared-route failure caused by loader-trace output volume; the bounded stream scanner above fixed it, and the exact configure/build/CTest command then passed. No failed run was discarded or used to relax acceptance.

Only the current Darwin/APFS host was available for a real host publication result. The non-Darwin/non-APFS unsupported branch was not executed on a second platform; synthetic result-classifier controls verify unsupported-with-reason and reject false durable claims. No physical power-loss durability claim is made.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

Plan 07-02 is complete. Phase 07 remains in progress; 07-03 and subsequent plans are unexecuted. DOC-03 remains Pending until its full documentation/example coverage is complete. No next workflow or phase was started.

---
*Phase: 07-usable-source-bound-sdk-delivery*
*Completed: 2026-10-28*

## Self-Check: PASSED

- Summary and all eight planned artifacts exist.
- All six task RED/GREEN commits are ancestors of the current plan head.
- The summary records DOC-03 as partially covered while the active REQUIREMENTS row remains Pending.
