---
phase: 04-native-playable-continuation
verified: 2026-10-26T19:45:12Z
status: passed
score: 5/5 must-haves verified
covered_files:
  - .github/workflows/ci.yml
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
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/04-native-playable-continuation/history/04-VERIFICATION-initial-2026-10-26-15d48708.md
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
  - tests/chips/test_ym2610.c
  - tests/fuzz/state_mutation.c
  - tests/fuzz/state_regressions.json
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
covered_digest: "v3:sha256:22a996107ee329098b94d6d8fd45c0a24feb0b141d35c6dd1b93a57b1981f503"
behavior_unverified: 0
overrides_applied: 0
re_verification:
  previous_status: gaps_found
  previous_score: 4/5
  gaps_closed:
    - "STATE-03: forged sound.ym_irq, timer-running/active, timer-deadline, and busy-deadline relations now reject before live mutation."
  gaps_remaining: []
  regressions: []
---

# Phase 04: Native Playable Continuation Verification Report

**Phase Goal:** Native integrators can safely resume the existing bounded playable machine with complete deterministic continuation in independently loaded instances and fresh processes.
**Verified:** 2026-10-26
**Status:** passed
**Evidence revision:** 66004aeb25a28aeb3a572865e7097f24cb4da5fc
**Re-verification:** Yes — after gap closure. The unchanged initial negative report is preserved in [history](history/04-VERIFICATION-initial-2026-10-26-15d48708.md).

## Goal Achievement

### Observable Truths

| # | Truth | Status | Evidence |
|---|---|---|---|
| 1 | A completed-call snapshot restored into a fresh loaded instance reproduces future guest effects, raw video, exact PCM, and deterministic time, including nonzero sound/timer/filter phase and pending state; capture itself does not execute or emit output. | ✓ VERIFIED | Current python3 tools/verify_sdk.py --suite state: 13/13 named cases, 2,580 assertions. Continuation/machine/YM cases compare uninterrupted and restored futures; capture, pending-interrupt and phase cases are included. |
| 2 | Fresh processes and distinguishable instances continue independently without exporter owners, host pointers, callbacks, or process-local state. | ✓ VERIFIED | Fresh-process and Debug/Release exchange cases passed in the state suite. Eight exchange pairs / 176 assertions passed; isolation 67, repeat restore 37, and process 44 assertions passed. |
| 3 | Malformed, oversized, incompatible, semantically invalid, nested-chip, and OOM imports reject within the tested bounds and preserve the live target, future output, retained RAM address, and persistence ownership. | ✓ VERIFIED | Hostile matrix 48 cases / 1,046 assertions and OOM sweep 856 assertions passed. The new IRQ/timer/busy forged relations reject before callback rebind and live commit; post-rejection witnesses match. |
| 4 | Snapshot-format, replay-behavior, durable-save, and public-ABI identities remain distinct; incompatible identity rejects before mutation, and support claims name only executed combinations. | ✓ VERIFIED | Identity checks passed with 166 assertions and registration checks with 3. The current compatibility matrix records the single executed full-SDK Darwin arm64 AppleClang Debug/Release pair. |
| 5 | Automated continuation, isolation, and import-safety checks detect meaningful state omissions and reach nested chip payloads; public fixtures are rights-audited and private scene data stays local. | ✓ VERIFIED | Omission controls 6 assertions, hostile nested validators and five per-selector negative controls passed. Current tracked-source/public-content scan had zero findings; private local run passed 31 assertions across four future frames without exposing its inputs or identities. |

**Score:** 5/5 truths verified (0 present, behavior-unverified).

### Gap-Closure Checks

| Must-have detail | Status | Evidence |
|---|---|---|
| Forged sound IRQ mismatch returns INVALID_MEDIA / CPU_STATE / MVS_SOUND at the YM IRQ byte before live mutation. | ✓ VERIFIED | gn_state_mvs_ym_irq_relation_valid compares decoded sound state with the staged YM IRQ accessor. Restore discards staged candidates on mismatch before gn_mvs_sound_prepare_state_rebind. The hostile recipe state.sound.ym-irq-mismatch exercises public restore and checks the unchanged witness. |
| Timer-active flags match staged chip timer-running flags in both directions; active deadlines and future busy deadlines respect the source-derived limits. | ✓ VERIFIED | check_wrapper_chip_relation runs after checked traversal and before the YM candidate is accepted. Hostile recipes cover both timer directions, the timer upper bound, and busy window. Boundary-valid timer and busy deadlines remain accepted. |
| Persistent negative controls prove each new relation is active before selectively bypassing it. | ✓ VERIFIED | Current state suite exercised the IRQ, timer, and busy selectors. The harness checks each named precondition, then requires the expected-rejection assertion after the one-shot bypass. |
| Relation documentation maps each enforced claim to a code symbol and executing recipe, and names what remains unenforced. | ✓ VERIFIED | Current docs/state-ym-inventory.md has five map rows; the five recipe IDs also appear in docs/native-state.md and in the current hostile corpus. The docs explicitly exclude the internal IRQ formula and inactive timer deadlines. |
| WR-03 test bypass is single-use, active in the admission-hook build, cleared even on allocation failure, and absent from production. | ✓ VERIFIED | Current stage entry consumes both test flags with std::exchange; state_validation_bypass_hook_is_active_and_single_use covers the hook-only build and allocation failure. Current production archive symbol check found zero test_bypass symbols. |

### Required Artifacts

| Artifact | Expected | Status | Details |
|---|---|---|---|
| include/glueyneo/glueyneo.h | Public native state API and identity types | ✓ VERIFIED | Existing contract remains substantive and is exercised by public state suites. |
| src/instance.c | Canonical MVS decode, staged restore, cross-section IRQ check, no-fail commit | ✓ VERIFIED | IRQ relation is called after YM stage succeeds and before rebind or live writes; failure destroys both staged candidates. |
| src/chips/ym2610_candidate.cpp and .h | Checked canonical YM stage and wrapper/chip relations | ✓ VERIFIED | Traversal, IRQ accessor, timer-running comparison, derived deadline bounds, and one-shot test hooks are implemented and used. |
| third_party/ymfm/src/ymfm_fm.h and ymfm_opn.h | Read-only staged IRQ/timer accessors | ✓ VERIFIED | Accessors expose existing state only; NOTICE, source pins, and rights inventory match. |
| tests/fuzz/state_mutation.c and state_regressions.json | Reachable hostile relations and continuation-preserving rejection witnesses | ✓ VERIFIED | Recipes are generated from valid captures; tests check nested error reason and future output/ownership after rejection. |
| tests/chips/test_ym2610.c | Hook-only admission regression | ✓ VERIFIED | The named test proves one-shot bypass behavior and clearing after failed allocation. |
| tests/sdk/test_state.c, state_process.c, test_state_exchange.py | Public continuation, process, isolation, and exchange evidence | ✓ VERIFIED | Present, registered with CTest, and covered by current passing state suite/full CTest. |
| tools/verify_sdk.py and tools/mvs/qualify_local_state.py | Fail-closed public suite and local-only selected-scene runner | ✓ VERIFIED | State suite passed on current source; private run produced only generic local outcomes. |
| docs/native-state.md, docs/state-ym-inventory.md, docs/rights-inventory.md | Current continuation, relation, and provenance contracts | ✓ VERIFIED | Substantive documentation matches code/tests; rights inventory checks pass. |

**Artifacts:** 9/9 verified. Plan artifact queries for Plans 04-09, 04-10, and 04-11 passed 7/7, 4/4, and 2/2 respectively. The older passed artifacts received the required existence/basic-sanity regression check.

### Key Link Verification

| From | To | Via | Status | Details |
|---|---|---|---|---|
| gn_state_restore_v1 in src/instance.c | staged YM candidate in src/chips/ym2610_candidate.cpp | IRQ accessor and comparison before rebind | ✓ WIRED | Private declaration/definition, C++ linkage, staged call order, and hostile behavior verified. |
| YM state stage | ymfm staged chip state | timer_running and irq_state accessors | ✓ WIRED | Candidate wrapper check runs after traversal; direct accessors read staged chip state. |
| Hostile corpus | public restore and YM validator | mutation recipes and negative-control selectors | ✓ WIRED | Current hostile/OOM suites pass, including named per-relation prechecks. |
| Public state suite | CTest, sanitizer, and CI entry points | exact required test inventory | ✓ WIRED | Current verify_sdk state and sanitizer suites passed; full Debug CTest passed. |
| Rights inventory | public-content verifier | digest and source-revision checks | ✓ WIRED | Inventory unit test, revision check, and current-source scan passed. |

The generic key-link query could not infer the cross-file C/C++ symbol links and returned “Target not referenced in source.” Manual symbol tracing and the current behavior tests confirm the links above; this was a query-pattern limitation, not missing wiring.

### Data-Flow Trace (Level 4)

| Artifact | Data variable | Source | Produces real data | Status |
|---|---|---|---|---|
| Native state restore | decoded guest/chip state | Caller-owned canonical snapshot plus immutable media from the independently loaded instance | Yes | ✓ FLOWING |

No rendered UI or database-backed values are part of this native-core phase.

### Behavioral Spot-Checks

| Behavior | Command | Result | Status |
|---|---|---|---|
| Continuation, identity, isolation, hostile imports, OOM, process exchange | python3 tools/verify_sdk.py --suite state | 13/13 named cases, 2,580 assertions; includes the distinct Debug/Release exchange (8 pairs, 176 assertions) | ✓ PASS |
| Address/undefined/thread sanitizer coverage | python3 tools/verify_sdk.py --suite sanitizer | ASan/UBSan 10/10 and TSan 3/3; 579,076 assertions | ✓ PASS |
| Full Debug SDK regression | ctest --preset sdk-debug --no-tests=error --output-on-failure | 74/74 passed, 0 skipped, 357.33 seconds | ✓ PASS |
| Selected private scene continuation | Local-only qualify_local_state.py --run-local using the existing readable local configuration | 31 assertions, four future frames; independent processes, equal traces, atomic invalid import, and historical SRAM restoration all true | ✓ PASS |
| CI policy | python3 tools/verify_sdk.py --suite ci-policy | 2/2 policy checks passed | ✓ PASS |
| Rights inventory and current tracked sources | Inventory unittest plus public_content.scan_inputs(history_text='') | Inventory passed; source-only scan passed with 0 findings | ✓ PASS |
| Focused admission/closure seams | Focused CTest: z80 admission contract, YM2610 admission, state minimizer, host closure, runtime host source audit | 5/5 passed | ✓ PASS |
| Production test-hook exclusion | nm build/sdk-debug/libglueyneo.a filtered for test_bypass | 0 symbols | ✓ PASS |
| Full-history public-content scan | Existing historical scan disposition | Not passed or repeated; known history-total-limit deferral remains | ? DEFERRED |

The private configuration path, media/configuration/schedule identities, and scene bytes are intentionally omitted. The current tracked-source scan passed; this report does not claim the full-history scan passed.

### Requirements Coverage

| Requirement | Source plans | Status | Evidence |
|---|---|---|---|
| STATE-01 | 04-01 through 04-05, 04-07, 04-08 | ✓ SATISFIED | Exact future guest/video/PCM/time comparisons in the current state, process, exchange, and private-scene evidence. |
| STATE-02 | 04-04, 04-05, 04-07, 04-08 | ✓ SATISFIED | Fresh exporter/importer processes, different-instance isolation, repeat restore, and current Debug/Release exchange. |
| STATE-03 | 04-01 through 04-04, 04-06, 04-08 through 04-11 | ✓ SATISFIED | Hostile/OOM import regressions and all four new YM cross-section/wrapper relation mutations reject atomically. |
| STATE-04 | 04-01, 04-04 through 04-08 | ✓ SATISFIED | Separate identity checks and pre-mutation rejection cases pass. |
| EVID-05 | 04-01 through 04-11 | ✓ SATISFIED | Omission controls, nested hostile recipes, allocation failure witnesses, rights checks, and current public test entry points pass. |

The 11 plan frontmatters declare exactly STATE-01 through STATE-04 and EVID-05; these match all five Phase 04 roadmap requirements. No plan-owned requirement is orphaned.

### Test Quality Audit

| Test file | Linked requirements | Active / skipped | Circular | Assertion strength | Verdict |
|---|---|---|---|---|---|
| tests/sdk/test_state.c | STATE-01 through STATE-04, EVID-05 | Active / 0 skipped | No | Behavioral: compares complete future observations and retained ownership | ✓ PASS |
| tests/fuzz/state_mutation.c | STATE-03, EVID-05 | Active / 0 skipped | No | Behavioral: named forged mutations, exact rejection detail, post-rejection witness | ✓ PASS |
| tests/sdk/state_process.c and test_state_exchange.py | STATE-01, STATE-02, STATE-04 | Active / 0 skipped | No | Behavioral: exporter exit, independent import, full future trace | ✓ PASS |
| tests/chips/test_ym2610.c | STATE-03, EVID-05 | Active / 0 skipped | No | Value/behavioral: hook acceptance, single-use rejection, allocation-failure clearing | ✓ PASS |

The uninterrupted execution is the independent continuation witness for restore equivalence; it establishes deterministic continuation, not hardware truth. No disabled tests or circular expected-value generators were found.

### Anti-Patterns Found

| File | Line | Pattern | Severity | Impact |
|---|---|---|---|---|
| None | — | No TBD/FIXME/XXX/PLACEHOLDER markers in the focused runtime, test, or contract files; no empty implementations or disabled requirement tests found. | — | No blocker. A broad xit( scan only matched SystemExit, a lexical false positive. |

### Plan Prohibition Disposition

Plan 04-08's publication prohibition is explicitly resolved by the user-supplied AGENTS.md public-repository hygiene rules: commercial media, private states/captures, and private test outputs stay outside Git/public CI, and redistribution requires established rights. The current tracked-source scan has zero findings. The history-size-limited scan remains an explicit limitation, not a claimed pass. No private input or output was published in this work.

### Review Findings Assessment

- WR-02 is closed by the current staged IRQ/timer/busy checks, hostile recipes, persistent negative controls, and exact docs map.
- WR-03 is closed by the unified test-hook guard, std::exchange at stage entry, admission regression, and zero production bypass symbols.
- WR-01 remains a non-blocking range-hardening advisory. The held FM output visitor has no int16 range check, so forged out-of-range values can be accepted. They do not overflow the current deterministic audio path: the source YM output path clamps live values to int16; arbitrary int32 inputs to the MVS mixer remain within int64 for the weighted mix; the checked Q1.30 coefficient absolute-sum bound is 1,431,737,156, giving a worst-case filter accumulator below 2.31e18, under INT64_MAX, before the final saturating int16 conversion. This does not block safe continuation or any required observable truth. No broader YM range or hardware claim is made.

### Advisory (New Scope, Unevidenced)

None. The WR-01 note above is a previously recorded review warning assessed against the current arithmetic, not a new unevidenced Step 7 blocker.

### Human Verification Required

None. This is a native-core infrastructure phase with no user-facing UI or external service. The state transitions and ownership invariants have named behavioral tests; the selected scene was verified by the existing local process harness.

### Gaps Summary

No remaining gaps found. The carried WR-02 failure is closed by current code and current deterministic evidence. The full-history content scan remains at its documented history-total-limit, while the current tracked-source inventory/content scan passes. The prior negative report remains unchanged in the linked history copy.

---
Verified: 2026-10-26T19:45:12Z
Verifier: gsd-verifier
