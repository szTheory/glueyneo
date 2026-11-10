# Phase 09 PID-verified activation diagnostic

Date: 2026-11-10. Diagnostic complete; Task 09-05-01, FRONT-04 and Phase 09
remain incomplete. Phase 08 GUIHOLD is unchanged.

## Authorization and scope

The user explicitly authorized the recommended one bounded, PID-verified
Phase 09 activation diagnostic. It used the existing input-compatibility
orchestration with an opt-in wrapper at the exporter observation wait. One
activation was permitted, targeting only the live sole exporter PID through
the reviewed AppKit helper. No CUA app/name/path binding, keyboard posting,
permission change, input/schedule substitution or additional activation ran.

The ignored private evidence root is
`local/qualification/phase09/pid-diagnostic-20261110-60bb57eb/`.
It contains fresh `route.json` and `audio.json` clones, `runner.py`, a
no-replace invocation marker, `diagnostic.log`, `activation-diagnostic.json`
and the `compat/` attempt. Existing settings and retry24 inputs/outputs were
not rewritten. Clones changed only current tool/helper fingerprints and fresh
output/shared-screenshot locations; pinned frontend/core/media/BIOS and
selector/reference records were retained.

Strict manifest checks and the isolated-build guard passed before launch.
There were zero running RetroArch processes. The wrapper's success, false
activation and extra-process paths were checked with fake processes; an
independent read-only review found no issue in the wrapper. Caller control
flow was checked: raising from the exporter hook exits the orchestration's
try block and runs owned cleanup without reaching importer startup.

## Actual result

The actual invocation took 39.220 seconds, retaining the existing 120-second
frontend limits and fixed schedule. Exactly one activation was attempted and
confirmed by native frontmost-PID readback. The immediate before/after frontend
sets each contained the same sole owned PID; the child remained alive. The
post-invocation process set was empty, independently rechecked afterward.

The ordinary-core control reached its 120-frame checkpoint and unloaded
cleanly. All 1,214 scheduled exporter input samples matched. The exact neutral
capture state was saved; replay halted before the next scheduled input; the
exporter was reaped cleanly. This establishes the activated diagnostic's
prefix and process ownership, not foreground-free behavior.

The original attempt remains `fail`. Before importer startup, the independent
native supervisor rejected `sdk.state.local.exporter-source-configuration-evidence`.
The native exporter itself passed and emitted outputs. Its content fingerprint,
Debug configuration and unsanitized mode matched; only its compiled Git revision
stamp differed from current HEAD. This was a stale isolated witness binary,
not an observed mismatch between frontend and independent machine state.
The receipt was strictly validated as a retained failure before refreshing
the binary. Its original binary is preserved as `native-witness-before-refresh`;
its qualifier source is preserved as `qualifier-before-native-identity-preflight.py`.
No failed receipt was relabeled.

## Bounded native follow-up

The existing build-safety preflight passed before configure/build. Only the
isolated `sdk_state_process` target was refreshed, with two build workers;
the pinned frontend cores were untouched. Configure took about 0.8 seconds,
and the target build about 0.14 seconds. A tiny public diagnostic export then
verified current revision/content/Debug/unsanitized metadata before any private
native replay.

Using the preserved normalized bundle and exact saved schedule, a new independent
reset-prefix check under `offline-native-refresh/prefix-check/` passed in
13.880 seconds. Its native exporter/importer continuation passed all four future
frames, and its captured GNST exactly matched the actual frontend export by
the existing state digest comparison. The derived result is saved separately
in `offline-native-refresh/result.json`; it does not rewrite the original
failed compatibility attempt. The binary used by this proof is preserved as
`native-witness-prefix-proof` before any later metadata refresh.

No additional RetroArch process or activation ran during the follow-up. No
core behavior, state format, dependency, acceptance predicate or limit changed.
Preparation was not fully timed; the measured emulator work is reported above.

## Remaining work and handoff

The actual frontend importer never started. Fresh-process state load, suffix
playback/output comparisons and both SRAM policies remain unproven. The
foreground-free truth also remains unproven because this diagnostic explicitly
activated its exporter. Tasks 02/03 and phase verification cannot start from
these partial results. Phase 10 still depends on both incomplete phases.

The single authorized activation has been used. Do not repeat this wrapper or
the old CUA binding. Further execution stays within the existing process-local
contract; any further visible activation or change to the foreground-free
acceptance claim needs a separate concrete decision. Do not repeat unchanged
failed foreground-free runs without investigating their cause.

Next execution command:
`$gsd-execute-phase 09 --wave 5 --ws cpu-bus-diagnostic-sdk-alpha`.
It returns to unfinished Task 01, with witness metadata freshness checked before
another frontend campaign. Preserve this checkout's existing modifications and
ignored private evidence. Context can be cleared; no action is needed to preserve
the Phase 08 hold or prevent another activation.
