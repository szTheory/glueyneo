# Phase 13: Neo Bomberman playable route - Discussion Log

**Date:** 2026-12-14
**Mode:** smart discuss (autonomous)

## Route-blocking CPU/board gaps

| # | Question | Options presented | User selection |
|---|----------|-------------------|----------------|
| 1 | If the Neo Bomberman route hits a missing CPU/board form, where is it fixed? | Accept all (fix route-blocking gaps in Phase 13; recommended) / Defer to Phase 14 / Discuss deeper | Accept all (fix route-blocking gaps in Phase 13) |

Notes: The user accepted the Phase 12 policy for the new title: focused fixes with
positive and neighbor tests, plus a complete first-fault record for Phase 14.

## Decided autonomously

[auto] [Input] — Q: "Which bundle and core?" → Selected: "`build/phase11/neobombe.gnmv` with the HEAD-built observation Release core" (reversible technical — run inputs are local files and rebuilds are cheap)
[auto] [Driver] — Q: "Reuse or new module?" → Selected: "Add a thin `tools/mvs/qualify_local_neobomberman.py` reusing existing helpers; leave the Last Resort driver untouched" (reversible technical — code layout is local)
[auto] [Input] — Q: "How is the route driven?" → Selected: "Process-local deterministic schedule; no OS Accessibility" (reversible technical — schedule is a local file)
[auto] [Evidence] — Q: "Where do private receipts live?" → Selected: "Ignored `build/phase13/` + `local/qualification/phase13/`, path-free" (reversible technical — ignored output is regenerable)
[auto] [Route] — Q: "Which captures and window?" → Selected: "Five 320x224 captures with a pre/post move+bomb movement window and an origin-relative sound window" (reversible technical — schedule is reversible)
[auto] [Evidence depth] — Q: "One run or many?" → Selected: "One actual run plus deterministic replay receipts" (reversible technical — runs can be repeated)

## Carried forward from Phase 12

- Minimal first-playable boundary and deterministic process-local input.
- Automated PCM/chip evidence; no human listen.
- Ignored, path-free receipts; failed runs preserved.
- Fresh host-availability confirmation immediately before any foreground launch.

## Deferred ideas

- Clearing the first stage segment for Neo Bomberman.
- The Last Blade playable route.
- Generalized CPU/board coverage and regression inventory (Phase 14).
- Human listen confirmation (not required).
