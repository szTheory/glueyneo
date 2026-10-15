---
status: resolved
trigger: "Phase 05 C47 sound CPU bus failure"
created: 2026-10-15
updated: 2026-10-15
workstream: first-playable-game
---

## Current Focus

bug_class: Bohrbug candidate (deterministic mapped-access contract); C47-specific access unknown.
hypothesis: A mapped sound access is rejected or decoded incorrectly by the board callback; the retained receipt cannot identify which access.
test: Compare every sound callback branch with the locally retained pinned source and derive original synthetic boundary programs.
expecting: Separate confirmed mapping defects from intentionally unimplemented YM2610 integration and private input issues.
next_action: Pause after debug; next user-invoked command is $gsd-plan-phase 05 --gaps --ws first-playable-game, based on the fresh whole-phase verdict. No selected execution is authorized by this closeout.
candidate_causes: [code mapping mismatch, data source extent or missing BIOS, config unimplemented YM2610 interface]
and_gate: Unknown for C47 because only the finite component/stage/reason survived; do not assert a unique causal chain.

## Symptoms

expected: The selected MVS workload advances through supported sound-CPU accesses or reports a precise unsupported boundary, without an erroneous bus failure.
actual: Plan 05-32 consumed its single carried observation as C47/50, reached native guest execution, then halted with native_execution_error.
errors: Safe discriminator sound_cpu / bus_access / bus_failure; the observation process exited 1 with empty stdout and stderr; private receipt retained locally.
timeline: Observed at C47 following the independently reviewed inventory self-test and source-identity repairs. Earlier sound integration has synthetic admission evidence; selected-game success has not been established.
reproduction: Inspect the existing ignored C47 receipt and derive a synthetic module or public-API regression. Another selected-media execution is not authorized by this debug step.
context_source: Current workstream STATE.md, 05-32-SUMMARY.md, 05-VALIDATION.md, 05-VERIFICATION.md, and the immediately preceding execution boundary supply these symptoms; no new user capture is required.

## Scope and Authorization

- Find and fix confirmed repository defects within this debug step, with meaningful regression evidence and a focused independent repair review. Preserve the named GSD workflow boundary afterward.
- The current public entry revision is 45842b9. Preserve all three pre-existing unrelated config/preparation changes; private entry digests are retained outside Git.
- C47 is consumed and immutable. No C48+, selected qualification rerun, app launch, hosted work, budget/golden/acceptance relaxation, segment reset/rebase, push, release, or automatic next workflow is authorized.
- Preserve historical counted observation rows and executed plan receipts. Both original archive causes remain independently UNKNOWN. Phase 05 and GAME-02 remain incomplete.
- Keep private media, exact private access values, derived traces, private paths and raw captures ignored. Use original synthetic fixtures for tracked regressions. Do not dump private receipts or environments.
- Update source/state identities through their actual generators only when necessary, retaining exact change scope. Audit applicable security and content gates without weakening them.
- Routine fixes and deterministic verification are already authorized. Do not ask the user to confirm machine-observable results or repeat already established symptoms.

## Evidence

- timestamp: 2026-10-15
  checked: Current Phase 05 state and Plan 05-32 execution closeout.
  found: C47 guest execution failed at sound_cpu / bus_access / bus_failure; six downstream plans remain blocked and no later observation has run.
  implication: Start from the preserved failing receipt and source path; preserve the halt while diagnosing and verifying a repair synthetically.

## Eliminated

- hypothesis: The preserved C47 receipt identifies an exact sound access.
  evidence: The existing sanitized native failure contains only component, stage and reason; process receipt has empty stdout/stderr. No exact access is retained there.
  timestamp: 2026-10-15

## Resolution

root_cause: Independently reproduced missing MVS-to-YM integration rejects mapped reads and discards writes; exact C47 causal access remains UNKNOWN.
fix: Real instance-owned admitted chip lifecycle, register reads/writes, 2:1 YM/Z80 clocks, checked normalized sample callbacks and maskable IRQ; complete build/package identity closure. Nested construction allocation failure maps to out-of-memory.
oracle_type: derived (pinned MAME mapping/clock/IRQ and ymfm register/timer semantics), with specified public ownership/failure contract.
verification:
  target_test: {result: pass, command: "mvs_test --sound-sources"}
  mutation_check: {result: pass, mutant_killed: 4, method: isolated copied-source compile/link; no Stryker for C}
  no_op_deletion: {result: pass, deletion_justified_by_rca: true, rationale: discarded writes replaced by chip writes; unsupported reads replaced by real reads}
  adjacent_tests: {result: pass, full_Debug: 54/54, full_ASan_UBSan: 54/54, final_affected_Debug: 13/13, final_affected_ASan_UBSan: 13/13, final_complete_affected_TSan: 20/20, initial_TSan: 19/20 with retained board timeout}
  revert_and_reconfirm: {result: pass, bug_returned_on_revert: true, fixed_on_reapply: true, method: original entry board source compiled in isolation against same new regression; working tree untouched}
  guardrail_verdict: accepted for independently reproduced synthetic integration defect; exact C47 cause remains UNKNOWN; final current content guard and independent reviews pass
files_changed: Runtime, build, synthetic tests, source identity and current evidence documentation; final explicit inventory in ignored review handoff.

## Investigation Additions

- Knowledge-base review found prior sound integration ordering/source repairs; they are candidate context, not a diagnosis of C47. No matching unique bus-access cause was recorded. MemPalace unavailable in this agent toolset.
- SBFL skipped: no failing/passing per-test coverage spectrum exists for the preserved selected-media observation, and selected-media re-execution is prohibited.
- Read sound adapter and board bus implementation completely. Mapped YM2610 writes currently discard data by explicit scope comment; YM2610 reads fault. This is an unsupported integration boundary, not sufficient evidence to fabricate constant status reads.
- Configuration, environment, and data alternatives remain open for C47. No selected workload, qualifier retry, archive mutation, or observation increment occurred.
- Original temporary synthetic matrix: 240 cases confirmed latch/bank/mirror/NMI acceptance and YM read rejection. Pinned ROM and port mappings otherwise match the callback.
- New tracked original SSG register round-trip reaches a bus failure before reading the programmed value. This directly reproduces the independently confirmed missing YM integration; it does not identify the exact C47 access.

## Repair Reasoning Checkpoint

reasoning_checkpoint:
  hypothesis: The board callback rejects mapped YM2610 reads and discards writes because the admitted chip has no connection to the MVS sound instance.
  confirming_evidence:
    - The callback has no YM read branch and its YM write branch explicitly discards writes.
    - The original SSG write/read guest fails at sound advance in the unmodified runtime.
    - Pinned audio_io_map maps all four ports to the YM2610 read/write interface.
  falsification_test: A guest-programmed SSG value round-trips through the unmodified MVS sound path.
  fix_rationale: Connect the existing admitted real chip with instance-owned lifecycle, mapped reads/writes, emulated clock and IRQ, rather than fabricate a status or reply.
  blind_spots: C47 exact access is unretained; selected-driver compatibility remains unknown. Audible output is outside this repair.
  candidate_causes: [code missing chip connection, config candidate admission without runtime integration, data missing selected BIOS]
  and_gate: No for the synthetic defect; absent chip integration alone explains it. Unknown for C47.

## Verification Additions

- Full SDK Debug: 54/54; full SDK ASan+UBSan: 54/54. Initial complete affected TSan: 19/20, board test timed out at unchanged 180 seconds. Preserve this failure; it is not an accepted gate.
- TSan investigation found sdk-tsan uses Debug -O0 while owned-tsan already uses Release. Full real-chip board workload measured 11.47s Debug and 69.84s ASan, then 180.20s TSan timeout. Applying -O1 only to instrumented runtime C++ (Clang TSan usage recommends -O1 or higher); instrumentation, debug info, workload and timeout remain unchanged. Fresh gate pending.
- Four isolated mutants remove reads, discard writes, halve chip clock, or omit IRQ delivery: all fail assertions. Entry-original board source also fails the new regression; repaired source passes. No runtime source mutation or selected re-execution used for these experiments.
- Source evidence now includes S25x/S25y/S25z/S26; live immutable fetch/digest/excerpt check passes all 132 rows. Sample fallback is emulator-differential evidence, not original hardware truth.
- Genuine owned source-manifest generator updates only current CMake record; CPU code/header, state inventory and historical acceptance receipts unchanged.
- Initial focused review found MinGW static C++ linkage and nested chip-construction OOM mapping; both repaired and awaiting focused re-review. Actual Windows/MinGW execution remains untested.
- Final independent re-review found no open findings. Final affected Debug13/13 and ASan13/13 pass. TSan complete affected selection20/20 passes in182.85s, board132.63s below unchanged180s. Actual runtime compile commands retain full TSan,-g,-O1 on4/4 C++ units; no exclusions or sanitizer suppressions.
- Final candidate installed static/shared consumers pass5 tests each with10expected C exports and no unexpected C++ exports. Matrix8tests and evidence28cases/66assertions pass. Current-byte privacy scan20repair files found zero findings. Three excluded entry files remain byte-identical.
- No source/evidence commit or archival performed by investigator. Rights/current owningG3 and fresh whole-phase verification remain manager-owned; debug acceptance is only the confirmed synthetic defect, with selected acceptance blocked and both archive causes UNKNOWN.

## Manager Closeout

- Repair source commit: `d8d7437`; 19 explicit source/build/test/documentation paths. Rights commit: `a4a9de6`; three refreshed and two new original-MIT rows, all bound to actual source blobs. Current continuation-guard declaration commit: `61ed03d`.
- Independent focused review found static C++ runtime linkage and nested allocation-failure classification issues. Both were repaired with targeted evidence; final runtime and gate/provenance re-reviews have no open findings. MinGW execution remains untested.
- Exact historical 05-32 G3 was run after repair commits and failed on 20 ownership-only undeclared-file findings. Its executed plan/receipt remains unchanged. The unexecuted 05-28 current guard adds only exact immutable commit/path declarations using the existing mechanism; inverse and actual-predicate negative controls pass. Its full current G3 passes with zero findings. This is content validation, not execution or readiness of Plan 05-28.
- Security consistency passes for 137 rows: 103 closed, 27 high open, seven medium open. Require-closed correctly fails on the 27 blocking threats. No security acceptance claim is made.
- Fresh typed whole-phase verification at implementation revision `61ed03d345a4cdedc556c0954d798b36c3c7ef3e` is gaps_found: 2/5 must-haves and 2/4 roadmap criteria. Coverage: 26 summaries, 81 entries, 51 auto-passed, 30 present, zero schema errors; 8/8 decisions honored. The preceding d799e67-source report is preserved byte-identically in phase history. Later continuity edits retain that point-in-time verdict rather than fabricating fresh implementation evidence.
- Remaining owners: MVS frame/input (05-14/15), selected guest and continuation eligibility (05-13/28), hosted/security acceptance (05-16/17). C47 remains consumed and halted; no C48+, selected execution, app/hosted action, push or release occurred. Both original archive causes and the exact C47 causal access remain independently UNKNOWN.
- Debug step complete for the confirmed synthetic integration defect. Phase 05, GAME-02 and MEDIA-04 remain incomplete. Next user-invoked command: `$gsd-plan-phase 05 --gaps --ws first-playable-game`. No later named workflow started.

## Blameless Postmortem

why_not_caught: The admitted chip and sound adapter had separate synthetic coverage; no board-level register round-trip asserted that mapped YM writes reached chip state and mapped reads returned it.
guard: Original board/public-API YM round-trip, exact timer boundary/partition, IRQ handler, reset/isolation and checked sample-boundary regressions, plus four omission mutants and isolated entry-source revert/reapply evidence.
cycles: 1 investigation cycle; 3 repair cycles (initial integration, focused review repairs, exact content ownership reconciliation).
specialist_review: No matching installed C specialist skill; typed independent runtime and gate/provenance reviews completed instead.
- Manager committed source d8d7437 and genuine rights identities a4a9de6. Historical owning32 G3 then failed with20undeclared-file findings exclusively for those two newly reviewed debug commits; no privacy, media, guest-PC, binary or immutable-disposition failure was reported. This historical result is retained.
- Only unexecuted05-28 current G3 copies received exact immutable two-commit/path-set declarations. Existing exact-set/single-parent/no-deletion checks and every scan predicate remain unchanged; removing the insertions recovers the entire prior28 file. Actual extracted DE/U expressions reject missing/extra declarations and still report undeclared files. An initial declaration quoting error was retained and corrected before the fresh current28 run. Current28 G3 passes with zero findings; this does not execute28 or satisfy its readiness predicates. Executed plans/receipts remain untouched.
- Phase05 security register consistency passes with137rows:103closed,27highopen,7mediumopen. Require-closed correctly fails on27blockinghigh threats; no threat was relabeled or closed by this provenance correction.
