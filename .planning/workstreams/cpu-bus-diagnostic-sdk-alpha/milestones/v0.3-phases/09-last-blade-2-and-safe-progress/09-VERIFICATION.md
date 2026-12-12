---
phase: 09-last-blade-2-and-safe-progress
verified: 2026-12-12T22:31:23Z
status: passed
score: 8/8 must-haves verified
covered_files:
  - ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/09-last-blade-2-and-safe-progress/09-01-PLAN.md"
  - ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/09-last-blade-2-and-safe-progress/09-01-SUMMARY.md"
  - ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/09-last-blade-2-and-safe-progress/09-02-PLAN.md"
  - ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/09-last-blade-2-and-safe-progress/09-02-SUMMARY.md"
  - ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/09-last-blade-2-and-safe-progress/09-03-PLAN.md"
  - ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/09-last-blade-2-and-safe-progress/09-03-SUMMARY.md"
  - ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/09-last-blade-2-and-safe-progress/09-04-PLAN.md"
  - ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/09-last-blade-2-and-safe-progress/09-04-SUMMARY.md"
  - ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/09-last-blade-2-and-safe-progress/09-05-PLAN.md"
  - ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/09-last-blade-2-and-safe-progress/09-05-SUMMARY.md"
  - ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/09-last-blade-2-and-safe-progress/09-06-PLAN.md"
  - ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/09-last-blade-2-and-safe-progress/09-06-SUMMARY.md"
  - "CMakePresets.json"
  - "README.md"
  - "docs/audio-contract.md"
  - "docs/evidence-schema.md"
  - "docs/first-play.md"
  - "docs/frontend-continuation.md"
  - "docs/mvs-media.md"
  - "docs/releasing.md"
  - "docs/rights-inventory.md"
  - "include/glueyneo/glueyneo.h"
  - "src/host/mvs_archive.c"
  - "src/instance.c"
  - "src/libretro/libretro_core.c"
  - "src/mvs/mvs_bus.c"
  - "tests/consumers/test_example_docs.py"
  - "tests/fixture/rights-manifest.json"
  - "tests/libretro/retroarch_smoke.py"
  - "tests/libretro/test_lb2_frontend.py"
  - "tests/libretro/test_retroarch_smoke.py"
  - "tests/mvs/test_mvs.c"
  - "tests/sdk/state_process.c"
  - "tests/sdk/test_state.c"
  - "tests/sdk/test_state_exchange.py"
  - "tests/tools/test_verify_playable.py"
  - "tools/mvs/qualify_local_lb2.py"
covered_digest: "v4:sha256:c53271b464ba03be59d095ae6024625d17671f0c2b029768f0c7a60a6d6b9fd8"
behavior_unverified: 0
overrides_applied: 0
re_verification:
  previous_status: passed
  previous_score: 8/8
  gaps_closed: []
  gaps_remaining: []
  regressions: []
advisory:
  - finding: "tests/tools/test_verify_playable.py ProcessGroupTest reports 4 failures and 4 errors (lane timeout/process-group termination, CRLF/multibyte drain)."
    category: other
    reason: "Pre-existing Phase 04 process-group regressions: the class was added in 6ec63f60 (Phase 04) and tools/verify_playable.py was last changed in 60e3e254 (Phase 08), both before the accepted ce73ed6d campaign. Reproduced in this refresh (27 tests run, 4 failures / 4 errors). Unrelated to LOAD-02/PLAY-02/FRONT-04/STATE-05; the phase's docs gate (--check-docs) passes. The flagged test file was not modified since the prior verified timestamp, so this predates the gap-closure round and is not a regression."
    evidence_status: "reproduced this refresh: python3 -m unittest tests.tools.test_verify_playable.ProcessGroupTest -> 4 failures, 4 errors"
---

# Phase 09: Last Blade 2 and safe progress Verification Report

**Phase Goal:** A player can load the selected Last Blade 2 ZIP into its genuine machine profile, play a bounded P1 match route and restore a supported position across a fresh RetroArch process while existing profiles remain usable.
**Verified:** 2026-12-12T22:31:23Z
**Status:** passed
**Re-verification:** Yes — rights-inventory rebind refresh (a9e03c3d; no runtime source change)

## Goal Achievement

The runtime evidence is unchanged from the accepted campaign. `git diff --name-only ce73ed6d..HEAD -- src include tests/libretro tests/sdk tests/mvs tools/mvs CMakePresets.json` is empty, and `CMakeLists.txt` has no commit since `ce73ed6d`: no owned runtime, build, test-harness or qualification-tool source changed after the settled `ce73ed6d` campaign. Since the prior passed report, two commits landed: `a9e03c3d` rebound the `tests/consumers/test_example_docs.py` and `tests/tools/test_verify_playable.py` rights rows in `docs/rights-inventory.md` to their actual `899cc4ca` bytes (sha256 `cd827516…` and `15528080…`, both confirmed against `git cat-file` at that revision), and `7f7f5e81` superseded the stale Phase 09 narrative lines in `REQUIREMENTS.md`/`STATE.md`. Neither touches runtime source or any covered implementation file except `docs/rights-inventory.md`.

I re-ran all five read-only strict validators against overlay `local/qualification/phase09/current-20261212T154046Z-4ba4fb87a244.env`; every mode returned its pass outcome and exit 0. I also re-ran the docs gate (pass), the decision-coverage gate (7/7), the rights-revision suite (10/10), the CI-policy suite (15/15), the crosswalk-provenance suite (9/9), the example-docs suite (12/12), the docs-fixture consumer suite (12/12), `test_public_content` (31/31), `test_phase08_prohibitions` (13/13) and `test_release_consumer` (37/37). The retained campaign log records every stage `rc=0` (all five validators `rc=0`), the focused isolated CTest 6/6 and the docs gate pass at `ce73ed6d`.

### Observable Truths

| # | Truth | Status | Evidence |
|---|-------|--------|----------|
| 1 | Both selected MSX and LB2 ZIP layouts load without renaming or rebuilding; verified renamed members and unambiguous extra revisions are accepted; ambiguous or incompatible inputs reject explicitly. | ✓ VERIFIED | `mvs_lb2_import_contract`, `mvs_import_contract`, `mvs_media_contract`, `mvs_import_mutation`, `mvs_failure_diagnostics` are registered CTest targets (CMakeLists.txt:1029-1087) at unchanged source. LB2 profile additive in `include/glueyneo/glueyneo.h` (`GN_MVS_PROFILE_LB2` = 0x4c42324d line 31, `GN_MVS_LB2_SAMPLES_BYTES` line 76, `GN_MVS_LB2_MAX_MEDIA_BYTES` line 78) and `src/host/mvs_archive.c` (`selected_lb2_sources` line 281, `SELECTED_PROFILE_LB2` mapping lines 345-417). Current-source input-compatibility receipt `status: pass`; strict validator re-passed exit 0. |
| 2 | In actual RetroArch, the admitted LB2 set advances through title/start and character selection into an active match with P1 movement and attacks, coherent video and representative sound through a genuine LB2 profile. | ✓ VERIFIED | Route receipt `lb2-route.json` `status: pass` with 4 active-input events and 8 captures (re-parsed this refresh); strict `--mode route --validate-receipt` re-passed exit 0. Audio receipt `lb2-audio.json` `status: pass` with action/omission runs and the comparison block; strict `--mode audio --validate-receipt` re-passed exit 0. |
| 3 | A LB2 player saves and restores a supported position in actual RetroArch, including a fresh process, with subsequent guest/video/audio/time behavior matching the declared continuation and SRAM policy. | ✓ VERIFIED | `lb2-fresh-continuation.json` and `lb2-fresh-policies.json` both `status: pass` with bound private reports (8,280 / 18,364 bytes; sizes and sha256 `1745e301…` / `f16889ed…` confirmed on disk). Continuation records `exporter_exited_before_importer: true`, exporter/importer exit 0, equal saved/restored memory (`saved_mem_sha256 == restored_mem_sha256`), 4 suffix frames and the 31-assertion independent reset-prefix witness with guest/video/PCM/cycle outputs. Policies record `restore-history` and `preserve-current` both `pass` with autosave 0. Strict `--mode continuation` and `--mode policies` re-passed exit 0. |
| 4 | A host can identify the new board/media/configuration and separate state, replay, save and ABI compatibility; wrong-game or incompatible restoration rejects without mutation; valid older snapshots remain restorable. | ✓ VERIFIED | `mvs_lb2_state_contract`, `sdk_state_identity`, `sdk_state_hostile`, `sdk_state_controls`, `libretro_mvs_state_rejection`, `libretro_mvs_retention` are registered CTest targets at HEAD (CMakeLists.txt:1463-1509, 947-951). `src/instance.c` exposes `gn_state_compatibility_v1` (line 4573) and `gn_state_restore_v1` (line 4461), stages restore resources and applies the sound rebind (line 4331) before the no-failure apply. |
| 5 | Existing selected-profile, GNFX and GNMV loading/progress behavior and per-instance isolation remain valid; historical-SRAM and preserve-current-SRAM behavior remain distinct. | ✓ VERIFIED | `libretro_mvs_retention`, `mvs_lb2_isolation_contract`, `sdk_state_isolation`, `sdk_state_repeat`, `libretro_mvs_save_ram_contract` registered at HEAD. The policies private report records distinct `restore-history`/`preserve-current` outcomes with autosave 0 and exporter-exited-before-importer. |
| 6 | All actual modes revalidate against the settled evidence-owning source (09-05 must-have). | ✓ VERIFIED | All five `--validate-receipt` modes return their pass outcome and exit 0 against the `ce73ed6d` receipts in this refresh. The campaign log records all five stage validations `rc=0`; `git diff` confirms no runtime source change since `ce73ed6d`. |
| 7 | The fresh importer observes its synchronous restore marker live; the restore boundary is derived from the marker plus the last pre-pause MVS video record; generated regressions and independent review are complete (09-06 must-haves). | ✓ VERIFIED | `_wait_continuation_restore_boundary` in `tests/libretro/retroarch_smoke.py` reads the flushed owned logfile and binds marker, payload ordinal and pre-pause video boundary; `ContinuationRestoreBoundaryTests` (test file line 10433) covers live, buffered-only and old-failure controls; independent review is complete (`09-REVIEW.md`, 0 critical / 6 warning / 6 info) with every finding dispositioned in `09-REVIEW-DISPOSITION.md` (3 fixed, 3 deferred with rationale, 6 info deferred/skipped). Documented deviation: the implementation uses the flushed owned logfile rather than the plan's literal `process-output.log`, because the pinned RetroArch build buffers stdout. The behavior intent — observe the marker while the importer is alive — is met. |
| 8 | Player instructions, the no-launch validator, privacy controls and the eight prohibitions are complete. | ✓ VERIFIED | `python3 tools/verify_playable.py --check-docs` passes exit 0. `README.md`, `docs/first-play.md`, `docs/mvs-media.md`, `docs/evidence-schema.md`, `docs/audio-contract.md`, `docs/releasing.md` and `docs/frontend-continuation.md` state the current-source route, audio, fresh-process restore and both SRAM policies pass the bounded local qualification, while private-media acceptance and package publication remain pending. `docs/frontend-continuation.md` carries one LB2 policy row per policy: `block_sram_overwrite=false` → "Exact historical continuation for the measured route", `block_sram_overwrite=true` → "Preserve-current SRAM only; not exact historical whole-machine continuation" (lines 155-156). `tests/consumers/test_example_docs.py::validate_evidence_matrices` enforces both the measured public pair and the distinct LB2 pair; the sanitized fixture in `tests/tools/test_verify_playable.py::DocumentationCopies` copies `docs/install-macos.md` and `docs/libfuturo-handoff.md` so the docs gate reproduces. P09-01..P09-08 are `status: resolved` in `09-04-PLAN.md` and `09-SOURCE-AUDIT.md`; all 22 named prohibition test methods exist at HEAD (0 missing); the 243-test LB2 suite and 409-test smoke suite pass are recorded at the unchanged source (test files unchanged since `ce73ed6d`). |

**Score:** 8/8 truths verified (0 present, behavior-unverified)

### Required Artifacts

| Artifact | Expected | Status | Details |
|----------|----------|--------|---------|
| `include/glueyneo/glueyneo.h` | Additive LB2 profile and profile-specific sample/media bounds | ✓ VERIFIED | `GN_MVS_PROFILE_LB2` (0x4c42324d, line 31), `GN_MVS_LB2_SAMPLES_BYTES` (0x1000000, line 76), `GN_MVS_LB2_MAX_MEDIA_BYTES` (70 MiB, line 78); existing constants retained. Unchanged since `ce73ed6d`. |
| `src/host/mvs_archive.c` | Selected LB2 source table and normalized GNMV v3 image | ✓ VERIFIED | `selected_lb2_sources` (line 281), `SELECTED_PROFILE_LB2` mapping (lines 345-417), LB2 output bound; profile maps to `GN_MVS_PROFILE_LB2`. Unchanged since `ce73ed6d`. |
| `src/instance.c` | Profile-aware compatibility, capture/restore and staged rejection | ✓ VERIFIED | `gn_state_compatibility_v1` (line 4573), `gn_state_restore_v1` (line 4461); staged candidate parsing and `gn_mvs_sound_prepare_state_rebind` (line 4331) before apply. Unchanged since `ce73ed6d`. |
| `src/mvs/mvs_bus.c` / `src/libretro/libretro_core.c` | Profile-bounded sample callbacks and completed-frame video/audio submission | ✓ VERIFIED | `gn_mvs_sound_prepare_state_rebind` in `mvs_bus.c`; `audio_batch_cb`/`audio_cb` submission and `load_content_buffer` admission in `libretro_core.c`. Unchanged since `ce73ed6d`. |
| `tools/mvs/qualify_local_lb2.py` | Route/audio/continuation/policies/input-compatibility modes and strict receipt validation | ✓ VERIFIED | Modes and `--validate-receipt` present; all five validators re-pass on the current-source receipts. Unchanged since `ce73ed6d`. |
| `tests/libretro/test_lb2_frontend.py` | Synthetic fail-closed route, receipt, callback-boundary, fresh-process and policy controls | ✓ VERIFIED | 243 tests pass (recorded at unchanged source), including the P09-01 control and the FreshSramPolicyTests policy controls. Unchanged since `ce73ed6d`. |
| `tests/libretro/retroarch_smoke.py` | Bounded two-port input-only BSV, process-local lifecycle, restore-marker observation | ✓ VERIFIED | Restore boundary at `_wait_continuation_restore_boundary`; witness `09524ad5…` matches the manifests. Unchanged since `ce73ed6d`. |
| `tests/libretro/test_retroarch_smoke.py` | Two-port codec, lifecycle, command-boundary, restore-boundary regressions | ✓ VERIFIED | 409 tests pass with 1 platform/Swift-helper skip (recorded at unchanged source); `ContinuationRestoreBoundaryTests` present at line 10433. Unchanged since `ce73ed6d`. |
| `tests/sdk/state_process.c` | Independent native exporter/importer witness | ✓ VERIFIED | `local-export`/`local-import`/`frontend-import`/`local-seeded-history-fixture`; isolated binary built at `ce73ed6d` (embedded `source_revision: ce73ed6d8a25`). Unchanged since `ce73ed6d`. |
| `tests/sdk/test_state_exchange.py` | Distinct-process independent-prefix LB2 continuation witness | ✓ VERIFIED | Seeded history, local supervisor, process and exchange modes. Unchanged since `ce73ed6d`. |
| `tests/sdk/test_state.c` | LB2 identity, hostile import, continuation and old-snapshot controls | ✓ VERIFIED | LB2 profile assertions and old-snapshot continuation. Unchanged since `ce73ed6d`. |
| `docs/frontend-continuation.md` | Measured transport, continuation and policy scope, accepted campaign | ✓ VERIFIED | Support matrix carries one LB2 policy row per policy: `block_sram_overwrite=false` → `pass` with "Exact historical continuation for the measured route"; `block_sram_overwrite=true` → `pass` with "Preserve-current SRAM only; not exact historical whole-machine continuation" (lines 155-156). Fresh-process continuation row records `pass` at `ce73ed6d`. The rights manifest binds the new bytes (`e2bdd45e…`, 30,675 bytes). |
| `docs/first-play.md` / `README.md` | Player route, controls, progress/support boundary | ✓ VERIFIED | Both state the current-source LB2 route, audio, restore and both policies pass the bounded local qualification with privately retained receipts; private-media acceptance and package publication remain pending. Docs gate passes. |
| `docs/mvs-media.md` | Selected media contract and current acceptance boundary | ✓ VERIFIED | States the LB2 route, audio, fresh-process restore and both SRAM policies pass the bounded local qualification; private-media publication remains pending. |
| `docs/audio-contract.md` | Audio claim scope and current acceptance boundary | ✓ VERIFIED | Task-03 continuation/SRAM evidence "subsequently passed at the settled source with privately retained receipts"; the historical result alone still does not establish FRONT-04. |
| `docs/evidence-schema.md` | Public schema scope and current acceptance boundary | ✓ VERIFIED | Current-source actual acceptance passed at the settled source with privately retained receipts; the public schema still carries only the fixed outcome. |
| `docs/releasing.md` | Release gate scope and current acceptance boundary | ✓ VERIFIED | Current-source LB2 route, audio, fresh-process restore and both SRAM policies pass the bounded local qualification; player delivery and anonymous-download qualification remain pending the shipping workflow. |
| `docs/rights-inventory.md` | Rights inventory bound to the current fixture manifest and current test bytes | ✓ VERIFIED | Outer fixture-manifest row binds `tests/fixture/rights-manifest.json` sha256 `87fa9e7e…` at `fe5ba06d`; `test_example_docs.py` binds `cd827516…` and `test_verify_playable.py` binds `15528080…`, both at `899cc4ca` (rebound in `a9e03c3d`); hashes match the actual files and the `899cc4ca` blob bytes. `RightsRevisionTest` passes 10/10. |
| `tests/fixture/rights-manifest.json` | Tracked documentation and fixture identities | ✓ VERIFIED | `docs/frontend-continuation.md` row binds `e2bdd45e…` / 30,675 bytes at `899cc4ca`; the file's own sha256 is `87fa9e7e…`, matching the inventory. |
| `tests/consumers/test_example_docs.py` | Evidence-matrix contract, including the split LB2 policy pair | ✓ VERIFIED | `validate_evidence_matrices` now separates the measured public MSX pair from the private-evidence LB2 pair and requires both LB2 rows with their claim/limit phrases; suite passes 12/12. |
| `tests/tools/test_verify_playable.py` | Sanitized docs fixture and rights/docs gates | ✓ VERIFIED | `DocumentationCopies` copies `docs/install-macos.md` and `docs/libfuturo-handoff.md` so the docs gate reproduces; `CrosswalkProvenanceTest` 9/9, `RightsRevisionTest` 10/10, `ConsumerInputTest` 12/12. |
| `CMakePresets.json` | Isolated debug build/CTest that cannot overwrite pinned cores | ✓ VERIFIED | `owned-debug`, `owned-debug-isolated` presets present. Unchanged since `ce73ed6d`. |

### Key Link Verification

| From | To | Via | Status | Details |
|------|----|-----|--------|---------|
| `src/host/mvs_archive.c` | `src/instance.c` | Verified GNMV v3 LB2 image and atomic native admission | WIRED | `SELECTED_PROFILE_LB2` → `GN_MVS_PROFILE_LB2`; profile-specific media bound and `load_content_buffer` admission. |
| `src/mvs/mvs_bus.c` | `src/libretro/libretro_core.c` | Profile-bounded sample callbacks and completed-frame submission | WIRED | `gn_mvs_sound_prepare_state_rebind`; `audio_batch_cb`/`audio_cb` calls. |
| `tools/mvs/qualify_local_lb2.py` | `tests/libretro/retroarch_smoke.py` | Actual pinned RetroArch invocation and callback capture | WIRED | `load_smoke()` imports the harness; current-source completion records exist. |
| `gn_state_compatibility_v1` | `gn_state_restore_v1` | Loaded profile/config/media and separate format/replay/save/ABI fields | WIRED | Separate identity checks in `src/instance.c`; wrong-profile rejection before mutation. |
| `src/instance.c` staged restore | `gn_mvs_sound_prepare_state_rebind` | Destination-owned profile extents prepared before no-failure apply | WIRED | Rebind precedes the CPU apply; failure paths discard staged candidates. |
| `tests/sdk/state_process.c` | `tests/sdk/test_state_exchange.py` | Exporter termination, independent importer, reset-prefix witness | WIRED | `local-export`/`local-import` modes; the seeded supervisor exercises the paired proof. |
| Fixed P1/P2 schedule | Actual Libretro input-state callback | Input-only BSV and exact ordered masks | WIRED | Current input-compatibility and route receipts pass their strict validators. |
| Completed neutral capture | Fresh importer suffix | HALT_REPLAY, SAVE_STATE, exporter death, LOAD_STATE, PLAY_REPLAY_SLOT | WIRED | Current continuation receipt records exporter death, payload match and suffix witness. |
| `block_sram_overwrite` | Independent policy witness | Historical vs hybrid with autosave off | WIRED | Current policies receipt records historical and current outcomes, autosave 0; the public matrix records one row per policy. |
| `README.md` / `docs/first-play.md` | `docs/frontend-continuation.md` support matrix | Player-facing acceptance wording and measured operation matrix | WIRED | Player and technical docs agree with the `ce73ed6d` matrix rows; docs gate passes. |
| `tests/consumers/test_example_docs.py` | `docs/frontend-continuation.md` matrix | `validate_evidence_matrices` requires the measured pair and the split LB2 pair | WIRED | Suite passes 12/12; each policy row must carry its own claim/limit phrase. |
| `tests/tools/test_verify_playable.py` fixture | `docs/install-macos.md`, `docs/libfuturo-handoff.md` | `DocumentationCopies` copies the Phase 10 linked guides | WIRED | `ConsumerInputTest` passes 12/12; docs gate reproduces in the sanitized fixture. |
| `docs/rights-inventory.md` | `tests/fixture/rights-manifest.json`, `tests/consumers/test_example_docs.py`, `tests/tools/test_verify_playable.py` | Current first-party source hashes | WIRED | Inventory rows match actual file bytes and `899cc4ca` blobs; `RightsRevisionTest` 10/10 and `test_public_content` 31/31 pass. |

### Data-Flow Trace (Level 4)

| Artifact | Data Variable | Source | Produces Real Data | Status |
|----------|---------------|--------|--------------------|--------|
| LB2 normalized image | GNMV v3 payload | `src/host/mvs_archive.c` selected LB2 sources | Yes — profile-mapped normalized media | ✓ FLOWING |
| Frontend video/audio | Completed frames and PCM | `src/libretro/libretro_core.c` MVS advance | Yes — actual route/audio receipts | ✓ FLOWING |
| State restore | GNST sections | `src/instance.c` staged restore | Yes — 8,280-byte continuation private report | ✓ FLOWING |
| SRAM policy | Historical/current SRAM | Frontend policy + independent witness | Yes — 18,364-byte policies private report | ✓ FLOWING |

### Behavioral Spot-Checks

| Behavior | Command | Result | Status |
|----------|---------|--------|--------|
| Input compatibility receipt | `qualify_local_lb2.py --mode input-compatibility --validate-receipt` | `LB2_INPUT_COMPATIBILITY {"outcome":"pass"}`, exit 0 | ✓ PASS |
| Route receipt | `--mode route --validate-receipt` | `LB2_LOCAL_ROUTE {"outcome":"pass"}`, exit 0 | ✓ PASS |
| Matched audio receipt | `--mode audio --validate-receipt` | `LB2_LOCAL_AUDIO {"outcome":"pass"}`, exit 0 | ✓ PASS |
| Fresh-process continuation receipt | `--mode continuation --validate-receipt` | `LB2_LOCAL_CONTINUATION {"outcome":"pass"}`, exit 0 | ✓ PASS |
| Both SRAM policies receipt | `--mode policies --validate-receipt` | `LB2_LOCAL_POLICIES {"outcome":"pass"}`, exit 0 | ✓ PASS |
| Docs gate | `python3 tools/verify_playable.py --check-docs` | `Phase 04 documentation gate passed.`, exit 0 | ✓ PASS |
| Decision coverage | `check decision-coverage-verify {phase_dir} {context}` | 7/7 decisions honored, exit 0 | ✓ PASS |
| Crosswalk provenance (contracts) | `python3 -m unittest tests.tools.test_verify_playable.CrosswalkProvenanceTest` | 9 tests OK | ✓ PASS |
| CI policy | `python3 -m unittest tests.workflow.test_ci_policy` | 15 tests OK | ✓ PASS |
| Rights revisions | `python3 -m unittest tests.tools.test_verify_playable.RightsRevisionTest` | 10 tests OK | ✓ PASS |
| Example docs contract | `PYTHONPATH=tests/consumers python3 -m unittest tests.consumers.test_example_docs` | 12 tests OK (141 assertions) | ✓ PASS |
| Docs fixture consumer | `python3 -m unittest tests.tools.test_verify_playable.ConsumerInputTest` | 12 tests OK | ✓ PASS |
| Public content | `python3 -m unittest tests.workflow.test_public_content` | 31 tests OK | ✓ PASS |
| Phase 08 prohibitions | `python3 -m unittest tests.workflow.test_phase08_prohibitions` | 13 tests OK | ✓ PASS |
| Release consumer | `python3 -m unittest tests.consumers.test_release_consumer` | 37 tests OK | ✓ PASS |
| Campaign gates log | `local/qualification/phase09/current-20261212T154046Z-4ba4fb87a244-logs/campaign.log` | all stages `rc=0`; five validators `rc=0` at `ce73ed6d` | ✓ PASS |
| Campaign gates log (preflight/CTest/docs) | `...-logs-gates/gates.log` | preflight pass; CTest 6/6; docs gate pass at `ce73ed6d` | ✓ PASS |
| LB2 frontend controls | `python3 -m unittest tests.libretro.test_lb2_frontend` | 243 tests OK (recorded at unchanged source; not re-run in this refresh) | ✓ PASS (recorded) |
| RetroArch smoke suite | `python3 tests/libretro/test_retroarch_smoke.py` | 409 tests OK, 1 skipped (recorded at unchanged source; not re-run in this refresh) | ✓ PASS (recorded) |

### Probe Execution

The phase's no-launch probes are the qualification tool's `--validate-receipt` modes. All five were executed from the repository root in this refresh against the current-source receipts and returned their pass outcome with exit 0 (see Behavioral Spot-Checks). No `scripts/*/tests/probe-*.sh` probes are declared for this phase.

### Requirements Coverage

| Requirement | Source Plan | Description | Status | Evidence |
|-------------|-------------|-------------|--------|----------|
| LOAD-02 | 09-01, 09-04, 09-05 | Both selected MSX and LB2 ZIP layouts, verified renamed members and unambiguous extra revisions, without renaming/rebuilding. | ✓ SATISFIED | Public import/media/mutation tests registered at unchanged source; current-source input-compatibility receipt passes its strict validator. |
| PLAY-02 | 09-01, 09-03, 09-04, 09-05 | Actual LB2 title/start, selection, active match, P1 movement/attacks, coherent video and representative sound. | ✓ SATISFIED | Current-source route and audio receipts pass their strict validators; core/observed-core hashes match the accepted campaign. |
| FRONT-04 | 09-02, 09-03, 09-04, 09-05 | Save/restore a supported position through actual RetroArch, including a fresh process, with declared continuation/SRAM policy. | ✓ SATISFIED | Current-source continuation and both policies receipts pass their strict validators; private reports record exporter-before-importer, payload match, suffix witness and distinct historical/current SRAM. |
| STATE-05 | 09-02, 09-04, 09-05 | Identify new board/media/config and separate state/replay/save/ABI; reject incompatible restore without mutation; retain existing contracts. | ✓ SATISFIED | Native identity/hostile/rejection/old-snapshot/isolation CTest targets registered at HEAD; no source change since the accepted revision. |

No orphaned requirements: REQUIREMENTS.md maps exactly LOAD-02, PLAY-02, FRONT-04 and STATE-05 to Phase 09, and all four appear in plan frontmatter. The REQUIREMENTS.md traceability table, ROADMAP.md and the STATE.md frontmatter record Phase 09 and all four requirements complete.

### Test Quality Audit

| Test File | Linked Req | Active | Skipped | Circular | Assertion Level | Verdict |
|-----------|-----------|--------|---------|----------|-----------------|---------|
| `tests/libretro/test_lb2_frontend.py` | LOAD-02, PLAY-02, FRONT-04, STATE-05 | Yes | None found | No | Behavioral / value | Sufficient |
| `tests/sdk/test_state_exchange.py` | FRONT-04, STATE-05 | Yes | None found | No (external oracle) | Behavioral | Sufficient |
| `tests/sdk/test_state.c` | STATE-05 | Yes | None found | No | Behavioral / value | Sufficient |
| `tests/libretro/test_retroarch_smoke.py` | PLAY-02, FRONT-04 | Yes | 1 (macOS/Swift native-capture helper, not requirement-proving) | No | Behavioral | Sufficient |
| `tools/mvs/qualify_local_lb2.py` receipt validators | All four | Yes | N/A | No | Behavioral, independent raw revalidation | Sufficient |
| `tests/consumers/test_example_docs.py` | All four (docs matrix) | Yes | None found | No | Contract / negative controls | Sufficient |
| `tests/tools/test_verify_playable.py` (docs/rights gates) | All four (docs/privacy) | Yes | None found | No | Contract / negative controls | Sufficient |

**Disabled tests on requirements:** 0.
**Circular patterns detected:** 0.
**Insufficient assertions:** 0.

### Decision Coverage

All 7 trackable CONTEXT.md decisions are honored by shipped artifacts (`check decision-coverage-verify`: 7/7, handler message "All trackable CONTEXT.md decisions are honored by shipped artifacts.").

### Anti-Patterns Found

No `TBD`, `FIXME` or `XXX` debt markers in the phase-modified files, including the docs-contract files aligned in this refresh. The only `TBD` strings in `tests/tools/test_verify_playable.py` (lines 1813-1814) are deliberate negative-control fixture text that proves the docs gate rejects uncontrolled review states; they are not debt markers. No stub implementations or hardcoded-empty data paths in the reviewed LB2/state code. One benign comment in `tests/libretro/retroarch_smoke.py` mentions an "empty placeholder" log file used only for local diagnosis.

### Advisory (New Scope, Unevidenced)

| # | Finding | Category | Why Advisory |
|---|---------|----------|--------------|
| 1 | `tests/tools/test_verify_playable.py` `ProcessGroupTest` has 4 failures and 4 errors (lane timeout/process-group termination, CRLF/multibyte drain). | other | Pre-existing Phase 04 process-group regressions; the class was added in `6ec63f60` (Phase 04) and `tools/verify_playable.py` was last changed in `60e3e254` (Phase 08), both before the accepted campaign. Reproduced in this refresh. Unrelated to LOAD-02/PLAY-02/FRONT-04/STATE-05; the flagged test file was not modified since the prior verified timestamp, so this predates the gap-closure round and is not a regression. The phase's docs gate (`--check-docs`) passes. |

### Bookkeeping caveats (not runtime failures)

- **Focused CTest `sdk_state_process`.** The isolated runner is intentionally built at the accepted revision `ce73ed6d` because the receipts bind its bytes; rebuilding is forbidden. The campaign's `gates.log` records the focused isolated CTest at 6/6, including `sdk_state_process` passing (31.23 s). At current HEAD `7f7f5e81` the binary's embedded `source_revision` remains `ce73ed6d8a25`; re-running the focused test now would fail its `source_revision == git rev-parse --short=12 HEAD` identity check. No runtime source changed between `ce73ed6d` and HEAD. This is a bookkeeping-revision artifact, not a runtime defect.
- **Deferred review warnings.** `09-REVIEW-DISPOSITION.md` defers WR-01, WR-02 and WR-06 with rationale: the actual campaign passes at the current caps, and the correct future fix is an explicit stage-deadline parameter rather than mutating the frontend lifetime cap. These are test-harness robustness items, not runtime defects, and they do not block any must-have.
- **Stale planning narrative (resolved).** The prior report noted that `REQUIREMENTS.md:163-165` and `STATE.md:28` still carried a historical "FRONT-04 remains pending" sentence and a Phase 09 Plan 09-05 focus line. Commit `7f7f5e81` superseded both: REQUIREMENTS.md now states all three v0.3 phases are complete, and STATE.md's current focus is the v0.3 milestone close. These remain planning-doc bookkeeping lines and affect no must-have or player claim.

### Human Verification Required

None. All must-have truths are backed by passing automated validators and receipts. The phase is user-facing, but every claimed behavior is covered by the bounded actual campaign and its strict no-launch validators; no new runtime behavior changed in this refresh.

### Gaps Summary

No blocking gaps. The player-facing goal is achieved and demonstrated on the settled source: both ZIP layouts load, the genuine LB2 profile plays the bounded P1 match route with matched audio, a fresh RetroArch process restores the neutral checkpoint, and both SRAM policies produce their distinct outcomes. All five strict no-launch validators pass on the current-source receipts, the runtime source is unchanged from the accepted revision, and all eight prohibitions are resolved with named, passing controls.

The rights-inventory rebind is confirmed: `docs/rights-inventory.md` now binds the current `tests/consumers/test_example_docs.py` and `tests/tools/test_verify_playable.py` bytes at `899cc4ca`, both hashes match the actual files, and the rights/docs gates pass. The remaining pending statements are the intended private-media-acceptance and package-publication gates, not LB2 runtime claims.

---

_Verified: 2026-12-12T22:31:23Z_
_Verifier: Claude (gsd-verifier)_
