# Phase 14: CPU and board coverage for the new titles - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md — this log preserves the alternatives considered.

**Date:** 2026-12-15
**Phase:** 14-CPU and board coverage for the new titles
**Areas discussed:** Coverage driver, CPU/board scope, Depth and claims, Evidence and acceptance

---

## Coverage driver

| Option | Description | Selected |
|--------|-------------|----------|
| All three admitted titles via native deterministic schedules | Drive Last Resort, Neo Bomberman and The Last Blade through `mvs_qualify --frame-inputs`; reuse existing schedules and add a Last Blade one | ✓ |
| The Last Blade plus recorded ledger sites only | Narrower and cheaper, but leaves the other newly admitted titles unproven for CPU/board coverage | |
| Recorded forms only, no title driving | Would not discover new first-fault sites; weakest evidence for CPU-01 | |

**User's choice:** Selected autonomously (recommended default) under the autonomous run.
**Notes:** CPU-01 names the newly admitted titles; all three manifests were accepted in Phase 11.

---

## CPU/board scope

| Option | Description | Selected |
|--------|-------------|----------|
| Fault-driven only | Implement exactly the forms/board behavior an observed first-fault requires, with positive/neighbor/boundary regressions | ✓ |
| Speculative family completion | Complete whole MC68000 families in advance; large, unbounded, and not evidence-backed | |

**User's choice:** Selected autonomously (recommended default).
**Notes:** The project rules require bounded, evidence-backed runtime changes and proportional test cost.

---

## Depth and claims

| Option | Description | Selected |
|--------|-------------|----------|
| Bounded coverage only | Boot/attract/start plus a fixed active-frame window; record gameplay if reached, but make no playable-route claim | ✓ |
| Full The Last Blade playable route | Adds a new acceptance claim and video/audio evidence beyond CPU-01 and the v0.4 playable-route requirements | |

**User's choice:** Selected autonomously (recommended default).
**Notes:** PLAY-03 and PLAY-04 are the only playable-route requirements and are complete.

---

## Evidence and acceptance

| Option | Description | Selected |
|--------|-------------|----------|
| Extend existing suite and inventory | Owned-CPU CTest, ORACLE, SUBSET, inventory, first-fault ledger and path-free receipts under ignored `build/phase14/` | ✓ |
| New dedicated coverage harness | Duplicates existing qualification tooling and adds a second evidence path | |

**User's choice:** Selected autonomously (recommended default).
**Notes:** Reuses the established fault-driven pattern and keeps private evidence ignored and path-free.

---

## Claude's Discretion

- Exact The Last Blade active-frame horizon and input windows, and whether to shorten the reused Last Resort/Neo Bomberman schedules, are frozen at plan time from observed first-fault evidence.

## Deferred Ideas

- The Last Blade playable route with video/audio acceptance — not a v0.4 requirement.
- Speculative completion of full MC68000 instruction families — out of scope.
- Foreground RetroArch gameplay qualification for The Last Blade — later phase, user-confirmed host gate only.
- Broad roster/game-library compatibility — out of scope for v0.4.
