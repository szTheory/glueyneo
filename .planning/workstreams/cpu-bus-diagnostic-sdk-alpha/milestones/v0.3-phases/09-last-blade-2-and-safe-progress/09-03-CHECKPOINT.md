# Phase 09 Plan 09-03 checkpoint — offline implementation complete

**Current route, 2026-11-07 (D9-06): Plan 09-03 is complete for offline
implementation only**, as recorded in [09-03-SUMMARY.md](09-03-SUMMARY.md)
from the existing evidence below. Actual continuation/policy acceptance has
not run; FRONT-04 and Phase 09 remain incomplete. Next is
`$gsd-execute-phase 09 --wave 4 --ws cpu-bus-diagnostic-sdk-alpha` for offline
09-04 only. Actual 09-05 is separately deferred. Do not retry the unchanged
access preflight, request more permissions, restart the computer/terminal or
launch a frontend. No user action is needed to preserve that stop.

## Current gate

Codex UI can inspect and navigate System Settings, so display and mouse control
are available in this session. Terminal.app was already enabled under
Accessibility; after the user authorized it, Python.app was enabled there too.
However, a fresh Python 3.13 process still fails
`CGPreflightPostEventAccess`, and `CGRequestPostEventAccess()` returned false.
No keyboard event was posted and no RetroArch, route, audio, continuation, or
policy command was run. The live input gate remains closed. No computer or
terminal restart has been performed.

The user chose to defer actual acceptance for approximately one or two weeks
while busy; no requirement or acceptance criterion was waived. Revised Plan
09-04 is ready for offline Wave 4; actual acceptance is isolated in Wave 5 /
09-05. This delay is a reminder only, not a timer or recurring retry. One possible
separate investigation is the existing host-contention seed at
`.planning/seeds/SEED-261024-kuv-host-pacing-qos-and-contention.md`; it remains
unstarted and would need its own bounded scope.

There is no separate Phase 07 scene, sound, media-selector, or
`GLUEYNEO_PRIVATE_SCENE_CONTRACT` input. The Phase 09 scene is built at runtime
from the current LB2 manifest and strictly validated Task-01 route/audio
receipts and binding. It requires the observed 40-row Task-01 active route to
match exactly and end at its final neutral frame (`active_start + 39`). Its
explicit four-frame continuation suffix is RIGHT, neutral, A, neutral; this
suffix is separately bound and is not inferred from the route's neutral tail.
The scene and report bind the parent receipt identities and current importer
digest. The workspace remains derived beneath each ignored run output.

The failed route receipt and prior route/audio receipts remain preserved. The
prior Plan 09-01 receipts are stale for current source identities. Once live
input access is available, refresh route/audio evidence into fresh ignored
outputs before actual Plan 09-03 acceptance; never overwrite or promote old
receipts.

## Offline work and checks

The continuation runner requires a terminated exporter, a distinct importer,
the validated restored payload, and an independent reset-prefix witness. Both
SRAM policies run separate fresh exporter/importer lifecycles with autosave
disabled, policy-specific configurations, distinct reset-prefix witnesses,
and exact historical/current SRAM outcomes. Generated controls cover missing,
stale, mismatched, and error paths, including changed importer identity. Private
evidence remains outside Git and unmeasured frontend outcomes remain unknown.

The full generated Python frontend suite passes 176 tests under Python 3.13.
The owned-debug build passes. The five planned public state CTests pass, and a
post-review rerun of the fresh-process contract, state retention, and state
rejection CTests passes. Review found an importer identity omission in receipt
revalidation; the importer digest is now in the scene, source identity, and
report comparison, with a generated stale-report regression. A separate
generated control proves that any route row after the exact final-neutral
capture boundary is rejected. These checks establish offline behavior only.

## Deferred Plan 09-05 actual live acceptance

Only after explicit user live resume and a changed access condition may the
runner's keyboard-event preflight be checked once; it and actual RetroArch
display/input access must pass before live commands. Elapsed time or offline
completion never triggers that check. The Accessibility toggle alone
does not satisfy the preflight. Source the ignored local runner settings
without printing them, allocate fresh ignored output directories, and refresh
current Task-01 route/audio
evidence. Then run actual continuation and both policies. The concrete command
sequence is:

```sh
source local/qualification/phase09/execution.env
python3 tools/mvs/qualify_local_lb2.py --mode route --input-manifest "$PHASE09_TASK01_MANIFEST" --output-dir "$PHASE09_TASK01_OUTPUT_DIR"
python3 tools/mvs/bind_lb2_audio_route.py --mode prepare
python3 tools/mvs/qualify_local_lb2.py --mode audio --input-manifest "$PHASE09_INPUT_MANIFEST" --output-dir "$PHASE09_OUTPUT_DIR"
python3 tools/mvs/bind_lb2_audio_route.py --mode finalize
python3 tools/mvs/qualify_local_lb2.py --mode continuation --input-manifest "$PHASE09_INPUT_MANIFEST" --output-dir "$PHASE09_OUTPUT_DIR"
python3 tools/mvs/qualify_local_lb2.py --mode policies --input-manifest "$PHASE09_INPUT_MANIFEST" --output-dir "$PHASE09_OUTPUT_DIR"
```

Do not run this sequence until both live input preconditions pass. Preserve
every failed receipt and use a fresh output directory for each retry. Synthetic
results cannot substitute for these actual frontend outcomes. This sequence
belongs only to deferred 09-05. Offline 09-04 uses generated evidence only;
the Phase 08 safety stop is unchanged.

## Saved setup and next step

Current manifests, ignored settings, the failed route receipt, this checkpoint,
and the active workstream state are retained. Private media names, paths,
hashes, captures, and receipt contents are not written here. It is safe to
clear context; no computer or terminal restart has been needed. The next
command is `$gsd-execute-phase 09 --wave 4 --ws cpu-bus-diagnostic-sdk-alpha`.
It performs only offline docs/privacy/validator work, then stops. No automatic
Wave 5 selection or unchanged preflight retry follows. After the user
explicitly resumes live acceptance with changed usable access, the later
command is `$gsd-execute-phase 09 --wave 5 --ws cpu-bus-diagnostic-sdk-alpha`,
subject to 09-05's entry checkpoint and completed offline work.

## Owner update (2026-11-08): Wave 5 input strategy

The owner resumed Wave 5 and stated that access changed since the previous
failure. No fresh preflight or RetroArch launch has occurred. The owner prefers
simulated controls wherever they preserve the frontend behavior being tested,
and wants to avoid repeated macOS Accessibility setup and foreground takeover.

The current `run_route` path calls `preflight_keyboard_posting`, then uses
`HeldMVSKeys` and CoreGraphics events to drive the game. Fresh continuation
state save/load operations already use the owned RetroArch stdin command pipe;
the separate guest-input sequence still uses OS keyboard injection. A
RetroArch replay could drive that sequence while keeping the real frontend
state/SRAM paths, but compatibility with the pinned local frontend and the
current observation contract remains unverified. The official RetroArch
Network Control Interface also exposes menu/state/replay commands over UDP;
the existing private stdin path is the preferred control boundary if it can
support the replay flow. No replay implementation or qualification has been
attempted.

This is a strategy pause, not an access denial. Before resuming 09-05, the
owner should choose between the current GUI-controlled acceptance, a focused
replan to prove a replay-driven path, or a separate optional Metal Slug X
player-feedback session. Manual MSX feedback cannot close Last Blade 2
`FRONT-04`. The docs at `docs/frontend-continuation.md` also retain an older
claim that a private scene-contract setting is required; reconcile it against
the current plan/runner before relying on that setup instruction.

Recommended next command: `$gsd-discuss-phase 09 --ws
cpu-bus-diagnostic-sdk-alpha`. No live command, build, or test was run for this
review. Private local configuration and evidence remain untouched.
