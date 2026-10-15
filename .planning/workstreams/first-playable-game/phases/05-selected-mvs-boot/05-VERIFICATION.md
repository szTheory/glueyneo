---
phase: 05-selected-mvs-boot
verified: 2026-10-15T12:43:24Z
status: gaps_found
score: "2/5 must-haves verified"
roadmap_score: "2/4 success criteria verified"
source_revision: 1e331a206e86f908119bb1048513ac1d228f93e3
implementation_revision: 1e331a206e86f908119bb1048513ac1d228f93e3
re_verification:
  previous_status: gaps_found
  previous_score: "2/5"
  previous_verified: "2026-10-15T01:54:40Z"
  previous_source_revision: 6a51aa5ea8033555662d2ea557b9ed48b778b466
  gaps_closed:
    - "Synthetic production-path failures now retain safe first-failure stage/category and completed-main-instruction evidence; current mvs_failure_diagnostics passes."
    - "A source-mapped NMI-disabled pending/no-handler/no-reply control now passes before guest enable/reply; current mvs_board_behavior passes."
  gaps_remaining:
    - "The MVS RetroArch frame/input bridge and selected pinned-app workflow remain incomplete."
    - "No accepted selected-game attract/start checkpoint exists after C46/R22."
    - "No exact-current-HEAD hosted MVS receipt exists."
    - "The required owned CPU source-inventory gate still rejects CMakeLists.txt."
    - "The native wrapper can accept a positive result from a nonzero child exit and can lose its post-launch receipt on invalid UTF-8."
    - "The current app smoke precheck prevents its malformed-GNMV input from reaching the adapter rejection path."
  regressions:
    - "A fresh owned-CPU inventory check exits 1 on the CMakeLists.txt source-manifest record; CMakeLists.txt changed after the prior verification."
covered_files:
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-01-PLAN.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-01-SUMMARY.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-02-PLAN.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-02-SUMMARY.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-03-PLAN.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-03-SUMMARY.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-04-PLAN.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-04-SUMMARY.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-05-PLAN.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-05-SUMMARY.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-06-PLAN.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-06-SUMMARY.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-07-PLAN.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-07-SUMMARY.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-08-PLAN.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-08-SUMMARY.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-09-PLAN.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-09-SUMMARY.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-10-PLAN.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-10-SUMMARY.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-11-PLAN.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-11-SUMMARY.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-12-PLAN.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-12-SUMMARY.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-13-PLAN.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-14-PLAN.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-15-PLAN.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-16-PLAN.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-17-PLAN.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-18-PLAN.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-18-SUMMARY.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-19-PLAN.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-19-SUMMARY.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-20-PLAN.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-20-SUMMARY.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-21-PLAN.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-21-SUMMARY.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-22-PLAN.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-22-SUMMARY.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-23-PLAN.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-23-SUMMARY.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-24-PLAN.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-24-SUMMARY.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-25-PLAN.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-25-SUMMARY.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-26-PLAN.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-26-SUMMARY.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-27-PLAN.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-27-SUMMARY.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-28-PLAN.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-29-PLAN.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-29-SUMMARY.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-30-PLAN.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-30-REVIEW.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-30-SUMMARY.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-CLOSEOUT-REVIEW.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-GAP-LEDGER.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-INTEGRATION.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-SECURITY.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-VALIDATION.md
  - CMakeLists.txt
  - docs/mvs-media.md
  - docs/ownership-and-errors.md
  - docs/rights-inventory.md
  - docs/testing.md
  - experiments/owned_cpu/source-manifest.json
  - src/instance.c
  - src/libretro/libretro_core.c
  - src/mvs/mvs_bus.c
  - src/sdk_private.h
  - tests/libretro/callback_harness.c
  - tests/libretro/retroarch_smoke.py
  - tests/mvs/qualification_failure_driver.c
  - tests/mvs/test_mvs.c
  - tests/mvs/test_mvs_qualification.py
  - tests/sdk/test_evidence.py
  - tests/sdk/test_matrix_evidence.py
  - tools/mvs/mvs_import.c
  - tools/mvs/mvs_qualify.c
  - tools/mvs/qualify_local_boot.py
  - tools/owned_cpu/inventory.py
  - tools/public_content.py
  - tools/sdk_evidence.py
  - tools/verify_sdk.py
covered_digest: "v3:sha256:c01ff1c3545c9981ec5e118db39f4305e28ab0abc3a50743cc8778dd4f003200"
behavior_unverified: 0
overrides_applied: 0
must_haves:
  truths:
    - "A C integrator can supply immutable normalized cartridge and BIOS regions for the selected MVS profile under explicit lifetimes, layout, byte order, and resource limits."
    - "A user can load the selected unmodified local game and BIOS archives through a documented RetroArch/import path whose bounded archive handling stays outside the native core."
    - "A user gets distinct, actionable missing, incompatible, unsupported, malformed, and limit errors; after a rejected load, valid media can load or the instance can be destroyed safely."
    - "In the selected configuration, the guest reaches the game's attract/start path through the owned 68000 and required MVS banking, protection, timing, interrupts, and sound-CPU handshakes, with source-qualified regression evidence and no canned boot or fabricated handshake."
    - "The current shared checkout has an exact-SHA hosted MVS receipt whose source and tested artifacts are bound to its public-safe revision."
  artifacts:
    - path: include/glueyneo/glueyneo.h
      provides: Versioned normalized MVS manifest and immutable region contract
    - path: src/libretro/libretro_core.c
      provides: MVS content load and frame/input bridge for the pinned frontend
    - path: tools/mvs/mvs_import.c
      provides: Bounded selected game/BIOS archive import with actionable error messages
    - path: tools/mvs/qualify_local_boot.py
      provides: Freshness-bound selected-media qualification and safe result shaping
    - path: tools/mvs/mvs_qualify.c
      provides: Bounded owned-CPU/MVS guest execution and attract/start check
    - path: tools/sdk_evidence.py
      provides: Source, dependency, and tested-artifact identity for the MVS receipt
  key_links:
    - from: tools/mvs/mvs_import.c
      to: normalized GNMV bundle
      via: bounded archive parsing, selected source identity checks, region transform and atomic publication
    - from: src/libretro/libretro_core.c
      to: MVS execution and input APIs
      via: retro_run invokes an MVS frame/input bridge and forwards supported frontend input
    - from: tools/mvs/qualify_local_boot.py
      to: selected importer executable
      via: freshness proves the exact configured importer before execution
    - from: tools/sdk_evidence.py
      to: vendored zlib and mvs_importer artifact
      via: MVS receipt identity binds dependency source and executed importer bytes
    - from: hosted MVS workflow
      to: current shared HEAD
      via: exact-SHA hosted receipt binds tested source and artifact identities
  prohibitions: []
gaps:
  - truth: "A fresh owned-CPU inventory accepts the CMakeLists.txt source identity required by the current build."
    status: failed
    reason: "The fresh owned inventory command exits 1 with 'stale source manifest record: CMakeLists.txt'. Plan 05-30's required owned Debug gate was 65/66 for the same failure; this verifier reproduced the inventory failure without repeating the suite."
    artifacts:
      - path: CMakeLists.txt
        issue: "The current MVS CTest registration changed the file identity recorded by the owned CPU inventory."
      - path: experiments/owned_cpu/source-manifest.json
        issue: "The recorded CMakeLists.txt identity does not match the current source."
    missing:
      - "Assign and justify the manifest identity refresh under an explicit owner, then rerun the required current-source gate; do not waive the check."
  - truth: "A native qualification process with nonzero exit status cannot produce an accepted attract_start result."
    status: failed
    reason: "Independent synthetic reproduction supplied valid positive JSON with exit status 9; run_selected_qualification returned attract_start because it parses stdout without checking execution.returncode."
    artifacts:
      - path: tools/mvs/qualify_local_boot.py
        issue: "The positive-result path accepts valid JSON without requiring successful process exit."
      - path: tests/mvs/test_mvs_qualification.py
        issue: "There is no regression for a valid positive result paired with a nonzero process exit."
    missing:
      - "Require exit status zero before accepting attract_start, preserve legitimate nonzero native_execution_error diagnostics, and test both branches."
  - truth: "A launched native qualification with invalid UTF-8 still produces a safe conservative attempt receipt."
    status: failed
    reason: "Independent synthetic reproduction confirms text decoding can raise UnicodeDecodeError after launch before main writes the receipt, losing attempted-state accounting."
    artifacts:
      - path: tools/mvs/qualify_local_boot.py
        issue: "The subprocess uses text decoding and the post-launch handlers do not catch UnicodeError."
      - path: tests/mvs/test_mvs_qualification.py
        issue: "There is no invalid-UTF-8 child-output regression for safe receipt persistence."
    missing:
      - "Catch and sanitize decoding failure after launch, preserve uncertain/consumed attempt state, and test without exposing output bytes."
  - truth: "Selected GNMV content can execute through the RetroArch MVS frame/input path."
    status: failed
    reason: "retro_load_game loads GNMV, but retro_run polls only Right and calls gn_advance_frame; that API explicitly rejects every profile except the public fixture. The adapter does not call gn_run_mvs or an MVS input API."
    artifacts:
      - path: src/libretro/libretro_core.c
        issue: "The MVS load edge is wired, but the run/input edge is not."
      - path: src/instance.c
        issue: "gn_advance_frame returns GN_STATUS_UNSUPPORTED_PROFILE for MVS."
    missing:
      - "Complete the existing 05-14 MVS frame/input bridge and generated-MVS callback coverage."
  - truth: "The selected app path observes load, supported input, clean exit, and malformed-bundle adapter rejection."
    status: partial
    reason: "The current smoke returns unknown for selected MVS content, lacks a bundle-output route, and rejects malformed GNMV in its own precheck before launching RetroArch. The current 05-15 acceptance description expects the adapter rejection itself."
    artifacts:
      - path: tests/libretro/retroarch_smoke.py
        issue: "Selected MVS results are not classified and malformed content cannot reach the app adapter."
      - path: tools/mvs/qualify_local_boot.py
        issue: "The qualifier exposes no bundle-output option for the selected app runner."
      - path: .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-15-PLAN.md
        issue: "Its malformed-bundle path needs an explicit controlled precheck exception while retaining default strict validation."
    missing:
      - "Preserve 05-15 as owner; clarify its malformed-bundle route so a controlled fixture reaches adapter rejection without weakening ordinary preflight."
      - "Complete the agent-runnable selected load/input/rejection/unload/exit observation."
  - truth: "The selected game reaches an accepted attract/start path through the owned CPU and required MVS behavior."
    status: failed
    reason: "The latest counted selected observation remains C46/R22 native_execution_error. New synthetic diagnostics do not classify the historical C46 result and no accepted selected attract/start checkpoint follows it."
    artifacts:
      - path: tools/mvs/mvs_qualify.c
        issue: "The new producer can classify future synthetic native errors but does not retroactively establish C46 cause or a selected success."
      - path: .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-VALIDATION.md
        issue: "The current safe validation row remains C46/50 at R22 with no later selected observation."
    missing:
      - "Keep C46 cause UNKNOWN; after all required gates and wrapper repairs pass, proceed only through the preserved plan 05-30 handoff rules and unchanged acceptance preconditions."
      - "Use existing 05-28/05-13 ownership for eligible evidence and final acceptance; do not infer or fabricate a boot result."
  - truth: "The current shared checkout has an exact-SHA hosted MVS receipt for source revision 1e331a206e86f908119bb1048513ac1d228f93e3."
    status: failed
    reason: "No hosted MVS receipt binds the current shared HEAD and tested artifacts; local focused checks and the older candidate receipt do not satisfy this contract."
    artifacts:
      - path: .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-HOSTED-QUALIFICATION.md
        issue: "There is no receipt for the current frozen HEAD."
      - path: tools/sdk_evidence.py
        issue: "Local identity validation exists, but no hosted run has emitted a matching receipt."
    missing:
      - "Preserve 05-16/05-17 hosted and outgoing-review ownership after selected-path and other prerequisites pass."
---

# Phase 05: Selected MVS Boot Verification Report

**Phase Goal:** The user can load a selected Metal Slug X game and BIOS and reach its attract/start path through the selected emulator core on the owned 68000 CPU with MVS banking, protection, timing, interrupts, and sound-CPU handshake behavior supported by source-qualified evidence.

**Verified:** 2026-10-15T12:43:24Z
**Frozen source:** 1e331a206e86f908119bb1048513ac1d228f93e3
**Status:** gaps_found
**Re-verification:** Yes — after prior gaps at 6a51aa5.

## Goal Achievement

### Observable Truths

| # | Truth | Status | Evidence |
|---|---|---|---|
| 1 | A C integrator can supply immutable normalized cartridge and BIOS regions under explicit layout, byte order, lifetime, and resource bounds. | ✓ VERIFIED | The public normalized-region contract and gn_load_mvs copy path remain substantive and wired. Prior named media-contract verification passed; current SDK build and artifact sanity show no regression. |
| 2 | A user can load the selected unmodified local game and BIOS archives through a complete documented RetroArch/import path. | ✗ FAILED | Importer → GNMV → native qualifier is structurally wired, but the app route has no bundle-output connection, selected MVS smoke remains unknown, and retro_run cannot run an MVS image. The guest frame/input bridge is absent in src/libretro/libretro_core.c and gn_advance_frame explicitly rejects MVS. |
| 3 | A user receives actionable missing, incompatible, unsupported, malformed, and limit errors and can recover safely after a rejection. | ✓ VERIFIED — importer/adapter contract scope | Current mvs_import_mutation passed 1/1; importer mutation controls include stable classes, atomic rejection, and recovery. Existing MVS callback-contract coverage and bounded wrapper diagnostics remain wired. This does not claim the selected pinned-app negative path works; the smoke currently pre-rejects malformed GNMV. |
| 4 | The selected guest reaches its attract/start path through the owned CPU and required source-qualified MVS behavior. | ✗ FAILED | No accepted checkpoint follows C46/R22. The new production diagnostic path and disabled-NMI control are synthetic/source-mapped evidence only; no C47 call occurred. |
| 5 | The current shared checkout has a hosted MVS receipt bound to its exact SHA and tested artifacts. | ✗ FAILED | There is no current-HEAD hosted receipt. Local evidence, public-content checks, and a historical candidate receipt do not satisfy this requirement. |

**Score:** 2/5 truths verified; 2/4 roadmap success criteria verified.

### Roadmap Success Criteria

| # | Criterion | Status | Evidence |
|---|---|---|---|
| 1 | Integrator supplies immutable normalized MVS regions under explicit lifetime, layout, byte order, and limits. | ✓ VERIFIED | Public API and per-instance copy contract; media-contract evidence retained from previous verification. |
| 2 | User loads selected unmodified archives through documented RetroArch/import path with bounded archive handling outside the native core. | ✗ FAILED | Import is structurally bounded, but complete selected pinned-app route and MVS run/input wiring are absent. |
| 3 | Rejections produce distinct actionable errors and valid recovery or safe instance destruction. | ✓ VERIFIED at importer/adapter contract scope | Current mutation test passed 1/1; app-level malformed-bundle rejection remains an integration gap. |
| 4 | Selected guest reaches attract/start through owned 68000 and required MVS behavior with source-qualified regression evidence. | ✗ FAILED | C46/R22 remains the last counted selected result; no accepted start checkpoint exists. |

## Re-verification and Scope

The previous canonical report was copied byte-for-byte to history/05-VERIFICATION-2026-10-15-6a51aa5-point-in-time.md before replacement. The exact 30 phase plans and all 24 available summaries were reviewed. Twenty-four summaries contain 75 coverage entries; the coverage audit classified 47 as auto-passed and 28 as present, with zero schema errors. These plan-summary classifications do not prove phase acceptance. The installed summary classifier for 05-30 reports three entries: two automated entries pass and one remains present but not passing because the required gate failed.

This assessment is frozen at source revision 1e331a206e86f908119bb1048513ac1d228f93e3. No selected media import or native run, RetroArch launch, hosted action, or C47 attempt was made. The original 25-SR-06 archive-test cause remains UNKNOWN and is independent of the C46/R22 result.

## Required Artifacts

| Artifact | Expected | Status | Details |
|---|---|---|---|
| include/glueyneo/glueyneo.h | Versioned normalized MVS manifest and immutable region contract | ✓ VERIFIED | Public contract is present; load copies the source bytes into per-instance storage. |
| src/libretro/libretro_core.c | MVS content load and frame/input bridge | ⚠️ PARTIAL | GNMV load is wired through gn_create/gn_load_mvs. retro_run still calls fixture-only gn_advance_frame and samples only Right. |
| tools/mvs/mvs_import.c | Bounded selected archive importer with actionable errors | ✓ VERIFIED | Source provides bounded parsing, role checks, transformations, and atomic normalized-bundle publication; mutation test passes. |
| tools/mvs/qualify_local_boot.py | Freshness-bound qualification and safe result shaping | ⚠️ BLOCKED | Importer and native process are invoked through freshness checks; exit status is not checked before positive JSON acceptance, and UnicodeDecodeError can escape after launch. |
| tools/mvs/mvs_qualify.c | Bounded owned-CPU/MVS execution and attract/start test | ✓ VERIFIED AS AN ARTIFACT | Source loads GNMV and calls gn_run_mvs with bounded execution and sourced acceptance checks. No selected pass is proven. |
| tools/sdk_evidence.py | Source, dependency, and tested-artifact identity | ⚠️ PARTIAL | Local evidence verification passes 28 cases/62 assertions. No hosted receipt for the current HEAD exists. |

## Key Link Verification

| From | To | Via | Status | Details |
|---|---|---|---|---|
| tools/mvs/mvs_import.c | Normalized GNMV bundle | bounded parsing, identity checks, transform, atomic publication | ✓ WIRED | CLI writes a normalized bundle after validation. |
| tools/mvs/qualify_local_boot.py | selected importer executable | importer freshness verification before use | ✓ WIRED | Wrapper checks configured importer identity before the selected execution path. |
| tools/mvs/mvs_qualify.c | MVS instance | gn_load_mvs then bounded gn_run_mvs | ✓ WIRED | Structural native path exists; no selected invocation followed the halt. |
| src/libretro/libretro_core.c | MVS execution/input APIs | retro_run MVS frame/input bridge | ✗ NOT WIRED | retro_run calls gn_advance_frame, which returns unsupported for MVS; no MVS input API is called. |
| tools/mvs/qualify_local_boot.py | accepted native result | launch, process exit, decode, safe_result | ⚠️ PARTIAL | JSON shape is filtered, but process exit and decode failures can bypass required result trust/accounting. |
| hosted MVS workflow | exact current HEAD | hosted receipt binds source and artifacts | ✗ NOT VERIFIED | No current-SHA hosted receipt exists. |
| malformed selected bundle | adapter rejection | smoke launches app with controlled malformed bundle | ✗ NOT WIRED | Smoke preflight rejects malformed GNMV before application launch. |

## Data-Flow Trace (Level 4)

| Value | Source | Flow | Status |
|---|---|---|---|
| Normalized MVS regions | bounded archive importer and GNMV content | GNMV is parsed by retro_load_game or mvs_qualify; gn_load_mvs copies regions into per-instance state | ✓ FLOWING for structural load |
| Selected MVS frame/input result | frontend callbacks | retro_run samples Right, calls fixture-only gn_advance_frame, emits NULL frame on unsupported profile | ✗ DISCONNECTED for MVS execution |
| Native failure detail | per-instance first-failure record | gn_run_mvs → bounded qualifier JSON → safe_result allowlist | ⚠️ FLOWING WITH DEFECTS; false positive on nonzero exit and lost receipt on invalid UTF-8 |
| Malformed app result | GNMV input | smoke validator rejects it before RetroArch starts | ✗ DISCONNECTED from adapter rejection |

## Behavioral Spot-Checks and Current Evidence

| Check | Command or source | Result | Status |
|---|---|---|---|
| Native diagnostic producer and safe wrapper schema | ctest --preset sdk-debug -R '^(mvs_failure_diagnostics|mvs_board_behavior)$' --output-on-failure --no-tests=error | 2/2 passed: diagnostics 3.06 sec; board behavior 5.81 sec; 5.82 sec total | ✓ PASS |
| Disabled-NMI no-reply then guest-enable/reply | mvs_board_behavior within the focused CTest above | Synthetic source-mapped control passed; it is not selected-game or hardware truth. | ✓ PASS |
| Importer error/recovery mutations | ctest --preset sdk-debug -R '^mvs_import_mutation$' --output-on-failure --no-tests=error | 1/1 passed in 5.55 sec | ✓ PASS |
| SDK matrix identity/omission controls | python3 tests/sdk/test_matrix_evidence.py | 8 tests passed | ✓ PASS |
| SDK evidence CLI controls | tools/sdk_evidence.py --all | 28 cases / 62 assertions passed | ✓ PASS |
| Required owned-CPU inventory | python3 tools/owned_cpu/inventory.py check --build-dir build/owned-debug | Exit 1: stale source manifest record: CMakeLists.txt | ✗ FAIL |
| Current MVS CTest inventory | ctest --test-dir build/sdk-debug -N -L mvs | Exact ten-case inventory; see below | ✓ ENUMERATED |
| Current public-content/history and rights scan | python3 -I tools/public_content.py --root . --history-revision HEAD | Exit 0; 48 rights rows passed; zero findings | ✓ PASS |
| Phase 04 documentation gate | verify_playable.py --check-docs | Passed | ✓ PASS |

SDK Debug configure/build for the four requested targets completed successfully. The exact whole owned Debug gate is not claimed green: Plan 05-30 recorded 65/66 with owned_cpu_inventory_check as the sole failure, and this verifier freshly reproduced the narrower inventory-check failure. No full 66-test rerun was performed. The downstream SDK/MVS/storage aggregate and sanitizer gates were not run after the Plan 05-30 halt.

### Current 10-case MVS CTest inventory

| Test | This verification |
|---|---|
| mvs_synthetic_trace | Enumerated; not run |
| mvs_media_contract | Enumerated; not run in this batch |
| mvs_import_contract | Enumerated; not run in this batch |
| mvs_failure_diagnostics | Passed |
| mvs_import_mutation | Passed |
| mvs_callback_contract | Enumerated; not run |
| mvs_boot_checkpoint | Enumerated; not run |
| mvs_attract_predicate | Enumerated; not run |
| mvs_board_behavior | Passed |
| mvs_import_fuzz_corpus | Enumerated; not run |

The 10 names above are the complete current MVS label inventory. The two focused CTests and the importer mutation test do not imply that all ten passed in this verification.

## Probe Execution

No phase-declared probe path or conventional scripts/tests/probe-*.sh file was found. No probe was run.

## Requirements Coverage

| Requirement | Source | Status | Evidence |
|---|---|---|---|
| MEDIA-02 | Phase 05 plans and REQUIREMENTS.md | ✓ SATISFIED | Normalized immutable region contract and media-validation/copy evidence. |
| MEDIA-03 | Phase 05 plans and REQUIREMENTS.md | ✗ BLOCKED | Missing MVS frame/input bridge and incomplete selected pinned-app path; existing owners 05-14 and 05-15. |
| MEDIA-04 | Phase 05 plans and REQUIREMENTS.md | ✗ BLOCKED end-to-end | Importer error and recovery controls pass, but selected app malformed-bundle rejection is prevented by the smoke precheck; wrapper has two trust/accounting defects. |
| GAME-02 | Phase 05 plans and REQUIREMENTS.md | ✗ BLOCKED | No accepted selected attract/start checkpoint after C46/R22. |
| Orphaned Phase 05 requirements | REQUIREMENTS.md | None | All four planned IDs MEDIA-02/03/04 and GAME-02 are owned by Phase 05; no orphan found. |

All eight trackable CONTEXT.md decisions were honored. No later roadmap phase explicitly covers these Phase 05 gaps; nothing is deferred.

## Anti-Patterns Found

| File | Line | Pattern | Severity | Impact |
|---|---:|---|---|---|
| docs/mvs-media.md | 638 | TODO citation for commands 12–14 marked no-effect in pinned MAME source | ℹ️ INFO | Source-quoted external TODO; not an unfinished implementation in this phase. |

No unreferenced TBD/FIXME/XXX debt markers, placeholder implementations, or hardcoded empty user-visible output were found in the changed source and test paths reviewed.

## Security and Decision Evidence

The current security reconciliation covers all 30 phase threat models: 129 unique rows, 94 closed, 28 high open, and seven medium open. This does not mean 35 new code defects. T-05-34 and T-05-70 close on the passing disabled-NMI negative control at synthetic emulator-source scope; T-05-100 also closes in that scope. T-05-101 remains open because CR-31-01 and CR-31-02 break the current-call trust/accounting boundary. No risk acceptance or phase acceptance is recorded.

## Current Findings and Owner Routing

| Finding | Classification | Current owner or next action |
|---|---|---|
| Stale CMakeLists.txt source-manifest identity | Actionable repository gate blocker | Proposed bounded gap plan 05-31 should explicitly own the manifest row, justify the update, rerun inventory and required gates. No 05-31 plan exists in this report. |
| CR-31-01 nonzero exit can become false attract_start | Actionable wrapper blocker | Proposed bounded gap plan 05-31; reject positive outcomes on nonzero exit while preserving valid nonzero native error diagnostics. |
| CR-31-02 invalid UTF-8 can lose attempted receipt | Actionable wrapper blocker | Proposed bounded gap plan 05-31; catch decode failure, persist a safe uncertain/consumed attempt receipt, and test without exposing bytes. |
| Missing MVS frame/input path | Existing implementation owner | 05-14 owns the MVS bridge and generated-MVS callback coverage. |
| Selected pinned RetroArch load/input/rejection/unload/exit path | Existing app-test owner | 05-15 owns it. Clarify its controlled malformed-bundle route so the test reaches adapter rejection while strict ordinary preflight remains. |
| Attract/start predicate and CPU/source-admission evidence | Existing acceptance owners | 05-13 owns final acceptance; 05-28 owns oracle/admission and combined review, only after a valid unchanged handoff. |
| Exact current-revision hosted MVS receipt | Existing hosted owners | 05-16/05-17 retain hosted qualification, outgoing review, and receipt ownership after prerequisites pass. |
| C46/R22 native_execution_error | Preserved unknown | Do not infer a cause from synthetic diagnostics. C47 is unspent; current count remains C46/50, R22, MAX_RUN_CHUNKS 256. |
| 25-SR-06 archive-test failure | Historical independent unknown | A later pass does not diagnose it; keep separate from C46/R22. |

The 05-30 closeout halted at task 3 after its required owned Debug gate recorded 65/66. The sole failure was owned_cpu_inventory_check rejecting CMakeLists.txt; the manifest was explicitly outside 05-30 ownership and no refresh or waiver occurred. The plan completed 2/3 tasks and did not make a selected call. C47 was not attempted, C remains 46/50, and 05-28 has no accepted handoff. Downstream aggregate/sanitizer gates and a selected observation were therefore not performed.

## Advisory (New Scope, Unevidenced)

None. Each current blocker above has source, named-test, or reproducible gate evidence. Earlier unresolved threats outside the listed immediate repairs retain their existing plan owners.

## Human Verification Required

No manual-only or physical verification item is opened. The selected pinned-app and hosted checks are agent-runnable but remain blocked behind their current code, review, and gate prerequisites. No app launch or hosted action occurred.

## Gaps Summary

Phase 05 is not achieved. The required normalized-region contract and importer/adapter error-recovery contract are evidenced, but the complete selected RetroArch path and GAME-02 attract/start result are absent. Three immediate repository repairs are evidenced: the owned source-manifest mismatch and two qualification-wrapper defects. The selected app malformed-bundle test also needs a 05-15 contract clarification so its negative input reaches the adapter. The new diagnostics classify future synthetic native failures but do not classify the old C46/R22 result. The exact-current-HEAD hosted receipt remains outstanding.

---

_Verified: 2026-10-15T12:43:24Z_
_Verifier: the agent (gsd-verifier)_
