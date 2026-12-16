# Phase 14: CPU and board coverage for the new titles - Context

**Gathered:** 2026-12-15
**Status:** Ready for planning

<domain>
## Phase Boundary

Implement, bound and regression-test the owned CPU and MVS board behavior that
the newly admitted titles (Last Resort, Neo Bomberman and The Last Blade)
require, driven by observed first-fault sites and including the recorded
`MOVEA.W`/`SUBA.L` coverage. The phase proves the owned core can execute the
new titles' bounded boot/attract/start windows and any observed in-game
instruction/board traffic without an unsupported fault.

The phase does not own new playable-route acceptance claims (PLAY-03 and
PLAY-04 are complete for Last Resort and Neo Bomberman), a The Last Blade
playable route, broad roster compatibility, MSX/LB2 regression controls or the
official v0.4 release (Phase 15), or a speculative completion of full MC68000
instruction families.

</domain>

<decisions>
## Implementation Decisions

### Coverage driver
- **D-01:** Drive all three newly admitted titles (Last Resort, Neo Bomberman,
  The Last Blade) through bounded deterministic native schedules using the
  existing `mvs_qualify` `--active-frames`/`--frame-inputs` path, reusing the
  prepared Last Resort and Neo Bomberman schedules where they already reach the
  in-game window and adding a bounded The Last Blade boot/attract/start
  schedule. — **Reversibility:** reversible — schedules and private receipts
  are local, ignored files.

### CPU/board scope
- **D-02:** Implement only CPU/board behavior that an observed first-fault site
  requires, with positive, neighbor and boundary regressions and a manual or
  pinned-MAME oracle reference; do not speculatively complete instruction
  families. — **Reversibility:** costly — the admitted subset and its inventory
  are carried forward into later phases and releases, so a wrong shape is
  re-proved later.
- **D-03:** Keep the recorded `MOVEA.W`/`SUBA.L` forms and their existing tests
  as regression controls; add coverage only for newly observed forms or
  addressing modes, and never remove or relax an admitted row to make a route
  pass. — **Reversibility:** costly — the subset rows, ORACLE entries and
  inventory identities are consumed by the owned-CPU qualification.

### Depth and claims
- **D-04:** The Last Blade depth is bounded boot/attract/start plus a fixed
  active-frame window for coverage only. Reaching gameplay is recorded as
  observed evidence, not a new playable-route acceptance claim. — **Reversibility:**
  reversible — the claim stays bounded to CPU/board coverage.
- **D-05:** No foreground RetroArch launch is required for this phase; native
  `mvs_qualify` and frontend-free `replay_route` evidence are sufficient. If a
  later plan needs a frontend claim, it must add an explicit user-confirmed
  host-readiness gate. — **Reversibility:** reversible — evidence can be
  regenerated.

### Evidence and acceptance
- **D-06:** Private coverage receipts and the extended first-fault ledger live
  under ignored `build/phase14/` and stay path-free; failed or incomplete runs
  are preserved, and no private media, captures or personal paths enter Git.
- **D-07:** Acceptance requires every observed first-fault site to be resolved
  or explicitly deferred with evidence, the owned CPU/board CTests and the
  deterministic replays to pass, and the rights/inventory cascade to be
  refreshed after any tracked source change.

### Decided autonomously
- [Scope] Q: "Which titles does CPU-01 cover?" → Selected: "All three newly admitted titles (Last Resort, Neo Bomberman, The Last Blade)" — CPU-01 names the newly admitted titles, and all three manifests were accepted in Phase 11.
- [Implementation] Q: "Fault-driven or spec-complete?" → Selected: "Fault-driven only, with regressions for each observed site" — the phase is bounded and evidence-driven; speculative family completion is out of scope.
- [Depth] Q: "Does The Last Blade need a playable route?" → Selected: "No — bounded coverage only" — PLAY-03/PLAY-04 are the only playable-route requirements and are already complete.
- [Regression] Q: "New harness or existing suite?" → Selected: "Extend the existing owned_cpu CTest suite, ORACLE, subset and inventory" — avoids a second coverage framework.
- [Frontend] Q: "Any foreground run?" → Selected: "None for this phase" — native and replay evidence preserve the coverage claim without host-session risk.

### Claude's Discretion
- The exact active-frame horizon and input windows for The Last Blade, and
  whether to reuse the Last Resort/Neo Bomberman schedules verbatim or shorten
  them for coverage, are frozen at plan time from observed first-fault evidence.
  There is no runtime calibration run; if a schedule does not reach the intended
  window, it is adjusted offline with tests and a regenerated replay.

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Phase scope and requirements
- `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/ROADMAP.md` — Phase 14 scope and success criteria.
- `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/REQUIREMENTS.md` — CPU-01.
- `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/13-neo-bomberman-playable-route/13-CONTEXT.md` — prior CPU/board decisions and the first-fault recording rule.

### Owned CPU subset and oracle
- `experiments/owned_cpu/SUBSET.md` — admitted instruction forms, including the recorded `MOVEA.W`/`SUBA.L` rows.
- `tests/owned_cpu/ORACLE.md` — timing/flag oracle rows and regression names.
- `experiments/owned_cpu/source-manifest.json` — compiled-source identity hashes.
- `experiments/owned_cpu/state-inventory.json` — core identity and state inventory.
- `experiments/owned_cpu/CMakeLists.txt` — 51 named owned-CPU CTests.

### First-fault evidence
- `build/phase13/first-fault-ledger.json` — recorded sites and final-route status (private, ignored).
- `build/phase13/native-route-full-schedule.json` — bounded native route shape and sampled inputs (private, ignored).

### Tooling and board
- `tools/mvs/mvs_qualify.c` — native guest execution, active frames, frame inputs and first-fault reporting.
- `tools/mvs/replay_route.py` — deterministic schedule replay and checkpoint verification.
- `tools/mvs/qualify_local_lastresort.py` — prepared Last Resort schedule and receipt pattern.
- `tools/mvs/qualify_local_neobomberman.py` — prepared Neo Bomberman schedule and receipt pattern.
- `src/mvs/mvs_bus.c` — MVS board bus behavior.
- `src/mvs/mvs_protocol.c` — MVS board protocol/register behavior.

### Rights and process
- `docs/rights-inventory.md` — affirmative rights rows and rebind pattern.
- `tests/fixture/rights-manifest.json` — committed source identities.
- `.planning/METHODOLOGY.md` — evidence, verification and handoff rules.

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- `tools/mvs/mvs_qualify` — native bounded execution with `--active-frames`, `--frame-inputs`, `--capture-frames`, `--sound-windows` and first-fault output; no frontend needed.
- `tools/mvs/replay_route.py` — deterministic replay against one core build with schedule/core/content digests.
- `experiments/owned_cpu/cpu.c` — owned MC68000 implementation; unsupported forms return a fault with decoded context.
- `tests/owned_cpu/test_semantics.c` — semantic test source for admitted forms.
- `tools/owned_cpu/inventory.py` — owned-field and compiled-source inventory check.
- `build/phase11/{lresort,neobombe,lastblad}.gnmv` — private generic v3 bundles admitted by Phase 11.
- `build/phase13/neobombe-schedule.json` and the Last Resort schedule pattern — prepared deterministic input schedules.

### Established Patterns
- Evidence-driven CPU work: observe a first fault, decode the form, implement the bounded form, add positive/neighbor/boundary tests, refresh ORACLE/SUBSET/inventory.
- Private media and receipts stay ignored and path-free; failed attempts are preserved.
- Rights/fingerprint cascades are refreshed in follow-up commits after any tracked source or doc change.
- Deterministic process-local/native input is preferred over OS Accessibility or foreground input.

### Integration Points
- Owned CPU dispatch and fault reporting in `experiments/owned_cpu/cpu.c`.
- MVS board bus/protocol behavior in `src/mvs/mvs_bus.c` and `src/mvs/mvs_protocol.c`.
- Native qualification in `tools/mvs/mvs_qualify.c` and the `mvs_qualify` CTest target.
- CTest registration in `experiments/owned_cpu/CMakeLists.txt` and the root `CMakeLists.txt`.
- Private qualification wrappers under `local/qualification/` and receipts under `build/phase14/`.

</code_context>

<specifics>
## Specific Ideas

- Use the three Phase 11 generic bundles; do not re-admit media or change profile limits.
- Reuse the prepared Last Resort and Neo Bomberman schedules for their already-qualified windows; add a short The Last Blade schedule with coin/start and bounded movement input.
- Record every observed first-fault site with component/stage/reason/PC/opcode/active-frame context, whether fixed here or deferred.
- Keep the recorded `MOVEA.W`/`SUBA.L` tests in the regression set and cite their existing rows.

</specifics>

<deferred>
## Deferred Ideas

- A The Last Blade playable route with video/audio acceptance — not a v0.4 requirement; a later phase if desired.
- Speculative completion of full MC68000 instruction families — out of scope; fault-driven only.
- Foreground RetroArch gameplay qualification for The Last Blade — Phase 15 or later, and only with a user-confirmed host gate.
- Broad roster/game-library compatibility — out of scope for v0.4.

</deferred>

---

*Phase: 14-CPU and board coverage for the new titles*
*Context gathered: 2026-12-15*
