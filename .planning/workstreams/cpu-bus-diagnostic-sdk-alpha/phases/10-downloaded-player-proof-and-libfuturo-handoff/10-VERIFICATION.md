---
phase: 10-downloaded-player-proof-and-libfuturo-handoff
verified: 2026-12-12T22:18:57Z
status: passed
score: 14/14 must-haves verified
covered_files:
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/10-downloaded-player-proof-and-libfuturo-handoff/10-01-PLAN.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/10-downloaded-player-proof-and-libfuturo-handoff/10-01-SUMMARY.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/10-downloaded-player-proof-and-libfuturo-handoff/10-02-PLAN.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/10-downloaded-player-proof-and-libfuturo-handoff/10-02-SUMMARY.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/10-downloaded-player-proof-and-libfuturo-handoff/10-03-PLAN.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/10-downloaded-player-proof-and-libfuturo-handoff/10-03-SUMMARY.md
  - 10-PHASE-REPORT.md
  - README.md
  - docs/audio-contract.md
  - docs/evidence-schema.md
  - docs/first-play.md
  - docs/frontend-continuation.md
  - docs/install-macos.md
  - docs/libfuturo-handoff.md
  - docs/mvs-media.md
  - docs/releasing.md
  - docs/rights-inventory.md
  - docs/sdk-examples.md
  - docs/testing.md
  - tests/consumers/test_example_docs.py
  - tests/consumers/test_libfuturo_handoff.py
  - tests/consumers/test_phase10_report.py
  - tests/consumers/test_verify_delivered_player.py
  - tests/fixture/rights-manifest.json
  - tests/tools/test_verify_playable.py
  - tools/public_content.py
  - tools/verify_delivered_player.py
covered_digest: "v4:sha256:21dcc0a2d2291a6df012f35ed0d53c12ada14691c09e922f289b7c7eb8d17385"
behavior_unverified: 0
overrides_applied: 0
re_verification:
  previous_status: gaps_found
  previous_score: 14/14
  gaps_closed:
    - "The public-content rights inventory now records the current SHA-256s for tests/consumers/test_example_docs.py (cd827516…) and tests/tools/test_verify_playable.py (15528080…) at source_revision 899cc4ca09aa23f5731a5709165dc288f4d2ca43; docs/rights-inventory.md validates and test_public_content passes 31/31."
  gaps_remaining: []
  regressions: []
---

# Phase 10: Downloaded player proof and libfuturo handoff Verification Report

**Phase Goal:** A maintainer can reproduce the exact release-to-install-to-RetroArch player path, and a libfuturo integrator can consume the working core's source-linked provider handoff with remaining consumer and contract-extension work explicit.
**Verified:** 2026-12-12T22:18:57Z
**Status:** passed
**Re-verification:** Yes — after the rights-inventory rebind (`a9e03c3d`, "rebind the gap-closure test rows in the rights inventory") closed the sole gap from the prior pass. No runtime source, published artifact, or live route changed; the live route, rebuild, and publication were intentionally not re-run per the verification instruction. The prior 13 passing truths were regression-checked (existence + basic sanity) and all hold.

## Goal Achievement

### Observable Truths

| #   | Truth   | Status     | Evidence       |
| --- | ------- | ---------- | -------------- |
| 1 | The labeled `v0.4.1-player.1` prerelease is published (not draft), carries exactly the ten expected assets, and its `SHA256SUMS` covers exactly the source/SDK/player archives, raw `.dylib`, raw `.info` and `INSTALL.md` (not the sidecars or itself). | ✓ VERIFIED | `10-DEL08-REPORT.md` records `isPrerelease: true`, `isDraft: false`, 10 assets, and 6 `SHA256SUMS` entries matching release assets and the receipt; `test_phase10_report` passes. Published state unchanged since the prior pass; live re-query not repeated per instruction. |
| 2 | The delivered macOS arm64 core starts under RetroArch 1.22.2 through an isolated short-name `cores/` + `info/` catalog, moves the public GNFX marker on Right Arrow and not Left, and exits 0 with no owned process. | ✓ VERIFIED | `local/qualification/phase10/delivered-gnfx.json` regression-checked: `outcome: pass`, `catalog_mode: short-name`, core `30e876a7…`, info `78aacf9c…`, `exit_code: 0`. Live route not re-executed per instruction; the receipt binds the exact published bytes. |
| 3 | The delivered production core produces nonzero 48 kHz stereo PCM from the public sound GNMV fixture under a bounded `--max-frames` run and exits cleanly. | ✓ VERIFIED | `local/qualification/phase10/delivered-sound.json` regression-checked: `outcome: pass`, `sample_rate: 48000`, `channels: 2`, `sample_frames: 194639`, `bounded_run_frames: 240`, `exit_code: 0`, `pcm_sha256`/`wav_sha256` present. |
| 4 | The sound receipt records the bounded audio-driver probe mode (`audio_driver=null` first, default only on no nonzero PCM) with at most one retry. | ✓ VERIFIED | `delivered-sound.json`: `audio_driver_mode: "null"`, `audio_driver_retries: 0`, `route.audio_driver_attempts: []`. |
| 5 | The `v0.4.1-player.1` source archive is explicitly recorded as excluding `docs/libfuturo-handoff.md`, and the official v0.3 source archive is recorded as including it. | ✓ VERIFIED | `docs/releasing.md` (interim prerelease section), `10-DEL08-REPORT.md §3.3`, `10-PHASE-REPORT.md §6` state the exclusion and the v0.3 inclusion; `release_manifest.SOURCE_PATHS` includes `docs`, supporting the v0.3 inclusion. |
| 6 | The tracked `10-DEL08-REPORT.md` binds the retained Phase 08/09 receipts by SHA-256 and the non-sensitive identity subset with no absolute paths, captures or commercial media hashes. | ✓ VERIFIED | Report contains the exact Phase 08 receipt `16ca9371…` and five Phase 09 receipt digests; `test_report_contains_no_absolute_paths_or_capture_files` rejects `/Users/`, `.png`, `.wav`, `.rastate`, `captures/`, `local/qualification/`; `test_phase10_report` passes. |
| 7 | The ignored `local/qualification/phase10/private-evidence-binding.json` exists, holds the full private identity set, and its SHA-256 is recorded in the tracked report. | ✓ VERIFIED | `git check-ignore` confirms `.gitignore:17:/local/`; computed SHA-256 `80a5bf2fe4706ecf2528bfdddcc8334f33f946c9da7fe78ee932272b53575e9f` matches the value in `10-DEL08-REPORT.md`; file is 16,555 bytes. |
| 8 | The Phase 08 retained validator is truthfully recorded `unavailable` with the exact stale-build reason and no pass is claimed. | ✓ VERIFIED | Prior re-run of `check_phase08_outcome.py` passed (exit 0); binding records `status: unavailable`, exit 1 at `assert core is not None`, `_frontend_core_build_is_fresh`/`GLOB mismatch!`/13 inputs/15 edges, receipt `16ca9371…`, core `c066cf…`. Unchanged since prior pass. |
| 9 | The five Phase 09 strict validators pass on rebound fresh copies under `local/qualification/phase09/phase10-copies-*`. | ✓ VERIFIED | Prior re-run of all five (`input-compatibility`, `route`, `audio`, `continuation`, `policies`) read-only with `--validate-receipt` each emitted `{"outcome":"pass"}` (exit 0); `test_phase08_prohibitions` 13/13 OK confirms the isolated scope/privacy/staging projections. Unchanged since prior pass. |
| 10 | The report labels `ce73ed6d…` as the settled acceptance source and `af8ad9be…` only as earlier campaign provenance, never the binding. | ✓ VERIFIED | `test_report_distinguishes_settled_source_from_earlier_campaign` passes for both reports; `10-PHASE-REPORT.md` has `ce73ed6d…` (2×, settled) and `af8ad9be…` (1×, earlier campaign provenance). |
| 11 | The existing `v0.4.0-player.1` Linux x86_64 artifact identity is verified under its own distinct tag with `runtime_claim: none` and no runtime load. | ✓ VERIFIED | `delivered-linux.json` regression-checked: `release_tag: v0.4.0-player.1`, `version: 0.4.0`, `platform: linux-x86_64`, `runtime_claim: none`. No `dlopen`/`otool`/`ctypes` runtime load in the tool. |
| 12 | `docs/libfuturo-handoff.md` is pinned to `3986194fecd41c8e45f7cf0e6d9f2b618898d567`, maps all 12 `lf_*` functions, names the 8 required libfuturo-side extensions, and includes both SRAM modes plus the GNSV receipt/ack lifecycle. | ✓ VERIFIED | Pin ×3; all 12 symbols present; all 8 extension labels present; `block_sram_overwrite=false` and `=true` present; `GNSV`, `gn_mvs_save_export_v1`, `gn_mvs_save_ack_v1` present; no URL/SSH forms. |
| 13 | The handoff contract test protects the pin, symbol set, extension list, cadence constants, save-mode distinction, GNSV lifecycle and private-URL/private-path prohibitions, and passes. | ✓ VERIFIED | `test_libfuturo_handoff` 8 active tests pass (1 optional `LIBFUTURO_ROOT` skip); assertions are exact-value and non-vacuous. |
| 14 | `10-PHASE-REPORT.md` records the DEL-08 and HOST-01 outcomes, gate results, Phase 08 unavailable outcome, source-archive exclusion and explicit limits, and passes the forbidden-path/capture checks. | ✓ VERIFIED | Report contains `DEL-08`, `HOST-01`, pin, both release tags, gate table, limits; `test_phase10_report` 6 tests pass scanning both reports. |

**Score:** 14/14 truths verified (0 present, behavior-unverified)

### Deferred Items

None. All three ROADMAP success criteria are in scope for this phase and verified.

### Advisory (New Scope, Unevidenced)

None. No new-scope findings.

### Required Artifacts

| Artifact | Expected    | Status | Details |
| -------- | ----------- | ------ | ------- |
| `tools/verify_delivered_player.py` | Download/SHA256SUMS/bundle/catalog/GNFX/sound/Linux-identity orchestrator | ✓ VERIFIED | Flags `--release-tag`, `--version`, `--platform`, `--sound`, `--max-frames`, `--record`, `--verify-platform-identity`; wires `check_package.verify_player_bundle`, `smoke.write_frontend_config`, `smoke.select_frontend_audio_recording`, `release_manifest.safe_extract`; no runtime loader. |
| `docs/install-macos.md` | macOS `INSTALL.md` template | ✓ VERIFIED | Contains `glueyneo_libretro.dylib`, `sp-s2.sp1`, `sm1.sm1`, `000-lo.lo`, `SHA256SUMS`, unsigned/not-notarized guidance. |
| `docs/releasing.md` | Repeatable interim player-prerelease runbook | ✓ VERIFIED | Contains `Interim player prerelease`, `gh release create --draft --prerelease`, `gh release edit --draft=false`, `release_manifest.py build`, source-archive handoff exclusion. |
| `README.md` | Current scope and labeled-prerelease boundary | ✓ VERIFIED | Normalized whitespace contains `no released Libretro core/info package.`, `v0.4.1-player.1`, and `Private media acceptance and package publication remain pending`; `verify_playable.py --check-docs` passes. |
| `docs/first-play.md` | Labeled-prerelease install section | ✓ VERIFIED | Reconciled with the accepted Phase 09 evidence; rights row bound; docs gate passes. |
| `docs/frontend-continuation.md` | Frontend continuation contract and support matrix | ✓ VERIFIED | Support matrix splits the LB2 continuation and both SRAM policies into separate `pass` rows at the settled `ce73ed6d` source; rights row rebound; docs gate passes. |
| `docs/mvs-media.md` | MVS media contract and current acceptance status | ✓ VERIFIED | LB2 route/audio/fresh-process restore/policies recorded as passing bounded local qualification with privately retained receipts; private-media publication pending; docs gate passes. |
| `docs/evidence-schema.md` | Public SDK evidence schema | ✓ VERIFIED | Current-source actual acceptance recorded as passed at the settled source with privately retained receipts; docs gate passes. |
| `docs/audio-contract.md` | Bounded audio callback contract | ✓ VERIFIED | Historical receipt note records the subsequent settled-source pass while keeping FRONT-04 unestablished by the historical result alone; docs gate passes. |
| `tests/consumers/test_verify_delivered_player.py` | Delivered-route regressions | ✓ VERIFIED | 13 tests pass, including `test_sha256sums_rejects_tampered_and_missing_assets`, `test_installed_catalog_rejects_mismatched_core_or_info_bytes`, `test_sound_receipt_rejects_silent_or_missing_wav`, `test_install_doc_has_no_private_paths`, `DownloadSafetyTests`. |
| `10-DEL08-REPORT.md` | Tracked three-class DEL-08 evidence report | ✓ VERIFIED | Tracked at the phase path; contains both release tags, all receipt SHA-256s, three evidence-class labels, no private paths; `test_phase10_report` passes. |
| `tests/consumers/test_phase10_report.py` | Report completeness/privacy regression | ✓ VERIFIED | 6 tests pass, scans both reports. |
| `docs/libfuturo-handoff.md` | Pinned provider handoff | ✓ VERIFIED | Pin, 12 symbols, 8 extensions, SRAM modes, GNSV lifecycle, no URL. |
| `tests/consumers/test_libfuturo_handoff.py` | Handoff contract regression | ✓ VERIFIED | 8 active tests pass (1 optional skip). |
| `10-PHASE-REPORT.md` | Final phase report (repo root) | ✓ VERIFIED | Covers DEL-08 and HOST-01, gate table, Phase 08 unavailable, five Phase 09 passes, settled/earlier provenance, limits; forbidden-path/capture checks pass. |
| `docs/rights-inventory.md` | Public rights inventory bound to shipped bytes | ✓ VERIFIED | Both `899cc4ca` test rows now match the committed bytes: `tests/consumers/test_example_docs.py` recorded `cd827516…` = actual `cd827516…`; `tests/tools/test_verify_playable.py` recorded `15528080…` = actual `15528080…`; `test_public_content` 31/31 OK and docs gate passes. |
| `10-SECURITY.md` | Phase security register | ✓ VERIFIED | `status: verified`, `threats_open: 0`, `asvs_level: 1`; 14 threats closed (one accepted with documented rationale); audit trail and sign-off present. |

### Key Link Verification

| From | To  | Via | Status | Details |
| ---- | --- | --- | ------ | ------- |
| `tools/verify_delivered_player.py` | `tests/consumers/check_package.py` | `verify_player_bundle` | ✓ WIRED | Called; error translation present. |
| `tools/verify_delivered_player.py` | `tests/libretro/retroarch_smoke.py` | `write_frontend_config`, `select_frontend_audio_recording` | ✓ WIRED | Imported as `smoke`; used in the GNFX and sound routes. |
| `docs/releasing.md` | `tools/release_manifest.py` | `release_manifest.py build` invocation | ✓ WIRED | Documented in the runbook. |
| `10-DEL08-REPORT.md` | `local/qualification/phase10/private-evidence-binding.json` | recorded manifest SHA-256 | ✓ WIRED | Report contains `private-evidence-binding` and the recorded `80a5bf2f…`; `test_report_cites_ignored_binding_manifest_sha256` passes. |
| `tests/consumers/test_phase10_report.py` | `10-DEL08-REPORT.md` + `10-PHASE-REPORT.md` | parses reports | ✓ WIRED | Both paths read; 6 tests pass. |
| `local/qualification/phase10/delivered-linux.json` | `v0.4.0-player.1` | distinct release tag | ✓ WIRED | Receipt tag distinct from `v0.4.1-player.1`; GitHub asset digests match. |
| `tests/consumers/test_libfuturo_handoff.py` | `docs/libfuturo-handoff.md` | pin/symbol/extension assertions | ✓ WIRED | Contract test passes. |
| `README.md`, `docs/testing.md`, `docs/sdk-examples.md` | `docs/libfuturo-handoff.md` | `libfuturo-handoff` links | ✓ WIRED | All three contain the link; test asserts README/testing. |
| `10-PHASE-REPORT.md` | `10-DEL08-REPORT.md` | markdown link | ✓ WIRED | Link points at the phase path; target exists. |

### Data-Flow Trace (Level 4)

| Artifact | Data Variable | Source | Produces Real Data | Status |
| -------- | ------------- | ------ | ------------------ | ------ |
| `delivered-gnfx.json` / `delivered-sound.json` | `core_sha256`, `info_sha256`, asset digests | Anonymous release download + `SHA256SUMS` + extracted bundle | Yes — digests match the published `v0.4.1-player.1` assets verified via GitHub | ✓ FLOWING |
| `delivered-linux.json` | `core_sha256`, `info_sha256`, member digests | Anonymous `v0.4.0-player.1` download + `SHA256SUMS` | Yes — digests match the published Linux assets | ✓ FLOWING |
| `private-evidence-binding.json` | receipt SHA-256s, validator outcomes | Retained private receipts + re-run validators | Yes — Phase 08 receipt hash and Phase 09 pass outcomes independently re-confirmed | ✓ FLOWING |

### Behavioral Spot-Checks

| Behavior | Command | Result | Status |
| -------- | ------- | ------ | ------ |
| Docs/rights gate | `python3 tools/verify_playable.py --check-docs` | `Phase 04 documentation gate passed.` (exit 0) | ✓ PASS |
| Public-content inventory + release consumer | `python3 -B -m unittest tests.workflow.test_public_content -v` | Ran 31, OK | ✓ PASS |
| Release consumer regressions | `python3 -B -m unittest tests.consumers.test_release_consumer -v` | Ran 37, OK | ✓ PASS |
| Phase 08 prohibition scope/privacy/staging | `python3 -B -m unittest tests.workflow.test_phase08_prohibitions -v` | Ran 13, OK | ✓ PASS |
| Delivered-route, handoff and report unit regressions | `python3 -B -m unittest tests.consumers.test_verify_delivered_player tests.consumers.test_libfuturo_handoff tests.consumers.test_phase10_report` | Ran 28, OK (1 optional skip) | ✓ PASS |
| Receipts and ignored binding | inspect `delivered-gnfx.json`/`delivered-sound.json`/`delivered-linux.json`/`private-evidence-binding.json` | All present; pass outcomes; binding SHA `80a5bf2f…` matches the report | ✓ PASS |
| Published prerelease assets | `gh release view v0.4.1-player.1` + anonymous `curl SHA256SUMS` | Not re-run this pass (per instruction); recorded published state unchanged | ? SKIP |
| Full frontend suite (`verify_sdk.py --suite frontend`) | — | Not re-run: includes the live `qualification_frontend_smoke` RetroArch route the verification instruction prohibits; recorded exit 0 in `10-PHASE-REPORT.md`/`10-03-SUMMARY.md` | ? SKIP |

### Probe Execution

Not applicable — this phase declares no `scripts/*/tests/probe-*.sh` probes and is not a migration/tooling probe phase.

### Requirements Coverage

| Requirement | Source Plan | Description | Status | Evidence |
| ----------- | ---------- | ----------- | ------ | -------- |
| DEL-08 | 10-01, 10-02, 10-03 | Maintainer reproduces release→download→install→RetroArch path with public-fixture startup/input/audio/progress/exit evidence and separately bound private commercial-scope evidence. | ✓ SATISFIED | Published `v0.4.1-player.1` with 10 verified assets; GNFX and sound receipts pass with exact delivered core/info; Linux identity receipt; tracked DEL-08 report binds Phase 08/09 receipts; five Phase 09 validators pass; Phase 08 unavailable explicit. |
| HOST-01 | 10-03 | libfuturo integrator has a source-linked handoff covering artifact acquisition, content/BIOS loading, inputs, errors, lifecycle, cadence, progress/save policies mapped onto `lf_*`, with required extensions and adapter work explicit. | ✓ SATISFIED | `docs/libfuturo-handoff.md` pinned to `3986194f`, 12-symbol mapping, 8 extensions, SRAM modes, GNSV lifecycle, out-of-scope list; contract test passes; linked from README/testing/sdk-examples. |

No orphaned requirements: ROADMAP Phase 10 lists exactly DEL-08 and HOST-01, both claimed by plans.

### Decision Coverage

Skipped — no trackable decisions in `10-CONTEXT.md` (`check.decision-coverage-verify` returned `skipped: true`, `total: 0` in the prior pass).

### Test Quality Audit

| Test File | Linked Req | Active | Skipped | Circular | Assertion Level | Verdict |
|-----------|-----------|--------|---------|----------|-----------------|---------|
| `tests/consumers/test_verify_delivered_player.py` | DEL-08 | 13 | 0 | None | Behavioral/value | ✓ PASS |
| `tests/consumers/test_libfuturo_handoff.py` | HOST-01 | 8 | 1 optional (`LIBFUTURO_ROOT`) | None | Value | ✓ PASS |
| `tests/consumers/test_phase10_report.py` | DEL-08 | 6 | 0 | None | Value | ✓ PASS |

**Disabled tests on requirements:** 0. **Circular patterns detected:** 0. **Insufficient assertions:** 0.

### Anti-Patterns Found

| File | Line | Pattern | Severity | Impact |
| ---- | ---- | ------- | -------- | ------ |
| `docs/mvs-media.md` | 1442 | `TODO` inside a quoted description of the pinned MAME source | ℹ️ Info | Not a debt marker in this project's work; it describes the referenced pinned source. |

No `TBD`/`FIXME`/`XXX` markers in any phase-modified file. No stubs or empty implementations. No `placeholder`/`coming soon`/`not yet implemented` markers in the reconciled docs.

### Security Register

`10-SECURITY.md` is present and internally consistent: `status: verified`, `asvs_level: 1`, `threats_open: 0`; 14 threat rows all `closed` (T-10-05 accepted with a documented rationale in the Accepted Risks Log); the audit trail records 14/14 closed on 2026-12-12 and the sign-off is complete. Spot-checks of the cited mitigations hold: `release_manifest.validate_members`/`safe_extract` exist, the downloader uses `safe_extract`, `private_paths.scan_public` exists, and `tools/verify_delivered_player.py` contains no `dlopen`/`otool`/`ctypes` runtime-load path.

### Human Verification Required

None. The live RetroArch route was not re-executed per the verification instruction; the receipts bind the exact published artifact digests, which were independently corroborated against the GitHub release and `SHA256SUMS` in the prior pass. No behavior-unverified truths (behavior_unverified: 0).

### Gaps Summary

No gaps remain. The sole gap from the prior pass — stale `docs/rights-inventory.md` SHA-256 rows for the two test files changed by `899cc4ca` — is closed on committed HEAD `a9e03c3d` ("chore(v0.3): rebind the gap-closure test rows in the rights inventory"). Both rows now record the current bytes at `source_revision 899cc4ca09aa23f5731a5709165dc288f4d2ca43`:

- `tests/consumers/test_example_docs.py`: recorded `cd8275164fb0981d2f2cd5d99cfdbc2a4de6d2b34509e16dad538736d3ae62d8` = actual file digest.
- `tests/tools/test_verify_playable.py`: recorded `155280808b56ae79b7b225b9e603f29250fd09129084cbe5b5392f46083ee9ba` = actual file digest.

Independently confirmed this pass: `python3 tools/verify_playable.py --check-docs` prints `Phase 04 documentation gate passed.` (exit 0); `test_public_content` 31/31 OK; `test_phase08_prohibitions` 13/13 OK; `test_release_consumer` 37/37 OK; focused delivered/handoff/report regressions 28 OK (1 optional skip). `10-PHASE-REPORT.md` records `test_public_content` `OK (31 tests)` and the docs gate pass, which is now accurate.

All three ROADMAP Phase 10 success criteria are achieved:

1. The release→download→install→RetroArch public-fixture path is reproducible via `tools/verify_delivered_player.py` and `docs/releasing.md`/`docs/install-macos.md`, with passing GNFX (startup/input/exit) and sound (48 kHz stereo PCM/progress/exit) receipts bound to the exact published `v0.4.1-player.1` bytes.
2. Separately bound private evidence is retained: Phase 08 is truthfully `unavailable` (no pass claimed), the five Phase 09 validators pass on rebound fresh copies, and the tracked report exposes only receipt SHA-256s and the non-sensitive identity subset.
3. The libfuturo handoff is source-linked and pinned, maps all 12 `lf_*` functions, names the 8 required extensions, documents both SRAM modes and the GNSV receipt/ack lifecycle, and explicitly scopes adapter/registration, BIOS/multi-region, input-port, cadence, save-topology and paired launch/play/return work as consumer-side.

No runtime source, published artifact, or live route changed between the prior pass and this one; the only change is the documentation/rights rebind that closed the gap.

---

_Verified: 2026-12-12T22:18:57Z_
_Verifier: Claude (gsd-verifier)_
