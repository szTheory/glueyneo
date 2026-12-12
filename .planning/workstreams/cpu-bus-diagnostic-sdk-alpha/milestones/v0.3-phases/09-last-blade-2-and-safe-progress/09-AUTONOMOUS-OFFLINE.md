# Autonomous v0.3 continuation — offline safety preparation

Date: 2026-11-10. Status: offline repair verified and reviewed; autonomous run stopped at existing holds.

## Scope and routing

The user invoked `$gsd-autonomous --ws cpu-bus-diagnostic-sdk-alpha`.
Installed OpenGSD identifies v0.3, Phases 08–10. Current phase-plan indexes
identify 08-06 and 09-05 as incomplete even though the execute-phase initializer
counts the partial 08-06 summary as present. Summary existence cannot complete
08-06. Phase 10 requires both phases; backlog 999.1 is outside this milestone.

Phase 08 retains its explicit GUIHOLD and the owner's deferral of further
diagnostics following the current-source guest-run fault. This run cannot
dispatch its Terminal campaign or reopen those diagnostics. Phase 09 remains
independent under the existing roadmap exception, but its one authorized visible
activation was used by retry24. No additional visible diagnostic is authorized
by the autonomous command. Neither phase's missing acceptance can be replaced
by synthetic checks or older evidence.

The saved Phase 08 receipt, Terminal log and audio trace, Phase 09 retry24
manifest/report, and ignored execution settings were checked for existence.
The Phase 08 receipt remains incomplete; retry24 remains blocked/unknown.
No receipt was rewritten or reclassified.

Independent read-only Phase 08 triage found no evidenced offline repair still
needed. The missing private fault PC/opcode/stage diagnostics were implemented
after the last failed run (CMake observation target and libretro fault logger,
with a Phase 09 parser/redaction regression). A fresh permitted run is needed
to exercise them; the unresolved generic guest fault is not thereby repaired
or accepted. No Phase 08 test or diagnostic was started during this triage.

## Bounded repair decision

The existing `_activate_owned_pid_with_appkit` already targets an application
by PID, so replacing the host-control stack is unnecessary. Its activation
request lacks the complete required NSWorkspace readback and surrounding
frontend-process checks. Add an opt-in guarded helper to that existing code,
with offline failure-path regressions and independent review. Keep it out of
the foreground-free LB2 input/state path; it prepares a future explicitly
authorized diagnostic only.

The safety consequence is concrete: dispatch success must not be mistaken for
verified ownership, and another RetroArch process appearing during activation
must stop the operation. The helper must not activate by app name/path, start
an app, post input, close unrelated processes, or silently accept unavailable
readback. The existing GUIHOLD, frozen inputs, deadlines and acceptance
predicates remain in force.

Apple primary API references checked on 2026-11-10:

- [PID initializer](https://developer.apple.com/documentation/appkit/nsrunningapplication/init%28processidentifier%3A%29): resolves a running application for the requested PID, or returns nil.
- [Activation](https://developer.apple.com/documentation/appkit/nsrunningapplication/activate%28options%3A%29): requests activation and can fail for a terminated or nonactivatable app.
- [Frontmost application](https://developer.apple.com/documentation/appkit/nsworkspace/frontmostapplication): identifies the app receiving keyboard events; it is optional.

These API contracts support the method, not a claim that activation works in
this host session. The native source may be typechecked without executing it.

## Verification and review

The executor added `activate_owned_frontend_pid(process)` and bounded native
frontmost-PID readback. It requires the same live sole frontend before/after
activation. The second snapshot is taken even when activation returns false
or raises: a failed UI action can still have side effects. This new helper is
opt-in and has no production call sites; LB2's process-local input remains
foreground-free. The existing focus path retains its fallback structure, with
stricter confirmation inside the native fallback.

After the final source edit:

- Eleven focused mocked activation regressions pass, including changed process
  sets after failed dispatch and unavailable readback.
- `python3 tests/libretro/test_retroarch_smoke.py -q` passes: 295 tests, one
  existing skip, measured 11.741 seconds after the review correction. The earlier run before the failure-path
  refinement passed 294 tests in 13.0 seconds; it is not the final-source result.
- `swiftc -typecheck` accepts the exact generated Swift command source without
  executing it. It emits a deprecation warning for the retained
  `activateIgnoringOtherApps` option; live activation remains unverified.
- `git diff --check` passes.

Independent review found one test mistake: `Mock(side_effect=False)` raised
instead of returning false. The test now uses `return_value=False` and reserves
`side_effect` for the exception case. The reviewer confirmed resolution; no
runtime safety finding remained. The complete smoke module was rerun after
that correction with the result above. Parent focused verification also ran
`PYTHONPATH=tests/libretro python3 -m unittest test_retroarch_smoke.OwnedPIDActivationTests -q`.
No core build, actual emulator/frontend launch, keyboard-authority check, CUA action or
qualification campaign has run in this continuation. No hosted CI, release,
publication or dependency change is needed for this offline preparation.

## Remaining acceptance and next action

08-06 Task 02 and 09-05 Tasks 01–03 remain incomplete. FRONT-04 remains Pending;
the six Phase 08 requirements also remain Pending. No phase verification or
milestone closeout can pass from this repair.

After offline preparation is checked, recommend a separate authorization for
one bounded, PID-verified Phase 09 activation diagnostic under the existing
per-process cap. That does not lift Phase 08 GUIHOLD. Keep the original retry24
failure and allocate fresh source-bound manifests/outputs only when the next
run is authorized; do not relabel old manifests after changing their bound
helper source.

The autonomous run stops here without skipping or completing a phase. Phase 08
has no further evidenced offline repair, Phase 09's next visible diagnostic
needs separate authorization, and Phase 10 has real unmet prerequisites. No
additional confirmation is needed to keep either hold in place. The user acts
next only if authorizing that narrow diagnostic; the agent is waiting.

This change's two source/test files and this new report are isolated for commit.
Existing in-progress source/planning edits are preserved, including the updated
STATE/checkpoint handoff in the working tree; they are not swept into this
repair's commit. Context can be cleared with this checkout preserved.

Preserve this checkout, unrelated working-tree edits, `local/qualification/`
and referenced `build/` evidence. The resume command after the required narrow
authorization is `$gsd-execute-phase 09 --wave 5 --ws cpu-bus-diagnostic-sdk-alpha`.
