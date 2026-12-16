---
phase: 08-zip-and-bios-first-play
plan: "06"
subsystem: private ZIP frontend qualification
tags: [zip, bios, frontend, qualification]
requires:
  - phase: 08-05
    provides: current Libretro ZIP metadata/build identity and accepted frozen scene/sound references
provides:
  - Explicit ZIP route in the existing finite scene runner with current importer binding
  - Synthetic integration coverage for actual ZIP adapter frames and negative route controls
  - Replay harness content metadata negotiation and unique no-replace private receipts
  - Owned-child RSS sampling metadata that reports an observed maximum without claiming a true peak
  - Phase08 receipt schema with detailed recovery child rows stored once and linked by IDs
  - Recovery-only continuation from identity-validated saved ZIP frontend evidence
affects: [08-07, 08-08]
tech-stack:
  added: []
  patterns: [current executable identity separate from frozen semantic references, fail-closed blocked report, sampled owned-process RSS, role-bound saved-report recovery]
key-files:
  created: [.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-06-SUMMARY.md, .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-06-02-RED-EVIDENCE-report-size.json, .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-06-02-RED-EVIDENCE-recovery-continuation.json, .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-06-02-RED-EVIDENCE-recovery-identities.json, .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-06-02-RED-EVIDENCE-recovery-role-binding.json]
  modified: [tools/mvs/qualify_local_boot.py, tests/libretro/retroarch_smoke.py, tools/mvs/frontend_replay.py, tests/mvs/test_mvs_qualification.py, tests/libretro/test_retroarch_smoke.py, tests/libretro/test_frontend_replay.py]
decisions:
  - Keep frozen Phase 06/07 contracts as schedule and semantic references; bind current ZIP execution to current importer, source, core, frontend and configuration evidence.
  - Keep all six Phase 08 requirement rows Pending until phase-level verification; DEL-07 remains Pending until its separate publication gate.
  - Store detailed child invocation rows once in Phase08 receipts and validate recovery links against their ordered invocation IDs.
  - Recovery-only continuation reuses a saved frontend report only when its current inputs, importer, core, frontend, configuration, contracts, captures, audio traces and run nonce validate; changed identity stops recovery.
metrics:
  duration: 67m + resumed work (total untracked; latest campaign 1,359.431s, recovery 31.578s)
  completed: 2026-11-11
  tasks: 2 of 2 complete; phase-level acceptance remains pending
  files: 13
commits: 180
plan_head_before: b07bbd3afffb3c29786101daa100b4ccef226b20
plan_head_after: 3eea675d42ee137c2b53173a9ea3c81b415b600b
actuals:
  tokens: 37130
  tasks: 2
  commits: 180
requirements-covered: [PLAY-01, LOAD-01, LOAD-03, LOAD-04]
requirements-completed: []
status: complete
---

# Phase 08 Plan 06: ZIP and BIOS first play Summary

**Current execution status (2026-11-11, source `3eea675d`):** The fresh
repaired-source cold campaign, recovery-only continuation and strict final
retained-receipt validator pass, including all fourteen measured RSS records.
Task 08-06-01 and Task 08-06-02 remain complete at 2/2 tasks. All six Phase 08
requirements remain Pending through the installed phase-level gates; DEL-07
retains its separate publication/download gate. The final current-source
refresh at the end of this file supersedes earlier closure and hold statements.
Original failures and their covered identities remain preserved.

**Approved private VSync policy:** automated process-local qualification uses
`video_vsync=false`; normal player defaults remain true. The strict configuration
guards and regressions passed review, and the fresh current-source acquisition
now supplies the required production evidence. See the [decision](08-HOST-PACING-DECISION.md)
and [live execution record](08-06-02-LIVE-EXECUTION.md).

## Active Continuation Plan (2026-11-01)

Task 08-06-01 remains complete. The active `08-06-PLAN.md` now contains only the
remaining Task 08-06-02 work, split into the unavoidable Terminal action and
subsequent machine validation/diagnosis. This prevents a fresh execute-phase
dispatch from repeating the completed tracer. The metrics, two-row task table
and commit history below preserve the original execution history; this planning
revision adds no acceptance and does not change this summary's blocked status.

All ten actual RetroArch ZIP/BIOS action/control runs remain separate cold runs
at the frozen horizon per D8-21. The existing checkpoint cache accelerates only
the separate direct-core visual replay verifier, and audio remains cold. An
incomplete report or a prelaunch failure log proceeds to diagnosis after the
Terminal checkpoint; a complete report is an acceptance postcondition, not a
prerequisite that prevents investigation. Any attributable repair receives a
regression and focused checks before another bounded Terminal action. All six
Phase 08 requirements remain Pending.

## Latest Terminal Result and Cleanup Sampling Repair (2026-11-01)

The owner reran the guarded launcher after the first sampler fix. The ignored
receipt, full log and raw frontend report are preserved at:

- `local/qualification/phase08-zip-d0e0643c93cd48b0ae817802c6937108.json`
- `build/phase08-06/phase08-zip-terminal-d0e0643c93cd48b0ae817802c6937108.log`
- `local/qualification/phase06/run-ceef4ebe63c849fea525eced7eec995b/frontend-report.json`

The run exited zero. Its ten main visual invocations have measured RSS; scene,
composition, input, sound and temporal predicates pass. The receipt remains
`incomplete`, with notification, retry, sentinel and recovery outcomes unknown.
The memory aggregate is unknown because one of 14 unique owned-child records,
the supplemental `disabled-action` audio trace, has 233 valid RSS samples and
then an `invalid_owned_process_readback` at shutdown. The other unique records
are measured. The receipt and report remain unmodified.

The first sampler repair rechecked process liveness after an invalid RSS value,
which resolved the issue in all ten main rows but not this expected shutdown
path. Inspection found sampling stopped after the normal quit and process-group
cleanup. The runner now stops sampling before normal quit and before error-path
cleanup. A regression checks the ordering and failed before this repair. The
cleanup-order correction is committed as `c76c10c9`. The
focused sampler and cleanup-order checks pass (8 tests); the full RetroArch
smoke suite passes (259 tests, one existing skip), and the Phase08 recovery CLI
classes pass (8 tests). Python compilation and `git diff --check` pass.

This cleanup-order change updates an evidence-bound source, so the just-produced
report cannot be accepted for recovery under the current-source guard. One
fresh bounded ten-case campaign is required; then the recovery-only route can
measure notification, retry and sentinels without another visual campaign.
The wrapper already retains full command output and final exit/report/log
markers, so no diagnostic logging expansion is needed. The exact next Terminal
action is `zsh local/qualification/phase08-zip-terminal-run.zsh`, from the
repository root, with the Mac idle until exit. All six Phase 08 requirements
remain Pending.

## Latest Current-Source Terminal Attempt (2026-11-01)

The next guarded Terminal attempt used the current source after the RSS
cleanup-order repair. The launcher built the observation core and passed
Terminal event-access preflight, but exited `1` before starting any of the ten
scene/control cases. Its local receipt and complete Terminal log are:

- `local/qualification/phase08-zip-32b6743a99724ce386f76d8e62e66d7d.json`
- `build/phase08-06/phase08-zip-terminal-32b6743a99724ce386f76d8e62e66d7d.log`
- matching raw trace: `local/qualification/phase06/run-e38f51b4caeb4eff8015626a206da24b/frontend-audio-trace.json`
- matching private process log: `local/qualification/phase06/run-e38f51b4caeb4eff8015626a206da24b/captures/frontend-process-private.log`

The failure stage is the initial normal-action audio observation. After 928
successful video callbacks, libretro logged `MVS guest run fault`; the trace
and receipt remain incomplete and have no child campaign rows. No current-
source scene, sound, RSS, notification, retry, sentinel, or recovery result is
accepted from this attempt. The two earlier complete ten-case runs are bound
to older code identities and cannot satisfy the current-source recovery guard.

The launcher already records all command output and its final status/path
markers, so expanding wrapper logging would not reveal the missing fault
location. The saved core log contains only the generic guest-fault message.
The existing native qualifier cannot reproduce the split game-ZIP plus
system-BIOS route because its importer accepts one complete profile archive;
it rejected the supplied inputs before emulator execution. No code, report, or
acceptance criteria were changed in response to this failure.

**Plan 08-06 remains incomplete and is deferred by the owner.** No core
diagnostic change or further Terminal campaign will be done now. If the upcoming
approach still needs Phase 08 acceptance, resume with focused observed-build
fault logging (PC/opcode and latched failure stage), followed by one fresh full
current-source campaign, estimated at 9–14 minutes. All six Phase 08
requirement rows remain Pending; phase verification and shipping have not
started.

## Previous Terminal Result and First RSS Repair (2026-11-01)

The owner's latest Terminal attempt exited zero and produced an ignored receipt,
matching log, and retained frontend report:

- `local/qualification/phase08-zip-903d4bda89ea4cca982417f463547691.json`
- `build/phase08-06/phase08-zip-terminal-903d4bda89ea4cca982417f463547691.log`
- `local/qualification/phase06/run-4919c68b94234f3583d29eca46c299d1/frontend-report.json`

The receipt-bound inputs, identities, ten complete action/control rows,
retained workspaces, scene predicates, sound routes and temporal evidence pass.
The receipt remains `incomplete`: notification, retry, sentinel and recovery
outcomes are unknown. The memory aggregate is also unknown. Two of its 14
unique owned-child records each contain 301 valid RSS samples followed by a
zero-RSS readback that the sampler classified as unavailable; the remaining
records are measured. This preserves the sampled values without claiming a
complete maximum from the rejected records.

The saved frontend report passed the production retained-evidence checks after
the workspace and sound-window repairs. Its workspaces exist under all ten
private invocation roots, and separate action/control sound reconstructions
use distinct directories. The wrapper already tees complete configure, build,
preflight and qualification output into its ignored log and appends final
`qualification_exit`, `report` and `log` markers, so no extra diagnostic
logging change is needed.

The new sampler regression reproduces the zero-RSS shutdown race. The repair
is committed as `cae54de2`. The sampler
now rechecks child liveness before treating a zero/invalid RSS value as a live
process failure; a confirmed exit preserves preceding valid samples, while a
zero-RSS readback from a still-live child remains unavailable. Updating the
role-bound synthetic recovery fixture also repaired a stale test exposed by
the full RetroArch smoke run. The 259-test smoke suite passes with one existing
skip, including all seven sampler tests. Python compilation and `git diff --check`
pass. An earlier full MVS suite attempt did not yield a final result; the
focused Phase08 recovery CLI classes passed in the latest repair cycle.

Because the sampler source identity changed, the saved report cannot be reused
for recovery under the current-source guard. One new bounded full cold campaign
is required to produce current ten-case evidence with valid RSS records; then
the recovery-only route can measure notification, retry and sentinels without
repeating those ten visual cases. The current Terminal run remains preserved
and unmodified. The wrapper will refresh the observation core, preflight event
access, run the ten cold cases, and record its output and final status. From the
repository root in Terminal, the next command is
`zsh local/qualification/phase08-zip-terminal-run.zsh`; keep the Mac idle until
it exits. All six Phase 08 requirements remain Pending.

## Latest Terminal Campaign and Continuation Repair (2026-10-31)

One bounded Terminal campaign completed all ten actual ZIP frontend runs and replay transfers. The ignored frontend report records passing scene, composition, right, left, projectile, release, combined, scroll, sound and temporal-alignment outcomes. The Phase08 receipt was not written because detailed frontend child rows appeared both at the report top level and inside the recovery observation, exceeding the one-megabyte output limit. Notification presentation, valid retry, sentinel comparison, and recovery remain unknown; there is no Phase08 receipt for that run.

The receipt now stores the detailed child rows once and links the recovery observation to those rows by ordered invocation IDs. A bounded `--phase08-recovery-report` mode revalidates an existing report and continues only through notification/retry/sentinel recovery. It rejects malformed or duplicate-key JSON, unsafe paths, symlinks, changed inputs/importer/core/frontend/configuration/contracts, incomplete captures/audio, and mismatched run nonces. Recovery input identities are explicitly role-bound as game ZIP then BIOS ZIP. The original frontend report remains unchanged.

The preserved frontend report cannot be used for this continuation: after the observation-core build was refreshed, its current core identity no longer matches the report's recorded core identity. No retained copy of the original core is available. The continuation therefore fails closed before any recovery child or GUI launch. The receipt writer and recovery-only mode pass synthetic and focused checks, but no Phase08 receipt or recovery acceptance has been produced. Task 08-06-02 and all six Phase 08 requirements remain incomplete/Pending.

The prepared recovery-only Terminal command targets the preserved report and writes a unique no-replace receipt. It is expected to fail closed on the core identity mismatch and is not a substitute for a fresh full visual campaign. A new ten-run campaign remains a user decision because it would repeat the completed visual boots; no GUI execution is authorized by this handoff.

## Earlier Resumption History (2026-10-31)

The user explicitly resumed the prior GUIHOLD. Two defects found during this continuation are fixed: the current runner's explicit private-save settings are checked against the frozen Phase 06 configuration without accepting unrelated drift, and a pre-launch scene row with null process fields no longer invalidates otherwise complete recovery evidence. The recovery lifecycle producer itself is already complete in Plan 08-09; its synthetic tests do not establish actual frontend behavior.

The fresh actual attempt used the accepted ZIP/BIOS baseline, current observation-enabled core, current importer, and pinned frontend. Input, frozen frontend evidence, Phase 07 sound binding, and importer identity preflights passed. The runner then stopped before collecting audio or visual evidence because `CGPreflightPostEventAccess` denied keyboard posting. Its ignored report is `local/qualification/phase08-zip-9cf5cea494ab4dc4b153e360a6357f6c.json`; status is incomplete with `frontend_input_authority_unavailable`. No scene, sound, notification, retry, sentinel, or memory acceptance is claimed from this attempt. A supported `CGRequestPostEventAccess` call returned false and posted no input. Enabling `Python.app` (`org.python.python`) did not make the shell-tool preflight pass, so that entry has been turned off again. `Terminal.app` was already enabled. The guarded local script `local/qualification/phase08-zip-terminal-run.zsh` checks access before launch and starts the campaign only if its Terminal-context preflight passes.

The earlier visual attempt's six captures and replay still failed the old frozen-config identity comparison; the narrow compatibility regression now validates that retained receipt. It remains historical evidence and does not replace a new complete actual run. All six Phase 08 requirements remain Pending.

## Earlier Terminal-Context Retries Before the Completed Campaign (2026-10-31)

The first post-resume Terminal run passed event preflight but stopped before RetroArch because the observation-enabled core build graph was stale. The core was reconfigured, rebuilt, and freshness-checked. On the next run, event preflight passed again, but the CLI rejected the generated uppercase, hyphenated UUID report path before frontend launch. No JSON receipt was created; the usage error remains in `build/phase08-06/phase08-zip-terminal-E936EC01-64B8-4922-B73C-7F8434969283.log`. The ignored helper was corrected to generate the accepted `phase08-zip-<32 lowercase hex>.json` report name. A later run passed event and path preflight, then failed core freshness again. A targeted trace showed the latest docs commit had advanced `.git/refs/heads/docs/playable-continuation-milestone`, a CMake configure input newer than `build.ninja`; actual target inputs and compiler depfiles were current. CMake reconfigure/build restored freshness. The helper now configures and builds the observation-enabled core before the event preflight, preserving output in the attempt log. Its shell syntax passes. No RetroArch run or scene predicate occurred in the latest attempt, and no actual behavior result is claimed. The user should rerun the guarded launcher from Terminal.

## Earlier Outcome Record

Task 1 is complete. The existing finite scene runner accepts an explicit `zip` or `gnmv` route and an explicit two-file manifest. On the ZIP route, RetroArch receives the original game ZIP and an isolated copy of the explicit BIOS; normalized GNMV output remains a private comparison and replay reference. Route evidence binds the ZIP, BIOS, isolated system directory, adapter video callback witness, current source/core, frontend and configuration.

The exact already-accepted Phase 06 baseline pair contains the pinned main BIOS, SM1 and zoom roles. Managed host preflights passed, and the bounded actual ZIP attempt launched RetroArch. It timed out waiting for sampled video after the owned frontend was no longer foreground. No pause action appears in the runner flow; retained observations show the scheduled coin/start/release sequence and a neutral final guest mask. The owned child was alive at the failure snapshot, the existing owned cleanup path completed, and a fresh exact process check found no RetroArch process afterward. Because the user observed a paused emulator and may have interacted with it, classify this attempt as potentially interfered, not as a proven native/core fault. Its scene and sound outcomes remain unknown.

The earlier interrupted attempt has a fresh ignored ZIP receipt marked incomplete at the observation stage. Its canonical prelaunch report and interruption classification remain preserved. It does not establish notification, retry, sentinel, or memory acceptance. The subsequently completed ten-run campaign and its receipt-size/core-identity blocker are documented in the latest campaign section above. All six Phase 08 requirements remain Pending; Plan 06 stays incomplete at one of two tasks.

## Earlier Verification Record

The 67-minute duration is the original Task 1 measurement; Task 2 continuation time was not separately tracked.

- Latest Terminal campaign: `qualification_exit=0`; the receipt and full output log are preserved at the paths in the current continuation section. Scene and sound predicates pass, but notification/recovery are unknown and one supplemental audio-control RSS record is unavailable after 233 valid samples.
- RSS shutdown handling: both regressions were observed failing before their respective repairs. The latest full RetroArch smoke suite passed 259 tests with one existing skip; the focused Phase08 recovery CLI classes passed 8 tests. Python compilation and `git diff --check` passed.
- A previous full MVS qualification suite attempt did not produce a captured terminal result and is not counted as passing. The latest production changes are confined to the RetroArch smoke sampler lifecycle and its synthetic tests.

- `python3 -B -m unittest discover -s tests/mvs -p test_mvs_qualification.py -v` — passed after the replay/report runner fix, 161 tests with 21 skips.
- `python3 -m unittest discover -s tests/libretro -p test_retroarch_smoke.py` — earlier run passed, 235 tests with 1 skip.
- `python3 -B -m unittest discover -s tests/libretro -p test_frontend_replay.py` — passed, 16 tests.
- Focused owned-child RSS sampler and ZIP report metadata tests passed; the sampler regression ran in the managed host context because sandbox process inspection is intentionally unavailable. Its initial sandbox run failed closed when `/bin/ps` access was denied; that failure was not discarded.
- `ctest --preset owned-debug -R '^mvs_callback_contract$' --output-on-failure --no-tests=error` — passed, 1/1.
- `ctest --preset owned-debug -R '^libretro_zip_adapter_contract$' --output-on-failure --no-tests=error` — passed, 1/1; synthetic ZIP content reached the real adapter callback route.
- `python3 -m py_compile` on the six owned runner/test files and `git diff --check` — passed.
- Resumed continuation: RetroArch smoke passed (255 tests, one existing skip); MVS qualification passed (173 tests, 21 existing skips); frontend replay passed (16 tests); `mvs_callback_contract` passed. The observation-enabled Libretro core was rebuilt and freshness rechecked.
- The fresh actual ZIP attempt stopped before audio/video capture because macOS denied `CGPreflightPostEventAccess`; the ignored report records `frontend_input_authority_unavailable`. This attempt contributes no actual behavior pass.
- The latest bounded Terminal campaign completed all ten visual ZIP runs and replay transfers; scene, composition, movement, projectile, release, combined-input, scroll, sound, and temporal outcomes pass. The Phase08 receipt write exceeded its one-megabyte cap because child invocation rows were duplicated inside the recovery observation. This run has no Phase08 receipt, and notification, retry/sentinels, and recovery remain unknown.
- The report writer now stores those detailed rows once and validates ordered ID links. Recovery-only mode rechecks saved capture/audio evidence and current identities without repeating the visual boots; focused MVS recovery tests pass. Recovery input rows receive explicit game/BIOS role labels before they are sent to the owned recovery producer.
- The current saved report fails the recovery guard because its recorded core digest differs from the rebuilt observation core; no copy of that prior core remains. Recovery exits before starting a recovery child or GUI, so no receipt or recovery acceptance was created.
- `python3 -B -m unittest tests.mvs.test_mvs_qualification` — passed, 179 tests with 21 skips. `python3 -B -m py_compile tools/mvs/qualify_local_boot.py` and `git diff --check` — passed.
- `python3 -B -m unittest tests.workflow.test_phase08_prohibitions` — 12/13 passed. The remaining existing rights-fingerprint test fails on stale `tests/libretro/retroarch_smoke.py`, outside this plan task's ownership; no unrelated source or plan file was changed.
- First Terminal-context retry: event-access preflight passed; stale observation-core build stopped the runner before frontend launch. CMake reconfiguration and the core rebuild succeeded, and current-core freshness now passes.
- Latest Terminal-context retry: event-access preflight passed, then CLI argument validation rejected its uppercase, hyphenated UUID report path before frontend launch. No JSON receipt was created; the log is retained at `build/phase08-06/phase08-zip-terminal-E936EC01-64B8-4922-B73C-7F8434969283.log`. The helper now generates the accepted lowercase 32-hex filename; `zsh -n` and a sample path-guard check pass.
- Subsequent Terminal-context retry: event and path preflights passed, but the current Git branch ref was newer than `build.ninja`, so the runner failed core freshness. A short probe showed actual target inputs and depfiles were current; CMake reconfigure/build restored freshness. The ignored helper now performs that configure/build before the campaign and logs it.
- The committed-source Task 1 tracer gate passed after commit `d6c74608`.

Task 2 first exposed a replay-harness defect: the child claimed extended game-info support without providing content metadata, and the core rejected a null-path load. The harness now supplies a real temporary `.gnmv` path plus the `GET_GAME_INFO_EXT` fields, with a compiled-child regression. Fresh report paths preserve earlier no-replace receipts. A second actual attempt reached the frontend but became inconclusive when sampled video stopped and foreground ownership was lost. The host preflights passed in the managed context; the earlier sandbox-false report remains untouched and is superseded for current routing.

The runner now samples only the owned RetroArch direct-child PID with `/bin/ps -o rss=,lstart= -p <owned_pid>` at a 250 ms target interval. It converts RSS KiB to bytes, binds samples to process start time to reject PID reuse, and records sample count, direct-child attribution, and the limitation that a sampled maximum can miss shorter peaks. This instrumentation was committed after the inconclusive actual run, so the current attempt still has no accepted memory measurement. Notification presentation remains unknown because logs alone cannot prove visible OSD presentation.

The post-08-08 source edits requiring current rights identity refresh are `tools/mvs/qualify_local_boot.py`, `tests/libretro/retroarch_smoke.py`, `tools/mvs/frontend_replay.py`, `tests/mvs/test_mvs_qualification.py`, `tests/libretro/test_retroarch_smoke.py`, and `tests/libretro/test_frontend_replay.py`. The prior public rights check remains valid for its recorded source; this summary does not refresh it.

## Tasks

| Task | Result | Notes |
|---|---|---|
| 08-06-01: Route existing scene runner through ZIP and bounded frontend oracle | Complete | Explicit manifest, actual ZIP content route, current identity binding, adapter callback evidence and negative controls are covered by public synthetic tests. |
| 08-06-02: Measure finite scene and notification through actual ZIP loading | Complete | The fresh source-bound campaign passed all ten visual cases and four audio routes; same-source recovery passed notification, retry, sentinel, recovery, identity and measured-RSS predicates. The final receipt passed strict retained-evidence validation. Earlier faults remain preserved and are not counted as current passes. |

## Deviations from Plan

### Auto-fixed issues

1. **Unittest discovery used the production importer for synthetic archives.** Standalone MVS discovery now uses a separately compiled synthetic importer for synthetic fixtures while production rejection tests retain the production importer.
2. **The negative-control fixture expected a later zoom verdict despite main-BIOS identity rejection taking precedence.** Updated the asserted failure class to match the importer’s observed ordering.
3. **The sound bus fixture used an unmapped write, which is an intentional no-op.** Reworked it to test an unmapped read while retaining the separate write-fault test.
4. **ZIP execution compared the current importer to the historical Phase 06 executable hash.** ZIP now captures and rechecks the current importer identity; GNMV retains the historical contract binding. Audio-control receipts also revalidate the current ZIP importer.
5. **The frontend trace dropped its first failure stage and the ZIP runner wrote no report when audio acquisition stopped early.** Bounded local failure details and an ignored incomplete report now preserve the blocker. A report cannot say complete unless notification and positive measured memory evidence are present.
6. **The replay child falsely claimed extended game-info support without filling metadata.** It now supplies a temporary fullpath and complete `GET_GAME_INFO_EXT` memory-content record; a real compiled child regression verifies negotiation before load.
7. **A single canonical ZIP report path prevented safe retries, and memory evidence was hardcoded unknown.** The runner now accepts unique ignored no-replace report paths and records owned-child RSS with explicit method and limits; actual memory remains unknown until an accepted run.

## Known Stubs

Plan 08-06 has no remaining task-level acceptance stubs: the final receipt records passing notification, retry, sentinel, recovery and measured-memory outcomes. RSS remains a sampled maximum rather than an instantaneous peak; all six Phase 08 requirement rows still await the separate phase-level gates.

## Next Action

Plan 08-06 execution is complete at 2/2 tasks. Do not repeat its campaign.
Continue with the installed Phase 08 aggregate/reconciliation, then the
validate-phase Nyquist gate, secure-phase security gate, execute:post code
review and disposition, any manifest-gated regression step, and a fresh phase
verifier/fingerprint/status check. Keep all six Phase 08 requirements Pending
until the installed phase gates pass; keep DEL-07 Pending until separate
publication evidence. After shared helper changes are frozen and reviewed,
refresh Phase 09 Task 01 before its remaining actual tasks. Phase 10 depends on
accepted Phases 08 and 09.

## TDD Gate Compliance

Task 2 RED coverage for replay content negotiation and fresh no-replace receipt paths was committed in `d7a017a6`; the implementation and focused regressions passed in `aaf214a5`. Owned-child RSS sampling and memory-report validation have committed RED tests in `a4d52ceb` and `78f98212`; the focused host-child sampler, summary and report-gate tests passed with `6a098c3b`. These synthetic tests alone do not establish actual ZIP acceptance; the current live evidence is recorded in the execution-closure section below.

The resumed config-policy and pre-launch-recovery regressions passed after RED evidence in `08-06-02-RED-EVIDENCE-config-policy.json` and `08-06-02-RED-EVIDENCE-prelaunch-recovery.json`; test commit `19726a9a` and implementation commit `96f29628` contain those changes.

The report-size regression failed before `63106e4d` changed the Phase08 receipt to store child rows once. Recovery-only CLI dispatch failed before `e00cd9da` added the saved-report continuation; identity/path tests and manifest role-binding tests also have RED evidence and pass after that implementation. These tests did not substitute for a current-core receipt or recovery; the fresh receipt and actual continuation are now recorded below.

The workspace-lifecycle RED regressions were recorded in ignored local evidence
and accepted by `gsd_run check tdd-red-evidence`. Test commit `125c36f8` adds
the failing runner-retention and production-argument tests; implementation
commit `f4093c29` makes them pass and adds an unsafe-workspace rejection test.
These synthetic checks do not replace the required fresh actual campaign.

## Task Commits

1. `fcbc6654` — `test(08-06): add RED ZIP input-binding assertion`
2. `d6c74608` — `feat(08-06): route active scene through original ZIP`
3. `92db448d` — `test(08-06): bind ZIP runs to current importer`
4. `e16edc83` — `fix(08-06): bind ZIP runs to current importer`
5. `f51dd87a` — `test(08-06): retain the first frontend fault`
6. `ccc4c13f` — `fix(08-06): preserve first frontend failure stage`
7. `93c324bb` — `test(08-06): keep blocked ZIP evidence incomplete`
8. `6062222e` — `fix(08-06): retain blocked ZIP acceptance evidence`
9. `d7a017a6` — `test(08-06): cover replay content metadata and attempt reports`
10. `aaf214a5` — `fix(08-06): correct replay negotiation and retain attempts`
11. `a4d52ceb` — `test(08-06): cover owned frontend RSS sampling`
12. `78f98212` — `test(08-06): require honest RSS evidence metadata`
13. `a52835b4` — `test(08-06): verify RSS summary and report gate`
14. `6a098c3b` — `fix(08-06): sample owned frontend RSS honestly`
15. `19726a9a` — `test(08-06): cover frozen config and pre-launch recovery identity`
16. `96f29628` — `fix(08-06): bind current save policy and prelaunch recovery`
17. `6b5b0005` — `test(08-06): cover bounded recovery receipt schema`
18. `63106e4d` — `fix(08-06): store recovery child rows once`
19. `30d0100b` — `test(08-06): cover recovery-only frontend continuation`
20. `66467e99` — `test(08-06): cover recovery identity binding`
21. `ed7d8a70` — `test(08-06): bind ZIP recovery input roles`
22. `e00cd9da` — `feat(08-06): continue ZIP recovery from saved frontend evidence`
23. `7b1350c1` — `perf(08-06): reuse verified visual replay prefixes`
24. `125c36f8` — `test(08-06): add failing test for retained ZIP workspaces`
25. `f4093c29` — `feat(08-06): retain ZIP frontend workspaces for recovery`

The measured commit range includes later serialized plan commits; the table lists the 08-06 task commits across the original execution and resumed continuation.

## Self-Check: PASSED

The current retained receipt and report exist. Plan 08-06 `reconcile` and
`check` passed with `requirements-completed: []`; read-only execute-stage checks
passed for all 15 Phase 08 plans. The installed phase plan index sees all 15
summaries and no incomplete plans. Plan 08-06 is complete at 2/2 tasks; this
does not complete Phase 08 or any requirement row.


## Final Non-GUI Review Follow-up (historical; superseded by current closure)

The final current-source rights audit and recurring frontend campaign passed at
`05e8211c`; the earlier six-file refresh request above is resolved for that
source. The current full smoke module passes 240 tests with its existing public
observation producer supplied. The sampler ownership repair `a5310b9e` preserves
the leader until cleanup and discards readback across exit; focused independent
code/security rechecks pass. Earlier failures remain preserved.

The earlier WR-02 unfinished-producer note is superseded by completed Plan
08-09, which added the owned same-run notification/retry/sentinel producer and
synthetic coverage. The latest Terminal campaign passes all ten visual and
sound/temporal checks, but no Phase08 receipt was written because of the report
size defect. The writer fix is implemented; recovery-only reuse is blocked
because the saved report's core digest differs from the current core. Task 1
remains complete, Task 2 incomplete, plan status blocked, and all six
requirements remain Pending. See 08-REVIEW.md and 08-EXECUTION-VALIDATION.md
for earlier non-GUI evidence.

## Measured Replay Efficiency Follow-up (2026-10-31)

The previous full campaign spent repeated time replaying the same native visual
prefix. Across its ten scene reports, effective input masks matched through
frame 4,369 after removing only repeated no-op mask events. Against the current
observation core and retained normalized bundle, a cold replay of 4,494 frames
and 36 capture candidates took 78.661 seconds. Restoring the exact native state
and replaying the changed tail took 4.466 seconds with the same expected
captures. This measured branch saves 4,369 frames; projected savings across
the ten visual cases are about 11 minutes. The earlier full campaign took
about 20–25 minutes, so the new run is estimated at about 9–14 minutes; this
end-to-end number is an estimate.

`ReplayCheckpointSession` now reuses a private temporary checkpoint only when
the core digest, normalized bundle digest, replay/evaluator implementation
digests, checkpoint frame, and effective input prefix match. Each replay still
runs in a fresh child and validates the same receipt; a missing or rejected
checkpoint falls back to cold replay. Audio replays remain cold. The frozen
Phase 06 inputs, scripted-start setup, ten frontend launches, capture windows,
predicates, and 3,600 active-frame horizon remain unchanged. The optimization
does not convert a cached result into acceptance evidence.

Verification: frontend replay tests passed 18/18. A 179-test MVS run completed
in 193.5 seconds and exposed two errors because the synthetic CLI fixture
mocked the old replay-module interface; the fixture now mocks the checkpoint
session, and the affected Phase08 recovery CLI class plus frontend replay suite
passed 21/21. Python compilation and `git diff --check` passed. The full 179-
test suite was not repeated after that fixture correction.

One fresh Terminal campaign is still required: the saved frontend report is
bound to an older core and the Phase08 receipt writer fix must be exercised on
the current source. Terminal cannot be driven through the assistant's CUA
surface. The user's next action is to run
`zsh local/qualification/phase08-zip-terminal-run.zsh` from the repository
root in Terminal and keep the Mac idle until it exits. The runner refreshes the
observation core, checks event access, then starts the bounded campaign. The
user should share its final status line; a clean chat may resume in this same
checkout with ignored `local/qualification/` and `build/` evidence preserved.


## Task 08-06-02 Execution Closure (2026-11-10 local; source `450f88ae`)

The fresh production campaign completed in 1,261.133 seconds with exit code 0
and an empty owned-frontend set. It passed all ten visual cases and four audio
routes under the approved private `video_vsync=false` profile; ordinary player
defaults remain true. The same-source recovery continuation completed in
17.792 seconds with exit code 0 and an empty frontend set. Its final receipt
reports `status=complete`, ZIP content routing, identity binding, notification,
retry, sentinel and recovery all passing. The fresh report is
`local/qualification/phase08-zip-35c1ff176e5441198c5321801f0fe679.json`; the
final recovery receipt is
`local/qualification/phase08-zip-0b5664fe9cf54ea188bc98048d45e032.json`.

The receipt records measured RSS for the owned RetroArch direct child: an
observed sampled maximum of 335,249,408 bytes across 14 process records and
3,994 samples at a 250 ms target interval. This is a sampled maximum, not a
claim about instantaneous peak RSS. The exact retained-evidence validator
passed with no frontend or core launch:

```sh
PHASE08_REPORT=local/qualification/phase08-zip-0b5664fe9cf54ea188bc98048d45e032.json PYTHONPATH=. python3.14 -B build/phase08-06/validate_retained.py
```

Output: `Phase08 retained evidence validation: pass; no frontend or core launched`.
The focused replay suite also passed 19 tests in 1.690 seconds. Earlier failed
receipts and logs remain unchanged; only this fresh source-bound receipt is used
for current Task 08-06-02 acceptance.

Task 08-06-01 and Task 08-06-02 are complete, so Plan 08-06 execution is complete.
The summary keeps `requirements-completed: []`; all six Phase 08 requirement
rows remain Pending until installed phase-level verification gates run. Phase
08 is therefore still incomplete, and DEL-07 remains Pending for separate
publication evidence. The next work is phase aggregation and its installed
Nyquist, security, review/disposition and fresh-verifier gates, not another
Plan 08-06 campaign. Earlier dated blocked and running sections in this file
remain historical evidence and are superseded by this closure.

## Final repaired-source evidence refresh — 2026-11-11

At `3eea675d42ee137c2b53173a9ea3c81b415b600b`, the reviewed RSS repair and
nested/outer source provenance are settled. The narrow background probe passes
in 97.809 seconds with measured memory, then all ten cold visual cases and four
audio roles pass in 1,359.431 seconds. Every child has positive owned-process
RSS observations and no sampler failure. Strict saved-scene validation passes.
The separately approved up-to-12-second notification foreground scope is used
only in recovery-only mode; its complete notification/retry/sentinel process
returns in 31.578 seconds with owned cleanup complete. The full recovery duration
is not a claim that foreground was held for that duration.

Current records (ignored and retained in this checkout):

- Cold campaign: `build/phase08-06/full-campaign-ab9299789c584d7c88d1a6dbb5d15f67/`.
- Raw frontend report: `local/qualification/phase06/run-56b6c0f476764099b0e5502fd78f53ce/frontend-report.json`.
- Recovery: `build/phase08-06/recovery-continuation-1ee66c3de6a34d1b91c58e30b1fdd813/`.
- Complete Phase 08 receipt: `local/qualification/phase08-zip-3c86a36a3c1745db8c0a089fc4c5d5c9.json`.
- Exact final no-launch validator pass: `build/phase08-06/retained-validation-93d2ba591eae4ade878a66780932128b/`.
- All fifteen execution-metadata checks pass: `build/phase08-06/aggregation-check-22d461b6978a43739ab7737dd15b7bea/`.
- Current witness/metadata/CTest/docs/rights: `build/phase09/post-repair-readiness-aa01ec76012d44aeb6681c1d2e63e9a3/`.
- Final immutable-pin postflight: `build/phase09/immutable-pin-check-cc1387be6bbf43c4a316f7cf720087c3.json`.

The `ed85a65a` campaign and its incomplete outer receipt remain unchanged after
one RSS sampler failed following 293 valid samples. Exact historical timing is
unknown. The independently reviewed repair handles a reproduced teardown race
without accepting live zero RSS, changed identity, late exit or absent prior
measurements. Baseline/repaired regressions and the exact smoke/LB2 suites pass;
see [the debug record](../../../../debug/phase08-owned-rss-exit-race.md). This
refresh changes no guest clocks, frozen input, normal player defaults, criteria
or per-invocation limit. No broad game/platform/performance claim or publication
is added. Phase-level goal and UAT/requirement admission remain separate.
