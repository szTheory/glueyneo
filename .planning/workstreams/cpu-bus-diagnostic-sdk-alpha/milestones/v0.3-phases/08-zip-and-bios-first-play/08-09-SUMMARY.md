---
phase: 08-zip-and-bios-first-play
plan: "09"
subsystem: frontend qualification
tags: [retroarch, zip, bios, recovery, python]
requires:
  - phase: 08-08
    provides: private ZIP qualification inputs, report paths, and bounded frontend observation contracts
provides:
  - Production default recovery services for the ordinary ZIP CLI
  - An owned two-child missing-SM1 and valid-ZIP recovery lifecycle
  - Same-run recovery report evidence validated by the shared fail-closed consumer
affects: [08-06-02, 08-11, 08-12, 08-13]
actuals:
  tokens: 39941
  tasks: 3
  commits: 18
tech-stack:
  added: []
  patterns: [lazy production factory after identity checks, per-child process ownership, bounded cleanup through shared liveness helpers]
key-files:
  created: [.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-09-SUMMARY.md]
  modified: [tests/libretro/retroarch_smoke.py, tests/libretro/test_retroarch_smoke.py, tools/mvs/qualify_local_boot.py, tests/mvs/test_mvs_qualification.py]
key-decisions:
  - "Keep the user-selected two-child recovery: reap the missing-SM1 child before launching the valid-BIOS child, under one fresh run nonce and with the same original ZIP."
  - "Keep actual 08-06-02 frontend acceptance under GUIHOLD; synthetic host tests establish producer behavior only."
requirements-covered: [LOAD-01, LOAD-03, LOAD-04, PLAY-01]
requirements-completed: []
coverage:
  - id: D1
    description: "Ordinary ZIP CLI constructs the production recovery factory and writes identity-bound two-child evidence through the real report path."
    requirement: LOAD-04
    verification:
      - kind: unit
        ref: "tests/mvs/test_mvs_qualification.py#Phase08RecoveryCliTests; tests/libretro/test_retroarch_smoke.py#Phase08RecoveryLifecycleTests"
        status: pass
    human_judgment: false
  - id: D2
    description: "Actual pinned frontend presentation, scene, sound, retry, sentinel, and memory acceptance in 08-06-02."
    verification: []
    human_judgment: true
    rationale: "GUIHOLD remains active. Synthetic process/window/capture doubles cannot establish actual frontend acceptance."
commits: 18
plan_head_before: cb78cac1d5910941153d3a44654777550ae6fb6d
plan_head_after: 637d8ae2439d983da26dcb696867e3c355392625
duration: 30min
completed: 2026-10-31
status: complete
---

# Phase 08 Plan 09: Owned ZIP recovery lifecycle summary

**The ordinary ZIP CLI now constructs a pinned, owned two-child recovery lifecycle and serializes its same-run evidence through the existing fail-closed validator.**

## Outcome

**Producer implementation: complete.** On the ordinary non-calibration ZIP acceptance route, the CLI lazily constructs recovery services after confirming current core/source, importer, frontend, and configuration identities. The private adapter creates a separate child configuration for the missing-SM1 and valid-BIOS system directories, registers each exact process immediately after spawn, captures the visible rejection only from the owned frontend window, then releases and reaps that child before starting a distinct valid retry with the original game ZIP. Retry evidence requires two increasing neutral adapter video callbacks from that child. The shared validator checks current run, input bytes, child/process-start identities, configuration, capture bytes, retry witness, and progress sentinels.

Process and observation limits remain bounded: at most 8192 child frames, a shared 120-second per-child launch/readiness window, a 12-second notification capture window, and bounded independent cleanup. Foreign processes are never selected for cleanup. The default factory and import path are inert; frontend launch, focus, capture, and key actions occur only through explicit callbacks.

**Actual acceptance: held and incomplete.** All new CLI/lifecycle tests use synthetic process, window, capture, clock, and input services. No RetroArch process, real focus/input, visible game presentation, sound, or RSS acceptance was tested. Existing task 08-06-02 remains the owner of actual acceptance and GUIHOLD remains active.

**Publication: pending.** This plan stages no release and makes no package or public-content claim. All six Phase 08 requirements remain Pending; this plan covers LOAD-01, LOAD-03, LOAD-04, and PLAY-01 without completing any requirement.

## Verification

- Task 03 exact six-case gate passed before and after the implementation commit, including both actual-`main()` CLI cases and all four owned-lifecycle fault controls.
- Retained Task 02 eight-case and Task 01 four-case gates passed. The six `Phase08ZipRouteTests` also passed.
- After the liveness repair, the combined `test_retroarch_smoke` and `test_mvs_qualification` modules passed: 420 tests, 0 failures, 0 errors, 22 skips, 168.822 seconds. The skips were the existing callback trace requiring `GLUEYNEO_MVS_OBSERVATION_TEST` and failure-driver cases requiring the configured CTest driver. The POSIX sanitizer-contract test ran on this macOS host; its Windows-only skip did not apply.
- `python3 -B -m py_compile` on the four plan code/test files and `git diff --check` passed.
- No GUI, frontend, OS input, or actual acceptance command was run.

The first full-module pass found `LeaderSweepTest.test_liveness_is_routed_through_the_non_reaping_helpers`: the new adapter had added direct `Popen.poll()`/`wait()` calls. They now route through `frontend_exited` and bounded `reap_frontend`; the complete module run passed afterward. This failed result is retained here rather than discarded.

## Task Commits

| Task | RED/test commit | Implementation commit |
|---|---|---|
| 08-09-01: Produce one visible missing-firmware observation through the real report path | `5a694b07` | `a0d7de49` |
| 08-09-02: Bind failed-load recovery and immutable sentinels to that same qualification run | `6c106df7` | `d17f8a01` |
| 08-09-03: Connect the ordinary CLI to an owned production two-child recovery lifecycle | `af8a9aed` | `637d8ae2` |

The persisted plan ledger measures 18 commits from `cb78cac1` through Task 03 commit `637d8ae2`; this measured range also contains the already-completed 08-10 and serialized 08-09 planning/checkpoint commits. The table lists the six 08-09 task commits specifically.

## Files Created/Modified

- `tests/libretro/retroarch_smoke.py` — owned child adapter, capture deadline handoff, and bounded process lifecycle.
- `tools/mvs/qualify_local_boot.py` — lazy identity-checked production factory and recovery report binding.
- `tests/libretro/test_retroarch_smoke.py` — synthetic production lifecycle and failure controls.
- `tests/mvs/test_mvs_qualification.py` — actual-CLI route and report regression, including observable child reaping.
- This summary records implementation, test evidence, and the held acceptance boundary.

## TDD Gate Compliance

Task 08-09-03 RED regressions were committed before implementation in `af8a9aed`; `gsd_run check tdd-red-evidence` recognized the expected missing-factory/lifecycle failures. GREEN passed all six named cases in the plan, with no skips, before and after `637d8ae2`. Tasks 08-09-01 and 08-09-02 were preserved as committed and were not replayed.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] Routed owned-process liveness and cleanup through shared helpers**
- **Found during:** Task 08-09-03 full-module verification.
- **Issue:** Direct `Popen.poll()`/`wait()` calls violated the existing non-reaping leader-sweep contract and failed its source gate.
- **Fix:** Replaced adapter liveness checks with `frontend_exited` and the bounded fallback with `reap_frontend`.
- **Files modified:** `tests/libretro/retroarch_smoke.py`.
- **Verification:** Both affected full modules passed 420 tests with 22 documented skips.
- **Committed in:** `637d8ae2`.

The CLI test's injected reaper was also made observable in its event stream so the regression asserts completed reaping before retry launch; this was test instrumentation for the planned ownership assertion.

**Total deviations:** 1 auto-fixed bug; 1 planned test-instrumentation adjustment.
**Impact on plan:** The repair keeps process ownership aligned with the existing helper contract; no new runtime dependency or acceptance scope was added.

## Held Actual Acceptance and Next Command

The original actual task remains 08-06-02. When GUIHOLD is explicitly lifted, retain its 3600-active-frame schedule, 202752 frame clocks, and existing per-boot 120-second ceiling. Use a fresh ignored report path for every attempt; do not reuse the old no-replace receipt. The command has not been run by this plan:

```sh
python3 -m unittest discover -s tests/libretro -p test_frontend_replay.py && python3 tools/mvs/qualify_local_boot.py --active-scene frontend --scene-contract local/qualification/phase06-contract.json --sound-contract local/qualification/phase07-sound-contract.json --content-route zip --zip-input-manifest local/qualification/phase08-inputs.json --report local/qualification/phase08-zip-resume-<fresh-unique>.json
```

This report describes the 08-09 plan only. Phase 08 remains incomplete because actual 08-06-02 acceptance is held, and plans 08-11 through 08-13 still need execution. The next GSD command is `$gsd-execute-phase 08 --gaps-only --ws cpu-bus-diagnostic-sdk-alpha`; it continues the remaining non-GUI Phase 08 gap plans without clearing GUIHOLD.

## User Setup Required

None for the non-GUI implementation tests. Actual frontend evidence still requires the separate existing GUIHOLD boundary to be explicitly resumed.

## Performance

- **Started:** 2026-10-31T15:19:57Z
- **Completed:** 2026-10-31T15:49:46Z
- **Duration:** 30 minutes (rounded from elapsed wall time)
- **Tasks:** 3 completed
- **Code/test files changed:** 4

## Self-Check: PASSED

- Summary, scoped STATE.md, ROADMAP.md, and REQUIREMENTS.md exist on disk.
- All six 08-09 task commits are ancestors of the current implementation HEAD.
- Fresh scoped GSD initialization reads this summary and identifies Plans 08-11 through 08-13 as the next runnable plans.
- Phase 08 completion reconciliation passes with coverage for LOAD-01, LOAD-03, LOAD-04, and PLAY-01 and no requirements completed; all six Phase 08 requirements remain Pending.
- `git diff --check` passes for the summary and scoped state/roadmap changes.

---
*Phase: 08-zip-and-bios-first-play*
*Completed: 2026-10-31*
