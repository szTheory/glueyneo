# Phase 09 Plan 09-03 checkpoint — offline implementation complete

**Plan 09-03 and Phase 09 remain incomplete.** The offline implementation,
generated-data checks, build and review are complete. Actual LB2 RetroArch
continuation and both SRAM-policy acceptance runs remain open, so `FRONT-04`
is still pending. No normal Plan 09-03 summary is written.

## Current preconditions

The last recorded keyboard-event preflight returned false for
`CGPreflightPostEventAccess`, and the CUA native UI bridge was unavailable.
This work did not launch RetroArch or run route, audio, continuation or policy
modes. The user does not need to restart the computer or terminal to continue.

Fresh-state execution also requires a local private scene contract through
`GLUEYNEO_PRIVATE_SCENE_CONTRACT`. The documented runner settings and accepted
Plan 09-01 route/audio binding do not supply or generate that contract. The
output workspace is now derived from the selected run output, so
`GLUEYNEO_FRONTEND_WORK` is no longer required. Keep the scene contract and all
its paths local; do not put its value in this checkpoint.

The previous failed route receipt remains preserved. The old Plan 09-01 route
receipts are stale after Plan 09-02 changed the core/tool identity. Allocate
fresh ignored output directories before refreshing them; do not overwrite or
promote old receipts.

## Offline work completed

The continuation runner now requires a terminated exporter and a separate
importer, verifies the restored native payload and exact capture container,
and compares the fixed suffix with an independent reset-prefix replay. It
requires a terminal post-suffix state event in the acceptance path.

The SRAM-policy runner now performs separate fresh exporter/importer
lifecycles for `restore-history` and `preserve-current`, with autosave disabled,
matching policy-specific effective configurations, distinct policy nonces,
independent reset-prefix witnesses and exact historical/current SRAM outcomes.
Lifecycle evidence binds each child PID/process-start identity and loaded
capture hash to its case nonce. The receipt validator rejects a repeated case
nonce, shared policy config, stale or incomplete lifecycle, or missing output
channel. The local workspace is derived under ignored run output; the scene
contract remains a required local input.

Generated-data controls cover missing terminal state, stale captures, changed
capture payload, nonce/config mismatch, duplicate state events, missing seed
and error cleanup. Private evidence remains outside Git. The public support
matrix leaves unmeasured LB2 frontend results unknown.

## Checks and review

The owned-debug build is current. The full synthetic Python frontend suite
passes all 169 tests under Python 3.13, and the five planned public CTests pass.
The system Python 3.9 cannot run the existing `int.bit_count` calls; use the
installed Python 3.13 for the full suite. A focused follow-up review found no
concrete findings in the nonce/capture binding or missing-terminal-state
controls. These checks establish only offline behavior and do not prove a live
RetroArch route or SRAM-policy pass.

## Remaining live acceptance

Before running any command below, both keyboard-event permission and
display/input access must pass, and the local `GLUEYNEO_PRIVATE_SCENE_CONTRACT`
must be available. No restart is implied. In a fresh shell, source the ignored
settings without printing them and use new ignored output directories for the
stale Plan 09-01 parent evidence:

```sh
source local/qualification/phase09/execution.env
python3 tools/mvs/qualify_local_lb2.py --mode route --input-manifest "$PHASE09_TASK01_MANIFEST" --output-dir "$PHASE09_TASK01_OUTPUT_DIR"
python3 tools/mvs/bind_lb2_audio_route.py --mode prepare
python3 tools/mvs/qualify_local_lb2.py --mode audio --input-manifest "$PHASE09_INPUT_MANIFEST" --output-dir "$PHASE09_OUTPUT_DIR"
python3 tools/mvs/bind_lb2_audio_route.py --mode finalize
python3 tools/mvs/qualify_local_lb2.py --mode continuation --input-manifest "$PHASE09_INPUT_MANIFEST" --output-dir "$PHASE09_OUTPUT_DIR"
python3 tools/mvs/qualify_local_lb2.py --mode policies --input-manifest "$PHASE09_INPUT_MANIFEST" --output-dir "$PHASE09_OUTPUT_DIR"
```

Preserve failed receipts and use a fresh output directory for each retry. The
first four commands refresh the current Plan 09-01 route/audio binding; the
last two run the actual Plan 09-03 continuation and policy acceptance. Do not
substitute synthetic evidence for these results. Phase 09-04 remains behind
Plan 09-03; the Phase 08 stop is unchanged.

## Saved setup and next step

Current manifests, ignored runner settings, the failed route receipt, this
checkpoint and the active workstream state are retained. Private media names,
paths, hashes, captures and receipt contents are not written here. It is safe
to clear context; no computer or terminal restart is needed. Once the two live
preconditions above are satisfied, the next GSD command is
`$gsd-execute-phase 09 --ws cpu-bus-diagnostic-sdk-alpha`, which resumes the
unfinished Plan 09-03 acceptance. The operator acts next only to make those
local preconditions available; the executor runs the listed commands.
