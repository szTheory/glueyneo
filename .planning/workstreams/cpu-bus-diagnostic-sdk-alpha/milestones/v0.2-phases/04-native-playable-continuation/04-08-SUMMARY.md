---
phase: 04-native-playable-continuation
plan: "08"
subsystem: testing
tags: [native-state, ctest, cmake, sanitizers, mvs, ci]

# Dependency graph
requires:
  - phase: 04-native-playable-continuation
    provides: canonical native capture/restore contract and SDK host process runner from plans 04-01 through 04-07
provides:
  - Fail-closed public native-state suite and existing-lane CI dispatch
  - Local-only selected-scene MVS continuation qualifier with a public-fixture self-test
  - Source-bound resource, sanitizer, process-exchange, and limitation evidence
affects: [native-state, sdk-ci, local-qualification]

# Measured at summary creation from the persisted plan ledger and realized diff.
actuals:
  tokens: 35236
  tasks: 2
  commits: 5
commits: 5
plan_head_before: 748211a0c7e687d4bb41a416da5123e08708bfd4
plan_head_after: 5607a0afd0ff629a0b9d31cdc172d8af9345a1f4

# Tech tracking
tech-stack:
  added: []
  patterns:
    - Exact named CTest and assertion evidence required by public suite entrypoints
    - Private local media and reports stay outside Git and public CI
key-files:
  created:
    - tools/mvs/qualify_local_state.py
    - tests/sdk/state_process.c
  modified:
    - tools/verify_sdk.py
    - .github/workflows/ci.yml
    - tests/sdk/test_state_exchange.py
    - docs/testing.md
    - docs/native-state.md
    - tools/public_content.py
    - docs/rights-inventory.md
key-decisions:
  - "Reuse existing CI runner lanes and preserve fail-safe full verification for unknown paths."
  - "Keep selected-scene continuation evidence local and bind it to current source, media, and configuration identities."
  - "Report requested-byte measurements separately from aggregate peak memory and leave unmeasured staging/decode bounds open."
patterns-established:
  - "A state suite must prove its exact required case names and nonzero assertions before it can pass."
  - "Local qualification failures summarize status without exposing private input paths or bytes."
requirements-completed: []

# Coverage metadata; phase requirements remain pending for the separate phase-level verification.
coverage:
  - id: D1
    description: Public native-state tests are required, measurable, dispatched through existing CI lanes, and included in sanitizer routes.
    requirement: EVID-05
    verification:
      - kind: integration
        ref: "python3 tools/verify_sdk.py --suite state (13 tests, 1,673 assertions)"
        status: pass
      - kind: integration
        ref: "python3 tools/verify_sdk.py --suite sanitizer (ASan+UBSan 10/10; TSan 3/3)"
        status: pass
      - kind: unit
        ref: "python3 tools/verify_sdk.py --suite ci-policy (2 cases)"
        status: pass
    human_judgment: false
  - id: D2
    description: A public fixture exercises the local qualifier subprocess and comparison path without private game media.
    requirement: STATE-03
    verification:
      - kind: integration
        ref: "python3 tools/mvs/qualify_local_state.py --self-test (30 assertions)"
        status: pass
    human_judgment: false
  - id: D3
    description: The already selected private MVS scene continues across independent processes with exact future observations and retained host ownership.
    requirement: STATE-01
    verification:
      - kind: integration
        ref: "python3 tools/mvs/qualify_local_state.py --run-local --config <redacted explicit local config> (31 assertions, four future frames)"
        status: pass
      - kind: integration
        ref: "tests/sdk/test_state_exchange.py --mode exchange (8 pairs, 176 assertions)"
        status: pass
    human_judgment: false
  - id: D4
    description: Debug, release, hostile-input, invalid-restore, and instance-isolation evidence passes on the recorded Darwin arm64 toolchain.
    requirement: STATE-02
    verification:
      - kind: integration
        ref: "ctest --preset sdk-debug --no-tests=error --output-on-failure (74/74)"
        status: pass
      - kind: integration
        ref: "python3 tools/verify_sdk.py --suite sanitizer (Darwin arm64 / AppleClang 21.0.0.21000101)"
        status: pass
    human_judgment: false
  - id: D5
    description: State import rejects unsupported register and payload details atomically while preserving arbitrary byte state and compatibility identity checks.
    requirement: STATE-04
    verification:
      - kind: unit
        ref: "python3 tools/verify_sdk.py --suite state (named state rejection and identity cases)"
        status: pass
      - kind: integration
        ref: "python3 tools/mvs/qualify_local_state.py --run-local --config <redacted explicit local config>"
        status: pass
    human_judgment: false

# Metrics
duration: 79m
completed: 2026-10-26
status: complete
---

# Phase 04 Plan 08: Native Playable Continuation Summary

**Fail-closed native-state CI and private selected-scene continuation now have reproducible process, sanitizer, and bounded resource evidence.**

## Performance

- **Duration:** 79 minutes
- **Started:** 2026-10-25T23:40:46-04:00
- **Completed:** 2026-10-26T01:00:00-04:00
- **Tasks:** 2
- **Files modified:** 22 plan-scope files, including the deferred-items note
- **Measured task commits:** 5 (ledger base `748211a0c7e687d4bb41a416da5123e08708bfd4`, task head `5607a0afd0ff629a0b9d31cdc172d8af9345a1f4`)

## Accomplishments

- Added `python3 tools/verify_sdk.py --suite state`, requiring the exact named state-test set and nonzero evidence. The existing Linux Clang lane now runs it; ASan+UBSan covers hostile/OOM state paths and supported TSan covers separate-instance isolation.
- Added a local-only selected-scene qualifier with `--self-test` and explicit-config `--run-local`. Its self-test exercises the actual subprocess/compare flow using public fixtures; the authorized local run independently restarted the selected scene and matched future raw video, exact PCM, guest effects and deterministic time, including invalid-import atomicity, historical SRAM, and retained-address checks.
- Reconciled public source allowlisting and rights-inventory identities for the expanded state test paths and current source revisions. Fixed two correctness defects found in runtime paths: arbitrary byte-valued MVS registers must survive restore, and YMFM EOS status bit 7 is valid. Comparison no longer mistakes a process-global diagnostic clock counter for machine continuation state.
- Recorded current-process measurements and scope limits in the native-state and testing contracts. Requested bytes are not presented as aggregate peak memory; allocator metadata, stack use, aggregate staging peak, staging cap, and worst-case decode-work bound remain unmeasured/open.

## Verification Results

- TDD RED gates passed with exact evidence for `test_state_suite_has_exact_named_cases_and_rejects_empty_evidence` and `test_local_state_schedule_has_a_bounded_binary_contract` (`RED_EVIDENCE_OK` for both task evidence records).
- State suite: 13/13 tests, 1,673 assertions; measured critical path 37.85 seconds.
- Prepared Debug/Release process exchange: 8 pairs, 176 assertions.
- Sanitizers: ASan+UBSan 10/10 tests, 578,088 assertions; TSan 3/3 tests, 97 assertions. Supported host: Darwin arm64, AppleClang 21.0.0.21000101. Peak RSS sampling was denied by the host and is explicitly unmeasured.
- Full Debug CTest: 74/74 passed, zero skipped, 292.62 seconds. Public local-qualifier self-test: 30 assertions, two future frames. Selected private local run: 31 assertions, four future frames; latest result was checked against current source identity and includes configuration/input binding. Private identities and paths remain local and are not reproduced here.
- CI policy checks passed 2/2. YM2610 source check passed with nine pinned files. Public source/rights unit tests passed 21/21, with 94 exact inventory items and no source/path mismatch.
- Resource evidence carried forward from 04-06 is 224,113 payload bytes, two Z80 allocation sites / 208 requested-byte high-water, and 38 YM construction points / 6,632 requested-byte high-water. These are requested-byte measurements for that public fixture, not peak process footprint. One observed restore took 91,000 ns process CPU; no broad performance claim is inferred.

## TDD Gate Compliance

- RED evidence gate passed for Task 1 at `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/04-native-playable-continuation/04-08-01-RED-EVIDENCE.json`; exact failing test: `test_state_suite_has_exact_named_cases_and_rejects_empty_evidence`.
- RED evidence gate passed for Task 2 at `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/04-native-playable-continuation/04-08-02-RED-EVIDENCE.json`; exact failing test: `test_local_state_schedule_has_a_bounded_binary_contract`.
- Both tests passed after implementation; the required state suite, local self-test, selected-scene exchange, sanitizer lanes and final full Debug CTest completed with the counts above.

## Task Commits

1. **Task 1 RED:** `b4063c30` — require fail-closed state suite inventory.
2. **Task 2 RED:** `24f60ee5` — require bounded local state schedule encoding.
3. **Task 1:** `c95e99a0` — wire the fail-closed native state suite.
4. **Task 2:** `fcf54e73` — qualify selected local MVS state continuation.
5. **Measurement provenance:** `5607a0af` — bind restore measurements to source.

The separate plan metadata commit records this summary and workstream state.

## Files Created/Modified

- `tools/verify_sdk.py`, `.github/workflows/ci.yml`, `docs/testing.md` — public state-suite gate, fail-safe CI dispatch and run instructions.
- `tools/mvs/qualify_local_state.py`, `tests/sdk/state_process.c`, `tests/sdk/test_state_exchange.py` — public self-test and local selected-scene process continuation.
- `src/instance.c`, `tests/sdk/test_sdk.c`, `third_party/ymfm/src/ymfm_opn.cpp` — arbitrary register-byte restore and valid full-width EOS status handling.
- `tools/public_content.py`, `tests/workflow/test_public_content.py`, `tests/cmake/test_state_test_metadata.py`, `tests/sdk/controls.py`, `tests/sdk/test_matrix_evidence.py`, `tests/fuzz/verify_state_controls.py` — exact state evidence and current source/path inventory checks.
- `third_party/ymfm/NOTICE.md`, `tests/chips/check_ym2610.py`, `docs/rights-inventory.md` — pinned source and provenance identity updates.
- `docs/native-state.md`, `docs/testing.md` — bounded result, environment, and unmeasured-resource claims.
- `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/04-native-playable-continuation/deferred-items.md` — optional full-history scanner resource limit.

## Decisions Made

- Reuse the existing hosted lane and maximum parallelism; add no runner fleet or exchange Cartesian matrix.
- Keep private scene inputs, snapshots, captures, and raw results outside Git and public CI; expose sanitized status only.
- State suite entrypoints must verify exact required names and nonzero assertions so empty or partial evidence fails closed.
- Keep requested-byte values separate from process peak and leave unmeasured aggregate bounds open.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] Preserve arbitrary byte-valued MVS output and latch registers across restore**
- **Found during:** Task 2
- **Issue:** Restore validation treated two byte registers as booleans and rejected valid nonzero values.
- **Fix:** Removed the incorrect boolean restriction and added arbitrary-byte capture/restore regression coverage.
- **Files modified:** `src/instance.c`, `tests/sdk/test_sdk.c`
- **Verification:** State suite, process exchange, and full Debug CTest passed.
- **Committed in:** `fcf54e73`

**2. [Rule 1 - Bug] Accept the YMFM EOS status high bit**
- **Found during:** Task 2
- **Issue:** YMFM state validation rejected bit 7 even though EOS is a valid status bit.
- **Fix:** Corrected the status validation and refreshed source pin, notice, and rights inventory records.
- **Files modified:** `third_party/ymfm/src/ymfm_opn.cpp`, `tests/chips/check_ym2610.py`, `third_party/ymfm/NOTICE.md`, `docs/rights-inventory.md`
- **Verification:** YM2610 source check 9/9; targeted tests 3/3; final full Debug CTest 74/74.
- **Committed in:** `fcf54e73`

**3. [Rule 1 - Test correction] Compare emulated continuation rather than a process-global diagnostic counter**
- **Found during:** Task 2
- **Issue:** The trace compared `ym_clock_remainder`, a process-global diagnostic observation counter, which is not machine state and differs across fresh processes.
- **Fix:** Removed that diagnostic from the equality predicate; full raw video, exact PCM, guest effects and emulated time remain compared.
- **Files modified:** `tests/sdk/state_process.c`, `tests/sdk/test_state_exchange.py`
- **Verification:** Selected local run and prepared Debug/Release exchange passed.
- **Committed in:** `fcf54e73`

**4. [Rule 2 - Evidence completeness] Reconcile state-test source inventory and current dependency digests**
- **Found during:** Task 1
- **Issue:** The exact source allowlist omitted existing state-test paths, and valid tracked changes left pinned source digests stale.
- **Fix:** Updated source inventory rows, digest checks, and the corresponding count assertion.
- **Files modified:** `tools/public_content.py`, `tests/workflow/test_public_content.py`, `docs/rights-inventory.md`, `third_party/ymfm/NOTICE.md`, `tests/chips/check_ym2610.py`
- **Verification:** Public-content unit tests passed 21/21; 94 inventory items had no path/source mismatch.
- **Committed in:** `fcf54e73`

**Total deviations:** 4 auto-fixed. Each was required for correct runtime behavior or trustworthy evidence; plan scope and public/private boundary were preserved.

## Issues Encountered

- An earlier full Debug run exposed three stale YMFM source-identity failures after the valid EOS fix. The exact source pins were refreshed and targeted checks passed; the final full Debug suite passed 74/74.
- Rebuilding process runners after the NOTICE/source identity update was required before the source-bound suite and exchange passed.
- Optional `python3 tools/verify_sdk.py --suite public-content` source and rights checks passed, but its full-history scan returned `history-total-limit`: 6,490 reachable blobs totaling 733,792,539 bytes exceed the existing 512 MiB bound. This is recorded in `deferred-items.md`; changing the scanner's resource bound remains a separate measured CI/security decision. No test or plan acceptance criterion was relaxed.
- Host denied RSS sampling; peak RSS remains unmeasured. Aggregate staging/decode bounds remain open as described above.

## User Setup Required

None for public development or CI. The private local qualifier requires an explicit readable configuration for the already selected scene; this run used the established local configuration without exposing its identity or content.

## Next Phase Readiness

Plan 04-08 is complete and its local selected-scene continuation result passed. Phase 04 and STATE-01/02/03/04 plus EVID-05 remain pending the separate phase-level verification. No Phase 05 work is started here. Aggregate staging peak, worst-case decode-work bound and host peak RSS remain unmeasured.

---
*Phase: 04-native-playable-continuation*
*Completed: 2026-10-26*

## Self-Check: PASSED

- Summary file exists at the expected workstream phase path.
- All five measured task commits are ancestors of the current plan head.
