# Phase 12: Last Resort playable route - Context

**Gathered:** 2026-12-14
**Status:** Ready for planning

<domain>
## Phase Boundary

Deliver one actual RetroArch bounded boot/attract/start route for Last Resort
(`lresort`) to a controllable first playable state with coherent video and
representative sound, using the generic media profile admitted in Phase 11.
"Minimal first playable" means: boot → attract/title → coin/start → in-game with
a deterministic input that visibly moves the ship and fires. It does not require
clearing a stage segment.

The phase owns the route evidence and any CPU/board behavior that blocks this
route. It does not own Neo Bomberman (Phase 13), the generalized CPU/board
coverage and regression set (Phase 14), MSX/LB2 regression controls or the
official release (Phase 15), or a broad compatibility sweep.

</domain>

<decisions>
## Implementation Decisions

### Route and acceptance
- Minimal first playable route: bounded boot → attract/title → coin/start →
  in-game with deterministic input that visibly moves the ship and fires, with
  coherent video and representative sound.
- Sound acceptance uses automated PCM/trace evidence: non-silent representative
  audio frames with a firing/music signature from the existing audio trace. No
  human listen is required; the claim is limited to measured audio behavior.

### CPU/board gaps
- Fix only the missing CPU/board behavior that blocks this bounded route, in
  Phase 12, with focused positive and neighbor tests. — **Reversibility:** costly
  — the fix lands in the owned CPU/board runtime and its test inventory; Phase 14
  then generalizes and regression-tests the full observed set, so a wrong shape
  here is carried forward and re-proved.
- Record every observed first-fault site (component/stage/reason/PC/opcode) for
  Phase 14, whether or not it was fixed here.

### Host session
- Prepare offline now: discuss, planning, current core build, deterministic
  replay schedule and receipts. — **Reversibility:** reversible — offline
  preparation does not launch a frontend.
- The actual foreground RetroArch video/audio run waits until the user unlocks
  the Mac and confirms it is available. The screen was locked
  (`CGSSessionScreenIsLocked=true`) at discuss time. Do not attempt a foreground
  launch while locked.

### Decided autonomously
- [Evidence] Q: "Where do private route receipts live?" → Selected: "Ignored `build/phase12/` + `local/qualification/`, path-free" — ignored output is regenerable.
- [Input] Q: "How is the route driven?" → Selected: "Process-local deterministic replay (`tools/mvs/replay_route.py` / `frontend_replay.py`); no OS Accessibility unless no equivalent path exists" — input schedules are local files.
- [Build] Q: "Which core for the actual run?" → Selected: "A current `owned-release` libretro core built from this HEAD; debug build for development" — rebuilds are cheap and reversible.
- [Media] Q: "Which BIOS?" → Selected: "The validated selected-BIOS input; the corpus `neogeo.zip` is rejected for its 64 KiB zoom and non-matching SM1" — media choice is per-run input.
- [Reuse] Q: "New harness or existing tooling?" → Selected: "Extend the existing bounded route/replay tooling; no new framework" — code stays in the existing modules.
- [Evidence depth] Q: "One run or many?" → Selected: "One actual run plus deterministic replay receipts; no repeated cold campaigns" — runs can be repeated if needed.

### Claude's Discretion
- Sound evidence approach was delegated by the user ("follow ur recs"); the
  chosen approach is automated PCM/trace evidence with no human listen.

</decisions>

<code_context>
## Existing Code Insights

### Reusable Assets
- `tools/mvs/qualify_local_boot.py` — bounded private MVS import/guest qualification, frontend, audio and scene modes.
- `tools/mvs/qualify_local_lb2.py` — bounded RetroArch route/selector/audio runner with strict receipt validation.
- `tools/mvs/replay_route.py` — BSV parse, deterministic schedule replay, checkpoint verification.
- `tools/mvs/frontend_replay.py` — sampled-input RGB/PCM replay and retained-evidence evaluation.
- `tools/mvs/mvs_import.c` / `mvs_importer` — normalize the private Last Resort set to a generic GNMV v3 bundle.
- `build/owned-release/glueyneo_libretro.dylib` — current release core target; the existing Dec 10 release predates the generic profile and must be rebuilt.
- `local/compat-corpus/lresort.zip` — private Last Resort set; `local/roms/selected-bios-input.zip` — validated selected BIOS.

### Established Patterns
- Actual frontend runs are bounded, private and receipt-based; private media and paths stay ignored.
- Deterministic process-local input is preferred over OS Accessibility/foreground input.
- Rejected media leaves the live machine intact; generic profile limits are fixed.
- Failed runs are preserved; do not relabel old receipts as current.

### Integration Points
- Libretro generic bundle load path (`src/libretro/libretro_core.c`).
- Owned CPU/board fault reporting (`glueyneo: MVS first fault:` line) and the CPU test inventory.
- CTest registration for focused CPU regressions.
- Private qualification wrappers under `local/qualification/`.

</code_context>

<specifics>
## Specific Ideas

- Use the generic `lresort` bundle from Phase 11's private corpus; do not re-admit media or change profile limits.
- Define a short, deterministic input schedule: coin/start, then movement and fire in the opening scene.
- Capture coherent video (screenshot/frame checks) and non-silent representative audio from the actual RetroArch run.
- The actual foreground run is gated on the user unlocking the Mac and confirming availability.

</specifics>

<deferred>
## Deferred Ideas

- Clearing the first stage segment for Last Resort — outside the minimal first-playable boundary.
- Neo Bomberman playable route — Phase 13.
- Generalized CPU/board coverage and regression inventory — Phase 14.
- Human listen confirmation of recognizable sound — not required; automated trace evidence is the chosen claim.

</deferred>
