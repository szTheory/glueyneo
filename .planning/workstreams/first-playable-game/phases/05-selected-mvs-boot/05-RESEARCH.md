# Phase 05: Selected MVS Boot — Research

**Researched:** 2026-10-17
**Domain:** C17 MVS emulation, private media import, native diagnostics, libretro integration
**Confidence:** HIGH for existing seams and test infrastructure; MEDIUM for external API guidance; LOW for the unresolved selected-game fault and private-media/frontend outcome.

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions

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
- **D5-06:** Diagnose guest execution primarily through the headless runner
  using the same core semantics as the adapter. Use focused public fixture and
  consumer checks when changing shared seams. Exercise actual pinned RetroArch
  at relevant loading/callback/boot integration milestones, and earlier when a
  failure points to the host boundary. Headless success cannot replace the
  required selected-media import/frontend evidence. Preserve the BIOS-handoff
  predicate as a bounded observation: it alone does not prove a rendered title
  or satisfy the full GAME-02 result. Do not add separate frontend CPU, timing,
  input or reset behavior, or use a mock frontend for the actual frontend claim.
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

### Deferred Ideas (OUT OF SCOPE)

Full general-purpose 68000 conformance, replacing the owned CPU, a general debugger
UI, broad media/platform support and new dependency frameworks are not selected
for this phase. Active-scene rendering/control and audible qualification retain
their existing Phase06/07 allocations. No additional product scope was requested.

[VERIFIED: .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-CONTEXT.md:32-115,185-191]
</user_constraints>

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|---|---|---|
| MEDIA-02 | A C integrator can supply normalized immutable cartridge and BIOS regions for one documented MVS configuration under explicit media lifetimes, region layout, byte order, and resource limits. | Complete; preserve current manifest/media contract and its existing media-contract tests. |
| MEDIA-03 | A user can load the selected local game and BIOS archives through one documented, tested RetroArch/import path, with archive/file handling outside the native core and without modifying the original archives. Required ZIP handling uses bounded parsing and an established decompressor. | Existing importer plus frontend adapter already provide the seams; repair v2 smoke validation and qualify the actual selected-media path. |
| MEDIA-04 | A user receives distinct, actionable errors for missing or incompatible BIOS/media, unsupported sets, malformed archives, and exceeded limits; after a rejected load, the consumer can load valid media or destroy the instance safely. | Existing importer error classes and adapter rejection/reload behavior need end-to-end assertions through both consumers and privacy-safe reporting. |
| GAME-02 | A user can boot the selected Metal Slug X revision and BIOS configuration to its attract/start path through guest execution on the owned 68000 and required MVS board behavior, with added CPU, banking, interrupt/timing, and protection behavior tied to source-qualified regression evidence. | First recover exact first-event evidence; then fix only diagnosed and source-supported CPU/board behavior, and prove guest progress plus visible attract/title output through the selected frontend. |

[VERIFIED: .planning/workstreams/first-playable-game/REQUIREMENTS.md:33-39]
</phase_requirements>

## Summary

Phase 05 has established host-side import, a normalized MVS manifest, per-instance native MVS execution, synthetic boot/progress predicates, and a libretro content consumer. The requirement-level gap is integration evidence: private selected archives have not been qualified through the whole importer/frontend path, the last selected-game main-bus fault did not retain its exact access, and no selected-game attract/title result is established. The current code’s abstract BIOS/start observation must remain diagnostic evidence only. [VERIFIED: .planning/workstreams/first-playable-game/ROADMAP.md:30-45; docs/mvs-media.md:1-6,254-255]

The best first slice is to close the diagnostic path using existing per-instance and runner seams with synthetic main/sound, first-event ordering, and missing-detail tests. Then execute the selected workload in the maintained headless runner, preserve the actual observed fault, and add only the narrowly diagnosed instruction/addressing family or source-qualified board behavior with focused regression coverage. Complete media/import/frontend integration including current v2 content; the adapter presently emits a black frame for MVS, so GAME-02’s “see attract/start” result needs a minimal real rendered title/attract view. Phase 06 still owns entering and controlling the active scene, movement, firing, and scrolling; Phase 07 owns audible game qualification. [VERIFIED: .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-CONTEXT.md:50-88; src/libretro/libretro_core.c:249-285; .planning/workstreams/first-playable-game/ROADMAP.md:62-79]

**Primary recommendation:** Plan a few behavior slices around first-event observability, diagnosed guest continuation, then selected-media acceptance; do not preselect the unknown CPU or board repair. Make the selected-media acceptance prove both guest execution and a non-black attract/title display in actual pinned RetroArch. [VERIFIED: .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-CONTEXT.md:32-68,80-88]

## Architectural Responsibility Map

| Capability | Primary Tier | Secondary Tier | Rationale |
|---|---|---|---|
| Archive selection, ZIP validation/decompression, normalized bundle publication | Host importer / tooling | — | Filesystem and archive handling stay outside the native core; importer is a standalone host executable. [VERIFIED: docs/ownership-and-errors.md:77-86,126-130] |
| Deterministic CPU/board execution and fault capture | Native core | Headless qualification runner | Existing instance owns CPU, MVS devices and first failure state; callbacks receive component faults. [VERIFIED: src/instance.c:98-160,162-178,2140-2243] |
| User load, lifecycle, input sampling and final display | Libretro adapter / frontend | Native core | Adapter consumes content in memory, translates frontend input and submits one video frame for each MVS frame. [VERIFIED: src/libretro/libretro_core.c:109-115,249-285; CITED: https://docs.libretro.com/development/cores/developing-cores/] |
| Local private-media acceptance | Headless runner and actual pinned RetroArch | Local-only evidence | The headless path isolates guest faults; only the real frontend proves the selected import/load/display boundary. [VERIFIED: .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-CONTEXT.md:78-88; docs/mvs-media.md:258-264] |

## Standard Stack

| Component | Existing standard | Phase use | Provenance |
|---|---|---|---|
| Owned emulator/runtime | C17, target-based CMake | Preserve owned 68000 and MVS board implementation; no CPU replacement or runtime dependency. | [VERIFIED: AGENTS.md:7-13; CMakeLists.txt:557-560,584-600] |
| Build/test | CMake presets, Ninja, CTest | Use the existing owned-debug configuration and focused named MVS tests. | [VERIFIED: CMakePresets.json:3-5,22-29; CMakeLists.txt:600-623] |
| Importer | Existing C17 importer with established zlib implementation | Keep ZIP parsing/decompression and file operations outside the native core; no new parser/framework. | [VERIFIED: CMakeLists.txt:557-582; docs/ownership-and-errors.md:77-109] |
| Frontend | Existing libretro adapter and selected pinned RetroArch macOS smoke | Test actual load lifecycle and rendered output at integration/acceptance boundaries. | [VERIFIED: src/libretro/libretro_core.c:109-115,247-285; .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-CONTEXT.md:80-88] |
| Test language | Python unittest for importer/frontend harness; CTest orchestration | Extend existing synthetic tests. The real private selected-media run is separate from these mock/synthetic tests. | [VERIFIED: CMakeLists.txt:603-623,982-984; tests/libretro/test_retroarch_smoke.py:108-165] |

No external packages are selected or needed for this phase. Do not add a package audit or installation task unless later diagnosis establishes a separately justified dependency. [VERIFIED: .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-CONTEXT.md:92-99]

## Architecture Patterns

### Data and execution path

```mermaid
flowchart LR
  A[Local game and BIOS archives] --> B[Host importer: bounded parse, validate, decompress]
  B --> C[Normalized GNMV v2 bundle]
  C --> D[Libretro content-in-memory load]
  D --> E[Per-instance native MVS and owned C17 CPU]
  E --> F[Guest progress and first main or sound failure]
  E --> G[Minimal rendered attract/title output]
  F --> H[Headless qualification report]
  G --> I[Actual pinned RetroArch observation]
```

Archive/import ownership and in-memory loading are existing contracts. The selected MVS path is not yet proven end to end; current MVS rendering is deliberately black until the needed display path is implemented. [VERIFIED: docs/ownership-and-errors.md:77-86,126-145; src/libretro/libretro_core.c:109-115,249-285]

### Component responsibilities

| Area | Existing seam | Planning implication |
|---|---|---|
| Main CPU bus | Per-image state retains first bus-fault address/access/width; native observation exposes those fields. | Add evidence that the first event, instruction context and stable source-site survive capture → formatter → local runner report. Do not infer the missing historical access. [VERIFIED: src/instance.c:111-115,318-328,2295-2323; include/glueyneo/glueyneo.h:115-133] |
| Sound bus | Sound records stage/reason/status, while callback has bus kind/address and YM status at the failure site. | Preserve underlying status and useful address/access context through first-event report; exercise sound failure and ordering synthetically. Current generic report omits underlying cause. [VERIFIED: src/mvs/mvs_bus.c:206-219,241-328; src/instance.c:250-259; tools/mvs/mvs_qualify.c:349-365] |
| Runner and report | Existing native runner reports main address/operation/width in a specific CPU bus-fault path; other native errors report component/stage/reason. | Test both CPU paths and all formatter branches; preserve unknown fields explicitly and avoid host paths in stable source-site identifiers. [VERIFIED: tools/mvs/mvs_qualify.c:164-193,349-365] |
| Import/load lifecycle | Importer publishes normalized data after whole-import success; adapter rejects unsupported or malformed bundles and unloads a failed native instance. | Test distinct required error classes and rejected-load → valid-load/destroy lifecycle through consumer seams; keep generic public logs. [VERIFIED: docs/ownership-and-errors.md:77-109,126-145; src/libretro/libretro_core.c:182-203] |
| Frontend display | MVS frame callback currently zeroes the pixel buffer; progress log records a P1 BIOS indication. | Add only the display surface needed for the visible attract/title acceptance; active scene controls, firing and scrolling remain Phase 06. The start-indication log is not an image or GAME-02 proof. [VERIFIED: src/libretro/libretro_core.c:266-285; .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-CONTEXT.md:80-88] |

### Existing format values and compatibility seam

The header declares `GN_MVS_MANIFEST_VERSION_LEGACY UINT32_C(1)`, `GN_MVS_MANIFEST_VERSION UINT32_C(2)`, `GN_MVS_PROFILE_MSX UINT32_C(0x4d53584d)`, `GN_MVS_LEGACY_REGIONS 6u`, and `GN_MVS_MAX_REGIONS 7u`. [VERIFIED: include/glueyneo/glueyneo.h:27-37]

The adapter rejects the legacy form with a missing-audio-BIOS error and accepts the current version through the native load path. But the real RetroArch smoke helper currently checks the selected normalized bundle with `int.from_bytes(content[4:8], "big") != 1`; its selected-MVS unit fixture likewise creates a version-1 six-region bundle. This conflicts with the current importer’s audio-BIOS-bearing v2 form and means the existing selected smoke route will reject current v2 output before it can verify frontend behavior. Update validator and tests to accept the current manifest contract while retaining any intentionally supported compatibility case. [VERIFIED: src/libretro/libretro_core.c:175-203; tests/libretro/retroarch_smoke.py:80-101; tests/libretro/test_retroarch_smoke.py:108-125; tools/mvs/mvs_import.c:27-43]

### Recommended behavior slices

1. **First-event integration:** Use the existing synthetic failure driver and per-instance record. Cover main and sound failures, capture order (first event remains stable), absent optional details, underlying sound status, stable source-site identifiers, emulated boundary, and applicable PC/op/address/access/width. Check exact rendered report fields end to end. Keep new detail local and path-free. [VERIFIED: .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-CONTEXT.md:57-68; src/instance.c:111-115,162-178,318-328; tools/mvs/mvs_qualify.c:164-193,349-365]
2. **Evidence-led guest continuation:** Run the supported selected-media scenario in the headless maintained runner only after the report can preserve first failure. Use observed instruction/device context and current pinned primary references to select a CPU-family slice or board behavior. Add focused boundary and wrong-behavior controls; retain unimplemented neighbors as faults. The exact historical main-bus access/cause remains unknown until recaptured; no CPU fix is preselected. [VERIFIED: .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-CONTEXT.md:32-46,69-76; .planning/workstreams/first-playable-game/ROADMAP.md:30-44]
3. **Selected content and frontend proof:** Exercise the bounded importer against local archives without modifying them, load its current normalized bundle through the actual pinned RetroArch, verify distinct error/reload behavior, guest execution, and visible attract/title pixels. Keep archive identities, paths and captures private. The frontend’s synthetic fixture test and screenshots with selected MVS do not presently classify guest input or title output. [VERIFIED: .planning/workstreams/first-playable-game/REQUIREMENTS.md:33-39; tests/libretro/retroarch_smoke.py:1015-1019,1023-1040,1065-1066; tests/libretro/test_retroarch_smoke.py:108-165]

### Minimal code/test example

```sh
cmake --preset owned-debug
cmake --build --preset owned-debug
ctest --preset owned-debug -R 'mvs_failure_diagnostics|mvs_import_contract|mvs_import_mutation|mvs_callback_contract|mvs_boot_checkpoint|mvs_attract_predicate|mvs_board_behavior' --output-on-failure
ctest --preset owned-debug -R qualification_frontend_smoke --output-on-failure
```

The preset names and test names above occur verbatim in the build/test source: `"owned-debug"` is the configure/build/test preset; CTest registers `mvs_failure_diagnostics`, `mvs_import_contract`, `mvs_import_mutation`, `mvs_callback_contract`, `mvs_boot_checkpoint`, `mvs_attract_predicate`, `mvs_board_behavior`, and `qualification_frontend_smoke`. The second CTest command runs synthetic/mocked frontend tests; it is not the actual pinned app or private selected-media proof. [VERIFIED: CMakePresets.json:5,22-24; CMakeLists.txt:608-623,982-984; tests/libretro/test_retroarch_smoke.py:127-165]

## Don't Hand-Roll

| Problem | Avoid | Use | Why |
|---|---|---|---|
| Archive parsing/decompression | Native-core filesystem/ZIP support or handwritten DEFLATE | Existing standalone bounded importer and its established decompressor | Requirement keeps host archive handling out of native core; importer already has synthetic classification and limit tests. [VERIFIED: .planning/workstreams/first-playable-game/REQUIREMENTS.md:33-35; docs/ownership-and-errors.md:77-109] |
| Per-run recovery/publication orchestration | New run wrapper, owner/pin/admission flow, or lifetime quota | Existing maintained runner and local qualification wrapper with focused synthetic regressions | The current decision explicitly retires these ceremonies and asks for the existing seams to be integrated. [VERIFIED: .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-CONTEXT.md:57-76] |
| CPU coverage catalog or blanket conformance | New dashboard or full ISA prerequisite | Existing CPU subset documentation, implementation and focused tests; add coherent diagnosed family tests only | User decision keeps the owned backend and evidence-led scope. [VERIFIED: .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-CONTEXT.md:32-46,92-99] |

## Common Pitfalls

- **Prescribing a fix from an absent fault record.** A prior main-bus fault is known but its exact access was not retained. First integrate capture and reproduce through the maintained runner; a bus fault may be a board gap or an earlier execution defect. [VERIFIED: .planning/workstreams/first-playable-game/ROADMAP.md:30-36; .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-CONTEXT.md:32-37]
- **Treating header fields as end-to-end diagnostics.** Main address/access/width already exist, but the sound path keeps coarse status and reporting has separate branches. Test preservation/formatting through both paths. [VERIFIED: include/glueyneo/glueyneo.h:115-133; src/mvs/mvs_bus.c:206-219,241-328; tools/mvs/mvs_qualify.c:164-193,349-365]
- **Using manifest v1 in the selected smoke.** Current normalized output is version 2 with a separate audio BIOS, while smoke validation and its fixture still hard-code version 1 and six regions. This is a concrete frontend test blocker. [VERIFIED: include/glueyneo/glueyneo.h:27-37; tools/mvs/mvs_import.c:27-43; tests/libretro/retroarch_smoke.py:80-101; tests/libretro/test_retroarch_smoke.py:108-125]
- **Calling a BIOS handoff or start predicate the game result.** Native progress observes guest protocol events, while user acceptance also needs a rendered selected-game attract/title outcome; the current MVS frame callback is black. [VERIFIED: include/glueyneo/glueyneo.h:135-143,237-244; src/libretro/libretro_core.c:273-285; .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-CONTEXT.md:80-88]
- **Mistaking synthetic tests for selected-media proof.** Existing frontend tests validate synthetic v1 bundle acceptance/privacy, and selected-MVS smoke returns unknown for input response and overall status. Actual pinned RetroArch plus selected media is still required. [VERIFIED: tests/libretro/test_retroarch_smoke.py:108-165; tests/libretro/retroarch_smoke.py:1015-1019,1065-1066]
- **Leaking local content through diagnostics.** Public errors/reporting must not include paths, filenames, hashes or private captures; retain generic public outcomes and local detail only. [VERIFIED: AGENTS.md:38-41; docs/ownership-and-errors.md:79-86,126-145; .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-CONTEXT.md:100-106]

## Code Examples

Use the existing build/test path above for focused verification; add small synthetic cases beside the existing MVS failure/import tests. The public run result already provides `reason`, `boundary_pc`, `fault_pc`, and `instruction_register`; preserve those where applicable rather than reconstructing guest instruction context from host stack or paths. [VERIFIED: include/glueyneo/glueyneo.h:152-168; CMakeLists.txt:608-618]

For user-facing importer examples, keep archive names generic, for example `mvs_importer --selected <game-archive> <bios-archive> <bundle-output>`. The documented command shape is `mvs_importer --selected game.zip bios.zip output.gnmv`; its failure output is a fixed generic line and the normalized bundle is published only after successful import. [VERIFIED: docs/ownership-and-errors.md:79-86]

## State of the Art

No new platform or framework is needed. Current phase work is integration and evidence quality around existing C17, CMake/CTest, importer and libretro contracts. The external M68000 manual is useful to understand what exception context can mean, but it does not identify the missing selected-run access or authorize a CPU fix. [CITED: https://www.nxp.com/docs/en/reference-manual/MC68000UM.pdf; VERIFIED: AGENTS.md:7-13; .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-CONTEXT.md:32-46]

## Assumptions Log

| # | Claim | Section | Risk if Wrong |
|---|---|---|---|
| A1 | Selected private archives remain unqualified and are only available for authorized local verification. | Summary / behavior slices | Planner must not represent synthetic data or content identity checks as selected-game acceptance. |
| A2 | A minimal display path is necessary in Phase05 to satisfy actual visible attract/title acceptance, while active-scene movement, firing and scrolling remain Phase06. | Summary / responsibility map | If “see attract/start” is intended to mean a non-visual guest predicate, the phase’s user-observable goal would be weaker than the locked D5-06 rendered-title distinction. |
| A3 | Whether a title/attract screenshot can be checked automatically without exposing private captures is not established by current tests. | Behavior slices / validation | Planning should keep local result evidence private and use human review only for any residual visual judgment. |

## Open Questions

1. **What is the first unsupported guest access after diagnostics are integrated?**
   - What we know: the earlier outcome was a main-bus fault, but exact access detail is not retained; source and context explicitly warn not to infer the cause. [VERIFIED: .planning/workstreams/first-playable-game/ROADMAP.md:30-36; .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-CONTEXT.md:32-37]
   - What is unclear: instruction, read/write/width, address, callback source site, and whether the cause is CPU execution or board behavior.
   - Recommendation: first implement diagnostic integration and recapture; keep the hypothesis open until evidence selects a small CPU or board slice. [VERIFIED: .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-CONTEXT.md:57-68]
2. **What exact minimum title/attract renderer establishes Phase05 success?**
   - What we know: current adapter renders MVS as black and Phase06 owns active-scene movement/firing/scrolling. [VERIFIED: src/libretro/libretro_core.c:273-285; .planning/workstreams/first-playable-game/ROADMAP.md:64-79]
   - What is unclear: the smallest source-supported rendered title/attract frame and objective privacy-safe acceptance signal.
   - Recommendation: include a minimal rendered attract/title proof in Phase05 acceptance; document active-scene graphics and control separately for Phase06.
3. **Can the smoke helper validate the current v2 bundle and distinguish actual title output?**
   - What we know: helper currently accepts version 1 only; selected MVS input response remains unknown and overall status is unknown. [VERIFIED: tests/libretro/retroarch_smoke.py:80-101,1015-1019,1065-1066]
   - What is unclear: an automated safe visual assertion for private content.
   - Recommendation: update helper for current v2 media and record a generic local success only when load, guest progress and title/attract display are independently observed; do not publish private screenshots or identity.

## Environment Availability

| Dependency | Required by | Available | Version / detail | Fallback |
|---|---|---|---|---|
| CMake | configure/build/test | Yes | 4.4.3 observed [VERIFIED: local version probe] | — |
| Ninja | owned-debug generator | Yes | 1.13.2 observed [VERIFIED: local version probe] | — |
| Python | importer and frontend harness tests | Yes | 3.14.4 observed [VERIFIED: local version probe] | — |
| Apple Clang | native build | Yes | 21.0.0 observed [VERIFIED: local version probe] | — |
| Pinned RetroArch app | actual selected-media frontend acceptance | App bundle present [VERIFIED: local presence probe]; version/hash not re-probed and app not launched | Existing smoke script has pinned identity checks; confirm during authorized integration | Headless runner helps diagnose guest behavior but cannot replace frontend proof. [VERIFIED: .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-CONTEXT.md:80-88] |

Availability is an environment observation, not a proof of the phase configuration. No build, tests, importer, private media or frontend were run during this research task.

## Validation Architecture

### Test framework

| Property | Value |
|---|---|
| Framework | CTest via CMake; C17 Unity tests and existing Python unittest harness |
| Config | `CMakePresets.json` |
| Quick run | `cmake --preset owned-debug && cmake --build --preset owned-debug` |
| Focused core/import run | `ctest --preset owned-debug -R 'mvs_failure_diagnostics|mvs_import_contract|mvs_import_mutation|mvs_callback_contract|mvs_boot_checkpoint|mvs_attract_predicate|mvs_board_behavior' --output-on-failure` |
| Frontend harness unit run | `ctest --preset owned-debug -R qualification_frontend_smoke --output-on-failure` |
| Full suite | `ctest --preset owned-debug --output-on-failure` |

The test names and preset quoted above are exact definitions in CMake. The frontend harness unit test uses synthetic content/mocks; run the actual pinned RetroArch selected-media flow at an integration/acceptance boundary after its v2 validator and proof checks are repaired. [VERIFIED: CMakePresets.json:5,22-24; CMakeLists.txt:608-623,982-984; tests/libretro/test_retroarch_smoke.py:127-165]

### Phase requirements → test map

| Req ID | Behavior | Test type | Existing automated command / acceptance | Current coverage |
|---|---|---|---|---|
| MEDIA-02 | Preserve normalized region, lifetime and manifest contract | Unit/integration | `ctest --preset owned-debug -R mvs_media_contract --output-on-failure` | Existing synthetic contract test. [VERIFIED: CMakeLists.txt:603-604] |
| MEDIA-03 | Import local archives and load bundle in pinned RetroArch | Integration | `ctest --preset owned-debug -R 'mvs_import_contract|qualification_frontend_smoke' --output-on-failure`, plus actual selected-media smoke | Importer has synthetic contract tests; current frontend selected validator v1-only; actual selected path not established. [VERIFIED: CMakeLists.txt:603-607,982-984; tests/libretro/retroarch_smoke.py:80-101] |
| MEDIA-04 | Distinct actionable import/load failures and safe retry/destroy | Unit/integration | `ctest --preset owned-debug -R 'mvs_import_mutation|mvs_callback_contract|mvs_failure_diagnostics' --output-on-failure` | Error classes and rejected-load behavior exist; extend assertions through the maintained reporting and frontend boundary. [VERIFIED: docs/ownership-and-errors.md:90-109,126-145; CMakeLists.txt:608-615] |
| GAME-02 | Guest boot to attract/start with owned CPU/board and visible selected title | Guest integration + real frontend | Focused CTest above, headless selected-media runner, and actual pinned RetroArch observation | Existing synthetic boot/attract predicates do not prove selected media; frontend output is currently black and selected smoke result is unknown. [VERIFIED: CMakeLists.txt:616-618; src/libretro/libretro_core.c:273-285; tests/libretro/retroarch_smoke.py:1015-1019,1065-1066] |

### Sampling rate and gaps

- During each implementation task: run the focused test matching the changed seam; after runtime repair rerun the affected selected-media headless check within the same authorized execution step. [VERIFIED: .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-CONTEXT.md:69-76,92-106]
- At integration boundaries: run the focused import/error/boot set, frontend synthetic harness, then actual pinned RetroArch with selected private content and inspect guest progress plus title/attract output. Preserve failures and exact evidence identity locally. [VERIFIED: .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-CONTEXT.md:80-106]
- Phase gate: full owned-debug CTest suite green for public regressions, plus actual selected media import/frontend attract acceptance and current-revision independent review. The synthetic suite alone cannot close GAME-02. [VERIFIED: .planning/workstreams/first-playable-game/REQUIREMENTS.md:33-39; .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-CONTEXT.md:80-106]

**Wave 0 gaps:** The existing smoke validator and fixture need current manifest v2 coverage; add tests for v2 acceptance and any retained legacy rejection/compatibility. Extend the smoke to distinguish selected-content load, guest progress, and non-black attract/title output. Add missing end-to-end main/sound diagnostic capture-format tests if existing synthetic failure driver does not already cover the specified fields. No framework installation is indicated. [VERIFIED: tests/libretro/retroarch_smoke.py:80-101; tests/libretro/test_retroarch_smoke.py:108-165; .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-CONTEXT.md:57-68]

## Security Domain

Security enforcement is enabled at ASVS Level 1 in the active planning configuration. ASVS names its validation category “V5 Validation, Sanitization and Encoding”; use it for untrusted archive and bundle boundaries, and apply its error/logging and data-protection topics to diagnostics and private-media separation. [VERIFIED: .planning/config.json:48-49; CITED: https://devguide.owasp.org/en/03-requirements/05-asvs/]

| ASVS area | Applies | Phase control |
|---|---|---|
| V2 Authentication / V3 Session Management / V4 Access Control | No | No user accounts, sessions or authorization boundary are introduced by this local emulator workflow. [VERIFIED: AGENTS.md:7-13,38-41] |
| V5 Validation, Sanitization and Encoding | Yes | Keep bounded archive/bundle checks outside the native core; test malformed, unsupported and oversized input paths. [VERIFIED: docs/ownership-and-errors.md:77-109] |
| V6 Cryptography | No new cryptographic control | Do not treat private media hashes as proof of distribution rights; existing identity checks are importer metadata verification. [VERIFIED: AGENTS.md:38-41; docs/mvs-media.md:24-29] |
| V7 Error Handling and Logging / V8 Data Protection | Yes | Generic public errors, local-only private identities/captures, and path-free stable source-site fields. [CITED: https://devguide.owasp.org/en/03-requirements/05-asvs/; VERIFIED: AGENTS.md:38-41; docs/ownership-and-errors.md:79-86] |

## Project Constraints (from AGENTS.md)

- Keep owned runtime code in C17; retain the owned C17 68000 and existing CMake/CTest path, with no new runtime dependency or CPU replacement. [VERIFIED: AGENTS.md:7-13; .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-CONTEXT.md:92-99]
- Keep native core independent from frontend, filesystem, graphics/audio devices, network, secrets and wall clock; keep host archive work in tooling, and use per-instance state and deterministic emulated time. [VERIFIED: AGENTS.md:8-13; docs/ownership-and-errors.md:77-86,126-130]
- Use primary references and record immutable revision, supported claim and uncertainty; a reference emulator is differential evidence, not hardware truth. [VERIFIED: AGENTS.md:15-21; docs/mvs-media.md:10-34]
- Pair behavior changes with automated regression evidence; preserve failed/unknown outcomes and do not relax assertions or update baselines just to pass. [VERIFIED: AGENTS.md:17-21]
- Keep commercial game/BIOS media, private IDs and derived captures outside Git/public CI; publish no personal paths or private diagnostic detail. [VERIFIED: AGENTS.md:38-41]
- Respect named GSD workflow pauses; standard planning follows this research step. Retired lifetime observation/run quotas and per-run owner/publication/pin ceremonies are not active policy. [VERIFIED: AGENTS.md:25-30; .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-CONTEXT.md:69-76]

## Sources

### Primary (HIGH confidence)

- In-repo Phase 05 contract: `.planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-CONTEXT.md` (locked decisions, discretion and deferred scope).
- In-repo current state and requirements: `.planning/workstreams/first-playable-game/ROADMAP.md`, `.planning/workstreams/first-playable-game/REQUIREMENTS.md`, `docs/mvs-media.md`, `docs/ownership-and-errors.md`.
- In-repo execution, importer, frontend and test source: `src/instance.c`, `src/mvs/mvs_bus.c`, `src/libretro/libretro_core.c`, `tools/mvs/mvs_qualify.c`, `tools/mvs/mvs_import.c`, `tests/libretro/retroarch_smoke.py`, `tests/libretro/test_retroarch_smoke.py`, `CMakeLists.txt`, `CMakePresets.json`.

### Official external references (MEDIUM confidence)

- NXP/Motorola, M68000 User’s Manual, Ninth Edition: https://www.nxp.com/docs/en/reference-manual/MC68000UM.pdf — bus-error and exception-context guidance; does not identify this project’s unknown historical fault.
- Libretro official core-development documentation: https://docs.libretro.com/development/cores/developing-cores/ — content-in-memory, frame callback and lifecycle contract.
- OWASP Developer Guide ASVS: https://devguide.owasp.org/en/03-requirements/05-asvs/ — verification category names and Level 1 context.

### Source-confidence note (LOW)

- An immutable MAME source page could not be independently fetched during this pass. Use the exact pin already recorded by `docs/mvs-media.md` for any implementation claim and preserve its emulator-differential limitation; do not promote it to hardware truth. [VERIFIED: docs/mvs-media.md:10-34]

## Metadata

**Confidence breakdown:**
- Existing architecture and seams: HIGH — direct source and current contract inspection.
- Validation commands and test names: HIGH — direct CMake preset and CTest registration inspection; commands were not run in this research task.
- External M68000/libretro/ASVS guidance: MEDIUM — official documentation reviewed, project-specific applicability remains bounded.
- Selected-game root cause and private frontend result: LOW — exact fault and actual selected-media attract/title observation remain unknown.

**Research date:** 2026-10-17
**Valid until:** 2026-11-16 for repository architecture/test findings; recheck tool/app identities at execution.
