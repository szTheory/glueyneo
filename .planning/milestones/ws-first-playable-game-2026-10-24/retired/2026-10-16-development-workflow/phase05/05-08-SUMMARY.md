---
phase: 05-selected-mvs-boot
plan: 08
subsystem: mvs-boot
tags: [mvs, attract-start-predicate, stall-diagnosis, qualifier, owned-cpu]
requires:
  - phase: 05-selected-mvs-boot
    provides: plan 05-07 sourced predicate contract, P1 window and owned_cpu_current_instruction_pc
provides:
  - Per-instance bounded BIOS-protocol trace and attract/start verdict (src/mvs/mvs_protocol.c)
  - mvs_qualify attract_start branch and budget-exhaustion diagnosis object
  - Whitelisting of both shapes in qualify_local_boot.py
  - mvs_attract_predicate CTest with synthetic positive and five named negative controls
  - One recorded, privacy-safe selected-run diagnosis with an ordered demanded-behavior list
affects: [05-10, 05-11, 05-12, 05-13, 05-17]
plan_head_before: 90aabaa42264186eb609aee65ca3f06e5f570c54
plan_head_after: c8475eedc9de4b90963c939c156e9a291dff1120
actuals:
  tokens: 22000
  tasks: 3
  commits: 6
tech-stack:
  added: []
  patterns:
    - "Observation-only per-instance state: trace and counters live in gn_mvs_protocol inside the image, gated by guest_active so host test hooks never record"
    - "Wrapper reduces native output key by key to a public whitelist (exact attract_start checkpoint, windowed polled-register rows)"
key-files:
  created:
    - src/mvs/mvs_protocol.c
  modified:
    - src/sdk_private.h
    - src/instance.c
    - tools/mvs/mvs_qualify.c
    - tools/mvs/qualify_local_boot.py
    - tests/mvs/test_mvs.c
    - tests/mvs/test_mvs_qualification.py
    - CMakeLists.txt
    - tools/sdk_evidence.py
    - tools/verify_sdk.py
    - tests/sdk/test_matrix_evidence.py
    - docs/mvs-media.md
    - docs/rights-inventory.md
    - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-VALIDATION.md
key-decisions:
  - "The predicate follows docs/mvs-media.md exactly: a BIOS-region write of Demo/Title to BIOS_USER_REQUEST, then an instruction start at the USER entry; the contract was not changed."
  - "Instruction starts at the USER entry are detected by gn_run_mvs at the instruction boundary (next-instruction PC equals the entry, CPU not stopped), so no CPU change was needed."
  - "Identical consecutive events are coalesced and recording stops once an accepted pair exists (except the corroboration flag), so post-decision traffic cannot overflow the ring."
  - "SR-mask and PC-region histograms count executed instructions per step, as the doc says, rather than sampling at chunk boundaries."
  - "The selected run is blind to the predicate after a stuck BIOS fills the 64-event ring (TRACE_OVERFLOW); this is recorded as a finding and the overflow rule was not changed."
requirements-completed: [GAME-02]
coverage:
  - id: D1
    description: "Source-verified attract/start verdict with accepted synthetic path and wrong-value, wrong-source, wrong-order, no-request and overflow controls"
    requirement: GAME-02
    verification:
      - kind: unit
        ref: "ctest --preset sdk-debug -R '^mvs_attract_predicate$' (mvs_test --attract-predicate, check_attract_predicate)"
        status: pass
    human_judgment: false
  - id: D2
    description: "Real qualifier prints attract_start for a synthetic BIOS-to-cartridge handoff and the wrapper accepts only the exact checkpoint shape"
    requirement: GAME-02
    verification:
      - kind: integration
        ref: "tests/mvs/test_mvs_qualification.py#test_synthetic_handoff_reaches_attract_start_through_real_qualifier, #test_attract_start_accepts_only_the_exact_checkpoint_shape"
        status: pass
    human_judgment: false
  - id: D3
    description: "Budget-exhausted runs report a bounded, public-register diagnosis; the wrapper drops anything outside the whitelisted shape"
    requirement: GAME-02
    verification:
      - kind: unit
        ref: "mvs_test --attract-predicate check_stall_diagnosis; tests/mvs/test_mvs_qualification.py#test_diagnosis_keeps_only_the_whitelisted_public_shape, #test_budget_exhaustion_reports_a_sanitized_diagnosis_from_the_real_qualifier"
        status: pass
    human_judgment: false
  - id: D4
    description: "One diagnosed selected run recorded with demanded behaviors and owning plans"
    requirement: GAME-02
    verification: []
    human_judgment: true
    rationale: "The selected media is private and cannot be rerun in public CI; inferred demands (items 2-4 in 05-VALIDATION.md) are readings of counters, not confirmed against the BIOS."
duration: 25min
completed: 2026-10-12
status: complete
---

# Phase 05 Plan 08: Attract/start predicate, qualifier branch and stall diagnosis Summary

**A source-verified BIOS-to-cartridge attract/start verdict (BIOS-region request write, then a USER-entry instruction start) now runs inside the real qualifier with named rejections, and a budget-exhausted selected run reports a privacy-safe diagnosis; the one recorded run stalled in a repeating BIOS RAM/VRAM-test pass with interrupts never enabled.**

GAME-02 stays Pending. The predicate exists and is exercised only on rights-clear synthetic guests; the selected guest did not reach attract/start (status `guest_instruction_budget_exhausted`, 256/256 chunks). `requirements-completed` copies the plan's requirement ID verbatim; REQUIREMENTS.md was intentionally not updated.

## Performance

- **Duration:** about 25 min (started about 18:50Z, finished 19:15Z on 2026-10-12)
- **Tasks:** 3
- **Files:** 14 (1 created, 13 modified)

## Accomplishments

- `src/mvs/mvs_protocol.c`: per-instance 64-event ring (kind, address, value, writer region, total cycles, sequence) with a dropped counter, no file-scope mutable state; verdict function with the five named rejections plus pending.
- `src/instance.c`: guest byte/word writes overlapping `$10FD80`, `$10FDAE`, `$10FDAF` are classified by `owned_cpu_current_instruction_pc` into BIOS / cartridge fixed / banked / work RAM / other; USER-entry starts are noted between instructions; the state is cleared on load and reset; host test hooks run with `guest_active` clear and never record.
- `tools/mvs/mvs_qualify.c`: verdict evaluated after every chunk (and before the error branch), printing exactly `{"status":"attract_start","guest_executed":true,"checkpoint":{...}}`; `MAX_RUN_CHUNKS 256u` unchanged; budget exhaustion now adds a `diagnosis` object.
- `tools/mvs/qualify_local_boot.py`: `attract_start` is accepted only with `guest_executed` true and a checkpoint whose keys are exactly `user_request` (demo|title), `chunk` (int 1..256) and `user_mode_corroborated` (bool); the diagnosis is reduced key by key, polled rows are limited to `$300000-$3FFFFF` and `$2FFFE0-$2FFFFF`, at most 8 rows.
- Tests: CTest `mvs_attract_predicate` (8 MVS tests now), real-importer and real-qualifier Python tests for the handoff and a spin guest, injection tests for spoofed shapes and out-of-window rows.
- One selected run diagnosed and recorded in 05-VALIDATION.md with an ordered demanded-behavior list.

## Task Commits

1. **Task 1 (tracer): end-to-end predicate** - `86d323b` (feat)
2. **Task 2 (TDD): stall diagnosis** - RED `3c9059b` (test), GREEN `9b320bf` (feat)
3. **Task 3: selected-run diagnosis and rights rows** - `7f76175` (docs, 05-VALIDATION), `9373539` (docs, rights-inventory alone)
4. **Report key naming in the qualifier comment** (acceptance grep) - `c8475ee` (docs)

**Plan metadata:** the commit that adds this file.

## Selected-run result (public values only)

`guest_instruction_budget_exhausted`, 256/256 chunks; 0 interrupts taken; all 32,255,007 instructions at SR mask 7 and in the BIOS region; REG_VRAMRW ($3C0002) read 1,012,774 times and REG_DIPSW ($300001) 29 times; 10 REG_IRQACK writes; `attract_rejection` `TRACE_OVERFLOW`. Full list with observed/inferred marks and owners is in 05-VALIDATION.md ("Plan 05-08 selected-run diagnosis"). Highest-priority demands: interrupt/frame timing (05-10), VRAM read-back path (05-10), real mapping of the `$300000` input block (05-12).

## TDD Gate Compliance

- **Task 2 RED (`3c9059b`):** target `mvs_test --attract-predicate` (CTest `mvs_attract_predicate`), assertion `diagnosis.polled_count == 1u` in `check_stall_diagnosis` failed (`Assertion failed ... test_mvs.c`); the earlier assertions (`run.instructions > 20u`) passed, so the run executed the planned scenario and failed on the missing observer. Python target `test_diagnosis_keeps_only_the_whitelisted_public_shape` failed with `KeyError: 'diagnosis'`. Semantic assessment: valid RED on the planned behavior; the commit contains declarations and no-op observer stubs only so the target compiles. The Unity-less assert output is not a format `check tdd-red-evidence` supports, so the raw outputs above are the evidence.
- **Task 2 GREEN (`9b320bf`):** both targets pass, plus the full `^mvs_` lane. No REFACTOR commit.
- **Task 1** is `type="tracer"` (not TDD); it was written with its controls in one commit, as the plan describes, and the tracer re-verify (`^mvs_` lane, matrix evidence) passed before Task 2 started.

## Deviations from Plan

**1. [Rule 1 - Bug] USER-entry notes were dropped by the guest_active gate**
- **Found during:** Task 1, first run of the positive control.
- **Issue:** `gn_mvs_protocol_note_user_entry` required `guest_active`, which gn_run_mvs sets only around the instruction, so the entry was never recorded.
- **Fix:** the entry note is made by gn_run_mvs between instructions and no longer depends on `guest_active`; host hooks still cannot reach it. Fixed before the Task 1 commit.

**2. [Rule 1 - Bug] Unmapped-read test used an address that this profile maps**
- **Found during:** Task 2 GREEN.
- **Issue:** a read of `$320000` does not fault; the existing bank-window model serves `$200000-$3FFFFF` from the program region. Test-only.
- **Fix:** the test reads `$3C0006` (REG_LSPCMODE), which faults. The model gap itself is recorded in docs/mvs-media.md and as demanded-behavior item 4; it is not fixed here.
- **Commit:** `9b320bf`

**3. [Plan wording] Histograms are per executed instruction, not per chunk boundary**
- The plan said "sampled at every gn_run_mvs chunk boundary"; docs/mvs-media.md defines "executed instructions bucketed". The code follows the doc and samples per step.

**4. [Rule 2 - Missing critical] Diagnosis carries three extra public fields**
- `polled_untracked_reads`, `bios_variables` and `attract_rejection` were added (and documented) so a full table and a trace overflow are visible instead of silently truncated. Whitelisted like the rest.

**5. [Plan wording] Extra tests beyond the list**
- Real importer/qualifier Python tests for the handoff and a spin-guest budget exhaustion, and a word-write positive control, were added because they exercise the actual output path (about 2 s).

**Total deviations:** 5 (2 auto-fixed bugs, 1 missing-critical addition, 2 plan-wording clarifications). **Impact:** none on scope.

## Issues Encountered

- **Pre-existing public-content history finding (needs a decision).** `python3 tools/public_content.py --root . --history-revision HEAD` exits with outcome `fail` and exactly one finding: rule `machine-identifier` on the committed 05-07-SUMMARY.md blob (`a4aef26...`, added by commit `90aabaa`, before this plan), whose Deviations text quotes the expression that tripped the same rule in a source file. This plan's commits add no finding. A fix-forward commit cannot clear it because the scan inspects every blob in history, and the clean options (an audited-object disposition in `tools/public_content.py`, or a history rewrite) are outside this plan's files and outside the no-rewrite rule. The other gates passed at the final commit: `qualification_runner`, `runtime_writable_storage`, `runtime_writable_storage_audit`, `verify_playable.py --check-docs`.
- **Overflow rule vs. a stuck BIOS.** After about 21 stuck passes the 64-event ring fills and the documented rule pins the verdict at `TRACE_OVERFLOW`. This did not hide an acceptance in the recorded run (no request value 2/3 and no USER-entry event preceded the overflow) but would hide a later one. Left unchanged because the plan says not to change the contract; recorded for 05-10..05-13.
- `interrupts_taken` is derived from the 44-clock autovector exception charge and vectors 25-31. This profile models no IRQ source, so the detection is untested end to end (only the counter plumbing is covered).

## Verification

- `cmake --preset sdk-debug && cmake --build --preset sdk-debug --target mvs_test mvs_qualify mvs_importer mvs_import_fuzz` - clean build, `-Wall -Wextra -Wpedantic -Werror`.
- `ctest --preset sdk-debug -R '^mvs_'` - 8/8 passed (re-run at the last commit).
- `python3 tests/sdk/test_matrix_evidence.py` - passed; `python3 tools/verify_sdk.py --suite matrix` - outcome pass, MVS lane 8 cases with matching digests.
- `ctest --preset sdk-debug -R '^(qualification_runner|runtime_writable_storage|runtime_writable_storage_audit)$'` - 3/3 passed (qualification_runner 134 s).
- `python3 tools/verify_playable.py --check-docs` - passed; `python3 -I tools/mvs/check_sources.py --doc docs/mvs-media.md --require S1,S2,S3,S4` - exit 0.
- `python3 tools/public_content.py --root . --history-revision HEAD` - outcome `fail`, one pre-existing finding (see Issues Encountered).
- Task 3 report check: report freshly produced, exit 1 with runner status `guest_instruction_budget_exhausted`, `diagnosis` present, `private_identity_recorded` false.

## Known Stubs

None. The RED-commit observer stubs were replaced in the GREEN commit.

## Threat Flags

None beyond the plan's register. T-05-25 (diagnosis disclosure): windowed rows, wrapper whitelist and an out-of-window injection test; tracked row uses register names and counts. T-05-26 (classification tampering): ordered BIOS-region write then entry, host hooks gated, spoofed shapes rejected, five negative controls. T-05-27 (counters DoS): fixed 64-event ring with dropped counter, 32-row table with 8 reported, 256-chunk bound unchanged. T-05-SC-08: no package installs.

## User Setup Required

None.

## Next Phase Readiness

Plans 05-10..05-13 should rerun `python3 tools/mvs/qualify_local_boot.py` after their changes and record `attract_start` or the new diagnosis. Open items for the orchestrator or user: (1) the public-content history finding on the 05-07 summary blob; (2) whether to amend the overflow rule (for example, ignore superseded request writes) before relying on the verdict in a long stall. GAME-02, MEDIA-03 and MEDIA-04 stay Pending.

---
*Phase: 05-selected-mvs-boot*
*Completed: 2026-10-12*

## Self-Check: PASSED

Created file `src/mvs/mvs_protocol.c` and modified files verified present; commits `86d323b`, `3c9059b`, `9b320bf`, `7f76175`, `9373539`, `c8475ee` verified as ancestors of HEAD. Acceptance greps: `attract_start` appears in `tools/mvs/mvs_qualify.c`, `MAX_RUN_CHUNKS 256u` matches, `src/mvs/mvs_protocol.c` is in CMakeLists.txt and `tools/sdk_evidence.py` RELEVANT_FILES, the `"diagnosis"` key is named in the qualifier. The public-content history gate is the one failing check and is pre-existing (see Issues Encountered).
