---
phase: 04-native-playable-continuation
verified: 2026-10-30T04:26:14Z
status: passed
score: 5/5 must-haves verified
covered_files:
  - .github/workflows/ci.yml
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/REQUIREMENTS.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/ROADMAP.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/04-native-playable-continuation/04-01-PLAN.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/04-native-playable-continuation/04-01-SUMMARY.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/04-native-playable-continuation/04-02-PLAN.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/04-native-playable-continuation/04-02-SUMMARY.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/04-native-playable-continuation/04-03-PLAN.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/04-native-playable-continuation/04-03-SUMMARY.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/04-native-playable-continuation/04-04-PLAN.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/04-native-playable-continuation/04-04-SUMMARY.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/04-native-playable-continuation/04-05-PLAN.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/04-native-playable-continuation/04-05-SUMMARY.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/04-native-playable-continuation/04-06-PLAN.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/04-native-playable-continuation/04-06-SUMMARY.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/04-native-playable-continuation/04-07-PLAN.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/04-native-playable-continuation/04-07-SUMMARY.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/04-native-playable-continuation/04-08-PLAN.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/04-native-playable-continuation/04-08-SUMMARY.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/04-native-playable-continuation/04-09-PLAN.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/04-native-playable-continuation/04-09-SUMMARY.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/04-native-playable-continuation/04-10-PLAN.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/04-native-playable-continuation/04-10-SUMMARY.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/04-native-playable-continuation/04-11-PLAN.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/04-native-playable-continuation/04-11-SUMMARY.md
  - CMakeLists.txt
  - CMakePresets.json
  - docs/native-state.md
  - docs/rights-inventory.md
  - docs/state-ym-inventory.md
  - docs/testing.md
  - include/glueyneo/glueyneo.h
  - src/chips/ym2610_candidate.cpp
  - src/chips/ym2610_candidate.h
  - src/chips/z80_candidate.c
  - src/chips/z80_candidate.h
  - src/instance.c
  - src/mvs/mvs_bus.c
  - src/sdk_private.h
  - tests/chips/check_ym2610.py
  - tests/chips/check_z80_source.py
  - tests/chips/test_ym2610.c
  - tests/chips/test_z80.c
  - tests/fixture/ORACLE.md
  - tests/fixture/rights-manifest.json
  - tests/fuzz/state_mutation.c
  - tests/fuzz/state_regressions.json
  - tests/fuzz/test_state_controls.py
  - tests/fuzz/verify_state_controls.py
  - tests/sdk/state_fixture.h
  - tests/sdk/state_process.c
  - tests/sdk/test_sdk.c
  - tests/sdk/test_state.c
  - tests/sdk/test_state_exchange.py
  - tests/workflow/test_public_content.py
  - third_party/ymfm/src/ymfm_fm.h
  - third_party/ymfm/src/ymfm_fm.ipp
  - third_party/ymfm/src/ymfm_opn.cpp
  - third_party/ymfm/src/ymfm_opn.h
  - tools/mvs/qualify_local_state.py
  - tools/public_content.py
  - tools/verify_sdk.py
covered_digest: "v4:sha256:d60246fd34297e9a329c6b47611b9e5a921992854c2375fcf3b6c7367d904927"
behavior_unverified: 0
overrides_applied: 0
decision_coverage:
  honored: 20
  total: 20
  not_honored: []
re_verification:
  previous_status: passed
  gaps_closed: []
  gaps_remaining: []
  regressions: []
human_verification: []
---

# Phase 04: Native Playable Continuation Verification Report

**Phase Goal:** Native integrators can safely resume the existing bounded playable machine with complete deterministic continuation in independently loaded instances and fresh processes.
**Verified:** 2026-10-30
**Status:** passed
**Source revision:** `728a5ed8e467685e2ac4de0655810e2718c55e61`
**Assessment:** Current-source goal reassessment after later milestone phases and the bounded 2026-10-30 repair. This is not a re-execution of all phase campaigns. The earlier accepted report is preserved byte-for-byte at [history/04-VERIFICATION-accepted-2026-10-26.md](history/04-VERIFICATION-accepted-2026-10-26.md); its SHA-256 matched the overwritten report before this update. The original negative report remains at [history/04-VERIFICATION-initial-2026-10-26-15d48708.md](history/04-VERIFICATION-initial-2026-10-26-15d48708.md).

## Goal Achievement

The five roadmap success criteria are the scored truths. Plan-specific details are folded into those truths where they refine the same behavior; all eleven plans and their requirements were reviewed. All 65 declared plan artifacts passed the artifact check. The key-link check's source-pattern heuristic missed several C/C++ and documentation edges, so those links were traced manually below.

### Observable Truths

| # | Truth | Status | Evidence |
|---|---|---|---|
| 1 | A completed-call snapshot restores into a fresh matching loaded MVS instance and produces the uninterrupted future guest effects, raw video, exact PCM and deterministic time, including nonzero CPU/chip/audio/timer/filter state; capture does not advance execution or emit host output. | ✓ VERIFIED | Current-source `python3 tools/verify_sdk.py --suite state` passed 13/13 named CTests and 2,619 assertions at `728a5ed8`. Continuation, machine, YM and capture-boundary cases compare future observations. The selected private scene was independently rerun through the local qualifier: 31 assertions, four future frames, exact trace equality, historical SRAM restored and invalid import atomic. No private input, output or identity was recorded here. |
| 2 | Fresh processes and distinguishable instances continue independently after exporter exit and repeated restores, with callbacks, output buffers, persistence ownership and retained SRAM addresses remaining destination-owned. | ✓ VERIFIED | Current state suite includes process exchange, isolation and repeat cases. A separate named check, `ctest --test-dir build/sdk-debug --no-tests=error -R '^sdk_state_process$' --output-on-failure`, passed 1/1 in 6.36 seconds. The exchange suite covers a real bidirectional full-SDK Debug/Release pair; the private run also reported independent processes. |
| 3 | Malformed, truncated, oversized, incompatible, semantically invalid, nested-chip and allocation-failure imports reject with bounded diagnostics before live mutation; later output, persistence ownership and retained addresses remain intact. | ✓ VERIFIED | Current state suite passed the 48-case hostile matrix / 1,085 assertions and 856 OOM assertions, alongside identity, isolation and continuation witnesses. YM IRQ/timer/busy relation controls and boundary-valid cases run through the executing nested validators. The 2026-10-30 timer overflow repair now latches LIMIT until reset and accepts the representable `UINT64_MAX` deadline; its admission/YM regression passed. |
| 4 | Snapshot, replay, durable-save and ABI identities remain distinct; canonical explicit-byte-order data is independent of host struct layout, and only tested exchange combinations are claimed. | ✓ VERIFIED | Identity checks passed 166 assertions; registration checks passed 3. Cross-build exchange was exercised only for the recorded Darwin arm64 / AppleClang 21.0.0.21000101 full-SDK Debug/Release pair. The report makes no additional platform, toolchain or hardware compatibility claim. |
| 5 | Automated omission controls fail on meaningful missing state; hostile cases reach nested chip validation; public fixtures and dependency bytes are rights-audited; private scene evidence stays local. | ✓ VERIFIED | The current suite ran the omission controls and nested hostile recipes; the corrected hostile supervisor validates each emitted case/assertion denominator and reports 48/1,085. Current rights/provenance checks report zero errors and the tracked-source public-content scan reports zero findings. Stable sanitizer evidence passed 13 ASan/UBSan tests, 3 TSan tests, 8 installed-consumer cases and 2 native-audio checks (26 lane executions / 580,059 assertions; no unsupported lanes). The current private-scene pass is local only. |

**Score:** 5/5 roadmap truths verified; plan-specific acceptance details are included in the evidence above and in the coverage tables below.

### Current Evidence and Limits

- The current state-suite run used the clean source revision `728a5ed8`; it passed 13 named CTests / 2,619 assertions. The preserved raw test output is `build/sdk-debug/verify-sdk/logs/state.log`.
- The stable sanitizer campaign is source-bound to `cee23b84b828840857235c0ee051651668c3d9c1`, after the runtime repair and before later evidence-only commits. Its preserved report is `build/phase04-resumption/sanitizer-stable-summary.json`. The earlier sanitizer invocation that refused a changing source identity remains preserved and is not counted as a pass.
- The subsequent local display wrapper failed while reading a nonexistent `--output` file. The underlying `SDK_VERIFY` sanitizer result was parsed directly and passed; the wrapper error is not represented as a test failure or as a clean wrapper run.
- Full `sdk-debug` CTest was not rerun on the current repair revision. Its previous 74/74 result remains historical. Current claims are limited to the source-bound state suite, named process test, stable sanitizer evidence and private local route described here. No hosted CI, broad compatibility, hardware-truth or platform-support claim is made.
- The phase is the first phase of current milestone v0.2, so there is no earlier current-milestone phase regression gate. Archived v0.1 receipts remain historical.

### Required Artifacts

| Artifact | Expected | Status | Details |
|---|---|---|---|
| `include/glueyneo/glueyneo.h`, `src/instance.c` | Public versioned capture/restore surface and implementation | ✓ VERIFIED | API entrypoints route to diagnostic or MVS codecs; capture validates eligibility, capacity, overlap and ownership before writing. Restore stages and validates candidates before committing live state. |
| `src/chips/z80_candidate.c`, `src/chips/ym2610_candidate.cpp`, `third_party/ymfm/src/*` | Independent staged chip continuation with destination binding | ✓ VERIFIED | Z80 and YM codecs validate decoded state; YM callbacks and wrapper/chip IRQ/timer relations are rebound and checked before commit. |
| `tests/sdk/test_state.c`, `tests/sdk/state_process.c`, `tests/sdk/test_state_exchange.py` | Observable continuation, independent processes and exchange | ✓ VERIFIED | Executed by required state inventory; future values are compared after restoring into independently loaded instances and child processes. |
| `tests/fuzz/state_mutation.c`, `tests/fuzz/verify_state_controls.py`, `tests/fuzz/test_state_controls.py` | Nested hostile-input, OOM, and fail-closed controls | ✓ VERIFIED | Supervisor now checks result structure and exact reported/emitted case and assertion totals; nested recipes and negative controls execute. |
| `docs/native-state.md`, `docs/state-ym-inventory.md` | Current wire, ownership and enforced-relation contract | ✓ VERIFIED | Relation claims map to named validators and hostile recipes, with explicit non-enforcement notes. |
| `.github/workflows/ci.yml`, `tools/verify_sdk.py`, `CMakeLists.txt` | Required state suite and sanitizer routing | ✓ VERIFIED | Existing test inventory is fail-closed on required names and nonzero evidence. Sanitizer evidence is reported with its exact source revision. |
| `tests/fixture/rights-manifest.json`, `docs/rights-inventory.md`, `tools/public_content.py` | Fixture/dependency rights provenance and publication scan | ✓ VERIFIED | Rights digest/revision checks and source-only content scan passed; no private media or state data is included in the report. |

### Key Link Verification

| From | To | Via | Status | Details |
|---|---|---|---|---|
| Public API header | `src/instance.c` | Exported capture/restore definitions | ✓ WIRED | C consumer test includes and calls the public API; restore branches into diagnostic or MVS path. |
| `src/instance.c` | Z80 and YM candidates | Stage, validate, rebind, commit | ✓ WIRED | Candidate validators run before live commit; the current hostile and YM relation tests exercise the links. |
| SDK continuation tests | Public capture/restore API | Loaded fixture, capture, restore, future observation | ✓ WIRED | Test-only seeds establish starting states; the continuation result comes from the real machine execution. |
| Fresh-process harness | SDK process runner | Exporter exit, serialized bytes, independent importer | ✓ WIRED | Named process test passed; exchange runner verifies both supported build directions. |
| Hostile recipe corpus | Mutation runner and result supervisor | Named mutation, expected-rejection assertion, parsed `SDK_RESULT` | ✓ WIRED | Current state suite reports verified hostile counts; reporter regressions reject malformed or inconsistent totals. |
| CMake / CI | SDK state verifier | Registered tests and exact required inventory | ✓ WIRED | `tools/verify_sdk.py` verifies the required names and nonzero assertions; configured local and sanitizer routes are present. |
| Rights manifest | Rights/content tests | Recorded bytes and source revision checks | ✓ WIRED | Inventory test and source-only scan passed; current review disposition records zero open findings. |

### Data-Flow Trace (Level 4)

| Artifact | Data variable | Source | Produces real data | Status |
|---|---|---|---|---|
| `gn_state_capture_v1` / MVS encoder | Serialized state buffer | Loaded instance's guest, board, CPU, sound and YM state | Yes; the caller-owned buffer receives canonical encoded state, not a static result | ✓ FLOWING |
| `gn_state_restore_v1` / MVS staging | Candidate decoded sections | Supplied bytes checked against schema, identity and destination media | Yes; candidates are validated/rebound before destination state is committed | ✓ FLOWING |
| Continuation tests | Guest effects, raw video, PCM and elapsed emulated time | Future execution of uninterrupted and restored instances | Yes; tests compare observed values and traces | ✓ FLOWING |

There is no rendered UI or database path in this native-library phase.

### Behavioral Spot-Checks

| Behavior | Command | Result | Status |
|---|---|---|---|
| Full required continuation/state behaviors at current source | `python3 tools/verify_sdk.py --suite state` | SDK_VERIFY pass at `728a5ed8`; 13/13 named cases, 2,619 assertions | ✓ PASS |
| Fresh-process export/import after exporter exit | `ctest --test-dir build/sdk-debug --no-tests=error -R '^sdk_state_process$' --output-on-failure` | 1/1 passed in 6.36 seconds | ✓ PASS |
| Selected private MVS scene, local-only route | Sanctioned local qualifier using the source-built MVS importer | 31 assertions; four future frames; exact trace equality; historical SRAM restore and invalid-import atomicity passed | ✓ PASS |
| Stable sanitizer routes | `python3 tools/verify_sdk.py --suite sanitizer` at `cee23b84` | ASan/UBSan 13/13; TSan 3/3; 8 consumers and 2 native-audio checks; 0 unsupported lanes | ✓ PASS |

### Probe Execution

Not applicable. No plan declares a `probe-*.sh`, and the phase has no conventional migration/tooling probe contract.

### Requirements Coverage

| Requirement | Source plans | Status | Evidence |
|---|---|---|---|
| STATE-01 | 04-01 through 04-08 | ✓ SATISFIED | Current continuation/machine/YM and capture-boundary cases compare post-restore guest effects, pixels, PCM and time. |
| STATE-02 | 04-04 through 04-08 | ✓ SATISFIED | Process exchange, repeat restore, isolation and destination ownership cases pass; named process check independently passed. |
| STATE-03 | 04-01 through 04-11 | ✓ SATISFIED | Current malformed/nested/OOM/relation controls reject atomically; hostile 48/1,085 and OOM 856 assertions pass. |
| STATE-04 | 04-01, 04-04 through 04-08 | ✓ SATISFIED | Distinct identities and the tested bidirectional Debug/Release exchange pair pass; platform claim remains limited to the tested Darwin arm64 toolchain. |
| EVID-05 | 04-01 through 04-11 | ✓ SATISFIED | Required omission controls, nested recipes, rights checks and fail-closed verifier passed. |

No orphaned phase requirements were found. The active workstream maps these five requirements to Phase 04.

### Test Quality Audit

| Test file(s) | Linked requirement | Disabled | Circular expected values | Assertion level | Verdict |
|---|---|---:|---:|---|---|
| `tests/sdk/test_state.c`, `tests/sdk/state_fixture.h` | STATE-01, STATE-03, STATE-04 | 0 | 0 | Multi-step/value comparisons of guest, video, PCM and time | ✓ PASS |
| `tests/sdk/state_process.c`, `tests/sdk/test_state_exchange.py` | STATE-01, STATE-02, STATE-04 | 0 | 0 | Independent child-process continuation and exact trace equality | ✓ PASS |
| `tests/fuzz/state_mutation.c`, `tests/fuzz/verify_state_controls.py`, `tests/fuzz/test_state_controls.py` | STATE-03, EVID-05 | 0 | 0 | Named validation/rejection assertions, parsed result denominator | ✓ PASS |
| `tests/chips/test_z80.c`, `tests/chips/test_ym2610.c`, `tests/chips/check_ym2610.py` | STATE-01, STATE-03 | 0 | 0 | State transition, future output, boundary and failure-injection values | ✓ PASS |
| `tests/workflow/test_public_content.py` and rights fixtures | EVID-05 | 0 | 0 | Rights digest/source identity and publication-policy assertions | ✓ PASS |

The identified write operations create child-process traces or temporary archives used by the tests; they do not generate expected machine values from the implementation under test. The public fixture provenance is documented in `tests/fixture/ORACLE.md`. **Disabled tests:** 0. **Circular patterns:** 0. **Insufficient assertions:** 0.

### Anti-Patterns Found

| File | Line | Pattern | Severity | Impact |
|---|---:|---|---|---|
| `src/instance.c` | 959 | Comment records unmodeled calendar interrupt-output commands as an upstream TODO | Info | Bounded hardware-scope limitation; unrelated to snapshot continuation and no unreferenced `TBD`/`FIXME`/`XXX` debt markers were found. |

Empty returns found in test/report helpers are defensive parse fallbacks; placeholder paths are synthetic public-content test canaries. No production stub, hollow state path or console-only implementation was found.

### Review and Security Disposition

The independent focused repair review at `cea9fd6c` is clean (0 Critical, 0 Warning, 0 Info findings across the seven repair files). The phase review disposition records 8 findings and 0 open rows; WR-04 and WR-05 are fixed with current runtime/reporting regressions. The security audit reconciles 29 planned threats with 0 open. WR-01 and three diagnostic/robustness Info items remain explicitly deferred; the WR-01 disposition says current bounded mixing/filtering and final saturation meet the required truth, and this report makes no broader semantic-validity claim.

### Human Verification Required

N/A — infrastructure/foundation phase with no user-facing elements. All acceptance criteria have current automated behavioral evidence, including the private local continuation criterion. `human_verification` is empty.

### Gaps Summary

No roadmap truth or required artifact is missing or unwired. The current source supports the bounded continuation goal. The prior report's private pass is historical; this reassessment obtained a new source-bound local result and did not expose private inputs or outputs. Full CTest remains a prior-revision receipt and is not claimed as rerun. Only the tested Darwin arm64 AppleClang Debug/Release combination is asserted; unsupported platforms and broader hardware behavior remain unqualified.

### Decision Coverage

All 20 trackable decisions in `04-CONTEXT.md` are honored by shipped artifacts. The GSD decision-coverage gate reports no unhonored decisions.

---

_Verified: 2026-10-30T04:26:14Z_
_Verifier: gsd-verifier_
