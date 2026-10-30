---
status: complete
phase: 06-retroarch-continuation-and-save-policies
updated: 2026-10-30
required_human_checks: 0
---

# Phase 06 affected automated UAT reconciliation — 2026-10-30

Completed named step: `$gsd-verify-work 06 --ws cpu-bus-diagnostic-sdk-alpha`.
All **12/12 automated acceptance checks** remain satisfied, with zero issues,
pending, blocked, skipped or required human checks. All five plans / eleven
tasks are complete; last executed plan is **06-05**. The current goal owner
passes 27/27. Phase 06 is complete.

This supplement owns the current reconciliation of [06-UAT.md](06-UAT.md).
The dated UAT and fingerprinted goal report remain unchanged; their original
measurements, failures and narrower claims remain preserved. Saved current
evidence comes from [06-RESUMPTION-EVIDENCE.json](06-RESUMPTION-EVIDENCE.json)
and [06-EXECUTION-RESUMPTION.md](06-EXECUTION-RESUMPTION.md). No emulator,
GUI/private-scene, full-regression or sanitizer campaign was repeated here.
The old UAT's next-step paragraph is historical; current routing is below.

## Claim-to-command disposition

| UAT rows | Automated route | Reconciled evidence |
|---|---|---|
| 1–5 | `python3 tools/verify_sdk.py --suite frontend` | Nine required CTests cover fixed GNST capacity, checked buffers, retained SRAM, nested rejection, reached C/YM allocation failures, fault recovery, quiescent policy copies and isolation. The saved run passes 9/9 with 202 aggregate registration/export assertions. |
| 6–7 | Same suite's observer/smoke/replay checks; retained `retroarch_smoke.py --continuation-route public-state` | Current test sources match the saved suite; original actual RASTATE MEM continuation and independent witness remain historical at their pinned identities. Parser, raw-output/input/cycle and omitted-load controls remain covered. |
| 8–9 | Retained actual `sram-policies` and `periodic-save` routes; current smoke controls and docs | Historical A versus preserve-current hybrid B, Undo Load, normal-exit B writeback and distinct fresh-reader guest consumption remain accepted. Periodic-save-before-exit remains a separate route. No fresh actual frontend launch is claimed. |
| 10 | Retained actual `private-state` and native witness reconciliation in `06-VALIDATION.md`; current reporting/provenance controls | Selected local scene evidence remains private and historical. Provenance/privacy repairs change reporting/validation, not the frontend controller or native runtime. No physical output or game-recognition claim follows. |
| 11 | Existing frontend suite, exact registration, omission controls and export checks | Saved run includes 20 registration tests and 18 export tests. Public coverage already recurs through the existing CI entrypoint; no new lane or test framework is needed. |
| 12 | `test_frontend_registration.py --mode docs` / `--mode provenance`; `verify_sdk.py --suite provenance` and `--suite save` | Settled docs: 88 assertions /16 mutations; frontend provenance: 70 assertions /37 mutations across 21 sources; full provenance: 4/4 /124 assertions. Save: 7/7 /2,265 assertions, 20 observation methods /1,350 assertions and 881 docs checks. |

## Source and evidence integrity

Reconciliation began at `5fb05851de787a73594b0750a156fd3b08b182ec`.
Frontend suite execution source is `be1bf0f65336412cb2c8841017941665be1d16b5`;
settled metadata/save/provenance source is
`a172dbcfcf99133588031c20276a27b16f3fceb4`.

All **15 recorded log/delta hashes** in the resumption receipt match disk,
including the preserved failed/interrupted runs. Both settled save and full
provenance receipts match all **119/119** relevant current source hashes.
The frontend receipt matches **118/119**: only `docs/native-save.md` changed.
An independent comparison of the complete frontend source path set against
its execution revision confirms that same sole change. Current docs and save
remeasurement directly cover it; no test/runtime change is hidden by reuse.

Current identities match the resumption receipt:

- Frontend: `ca4ed538dc5493fcc5f7b927b7bb58a9295fb1a2df071c67013adbb5e940595b`.
- Save: `ff91ad57ef9c948d3a67c3dcabc63d59d7582bc941f0cbed75fbc4a65bc5bbbd`.

The original broad regression remains **116/119**; its first affected rerun
still had stale witnesses. After source/configuration reconciliation the
three affected tests pass **3/3**, not a new full 119/119 result. The interrupted
run and original privacy/schema failures also remain preserved. The goal,
review closure and validation retain those distinctions.

## Installed gates and documentation repair

OpenGSD `@opengsd/gsd-core` 1.19.0 classifies all five summaries as coverage
mode: **12/12 auto-covered**, no present entries or errors. Bounded Git windows
match 4, 2, 3, 5 and 6 commits and each end is an ancestor of HEAD. The first
summary retains its legacy nested count rather than rewriting covered history.

The initial unscoped API pre-hook skipped the workstream layout. The corrected
workstream-scoped check found three existing matrix capability cells longer
than its 80-character schema limit. Split those three groups into seven rows;
an exact callback/decision/reason comparison proves every disposition is
unchanged. The same gate now passes: 17 rows, 12 INTEGRATE and 5 OPT-OUT.
Failure and passing JSON remain in the ignored reconciliation directory.
This was an automated documentation repair, not a failed runtime claim or
waiver. The existing pre-hook supplies the recurring guard.

`uat.complete-session` returns `changed:false, status:complete`; the canonical
UAT remains untouched. `phase uat-passed 06 --require-verification` passes all
12 rows with no blockers. Post-hooks have no active work: validation/security
artifacts already exist, Nyquist is compliant and all 18 threats are closed.
The current-phase artifact scan has no open UAT, verification gap or context
question. No current-phase handoff or prior-phase learning promotion remains.

The phase-complete helper confirms 5/5 plans, but its historical checked-box
projection reports all phases complete. Current independent owners pass only
Phases 04/05/06; Phase 07 remains stale after five shared covered-file edits.
STATE preserves **3/4 current gates**, distinct from four historical admissions.
Its one SUMMARY path-heuristic warning treats the existing export-test command
as a path; no covered summary was rewritten to suppress that warning.

## Automation and CI/CD cost disposition

The user's direction is reaffirmed in the existing
[methodology](../../../../METHODOLOGY.md#shift-left-verification-and-minimal-human-handoff)
and PROJECT-D-45: default to unit/seam/integration/e2e/smoke evidence, target
zero required human UAT, and resume settled coverage without another policy
interview or ceremonial confirmation. Reopen only affected claims after
implementation/assertion/input/frontend/configuration/environment/criteria
changes, or a concrete regression. Administrative planning edits do not reopen
UAT or justify another frontend campaign. Optional play remains feedback.

Apply the standing CI/CD efficiency review whenever observing an active or
completed run, including shipping and release recovery. The current-branch
`gh run list` query returns no runs; no hosted run was triggered. Hosted queue,
job/step timings and runner-minutes are unavailable. Saved local frontend
elapsed time is 75.58 seconds, provenance 6.82 seconds and save 207.61 seconds;
these are diagnostic timings, not a measured speedup. Reusing adequate affected
evidence avoids duplicate campaigns. No new CI lane, cache, dependency or
service is justified; retain cold builds, distinct consumer checks, failure
evidence, fail-closed membership and publication/trust boundaries.

Scope remains pinned RetroArch 1.22.2 on the measured macOS arm64 host.
Preserve-current SRAM is a hybrid, not exact historical continuation. Raw SRAM
provides no native ACK or crash-atomic guarantee; simultaneous threaded
autosave/restore, physical power loss, other hosts, hardware fidelity, broad
compatibility and performance remain unqualified. No private input/path/hash
is published here. Immutable public v0.2.3 remains unchanged.

## Next workflow boundary and saved handoff

Next: `$gsd-execute-phase 07 --ws cpu-bus-diagnostic-sdk-alpha`.
It resumes Phase 07's stale goal/review gates after five covered shared-source
changes. All nine plans already have summaries, last 07-09; do not replay the
release, reopen resolved UAT gaps or infer milestone completion. No next named
step, milestone closeout, shipping or publication started in this invocation.

Context can be cleared in this checkout. STATE, PROJECT, ROADMAP and
REQUIREMENTS agree with this next command; read-only initialization resolves
the intended Phase 07 and its stale route. Keep ignored
`build/phase06-resumption-2026-10-30/` and
`build/phase06-uat-reconciliation-2026-10-30/`, plus retained original frontend
evidence named by validation. A fresh clone or deleted build tree loses local
evidence. Existing user config/preparation changes, deleted HANDOFF and
untracked audit/archive files remain separate from this step's commit.
