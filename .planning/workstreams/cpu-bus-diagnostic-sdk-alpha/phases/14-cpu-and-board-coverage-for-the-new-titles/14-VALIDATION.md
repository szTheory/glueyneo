---
phase: "14"
slug: "cpu-and-board-coverage-for-the-new-titles"
status: validated
nyquist_compliant: true
wave_0_complete: true
created: "2026-12-15"
---

# Phase 14 — Validation Strategy

> Per-phase validation contract for feedback sampling during execution.

---

## Test Infrastructure

| Property | Value |
|----------|-------|
| **Framework** | Unity (C) + CTest; Python `unittest` for tooling |
| **Config file** | `experiments/owned_cpu/CMakeLists.txt`, root `CMakeLists.txt`, `CMakePresets.json` |
| **Quick run command** | `ctest --test-dir build/owned-debug-isolated -R '^owned_cpu_' --output-on-failure --no-tests=error` |
| **Full suite command** | `ctest --preset owned-debug-isolated` (known pre-existing environmental failures recorded: `libretro_frontend_registration`, `mvs_import_fuzz_corpus` timeout, `sdk_state_process`, `sdk_state_exchange`, `qualification_runner` timeout) |
| **Estimated runtime** | quick ~1–2 s; full suite ~16 min on the shared host |

---

## Sampling Rate

- **After every task commit:** Run the focused `owned_cpu_` CTests for the changed form.
- **After every plan wave:** Run the full `owned_cpu_` suite plus the affected MVS qualification CTests.
- **Before `/gsd-verify-work`:** Full owned-CPU/MVS gates green with the known isolated-preset exclusions recorded.
- **Max feedback latency:** 60 seconds for focused CTests; native discovery receipts are bounded to 300 seconds per run.

---

## Per-Task Verification Map

| Task ID | Plan | Wave | Requirement | Threat Ref | Secure Behavior | Test Type | Automated Command | File Exists | Status |
|---------|------|------|-------------|------------|-----------------|-----------|-------------------|-------------|--------|
| 14-01-01 | 01 | 1 | CPU-01 | T-14-01 | Exact `0x33FB` decode/execute with fail-closed brief-extension guard | unit + native | `ctest --test-dir build/owned-debug-isolated -R '^owned_cpu_move_word_pc_indexed_to_absolute_long$' --output-on-failure --no-tests=error` | ✅ | ✅ green |
| 14-01-02 | 01 | 1 | CPU-01 | T-14-02, T-14-03, T-14-04, T-14-05 | Neighbor closure, odd-EA vector 3, extension/counter atomicity, memory safety | unit | `ctest --test-dir build/owned-debug-isolated -R '^owned_cpu_move_word_pc_indexed_' --output-on-failure --no-tests=error` | ✅ | ✅ green |
| 14-01-03 | 01 | 1 | CPU-01 | T-14-15 | Bounded driver, path-free ledger, receipt digest | unit | `ctest --test-dir build/owned-debug-isolated -R '^mvs_qualify_local_lastblad$' --output-on-failure --no-tests=error` | ✅ | ✅ green |
| 14-02-01 | 02 | 2 | CPU-01 | T-14-11, T-14-12, T-14-14 | Exact further forms, fail-closed neighbors, bounded discovery caps | unit + native | `ctest --test-dir build/owned-debug-isolated -R '^(owned_cpu_\|mvs_qualify_local_lastblad)' --output-on-failure --no-tests=error` | ✅ | ✅ green |
| 14-02-02 | 02 | 2 | CPU-01 | T-14-15 | Ledger closed fixed/deferred, caps held, path-free summary | tooling | `python3 -I -c '...ledger/summary assertions...'` | ✅ | ✅ green |
| 14-03-01 | 03 | 3 | CPU-01 | T-14-06 | Last Resort and Neo Bomberman 3600-frame controls clean | native receipt | `mvs_qualify ... --active-frames 3600` + JSON status check | ✅ | ✅ green |
| 14-03-02 | 03 | 3 | CPU-01 | T-14-07, T-14-08 | Last Blade final bounded receipt; fault-to-ledger match when faulting | native receipt | `timeout 300 mvs_qualify ...` + ledger check | ✅ | ✅ green |
| 14-03-03 | 03 | 3 | CPU-01 | T-14-07 | Path-free coverage summary with `playable_route_claim: false` | tooling | `python3 -I -c '...coverage-summary assertions...'` | ✅ | ✅ green |
| 14-04-01 | 04 | 4 | CPU-01 | T-14-09 | Full owned-CPU, MVS qualification and MOVEA.W/SUBA.L regression gates | unit | `ctest ... -R '^owned_cpu_'`; `-R '^mvs_qualify_local_'`; `-R '^owned_cpu_(semantics\|suba_)'`; inventory check | ✅ | ✅ green |
| 14-04-02 | 04 | 4 | CPU-01 | T-14-09 | Fixture-then-rights cascade current; both gates pass | tooling | `public_content.validate_repository_inventory()`; `verify_playable.fixture_source_identity_errors(..., "HEAD")` | ✅ | ✅ green |
| 14-04-03 | 04 | 4 | CPU-01 | T-14-10, T-14-16 | Path-free tracked evidence, no tracked media, no leftover process | tooling | `python3 -I -c '...path-free scan...'`; `pgrep -x mvs_qualify` | ✅ | ✅ green |

*Status: ⬜ pending · ✅ green · ❌ red · ⚠️ flaky*

---

## Wave 0 Requirements

- [x] New positive/neighbor/boundary test functions in `tests/owned_cpu/test_semantics.c`.
- [x] Named CTests in `experiments/owned_cpu/CMakeLists.txt` for each new test.
- [x] `build/phase14/` private ledger and receipt directory (`umask 077`), path-free.
- [x] A bounded The Last Blade schedule and driver with unit tests.
- [x] `tests/owned_cpu/ORACLE.md` and `experiments/owned_cpu/SUBSET.md` rows for each admitted form.

---

## Manual-Only Verifications

All phase behaviors have automated verification. No human listen, foreground capture or visual judgment is required; native receipts and unit tests are the evidence.

---

## Validation Sign-Off

- [x] All tasks have `<automated>` verify or Wave 0 dependencies
- [x] Sampling continuity: no 3 consecutive tasks without automated verify
- [x] Wave 0 covers all MISSING references
- [x] No watch-mode flags
- [x] Feedback latency < 60s for focused checks
- [x] `nyquist_compliant: true` set in frontmatter

**Approval:** validated 2026-12-15

---

## Validation Audit

| Audit Date | Gaps Found | Resolved | Escalated |
|------------|------------|----------|-----------|
| 2026-12-15 | 0 | 0 | 0 |
