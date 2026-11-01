---
phase: "09"
slug: "last-blade-2-and-safe-progress"
status: draft
nyquist_compliant: false
wave_0_complete: false
created: "2026-11-01"
---

# Phase 09 — Validation Strategy

> Per-phase validation contract for implementation feedback. Commands are planned, not run.

---

## Test Infrastructure

| Property | Value |
|----------|-------|
| **Framework** | CTest with Unity C tests and registered Python observers |
| **Config file** | `CMakeLists.txt`, `CMakePresets.json` |
| **Quick run command** | After task-owned Wave 0 registration: `cmake --build --preset owned-debug && ctest --preset owned-debug -R '^(mvs_lb2_profile_contract|mvs_lb2_import_contract|mvs_lb2_state_contract|mvs_lb2_isolation_contract|libretro_lb2_route_contract|libretro_lb2_fresh_process_contract)$' --output-on-failure --no-tests=error` |
| **Full suite command** | `cmake --preset owned-debug && cmake --build --preset owned-debug && ctest --preset owned-debug --output-on-failure --no-tests=error` |
| **Estimated runtime** | Not measured during planning. Record a representative filtered run before treating it as a quick feedback command. |

These are candidate commands derived from current CTest registration. They do not launch or inspect private media in this planning step. Keep actual RetroArch evidence local to the authorized phase work and out of public CI when it contains private-derived data.

---

## Sampling Rate

- **After every task commit:** Run its PLAN.md focused command, narrowed to changed seams without dropping required negative controls. Every runnable automated command has a following observable failure definition in its plan.
- **After every plan wave:** Reuse the completed build and run affected integration checks; do not repeat the full suite without new changes or an unresolved failure that justifies it.
- **Before `$gsd-verify-work`:** Plan 09-04 runs the full public suite once on the settled source, plus no-launch validation of current private actual-frontend evidence. A later acceptance-owning repair requires affected retests and identity refresh, not blind reuse.
- **Max feedback latency:** 30 seconds is a target, not a measurement; measure the first representative filtered run and adjust task sampling to observed cost.

---

## Per-Requirement Verification Map

The final task and threat mapping follows. All rows are pending implementation; new candidate tests are not registered yet. The actual local modes below are created by the plans and are never public CI tests.

| Requirement | Plan / Wave / Task | Threat Ref | Secure Behavior | Test Type | Automated Command | File Exists | Status |
|-------------|--------------------|------------|-----------------|-----------|-------------------|-------------|--------|
| LOAD-02 | 09-01 / W1 / 01,02; 09-04 / W4 / 02 | T-09-01,02,04,16,17 | Finite whole-container validation, pinned digest/unique complete image, exact profile caps and atomic failure; both selected layouts. | Generated importer/mutation plus private supplied-layout validation | `cmake --build --preset owned-debug && ctest --preset owned-debug -R '^(mvs_lb2_import_contract|mvs_import_contract|mvs_media_contract|mvs_failure_diagnostics|mvs_import_mutation)$' --output-on-failure --no-tests=error` | New named suite is Wave 0 in 09-01-02; old suites exist | Pending |
| PLAY-02 | 09-01 / W1 / 01,03; 09-04 / W4 / 02 | T-09-03,04,05,15,17 | Genuine profile, ordered active-match/input/release, complete aligned callback PCM and action omission; no private public output. | Generated route/audio controls plus actual pinned RetroArch | `cmake --build --preset owned-debug && ctest --preset owned-debug -R '^(mvs_lb2_profile_contract|libretro_lb2_route_contract|qualification_frontend_replay)$' --output-on-failure --no-tests=error`; local wrapper modes `route` and `audio` | New suites/wrapper are Wave 0 in 09-01-01 | Pending |
| FRONT-04 | 09-02 / W2 / 01,03; 09-03 / W3 / 01,02; 09-04 / W4 / 02 | T-09-06,07,08,11,12,13,14 | Neutral completed-frame capture; terminated exporter/distinct actual frontend importer, independent reset-prefix witness, both policy-specific suffix comparisons/autosave off. | Native/process and synthetic frontend controls plus actual fresh-process routes | `cmake --build --preset owned-debug && ctest --preset owned-debug -R '^(mvs_lb2_state_contract|sdk_state_process|libretro_lb2_fresh_process_contract|libretro_mvs_retention)$' --output-on-failure --no-tests=error`; local wrapper modes `continuation` and `policies` | State suite is Wave 0 in 09-02-01; frontend suite is Wave 0 in 09-03-01 | Pending |
| STATE-05 | 09-02 / W2 / 01,02,03; 09-04 / W4 / 02 | T-09-06,07,08,09,10,17,19 | Separate identities, cross-game rejection without mutation, old-writer snapshot continuation, per-instance state/receipt ownership. | Identity/hostile/old-state/isolation and adapter regressions | `cmake --build --preset owned-debug && ctest --preset owned-debug -R '^(mvs_lb2_state_contract|mvs_lb2_isolation_contract|sdk_state_identity|sdk_state_hostile|libretro_mvs_state_rejection|libretro_mvs_retention)$' --output-on-failure --no-tests=error` | New native suites are Wave 0 in 09-02-01 and expanded in 09-02-03 | Pending |

All commands fail on nonzero exit or missing/zero-case required suite. Each actual local command requires a complete current-identity private receipt and all required semantic/output channels; blocked/skipped/unknown is not pass. Use the full runnable command forms and adjacent `<fails_when>` clauses in the plans. `$PHASE09_INPUT_MANIFEST` and `$PHASE09_OUTPUT_DIR` are execution-only explicit private inputs, never printed or committed. `--validate-receipt` reopens raw evidence without launching any game.

The D9-01 planning target is fixed: P1 Kaede vs P2 Moriya, active-match RIGHT 8 / neutral 1 / A 1 / neutral 30 guest frames, and a 3,600-guest-frame ceiling. Use the game's ordinary stage/default and bind the actual stage privately. Task 09-01-01 records selector mechanics during the first authorized route; reachability, video/action and PCM effects remain unverified. Failure to satisfy the selected pair/schedule/ceiling halts for a decision checkpoint before changing the target. Planning choices are not runtime evidence.

## Unresolved assumptions and source/prohibition coverage

`09-SOURCE-AUDIT.md` maps every GOAL, REQ, RESEARCH and D9 decision, records all eight research assumptions and the two-stage prohibition recall→precision audit. The ten incoming spec-less edges remain explicitly UNRESOLVED: LOAD-02 empty/encoding; PLAY-02 adjacency/empty/encoding/ordering; FRONT-04 idempotency/concurrency; STATE-05 idempotency/concurrency. No edge resolution or prohibition enforcement is claimed from planning. Preserve that equality during execution; every unresolved item needs a tested disposition or a visible remaining consequence.

Research's six planning dispositions now have exact owners and later evidence requirements in `09-RESEARCH.md`; private bytes/rights, reachability, measured resource behavior/RSS, hardware correctness, candidate PCM threshold sufficiency and old-snapshot continuation remain execution-gated. The chosen 134 MiB expanded-input/1,920-comparison limits require boundary/allocation proof in 09-01-02. A7's candidate 120 music frames / 30-frame blocks / 30-frame action window require matched action-omission calibration in 09-01-03. Prior MSX old-writer bytes and future continuation are owned by 09-02-02. No empirical success is asserted.

P09-01 through P09-08 all remain `status: unresolved`, `verification: null` in Plan 09-04's flat scalar `must_haves.prohibitions`. Task 09-04-02 explicitly maps each statement/status to dedicated clean/known-bad subjects and its focused route/fresh-process suites, rights check and named upstream evidence tasks. These planned fail-first controls are unexecuted; no prohibition is resolved by this revision and no test-tier descriptor is predeclared.

---

## Wave 0 Requirements

- [ ] 09-01-01: Generate rights-safe normalized LB2 fixtures; register `mvs_lb2_profile_contract` and `libretro_lb2_route_contract` before the tracer verification.
- [ ] 09-01-02: Register `mvs_lb2_import_contract`; add verified renames, extra revisions, unique merged images, conflicting roles, competing images, empty/encoding, limits and allocation cases.
- [ ] 09-01-01/03: Add bank edge/fallback, protection/sample bounds, deterministic match/input/video/PCM semantic and omission controls.
- [ ] 09-02-01: Register `mvs_lb2_state_contract` and `mvs_lb2_isolation_contract` with actual nonzero cases; extend independent native process/old-snapshot witnesses in 09-02-02/03.
- [ ] 09-03-01: Register `libretro_lb2_fresh_process_contract`; add private-local actual restart/state comparison with no public media/output.
- [ ] 09-03-02: Add distinct historical/hybrid SRAM, autosave-zero, repeated/stale/competing invocation controls.
- [ ] 09-04-02: Add non-vacuous per-prohibition clean/known-bad receipt/privacy controls and retain MSX/GNFX/GNMV/state/save/ABI identities.

---

## Manual-Only Verifications

No separate manual-only verification is declared here. The required actual-RetroArch route should use the automated local harness where available; the exact commercial media and any private-derived receipt remain local and are not public test fixtures.

---

## Validation Sign-Off

- [ ] All plan tasks have an `<automated>` verify command or an explicit Wave 0 dependency.
- [ ] Sampling continuity: no three consecutive tasks without automated verification.
- [ ] Wave 0 covers every missing LB2 test reference.
- [ ] No watch-mode flags.
- [ ] Feedback latency measured against the 30-second target.
- [ ] Set `nyquist_compliant: true` only after validation gaps are closed.

**Approval:** Pending plan review and implementation validation.
