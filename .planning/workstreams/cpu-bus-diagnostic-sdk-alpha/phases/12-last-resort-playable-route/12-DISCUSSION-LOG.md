# Phase 12: Last Resort playable route - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md — this log preserves the alternatives considered.

**Date:** 2026-12-14
**Phase:** 12-last-resort-playable-route
**Areas discussed:** Route definition, CPU gaps, Host session, Sound evidence

---

## Route definition

| Option | Description | Selected |
|--------|-------------|----------|
| Minimal first playable | Boot → attract/title → coin/start → in-game with movement and fire, coherent video and representative sound. | ✓ |
| First stage segment | The minimal route plus the opening wave/segment. | |
| Title/attract only | Boot to attract/title without controllable play. | |

**User's choice:** Minimal first playable
**Notes:** Matches the roadmap's "controllable first playable state" wording.

## CPU gaps

| Option | Description | Selected |
|--------|-------------|----------|
| Fix route-blocking gaps here | Implement only the missing behavior blocking this route, with focused tests; Phase 14 generalizes. | ✓ |
| Defer all gaps to Phase 14 | Record first-fault sites and stop; Phase 14 fixes, then re-run Phase 12. | |
| Reorder Phase 14 first | Move CPU/board coverage ahead of the route phases. | |

**User's choice:** Fix route-blocking gaps here (Recommended)
**Notes:** Keeps the milestone order while bounding the Phase 12 work.

## Host session

| Option | Description | Selected |
|--------|-------------|----------|
| Prepare now, wait for unlock | Offline prep now; pause before the actual foreground run until the Mac is unlocked. | ✓ |
| Attempt background-only now | Run without foreground focus; weaker video/focus/audio evidence. | |
| User runs the route | Hand the exact command and inputs to the user. | |

**User's choice:** Prepare now, wait for unlock (Recommended)
**Notes:** The screen was locked (`CGSSessionScreenIsLocked=true`) at discuss time.

## Sound evidence

| Option | Description | Selected |
|--------|-------------|----------|
| Automated PCM/trace evidence | Non-silent representative audio frames with a firing/music signature; no human listen. | ✓ |
| Automated + one human listen | Adds a short human confirmation of recognizable sound. | |
| Defer sound to Phase 15 | Prove video and controllability now; sound later. | |

**User's choice:** "follow ur recs" — delegated to Claude.
**Notes:** Recorded as Claude's Discretion; chosen approach is automated PCM/trace evidence with no human listen.

---

## Decided autonomously

- [Evidence] — Q: "Where do private route receipts live?" → Selected: "Ignored `build/phase12/` + `local/qualification/`, path-free" (reversible technical — decided autonomously: ignored output is regenerable)
- [Input] — Q: "How is the route driven?" → Selected: "Process-local deterministic replay (`tools/mvs/replay_route.py` / `frontend_replay.py`); no OS Accessibility unless no equivalent path exists" (reversible technical — decided autonomously: input schedules are local files)
- [Build] — Q: "Which core for the actual run?" → Selected: "A current `owned-release` libretro core built from this HEAD; debug build for development" (reversible technical — decided autonomously: rebuilds are cheap and reversible)
- [Media] — Q: "Which BIOS?" → Selected: "The validated selected-BIOS input; the corpus `neogeo.zip` is rejected for its 64 KiB zoom and non-matching SM1" (reversible technical — decided autonomously: media choice is per-run input)
- [Reuse] — Q: "New harness or existing tooling?" → Selected: "Extend the existing bounded route/replay tooling; no new framework" (reversible technical — decided autonomously: code stays in the existing modules)
- [Evidence depth] — Q: "One run or many?" → Selected: "One actual run plus deterministic replay receipts; no repeated cold campaigns" (reversible technical — decided autonomously: runs can be repeated if needed)

---

## Claude's Discretion

- Sound evidence approach was delegated by the user; automated PCM/trace evidence is chosen.

## Deferred Ideas

- Clearing the first stage segment for Last Resort.
- Neo Bomberman route (Phase 13), generalized CPU/board coverage (Phase 14), human listen confirmation.
