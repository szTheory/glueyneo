---
phase: 11-generic-mvs-media-admission-and-verified-manifests
verified: 2026-12-14T18:07:23Z
status: passed
score: 7/7 must-haves verified
covered_files:
  - ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/11-generic-mvs-media-admission-and-verified-manifests/11-01-PLAN.md"
  - ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/11-generic-mvs-media-admission-and-verified-manifests/11-01-SUMMARY.md"
  - "include/glueyneo/glueyneo.h"
  - "src/host/mvs_archive.c"
  - "src/instance.c"
  - "tests/mvs/test_mvs.c"
  - "tools/mvs/mvs_import.c"
covered_digest: "v4:sha256:adc7be6baaa120846fc2b3c20b494eab15ed350e4b22de902a2042d0918a1b98"
behavior_unverified: 0
overrides_applied: 0
---

# Phase 11: Generic MVS media admission and verified manifests Verification Report

**Phase Goal:** Generic MVS media admission and verified manifests — admit variable-size program/sample/sprite roles within board capacities with exact BIOS/fixed/audio/zoom roles; verify manifests for Last Resort, Neo Bomberman and The Last Blade; reject ambiguity/conflicts without mutation; keep the selected MSX and LB2 profiles accepted.
**Verified:** 2026-12-14T18:07:23Z
**Status:** passed
**Re-verification:** No — initial verification

## Goal Achievement

### Observable Truths

| # | Truth | Status | Evidence |
| --- | --- | --- | --- |
| 1 | Variable-size program/sample/sprite roles are admitted within MVS board capacities while BIOS, fixed, audio-program, audio-BIOS and Y-zoom stay exact (MVS-01) | ✓ VERIFIED | `gn_mvs_region_size_valid` (`src/instance.c:79-109`) bounds generic program `1..0x500000` even, samples `1..0x1000000`, sprites `1..0x3000000`, and keeps exact `0x80000`/`0x20000`/`0x20000`/`0x20000`/`0x20000` roles; constants in `include/glueyneo/glueyneo.h:69-77`. Contract test passes. |
| 2 | Synthetic Last Resort, Neo Bomberman and The Last Blade archives normalize to GNMV v3 with `GN_MVS_PROFILE_GENERIC` and the documented role sizes, and `gn_load_mvs_v3` accepts each (MVS-01) | ✓ VERIFIED | `check_generic_set_zip_normalizes_and_loads` (`tests/mvs/test_mvs.c:479-526`) asserts version 3, profile `0x47454e4d`, 8 roles and exact sizes for `lresort`/`neobombe`/`lastblad` (`test_mvs.c:728-767`), then loads via `gn_load_mvs_v3`. `mvs_generic_profile_contract` passes and prints `MVS generic profile contract passed`. |
| 3 | A merged archive holding two complete verified sets returns `GN_MVS_ARCHIVE_AMBIGUOUS` with no output bytes, independent of ZIP order (MVS-02) | ✓ VERIFIED | `check_generic_profile_contract` merged `lresort`+`neobombe` asserts `AMBIGUOUS` and `bytes==NULL && size==0` (`test_mvs.c:769-798`). Order-independence is exercised both directions by `test_selected_merged_complete_profiles_reject_ambiguity_independent_of_order` (`tests/mvs/test_mvs_qualification.py:4655-4686`, loop `reverse in (False, True)`), part of passing `mvs_lb2_import_contract`. Resolver frees output and returns `IMPORT_AMBIGUOUS` (`src/host/mvs_archive.c:1645-1655`). |
| 4 | Over-capacity generic media rejects with `GN_STATUS_INVALID_MEDIA`, and a rejected replacement leaves the loaded image, full 64 KiB work RAM and save-RAM contents intact (MVS-02) | ✓ VERIFIED | `check_generic_capacity_rejection` (`test_mvs.c:560-726`) loads a valid generic image, snapshots all 32,768 work-RAM words plus save-RAM contents, sweeps `0x500002`/`0x100001`/`0` program, `0x1000001` samples, `0x3000001` sprites, then asserts full invariance and a positive valid-replacement control. Transactional build/commit: `gn_build_mvs_candidate` returns before touching `instance->image` (`src/instance.c:2885-3058`), commit only on OK (`3069-3081`). |
| 5 | Exact-size MSX and LB2 profiles still normalize and load unchanged, and their selected import contracts still pass (MVS-02) | ✓ VERIFIED | `mvs_media_contract` and `mvs_lb2_profile_contract` pass (3/3 contract run); `mvs_import_contract` and `mvs_lb2_import_contract` pass (5/5 import run). Test also re-asserts MSX/LB2 exact-size rejection (`test_mvs.c:669-677`). |
| 6 | The three private real archives import through `mvs_importer --selected` into generic v3 bundles with documented role sizes, recorded in a path-free ignored receipt (MVS-01) | ✓ VERIFIED | `build/phase11/generic-sets-receipt.json` lists `lresort`/`neobombe`/`lastblad` all `status: pass`, profile `0x47454e4d`, version 3, 8 roles with documented sizes; receipt is path-free; bundles parse to `GNMV` v3 with matching role sizes; receipt `importer_sha256` equals `shasum -a 256 build/owned-debug-isolated/mvs_importer` (`0c9a86cc…1683`). |
| 7 | The generic profile reuses the existing MSX V1 state configuration (value 2); no new persisted state identity is introduced | ✓ VERIFIED | `gn_mvs_state_configuration` returns `GN_STATE_MVS_CONFIGURATION_V1` (2) for every non-LB2 profile (`src/instance.c:60-67`); test asserts `configuration_id == 2u` on load and after the positive replacement control (`test_mvs.c:592-597,716-720`). |

**Score:** 7/7 truths verified (0 present, behavior-unverified)

### Deferred Items

None. The Last Blade playable route is deferred to later phases, but it is not a Phase 11 truth (this phase owns admission only).

### Advisory (New Scope, Unevidenced)

None.

### Required Artifacts

| Artifact | Expected | Status | Details |
| -------- | -------- | ------ | ------- |
| `tests/mvs/test_mvs.c` | Generic-profile contract and live-machine preservation regression | ✓ VERIFIED | Substantive synthetic ZIP fixtures, three-set normalization, merged ambiguity, capacity rejection, full work-RAM/save-RAM preservation, positive control. Registered as `mvs_generic_profile_contract` (`CMakeLists.txt:1032-1033`) and passes. |
| `src/host/mvs_archive.c` | Finite selected source tables and generic v3 normalization | ✓ VERIFIED | `selected_lresort_sources`/`selected_neobombe_sources`/`selected_lastblad_sources` (`:302-342`) and `expected_selected_size` (`:432-453`) match documented sizes; `selected_bundle_profile` maps all three to `GN_MVS_PROFILE_GENERIC` (`:414-422`); stable try order and ambiguity (`:1625-1656`). |
| `src/instance.c` | Generic role-size validation and transactional candidate replacement | ✓ VERIFIED | `gn_mvs_region_size_valid` (`:79-109`), `gn_build_mvs_candidate`/`gn_load_mvs_regions` reject before commit (`:2885-3081`). |
| `include/glueyneo/glueyneo.h` | `GN_MVS_PROFILE_GENERIC` public profile identifier | ✓ VERIFIED | `#define GN_MVS_PROFILE_GENERIC UINT32_C(0x47454e4d)` (`:35`); v3 loader declared (`:448-449`). |
| `tools/mvs/mvs_import.c` | `--selected` importer entry point used for private real-set verification | ✓ VERIFIED | `--selected` branch (`:145-160`) calls `mvs_import_selected_memory` (`:60-79`), which calls `gn_mvs_archive_normalize` and writes atomically. |

### Key Link Verification

| From | To | Via | Status | Details |
| ---- | -- | --- | ------ | ------- |
| `tools/mvs/mvs_import.c` | `src/host/mvs_archive.c` | `mvs_import_selected_memory` | ✓ WIRED | `mvs_import_selected_memory` builds a `GN_MVS_ARCHIVE_SELECTED` input and calls `gn_mvs_archive_normalize` (`mvs_import.c:66-77`). |
| `src/host/mvs_archive.c` | `src/instance.c` | Normalized GNMV v3 bundle and generic role sizes | ✓ WIRED | Contract test feeds `gn_mvs_archive_normalize` output into `gn_load_mvs_v3`; loader validates via `gn_mvs_region_size_valid`. |
| `tests/mvs/test_mvs.c` | `src/instance.c` | `gn_load_mvs_v3` generic capacity and preservation assertions | ✓ WIRED | `check_generic_capacity_rejection` drives `gn_load_mvs_v3` and reads state/bus/save-RAM through the private hooks; all assertions pass. |

### Data-Flow Trace (Level 4)

| Artifact | Data Variable | Source | Produces Real Data | Status |
| -------- | ------------- | ------ | ------------------ | ------ |
| `src/host/mvs_archive.c` normalization | `gn_mvs_archive_result.bytes/size` | Pinned `selected_*_sources` tables over real ZIP member bytes | Yes — real bundles parse to documented role sizes | ✓ FLOWING |
| `src/instance.c` candidate build | `candidate->mvs_regions[]` | Copied/transformed normalized region bytes | Yes — copied per role, word-swapped where required | ✓ FLOWING |
| `tests/mvs/test_mvs.c` fixtures | Synthetic ZIP payloads | `build_source_fixture_zip` builds real ZIP32 records with CRCs | Yes — test-only identity table; private receipt covers real pinned identities | ✓ FLOWING |

### Behavioral Spot-Checks

| Behavior | Command | Result | Status |
| -------- | ------- | ------ | ------ |
| Generic profile contract (three sets, ambiguity, capacity/preservation) | `ctest --preset owned-debug-isolated -R '^mvs_generic_profile_contract$'` | Passed (4.32 s); direct run prints `MVS generic profile contract passed` | ✓ PASS |
| MSX/LB2 native controls | `ctest --preset owned-debug-isolated -R '^(mvs_media_contract\|mvs_lb2_profile_contract)$'` | 2/2 pass | ✓ PASS |
| Import contract controls (incl. order-independent ambiguity) | `ctest --preset owned-debug-isolated -R '^(mvs_import_contract\|mvs_lb2_import_contract\|mvs_import_max_horizon\|mvs_failure_diagnostics\|mvs_import_mutation)$'` | 5/5 pass (78.80 s) | ✓ PASS |
| Private receipt and bundle headers | `python3 -I` header + receipt + path-free check | `phase11 private evidence ok` | ✓ PASS |
| Importer identity binding | `shasum -a 256 build/owned-debug-isolated/mvs_importer` vs receipt | Match `0c9a86cc…1683` | ✓ PASS |

The full configured suite was not re-run: its single known failure (`libretro_frontend_registration`, a hardcoded `build/owned-debug` preset mismatch) is pre-existing and independent of Phase 11. All Phase 11 and MVS contract tests are green.

### Probe Execution

No probe scripts are declared or implied by this phase. Step 7c: N/A.

### Requirements Coverage

| Requirement | Source Plan | Description | Status | Evidence |
| ----------- | ----------- | ----------- | ------ | -------- |
| MVS-01 | 11-01 | Generic variable-size profile admits program/sample/sprite within board capacities with exact BIOS/fixed/audio roles and verified manifests for Last Resort, Neo Bomberman, The Last Blade | ✓ SATISFIED | Truths 1, 2, 6; `REQUIREMENTS.md:12,42` |
| MVS-02 | 11-01 | Ambiguous, conflicting or out-of-capacity media reject without mutating the live machine; MSX and LB2 remain accepted | ✓ SATISFIED | Truths 3, 4, 5; `REQUIREMENTS.md:13,43` |

No orphaned requirements: only MVS-01 and MVS-02 map to Phase 11.

### Anti-Patterns Found

| File | Line | Pattern | Severity | Impact |
| ---- | ---- | ------- | -------- | ------ |
| — | — | None | — | No `TBD`/`FIXME`/`XXX` markers, empty implementations, or stub returns in the phase-modified `tests/mvs/test_mvs.c`; no production file was modified by this phase. |

### Human Verification Required

None. All Phase 11 behaviors have automated verification. Private real-set import is automated evidence; playable-route claims belong to Phases 12–13.

### Gaps Summary

No gaps. The generic admission contract, the three synthetic set manifests, merged-archive ambiguity (both ZIP orders), out-of-capacity rejection with live-machine preservation, the exact MSX/LB2 controls, and the path-free private real-set receipt are all present and pass on the current tree.

Two documented execution deviations do not affect the goal: (1) the preservation sentinel lives at work-RAM `0x100000` (with a separately unlocked `0xd00000` save-RAM byte) because `0xd00000` is the guest-gated save-RAM window; (2) the private imports used the validated selected-BIOS input rather than the corpus `neogeo.zip`, which the importer correctly rejects for a 64 KiB `000-lo.lo`/non-matching `sm1.sm1`; the admitted game identities are unchanged.

---

_Verified: 2026-12-14T18:07:23Z_
_Verifier: Claude (gsd-verifier)_
