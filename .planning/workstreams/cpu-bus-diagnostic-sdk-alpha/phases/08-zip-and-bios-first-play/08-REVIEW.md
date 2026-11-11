---
phase: 08-zip-and-bios-first-play
reviewed: 2026-11-11T04:50:57Z
depth: standard
files_reviewed: 63
files_reviewed_list:
  - .github/workflows/release.yml
  - CMakeLists.txt
  - CMakePresets.json
  - README.md
  - cmake/GlueyneoBuildIdentity.cmake
  - cmake/glueyneo_build_identity.h.in
  - docs/first-play.md
  - docs/frontend-continuation.md
  - docs/mvs-media.md
  - docs/native-save.md
  - docs/ownership-and-errors.md
  - docs/releasing.md
  - docs/rights-inventory.md
  - experiments/owned_cpu/cpu.c
  - src/host/mvs_archive.c
  - src/host/mvs_archive.h
  - src/libretro/glueyneo_libretro.info
  - src/libretro/libretro_core.c
  - tests/chips/check_ym2610.py
  - tests/chips/test_ym2610.c
  - tests/consumers/check_package.py
  - tests/consumers/test_check_package.py
  - tests/consumers/test_delivery_contract.py
  - tests/consumers/test_release_consumer.py
  - tests/fixture/rights-manifest.json
  - tests/libretro/callback_harness.c
  - tests/libretro/retroarch_smoke.py
  - tests/libretro/state_safety.c
  - tests/libretro/test_frontend_registration.py
  - tests/libretro/test_frontend_replay.py
  - tests/libretro/test_retroarch_smoke.py
  - tests/mvs/fuzz_import.c
  - tests/mvs/test_mvs.c
  - tests/mvs/test_mvs_qualification.py
  - tests/owned_cpu/ORACLE.md
  - tests/owned_cpu/test_semantics.c
  - tests/sdk/test_matrix_evidence.py
  - tests/workflow/fixtures/phase08-prohibitions-clean.json
  - tests/workflow/fixtures/phase08-prohibitions-violation.json
  - tests/workflow/phase08-prohibition-actual-zip.test.cjs
  - tests/workflow/phase08-prohibition-firmware.test.cjs
  - tests/workflow/phase08-prohibition-privacy.test.cjs
  - tests/workflow/phase08-prohibition-publication.test.cjs
  - tests/workflow/phase08-prohibition-scope.test.cjs
  - tests/workflow/test_build_identity.py
  - tests/workflow/test_ci_policy.py
  - tests/workflow/test_phase08_completion.py
  - tests/workflow/test_phase08_prohibitions.py
  - tests/workflow/test_public_content.py
  - tests/workflow/test_release_identity.py
  - tests/workflow/test_release_recovery.py
  - third_party/ymfm/NOTICE.md
  - third_party/ymfm/src/ymfm_ssg.cpp
  - tools/mvs/frontend_replay.py
  - tools/mvs/mvs_import.c
  - tools/mvs/qualify_local_boot.py
  - tools/public_content.py
  - tools/release_manifest.py
  - tools/release_state.py
  - tools/sdk_evidence.py
  - tools/verify_playable.py
  - tools/verify_sdk.py
  - tools/workflow/phase08_completion.py
findings:
  critical: 0
  warning: 0
  info: 0
  total: 0
  necessity: 0
status: clean
---

# Phase 08: Code Review Report

**Reviewed:** 2026-11-11T04:50:57Z
**Depth:** standard
**Files Reviewed:** 63
**Status:** clean

## Summary

The 63-path Phase 08 review and the prior dated clean review are retained. This dated supplement rechecks only the working-tree MVS archive probe optimization in `src/host/mvs_archive.c` and its importer regression. The prefilter preserves expansion/CRC errors and fixture-name, explicit identity, and SDK-hook identity precedence; production candidate selection remains outside the test-only branch. The previously reported test-registration warning is resolved. The orchestrator reports the focused candidate-bound and wrong-SHA controls pass; this reviewer did not run tests, builds, or benchmarks.

## Narrative Findings (AI reviewer)

No open findings.

### WR-01 (resolved): Profile-probe regression was absent from the recurring positive suite

**Original finding:** The regression at `tests/mvs/test_mvs_qualification.py:4571` had been registered only under the uninvoked `archive-mutation` mode. The CTest and `verify_sdk` routes run `--mode positive` for `mvs_import_contract`.
**Resolution:** The worktree removes the misplaced registration from `archive-mutation` and adds it exactly once inside the `positive` branch after the candidate-statistics test (`tests/mvs/test_mvs_qualification.py:9697-9707`). The test-name search confirms one definition and one positive-suite registration. The exact verifier denominator remains the outer named CTest inventory, so no `verify_sdk.py` change is needed. The orchestrator reports the focused candidate-bound and wrong-SHA controls passed in 1.629 seconds; this reviewer did not rerun them.

### Fixture-only follow-up — 2026-11-11

Reviewed the five-line `_exited_unreaped` mock in `Phase08RecoveryCliTests._run_ordinary_main` (`tests/mvs/test_mvs_qualification.py:1752-1756`). Its synthetic `FakeProcess` exposes explicit `returncode` state; the mock maps that state to running/exited without calling OS wait APIs on fake PIDs. The change is scoped to this fixture and leaves production lifecycle guards and assertions unchanged. The orchestrator reports all three recovery CLI controls passed; this reviewer did not rerun them. No new finding.

### Observer-fixture follow-up — 2026-11-11

Reviewed the added `return_value=False` mock around `test_visible_notification_reaches_report` (`tests/mvs/test_mvs_qualification.py:591-598`). The fixture's `OwnedProcess` is synthetic and its `poll()` reports it remains live; explicitly modeling `_exited_unreaped` as false lets the real observer path continue without asking the OS to wait on PID 731. Assertions and production code are unchanged. The orchestrator reports all 16 focused recovery CLI/observation tests pass; this reviewer did not rerun them. No new finding.

---

_Reviewed: 2026-11-11T04:50:57Z_
_Reviewer: the agent (gsd-code-reviewer)_
_Depth: standard_
