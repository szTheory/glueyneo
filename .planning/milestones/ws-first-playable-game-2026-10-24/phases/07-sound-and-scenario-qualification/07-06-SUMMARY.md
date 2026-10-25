---
phase: 07-sound-and-scenario-qualification
plan: "06"
subsystem: audio
tags: [C17, installed-consumer, headless, CTest, PCM, fuzz, sanitizers, developer-efficiency]
requires: [07-02, 07-03]
provides:
  - Relocated installed C sound consumers with exact current-native PCM/video transfer checks
  - Bounded original-fixture native call corpus with successful and rejected call denominators
  - Explicit committed-source public headless verification and existing CI coverage
  - Repaired cold-build scratch, documentation staging and installed chip-linkage assumptions
affects: [07-05, 07-07]
actuals:
  tokens: 14190
  tasks: 2
  commits: 9
plan_head_before: 1fedeb06
plan_head_after: 727c60fb
tech-stack:
  added: []
  patterns:
    - Public headless development and device qualification have separate results and schedules
    - CTest fixture setup supplies an explicit fresh in-tree comparison stream
key-files:
  created: [tests/consumers/sound_consumer.c]
  modified:
    - CMakeLists.txt
    - tests/consumers/CMakeLists.txt
    - tests/consumers/check_package.py
    - tests/consumers/test_playable_install.py
    - tests/mvs/fuzz_import.c
    - tests/mvs/test_mvs_qualification.py
    - tests/chips/check_ym2610.py
    - tests/sdk/test_matrix_evidence.py
    - tests/tools/test_verify_playable.py
    - tools/verify_playable.py
    - tools/verify_sdk.py
    - tools/sdk_evidence.py
    - experiments/owned_cpu/source-manifest.json
key-decisions:
  - Remove the administrative desktop dependency from public native/package work; final reconciliation still joins both plans.
  - Explicit --clean --headless retains public integration checks and marks frontend/device acquisition not-run.
  - Preserve exact current inventories and process exit codes rather than accepting an arbitrary positive output marker.
requirements-completed: []
requirements-contributed: [API-06, SND-03, QUAL-01, QUAL-04]
coverage:
  - id: D1
    description: Relocated static/shared C17 sound consumers check original tone, fire omission, release and exact four-frame PCM/video transfer against a fresh native reference.
    requirement: QUAL-01
    verification:
      - kind: integration
        ref: "sdk_sound_reference; sdk_package_consumers_static; sdk_package_consumers_shared; public_sound_fixture; libretro_audio_contract"
        status: pass
    human_judgment: false
  - id: D2
    description: Bounded native calls prove successful output before mutations, mutation-free rejection continuation, guards, reset/reload and discard recovery.
    requirement: QUAL-01
    verification:
      - kind: integration
        ref: "mvs_audio_call_corpus: 32 successful and 14 rejected frame calls; mvs_import_fuzz_corpus retained"
        status: pass
      - kind: integration
        ref: "ctest --preset sdk-asan-ubsan -R '^(mvs_audio_call_corpus|mvs_import_fuzz_corpus)$': 2/2"
        status: pass
    human_judgment: false
  - id: D3
    description: Committed-source public integration executes headlessly without turning absent device evidence into a pass.
    requirement: QUAL-04
    verification:
      - kind: e2e
        ref: "python3 tools/verify_playable.py --clean --headless at 727c60fb: pass; public CTest61/61; frontend not-run"
        status: pass
      - kind: unit
        ref: "MainErrorPathTest.test_explicit_headless_clean_reaches_snapshot_without_frontend_acquisition"
        status: pass
    human_judgment: false
  - id: D4
    description: Existing SDK matrix/fuzz/sanitizer routes include original sound assertions and reject empty call coverage or unavailable sanitizer substitution.
    requirement: QUAL-01
    verification:
      - kind: unit
        ref: "tests/sdk/test_matrix_evidence.py MvsLaneTests: 10/10"
        status: pass
      - kind: integration
        ref: "existing CI collector paths: native corpus2/2 and installed consumer inventory3/3"
        status: pass
    human_judgment: false
duration: 24min
completed: 2026-10-24
status: complete
---

# Plan07-06: Public sound delivery and headless integration

A real installed C17 consumer exercises the original sound guest through the
ordinary API in relocated static/shared packages. Public development no longer
waits for shared-desktop availability. This completes this plan, not Phase07.

## Performance and scope

- Started: 2026-10-24T16:58:33-04:00; completed2026-10-24; approximately 24minutes.
- Tasks2/2;17 changed files including planning/development notes; No dependency
  was added; owned runtime behavior and public ABI are unchanged.
- Current owned-debug full CTest:79/79,151.54seconds.
- Current committed-source full public CTest:61/61,127.753seconds; the sequential
  clean-run lane timings total148.35seconds. These are local observations, not
  emulator FPS improvements, a portable benchmark or hosted runner-minutes.
- No RetroArch window, audio playback or new physical device observation ran.

## Accomplishments

- The consumer uses only the installed public header/Glueyneo::glueyneo target.
  The original fixture recipe is staged explicitly, independently of hidden root
  build state. Its ordinary query/frame path checks format/rate/capacity/counts,
  expected pixels, source-derived tone period, same-frame fire omission and
  released tone. Four action frames serialize explicit lengths/clocks, video
  and little-endian PCM. Static/shared relocated bytes match the fresh in-tree
  trace exactly. Existing C/C++ diagnostic consumers and shared export checks
  remain intact; the real native/libretro callback contract passes too.
- The native call corpus retains all existing import mutations. It first proves
  nonzero matched output, then exercises14 rejected requests and32 successful
  calls across guards, same-state continuation, reset, unload/reload and discard.
  ASan/UBSan corpora pass2/2 in10.46seconds after the final CTest exit-gate repair.
- `--clean --headless` uses an immutable committed-source snapshot, builds and
  installs static/shared packages, runs real sound consumers, full public CTest
  and chip/source/linkage gates. Its receipt states
  `qualification_scope=public-core-headless` and `retroarch_smoke.status=not-run`.
  Frontend evidence publication remains unavailable from this result.
- Existing CI jobs use the expanded SDK entrypoints; no new jobs or duplicated
  frontend lane were added. Exact MVS inventory is16 tests; package consumers
  include their reference fixture,3 tests. Real local collector invocations pass.
  The sanitizer corpus requires the ASan lane itself to have passed; unsupported
  runtime status retains its reason and executes zero native corpus cases.

## Task commits

1. Installed consumer tracer: RED `920e3c56`, GREEN `846cfe14`.
2. Public corpus/CI/headless integration: RED `9e683e67`, `7a51b5b6`, `17def3c3`,
   `4a17657d`; GREEN `6c478be8`; cold-build repairs `8c8ae943`, `727c60fb`.

The first native-collector RED invocation failed module discovery (`controls`);
it was not treated as behavioral evidence. A corrected probe of the committed
pre-implementation module reproduced the missing collector. Current focused
regressions pass. Other RED failures were the missing installed sound source,
unsupported native-call mode, missing headless mode and missing sanitizer gate.

## Preserved failures and repairs

- Initial owned-debug integration passed77/79 and failed both staged documentation
  builds because their source copy list omitted the new consumer/recipe. The
  two repaired cases pass2/2 in5.47seconds; final full suite passes79/79.
- First clean snapshot failed two synthetic MVS tests that assumed an ignored
  scratch directory existed. Each now creates its own workspace; focused2/2
  passes and subsequent clean public CTest passes61/61.
- The next clean run passed all61 public tests, then failed a stale installed
  chip-consumer gate expecting5 tests while the canonical direct lane already
  requires8. The installed path now requires8/0/0 plus every named PASS, and
  exact12 current exports instead of the stale10-symbol count. Static/shared
  actual installed checks pass. This strengthens inventory agreement; no
  runtime threshold, golden, source pin or hardware criterion was relaxed.
- CTest's `PASS_REGULAR_EXPRESSION` ignores nonzero process exit codes, as the
  installed CMake property documentation states. Removed it from the corpus;
  the executable and CI collector enforce positive counts while nonzero exits
  remain failures. Fresh ordinary corpus/inventory checks pass3/3; ASan2/2.
- Raw logs, both failed clean receipts and their complete temporary run trees
  remain ignored under build/. No failure was deleted or reclassified as pass.

## Deviations from plan

1. **Rule3 blocker:** the user-requested recovery corrected the false Plan05→06
   dependency. Plan06 depends on completed02/03 in Wave4 alongside05. Plan07
   joins05/06. Installed plan structures and DAG readiness validate the change.
2. **Rule3 blocker:** the old clean command required a frontend argument. Added
   explicit headless scope to the existing entrypoint and reconciled the plan
   command; full public checks remain, device checks stay not-run.
3. **Rules1/3 integration repairs:** corrected documentation staging, fresh-test
   scratch assumptions, exact CI inventory and stale installed chip gates.
   Refreshed only the owned CPU manifest's root CMake digest for intentional
   test wiring; CPU runtime/state inventory and admission criteria are unchanged.

## Independent review and limits

A separate read-only reviewer found a missing pre-mutation successful output
check and the stale CI expected inventory. Re-review found aggregate sanitizer
pass could include unsupported ASan. All three were repaired with focused
regressions and re-reviewed; final narrow review of linkage/exit-gate
repairs has no blocking finding. This is a scoped implementation review, not the
later whole-phase security/verifier verdict.

All data is from the original public fixture. Native/installed/reference-emulator
agreement is correlated evidence; stronger signal controls retain their documented
fixture/source ancestry. Only this local macOS configuration was exercised here.
Hosted platform results and runner-minutes remain unmeasured. Private title,
physical audibility, recognizable music/fire, SND-04 and QUAL-02 remain outside
this plan's proof. All six phase requirements remain Pending for final assessment.

## Next work and self-check

Plan06 is2/2 complete. Plans01–04 and06 are complete: Phase07 remains5/7.
Plan05 is1/2 with actual frontend controls/final affected integration pending
shared-desktop availability; Plan07 remains behind both05/06. No named UAT,
shipping, release, phase completion or next phase started. The next continuation
is `$gsd-execute-phase 07 --ws first-playable-game`; use the existing bounded
control mode when the desktop is available, not another harness-expansion loop.

## Self-Check: PASSED

The consumer source exists, production commits are on this branch, the current
committed-source headless check exits0, owned-debug passes79/79, focused
ASan/UBSan passes2/2, both installed examples pass, and independent repair review
is clear. This file records plan completion only.
