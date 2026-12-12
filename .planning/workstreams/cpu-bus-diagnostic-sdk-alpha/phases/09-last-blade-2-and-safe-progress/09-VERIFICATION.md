---
phase: 09-last-blade-2-and-safe-progress
verified: 2026-12-12T18:05:00Z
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
  - "docs/first-play.md"
  - "docs/frontend-continuation.md"
  - "docs/rights-inventory.md"
  - "include/glueyneo/glueyneo.h"
  - "src/host/mvs_archive.c"
  - "src/instance.c"
  - "src/libretro/libretro_core.c"
  - "src/mvs/mvs_bus.c"
  - "tests/fixture/rights-manifest.json"
  - "tests/libretro/retroarch_smoke.py"
  - "tests/libretro/test_lb2_frontend.py"
  - "tests/libretro/test_retroarch_smoke.py"
  - "tests/mvs/test_mvs.c"
  - "tests/sdk/state_process.c"
  - "tests/sdk/test_state.c"
  - "tests/sdk/test_state_exchange.py"
  - "tools/mvs/qualify_local_lb2.py"
covered_digest: "v4:sha256:75804b5024f09b3ff1720cd94bcaef2ecb194a79f8427954360445f342690c21"
behavior_unverified: 0
overrides_applied: 0
re_verification:
  previous_status: gaps_found
  previous_score: 6/8
  gaps_closed:
    - "All actual modes revalidate against the settled evidence-owning source"
    - "The phase's eight prohibitions P09-01..P09-08 are resolved or explicitly dismissed"
  gaps_remaining: []
  regressions: []
---

# Phase 09: Last Blade 2 and safe progress Verification Report

**Phase Goal:** A player can load the selected Last Blade 2 ZIP into its genuine machine profile, play a bounded P1 match route and restore a supported position across a fresh RetroArch process while existing profiles remain usable.
**Verified:** 2026-12-12T18:05:00Z
**Status:** passed
**Re-verification:** Yes — after gap closure

## Goal Achievement

Both prior blockers are closed in the codebase and in the current-source evidence:

1. **Evidence currency.** The accepted campaign was re-run on the settled source. The final ordered actual campaign at `ce73ed6d` passed input compatibility, fixed route, matched audio, fresh-process continuation, both SRAM policies and all five strict no-launch validators. I re-ran all five `--validate-receipt` modes myself against overlay `local/qualification/phase09/current-20261212T154046Z-4ba4fb87a244.env`; every mode returned `{"outcome":"pass"}` and exit 0. The receipts under `...-{input-compat,route,audio}/` report `status: pass` with substantive payloads (route: 4 active-input events, 8 captures; audio: 2 runs with a full comparison block; continuation: 8,280-byte private report; policies: 18,364-byte private report).
2. **Prohibitions.** P09-01..P09-08 are now `status: resolved` in `09-04-PLAN.md` frontmatter, each with a named verification control, and `09-SOURCE-AUDIT.md` section "Prohibition resolution (2026-12-12)" records the disposition. All 20 named test methods referenced there exist and pass (verified individually and via the full `tests.libretro.test_lb2_frontend` run of 243 tests).

The runtime source is unchanged between the accepted revision `ce73ed6d` and current HEAD `6fe03898`: `git diff --stat ce73ed6d..HEAD` touches only two SUMMARY files, `docs/frontend-continuation.md`, `docs/rights-inventory.md` and `tests/fixture/rights-manifest.json`. `bf52a2c1`, `1969f382` and `6fe03898` are documentation/rights bookkeeping only.

### Observable Truths

| # | Truth | Status | Evidence |
|---|-------|--------|----------|
| 1 | Both selected MSX and LB2 ZIP layouts load without renaming or rebuilding; verified renamed members and unambiguous extra revisions are accepted; ambiguous or incompatible inputs reject explicitly. | ✓ VERIFIED | `mvs_lb2_import_contract`, `mvs_import_contract`, `mvs_media_contract`, `mvs_import_mutation`, `mvs_failure_diagnostics` pass in the current `owned-debug` build. LB2 profile additive in `include/glueyneo/glueyneo.h` (`GN_MVS_PROFILE_LB2`, `GN_MVS_LB2_SAMPLES_BYTES`, `GN_MVS_LB2_MAX_MEDIA_BYTES`) and `src/host/mvs_archive.c` (`selected_lb2_sources`, `SELECTED_PROFILE_LB2`). |
| 2 | In actual RetroArch, the admitted LB2 set advances through title/start and character selection into an active match with P1 movement and attacks, coherent video and representative sound through a genuine LB2 profile. | ✓ VERIFIED | Current-source route receipt `...-route/lb2-route.json` reports `status: pass` (4 active-input events, 8 captures, ordered selector inputs); strict `--mode route --validate-receipt` re-passed. Audio receipt `...-audio/lb2-audio.json` reports `status: pass` with 2 runs and the action/omission comparison; strict `--mode audio --validate-receipt` re-passed. |
| 3 | A LB2 player saves and restores a supported position in actual RetroArch, including a fresh process, with subsequent guest/video/audio/time behavior matching the declared continuation and SRAM policy. | ✓ VERIFIED | Current-source `...-audio/lb2-fresh-continuation.json` and `...-audio/lb2-fresh-policies.json` both report `status: pass` with bound private reports (8,280 / 18,364 bytes). Strict `--mode continuation` and `--mode policies` validators re-passed. The 09-05 SUMMARY records exporter-before-importer, container/payload match, four-frame suffix, independent reset-prefix witness, historical vs current SRAM outcomes and autosave 0. |
| 4 | A host can identify the new board/media/configuration and separate state, replay, save and ABI compatibility; wrong-game or incompatible restoration rejects without mutation; valid older snapshots remain restorable. | ✓ VERIFIED | `mvs_lb2_state_contract`, `sdk_state_identity`, `sdk_state_hostile`, `sdk_state_controls`, `libretro_mvs_state_rejection`, `libretro_mvs_retention` pass at HEAD. `src/instance.c` exposes `gn_state_compatibility_v1` and `gn_state_restore_v1`, stages restore resources and applies the sound rebind before the no-failure apply. |
| 5 | Existing selected-profile, GNFX and GNMV loading/progress behavior and per-instance isolation remain valid; historical-SRAM and preserve-current-SRAM behavior remain distinct. | ✓ VERIFIED | `libretro_mvs_retention`, `mvs_lb2_isolation_contract`, `sdk_state_isolation`, `sdk_state_repeat`, `libretro_mvs_save_ram_contract` pass. The policies receipt records distinct historical/current outcomes with autosave off. |
| 6 | All actual modes revalidate against the settled evidence-owning source (09-05 must-have). | ✓ VERIFIED | All five `--validate-receipt` modes (input-compatibility, route, audio, continuation, policies) return `{"outcome":"pass"}` and exit 0 at the settled source. This directly closes the prior gap. |
| 7 | The fresh importer observes its synchronous restore marker live; the restore boundary is derived from the marker plus the last pre-pause MVS video record; generated regressions and independent review are complete (09-06 must-haves). | ✓ VERIFIED | `_wait_continuation_restore_boundary` in `tests/libretro/retroarch_smoke.py` reads the flushed owned logfile and binds marker, payload ordinal and pre-pause video boundary; `ContinuationRestoreBoundaryTests` covers live, buffered-only and old-failure controls; independent review final disposition APPROVE (`09-REVIEW-DISPOSITION.md`). Documented deviation: the implementation uses the flushed owned logfile rather than the plan's literal `process-output.log`, because the pinned RetroArch build buffers stdout (confirmed by review and the 09-06 SUMMARY). The behavior intent — observe the marker while the importer is alive — is met. |
| 8 | Player instructions, the no-launch validator, privacy controls and the eight prohibitions are complete. | ✓ VERIFIED | `python3 tools/verify_playable.py --check-docs` passes. P09-01..P09-08 are `status: resolved` in `09-04-PLAN.md` and `09-SOURCE-AUDIT.md`, each backed by a named control; all 20 referenced test methods exist and pass. |

**Score:** 8/8 truths verified (0 present, behavior-unverified)

### Required Artifacts

| Artifact | Expected | Status | Details |
|----------|----------|--------|---------|
| `include/glueyneo/glueyneo.h` | Additive LB2 profile and profile-specific sample/media bounds | ✓ VERIFIED | `GN_MVS_PROFILE_LB2` (0x4c42324d), `GN_MVS_LB2_SAMPLES_BYTES`, `GN_MVS_LB2_MAX_MEDIA_BYTES`; existing constants retained. |
| `src/host/mvs_archive.c` | Selected LB2 source table and normalized GNMV v3 image | ✓ VERIFIED | `selected_lb2_sources`, `SELECTED_PROFILE_LB2` mapping, LB2 output bound; profile maps to `GN_MVS_PROFILE_LB2`. |
| `src/instance.c` | Profile-aware compatibility, capture/restore and staged rejection | ✓ VERIFIED | `gn_state_compatibility_v1`, `gn_state_restore_v1`; staged candidate parsing and `gn_mvs_sound_prepare_state_rebind` before apply. |
| `src/mvs/mvs_bus.c` / `src/libretro/libretro_core.c` | Profile-bounded sample callbacks and completed-frame video/audio submission | ✓ VERIFIED | `gn_mvs_sound_prepare_state_rebind` in `mvs_bus.c`; `audio_batch_cb`/`audio_cb` submission in `libretro_core.c`; LB2 admission in `load_content_buffer`. |
| `tools/mvs/qualify_local_lb2.py` | Route/audio/continuation/policies/input-compatibility modes and strict receipt validation | ✓ VERIFIED | Modes and `--validate-receipt` present; all five validators re-pass on the current-source receipts. |
| `tests/libretro/test_lb2_frontend.py` | Synthetic fail-closed route, receipt, callback-boundary, fresh-process and policy controls | ✓ VERIFIED | 243 tests pass, including the P09-01 control and the FreshSramPolicyTests policy controls. |
| `tests/libretro/retroarch_smoke.py` | Bounded two-port input-only BSV, process-local lifecycle, restore-marker observation | ✓ VERIFIED | Restore boundary at `_wait_continuation_restore_boundary`; current witness `09524ad5…` matches the manifests. |
| `tests/libretro/test_retroarch_smoke.py` | Two-port codec, lifecycle, command-boundary, restore-boundary regressions | ✓ VERIFIED | 409 tests pass (1 platform/Swift-helper skip); `ContinuationRestoreBoundaryTests` present. |
| `tests/sdk/state_process.c` | Independent native exporter/importer witness | ✓ VERIFIED | `local-export`/`local-import`/`frontend-import`/`local-seeded-history-fixture`; isolated binary built at `ce73ed6d` (embedded `source_revision: ce73ed6d8a25`). |
| `tests/sdk/test_state_exchange.py` | Distinct-process independent-prefix LB2 continuation witness | ✓ VERIFIED | Seeded history, local supervisor, process and exchange modes. |
| `tests/sdk/test_state.c` | LB2 identity, hostile import, continuation and old-snapshot controls | ✓ VERIFIED | LB2 profile assertions and old-snapshot continuation. |
| `docs/frontend-continuation.md` | Measured transport, continuation and policy scope, accepted campaign | ✓ VERIFIED | "Current-source acceptance (2026-12-12)" records the `ce73ed6d` campaign and explicitly supersedes the earlier "incomplete" status. The earlier historical passage at line ~280 is narrative and is marked superseded. |
| `docs/first-play.md` / `README.md` | Player route, controls, progress/support boundary | ✓ VERIFIED | Docs gate passes; public text intentionally retains conservative "pending" language for private media acceptance. |
| `CMakePresets.json` | Isolated debug build/CTest that cannot overwrite pinned cores | ✓ VERIFIED | `owned-debug`, `owned-debug-isolated` presets present. |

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
| `block_sram_overwrite` | Independent policy witness | Historical vs hybrid with autosave off | WIRED | Current policies receipt records historical and current outcomes, autosave 0. |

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
| Input compatibility receipt | `qualify_local_lb2.py --mode input-compatibility --validate-receipt` | `{"outcome":"pass"}`, exit 0 | ✓ PASS |
| Route receipt | `--mode route --validate-receipt` | `{"outcome":"pass"}`, exit 0 | ✓ PASS |
| Matched audio receipt | `--mode audio --validate-receipt` | `{"outcome":"pass"}`, exit 0 | ✓ PASS |
| Fresh-process continuation receipt | `--mode continuation --validate-receipt` | `{"outcome":"pass"}`, exit 0 | ✓ PASS |
| Both SRAM policies receipt | `--mode policies --validate-receipt` | `{"outcome":"pass"}`, exit 0 | ✓ PASS |
| Docs gate | `python3 tools/verify_playable.py --check-docs` | `Phase 04 documentation gate passed.` | ✓ PASS |
| LB2 frontend controls | `python3 -m unittest tests.libretro.test_lb2_frontend` | 243 tests OK | ✓ PASS |
| RetroArch smoke suite | `python3 tests/libretro/test_retroarch_smoke.py` | 409 tests OK (1 skipped) | ✓ PASS |
| Focused isolated CTest | `ctest --test-dir build/owned-debug-isolated -R '^(libretro_lb2_fresh_process_contract\|libretro_lb2_route_contract\|libretro_mvs_retention\|libretro_mvs_state_rejection\|sdk_state_process\|mvs_lb2_isolation_contract)$'` | 5/6 pass; `sdk_state_process` fails on the source-revision identity check only (see Bookkeeping caveat) | ⚠️ BOOKKEEPING |
| Decision coverage | `gsd_run query check.decision-coverage-verify` | 7/7 decisions honored | ✓ PASS |

### Probe Execution

The phase's no-launch probes are the qualification tool's `--validate-receipt` modes. All five were executed from the repository root against the current-source receipts and returned `outcome: pass` with exit 0 (see Behavioral Spot-Checks). No `scripts/*/tests/probe-*.sh` probes are declared for this phase.

### Requirements Coverage

| Requirement | Source Plan | Description | Status | Evidence |
|-------------|-------------|-------------|--------|----------|
| LOAD-02 | 09-01, 09-04, 09-05 | Both selected MSX and LB2 ZIP layouts, verified renamed members and unambiguous extra revisions, without renaming/rebuilding. | ✓ SATISFIED | Public import/media/mutation tests pass; current-source input-compatibility receipt passes its strict validator. |
| PLAY-02 | 09-01, 09-03, 09-04, 09-05 | Actual LB2 title/start, selection, active match, P1 movement/attacks, coherent video and representative sound. | ✓ SATISFIED | Current-source route and audio receipts pass their strict validators; core/observed-core hashes match the accepted campaign. |
| FRONT-04 | 09-02, 09-03, 09-04, 09-05 | Save/restore a supported position through actual RetroArch, including a fresh process, with declared continuation/SRAM policy. | ✓ SATISFIED | Current-source continuation and both policies receipts pass their strict validators; private reports record exporter-before-importer, payload match, suffix witness and distinct historical/current SRAM. |
| STATE-05 | 09-02, 09-04, 09-05 | Identify new board/media/config and separate state/replay/save/ABI; reject incompatible restore without mutation; retain existing contracts. | ✓ SATISFIED | Native identity/hostile/rejection/old-snapshot/isolation tests pass at HEAD. |

No orphaned requirements: REQUIREMENTS.md maps exactly LOAD-02, PLAY-02, FRONT-04 and STATE-05 to Phase 09, and all four appear in plan frontmatter. Note: the `REQUIREMENTS.md` traceability checkbox for FRONT-04 still reads "Pending" — that is stale bookkeeping, not an evidence gap (see Bookkeeping caveat).

### Test Quality Audit

| Test File | Linked Req | Active | Skipped | Circular | Assertion Level | Verdict |
|-----------|-----------|--------|---------|----------|-----------------|---------|
| `tests/libretro/test_lb2_frontend.py` | LOAD-02, PLAY-02, FRONT-04, STATE-05 | Yes | None found | No | Behavioral / value | Sufficient |
| `tests/sdk/test_state_exchange.py` | FRONT-04, STATE-05 | Yes | None found | No (external oracle) | Behavioral | Sufficient |
| `tests/sdk/test_state.c` | STATE-05 | Yes | None found | No | Behavioral / value | Sufficient |
| `tests/libretro/test_retroarch_smoke.py` | PLAY-02, FRONT-04 | Yes | 1 (macOS/Swift native-capture helper, not requirement-proving) | No | Behavioral | Sufficient |
| `tools/mvs/qualify_local_lb2.py` receipt validators | All four | Yes | N/A | No | Behavioral, independent raw revalidation | Sufficient |

**Disabled tests on requirements:** 0.
**Circular patterns detected:** 0.
**Insufficient assertions:** 0.

### Decision Coverage

All 7 trackable CONTEXT.md decisions are honored by shipped artifacts (handler message: "All trackable CONTEXT.md decisions are honored by shipped artifacts.").

### Anti-Patterns Found

No `TBD`, `FIXME` or `XXX` debt markers in the phase-modified files. No stub implementations or hardcoded-empty data paths in the reviewed LB2/state code. One benign comment in `tests/libretro/retroarch_smoke.py` mentions an "empty placeholder" log file used only for local diagnosis.

### Advisory (New Scope, Unevidenced)

| # | Finding | Category | Why Advisory |
|---|---------|----------|--------------|
| 1 | `tests/tools/test_verify_playable.py` `ProcessGroupTest` has 4 failures and 4 errors (lane timeout/process-group termination, CRLF/multibyte drain). | other | Pre-existing Phase 04 process-group regressions; the class was added in `6ec63f60` (Phase 04) and `tools/verify_playable.py` was last changed in Phase 08. Reproduced independently of Phase 09 code and unrelated to LOAD-02/PLAY-02/FRONT-04/STATE-05. The phase's docs gate (`--check-docs`) passes. Likely environment/sandbox signal behavior. |

### Bookkeeping caveat (not a runtime failure)

- **Focused CTest `sdk_state_process`.** The isolated runner is intentionally built at the accepted revision `ce73ed6d` because the receipts bind its bytes; rebuilding is forbidden. Its embedded `source_revision` is `ce73ed6d8a25`, while current HEAD is `6fe03898e058`. The test's `sdk.state.local.exporter-source-configuration-evidence` check requires `source_revision == git rev-parse --short=12 HEAD`, so the focused test fails on the identity comparison alone. I reproduced the underlying exporter directly: it returns 0 and reports `source_revision: ce73ed6d8a25`. No runtime source changed between `ce73ed6d` and HEAD. The other five focused tests pass. This is a bookkeeping-revision artifact, not a runtime defect.
- **Stale planning status.** `ROADMAP.md`, `STATE.md` and `REQUIREMENTS.md` still record Phase 09 / FRONT-04 as incomplete/pending; they were last updated at `a923a617`, before the `ce73ed6d` acceptance. The phase SUMMARY files and `docs/frontend-continuation.md` record acceptance. The orchestrator should advance the state/roadmap/requirements checkboxes; this is not a code or evidence gap.

### Human Verification Required

None. All must-have truths are backed by passing automated validators and receipts; the prior two human items (current-source acceptance decision and prohibition dispositions) are resolved.

### Gaps Summary

No blocking gaps. The player-facing goal is achieved and demonstrated on the settled source: both ZIP layouts load, the genuine LB2 profile plays the bounded P1 match route with matched audio, a fresh RetroArch process restores the neutral checkpoint, and both SRAM policies produce their distinct outcomes. All five strict no-launch validators pass on the current-source receipts, the runtime source is unchanged from the accepted revision, and all eight prohibitions are resolved with named, passing controls.

The only open items are non-blocking bookkeeping: the isolated `sdk_state_process` binary's embedded revision predates the newer documentation HEAD (deliberate, because receipts bind its bytes), and the planning-level ROADMAP/STATE/REQUIREMENTS status fields have not yet been advanced to reflect the accepted campaign.

---

_Verified: 2026-12-12T18:05:00Z_
_Verifier: Claude (gsd-verifier)_
