---
phase: "13"
slug: "neo-bomberman-playable-route"
status: validated
nyquist_compliant: true
wave_0_complete: true
created: "2026-12-15"
---

# Phase 13 — Validation Strategy

> Per-phase validation contract for feedback sampling during execution.

---

## Test Infrastructure

| Property | Value |
|----------|-------|
| **Framework** | CTest + Unity (C); unittest (Python) |
| **Config file** | `CMakePresets.json`; `.planning/config.json` |
| **Quick run command** | `ctest --test-dir build/owned-debug -R 'owned_cpu_(ori_long|or_word_pc)|mvs_qualify_local_neobomberman' --output-on-failure --no-tests=error` |
| **Full suite command** | `ctest --preset owned-debug-isolated` |
| **Estimated runtime** | ~2 s quick; ~700 s full |

---

## Sampling Rate

- **After every task commit:** Run the quick run command for the changed CPU form plus the driver/replay tests.
- **After every plan wave:** Run the full suite command.
- **Before `/gsd-verify-work`:** Full suite must be green except the documented pre-existing `qualification_runner` ProcessGroupTest failures and the isolated-preset `libretro_frontend_registration` path mismatch.
- **Max feedback latency:** 10 seconds (quick), 700 seconds (full).

---

## Per-Task Verification Map

| Task ID | Plan | Wave | Requirement | Threat Ref | Secure Behavior | Test Type | Automated Command | File Exists | Status |
|---------|------|------|-------------|------------|-----------------|-----------|-------------------|-------------|--------|
| 13-01-01 | 01 | 1 | PLAY-04 | V5, T-13-01 | `ORI.L #imm,Dn` semantics, 16-clock timing, all destinations, fail-closed neighbors | unit | `ctest --test-dir build/owned-debug -R 'owned_cpu_ori_long_immediate' --output-on-failure` | ✅ | ✅ green |
| 13-01-02 | 01 | 1 | PLAY-04 | V5, T-13-01 | `OR.W (d8,PC,Xn),Dn` route-blocking form; full-schedule probe and first-fault ledger | unit + integration | `ctest --test-dir build/owned-debug -R 'owned_cpu_or_word_pc_indexed' --output-on-failure` + `build/phase13/native-route-full-schedule.json` | ✅ | ✅ green |
| 13-01-03 | 01 | 1 | PLAY-04 | V5, T-13-02 | Full owned CPU suite plus subset/oracle/inventory consistency | integration | `ctest --test-dir build/owned-debug -R '^owned_cpu_' --output-on-failure` + `owned_cpu_inventory_check` | ✅ | ✅ green |
| 13-02-01 | 02 | 2 | PLAY-04 | V5, T-13-03, T-13-04 | Bounded driver, manifest/schedule validation, unit suite and CTest registration | unit | `ctest --test-dir build/owned-debug -R '^mvs_qualify_local_neobomberman$'` (61 tests) | ✅ | ✅ green |
| 13-02-02 | 02 | 2 | PLAY-04 | V5, T-13-05 | HEAD-built observation/Release cores and short deterministic replay | integration | `build/phase13/smoke-replay.json` (`schedule-end`, 120 frames, no fault) | ✅ | ✅ green |
| 13-03-01 | 03 | 3 | PLAY-04 | V5, T-13-10 | Replay-fault parser, expanded suite and full 1801-mask replay to `schedule-end` | integration | `python3 tests/mvs/test_qualify_local_neobomberman.py` + `build/phase13/neobombe-replay.json` | ✅ | ✅ green |
| 13-03-02 | 03 | 3 | PLAY-04 | T-13-12 | Rights inventory and fixture identity rebind | integration | `public_content.validate_repository_inventory()` + `verify_playable.fixture_source_identity_errors(..., "HEAD")` | ✅ | ✅ green |
| 13-04-01 | 04 | 4 | PLAY-04 | T-13-06 | Host unlock/availability confirmed before launch | manual/gated | user confirmation + `build/phase13/host-readiness.json` | ✅ | ✅ green |
| 13-04-02 | 04 | 4 | PLAY-04 | V5, T-13-06..09 | Actual RetroArch route with `start_observed` and video/PCM predicates | actual/gated | `python3 tools/mvs/qualify_local_neobomberman.py run --ready ...` receipt `status: pass` | ✅ | ✅ green |
| 13-04-03 | 04 | 4 | PLAY-04 | V5, T-13-11 | Actual and replay receipts share schedule/core/content identities | integration | `build/phase13/neobombe-evidence-summary.json` (`status: pass`) | ✅ | ✅ green |

*Status: ⬜ pending · ✅ green · ❌ red · ⚠️ flaky*

---

## Wave 0 Requirements

- [x] `tests/owned_cpu/test_semantics.c` — `ORI.L` and `OR.W` positive, neighbor and fault-boundary tests.
- [x] `experiments/owned_cpu/CMakeLists.txt` — named CTest entries for the new forms.
- [x] `experiments/owned_cpu/SUBSET.md`, `tests/owned_cpu/ORACLE.md`, `source-manifest.json`, `state-inventory.json` — subset/oracle/inventory updates.
- [x] `tools/mvs/qualify_local_neobomberman.py` + `tests/mvs/test_qualify_local_neobomberman.py` — bounded driver and unit suite.
- [x] Last Resort actual-route driver unchanged.
- [x] Rebuild `build/local-frontend-observations-release` and `build/owned-release` from HEAD.

---

## Manual-Only Verifications

| Behavior | Requirement | Why Manual | Test Instructions |
|----------|-------------|------------|-------------------|
| Host unlock/availability confirmation | PLAY-04 | The foreground run requires an unlocked, available macOS session; the user confirmed it | Confirmed 2026-12-15 before the bounded run; the readiness record is freshness-bound to 10 minutes |

*The route itself is automated; only the host unlock/availability was manual and it is complete.*

---

## Validation Sign-Off

- [x] All tasks have `<automated>` verify or Wave 0 dependencies
- [x] Sampling continuity: no 3 consecutive tasks without automated verify
- [x] Wave 0 covers all MISSING references
- [x] No watch-mode flags
- [x] Feedback latency < 700s
- [x] `nyquist_compliant: true` set in frontmatter

**Approval:** validated 2026-12-15

## Validation Audit 2026-12-15

| Metric | Count |
|---|---|
| Gaps found | 0 |
| Resolved | 0 |
| Escalated | 0 |
