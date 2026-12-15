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
| 15-01-01 | 01 | 1 | DEL-09 | T-15-01 | Merge `origin/main` with the branch's schema-v2 workflow winning; pre-merge stash preserved | tooling | `git merge-base` + manifest check + release-contract tests + stash presence | ✅ | ⬜ pending |
| 15-01-02 | 01 | 1 | DEL-09 | T-15-02 | Official v0.4.0 delivery docs and lockstep README contracts | tooling | `check_package.py` docs-readme/capabilities + README boundary assert + `test_ci_policy.py` | ✅ | ⬜ pending |
| 15-01-03 | 01 | 1 | DEL-09 | T-15-03 | Rights/history identities rebound; green release-prep gates; frozen Release-As HEAD | tooling | docs gate + inventory + save suite + history allowlist + Release-As footer | ✅ | ⬜ pending |
| 15-02-01 | 02 | 2 | REG-01 | T-15-04 | Fresh phase15 manifests and phase09 output roots bound to frozen-HEAD cores; input-compat slice | integration | `qualify_local_lb2.py --mode input-compatibility` preflight/run/validate | ❌ W0 | ⬜ pending |
| 15-02-02 | 02 | 2 | REG-01 | T-15-07 | Fresh user-confirmed host readiness; no non-owned RetroArch process | manual gate | user confirmation + `pgrep -x RetroArch` (checkpoint, no automated command) | ❌ W0 | ⬜ pending |
| 15-02-03 | 02 | 2 | REG-01 | T-15-05, T-15-06 | MSX Phase 08 route and selected-scene state/continuation pass; receipts path-free | integration | phase08 report assertions + `PRIVATE_STATE_RESULT` boolean contract + path scan | ❌ W0 | ⬜ pending |
| 15-03-01 | 03 | 3 | REG-01 | T-15-08 | LB2 route receipt passes strict no-launch validation | integration | `qualify_local_lb2.py --mode route` + `--validate-receipt` | ✅ | ⬜ pending |
| 15-03-02 | 03 | 3 | REG-01 | T-15-08 | Audio/continuation/policies pass in the accepted order with the overlay environment | integration | `bind_lb2_audio_route.py` prepare/finalize + four strict validators | ✅ | ⬜ pending |
| 15-03-03 | 03 | 3 | REG-01 | T-15-09, T-15-10 | Isolation CTests and sanitizer lanes pass; all receipts revalidate; evidence path-free | integration | `cmake --build ... sdk_state_test` + isolation ctest + sanitizer suite + five validators | ✅ | ⬜ pending |
| 15-04-01 | 04 | 4 | DEL-09 | T-15-11 | CI-equivalent suites green at the frozen HEAD | tooling | `verify_sdk.py` matrix/frontend/state/save/release-recovery/release-consumer/ci-policy/public-content/fuzz | ✅ | ⬜ pending |
| 15-04-02 | 04 | 4 | DEL-09 | T-15-11, T-15-12 | PR to main; protected CI green at the recorded tested head | CI | `gh pr view` CLEAN + zero failing checks + tested-head equality | ❌ W0 | ⬜ pending |
| 15-04-03 | 04 | 4 | DEL-09 | T-15-12, T-15-13 | Independent review + merge-readiness receipt; protected merge; no-op release run | CI | `ci_policy.py merge-readiness` + ancestry/tree equality + release-control/policy logs | ❌ W0 | ⬜ pending |
| 15-05-01 | 05 | 5 | DEL-09 | T-15-14 | Release Please writes 0.4.0; tag/source/version agree; draft starts | CI | `release.yml` release-control identity + tag/manifest/draft asserts | ❌ W0 | ⬜ pending |
| 15-05-02 | 05 | 5 | DEL-09 | T-15-15 | Build, staging and three downloaded consumers pass before publication | CI | `gh run view` job conclusions + draft still unpublished | ❌ W0 | ⬜ pending |
| 15-05-03 | 05 | 5 | DEL-09 | T-15-16, T-15-17, T-15-18 | Publish, three anonymous consumers, release-policy and exact delivered bytes | CI | publish/verify/release-policy jobs + eleven-asset + anonymous SHA-256 verification | ❌ W0 | ⬜ pending |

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
