---
phase: "10"
slug: "downloaded-player-proof-and-libfuturo-handoff"
status: draft
nyquist_compliant: false
wave_0_complete: false
created: "2026-12-12"
---

# Phase 10 — Validation Strategy

> Per-phase validation contract for feedback sampling during execution.

---

## Test Infrastructure

| Property | Value |
|----------|-------|
| **Framework** | Python 3.15.2 `unittest` + CTest/CMake 4.4.3 |
| **Config file** | `CMakePresets.json`, `CMakeLists.txt` |
| **Quick run command** | `python3 -B -m unittest tests.libretro.test_retroarch_smoke -v` (or the new delivered-route class) |
| **Full suite command** | `python3 tools/verify_sdk.py --suite frontend` + `python3 tools/verify_playable.py --check-docs` |
| **Estimated runtime** | ~450 seconds for the full frontend suite; focused units under 30 seconds |

---

## Sampling Rate

- **After every task commit:** focused unit tests (`python3 -B -m unittest tests.libretro.test_retroarch_smoke -v`, new release/handoff tests).
- **After every plan wave:** `python3 tools/verify_sdk.py --suite frontend` + `python3 tools/verify_playable.py --check-docs`.
- **Before `/gsd-verify-work`:** the full actual delivered route, private no-launch validators, `PlayerArchiveTests`, and docs/rights gates must be green.
- **Max feedback latency:** 30 seconds for focused units; the live frontend and release gates are phase-level acceptance, not per-task feedback.

---

## Per-Task Verification Map

| Task ID | Plan | Wave | Requirement | Threat Ref | Secure Behavior | Test Type | Automated Command | File Exists | Status |
|---------|------|------|-------------|------------|-----------------|-----------|-------------------|-------------|--------|
| 10-01-01 | 01 | 1 | DEL-08 | T-10-01 / T-10-02 | Exact released bytes, digest-checked before install; no build-tree substitute | integration | `python3 tools/verify_delivered_player.py --release-tag v0.4.1-player.1 --version 0.4.1 --platform macos-arm64 ...` | ❌ W0 | ⬜ pending |
| 10-01-02 | 01 | 1 | DEL-08 | T-10-03 | Nonzero public-fixture PCM and bounded progress; no audio overclaim | integration | `python3 tools/verify_delivered_player.py ... --sound ... --max-frames 240 --record ...` | ❌ W0 | ⬜ pending |
| 10-01-03 | 01 | 1 | DEL-08 | T-10-04 / T-10-05 | New docs and tool scanned for private paths; rights rows rebound before gates | unit/gate | `python3 -B -m unittest tests.consumers.test_verify_delivered_player -v`; `python3 tools/verify_playable.py --check-docs` | ❌ W0 | ⬜ pending |
| 10-02-01 | 02 | 2 | DEL-08 | T-10-06 / T-10-07 | Private receipts revalidated on fresh copies; no private path in tracked output | no-launch validation | `python3 tools/mvs/validate_retained.py ...`; five `qualify_local_lb2.py --validate-receipt` modes | ✅ existing | ⬜ pending |
| 10-02-02 | 02 | 2 | DEL-08 | T-10-08 | Report carries only receipt hashes and the non-sensitive identity subset | unit | `python3 -B -m unittest tests.consumers.test_phase10_report -v` | ❌ W0 | ⬜ pending |
| 10-03-01 | 03 | 3 | HOST-01 | T-10-09 / T-10-10 | Handoff pinned to `3986194f`; all `lf_*` functions and extensions named | unit/contract | `python3 -B -m unittest tests.consumers.test_libfuturo_handoff -v` | ❌ W0 | ⬜ pending |
| 10-03-02 | 03 | 3 | HOST-01 | T-10-11 | Handoff links resolve; no private repository URLs | unit/gate | `python3 -B -m unittest tests.consumers.test_libfuturo_handoff -v`; `python3 tools/verify_playable.py --check-docs` | ❌ W0 | ⬜ pending |
| 10-03-03 | 03 | 3 | DEL-08, HOST-01 | T-10-12 | Phase report scanned for private paths; all gates green | gate | `python3 tools/verify_sdk.py --suite frontend`; `python3 tools/verify_playable.py --check-docs` | ✅ existing | ⬜ pending |

*Status: ⬜ pending · ✅ green · ❌ red · ⚠️ flaky*

---

## Wave 0 Requirements

- [ ] `tests/libretro/retroarch_smoke.py` — delivered-player route (installed catalog, GNFX input/exit, sound `--max-frames`/`--record`).
- [ ] `tests/libretro/test_retroarch_smoke.py` — delivered-route unit tests (exact bytes, wrong core/info, silent audio, missing progress, cleanup).
- [ ] `tools/verify_delivered_player.py` — anonymous download, digest verification, bundle verification, installed catalog and route.
- [ ] `docs/libfuturo-handoff.md` + `tests/consumers/test_libfuturo_handoff.py`.
- [ ] `docs/install-macos.md` and the `docs/releasing.md` interim-player-prerelease runbook.
- [ ] `README.md`, `docs/first-play.md`, `docs/testing.md`, `docs/sdk-examples.md` — current wording and links.
- [ ] Rights/provenance refresh for every changed frontend-phase source (`docs/rights-inventory.md`, `tests/fixture/rights-manifest.json`).
- [ ] Ignored `local/qualification/phase10/private-evidence-binding.json` + tracked report section.

---

## Manual-Only Verifications

| Behavior | Requirement | Why Manual | Test Instructions |
|----------|-------------|------------|-------------------|
| None | — | All phase behaviors have automated verification; the actual frontend route is automated through the harness. | — |

---

## Validation Sign-Off

- [ ] All tasks have `<automated>` verify or Wave 0 dependencies
- [ ] Sampling continuity: no 3 consecutive tasks without automated verify
- [ ] Wave 0 covers all MISSING references
- [ ] No watch-mode flags
- [ ] Feedback latency < 30s for focused units
- [ ] `nyquist_compliant: true` set in frontmatter

**Approval:** pending — validate-phase after execution
