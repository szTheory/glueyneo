---
phase: 06-retroarch-continuation-and-save-policies
reviewed: 2026-10-28T00:46:57Z
depth: standard
files_reviewed: 21
reviewed_commit: 3751585b87b1df9ed6d2dabd20dfd94bf5d64cfe
diff_base: 08c210924f757e35df2c7e77efe90660da1b231c
reviewed_file_manifest_sha256: 1324f05db0de053918f521b8cee7a1e3a80af9554100b9b0f2b0a4145902ed36
files_reviewed_list:
  - .github/workflows/ci.yml
  - CMakeLists.txt
  - docs/first-playable-build.md
  - docs/frontend-continuation.md
  - docs/native-save.md
  - docs/native-state.md
  - docs/testing.md
  - src/instance.c
  - src/libretro/libretro_core.c
  - src/sdk_private.h
  - tests/fixture/rights-manifest.json
  - tests/libretro/callback_harness.c
  - tests/libretro/frontend_observer_test.py
  - tests/libretro/retroarch_smoke.py
  - tests/libretro/state_safety.c
  - tests/libretro/test_frontend_registration.py
  - tests/libretro/test_frontend_replay.py
  - tests/libretro/test_retroarch_smoke.py
  - tests/sdk/state_process.c
  - tools/mvs/frontend_replay.py
  - tools/verify_sdk.py
findings:
  critical: 1
  warning: 2
  info: 0
  total: 3
status: issues_found
---

# Phase 06: Code Review Report

**Reviewed:** 2026-10-28T00:46:57Z  
**Depth:** standard  
**Files Reviewed:** 21  
**Status:** issues_found

## Summary

Reviewed the 21 phase-owned files at commit `3751585b87b1df9ed6d2dabd20dfd94bf5d64cfe`. The reviewed-file manifest SHA-256 is `1324f05db0de053918f521b8cee7a1e3a80af9554100b9b0f2b0a4145902ed36`. The review found a shell-injection vulnerability in the process-isolation test and two gaps affecting reproducibility and source-bound evidence.

## Narrative Findings (AI reviewer)

### Critical Issues

#### CR-01: Shell injection in fresh-process test helper

**Classification:** BLOCKER  
**File:** `tests/libretro/state_safety.c:1331-1335`

**Issue:** `safety_executable_path` comes from `argv[0]` and is interpolated into a command passed to `popen`/`_popen`. Double-quoting the path does not prevent shell expansion of `$()` or backticks, and an embedded quote can also break out of the quoted path. Running the state-safety test from a build or checkout path containing shell metacharacters can therefore execute attacker-chosen commands with the test runner's privileges.

**Fix:** Replace the shell command with a platform process API that accepts an executable path and an argument vector, while redirecting child stdout through a pipe. Keep the existing child exit-status check and bounded result-line parsing.

### Warnings

#### WR-01: Documented private route does not build its required observed core

**Classification:** WARNING  
**File:** `docs/testing.md:115-129`

**Issue:** The documented private RetroArch command requires `glueyneo_libretro_observed.dylib`, but the CMake option that creates this target defaults to `OFF` and the target is added only when the option is enabled (`CMakeLists.txt:51-52,268-293`). The documented `owned-debug` preset and recurring frontend suite do not enable that option, so a normal fresh build following the repository's standard instructions reaches the route with the required core absent.

**Fix:** Add the explicit local configure/build steps for the opt-in target before the command, for example configure `owned-debug` with `-DGLUEYNEO_LIBRETRO_CONTINUATION_OBSERVATIONS=ON`, then build `glueyneo_libretro_observed` and `sdk_state_process`. Keep the production/default build instructions separate so the private observer remains opt-in.

#### WR-02: Phase provenance and frontend identity omit changed implementation and witness sources

**Classification:** WARNING  
**File:** `tools/verify_sdk.py:108-115,125-136`

**Issue:** `FRONTEND_PHASE_SOURCE_FILES` and the matching manifest inventory (`tests/fixture/rights-manifest.json:560`) cover only 13 paths, omitting phase-changed C implementation and test sources. The runtime source identity is also incomplete: `FRONTEND_SOURCE_PATHS` omits `src/instance.c`, `src/sdk_private.h`, `tests/libretro/state_safety.c`, and `tests/sdk/state_process.c`, even though these affect the adapter's retained SRAM view, state-safety evidence, and independent native witness. Editing those files can leave the phase provenance checks and/or `frontend_source_identity()` unchanged, so a recorded passing result is not bound to all changed implementation and assertion sources.

**Fix:** Add every phase-owned implementation and assertion source that contributes to the frontend contract or its evidence to the expected provenance set and source-identity input list, refresh the matching manifest byte counts and digests, and add mutation controls proving omission of each required source is rejected.

---

_Reviewed: 2026-10-28T00:46:57Z_  
_Reviewer: the agent (gsd-code-reviewer)_  
_Depth: standard_
