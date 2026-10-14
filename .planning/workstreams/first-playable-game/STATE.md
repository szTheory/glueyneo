---
gsd_state_version: "1.0"
milestone: first-playable-game
milestone_name: First Playable Game
current_phase: 05
current_phase_name: Selected MVS Boot
current_plan: 27
status: blocked
last_updated: "2026-10-14T02:55:19Z"
last_activity: 2026-10-14
last_activity_desc: Archive diagnostics reviewed; original cause UNKNOWN; C26 unchanged
state_head: 63c1d2c217887c35de68f847ed0db59de6c6250e
progress:
  total_phases: 4
  completed_phases: 1
  total_plans: 91
  completed_plans: 85
  percent: 25
stopped_at: "Debug awaiting failing-archive capture; 05-27 halted before C27; C26 unchanged"
---

# Project State

## Project Reference

See [PROJECT.md](../../PROJECT.md), [REQUIREMENTS.md](REQUIREMENTS.md) and [ROADMAP.md](ROADMAP.md) for current contracts. Dated preparation is provenance; current phase artifacts own active evidence.
**Core value:** Trustworthy Neo Geo emulation that other software can embed easily.
**Current focus:** Phase 05 — Selected MVS Boot

## Current Position

Phase: 05 (Selected MVS Boot) — BLOCKED
Current Plan: 27 (halted)

05-29 completed 4/4 tasks with focused independent review and fixes. Its source revision af5aacf passed owned Debug 65/65, SDK 17/17 selected tests, matrix 45 cases/1440 assertions, owned ASan/UBSan 65/65 and SDK 51/51 with the documented storage exclusion covered normally. Current 05-27 required ownedDebug failed 64/65 in qualification_runner GuideClaimTest.test_claims_appended_after_the_generated_block_are_rejected: archive completeness rejected before the expected status-claim assertion. Inventory and SDK 17/17 passed. No C27 guest observation or runtime change occurred; C26/table/MAX_RUN_CHUNKS256/C50 unchanged.

The frozen whole-phase closeout at c7890c7 retains security 122 rows/85 closed/31 high open/6 medium open, valid 23-summary coverage and gaps_found: 1/5 verifier truths, 1/4 roadmap criteria. All eight 29 repair findings remain closed. Debug source 63c1d2c adds reviewed diagnostic-only counts and private capture; targeted 30/30 and owned Debug 65/65 (177 Python tests) passed, with zero natural mismatch captures. Both original archive causes remain independently UNKNOWN. Two unchanged auto-resumes stopped at the installed no-progress guard; the debug session remains investigating. These passes do not explain either original failure or complete 27/Phase 05.

## Progress

Progress: [███░░░░░░░] 25%; Phase 04 accepted, Phase 05 incomplete. 23/29 summaries include historical halts. Installed ready list is empty: 05-28/13..17 are blocked by halted 05-27. MEDIA-02 Complete; MEDIA-03/04/GAME-02 Pending.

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

### Backlog

- 04-64 (2026-10-11): G5WR-01, G5WR-02 and G5IN-01 recorded fixed pending the diff-scoped /gsd-code-review, which confirms or reopens them
- Pre-ship history allowlist step (user decision 2026-10-11; scope: pre-ship rows of the first-playable-game milestone branch, not reachable from git merge-base HEAD main): before the milestone squash merge run python3 tools/verify_playable.py --history-allowlist check; if stale run --history-allowlist write, commit it alone, run --history-allowlist check again, then the squash simulation (docs/testing.md "History gates after a squash merge"); rows added after the milestone squash merge are never covered. Frozen by 04-64 at e3a3a62d3828 (141 rows); the /gsd-code-review disposition edits make it stale until this step runs
- 04-58 in-run review (2026-10-11): D58IN-02 deferred for the diff-scoped /gsd-code-review: a working-tree digest comparison inside `rights_revision_errors` would extend the five-part `source_revision` predicate that docs/rights-inventory.md defines as the whole check; the working-tree digest is already enforced by `public_content.validate_repository_inventory` (and the release archive check), and the rights refresh is the final step of each round. Re-raise it in a tracked review file if the two gates disagree again.

## Session Continuity

Stopped after diagnostic-only debug work with no failing-archive capture. 05-27 remains halted before C27. Resume evidence: ../../debug/git-archive-completeness-blocks.md, phases/05-selected-mvs-boot/05-27-SUMMARY.md and 05-EXECUTION-CLOSEOUT-REVIEW.md.

When a natural failure capture becomes available, next command: `$gsd-debug continue git-archive-completeness-blocks --ws first-playable-game`. Inspect its pinned commit/archive digest/path-type delta and origin; the capture command is in docs/testing.md. No more broad reruns or new gap plan from unchanged UNKNOWN. Do not replay29, dispatch28/13..17, or reset/rebase C. Any later recovery must explicitly handle 27's existing halted SUMMARY; ordinary execution will not replay it. Pause at this debug boundary.

## Blockers

- Original required owned Debug 64/65 failed before claim assertion. Diagnostic-only source now preserves a bounded private discriminator on recurrence; the final 65/65 pass produced no such capture. Missing evidence remains the original differing path/type and repository vs environment cause. No causal repair, exclusion or gate relaxation is claimed.
- Historical25-SR-06 remains UNKNOWN after one passing 29 diagnostic. Distinct named failures share an archive path without establishing shared cause. All raw failed outcomes retained.
- C27 and guest continuation remain unrun; C26 last row is preserved. Existing 27 owns demand work after resolution; 13 exact guest gate remains unmet;28 combined review/transcription remains held.
- MEDIA-03/04/GAME-02 Pending. 14 owns frontend frame/input bridge, 15 pinned selected-app evidence, 16/17 final hosted/public receipts. Source/synthetic/MAME checks do not establish selected compatibility or silicon truth.
- Current security 122 rows/85 closed/31 high open/6 medium open; no accepted risks. Open rows include pending owned implementation and current qualification/publication evidence, not 31 newly discovered defects.

## Scope Notes and Decisions

- Work remains on docs/first-playable-game-milestone. Keep the pre-existing configuration/preparation edits outside these commits. No push or release occurred in this step.
- The native runtime stays deterministic, per-instance, C17 and host-independent. PROJECT-D-48's narrow private C ymfm interface exception remains the only admitted C++ runtime dependency exception; Z80/ymfm claims remain bounded by their admission evidence.
- Commercial game/BIOS bytes, identities, guest PCs, fetched words and raw reports remain ignored/local; public CI uses the rights-audited original fixture. Prior execution G3 receipts remain provenance. No package install, budget/golden change or qualification rerun occurred in 05-29; its measured checks/limitations are in 05-29-SUMMARY.md.
- Phase 04 was accepted 2026-10-12; its verification and source receipts own that acceptance. Historical decisions, metrics and superseded blocker chains remain in phase artifacts and STATE history at efa8d37. This current position supersedes older routing notes; no prior unsupported outcome is retroactively passed.
- Milestone-start triage (2026-10-07) found no open issues and one draft PR for the separate diagnostic delivery. It supplies no playable-game acceptance. A later shipping step must recheck current hosted receipts, PR status and history allowlist.
- 05-29 focused repair review is complete with all findings closed; 05-28 combined continuation review remains blocked by 27.05-26 and WR-02 reviews remain historical provenance.
