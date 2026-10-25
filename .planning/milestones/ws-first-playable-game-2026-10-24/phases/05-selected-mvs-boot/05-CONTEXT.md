# Phase 05: Selected MVS Boot - Context

**Gathered:** 2026-10-16
**Status:** Ready for planning; phase incomplete

<domain>
## Phase Boundary

A user can load the selected unmodified private Metal Slug X and BIOS media
through the supported import/RetroArch path and see guest execution reach the
attract/start path in the documented MVS configuration. Requirements MEDIA-02,
MEDIA-03, MEDIA-04 and GAME-02 retain their existing acceptance criteria.
MEDIA-02 is complete; the other three remain pending.

This discussion changes the development approach, not the required result.
Phase04 acceptance covers its public fixture and bounded chip workloads.
Active-scene movement, firing and scrolling remain Phase06; representative
audible game sound and scenario qualification remain Phase07. Phase05 includes
sound-CPU behavior needed for boot. Neither a synthetic fixture nor a successful
tool exit establishes selected-game boot.
</domain>

<decisions>
## Implementation Decisions

The user selected all three discussion areas and delegated the coherent
recommendations and their adoption after specialist research and adversarial
comparison. These decisions use the normal development policy in DEVELOPMENT.md.

### CPU and board capability growth

- **D5-01:** Keep the owned C17 68000 and grow capabilities from diagnosed boot
  needs. Reconcile existing SUBSET.md, code and focused tests while preparing
  the next implementation; do not create a separate coverage dashboard or make
  complete ISA conformance a prerequisite. The last game result is a main-bus
  fault with unknown exact access. Capture it before prescribing a CPU fix;
  a bus fault can reflect board behavior or an earlier execution defect.
- **D5-02:** When CPU evidence warrants expansion, implement a small coherent
  portion of an instruction/addressing family rather than accumulating exact
  opcode exceptions by default. Select legal sizes, modes and register variants
  explicitly; exercise results, flags, side effects, exception boundaries and
  applicable timing. Keep unimplemented neighbors explicit and fail closed.
  This does not require completing every mode of a large family at once. An
  isolated encoding repair remains appropriate when the evidence supports it.
  Board fixes likewise implement the cited register/window/device behavior,
  rather than a permissive fallback that only advances the guest.

### Behavioral slices and useful diagnostics

- **D5-03:** Use a few small, behavior-focused vertical slices with honest
  executable outcomes. The first useful outcome is reliable diagnosis of the
  first main-or-sound failure through the maintained runner. Subsequent work
  implements the implicated CPU/board behavior and demonstrates continued guest
  progress; the phase closes on the supported load/error path and actual
  attract/start result. This is an ordering recommendation, not a fixed plan
  count or a frozen list of repairs whose causes are not yet known.
- **D5-04:** Extend the existing runner and fault seams. Main-bus address,
  operation and width fields already exist; schema presence alone does not
  prove first-event capture survives both CPU paths and every reporting layer.
  Integrate a bounded, per-instance first-event record covering main and sound
  failures, component/stage/device cause, underlying error/status where available,
  a stable source-site identifier without host paths, emulated boundary, and
  applicable operation/address/width and instruction context. Verify capture and formatting
  end to end with original synthetic main, sound, ordering and missing-detail
  cases. Keep the first event stable and mark unavailable detail unknown. Add
  a short bounded history only when necessary to distinguish causal hypotheses.
  Reuse the reviewed prospective capture as a candidate, not a substitute for
  integration tests or a new per-run wrapper/publication system.
- **D5-05:** Related runtime, diagnostic, harness, build and test corrections
  stay inside the authorized execution/debug step with regressions, affected
  reruns and independent review. A new observed fault is evidence to investigate,
  not automatically a new plan. Change the causal hypothesis when evidence
  contradicts it; follow installed repeated-failure guidance. Escalate actual
  architecture, scope, security or resource decisions. Bound session effort and
  individual execution/output; do not recreate lifetime run quotas, consumable
  test slots or single-use admission/owner/pin ceremonies.

### Headless development and frontend proof

- **D5-06:** Diagnose guest execution primarily through the headless runner
  using the same core semantics as the adapter. Use focused public fixture and
  consumer checks when changing shared seams. Exercise actual pinned RetroArch
  at relevant loading/callback/boot integration milestones, and earlier when a
  failure points to the host boundary. Headless success cannot replace the
  required selected-media import/frontend evidence. Preserve the BIOS-handoff
  predicate as a bounded observation: it alone does not prove a rendered title
  or satisfy the full GAME-02 result. Do not add separate frontend CPU, timing,
  input or reset behavior, or use a mock frontend for the actual frontend claim.

### Evidence, dependencies and acceptance

- **D5-07:** Prefer existing focused tests and original public regressions,
  supplemented by primary architecture documentation. Small pinned external
  test subsets may be evaluated if they catch a concrete uncovered fault and
  justify their license, ancestry, format translation and maintenance cost.
  No new runtime dependency, CPU replacement, external corpus import or test
  framework is selected here. SingleStepTests/m68000 is a candidate differential
  oracle generated from MAME, with documented exceptions and no identified
  generator revision in its README; it is not independent hardware truth.
  Keep private media, identities and derived captures local; expose only permitted
  generic public outcomes. Preserve failures, exact evidence identities, existing
  security findings and independent review. Run focused checks during repairs
  and applicable broader checks at integration/acceptance boundaries. Acceptance
  and release claims bind to tested revisions; ordinary reruns need no separate
  executable admission. Do not relax assertions, fabricate handshakes or
  reinterpret producer success as guest success.

### Agent Discretion

The researcher/planner chooses exact behavior slices, representative cases,
diagnostic layout and commands after inspecting current code and evidence.
Choose the smallest useful implementation and test surface. Avoid speculative
frameworks, full trace platforms and paperwork-only capability inventories.
Any proposed dependency or architecture change must be justified separately.
The user's delegation applies within discussion; named workflow pauses remain.
</decisions>

<canonical_refs>
## Canonical References

**Downstream agents must read the relevant contracts before planning or implementation.**

### Current scope and development policy
- `AGENTS.md` — engineering, privacy, delivery and named workflow pauses.
- `.planning/PROJECT.md` — owned C17 architecture, host boundary and decisions D-48/D-49.
- `.planning/METHODOLOGY.md` — specialist synthesis, ordinary repair and proportional verification.
- `.planning/workstreams/first-playable-game/DEVELOPMENT.md` — current development loop; supersedes retired operational rules.
- `.planning/workstreams/first-playable-game/REQUIREMENTS.md` — unchanged requirements and acceptance.
- `.planning/workstreams/first-playable-game/ROADMAP.md` — Phase05 goal and Phase06/07 boundaries.
- `.planning/workstreams/first-playable-game/STATE.md` — current facts and next named step.
- `.planning/workstreams/first-playable-game/RESEARCH.md` — milestone research, not proof of implementation; this context refines capability-growth granularity.
- `.planning/preparation/README.md` and `.planning/preparation/DECISIONS.md` — dated source index and provenance; historical proposals do not override current scope.

### Implementation and evidence seams
- `experiments/owned_cpu/SUBSET.md`, `experiments/owned_cpu/cpu.c` and `tests/owned_cpu/ORACLE.md` — actual CPU support, implementation and oracle ancestry.
- `tests/owned_cpu/test_semantics.c` and `tests/owned_cpu/test_faults.c` — focused CPU behavior and failure regressions.
- `src/instance.c`, `src/sdk_private.h`, `src/mvs/mvs_bus.c` and `src/mvs/mvs_protocol.c` — per-instance execution, device failures, board and protocol boundaries.
- `tools/mvs/mvs_qualify.c` and `tools/mvs/qualify_local_boot.py` — existing native runner, reporting, bounds and private/public separation.
- `src/libretro/libretro_core.c` — actual frontend consumer of the same native machine.
- `tests/mvs/test_mvs.c`, `tests/mvs/test_mvs_qualification.py` and `CMakeLists.txt` — reusable synthetic component, importer, protocol and diagnostic checks.
- `docs/mvs-media.md` — source-qualified board behavior and limited attract/start predicate; historical results are not current instructions.
- `docs/ownership-and-errors.md`, `docs/public-content.md` and `docs/rights-inventory.md` — host ownership, error and source/rights boundaries.

### Primary external research references
Reviewed 2026-10-16. These inform research; no code or fixture is admitted by citation.
- `https://www.nxp.com/docs/en/reference-manual/MC68000UM.pdf` — Motorola M68000 manual, Ninth Edition; distinguish MC68000 16-bit-bus timing from other family/bus tables.
- `https://github.com/SingleStepTests/m68000/blob/64b253116a3de04aaac4346c43680960dc9b67e5/README.md` — pinned test-format, MAME ancestry and TAS/TRAPV/address-error caveats.
- `https://github.com/SingleStepTests/m68000/blob/64b253116a3de04aaac4346c43680960dc9b67e5/LICENSE` — pinned MIT license; provenance and translation still need evaluation before reuse.
- `https://docs.mamedev.org/debugger/watchpoint.html` and `https://docs.mamedev.org/debugger/general.html#history` — MAME 0.289 watchpoint/history patterns; neither hardware truth nor a proposed dependency.
- `https://docs.libretro.com/development/cores/developing-cores/` — official content-loading, per-frame execution and frontend callback contracts.
- `https://github.com/libretro/libretro-common/blob/a3194c18ba65ef89734e1898a2f61403c255d368/include/libretro.h` — already pinned API header reference; recheck actual local integration when planning.
- `https://github.com/mgba-emu/suite` — targeted emulator test organization as a method reference; GBA cases are not Neo Geo evidence. Moving reference, not a selected fixture revision.
</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- The owned CPU, its subset/oracle records and focused tests already provide explicit narrow capability boundaries.
- Native MVS execution, media/import tests, board/protocol tests and the local qualifier exist; extend them instead of creating another recovery controller.
- The core and native qualifier already retain some main-bus fault fields. The sound failure record and synthetic assertions remain coarser; integration must establish which fields survive end to end.

### Established Patterns and Integration Points
- Keep opaque per-instance C state, deterministic emulated time, defined integer behavior, explicit ownership and host-only files/devices/pacing.
- Connect useful fault capture to actual main/sound failure sites and the existing native/wrapper report path. Preserve type-correct formatting and generic public errors.
- Both headless and libretro execution use the native MVS core. Test shared behavior there and exercise consumer-specific loading, callbacks and lifecycle separately.
- The source-qualified unmapped sound-write discard repair has synthetic evidence; selected-game continuation and exact historical main-fault cause remain unverified.
</code_context>

<specifics>
## Specific Intent

The user requested breadth/depth across relevant roles, primary-source research,
adversarial comparison and a coherent recommendation set adopted without a long
questionnaire. Hardware accuracy, C safety, testing/oracles, frontend usability,
privacy/security, build/CI cost, licensing and maintainability were the relevant
lenses. Unrelated frameworks and roles do not expand the phase scope.

Prefer a small local or copied implementation over another dependency when its
correctness and ownership cost is lower. Copied code still needs immutable source,
license/notices, tests and an update owner. The retired workflow stays outside
active discovery; consult it only for a specific historical fact.
</specifics>

<deferred>
## Deferred Ideas

Full general-purpose 68000 conformance, replacing the owned CPU, a general debugger
UI, broad media/platform support and new dependency frameworks are not selected
for this phase. Active-scene rendering/control and audible qualification retain
their existing Phase06/07 allocations. No additional product scope was requested.
</deferred>

---
*Phase: 05-selected-mvs-boot*
*Context gathered: 2026-10-16*
