---
phase: retroarch-continuation-and-save-policies
fixed_at: 2026-10-28T01:02:13Z
review_path: .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/06-retroarch-continuation-and-save-policies/06-REVIEW.md
iteration: 1
findings_in_scope: 3
fixed: 3
skipped: 0
status: all_fixed
---

# Phase 06: Code Review Fix Report

**Fixed at:** 2026-10-28T01:02:13Z  
**Source review:** `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/06-retroarch-continuation-and-save-policies/06-REVIEW.md`  
**Iteration:** 1

**Summary:**
- Findings in scope: 3
- Fixed: 3
- Skipped: 0

## Fixed Issues

### CR-01: Shell injection in fresh-process test helper

**Files modified:** `tests/libretro/state_safety.c`, `tests/libretro/test_frontend_registration.py`  
**Commit:** `89252154`  
**Applied fix:** Replaced shell-backed `popen` with platform process APIs that pass the executable and argument vector directly, capture stdout through a pipe, check child exit status, and cap captured output and result-line size. Added an integration regression that launches through a symlink whose literal path contains shell command substitution and verifies the marker command does not run.

### WR-01: Documented private route does not build its required observed core

**Files modified:** `docs/testing.md`, `tests/fixture/rights-manifest.json`  
**Commits:** `54781ab7`, follow-up `61bfea85`  
**Applied fix:** Added explicit opt-in `owned-debug` configure and build commands for `glueyneo_libretro_observed` and `sdk_state_process` before the local private route in both owning documents. The first focused rereview found the duplicate command still incomplete; that failed review is preserved in `06-REVIEW-REPAIR.md`. The follow-up adds six omission controls covering both documents. Updated current phase fingerprints for the changed documentation, verifier and the CR-01 regression source. Independent `06-REVIEW-CLOSURE.md` closes all three original findings at `61bfea85`.

### WR-02: Phase provenance and frontend identity omit implementation and witness sources

**Files modified:** `tools/verify_sdk.py`, `tests/libretro/test_frontend_registration.py`, `tests/fixture/rights-manifest.json`  
**Commit:** `b3ddb9f2`  
**Applied fix:** Expanded the Phase 06 frontend provenance set from 13 to 20 sources, adding the implementation and assertion sources reviewed for this phase. Added a source-identity coverage invariant and mutation controls that omit each required source from both the manifest inventory and identity input list. Refreshed only the `frontend_continuation` fingerprints; Phase 07 global rights inventory status remains open.

## Verification

All checks ran in the main checkout because `workflow.use_worktrees` is `false`. The final frontend suite ran at commit `b3ddb9f2`; pre-existing unrelated planning-file changes were left untouched.

- `cmake --build build/owned-debug --target libretro_mvs_state_safety_test -j2` — passed.
- `ctest --test-dir build/owned-debug --output-on-failure -R '^libretro_mvs_state_rejection$'` — passed, 1/1.
- The shell-metacharacter symlink-path regression — passed; it is also included in frontend registration.
- `cmake --preset owned-debug -DGLUEYNEO_LIBRETRO_CONTINUATION_OBSERVATIONS=ON` — passed.
- `cmake --build --preset owned-debug --target glueyneo_libretro_observed sdk_state_process -j2` — passed.
- `python3 -m py_compile tools/verify_sdk.py tests/libretro/test_frontend_registration.py` and JSON parsing for `tests/fixture/rights-manifest.json` — passed.
- `python3 tests/libretro/test_frontend_registration.py --mode docs` — passed, 76 assertions across 5 documents and 10 mutation controls.
- `python3 tests/libretro/test_frontend_registration.py --mode provenance` — passed, 58 assertions across 20 source files and 26 mutation controls.
- `python3 tools/verify_sdk.py --suite frontend` — passed at `b3ddb9f2`: 9 CTests, 16 registration tests with 148 assertions, and 14 public export tests.

During development, the first direct regression invocation could not resolve its symlink target because the manually supplied build directory was relative. The regression now resolves the target path before creating the symlink and passed on rerun. The first provenance run after adding that regression correctly rejected its stale manifest fingerprint; the fingerprint was refreshed and subsequent provenance checks passed.

The process API was built and exercised on macOS arm64; the Windows `CreateProcess` branch was not run on this host. No private RetroArch GUI campaign was repeated for these process, documentation, or provenance repairs.

After the duplicate-command repair, the focused docs checks pass with 88 assertions and 16 mutation controls; provenance passes with 58 assertions across 20 sources and 26 mutation controls. The independent closure review is clean. The earlier 76-assertion docs result above remains the result of the first repair pass.

---

_Fixed: 2026-10-28T01:02:13Z_  
_Fixer: the agent (gsd-code-fixer)_  
_Iteration: 1_
