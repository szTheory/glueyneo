---
phase: 11-generic-mvs-media-admission-and-verified-manifests
plan: "01"
subsystem: mvs-media-admission
tags: [mvs, generic-profile, gnmv-v3, importer, ctest, regression, transactional-load]

requires:
  - phase: 10
    provides: shipped v0.3 ordinary ZIP play and libretro handoff
provides:
  - MVS-02 rejected-replacement live-machine preservation regression in mvs_generic_profile_contract
  - current public generic-profile and MSX/LB2 native contract evidence at commit a916c8b5
  - path-free private real-set import receipt for lresort, neobombe and lastblad under ignored build/phase11/
affects: [12, 13, 15]

actuals:
  tokens: 699
  tasks: 3
  commits: 1
  plan_head_before: a916c8b5903fbae160b04c44d46a37d00c1ce1ee
  plan_head_after: 6a36450e59305d613c36e4d9a52ddff55e756f63

tech-stack:
  added: []
  patterns:
    - "Generic v3 media contract stays additive; exact MSX/LB2 profiles are unchanged regression controls."
    - "Rejected replacement is proven transactional on a loaded machine via a work-RAM sentinel and save-RAM ownership identity."
    - "Private real-set evidence stays ignored, path-free and receipt-based; no new sweep harness."

key-files:
  created: []
  modified:
    - tests/mvs/test_mvs.c

key-decisions:
  - "The generic profile reuses the existing MSX V1 state configuration (value 2); only LB2 maps to 3, so no new persisted state identity is introduced."
  - "The MVS-02 preservation sentinel uses work RAM at 0x100000, not the plan's 0xd00000, because 0xd00000 is the guest-gated save-RAM window and a write there is a no-op until unlock."
  - "The three private game sets import through the established validated selected-BIOS input; the corpus neogeo.zip carries a 64 KiB 000-lo.lo and a non-matching sm1.sm1, which the selected importer correctly rejects."

patterns-established:
  - "Capacity-rejection tests load a valid image first, then assert full 64 KiB work-RAM invariance, save-RAM ownership and non-zero content invariance after every rejected replacement, and a positive valid-replacement control."

requirements-completed: [MVS-01, MVS-02]

coverage:
  - id: D1
    description: "Synthetic Last Resort, Neo Bomberman and The Last Blade archives normalize to GNMV v3 profile 0x47454e4d with the documented role sizes and load via gn_load_mvs_v3; a merged two-set archive returns GN_MVS_ARCHIVE_AMBIGUOUS with no output."
    requirement: MVS-01
    verification:
      - kind: integration
        ref: "ctest -R ^mvs_generic_profile_contract$ (mvs_test --generic-profile-contract)"
        status: pass
    human_judgment: false
  - id: D2
    description: "A loaded generic v3 machine survives every over-capacity replacement with GN_STATUS_INVALID_MEDIA: the 0x100000 work-RAM sentinel is unchanged and the live image still owns the same save-RAM view."
    requirement: MVS-02
    verification:
      - kind: integration
        ref: "ctest -R ^mvs_generic_profile_contract$ (preservation block in check_generic_capacity_rejection)"
        status: pass
    human_judgment: false
  - id: D3
    description: "Exact-size MSX and LB2 native profiles still normalize and load unchanged; their profile contract tests remain green."
    requirement: MVS-02
    verification:
      - kind: integration
        ref: "ctest -R '^(mvs_media_contract|mvs_lb2_profile_contract)$'"
        status: pass
    human_judgment: false
  - id: D4
    description: "The three private real archives import with the selected importer to generic v3 bundles with the documented role sizes, recorded in a path-free ignored receipt."
    requirement: MVS-01
    verification:
      - kind: other
        ref: "build/phase11 header+receipt check (python3 -I) and mvs_import_contract/mvs_lb2_import_contract/mvs_import_max_horizon/mvs_failure_diagnostics/mvs_import_mutation"
        status: pass
    human_judgment: false

duration: 6min
completed: 2026-12-14
status: complete
---

# Phase 11 Plan 01: Generic MVS media admission and verified manifests Summary

**Generic v3 admission re-verified end-to-end for lresort/neobombe/lastblad, the MVS-02 rejected-replacement preservation regression added, and a path-free private real-set receipt produced from the current tree.**

## Performance

- **Duration:** ~6 min
- **Started:** 2026-12-14T16:44:10Z
- **Completed:** 2026-12-14T16:50:03Z
- **Tasks:** 3/3
- **Files modified:** 1 tracked (`tests/mvs/test_mvs.c`); ignored evidence under `build/phase11/`

## Accomplishments

- Re-proved the public generic-profile slice on the current tree: three synthetic sets normalize to GNMV v3 profile `0x47454e4d`, merged two-set archives return `GN_MVS_ARCHIVE_AMBIGUOUS` with no output, and all capacity bounds reject with `GN_STATUS_INVALID_MEDIA`.
- Closed the one missing MVS-02 regression: `check_generic_capacity_rejection` now loads a valid generic image, plants a work-RAM sentinel, and proves the sentinel plus save-RAM ownership survive every rejected over-capacity replacement.
- Kept the exact-size MSX/LB2 native and import controls green.
- Imported the three private real sets through `mvs_importer --selected` to generic v3 bundles with the documented role sizes and wrote a path-free receipt under ignored `build/phase11/`.
- Confirmed `gn_mvs_state_configuration` in `src/instance.c` returns the existing V1 configuration value 2 for `GN_MVS_PROFILE_GENERIC`; no new persisted state identity was introduced.

## Task Commits

1. **Task 1: Prove the public generic-profile slice and MSX/LB2 native controls** - verification only, no source change (no commit).
2. **Task 2: Add the MVS-02 rejected-replacement preservation regression** - `6a36450e` (test).
3. **Task 3: Verify the three private real sets and import controls with a path-free receipt** - ignored evidence only, no tracked change (no commit).

**Plan metadata:** committed after this SUMMARY.

## Verification Evidence

| Step | Command | Result |
|---|---|---|
| Task 1 | `cmake --build --preset owned-debug-isolated --target mvs_test` + `ctest -R '^(mvs_generic_profile_contract\|mvs_media_contract\|mvs_lb2_profile_contract)$'` | 3/3 pass (7.35 s); direct run printed `MVS generic profile contract passed` |
| Task 2 | `cmake --build ... --target mvs_test` + `ctest -R '^mvs_generic_profile_contract$'` | pass (4.07 s); direct run printed `MVS generic profile contract passed` |
| Task 3 imports | `mvs_importer --selected` for lresort, neobombe, lastblad | exit 0 each; GNMV v3, profile `0x47454e4d`, 8 roles, documented sizes |
| Task 3 regressions | `ctest -R '^(mvs_import_contract\|mvs_lb2_import_contract\|mvs_import_max_horizon\|mvs_failure_diagnostics\|mvs_import_mutation)$'` | 5/5 pass (76.40 s) |
| Task 3 receipt | `python3 -I` header + receipt check | `phase11 private evidence ok` |

Commit under test: `a916c8b5903fbae160b04c44d46a37d00c1ce1ee` (task 2 changed only `tests/mvs/test_mvs.c`, which does not affect the importer binary).

Private normalized bundles and the path-free receipt are retained under ignored `build/phase11/` (`lresort.gnmv`, `neobombe.gnmv`, `lastblad.gnmv`, `generic-sets-receipt.json`); they are reproducible from the private corpus and are not committed.

## Files Created/Modified

- `tests/mvs/test_mvs.c` — `check_generic_capacity_rejection` now loads a valid generic set, asserts the loaded generic profile/configuration, plants work-RAM and unlocked save-RAM sentinels, snapshots the full 64 KiB work-RAM window, runs the over-capacity and MSX/LB2 rejection sweep, asserts full work-RAM plus save-RAM ownership/content invariance, and ends with a positive valid-replacement control.

## Decisions Made

- Generic profile maps to state configuration V1 (value 2), matching MSX; no new state identity.
- The preservation sentinel lives in work RAM at `0x100000`. The plan named `0xd00000`, but that is the save-RAM window whose writes are ignored until the guest unlocks it, so it cannot prove work-RAM preservation.
- The private game sets use the established validated selected-BIOS input, not `local/compat-corpus/neogeo.zip`, which carries a 64 KiB `000-lo.lo` and a non-matching `sm1.sm1`.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] Work-RAM sentinel address corrected from 0xd00000 to 0x100000**
- **Found during:** Task 2
- **Issue:** The plan specified a work-RAM sentinel at `0xd00000`, but `src/instance.c`/`src/mvs/mvs_bus.c` map `0xd00000` to the save-RAM window and discard writes unless the guest unlocks save RAM. The sentinel read back as 0, so the test did not prove work-RAM preservation.
- **Fix:** Used `0x100000`, the base of the 64 KiB MVS work-RAM window, for the write/read sentinel and after the rejection sweep.
- **Files modified:** `tests/mvs/test_mvs.c`
- **Verification:** `mvs_generic_profile_contract` passes and the sentinel survives the full rejection sweep.
- **Committed in:** `6a36450e`

**2. [Rule 3 - Blocking] Private selected imports used the validated selected BIOS input**
- **Found during:** Task 3
- **Issue:** `local/compat-corpus/neogeo.zip` contains a 64 KiB `000-lo.lo` (SHA-1 `2b1c7195…`) and `sm1.sm1` (SHA-1 `977387a7…`), which do not match the importer's required Y-zoom (`0x20000`, SHA-1 `5992277d…`) and audio-BIOS (`42f9d7dd…`) identities. Every selected import returned exit 13 (`board zoom lookup does not match the required MVS data`).
- **Fix:** Used the established validated selected-BIOS input (`local/roms/selected-bios-input.zip`, also mirrored under `local/selected-next/`), which carries the required 128 KiB zoom and matching `sm1.sm1`. The importer and its identity checks were not changed.
- **Files modified:** none tracked (private ignored inputs only)
- **Verification:** All three sets import with exit 0 and pass the GNMV header/role-size and receipt checks.
- **Committed in:** no tracked change (Task 3 is ignored evidence only)

---

**Total deviations:** 2 auto-fixed (1 bug, 1 blocking)
**Impact on plan:** Both fixes make the evidence actually prove the intended claims. No production source, profile limits, ABI or importer behavior changed.

## Issues Encountered

- The plan's `neogeo.zip` precondition did not match the selected importer's validated BIOS identities. Resolved by using the validated selected-BIOS input; the rejected corpus BIOS was not modified.
- TDD note: Task 2 is a regression addition over behavior already landed in `0c4e968f`. A RED state was not achievable without reverting production, which the plan forbids, so the test was written first and verified GREEN. This is test-only evidence completion, not new behavior.

## Review Hardening (2026-12-14)

Post-execution code review (`11-REVIEW.md`, iteration 2) raised five info-level test-strength findings. All were applied to `check_generic_capacity_rejection` without production changes:

- IN-01: the fixture region sizes are named (`valid_*`, `replacement_*`) and `valid_bytes` is derived from their maximum, so the shared source buffer can no longer be silently undersized; the comment now says "largest region in this fixture," not "largest valid role."
- IN-02: a positive valid-replacement control runs last (after the preservation assertions) and must return `GN_STATUS_OK`, proving the rejections are not a blanket refusal of every replacement.
- IN-03: the initial load now asserts `gn_state_compatibility_v1` reports `profile_id == GN_MVS_PROFILE_GENERIC` and `configuration_id == 2`.
- IN-04: save RAM is unlocked through the `0x3a001d` latch and a non-zero byte is planted at `0xd00000`, making the byte-for-byte save-RAM content snapshot meaningful.
- IN-05: the full 64 KiB work-RAM window is snapshotted and compared, not just the two endpoint bytes.

`11-01-PLAN.md` acceptance wording that still named the removed `gn_mvs_audio_capacity_v1` assertion and `0xd00000` work-RAM sentinel is annotated as superseded. Verification: `ctest --preset owned-debug-isolated -R '^(mvs_media_contract|mvs_lb2_profile_contract|mvs_generic_profile_contract)$'` — 3/3 pass (7.34 s).

## Known Stubs

None.

## Threat Flags

None — no new network, auth, file-access or schema surface. Private import evidence stays ignored, path-free and contains no archive/member names or hashes.

## User Setup Required

None — no external service configuration required.

## Next Phase Readiness

- MVS-01 and MVS-02 now have current evidence on the current tree, with the generic profile, ambiguity rejection, capacity rejection and no-mutation clause all proven.
- MSX and LB2 remain accepted controls for later regression phases.
- Phase 12 (Last Resort playable route) can build on the admitted generic bundles; `build/phase11/*.gnmv` is retained for possible reuse.
- Remaining gap: private real-set import used the validated selected BIOS rather than the corpus `neogeo.zip`; that corpus archive should not be treated as the selected BIOS input.

---
*Phase: 11-generic-mvs-media-admission-and-verified-manifests*
*Completed: 2026-12-14*

## Self-Check: PASSED
