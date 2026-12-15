---
phase: "15"
slug: "regression-controls-and-official-v0-4-release"
status: draft
nyquist_compliant: false
wave_0_complete: false
created: "2026-12-15"
---

# Phase 15 — Validation Strategy

> Per-phase validation contract for feedback sampling during execution.

---

## Test Infrastructure

| Property | Value |
|----------|-------|
| **Framework** | Unity (C) + CTest; Python `unittest`; release-workflow contract tests; GitHub Actions |
| **Config file** | `CMakePresets.json`, `.github/workflows/ci.yml`, `.github/workflows/release.yml`, `release-please-config.json` |
| **Quick run command** | `ctest --test-dir build/owned-debug-isolated -R '^owned_cpu_' --output-on-failure --no-tests=error` plus the release-contract tests named in 15-RESEARCH.md |
| **Full suite command** | `ctest --preset owned-debug-isolated` and the full protected-branch CI matrix on the PR |
| **Estimated runtime** | quick ~2 s; full suite ~16 min local; hosted CI ~30 min |

---

## Sampling Rate

- **After every task commit:** focused release-contract or control-receipt checks.
- **After every plan wave:** the affected local suites and receipt validators.
- **Before `/gsd-verify-work`:** PR CI green at the current revision, all control receipts valid, release tag/manifest/assets agree.
- **Max feedback latency:** 60 seconds for focused checks; foreground controls are bounded per run and gated on a fresh host confirmation.

---

## Per-Task Verification Map

| Task ID | Plan | Wave | Requirement | Threat Ref | Secure Behavior | Test Type | Automated Command | File Exists | Status |
|---------|------|------|-------------|------------|-----------------|-----------|-------------------|-------------|--------|
| 15-01-01 | 01 | 1 | DEL-09 | T-15-01 | Merge `origin/main` with the branch's schema-v2 workflow winning; no dropped assets | tooling | `git merge-tree`/conflict audit + release-contract tests | ❌ W0 | ⬜ pending |
| 15-01-02 | 01 | 1 | DEL-09 | T-15-02 | `Release-As: 0.4.0` and current version/docs/identity cascade | tooling | release version tests + rights/save gates | ❌ W0 | ⬜ pending |
| 15-01-03 | 01 | 1 | DEL-09 | T-15-03 | Frozen HEAD, green local release-prep gates | tooling | `ctest` targeted + inventory/rights gates | ✅ | ⬜ pending |
| 15-02-01 | 02 | 2 | REG-01 | T-15-04 | Fresh phase15 manifests/cores bound to HEAD; host readiness fresh | tooling | manifest/readiness validators | ❌ W0 | ⬜ pending |
| 15-02-02 | 02 | 2 | REG-01 | T-15-05 | MSX route/state/isolation controls pass at HEAD | integration | `qualify_local_boot.py`/`qualify_local_state.py` + validators | ✅ | ⬜ pending |
| 15-02-03 | 02 | 2 | REG-01 | T-15-06 | LB2 route/audio/continuation/policies pass at HEAD | integration | `qualify_local_lb2.py` + strict validators | ✅ | ⬜ pending |
| 15-02-04 | 02 | 2 | REG-01 | T-15-07 | Receipts path-free, failures preserved, cleanup done | tooling | path-free scan + process cleanup check | ❌ W0 | ⬜ pending |
| 15-03-01 | 03 | 3 | DEL-09 | T-15-08 | PR to main; protected CI green at the current revision | CI | GitHub Actions `ci-policy` + matrix | ❌ W0 | ⬜ pending |
| 15-03-02 | 03 | 3 | DEL-09 | T-15-09 | Merge records tested PR head and merge commit; no protection bypass | CI | PR/merge audit + CI re-check | ❌ W0 | ⬜ pending |
| 15-04-01 | 04 | 4 | DEL-09 | T-15-10 | Release Please writes v0.4.0 draft; tag/manifest agree | CI | `release.yml` release-control identity | ❌ W0 | ⬜ pending |
| 15-04-02 | 04 | 4 | DEL-09 | T-15-11 | Staging + three downloaded consumers + publish + three anonymous consumers pass; exact bytes | CI | `release.yml` jobs + anonymous download verification | ❌ W0 | ⬜ pending |

*Status: ⬜ pending · ✅ green · ❌ red · ⚠️ flaky*

---

## Wave 0 Requirements

- [ ] Merge topology resolved and the schema-v2 release workflow retained.
- [ ] `Release-As: 0.4.0` release-prep commit and refreshed docs/identities.
- [ ] Fresh `local/qualification/phase15/` manifests/overlays and `build/phase15/` roots.
- [ ] Fresh host-readiness record before any foreground control.
- [ ] Release-contract tests and control validators bound to the frozen HEAD.

---

## Manual-Only Verifications

None beyond the user-confirmed host-availability gate for the foreground controls; the gate is an execution prerequisite, not a manual test result.

---

## Validation Sign-Off

- [ ] All tasks have `<automated>` verify or Wave 0 dependencies
- [ ] Sampling continuity: no 3 consecutive tasks without automated verify
- [ ] Wave 0 covers all MISSING references
- [ ] No watch-mode flags
- [ ] Feedback latency < 60s for focused checks
- [ ] `nyquist_compliant: true` set in frontmatter

**Approval:** pending
