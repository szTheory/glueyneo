---
phase: 08-zip-and-bios-first-play
verified: 2026-12-11T16:09:26Z
status: passed
score: "43/43 must-haves verified"
covered_files: [".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-01-PLAN.md", ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-01-SUMMARY.md", ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-02-PLAN.md", ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-02-SUMMARY.md", ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-03-PLAN.md", ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-03-SUMMARY.md", ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-04-PLAN.md", ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-04-SUMMARY.md", ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-05-PLAN.md", ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-05-SUMMARY.md", ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-06-PLAN.md", ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-06-SUMMARY.md", ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-07-PLAN.md", ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-07-SUMMARY.md", ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-08-PLAN.md", ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-08-SUMMARY.md", ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-09-PLAN.md", ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-09-SUMMARY.md", ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-10-PLAN.md", ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-10-SUMMARY.md", ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-11-PLAN.md", ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-11-SUMMARY.md", ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-12-PLAN.md", ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-12-SUMMARY.md", ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-13-PLAN.md", ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-13-SUMMARY.md", ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-14-PLAN.md", ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-14-SUMMARY.md", ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-15-PLAN.md", ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-15-SUMMARY.md", ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-16-PLAN.md", ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-16-SUMMARY.md", "docs/native-save.md", "docs/rights-inventory.md", "tests/fixture/rights-manifest.json", "tests/workflow/test_phase08_completion.py", "tools/public_content.py", "tools/workflow/phase08_completion.py"]
covered_digest: "v4:sha256:e426fd41c36342dcf7ce765d3cb8d417e8f6132247d70636fa26f9119e9cba15"
behavior_unverified: 0
overrides_applied: 0
re_verification:
  previous_status: gaps_found
  previous_score: "42/43"
  gaps_closed:
    - "Plan 08-15 (G-08-2): docs/native-save.md now records the current save-source identity 96435bf5503c505db18df357d95dbdb23dc1efe6762581f1b714316a3f3c4f78 in both the measured field (line 312) and the support-matrix row (line 356). The live python3 tools/verify_sdk.py --suite save run passed (7 cases, 2,265 assertions, outcome pass) and reported the same save_source_identity_sha256 with qualified macOS 26.6.2 / Darwin 25.6.0 / APFS host evidence; the manifest row and its parent inventory row are rebound (manifest SHA-256 629085a2… at revision e34bbaa6…), and tests.workflow.test_ci_policy passes 15/15."
  gaps_remaining: []
  regressions: []
advisory:
  - finding: "README.md omits two phrases required by tests/consumers/check_package.py check_readme_links_and_contracts ('loader routes, not general game compatibility.' and 'Private media acceptance and package publication remain pending'), so python3 tests/consumers/test_example_docs.py --mode contracts exits 1 (FAILED errors=1) at test_separate_support_matrices. The README also retains 'no released Libretro core/info package', which is stale against the published player prereleases yet is itself a required contract phrase."
    category: other
    reason: "Explicitly deferred by the 08-16 plan as a separate documentation-contract change spanning README.md, docs/first-play.md, tools/verify_playable.py, tests/consumers/check_package.py, their tests, and four frontend-manifest rows. It does not block DOC-04: docs/first-play.md covers install/BIOS/ZIP/controls/SRAM-state/recovery and the README links it (the same check passes its required-local-target set), so the player journey is intact. README.md was not modified since the prior verification, so this is not a regression from the gap-closure round. This is recorded as a tracked deferred advisory, NOT claimed green."
    evidence_status: "Deterministic: python3 tests/consumers/test_example_docs.py --mode contracts exits 1 (Ran 9 tests, FAILED errors=1)."
behavior_unverified_items: []
coincidental_reliance_items: []
---

# Phase 08: ZIP and BIOS First Play Verification Report

**Phase Goal:** A player can install the intended core and use ordinary ZIP/BIOS loading for the accepted Metal Slug X opening scenario, with useful instructions and recoverable errors.
**Verified:** 2026-12-11T16:09:26Z
**Status:** passed
**Re-verification:** Yes — after the native-save identity gap-closure commits

## Goal Achievement

The player-facing path is present and wired: the whole-ZIP Libretro route reaches the bounded C host normalizer and native admission, deterministic BIOS discovery and fixed recovery text remain in place, the first-play guide covers install/BIOS/ZIP/controls/SRAM/recovery, and the published player prereleases satisfy the literal DEL-07 obtain/install criterion.

The single blocker from the prior pass is genuinely closed. `docs/native-save.md` now carries the exact current save-source identity `96435bf5…` in both measured rows, and a live `python3 tools/verify_sdk.py --suite save` run passes with the same identity and qualified host evidence. All four re-derived rights/provenance checks are clean, and the prior 42 truths survive regression spot-checks.

One documentation-contract test remains red: `python3 tests/consumers/test_example_docs.py --mode contracts` exits 1 because the README lacks two scope/publication phrases. That change is explicitly deferred by the 08-16 plan to a separate documentation-contract follow-up (README.md + docs/first-play.md + tools/verify_playable.py + tests/consumers/check_package.py + their tests + four manifest rows). It is classified below as a **tracked deferred advisory, not a blocking Phase 08 gap** — it does not affect the install/BIOS/ZIP/controls/SRAM/recovery player journey that DOC-04 requires, and it is not silently ignored or reported green.

| # | Roadmap truth | Status | Evidence |
|---|---|---|---|
| 1 | Normal RetroArch Load Content accepts the admitted Metal Slug X ZIP without extraction/GNMV conversion, validates the matching board and BIOS from deterministic locations, and explains missing/incompatible firmware. | ✓ VERIFIED | `retro_load_game` routes `.zip` to `load_zip_content`; the system-then-content-parent `neogeo.zip` lookup and `gn_mvs_archive_normalize` admission are intact; fixed `archive_player_message` text covers malformed/limit/BIOS/zoom/ambiguous/missing-input cases. |
| 2 | Actual RetroArch preserves the accepted opening movement, actions, scrolling/composition, and representative sound. | ✓ VERIFIED | Retained source-bound actual campaign at `3eea675d`; no runtime source changed in the 08-16/native-save rounds, so the MSX path and role sizes are unchanged. |
| 3 | Invalid inputs and first faults give actionable errors; rejected native replacement retains the machine; failed frontend loads can be retried without changing saved progress or input archives. | ✓ VERIFIED | Fixed player messages in `archive_player_message`; `retro_run` logs one bounded first-fault line; retained notification/retry/sentinel evidence and native-replacement/save/input controls. |
| 4 | A player obtains and installs the matching source-bound published release without building the SDK. | ✓ VERIFIED | Published GitHub prereleases v0.3.0-player.1 … v0.4.0-player.1 are public and anonymously downloadable (HTTP 200). v0.4.0 core SHA-256 `9a520d38…` matches `SHA256SUMS`; the info file reports `0.4.0 (source dd1bf8c7…)`; the player bundle contains core, info, guide, notices and an artifact manifest binding `source_commit` and the source-archive SHA-256. |
| 5 | A player can follow current README and linked first-play instructions for install, BIOS, supported ZIP, controls, SRAM/state and recovery. | ✓ VERIFIED | `docs/first-play.md` covers build/install, BIOS roles and placement, ZIP loading, controls, SRAM-vs-state and a recovery table; README links it. README's release-status/scope wording is stale and the consumer contract test is red (tracked deferred advisory below), not a DOC-04 blocker. |

**Score:** 43/43 must-haves verified (0 present, behavior-unverified). Roadmap criteria: 5/5 have supporting evidence.

### Deferred Items

None assigned to a later milestone phase. The README documentation-contract change is tracked as an advisory below, not a later-phase deliverable.

### Advisory (New Scope, Unevidenced)

| # | Finding | Category | Why Advisory |
|---|---------|----------|--------------|
| 1 | README.md omits `loader routes, not general game compatibility.` and `Private media acceptance and package publication remain pending`; `tests/consumers/test_example_docs.py --mode contracts` exits 1. README's `no released Libretro core/info package` is stale against published prereleases but is still a required contract phrase. | other | Explicitly deferred by the 08-16 plan to a separate documentation-contract change (README + first-play guide + `tools/verify_playable.py` + `tests/consumers/check_package.py` + tests + four manifest rows); docs/first-play.md still covers the full player journey and is linked from README, so DOC-04 is not blocked. Deterministic failing test is recorded, not claimed green; README.md was not modified since the prior pass (not a regression). |

## Observable Truths — Full Resolution Matrix

The prior verification's 43-truth set is reused verbatim. Truth 43, the only prior failure, is now VERIFIED by a passing save-suite observation at the current identity.

| # | Truth | Status | Evidence |
|---|---|---|---|
| 1 | Roadmap SC1 | ✓ VERIFIED | Whole-ZIP route and deterministic BIOS lookup intact in `src/libretro/libretro_core.c`. |
| 2 | Roadmap SC2 | ✓ VERIFIED | Retained actual campaign; no runtime source changed. |
| 3 | Roadmap SC3 | ✓ VERIFIED | Fixed recovery text and one bounded first-fault log; retry/sentinel controls retained. |
| 4 | Roadmap SC4 / DEL-07 | ✓ VERIFIED | Published prereleases, anonymous download, matching core/info/source identity re-verified live (HTTP 200; core `9a520d38…` matches `SHA256SUMS`). |
| 5 | Roadmap SC5 | ✓ VERIFIED | First-play guide and README link cover install/BIOS/ZIP/controls/SRAM/recovery. |
| 6 | D8-01 | ✓ VERIFIED | CLI compatibility wrappers call the shared C host normalizer; native runtime has no archive/filesystem dependency. |
| 7 | D8-02 | ✓ VERIFIED | Local/central record and extent validation before selection; unsupported features refuse. |
| 8 | D8-11 CLI | ✓ VERIFIED | Fixed actionable messages map from structured statuses. |
| 9 | LOAD-04 adjacency/empty | ✓ VERIFIED | Half-open extent and duplicate/empty/truncated controls retained. |
| 10 | Phase 08 allocation coverage | ✓ VERIFIED | All six requirement IDs appear only as coverage; ledger rows remain Pending; 08-16 reconcile/check pass with empty arrays. |
| 11 | D8-04 | ✓ VERIFIED | Renamed/extra MSX payloads require expanded-length, CRC and pinned digest. |
| 12 | D8-05 | ✓ VERIFIED | One normalized role image; aliases collapse only when byte-identical. |
| 13 | D8-06 | ✓ VERIFIED | Order/basename/compression/alias invariance retained. |
| 14 | D8-03 | ✓ VERIFIED | Bounded work/peak allocation across both archives and buffers. |
| 15 | D8-18 tests | ✓ VERIFIED | Public fixtures cover identity/ambiguity/exhaustion/isolation with assertion-specific controls. |
| 16 | LOAD-04 ordering | ✓ VERIFIED | Permutation produces identical role bytes; conflicting candidates reject. |
| 17 | LOAD-03 concurrency | ✓ VERIFIED | Parser calls share no mutable state; failed calls clean up. |
| 18 | D8-07 | ✓ VERIFIED | Whole-ZIP, negotiated-memory and bounded fullpath routes remain usable. |
| 19 | D8-08 | ✓ VERIFIED | System candidate first; present-but-invalid stops instead of being shadowed. |
| 20 | D8-09 | ✓ VERIFIED | Europe main BIOS, SM1 and zoom roles each validate before sound-ready acceptance. |
| 21 | LOAD-03 empty | ✓ VERIFIED | Absent system candidate permits content-parent fallback; no usable location returns fixed remedy. |
| 22 | LOAD-03 encoding | ✓ VERIFIED | UTF-8 path length checks and exact bounded flat archive names. |
| 23 | D8-11 player | ✓ VERIFIED | Fixed notifications with log fallback; no paths or content identity leaked. |
| 24 | D8-12 | ✓ VERIFIED | Rejected native replacement preserves machine/SRAM/continuation; failed frontend load cleans up. |
| 25 | D8-13 | ✓ VERIFIED | Recovery leaves isolated save/input sentinels unchanged. |
| 26 | D8-18 failures | ✓ VERIFIED | Failure controls assert the specific notification/retention/recovery outcome. |
| 27 | D8-15 | ✓ VERIFIED | Installed info/runtime/build-linked version agree on content support and source identity. |
| 28 | D8-16 | ✓ VERIFIED | README plus first-play guide cover the required player journey. |
| 29 | DOC-04 concurrency | ✓ VERIFIED | Interrupted generation/staging tests retained; one metadata owner. |
| 30 | DEL-07 precision | ✓ VERIFIED | Version/SHA-256 strings and exact integer sizes preserved. |
| 31 | D8-19 | ✓ VERIFIED | Retained actual opening/audio campaign; MSX path unchanged by additive diffs. |
| 32 | D8-10 | ✓ VERIFIED | Only supplied matching raw inputs or the accepted baseline supply the route. |
| 33 | D8-20 private | ✓ VERIFIED | Private paths/identities/captures stay local; public synthetic results do not substitute. |
| 34 | PLAY-01 empty/encoding | ✓ VERIFIED | Exact role bytes and frame/sample counts; no text-normalization or nonzero-audio shortcut. |
| 35 | D8-14 | ✓ VERIFIED | Published player bundle contains self-contained core, matching info, guide, notices and artifact manifest with exact source identity. |
| 36 | D8-17 | ✓ VERIFIED | Current-tree release consumer suite passes, including the source-archive rebuild/relocate case. |
| 37 | DEL-07 boundary | ✓ VERIFIED | Member/platform/version/digest boundary rejection controls pass; staging is not treated as publication. |
| 38 | D8-18 recurring | ✓ VERIFIED | Recurring checks are registered with nonzero coverage and assertion-specific controls. |
| 39 | D8-20 rights | ✓ VERIFIED | `validate_repository_inventory` passes (123 items); the 70-path frontend set, four rows, two deleted dispositions and nested manifest records re-derived clean. |
| 40 | D8-17 shipping | ✓ VERIFIED | Exact sanitized-source and published-download gates remain required at separate shipping; staging cannot pass publication or Phase 10. |
| 41 | DEL-07 staged | ✓ VERIFIED | Staged members/source inputs are checked; the published prerelease supplies obtain-a-release proof. |
| 42 | 08-06-02 acceptance | ✓ VERIFIED | Same-run notification, valid retry and unchanged sentinels retained from the source-bound qualification. |
| 43 | 08-15 native-save identity | ✓ VERIFIED | `docs/native-save.md` records `96435bf5…` in both rows; live `python3 tools/verify_sdk.py --suite save` reports the same `save_source_identity_sha256` with `outcome: pass` (7 cases, 2,265 assertions) and qualified macOS/Darwin/APFS host evidence; `test_ci_policy` passes 15/15. |

## Required Artifacts

| Artifact | Expected | Status | Details |
|---|---|---|---|
| `src/host/mvs_archive.c` | Bounded ZIP parsing and deterministic normalization | ✓ VERIFIED | Substantive; imported by CLI and Libretro routes. |
| `src/libretro/libretro_core.c` | Whole-content loading, fixed BIOS lookup, native admission and callbacks | ✓ VERIFIED | Wired; `.zip` → `load_zip_content` → `gn_mvs_archive_normalize`; fixed BIOS candidate order. |
| `tools/mvs/qualify_local_boot.py` | Source-bound private route acceptance and report generation | ✓ VERIFIED | Substantive; retained qualification evidence. |
| `docs/first-play.md` | Player install, loading, controls, save/state and recovery instructions | ✓ VERIFIED | Current; includes supported set list and recovery table. |
| `tests/consumers/test_release_consumer.py` | Extracted player bundle consumer and member identity checks | ✓ VERIFIED | Focused source-archive rebuild/relocate test green. |
| `docs/rights-inventory.md` | Current digest and immutable revision for every rights-candidate source | ✓ VERIFIED | `validate_repository_inventory` passes with 123 items; manifest row SHA-256 `629085a2…` at revision `e34bbaa6…`. |
| `tests/fixture/rights-manifest.json` | Exact Phase 06/08 source set and current fingerprints | ✓ VERIFIED | Source set exactly equals the 70-path `FRONTEND_PHASE_SOURCE_FILES`; `test_state_exchange.py` removed; nested records rebound. |
| `docs/native-save.md` | Current measured save evidence bound to its exact source identity | ✓ VERIFIED | Both identity rows carry `96435bf5…`; bytes 28,520, SHA-256 `11adff28…`; live save suite passes with the same identity. |

## Key Link Verification

| From | To | Via | Status | Details |
|---|---|---|---|---|
| `tools/mvs/mvs_import.c` | `src/host/mvs_archive.c` | Compatibility wrappers call the shared archive normalizer | ✓ WIRED | Importer calls the shared normalizer; native runtime independent of ZIP/filesystem. |
| `retro_set_environment` / `retro_load_game` | `gn_mvs_archive_normalize` / `gn_load_mvs` | Whole ZIP loaded, normalized and admitted | ✓ WIRED | Direct source trace; system-then-parent BIOS candidate order confirmed. |
| CMake install tree | Player archive and relocated consumer | Exact staged members feed manifest and consumer checks | ✓ WIRED | Current-tree release consumer rebuild/relocate test passes; published v0.4.0 bundle verified. |
| `python3 tools/verify_sdk.py --suite save` / `ci-policy` | `docs/native-save.md` | Measured save-source identity | ✓ WIRED | The live save suite reports `96435bf5…`, matching both documented rows; `test_ci_policy` passes. |

## Data-Flow Trace (Level 4)

| Artifact | Data Variable | Source | Produces Real Data | Status |
|---|---|---|---|---|
| `src/host/mvs_archive.c` | ZIP records and selected role bytes | User-selected game/BIOS ZIP contents | Yes; real selected bytes validated/normalized. | ✓ FLOWING |
| `src/libretro/libretro_core.c` | VFS/fullpath buffers and normalized machine image | RetroArch Load Content plus deterministic BIOS candidate | Yes; system/parent candidate bytes reach the normalizer. | ✓ FLOWING |
| Published player bundle | Core, info, guide, notices, manifest | v0.4.0-player.1 release assets | Yes; anonymous download and SHA-256 re-verified. | ✓ FLOWING |
| `docs/native-save.md` | `save_source_identity_sha256` | `SAVE_SOURCE_PATHS` current bytes | Yes; documented `96435bf5…` equals the live suite-reported identity. | ✓ FLOWING |

## Behavioral Spot-Checks

Read-only source/evidence checks plus focused test runs. No RetroArch GUI session was started.

| Behavior | Command | Result | Status |
|---|---|---|---|
| Current rights inventory matches shipped bytes | `validate_repository_inventory(ROOT)` | `{'passed': True, 'items': 123, ...}` | ✓ PASS |
| Fixture source identity at HEAD | `fixture_source_identity_errors(ROOT, ROOT, "HEAD")` | `[]` | ✓ PASS |
| Frontend provenance contract | `validate_frontend_phase_provenance_contract(manifest, ROOT)` | 82 | ✓ PASS |
| Native-save measured identity | `python3 tools/verify_sdk.py --suite save` | `outcome: pass`, 7 cases, 2,265 assertions; `save_source_identity_sha256: 96435bf5…`; host qualified | ✓ PASS |
| Native-save matrix handoff | `python3 -m unittest tests.workflow.test_ci_policy` | 15 tests OK | ✓ PASS |
| Public-content suite | `python3 -m unittest tests.workflow.test_public_content` | 31 tests OK | ✓ PASS |
| Phase 08 prohibitions | `python3 -m unittest tests.workflow.test_phase08_prohibitions` | 13 tests OK | ✓ PASS |
| Release consumer focused | `python3 -m unittest tests.consumers.test_release_consumer.ReleaseConsumerTests.test_release_archive_rebuilds_offline_and_relocates_consumers` | 1 test OK | ✓ PASS |
| Release recovery + identity | `python3 -m unittest tests.workflow.test_release_recovery tests.workflow.test_release_identity` | 32 tests OK | ✓ PASS |
| Rights revision control | `python3 -m unittest tests.tools.test_verify_playable.RightsRevisionTest` | 10 tests OK | ✓ PASS |
| Phase 08 completion bookkeeping | `python3 -m unittest tests.workflow.test_phase08_completion` + `phase08_completion.py check --plan 08-16` | 18 OK; check status pass | ✓ PASS |
| Build identity / interrupted install | `python3 -m unittest tests.workflow.test_build_identity` | 11 tests OK | ✓ PASS |
| Delivery contract | `python3 -m unittest tests.consumers.test_delivery_contract` | 34 tests OK | ✓ PASS |
| Example-docs consumer contract | `python3 tests/consumers/test_example_docs.py --mode contracts` | Ran 9 tests; FAILED (errors=1) at `test_separate_support_matrices` (missing README phrase) | ✗ FAIL (tracked deferred advisory) |
| DEL-07 published core download | anonymous `curl` + `SHA256SUMS` | HTTP 200; core `9a520d38…` matches `SHA256SUMS` | ✓ PASS |
| DEL-07 published info | anonymous `curl` | HTTP 200; reports `0.4.0 (source dd1bf8c7…)` | ✓ PASS |
| DEL-07 player prereleases present | `gh release list` | v0.3.0-player.1 … v0.4.0-player.1 public, each with player/SDK/source archives, core, info, `INSTALL.md`, `SHA256SUMS` | ✓ PASS |

## Probe Execution

No phase-declared or conventional `scripts/*/tests/probe-*.sh` probes were found. Not applicable.

## Requirements Coverage

| Requirement | Source plans | Description | Status | Evidence |
|---|---|---|---|---|
| LOAD-01 | 08-01, 08-02, 08-03, 08-06, 08-08, 08-09, 08-11, 08-12, 08-13 | Ordinary ZIP reaches the matching native machine | SATISFIED by evidence; ledger remains Pending | Whole-ZIP route wired; retained actual changed-route acceptance. |
| LOAD-03 | 08-02, 08-03, 08-04, 08-06, 08-08, 08-09, 08-11, 08-12, 08-13 | Deterministic BIOS discovery and actionable missing/incompatible errors | SATISFIED by evidence; ledger remains Pending | System-then-parent lookup, required-role validation, fixed messages, retained missing-BIOS/retry evidence. |
| LOAD-04 | 08-01, 08-02, 08-03, 08-04, 08-06, 08-08, 08-09, 08-11, 08-12, 08-13 | Actionable rejection and safe recovery | SATISFIED by evidence; ledger remains Pending | Parser/native/frontend failure and sentinel controls retained. |
| PLAY-01 | 08-06, 08-08, 08-09, 08-11, 08-12, 08-13 | Accepted Metal Slug X opening behavior through ordinary ZIP | SATISFIED by evidence; ledger remains Pending | Retained actual scene/audio campaign; MSX path unchanged by additive diffs. |
| DEL-07 | 08-01, 08-05, 08-07, 08-08, 08-10, 08-11, 08-12, 08-13 | Obtain and install a source-bound public core/info release | SATISFIED by published prerelease evidence; ledger remains Pending | v0.3.0-player.1 … v0.4.0-player.1 are public, anonymous-downloadable, source-bound, with matching core/info. Prerelease/Linux gameplay is DEL-08 (Phase 10) scope. |
| DOC-04 | 08-05, 08-07, 08-08, 08-10, 08-11, 08-12, 08-13 | Current install, BIOS, ZIP, controls, progress and recovery guide | SATISFIED by evidence; ledger remains Pending | First-play guide and linked README cover the required journey; README scope/publication wording is a tracked deferred advisory, not a DOC-04 blocker. |

No requirement is orphaned from plan allocation. All six workstream requirement rows remain **Pending** under the execute-phase completion contract; this report does not change that ledger.

### Decision Coverage

All trackable CONTEXT.md decisions are honored by shipped artifacts. (21/21)

## Anti-Patterns Found

| File | Line | Pattern | Severity | Impact |
|---|---|---|---|---|
| `README.md` | 3-7 | Missing required scope/publication phrases; `no released Libretro core/info package` stale vs published prereleases | ⚠️ Warning | `test_example_docs.py --mode contracts` red; tracked deferred documentation-contract advisory, does not block DOC-04. |
| — | — | No unresolved `TBD`/`FIXME`/`XXX` debt markers in the changed implementation scope | None | No debt-marker blocker. |

The prior blocker row (stale native-save identity) is resolved and no longer appears.

## Human Verification Required

None. The remaining red consumer contract is a deterministic, reproducible documentation-contract failure with an explicit deferred follow-up; it does not require a subjective UI or manual runtime judgment. The actual RetroArch opening campaign remains a retained source-bound receipt rather than a new GUI run.

## Gaps Summary

The single prior gap is genuinely closed. `docs/native-save.md` now records `96435bf5…` in both the measured field and the support-matrix row; the manifest's native-save row (bytes 28,520, SHA-256 `11adff28…`, revision `e67e516e…`) and the manifest's parent inventory row (SHA-256 `629085a2…`, revision `e34bbaa6…`) are rebound; and a live `python3 tools/verify_sdk.py --suite save` run passes with `outcome: pass` (7 cases, 2,265 assertions) reporting the same `save_source_identity_sha256` and qualified macOS/Darwin/APFS host evidence. `test_ci_policy` now passes 15/15. The four re-derived rights/provenance checks are clean: `validate_repository_inventory` (123 items), `fixture_source_identity_errors` (`[]`), `validate_frontend_phase_provenance_contract` (82), and the 70-path frontend source set with `test_state_exchange.py` removed and both stale disposition keys gone.

The README consumer-contract failure is **not** a blocking Phase 08 gap. It is a documentation-contract consistency issue explicitly deferred by the 08-16 plan, with exact intended wording and the exact files a follow-up must change (`README.md`, `docs/first-play.md`, `tools/verify_playable.py`, `tests/consumers/check_package.py`, their tests, and four frontend-manifest rows). It does not affect the DOC-04 player journey (install/BIOS/ZIP/controls/SRAM/recovery are covered by `docs/first-play.md`, which README links and the same check's required-local-target set confirms), and README.md was not modified since the prior pass, so it is not a regression. It is recorded as a deterministic failing test and a tracked advisory — not claimed green — and should be closed by the deferred follow-up before the milestone's publication step.

The player-facing Phase 08 goal (install the core, ordinary ZIP/BIOS loading for the accepted Metal Slug X opening, useful instructions, recoverable errors) is met. Phase 09 and Phase 10 remain unaccepted; do not make broad hardware, platform, game-library or performance claims from this bounded route.

---

_Verified: 2026-12-11T16:09:26Z_
_Verifier: Claude (gsd-verifier)_
