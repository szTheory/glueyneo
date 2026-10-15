---
gsd_state_version: "1.0"
milestone: first-playable-game
milestone_name: First Playable Game
current_phase: 05
current_phase_name: selected-mvs-boot
current_plan: 32 of 32
status: blocked
stopped_at: Completed C47 sound bus debug; synthetic repair verified; C47 halt preserved
last_updated: "2026-10-15T17:24:52.638Z"
state_head: 242e24bf357da4dbc609027b01235b6f3f132852
progress:
  total_phases: 4
  completed_phases: 1
  total_plans: 94
  completed_plans: 88
  percent: 25
last_activity: 2026-10-15
last_activity_desc: Sound bus synthetic repair reviewed and committed; fresh Phase 05 verdict gaps_found; bounded gap planning next
---

# Project State

## Project Reference

See [PROJECT.md](../../PROJECT.md), [REQUIREMENTS.md](REQUIREMENTS.md) and [ROADMAP.md](ROADMAP.md) for current contracts. Dated preparation is provenance; current phase artifacts own active evidence.
**Core value:** Trustworthy Neo Geo emulation that other software can embed easily.
**Current focus:** Phase 05 — selected-mvs-boot

## Current Position

Phase: 05 (selected-mvs-boot) — BLOCKED AT C47
Current Plan: 32 of 32
Total Plans in Phase: 32
Status: Paused after the C47 sound bus debug step; Phase 05 remains incomplete.

The debug step fixed the independently reproduced missing MVS-to-YM2610
connection in `d8d7437`, with real per-instance registers, emulated clocks,
timers, IRQ and checked sample callbacks. Rights provenance is bound in
`a4a9de6`; `61ed03d` adds exact immutable debug commit/path declarations to
the unexecuted 05-28 current content guard. Independent repair and gate
re-review have no open findings. Final affected Debug and ASan/UBSan are
13/13 each; TSan is 20/20. The initial TSan timeout remains recorded, with
the measured C++ instrumentation configuration correction and unchanged
180-second limit. Exact C47 causality remains UNKNOWN; no selected execution
occurred. The resolved debug session records the complete evidence.

Plan **05-32** completed all three tasks. The actual inventory self-test and
all named/four-manifest controls pass; the identity cascade changes only the
two declared Python hashes and three generated record digests. All required
current gates pass, and the same-run independent repair review is CLEAR with
zero open findings.

The single carried observation was counted as **C47/50**. The fresh qualifier
reached native execution and returned `native_execution_error` after guest
execution, with safe discriminator `sound_cpu / bus_access / bus_failure`.
It is halted/blocked with **Routing: halt**. The C1-C46 rows remain
byte-identical; no C48+, retry, reset/rebase, extra segment, or budget/golden
change is authorized. The unchanged 05-13 predicate was not met, so 05-28 and
the later product-acceptance plans are not ready. GAME-02 and MEDIA-04 remain
pending; Phase 05 is incomplete.

The security register now has 137 rows: 103 closed, 27 high open, and seven
medium open. Consistency passes; `--require-closed` correctly fails on the 27
remaining downstream threats. T-05-108 closes on the reviewed conservative
halt. Both original archive causes remain independently UNKNOWN.

Fresh whole-phase closeout at `61ed03d` remains gaps_found: 2/5 truths and
2/4 roadmap criteria. It recognizes the synthetic repair while retaining the
MVS frame/input, selected guest, hosted and security gaps and their existing
owners. Coverage is 26 summaries/81 entries: 51 auto-passed, 30 present, zero
schema errors. The preceding d799e67-source verdict is preserved byte-for-byte
in the phase history directory. Later continuity edits do not establish a new
implementation verdict. No existing continuation plan is ready.

Next user-invoked command: `$gsd-plan-phase 05 --gaps --ws first-playable-game`
to reconcile one bounded plan against the fresh actionable gap ledger. No
planning, later counted observation or next named workflow has started.

## Progress

Progress: [███░░░░░░░] 25%; Phase 04 accepted, Phase 05 incomplete. Plan 05-32 completed its inventory repair, exact identity cascade, current gates, and independent review, then halted at counted C47 on a sound-CPU bus-access error. The subsequent debug step repaired and verified the synthetic YM integration defect; exact C47 causality remains UNKNOWN. This does not complete GAME-02 or MEDIA-04 or establish selected-media acceptance. Plan 05-28 and later acceptance work await bounded gap planning against the fresh verifier report. Milestone totals include historical designed stops and do not establish selected-game acceptance. MEDIA-02 Complete; MEDIA-03/04/GAME-02 Pending.

## Performance Metrics

**Plans completed:** Phase 04 62/62 (04-51, 04-56, 04-57 superseded); Phase 04 accepted 2026-10-12
**Per-Plan Metrics:**

| Plan | Duration | Tasks | Files |
|------|----------|-------|-------|
| Phase 04 P01 | 10min | 3 tasks | 12 files |
| Phase 04 P02 | 11min | 2 tasks | 7 files |
| Phase 04 P03 | 16min | 2 tasks | 5 files |
| Phase 04 P04 | 13min 33sec | 3 tasks | 9 files |
| Phase 04 P05 | 10 min | 3 tasks | 17 files |
| Phase 04 P06 | 9min | 2 tasks | 6 files |
| Phase 04 P07 | 13min | 2 tasks | 4 files |
| Phase 04 P08 | 12min | 2 tasks | 6 files |
| Phase 04 P09 | 6min | 1 tasks | 1 files |
| Phase 04 P10 | 7min | 3 tasks | 4 files |
| Phase 04 P11 | 13min | 2 tasks | 8 files |
| Phase 04 P12 | 9min | 3 tasks | 12 files |
| Phase 04 P13 | 15min | 2 tasks | 8 files |
| Phase 04 P14 | 54m 46s | 3 tasks | 9 files |
| Phase 04 P15 | 6min | 2 tasks | 3 files |
| Phase 04 P16 | 10min | 2 tasks | 7 files |
| Phase 04 P17 | 23 min | 2 tasks | 6 files |
| Phase 04 P18 | 5 min | 3 tasks | 4 files |
| Phase 04 P19 | 15 min | 3 tasks | 8 files |
| Phase 04 P20 | 11min | 3 tasks | 5 files |
| Phase 04 P22 | not recorded | 3 tasks | 10 files |
| Phase 05 P01 | 20m | 3 tasks | 34 files |
| Phase 05 P04 | 4min | 3 tasks | 3 files |
| Phase 05 P06 | 20h 15m 23s | 2 tasks | 16 files |
| Phase 04 P24 | 40min | 3 tasks | 6 files |
| Phase 04 P25 | 15 min | 2 tasks | 4 files |
| Phase 04 P26 | 25min | 2 tasks | 4 files |
| Phase 04 P27 | 15 min | 2 tasks | 4 files |
| Phase 04 P28 | 40min | 3 tasks | 6 files |
| Phase 04 P29 | 25min | 3 tasks | 9 files |
| Phase 04 P30 | 30min | 3 tasks | 10 files |
| Phase 04 P31 | 40min | 3 tasks | 7 files |
| Phase 04 P32 | 6 min | 3 tasks | 10 files |
| Phase 04 P33 | 13 min | 4 tasks | 10 files |
| Phase 04 P34 | 35 min | 2 tasks | 5 files |
| Phase 04 P35 | 40 min | 3 tasks | 12 files |
| Phase 04 P36 | 35 min | 2 tasks | 8 files |
| Phase 04 P37 | 25 min | 3 tasks | 6 files |
| Phase 04 P38 | 25min | 2 tasks | 3 files |
| Phase 04 P39 | 20min | 2 tasks | 2 files |
| Phase 04 P40 | 25 min | 2 tasks | 3 files |
| Phase 04 P41 | 20 min | 2 tasks | 4 files |
| Phase 04 P42 | 15min | 2 tasks | 3 files |
| Phase 04 P43 | 15 min | 3 tasks | 3 files |
| Phase 04 P44 | 12 min | 2 tasks | 3 files |
| Phase 04 P45 | 20 min | 2 tasks | 3 files |
| Phase 04 P46 | 12 min | 2 tasks | 3 files |
| Phase 04 P47 | 8min | 2 tasks | 3 files |
| Phase 04 P48 | 10min | 3 tasks | 3 files |
| Phase 04 P49 | 35 min | 2 tasks | 3 files |
| Phase 04 P50 | 12 min | 2 tasks | 1 files |
| Phase 04 P52 | 20min | 3 tasks | 5 files |
| Phase 04 P53 | 12 min | 2 tasks | 3 files |
| Phase 04 P55 | 12 min | 2 tasks | 4 files |
| Phase 04 P58 | 52 min | 5 tasks | 16 files |
| Phase 05 P07 | 21 min | 3 tasks | 14 files |
| Phase 05 P08 | 25min | 3 tasks | 14 files |
| Phase 05 P09 | 60 min | 3 tasks | 9 files |
| Phase 05 P10 | 35 min | 3 tasks | 8 files |
| Phase 05 P11 | 2h 10m | 3 tasks | 10 files |
| Phase 05 P18 | n/a | 3 tasks | 28 files |
| Phase 05 P19 | ~1.5h | 3 tasks | 13 files |
| Phase 05 P20 | 45 min | 3 tasks | 10 files |
| Phase 05 P12 | 35min | 2 tasks | 7 files |
| Phase 05 P21 | 82 min | 3 tasks | 9 files |
| Phase 05 P22 | 59 min | 3 tasks | 10 files |
| Phase 05 P23 | 30 min | 3 tasks | 6 files |
| Phase 05 P24 | 15min | 3 tasks | 12 files |
| Phase 05 P25 | 113min | 3 tasks | 9 files |
| Phase 05 P26 | 10min | 3 tasks | 2 files |
| Phase 05 P29 | 1h 11m | 4 tasks | 20 files |
| Phase 05 P27 | 10min (halted) | 0 tasks | 1 files |
| Phase 05 P27 | 7min | 0 tasks | 0 files |
| Phase 05 P27 | 359min | 3 tasks | 11 files |
| Phase 05 P27 | 33min | 3 tasks | 14 files |
| Phase 05 P30 | 1h 5m | 2 tasks | 23 files |
| Phase 05 P31 | 66m | 3 tasks | 13 files |
| Phase 05 P32 | 55min | 3 tasks | 12 files |

### Backlog

- 04-64 (2026-10-11): G5WR-01, G5WR-02 and G5IN-01 recorded fixed pending the diff-scoped /gsd-code-review, which confirms or reopens them
- Pre-ship history allowlist step (user decision 2026-10-11; scope: pre-ship rows of the first-playable-game milestone branch, not reachable from git merge-base HEAD main): before the milestone squash merge run python3 tools/verify_playable.py --history-allowlist check; if stale run --history-allowlist write, commit it alone, run --history-allowlist check again, then the squash simulation (docs/testing.md "History gates after a squash merge"); rows added after the milestone squash merge are never covered. Frozen by 04-64 at e3a3a62d3828 (141 rows); the /gsd-code-review disposition edits make it stale until this step runs
- 04-58 in-run review (2026-10-11): D58IN-02 deferred for the diff-scoped /gsd-code-review: a working-tree digest comparison inside `rights_revision_errors` would extend the five-part `source_revision` predicate that docs/rights-inventory.md defines as the whole check; the working-tree digest is already enforced by `public_content.validate_repository_inventory` (and the release archive check), and the rights refresh is the final step of each round. Re-raise it in a tracked review file if the two gates disagree again.

## Session Continuity

**Last session:** 2026-10-15T17:24:52.332Z
**Stopped at:** Completed 05-32-PLAN.md; halted at counted C47
**Resume file:** None

Historical planning boundary, before this execution: the authorized gap-planning step refreshed the whole-phase evidence batch, reconciled the current ledger and produced one three-task plan. All four requirements and eight decisions have plan coverage; the independent checker passed after exact ten-test inventory ownership and zero-instruction attempt accounting were added. The strict content-gate migration adds only the exact 05-30 allowance and explicit owner recognition; historical predicates and immutable source dispositions remain intact. No runtime source, selected count or historical 05-27 receipt changed. Keep the existing opt-in private archive capture for directly invoked required CTest in execution. No later named workflow began.

## Blockers

- The counted C47 diagnostic ended at `native_execution_error` (`sound_cpu / bus_access / bus_failure`). The synthetic YM integration defect is repaired, but exact C47 causality remains UNKNOWN. Reconcile the fresh verifier's bounded gaps before any later authorized observation; do not retry C47 or claim selected-game acceptance.
- GAME-02 and MEDIA-04 remain pending. The unchanged 05-13 predicate was not met, so 05-28 and later product-acceptance plans are not ready.
- Security acceptance remains open: 27 high and seven medium threats remain with their existing owners. Register consistency passes; `--require-closed` correctly fails on the remaining high threats.
- Both original archive causes remain independently UNKNOWN; later passing gates explain neither. Keep private capture and actual failures without unchanged retry loops.

## Scope Notes and Decisions

- Work remains on docs/first-playable-game-milestone. Keep the pre-existing configuration/preparation edits outside these commits. No push or release occurred in this step.
- The native runtime stays deterministic, per-instance, C17 and host-independent. PROJECT-D-48's narrow private C ymfm interface exception remains the only admitted C++ runtime dependency exception; Z80/ymfm claims remain bounded by their admission evidence.
- Commercial game/BIOS bytes, identities, guest PCs, fetched words and raw reports remain ignored/local; public CI uses the rights-audited original fixture. Prior execution G3 receipts remain provenance. No package install, budget/golden change or qualification rerun occurred in 05-29; its measured checks/limitations are in 05-29-SUMMARY.md.
- Phase 04 was accepted 2026-10-12; its verification and source receipts own that acceptance. Historical decisions, metrics and superseded blocker chains remain in phase artifacts and STATE history at efa8d37. This current position supersedes older routing notes; no prior unsupported outcome is retroactively passed.
- Milestone-start triage (2026-10-07) found no open issues and one draft PR for the separate diagnostic delivery. It supplies no playable-game acceptance. A later shipping step must recheck current hosted receipts, PR status and history allowlist.
- 05-29 focused repair review is complete with all findings closed; 05-28 combined continuation review remains blocked pending investigation of the C47 sound-CPU bus-access error and eligible 05-13 result. 05-26 and WR-02 reviews remain historical provenance.

## Decisions

Historical decisions and routing notes below retain their dates and outcomes. The Current Position and Plan 05-32 supersede earlier continuation/replanning commands; do not replay them.

- [Phase 05, superseded before C27]: Keep C at 26 and the shared rerun table unchanged when the required full G3 gate fails before C27.
- [Phase 05, superseded before C27]: Leave the existing private-root G3 finding for its owning scope; do not edit outside the declared plan paths or rerun the gate.
- [Phase 05]: Preserve C through C45 and stop at R20 because the sound handshake requires an undeclared Z80 claim-boundary file.
- [Phase 05]: Treat pinned MAME maps as emulator-source differential evidence; do not claim hardware or selected-game acceptance.
- [Phase 05]: Preserve cumulative C through C45 and stop at R20 because the sound handshake requires an undeclared Z80 claim-boundary file.
- [Phase 05]: Treat pinned MAME mappings as emulator-source differential evidence; do not claim selected-game or physical-hardware acceptance.

Current stop-review correction (2026-10-14): all earlier C45 R20/completion/planning statements in this state are superseded by P27-R20-01 above. Preserve their provenance; do not use them to replay or replan the existing demand.

Current execution boundary (2026-10-14): the captured sound WIP/package/review findings above supersede earlier statements to immediately continue or plan the deferred admission document. The debug step is resolved in place. Next: `$gsd-execute-phase 05 --gaps-only --ws first-playable-game`. Do not replay C45 or begin later plans.

2026-10-14 terminal debug boundary: repair `4c99656` is committed and independently reviewed. Plan 05-27 remains incomplete 1/3 at C45; Phase 05 and GAME-02 remain incomplete. Exact owning G3 uses the reviewed public-source disposition, preserving original strict findings and every other predicate. No selected import or execution occurred. Next user-invoked command: `$gsd-execute-phase 05 --gaps-only --ws first-playable-game`.
- [Phase 05]: Preserve C27-C45 rows and correct the premature C45 R20 ownership conclusion without replaying C45.
- [Phase 05]: HC259 reset selects audio BIOS 0; missing audio BIOS is reported without substitution or a held-reset assumption.
- [Phase 05]: A fresh C46 native_execution_error is R22 and ends observations pending replan.
- [Phase 05]: Plan 05-27 is complete 3/3 at C46/R22; Phase 05 remains incomplete, and replan gaps before 05-28.

Current planning boundary (2026-10-15 UTC): 05-30 planned and independently checked; execution not started, C46/R22 unchanged, Phase 05 incomplete. Next `$gsd-execute-phase 05 --gaps-only --ws first-playable-game`.
- [Phase 05]: Plan 05-30 stopped before C47 at the owned CPU source-manifest gate; preserve C46/R22 and plan the CMake ownership resolution before another current-source gate run.
- [Phase 05]: Only exit-zero positives are accepted; exit-one remains reserved for bounded native errors.
- [Phase 05]: Do not consume C47 when required inventory and security gates fail; retain C46/R22.

Historical planning boundary before Plan 05-32 execution (2026-10-15): 05-32 was planned and independently rechecked after one argument correction; only 32 was ready, Phase 05 incomplete, C46/R22 retained and C47 unspent. This was superseded by the execution receipt above.
- [Phase 05]: Count the single attempted C47 native error (sound_cpu/bus_access/bus_failure) and route halt; do not retry or claim selected-game acceptance.

Current execution boundary after Plan 05-32 (2026-10-15 UTC): all three tasks, required gates, and same-run independent review completed; the sole carried observation halted at C47 with `native_execution_error` (`sound_cpu / bus_access / bus_failure`). Phase 05, GAME-02, and MEDIA-04 remain incomplete; do not retry or start later acceptance plans. Next user-invoked command: `$gsd-debug "Phase 05 C47 sound CPU bus failure" --ws first-playable-game` to diagnose the preserved failure before another bounded plan.
