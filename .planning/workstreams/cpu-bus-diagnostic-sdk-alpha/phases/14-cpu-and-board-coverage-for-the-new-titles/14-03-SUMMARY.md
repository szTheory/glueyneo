---
phase: 14-cpu-and-board-coverage-for-the-new-titles
plan: "03"
subsystem: emulation-core
tags: [neo-geo, mvs, cpu-coverage, native-receipt, last-resort, neo-bomberman, the-last-blade, path-free-evidence]

# Dependency graph
requires:
  - phase: 14-cpu-and-board-coverage-for-the-new-titles
    provides: exact MOVE.W (d8,PC,Xn),(xxx).L, EORI.L #imm,Dn and CMP.B (d8,PC,Xn),Dn admissions with a closed path-free first-fault ledger from 14-01 and 14-02
provides:
  - Last Resort and Neo Bomberman 3600-active-frame native controls with no unsupported event
  - The Last Blade final bounded 3600-active-frame native receipt with start observed and no unsupported event
  - path-free all-title coverage summary with per-title status, identities, ledger digest and playable_route_claim false
affects: [14-04-regression-inventory-rights, phase-14-verification]

actuals:
  tokens: 682
  tasks: 3
  commits: 0
  plan_head_before: 69b3ccd0503efe901e894925643db348178b853a
  plan_head_after: 69b3ccd0503efe901e894925643db348178b853a

tech-stack:
  added: []
  patterns:
    - all-title native coverage receipts recorded as ignored path-free JSON under build/phase14/
    - one path-free coverage summary keyed by title with per-title content digests, ledger digest and core-source digest
    - positive controls plus a bounded-coverage title with an explicit playable_route_claim false

key-files:
  created: []
  modified: []

key-decisions:
  - "Record the observed Last Blade outcome honestly: start_observed true, 3600/3600 active frames and no first unsupported event, as bounded coverage evidence only; no playable-route claim is made (D-04)."
  - "Keep the Last Blade driver and its tests byte-identical to 14-02 because no summary or replay helper was required by the final receipts."
  - "Use the Last Resort coin/start native control only; its driver movement/fire masks remain covered by the Phase 12 actual-route evidence and are not re-exercised here."
  - "Treat the native deterministic schedule replays as the D-07 replay evidence; the optional replay_route receipt was not produced because no prepared Last Blade schedule file existed, and the native receipt is the required evidence."
  - "Count forms_fixed and sites_deferred from the closed ledger (3 fixed forms, 0 deferred sites) so the coverage summary is mechanically auditable."

patterns-established:
  - "All-title coverage summary: per-title status/start/frames/fault, per-title content digest, ledger and core-source digests, playable_route_claim false, and a path-free assertion."

requirements-completed: []

coverage:
  - id: D1
    description: "Last Resort completes its prepared 3600-active-frame native coin/start control with start_observed true and no unsupported event."
    requirement: CPU-01
    verification:
      - kind: integration
        ref: "build/owned-debug-isolated/mvs_qualify <phase11 admitted bundle> --input-script coin@1,start@600 --active-frames 3600 -> build/phase14/lresort-control.json"
        status: pass
    human_judgment: false
  - id: D2
    description: "Neo Bomberman completes both its boot/start control and its frozen-offset movement/bomb 3600-active-frame schedules with start_observed true and no unsupported event."
    requirement: CPU-01
    verification:
      - kind: integration
        ref: "build/owned-debug-isolated/mvs_qualify <phase11 admitted bundle> --input-script coin@1,start@600 --active-frames 3600 -> build/phase14/neobombe-control.json"
        status: pass
      - kind: integration
        ref: "same plus --frame-inputs '1:0x1,9:0x0,599:0x2,607:0x0,900:0x60,940:0x0,1150:0x50,1190:0x0,1400:0x60,1440:0x0' -> build/phase14/neobombe-full-schedule.json"
        status: pass
    human_judgment: false
  - id: D3
    description: "The Last Blade final bounded native receipt completes 3600 active frames with start_observed true and no first unsupported event; the outcome is bounded coverage, not a playable route."
    requirement: CPU-01
    verification:
      - kind: integration
        ref: "build/owned-debug-isolated/mvs_qualify <phase11 admitted bundle> --input-script coin@1,start@600 --active-frames 3600 -> build/phase14/lastblad-final.json"
        status: pass
      - kind: integration
        ref: "fault-to-ledger and board-counter assertion over build/phase14/first-fault-ledger.json"
        status: pass
    human_judgment: false
  - id: D4
    description: "The all-title coverage summary is path-free, records exactly the three title keys with status/start/frames/fault/evidence, 64-hex ledger and core-source digests, forms_fixed/sites_deferred and playable_route_claim false."
    requirement: CPU-01
    verification:
      - kind: integration
        ref: "python3 -I assertion over build/phase14/coverage-summary.json"
        status: pass
    human_judgment: false

duration: 4min
completed: 2026-12-15
status: complete
---

# Phase 14 Plan 03: Final all-title native coverage receipts Summary

**Last Resort, Neo Bomberman and The Last Blade all completed 3600/3600 bounded native active frames with `start_observed: true` and no unsupported event, recorded in a path-free coverage summary with `playable_route_claim: false`.**

## Performance

- **Duration:** ~4 min
- **Started:** 2026-12-15T19:56:13Z
- **Completed:** 2026-12-15T20:00:05Z
- **Tasks:** 3/3
- **Tracked files modified:** 0 (verification-only plan; evidence under ignored `build/phase14/`)

## Accomplishments

- Last Resort completed the prepared native `--input-script coin@1,start@600 --active-frames 3600` control: `status: active_frames_completed`, `start_observed: true`, 3600/3600 frames, no first unsupported event.
- Neo Bomberman completed both schedules: the boot/start control and the movement/bomb schedule using the frozen Phase 13 offsets (`1:0x1,9:0x0,599:0x2,607:0x0,900:0x60,940:0x0,1150:0x50,1190:0x0,1400:0x60,1440:0x0`), each 3600/3600 with no fault.
- The Last Blade completed its final bounded receipt with `start_observed: true`, 3600/3600 active frames and no `first_unsupported_event`. This is recorded as bounded coverage only (D-04); no playable route is claimed.
- The closed first-fault ledger (3 fixed forms, 0 deferred sites) and the all-title coverage summary are path-free and carry 64-hex ledger, core-source and per-title content digests.
- No foreground RetroArch launch occurred, no cap or schedule was changed, and no admitted row was touched.

## Task Commits

This plan produced no tracked source changes, so no task commits were made:

1. **Task 14-03-01: Last Resort and Neo Bomberman native controls** - verification only; receipts under ignored `build/phase14/`
2. **Task 14-03-02: The Last Blade final bounded receipt** - verification only; driver left byte-identical, no replay helper needed
3. **Task 14-03-03: Path-free coverage summary** - verification only; summary under ignored `build/phase14/`

**Plan metadata:** SUMMARY/STATE/ROADMAP committed separately.

## Files Created/Modified

Private ignored evidence (not tracked, not committed, path-free):

- `build/phase14/lresort-control.json` - Last Resort 3600-frame native control receipt.
- `build/phase14/neobombe-control.json` - Neo Bomberman boot/start 3600-frame native receipt.
- `build/phase14/neobombe-full-schedule.json` - Neo Bomberman movement/bomb 3600-frame native receipt.
- `build/phase14/lastblad-final.json` - The Last Blade final bounded native receipt.
- `build/phase14/coverage-summary.json` - path-free per-title summary with ledger/core/content digests.

No tracked source file changed. `tools/mvs/qualify_local_lastblad.py` and `tests/mvs/test_qualify_local_lastblad.py` remain byte-identical to 14-02.

## Per-title Outcomes

| Title | Evidence | Status | start_observed | Frames | First unsupported event |
|-------|----------|--------|----------------|--------|--------------------------|
| Last Resort | native-control | `active_frames_completed` | true | 3600/3600 | none |
| Neo Bomberman (boot/start) | native-control | `active_frames_completed` | true | 3600/3600 | none |
| Neo Bomberman (movement/bomb) | native-control | `active_frames_completed` | true | 3600/3600 | none |
| The Last Blade | bounded-coverage | `active_frames_completed` | true | 3600/3600 | none |

Exact final Last Blade command (unchanged after discovery):

```
build/owned-debug-isolated/mvs_qualify <phase11 admitted bundle> \
  --input-script coin@1,start@600 --active-frames 3600
```

## Verification Results

- `last resort and neo bomberman controls ok` - all three control receipts are `active_frames_completed`, `start_observed: true`, 3600 requested and completed, with no `first_unsupported_event`; the movement/bomb receipt used the frozen offsets.
- `lastblad final receipt ok` - the final receipt completed 3600 frames with no fault, so the closed-ledger match was not needed; the ledger has no `open` site.
- `no lastblad replay receipt` - optional replay not produced; no prepared Last Blade schedule file existed, and the native deterministic schedule satisfies the D-07 replay clause.
- `coverage summary ok` - path-free, exactly three title keys, required per-title fields, 64-hex ledger and core-source digests, integer `forms_fixed`/`sites_deferred`, `playable_route_claim: false`, no absolute path.

## Decisions Made

- Recorded The Last Blade as clean bounded coverage (3600/3600, start observed, no fault) without a playable-route claim; reaching this window is observed evidence under D-04, not a new acceptance claim.
- Left the Last Blade driver and tests byte-identical because no summary/replay helper was needed.
- Kept the Last Resort control to the native coin/start script; its movement/fire masks remain the Phase 12 actual-route evidence and were not re-exercised.
- Did not generate a `replay_route` receipt: the optional prepared schedule file was absent, and the native schedule replay is the required D-07 evidence.
- Derived `forms_fixed` (3) and `sites_deferred` (0) from the closed ledger for auditability.

## Deviations from Plan

None - plan executed exactly as written. The optional replay receipt was not produced because `build/phase14/lastblad-schedule.json` did not exist, which the plan explicitly permits.

## Issues Encountered

- The Last Blade now completes the full bounded window with no fault, so the plan's fault-to-ledger branch was satisfied by the clean-success branch. The earlier discovery sites remain recorded as fixed in the ledger.

## Known Stubs

None.

## Threat Flags

None - no new runtime, network, auth or filesystem trust boundary was introduced; the work produced only bounded native receipts and a path-free summary under ignored output.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

- Plan 14-04 can run the regression, inventory and rights cascade with the all-title coverage evidence in place.
- `build/phase14/coverage-summary.json` is path-free and sets `playable_route_claim: false`; it binds per-title content digests, the ledger digest and the owned CPU source digest.
- CPU-01 remains open until plan 14-04 completes the regression/inventory/rights cascade.

---
*Phase: 14-cpu-and-board-coverage-for-the-new-titles*
*Completed: 2026-12-15*

## Self-Check: PASSED

- Private receipts exist: `build/phase14/lresort-control.json`, `neobombe-control.json`, `neobombe-full-schedule.json`, `lastblad-final.json`, `coverage-summary.json`.
- No tracked source file changed; the driver and its tests are byte-identical to 14-02.
- Verification: all three control receipts clean, the Last Blade final receipt clean with the ledger closed, and the coverage summary path-free with `playable_route_claim: false`.
