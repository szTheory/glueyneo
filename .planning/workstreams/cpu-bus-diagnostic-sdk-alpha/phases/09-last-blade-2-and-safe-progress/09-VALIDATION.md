---
phase: "09"
slug: "last-blade-2-and-safe-progress"
status: draft
nyquist_compliant: false
wave_0_complete: false
created: "2026-11-01"
---

# Phase 09 — Validation Strategy

> Per-phase validation contract for implementation feedback. Commands are planned, not run.

---

## Test Infrastructure

| Property | Value |
|----------|-------|
| **Framework** | CTest with Unity C tests and registered Python observers |
| **Config file** | `CMakeLists.txt`, `CMakePresets.json` |
| **Quick run command** | `cmake --preset owned-debug && cmake --build --preset owned-debug && ctest --preset owned-debug -R 'mvs_(media_contract|import_contract|import_mutation|board_cartridge|board_sound)|libretro_mvs_state_(contract|rejection)|libretro_mvs_retention|libretro_frontend_observer|sdk_state_(identity|process)' --output-on-failure --no-tests=error` |
| **Full suite command** | `cmake --preset owned-debug && cmake --build --preset owned-debug && ctest --preset owned-debug --output-on-failure --no-tests=error` |
| **Estimated runtime** | Not measured during planning. Record a representative filtered run before treating it as a quick feedback command. |

These are candidate commands derived from current CTest registration. They do not launch or inspect private media in this planning step. Keep actual RetroArch evidence local to the authorized phase work and out of public CI when it contains private-derived data.

---

## Sampling Rate

- **After every task commit:** Run the focused CTest command above, narrowed to the task's changed seams when practical.
- **After every plan wave:** Run the full owned-debug build and CTest command above.
- **Before `$gsd-verify-work`:** Run the full suite on the exact phase source revision.
- **Max feedback latency:** 30 seconds is a target, not a measurement; measure the first representative filtered run and adjust task sampling to observed cost.

---

## Per-Requirement Verification Map

The planner assigns concrete plan/task IDs and unique threat IDs. Keep every requirement below represented in those tasks; replace the requirement-level rows with the final task mapping when plans are written.

| Requirement | Plan / Wave / Task | Threat Ref | Secure Behavior | Test Type | Automated Command | File Exists | Status |
|-------------|--------------------|------------|-----------------|-----------|-------------------|-------------|--------|
| LOAD-02 | Assigned in PLAN.md | Per-plan threat register | Bound archive entries, expanded bytes, arithmetic and allocation; match by pinned member identity; reject ambiguous complete candidates without mutating a live machine. | Importer contract and mutation tests | `ctest --preset owned-debug -R 'mvs_(media_contract|import_contract|import_mutation)' --output-on-failure --no-tests=error` | Existing importer tests; LB2 fixtures and boundaries are Wave 0 | Pending |
| PLAY-02 | Assigned in PLAN.md | Per-plan threat register | Keep malformed or oversized media within checked limits; do not expose private paths or payload bytes in public diagnostics. | Synthetic guest tests plus local actual-RetroArch route | `ctest --preset owned-debug -R 'mvs_(boot_checkpoint|callback_contract|board_video|board_sound)|qualification_frontend_smoke' --output-on-failure --no-tests=error` | Existing harness; LB2 route and receipt coverage are Wave 0 | Pending |
| FRONT-04 | Assigned in PLAN.md | Per-plan threat register | Reject wrong-profile or incompatible states atomically; preserve distinct historical-SRAM and preserve-current-SRAM policies. | State contract, rejection, retention and process tests; local actual-RetroArch fresh-process witness | `ctest --preset owned-debug -R 'libretro_mvs_state_(contract|rejection)|libretro_mvs_retention|sdk_state_(continuation|process)' --output-on-failure --no-tests=error` | Existing MSX tests; LB2 continuation coverage is Wave 0 | Pending |
| STATE-05 | Assigned in PLAN.md | Per-plan threat register | Keep media, profile, configuration, state, replay, durable-save and public ABI identities separate; incompatible restore rejection leaves the live instance unchanged. | Identity and negative regression tests | `ctest --preset owned-debug -R 'mvs_media_contract|libretro_mvs_state_rejection|libretro_mvs_retention|sdk_state_identity|sdk_state_hostile' --output-on-failure --no-tests=error` | Existing coverage; LB2 identity and cross-profile cases are Wave 0 | Pending |

---

## Wave 0 Requirements

- [ ] Generate rights-safe normalized LB2 fixtures and profile validation/identity regressions.
- [ ] Add importer cases for verified renames, extra revisions, unique complete merged images, conflicting role candidates, competing complete images, expansion limits and allocation failure.
- [ ] Add native tests for profile-specific extents, bank edges/fallback, protection dispatch, sample bounds and deterministic match checkpoints.
- [ ] Add a private-media-excluding local RetroArch receipt path for the bounded route and fresh-process state comparison; keep private-derived receipts outside Git and public CI.
- [ ] Retain existing MSX/GNFX/GNMV, state, save and public ABI compatibility checks without rewriting accepted identities.

---

## Manual-Only Verifications

No separate manual-only verification is declared here. The required actual-RetroArch route should use the automated local harness where available; the exact commercial media and any private-derived receipt remain local and are not public test fixtures.

---

## Validation Sign-Off

- [ ] All plan tasks have an `<automated>` verify command or an explicit Wave 0 dependency.
- [ ] Sampling continuity: no three consecutive tasks without automated verification.
- [ ] Wave 0 covers every missing LB2 test reference.
- [ ] No watch-mode flags.
- [ ] Feedback latency measured against the 30-second target.
- [ ] Set `nyquist_compliant: true` only after validation gaps are closed.

**Approval:** Pending plan review and implementation validation.
