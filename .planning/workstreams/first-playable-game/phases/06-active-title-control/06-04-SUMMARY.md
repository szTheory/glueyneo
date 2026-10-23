---
phase: 06-active-title-control
plan: "04"
subsystem: mvs-active-scene
tags: [mvs, frontend, qualification, security, ctest]
requires: [06-03]
provides:
  - Current strict-equivalent frontend receipt with validated report, source proof and identity bindings.
  - Plan-level security and validation reconciliation for the bounded selected scene.
  - Separate ordinary integration coverage for the full active-frame horizon.
affects: [first-playable-game-verification]
tech-stack:
  added: []
  patterns: [separate maximum-horizon integration from sanitizer contract timeout]
key-files:
  created:
    - .planning/workstreams/first-playable-game/phases/06-active-title-control/06-04-FINAL-REVIEW.md
    - .planning/workstreams/first-playable-game/phases/06-active-title-control/06-04-FINAL-DOC-REVIEW.md
  modified:
    - CMakeLists.txt
    - tests/mvs/test_mvs_qualification.py
    - experiments/owned_cpu/source-manifest.json
    - docs/mvs-media.md
    - .planning/workstreams/first-playable-game/phases/06-active-title-control/06-SECURITY.md
    - .planning/workstreams/first-playable-game/phases/06-active-title-control/06-VALIDATION.md
    - .planning/workstreams/first-playable-game/phases/06-active-title-control/06-REVIEW-DISPOSITION.md
decisions:
  - Keep the existing 120-second subprocess timeout; move the full 3,600-frame guest/capture execution into its own ordinary integration test.
  - Reconcile the passing strict-equivalent producer receipt under the original frozen criteria without changing thresholds, regions or schedules.
  - Keep GAME-03/GAME-04 and Phase06 acceptance for the separate named verify-work step.
metrics:
  duration: "~46 hours across interrupted execution and resumed closeout"
  completed: 2026-10-23
status: complete
commits: 64
plan_head_before: 03dbafdf5bd4d4d74447c2c021a0860324f91ef0
plan_head_after: e8a50cd47b3d5373cd22d20a32559c8f32ea51d0
actuals:
  tokens: 171953
  tasks: 3
  commits: 64
requirements-completed: []
coverage:
  - id: sampled-input-video-binding
    requirement: GAME-03
    description: "Sampled complete input masks and successful video progress bind original guest output to bounded frontend capture intervals."
    verification:
      - kind: integration
        ref: "ctest --preset owned-debug -R '^(mvs_input_observations|mvs_callback_contract|qualification_frontend_smoke)$' --output-on-failure --no-tests=error"
        status: pass
    human_judgment: false
  - id: strict-frontend-scene
    requirement: GAME-03
    description: "Current strict-equivalent producer evidence passes all eight original selected-scene predicates and aggregate."
    verification:
      - kind: automated_ui
        ref: "python3 -B local/qualification/phase06-current-evidence-check.py"
        status: pass
    human_judgment: false
  - id: bounded-composition-and-closeout
    requirement: GAME-04
    description: "Selected composition, maximum-horizon execution, sanitizer boundaries and the closed security register have automated evidence and independent review."
    verification:
      - kind: integration
        ref: "ctest --preset sdk-asan-ubsan -R '^(mvs_board_behavior|mvs_callback_contract|mvs_input_observations|mvs_import_contract|mvs_failure_diagnostics)$' --output-on-failure --no-tests=error"
        status: pass
      - kind: integration
        ref: "ctest --preset owned-debug -R '^mvs_import_max_horizon$' --output-on-failure --no-tests=error"
        status: pass
      - kind: integration
        ref: "python3 -B tests/tools/check_security_register.py first-playable-game --require-closed --phase 06"
        status: pass
    human_judgment: false
---

# Phase 06 Plan 04: Bounded frontend acceptance and closeout

The current strict-equivalent producer receipt establishes the selected opening
scene under the original frontend predicates, with receipt, source proof and
current identity bindings validated. The full 3,600-frame test now runs outside
the sanitizer contract timeout, while prior failed campaigns remain preserved.

## Task commits

- **06-04-01 — Bounded diagnostic and observation chain:** completed in the
  earlier Plan04 execution commits recorded by the plan ledger.
- **06-04-02 — Current frontend acceptance evidence:** `4af01f91` records the
  strict-equivalent producer proof and receipt under the frozen contract.
- **06-04-02 — Receipt reconciliation:** `19c60b8a` updates the narrow scene
  contract, security disposition and review ledger for the accepted evidence.
- **06-04-03 — Test layering repair:** `83013168` isolates the 3,600-frame
  execution from sanitizer runs without increasing the existing timeout.
- **06-04-03 — Validation and independent reviews:** `e8a50cd4` records the
  current outcomes and clean source/documentation reviews.
- **Execution record:** this summary is committed separately after its
  self-check. The frontmatter commit count of 64 is measured from the persisted
  Plan04 base to `plan_head_after`; it excludes this final summary commit.

## Evidence and results

- The current private checker returns `evidence_valid`, confirms the
  `original_strict_equivalent_producer_v1` receipt and strict-source integrity,
  and reports `frontend_acceptance_established=true`. All eight original
  predicates (`scene`, `composition`, `right`, `left`, `projectile`, `release`,
  `combined`, `scroll`) and aggregate pass across ten frontend roles and sixty
  captures. Source/configuration, producer report, parent and frozen contract
  bindings validate. Earlier failed and incomplete runs remain intact.
- The supported scene is the first character on foot at the opening of
  Mission1: horizontal movement, firing away from melee, release, combined
  direction/fire and a short sustained camera/background-scroll segment.
  Classic mapping is Up/Down/Left/Right to P1 directions, RetroPad B/A/Y/X to
  Neo Geo A/B/C/D, Select to Coin1 and Start to P1 Start. Only Neo Geo A was
  observed as firing; other title-specific action labels remain unqualified.
- The owned-debug configure/build passed. Its full registered CTest run was
  **74/75** in **125.86 seconds**; the only failure was
  `owned_cpu_inventory_check`, whose CMake digest was stale after the new CTest
  registration. The maintained source-manifest refresh corrected that digest;
  the targeted inventory gate then passed **1/1**. The entire suite was not
  repeated after this metadata-only refresh, so no 75/75 full-suite result is
  claimed.
- `mvs_import_max_horizon` passed **1/1** in **18.61 seconds**, executing all
  3,600 requested frames and checking completed frames, sampled masks, and
  captures at frames 0 and 3599. The original 120-second subprocess timeout is
  unchanged. The selected ASan/UBSan suite passed **5/5** in **87.30 seconds**
  with no diagnostic; short real-guest pixels and malformed/over-limit checks
  remain instrumented. The full 3,600-frame workload is not claimed as
  sanitizer-covered.
- Final public documentation, security and inventory CTests passed **4/4**.
  `python3 -B tests/tools/check_security_register.py first-playable-game
  --require-closed --phase 06` passes with zero blocking open rows.
  `python3 -B tools/verify_playable.py --check-docs` and `git diff --check` pass.
- Independent source review and final documentation/manifest/security review
  both report clean with no findings. The current register closes T-06-12 for
  this bounded evidence set; this does not claim general stability, physical
  hardware truth, analog RGB accuracy, performance or full-game compatibility.

## Deviations and limitations

### Auto-fixed issue

**Rule 3 — Resource-bound test layering:** the full 3,600-frame qualification
subprocess exceeded its existing 120-second timeout under the sanitizer's
instrumented `-O0` build. The timeout and assertions were retained; the maximum
horizon moved into a separate ordinary-build CTest while the sanitizer contract
keeps shorter guest and boundary checks. No sanitizer fault was reported.

The optional manual-play route retains a 32-input-change guard that can reject a
longer manual session. This was not the accepted receipt path and was not
re-exercised here. There is no lifetime session quota. The exact submitted
screenshot frame also remains unresolved within its successful-video interval;
host pacing remains distinct from the source-qualified 202,752 MVS clocks per
nominal frame. Audible sound qualification remains Phase07.

No dependency changed. No private media, capture or receipt identity is included
in tracked documentation. GAME-03/GAME-04 remain pending named verification; no
Phase06 acceptance is claimed by this plan summary.

## Self-Check: PASSED

The summary path, task commits and both independent review artifacts were
verified in the current checkout. The private receipt, require-closed gate,
four affected public CTests, documentation gate and whitespace check passed.

## Post-manifest-refresh full-suite rerun — 2026-10-23

After the maintained owned-CPU source manifest was refreshed, the final
post-wave integration rerun executed
`ctest --preset owned-debug --output-on-failure --no-tests=error` and exited
0: **75/75 tests passed** in **138.72 seconds**. `qualification_runner` took
138.71 seconds; `mvs_import_max_horizon` passed in 19.19 seconds. The owned-debug
build reported no work. This fresh run includes the previously failing source
inventory check. The earlier 74/75 result and its stale-manifest diagnosis are
preserved in the Evidence and results section. Sanitizer scope is unchanged:
the selected ASan/UBSan checks passed 5/5, while the 3,600-frame workload stays
ordinary-build-only.
