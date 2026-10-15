---
gsd_state_version: "1.0"
milestone: first-playable-game
milestone_name: First Playable Game
current_phase: 05
current_phase_name: Selected MVS Boot
current_plan: 30 of 30
status: blocked
stopped_at: Halted 05-30 Task 3 at owned Debug inventory failure; C47 not started
last_updated: "2026-10-15T03:39:23.376Z"
state_head: 7c95f2e6b842adb9d8a25569e4238efb31d39d1e
progress:
  total_phases: 4
  completed_phases: 1
  total_plans: 92
  completed_plans: 86
  percent: 25
last_activity: 2026-10-15
last_activity_desc: Plan 05-30 halted at owned CPU source-manifest mismatch; C46/R22 retained, C47 not started
---

# Project State

## Project Reference

See [PROJECT.md](../../PROJECT.md), [REQUIREMENTS.md](REQUIREMENTS.md) and [ROADMAP.md](ROADMAP.md) for current contracts. Dated preparation is provenance; current phase artifacts own active evidence.
**Core value:** Trustworthy Neo Geo emulation that other software can embed easily.
**Current focus:** Phase 05 — Selected MVS Boot

## Current Position

Phase: 05 (Selected MVS Boot) — BLOCKED
Current Plan: 30 of 30

Plan 05-30 has a halted 2/3 execution receipt at Task 3: required owned Debug CTest reached 65/66, and `owned_cpu_inventory_check` rejected the changed `CMakeLists.txt` source-manifest record. No manifest waiver/change, later aggregate gate, or selected invocation occurred; C46/R22 remains unchanged and C47 was not started. The concrete ownership question and next user-invoked planning command are recorded in `05-30-SUMMARY.md`.

Current run state remains **C46/50**, **MAX_RUN_CHUNKS 256**. After diagnostic/control GREEN, current gates and actual independent repair review, 05-30 allows exactly one changed-diagnostics C47 attempt. Every native launcher attempt, including zero completed instructions or uncertain entry/result, consumes that slot; only proven zero-call pre-entry refusal remains C46. No further observation occurs in 05-30. Only the unchanged accepted 05-13 R17/R18/R19 preconditions can unlock 05-28; otherwise a halted/blocked summary keeps downstream work held and names the concrete debug question.

The fresh whole-phase assessment at frozen source `6a51aa5` is gaps_found, 2/5 verifier truths and 2/4 roadmap criteria; this is not a playability percentage. Current security assessment covers 122 pre-existing-plan rows: 86 closed, 29 high open, seven medium open. Current code review, integration and validation coverage are reconciled in 05-GAP-LEDGER.md. Both original archive causes remain independently UNKNOWN. Phase 05 and GAME-02 remain incomplete; MEDIA-02 Complete, MEDIA-03/04/GAME-02 Pending.

Next user-invoked command: `$gsd-plan-phase 05 --ws first-playable-game --gaps` to resolve the `CMakeLists.txt` / owned CPU source-manifest ownership question before another current-source gate run. Preserve the workflow pause before planning; do not continue to 05-28 from this halt.

## Progress

Progress: [███░░░░░░░] 25%; Phase 04 accepted, Phase 05 incomplete. Plan 05-27 has a complete execution receipt at the C46/R22 stop; it does not complete GAME-02 or establish selected-media acceptance. Downstream plans await resolution of that execution error. Milestone totals include historical designed stops and do not establish selected-game acceptance. MEDIA-02 Complete; MEDIA-03/04/GAME-02 Pending.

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

### Backlog

- 04-64 (2026-10-11): G5WR-01, G5WR-02 and G5IN-01 recorded fixed pending the diff-scoped /gsd-code-review, which confirms or reopens them
- Pre-ship history allowlist step (user decision 2026-10-11; scope: pre-ship rows of the first-playable-game milestone branch, not reachable from git merge-base HEAD main): before the milestone squash merge run python3 tools/verify_playable.py --history-allowlist check; if stale run --history-allowlist write, commit it alone, run --history-allowlist check again, then the squash simulation (docs/testing.md "History gates after a squash merge"); rows added after the milestone squash merge are never covered. Frozen by 04-64 at e3a3a62d3828 (141 rows); the /gsd-code-review disposition edits make it stale until this step runs
- 04-58 in-run review (2026-10-11): D58IN-02 deferred for the diff-scoped /gsd-code-review: a working-tree digest comparison inside `rights_revision_errors` would extend the five-part `source_revision` predicate that docs/rights-inventory.md defines as the whole check; the working-tree digest is already enforced by `public_content.validate_repository_inventory` (and the release archive check), and the rights refresh is the final step of each round. Re-raise it in a tracked review file if the two gates disagree again.

## Session Continuity

**Last session:** 2026-10-15T03:39:23.190Z
**Stopped at:** Halted 05-30 Task 3 at owned Debug inventory failure; C47 not started
**Resume file:** phases/05-selected-mvs-boot/05-30-PLAN.md

Historical planning boundary, before this execution: the authorized gap-planning step refreshed the whole-phase evidence batch, reconciled the current ledger and produced one three-task plan. All four requirements and eight decisions have plan coverage; the independent checker passed after exact ten-test inventory ownership and zero-instruction attempt accounting were added. The strict content-gate migration adds only the exact 05-30 allowance and explicit owner recognition; historical predicates and immutable source dispositions remain intact. No runtime source, selected count or historical 05-27 receipt changed. Keep the existing opt-in private archive capture for directly invoked required CTest in execution. No later named workflow began.

## Blockers

- C46/R22 native_execution_error has no component/stage/reason discriminator. Plan 05-30 owns the private diagnostic repair, controls and one counted changed-diagnostics observation; C46's underlying cause remains UNKNOWN.
- T-05-34/T-05-70 lack the disabled-NMI no-handler/no-reply control; 05-30 owns that regression. No runtime bypass was demonstrated.
- Actual attract/start is unaccepted; 05-13's exact protection/guest preconditions remain. 05-28 owns runtime admission transcription and combined review only after accepted 05-30 output; 05-14/15 own the frontend bridge and agent-runnable selected RetroArch flow; 05-16/17 own current hosted/outgoing receipts.
- Both original archive failures remain independently UNKNOWN. Subsequent passing full gates do not explain them; retain original failed outcomes and capture a discriminator only if a failure recurs.
- Current security remains OPEN_THREATS, 29 high open and seven medium open across the frozen 122-row audit. Most open rows are existing pending implementation/qualification owners; no risk was accepted. Plan 05-30's new proposed mitigations require execution and audit evidence before closure.
- Plan 05-30 is halted before C47: required owned Debug CTest passed 65/66 and owned_cpu_inventory_check rejected the changed CMakeLists.txt source-manifest record. The manifest is outside this plan's ownership; no waiver, manifest edit, later aggregate gate, or selected invocation occurred.

## Scope Notes and Decisions

- Work remains on docs/first-playable-game-milestone. Keep the pre-existing configuration/preparation edits outside these commits. No push or release occurred in this step.
- The native runtime stays deterministic, per-instance, C17 and host-independent. PROJECT-D-48's narrow private C ymfm interface exception remains the only admitted C++ runtime dependency exception; Z80/ymfm claims remain bounded by their admission evidence.
- Commercial game/BIOS bytes, identities, guest PCs, fetched words and raw reports remain ignored/local; public CI uses the rights-audited original fixture. Prior execution G3 receipts remain provenance. No package install, budget/golden change or qualification rerun occurred in 05-29; its measured checks/limitations are in 05-29-SUMMARY.md.
- Phase 04 was accepted 2026-10-12; its verification and source receipts own that acceptance. Historical decisions, metrics and superseded blocker chains remain in phase artifacts and STATE history at efa8d37. This current position supersedes older routing notes; no prior unsupported outcome is retroactively passed.
- Milestone-start triage (2026-10-07) found no open issues and one draft PR for the separate diagnostic delivery. It supplies no playable-game acceptance. A later shipping step must recheck current hosted receipts, PR status and history allowlist.
- 05-29 focused repair review is complete with all findings closed; 05-28 combined continuation review waits for accepted 05-30 output.05-26 and WR-02 reviews remain historical provenance.

## Decisions

Historical decisions and routing notes below retain their dates and outcomes. The Current Position and Plan 05-30 supersede all earlier continuation/replanning commands; do not replay them.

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
