---
phase: "09"
slug: "last-blade-2-and-safe-progress"
status: validated
nyquist_compliant: true
wave_0_complete: true
created: "2026-11-01"
updated: "2026-12-11"
---

# Phase 09 — Validation Strategy

> Revised 2026-12-11: Actual Wave 5 acceptance passed at source `af8ad9be`.
> Input compatibility, fixed route, matched audio, fresh-process continuation,
> both SRAM policies and all five final no-launch validators passed with an
> empty owned-frontend set. The deferred actual items are closed; all four
> phase requirements have automated verification. Earlier offline and failure
> evidence remains recorded in the 09-04 and 09-06 summaries.

---

## Test Infrastructure

| Property | Value |
|----------|-------|
| **Framework** | CTest with Unity C tests and registered Python observers |
| **Config file** | `CMakeLists.txt`, `CMakePresets.json` |
| **Quick run command** | After task-owned Wave 0 registration: `cmake --build --preset owned-debug && ctest --preset owned-debug -R '^(mvs_lb2_profile_contract|mvs_lb2_import_contract|mvs_lb2_state_contract|mvs_lb2_isolation_contract|libretro_lb2_route_contract|libretro_lb2_fresh_process_contract)$' --output-on-failure --no-tests=error` |
| **Full suite command** | `cmake --preset owned-debug && cmake --build --preset owned-debug && ctest --preset owned-debug --output-on-failure --no-tests=error` |
| **Measured runtime** | Final serial CTest run took 1184.94 seconds; 140/140 passed. qualification_runner took 283.19 seconds under its 420-second timeout. |

These are candidate commands derived from current CTest registration. They do not launch or inspect private media in this planning step. Keep actual RetroArch evidence local to the authorized phase work and out of public CI when it contains private-derived data.

---

## Sampling Rate

- **After every task commit:** Run its PLAN.md focused command, narrowed to changed seams without dropping required negative controls. Every runnable automated command has a following observable failure definition in its plan.
- **After every plan wave:** Reuse the completed build and run affected integration checks; do not repeat the full suite without new changes or an unresolved failure that justifies it.
- **Before `$gsd-verify-work`:** Plan 09-04 runs the full public suite once on settled source, plus complete production-validator checks with generated evidence only. Plan 09-05 first checks BSV/stdin support, sampled two-port inputs, and real callback progression on the pinned RetroArch path. If those checks pass without foreground activation, no Accessibility or keyboard-event preflight is part of the route. Then refresh and no-launch validate actual route/audio/continuation/policy evidence. If no-focus progression fails, preserve the exact failure and establish whether process-local frame control can preserve the claim before asking for one bounded manual activation. A later acceptance-owning repair requires affected retests and identity refresh, not blind reuse.
- **Max feedback latency:** The final required focused integration slice took 95.83 seconds, exceeding the 30-second target. Use narrower changed-seam checks for quick feedback; retain the full slice for plan acceptance.

---

## Per-Requirement Verification Map

The revised mapping separates existing registered suites/saved evidence, offline validator completion and deferred actual evidence. Existing admissions remain source-bound to 09-01/02 summaries; 09-03's generated evidence cannot close FRONT-04. Actual modes are never public CI tests and never run in offline Wave 4.

| Requirement | Plan / Wave / Task | Threat Ref | Secure Behavior | Test Type | Automated Command | File Exists | Status |
|-------------|--------------------|------------|-----------------|-----------|-------------------|-------------|--------|
| LOAD-02 | 09-01 / W1 / 01,02; 09-04 / W4 / 02 | T-09-01,02,04,16,17 | Finite whole-container validation, pinned digest/unique complete image, exact profile caps and atomic failure; both selected layouts. | Generated importer/mutation plus private supplied-layout validation | `cmake --build --preset owned-debug && ctest --preset owned-debug -R '^(mvs_lb2_import_contract|mvs_import_contract|mvs_media_contract|mvs_failure_diagnostics|mvs_import_mutation)$' --output-on-failure --no-tests=error` | Registered; saved 09-01 evidence | Existing admission retained; offline generated controls pass; full public CTest passes 140/140 |
| PLAY-02 | 09-01 / W1 / 01,03; 09-04 / W4 / 02 offline; 09-05 / W5 / 01 input-path proof and 02 actual route/audio refresh | T-09-03,04,05,15,17 | Genuine profile, ordered active-match/input/release, actual BSV-sampled P1/P2 selector controls, complete aligned callback PCM and action omission; no private public output. | Generated replay controls plus actual pinned RetroArch | `cmake --build --preset owned-debug && ctest --preset owned-debug -R '^(mvs_lb2_profile_contract|libretro_lb2_route_contract|qualification_frontend_replay)$' --output-on-failure --no-tests=error`; local wrapper modes `route` and `audio` | Registered; 09-01 evidence saved; actual route/audio pass at `af8ad9be` | COVERED — actual route 48.871 s and audio 140.210 s pass with strict validators |
| FRONT-04 | 09-02 / W2 / 01,03; 09-03 / W3 / 01,02 offline; 09-04 / W4 / 02 validator; 09-05 / W5 / 03 actual continuation and policies | T-09-06,07,08,11,12,13,14 | Neutral completed-frame capture; terminated exporter/distinct actual frontend importer, independent reset-prefix witness, separate post-restore replay suffix, both policy-specific comparisons/autosave off. | Native/process and generated frontend controls plus actual fresh-process routes | `cmake --build --preset owned-debug && ctest --preset owned-debug -R '^(mvs_lb2_state_contract|sdk_state_process|libretro_lb2_fresh_process_contract|libretro_mvs_retention)$' --output-on-failure --no-tests=error`; local wrapper modes `continuation` and `policies` | Registered; 09-02 native and 09-03 generated evidence saved; actual continuation/policies pass at `af8ad9be` | COVERED — continuation 151.039 s and policies 230.381 s pass with strict validators and all five final validators |
| STATE-05 | 09-02 / W2 / 01,02,03; 09-04 / W4 / 02 | T-09-06,07,08,09,10,17,19 | Separate identities, cross-game rejection without mutation, old-writer snapshot continuation, per-instance state/receipt ownership. | Identity/hostile/old-state/isolation and adapter regressions | `cmake --build --preset owned-debug && ctest --preset owned-debug -R '^(mvs_lb2_state_contract|mvs_lb2_isolation_contract|sdk_state_identity|sdk_state_hostile|libretro_mvs_state_rejection|libretro_mvs_retention)$' --output-on-failure --no-tests=error` | Registered; saved 09-02 evidence | Existing admission retained; focused current-source controls pass; full public CTest passes 140/140 |

All commands fail on nonzero exit or missing/zero-case required suite. Each actual local command requires a complete current-identity private receipt and all required semantic/output channels; blocked/skipped/unknown is not pass. Use the full runnable command forms and adjacent `<fails_when>` clauses in the plans. `$PHASE09_INPUT_MANIFEST` and `$PHASE09_OUTPUT_DIR` are execution-only explicit private inputs, never printed or committed. `--validate-receipt` reopens raw evidence without launching any game.

The D9-01 planning target is fixed: P1 Kaede vs P2 Moriya, active-match RIGHT 8 / neutral 1 / A 1 / neutral 30 guest frames, and a 3,600-guest-frame ceiling. Use the game's ordinary stage/default and bind the actual stage privately. Task 09-01-01 records selector mechanics during the first authorized route; reachability, video/action and PCM effects remain unverified. Failure to satisfy the selected pair/schedule/ceiling halts for a decision checkpoint before changing the target. Planning choices are not runtime evidence.

## Unresolved assumptions and source/prohibition coverage

`09-SOURCE-AUDIT.md` maps every GOAL, REQ, RESEARCH and D9 decision, records all eight research assumptions and the two-stage prohibition recall→precision audit. The ten incoming spec-less edges remain explicitly UNRESOLVED: LOAD-02 empty/encoding; PLAY-02 adjacency/empty/encoding/ordering; FRONT-04 idempotency/concurrency; STATE-05 idempotency/concurrency. No edge resolution or prohibition enforcement is claimed from planning. Preserve that equality during execution; every unresolved item needs a tested disposition or a visible remaining consequence.

Research's six planning dispositions now have exact owners and later evidence requirements in `09-RESEARCH.md`; private bytes/rights, reachability, measured resource behavior/RSS, hardware correctness, candidate PCM threshold sufficiency and old-snapshot continuation remain execution-gated. The chosen 134 MiB expanded-input/1,920-comparison limits require boundary/allocation proof in 09-01-02. A7's candidate 120 music frames / 30-frame blocks / 30-frame action window require matched action-omission calibration in 09-01-03. Prior MSX old-writer bytes and future continuation are owned by 09-02-02. No empirical success is asserted.

P09-01 through P09-08 all remain status unresolved and verification null in Plan 09-04's flat scalar must_haves.prohibitions. Generated clean and one-at-a-time known-bad controls were exercised by the 179-test LB2 frontend unit module and the focused route/fresh-process CTests. The final public full-suite gate and independent review are clear for offline Wave 4. No prohibition is resolved by offline evidence, no actual receipt is accepted, and no test-tier descriptor is predeclared.

---

## Wave 0 Requirements

- [x] 09-01-01: Generate rights-safe normalized LB2 fixtures; register `mvs_lb2_profile_contract` and `libretro_lb2_route_contract` before the tracer verification.
- [x] 09-01-02: Register `mvs_lb2_import_contract`; add verified renames, extra revisions, unique merged images, conflicting roles, competing images, empty/encoding, limits and allocation cases.
- [x] 09-01-01/03: Add bank edge/fallback, protection/sample bounds, deterministic match/input/video/PCM semantic and omission controls.
- [x] 09-02-01: Register `mvs_lb2_state_contract` and `mvs_lb2_isolation_contract` with actual nonzero cases; extend independent native process/old-snapshot witnesses in 09-02-02/03.
- [x] 09-03-01: Register `libretro_lb2_fresh_process_contract`; add private-local actual restart/state comparison with no public media/output.
- [x] 09-03-02: Add distinct historical/hybrid SRAM, autosave-zero, repeated/stale/competing invocation controls.
- [x] 09-04-02: Add non-vacuous per-prohibition clean/known-bad receipt/privacy controls and retain MSX/GNFX/GNMV/state/save/ABI identities.

---

## Deferred actual frontend and mode validation

Offline Wave 4 uses generated clean/known-bad data and no-launch spies only; it must not read live private receipts or launch a frontend. Plan 09-05-01 first verifies input-only BSV and replay-command support on the exact pinned RetroArch/core path, compares each sampled P1/P2 mask with the schedule, and proves real guest/video/audio callback progression without forcing foreground focus. A source-code feature or generated receipt alone cannot pass this check. If progression stalls, preserve that result and test whether process-local frame control can preserve the claim; ask before requiring any bounded manual activation. D9-06's no-retry and phase-boundary rules remain, but the old keyboard-posting and display-access preflight is removed from routine input injection. Task 09-05-02 refreshes current Task-01 route/audio; Task 09-05-03 performs actual continuation/both policies and separate raw validation for route, audio, continuation and policies. A default `--validate-receipt` call validates only route and cannot close all requirements. Full commands/failure predicates are in 09-05-PLAN.md. Phase 08 GUIHOLD and Phase 10 dependencies stay unchanged.

## Manual-Only Verifications

No manual activation is required by default. The actual-RetroArch route should use the automated local harness where available; the exact commercial media and any private-derived receipt remain local and are not public test fixtures. If pinned-build input works but callback progression still requires focus after process-local options are exhausted, the exact manual action and why it is needed must be presented for approval before it becomes a plan prerequisite.

---

## Validation Sign-Off

- [x] All plan tasks have an `<automated>` verify command or an explicit Wave 0 dependency.
- [x] Sampling continuity: no three consecutive tasks without automated verification.
- [x] Wave 0 covers every missing LB2 test reference.
- [x] No watch-mode flags.
- [x] Feedback latency measured; the focused 12-test slice took 95.83 seconds and exceeded the 30-second target.
- [x] Set `nyquist_compliant: true` after the actual Wave 5 evidence closed the deferred items.

**Approval:** Offline Wave 4 implementation review, the full public-suite gate and the actual Wave 5 route/audio/continuation/policies campaign at `c477e2b3` on 2026-12-12 are clear. All four phase requirements have automated verification. The earlier `af8ad9be` campaign remains preserved as historical evidence.

## Validation Audit 2026-12-12

| Metric | Count |
|---|---|
| Gaps found | 0 |
| Resolved | 0 |
| Escalated | 0 |
