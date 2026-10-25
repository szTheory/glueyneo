# 05-27 independent stop-classification review

Reviewed revision: `1ecc1e876ecdba5b4314502b9a8778c84d0f5890`.
Reviewer: independent fresh-context `gsd-code-reviewer`, task `p0527_stop_scope_check`.
Scope: C45 stop ownership and applicable sound-path rules; read-only, no guest run.

## P27-R20-01 — Incorrect documentation ownership stop

Warning; confirmed. The C45 R20 names only `tests/chips/Z80-ADMISSION.md`, but 05-27 explicitly keeps that document read-only and assigns its update to 05-28. This does not prevent the already-declared sound integration.

- 05-27-PLAN.md lines 88–90, 113, 117, 133–153 retain the runtime/private state/build/evidence/MVS-test seams and inherit 05-25's placement and actual R20 rules.
- 05-25-PLAN.md lines 99 and 121–143 permit the sound map in `src/mvs/mvs_bus.c`, state in `src/sdk_private.h`, unchanged `src/chips/z80_candidate.c` linkage, and `tools/sdk_evidence.py` identity updates. They defer the admission document to 05-28.
- 05-28-PLAN.md's artifacts and Task 2 write the runtime claim boundary only if the candidate has been linked. This is conditional closeout, not a prerequisite before implementation.
- The existing per-instance candidate API and declared MVS controls provide the seams. No other undeclared prerequisite was identified in the recorded stop.

Disposition: reopen 05-27 Task 2 from the existing C45 sound-command demand. Keep C45 and the premature no-run R20 row as history, and record this explicit classification correction without rewriting the table. Implement test-first within the unchanged 15 paths; do not edit the admission document or candidate source. Candidate source changes, missing required audio region, or an actual undeclared control remain valid stops if demonstrated. No new observation until GREEN and all required gates; the next eligible observation is C46. C50, MAX_RUN_CHUNKS 256, all goldens and budgets stay unchanged.

## Receipt reconciliation

The premature complete receipt is preserved byte-for-byte in `history/05-27-2026-10-14-c45-premature-stop.md`. Its checks remain point-in-time evidence, not final acceptance of the unfinished sound path. Original archive causes remain UNKNOWN. Phase 05 and GAME-02 remain incomplete. This correction is within the current execute step; it does not start another named GSD workflow or authorize a new plan.
