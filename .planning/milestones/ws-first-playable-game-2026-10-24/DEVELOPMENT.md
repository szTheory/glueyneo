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

A desktop-dependent plan must not serialize unrelated native/package work. Model
actual artifact dependencies in OpenGSD; let final reconciliation join independent
branches. A resource-waiting plan remains incomplete without stopping ready work.
Do not add new qualification tooling while waiting unless a concrete missing check
or reproduced fault justifies it.

## Headless development and shared desktop

User direction, 2026-10-24: repeated foreground game windows disrupt ordinary
computer use. Default to focused headless checks during development. Before a
foreground run, explain the particular missing integration fact, expected window
count/duration and desktop availability. Do not silently fall back from a failed
headless check to a GUI launch. Execution authorization does not mean the shared
desktop is available continuously. Keep focused diagnostics and final acceptance
distinct; the full qualification path retains its criteria.

| Need | First path | Evidence boundary |
|------|------------|-------------------|
| Runtime, input, PCM, lifecycle or determinism repair | Native C tests and real libretro callback harness, headless on macOS | Executes the actual core; does not observe the OS renderer or audio device |
| Pixel predicate or capture-binding diagnosis | Retained-capture evaluator below | Checks original capture hashes/input/configuration/transfer binding and current predicates; never refreshes acquisition or playback |
| Recorder or active-route seam | Explicit targeted audio-only tracer during an available desktop window | One actual foreground boot; no full graphics acceptance |
| Affected final frontend integration | Full frontend campaign at an integration boundary | Actual pinned app, captures, current core and enabled route; heard/recognizable sound stays separate |

For public clean-source integration without taking the desktop:

```sh
python3 tools/verify_playable.py --clean --headless
```

This runs committed-source static/shared builds, installed C sound consumers,
the full public CTest suite and existing chip/source checks. The receipt explicitly
uses `qualification_scope=public-core-headless` and `retroarch_smoke.status=not-run`.
It cannot supply or publish frontend/device evidence. Commit implementation before
this command so it tests the intended source. Use focused CTest selections while
editing; reserve this cold integration path for a completed change.

Evaluate a specific retained campaign without opening RetroArch:

```sh
python3 tools/mvs/frontend_replay.py \
  --evaluate-captures "local/qualification/phase06/run-<run-id>/frontend-report.json" \
  --scene-contract local/qualification/phase06-contract.json
```

Choose the explicit report for the defect or known acquisition; the command does
not pick a favorable run automatically. It preserves the original report and
writes a separate ignored evaluation. Changed captures, input/configuration,
source binding, schedule or contract reject evaluation. A newly changed evaluator
can diagnose the old pixels with their original implementation identity; that
result is labeled `retained_frontend_evaluated`, `new_frontend_observation=false`,
`native_execution=not-run`, `device_evidence=not-refreshed`. A failed/unknown
behavioral aggregate exits nonzero. This is a diagnostic lane, not a replacement
for current-core execution or a new frontend acceptance receipt.

Evaluate a specific retained normal/action audio trace without playback or
native execution:

```sh
python3 tools/mvs/frontend_replay.py \
  --evaluate-audio-trace "local/qualification/phase06/run-<run-id>/frontend-audio-trace.json" \
  --scene-contract local/qualification/phase06-contract.json \
  --sound-contract local/qualification/phase07-sound-contract.json
```

This validates original receipt and PCM/chip/input/clock bindings, then applies
the current window selector. It preserves acquisition identities, reports no new
device observation and leaves paired causal outcomes unknown without the omission
control. This is an analysis lane; the production control matrix still requires
current-source receipts. Earlier menu confirmation using the same A key must not
be mistaken for the frozen firing event.

When the desktop is available and only the recorder/route needs measurement:

```sh
python3 tools/mvs/qualify_local_boot.py --active-scene frontend \
  --scene-contract local/qualification/phase06-contract.json \
  --sound-contract local/qualification/phase07-sound-contract.json \
  --frontend-audio-only
```

This is explicitly foreground, retains the same per-invocation bounds, and skips
the ten visual boots. Its result is `active_scene_frontend_audio_recorded` with
unknown visual predicates. It cannot satisfy full-scene acceptance. The command
can instead use `--frontend-audio-controls-only` for the bounded sound matrix:
normal action/control plus muted and disabled action runs, at most four windows
with the existing 120-second per-window cap and headless replay between them.
This stops before graphics acquisition, reports
`active_scene_frontend_audio_controls_recorded`, and leaves visual predicates
and visually dependent causal sound outcomes unknown. A successful matrix is
not full-scene acceptance. The two audio-only options are mutually exclusive.

The command without either option remains the complete integration campaign.
Its sound matrix tests
exact common music immediately after the normal pair, before opening the other
two route controls. All required sound receipts precede the ten visual boots.
Do not use this full campaign as the default repair loop.

Prefer existing local C/libretro tools over adding a container, display server or
capture dependency to get a headless loop. Docker is a possible later Linux
build/CI isolation option; it is not selected as a dependency. Docker Desktop's
[Linux VM](https://docs.docker.com/faqs/platform/) means container results cannot
qualify the pinned macOS app, CoreAudio or physical playback. Likewise a null
video/audio driver changes the measured route. The pinned RetroArch source
provides [bounded frame execution and replay CLI options](https://github.com/libretro/RetroArch/blob/v1.22.2/retroarch.c),
but those options alone do not prove compatible replay, renderer or device
behavior in this build. Do not build a new replay/virtual-display subsystem until
it provides a concrete benefit beyond the existing callback harness.

For comparisons involving runtime speed, distinguish optimized versus Debug
builds, emulated time and host pacing; do not attribute slowdown to contention
without a representative profile. Background tests still use host CPU: keep
parallelism bounded and avoid running heavy builds/tests during live pacing
measurements. No performance improvement or original-hardware timing claim is
made by a faster retained-capture evaluation.

Queryable efficiency lessons and measured limits are in the provisional
[Phase07 extraction](phases/07-sound-and-scenario-qualification/07-LEARNINGS.md)
and [project discovery index](../../LEARNINGS.md).

## Current implementation facts

- Phase04 is accepted for its public fixture and bounded dependency workloads.
- The owned C17 68000 foundation was admitted for a diagnostic subset. That does
  not establish complete 68000 or Neo Geo BIOS/game coverage.
- MEDIA-02, MEDIA-03, MEDIA-04 and GAME-02 are complete after named Phase05
  verification on 2026-10-20. Phase06 accepted GAME-03/GAME-04 through 9/9
  automated UAT checks on 2026-10-23. Phase07 was accepted2026-10-24:
  7/7 plans,9/9 goal truths and24/24 UAT rows (23 automated plus one bound user
  listening observation). All20 workstream requirements are Complete. Host-load
  slowdown remains unmeasured; milestone audit/archive and the sibling SDK
  lifecycle remain separate. Use STATE.md for the current next command.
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

Current2026-10-24 route: all7 Phase07 plans/17 tasks are executed. Plan05's
four actual audio controls and ten fresh visual roles pass all scoped machine
music/fire/release and visual predicates; no audio window was repeated in the
reviewed continuation. Plan07's literal installed C recipe, current61-item rights
inventory and independent46-file review pass after two focused repairs. Current
owned79/79 and immutable public61/61 checks pass; the public receipt explicitly
marks frontend not-run. Historical failures remain retained.

Final configured execution gates are complete; goal verification is
`human_needed`,8/9 with no implementation blocker and one listening item. Physical audibility and
recognizable scene music/fire remain unknown; no current summary closes that
judgment or any requirement/UAT/phase acceptance. STATE.md and the final goal
assessment route to `$gsd-verify-work 07 --ws first-playable-game`. No GUI is queued. Pause before named
verify-work/UAT, shipping or another phase after this execute-step boundary.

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
