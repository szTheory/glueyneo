---
phase: 05-selected-mvs-boot
verified: 2026-10-15T01:54:40Z
status: gaps_found
score: "2/5 must-haves verified"
roadmap_score: "2/4 success criteria verified"
source_revision: 6a51aa5ea8033555662d2ea557b9ed48b778b466
implementation_revision: 6a51aa5ea8033555662d2ea557b9ed48b778b466
re_verification:
  previous_status: gaps_found
  previous_score: "1/5"
  previous_verified: "2026-10-14T01:52:51Z"
  previous_source_revision: c7890c7d0c4bb57749c3a988320eefa8c20fd98c
  gaps_closed:
    - "The importer now has distinct actionable messages and safe cleanup/recovery controls; reject-then-valid importer and synthetic Libretro callback tests pass."
  gaps_remaining:
    - "Selected RetroArch load/run/input/unload behavior remains unobserved; the MVS frontend frame/input bridge is still disconnected."
    - "No accepted selected-game attract/start checkpoint exists after the current C46/R22 result."
    - "C46/R22 remains unclassified below native_execution_error; the producer diagnostic repair has no current plan owner."
    - "The current shared HEAD has no exact-SHA hosted MVS receipt."
    - "High tampering threats T-05-34 and T-05-70 remain open because an NMI-disabled negative control is absent."
  regressions: []
covered_files:
  - .github/workflows/ci.yml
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
  - CMakeLists.txt
  - CMakePresets.json
  - docs/evidence-schema.md
  - docs/mvs-media.md
  - docs/ownership-and-errors.md
  - docs/testing.md
  - experiments/owned_cpu/SUBSET.md
  - experiments/owned_cpu/cpu.c
  - experiments/owned_cpu/cpu.h
  - include/glueyneo/glueyneo.h
  - src/instance.c
  - src/libretro/libretro_core.c
  - src/mvs/mvs_bus.c
  - src/mvs/mvs_protocol.c
  - src/sdk_private.h
  - tests/consumers/check_package.py
  - tests/libretro/test_retroarch_smoke.py
  - tests/mvs/test_mvs.c
  - tests/mvs/test_mvs_qualification.py
  - tests/owned_cpu/ORACLE.md
  - tests/sdk/test_matrix_evidence.py
  - tests/tools/test_verify_playable.py
  - tools/mvs/mvs_import.c
  - tools/mvs/mvs_qualify.c
  - tools/mvs/qualify_local_boot.py
  - tools/sdk_evidence.py
  - tools/verify_playable.py
  - tools/verify_sdk.py
covered_digest: "v3:sha256:7f4cf7788eae6b64eca943d6aea3b4a19c911a165937c60b15e61d7e78ebd9ee"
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
  - truth: "A user can load the selected archives through the complete documented RetroArch/import path."
    status: partial
    reason: "The bounded importer, GNMV adapter loader, and native selected-media execution path exist. The current C46 safe result records a fresh qualifier followed by native_execution_error; by the wrapper and producer control flow this requires the importer and native runner to have been invoked. The exact selected bundle has not been exercised through the pinned RetroArch app, and that app observation remains agent-runnable work owned by 05-15 after the missing 05-14 frame/input bridge."
    artifacts:
      - path: src/libretro/libretro_core.c
        issue: "The load branch accepts GNMV, but the app-level selected load/run/unload path has not been exercised."
      - path: tests/libretro/retroarch_smoke.py
        issue: "Current accepted-content checks use generated synthetic GNMV; selected pinned-app observation is pending."
    missing:
      - "Complete the existing 05-14 MVS frame/input bridge."
      - "Use existing 05-15 ownership for the agent-runnable pinned-app selected load/input/unload/exit observation."
  - truth: "The selected guest reaches the game's attract/start path through the required owned CPU and MVS behavior."
    status: failed
    reason: "The current validation record ends with the counted C46/R22 native_execution_error and no first-event discriminator. There is no accepted attract/start checkpoint after that result. This supersedes the stale C26/C27 route; it does not identify a CPU, sound, archive, or media cause."
    artifacts:
      - path: tools/mvs/mvs_qualify.c
        issue: "The current error branch collapses non-bus CPU/run failures to native_execution_error and emits no safe failure-stage or reason."
      - path: .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-VALIDATION.md
        issue: "The terminal row is C46/R22 with no later selected observation."
    missing:
      - "Assign and implement a bounded privacy-safe R22 producer diagnostic repair before any new selected observation; the current plan set has no owner for this repair."
      - "Replan from the actual C46/R22 state, preserving the C50 total bound, MAX_RUN_CHUNKS 256, privacy filters, and no-cause-inference rule."
      - "Retain 05-13's attract/start and protection preconditions; do not route to it until the new diagnostic and continuation gates clear."
  - truth: "The R22 producer preserves enough privacy-safe stage/reason information to classify native_execution_error before another selected observation."
    status: failed
    reason: "gn_mvs_sound_advance collapses Z80 candidate errors to GN_STATUS_CPU_FAILURE, gn_run_mvs returns the same public status for sound and main-CPU execution errors, and mvs_qualify emits only native_execution_error after its bus-fault special case. The safe C46 record has no component, first-event, or run-stage discriminator. The underlying C46 cause remains UNKNOWN."
    artifacts:
      - path: src/mvs/mvs_bus.c
        issue: "The Z80 candidate failure class is not retained in the run result."
      - path: src/instance.c
        issue: "Main-CPU and sound-CPU execution errors converge on a generic status."
      - path: tools/mvs/mvs_qualify.c
        issue: "The generic failure branch discards the run result and prints native_execution_error."
      - path: tools/mvs/qualify_local_boot.py
        issue: "The safe result schema cannot report a coarse producer component or stage that the producer omits."
    missing:
      - "Add an internal bounded failure-stage/reason enum and allowlist only coarse safe categories into the qualifier output."
      - "Add synthetic main-CPU and Z80 fault-injection controls for disjoint categories, stage semantics, and privacy rejection."
      - "Do not claim that new diagnostics identify the prior C46 cause unless fresh deterministic evidence demonstrates it."
  - truth: "The source-qualified sound-command handshake is independently shown not to reply when NMI remains disabled."
    status: partial
    reason: "Runtime NMI delivery is gated by command_pending and nmi_enabled, and the positive synthetic command/NMI/reply test passes. No disabled-NMI negative control exists in the test tree, while high tampering threats T-05-34 and T-05-70 still require it."
    artifacts:
      - path: src/mvs/mvs_bus.c
        issue: "NMI gating is present, but current tests do not exercise the disabled branch as a no-reply control."
      - path: tests/mvs/test_mvs.c
        issue: "The synthetic handshake program enables NMI before waiting for a command; there is no program that leaves NMI disabled and asserts the reply remains unchanged."
      - path: .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-SECURITY.md
        issue: "T-05-34 and T-05-70 remain open high tampering rows."
    missing:
      - "Assign the NMI-disabled no-reply regression to an existing sound/runtime test owner or a small gap plan before closing T-05-34/T-05-70."
      - "Keep the two-instance and no-shortcut controls and distinguish synthetic emulator evidence from selected-game or hardware claims."
  - truth: "The current shared checkout has an exact-SHA hosted MVS receipt for source revision 6a51aa5ea8033555662d2ea557b9ed48b778b466."
    status: failed
    reason: "The tracked hosted receipt qualifies an older candidate revision. Local gates and source/artifact identity do not satisfy the carried exact-current-HEAD hosted requirement."
    artifacts:
      - path: .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-HOSTED-QUALIFICATION.md
        issue: "No receipt is bound to the frozen current HEAD."
      - path: tools/sdk_evidence.py
        issue: "Local identity machinery exists, but no hosted run has emitted a receipt for the current HEAD."
    missing:
      - "After selected-path and review prerequisites clear, use existing 05-16/05-17 ownership for exact-SHA hosted qualification and receipt review."
advisory:
  - finding: "Historical 25-SR-06 archive-test cause remains UNKNOWN and independent of C46/R22."
    category: other
    reason: "A later isolated pass establishes only that run's result; it does not diagnose the earlier failure or C46."
    evidence_status: "historical record retained; no archive cause inferred"
execution_blocker:
  classification: "Current selected run stopped with an unclassified native execution error."
  plan: 05-27
  recorded_result: "C46/R22; fresh qualifier; no safe component, stage, or first-event discriminator; no later selected observation."
  current_state: "Phase remains incomplete. C is 46/50; MAX_RUN_CHUNKS is 256; no counter edit, private rerun, or guest-PC inference was made."
  unknown: "Whether the C46 failure came from the owned CPU, sound CPU, or another internal run path."
---

# Phase 05: Selected MVS Boot Verification Report

**Phase goal:** A user can load the selected private MVS media and see the guest-executed game reach its attract/start path with a documented, bounded configuration.

**Verified:** 2026-10-15T01:54:40Z
**Source revision:** 6a51aa5ea8033555662d2ea557b9ed48b778b466
**Status:** gaps_found. Phase 05 is incomplete.

## Goal achievement

The fresh assessment verifies two of the four roadmap criteria. The carried fifth truth is the current-HEAD hosted-receipt gate. The selected-app path is partially present but its required app observation is pending; the boot criterion is failed at C46/R22. The diagnostic blocker does not establish why that run failed.

| # | Observable truth | Status | Evidence |
|---|---|---|---|
| 1 | A C integrator can supply immutable normalized cartridge and BIOS regions for the selected MVS profile under explicit lifetimes, layout, byte order, and resource limits. | ✓ VERIFIED | The public manifest defines roles, sizes, transforms and ownership. gn_load_mvs validates profile/role counts, exact sizes, total limits and layout, then copies into per-instance state. The named media-contract test passes and checks failed-reload preservation and copy lifetime. |
| 2 | A user can load the selected unmodified local game and BIOS archives through a documented RetroArch/import path whose bounded archive handling stays outside the native core. | ⚠️ UNCERTAIN | The documented bounded C importer and GNMV adapter loader are substantive. Current private-safe C46 evidence reached native_execution_error with a fresh qualifier; control-flow inspection shows that result follows importer success and native-runner invocation. No pinned RetroArch app load of that selected bundle was observed, and the MVS frame/input bridge is absent. Existing owners are 05-14 then 05-15. |
| 3 | A user gets distinct, actionable missing, incompatible, unsupported, malformed, and limit errors; after a rejected load, valid media can load or the instance can be destroyed safely. | ✓ VERIFIED | The importer returns distinct stable classes and actionable generic messages; mutation controls exercise archive errors, atomic cleanup and reject-then-valid import/native load. The Libretro callback test separately proves bounded rejection logs and reject-then-valid synthetic GNMV reload. These checks verify the error and recovery behavior; they do not prove selected-app acceptance. |
| 4 | In the selected configuration, the guest reaches the game's attract/start path through the owned 68000 and required MVS behavior, with source-qualified regression evidence and no canned boot or fabricated handshake. | ✗ FAILED | The current terminal row is C46/R22 native_execution_error, with no attract/start checkpoint and no safe producer discriminator. Independently, retro_run invokes gn_advance_frame, which explicitly returns unsupported-profile for MVS; the adapter has no MVS frame/input path. No cause is inferred from the generic error. |
| 5 | The current shared checkout has an exact-SHA hosted MVS receipt bound to source revision 6a51aa5ea8033555662d2ea557b9ed48b778b466. | ✗ FAILED | The tracked hosted receipt is for an older candidate. Local current-source checks are not a hosted exact-HEAD receipt. |

**Score:** 2/5 verifier truths verified; 2/4 roadmap success criteria verified.

## Re-verification and prior-gap reconciliation

The preserved prior report is available at history/05-VERIFICATION-2026-10-14-c7890c7-point-in-time.md. Its selected frontend gap remains open: src/libretro/libretro_core.c still maps only Right and routes retro_run through fixture-only gn_advance_frame, which returns GN_STATUS_UNSUPPORTED_PROFILE for MVS. The exact selected-app test remains agent-runnable under existing plan 05-15 after the 05-14 bridge work.

The prior error/recovery gap is narrowed. Current importer messages distinguish missing input, missing/incompatible BIOS, unsupported set/feature, malformed archive, resource limit, decompression, ambiguity, allocation and output failures. The mutation test passed 23/23, including reject-cleanup-valid recovery. The callback test passed for malformed, unsupported-profile, missing-audio-BIOS and native-load rejection followed by valid synthetic reload. Thus the generic-classification objection is fixed for the documented importer and synthetic adapter paths; exact selected-app behavior is still unobserved and is carried with the MEDIA-03 uncertainty rather than duplicated as another requirement gap.

The prior attract/start gap is still open, but its stale C26 framing has changed: C46/R22 is now the terminal recorded run. Current evidence gives no first-event detail. The original 25-SR-06 archive-test cause remains UNKNOWN and is independent of C46/R22.

The exact-SHA hosted gate remains open. The old hosted receipt cannot qualify the frozen current source. Plans 05-28 and 05-13 through 05-17 remain held behind the current 05-27 result; the current 05-27 terminal summary is not a safe authorization to continue the old C27 route.

## Current actionable gaps and owners

| Gap | Classification | Existing owner or planning need |
|---|---|---|
| MEDIA-03: finish MVS frontend frame/input bridge and selected app observation | Repo implementation plus automated app verification | 05-14 owns the bridge; 05-15 owns agent-runnable pinned-app load/run/input/unload/exit evidence. Both remain held pending the current continuation route. |
| GAME-02: selected guest attract/start after C46/R22 | Repo behavior and qualification | 05-13 owns its exact attract/protection acceptance branch. Replan from C46/R22 before continuation; preserve C50 and all privacy/budget controls. |
| R22 producer diagnostic | Repo observability; no current plan owns the repair | Assign a bounded source/test owner before another selected observation. The current implementation merges internal main-CPU and Z80 failures into one safe status. This identifies the diagnostic gap only, not C46's cause. |
| T-05-34 / T-05-70 disabled-NMI control | Repo test/security control | Both high tampering rows remain open. Add a synthetic command test that leaves NMI disabled and asserts no reply; do not close the threat from the positive handshake alone. The current plan set needs an explicit test owner. |
| Current exact-SHA hosted receipt | External hosted qualification after prerequisites | 05-16 and 05-17 own hosted qualification, outgoing review and receipt; they remain held behind selected-path and review gates. |
| 25-SR-06 | Historical unknown, not an inferred current defect | Preserve the UNKNOWN cause. Its one later passing diagnostic does not explain it; no further archive rerun or cause claim is made here. |

## Required artifacts

| Artifact | Expected | Status | Details |
|---|---|---|---|
| include/glueyneo/glueyneo.h | Versioned normalized MVS region contract | ✓ VERIFIED | Public role, lifetime, layout and size contract is substantive and used by native MVS loading. |
| src/instance.c | Validated per-instance MVS copy and bounded frame/run APIs | ✓ PRESENT | MVS manifest copy/recovery is wired; gn_advance_frame rejects every non-fixture profile. |
| src/libretro/libretro_core.c | MVS load/run/input adapter | ⚠️ PARTIAL | GNMV load and privacy-safe log outcomes are implemented; retro_run does not invoke MVS execution or map selected-game controls. |
| tools/mvs/mvs_import.c | Bounded selected archive importer with actionable errors | ✓ VERIFIED | Substantive source/identity checks and stable error messages; the named mutation tests pass. |
| tools/mvs/mvs_qualify.c | Bounded guest execution and attract/start qualification | ⚠️ PARTIAL | Guest is genuinely executed; the C46 error path discards the run result and returns only native_execution_error. |
| tools/sdk_evidence.py | Source/dependency/artifact receipt identity | ✓ PRESENT | Local identity path exists; no hosted exact-current-HEAD receipt is recorded. |

The installed artifact query for 05-14 returned 4/4 existing substantive artifacts. Its two planned wiring links are not yet present: the adapter-to-MVS input/run bridge and the instance-to-progress observation path. The 05-15 artifact query returned 2/2 existing artifacts, while neither planned link has been exercised through the selected app. Existence does not close either path.

## Key-link verification

| From | To | Via | Status | Details |
|---|---|---|---|---|
| tools/mvs/mvs_import.c | normalized GNMV bundle | bounded parsing, identity checks, transform, atomic publication | ✓ WIRED | The importer emits the format consumed by the adapter. Generated mutation tests cover errors and recovery; C46's safe status implies importer success before the native runner. |
| src/libretro/libretro_core.c | MVS execution and input APIs | retro_run invokes an MVS frame/input bridge | ✗ NOT WIRED | Source calls gn_advance_frame and polls only Right. |
| tools/mvs/qualify_local_boot.py | selected importer executable | freshness and exact executable identity | ✓ WIRED | Current identity/freshness controls exist; synthetic identity and substitution tests pass. |
| tools/sdk_evidence.py | vendored zlib and mvs_importer artifact | source closure and executed-artifact identity | ✓ WIRED LOCALLY | Source/artifact hashes are used in the local lane; hosted receipt for current HEAD is absent. |
| hosted MVS workflow | frozen current HEAD | exact-SHA receipt | ✗ NOT VERIFIED | Recorded hosted evidence names an older candidate revision. |

## Data-flow trace

| Artifact | Data | Source | Produces real selected data | Status |
|---|---|---|---|---|
| tools/mvs/mvs_import.c | normalized cartridge/BIOS regions | bounded archive inputs and pinned source map | Current C46 status reaches native execution only after import succeeds; exact selected values are not repeated in this report | ✓ FLOWING TO NATIVE RUNNER |
| src/libretro/libretro_core.c | loaded MVS instance | supplied GNMV content | The loader passes parsed regions to gn_load_mvs, which copies into owned state; selected app consumption was not observed | ⚠️ FRONTEND OBSERVATION PENDING |
| src/libretro/libretro_core.c | frame and input response | retro_run to gn_advance_frame | MVS profile is rejected before producing frame data | ✗ DISCONNECTED |
| tools/sdk_evidence.py | source and tested artifact identity | source closure and built importer bytes | Local checks produce identity; no current-hosted receipt is recorded | ✓ FLOWING LOCALLY |

## Requirements coverage

| Requirement | Source | Status | Evidence |
|---|---|---|---|
| MEDIA-02 | Phase 05 | ✓ SATISFIED | Immutable normalized MVS regions, validation, bounded owned copies and failed-reload preservation; named media-contract test passed. |
| MEDIA-03 | Phase 05 | ? BLOCKED | Importer and core load implementations exist, but selected pinned-app load/run/input evidence is pending 05-15 and MVS frame/input wiring is missing in 05-14. |
| MEDIA-04 | Phase 05 | ✓ SATISFIED AT IMPORTER/ADAPTER CONTRACT SCOPE | Distinct actionable importer errors, bounded adapter diagnostics and synthetic reject/recovery controls pass. Exact selected-app behavior is not claimed. |
| GAME-02 | Phase 05 | ✗ BLOCKED | No attract/start checkpoint after C46/R22; the guest error has no safe component discriminator. |

No Phase 05 requirement is orphaned: the plans and roadmap map MEDIA-02/03/04 and GAME-02. No later milestone phase explicitly replaces Phase 05's attract/start or hosted gates, so no gap is deferred.

## Behavioral spot-checks

| Behavior | Command | Result | Status |
|---|---|---|---|
| Region ownership, failed reload preservation and copy lifetime | build/sdk-debug/mvs_test --media-contract | exit 0; MVS selected contract passed | ✓ PASS |
| Libretro GNMV reject logging and reject-then-valid synthetic reload | build/sdk-debug/mvs_test --callback-contract | exit 0; MVS selected contract passed | ✓ PASS |
| Source-qualified synthetic MVS board and positive sound command/NMI/reply behavior | build/sdk-debug/mvs_test --board-behavior | exit 0 in 3.91 s; MVS selected contract passed | ✓ PASS |
| Selected importer malformed/unsupported/limit/BIOS error classes and recovery | python3 tests/mvs/test_mvs_qualification.py --importer build/sdk-debug/mvs_importer --mode mutation | 23/23 passed in 4.005 s | ✓ PASS |
| NMI-disabled no-reply negative control | No named test exists | Source gate is present, but the control is absent | ✗ GAP T-05-34/T-05-70 |
| Actual selected RetroArch app flow | Not run | Agent-runnable 05-15 flow is held; no app launch in this assessment | ? PENDING |

These targeted generated-input tests do not replace selected-media or pinned-app acceptance. No full suite or selected run was repeated.

## Probe execution

No phase-declared probe script was found. Probe execution is not applicable.

## Anti-patterns and test-quality scan

| File | Finding | Severity | Impact |
|---|---|---|---|
| tools/mvs/mvs_qualify.c | Generic error branch discards safe stage/reason data | Blocker | Makes the current R22 result non-actionable; cause remains unknown. |
| tests/mvs/test_mvs.c | No negative no-reply test with NMI disabled | Warning / open security control | Positive handshake evidence cannot close T-05-34 or T-05-70. |

No unreferenced TBD, FIXME, or XXX debt marker was found in the inspected implementation/test paths. Null returns are bounded error exits; no placeholder rendering or static success path was identified.

## Security and evidence boundaries

The code sets NMI delivery from command_pending and nmi_enabled, and resets nmi_enabled to false. The positive synthetic test enables NMI before issuing the command; the test tree contains no disabled-NMI no-reply assertion. Both T-05-34 and T-05-70 therefore remain open as the current security register states.

The C46 evidence was inspected through safe status fields only. It records a fresh qualifier and native_execution_error without a safe stage or first-event discriminator. Inference from the inspected wrapper/producer control flow: reaching this status means importer and native-runner execution were attempted successfully up to the generic run-error branch. It does not identify why execution failed. No media identity, private path, raw diagnostic, guest PC or opcode is included here.

## Re-verification limits and next planning input

This is a point-in-time verdict for source HEAD 6a51aa5ea8033555662d2ea557b9ed48b778b466. It did not launch RetroArch, access hosted CI, change counters or budgets, or repeat the selected run. The three pre-existing unrelated dirty baseline files remained unchanged. The prior report was preserved byte-for-byte at history/05-VERIFICATION-2026-10-14-c7890c7-point-in-time.md.

The next planning input should add an owned synthetic producer-diagnostic repair for the R22 ambiguity and an NMI-disabled no-reply control, then resume the existing C46-bound guest plan under unchanged privacy and budget rules. Keep 05-14/05-15 for frontend bridge and selected app flow, 05-13 for its accepted boot branch, and 05-16/05-17 for hosted evidence after prerequisites. Do not assign the same work again to 05-28's closeout review.

---

_Verified: 2026-10-15T01:54:40Z_
_Verifier: the agent (gsd-verifier)_
