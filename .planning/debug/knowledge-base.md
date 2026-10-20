# GSD Debug Knowledge Base

These are factual engineering lessons from retained investigations. Historical
results are evidence, not current permissions, routing, prerequisites or run
limits. The active workstream's [development contract](../workstreams/first-playable-game/DEVELOPMENT.md)
owns development practice. Original Phase 05 sessions are retained in the
[retired evidence directory](../workstreams/first-playable-game/retired/2026-10-16-development-workflow/debug/).

## Retain the first main or sound bus fault

An earlier sound failure report retained only its component, stage and reason;
its exact access remains unknown. A later private capture identified an unmapped
sound-port write that the runtime incorrectly rejected. The source-grounded
repair discards those writes; original synthetic write-continuation cases and
unsupported-read negatives distinguish the intended behavior.

The latest selected workload reported a main-bus access fault. Its exact access
was not retained: the host formatter suppressed variadic access details, while
the diagnostic overlay covered sound failures only. A prospective synthetic
overlay now observes the first main or sound fault at its recorder, retaining
operation, address, width and source site privately. Its synthetic controls
cannot reconstruct the missing selected access or prove game continuation.

## Judge semantic results separately from process exit

A diagnostic producer exited successfully while reporting a valid main-bus
fault. Exit status alone does not establish successful guest execution or game
acceptance. Output parsers also once ignored contradictory unmatched CTest
trailers; complete-stream validation repaired that separate harness defect.
Preserve failed output and distinguish parser behavior, runtime behavior and
acceptance predicates.

## Test integrated sound behavior at the transfer boundary

Synthetic investigations reproduced instruction-only sound catch-up, an
unconnected BIOS source selector, missing normalized BIOS bytes and absent
MVS-to-YM2610 integration. Repairs connected instance-owned chip state, register
access, clocks, IRQs and sample callbacks, and advanced old sound state before
the relevant bus transfer. Existing regressions observe fetched bytes, actual
register round trips, transfer ordering, clock partition invariance, reset and
instance isolation. These subsystem results do not establish selected-game
sound or identify an earlier underdetermined fault.

## Define input response from a guest-semantic signal

A host-edge-only observer mistook a title timeout for an input response. A
source-defined, fresh BIOS-origin P1 start indication after ordered coin/Start
events distinguishes the intended path. Timer-only, stale-epoch, clear and
wrong-origin negatives exercise that distinction. A diagnostic flag is not
automatically evidence of game or credit acceptance.

## Keep tool tests from mutating the source tree

An isolated Python child used `-I`, which ignores `PYTHONDONTWRITEBYTECODE`, and
wrote bytecode into a source snapshot. `-B` prevents that write. Another child
ran a real entry point whose directory creation escaped its test fixture;
running a test-owned copy contained the side effect. File-only inventories do
not detect added empty directories. Provenance tests that need Git history
cannot assume an exported snapshot contains `.git`.

Two historical Git-archive mismatches still have unknown causes. Diagnostic
counts and bounded private path/type deltas were added; later passing tests
did not causally resolve the earlier failures. Investigate a recurrence from
its actual mismatch instead of inferring a cause from a shared error token.

## Audit packaging and reference boundaries explicitly

Sound integration exposed omitted vendor sources, headers and sanitizer helper
flags in manually maintained build/package identities. Relocated consumers and
compile-closure checks exercise those boundaries. A separate historical G3
private-root heuristic misclassified a generic temporary suffix; its exact
source-bound regression remains in `tests/tools/test_g3_source.py`. That test
now reads the retained historical fixture; its old plan is not executable
development policy.

## Frontend probes depend on real host behavior

The resolved RetroArch startup investigation found a launch-context registration
failure, input taps too short for per-frame polling, viewport screenshots with
OSD overlays, and requests sent before the window was ready. Held input,
raw-frame screenshots and bounded readiness polling repaired the demonstrated
harness failures. Those observations are specific to their recorded host and
fixture; they do not qualify other hosts or private games.

## phase05-retroarch-black — Capture readiness and logger lifetime
- **Date:** 2026-10-20
- **Error patterns:** black frontend capture, missing frame checkpoints, logger cleared after load
- **Root cause(s):** Host-delay screenshot request preceded useful guest video; metadata environment probes cleared the runtime logger and hid readiness/fault diagnostics.
- **Fix:** Gate capture on bounded successful-video checkpoints; acquire logger in retro_init and retain it until deinit; read readiness logs incrementally with fault precedence.
- **Files changed:** src/libretro/libretro_core.c, tests/libretro/retroarch_smoke.py, tests/libretro/test_retroarch_smoke.py, tests/mvs/test_mvs.c, docs/mvs-media.md
- **Why not caught:** Callback tests omitted post-load metadata probes; screenshot tests accepted host delay without guest progress.
- **Recurrence guard:** tests/mvs/test_mvs.c callback logger/progress/reset regressions; tests/libretro/test_retroarch_smoke.py VideoCheckpointTests for timeout, split/late markers and fault precedence.
- **Limits:** Two changed-app captures privately recognizable; first OCR pass, second unknown retained. Original failures preserved; Plan05-04 and Phase05 remain incomplete.
---
