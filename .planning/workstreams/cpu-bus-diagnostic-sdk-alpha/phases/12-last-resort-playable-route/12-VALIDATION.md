---
phase: "12"
slug: "last-resort-playable-route"
status: validated
nyquist_compliant: true
wave_0_complete: true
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
| **Quick run command** | `ctest --preset owned-debug-isolated -R 'owned_cpu_cmp_|mvs_replay_route|mvs_qualify_local_lastresort' --output-on-failure --no-tests=error` |
| **Full suite command** | `ctest --preset owned-debug-isolated` |
| **Estimated runtime** | ~1 s quick; ~600 s full |

---

## Sampling Rate

- **After every task commit:** Run the quick run command for the changed CPU form plus the driver/replay tests.
- **After every plan wave:** Run the full suite command.
- **Before `/gsd-verify-work`:** Full suite must be green except the documented pre-existing `qualification_runner` ProcessGroupTest failures and the isolated-preset `libretro_frontend_registration` path mismatch.
- **Max feedback latency:** 10 seconds (quick), 600 seconds (full).

---

## Per-Task Verification Map

| Task ID | Plan | Wave | Requirement | Threat Ref | Secure Behavior | Test Type | Automated Command | File Exists | Status |
|---------|------|------|-------------|------------|-----------------|-----------|-------------------|-------------|--------|
| 12-01-01 | 01 | 1 | PLAY-03 | V5, T-12-01 | `CMP.W/L An,Dn` semantics (flags, operands, timing, neighbors) | unit | `ctest --test-dir build/owned-debug-isolated -R 'owned_cpu_cmp_(word|long)_an_to_dn|owned_cpu_cmp_an_direct_neighbors' --output-on-failure` | ✅ | ✅ green |
| 12-01-02 | 01 | 1 | PLAY-03 | V5 | Native route clears the fault and advances past `0x9D42`; first-fault ledger preserved | integration | `build/phase12/native-route-final.json` (`status: active_frames_completed`, `start_observed: true`, 3600 frames) | ✅ | ✅ green |
| 12-01-03 | 01 | 1 | PLAY-03 | V5, T-12-02 | Full owned CPU suite plus subset/oracle/inventory consistency | integration | `ctest --test-dir build/owned-debug -R '^owned_cpu_' --output-on-failure` and `owned_cpu_inventory_check` | ✅ | ✅ green |
| 12-02-01 | 02 | 2 | PLAY-03 | V5, T-12-03 | `replay_route.py` reports a fault instead of crashing; rebuilt observation core replays the generic bundle | unit + integration | `ctest --test-dir build/owned-debug-isolated -R '^mvs_replay_route$'` | ✅ | ✅ green |
| 12-02-02 | 02 | 2 | PLAY-03 | V5, T-12-03, T-12-04 | Generic GNMV route admission and bounded driver unit tests | unit | `ctest --test-dir build/owned-debug-isolated -R '^mvs_qualify_local_lastresort$'` (42 tests) | ✅ | ✅ green |
| 12-02-03 | 02 | 2 | PLAY-03 | V5, T-12-04 | Deterministic 1801-mask replay reaches schedule-end with no fault | integration | `python3 tools/mvs/replay_route.py replay ...` receipt `build/phase12/lresort-replay.json` | ✅ | ✅ green |
| 12-03-01 | 03 | 3 | PLAY-03 | T-12-06 | Host unlock/availability confirmed before launch | manual/gated | user confirmation + `build/phase12/host-readiness.json` | ✅ | ✅ green |
| 12-03-02 | 03 | 3 | PLAY-03 | V5, T-12-06..09 | Actual RetroArch route reaches in-game with video + PCM | actual/gated | `python3 tools/mvs/qualify_local_lastresort.py run --ready ...` receipt `status: pass` | ✅ | ✅ green |
| 12-03-03 | 03 | 3 | PLAY-03 | V5, T-12-04 | Actual and replay receipts share schedule/core/content identities | integration | `build/phase12/lastresort-evidence-summary.json` (`status: pass`) | ✅ | ✅ green |

*Status: ⬜ pending · ✅ green · ❌ red · ⚠️ flaky*

---

## Wave 0 Requirements

- [x] `tests/owned_cpu/test_semantics.c` — `CMP.W/L An,Dn` positive + neighbor tests.
- [x] `experiments/owned_cpu/CMakeLists.txt` — named CTest entries for the new form.
- [x] `experiments/owned_cpu/SUBSET.md`, `tests/owned_cpu/ORACLE.md`, `source-manifest.json`, `state-inventory.json` — subset/oracle/inventory updates.
- [x] `tools/mvs/replay_route.py` — log-callback fix + focused regression.
- [x] Last Resort actual-route driver + private manifest + schedule.
- [x] Rebuild `build/local-frontend-observations-release` and `build/owned-release` from HEAD.

---

## Manual-Only Verifications

| Behavior | Requirement | Why Manual | Test Instructions |
|----------|-------------|------------|-------------------|
| Host unlock/availability confirmation | PLAY-03 | The foreground run requires an unlocked, available macOS session; the user confirmed it | Confirmed 2026-12-14 before the bounded run; the readiness record is freshness-bound to 10 minutes |

*The route itself is automated; only the host unlock/availability was manual and it is complete.*

---

## Validation Sign-Off

- [x] All tasks have `<automated>` verify or Wave 0 dependencies
- [x] Sampling continuity: no 3 consecutive tasks without automated verify
- [x] Wave 0 covers all MISSING references
- [x] No watch-mode flags
- [x] Feedback latency < 600s
- [x] `nyquist_compliant: true` set in frontmatter

**Approval:** validated 2026-12-14

## Validation Audit 2026-12-14

| Metric | Count |
|---|---|
| Gaps found | 0 |
| Resolved | 0 |
| Escalated | 0 |
