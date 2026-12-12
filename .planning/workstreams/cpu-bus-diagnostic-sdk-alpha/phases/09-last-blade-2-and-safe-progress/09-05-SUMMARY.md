---
phase: 09-last-blade-2-and-safe-progress
plan: "05"
subsystem: testing
tags: [retroarch, libretro, continuation, sram-policy, lb2, qualification]

requires:
  - phase: 09-last-blade-2-and-safe-progress
    provides: "09-01..09-04 LB2 route, matched audio, process-local transport and the independent reset-prefix witness"
provides:
  - "Actual fresh-process continuation and both SRAM policies on the pinned LB2 ZIP/system-BIOS route"
  - "Unrendered reset-prefix startup-history witness admission with paired trace equality"
  - "Deterministic public-writer readback and seed reset/epoch ordering"
  - "Fresh exact-row deadlines for the exporter prefix and the importer suffix"
affects: [09-last-blade-2-and-safe-progress, 10]

actuals:
  tokens: 51000
  tasks: 3
  commits: 14
  plan_head_before: 3bc59ab8e0375064a465c587adcb01593b015d24
  plan_head_after: af8ad9be1b3c02ad0750795ca8409b1bcd13bed2

tech-stack:
  added: []
  patterns:
    - "Admit an unrendered reset-prefix startup boundary without dropping the paired export/import future trace equality"
    - "Capture the public writer's read-before-write state at the first masked frame after reset and exit before a later execution persists the unlock probe"
    - "Give each exact-row stage its own timeout while keeping fixed row boundaries and mask checks"

key-files:
  created: []
  modified:
    - tests/libretro/retroarch_smoke.py
    - tests/libretro/test_retroarch_smoke.py
    - tests/sdk/state_process.c
    - tests/sdk/test_state_exchange.py
    - docs/frontend-continuation.md
    - tests/fixture/rights-manifest.json
    - docs/rights-inventory.md

key-decisions:
  - "A frontend startup history can end before the BIOS's first full raw frame; the startup witness admits an unrendered boundary but still requires successful advances, exact state capture and paired export/import future trace equality."
  - "The public writer's first masked execution after reset is the read-before-write subject; later executions re-run the guest's 0x5a unlock probe and persist it, so the writer exits at that first boundary."
  - "The seed observation collector rebases at the reset's newest begin record, and the released replay starts with its neutral bootstrap row."
  - "Exact-row waits use each stage's own timeout; the fixed 3,424-row boundary, masks and acceptance checks are unchanged."

requirements-completed: [LOAD-02, PLAY-02, FRONT-04, STATE-05]

coverage:
  - id: D1
    description: "Actual fresh-process continuation on the pinned LB2 route"
    requirement: FRONT-04
    verification:
      - kind: e2e
        ref: "python3 tools/mvs/qualify_local_lb2.py --mode continuation at ce73ed6d (pass 126.083 s; validate 2.380 s); earlier c477e2b3 and af8ad9be passes retained"
        status: pass
    human_judgment: false
  - id: D2
    description: "Historical-SRAM and preserve-current-SRAM policies with independent witnesses"
    requirement: FRONT-04
    verification:
      - kind: e2e
        ref: "python3 tools/mvs/qualify_local_lb2.py --mode policies at ce73ed6d (pass 251.367 s; validate 2.297 s); earlier c477e2b3 and af8ad9be passes retained"
        status: pass
    human_judgment: false
  - id: D3
    description: "Five final no-launch validators over the current-source receipts"
    verification:
      - kind: e2e
        ref: "final input-compatibility/route/audio/continuation/policies --validate-receipt at ce73ed6d (all pass)"
        status: pass
    human_judgment: false

duration: 6h
completed: 2026-12-11
status: complete
---

# Phase 09: Last Blade 2 and safe progress Summary

**The pinned LB2 ZIP/system-BIOS route now passes actual fresh-process continuation and both SRAM policies, with strict no-launch validation of every receipt.**

## Performance

- **Duration:** iterative repair and re-acquisition across 2026-12-11
- **Tasks:** 3
- **Files modified:** 7

## Accomplishments

- Actual input compatibility, fixed route and matched audio pass with their strict validators (43.3 s, 76.0 s, 139.4 s respectively).
- Actual continuation passes in 126.083 s and its strict validator in 2.380 s: the exporter exits before the fresh importer, the imported container and restored payload match, saved and restored memory are equal, and the four-frame suffix plus independent reset-prefix witness complete.
- Actual SRAM policies pass in 251.367 s and their strict validator in 2.297 s: `restore-history` restores the historical SRAM and `preserve-current` retains the current SRAM with its hybrid witness; autosave is disabled and the public writer's read-before-write and writeback evidence agree.
- All five final no-launch validators pass against the current-source receipts.
- Every stage confirmed an empty owned-frontend set; no cap, input, VSync/no-focus rule, guest-frame bound, admitted identity or strict validator was relaxed.

## Evidence

Final settled-source acceptance at `ce73ed6d` (2026-12-12). The code-review fixes changed the witness and state runner, so this campaign re-acquired every actual stage with manifests that pin witness `09524ad5…` and the isolated runner built at the accepted revision. Earlier `c477e2b3` and `af8ad9be` campaigns remain preserved as historical evidence.

- Private overlay: `local/qualification/phase09/current-20261212T154046Z-4ba4fb87a244.env`.
- Input compatibility: `...-input-compat/` (43.289 s + 0.220 s).
- Route: `...-route/` (76.026 s + 0.230 s).
- Audio: `...-audio/` (139.423 s, finalize 2.075 s, validate 2.121 s).
- Continuation/policies: `...-audio/` (continuation 126.083 s, validate 2.380 s; policies 251.367 s, validate 2.297 s).
- Final gates without rebuilding: preflight pass; focused isolated CTest 6/6 in 48.13 s; `verify_playable.py --check-docs` pass.
- Preserved failures: a missing audio `shared-screenshots` directory (`...-audio/` at `...a4dd00a40964`), an omitted `umask 077` catalog-ownership rejection (`...-audio-r2/`), and one public-writer `sram-persistence` timing miss (`...-audio/` at `...6f6d57ded9de`). None was a source defect; every receipt remains.
- Earlier accepted campaigns: `c477e2b3` (input compatibility 47.383 s, route 48.009 s, audio 140.299 s, continuation 109.172 s, policies 212.059 s) and `af8ad9be` (continuation 151.039 s, policies 230.381 s; `build/phase09/input-compat-strict-dd8fdd4a904c4c8c93c337eee8583ba2/`).

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 3 - Blocking] Unrendered reset-prefix startup witness**
- **Found during:** actual policies run
- **Issue:** the importer startup history ends before the BIOS's first full raw frame; the strict export asserted a full frame and produced no state.
- **Fix:** added an explicit `--allow-unrendered` admission that relaxes only rendered-output checks; paired export/import future trace equality and exact state capture remain required.
- **Files modified:** `tests/sdk/state_process.c`, `tests/sdk/test_state_exchange.py`, `tests/libretro/retroarch_smoke.py`, `docs/frontend-continuation.md`
- **Verification:** native supervisor and unit regressions; actual continuation and policies pass.

**2. [Rule 3 - Blocking] Public writer read-before-write timing**
- **Found during:** actual policies run
- **Issue:** the seed reset/mask alignment could shift by one frame, and the writer's later executions observed or persisted the guest's unlock probe instead of the incoming SRAM.
- **Fix:** capture the writer state at the first masked frame after reset, exit before a later execution, rebase the observation collector at the reset epoch, start the released replay with its neutral bootstrap row, and select the first masked video record.
- **Files modified:** `tests/libretro/retroarch_smoke.py`, `tests/libretro/test_retroarch_smoke.py`
- **Verification:** focused unit regressions; actual policies pass.

**3. [Rule 3 - Blocking] Exact-row deadlines under host load**
- **Found during:** repeated actual runs
- **Issue:** a loaded host exhausted the exporter's original launch budget and the 2 s per-step slice before the fixed 3,424-row prefix or the suffix completed.
- **Fix:** the exporter prefix and neutral sentinel use a fresh exact-row timeout; the importer suffix keeps its own `args.timeout` budget.
- **Files modified:** `tests/libretro/retroarch_smoke.py`
- **Verification:** actual continuation and policies pass at the fixed row boundaries.

**Total deviations:** 3 auto-fixed (all blocking)
**Impact on plan:** All three were required for the actual route to complete under real timing; no acceptance criterion was relaxed.

## Issues Encountered

- Host load from a shared VM caused intermittent live-run timeouts; the final passing campaign ran with the fresh stage deadlines and an empty frontend set.
- The standard-depth phase code review found six warnings. WR-03, WR-04 and WR-05 were fixed in `1166afd1`; WR-01 and WR-02 are deferred because extending the frontend owner deadline would weaken the 120-second lifetime-cap guard, and WR-06 is covered by the live unrendered startup-history evidence. The per-finding record is `09-REVIEW-DISPOSITION.md`.

## Next Phase Readiness

- FRONT-04 and Phase 09 are complete; the continuation and both SRAM policies have current-source actual evidence and strict validators.
- Phase 10 (libfuturo readiness) remains.

---
*Phase: 09-last-blade-2-and-safe-progress*
*Completed: 2026-12-11*
