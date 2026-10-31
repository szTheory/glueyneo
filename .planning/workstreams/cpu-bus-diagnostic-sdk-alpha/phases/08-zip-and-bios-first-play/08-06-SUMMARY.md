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
  - Honest ignored incomplete report for the host-prelaunch blocker
affects: [08-07, 08-08]
tech-stack:
  added: []
  patterns: [current executable identity separate from frozen semantic references, fail-closed blocked report]
key-files:
  created: [.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-06-SUMMARY.md]
  modified: [tools/mvs/qualify_local_boot.py, tests/libretro/retroarch_smoke.py, tools/mvs/frontend_replay.py, tests/mvs/test_mvs_qualification.py, tests/libretro/test_retroarch_smoke.py, tests/libretro/test_frontend_replay.py]
decisions:
  - Keep frozen Phase 06/07 contracts as schedule and semantic references; bind current ZIP execution to current importer, source, core, frontend and configuration evidence.
  - Keep all six Phase 08 requirement rows Pending and all task acceptance claims incomplete while the actual frontend route is blocked before launch.
  - Do not retry a frontend launch until macOS event-posting authority and process enumeration both pass preflight; no further firmware is needed for this accepted baseline.
metrics:
  duration: 67m
  completed: 2026-10-30
  tasks: 1 of 2 complete; task 2 blocked
  files: 6
commits: 8
plan_head_before: b07bbd3afffb3c29786101daa100b4ccef226b20
plan_head_after: 6062222e96d4736d976daaa55d484948a0048bb8
actuals:
  tokens: 20970
  tasks: 1
  commits: 8
requirements-covered: [PLAY-01, LOAD-01, LOAD-03, LOAD-04]
requirements-completed: []
status: incomplete
---

# Phase 08 Plan 06: ZIP and BIOS first play Summary

**The public ZIP route and its synthetic evidence are complete; actual scene acceptance is blocked before frontend launch by host input authority and process visibility.**

## Outcome

Task 1 is complete. The existing finite scene runner accepts an explicit `zip` or `gnmv` route and an explicit two-file manifest. On the ZIP route, RetroArch receives the original game ZIP and an isolated copy of the explicit BIOS; normalized GNMV output remains a private comparison and replay reference. Route evidence binds the ZIP, BIOS, isolated system directory, adapter video callback witness, current source/core, frontend and configuration.

The actual Task 2 attempt is incomplete. The exact already-accepted Phase 06 baseline pair contains the pinned main BIOS, SM1 and zoom roles; this supersedes the planning-time missing-SM1 assumption for this attempt. The runner stopped before RetroArch or the game launched because macOS event-posting authority was unavailable and local process enumeration failed closed. The run produced zero observations/events and no owned child process. Do not request or acquire additional firmware, and do not retry until both host preconditions pass.

The ignored local report records `status: incomplete`, `blocked_stage: input`, and scene, sound, notification and memory evidence as unverified. The exact private identities and failure record remain only in ignored local files. Task 2 and Plan 06 remain incomplete; all six Phase 08 requirements remain Pending.

## Verification

- `python3 -B -m unittest discover -s tests/mvs -p test_mvs_qualification.py -v` — passed, 160 tests with 21 skips.
- `python3 -m unittest discover -s tests/libretro -p test_retroarch_smoke.py` — passed, 235 tests with 1 skip.
- `python3 -B -m unittest discover -s tests/libretro -p test_frontend_replay.py` — passed, 16 tests.
- `ctest --preset owned-debug -R '^mvs_callback_contract$' --output-on-failure --no-tests=error` — passed, 1/1.
- `ctest --preset owned-debug -R '^libretro_zip_adapter_contract$' --output-on-failure --no-tests=error` — passed, 1/1; synthetic ZIP content reached the real adapter callback route.
- `python3 -m py_compile` on the six owned runner/test files and `git diff --check` — passed.
- The committed-source Task 1 tracer gate passed after commit `d6c74608`.

The actual command was attempted with the explicit ZIP manifest and frozen scene/sound references. It returned `active_scene_frontend_incomplete` during the first audio acquisition. The first fault was `input`: `CGPreflightPostEventAccess` returned false; process enumeration was unavailable before launch. No frontend/game process started. The ignored host-blocker record is `build/phase08-06/phase08-host-blocker.json`; the ignored Phase 08 report is `local/qualification/phase08-zip.json`.

## Tasks

| Task | Result | Notes |
|---|---|---|
| 08-06-01: Route existing scene runner through ZIP and bounded frontend oracle | Complete | Explicit manifest, actual ZIP content route, current identity binding, adapter callback evidence and negative controls are covered by public synthetic tests. |
| 08-06-02: Measure finite scene and notification through actual ZIP loading | Blocked before launch | Host input authority and process enumeration failed preflight. Scene, sound, notification, retry, sentinels and memory high-water remain unverified. |

## Deviations from Plan

### Auto-fixed issues

1. **Unittest discovery used the production importer for synthetic archives.** Standalone MVS discovery now uses a separately compiled synthetic importer for synthetic fixtures while production rejection tests retain the production importer.
2. **The negative-control fixture expected a later zoom verdict despite main-BIOS identity rejection taking precedence.** Updated the asserted failure class to match the importer’s observed ordering.
3. **The sound bus fixture used an unmapped write, which is an intentional no-op.** Reworked it to test an unmapped read while retaining the separate write-fault test.
4. **ZIP execution compared the current importer to the historical Phase 06 executable hash.** ZIP now captures and rechecks the current importer identity; GNMV retains the historical contract binding. Audio-control receipts also revalidate the current ZIP importer.
5. **The frontend trace dropped its first failure stage and the ZIP runner wrote no report when audio acquisition stopped early.** Bounded local failure details and an ignored incomplete report now preserve the blocker. A report cannot say complete unless notification and positive measured memory evidence are present.

## Known Stubs

- `notification_outcome` and `memory_high_water` remain `unknown` until a host-enabled actual run measures them. The report gate keeps acceptance incomplete while either value is unknown.

## Next Action

The authorized Phase 08 executor can proceed with independent Plans 07 and 08. If Plan 06 is resumed after macOS event-posting authority and process enumeration are available, refresh current source/core/importer identities and rerun the exact ZIP command recorded in the ignored host-blocker file. No BIOS/media action is needed. Do not start a new frontend launch before both preconditions pass.

## Task Commits

1. `fcbc6654` — `test(08-06): add RED ZIP input-binding assertion`
2. `d6c74608` — `feat(08-06): route active scene through original ZIP`
3. `92db448d` — `test(08-06): bind ZIP runs to current importer`
4. `e16edc83` — `fix(08-06): bind ZIP runs to current importer`
5. `f51dd87a` — `test(08-06): retain the first frontend fault`
6. `ccc4c13f` — `fix(08-06): preserve first frontend failure stage`
7. `93c324bb` — `test(08-06): keep blocked ZIP evidence incomplete`
8. `6062222e` — `fix(08-06): retain blocked ZIP acceptance evidence`

## Self-Check: PASSED

The summary, scoped state/roadmap/requirements, and ignored local report/log files exist. All eight task commits are ancestors of the current branch. The Phase 08 completion guard passes with the four covered requirements still incomplete.
