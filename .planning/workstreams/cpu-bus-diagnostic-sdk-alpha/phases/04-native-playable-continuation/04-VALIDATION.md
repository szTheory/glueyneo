---
phase: "04"
slug: "native-playable-continuation"
status: validated
nyquist_compliant: false
wave_0_complete: true
created: "2026-10-25"
audited: "2026-10-26"
---

# Phase 04 — Validation Strategy

Audit of the executed Phase 04 plans against the approved STATE-01–04 and EVID-05 requirements. The native implementation and tests were unchanged between the 04-08 evidence revision and audit revision 4d460c43398b75a34e1f27a41f8a4843cf913a5f. Phase-level requirement checkboxes remain pending until the separate phase-goal verifier runs.

Coverage is partial because the required resource-bound evidence for STATE-03 remains incomplete: current tests report separate C and C++ requested-byte totals and one fixture latency sample, but do not measure aggregate staging peak or a worst-case per-import work bound. This is not a reported runtime failure and is not assigned to human UAT.

## Test Infrastructure

| Property | Value |
|----------|-------|
| Framework | CTest, Unity, and Python subprocess/evidence harnesses |
| Config files | CMakeLists.txt, CMakePresets.json |
| Quick run command | <code>python3 tools/verify_sdk.py --suite state</code> |
| Focused hostile/minimizer command | <code>ctest --preset sdk-debug --no-tests=error -R '^sdk_state_minimizer$' --output-on-failure</code> |
| Public local-qualifier command | <code>python3 tools/mvs/qualify_local_state.py --self-test</code> |
| Full suite command | <code>ctest --preset sdk-debug --no-tests=error --output-on-failure</code> |
| Latest focused runtime | State suite: 42.83 seconds, 13 named CTests, 1,673 assertions |
| Last full-suite runtime | 292.62 seconds, 74/74 CTests in the 04-08 summary; not repeated for this audit |

Current focused state run identity: source revision 4d460c43398b75a34e1f27a41f8a4843cf913a5f, Debug, Darwin arm64, AppleClang 21.0.0.21000101, CMake 4.4.3, Ninja 1.13.2. The 13 tests include the configured distinct Debug/Release exchange test.

## Sampling Rate

- After each task, run its exact focused command in the task map.
- After a plan wave, run the full SDK Debug CTest suite as recorded by the plans.
- Before phase-goal verification, run <code>python3 tools/verify_sdk.py --suite state</code>; it rejects missing names and zero evidence.
- The 04-08 summary records ASan+UBSan 10/10 tests and TSan 3/3 tests on the named Darwin arm64 / AppleClang toolchain. Those sanitizer checks were not repeated in this audit because acceptance-relevant source and test files did not change.
- Feedback latency target: under 60 seconds for the focused state entrypoint. The current run measured 42.83 seconds.

## Requirement Coverage

- **STATE-01:** Restore must reproduce exact future guest effects, raw pixels, PCM, and emulated time across load/reset/raw/frame/STOP/IRQ boundaries with meaningful nonzero carried state. The continuation tests compare the complete future observation trace. Five omission controls for CPU, memory, board, sound, and YM state must fail at their named future-observation assertions.
- **STATE-02:** Serial, interleaved, and concurrent execution must preserve distinct instance owners. The process exchange test terminates the exporter before a fresh importer loads independently bound media and compares the future trace.
- **STATE-03:** Rejection and injected C/C++ staging failures must preserve the destination’s future witness, owner, and retained backing addresses. The nested mutation corpus exercises 32 named recipes and its validators have negative controls. Separate allocation-site/requested-byte measurements do not establish aggregate staging peak or a worst-case work budget; that resource-bound part remains open.
- **STATE-04:** Independent instance IDs, normalized equivalent media identity, mismatch rejection, repeated restore, and actual bidirectional Debug/Release continuation are exercised by named suites and distinct runners.
- **EVID-05:** Expected-failure controls require their intended named assertion and reject unrelated failures, crashes, timeouts, or zero-test runs. Public-fixture self-test and private-scene evidence remain separately identified; private inputs and reports stay outside the repository.

The public encoded fixture size and a single observed import latency are measurements of those specific inputs and run. They are not accepted as caps for total profile capacity, staging high-water, or maximum per-import work.

## Per-Task Verification Map

All checkout-root-relative paths and commands below refer to the native public-fixture scope. CTest commands require the matching SDK preset to have been configured and built. “Partial” means the test ran, but the plan’s resource-bound evidence remains incomplete.

| Task ID | Plan | Wave | Requirement | Threat Ref | Secure Behavior | Test Type | Automated Command | File Exists | Status |
|---------|------|------|-------------|------------|-----------------|-----------|-------------------|-------------|--------|
| 04-01-01 | 01 | 1 | STATE-01/03/04, EVID-05 | T-04-01/02/03 | Public capture/restore, exact continuation, and safe malformed-state rejection | integration | <code>build/sdk-debug/sdk_diagnostic state-tracer</code> | yes | green |
| 04-01-02 | 01 | 1 | STATE-03/04, EVID-05 | T-04-02/03 | Independent IDs, normalized media identity, and SHA-256 known-answer behavior | unit | <code>build/sdk-debug/sdk_diagnostic state-identity</code> | yes | green |
| 04-01-03 | 01 | 1 | STATE-01/04, EVID-05 | T-04-01/02 | Registered state suites execute with bounded CTest metadata | integration | <code>ctest --preset sdk-debug --no-tests=error -R '^sdk_state_(tracer\|identity)$' --output-on-failure</code> | yes | green |
| 04-02-01 | 02 | 2 | STATE-01/03, EVID-05 | T-04-04 | Legal non-idle Z80 decoder states resume on independently bound buses; invalid relations reject | unit | <code>ctest --preset sdk-debug --no-tests=error -R '^z80_admission_contract$' --output-on-failure</code> | yes | green |
| 04-02-02 | 02 | 2 | STATE-03, EVID-05 | T-04-05 | Z80 staging allocation failures preserve the live witness and clean up | unit | <code>ctest --preset sdk-debug --no-tests=error -R '^z80_admission_contract$' --output-on-failure</code>; <code>python3 tests/chips/check_z80_source.py</code> | yes | green |
| 04-03-01 | 03 | 2 | STATE-01/03, EVID-05 | T-04-06 | Checked YM continuation reproduces nonzero PCM/timer/IRQ behavior with destination callback rebinding | unit | <code>build/sdk-debug/sdk_diagnostic state-ym</code> | yes | green |
| 04-03-02 | 03 | 2 | STATE-03, EVID-05 | T-04-07 | Nested C++ allocation/exception failures unwind without affecting live output | unit | <code>build/sdk-debug/sdk_diagnostic state-ym</code>; <code>python3 tools/verify_sdk.py --suite state</code> | yes | green |
| 04-04-01 | 04 | 3 | STATE-01/02/03/04, EVID-05 | T-04-08/10 | Whole-machine restore preserves guest continuation and destination-owned addresses | integration | <code>build/sdk-debug/sdk_diagnostic state-machine</code> | yes | green |
| 04-04-02 | 04 | 3 | STATE-01/03/04, EVID-05 | T-04-08/09 | Identity, capacity, fault, and rejection witnesses preserve the prior live machine | integration | <code>build/sdk-debug/sdk_diagnostic state-machine</code>; <code>build/sdk-debug/sdk_diagnostic state-identity</code> | yes | green |
| 04-05-01 | 05 | 4 | STATE-01, EVID-05 | T-04-11 | Five meaningful CPU/memory/board/sound/YM omissions fail at their named future-observation assertion | integration | <code>ctest --preset sdk-debug --no-tests=error -R '^sdk_state_(continuation\|controls)$' --output-on-failure</code> | yes | green |
| 04-05-02 | 05 | 4 | STATE-02/04, EVID-05 | T-04-12 | Repeated restores and distinguishable interleaved/concurrent instances match their own witnesses | integration | <code>ctest --preset sdk-debug --no-tests=error -R '^sdk_state_(isolation\|repeat)$' --output-on-failure</code> | yes | green |
| 04-06-01 | 06 | 5 | STATE-03/04, EVID-05 | T-04-13/15 | 32 named synthetic recipes reach outer/nested checks; each rejection preserves future output and owners | integration | <code>ctest --preset sdk-debug --no-tests=error -R '^sdk_state_hostile$' --output-on-failure</code> | yes | green |
| 04-06-02 | 06 | 5 | STATE-03, EVID-05 | T-04-14 | Every enumerated C/C++ allocation failure and minimizer control preserves the witness; aggregate staging and worst-case work limits remain unmeasured | integration | <code>python3 tools/verify_sdk.py --suite state</code>; <code>ctest --preset sdk-debug --no-tests=error -R '^sdk_state_minimizer$' --output-on-failure</code> | yes | partial |
| 04-07-01 | 07 | 6 | STATE-01/02, EVID-05 | T-04-16/17 | Exporter exits before a fresh importer loads separate media and matches exact future observations | integration | <code>ctest --preset sdk-debug --no-tests=error -R '^sdk_state_process$' --output-on-failure</code> | yes | green |
| 04-07-02 | 07 | 6 | STATE-01/02/04, EVID-05 | T-04-16/17 | Distinct full-SDK Debug and Release processes exchange and continue in both directions | integration | <code>python3 tests/sdk/test_state_exchange.py --debug-runner build/sdk-debug/sdk_state_process --release-runner build/sdk-release/sdk_state_process --mode exchange</code> | yes | green |
| 04-08-01 | 08 | 7 | STATE-01/02/03/04, EVID-05 | T-04-19 | The fail-closed state entrypoint checks the exact required names and nonzero assertions | integration | <code>python3 tools/verify_sdk.py --suite state</code>; <code>python3 tools/verify_sdk.py --suite sanitizer</code> | yes | green |
| 04-08-02 | 08 | 7 | STATE-01/02/03/04, EVID-05 | T-04-18 | Public self-test exercises the local comparison path; private continuation evidence remains local | integration | <code>python3 tools/mvs/qualify_local_state.py --self-test</code>; <code>python3 tools/mvs/qualify_local_state.py --run-local --config "$GLUEYNEO_PRIVATE_STATE_CONFIG"</code> | yes | green |

## Current Verification Results

| Evidence | Result | Revision/context |
|----------|--------|------------------|
| Focused public state suite | 13/13 CTests, 1,673 assertions, including 8 exchange pairs / 176 assertions | Fresh on 4d460c43398b75a34e1f27a41f8a4843cf913a5f; Debug, Darwin arm64, AppleClang 21.0.0.21000101 |
| State minimizer | 1/1 CTest passed | Fresh targeted rerun during this audit |
| Public local-qualifier self-test | 1 case, 30 assertions, 2 future frames | Fresh during this audit; public fixture only |
| Full SDK Debug | 74/74 CTests passed, zero skipped | Last recorded in 04-08 summary; relevant runtime/test files unchanged since |
| ASan+UBSan / TSan | 10/10 / 3/3 tests passed | Last recorded in 04-08 summary; not rerun for this audit |
| Private selected-scene continuation | 31 assertions, 4 future frames | Last recorded in 04-08 summary; input and report remain outside Git |

The focused OOM evidence records a 224,113-byte public-fixture payload, two Z80 allocation sites with 208 requested bytes, and 38 YM construction points with 6,632 requested bytes. One observed import consumed 91,000 ns of process CPU in the recorded Debug fixture run. These values are requested-byte/site and single-sample measurements, not aggregate peak allocation, allocator/stack footprint, a maximum across all media, or a worst-case decode-work bound. Host RSS sampling was denied.

## Wave 0 Requirements

- [x] Public capture/restore and continuation witness suites exist and run through CTest.
- [x] Canonical inventory and exact-consumption checks cover the outer, Z80, and YM formats.
- [x] Nested C and C++ allocation failure paths have test-only failpoints and live continuation witnesses.
- [x] Fresh-process import, named state-omission controls, and deterministic nested mutations run.
- [x] Full-SDK Release configuration and bidirectional Debug/Release continuation have executed.
- [x] Task IDs, commands, and test registrations map to the completed plan set.

## Manual-Only Verifications

None. No machine-observable requirement is deferred to human UAT. The open resource-bound measurement below is machine-observable and remains open; it is not converted to manual acceptance.

## Open Automated Measurement Gap

| Gap | Classification | Evidence and remaining work |
|-----|----------------|-----------------------------|
| STATE-03 / 04-06-02: total restore staging peak and worst-case work per import | WARNING — partial coverage, escalated to phase verifier | Existing tests sweep the current 2 Z80 and 38 YM failure sites, preserve future witnesses, and report per-component requested bytes plus one fixture latency. They do not measure the combined live allocation peak, allocator metadata/stack use, or worst-case decode work under a declared per-import bound. Do not infer these from the 224,113-byte encoded payload or the passing CTest deadlines. Closing this requires a testable derived resource budget and complete test-only C/C++ staging/work accounting or equivalent host evidence. No implementation defect is asserted by this evidence. |

## Validation Sign-Off

- [x] Every plan task has an automated command; 16 task rows are fully covered and 1 is partial.
- [x] Sampling continuity has no three consecutive tasks without automated verification.
- [x] Wave 0 test infrastructure is implemented and runs; no empty or watch-mode selection is accepted.
- [x] Feedback latency is under 60 seconds for the focused state suite.
- [ ] All automated resource bounds in the accepted Phase 04 contract are measured and tested.
- [ ] nyquist_compliant: true

**Approval:** partial — 2026-10-26. STATE-03’s rejection/atomicity behavior passes, but resource-bound coverage remains open. Phase-level requirement status remains pending.

## Validation Audit 2026-10-26

| Metric | Count |
|---|---|
| Gaps found | 1 |
| Resolved | 0 |
| Escalated | 1 |
