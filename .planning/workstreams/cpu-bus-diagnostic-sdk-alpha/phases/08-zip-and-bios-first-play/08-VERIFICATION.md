---
phase: 08-zip-and-bios-first-play
verified: 2026-10-31T04:32:17Z
status: gaps_found
score: 33/42 must-haves verified
covered_files:
  - .github/workflows/release.yml
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/STATE.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-01-PLAN.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-01-SUMMARY.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-02-PLAN.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-02-SUMMARY.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-03-PLAN.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-03-SUMMARY.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-04-PLAN.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-04-SUMMARY.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-05-PLAN.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-05-SUMMARY.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-06-PLAN.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-06-SUMMARY.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-07-PLAN.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-07-SUMMARY.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-08-PLAN.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-08-SUMMARY.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-CONTEXT.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-EXECUTION-VALIDATION.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-RESEARCH.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-REVIEW-DISPOSITION.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-REVIEW-FIX.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-REVIEW.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-SECURITY.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-VALIDATION.md
  - CMakeLists.txt
  - README.md
  - cmake/GlueyneoBuildIdentity.cmake
  - cmake/glueyneo_build_identity.h.in
  - docs/first-play.md
  - docs/frontend-continuation.md
  - docs/mvs-media.md
  - docs/native-save.md
  - docs/ownership-and-errors.md
  - docs/releasing.md
  - docs/rights-inventory.md
  - src/host/mvs_archive.c
  - src/host/mvs_archive.h
  - src/libretro/glueyneo_libretro.info
  - src/libretro/libretro_core.c
  - tests/consumers/check_package.py
  - tests/consumers/test_check_package.py
  - tests/consumers/test_delivery_contract.py
  - tests/consumers/test_release_consumer.py
  - tests/fixture/rights-manifest.json
  - tests/libretro/callback_harness.c
  - tests/libretro/retroarch_smoke.py
  - tests/libretro/state_safety.c
  - tests/libretro/test_frontend_registration.py
  - tests/libretro/test_frontend_replay.py
  - tests/libretro/test_retroarch_smoke.py
  - tests/mvs/fuzz_import.c
  - tests/mvs/test_mvs.c
  - tests/mvs/test_mvs_qualification.py
  - tests/sdk/test_matrix_evidence.py
  - tests/workflow/test_build_identity.py
  - tests/workflow/test_ci_policy.py
  - tests/workflow/test_phase08_completion.py
  - tests/workflow/test_public_content.py
  - tests/workflow/test_release_identity.py
  - tests/workflow/test_release_recovery.py
  - tools/mvs/frontend_replay.py
  - tools/mvs/mvs_import.c
  - tools/mvs/qualify_local_boot.py
  - tools/public_content.py
  - tools/release_manifest.py
  - tools/release_state.py
  - tools/sdk_evidence.py
  - tools/verify_playable.py
  - tools/verify_sdk.py
  - tools/workflow/phase08_completion.py
covered_digest: "v4:sha256:4a85571ec3312d65ddabe7ba53a74891b05cab3e6c317419a3923e4125fce94f"
behavior_unverified: 1
overrides_applied: 0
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
    - statement: MUST NOT present ordinary ZIP recognition as universal Neo Geo compatibility
      status: unresolved
      verification: unclassified in source plan; assign test or judgment owner in planning follow-up
    - statement: MUST NOT publish commercial media, private payload identities, captures, saves or personal paths in player guidance or artifacts
      status: unresolved
      verification: unclassified in source plan; assign test or judgment owner in planning follow-up
    - statement: MUST NOT acquire, synthesize or substitute firmware to conceal missing SM1 or an incompatible admitted BIOS
      status: unresolved
      verification: unclassified in source plan; assign test or judgment owner in planning follow-up
    - statement: MUST NOT pass actual ZIP scene behavior using helper success, old GNMV receipts or unknown audio outcomes
      status: unresolved
      verification: unclassified in source plan; assign test or judgment owner in planning follow-up
    - statement: MUST NOT describe staged artifacts as a qualifying published release or Phase 10 delivered-byte proof
      status: unresolved
      verification: unclassified in source plan; assign test or judgment owner in planning follow-up
gaps:
  - truth: "08-06-02 acceptance: ZIP qualification can bind an actual frontend notification observation and its retry/sentinel outcomes to the same run and record an accepted result."
    status: failed
    reason: "The current ZIP route assigns notification_outcome = unknown unconditionally, while _phase08_zip_acceptance_complete requires notification_outcome == pass. The report writer preserves unknown rather than fabricating evidence, but no producer can record an actually observed notification; this prevents the existing task from reaching accepted completion."
    artifacts:
      - path: tools/mvs/qualify_local_boot.py
        issue: "ZIP report producer hardcodes unknown at lines 6532-6533; completion predicate requires pass at lines 6958-6969."
      - path: tests/mvs/test_mvs_qualification.py
        issue: "The named regression proves unknown notification and missing memory fail closed; it does not provide an observation producer."
    missing:
      - "Add a same-run producer that binds actual frontend notification/retry/sentinel observations to the current input, frontend and configuration identities, retaining fail-closed behavior."
      - "Add focused regressions for observed pass, missing observation, mismatched run identity and retry/sentinel outcomes; then finish the existing 08-06-02 task after GUI testing is explicitly resumed."
behavior_unverified_items:
  - truth: "DOC-04 concurrency: Interrupted build/staging never exposes a partly generated identity/info artifact as complete; source metadata and docs have one owner."
    test: "Exercise an interrupted identity/info generation or staging operation and then inspect the visible install/package result."
    expected: "No partial identity/info artifact is exposed as complete, and the source metadata has a single authoritative owner."
---

# Phase 08: ZIP and BIOS first play Verification Report

**Phase Goal:** A player can install the intended core and use ordinary ZIP/BIOS loading for the accepted Metal Slug X opening scenario, with useful instructions and recoverable errors.
**Verified:** 2026-10-31T04:32:17Z
**Status:** gaps_found
**Re-verification:** No — initial verification.

## Goal Achievement

The public implementation is substantially present and its source-bound non-GUI checks are green, but Phase 08 has not achieved its full goal. The ZIP acceptance producer cannot record the actual frontend notification outcome needed to complete its report, and the actual private ZIP opening scenario, user-visible recovery sequence, and published release remain unaccepted. The explicit GUIHOLD is respected; this report did not launch RetroArch or perform input/focus/network/publication actions.

### Observable Truths

| # | Truth | Status | Evidence |
|---|---|---|---|
| 1 | Roadmap SC1: Normal RetroArch ZIP load, deterministic BIOS lookup and useful missing-firmware explanation. | UNCERTAIN | Source path is wired (`libretro_core.c`); actual ordinary pinned RetroArch load and visible error remain unaccepted under GUIHOLD. |
| 2 | Roadmap SC2: Accepted opening movement, actions, scroll/composition and representative sound in actual RetroArch. | UNCERTAIN | Existing native and callback coverage is positive; no accepted actual ZIP scene/audio outcome. |
| 3 | Roadmap SC3: Actionable archive/runtime errors and recoverable replacement/retry without changing machine/save/input state. | UNCERTAIN | Native diagnostics/state/retry controls pass; actual frontend presentation and private sentinels were not accepted. |
| 4 | Roadmap SC4: Player obtains a source-bound published release with matching core/info. | UNCERTAIN | Exact staging and relocated consumer gates pass; publication and anonymous download remain a separate, unstarted shipping step. |
| 5 | Roadmap SC5: README and first-play instructions cover install, BIOS, ZIP, controls, saves/states and recovery. | VERIFIED | `README.md`, `docs/first-play.md`; source-bound `verify_playable.py --check-docs` receipt passes. |
| 6 | D8-01: CLI media path uses extracted C host component; native runtime has no archive/filesystem dependency. | VERIFIED | `mvs_import.c` wrappers call `mvs_archive.c`; CMake keeps archive/zlib in host targets. |
| 7 | D8-02: ZIP records/extents validate before selection; bounded stored/DEFLATE paths reject unsupported features. | VERIFIED | Current importer contract/fuzz corpus and sanitizer receipts; artifact and target wiring inspected. |
| 8 | D8-11 CLI: Existing exit values and fixed actionable diagnostic mappings are preserved. | VERIFIED | `mvs_archive` error mapper, CLI wrapper and focused importer diagnostics coverage. |
| 9 | LOAD-04 adjacency/empty: Half-open adjacency is accepted; overlap, duplicate, empty and truncated containers reject. | VERIFIED | Named boundary controls in current importer contract. |
| 10 | Phase requirement ledger only records coverage during execute; DEL-07 stays pending until separately qualifying publication/download. | VERIFIED | `phase08_completion.py` and mutation tests; scoped requirement rows remain Pending. |
| 11 | D8-04: Renamed MSX payloads require expanded length, CRC and pinned digest. | VERIFIED | Importer tests and pinned role metadata validation. |
| 12 | D8-05: Exactly one full normalized role image admits; aliases collapse only when validated/equal. | VERIFIED | Ambiguity, duplicate-name and alias/conflicting-role assertion controls. |
| 13 | D8-06: Equivalent member order/name/compression preserves media/state/replay/save/ABI identity and continuation. | VERIFIED | Native importer/continuation tests compare actual role bytes and state behavior. |
| 14 | D8-03: Work and peak allocations are bounded over archives, extras, scratch, zlib, output and machine buffers. | VERIFIED | Source limits, documented measured bounds, allocation controls and affected sanitizer campaign. |
| 15 | D8-18 fixtures: Public fixtures exercise identity, ambiguity, exhaustion and isolation with assertion-specific checks. | VERIFIED | Current source-bound frontend/importer coverage has positive counts and targeted controls. |
| 16 | LOAD-04 ordering: Equivalent input permutations normalize equally; conflicts reject regardless of enumeration order. | VERIFIED | Order permutation and conflicting-candidate tests pass. |
| 17 | LOAD-03 concurrency: Independent parser calls isolate mutable state and clean up after failed/interrupted calls. | VERIFIED | Concurrent/failure-sweep parser controls and sanitizer results. |
| 18 | D8-07: Normal Load Content supplies whole ZIP; memory and bounded fullpath legacy routes remain usable. | UNCERTAIN | Core has whole-content and legacy branches; actual pinned frontend negotiation/load acceptance remains unknown. |
| 19 | D8-08: BIOS lookup checks system then actual content-parent path; invalid-present system BIOS stops. | VERIFIED | Deterministic source branch and path selection controls. |
| 20 | D8-09: Europe BIOS, SM1 and zoom roles are all validated; alternate firmware cannot substitute. | VERIFIED | Pinned role metadata and negative role/firmware controls; exact accepted input pair identity is retained. |
| 21 | LOAD-03 empty: Empty/unavailable system directory or missing file permits content-parent fallback, else fixed remedy. | VERIFIED | Null/empty/path and missing-firmware controls. |
| 22 | LOAD-03 encoding: Frontend UTF-8 paths and exact bounded archive byte names are used without normalization/search. | VERIFIED | Checked path lengths and byte-exact name tests. |
| 23 | D8-11 player: Player sees fixed actionable notification/log fallback without private-path leakage. | UNCERTAIN | Callback calls and fixed-message tests exist; actual pinned frontend presentation was not observed. The impossible-to-record ZIP observation is separately reported as FAILED below. |
| 24 | D8-12: Rejected replacement preserves machine/SRAM ownership and permits a later valid frontend load. | VERIFIED | Named state-safety and callback recovery tests pass; source cleanup/replacement ordering is wired. |
| 25 | D8-13: Recovery preserves save/input sentinels and distinguishes historical/preserved SRAM from receipt ownership. | VERIFIED | State/sentinel ownership controls and tests pass. |
| 26 | D8-18 failures: Failure controls assert notification, retention and recovery predicates, not merely a crash. | VERIFIED | Assertion-specific negative controls are in the existing named test owners. |
| 27 | D8-15: Installed core info, extensions and version bind to the same content/source identity. | VERIFIED | Generated info/build identity parity, install checks and real relocated consumer. |
| 28 | D8-16: Short README/guide lead through install, BIOS, ZIP, controls, progress and recovery. | VERIFIED | Docs gate passes and README links the first-play guide. |
| 29 | DOC-04 concurrency: Interrupted generation/staging never exposes partial identity/info as complete. | PRESENT_BEHAVIOR_UNVERIFIED | Complete-build checks pass, but no named automated test exercises interruption/atomicity; see deferred automated verification. |
| 30 | DEL-07 precision: Version/SHA strings remain exact and member lengths remain exact integers. | VERIFIED | Precision/boundary controls in manifest and delivery contract. |
| 31 | D8-19: Actual pinned RetroArch preserves the first Mission 1 action/composition/audio predicates through ZIP/BIOS. | UNCERTAIN | This exact private route was not accepted; GUIHOLD remains active and latest attempt is excluded as unknown. |
| 32 | D8-10: Only supplied matching bytes or accepted baseline feed the route; missing SM1 blocks private acceptance. | VERIFIED | Baseline/input manifest identity preflight matches allowed source; no substitution or new firmware sourcing. |
| 33 | D8-20 private: Private identities, captures, progress and outputs stay local; synthetic public evidence cannot replace commercial evidence. | VERIFIED | Ignored-path/public-content scanner and complete current rights/source inventory checks pass. |
| 34 | PLAY-01 empty/encoding: Missing/empty bytes fail and native comparisons use exact role bytes and frame/sample counts. | VERIFIED | Empty/encoding and positive nonzero assertion controls pass. |
| 35 | D8-14: Player archive derives from qualified optimized install and includes core/info/guide/notices/identity. | VERIFIED | Exact member manifest and extracted real relocated player consumer pass. |
| 36 | D8-17 package: Intended-source/staging/download consumers retain exact identities and publication remains separate. | VERIFIED | Protected source/stage/download consumer contract rejects staged-only publication claims. |
| 37 | DEL-07 boundary: Invalid/mismatched/missing player members reject; staging never satisfies public availability. | VERIFIED | Wrong/extra/missing/duplicate/platform/version/digest controls pass. |
| 38 | D8-18 recurring checks: Existing frontend/importer/sanitizer/package lanes cover new behavior with positive counts. | VERIFIED | Source-bound frontend and sanitizer lanes and positive case/assertion receipts pass. |
| 39 | D8-20 rights: Exact current helper/dependency inventory includes no private commercial bytes in CI/archive. | VERIFIED | Current 47-file scope, rights inventory and public-content scans pass. |
| 40 | D8-17 shipping: Exact sanitized source and published-download proof remain required; staging cannot pass Phase 10. | VERIFIED | Workflow gate and release consumer tests preserve separate publish authority. |
| 41 | DEL-07 staged: Staged members and source inputs are checked; missing proof stays pending/failed. | VERIFIED | Delivery contract and source-bound stage receipt preserve pending publication. |
| 42 | 08-06-02 acceptance: Actual notification/retry/sentinel observations can be bound to a ZIP run and accepted. | FAILED | ZIP producer hardcodes `notification_outcome = "unknown"` (`qualify_local_boot.py:6532-6533`), while completion requires `== "pass"` (`:6958-6969`). A targeted test confirms fail-closed behavior but cannot create observed evidence. |

**Score:** 33/42 truths verified (7 uncertain, 1 present but behavior-unverified, 1 failed).

### Required Artifacts

| Artifact | Expected | Status | Details |
|---|---|---|---|
| `src/host/mvs_archive.c` / `.h` | Bounded ZIP parser and normalizer | VERIFIED | Substantive API; used by CLI and frontend paths; limits and error statuses covered by importer/sanitizer tests. |
| `src/libretro/libretro_core.c` | Ordinary ZIP, BIOS lookup, native admission and callbacks | VERIFIED for source/wiring; runtime route UNCERTAIN | `retro_load_game` reaches ZIP normalization/native admission and fixed error callbacks. Actual pinned frontend route has no accepted outcome. |
| `tools/mvs/qualify_local_boot.py` | Source-bound private acceptance reporter | FAILED at acceptance wiring | ZIP branch writes notification as `unknown`; no observation producer exists and acceptance requires `pass`. |
| `docs/first-play.md`, `README.md` | Player installation and recovery guide | VERIFIED | README links guide; docs check passes. |
| CMake identity/info/install and consumer scripts | Source-bound install/player bundle | VERIFIED | Install identity and real extracted relocated player consumer checks pass. |

`verify.artifacts` returned PASS for every declared artifact across all eight plans. Each artifact was then manually traced for substantive implementation and call/build/test wiring. The generic key-link query could not resolve several plan descriptions as literal paths; the links below were traced in source and existing tests instead.

### Key Link Verification

| From | To | Via | Status | Details |
|---|---|---|---|---|
| `tools/mvs/mvs_import.c` | `src/host/mvs_archive.c` | Compatibility wrappers call shared normalizer | WIRED | Source trace and importer tests. |
| `CMakeLists.txt` | host archive target | Host-only zlib linkage, excluded from native runtime | WIRED | Target graph and SDK consumers. |
| `retro_set_environment` | `retro_load_game` | Negotiated content/VFS and system directory | WIRED | Registration and callback harness; actual frontend operation remains uncertain. |
| `retro_load_game` | `gn_mvs_archive_normalize` → `gn_load_mvs` | Bounded archives then native admission | WIRED | Actual data-flow in core; private ZIP acceptance incomplete. |
| Rejection/retry path | state/save owners | cleanup and subsequent valid load | WIRED | Callback/state-safety named tests pass. |
| CMake install tree | player archive / relocated consumer | Manifest-created exact install members | WIRED | Package and real extracted consumer controls pass. |
| Changed source paths | existing CI lanes | Fail-safe policy classification | WIRED | Current policy and sanitizer receipts pass. |

### Data-Flow Trace (Level 4)

| Artifact | Data | Source | Produces real data | Status |
|---|---|---|---|---|
| `mvs_archive.c` → `libretro_core.c` | Validated role bytes | Actual bounded ZIP/VFS or file buffer | Yes | FLOWING: normalized bytes feed native admission; no static fallback. |
| Native core → frontend callbacks | Frame pixels and audio samples | `retro_run` frame/audio result | Yes | FLOWING in source and callback harness; actual game-scene acceptance remains unknown. |
| Build identity → core info/package | Version/source identity | Current build configuration and install tree | Yes | FLOWING; manifest and extracted consumer verify actual artifacts. |

### Behavioral Spot-Checks

| Behavior | Command/evidence | Result | Status |
|---|---|---|---|
| ZIP completion fails closed without notification/memory evidence | `python3 -B -m unittest tests.mvs.test_mvs_qualification.Phase08ZipRouteTests.test_zip_report_requires_notification_and_memory_evidence_for_completion -v` | Passed; unknown notification and missing memory refuse completion, positive evidence can pass the predicate. | PASS |
| Player instructions match the implemented install contract | `python3 -B tools/verify_playable.py --check-docs` (current-source Plan 08-08-03 receipt) | Documentation gate passed. | PASS |
| Callback contract | `ctest --preset owned-debug -R '^mvs_callback_contract$' --output-on-failure --no-tests=error` (saved `LastTest.log`) | Named test passed; elapsed 22.27 s, so this supplemental spot-check exceeded the usual 10-second target. | PASS |
| Actual pinned RetroArch ZIP opening, visible error, retry and sentinels | Not run | Explicit GUIHOLD; no accepted actual outcome. | SKIP / UNCERTAIN |

The existing final non-GUI source-bound campaign was reused: current rights/content and CI-policy gates, 15 frontend CTests and positive assertion counts, save/state checks, affected sanitizer tests, offline extracted-source SDK/player consumers and exact packaging checks passed on source `05e8211cdb159f8f15a452b77b0470516a4de0ed`. It was not repeated. The final broad campaign receipt reports 850.12 seconds. Latest ZIP attempt after foreground ownership was lost is excluded as unknown, not treated as a native failure or pass.

### Probe Execution

No phase-declared probes or conventional `scripts/*/tests/probe-*.sh` probes were found; not applicable.

### Requirements Coverage

| Requirement | Source plan | Assessment | Evidence |
|---|---|---|---|
| LOAD-01 | 01, 02, 03, 08 | PARTIAL / Pending | ZIP parser and core route are implemented and tested, but no accepted normal pinned RetroArch ZIP load. |
| LOAD-03 | 01–03, 08 | PARTIAL / Pending | BIOS role/path validation and fixed remedies are tested; actual route and visible missing-firmware response are not accepted. |
| LOAD-04 | 01–04, 08 | PARTIAL / Pending | Structural diagnostics, native retention and retry controls pass; actual frontend notification/retry/sentinel evidence and its producer remain incomplete. |
| PLAY-01 | 04, 06, 08 | BLOCKED / Pending | No accepted actual ZIP scene, composition, sound and causal input result. |
| DEL-07 | 01, 05, 07, 08 | STAGING VERIFIED; PUBLIC AVAILABILITY PENDING | Exact player members/source and staging/download consumers pass; no publication or anonymous live download. Separate shipping boundary. |
| DOC-04 | 01, 05, 07, 08 | CONTENT VERIFIED; execution ledger remains Pending | README/guide and docs gate cover all requested topics. Execute contract intentionally keeps the canonical row Pending. |

No Phase 08 requirement is orphaned. The scoped requirement ledger was left unchanged and all six rows remain Pending as required by the execute contract.

### Anti-Patterns Found

| File | Line | Pattern | Severity | Impact |
|---|---|---|---|---|
| — | — | No unreferenced `TBD`, `FIXME`, or `XXX` markers or substantive stubs found in the 47-file source scope. | — | No source blocker. |
| `docs/mvs-media.md` | source-note entry | Mentions an upstream TODO about an unmodeled RTC command. | INFO | It is an explicit upstream limitation note, not an unreferenced local completion marker or a Phase 08 ZIP stub. |

### Unresolved Plan Prohibitions

Five plan prohibitions remain `unresolved` and omit the `verification` tier. Current rights/content scans and the explicit private-input and staging boundaries provide relevant evidence, but the plans do not declare these as enforcement. They remain flagged and are not treated as passed: ZIP is not universal compatibility; commercial/private inputs are excluded from public material; firmware is not acquired/synthesized/substituted; helpers/old GNMV/unknown audio cannot replace actual ZIP evidence; staged artifacts are not described as published or as Phase 10 proof.

### Deferred Automated Verification

| Work | Current blocker or boundary | Required automated evidence / next action |
|---|---|---|
| Actual ZIP scenario and recovery | Producer gap is reported above; GUIHOLD remains active. | Repair and regress the same-run notification/retry/sentinel producer first. After explicit GUI resume, run the existing pinned RetroArch qualification against exact inputs and identities; no current GUI run is authorized. |
| DOC-04 interrupted generation/staging invariant | No named test exercises interruption atomicity. | In planning follow-up, add a deterministic regression that interrupts generation/staging and proves no partial identity/info artifact is exposed as complete. |
| Published release and anonymous download | Deliberate separate shipping boundary; no release action was taken. | At a separately chosen shipping workflow, run protected exact-source staging, extracted consumer and anonymous published-download checks. |

### Planning Follow-up

The five unresolved prohibitions need an explicit verification tier and enforcement owner in the next planning/audit pass. Reuse current rights, input-boundary and publication-gate evidence; retain every prohibition as unresolved until that disposition is recorded. This is planning/audit bookkeeping, not a manual test or approval request.

### Gaps Summary

The codebase provides a real bounded ZIP parser, deterministic role/BIOS validation, frontend wiring, recoverable native replacement controls, useful docs, and source-bound package gates. One specific implementation gap blocks the existing private acceptance task: the ZIP qualifier has no producer for an observed frontend notification outcome, and its completion predicate correctly refuses `unknown`. Actual pinned RetroArch scene/audio and recovery outcomes remain unknown under GUIHOLD. Publication remains pending a separate automated shipping step and is not an implementation defect in this verification step. The 08-06-02 task should be repaired in place; rerunning its current producer cannot resolve the hardcoded `unknown`.

---

_Verified: 2026-10-31T04:32:17Z_  
_Verifier: gsd-verifier agent_
