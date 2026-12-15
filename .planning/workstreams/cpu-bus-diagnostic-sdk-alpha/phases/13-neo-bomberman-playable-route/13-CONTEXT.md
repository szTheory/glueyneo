# Phase 13: Neo Bomberman playable route - Context

**Gathered:** 2026-12-14
**Status:** Ready for planning

<domain>
## Phase Boundary

Deliver one actual RetroArch bounded boot/attract/start route for Neo Bomberman
(`neobombe`) to a controllable first playable state with coherent video and
representative sound, using the generic media profile admitted in Phase 11.
"Minimal first playable" means: boot → attract/title → coin/start → in-game with
a deterministic input that visibly moves the character and places a bomb. It does
not require clearing a stage segment.

The phase owns the route evidence and any CPU/board behavior that blocks this
route. It does not own Last Resort (Phase 12, complete), the generalized CPU/board
coverage and regression set (Phase 14), The Last Blade, MSX/LB2 regression
controls or the official release (Phase 15), or a broad compatibility sweep.

</domain>

<decisions>
## Implementation Decisions

### Route and acceptance
- Minimal first playable route: bounded boot → attract/title → coin/start →
  in-game with deterministic input that visibly moves the character and places a
  bomb, with coherent video and representative measured sound. (Carried forward
  from the Phase 12 minimal-first-playable pattern.)
- Sound acceptance uses automated PCM/trace evidence: non-silent representative
  audio with a bomb/movement signature from the existing audio trace. No human
  listen is required; the claim is limited to measured audio behavior.

### CPU/board gaps
- Fix only the missing CPU/board behavior that blocks this bounded route, in
  Phase 13, with focused positive and neighbor tests. — **Reversibility:** costly
  — the fix lands in the owned CPU/board runtime and its test inventory; Phase 14
  then generalizes and regression-tests the full observed set, so a wrong shape
  here is carried forward and re-proved.
- Record every observed first-fault site (component/stage/reason/PC/opcode) for
  Phase 14, whether or not it was fixed here.

### Host session
- Prepare offline now: discuss, planning, current core build, deterministic
  replay schedule and receipts. — **Reversibility:** reversible — offline
  preparation does not launch a frontend.
- The actual foreground RetroArch video/audio run waits for a fresh user
  confirmation that the Mac is unlocked and available; the readiness record is
  freshness-bound to 10 minutes. Do not launch while locked or unconfirmed.

### Decided autonomously
- [Input] Q: "Which bundle and core?" → Selected: "`build/phase11/neobombe.gnmv` with the HEAD-built observation Release core" — run inputs are local files and rebuilds are cheap.
- [Driver] Q: "Reuse or new module?" → Selected: "Add a thin `tools/mvs/qualify_local_neobomberman.py` reusing `retroarch_smoke` and replay helpers; leave the verified Last Resort driver untouched" — code layout is local and reversible.
- [Input] Q: "How is the route driven?" → Selected: "Process-local deterministic schedule; no OS Accessibility unless no equivalent path exists" — the schedule is a local file.
- [Evidence] Q: "Where do private receipts live?" → Selected: "Ignored `build/phase13/` + `local/qualification/phase13/`, path-free" — ignored output is regenerable.
- [Route] Q: "Which captures and window?" → Selected: "Five 320x224 captures with a pre/post move+bomb movement window and an origin-relative sound window" — the schedule is reversible.
- [Evidence depth] Q: "One run or many?" → Selected: "One actual run plus deterministic replay receipts; no repeated cold campaigns" — runs can be repeated if needed.

### Claude's Discretion
- The coin/start/movement/bomb frame offsets are frozen by the prepared
  1801-mask schedule (Plan 13-03) and validated by Plan 13-01's native
  full-schedule probe. There is no runtime calibration run. If the prepared
  schedule does not reach the in-game/movement window, the offsets are adjusted
  offline in a declared Plan 13-03 tracked change with unit tests, a regenerated
  schedule and a re-run deterministic replay before the gated Plan 13-04 run.

</decisions>

<code_context>
## Existing Code Insights

### Reusable Assets
- `tools/mvs/qualify_local_lastresort.py` — bounded actual-route driver pattern (readiness, manifest, receipts, chip window) to mirror without modifying.
- `tools/mvs/replay_route.py` — BSV parse, deterministic schedule replay, checkpoint verification.
- `tests/libretro/retroarch_smoke.py` — process-local startup, capture, WAV, chip-log and cleanup primitives.
- `build/phase11/neobombe.gnmv` — private generic v3 bundle admitted by Phase 11.
- `build/local-frontend-observations-release/glueyneo_libretro.dylib` — observation Release core; rebuild from HEAD before the actual run.
- `local/qualification/phase12/lresort-manifest.json` — private manifest shape to mirror for `phase13`.

### Established Patterns
- Actual frontend runs are bounded, private and receipt-based; private media and paths stay ignored.
- Deterministic process-local input is preferred over OS Accessibility/foreground input.
- Failed runs are preserved; do not relabel old receipts as current.
- Rights/fingerprint cascades are refreshed in follow-up commits after any tracked source or doc change.

### Integration Points
- Libretro generic bundle load path (`src/libretro/libretro_core.c`).
- Owned CPU/board fault reporting (`glueyneo: MVS first fault:` line) and the CPU test inventory.
- CTest registration for focused CPU regressions and the new driver tests.
- Private qualification wrappers under `local/qualification/`.

</code_context>

<specifics>
## Specific Ideas

- Use the generic `neobombe` bundle from Phase 11's private corpus; do not re-admit media or change profile limits.
- Define a short, deterministic input schedule: coin/start, then movement and bomb placement in the opening scene.
- Capture coherent video (320x224 frames) and non-silent representative audio from the actual RetroArch run.
- The actual foreground run is gated on a fresh user confirmation of host availability.

</specifics>

<deferred>
## Deferred Ideas

- Clearing the first stage segment for Neo Bomberman — outside the minimal first-playable boundary.
- The Last Blade playable route — later phase.
- Generalized CPU/board coverage and regression inventory — Phase 14.
- Human listen confirmation of recognizable sound — not required; automated trace evidence is the chosen claim.

</deferred>
