## Initial review (2026-10-30) — ISSUES FOUND

**Phase:** 08 — ZIP and BIOS first play  
**Plans checked:** 8  
**Issues:** 2 blocker(s), 0 warning(s), 1 info

### Coverage and plan review

| Requirement | Plans | Coverage |
|---|---|---|
| LOAD-01 | 01, 02, 03, 06, 08 | Shared parser, whole-archive adapter, and actual-route evidence |
| LOAD-03 | 02, 03, 04, 06 | Deterministic BIOS roles/lookup, errors, and actual-route evidence |
| LOAD-04 | 01–04, 06, 08 | Structural rejection, recovery, native retention, and progress sentinels |
| PLAY-01 | 06, 08 | Exact finite MSX scene through pinned RetroArch; blocked if matching inputs are absent |
| DEL-07 | 05, 07, 08 | Matching identity/docs and staged player archive; published release remains pending shipping |
| DOC-04 | 05, 07, 08 | Player README/guide, package contents, and docs checks |

All eight plan-structure checks returned valid, with 17 tasks total; every plan starts with a tracer. Plans use valid, acyclic waves: 01→02→03→04; 05 and 06 are Wave 5; 07 depends on 05; 08 depends on 07. Task files/actions/verification/done fields are present. All D8-01…20 decisions are represented in task actions/must-haves. The spec-less edge projection preserves eleven explicit dispositions and the unresolved LOAD-01 unclassified assumption; the five retained prohibitions remain `unresolved` and descriptor-less, with no invented enforcement descriptors. Security is ASVS L1, high/critical findings block, and T-08-01…22 are unique with task-linked controls.

Plan 06 selects the actual RetroArch 1.22.2 macOS arm64 route, exact right/left/fire/combined/scroll controls and causal controls, bounded scene/audio windows, isolated save/state/input sentinels, current identities, and no search/substitution. Its missing-SM1 branch keeps private acceptance blocked. Plans 07 and 08 are not dependency-blocked by Plan 06: 07 depends only on 05, and 08 only on 07. Plan 08 reads the complete current phase diff and Plans 01–07 source artifacts, so it can include Plan 06 harness changes after that task's source work even if its private run is blocked. It also explicitly prevents phase completion with private acceptance blocked. Phase 09 layout/match work and Phase 10 delivered-byte/Playstead proof stay outside this phase.

The supplied path probe had no warnings; its `not_applicable` results do not prove command paths execute. The supplied failing-direction probe had 17 `ok` rows and no read errors. The `&amp;&amp;` command separators are valid XML entities; the installed verifier decodes them for executor commands. No build, test, frontend or emulator command was run. Estimates are 27k–36k tokens per plan against a 100k budget; all are under budget, with low confidence because the calibration has zero completed-phase samples. Project `AGENTS.md` is present and no project-local skill directories were found.

### Blockers — must be resolved before execution

**1. [research_resolution] RESEARCH.md has no unresolved open questions before planning proceeds**  
**Plan:** Phase-level (`08-RESEARCH.md`)  
**Evidence:** `## Open Questions` at lines 534–539 has four questions with no `(RESOLVED)` heading or per-question resolution markers. These include SM1/input availability, selected payload identity, actual frontend callback behavior, and measured memory high-water. Later plans describe checks or a blocked outcome, but the research artifact does not record their disposition as resolved.  
**Example fix (non-binding):** Resolve each question in the research artifact with its evidence-based disposition. A disposition may preserve an external input or measurement as unknown/blocked for execution; it must not claim an unobserved pass.

**2. [requirement_coverage] DEL-07 must not be recorded complete before the qualifying release is published**  
**Plan:** 08-08, Task 3 (also requirements fields in 08-05 and 08-07)  
**Evidence:** DEL-07 requires that a player can obtain a source-bound release (`REQUIREMENTS.md:51`). Plans 07/08 expressly stop at staging and leave publication pending a separately invoked shipping step (`08-07-PLAN.md` objective and done criteria; `08-08-PLAN.md:78–81`). The installed execute-plan workflow nevertheless marks every requirement ID from plan frontmatter complete once all plans declaring it have summaries (`update_requirements`, including the shared-ID gate). Since 08-05, 08-07, and 08-08 all declare DEL-07, the final public-plan summary can mark it `Complete` before any shipping receipt or published download exists. This can make requirement/status reporting claim the obtain-a-release outcome was achieved from staging alone.  
**Example fix (non-binding):** Provide an executable completion gate that keeps DEL-07 pending until the separate shipping step supplies publication and anonymous-download evidence; plan summaries for staging must not satisfy that requirement by themselves.

### Advisories (info)

**1. [dependency_correctness] Wave 5 plans share the mutable `owned-debug` build tree without a declared ordering edge**  
**Plans:** 08-05 and 08-06  
**Evidence:** Both are Wave 5 with no dependency edge. Plan 05 configures/builds `owned-debug`; Plan 06 runs CTest against that preset and its frontend route consumes the built core. The plans and VALIDATION.md say to serialize shared build/frontend use, but neither plan has a `coupling_justified` entry naming the other plan, so parallel dispatch can race or consume stale output.  
**Example fix (non-binding):** Declare the 05/06 coupling or put their shared build/frontend work in ordered waves.

### Structured Issues

```yaml
issues:
  - issue:
      plan: null
      dimension: research_resolution
      severity: blocker
      required_property: "Every RESEARCH.md open question has an explicit evidence-based resolution or disposition before planning proceeds"
      description: "08-RESEARCH.md:534-539 retains four questions under an unqualified Open Questions heading, with no inline RESOLVED markers. The future tasks do not update the research artifact's resolution status."
      file: "08-RESEARCH.md"
      fix_hint: "Record a resolution/disposition for each question while preserving unavailable private inputs and unmeasured outcomes as unknown or blocked."
  - issue:
      plan: "08-08"
      task: 3
      dimension: requirement_coverage
      severity: blocker
      required_property: "DEL-07 remains pending until a qualifying source-bound release is published and anonymously verified"
      description: "Plans 08-05, 08-07, and 08-08 declare DEL-07, but their accepted work stops at staging and explicitly leaves publication pending. The installed execute-plan update_requirements step marks shared IDs complete after all declaring plans have summaries, without checking publication evidence."
      fix_hint: "Gate DEL-07 completion on the separately invoked shipping receipt and published-download evidence; a staged artifact summary alone must leave it pending."
  - issue:
      dimension: dependency_correctness
      severity: info
      required_property: "Ordering for shared mutable resources used by same-wave plans is declared"
      description: "08-05 and 08-06 are both Wave 5 without a dependency or pair-specific coupling_justified entry. 08-05 writes the owned-debug build tree while 08-06 tests/loads its output; prose asks for serialization but does not declare the cross-plan edge."
      plans: ["08-05", "08-06"]
      fix_hint: "Declare the pair's coupling or schedule the shared build/frontend work in separate waves."
```

### Recommendation

2 blockers require revision. The Wave 5 coupling is advisory only.

## Final recheck (2026-10-30)

## VERIFICATION PASSED

**Phase:** 08 — ZIP and BIOS first play  
**Plans checked:** 8  
**Status:** The revised plans cover the phase goal; no actionable blocker or warning remains.

### Coverage and plan summary

| Requirement | Plans | Status |
|---|---|---|
| LOAD-01 | 01, 02, 03, 06, 08 | Covered by shared host parser, ordinary ZIP adapter route, and actual-route plan. |
| LOAD-03 | 02, 03, 04, 06, 08 | Covered by role validation, deterministic BIOS lookup, recoverable errors, and actual-route plan. |
| LOAD-04 | 01–04, 06, 08 | Covered by malformed-input controls, native replacement retention, retry, and isolated progress sentinels. |
| PLAY-01 | 06, 08 | Exact accepted scene through actual ZIP/BIOS route; remains blocked if matching private inputs are absent. |
| DEL-07 | 01, 05, 07, 08 | Preparation is covered; qualifying published release and anonymous download remain a separate shipping outcome. |
| DOC-04 | 05, 07, 08 | Player README/guide, package contents, and documentation checks are planned. |

All eight plans pass the installed `verify.plan-structure` check with no
errors or warnings. They contain 18 tasks, each with files, action, verify, and
done; every plan begins with a tracer task. Waves and dependencies are
consistent: 01→02→03→04→05, 06 and 07 are independent Wave 6 consumers of 05,
and 08 follows 07. Plan 06 declares its shared completion-lock relationship
with 07; their only shared metadata update is serialized and their summaries
are separate. The plans keep Phase 09's both-layout/Last Blade 2 acceptance
and Phase 10's delivered-byte proof and Playstead handoff separate.

### Revised findings resolved

- `08-RESEARCH.md` now marks all four planning dispositions resolved and names
  owners and stop conditions. The matching private SM1/input availability,
  payload integrity, actual pinned callback behavior, and measured memory
  high-water remain expressly unknown or unmeasured; no observation is
  promoted to a pass.
- The completion helper is produced by Plan 01 task 03 before summary
  bookkeeping. Every plan's `completion_contract` overrides generic
  requirement completion, records plan coverage with empty completed arrays,
  and requires reconcile/check after generic writers and before metadata
  commit. The contracts keep all six requirement rows Pending through
  execution, allow phase verification to mark only IDs with passed evidence,
  and reserve DEL-07 promotion for separately invoked shipping with the
  existing live receipt verifier, exact intended-source/player asset checks,
  and anonymous published-download evidence. Staging is not publication;
  there is no phase-complete prerequisite that blocks shipping and no
  automatic shipping action.
- Plan 06's exact-input branch is explicit: it checks only supplied or already
  accepted matching inputs, and missing SM1 leaves the private ZIP claim
  blocked while public package/docs/rights work in Plans 07 and 08 continues.
  Plan 08 includes earlier source changes without depending on Plan 06's
  private run. No substitution, acquisition, broad search, or use of synthetic
  fixtures/old GNMV receipts as commercial play evidence is planned.
- The acceptance map retains all 12 proposed edges from the supplied probe:
  the 11 classified items have explicit planned predicates, while the
  unclassified LOAD-01 item remains a named unresolved assumption. The five
  selected prohibitions remain `unresolved` and descriptor-less/flagged for
  review; no synthetic enforcement descriptor or pass is claimed.
- Tracer-first plans and their CMake, Python, CTest, and pinned-frontend
  commands have task-specific failing directions. The raw path probe contains
  18 commands, all `not_applicable` with no warnings or read errors; that
  unsupported resolver form is not execution proof. The failing-direction
  probe has 18 `ok` entries and no warnings/blockers/read errors. `&amp;&amp;`
  is XML escaping for shell `&&`; the installed executor decodes task XML
  before invoking commands, so it does not prevent execution.
- The plans preserve the host/native split, pure-buffer parser API, zlib
  ownership and mutable-state/reentrancy audit, bounded allocation/expansion
  stages, native ABI and identity, and save/state/SRAM/receipt retention. The
  private scene plan names RetroArch 1.22.2, finite right/left/fire/combined/
  scroll actions and causal controls, composition and music/fire/release
  windows, current input/code/frontend identities, isolated progress/input
  sentinels, notification plus valid retry, and bounded invocation/output.
  Checks use synthetic fixtures for public contracts and actual private inputs
  only for commercial scene acceptance.
- Requirements and decisions map to task actions/truths, source scope is
  assigned to the existing owners, threat IDs are unique and task-linked,
  and every plan retains ASVS L1 with high/critical findings blocking. The
  plans use existing checked gates and isolated fixtures for false-positive
  resistance. No new behavior is assigned to native filesystem code, and
  Plan 08 closes source/rights/CI evidence without publishing or entering a
  later phase.
- Estimates are 27k–36k tokens against the installed 100k budget. Confidence
  is low because the calibration has zero completed-phase samples; these are
  estimates rather than calibrated measurements.

No build, test, emulator, frontend, or release command was run in this
recheck. The initial review above remains intact as the dated record of the
two blockers and one advisory that led to this revision; it is not the current
verdict.
