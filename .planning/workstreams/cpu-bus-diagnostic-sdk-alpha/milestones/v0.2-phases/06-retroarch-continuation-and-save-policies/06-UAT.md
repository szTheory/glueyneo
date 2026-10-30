---
status: complete
phase: 06-retroarch-continuation-and-save-policies
source: [06-01-SUMMARY.md, 06-02-SUMMARY.md, 06-03-SUMMARY.md, 06-04-SUMMARY.md, 06-05-SUMMARY.md]
started: 2026-10-28T12:56:23.626180Z
updated: 2026-10-28T12:56:28.156Z
evidence_revision: f5d29693dd29332a157ce29a609a01f55e91452c
goal_evidence_revision: 318e314a87d11fc755229ed76b14db5ebf075c78
required_human_checks: 0
---

## Current Test

[testing complete]

## Tests

### 1. 06-01 — Loaded MVS state callbacks use the exact native GNST capacity, preserve boundaries, and reproduce continuation without callback side effects.
expected: Loaded MVS state callbacks use the exact native GNST capacity, preserve boundaries, and reproduce continuation without callback side effects.
result: pass
source: automated
coverage_id: 06-01/D1
source_summary: 06-01-SUMMARY.md
requirement: FRONT-01
command: `python3 tools/verify_sdk.py --suite frontend`
evidence: Fresh callback/state/SRAM contracts pass in the nine-test suite. Later actual frontend routes and current-witness reconciliation close the initial seam-only residual; see 06-VERIFICATION.md and 06-VALIDATION.md.

### 2. 06-01 — Loaded MVS SAVE_RAM exposes its retained allocation through successful, rejected, external-copy, repeated-copy, and unload paths.
expected: Loaded MVS SAVE_RAM exposes its retained allocation through successful, rejected, external-copy, repeated-copy, and unload paths.
result: pass
source: automated
coverage_id: 06-01/D2
source_summary: 06-01-SUMMARY.md
requirement: FRONT-02
command: `python3 tools/verify_sdk.py --suite frontend`
evidence: Fresh callback/state/SRAM contracts pass in the nine-test suite. Later actual frontend routes and current-witness reconciliation close the initial seam-only residual; see 06-VERIFICATION.md and 06-VALIDATION.md.

### 3. 06-02 — Nested-invalid restore is rejected by the native validator without changing state, SRAM, future raw pixels, exact PCM or cycles.
expected: Nested-invalid restore is rejected by the native validator without changing state, SRAM, future raw pixels, exact PCM or cycles.
result: pass
source: automated
coverage_id: 06-02/D1
source_summary: 06-02-SUMMARY.md
command: `python3 tools/verify_sdk.py --suite frontend`
evidence: Fresh rejection and retention CTests pass, including reached C 2/2 and YM 38/38 failpoints, pointer lifetime, recovery and isolation; quiescent policy copies do not imply threaded safety.

### 4. 06-02 — Every measured C and YM restore staging allocation failpoint is reached and rejected; fault capture eligibility and reset/restore recovery preserve cached capacity and the SRAM allocation.
expected: Every measured C and YM restore staging allocation failpoint is reached and rejected; fault capture eligibility and reset/restore recovery preserve cached capacity and the SRAM allocation.
result: pass
source: automated
coverage_id: 06-02/D2
source_summary: 06-02-SUMMARY.md
command: `python3 tools/verify_sdk.py --suite frontend`
evidence: Fresh rejection and retention CTests pass, including reached C 2/2 and YM 38/38 failpoints, pointer lifetime, recovery and isolation; quiescent policy copies do not imply threaded safety.

### 5. 06-02 — Accepted/rejected restores, both quiescent A/B SRAM policy-copy settings, unload/reload/deinit and independent instances/processes retain their tested boundaries.
expected: Accepted/rejected restores, both quiescent A/B SRAM policy-copy settings, unload/reload/deinit and independent instances/processes retain their tested boundaries.
result: pass
source: automated
coverage_id: 06-02/D3
source_summary: 06-02-SUMMARY.md
command: `python3 tools/verify_sdk.py --suite frontend`
evidence: Fresh rejection and retention CTests pass, including reached C 2/2 and YM 38/38 failpoints, pointer lifetime, recovery and isolation; quiescent policy copies do not imply threaded safety.

### 6. 06-03 — A real pinned RetroArch save/load payload drives the same four-frame guest continuation in a fresh native witness.
expected: A real pinned RetroArch save/load payload drives the same four-frame guest continuation in a fresh native witness.
result: pass
source: automated
coverage_id: 06-03/D1
source_summary: 06-03-SUMMARY.md
command: `python3 tools/verify_sdk.py --suite frontend`
evidence: Fresh observer and qualification smoke controls pass. The retained actual public-state route restores RASTATE MEM into a fresh native witness and matches four post-load inputs, output and cycles; unchanged source coverage is fresh under verification.status.

### 7. 06-03 — Malformed containers, changed MEM, raw output, input/cycle alignment, restore boundaries, and swallowed loads fail causal assertions.
expected: Malformed containers, changed MEM, raw output, input/cycle alignment, restore boundaries, and swallowed loads fail causal assertions.
result: pass
source: automated
coverage_id: 06-03/D2
source_summary: 06-03-SUMMARY.md
command: `python3 tools/verify_sdk.py --suite frontend`
evidence: Fresh observer and qualification smoke controls pass. The retained actual public-state route restores RASTATE MEM into a fresh native witness and matches four post-load inputs, output and cycles; unchanged source coverage is fresh under verification.status.

### 8. 06-04 — Both actual SRAM policies load and undo distinguishable A/B states, write the final B save on normal exit, and prove B is consumed before guest writes in a fresh frontend.
expected: Both actual SRAM policies load and undo distinguishable A/B states, write the final B save on normal exit, and prove B is consumed before guest writes in a fresh frontend.
result: pass
source: automated
coverage_id: 06-04/D1
source_summary: 06-04-SUMMARY.md
requirement: FRONT-03
command: `retroarch_smoke.py --continuation-route sram-policies; retroarch_smoke.py --continuation-route periodic-save`
evidence: Retained actual routes and current-witness reconciliation in 06-VALIDATION.md cover historical A versus hybrid B, Undo Load, normal-exit writeback, live-writer periodic transition and distinct fresh-reader guest consumption. Fresh qualification smoke controls pass; no unchanged GUI campaign was repeated.

### 9. 06-04 — The separate interval-one periodic-save route changes A to B before exit while its owned frontend is alive, then proves a fresh frontend consumes B before writes.
expected: The separate interval-one periodic-save route changes A to B before exit while its owned frontend is alive, then proves a fresh frontend consumes B before writes.
result: pass
source: automated
coverage_id: 06-04/D2
source_summary: 06-04-SUMMARY.md
requirement: FRONT-02
command: `retroarch_smoke.py --continuation-route sram-policies; retroarch_smoke.py --continuation-route periodic-save`
evidence: Retained actual routes and current-witness reconciliation in 06-VALIDATION.md cover historical A versus hybrid B, Undo Load, normal-exit writeback, live-writer periodic transition and distinct fresh-reader guest consumption. Fresh qualification smoke controls pass; no unchanged GUI campaign was repeated.

### 10. 06-05 — The selected private MVS scene resumes through the pinned frontend state path and matches the independent native witness.
expected: The selected private MVS scene resumes through the pinned frontend state path and matches the independent native witness.
result: pass
source: automated
coverage_id: 06-05/D1
source_summary: 06-05-SUMMARY.md
command: `python3 tools/verify_sdk.py --suite frontend; python3 tests/libretro/test_frontend_registration.py --build-dir build/owned-debug --mode docs; same checker --mode provenance`
evidence: Fresh recurring suite 9/9, registration 16 tests / 148 assertions, exports 14 tests; docs 88 assertions / 16 mutations and provenance 58 assertions / 26 mutations. Retained private state/input replays match the current witness in 06-VALIDATION.md; private data remains local.

### 11. 06-05 — The public frontend regression suite runs fail-closed through the existing verification and CI paths.
expected: The public frontend regression suite runs fail-closed through the existing verification and CI paths.
result: pass
source: automated
coverage_id: 06-05/D2
source_summary: 06-05-SUMMARY.md
command: `python3 tools/verify_sdk.py --suite frontend; python3 tests/libretro/test_frontend_registration.py --build-dir build/owned-debug --mode docs; same checker --mode provenance`
evidence: Fresh recurring suite 9/9, registration 16 tests / 148 assertions, exports 14 tests; docs 88 assertions / 16 mutations and provenance 58 assertions / 26 mutations. Retained private state/input replays match the current witness in 06-VALIDATION.md; private data remains local.

### 12. 06-05 — The owning frontend/save contracts and Phase 06 source provenance match measured behavior.
expected: The owning frontend/save contracts and Phase 06 source provenance match measured behavior.
result: pass
source: automated
coverage_id: 06-05/D3
source_summary: 06-05-SUMMARY.md
command: `python3 tools/verify_sdk.py --suite frontend; python3 tests/libretro/test_frontend_registration.py --build-dir build/owned-debug --mode docs; same checker --mode provenance`
evidence: Fresh recurring suite 9/9, registration 16 tests / 148 assertions, exports 14 tests; docs 88 assertions / 16 mutations and provenance 58 assertions / 26 mutations. Retained private state/input replays match the current witness in 06-VALIDATION.md; private data remains local.

## Summary

total: 12
passed: 12
issues: 0
pending: 0
skipped: 0
blocked: 0

## Gaps

None.

## Automation Disposition

PROJECT-D-45 and METHODOLOGY.md authorize closing fully machine-covered UAT
without a ceremonial summary confirmation. The installed OpenGSD 1.19.0
classifier returned coverage mode, all_auto_covered=true, no present entries
and no errors for all five summaries: 2 + 3 + 2 + 2 + 3 = 12 deliverables.
No subjective or physical-output acceptance criterion remains. No human
observation was requested or inferred.

The canonical 06-VERIFICATION.md passes 27/27 truths, FRONT-01/02/03 and
16/16 decisions; behavior_unverified=0. Its covered digest is
`v3:sha256:442188ad2f14d450335302e3dc68350b5326752f1d5a16b68afc62623aa5cce5`.
The installed verification.status freshly returns passed. Since its source
revision, only project/state/roadmap/requirements/report bookkeeping changed;
covered runtime, tests, plans and summaries remain unchanged. This UAT adds
no runtime change. Source-bound actual frontend receipts and current-witness
reconciliation remain in 06-VALIDATION.md; unchanged actual public/private
campaigns were reused, not rerun or described as fresh observations.

### Fresh Verification — 2026-10-28

| Command | Result | Local ignored evidence |
|---|---|---|
| `python3 tools/verify_sdk.py --suite frontend` | PASS: 9/9 required CTests, 16 registration tests / 148 assertions, 14 public-export tests; 52.522 s total, 38.887 s CTest | `build/phase06-uat-frontend.log` |
| `python3 tests/libretro/test_frontend_registration.py --build-dir build/owned-debug --mode docs` | PASS: 5 documents, 88 assertions, 16 mutation controls | `build/phase06-uat-docs.log` |
| Same checker with `--mode provenance` | PASS: 20 source files, 58 assertions, 26 mutation controls | Current invocation output |
| `gsd_run query verification.status <phase-dir>` | passed; no next-command blocker | Current invocation output |

Fresh frontend source identity:
`d56d957ba8f38c3b0c78669270fa85e053cdf8269d8ba8cc5217a42a1d912833`.
Host scope remains macOS arm64 / AppleClang 21 Debug and pinned RetroArch
1.22.2 (`69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576`). The focused suite
checks public callback/observer and causal controls; it does not relaunch the
actual frontend. The actual routes retain their separately recorded binary,
input and configuration identities.

### Claim-to-Command Closure

| Acceptance claim | Automated route | UAT rows |
|---|---|---|
| FRONT-01 / roadmap criterion 1: actual bounded state continuation, fixed size and checked buffers | Callback/safety/observer CTests; retained `public-state` and `private-state` with fresh native witness reconciliation | 1, 3–7, 10 |
| FRONT-02 / criterion 2: stable retained allocation, external writes and fresh frontend consumption | SRAM/retention CTests; retained `sram-policies` and `periodic-save` fresh-reader routes | 2–5, 8–9 |
| FRONT-03 / criterion 3: historical versus preserve-current, undo and separate disk guarantees | Actual A/B policy/undo and periodic routes; operation-matrix and documentation mutations | 5, 8–9, 12 |
| Criterion 4: payload/container/output/platform distinctions and separate public/private evidence | Parser/replay/observer controls; docs/provenance and private-output sanitization | 6–7, 10–12 |
| Recurring acceptance cannot silently omit tests or change dependency/API boundaries | Exact nonempty nine-test registration, omission mutations and export checks | 11–12 |

### Workflow and Evidence Checks

The verify:pre API-coverage gate returned block=false (its flat-layout detector
reported no .planning/phases directory); this is not API coverage evidence.
No pre-hook produced additional checkpoints. Verify:post has no active hooks;
existing VALIDATION.md and SECURITY.md artifacts suppress duplicate dispatch.
Security records 18/18 closed threats and threats_open=0; validation is Nyquist
compliant. The current-phase artifact scan has no open UAT/verification/context
item. The Phase 05 deferred release-wide inventory remains Phase 07 work.
No applicable prior-phase LEARNINGS files exist for graduation.

Bounded summary commit reconciliation matches 06-02 (2), 06-03 (3), 06-04 (5)
and 06-05 (6), with each recorded end an ancestor of HEAD. Legacy warning:
06-01 lacks top-level commits metadata; its nested actuals.commits=4, explicit
four task commits and measured before/after window agree (4), and its end is an
ancestor. Preserve this metadata omission rather than rewriting the covered
summary or inventing a mismatch.

### Preserved Failures and Limits

The historical aggregate remains **107/112**, with the exact five repaired
metadata/freshness tests separately passing **5/5**. No fresh 112/112 aggregate
or sanitizer rerun is claimed. Original failed reviews and route attempts remain
preserved; this UAT does not overwrite them.

Historical SRAM restores A; preserve-current retains B as a hybrid machine/SRAM
state, not exact historical continuation. Conventional raw SRAM supplies no
native ACK, malformed-file or crash-atomic guarantee. Periodic save remains
separate from restore/undo; simultaneous threaded autosave/restore is unqualified.
The bounded save guest is black/silent; the supplementary sound fixture checks
nonzero raw observer transparency. Emitted callbacks do not qualify display or
audio devices. Private production-control classification remains unknown.
Other platforms, broad game compatibility, hardware fidelity and performance
remain unqualified. Native Phase 04/05 acceptance retains its narrower identity.
No private media/state/capture identity or path is published here. Release-wide
rights reconciliation, AUD-02/03 and source/package delivery remain Phase 07;
no release occurred.

### Durable Closeout and Reopening Trigger

Required remaining human observations: **none**. Optional gameplay feedback is
welcome and is not a prerequisite for these machine-covered criteria. Reopen
only an affected claim when its covered implementation/assertion bytes,
input/frontend/configuration/environment, acceptance criteria or a concrete
regression changes. Administrative planning edits alone do not reopen UAT or
justify another actual frontend campaign. Reuse settled claims and rerun only
affected routes, sequentially when they rebuild shared outputs.

Completed named step: verify-work 06; final executed plan **06-05**, all five
plans complete. Phase 06 is complete. Pause before the next named step:
`$gsd-discuss-phase 07 --ws cpu-bus-diagnostic-sdk-alpha`. Phase 07 has no
CONTEXT or plans; discussion/planning/execution/shipping have not started.
