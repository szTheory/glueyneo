---
phase: 04-native-playable-continuation
verified: 2026-10-26T00:00:00Z
status: gaps_found
score: 4/5 must-haves verified
covered_files:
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
  - docs/native-state.md
  - src/chips/ym2610_candidate.cpp
  - src/instance.c
  - tests/fuzz/state_mutation.c
covered_digest: "v3:sha256:2bbd263a5ebd5a4ddb38795a7ba7c6fe0fe75b44543859cfc6e5345389a3fee2"
behavior_unverified: 0
overrides_applied: 0
gaps:
  - truth: "STATE-03 / docs/native-state.md: semantically invalid snapshot data, including invalid nested chip relations, is rejected before live mutation"
    status: partial
    reason: "WR-02 confirmed by code reading: sound.ym_irq is decoded independently and only range-checked (<=1); it is never compared with the restored YM chip IRQ state, and candidate timer_active/timer_due are not cross-checked against the chip's running flags. A forged but per-section-valid envelope is accepted and can wedge the sound subsystem (Z80 INT stuck / timer never fires). Not memory-unsafe; docs/native-state.md lines 49 and 432 state that nested YM relations fail closed, which this contradicts."
    artifacts:
      - path: "src/instance.c"
        issue: "gn_state_decode_mvs_sound (~3522) validates ym_irq <= 1 only; no cross-section check against YM section"
      - path: "src/chips/ym2610_candidate.cpp"
        issue: "no accessor/relation check for m_irq_state and m_timer_running vs wrapper state in ym2610_candidate_state_stage"
    missing:
      - "Cross-section check ym_irq == chip IRQ state and timer_active[i] == chip timer running[i] after stage, rejecting with the existing semantic-invalid reason"
      - "Regression mutation in tests/fuzz/state_mutation.c for the forged IRQ/timer mismatch"
      - "Or, if deliberately accepted: narrow docs/native-state.md claims and record an explicit override with owner"
---

# Phase 04: Native Playable Continuation Verification Report

**Phase Goal:** Native integrators can safely resume the existing bounded playable machine with complete deterministic continuation in independently loaded instances and fresh processes.
**Verified:** 2026-10-26
**Status:** gaps_found
**Re-verification:** No, initial verification
**Source identity:** 15d48708ee4e5e72d7331a3fd0d5f39cf0796825 (working tree clean for source; only unrelated planning files untracked/modified)

## Observable Truths

| # | Truth (requirement) | Status | Evidence |
|---|---|---|---|
| 1 | STATE-01 restored fresh instance reproduces guest effects, video, PCM, timing | VERIFIED | `sdk_state_continuation` (20), `sdk_state_machine` (45), `sdk_state_ym` (31), `sdk_state_exchange` (176), `sdk_state_tracer` (83) passed in my own rerun; negative controls in `verify_state_controls.py`/`sdk_state_controls` (6) |
| 2 | STATE-02 fresh-process and independent-instance reproduction, no surviving host pointers | VERIFIED | `sdk_state_process` (44), `sdk_state_isolation` (67), `sdk_state_repeat` (37) passed |
| 3 | STATE-03 malformed/truncated/oversized/semantically invalid data rejected, bounded, live machine unchanged | PARTIAL (gap) | `sdk_state_hostile` (869), `sdk_state_oom` (856) pass, covering byte-wise truncation/extension and nested payload values. Cross-section YM IRQ/timer relation (WR-02) is not validated; forged state accepted |
| 4 | STATE-04 snapshot/replay/save/ABI compatibility separate; incompatible identities rejected before mutation | VERIFIED | `sdk_state_identity` (166), `sdk_state_registration` (3) passed; validation order documented and exercised |
| 5 | EVID-05 automated continuation/isolation/import-safety regressions with negative controls reaching nested chip payloads | VERIFIED | 13 named tests / 2403 assertions; hostile and OOM suites reach nested YM/Z80 payloads; controls pass |

**Score:** 4/5.

## Gate Evidence

`python3 tools/verify_sdk.py --suite state` rerun by the verifier at 15d48708: outcome `pass`, 13 cases, 2403 assertions, 40.0 s, Debug, Darwin arm64, AppleClang 21.0.0.21000101, CMake 4.4.3. Sanitizer (ASan/UBSan/TSan) results are taken from 04-08-SUMMARY/04-VALIDATION and were not rerun here. Full 74-test suite not rerun here.

## Requirements Coverage

All five IDs appear in PLAN frontmatter and in REQUIREMENTS.md (all still `Pending` checkboxes there, to be updated by the orchestrator once the gap is resolved). No orphaned requirements.

| Requirement | Plans | Status |
|---|---|---|
| STATE-01 | 04-01..05, 04-07, 04-08 | SATISFIED |
| STATE-02 | 04-04, 04-05, 04-07, 04-08 | SATISFIED |
| STATE-03 | 04-01..04, 04-06, 04-08 | PARTIAL (WR-02) |
| STATE-04 | 04-01, 04-04..08 | SATISFIED |
| EVID-05 | 04-01..08 | SATISFIED |

## Review Findings Assessment

- WR-02: undermines the STATE-03 / docs claim (see gap). Confirmed in `src/instance.c` ~3501-3526 and decode check. Reachable only via forged or corrupted-but-well-formed snapshots; genuine captures cannot produce the mismatch. No cross-instance or memory-safety impact.
- WR-01 (unchecked held FM output): unreachable-by-capture, UB-free (int64 downstream per disposition); advisory, does not undermine a must-have.
- WR-03 (test-hook macro mismatch): test-hook builds only. Residual risk: tests relying on `ym2610_candidate_test_bypass_next_state_validation()` in the `ym2610_admission_test` build may pass or fail for the wrong reason; the SDK-hook build used by the state suite is unaffected. Advisory; recommend fixing alongside WR-02.
- IN-01..03: labelling/robustness only; no effect.

## Anti-Patterns

No debt markers examined beyond the review artifacts; none flagged by the review as blockers.

## Human Verification

None required.

## Gaps Summary

One narrow gap: WR-02. Fix is small (accessor plus equality check plus one regression mutation) or an explicit override narrowing the documentation. Everything else in the phase goal (continuation, fresh-process, isolation, identity separation, hostile coverage) is verified by the rerun gate.

---

_Verified: 2026-10-26_
_Verifier: Claude (gsd-verifier)_
