# Phase 09 Plan 09-03 Checkpoint — offline implementation saved

**Phase 09 and Plan 09-03 remain incomplete.** Plans 09-01 and 09-02 are
complete. Offline Plan 09-03 work is committed and reviewed; actual LB2
RetroArch continuation and SRAM-policy acceptance remains open. `FRONT-04` is
still pending.

## Current limit

The current route/audio manifests pass the strict local input validator, and
the installed RetroArch identity matches the project pin. A bounded route
attempt is preserved as `blocked_or_unknown` before frontend launch because
macOS keyboard-event posting is unavailable (`CGPreflightPostEventAccess`
returns false). The CUA native UI bridge is offline in this session. No
RetroArch process was launched.

The user does not want to restart the computer or terminal just to continue
development. That is not required for code, generated-data tests, public
verification, builds, or review. Plan 09-03 allows those steps while keeping
actual RetroArch route, continuation and SRAM-policy runs gated on
keyboard/display access. Synthetic evidence must not be used to claim actual
frontend acceptance.

## Offline work completed

The continuation path checks a terminated exporter, a distinct importer,
exact input/config identity, restored GNST, and a fixed suffix against an
independent reset-prefix replay. It also captures guest state after the suffix
and compares it with a second reset-prefix replay. Receipt validation requires
all four suffix channels and current private identities. Public continuation
and SRAM-policy controls reject missing evidence, corrupt payloads, stale
identities, permissive/symlinked reports, reused ownership, and duplicate
policy configurations. The public documentation leaves both unmeasured LB2
frontend results `unknown`.

The owned-debug build was current. The full Python frontend suite passed
160 tests, the five planned public CTests passed, syntax and diff checks passed,
and follow-up review found no new high or medium finding. These checks use
generated public data only and do not establish a live frontend pass. The
current test and implementation commits are `fd934664` and `50332b95`, after
the earlier 09-03 RED/evidence-contract commits.

## Remaining work

The production SRAM-policy runner still uses its legacy same-process path and
does not invoke the new policy validator. The fresh-state receipt correctly
fails closed on that result. Finish the two distinct fresh-process policy
routes (historical SRAM and preserve-current SRAM), their independent policy
witnesses, and competing/stale invocation controls before treating either
policy as implemented. Do not run a mode that can launch RetroArch until the
policy code and live-access precondition are ready.

Before actual Plan 09-03 acceptance can run, refresh the current-identity
Plan-01 parent route/audio evidence in new ignored output directories, in this
order: route, audio-binding prepare, audio pair, audio-binding finalize. The
settings file names the fresh retry outputs. Then run the actual continuation
and policies modes using the current ignored manifest/output settings.
Preserve failed receipts and allocate new outputs for each retry. The keyboard
event preflight and display/input access must pass first. Phase 09-04 still
depends on Plan 09-03; the Phase 08 safety stop is unchanged.

## Saved setup

Current manifests and runner settings, the first failed route receipt, Plan
09-02 summary, offline commits, and active state are saved. Private media
paths, names, hashes, captures and receipt details are not in tracked
documents. Context can be cleared. The next actor is the phase executor,
continuing unfinished Plan 09-03 policy implementation with
`$gsd-execute-phase 09 --ws cpu-bus-diagnostic-sdk-alpha`; no user action or
computer/terminal restart is needed for that offline work.
