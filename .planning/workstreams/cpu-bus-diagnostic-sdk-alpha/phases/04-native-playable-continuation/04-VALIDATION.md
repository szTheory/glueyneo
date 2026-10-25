---
phase: "04"
slug: "native-playable-continuation"
status: draft
nyquist_compliant: false
wave_0_complete: false
created: "2026-10-25"
---

# Phase 04 — Validation Strategy

This is the reconciled contract for eight plans / seventeen tasks / seven waves. No continuation, hostile-input, sanitizer, exchange or private-scene campaign has run for this phase. All execution results remain pending. COVERAGE.md maps every requirement/decision/research constraint; EDGE-DECISIONS.md preserves all seven probe items.

## Test Infrastructure

| Property | Value |
|----------|-------|
| Framework | Existing CTest, Unity and Python process/consumer harnesses |
| Config files | `CMakeLists.txt`, `CMakePresets.json` |
| Quick run | `cmake --preset sdk-debug && cmake --build --preset sdk-debug`, then the exact named selector below with `--no-tests=error`; direct SDK suites reject unknown/zero cases |
| Full suite | `ctest --preset sdk-debug --output-on-failure` after building the matching preset |
| Runtime | Unmeasured for new tests; measure during execution rather than present an estimate as evidence |

## Sampling Rate

- After each task: its affected API/codec/integration check plus relevant existing SDK contracts.
- After each wave: full SDK Debug CTest with no-tests treated as an error.
- Parser and allocation cases: affected ASan/UBSan lane; distinguishable concurrent instances: supported TSan lane. Record unsupported/tool failures explicitly.
- Before verify-work: complete public suite, fresh-process same-build continuation, named bidirectional Debug/Release exchange and separate local private-scene evidence.
- Bound individual invocations by execution, output, memory and wall time; measure feedback latency during execution. No lifetime run counters.

## Per-Task Verification Map

All paths are checkout-root-relative. CTest commands below assume their creating task has configured and built the full SDK. Direct suites use the existing sdk_diagnostic target. No CPU-only owned preset substitutes for SDK execution.

| Task | Wave | Requirements | Test / exact post-build command | Threat Ref | Status |
|---|---|---|---|---|---|
| 04-01-01 | 1 | STATE-01/03/04, EVID-05 | `build/sdk-debug/sdk_diagnostic state-tracer` | T-04-01/02/03 | Pending |
| 04-01-02 | 1 | STATE-03/04, EVID-05 | `build/sdk-debug/sdk_diagnostic state-identity` | T-04-02/03 | Pending |
| 04-01-03 | 1 | STATE-01/04, EVID-05 | `ctest --preset sdk-debug --no-tests=error -R '^sdk_state_(tracer\|identity)$' --output-on-failure` | T-04-01/02 | Pending |
| 04-02-01 | 2 | STATE-01/03, EVID-05 | `ctest --preset sdk-debug --no-tests=error -R '^z80_admission_contract$' --output-on-failure` | T-04-04 | Pending |
| 04-02-02 | 2 | STATE-03, EVID-05 | Same Z80 command; named allocation/cleanup assertions required | T-04-05 | Pending |
| 04-03-01 | 2 | STATE-01/03, EVID-05 | `build/sdk-debug/sdk_diagnostic state-ym` | T-04-06 | Pending |
| 04-03-02 | 2 | STATE-03, EVID-05 | Same state-ym command; every C++ allocation/exception assertion required | T-04-07 | Pending |
| 04-04-01 | 3 | STATE-01/02/03/04, EVID-05 | `build/sdk-debug/sdk_diagnostic state-machine` | T-04-08/10 | Pending |
| 04-04-02 | 3 | STATE-01/03/04, EVID-05 | `build/sdk-debug/sdk_diagnostic state-machine && build/sdk-debug/sdk_diagnostic state-identity` | T-04-08/09 | Pending |
| 04-05-01 | 4 | STATE-01, EVID-05 | `ctest --preset sdk-debug --no-tests=error -R '^sdk_state_(continuation\|controls)$' --output-on-failure` | T-04-11 | Pending |
| 04-05-02 | 4 | STATE-02/04, EVID-05 | `ctest --preset sdk-debug --no-tests=error -R '^sdk_state_(isolation\|repeat)$' --output-on-failure` | T-04-12 | Pending |
| 04-06-01 | 5 | STATE-03/04, EVID-05 | `ctest --preset sdk-debug --no-tests=error -R '^sdk_state_hostile$' --output-on-failure` | T-04-13/15 | Pending |
| 04-06-02 | 5 | STATE-03, EVID-05 | `ctest --preset sdk-debug --no-tests=error -R '^sdk_state_(oom\|minimizer)$' --output-on-failure` | T-04-14 | Pending |
| 04-07-01 | 6 | STATE-01/02, EVID-05 | `ctest --preset sdk-debug --no-tests=error -R '^sdk_state_process$' --output-on-failure` | T-04-16/17 | Pending |
| 04-07-02 | 6 | STATE-01/02/04, EVID-05 | Configure/build sdk-debug and new sdk-release; `python3 tests/sdk/test_state_exchange.py --debug-runner build/sdk-debug/sdk_state_process --release-runner build/sdk-release/sdk_state_process --mode exchange` | T-04-16/17 | Pending |
| 04-08-01 | 7 | All five | `python3 tools/verify_sdk.py --suite state`; sanitizer/full-suite commands below | T-04-19 | Pending |
| 04-08-02 | 7 | All five | `python3 tools/mvs/qualify_local_state.py --self-test`; then `python3 tools/mvs/qualify_local_state.py --run-local --config "$GLUEYNEO_PRIVATE_STATE_CONFIG"` | T-04-18 | Pending / local input prerequisite |

The backslashes before table pipe separators are Markdown escapes, not command bytes. Use the regex selector in each PLAN verbatim when running. Every runnable command has an immediately adjacent fails_when in the plans: nonzero command, unknown/missing test, zero executed assertions, unexpected crash/timeout/sanitizer error, missing exact observation or mismatched provenance fails. An expected-failure control succeeds only for its intended assertion signature, with a clean control; CTest WILL_FAIL alone is insufficient.

### Build and harness creation dependencies

- 04-01-01 creates state-tracer dispatch/tests and real API/CPU codec in existing sdk_diagnostic; 04-01-02 adds state-identity; 04-01-03 registers sdk_state_tracer/identity.
- 04-02 expands existing z80_admission_contract; 04-03 creates state-ym dispatch in existing sdk_diagnostic. Separate inventory output paths keep wave2 file ownership disjoint.
- 04-04 creates state-machine dispatch in sdk_diagnostic and integrates complete native machine state.
- 04-05-01 creates sdk_state_test and continuation/controls cases before 04-05-02 expands it with isolation/repeat.
- 04-06-01 creates sdk_state_mutation/hostile and public recipes before 04-06-02 adds OOM/minimizer.
- 04-07-01 creates sdk_state_process helper/Python driver/CTest before 04-07-02 adds full sdk-release and bidirectional exchange; actual distinct runners must be prepared explicitly.
- 04-08 creates the exact required-name local CI route and the opt-in private local wrapper. Private payloads remain outside Git/public CI; absent private inputs remain blocked.

### Exact additional sampling commands

After each wave: `cmake --preset sdk-debug && cmake --build --preset sdk-debug && ctest --preset sdk-debug --no-tests=error --output-on-failure`.

Parser/OOM sanitizer lane: `cmake --preset sdk-asan-ubsan && cmake --build --preset sdk-asan-ubsan && ctest --preset sdk-asan-ubsan --no-tests=error -R '^sdk_state_(hostile|oom|continuation|controls)$' --output-on-failure`.

Independent-instance TSan lane: `cmake --preset sdk-tsan && cmake --build --preset sdk-tsan && ctest --preset sdk-tsan --no-tests=error -R '^sdk_state_(isolation|repeat)$' --output-on-failure`.

Full-SDK pair preparation: `cmake --preset sdk-debug && cmake --build --preset sdk-debug && cmake --preset sdk-release && cmake --build --preset sdk-release`, then 04-07-02 exchange command. Same-build process continuation must pass before pair support can be claimed. Configure the exchange CTest with both distinct executable paths; do not recursively build inside CTest. Unsupported sanitizer/toolchain results remain explicit rather than green; named exchange support contains passing pairs only.

### Coverage expectations and measurement gate

STATE-01 requires exact future guest effects/raw pixels/PCM/time at load/reset/raw/frame/STOP/IRQ boundaries and meaningful nonzero carry/timer/filter/calendar/watchdog/bank state. STATE-02 requires serial/interleaved/concurrent distinct owners and a terminated exporter before fresh-process import. STATE-03 requires every outer/nested/mismatch/OOM rejection to preserve subsequent witness continuation, host ownership and retained addresses. STATE-04 requires independent IDs, normalized equivalent identity, every mismatch gate, repeated restore and actual named bidirectional pair. EVID-05 requires intended-assertion omission controls, reached nested validators and public/private separation. EDGE-DECISIONS.md keeps all three unclassified assumptions visible; none is auto-dismissed.

Measure exact profile capacity/payload, C/C++ staging high-water and lifetime accounting, maximum import work and per-test feedback latency during 04-04/06/08. The source-derived 219136-byte mutable-array subtotal is not a cap or measured footprint. Focused checks target <60s; split slow invocations into complete deterministic subsets rather than relaxing coverage. Preserve failed/unknown outcomes and current source/build/input identities.

## Wave 0 Requirements

- [ ] Register focused state API/codec tests and public fixture continuation witness in existing CTest infrastructure.
- [ ] Add explicit canonical machine/chip inventory and exact-consumption validation tests.
- [ ] Add nested C and C++ allocation injection and rejection witness checks.
- [ ] Add fresh-process helper, omission controls and deterministic nested-state mutation cases.
- [ ] Add a full-SDK Release configuration and bidirectional exchange runner.
- [x] Reconcile final task IDs, threat references, test names and creation dependencies before planning completion; implementation scaffolds remain pending in their creating tasks above.

These are work to implement in execution, not existing functionality. No additional test framework is selected.

## Manual-Only Verifications

None planned. All Phase 04 machine-observable criteria have automated routes. Missing private input or unavailable sanitizer/toolchain remains explicitly blocked/unknown; it does not become a pass or a ceremonial approval. Hardware accuracy, device queues, host disk durability and broader platform compatibility are outside these claims.

## Validation Sign-Off

- [ ] All tasks have automated verification or explicit earlier harness-creation dependencies.
- [ ] Sampling continuity has no three consecutive unverified tasks.
- [ ] Every missing target has a creating task before first use.
- [ ] No watch-mode flags; no test selection may pass with zero tests.
- [ ] Measured per-invocation bounds and latency recorded during execution.
- [ ] `nyquist_compliant: true` only when its installed validation requirements are satisfied.

Approval: pending implementation evidence. Draft status does not imply executed tests.
