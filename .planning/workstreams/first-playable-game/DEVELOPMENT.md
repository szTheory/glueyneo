# First Playable Game development

Current policy, reset at the user's request on 2026-10-16. This document and
[AGENTS.md](../../../AGENTS.md) govern future work in this workstream.

## Development loop

Work in normal OpenGSD phases and small plans organized around observable emulator
behavior. Within an authorized execution or debug step:

1. Reproduce the first incorrect or unsupported event with useful diagnostics.
2. Check the applicable hardware source or clearly identified reference model.
3. Make the smallest coherent runtime or harness correction and a meaningful regression.
4. Rerun affected tests and the local scenario as needed to evaluate the hypothesis.
5. Review the resulting change independently and run the required acceptance checks.

Routine corrections to related tests, diagnostics, build integration and documentation
belong in that same step. Apply the installed workflow's deviation and repeated-failure
rules. Escalate a real change in architecture, scope, security policy, or available
resources. Pause between named GSD steps for the user's review and model choice.

Bound each execution by appropriate emulated work, memory and host time. If effort
needs a session budget, measure time or tokens spent. The former C1–C50 lifetime
counter, consumed test slots, per-run observation owners, publication/pin ceremonies
and their replan rules are retired. Do not extend, reset, translate or replace that
scheme with a differently named quota. Rerunning a corrected implementation does
not erase or pass its previous failure.

## Evidence and tools

Use one maintained developer runner with private, bounded first-fault diagnostics
covering both main and sound paths. Preserve enough operation, address, width, source
site and device-error context to distinguish the failure. Keep raw commercial-media
data and derived diagnostics ignored. Public reports contain the allowed generic
outcome. Verify that capture works with original synthetic inputs before relying on it.

Keep developer diagnostics and acceptance verdicts distinct. A successful producer
exit does not mean the emulated guest succeeded. Retain exact input/build identities
and failed results, and bind formal acceptance and releases to tested code. Development
iterations do not require independent publication/admission of a new executable for
every run. Required correctness, privacy, licensing, CI and security checks remain.

Run focused checks during a fix; run broader applicable checks at the integration or
acceptance boundary. A documentation-only change does not justify replaying game
observations or all historical gates. Never weaken expected results to get green.

## Current implementation facts

- Phase04 is accepted for its public fixture and bounded dependency workloads.
- The owned C17 68000 foundation was admitted for a diagnostic subset. That does
  not establish complete 68000 or Neo Geo BIOS/game coverage.
- MEDIA-02 is complete. MEDIA-03, MEDIA-04 and GAME-02 remain pending;
  Phases06 and07 have not started.
- The source-qualified unmapped sound-write discard fix is committed at
  `00eeed49f5c5e67c3aef744a37024d8873fc75c0`. Its original synthetic evidence
  is retained. It does not establish a successful game boot.
- Phase05 plans 05-01 and 05-02 are complete. The maintained runner now records
  bounded first-main-or-sound diagnostics locally and exposes a finite generic
  public projection. Plan05-02 added source-qualified CPU/board behavior and
  guest-generated regressions, with an independent clean review.
- Plan05-03 is complete with the reviewed GNMV v3 path, shared native renderer,
  and a bounded 600-frame native run that visibly reached the selected title.
  This native evidence is distinct from frontend acceptance. Plan05-04 is in
  progress: the latest actual pinned RetroArch run loaded selected content and
  exited cleanly with expected geometry, but its bound screenshot-hotkey
  capture was all black. Its title predicate and overall acceptance are `fail`,
  and its frame boundary is unmeasured. The native 600-frame boundary includes
  the BIOS prelude and is not equivalent. The current disposition, route
  comparison, and next diagnostic are recorded in
  [05-04-CHECKPOINT.md](phases/05-selected-mvs-boot/05-04-CHECKPOINT.md).
- The earlier private main-bus event's exact access and cause remain unknown.
  The earlier title-independent BIOS request/entry predicate (`attract_start`)
  and subsequent initialization progress do not establish selected-title
  rendering, frontend behavior, or GAME-02 acceptance.
- Exact older sound-fault and archive-failure causes remain unknown. They are
  historical evidence gaps, not permission prerequisites for new development.
- Historical security findings and prior verification verdicts remain unchanged.
  The current Plan05-04 register reconciles 16 applicable findings, with the
  all-black title predicate retained as the only blocking high finding. The
  plan and Phase05 remain incomplete.

## Next GSD step

Plans05-01 through 05-03 are complete. Plan05-04 remains incomplete at its
current actual frontend/title result: the app loaded and exited cleanly, but the
bound capture was all black, so title acceptance fails. Continue
`$gsd-execute-phase 05 --ws first-playable-game` within the same authorized
execution after isolating callback pixels from the frontend screenshot path as
specified in [05-04-CHECKPOINT.md](phases/05-selected-mvs-boot/05-04-CHECKPOINT.md).
Do not retry the unchanged app route or infer frontend success from the native
title frame. Once Plan05-04 is actually complete, pause and use the separate
named command `$gsd-verify-work 05 --ws first-playable-game`; do not advance to
Phase06 automatically.

A useful lesson from other emulators is to establish component behavior independently
and use a debugger to identify the first divergence. MAME provides device-specific
[watchpoints](https://docs.mamedev.org/debugger/watchpoint.html) and
[execution history](https://docs.mamedev.org/debugger/general.html#history).
The [mGBA test suite](https://github.com/mgba-emu/suite) illustrates targeted
hardware workloads. [68000 single-step tests](https://github.com/SingleStepTests/m68000)
are another candidate to evaluate; their MAME ancestry is differential evidence,
and they are not admitted dependencies or fixtures here.

## Historical material

[Retired workflow evidence](retired/2026-10-16-development-workflow/README.md)
preserves the old plans, receipts, debugging records and routing snapshots.
Consult it for a specific factual question, not as executable instructions.
Do not bulk-load it as current context or resume its helpers, pins or sessions.
No game, frontend, release or sibling-project action is authorized by this cleanup.
