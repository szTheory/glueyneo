---
phase: "12"
slug: "last-resort-playable-route"
status: draft
nyquist_compliant: false
wave_0_complete: false
created: "2026-12-14"
---

# Phase 12 — Validation Strategy

> Per-phase validation contract for feedback sampling during execution.

---

## Test Infrastructure

| Property | Value |
|----------|-------|
| **Framework** | CTest + Unity (C); unittest (Python) |
| **Config file** | `CMakePresets.json`; `.planning/config.json` |
| **Quick run command** | `ctest --preset owned-debug-isolated -R '^(owned_cpu_|mvs_generic_profile_contract\|mvs_media_contract)' --output-on-failure --no-tests=error` |
| **Full suite command** | `ctest --preset owned-debug-isolated` |
| **Estimated runtime** | ~10 s quick; ~600 s full |

---

## Sampling Rate

- **After every task commit:** Run the quick run command for the changed CPU form plus the native route.
- **After every plan wave:** Run the full suite command.
- **Before `/gsd-verify-work`:** Full suite must be green except the documented pre-existing `libretro_frontend_registration` isolated-preset mismatch.
- **Max feedback latency:** 10 seconds (quick), 600 seconds (full).

---

## Per-Task Verification Map

| Task ID | Plan | Wave | Requirement | Threat Ref | Secure Behavior | Test Type | Automated Command | File Exists | Status |
|---------|------|------|-------------|------------|-----------------|-----------|-------------------|-------------|--------|
| TBD | TBD | 1 | PLAY-03 | V5, T-12-01 | `CMP.W/L An,Dn` semantics (flags, operands, timing, neighbors) | unit | `ctest --preset owned-debug-isolated -R '^owned_cpu_cmp_.*an' --output-on-failure` | ❌ W0 | ⬜ pending |
| TBD | TBD | 1 | PLAY-03 | V5 | Native route clears the fault and advances past `0x9D42` | integration | `build/owned-debug-isolated/mvs_qualify build/phase11/lresort.gnmv --input-script coin@1,start@600 --active-frames 3600` | ✅ | ⬜ pending |
| TBD | TBD | 1 | PLAY-03 | V5, T-12-02 | `replay_route.py` reports a fault instead of crashing | unit | synthetic error-level log callback test | ❌ W0 | ⬜ pending |
| TBD | TBD | 2 | PLAY-03 | V5, T-12-03 | Actual RetroArch route reaches in-game with video + PCM | actual/gated | private Last Resort route driver | ❌ W0 | ⬜ pending |
| TBD | TBD | 2 | PLAY-03 | V5 | Generic bundle loads in the rebuilt observation Release core | integration | `replay_route.py replay` with a short schedule | ✅ after rebuild | ⬜ pending |

*Status: ⬜ pending · ✅ green · ❌ red · ⚠️ flaky*

---

## Wave 0 Requirements

- [ ] `tests/owned_cpu/test_semantics.c` — `CMP.W/L An,Dn` positive + neighbor tests.
- [ ] `experiments/owned_cpu/CMakeLists.txt` — named CTest entries for the new form.
- [ ] `experiments/owned_cpu/SUBSET.md`, `tests/owned_cpu/ORACLE.md`, `source-manifest.json`, `state-inventory.json` — subset/oracle/inventory updates.
- [ ] `tools/mvs/replay_route.py` — log-callback fix + focused regression.
- [ ] Last Resort actual-route driver + private manifest + schedule.
- [ ] Rebuild `build/local-frontend-observations-release` and `build/owned-release` from HEAD.

---

## Manual-Only Verifications

| Behavior | Requirement | Why Manual | Test Instructions |
|----------|-------------|------------|-------------------|
| Actual foreground RetroArch video/audio route | PLAY-03 | The host screen is locked; the foreground run waits for the user to unlock and confirm availability | Unlock the Mac, confirm it is available, then run the prepared bounded route command; inspect the receipt and captured frames/audio |

*The route itself is automated; only the host unlock/availability is manual.*

---

## Validation Sign-Off

- [ ] All tasks have `<automated>` verify or Wave 0 dependencies
- [ ] Sampling continuity: no 3 consecutive tasks without automated verify
- [ ] Wave 0 covers all MISSING references
- [ ] No watch-mode flags
- [ ] Feedback latency < 600s
- [ ] `nyquist_compliant: true` set in frontmatter

**Approval:** pending
