---
phase: "04"
slug: "native-playable-continuation"
status: validated
nyquist_compliant: true
wave_0_complete: true
created: "2026-10-25"
audited: "2026-10-26"
---

# Phase 04 — Validation Strategy

Focused recheck of the previously escalated 04-06-02 / STATE-03 resource-bound row after commit 019bef429b4830747880e472a95ebd7b77930b5f. The original 2026-10-26 partial audit remains below as history. The test-only accounting and negative control now demonstrate a per-import guest-staging-object envelope and deterministic work charge for the fixed diagnostic and MVS MSX schemas. Phase-level requirement checkboxes remain pending until the separate phase-goal verifier runs.

The claim is deliberately limited to the derived guest-staging object and work-charge bounds. Compiler-generated stack frames/spills, allocator metadata, and process RSS remain unmeasured and are not represented as bounded by these results.

## Test Infrastructure

| Property | Value |
|----------|-------|
| Framework | CTest, Unity, and Python subprocess/evidence harnesses |
| Config files | CMakeLists.txt, CMakePresets.json |
| Quick run command | <code>python3 tools/verify_sdk.py --suite state</code> |
| Focused hostile/minimizer command | <code>ctest --preset sdk-debug --no-tests=error -R '^sdk_state_minimizer$' --output-on-failure</code> |
| Public local-qualifier command | <code>python3 tools/mvs/qualify_local_state.py --self-test</code> |
| Full suite command | <code>ctest --preset sdk-debug --no-tests=error --output-on-failure</code> |
| Latest focused runtime | State suite: 36.67 seconds, 13 named CTests, 2,372 assertions |
| Last full-suite runtime | 293.21 seconds, 74/74 CTests in the 04-06 repair record; not repeated for this focused recheck |

Current focused state run identity: source revision 019bef429b4830747880e472a95ebd7b77930b5f, Debug, Darwin arm64, AppleClang 21.0.0.21000101, CMake 4.4.3, Ninja 1.13.2. The 13 tests include the configured distinct Debug/Release exchange test.

## Sampling Rate

- After each task, run its exact focused command in the task map.
- After a plan wave, run the full SDK Debug CTest suite as recorded by the plans.
- Before phase-goal verification, run <code>python3 tools/verify_sdk.py --suite state</code>; it rejects missing names and zero evidence.
- The 04-08 summary records ASan+UBSan 10/10 tests and TSan 3/3 tests on the named Darwin arm64 / AppleClang toolchain. Those sanitizer checks were not repeated in this audit because acceptance-relevant source and test files did not change.
- Feedback latency target: under 60 seconds for the focused state entrypoint. The current run measured 36.67 seconds.

The focused 04-06 repair record supersedes the older sanitizer counts above for the changed resource tests: it records ASan+UBSan 5/5 and TSan 1/1 on commit 019bef429b4830747880e472a95ebd7b77930b5f. The state entrypoint was rerun for this focused recheck and completed in 36.67 seconds.

## Requirement Coverage

- **STATE-01:** Restore must reproduce exact future guest effects, raw pixels, PCM, and emulated time across load/reset/raw/frame/STOP/IRQ boundaries with meaningful nonzero carried state. The continuation tests compare the complete future observation trace. Five omission controls for CPU, memory, board, sound, and YM state must fail at their named future-observation assertions.
- **STATE-02:** Serial, interleaved, and concurrent execution must preserve distinct instance owners. The process exchange test terminates the exporter before a fresh importer loads independently bound media and compares the future trace.
- **STATE-03:** Rejection and injected C/C++ staging failures must preserve the destination’s future witness, owner, and retained backing addresses. The nested mutation corpus exercises 32 named recipes and its validators have negative controls. The focused repair derives aggregate guest-staging-object and per-import work-charge ceilings for both fixed schemas, then asserts those ceilings across success, malformed/nested rejection, and C/C++ OOM cases. Compiler frames/spills, allocator metadata, and RSS remain outside the stated bound.
- **STATE-04:** Independent instance IDs, normalized equivalent media identity, mismatch rejection, repeated restore, and actual bidirectional Debug/Release continuation are exercised by named suites and distinct runners.
- **EVID-05:** Expected-failure controls require their intended named assertion and reject unrelated failures, crashes, timeouts, or zero-test runs. Public-fixture self-test and private-scene evidence remain separately identified; private inputs and reports stay outside the repository.

The public encoded fixture size and a single observed import latency are measurements of those specific inputs and run. They are not accepted as caps for total profile capacity, staging high-water, or maximum per-import work.

## Per-Task Verification Map

All checkout-root-relative paths and commands below refer to the native public-fixture scope. CTest commands require the matching SDK preset to have been configured and built. “Green” means its required behavioral evidence ran and passed; the resource-bound row is scoped to the documented fixed-profile guest-staging object and work-charge envelope.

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
| 04-06-02 | 06 | 5 | STATE-03, EVID-05 | T-04-14 | Every enumerated C/C++ allocation failure preserves the witness; guest-staging object peaks and per-import work charges stay within derived profile bounds | integration | <code>python3 tools/verify_sdk.py --suite state</code>; <code>ctest --preset sdk-debug --no-tests=error -R '^sdk_state_minimizer$' --output-on-failure</code> | yes | green |
| 04-07-01 | 07 | 6 | STATE-01/02, EVID-05 | T-04-16/17 | Exporter exits before a fresh importer loads separate media and matches exact future observations | integration | <code>ctest --preset sdk-debug --no-tests=error -R '^sdk_state_process$' --output-on-failure</code> | yes | green |
| 04-07-02 | 07 | 6 | STATE-01/02/04, EVID-05 | T-04-16/17 | Distinct full-SDK Debug and Release processes exchange and continue in both directions | integration | <code>python3 tests/sdk/test_state_exchange.py --debug-runner build/sdk-debug/sdk_state_process --release-runner build/sdk-release/sdk_state_process --mode exchange</code> | yes | green |
| 04-08-01 | 08 | 7 | STATE-01/02/03/04, EVID-05 | T-04-19 | The fail-closed state entrypoint checks the exact required names and nonzero assertions | integration | <code>python3 tools/verify_sdk.py --suite state</code>; <code>python3 tools/verify_sdk.py --suite sanitizer</code> | yes | green |
| 04-08-02 | 08 | 7 | STATE-01/02/03/04, EVID-05 | T-04-18 | Public self-test exercises the local comparison path; private continuation evidence remains local | integration | <code>python3 tools/mvs/qualify_local_state.py --self-test</code>; <code>python3 tools/mvs/qualify_local_state.py --run-local --config "$GLUEYNEO_PRIVATE_STATE_CONFIG"</code> | yes | green |

## Current Verification Results

| Evidence | Result | Revision/context |
|----------|--------|------------------|
| Focused public state suite | 13/13 CTests, 2,372 assertions, including 8 exchange pairs / 176 assertions | Fresh during this recheck on 019bef429b4830747880e472a95ebd7b77930b5f; Debug, Darwin arm64, AppleClang 21.0.0.21000101; 36.67 seconds |
| State minimizer | 1/1 CTest passed | Fresh targeted rerun in the previous focused audit; minimizer source was unchanged by the resource repair |
| Public local-qualifier self-test | 1 case, 30 assertions, 2 future frames | Fresh during the previous audit; public fixture only |
| Full SDK Debug | 74/74 CTests passed, zero skipped | Recorded by the 04-06 resource repair on 019bef429b4830747880e472a95ebd7b77930b5f; not repeated for this focused recheck |
| ASan+UBSan / TSan | 5/5 / 1/1 affected tests passed | Recorded by the 04-06 resource repair on 019bef429b4830747880e472a95ebd7b77930b5f; not repeated for this focused recheck |
| Private selected-scene continuation | 31 assertions, 4 future frames | Last recorded in 04-08 summary; input and report remain outside Git |

The repaired bounds record a 224,113-byte MVS input, a conservative 6,353-byte guest stack-staging object sum, 6,840 requested heap-object bytes, and a 13,193-byte aggregate guest-staging object envelope. The per-import schema/bulk-byte charge is at most 253,099 bytes over 9 nonrepeatable stages; the diagnostic profile is 4,576 staging-object bytes and 9,152 work-charge bytes over 4 stages. The 2 Z80 allocation sites and 38 YM construction points are measured against derived object sizes. These are scoped object/work-charge bounds, not machine instruction counts, host deadlines, compiler stack/RSS limits, or a claim about other profiles/toolchains.

## Wave 0 Requirements

- [x] Public capture/restore and continuation witness suites exist and run through CTest.
- [x] Canonical inventory and exact-consumption checks cover the outer, Z80, and YM formats.
- [x] Nested C and C++ allocation failure paths have test-only failpoints and live continuation witnesses.
- [x] Fresh-process import, named state-omission controls, and deterministic nested mutations run.
- [x] Full-SDK Release configuration and bidirectional Debug/Release continuation have executed.
- [x] Task IDs, commands, and test registrations map to the completed plan set.

## Manual-Only Verifications

None. No machine-observable requirement is deferred to human UAT.

## Focused Resource-Bound Recheck

| Prior gap | Disposition | Evidence |
|-----|----------------|-------------|
| STATE-03 / 04-06-02: aggregate guest staging and bounded import work | Resolved for the declared fixed-schema object/work-charge scope | Test-build `sizeof` derivations produce 4,576 / 13,193 guest-staging object byte limits and 9,152 / 253,099 per-import byte-work charges for diagnostic / MVS. The tracer, 32 hostile recipes, all-site OOM sweep, and minimizer route run through the state suite; resource assertions cover success, early and nested rejection, and allocation failure. The missing-YM-charge mutant fails at `sdk.state.resources.full-success-byte-charge` (expected 253,099; observed 238,649). The final unmutated focused suite passed 13/13 with 2,372 assertions. The bound excludes compiler-generated stack footprint, allocator overhead, and RSS; those were never part of the represented object envelope. |

## Validation Sign-Off

- [x] Every plan task has an automated command; all 17 task rows are covered.
- [x] Sampling continuity has no three consecutive tasks without automated verification.
- [x] Wave 0 test infrastructure is implemented and runs; no empty or watch-mode selection is accepted.
- [x] Feedback latency is under 60 seconds for the focused state suite.
- [x] The accepted fixed-profile guest-staging object and per-import work-charge bounds are measured and tested.
- [x] nyquist_compliant: true

**Approval:** validated — 2026-10-26 focused recheck. The prior STATE-03 resource-bound gap is closed for the explicitly declared fixed-profile object/work-charge scope. Phase-level requirement status remains pending.

## Validation Audit 2026-10-26

| Metric | Count |
|---|---|
| Gaps found | 1 |
| Resolved | 0 |
| Escalated | 1 |

## Validation Audit 2026-10-26

| Metric | Count |
|---|---|
| Gaps found | 1 |
| Resolved | 1 |
| Escalated | 0 |
