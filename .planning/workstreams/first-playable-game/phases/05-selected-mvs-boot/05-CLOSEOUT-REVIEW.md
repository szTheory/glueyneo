---
phase: 05-selected-mvs-boot
reviewed: 2026-10-15T01:50:31Z
depth: deep
source_revision: 6a51aa5ea8033555662d2ea557b9ed48b778b466
status: issues_found
findings:
  blocker: 0
  warning: 2
  total: 2
---

# Phase 05 Frozen Closeout Review

## Summary

At frozen source revision `6a51aa5ea8033555662d2ea557b9ed48b778b466`, the C46/R22 result remains unclassified below `native_execution_error`. The current native error path discards the distinction between owned-CPU and Z80 failures, preventing a repair plan from being grounded in the existing observation. The retained public-safe result and diagnostic records do not narrow R22; no cause can be assigned without better producer diagnostics. A stale resume handoff also still directs execution at C27 even though the current position is C46/R22 and the next step is gap planning.

No selected guest, private archive, frontend, hosted workflow, or CTest body was run for this review. No underlying CPU or sound root cause is inferred.

## Review scope and methods

- Frozen repository HEAD: `6a51aa5ea8033555662d2ea557b9ed48b778b466`. The current 05-27 summary records no runtime source change during its resumed execution step.
- Reviewed the current MVS sound bus and execution/error path in `src/mvs/mvs_bus.c`, `src/instance.c`, `src/sdk_private.h`, `src/chips/z80_candidate.c`, and `src/chips/z80_candidate.h`; the safe producer and wrapper path in `tools/mvs/mvs_qualify.c` and `tools/mvs/qualify_local_boot.py`; and related synthetic coverage in `tests/mvs/test_mvs.c` and `tests/mvs/test_mvs_qualification.py`. Cross-checked importer/manifest changes and their test registration, plus current validation, integration, summary, state, and handoff records.
- Read the public-safe `local/qualification/phase05.json` fields and privately inspected retained C46 diagnostics. The only reportable execution classification is `native_execution_error`; no safe component, first-event, or run-stage discriminator is retained.
- Ran `ctest --preset sdk-debug -N` as an inventory query only. It listed 52 registered tests, including `mvs_board_behavior`, `mvs_import_contract`, and `qualification_runner`; no test body ran. No selected-media or private-input operation was performed.

## Narrative findings

### WR-01: Native execution failures discard the failing stage

**Severity:** WARNING
**Owner:** No existing plan owns this diagnostic repair. The Phase 05 gap planner should assign it before any later selected qualification; it is separate from the already-owned 05-14 through 05-17 integration work.
**Files:** `src/mvs/mvs_bus.c:334-342`; `src/instance.c:1946-1958`; `tools/mvs/mvs_qualify.c:233-255`; `tools/mvs/qualify_local_boot.py:472-513`; related existing generic-status assertion: `tests/mvs/test_mvs.c:2214`.

`gn_mvs_sound_advance` drops the `z80_candidate_status` and returns only `GN_STATUS_CPU_FAILURE`. `gn_run_mvs` returns that same status and `GN_RUN_ERROR` for sound failure and for main-CPU failure. The qualifier special-cases an observed MVS bus fault, but all other failures become the same `native_execution_error` JSON. The safe wrapper copies `guest_executed` only when the producer supplies it, and the native error branch supplies no such field. Consequently C46/R22 cannot establish whether the failure arose in the owned CPU, the sound CPU, or another internal run path, or whether an instruction completed. The checked C46 record has no evidence to narrow those alternatives.

**Bounded repair:** Preserve a small internal failure-stage/reason enum across the sound and main-CPU return paths, then map only approved coarse categories into the producer's safe JSON schema. Report guest progress only when the runtime can establish it explicitly. Do not include PCs, opcodes, bus addresses, media identities, paths, or raw diagnostics. Add synthetic fault-injection tests for a main-CPU internal failure and distinct Z80 bus/tick failures; assert disjoint safe categories, correct run-stage semantics, and rejection/redaction of extra private fields.

**Acceptance and preflight:** Build `mvs_qualify`, `mvs_test`, and `mvs_importer`, then run the generated-input/synthetic tests with `cmake --preset sdk-debug && cmake --build --preset sdk-debug --target mvs_qualify mvs_test mvs_importer && ctest --preset sdk-debug -R '^(mvs_board_behavior|mvs_import_contract|qualification_runner)$' --output-on-failure --no-tests=error`. The tests should demonstrate distinct safe outcomes without selected media. This repair would make the next plan actionable; it would not diagnose C46's underlying cause or count as selected-game acceptance.

### WR-02: The continuation handoff still instructs a C27 execution

**Severity:** WARNING
**Owner:** Phase 05 handoff/closeout owner; update the stale handoff as part of the next planning closeout.
**Files:** `.planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-27-RESUME.md:3,19-29,41`; current position is recorded in `.planning/workstreams/first-playable-game/STATE.md:35` and `05-27-SUMMARY.md:112-123`.

The resume file says to execute 05-27, reports 0/3 tasks and C26, and directs the first observation to C27. Current state and summary instead record 05-27 complete at C46/R22, prohibit another selected run before replanning, and name `$gsd-plan-phase 05 --ws first-playable-game --gaps` as the next command. The stale instructions conflict with the authoritative current position and could route a later continuation into an invalid execution path.

**Fix:** Preserve the original continuation receipt, but prepend a clear superseded notice with the current C46/R22 stop and the gap-planning command. Point readers to current STATE and 05-27-SUMMARY.
**Acceptance:** A reader opening the resume file first sees that it is historical and receives no instruction to execute C27; current plan-index readiness remains respected.

## Validation coverage and Nyquist assessment

The current `05-27-SUMMARY.md` and tail of `05-VALIDATION.md` record the final candidate gates: owned Debug 65/65, SDK Debug MVS/Z80/storage 17/17, owned ASan/UBSan 65/65, SDK ASan/UBSan 52/52 without exclusions, linked-Z80 SDK TSan 15/15 without exclusions, and matrix evidence of 45 cases / 1,440 assertions. The validation map also records source, timing, inventory, and freshness checks. These are current source/control evidence; they do not turn C46's native execution error into a selected-game pass. The C46 row explicitly remains R22 with no first-event detail and no later run (`05-VALIDATION.md:1497-1501,1513-1520`).

The relevant synthetic sound test currently proves a generic CPU-failure result for its missing-source case (`tests/mvs/test_mvs.c:2214`); it does not exercise separate safe producer categories for main-CPU and sound-CPU failures. `ctest --preset sdk-debug -N` confirmed the targeted existing test names above, but this review ran none of them. The proposed fault-injection and safe-schema assertions are the new Nyquist coverage for WR-01. The earlier `05-NYQUIST-AUDIT.md` and `05-INTEGRATION.md` identify their source revision as `c7890c7...` and their C26/R20 position as historical; they must not be presented as current C46 evidence.

## Integration links and existing owner boundaries

The existing integration map describes the still-open product edges, and this review found no basis to transfer their ownership:

- 05-14 owns the native/libretro MVS frame and Select/Start input bridge.
- 05-15 owns selected pinned-app load/run/input/error/unload/exit evidence.
- 05-16 and 05-17 own downstream hosted/public receipts after the selected path prerequisites.
- 05-28 still owns segment-3 ORACLE/SUBSET transcription, source-manifest refresh, stop classification, and the combined independent review. It remains pending behind the C46/R22 replan; this review does not mark it complete or transcribe its existing IDs.

The existing synthetic importer, callback, CPU/board, and qualification checks remain useful at their declared scope. None supplies the missing selected-app flow or narrows the C46 producer error. The historical archive failure remains **UNKNOWN** and is independent of R22; no archive diagnosis or rerun is proposed here.

---
_Reviewed: 2026-10-15T01:50:31Z_
_Reviewer: gsd-code-reviewer (frozen closeout audit)_
_Depth: deep_
