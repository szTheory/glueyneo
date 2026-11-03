# Phase 09 Plan 09-03 Checkpoint — macOS keyboard access needed

**Phase 09 remains incomplete.** Plans 09-01 and 09-02 are complete. Plan
09-03 implementation has not started.

## Setup completed

- Found the private LB2/BIOS inputs and installed pinned RetroArch locally.
  The app version and executable identity match the project pin.
- Rebuilt the current ordinary and observed frontend cores, state-process
  witness, and importer targets after Plan 09-02 changed the source identity.
- The previous ignored manifests and environment files were stale. Created new
  route/audio manifests bound to the current build and a private runner settings
  file at `local/qualification/phase09/execution.env`. Both manifests pass the
  strict input validator. All files remain ignored and mode-restricted.
- A bounded route attempt stopped before frontend launch. The preserved private
  receipt records `blocked_or_unknown` at the keyboard preflight. A direct
  `CGPreflightPostEventAccess` check confirms macOS keyboard-event posting is
  unavailable in this session. The native UI-control bridge is also offline.
  No RetroArch process was launched; the failed attempt remains preserved.

## Required owner action

Grant macOS Accessibility keyboard-event posting permission to the application
responsible for this Codex workspace's Python process (usually Codex; use the
host terminal if that process is launched from Terminal). This is the specific
OS permission checked by the route runner. Do not enable unrelated access.
There is no supported in-session way to grant it here.

After that permission is available, clear context and run:

`$gsd-execute-phase 09 --ws cpu-bus-diagnostic-sdk-alpha`

The executor must first load `local/qualification/phase09/execution.env` in
each shell command and refresh current-identity Plan 09-01 route/audio evidence
in its fresh retry outputs before starting Plan 09-03. The exact refresh
sequence is:

1. Run `qualify_local_lb2.py --mode route` with
   `PHASE09_TASK01_MANIFEST` and `PHASE09_TASK01_OUTPUT_DIR`.
2. Run `bind_lb2_audio_route.py --mode prepare`.
3. Run `qualify_local_lb2.py --mode audio` with
   `PHASE09_INPUT_MANIFEST` and `PHASE09_OUTPUT_DIR`.
4. Run `bind_lb2_audio_route.py --mode finalize`.

Each command must source the ignored settings file first. Preserve any failed
receipt and use a new ignored output directory for a retry. The failed first
route output is not the retry target; the settings file points to fresh retry
outputs. Plan 09-04 remains dependent on Plan 09-03. Phase 08's safety stop is
unchanged.

## Handoff status

The current route/audio manifest files, settings file, failed receipt, Plan
09-02 summary and active workstream state are saved. No media paths, names,
hashes or receipt contents are recorded in tracked documents. Context can be
cleared after the OS permission change; the next actor is the user to make that
one permission change, then run the command above. No other setup input is
needed.
