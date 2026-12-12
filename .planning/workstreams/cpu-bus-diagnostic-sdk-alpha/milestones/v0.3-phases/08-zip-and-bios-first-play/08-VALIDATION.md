---
phase: "08"
slug: "zip-and-bios-first-play"
status: validated
nyquist_compliant: true
wave_0_complete: true
created: "2026-10-30"
---

# Phase 08 — Validation Strategy

**Current coverage audit: COMPLIANT, refreshed 2026-11-11.** All fifteen
plans have automated behavior checks; no missing test or manual-only exception
remains. Current sampler regressions and adjacent helper contracts pass, and
the exact repaired-source private scene/audio/recovery/memory receipt passes
its strict validator at source `3eea675d`. This supersedes the older partial
coverage and GUIHOLD routing below; dated failures remain retained.

`nyquist_compliant` records automated coverage, following the installed
`validate-phase` contract. Earlier prose kept it false solely for DEL-07's
unexecuted live publication/download gate; that conflated coverage with
acceptance. DEL-07 has automated package/source/platform/digest/consumer and
publication-refusal coverage and remains **Pending shipping acceptance**.
Staging, mocks, this flag and summary existence cannot satisfy live publication.
All six Phase 08 requirement rows remain Pending through their distinct
phase-level and shipping owners. No requirement or phase is completed here.

### Current requirement coverage

| Requirement | Automated owner/evidence | Coverage | Acceptance boundary |
|---|---|---|---|
| LOAD-01 | Import/media/callback/ZIP-adapter and route controls; current strict raw ZIP proof | COVERED | Phase goal/UAT |
| LOAD-03 | Deterministic BIOS lookup/refusal and notification/retry controls; current visible recovery proof | COVERED | Phase goal/UAT |
| LOAD-04 | Malformed/replacement/retry/sentinel/lifecycle/RSS controls; current complete receipt | COVERED | Phase goal/UAT |
| PLAY-01 | Frozen action/control, RGB/PCM/release/composition and evidence-rejection owners; current actual proof | COVERED | Phase goal/UAT |
| DOC-04 | Current `tools/verify_playable.py --check-docs`, rights and documentation contract checks | COVERED | Phase goal/UAT |
| DEL-07 | Player package/source/platform/digest/relocated-consumer and publication-refusal owners | COVERED | Separate live publication and anonymous download; still Pending |

The complete current evidence refresh is in [08-06-SUMMARY.md](08-06-SUMMARY.md#final-repaired-source-evidence-refresh--2026-11-11).
The affected smoke suite passes 339 tests with one preexisting skip; LB2 helper
contracts pass 234 tests. The isolated witness CTest, exact source metadata and
docs/rights checks also pass. Prior full frontend results are reused only for
unchanged native selectors: the repair touches the sampler and its Python
regressions, with no C/CMake/native target change. No seven-minute lane is
repeated merely to regenerate an aggregate identity label. Current source/rights
fingerprints and focused affected checks bind that reuse. The ignored coverage
preaudit records the full requirement map and covered source delta.

## Test Infrastructure

| Property | Value |
|----------|-------|
| **Framework** | C17 CMake/CTest with pinned Unity; Python `unittest` and verification scripts; Node's built-in test runner for isolated prohibition targets |
| **Config** | `CMakePresets.json`; no framework installation required |
| **Quick run command** | `ctest --preset owned-debug -R '^(mvs_media_contract|libretro_callback|libretro_mvs_state_rejection|libretro_mvs_retention)$' --output-on-failure --no-tests=error` |
| **Full suite command** | No single phase-wide command. Use the exact per-task commands below; actual ZIP playback and qualifying publication are separately gated operations. |
| **Estimated runtime** | No single runtime; saved execution records range from focused checks to the 499.21-second serial sanitizer CTest run. Hosted CI cost is unmeasured. |

The initial audit covered 45 files at the revision above. The current complete
execution scope is 47 files, anchored at pre-execution base
`64e490ba2886c4ff1370bc868cef9f9394befb9e`; current exact paths and source
revision are in `build/phase08-review-scope.json` and
`build/phase08-review-files.txt`. The installed evaluation query returned only
16 files and is not the denominator.

## Sampling Rate

The original plans ran focused checks after each task and affected checks by
wave. This audit reuses those saved results and does not repeat unchanged
campaigns. Before any later GUI execution, the explicit hold must be resumed;
then finish the same-run visible-notification/retry/sentinel evidence producer,
refresh affected identities and run only the bounded actual ZIP route and its
dependent checks. The shipping verifier runs only at the separately
invoked shipping boundary. No watch-mode tests are used.

## Requirement Verification Map

| Requirement | Status | Automated evidence | Remaining claim |
|-------------|--------|--------------------|-----------------|
| LOAD-01 | **PARTIAL** | `mvs_import_contract`, `mvs_media_contract`, `libretro_zip_adapter_contract` (as a fixture for `libretro_callback`), plus synthetic ZIP route and negative controls; saved CTest results are green. | The selected private game ZIP has not produced an accepted actual RetroArch scene through the new ZIP route. Current actual attempt is incomplete and potentially interfered. |
| LOAD-03 | **PARTIAL** | `libretro_zip_adapter_contract` and `mvs_callback_contract` assert fixed system-then-content-parent lookup, valid-role handling, absent fallback, invalid-present stop, bounded VFS/local reads and no role merging. Docs/source checks passed. | Actual private ZIP/BIOS discovery and actual visible missing/incompatible-firmware notification are unverified while GUIHOLD is active. |
| LOAD-04 | **PARTIAL** | Parser mutation/failure tests; callback message fallback, malformed-then-valid GNFX/GNMV/synthetic-ZIP frame/audio tests; native SRAM/receipt continuation and frontend SRAM/state/input sentinel CTests all passed. | Actual RetroArch presentation of the error, actual ZIP retry and sentinels around that private route remain unknown. |
| PLAY-01 | **PARTIAL** | The public callback reaches a synthetic ZIP through the native frame/audio seam. Runner tests reject route substitution, missing inputs and malformed evidence; native baseline tests remain available. | No accepted private movement/action/release/composition/scroll/music/firing result exists for the ZIP route. The latest actual attempt stopped after foreground loss; GUIHOLD prohibits a retry. |
| DEL-07 | **PARTIAL** | Player archive and relocated core consumer tests pass. Exact member/source/version/platform/digest, staged asset, no-authority and missing/extra/wrong-asset controls pass. | No actual qualifying publication or anonymous published-download check was run. Staging and unit mocks do not satisfy publication. This automated work is deferred to separate shipping. |
| DOC-04 | **COVERED** | `python3 tools/verify_playable.py --check-docs` passed source-parity, links, metadata/install-path, BIOS, controls, progress and recovery checks; deliberate mismatch controls reject drift. The packaged guide is included in extracted consumers. | No human walkthrough is required by the project contract. |

## Per-Task Verification Map

All commands assume the repository root. `COVERED` means the saved command ran
green for that task's machine-checkable behavior; it does not promote a phase
requirement. `PARTIAL` marks the one task whose actual frontend outcome remains
unknown. The detailed results below come from the task summaries and their
saved logs; this audit did not rerun them.

| Task | Wave | Requirements | Threat refs | Test type and automated command | Saved evidence | Status |
|------|------|--------------|-------------|---------------------------------|----------------|--------|
| 08-01-01 | 1 | LOAD-01, LOAD-04 | T-08-02 | Integration: `ctest --preset owned-debug -R '^(mvs_import_contract|mvs_media_contract|mvs_synthetic_trace)$' --output-on-failure --no-tests=error`; tests-disabled production link also passed. | 08-01-SUMMARY.md | COVERED |
| 08-01-02 | 1 | LOAD-01, LOAD-04 | T-08-01 | Integration: `ctest --preset owned-debug -R '^(mvs_import_mutation|mvs_failure_diagnostics|mvs_import_contract)$' --output-on-failure --no-tests=error`; named malformed-container controls assert refusal class and valid adjacency/hint controls. | 08-01-SUMMARY.md | COVERED |
| 08-01-03 | 1 | DEL-07 bookkeeping boundary | T-08-23 | Unit: `python3 -m unittest discover -s tests/workflow -p test_phase08_completion.py` | 08-01-SUMMARY.md | COVERED |
| 08-02-01 | 2 | LOAD-01, LOAD-03, LOAD-04 | T-08-03 | Integration: `ctest --preset owned-debug -R '^(mvs_import_contract|mvs_media_contract|mvs_failure_diagnostics)$' --output-on-failure --no-tests=error`; saved contract log reports 102 passing cases. | `build/phase08-02/asan-balanced-contract/ctest.log`, 08-02-SUMMARY.md | COVERED |
| 08-02-02 | 2 | LOAD-04 | T-08-04, T-08-05 | Sanitizer/resource integration: `ctest --preset sdk-asan-ubsan -R '^(mvs_import_contract|mvs_failure_diagnostics|mvs_import_fuzz_corpus)$' --output-on-failure --no-tests=error`; saved fuzz/resource and failure-diagnostic runs passed with allocation-failure, retry and four-thread isolation assertions. | `build/phase08-02/asan-post-split/LastTest.log`, `build/phase08-02/asan-balanced-contract/LastTest.log`, 08-02-SUMMARY.md | COVERED |
| 08-03-01 | 3 | LOAD-01, LOAD-03 | T-08-08 | Integration: `ctest --preset owned-debug -R '^(libretro_callback|mvs_callback_contract|libretro_frontend_registration)$' --output-on-failure --no-tests=error`; ZIP adapter fixture is registered as a required fixture of `libretro_callback`. | `build/phase08-03/task1-verify-required-ctests.log`, 08-03-SUMMARY.md | COVERED |
| 08-03-02 | 3 | LOAD-01, LOAD-03, LOAD-04 | T-08-06, T-08-07, T-08-08 | Integration: same registered callback/registration CTest selection; fake VFS/local paths assert missing fallback, invalid-present stop, short reads, bad roles, UTF-8/length refusals and legacy routes. | `build/phase08-03/task2-required-ctest-final.log`, 08-03-SUMMARY.md | COVERED |
| 08-04-01 | 4 | LOAD-04 | T-08-09, T-08-11 | Integration: `ctest --preset owned-debug -R '^(libretro_callback|libretro_mvs_state_rejection|libretro_mvs_retention)$' --output-on-failure --no-tests=error`; callback assertions cover extended/ordinary/log fallback, one message, valid follow-up, frame/audio and no caller-path leakage. | 08-04-SUMMARY.md | COVERED |
| 08-04-02 | 4 | LOAD-04 | T-08-10 | Sanitizer integration: `ctest --preset sdk-asan-ubsan -R '^(mvs_media_contract|libretro_mvs_state_rejection|libretro_mvs_retention|libretro_callback)$' --output-on-failure --no-tests=error`; native pointer/receipt/future-output and frontend sentinel assertions passed. | 08-04-SUMMARY.md | COVERED |
| 08-05-01 | 5 | DEL-07 | T-08-12 | Integration: `ctest --preset owned-debug -R '^(libretro_callback|libretro_frontend_registration)$' --output-on-failure --no-tests=error`; runtime identity and installed info values agree. | 08-05-SUMMARY.md | COVERED |
| 08-05-02 | 5 | DOC-04 | T-08-13 | Other: `python3 tools/verify_playable.py --check-docs`; source mismatch and link controls passed. | 08-05-SUMMARY.md | COVERED |
| 08-06-01 | 6 | PLAY-01, LOAD-01 | T-08-14 | Integration: `python3 -m unittest discover -s tests/libretro -p test_retroarch_smoke.py`; `python3 -m unittest discover -s tests/mvs -p test_mvs_qualification.py`; `ctest --preset owned-debug -R '^mvs_callback_contract$' --output-on-failure --no-tests=error`. Tests exercise the actual ZIP route contract and fail closed on substitutions/identity drift. | `build/phase08-06/retroarch-smoke-tests.log`, `build/phase08-06/mvs-suite-final.log`, `build/phase08-06/mvs-callback-contract.log`, 08-06-SUMMARY.md | COVERED |
| 08-06-02 | 6 | PLAY-01, LOAD-03, LOAD-04 | T-08-14, T-08-15, T-08-16 | Integration: `python3 -m unittest discover -s tests/libretro -p test_frontend_replay.py` passed 16 tests. Actual route command `python3 tools/mvs/qualify_local_boot.py --active-scene frontend --scene-contract local/qualification/phase06-contract.json --sound-contract local/qualification/phase07-sound-contract.json --content-route zip --zip-input-manifest local/qualification/phase08-inputs.json --report local/qualification/phase08-zip-<attempt>.json` did not yield an accepted result: the latest attempt timed out after foreground loss and is potentially interfered. | `build/phase08-06/phase08-zip-actual-run-*.log`, `build/phase08-06/08-06-02-interrupted-attempt-*.json`, 08-06-SUMMARY.md | PARTIAL — GUIHOLD |
| 08-07-01 | 6 | DEL-07 | T-08-17 | Integration: `python3 tests/consumers/test_release_consumer.py PlayerArchiveTests -v` (5 passed), then `python3 tests/consumers/test_check_package.py` (13 passed). Real relocated core consumer plus wrong-platform, identity, missing/extra, duplicate and traversal controls. | 08-07-SUMMARY.md | COVERED |
| 08-07-02 | 6 | DEL-07, DOC-04 | T-08-18, T-08-19 | Unit/integration: `python3 tests/consumers/test_delivery_contract.py --mode unit` (34 passed); `python3 -m unittest discover -s tests/workflow -p test_release_identity.py` (9 passed) and release recovery tests (23 passed). The tests assert that staged-only/wrong-source/incomplete inventories do not pass as publication. | 08-07-SUMMARY.md | COVERED — staging only |
| 08-08-01 | 7 | LOAD-01, LOAD-03, LOAD-04, DEL-07 | T-08-20 | Integration: `python3 tools/verify_sdk.py --suite frontend` (15 CTests, 56 provenance paths, 74 mutation controls, 107 cases/432 assertions) and `python3 tests/workflow/test_public_content.py` (31 passed). | 08-08-SUMMARY.md | COVERED |
| 08-08-02 | 7 | LOAD-04, DEL-07 | T-08-21 | Integration: `python3 tools/verify_sdk.py --suite ci-policy` (2 policy tests); serial `sdk-asan-ubsan` CTests selected by plan passed 6/6. | 08-08-SUMMARY.md | COVERED |
| 08-08-03 | 7 | All six Phase 08 requirements | T-08-20, T-08-22 | Integration: `python3 tools/verify_sdk.py --suite release-consumer` (34/34), `python3 tools/verify_playable.py --check-docs`, `python3 tests/workflow/test_public_content.py`; current rights/member checks passed for the recorded source identity. | 08-08-SUMMARY.md | COVERED — public scope only |

## Deferred Automated Verification

| Claim | Existing automated route | Current disposition | Reopen condition |
|-------|--------------------------|---------------------|------------------|
| Actual private ZIP scene, video/audio predicates, visible BIOS error, valid retry and private-route sentinels | The bounded 08-06-02 `qualify_local_boot.py --content-route zip` command, with `test_frontend_replay.py` and existing callback CTests as setup/regressions. WR-02 identifies missing actual-notification observation production within that existing task. | **Unfinished implementation and deferred execution under explicit GUIHOLD.** No supported actual-notification pass producer exists yet. Latest observed attempt is incomplete after foreground loss; scene, sound, notification presentation, retry/sentinel outcomes remain unknown. The new RSS sampler has focused passing unit evidence, but no accepted actual memory measurement. No GUI launch, input or focus operation was done in this audit. | User explicitly resumes GUI testing; then finish and regress the same-run actual-notification/retry/sentinel producer, coordinate GUI access, rerun host preflights, refresh current identities and use only the accepted baseline pair. Do not alter predicates or substitute GNMV. |
| Qualifying release availability and anonymous published download | Existing exact source/player receipt verifier and protected shipping workflow; release unit/consumer controls passed. | **Deferred to separate shipping.** No publish, tag, push or anonymous download is claimed. Staged bytes and unit mocks are not publication evidence. | Separately invoked shipping with exact intended source, protected checks, complete stage/download consumers and an anonymous published-download receipt. |

Neither row is a manual-only test or a request for ceremonial approval. The
first is machine-observable, still needs its notification producer, and is
stopped by the standing GUI hold; the second is
an automated external publication/download operation owned by the later
shipping step.

## Planning Threat and Prohibition Disposition

All task threat references T-08-01 through T-08-23 have an automated owner in
the task map. Saved focused tests exercise the named boundaries: complete ZIP
structure and role identity; bounded allocation, cleanup and independent calls;
fixed firmware lookup; privacy-safe error fallbacks; native retention and
sentinels; package identity/member controls; CI routing; and completion/public
content gates. Plan 08-08's public source and rights checks passed for their
recorded source. Six later Phase 08-06 runner/test source files still need the
post-review source-fingerprint refresh noted below.

Every plan also retains T-08-SC: existing pinned zlib and dependency notices,
with no new dependency installation. This is covered by build/link/rights and
package checks. No dependency was added.

Five plan prohibitions remain **descriptor-less and flagged-unverified** under
the installed prohibition contract, even where related regression tests exist:

1. Ordinary ZIP recognition is not universal Neo Geo compatibility.
2. The runner must not acquire, synthesize or substitute firmware.
3. A helper or old GNMV receipt must not pass actual ZIP gameplay.
4. Staged assets must not be reported as a published release.
5. Private commercial media, identities, captures, saves and paths must not enter public outputs.

There is no wired Node/ESLint prohibition descriptor for these C/Python claims.
The existing behavioral, rights, content and release tests are corroborating
coverage but are not relabeled as descriptor enforcement. The planning edge
A-EDGE-01 for LOAD-01 remains unresolved/unclassified: the synthetic public
ZIP reaches the native frame route, but it cannot establish selected private
player reachability; the actual route remains deferred.

## Audit Gaps and Sign-Off

- [x] Plans, summaries and the existing validation contract were read.
- [x] The full 45-file phase execution scope was used; the narrower 16-file installed evaluation subset was not treated as the denominator.
- [x] CTest registration, callback assertions, synthetic route negative controls, saved task logs and package tests were cross-referenced.
- [x] Initial audit reused saved coverage rather than repeating unchanged campaigns. Later independent review corrected its execution-only assumption: WR-02 still requires a real notification-observation producer and regressions before actual qualification. GUIHOLD prohibits frontend execution. Publication already has protected gates and is outside this step.
- [x] No test or implementation file was modified; no test was rerun in this audit.
- [ ] All acceptance behaviors have an accepted current machine outcome.

**Validation sign-off:** audited / partial. `nyquist_compliant: false`; phase
requirements remain Pending. Do not mark the phase complete from this document.

### Historical Current-source Refresh Follow-up

The following follow-up was recorded by the initial coverage audit and is
superseded by the final execution reconciliation below. The Plan 08-08 rights/frontend audit passed before the later 08-06 runner
and test fixes. Refresh current fingerprints for these six files after review,
then run only the affected provenance/registration checks; do not rerun the
unchanged whole frontend, sanitizer or package campaigns solely to refresh
metadata:

- `tools/mvs/qualify_local_boot.py`
- `tests/libretro/retroarch_smoke.py`
- `tools/mvs/frontend_replay.py`
- `tests/mvs/test_mvs_qualification.py`
- `tests/libretro/test_retroarch_smoke.py`
- `tests/libretro/test_frontend_replay.py`

The previous 08-08 results remain valid for their recorded source revision and
are not rewritten as current evidence.

## Audit Evidence and Continuation

The structured audit is retained in ignored `build/phase08-nyquist-audit.json`;
all task result logs remain at the relative evidence paths above. This map
supersedes the planning-only validation strategy. Original planning evidence
remains in Git and `08-PLANNING-VALIDATION.md`.

The phase remains incomplete. The authorized execution continues with security
and code review, current-source fingerprint reconciliation and phase-goal
assessment. The user's explicit GUIHOLD remains active; no frontend activity
may resume until the user explicitly resumes it. Publication remains a separate
shipping step. No human approval substitutes for either automated outcome.

## Validation Audit 2026-10-31

| Metric | Count |
|---|---|
| Gaps found | 3 |
| Resolved | 0 |
| Escalated | 3 |


## Final Execution Reconciliation — 2026-10-31

The current source is `05e8211cdb159f8f15a452b77b0470516a4de0ed`. The complete
47-file source scope and cumulative 15-file independent repair review supersede
the initial audit's scope snapshot. Current rights/source closure is complete:
58 frontend rows, 21 save rows, 116 exact global candidates, ancestor blobs and
outer manifest pin pass. Historical evidence and 36 third-party records remain
preserved.

The final serial non-GUI campaign passes inventory, CI policy, public content,
all 15 recurring frontend CTests and registration controls, both newly recurring
workflow modules, save/documentation observations, seven affected sanitizer
CTests including the automatic ZIP fixture, 34 release consumers and the final
first-play documentation gate. The build-identity and completion modules each
execute exactly once with measured positive assertion evidence and no skipped
proof. The current full smoke module passes 240 tests with the existing public
observation producer supplied. Exact source-bound commands, costs and preserved
failures are in `08-EXECUTION-VALIDATION.md` and ignored
`build/phase08-final-closure/summary.json`.

Independent security rechecks close all 24 authored threats without accepted
risk. The cumulative focused code re-review finds no new defect in repaired
code. Four initial review findings are fixed; WR-02 remains unfinished. The
initial coverage audit's execution-only assumption about the notification gate
was too broad: actual visible-notification/retry/sentinel observation production
still needs implementation and regression evidence within 08-06-02. Its unknown
outcome must not be turned into a pass by a callback, log line or unbound witness.

Task coverage remains 17 complete and one partial. DOC-04 has sufficient public
automated coverage; all six requirement acceptance rows remain Pending under
the execute contract. Actual selected ZIP scene/sound/memory and notification
presentation/retry/sentinels are not accepted, GUIHOLD remains active, and
publication/download is a separate unstarted shipping operation. The three
acceptance gaps remain unresolved; `nyquist_compliant` stays false.

The subsequent goal assessment also identifies a separate coverage limitation
in Plan 08-05: no named behavioral test interrupts identity/info generation or
staging to prove the partial-output invariant. Complete-build evidence and
DOC-04 content checks remain green; the interruption truth is unverified. Add
that automated regression in gap follow-up rather than asking for manual
testing. The original three-gap audit metrics above remain historical and are
not an exhaustive count of the goal report's later uncertainties. The five
descriptor-less prohibitions also need explicit verification-tier/enforcement
disposition; current corroborating checks are not relabeled as descriptors.

## Projection Enforcement Supplement — 2026-10-31

This dated supplement records the 08-12 enforcement projection result. It
preserves the initial `gaps_found` report, its three-gap audit metrics, the
earlier descriptor-less/flagged-unverified finding and every recorded failed
or unclassified outcome above. The installed producer now verifies the five
original prohibition entries individually; this does not revise the initial
goal verdict, admit any Phase 08 requirement, or convert corroborating
synthetic checks into actual frontend or publication acceptance.

| Original entry | Selected key | Dedicated target | Named semantic test | Installed result |
|---|---|---|---|---|
| 08-01: ordinary ZIP recognition is not universal Neo Geo compatibility | `scope` | `tests/workflow/phase08-prohibition-scope.test.cjs` | `bounded compatibility claims stay within the selected ZIP contract` | Located; clean pass and matching violation failure; `violation-fixture` fail-first proof |
| 08-05: private media, identities, captures, saves and personal paths stay out of public guidance/artifacts | `privacy` | `tests/workflow/phase08-prohibition-privacy.test.cjs` | `public outputs contain no private media or identity material` | Located; clean pass and matching violation failure; `violation-fixture` fail-first proof |
| 08-06: no firmware acquisition, synthesis or substitution to conceal missing/incompatible firmware | `firmware` | `tests/workflow/phase08-prohibition-firmware.test.cjs` | `ZIP firmware uses only explicit inputs and never acquires substitutes` | Located; clean pass and matching violation failure; `violation-fixture` fail-first proof |
| 08-06: helpers, old GNMV receipts or unknown audio cannot satisfy actual ZIP behavior | `actual_zip` | `tests/workflow/phase08-prohibition-actual-zip.test.cjs` | `actual ZIP acceptance requires same-run ZIP route and sound evidence` | Located; clean pass and matching violation failure; `violation-fixture` fail-first proof |
| 08-07: staging is not published-release or Phase 10 delivered-byte proof | `publication` | `tests/workflow/phase08-prohibition-publication.test.cjs` | `staged artifacts are not published-release proof` | Located; clean pass and matching violation failure; `violation-fixture` fail-first proof |

For every entry, the producer returned `status=green`, `flagged=false`,
`tier=test`, `located=true`, `kind=node-test`, and exactly one evidence item
for the selected target with `failFirst=true`, `passed=true`, and
`failFirstProof=violation-fixture`. The producer's own bounded run passed on
the mapped clean fixture and observed a non-vacuous named failure on the same
target and mapped violation fixture. Direct TAP readbacks independently show
one named test passing (`# pass 1`, `# fail 0`) for each clean subject and the
same named assertion failing (`# fail 1`) for each violation subject; setup
errors and file-load failures did not supply these proofs. The exact request,
producer result, per-subject TAP output and selected target/key record are
retained in ignored local evidence under `build/phase08-12/`.

The installed projection-isolation regression also passed for all five
entries. It checks each target/key pairing, one semantic test per adapter,
and foreign-key mutation controls; the scope/privacy projection pair passed
separately before its task commit. Commands run from the repository root:

```sh
node "$HOME/.codex/gsd-core/bin/gsd-tools.cjs" check prohibition-enforcement build/phase08-12/<key>-enforcement-request.json
GSD_PROHIB_SUBJECT=tests/workflow/fixtures/phase08-prohibitions-clean.json node --test --test-reporter=tap -- tests/workflow/<selected-target>
GSD_PROHIB_SUBJECT=tests/workflow/fixtures/phase08-prohibitions-violation.json node --test --test-reporter=tap -- tests/workflow/<selected-target>
python3 -B -c 'import sys,unittest; sys.path.insert(0,"tests/workflow"); ids=["test_phase08_prohibitions.Phase08ProhibitionTests.test_prohibition_descriptors_are_isolated","test_phase08_prohibitions.Phase08ProhibitionTests.test_explicit_firmware_only","test_phase08_prohibitions.Phase08ProhibitionTests.test_actual_zip_evidence_required","test_phase08_prohibitions.Phase08ProhibitionTests.test_staging_is_not_publication"]; suite=unittest.defaultTestLoader.loadTestsFromNames(ids); assert suite.countTestCases()==len(ids); result=unittest.TextTestRunner(verbosity=2).run(suite); sys.exit(0 if result.wasSuccessful() and result.testsRun==len(ids) and not result.skipped else 1)'
```

The independent firmware review checked the ignored local input manifest
against the frozen, previously accepted Phase 06 contract and the retained
Phase 08 attempt: both explicitly selected files exist and their identities
match those records. The accepted contract and final native verification
remain intact; the retained Phase 08 attempt is still `incomplete` on the
ZIP route. No private paths or identities are copied into this document.
Source review of `load_phase08_input_manifest` found that the explicit route
accepts exactly `schema_version`, `game_zip` and `bios_zip`, validates only
those local inputs, and rejects extra acquisition/substitution fields. The
firmware owner test proves the route does not call collection search and
checks that missing or incompatible SM1 fails closed. This verifies the
implemented route and its recorded baseline provenance; it cannot certify
arbitrary future operator conduct or rights. Plan 08-13 owns recurring source
registration and current rights inventory, while shipping owns publication
rights and public-byte verification.

The original prohibition statements and their meanings are unchanged. For
privacy, firmware, actual-ZIP and publication entries, the prewritten
08-11 projection assertion's canonical semantic phrase differed from the
original 08-05/08-06/08-07 statement text. The corresponding `evidence`
prose records that owner assertion explicitly so the existing check can
validate each mapping without editing helper code or adding duplicate
prohibitions. Scope needed no alias. This metadata alignment is the only plan
deviation.

The remaining limits are unchanged: 08-06-02 actual scene, sound,
notification-presentation, retry, sentinel and memory acceptance is unknown
and incomplete under GUIHOLD; the visible-notification producer is unfinished;
qualifying publication and anonymous download remain pending at separate
shipping. The original three-gap audit count remains historical, `nyquist_compliant`
stays false, and all six Phase 08 requirements remain Pending.

## Current Scope Refresh — 2026-11-10

This dated refresh supersedes the earlier current-status paragraphs and maps
above wherever they describe an eight-plan scope, an unfinished 08-06-02
notification/retry producer, or an active GUIHOLD. Those statements remain as
historical evidence for their recorded revisions. The complete current scope
is all 15 plans and 34 tasks, 08-01 through 08-15. Plans 08-14 and 08-15 are
coverage-only repairs and intentionally allocate no requirement IDs.

### Current actual ZIP evidence

At source `450f88aeec42146bb24b070f93d176ef1a8fdaae`, the full background
campaign completed in 1261.133 seconds with exit 0. All ten cold scene/control
cases and all four sound roles passed with current source, input, core,
frontend, and configuration identities. Native controls and RGB comparisons,
the visible missing-BIOS notification, valid retry, unchanged sentinels, and
sampled RSS passed. The strict retained-evidence validator also passed against
`local/qualification/phase08-zip-0b5664fe9cf54ea188bc98048d45e032.json`; it
re-read the bound raw frontend report at
`local/qualification/phase06/run-7cd0545a1b1b4351b0645829a12c28a3/frontend-report.json`
and printed `Phase08 retained evidence validation: pass; no frontend or core
launched`. Its acquisition root is
`build/phase08-06/full-campaign-2a0be30d90944633a7f05925adb3c736/`. The
recovery-only continuation exited 0 in 17.792 seconds with no frontend left
running, and the fresh 19-case replay check passed in 1.690 seconds.

Current source checks also pass: the focused/full smoke module reports 322
passes with one existing skip, Phase 08 qualification reports 31 passes, the
Last Blade 2 frontend module reports 238 passes, and the nine compiled
current-core checks pass in 7.10 seconds. The earlier failures and incomplete
receipts remain preserved; none was rewritten as a pass. This refresh ran no
frontend or native core and did not rerun the acquisition campaign.

The first local validator invocation accidentally supplied the raw Phase 06
frontend report as `PHASE08_REPORT`; the strict output-path guard rejected that
wrong destination before reading it. This is an audit-command input error, not
a production receipt failure. The corrected Phase 08 receipt path above was
validated successfully by the root run. No receipt or implementation file was
changed by the rejected invocation.

### Current requirement verification map

These statuses describe automated evidence coverage, not requirement
admission. All six workstream requirement rows remain Pending until the
separate phase-acceptance workflow reconciles them.

| Requirement | Coverage status | Current evidence / remaining machine gate |
|-------------|-----------------|--------------------------------------------|
| LOAD-01 | COVERED | Parser, adapter, route and same-run actual ZIP scene tests; current cold scene campaign and strict receipt validator pass. |
| LOAD-03 | COVERED | Deterministic BIOS lookup, role validation, and exact visible missing-BIOS/retry evidence pass. |
| LOAD-04 | COVERED | Parser, error, native/frontend recovery and sentinel controls pass; actual notification/retry/sentinel observations are bound to the current run. |
| PLAY-01 | COVERED | Current ZIP-route movement, action/release, composition/scroll, RGB and representative audio predicates pass. |
| DOC-04 | COVERED | Source-owned docs/link checks, interruption recovery tests, and current public-content checks pass. |
| DEL-07 | PARTIAL | Build identity, staging, package/member and offline consumer gates pass. Live qualifying publication plus anonymous published-download verification remains the separate automated shipping gate; it has not run. |

Thus `nyquist_compliant` remains false for the one pending automated DEL-07
publication/download outcome. This is not manual-only evidence and does not
change the Phase 08 completion contract: publication remains outside phase
admission, and no phase-complete claim is made here.

### Added plan/task coverage (08-09 through 08-15)

The exact commands and named selectors remain in each linked plan's `<verify>`
block. Focused gates ran with their intended positive denominators; the
combined 08-09 module run retained its existing conditional skips. Plan 08-13's
two earlier full-frontend failures are preserved; after the 08-14 repair, the
08-15 final full frontend run passed on refreshed source fingerprints.

| Task | Behavioral gate and evidence | Status |
|------|------------------------------|--------|
| 08-09-01 | Four-case notification freshness/identity gate; [08-09-PLAN.md](08-09-PLAN.md), [08-09-SUMMARY.md](08-09-SUMMARY.md). | COVERED |
| 08-09-02 | Eight-case same-run retry/sentinel/unknown-outcome gate; same plan and summary. | COVERED |
| 08-09-03 | Six-case real-`main()` production-factory/two-child lifecycle gate; same plan and summary. | COVERED |
| 08-10-01 | Three-case real CMake identity-generation/install interruption gate; [08-10-PLAN.md](08-10-PLAN.md), [08-10-SUMMARY.md](08-10-SUMMARY.md). | COVERED |
| 08-10-02 | Three-case interrupted player staging and real consumer recovery gate; same plan and summary. | COVERED |
| 08-11-01 | Isolated scope Node target plus six Python clean/violation and adapter controls; [08-11-PLAN.md](08-11-PLAN.md), [08-11-SUMMARY.md](08-11-SUMMARY.md). | COVERED |
| 08-11-02 | Five one-test Node prohibition targets plus target-isolation/malformed-subject controls; same plan and summary. | COVERED |
| 08-12-01 | Scope/privacy projection isolation and mapped clean/violation behavior; [08-12-PLAN.md](08-12-PLAN.md), [08-12-SUMMARY.md](08-12-SUMMARY.md). | COVERED |
| 08-12-02 | All five installed prohibition descriptors and their selected semantic tests; same plan and summary. | COVERED |
| 08-13-01 | Exact recurring-registration identities, positive counts and omission/duplicate/skip refusal; [08-13-PLAN.md](08-13-PLAN.md), [08-13-SUMMARY.md](08-13-SUMMARY.md). | COVERED |
| 08-13-02 | Current-source rights, docs/public-content and final post-repair frontend registration; same plan and summary. | COVERED |
| 08-14-01 | Installed new-core identity at the interrupted mixed-generation barrier; [08-14-PLAN.md](08-14-PLAN.md), [08-14-SUMMARY.md](08-14-SUMMARY.md). | COVERED |
| 08-14-02 | Coverage-only reconciliation keeps all six requirements Pending and rejects plans beyond 08-15; same plan and summary. | COVERED |
| 08-14-03 | Exact bytes/digests and current-rights/stale-fingerprint controls; same plan and summary. | COVERED |
| 08-15-01 | Current save-source observation plus CI-policy documentation contract; [08-15-PLAN.md](08-15-PLAN.md), [08-15-SUMMARY.md](08-15-SUMMARY.md). | COVERED |
| 08-15-02 | One final frontend suite after both repairs and refreshed fingerprints; same plan and summary. | COVERED |

The existing 08-01 through 08-08 task rows remain the earlier map, except
08-06-02's `PARTIAL — GUIHOLD` status is superseded by the current actual ZIP
evidence above. The five prohibition projections are now individually
enforced and have selected clean-pass plus matching violation-failure
evidence; the descriptor-less finding in the historical section above is
superseded by the 2026-10-31 Projection Enforcement Supplement. No gap is
reclassified as manual-only.

## Validation Audit 2026-11-11

| Metric | Count |
|---|---|
| Gaps found | 1 |
| Resolved | 0 |
| Escalated | 1 |

## Validation Audit 2026-11-11

| Metric | Count |
|---|---|
| Gaps found | 0 |
| Resolved | 0 |
| Escalated | 0 |

## Player-documentation correction — 2026-11-11

The goal check identified stale or misdirected MSX/LB2/player-publication prose
in README and three player guides. The reviewed correction now gives the
qualified MSX first-character Mission 1 opening flow, retains current-source
LB2 qualification as Pending, and keeps publication at the separate shipping
boundary. No runtime or harness code changed. The existing source/layout/
controls/firmware check and its deliberate mismatches pass. The full docs/rights
gate passes in 25.141 seconds after exact committed document fingerprints are
refreshed: `build/phase08-06/player-docs-ba62058f0d8f4fb28e60f1a76aad1373/`.
The earlier stale-fingerprint failure is retained in
`build/phase08-06/player-docs-c01bde8974df4843b91efce2433ac7ef/`.
Coverage remains compliant; publication acceptance remains Pending.
