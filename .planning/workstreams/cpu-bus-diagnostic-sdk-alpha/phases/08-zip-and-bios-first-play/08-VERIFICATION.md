---
phase: 08-zip-and-bios-first-play
verified: 2026-11-11T18:20:08Z
status: gaps_found
score: "41/42 must-haves verified"
covered_files: [".github/workflows/release.yml",".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-01-PLAN.md",".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-01-SUMMARY.md",".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-02-PLAN.md",".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-02-SUMMARY.md",".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-03-PLAN.md",".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-03-SUMMARY.md",".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-04-PLAN.md",".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-04-SUMMARY.md",".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-05-PLAN.md",".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-05-SUMMARY.md",".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-06-PLAN.md",".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-06-SUMMARY.md",".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-07-PLAN.md",".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-07-SUMMARY.md",".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-08-PLAN.md",".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-08-SUMMARY.md",".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-09-PLAN.md",".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-09-SUMMARY.md",".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-10-PLAN.md",".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-10-SUMMARY.md",".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-11-PLAN.md",".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-11-SUMMARY.md",".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-12-PLAN.md",".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-12-SUMMARY.md",".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-13-PLAN.md",".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-13-SUMMARY.md",".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-14-PLAN.md",".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-14-SUMMARY.md",".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-15-PLAN.md",".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-15-SUMMARY.md","CMakeLists.txt","CMakePresets.json","README.md","cmake/GlueyneoBuildIdentity.cmake","cmake/glueyneo_build_identity.h.in","docs/audio-contract.md","docs/evidence-schema.md","docs/first-play.md","docs/frontend-continuation.md","docs/mvs-media.md","docs/native-save.md","docs/native-state.md","docs/ownership-and-errors.md","docs/releasing.md","docs/rights-inventory.md","docs/state-inventory.md","experiments/owned_cpu/CMakeLists.txt","experiments/owned_cpu/CONTRACT.md","experiments/owned_cpu/SUBSET.md","experiments/owned_cpu/cpu.c","experiments/owned_cpu/cpu.h","experiments/owned_cpu/source-manifest.json","experiments/owned_cpu/state-inventory.json","include/glueyneo/glueyneo.h","src/host/mvs_archive.c","src/host/mvs_archive.h","src/instance.c","src/libretro/glueyneo_libretro.info","src/libretro/libretro_core.c","src/mvs/mvs_bus.c","src/sdk_private.h","tests/chips/check_ym2610.py","tests/chips/test_ym2610.c","tests/consumers/check_package.py","tests/consumers/test_check_package.py","tests/consumers/test_delivery_contract.py","tests/consumers/test_example_docs.py","tests/consumers/test_release_consumer.py","tests/fixture/parent_msx_state/CMakeLists.txt","tests/fixture/parent_msx_state/generate_parent_msx_state.c","tests/fixture/rights-manifest.json","tests/libretro/callback_harness.c","tests/libretro/retroarch_smoke.py","tests/libretro/state_safety.c","tests/libretro/test_frontend_registration.py","tests/libretro/test_frontend_replay.py","tests/libretro/test_lb2_frontend.py","tests/libretro/test_retroarch_smoke.py","tests/mvs/fuzz_import.c","tests/mvs/test_mvs.c","tests/mvs/test_mvs_qualification.py","tests/owned_cpu/ORACLE.md","tests/owned_cpu/test_semantics.c","tests/owned_cpu/test_timing.c","tests/sdk/state_fixture.h","tests/sdk/state_process.c","tests/sdk/test_matrix_evidence.py","tests/sdk/test_save_process.py","tests/sdk/test_state.c","tests/sdk/test_state_exchange.py","tests/tools/test_verify_playable.py","tests/workflow/fixtures/phase08-prohibitions-clean.json","tests/workflow/fixtures/phase08-prohibitions-violation.json","tests/workflow/phase08-prohibition-actual-zip.test.cjs","tests/workflow/phase08-prohibition-firmware.test.cjs","tests/workflow/phase08-prohibition-privacy.test.cjs","tests/workflow/phase08-prohibition-publication.test.cjs","tests/workflow/phase08-prohibition-scope.test.cjs","tests/workflow/test_build_identity.py","tests/workflow/test_ci_policy.py","tests/workflow/test_phase08_completion.py","tests/workflow/test_phase08_prohibitions.py","tests/workflow/test_public_content.py","tests/workflow/test_release_identity.py","tests/workflow/test_release_recovery.py","third_party/ymfm/NOTICE.md","third_party/ymfm/src/ymfm_ssg.cpp","tools/mvs/bind_lb2_audio_route.py","tools/mvs/frontend_replay.py","tools/mvs/mvs_import.c","tools/mvs/mvs_qualify.c","tools/mvs/qualify_local_boot.py","tools/mvs/qualify_local_lb2.py","tools/public_content.py","tools/release_manifest.py","tools/release_state.py","tools/sdk_evidence.py","tools/verify_playable.py","tools/verify_sdk.py","tools/workflow/phase08_completion.py"]
covered_digest: "v4:sha256:3827c68e762daa8ad881903b672cffd846be8015c1f03817f69429210a7a0a31"
behavior_unverified: 0
overrides_applied: 0
re_verification:
  previous_status: gaps_found
  previous_score: "33/42"
  gaps_closed:
    - "08-06-02 actual ZIP qualification now binds the visible missing-BIOS notification, valid retry, and unchanged sentinels to the same accepted run."
    - "DOC-04 interrupted identity generation and staging now have named interruption/recovery tests."
    - "DOC-04 player guidance now covers the accepted MSX opening route and scopes pending Last Blade 2 and publication claims separately."
  gaps_remaining:
    - "Roadmap SC4 / DEL-07: no source-bound published player release or anonymous live-download proof exists."
  regressions: []
must_haves:
  truths:
    - "Roadmap SC1: Normal RetroArch ZIP loading finds the admitted title and deterministic board/BIOS inputs, with missing or incompatible firmware explained."
    - "Roadmap SC2: Actual RetroArch preserves the accepted opening movement, actions, scrolling/composition and representative sound."
    - "Roadmap SC3: Invalid archives, sets, dependencies and first runtime faults produce actionable errors; failed replacement/retry preserves machine, saves and input archives."
    - "Roadmap SC4: A player obtains and installs a source-bound published release with matching platform core and info, without building the SDK."
    - "Roadmap SC5: README and linked first-play guide explain install, BIOS, ZIP, controls, SRAM/state and recovery."
    - "D8-01: Existing CLI callers still normalize and load public media through the extracted C host component; native runtime has no archive or filesystem dependency."
    - "D8-02: Every local/central record and extent is validated before selection; stored/DEFLATE work and unsupported ZIP features refuse explicitly."
    - "D8-11 CLI: Existing CLI exit values retain their meaning and new structured causes map to fixed actionable messages."
    - "LOAD-04 adjacency/empty: Touching nonoverlapping half-open extents are allowed; shared bytes, duplicate names, empty or truncated containers reject deterministically."
    - "Phase 08 requirement allocation is coverage only: execution summaries cannot complete any of its six requirements; DEL-07 remains Pending until separately authorized qualifying publication and anonymous live download proof."
    - "D8-04: Renamed selected MSX payloads and unambiguous extra revisions admit only after full expanded-length, CRC and pinned-digest validation."
    - "D8-05: Exactly one complete normalized role image admits; byte-identical validated aliases may collapse, distinct viable images and duplicate raw names reject."
    - "D8-06: Member order, archive basename, compression and equivalent aliases do not change native media/state/replay/save/ABI identity or continuation."
    - "D8-03: Work and peak allocation are bounded across both archives, extras, scratch, zlib, output, old/new native machines and frontend buffers."
    - "D8-18 tests: Public fixtures test identity, ambiguity, exhaustion and isolation through test-only metadata with assertion-specific controls."
    - "LOAD-04 ordering: Permuting equivalent inputs produces identical role bytes; conflicting candidates reject independent of enumeration order."
    - "LOAD-03 concurrency: Independent parser calls share no mutable state; interrupted/failed calls clean up and cannot affect a peer."
    - "D8-07: Normal Load Content delivers the whole ZIP; negotiated memory and bounded fullpath GNFX/GNMV routes remain usable."
    - "D8-08: Only system neogeo.zip then actual content-parent neogeo.zip are considered; an invalid-present system candidate stops rather than being shadowed."
    - "D8-09: Europe MVS main BIOS, SM1 and zoom data must each validate for sound-ready ZIP acceptance; alternate firmware cannot substitute."
    - "LOAD-03 empty: Null/empty/unavailable system directory or absent file permits content-parent fallback; no usable location returns a fixed missing-firmware remedy."
    - "LOAD-03 encoding: Host paths use the pinned frontend UTF-8 contract and checked byte lengths; archive names use exact bounded flat byte names without Unicode/case normalization or path search."
    - "D8-11 player: Players receive fixed actionable notifications with log fallback for load failures and the first runtime fault, without paths or content identity leakage."
    - "D8-12: Rejected native replacement preserves the usable machine, SRAM pointers/receipts and continuation; failed frontend load cleans up and permits a later valid load."
    - "D8-13: Recovery does not alter isolated save/input sentinels; historical-SRAM and preserve-current-SRAM remain distinct from native receipt ownership."
    - "D8-18 failures: Failure controls prove the specific notification, state retention and recovery assertions rather than accepting any crash."
    - "D8-15: Installed info, runtime extensions and displayed build-linked version describe the same actual content support and release/source identity."
    - "D8-16: Short README and linked first-play guide lead a player through core/info install, system BIOS, ordinary ZIP, controls, progress and recovery."
    - "DOC-04 concurrency: Interrupted build/staging never exposes a partly generated identity/info artifact as complete; source metadata and docs have one owner."
    - "DEL-07 precision: Version identifiers and SHA-256 strings are preserved as exact strings; member lengths are exact integers, without numeric rounding or substituted identities."
    - "D8-19: Actual pinned RetroArch preserves the first-character Mission 1 movement, firing/release, combined input, composition/scroll and music/firing through the changed ZIP/BIOS route."
    - "D8-10: Only supplied matching raw inputs or the established accepted baseline can supply the new route; absent SM1 keeps private ZIP behavior blocked while public work continues."
    - "D8-20 private: Private paths, payload identities, captures, progress and raw outputs stay ignored/local; public synthetic results cannot substitute for commercial evidence."
    - "PLAY-01 empty/encoding: Missing or empty required bytes cannot pass; native comparisons use exact role bytes and frame/sample counts, with no text normalization or nonzero-audio shortcut."
    - "D8-14: Player archive derives from the same qualified optimized install tree and includes self-contained platform core, matching info, guide, notices and exact source/artifact identity."
    - "D8-17: Package preparation retains exact intended-publication source, protected checks, complete staging, isolated downloaded consumers and anonymous verification; publication is a separate pending shipping step."
    - "DEL-07 boundary: Missing, extra, duplicate, wrong-platform, stale-version or digest-mismatched player members fail before publication; staging never satisfies obtain-a-public-release."
    - "D8-18 recurring: Existing recurring frontend/importer/sanitizer/package checks include new behavior with nonzero coverage and assertion-specific controls."
    - "D8-20 rights: Current source/rights inventory includes every extracted/new helper and dependency; private commercial data stays outside public CI and archives."
    - "D8-17 shipping: Exact sanitized intended-source and published-download gates remain required at separate shipping; staging/current-tree checks never pass publication or Phase 10."
    - "DEL-07 staged: All required staged members and source inputs are checked; missing proof remains a failed or pending claim, including publication."
    - "08-06-02 acceptance: ZIP qualification can bind an actual frontend notification observation and its retry/sentinel outcomes to the same run and record an accepted result."
  artifacts:
    - path: src/host/mvs_archive.c
      provides: Bounded ZIP parsing and deterministic normalization.
    - path: src/libretro/libretro_core.c
      provides: Ordinary content loading, fixed BIOS lookup, native admission and frontend callbacks.
    - path: tools/mvs/qualify_local_boot.py
      provides: Source-bound private route acceptance and report generation.
    - path: docs/first-play.md
      provides: Player installation, loading, controls, save/state and recovery instructions.
    - path: tests/consumers/test_release_consumer.py
      provides: Extracted player bundle consumer and member identity checks.
  key_links:
    - from: tools/mvs/mvs_import.c
      to: src/host/mvs_archive.c
      via: Compatibility wrappers call the shared archive normalizer.
    - from: retro_set_environment and retro_load_game
      to: gn_mvs_archive_normalize and gn_load_mvs
      via: Whole ZIP route is wired through bounded loading and native admission.
    - from: CMake install tree
      to: player archive and relocated consumer
      via: Exact staged members feed release manifest and consumer checks.
  prohibitions:
    - statement: "MUST NOT present ordinary ZIP recognition as universal Neo Geo compatibility"
      status: resolved
      verification: test
    - statement: "MUST NOT publish commercial media, private payload identities, captures, saves or personal paths in player guidance or artifacts"
      status: resolved
      verification: test
    - statement: "MUST NOT acquire, synthesize or substitute firmware to conceal missing SM1 or an incompatible admitted BIOS"
      status: resolved
      verification: test
    - statement: "MUST NOT pass actual ZIP scene behavior using helper success, old GNMV receipts or unknown audio outcomes"
      status: resolved
      verification: test
    - statement: "MUST NOT describe staged artifacts as a qualifying published release or Phase 10 delivered-byte proof"
      status: resolved
      verification: test
gaps:
  - truth: "Roadmap SC4 / DEL-07: A player obtains and installs a source-bound published release with matching platform core and info, without building the SDK."
    status: failed
    reason: "No qualifying publication or anonymous public-download verification has occurred. Staging and offline consumers do not satisfy the Phase 08 release availability criterion. This is the separately authorized DEL-07 shipping boundary, not a newly identified source implementation gap."
    artifacts:
      - path: ".github/workflows/release.yml"
        issue: "The qualifying publish and anonymous verification workflow exists but was not run; workflow code and staged assets are not published-release evidence."
    missing:
      - "Run the separately authorized Phase 08 shipping workflow against the intended source, publish the matching platform core/info release, and verify anonymous download and installation."
---


# Phase 08: ZIP and BIOS First Play Verification Report

**Phase Goal:** A player can install the intended core and use ordinary ZIP/BIOS loading for the accepted Metal Slug X opening scenario, with useful instructions and recoverable errors.
**Verified:** 2026-11-11T18:20:08Z
**Status:** gaps_found
**Re-verification:** Yes — after gap closure

## Goal Achievement

The five roadmap success criteria are the phase contract. Four are verified and one remains unmet at the separate DEL-07 publication gate. The detailed must-have score is 41/42. No source implementation defect is asserted for publication, but that Phase 08 obligation remains open and cannot be waived or deferred to Phase 10.

| # | Roadmap truth | Status | Evidence |
|---|---|---|---|
| 1 | Normal RetroArch Load Content accepts the admitted Metal Slug X ZIP without extraction/GNMV conversion, validates the matching board and BIOS from deterministic locations, and explains missing/incompatible firmware. | ✓ VERIFIED | Whole-ZIP Libretro path reaches the bounded host normalizer and native loader. The current source-bound actual route and visible missing-BIOS error/retry passed; the strict retained-evidence validator returned pass. |
| 2 | Actual RetroArch preserves the accepted opening movement, actions, scrolling/composition, and representative sound. | ✓ VERIFIED | The repaired-source actual campaign passed all ten cold visual/control cases and four audio roles; current source/input/core/frontend/configuration identities were bound and validated. |
| 3 | Invalid inputs and first faults give actionable errors; rejected native replacement retains the machine; failed frontend loads can be retried without changing saved progress or input archives. | ✓ VERIFIED | Parser/native/frontend controls plus actual notification, valid retry and unchanged sentinels passed. Error text is fixed and avoids local paths/content identity. |
| 4 | A player obtains and installs the matching source-bound published release without building the SDK. | ✗ FAILED — DEL-07 shipping gate remains open | No qualifying publication or anonymous public-download proof exists. Staging and offline consumers do not establish the required Phase 08 release. Phase 10 owns DEL-08 delivered-artifact proof and cannot retroactively satisfy DEL-07. |
| 5 | A player can follow current README and linked first-play instructions for install, BIOS, supported ZIP, controls, SRAM/state and recovery. | ✓ VERIFIED | The docs refresh now explains the accepted MSX ordinary-ZIP Mission 1 opening route, input mapping, BIOS placement, saves/states and recovery, while retaining LB2 and publication as pending. Current docs/rights checks and deliberate negative controls passed. |

**Score:** 41/42 must-haves verified (0 present, behavior-unverified). Roadmap criteria: 4/5 currently achieved; SC4 remains a Phase 08 DEL-07 shipping obligation. Phase 10's DEL-08 proof is separate and does not close it.

### Must-Have Resolution Matrix

The 42 rows below include the five roadmap truths above and all 37 plan-specific truths, checked against current source and saved evidence.

| # | Truth | Status | Evidence |
|---|---|---|---|
| 1 | Roadmap SC1: Normal RetroArch ZIP loading finds the admitted title and deterministic board/BIOS inputs, with missing or incompatible firmware explained. | ✓ VERIFIED | The Libretro whole-ZIP route, deterministic system/content-parent BIOS lookup and required-role validation are wired; actual current-source ZIP and visible missing-BIOS recovery evidence passed. |
| 2 | Roadmap SC2: Actual RetroArch preserves the accepted opening movement, actions, scrolling/composition and representative sound. | ✓ VERIFIED | Actual pinned RetroArch route passed the accepted opening movement/action/release/composition and sound predicates; strict source-bound retained-evidence validation passed. |
| 3 | Roadmap SC3: Invalid archives, sets, dependencies and first runtime faults produce actionable errors; failed replacement/retry preserves machine, saves and input archives. | ✓ VERIFIED | Parser and callback controls cover malformed/ambiguous/missing inputs and fixed diagnostics; actual invalid-firmware notification, retry and sentinels passed, alongside native replacement and save/input preservation regressions. |
| 4 | Roadmap SC4: A player obtains and installs a source-bound published release with matching platform core and info, without building the SDK. | ✗ FAILED | No qualifying public release or anonymous published-download receipt exists. Staging/offline consumers do not satisfy this Phase 08 shipping obligation; it is not deferred to Phase 10. |
| 5 | Roadmap SC5: README and linked first-play guide explain install, BIOS, ZIP, controls, SRAM/state and recovery. | ✓ VERIFIED | Four public docs were refreshed. The guide now directs players to the accepted MSX ordinary-ZIP first-character Mission 1 route and explains install, BIOS, controls, progress and recovery; LB2 and package publication stay explicitly pending. |
| 6 | D8-01: Existing CLI callers still normalize and load public media through the extracted C host component; native runtime has no archive or filesystem dependency. | ✓ VERIFIED | Verified in the C host archive implementation and importer/native contract coverage; all declared phase artifact checks passed, including malformed, alias, order, bounds, identity and isolation controls. |
| 7 | D8-02: Every local/central record and extent is validated before selection; stored/DEFLATE work and unsupported ZIP features refuse explicitly. | ✓ VERIFIED | Verified in the C host archive implementation and importer/native contract coverage; all declared phase artifact checks passed, including malformed, alias, order, bounds, identity and isolation controls. |
| 8 | D8-11 CLI: Existing CLI exit values retain their meaning and new structured causes map to fixed actionable messages. | ✓ VERIFIED | Verified in the C host archive implementation and importer/native contract coverage; all declared phase artifact checks passed, including malformed, alias, order, bounds, identity and isolation controls. |
| 9 | LOAD-04 adjacency/empty: Touching nonoverlapping half-open extents are allowed; shared bytes, duplicate names, empty or truncated containers reject deterministically. | ✓ VERIFIED | Verified in the C host archive implementation and importer/native contract coverage; all declared phase artifact checks passed, including malformed, alias, order, bounds, identity and isolation controls. |
| 10 | Phase 08 requirement allocation is coverage only: execution summaries cannot complete any of its six requirements; DEL-07 remains Pending until separately authorized qualifying publication and anonymous live download proof. | ✓ VERIFIED | Verified in the C host archive implementation and importer/native contract coverage; all declared phase artifact checks passed, including malformed, alias, order, bounds, identity and isolation controls. |
| 11 | D8-04: Renamed selected MSX payloads and unambiguous extra revisions admit only after full expanded-length, CRC and pinned-digest validation. | ✓ VERIFIED | Verified in the C host archive implementation and importer/native contract coverage; all declared phase artifact checks passed, including malformed, alias, order, bounds, identity and isolation controls. |
| 12 | D8-05: Exactly one complete normalized role image admits; byte-identical validated aliases may collapse, distinct viable images and duplicate raw names reject. | ✓ VERIFIED | Verified in the C host archive implementation and importer/native contract coverage; all declared phase artifact checks passed, including malformed, alias, order, bounds, identity and isolation controls. |
| 13 | D8-06: Member order, archive basename, compression and equivalent aliases do not change native media/state/replay/save/ABI identity or continuation. | ✓ VERIFIED | Verified in the C host archive implementation and importer/native contract coverage; all declared phase artifact checks passed, including malformed, alias, order, bounds, identity and isolation controls. |
| 14 | D8-03: Work and peak allocation are bounded across both archives, extras, scratch, zlib, output, old/new native machines and frontend buffers. | ✓ VERIFIED | Verified in the C host archive implementation and importer/native contract coverage; all declared phase artifact checks passed, including malformed, alias, order, bounds, identity and isolation controls. |
| 15 | D8-18 tests: Public fixtures test identity, ambiguity, exhaustion and isolation through test-only metadata with assertion-specific controls. | ✓ VERIFIED | Verified in the C host archive implementation and importer/native contract coverage; all declared phase artifact checks passed, including malformed, alias, order, bounds, identity and isolation controls. |
| 16 | LOAD-04 ordering: Permuting equivalent inputs produces identical role bytes; conflicting candidates reject independent of enumeration order. | ✓ VERIFIED | Verified in the C host archive implementation and importer/native contract coverage; all declared phase artifact checks passed, including malformed, alias, order, bounds, identity and isolation controls. |
| 17 | LOAD-03 concurrency: Independent parser calls share no mutable state; interrupted/failed calls clean up and cannot affect a peer. | ✓ VERIFIED | Verified in the C host archive implementation and importer/native contract coverage; all declared phase artifact checks passed, including malformed, alias, order, bounds, identity and isolation controls. |
| 18 | D8-07: Normal Load Content delivers the whole ZIP; negotiated memory and bounded fullpath GNFX/GNMV routes remain usable. | ✓ VERIFIED | Verified in the Libretro callback/load path and named callback, retention, error and recovery controls; actual same-run ZIP retry and sentinel evidence also passed where applicable. |
| 19 | D8-08: Only system neogeo.zip then actual content-parent neogeo.zip are considered; an invalid-present system candidate stops rather than being shadowed. | ✓ VERIFIED | Verified in the Libretro callback/load path and named callback, retention, error and recovery controls; actual same-run ZIP retry and sentinel evidence also passed where applicable. |
| 20 | D8-09: Europe MVS main BIOS, SM1 and zoom data must each validate for sound-ready ZIP acceptance; alternate firmware cannot substitute. | ✓ VERIFIED | Verified in the Libretro callback/load path and named callback, retention, error and recovery controls; actual same-run ZIP retry and sentinel evidence also passed where applicable. |
| 21 | LOAD-03 empty: Null/empty/unavailable system directory or absent file permits content-parent fallback; no usable location returns a fixed missing-firmware remedy. | ✓ VERIFIED | Verified in the Libretro callback/load path and named callback, retention, error and recovery controls; actual same-run ZIP retry and sentinel evidence also passed where applicable. |
| 22 | LOAD-03 encoding: Host paths use the pinned frontend UTF-8 contract and checked byte lengths; archive names use exact bounded flat byte names without Unicode/case normalization or path search. | ✓ VERIFIED | Verified in the Libretro callback/load path and named callback, retention, error and recovery controls; actual same-run ZIP retry and sentinel evidence also passed where applicable. |
| 23 | D8-11 player: Players receive fixed actionable notifications with log fallback for load failures and the first runtime fault, without paths or content identity leakage. | ✓ VERIFIED | Verified in the Libretro callback/load path and named callback, retention, error and recovery controls; actual same-run ZIP retry and sentinel evidence also passed where applicable. |
| 24 | D8-12: Rejected native replacement preserves the usable machine, SRAM pointers/receipts and continuation; failed frontend load cleans up and permits a later valid load. | ✓ VERIFIED | Verified in the Libretro callback/load path and named callback, retention, error and recovery controls; actual same-run ZIP retry and sentinel evidence also passed where applicable. |
| 25 | D8-13: Recovery does not alter isolated save/input sentinels; historical-SRAM and preserve-current-SRAM remain distinct from native receipt ownership. | ✓ VERIFIED | Verified in the Libretro callback/load path and named callback, retention, error and recovery controls; actual same-run ZIP retry and sentinel evidence also passed where applicable. |
| 26 | D8-18 failures: Failure controls prove the specific notification, state retention and recovery assertions rather than accepting any crash. | ✓ VERIFIED | Verified in the Libretro callback/load path and named callback, retention, error and recovery controls; actual same-run ZIP retry and sentinel evidence also passed where applicable. |
| 27 | D8-15: Installed info, runtime extensions and displayed build-linked version describe the same actual content support and release/source identity. | ✓ VERIFIED | Verified by installed build/info source wiring, current docs checks, and named build/staging interruption tests; see the docs gap for scenario currency. |
| 28 | D8-16: Short README and linked first-play guide lead a player through core/info install, system BIOS, ordinary ZIP, controls, progress and recovery. | ✓ VERIFIED | The guide contains core/info install, BIOS, ZIP, controls, SRAM/state and recovery sections; its stale scenario claim is separately captured by Roadmap SC5. |
| 29 | DOC-04 concurrency: Interrupted build/staging never exposes a partly generated identity/info artifact as complete; source metadata and docs have one owner. | ✓ VERIFIED | Verified by installed build/info source wiring, current docs checks, and named build/staging interruption tests; see the docs gap for scenario currency. |
| 30 | DEL-07 precision: Version identifiers and SHA-256 strings are preserved as exact strings; member lengths are exact integers, without numeric rounding or substituted identities. | ✓ VERIFIED | Verified by installed build/info source wiring, current docs checks, and named build/staging interruption tests; see the docs gap for scenario currency. |
| 31 | D8-19: Actual pinned RetroArch preserves the first-character Mission 1 movement, firing/release, combined input, composition/scroll and music/firing through the changed ZIP/BIOS route. | ✓ VERIFIED | Verified by actual changed-route qualification, source-bound strict validation, explicit-input enforcement, exact-byte/audio checks, and public privacy/rights controls. |
| 32 | D8-10: Only supplied matching raw inputs or the established accepted baseline can supply the new route; absent SM1 keeps private ZIP behavior blocked while public work continues. | ✓ VERIFIED | Verified by actual changed-route qualification, source-bound strict validation, explicit-input enforcement, exact-byte/audio checks, and public privacy/rights controls. |
| 33 | D8-20 private: Private paths, payload identities, captures, progress and raw outputs stay ignored/local; public synthetic results cannot substitute for commercial evidence. | ✓ VERIFIED | Verified by actual changed-route qualification, source-bound strict validation, explicit-input enforcement, exact-byte/audio checks, and public privacy/rights controls. |
| 34 | PLAY-01 empty/encoding: Missing or empty required bytes cannot pass; native comparisons use exact role bytes and frame/sample counts, with no text normalization or nonzero-audio shortcut. | ✓ VERIFIED | Verified by actual changed-route qualification, source-bound strict validation, explicit-input enforcement, exact-byte/audio checks, and public privacy/rights controls. |
| 35 | D8-14: Player archive derives from the same qualified optimized install tree and includes self-contained platform core, matching info, guide, notices and exact source/artifact identity. | ✓ VERIFIED | Verified by the source-bound package builder, matching core/info and staging checks, relocated consumer and named fail-first publication/identity controls. Public publication remains a separate gate. |
| 36 | D8-17: Package preparation retains exact intended-publication source, protected checks, complete staging, isolated downloaded consumers and anonymous verification; publication is a separate pending shipping step. | ✓ VERIFIED | Verified by the source-bound package builder, matching core/info and staging checks, relocated consumer and named fail-first publication/identity controls. Public publication remains a separate gate. |
| 37 | DEL-07 boundary: Missing, extra, duplicate, wrong-platform, stale-version or digest-mismatched player members fail before publication; staging never satisfies obtain-a-public-release. | ✓ VERIFIED | Verified by the source-bound package builder, matching core/info and staging checks, relocated consumer and named fail-first publication/identity controls. Public publication remains a separate gate. |
| 38 | D8-18 recurring: Existing recurring frontend/importer/sanitizer/package checks include new behavior with nonzero coverage and assertion-specific controls. | ✓ VERIFIED | Verified by the source-bound package builder, matching core/info and staging checks, relocated consumer and named fail-first publication/identity controls. Public publication remains a separate gate. |
| 39 | D8-20 rights: Current source/rights inventory includes every extracted/new helper and dependency; private commercial data stays outside public CI and archives. | ✓ VERIFIED | Verified by the source-bound package builder, matching core/info and staging checks, relocated consumer and named fail-first publication/identity controls. Public publication remains a separate gate. |
| 40 | D8-17 shipping: Exact sanitized intended-source and published-download gates remain required at separate shipping; staging/current-tree checks never pass publication or Phase 10. | ✓ VERIFIED | Verified by the source-bound package builder, matching core/info and staging checks, relocated consumer and named fail-first publication/identity controls. Public publication remains a separate gate. |
| 41 | DEL-07 staged: All required staged members and source inputs are checked; missing proof remains a failed or pending claim, including publication. | ✓ VERIFIED | Verified by the source-bound package builder, matching core/info and staging checks, relocated consumer and named fail-first publication/identity controls. Public publication remains a separate gate. |
| 42 | 08-06-02 acceptance: ZIP qualification can bind an actual frontend notification observation and its retry/sentinel outcomes to the same run and record an accepted result. | ✓ VERIFIED | The repaired-source same-run qualification recorded the actual notification, valid retry and unchanged sentinels; strict validator returned pass and launched no core/frontend. |

## Required Artifacts

| Artifact | Expected | Status | Details |
|---|---|---|---|
| `src/host/mvs_archive.c` | Bounded ZIP parsing and deterministic normalization | ✓ VERIFIED | Substantive C implementation; imported by the CLI compatibility layer and used on the Libretro ZIP route. Real selected ZIP bytes flow through validation/normalization. |
| `src/libretro/libretro_core.c` | Whole-content loading, fixed BIOS lookup, native admission and callbacks | ✓ VERIFIED | Wired into the Libretro target and callbacks. The selected ZIP/BIOS data reaches `gn_mvs_archive_normalize` and native load; current actual qualification passed. |
| `tools/mvs/qualify_local_boot.py` | Source-bound private route acceptance and report generation | ✓ VERIFIED | Substantive qualifier is used by the repaired-source campaign; strict retained-evidence validation passed without launching a core/frontend. |
| `docs/first-play.md` | Player install, loading, controls, save/state and recovery instructions | ✓ VERIFIED | Substantive, linked from README, and refreshed for the accepted MSX first-character route; LB2's Phase 09 status remains separate. |
| `tests/consumers/test_release_consumer.py` | Extracted player bundle consumer and member identity checks | ✓ VERIFIED | Real relocated consumer and package/member rejection controls are wired into the release-consumer path. This verifies staged bytes, not publication. |

All 42 artifact declarations across the 15 phase plans passed the installed artifact query. This structural result does not override the SC5 content defect or the separate live-publication boundary.

## Key Link Verification

| From | To | Via | Status | Details |
|---|---|---|---|---|
| `tools/mvs/mvs_import.c` | `src/host/mvs_archive.c` | Compatibility wrappers call the shared archive normalizer | ✓ WIRED | Importer calls the shared C host normalizer; native runtime remains independent of ZIP/filesystem code. |
| `retro_set_environment` and `retro_load_game` | `gn_mvs_archive_normalize` and `gn_load_mvs` | Whole ZIP is loaded, normalized and admitted | ✓ WIRED | Direct source trace plus actual changed-route acceptance and fixed BIOS lookup. |
| CMake install tree | Player archive and relocated consumer | Exact staged members feed manifest and consumer checks | ✓ WIRED | Matching platform core/info and staged member identity reach the relocated consumer; no public release was executed. |

## Data-Flow Trace (Level 4)

| Artifact | Data variable | Source | Produces real data | Status |
|---|---|---|---|---|
| `src/host/mvs_archive.c` | ZIP records and selected role bytes | User-selected game/BIOS ZIP file contents | Yes; actual private route, not a synthetic fixture | ✓ FLOWING |
| `src/libretro/libretro_core.c` | VFS/fullpath buffers and normalized machine image | RetroArch Load Content plus deterministic BIOS candidate | Yes; actual route was accepted at the tested source | ✓ FLOWING |
| `tools/mvs/qualify_local_boot.py` | Frame/audio observations and same-run recovery observations | Actual RetroArch frontend output and recorded run identities | Yes; strict validator re-read and accepted the source-bound evidence | ✓ FLOWING |
| Release staging/consumer path | Core, matching info, manifest and extracted members | CMake install tree and staged archive | Yes for staged/downloaded consumer checks; no public release bytes exist | ✗ DISCONNECTED at publication boundary |

## Behavioral Spot-Checks

No tests or applications were started by this verification. The project owner supplied authorization and evidence that the targeted qualification and regression gates already ran at the tested source; only read-only source/evidence checks were performed here.

| Behavior | Recorded result | Status |
|---|---|---|
| Actual changed-route opening scenario in RetroArch | Repaired-source cold campaign passed ten visual/control cases and four audio roles; fourteen RSS observations were recorded. | ✓ PASS |
| Missing-BIOS notification followed by valid retry | Same-run notification, valid retry and unchanged sentinels passed; strict retained-evidence validator exited 0 and printed pass/no frontend or core launched. | ✓ PASS |
| Runtime repair and adjacent contracts | Smoke suite passed with one pre-existing skip; focused LB2 contracts, current core controls, docs/rights checks and post-repair witness passed. | ✓ PASS |
| Identity and stage interruption/recovery invariants | Named interruption tests passed for build/info generation and player staging/consumer recovery. | ✓ PASS |

The source-bound qualification is for revision `3eea675d42ee137c2b53173a9ea3c81b415b600b`. Subsequent changes are documentation, provenance and planning only; runtime, harness, rights, core, input and configuration bytes are unchanged. CMake Git-HEAD metadata freshness is distinct from source-behavior freshness. No later compiled binary is retroactively qualified.

## Probe Execution

No phase-declared or conventional probes were found. Not applicable.

## Requirements Coverage

| Requirement | Source plans | Description | Status | Evidence |
|---|---|---|---|---|
| LOAD-01 | 08-01, 08-02, 08-03, 08-06, 08-08, 08-09, 08-11, 08-12, 08-13 | Ordinary ZIP reaches the matching native machine | SATISFIED by evidence; ledger remains Pending | Actual changed ZIP route and strict retained validation passed. |
| LOAD-03 | 08-02, 08-03, 08-04, 08-06, 08-08, 08-09, 08-11, 08-12, 08-13 | Deterministic BIOS discovery and actionable missing/incompatible errors | SATISFIED by evidence; ledger remains Pending | Required-role validation, actual visible missing-BIOS notification and valid retry passed. |
| LOAD-04 | 08-01, 08-02, 08-03, 08-04, 08-08, 08-09, 08-11, 08-12, 08-13 | Actionable rejection and safe recovery | SATISFIED by evidence; ledger remains Pending | Failure/replacement/retry and sentinel controls passed, including current actual recovery. |
| PLAY-01 | 08-06, 08-08, 08-09, 08-11, 08-12, 08-13 | Accepted Metal Slug X opening behavior through ordinary ZIP | SATISFIED by evidence; ledger remains Pending | Current source-bound actual scene/audio campaign passed. |
| DEL-07 | 08-01, 08-05, 08-07, 08-08, 08-10, 08-11, 08-12, 08-13 | Obtain and install a source-bound public core/info release | BLOCKED at the separate Phase 08 shipping boundary | Staging/offline consumers pass, but there is no qualifying publication or anonymous public-download receipt. Phase 10's DEL-08 is separate. |
| DOC-04 | 08-05, 08-07, 08-08, 08-10, 08-11, 08-12, 08-13 | Current install, BIOS, ZIP, controls, progress and recovery guide | SATISFIED by evidence; ledger remains Pending | Current public guide and linked README cover the accepted MSX route and recovery; docs/rights and negative controls pass. |

No requirement is orphaned from plan allocation. All six workstream requirement rows remain **Pending** under the execute-phase completion contract; this report does not change that ledger or admit later milestone work. The five test-tier prohibitions are resolved by the 08-12 projection-enforcement supplement: each selected named clean test passed and its matching violation fixture failed through the named assertion, with the installed producer reporting `status=green`, `flagged=false`, and `failFirst=true`. No prohibition is silently treated as passed from a summary claim.

## Anti-Patterns Found

| File | Line | Pattern | Severity | Impact |
|---|---|---|---|---|
| — | — | No unresolved debt markers, empty implementation stubs, or hardcoded empty user-visible data found in the changed implementation scope. | None | No code blocker found. |
| — | — | No current source/document anti-patterns found in the changed implementation and documentation scope. | None | The stale documentation finding from the previous verification is closed by the current four-document refresh. |

Decision coverage completed at 21/21 trackable decisions honored. Current security evidence reports zero open threats and no accepted risk. The current incremental code review is clean for its stated scope; neither result substitutes for the documentation and shipping findings above.

## Human Verification Required

None. The remaining issues are objectively visible in current documentation and absent publication evidence; they do not require a subjective UI or manual runtime judgment.

## Gaps Summary

Phase 08’s ordinary ZIP/BIOS route, accepted MSX opening behavior, failure handling, retry/sentinel behavior and current player instructions are supported by source-bound evidence. The phase cannot be accepted yet because the required source-bound public core/info release and anonymous download have not occurred. This is a separate Phase 08 DEL-07 shipping boundary, not an implementation defect and not a Phase 10 deferral. Staging, mocks and offline consumers are not credited as publication. Recommended next action: `$gsd-ship --ws cpu-bus-diagnostic-sdk-alpha` for the Phase 08 publication gate.

Do not make broad hardware, platform, game-library or performance claims from this bounded route. Phase 09 and Phase 10 remain unaccepted.

---

_Verified: 2026-11-11T18:20:08Z_
_Verifier: the agent (gsd-verifier)_
