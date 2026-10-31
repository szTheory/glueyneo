---
phase: 08-zip-and-bios-first-play
plan: "06"
subsystem: private ZIP frontend qualification
tags: [zip, bios, frontend, qualification, blocked]
requires:
  - phase: 08-05
    provides: current Libretro ZIP metadata/build identity and accepted frozen scene/sound references
provides:
  - Explicit ZIP route in the existing finite scene runner with current importer binding
  - Synthetic integration coverage for actual ZIP adapter frames and negative route controls
  - Replay harness content metadata negotiation and unique no-replace private receipts
  - Owned-child RSS sampling metadata that reports an observed maximum without claiming a true peak
affects: [08-07, 08-08]
tech-stack:
  added: []
  patterns: [current executable identity separate from frozen semantic references, fail-closed blocked report, sampled owned-process RSS]
key-files:
  created: [.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-06-SUMMARY.md]
  modified: [tools/mvs/qualify_local_boot.py, tests/libretro/retroarch_smoke.py, tools/mvs/frontend_replay.py, tests/mvs/test_mvs_qualification.py, tests/libretro/test_retroarch_smoke.py, tests/libretro/test_frontend_replay.py]
decisions:
  - Keep frozen Phase 06/07 contracts as schedule and semantic references; bind current ZIP execution to current importer, source, core, frontend and configuration evidence.
  - Keep all six Phase 08 requirement rows Pending and all task acceptance claims incomplete while actual frontend evidence remains inconclusive.
  - Keep GUIHOLD active until explicit user resume; host preflights passed and no further firmware is needed for this accepted baseline.
metrics:
  duration: 67m
  completed: 2026-10-31
  tasks: 1 of 2 complete; task 2 incomplete under GUIHOLD
  files: 6
commits: 51
plan_head_before: b07bbd3afffb3c29786101daa100b4ccef226b20
plan_head_after: 6a098c3bdfd339a13fbfa4c392e212e91a197e87
actuals:
  tokens: 22400
  tasks: 1
  commits: 51
requirements-covered: [PLAY-01, LOAD-01, LOAD-03, LOAD-04]
requirements-completed: []
status: blocked
---

# Phase 08 Plan 06: ZIP and BIOS first play Summary

**The ZIP replay harness now provides valid content metadata and truthful RSS measurements; actual scene acceptance remains incomplete after foreground loss and an explicit GUI hold.**

## Outcome

Task 1 is complete. The existing finite scene runner accepts an explicit `zip` or `gnmv` route and an explicit two-file manifest. On the ZIP route, RetroArch receives the original game ZIP and an isolated copy of the explicit BIOS; normalized GNMV output remains a private comparison and replay reference. Route evidence binds the ZIP, BIOS, isolated system directory, adapter video callback witness, current source/core, frontend and configuration.

The exact already-accepted Phase 06 baseline pair contains the pinned main BIOS, SM1 and zoom roles. Managed host preflights passed, and the bounded actual ZIP attempt launched RetroArch. It timed out waiting for sampled video after the owned frontend was no longer foreground. No pause action appears in the runner flow; retained observations show the scheduled coin/start/release sequence and a neutral final guest mask. The owned child was alive at the failure snapshot, the existing owned cleanup path completed, and a fresh exact process check found no RetroArch process afterward. Because the user observed a paused emulator and may have interacted with it, classify this attempt as potentially interfered, not as a proven native/core fault. Its scene and sound outcomes remain unknown.

The fresh ignored ZIP receipt remains `incomplete` at the observation stage. The existing canonical prelaunch report is preserved unchanged, and the interruption classification is in the ignored `build/phase08-06/` receipt. The accepted bad-BIOS presentation, valid actual ZIP retry, save/input sentinel comparison, and actual memory high-water remain unverified. No GUI retry is allowed while GUIHOLD is active. All six Phase 08 requirements remain Pending; Plan 06 stays incomplete at one of two tasks.

## Verification

The 67-minute duration is the original Task 1 measurement; Task 2 continuation time was not separately tracked.

- `python3 -B -m unittest discover -s tests/mvs -p test_mvs_qualification.py -v` — passed after the replay/report runner fix, 161 tests with 21 skips.
- `python3 -m unittest discover -s tests/libretro -p test_retroarch_smoke.py` — passed, 235 tests with 1 skip.
- `python3 -B -m unittest discover -s tests/libretro -p test_frontend_replay.py` — passed, 16 tests.
- Focused owned-child RSS sampler and ZIP report metadata tests passed; the sampler regression ran in the managed host context because sandbox process inspection is intentionally unavailable. Its initial sandbox run failed closed when `/bin/ps` access was denied; that failure was not discarded.
- `ctest --preset owned-debug -R '^mvs_callback_contract$' --output-on-failure --no-tests=error` — passed, 1/1.
- `ctest --preset owned-debug -R '^libretro_zip_adapter_contract$' --output-on-failure --no-tests=error` — passed, 1/1; synthetic ZIP content reached the real adapter callback route.
- `python3 -m py_compile` on the six owned runner/test files and `git diff --check` — passed.
- The committed-source Task 1 tracer gate passed after commit `d6c74608`.

Task 2 first exposed a replay-harness defect: the child claimed extended game-info support without providing content metadata, and the core rejected a null-path load. The harness now supplies a real temporary `.gnmv` path plus the `GET_GAME_INFO_EXT` fields, with a compiled-child regression. Fresh report paths preserve earlier no-replace receipts. A second actual attempt reached the frontend but became inconclusive when sampled video stopped and foreground ownership was lost. The host preflights passed in the managed context; the earlier sandbox-false report remains untouched and is superseded for current routing.

The runner now samples only the owned RetroArch direct-child PID with `/bin/ps -o rss=,lstart= -p <owned_pid>` at a 250 ms target interval. It converts RSS KiB to bytes, binds samples to process start time to reject PID reuse, and records sample count, direct-child attribution, and the limitation that a sampled maximum can miss shorter peaks. This instrumentation was committed after the inconclusive actual run, so the current attempt still has no accepted memory measurement. Notification presentation remains unknown because logs alone cannot prove visible OSD presentation.

The post-08-08 source edits requiring current rights identity refresh are `tools/mvs/qualify_local_boot.py`, `tests/libretro/retroarch_smoke.py`, `tools/mvs/frontend_replay.py`, `tests/mvs/test_mvs_qualification.py`, `tests/libretro/test_retroarch_smoke.py`, and `tests/libretro/test_frontend_replay.py`. The prior public rights check remains valid for its recorded source; this summary does not refresh it.

## Tasks

| Task | Result | Notes |
|---|---|---|
| 08-06-01: Route existing scene runner through ZIP and bounded frontend oracle | Complete | Explicit manifest, actual ZIP content route, current identity binding, adapter callback evidence and negative controls are covered by public synthetic tests. |
| 08-06-02: Measure finite scene and notification through actual ZIP loading | Incomplete; GUIHOLD | Attempt timed out after foreground loss and may have been affected by user interaction. Scene/sound, notification presentation, valid retry/sentinels, and accepted actual memory evidence remain unknown. |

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

- `notification_outcome`, actual bad-BIOS presentation/retry/sentinel evidence, and accepted `memory_high_water` remain `unknown`. The new memory sampler has not been exercised in an accepted actual run; its report gate keeps acceptance incomplete without complete measurement metadata.

## Next Action

GUIHOLD is active until the user explicitly resumes GUI testing; no frontend, keyboard, mouse, or focus actions are allowed during the hold. Independent review and final non-GUI checks are finished; see 08-EXECUTION-VALIDATION.md. Before actual qualification, finish the same-run visible-notification/retry/sentinel observation producer identified by WR-02. If the user resumes GUI testing later, coordinate first, rerun managed host preflights, refresh current source/core/importer/frontend/configuration identities, and use only the already-accepted baseline pair. No BIOS/media action is needed. Plan 06 remains blocked/incomplete at 1/2 tasks, the plan counter stays 7/8, and Phase 08 remains incomplete with DEL-07 Pending.

## TDD Gate Compliance

Task 2 RED coverage for replay content negotiation and fresh no-replace receipt paths was committed in `d7a017a6`; the implementation and focused regressions passed in `aaf214a5`. Owned-child RSS sampling and memory-report validation have committed RED tests in `a4d52ceb` and `78f98212`; the focused host-child sampler, summary and report-gate tests passed with `6a098c3b`. No actual ZIP acceptance claim is made from these synthetic tests.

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

The measured `commits: 51` range begins at the persisted 08-06 plan ledger and includes later serialized 08-07/08-08 work; the table lists the fourteen 08-06 task commits.

## Self-Check: PASSED

The summary, scoped state/roadmap/requirements, and ignored local report/log files exist. The fourteen listed 08-06 task commits are ancestors of the current branch. The Phase 08 completion guard passes with the four covered requirements still incomplete and Plan 06 still blocked at 1/2 tasks.


## Final Non-GUI Review Follow-up

The final current-source rights audit and recurring frontend campaign passed at
`05e8211c`; the earlier six-file refresh request above is resolved for that
source. The current full smoke module passes 240 tests with its existing public
observation producer supplied. The sampler ownership repair `a5310b9e` preserves
the leader until cleanup and discards readback across exit; focused independent
code/security rechecks pass. Earlier failures remain preserved.

WR-02 is still unfinished implementation in 08-06-02: there is no supported
producer for a real visible-notification observation bound to the same
frontend/input/configuration evidence. The qualifier's unknown is honest, but
unpausing or rerunning alone cannot finish it. Actual scene/sound, notification,
retry/sentinel and memory acceptance remain unknown; GUIHOLD persists. Task 1
remains complete, Task 2 incomplete, plan status blocked and all covered
requirements unaccepted. See 08-REVIEW.md and 08-EXECUTION-VALIDATION.md.
