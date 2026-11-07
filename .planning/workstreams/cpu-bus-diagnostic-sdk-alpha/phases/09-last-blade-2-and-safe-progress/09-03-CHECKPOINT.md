# Phase 09 Plan 09-03 checkpoint — offline implementation complete

**Plan 09-03 and Phase 09 remain incomplete.** The fresh-process continuation
and two-policy SRAM flows, generated-data controls, public checks, and offline
review are complete. Actual LB2 RetroArch continuation and policy acceptance
have not run, so FRONT-04 remains pending. No normal Plan 09-03 summary is
written.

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
while busy; no requirement or acceptance criterion was waived. Phase 09-04
remains a later wave depending on completion of Plan 09-03. One possible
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

## Remaining live acceptance

Before live commands, the Python runner's keyboard-event preflight and actual
RetroArch display/input access must pass. The Accessibility toggle alone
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
results cannot substitute for these actual frontend outcomes. Phase 09-04
remains behind Plan 09-03, and the Phase 08 safety stop is unchanged.

## Saved setup and next step

Current manifests, ignored settings, the failed route receipt, this checkpoint,
and the active workstream state are retained. Private media names, paths,
hashes, captures, and receipt contents are not written here. It is safe to
clear context; no computer or terminal restart has been needed. If a future
fresh-process keyboard preflight and display/input check pass, the next GSD
command is
`$gsd-execute-phase 09 --ws cpu-bus-diagnostic-sdk-alpha`. The executor then
refreshes route/audio receipts and performs actual continuation and policy
acceptance.
