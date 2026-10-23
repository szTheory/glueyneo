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
- MEDIA-02, MEDIA-03, MEDIA-04 and GAME-02 are complete after named Phase05
  verification on 2026-10-20. Phase06 accepted GAME-03/GAME-04 through 9/9
  automated UAT checks on 2026-10-23. Phase07 has not started.
- The source-qualified unmapped sound-write discard fix is committed at
  `00eeed49f5c5e67c3aef744a37024d8873fc75c0`. Its original synthetic evidence
  is retained. It does not establish a successful game boot.
- Phase05 plans 05-01 through 05-04 are complete for execution. The maintained
  runner records bounded first-main-or-sound diagnostics locally and exposes a
  finite generic public projection. Plan05-02 added source-qualified CPU/board
  behavior and guest-generated regressions, with an independent clean review.
- Plan05-03 is complete with the reviewed GNMV v3 path, shared native renderer,
  and a bounded 600-frame native run that visibly reached the selected title.
  This native evidence is distinct from frontend acceptance. The current-revision
  `python3 tools/mvs/qualify_local_boot.py --acceptance --frontend` run passed
  all five predicates and overall acceptance: selected archive import, guest execution, actual pinned
  frontend, recognizable title and exact identities. The bound capture and
  identity record remain local. Earlier black-frame failure and the second
  debug OCR `unknown` remain preserved; the exact screenshot frame is known
  only to be at or beyond the 720-successful-video-frame lower bound. At that point this was
  execution evidence; named Phase05 verification subsequently accepted it. See
  [05-04-CHECKPOINT.md](phases/05-selected-mvs-boot/05-04-CHECKPOINT.md).
- The earlier private main-bus event's exact access and cause remain unknown.
  The earlier title-independent BIOS request/entry predicate (`attract_start`)
  and subsequent initialization progress do not establish selected-title
  rendering, frontend behavior, or GAME-02 acceptance.
- Exact older sound-fault and archive-failure causes remain unknown. They are
  historical evidence gaps, not permission prerequisites for new development.
- Historical security findings and prior verification verdicts remain unchanged.
  The current Plan05-04 register reconciles all 16 applicable findings as
  closed against the current acceptance and independent review evidence. Plan
  execution and named Phase05 verification are complete.

## Next GSD step

Current 2026-10-23 route: Phase06 is complete, with 4/4 plans, 18/18 goal
truths and [9/9 automated UAT checks](phases/06-active-title-control/06-UAT.md).
Next: `$gsd-discuss-phase 07 --ws first-playable-game`. Pause before starting it.

Apply PROJECT-D-45 and [METHODOLOGY.md](../../METHODOLOGY.md#shift-left-verification-and-minimal-human-handoff):
close fully machine-covered UAT from evidence, without a redundant approval
prompt or mandatory playthrough. Reopen only affected claims after relevant
implementation/environment/criteria changes or a concrete regression. Add CI
coverage only for recurring fault value. Optional play and any residual human
observation must have a specific useful purpose.

## Historical 2026-10-22 route — superseded

The following failed campaign, timeout and open-threat account is preserved
history, superseded by the current UAT and STATE.md; do not execute its route.

Earlier2026-10-22 route: one current-source frontend calibration passed all
predicates, was reviewed and frozen; a fresh paired acceptance then failed only
combined movement and aggregate. Its projectile track passed, but only one of
two required actor-translation observations qualified: the final action
silhouette had tied best translations while the control remained trackable.
Action/control input transitions differed by one successful-video sequence even
though capture intervals overlapped. Preserve both failed acceptance attempts,
the prior incomplete run, the passing calibration and the diagnostic probe.
Do not run another GUI campaign until a focused capture-binding/actor-
correspondence diagnosis identifies a materially new repair. No thresholds,
regions, references, native schedule or runtime changed.

Fresh owned-debug configure/build/full CTest passed74/74 in136.40seconds.
The selected sdk-asan-ubsan checks passed3/4; `mvs_import_contract` timed out,
and serial isolation confirmed its 3600-frame qualifier exceeds the existing
120second subprocess bound. The local evidence checker passes12/12 integrity
checks while reporting acceptance false and no receipt. Its focused regression
passes15/15, including a replay-valid current failed report, receipt-negative,
and actual capture corruption cases. A positive accepted-receipt test remains
unexercised because no passing receipt exists. T-06-12 remains high/open and
Plan06-04 incomplete. Next named step:
`$gsd-debug Phase06 Plan04 combined actor-track capture interval ambiguity --ws first-playable-game`.
After that focused debug, resume with `$gsd-execute-phase 06 --ws first-playable-game`.
Do not advance to verify-work or Phase07 until execution completes and the user
continues.
The older foreground account below is historical, not the current route.
See [checkpoint](phases/06-active-title-control/06-04-CHECKPOINT.md).

### Historical foreground continuation

Phase06 execution is currently authorized through
`$gsd-execute-phase 06 --ws first-playable-game`. Its STATE.md and plan summaries
own current execution progress. Plan04 remains incomplete. The resumed debug
traced the latest three foreground failures to idle screen lock using retained
foreground readbacks and explicit historical session restrictions. An unchanged
bounded current-source acquisition subsequently completed; no runtime or
security-setting repair was justified. Earlier failures remain unexplained.
Frontend calibration/freeze and native pairs passed at the preceding evaluator
identity; the reviewed build-freshness repair invalidated those results. Current
acceptance remains unavailable, and saved evidence is unchanged. The next named
step after the debug boundary is `$gsd-execute-phase 06 --ws first-playable-game`
for current-source calibration/freeze and paired acceptance in an available
interactive session. After all four plans and execution gates finish,
pause for `$gsd-verify-work 06 --ws first-playable-game`; do not start that named
step or Phase07 automatically.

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
