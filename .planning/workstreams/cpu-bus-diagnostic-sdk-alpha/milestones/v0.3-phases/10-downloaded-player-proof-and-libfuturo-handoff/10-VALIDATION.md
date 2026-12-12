---
phase: "10"
slug: "downloaded-player-proof-and-libfuturo-handoff"
status: validated
nyquist_compliant: true
wave_0_complete: true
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
| **Quick run command** | `python3 -B -m unittest tests.consumers.test_verify_delivered_player -v` |
| **Full suite command** | `python3 tools/verify_sdk.py --suite frontend` + `python3 tools/verify_playable.py --check-docs` |
| **Estimated runtime** | ~450 seconds for the full frontend suite; focused units under 30 seconds |

---

## Sampling Rate

- **After every task commit:** focused unit tests (`python3 -B -m unittest tests.consumers.test_verify_delivered_player -v`, `tests.consumers.test_libfuturo_handoff`, `tests.consumers.test_phase10_report`).
- **After every plan wave:** `python3 tools/verify_sdk.py --suite frontend` + `python3 tools/verify_playable.py --check-docs`.
- **Before `/gsd-verify-work`:** the full actual delivered route, the Phase 08 unavailable record, the five rebound Phase 09 no-launch validators, and the docs/rights gates must be recorded and green where applicable.
- **Max feedback latency:** 30 seconds for focused units; the live frontend and release gates are phase-level acceptance, not per-task feedback.

---

## Per-Task Verification Map

| Task ID | Plan | Wave | Requirement | Threat Ref | Secure Behavior | Test Type | Automated Command | File Exists | Status |
|---------|------|------|-------------|------------|-----------------|-----------|-------------------|-------------|--------|
| 10-01-01 | 01 | 1 | DEL-08 | T-10-01 / T-10-02 / T-10-04 | Exact released bytes, digest-checked before install; no build-tree substitute; docs committed before the release tree | integration | `python3 tools/verify_delivered_player.py --release-tag v0.4.1-player.1 --version 0.4.1 --platform macos-arm64 ...` | ✅ | ✅ green |
| 10-01-02 | 01 | 1 | DEL-08 | T-10-03 / T-10-06 | Nonzero public-fixture PCM, bounded audio-driver probe and bounded progress; no audio overclaim | integration | `python3 tools/verify_delivered_player.py ... --sound ... --max-frames 240 --record ...` | ✅ | ✅ green |
| 10-01-03 | 01 | 1 | DEL-08 | T-10-03 / T-10-05 | New docs and tool scanned for private paths; rights rows rebound before gates | unit/gate | `python3 -B -m unittest tests.consumers.test_verify_delivered_player -v`; `python3 tools/verify_playable.py --check-docs` | ✅ | ✅ green |
| 10-02-01 | 02 | 2 | DEL-08 | T-10-07 / T-10-08 / T-10-09 | Phase 08 recorded as truthfully unavailable; five Phase 09 receipts revalidated on rebound fresh copies; no private path in tracked output | no-launch validation | `python3 -B local/qualification/phase10/check_phase08_outcome.py`; five `python3 tools/mvs/qualify_local_lb2.py --mode <mode> --input-manifest "$ROOT/<mode>-manifest.json" --output-dir "$ROOT/<mode>" --validate-receipt` modes | ✅ existing validator + fresh copies | ✅ green |
| 10-02-02 | 02 | 2 | DEL-08 | T-10-13 | Linux identity verified by digest, archive and member checks; no runtime load or gameplay claim | integration | `python3 tools/verify_delivered_player.py --release-tag v0.4.0-player.1 --version 0.4.0 --platform linux-x86_64 --verify-platform-identity ...` | ✅ | ✅ green |
| 10-02-03 | 02 | 2 | DEL-08 | T-10-07 / T-10-08 | Report carries only receipt hashes and the non-sensitive identity subset; settled source distinguished from earlier campaign | unit | `python3 -B -m unittest tests.consumers.test_phase10_report -v` | ✅ | ✅ green |
| 10-03-01 | 03 | 3 | HOST-01 | T-10-10 / T-10-11 | Handoff pinned to `3986194f`; all `lf_*` functions and extensions named | unit/contract | `python3 -c "..."` handoff doc assertions | ✅ | ✅ green |
| 10-03-02 | 03 | 3 | HOST-01 | T-10-10 / T-10-11 | Handoff links resolve; no private repository URLs | unit/gate | `python3 -B -m unittest tests.consumers.test_libfuturo_handoff -v`; `python3 tools/verify_playable.py --check-docs` | ✅ | ✅ green |
| 10-03-03 | 03 | 3 | DEL-08, HOST-01 | T-10-10 / T-10-12 | Phase report scanned for private paths; settled source and source-archive exclusion recorded; all gates green | gate | `python3 tools/verify_sdk.py --suite frontend`; `python3 tools/verify_playable.py --check-docs`; `python3 -B -m unittest tests.consumers.test_release_consumer tests.consumers.test_verify_delivered_player tests.consumers.test_libfuturo_handoff tests.consumers.test_phase10_report -v` | ✅ existing | ✅ green |

*Status: ⬜ pending · ✅ green · ❌ red · ⚠️ flaky*

---

## Wave 0 Requirements

- [x] `tests/consumers/test_verify_delivered_player.py` — delivered-route regressions (digest tamper/missing, archive, installed catalog, audio-driver probe/silent audio, missing progress, cleanup, install-doc privacy). The existing `tests/libretro/retroarch_smoke.py` harness is reused unchanged, not edited.
- [x] `tools/verify_delivered_player.py` — anonymous download, digest verification, bundle verification, installed catalog, GNFX/sound routes and Linux identity mode.
- [x] `docs/libfuturo-handoff.md` + `tests/consumers/test_libfuturo_handoff.py`.
- [x] `docs/install-macos.md` and the `docs/releasing.md` interim-player-prerelease runbook (including the source-archive handoff exclusion).
- [x] `README.md`, `docs/first-play.md`, `docs/testing.md`, `docs/sdk-examples.md` — current wording and links.
- [x] Rights/provenance refresh for every changed frontend-phase source (`docs/rights-inventory.md`, `tests/fixture/rights-manifest.json`).
- [x] Ignored `local/qualification/phase10/private-evidence-binding.json`, `local/qualification/phase10/phase09-copy-root.txt`, `local/qualification/phase10/rebind_phase09_copies.py`, `local/qualification/phase10/check_phase08_outcome.py` and `local/qualification/phase09/phase10-copies-*/` + tracked report section.

---

## Manual-Only Verifications

| Behavior | Requirement | Why Manual | Test Instructions |
|----------|-------------|------------|-------------------|
| None | — | All phase behaviors have automated verification; the actual frontend route is automated through the harness. | — |

---

## Validation Sign-Off

- [x] All tasks have `<automated>` verify or Wave 0 dependencies
- [x] Sampling continuity: no 3 consecutive tasks without automated verify
- [x] Wave 0 covers all MISSING references
- [x] No watch-mode flags
- [x] Feedback latency < 30s for focused units
- [x] `nyquist_compliant: true` set in frontmatter

**Approval:** validated 2026-12-12 — all nine tasks green; no gaps

## Validation Audit 2026-12-12

| Metric | Count |
|---|---|
| Gaps found | 0 |
| Resolved | 0 |
| Escalated | 0 |
