---
phase: 05-selected-mvs-boot
plan: 23
subsystem: mvs-demand-loop-closeout
tags: [mvs, owned-68000, oracle, subset, stop-classification, rights, replan-required, r23, public-content-finding]
status: halted
requires:
  - phase: 05-selected-mvs-boot
    provides: plans 05-21 and 05-22 (demand loop, final row stop after 19, R23)
provides:
  - "17 tests/owned_cpu/ORACLE.md rows and 17 experiments/owned_cpu/SUBSET.md entries (PRM page, UM Rev. 9.1 Section 8 table and printed page, clocks, bus-tally reconciliation, regression and neighbor-control names), transcribed from the regression citation comments"
  - "'### Stop classification' (R1-R25) at the end of '## Plan 05-21 reruns' in 05-VALIDATION.md, open findings of both segments, 05-12 replan-required row marked superseded, next command"
  - "docs/mvs-media.md: 17 added encodings (rows 20-36), loop record paragraph, claim rows for I/O status, board registers, calendar and sound handshake; attract/start stays Not established"
  - "Rights rows for tests/owned_cpu/ORACLE.md and tests/mvs/test_mvs.c refreshed to HEAD"
affects: [05-13, next-gap-round]
plan_head_before: f16037f78e9b32abf606809a0a95a9876d57b8ac
plan_head_after: 2eadc62ef467439588288bbe52d9dac02a4266f5
actuals:
  tokens: 14000
  tasks: 3
  commits: 4
tech-stack:
  added: []
  patterns:
    - "Transcribe-only documentation plan: values copied from regression citation comments, checked by an automated mnemonic-to-ORACLE/SUBSET match"
key-files:
  created: []
  modified:
    - tests/owned_cpu/ORACLE.md
    - experiments/owned_cpu/SUBSET.md
    - experiments/owned_cpu/source-manifest.json
    - docs/mvs-media.md
    - docs/rights-inventory.md
    - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-VALIDATION.md
key-decisions:
  - "The loop's stop is classified R23 (total bound of 20 counted reruns spent while SUBQ.L #n,Dn, R1 kind cpu, is still first), row type replan-required, owner none; 05-21's earlier R20 stop is recorded as resolved by 05-22 rerun 10."
  - "Plan 05-13's precondition is not met: the last rerun-table row is neither attract_start, a protection or Condition B handoff nor the media sentinel, so 05-13 takes its branch (c) and does not start."
  - "The Z80 candidate is not in GLUEYNEO_RUNTIME_SOURCES, so tests/chips/Z80-ADMISSION.md is unchanged and the sound handshake claim is recorded as not implemented."
requirements-completed: []
coverage:
  - id: D1
    description: "ORACLE.md and SUBSET.md describe all 17 encodings added by 05-21 and 05-22 with the regressions' citations"
    requirement: GAME-02
    verification:
      - kind: other
        ref: "Task 1 transcription check (prints 'transcribed 17'); ctest --preset owned-debug and inventory.py check"
        status: pass
    human_judgment: false
  - id: D2
    description: "Stop classification R1-R25, 05-12 row superseded, media contract claim rows, encodings list"
    requirement: GAME-02
    verification:
      - kind: other
        ref: "Task 2 stop-classification check; check_sources.py --require S1,S17,S20,S21,S22,S8,S9 (89 rows ok)"
        status: pass
    human_judgment: false
  - id: D3
    description: "Public-content history scan passes at the plan's final commit"
    requirement: GAME-02
    verification:
      - kind: other
        ref: "python3 -I tools/public_content.py --root . --history-revision HEAD"
        status: fail
    human_judgment: true
    rationale: "Five planner-authored plan-file history objects carry a personal-path finding; the plan forbids fixing it here. A human or the 05-17 allowlist regeneration must decide."
  - id: D4
    description: "Selected rerun reaches attract_start"
    requirement: GAME-02
    verification: []
    human_judgment: true
    rationale: "Not achieved; GAME-02 stays Pending."
duration: 30min
completed: 2026-10-13
---

# Phase 5 Plan 23: Demand loop closeout Summary

**Documented all 17 encodings the two-segment demand loop added (ORACLE and SUBSET rows copied from the regression citations), classified the loop's stop as R23 `replan-required` at `SUBQ.L #n,Dn`, and halted before any push because the history scan flags five planner-authored plan-file objects.**

## Performance

- **Duration:** about 30 min
- **Started:** 2026-10-13T13:30:00Z (approximate)
- **Completed:** 2026-10-13T14:00:39Z
- **Tasks:** 3 (Task 3 ran its gates and stopped on the history scan as the plan prescribes)
- **Files modified:** 6 (5 outside `.planning`)

## Accomplishments

- Task 1 (tracer): 17 ORACLE rows and 17 SUBSET entries, one per counted `cpu` rerun row of 05-21 and 05-22. No regression comment disagreed with its implemented expectation. The automated check prints `transcribed 17`; `owned-debug` (65 of 65) and the inventory check pass.
- Task 2: `### Stop classification` with rows R1-R25 (observed: R1, R3, R10, R20 resolved, R23; all others none observed), open findings of both segments, the 05-12 row marked superseded, and the next command. The media contract lists encodings 20-36 and four new claim rows (I/O status, board registers, calendar, sound handshake).
- Task 3: rights rows for the two changed rights-tracked files refreshed (sha256 matches at HEAD); `--check-docs` passes; content gate G exits 0 over all 79 commits since LOOP_BASE including this plan's.

## Task Commits

1. **Task 1: transcription** - `1ff3af0` (docs); manifest record refresh `5d70e33` (chore, see deviation 1)
2. **Task 2: stop classification, claim table** - `ba6ffb7` (docs); `tests/chips/Z80-ADMISSION.md` unchanged (Z80 not linked)
3. **Task 3: rights refresh** - `2eadc62` (docs)

**Plan metadata:** the SUMMARY and state commit that follows this file.

## Files Created/Modified

- `tests/owned_cpu/ORACLE.md`, `experiments/owned_cpu/SUBSET.md` - 17 rows each
- `experiments/owned_cpu/source-manifest.json` - sha256 records of the two documents only
- `docs/mvs-media.md` - encodings 20-36, loop record, claim rows
- `docs/rights-inventory.md` - two rows refreshed
- `05-VALIDATION.md` - `### Stop classification`, 05-12 row superseded note

## Decisions Made

See `key-decisions`.

## Deviations from Plan

**1. [Rule 3 - Blocking] Source manifest records the sha256 of ORACLE.md and SUBSET.md**
- **Found during:** Task 1 verify (`owned_cpu_inventory_check` failed with "stale source manifest record" for both documents)
- **Issue:** the plan assumed documentation does not disturb the CPU identity, but the manifest hashes both documents. `experiments/owned_cpu/source-manifest.json` is not in `files_modified` (it is in gate G's allowlist).
- **Fix:** `inventory.py refresh-manifest`, committed separately so the transcription commit touches only ORACLE.md and SUBSET.md. Only the two sha256 values changed; no code or identity field changed.
- **Verification:** `inventory.py check` passes (30 owned fields, 10 compiled sources, 0 mutable globals); owned-debug 65 of 65 (the 65th test was the failing inventory check before the refresh).
- **Committed in:** `5d70e33`

**2. [Process] Task 2 plan check cites letter-suffixed S-ids**
- **Issue:** the plan's `check_sources.py --require` list is built from every `S\d+[a-z]?` token in the loop section, but `check_sources.py` records only the numeric part, so a suffixed id such as the last S21 or S22 continuation row reads as missing. Writing the S21 and S22 families by base id in the new classification rows avoids it.
- **Fix:** the new text cites "the S21 family" and "the S22 family"; `docs/mvs-media.md` keeps the lettered ids. Not a plan-file edit.

**Total deviations:** 2 (1 blocking manifest refresh, 1 process note). **Impact:** none on correctness; no code, test, budget or golden changed.

## Issues Encountered

- **blocked: public-content finding.** `python3 -I tools/public_content.py --root . --history-revision HEAD` exits 1 with `outcome: fail` and five findings, all rule `personal-path`, all in history objects of planner-authored plan files (excluded from gate G by design), none in a loop commit and none introduced by this plan:
  - `.planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-21-PLAN.md`, introduced by `5322a20` (object `01c43d2ff4a4`, and `fe678bd5cf7d` for 05-22-PLAN.md in the same commit)
  - `.../05-22-PLAN.md`, introduced by `8be7771` (`016eafeba35b`), `e188a02` (`167aa3a8021e`), `f92c161` (`a39d0178b83c`)
  Per Task 3, no other file was edited to hide it, nothing was pushed, and 05-13 was not started. The history allowlist is regenerated by plan 05-17; the replan must decide whether those objects are audited synthetic strings (allowlist) or need a history change. Content gate G over the loop and this plan exits 0 and `--check-docs` passes.
- The independent fresh-context reviewer (`open: independent reviewer`, carried from 05-21 and 05-22) could not be spawned by this executor either; recorded as open in the stop classification.

## Known Stubs

None.

## Threat Flags

None. The transcribed documents carry mnemonics, table numbers, printed pages, clock counts and test names only; no guest PCs, media digests, archive names, private paths or ROM bytes. The opcode families in SUBSET.md are the core's own decode masks, not fetched guest words.

## Next Phase Readiness

GAME-02 stays Pending. Plan 05-13 precondition: not met (last '### Rerun table' row is `replan-required`, R23, owner none); 05-13 takes its branch (c) and does not start. No protection-range access and no `attract_start` was observed. The phase needs a replan: `/gsd-plan-phase 05 --ws first-playable-game --gaps` (continue the demand loop from `SUBQ.L #n,Dn` with a fresh shared bound, rebuild `build/sdk-debug` before every qualification run, and resolve the five-object history finding above before any push). Phase 05 is not complete.

## Self-Check: PASSED

- Files exist: ORACLE.md, SUBSET.md, source-manifest.json, mvs-media.md, rights-inventory.md, 05-VALIDATION.md, this SUMMARY.
- Commits reachable from HEAD: `1ff3af0`, `5d70e33`, `ba6ffb7`, `2eadc62`.
- Gate G exits 0 over 79 loop commits; the history scan finding above is recorded, not hidden.
