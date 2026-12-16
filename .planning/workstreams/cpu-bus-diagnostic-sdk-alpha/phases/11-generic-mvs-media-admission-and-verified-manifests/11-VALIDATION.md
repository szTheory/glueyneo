---
phase: "11"
slug: "generic-mvs-media-admission-and-verified-manifests"
status: validated
nyquist_compliant: true
wave_0_complete: true
created: "2026-12-14"
---

# Phase 11 — Validation Strategy

> Per-phase validation contract for feedback sampling during execution.

---

## Test Infrastructure

| Property | Value |
|----------|-------|
| **Framework** | CTest + CMake presets (`owned-debug-isolated`); Unity C tests |
| **Config file** | `CMakePresets.json` |
| **Quick run command** | `ctest --preset owned-debug-isolated -R '^(mvs_generic_profile_contract|mvs_media_contract|mvs_lb2_profile_contract)$' --output-on-failure --no-tests=error` |
| **Full suite command** | `ctest --preset owned-debug-isolated` |
| **Estimated runtime** | ~8 s quick; ~583 s full |

**Known pre-existing limit:** the full isolated suite currently has one failure, `libretro_frontend_registration`, because its expected CTest command hardcodes `build/owned-debug` while the isolated preset registers `build/owned-debug-isolated`. It passes under `ctest --preset owned-debug -R '^libretro_frontend_registration$'` (34 s). This is independent of Phase 11; all Phase 11 and MVS contract tests are green.

---

## Sampling Rate

- **After every task commit:** Run the quick run command
- **After every plan wave:** Run the full suite command
- **Before `/gsd-verify-work`:** Full suite must be green except the documented pre-existing `libretro_frontend_registration` preset mismatch
- **Max feedback latency:** 10 seconds (quick), 600 seconds (full)

---

## Per-Task Verification Map

| Task ID | Plan | Wave | Requirement | Threat Ref | Secure Behavior | Test Type | Automated Command | File Exists | Status |
|---------|------|------|-------------|------------|-----------------|-----------|-------------------|-------------|--------|
| 11-01-01 | 01 | 1 | MVS-01, MVS-02 | T-11-03 | Generic capacity limits and exact MSX/LB2 rejection stay enforced; state configuration remains V1 | integration | `ctest --preset owned-debug-isolated -R '^(mvs_generic_profile_contract\|mvs_media_contract\|mvs_lb2_profile_contract)$' --output-on-failure --no-tests=error` | ✅ | ✅ green |
| 11-01-02 | 01 | 1 | MVS-02 | T-11-03 | A rejected over-capacity replacement leaves the live machine and its work-RAM sentinel intact | integration | `ctest --preset owned-debug-isolated -R '^mvs_generic_profile_contract$' --output-on-failure --no-tests=error` | ✅ | ✅ green |
| 11-01-03 | 01 | 1 | MVS-01, MVS-02 | T-11-01, T-11-04 | Private real sets import to generic v3 with path-free evidence; import conflict/ambiguity paths stay fail-closed | integration | `ctest --preset owned-debug-isolated -R '^(mvs_import_contract\|mvs_lb2_import_contract\|mvs_import_max_horizon\|mvs_failure_diagnostics\|mvs_import_mutation)$' --output-on-failure --no-tests=error` plus the `build/phase11/` header/receipt check | ✅ | ✅ green |

*Status: ⬜ pending · ✅ green · ❌ red · ⚠️ flaky*

---

## Wave 0 Requirements

Existing infrastructure covers all phase requirements. No Wave 0 stubs or framework install were needed.

---

## Manual-Only Verifications

None. All Phase 11 behaviors have automated verification. The private real-set import is an automated local check; it is not a playable-route claim (Phases 12–13 own those).

---

## Validation Sign-Off

- [x] All tasks have `<automated>` verify or Wave 0 dependencies
- [x] Sampling continuity: no 3 consecutive tasks without automated verify
- [x] Wave 0 covers all MISSING references
- [x] No watch-mode flags
- [x] Feedback latency < 600s
- [x] `nyquist_compliant: true` set in frontmatter

**Approval:** approved 2026-12-14
