---
phase: 06-retroarch-continuation-and-save-policies
reviewed: 2026-10-28T01:04:50Z
depth: standard
files_reviewed: 5
reviewed_commit: b3ddb9f2e6c0b32e9c0bb64d42c7a82d64c74cd4
diff_base: 9ccb0a72
reviewed_file_manifest_sha256: 55cd0fbcb3df69280f1cc12be7395436b587b7af83a0991d1cbb764b469a2213
files_reviewed_list:
  - docs/testing.md
  - tests/fixture/rights-manifest.json
  - tests/libretro/state_safety.c
  - tests/libretro/test_frontend_registration.py
  - tools/verify_sdk.py
original_findings:
  CR-01: closed
  WR-01: open
  WR-02: closed
findings:
  critical: 0
  warning: 1
  info: 0
  total: 1
status: issues_found
---

# Phase 06: Repair Review Report

**Reviewed:** 2026-10-28T01:04:50Z  
**Diff:** `9ccb0a72..b3ddb9f2e6c0b32e9c0bb64d42c7a82d64c74cd4`  
**Files Reviewed:** 5  
**Verdict:** issues_found — original WR-01 remains open in a duplicate contract command.

The five repair files were reviewed at the current committed bytes. Their ordered path-and-content manifest SHA-256 is `55cd0fbcb3df69280f1cc12be7395436b587b7af83a0991d1cbb764b469a2213`.

## Original Finding Closure

| Original finding | Verdict | Evidence |
|---|---|---|
| CR-01: Shell injection in fresh-process test helper | Closed | `state_safety.c` now starts the executable directly with an argument vector, captures child output over a pipe, caps it at 65,536 bytes, checks the exit status, and cleans up pipe/process handles on failures. The POSIX symlink-path regression uses a literal `$(touch${IFS}shell-injected)` executable path. It passed within the 16-test registration run. The Windows `CreateProcessA` branch was inspected but was not executed on this macOS host. |
| WR-01: Private route omits the observed-core build prerequisite | Open | `docs/testing.md` now documents the opt-in configure/build commands, but the same private-route command remains in `docs/frontend-continuation.md:123-136` without those steps or a link to them. Following that owning contract from a standard build still leaves the required observed core unbuilt. |
| WR-02: Phase provenance and frontend identity omit changed sources | Closed | The provenance set now contains 20 phase sources; all 20 are included in the runtime identity set by an explicit missing-source invariant. Each source has a matching manifest fingerprint, and mutation controls remove every required identity and provenance source. The focused provenance run passed with 58 assertions and 26 mutation controls. |

## Narrative Findings (AI reviewer)

### Warnings

#### WR-01: Owning continuation contract still omits the observed-core build prerequisite

**Classification:** WARNING  
**File:** `docs/frontend-continuation.md:123-136`

**Issue:** This duplicate local command requires `build/owned-debug/glueyneo_libretro_observed.dylib`, while `GLUEYNEO_LIBRETRO_CONTINUATION_OBSERVATIONS` defaults to `OFF` and CMake creates that target only when the option is enabled (`CMakeLists.txt:51-52,268-293`). The fix added the prerequisite to `docs/testing.md`, but the owning continuation contract does not reference that setup. A reader following this contract's command from a fresh standard build still reaches the private route without the required observed core.

**Fix:** Add the same opt-in configure/build instructions before this command, or replace the duplicate command with a direct link to the complete local route in `docs/testing.md`.

## Focused Verification

- `python3 tests/libretro/test_frontend_registration.py --build-dir build/owned-debug --mode registration` — passed, 16 tests and 148 assertions, including the malicious executable-path regression.
- `python3 tests/libretro/test_frontend_registration.py --build-dir build/owned-debug --mode docs` — passed, 76 assertions across 5 documents and 10 mutation controls.
- `python3 tests/libretro/test_frontend_registration.py --build-dir build/owned-debug --mode provenance` — passed, 58 assertions across 20 sources and 26 mutation controls.
- No private RetroArch GUI campaign was run. The Windows process branch was reviewed statically but not executed on this host.

---

_Reviewed: 2026-10-28T01:04:50Z_  
_Reviewer: the agent (gsd-code-reviewer)_  
_Depth: standard_
