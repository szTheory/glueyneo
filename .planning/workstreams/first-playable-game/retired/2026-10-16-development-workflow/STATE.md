---
gsd_state_version: "1.0"
milestone: first-playable-game
milestone_name: First Playable Game
current_phase: 05
current_phase_name: Selected MVS Boot
current_plan: 38
status: blocked
stopped_at: C50 spent on main-bus access-fault outcome; total50 exhausted; no retry or C51
last_updated: "2026-10-16T22:48:18+00:00"
state_head: 6b6cb783c2933b88b3d440c78e582fd6e84ab790
progress:
  total_phases: 4
  completed_phases: 1
  total_plans: 100
  completed_plans: 95
  percent: 25
last_activity: 2026-10-16
last_activity_desc: Sole C50 reported mvs_bus_access_fault; exact access not retained; no acceptance; stop at debug boundary
---

# Project State

## Project Reference

See [PROJECT.md](../../PROJECT.md), [REQUIREMENTS.md](REQUIREMENTS.md) and [ROADMAP.md](ROADMAP.md) for current contracts. Dated preparation is provenance; current phase artifacts own active evidence.
**Core value:** Trustworthy Neo Geo emulation that other software can embed easily.
**Current focus:** Phase 05 — Selected MVS Boot

## Current Position

Phase: 05 (Selected MVS Boot) — INCOMPLETE; C50 SPENT; OBSERVATION BUDGET EXHAUSTED
Current Plan: 38 of 38 — executed to bounded halt; not complete in substance
Status: Blocked for phase acceptance. Plan38 remains halted; the separate C50 owner is spent and cannot run again. No native phase plans are ready.

All32 actual gates passed at the accepted pre-C48 closure, followed by a clear
independent receipt review. C48 ran exactly once and reported guest execution,
but halted with native_execution_error and the finite sound_cpu/bus_access/
bus_failure diagnostic. No verified attract/start or source-demand repair route
was established. Exact C48 cause is unqualified. C48, C49 and C50 are spent.
Do not replay any spent observation.

The producer JSON audit mismatch was reproduced and repaired within this run.
Focused zero-call controls and independent review clear that source fix only.
The original failed audit, publication/helper/snapshots/pin and all observation
bytes remain immutable. Actual final finish refuses entry_current_identity_mismatch;
the changed helper/report cannot reuse the old pin. No retroactive qualification
or fresh zero-state publication is allowed. Full post-observation self-test
refuses existing candidate state; that guard was retained. See05-38-SUMMARY.

The sole approved C49 diagnostic used a new independently reviewed private
native owner and151file admission after applicable gates and immediate
unchanged-closure verification. It exited1 with the first rejected sound
callback captured privately: an unmapped I/O write. Shared exclusive historical
alias fences make the slot non-reusable. No retry or C50 call occurred.

Source repair00eeed4 implements the pinned reference-emulator discard behavior
for unmapped sound I/O writes only. Original synthetic coverage proves744write
continuations and558unsupported-read negatives, with unchanged latch/NMI/bank/YM
state. RED/revert/reapply, Debug8/8, ASan2/2,146pinned source rows and focused
independent repair review pass. Rights provenance binds the committed fixture.
This fixes the C49 mechanism; it does not identify exact C48 cause or establish
post-repair selected continuation. All170 originals and three user files remain
unchanged. Private native admission cannot be reused after the repair.

The approved sole C50 ran after fresh current-source checks, independent review
and immediate135file admission verification. It returned0 with producer status
mvs_bus_access_fault. That branch requires a valid main-bus read/write fault;
exit0 is a diagnostic-producer result, not game acceptance. No sound callback
failure was captured. Main access/operation/width were suppressed by the private
formatter and not retained, so exact C50 cause remains UNKNOWN. No further
selected execution, debugger reconstruction or speculative runtime repair followed.

Native ready/runnable sets remain empty. 28/13/15/16/17 are held by halted38.
The shared total50 is exhausted. Original segment,256chunks and all13 runtime
acceptance predicates remain unchanged. No retry, reset or C51 is authorized.
All170 originals,63frozen C49 objects, historical helpers and three user files
remain unchanged. C50 payload/results/fences are retained separately.
See [the active debug session](../../debug/phase05-c48-sound-bus.md).
The authorized debug run ends here. No further executable GSD command is
authorized by current evidence and budget. A future step needs a new explicit
scope/budget decision; do not cycle the same debug or generic gap planning.
A separate ignored synthetic-only recipe now captures the first main OR sound
fault at its recording site before redaction. Five original controls and a
first-only check pass focused review. No new observation owner is created.

C1..C50/originalsegment/total50/MAX_RUN_CHUNKS256 and all13 runtime criteria
remain unchanged. Historical C50R23no-run is preserved as superseded provenance
by the one explicit C50 exception. C47cause/privateprovenance and both archivecauses UNKNOWN.
Security156rows/114closed/37highopen/5mediumopen; all153priorstatuses preserved,
no risk accepted. MEDIA02Complete;03/04/GAME02Pending;06/07unstarted. Whole-phase
26a2644 remains point-in-time2/5truths/2of4criteria. Administrative tracking
updates after final review/finish do not requalify the historical pinned entry.

## Progress

Progress:[███░░░░░░░] 25%; Phase04 accepted, Phase05 incomplete.
33/38 Phase05 execution receipts include historical halts;38halted and
28/13/15/16/17 held. Receipt/control counts do not establish game progress.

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
| Phase 05 P33 | 94min | 0 tasks | 6 files |
| Phase 05 P34 | ~64min including entry work and coordinator closeout | 2/4 tasks | 8 planning files |
| Phase 05 P37 | at least82m48s through halt; coordinator closeout additional | 3 execution/halt branches; Task1 blocked | 7 planning files |
| Phase 05 P38 | 55m20s | 3 tasks | 4 files |

### Backlog

- 04-64 (2026-10-11): G5WR-01, G5WR-02 and G5IN-01 recorded fixed pending the diff-scoped /gsd-code-review, which confirms or reopens them
- Pre-ship history allowlist step (user decision 2026-10-11; scope: pre-ship rows of the first-playable-game milestone branch, not reachable from git merge-base HEAD main): before the milestone squash merge run python3 tools/verify_playable.py --history-allowlist check; if stale run --history-allowlist write, commit it alone, run --history-allowlist check again, then the squash simulation (docs/testing.md "History gates after a squash merge"); rows added after the milestone squash merge are never covered. Frozen by 04-64 at e3a3a62d3828 (141 rows); the /gsd-code-review disposition edits make it stale until this step runs
- 04-58 in-run review (2026-10-11): D58IN-02 deferred for the diff-scoped /gsd-code-review: a working-tree digest comparison inside `rights_revision_errors` would extend the five-part `source_revision` predicate that docs/rights-inventory.md defines as the whole check; the working-tree digest is already enforced by `public_content.validate_repository_inventory` (and the release archive check), and the rights refresh is the final step of each round. Re-raise it in a tracked review file if the two gates disagree again.

## Session Continuity

**Last session:** 2026-10-16T21:51:47.695Z
**Stopped at:** Plan05-38 remains halted; C50 main-bus fault class only; total50 exhausted; no retry/C51 or acceptance
**Resume file:** None

## Blockers

- G-05-R38-01: actual C48 sound-CPU bus-access failure, exact cause and repair unqualified.
- G-05-R38-02: raw JSON reader source fix is reviewed, but the original audit stays failed;
  changed helper/report cannot reuse its historical publication/pin. No C48 retry.
- C49 and C50 spent under their explicit exceptions; total50 exhausted. No retry/reset/C51 or further observation is authorized.
- GAME02 and MEDIA03/04 remain Pending; no sourced R17/R18/R19 unlocks28/13/15/16/17.
- Security remains37high-open/5medium-open; no risk accepted or whole-phase pass.
- C47 exact cause/private provenance and both historical archive causes remain UNKNOWN.

## Scope Notes and Decisions

- Work remains on docs/first-playable-game-milestone. Keep the pre-existing configuration/preparation edits outside these commits. No push or release occurred in this step.
- The native runtime stays deterministic, per-instance, C17 and host-independent. PROJECT-D-48's narrow private C ymfm interface exception remains the only admitted C++ runtime dependency exception; Z80/ymfm claims remain bounded by their admission evidence.
- Commercial game/BIOS bytes, identities, guest PCs, fetched words and raw reports remain ignored/local; public CI uses the rights-audited original fixture. Prior execution G3 receipts remain provenance. No package install, budget/golden change or qualification rerun occurred in 05-29; its measured checks/limitations are in 05-29-SUMMARY.md.
- Phase 04 was accepted 2026-10-12; its verification and source receipts own that acceptance. Historical decisions, metrics and superseded blocker chains remain in phase artifacts and STATE history at efa8d37. This current position supersedes older routing notes; no prior unsupported outcome is retroactively passed.
- Milestone-start triage (2026-10-07) found no open issues and one draft PR for the separate diagnostic delivery. It supplies no playable-game acceptance. A later shipping step must recheck current hosted receipts, PR status and history allowlist.
- 05-29 focused repair review is complete with all findings closed; 05-28 combined continuation review remains held pending eligible actual recovered continuation output and the unchanged 05-13 predicate. 05-26 and WR-02 reviews remain historical provenance.

## Decisions

Historical decisions and routing notes below retain their dates and outcomes. The Current Position and halted Plan05-38 supersede earlier routing commands; executed halt receipts remain historical and must not be replayed.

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

Historical planning boundary (2026-10-16):05-36 planned3tasks and final independent
check0blockers/0warnings. Only36ready after14;35halt/old pins remain. Phase05
incomplete, C47last, no execution. Next:
`$gsd-execute-phase 05 --gaps-only --ws first-playable-game`.

Historical execution boundary (2026-10-16):05-36 halted after its real full gate
and zero-call audit; final independent review and finish at47bd7f5 confirm
halt, no native calls and no C50 launch. No native ready plans; C47 last,
C48/C49 unspent, all downstream owners held. Next:
`$gsd-plan-phase 05 --gaps --ws first-playable-game`. Pause before planning.

Historical planning boundary (2026-10-16; superseded by the37halt):05-37 planned with three tasks; fresh
independent recheck clear, zero blockers/warnings. Only37ready after14;
28/13/15/16/17held, all old36 evidence preserved, C47last and C48/C49unspent.
Phase05 incomplete. Next:
`$gsd-execute-phase 05 --gaps-only --ws first-playable-game`. Pause here.
- [Phase 05]: Halt Plan 05-37 before full gates or C48 reservation because independent review found the pinned CTest parser accepts conflicting failure-trailer output; replan the parser correction and fresh publication boundary.
