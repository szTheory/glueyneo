---
phase: "14"
slug: "cpu-and-board-coverage-for-the-new-titles"
status: draft
nyquist_compliant: false
wave_0_complete: false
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
| **Full suite command** | `ctest --preset owned-debug-isolated` (exclude `^libretro_frontend_registration$` and record the known pre-existing isolated-preset limit) |
| **Estimated runtime** | quick ~2 s; full suite ~20 min on the shared host |

---

## Sampling Rate

- **After every task commit:** Run the focused `owned_cpu_` CTests for the changed form.
- **After every plan wave:** Run the full `owned_cpu_` suite plus the affected MVS CTests.
- **Before `/gsd-verify-work`:** Full suite green with the known isolated-preset exclusion recorded.
- **Max feedback latency:** 60 seconds for focused CTests; native discovery receipts are bounded to 300 seconds per run.

---

## Per-Task Verification Map

| Task ID | Plan | Wave | Requirement | Threat Ref | Secure Behavior | Test Type | Automated Command | File Exists | Status |
|---------|------|------|-------------|------------|-----------------|-----------|-------------------|-------------|--------|
| 14-01-01 | 01 | 1 | CPU-01 | T-14-01 | Exact opcode mask and brief-extension guards; fail-closed neighbors | unit | `ctest --test-dir build/owned-debug-isolated -R '^owned_cpu_<new_form>$' --output-on-failure --no-tests=error` | ❌ W0 | ⬜ pending |
| 14-01-02 | 01 | 1 | CPU-01 | T-14-02 | Odd EA, extension-fault and counter-overflow atomicity | unit | `ctest --test-dir build/owned-debug-isolated -R '^owned_cpu_<new_form>_(odd\|neighbor\|counter)' --output-on-failure --no-tests=error` | ❌ W0 | ⬜ pending |
| 14-02-01 | 02 | 2 | CPU-01 | T-14-14 | Bounded discovery loop with a declared round cap; no unbounded emulation | native receipt | `timeout 300 build/owned-debug-isolated/mvs_qualify <bundle> --active-frames <N> > build/phase14/<receipt>.json` + JSON status check | ❌ W0 | ⬜ pending |
| 14-02-02 | 02 | 2 | CPU-01 | T-14-15 | Each observed site is fixed or explicitly deferred with evidence | ledger check | path-free ledger assertion over `build/phase14/` | ❌ W0 | ⬜ pending |
| 14-03-01 | 03 | 3 | CPU-01 | T-14-06 | Last Resort and Neo Bomberman complete 3600 active frames with no fault | native receipt | `mvs_qualify ... --active-frames 3600` + JSON status check | ✅ (private) | ⬜ pending |
| 14-03-02 | 03 | 3 | CPU-01 | T-14-08 | The Last Blade boot/attract/start window has no unsupported fault, or each site is deferred with evidence | native receipt + ledger | `mvs_qualify ...` + ledger check | ❌ W0 | ⬜ pending |
| 14-04-01 | 04 | 4 | CPU-01 | T-14-09 | `MOVEA.W`/`SUBA.L` rows and tests remain valid regression controls | unit | `ctest --test-dir build/owned-debug-isolated -R '^owned_cpu_(semantics\|suba_)' --output-on-failure --no-tests=error` | ✅ | ⬜ pending |
| 14-04-02 | 04 | 4 | CPU-01 | T-14-09 | Source/state identity and rights cascade are current | tooling | `python3 tools/owned_cpu/inventory.py check --build-dir build/owned-debug-isolated`; `public_content.validate_repository_inventory()`; `verify_playable.fixture_source_identity_errors(..., "HEAD")` | ✅ | ⬜ pending |

*Status: ⬜ pending · ✅ green · ❌ red · ⚠️ flaky*

---

## Wave 0 Requirements

- [ ] New positive/neighbor/boundary test functions in `tests/owned_cpu/test_semantics.c`.
- [ ] Named CTests in `experiments/owned_cpu/CMakeLists.txt` for each new test.
- [ ] `build/phase14/` private ledger and receipt directory (`umask 077`), path-free.
- [ ] A bounded The Last Blade schedule (script + `--frame-inputs` event list) with a unit test if a small driver is added.
- [ ] `tests/owned_cpu/ORACLE.md` and `experiments/owned_cpu/SUBSET.md` rows for each admitted form.

---

## Manual-Only Verifications

All phase behaviors have automated verification. No human listen, foreground capture or visual judgment is required; native receipts and unit tests are the evidence.

---

## Validation Sign-Off

- [ ] All tasks have `<automated>` verify or Wave 0 dependencies
- [ ] Sampling continuity: no 3 consecutive tasks without automated verify
- [ ] Wave 0 covers all MISSING references
- [ ] No watch-mode flags
- [ ] Feedback latency < 60s for focused checks
- [ ] `nyquist_compliant: true` set in frontmatter

**Approval:** pending
