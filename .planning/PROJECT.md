# Glueyneo

## What This Is

Glueyneo is a portable Neo Geo MVS/AES cartridge emulation core written in C, for frontend integrators, players, maintainers and hardware researchers. It is intended to make trustworthy emulation easy to embed in Playstead and other shared hosts, with a thin libretro adapter providing the first interactive path through RetroArch. Phase 01 accepted an owned C17 68000 backend for a bounded CPU/bus diagnostic subset, and Phase 02 produced the offline SDK implementation and consumer workflow. Phase 04 now accepts source-bound native continuation for the existing bounded diagnostic/public-fixture/selected-MVS paths, with automated fresh-process, isolation and hostile-import evidence; Phase 05 also accepts bounded native durable MVS backup RAM with fresh-process guest consumption, nonrewinding receipt ownership and the tested local Darwin/APFS host protocol. The source-bound SDK v0.2.3 is now public at commit `d030ad1125610fb80ed829bdb3157e589289b53b`, with Linux x86_64, macOS arm64 and Windows x86_64 package-consumer evidence. Phase 07 retains its historical acceptance: goal verification passed 13/13 at its covered source and reconciled automated UAT satisfies 23/23 checks after executed repair 07-09, with both original failures retained and resolved. Zero human checks are required. Broad platform support, game compatibility, original-silicon behavior, and performance remain unqualified.

## Core Value

Trustworthy Neo Geo emulation that other software can embed easily.

## Current State

Planning milestone **v0.1 — CPU/bus diagnostic SDK alpha** was archived on 2026-10-25 as `override_closeout`, with user-approved disposition of six non-blocking audit items and two stale current-tree phase projections. The [closeout](workstreams/cpu-bus-diagnostic-sdk-alpha/milestones/v0.1-CLOSEOUT.md) records 27/27 requirements and all three phase admissions at their tested identities. Public package **v0.2.1** remains bound to `fdc241e0f554d61c7a270cad141fd51c2aa2b334`; archival and its local planning tag do not qualify later local HEAD or publish private gameplay history.

## Current Milestone Goals

**v0.2 — Playable continuation and durable saves** has completed execution,
current goal verification and automated UAT across all four phases. Phase 04
native continuation passes 5/5 goal truths and 31/31 UAT; Phase 05 durable MVS
SRAM passes 7/7 consolidated truths and 23/23 UAT; Phase 06 RetroArch policies
pass 27/27 truths and 12/12 UAT; Phase 07 source-bound delivery passes 13/13
truths and 23/23 effective UAT after executed repair 07-09. All 29 plans are
executed, last 07-09; zero required human checks remain. The dated reports,
current UAT supplements and original failures are retained in the
[workstream](workstreams/cpu-bus-diagnostic-sdk-alpha/ROADMAP.md).

The current [v0.2 milestone audit](workstreams/cpu-bus-diagnostic-sdk-alpha/v0.2-MILESTONE-AUDIT.md)
returns `tech_debt`: all 16 requirements and four installed current goal/UAT
gates pass, with 14/14 independently traced integration seams and seven complete
flows. Ten nonblocking hardening/reporting items remain for closeout review.
Six SUMMARY completion omissions are manually reconciled from current passing
goal/UAT evidence; the 07-01 YAML extraction error stays visible. The earlier
stale-evidence audit is preserved in workstream history. The audit verified
119 settled source hashes and 20 saved Phase 07 log hashes plus other phase
evidence; the later saved full regression is 119/119. No emulator, actual frontend,
private-scene, sanitizer, hosted CI or release campaign ran in this audit.

Native exchange remains one tested Darwin arm64 Debug/Release pair. Host-file
persistence remains the tested local Darwin/APFS process protocol; actual
frontend continuation/SRAM policies remain pinned RetroArch 1.22.2 macOS arm64.
Public v0.2.3 stays bound to its immutable delivered source and artifacts;
local repairs and this audit do not qualify local HEAD as that public package.
Physical power loss, broader platform/game/hardware behavior and performance
remain unqualified. Next is
`$gsd-complete-milestone v0.2 --ws cpu-bus-diagnostic-sdk-alpha` to review debt
and archive at the separate user/model boundary. The milestone is not closed;
no new phase, archive, shipping or publication started.
Public package v0.2.1 and the archived v0.1 closeout retain their separate identities.

Beyond v0.2, select expanded hardware coverage, a real shared-host consumer or
performance work from representative evidence. The previously outlined
interactive tracer and first private playable scenario completed separately;
do not recreate them as pending work.

## Requirements

### Validated

- ✓ v0.2 EVID-06, BUILD-05, DOC-03 and DEL-06: Phase 07 execution and [goal verification](workstreams/cpu-bus-diagnostic-sdk-alpha/phases/07-usable-source-bound-sdk-delivery/07-VERIFICATION.md) pass 13/13. [Published v0.2.3](https://github.com/szTheory/glueyneo/releases/tag/v0.2.3) binds source `d030ad1125610fb80ed829bdb3157e589289b53b`; staged and anonymous downloaded consumers pass on Linux x86_64, macOS arm64 and Windows x86_64. Host-file durability remains macOS/APFS only. Reconciled automated UAT satisfies 23/23 checks, with G-07-1/G-07-2 resolved by executed 07-09 and fresh affected evidence. Zero required human checks. This does not alter the immutable delivered package; pre-existing scalar-schema warning WR-01 is explicitly deferred.

- ✓ v0.2 FRONT-01..03: bounded actual frontend save/load continuation, retained raw SRAM, historical/preserve-current policies, undo, writeback and separate periodic-save/fresh-reader routes. Phase 06 goal verification passes 27/27 at `318e314a` with current-source frontend checks, Nyquist validation, security closure and independent review repairs. The [report](workstreams/cpu-bus-diagnostic-sdk-alpha/phases/06-retroarch-continuation-and-save-policies/06-VERIFICATION.md) fingerprints covered bytes and limits the claim to the tested pinned macOS arm64 configuration. Automated [UAT](workstreams/cpu-bus-diagnostic-sdk-alpha/phases/06-retroarch-continuation-and-save-policies/06-UAT.md) closes 12/12 deliverables on 2026-10-28 with zero required human checks. This establishes no simultaneous threaded autosave/restore, native ACK or crash-atomic raw-save guarantee.

- ✓ v0.2 SAVE-01..04: original public guest consumption of reopened SRAM, nonrewinding receipt ownership, checked lifecycle and one ordered native host history. Phase 05 accepted 2026-10-27 at source `56c639f2e2fa4165809f8844df72f6fa68fe3a7f` plus a single-entry provenance-manifest repair; the [goal report](workstreams/cpu-bus-diagnostic-sdk-alpha/phases/05-durable-mvs-backup-ram/05-VERIFICATION.md) fingerprints covered bytes and passes 7/7, and [automated UAT](workstreams/cpu-bus-diagnostic-sdk-alpha/phases/05-durable-mvs-backup-ram/05-UAT.md) passes 23/23. Tested host scope is local Darwin/APFS process recovery, not physical power loss, other host protocols or frontend SAVE_RAM policies. Phase 07 subsequently delivered the sanitized source-bound SDK v0.2.3; those earlier acceptance identities and host limits remain unchanged.

- ✓ v0.2 STATE-01..04 and EVID-05: native fresh-instance/process continuation, separate compatibility identities, bounded hostile-import/atomic rejection and meaningful negative controls for the existing diagnostic/public-fixture/selected-MVS scope. Phase 04 accepted 2026-10-26 at `66004aeb25a28aeb3a572865e7097f24cb4da5fc`; [goal report](workstreams/cpu-bus-diagnostic-sdk-alpha/phases/04-native-playable-continuation/04-VERIFICATION.md) passes 5/5 and [automated UAT](workstreams/cpu-bus-diagnostic-sdk-alpha/phases/04-native-playable-continuation/04-UAT.md) passes 31/31 with zero human checks. One Darwin arm64 AppleClang Debug/Release exchange pair is tested; durable saves, actual frontend state policies, broad compatibility and hardware fidelity remain unqualified.

- ✓ v0.1 API-01–04, DIAG-01–03, BUILD-01–04, EVID-01–04, DOC-01–02 and DEL-01–05: ordinary diagnostic API, ownership/recovery, offline static/shared consumers, source-bound evidence, compiled guides and tested unsigned delivery. [Final 27-row requirements traceability](workstreams/cpu-bus-diagnostic-sdk-alpha/milestones/v0.1-REQUIREMENTS.md#traceability) and [acceptance reconciliation](workstreams/cpu-bus-diagnostic-sdk-alpha/milestones/v0.1-MILESTONE-AUDIT.md) preserve exact identities and limitations.

- ✓ v0.1 CPU-01–05: Phase 01 accepted the owned C17 CPU backend for the documented bounded diagnostic subset, including guest execution, independent instances, supported-boundary continuation, timing limits, and source/state inventory. See [01-VERIFICATION.md](workstreams/cpu-bus-diagnostic-sdk-alpha/milestones/v0.1-phases/01-cpu-acceptance-experiment/01-VERIFICATION.md). This does not qualify original-silicon behavior beyond the recorded subset or establish a public SDK.

- First Playable Game Phase 04 (accepted 2026-10-12) proves the public playable tracer: an original rights-audited fixture rebuilt from tracked source runs through the native frame API with checked video and input-driven output, and loads, runs and unloads in pinned macOS RetroArch 1.22.2 with software video. It also admits the pinned Z80 and private-interface ymfm YM2610 candidates for their bounded synthetic workloads only; no game sound, selected-media boot or broad compatibility is claimed. See [04-VERIFICATION.md](milestones/ws-first-playable-game-2026-10-24/phases/04-public-playable-tracer/04-VERIFICATION.md).

- First Playable Game Phase05 (accepted 2026-10-20) establishes the selected unmodified local MVS import path, distinct load failures and safe recovery, and guest-executed title/attract output in pinned RetroArch 1.22.2. All four plans and three named UAT checks passed; the user confirmed the bound title capture. Exact media identities and captures stay local. Active play, scrolling, audible sound, broad compatibility and hardware fidelity remain unqualified. See [05-UAT.md](milestones/ws-first-playable-game-2026-10-24/phases/05-selected-mvs-boot/05-UAT.md).

- First Playable Game Phase06 (accepted 2026-10-23) establishes guest-driven movement, firing, release, combined controls, required composition and scrolling for the first-character Mission1 opening segment in pinned RetroArch. All four plans, 18/18 phase-goal truths and 9/9 automated UAT checks pass; no manual confirmation is required under PROJECT-D-45. Exact media/captures remain local; sound and broader compatibility remain unqualified. See [06-UAT.md](milestones/ws-first-playable-game-2026-10-24/phases/06-active-title-control/06-UAT.md).

- First Playable Game Phase07 (accepted2026-10-24) establishes representative native and actual frontend sound for the same bounded scene. Goal verification passes9/9 and UAT24/24 (23 automated plus a bound user confirmation of recognizable music/firing). Fresh owned79/79 and documentation183/183 checks pass; public fixture and private scenario evidence remain separate. All20 workstream requirements are Complete; the workstream was archived on 2026-10-24. Milestone audit and the sibling SDK release lifecycle remain separate. Host-load slowdown was reported but performance remains unqualified. See [07-UAT.md](milestones/ws-first-playable-game-2026-10-24/phases/07-sound-and-scenario-qualification/07-UAT.md).

- CPU/bus diagnostic SDK Phase03 (accepted2026-10-25) completes all7 delivery requirements and all27 workstream requirements. [Unsignedv0.2.1](https://github.com/szTheory/glueyneo/releases/tag/v0.2.1) is bound to tested public source`fdc241e0f554d61c7a270cad141fd51c2aa2b334`; protected exact-SHA review/CI, scoped App recovery/retry/publication, anonymous digests and all3 platform offline/relocated consumers pass. [Goal verification](workstreams/cpu-bus-diagnostic-sdk-alpha/milestones/v0.1-phases/03-distributable-release-qualification/03-VERIFICATION.md) passes20/20 with0 behavior-unverified. Livefork and unsupported workspace/platform limits remain explicit.

### Active

All sixteen v0.2 requirements retain acceptance, and current goal owners now
pass Phases 04–07. Phase 07 execution/goal refresh is complete: all nine plans /
eighteen tasks, last 07-09; goal 13/13 and full current regression 119/119 pass.
The helper-origin provenance omission and whole-section bypass were repaired,
covered by regression controls, and independently reviewed clean. Original
failures remain preserved in the [execution record](workstreams/cpu-bus-diagnostic-sdk-alpha/phases/07-usable-source-bound-sdk-delivery/07-EXECUTION-RESUMPTION.md).
Named Phase 07 verify-work now reconciles all 23 effective automated acceptance
checks with zero human checks and no unresolved issues; the
[current supplement](workstreams/cpu-bus-diagnostic-sdk-alpha/phases/07-usable-source-bound-sdk-delivery/07-UAT-RECONCILIATION.md)
binds saved evidence to current source bytes. Next is
`$gsd-audit-milestone --ws cpu-bus-diagnostic-sdk-alpha` after the named
workflow/model pause. It reassesses milestone evidence before separate
closeout; neither step ran here. Public v0.2.3 keeps its immutable source/artifact
receipt; local post-release repairs did not republish it.
Archived v0.1 identities and its explicit audit-debt override remain separate.

The completed **First Playable Game** workstream qualified one private Metal Slug X MVS scenario in pinned macOS RetroArch, with movement, firing, scrolling and representative sound plus an original public fixture. Its [requirements](milestones/ws-first-playable-game-2026-10-24/REQUIREMENTS.md) and [state](milestones/ws-first-playable-game-2026-10-24/STATE.md) own that separate scope. It superseded the old interactive-only next outline; the old diagnostic release retains its identity; v0.2.3 publishes sanitized source and public fixtures without commercial media, private captures or new private-scenario qualification. RetroArch remains the frontend until a separate shared host is ready.

### Out of Scope

- Neo Geo CD, Pocket/Pocket Color and a generalized multi-system framework — outside the initial cartridge hardware focus.
- Any GUI or windowed host application owned by an individual core repository — interactive use goes through RetroArch and, later, Playstead or a separate shared host.
- JIT, speculative SIMD, intra-machine threading, rewind, run-ahead and rollback netplay — defer until correctness, complete state and representative profiles justify them.
- Commercial ROM/BIOS distribution and private corpus publication — no established rights; all such inputs and private evidence stay outside Git and public CI.
- Full game support, original BIOS boot, video, audio and durable save/state compatibility in v0.1 — the SDK alpha exposes its exact supported diagnostic subset and reports other capabilities as unsupported.
- Elixir, Phoenix, Ecto, databases, Hex packages, cloud services, networking or telemetry inside the library — unrelated to the selected C library product.
- Universal compatibility, hardware-perfect timing or unmeasured speed/tail-latency claims — require specific evidence and a tested denominator.

## Context

The preparation dossier was produced on 2026-10-01 and is preserved under [preparation/README.md](preparation/README.md). [BRIEF.md](preparation/BRIEF.md) records user intent; [DECISIONS.md](preparation/DECISIONS.md) supplies the dated preparation decision register (`PREP-D-01`–`PREP-D-44`). The dossier is research, not implemented behavior. Current canonical documents supersede its proposed scope where explicitly linked; historical source receipts remain dated. The [Phase 01 owned-core contract](../experiments/owned_cpu/CONTRACT.md) defines the bounded candidate experiment; the separate [Phase 01 verification](workstreams/cpu-bus-diagnostic-sdk-alpha/milestones/v0.1-phases/01-cpu-acceptance-experiment/01-VERIFICATION.md) records its current phase-level admission.

The intended machine has an original board model and audited reusable chips behind private adapters. Preparation identifies process-global state and serializer/timing coupling in candidate engines. A nominal context API or global lock does not prove reentrancy. Phase 01 now supplies bounded acceptance evidence and admits the owned backend for Phase 02 SDK integration; it does not establish a public CPU ABI, original-silicon truth, complete ISA support, or Neo Geo board behavior. Future Z80/YM2610 candidates are inventoried without making their full implementation a prerequisite for a CPU-only alpha.

Each core repository delivers a reusable library, a headless diagnostic runner, and a thin libretro adapter. The host owns files, archives, media discovery, windowing, device audio, input mapping, host pacing and networking. The native core owns deterministic guest time and hardware behavior. It preserves hardware slowdown. AES/MVS, motherboard, region, BIOS, cartridge revision, peripheral and scenario claims are tracked separately. A diagnostic bootstrap is not proof of original BIOS compatibility.

Playstead or a separate shared-host project owns any future multi-core GUI. GlueyNeo's native lifecycle, ownership, buffer, error, and state conventions are a reference for sibling cores; they do not require identical native ABIs or shared framework code. Libretro is the common frontend integration contract.

Playstead's inspected integration currently launches processes; direct Glueyneo FFI is future work. Its historical GBA fixtures and private game are not Neo Geo conformance evidence or public fixtures. Reference emulators inform research, but correlated implementation ancestry cannot establish hardware truth.

Use original permissive diagnostics, audited public vectors and opt-in private local scenarios. Evidence records exact source/input/tool/configuration identities, oracle ancestry, limitations and pass/fail/skipped/unsupported/unknown status. Behavioral sign-offs state whether tests ran during the audit and name their revision and denominator. Pair UBSan with expected-result boundary cases for implemented risky integer operations; do not add exhaustive operand sweeps without a measured need. Measured diagnostic costs do not become gameplay performance claims. Numeric preparation budgets remain hypotheses until calibrated.

OpenGSD identity was **@opengsd/gsd-core 1.14.0** during initialization; Phase 01 gap routing was checked on **1.15.0**, and Phase 03 resumed execution uses installed **1.18.0**. Initialization used the brief's YOLO and automatic-advancement defaults. On 2026-10-01 the user clarified that each named GSD workflow step must pause so they can review the next action and change models. Current mode is interactive, with automatic advancement and the active auto chain disabled. Coarse phases, small reviewable vertical plans, independent subagent work, tracked planning, inherited session model, research, plan checking, verification, validation planning and source grounding remain configured. The current discussion and dependency-decision method is recorded in [METHODOLOGY.md](METHODOLOGY.md); the Phase 01 gap-routing behavior is recorded in [preparation evidence](preparation/2026-10-04-gsd-verification-loop.md).

On 2026-10-16 the user requested a development-process reset after Phase 05's finite observation protocol repeatedly displaced emulator debugging. That protocol is retired. Ordinary in-scope fixes, regressions and deterministic reruns belong inside the authorized development step, bounded by session resources and per-invocation execution limits. Historical observation counts and single-use owner/publication/pin machinery do not authorize or prohibit future development runs. The [current development contract](milestones/ws-first-playable-game-2026-10-24/DEVELOPMENT.md) supersedes those operational rules; historical failures remain evidence. Phase05 was incomplete at that reset and was subsequently accepted on 2026-10-20 through named UAT. Workflow pauses, privacy, independent review, applicable security/CI checks and acceptance/release evidence remain required.

The local repository began with preparation only. The public [szTheory/glueyneo repository](https://github.com/szTheory/glueyneo) was authorized during Phase03 on2026-10-06; only sanitized public history is pushed, never private local refs. On2026-10-25, PROJECT-D-50 approved independent exact-SHA GSD review with protected current-head checks and zero GitHub-account approvals. The first live fork remains deferred/unverified; configured first-time approval and read-only/no-secret safeguards remain required. Protected repair/version PRs passed exact-head review/CI. Effective App scope and post-job revocation were observed; installation-wide grants and actual expiry remain unmeasured. [Unsigned v0.2.1](https://github.com/szTheory/glueyneo/releases/tag/v0.2.1) was published automatically from `fdc241e0f554d61c7a270cad141fd51c2aa2b334` after fresh builds, all3 platform downloaded consumers and content/rights gates passed. All5 anonymous public downloads match the trusted CI manifest; a fresh local offline rebuild and relocated static/shared consumers passed. Partial-draft recovery, native stage/consumer-only reruns and a published-release no-op were observed. The original v0.2.0 draft and all failures remain preserved. Exact evidence is in [03-DELIVERY-RECEIPT.json](workstreams/cpu-bus-diagnostic-sdk-alpha/milestones/v0.1-phases/03-distributable-release-qualification/03-DELIVERY-RECEIPT.json). Final phase hooks and fresh goal verification20/20 are complete. The accepted later local gameplay/audio source remains separate and was not published by this diagnostic SDK release.

## Constraints

- **Language:** C17 owned runtime and C dependencies by default. On 2026-10-07 the user approved a narrow exception for evaluating/admitting the C++14 `ymfm` YM2610 dependency in the `first-playable-game` workstream, behind a private C interface and subject to source/state audit, independent-instance, deterministic timing and build evidence. This does not admit the dependency before those checks or broaden the exception to other engines. C++ may also test public header linkage. On 2026-11-09 the user reaffirmed C as the preference, accepted this one isolated sound dependency, and asked to defer any port. The user considers C++ compiler support broadly mature and is comfortable retaining an isolated best-in-class sound dependency; avoid expanding C++ across owned runtime code. Porting could be substantial, so defer it unless a concrete portability problem makes a replacement worthwhile. If that trigger appears, consider a gradual strangler-style C replacement behind the private C interface. Porting is not a milestone prerequisite. Preserve licenses, provenance and regression evidence if replacing it.
- **Build:** Target-scoped CMake, CTest, Ninja as developer default and small pinned Unity. Use strict C17 on owned targets, private target-scoped warnings, and presets for exercised configurations; do not impose developer flags on consumers or imported dependencies. CMake 3.20 remains the provisional floor; do not raise it to the research report's 3.24 proposal without platform/toolchain evidence. Preset schema version 2 supports configure/build/test presets at 3.20, so presets alone do not require that increase ([CMake 3.20 release notes](https://cmake.org/cmake/help/v3.20/release/3.20.html)).
- **Architecture:** Opaque per-instance state, single execution thread per instance, explicit buffers/ownership/errors/limits and deterministic integer/rational time. Independent instances may run concurrently. No hidden mutable machine globals, compulsory threads, filesystem/environment reads, clocks, secrets or network dependencies.
- **Correctness:** Defined integer behavior, explicit byte order and checked resources. Audit every imported mutable global, callback, lazy initialization, error path and state field. Keep timing precision and unsupported behavior explicit.
- **State:** Public ABI, library releases, snapshots, replay behavior and durable saves have distinct versions/contracts. Host pointers and host-only bookkeeping are not canonical guest state. Do not claim continuation before testing actual restoration and independent instances.
- **Licensing:** MIT original work. Audit imported/generated files and fixtures at immutable revisions, preserve notices and retain redistribution evidence.
- **Delivery:** Branches/PRs, independent review, current-revision required checks, protected green main and qualifying automatic merges/releases under standing user authorization. No bypasses or stale check approvals. Keep one local CI entrypoint in parity with hosted workflows when CI is introduced; stage complete, traceable releases before publication.
- **Privacy/security:** No personal paths, private emails, machine identifiers, private account/repository URLs, credentials, commercial media or private captures in tracked content or release artifacts. Use established public/noreply author identity. Local automation may use ignored .env.local; CI secrets and nonsecret variables stay distinct. Other research repositories are read-only.
- **Cost/clarity:** Small concrete modules, readable control flow and proportionate tests. Whenever CI/CD is active or complete, apply the [efficiency review](METHODOLOGY.md#cicd-efficiency-review): inspect available timings, remove demonstrated duplicate work, and record action or retention rationale. Measure critical path/runner-minutes and bound parallelism; preserve cold paths and all correctness/security/release gates.
- **Planning:** Detail the current deliverable, outline the next milestone and keep the longer horizon revisable. Pause between named GSD steps for user direction and model selection. Apply METHODOLOGY.md to discussion, dependency choices and shift-left verification. Ship a truthful small alpha without allowing automation setup to displace emulation.

Development-process lessons and transfer limits are discoverable through the
[source-linked learning index](LEARNINGS.md).

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| PROJECT-D-01/02: Native embeddable MVS/AES cartridge core first | Focuses hardware and ownership while supporting several hosts | — Pending implementation |
| PROJECT-D-03/04: MIT original board/API plus audited C chip reuse | Reuse may shorten the correctness path without importing an entire emulator architecture | — Phase 01 accepted the owned C17 CPU candidate for the bounded diagnostic subset; full hardware and platform qualification remain open |
| PROJECT-D-06: Per-core libretro adapter and RetroArch macOS qualification after the CPU diagnostic SDK | Provides an early interactive path; GUI ownership stays with RetroArch and the future shared host | ✓ Bounded RetroArch tracer/gameplay scope accepted in the separate First Playable Game archive; broad support remains unqualified |
| PROJECT-D-07–14: C17, CMake/CTest, pinned Unity, offline packages | Familiar portable C integration with explicit consumer evidence | — Exact selected hosted compiler/SDK/OS profiles qualified; broader combinations untested |
| PROJECT-D-15–22: Explicit contexts, deterministic time, normalized media and host-owned I/O | Supports reproducibility, independent instances and FFI integration | — Bounded diagnostic timing/lifecycle validated; broader hardware claims unqualified |
| PROJECT-D-23–25: Separate state/replay/persistence/ABI identities | Avoids false compatibility and lost durable updates | — Public formats deferred beyond v0.1; private CPU continuation audited for bounded admission |
| PROJECT-D-27–33: Source-qualified diagnostics and measurement before optimization | Prevents correlated oracle errors and unsupported performance claims | ✓ Diagnostic and CI baselines recorded at exact identities; gameplay performance remains unqualified |
| PROJECT-D-34–40: Small CI, reviewed PRs, release-please and complete draft publication | Makes frequent delivery repeatable while binding artifacts to tested commits | — Qualified for the bounded SDK at public sourcefdc241e; actual hosted/release evidence retained |
| PROJECT-D-41–44: One current contract and rolling milestones | Preserves provenance without freezing speculative designs | ✓ Applied to v0.1 archival with explicit source-identity override and fresh next-milestone boundary |
| PROJECT-D-45: Shift-left automated acceptance; human handoff only for irreducibly human or external evidence | Removes repeat UAT toil while keeping unknowns honest and CI proportional | — Reaffirmed 2026-10-30 during Phase 06 affected UAT reconciliation (previously in Phase 04/05/07 verification): target zero required human UAT through unit/seam/integration/e2e/smoke evidence; add recurring coverage to existing CI entrypoints when its fault value justifies cost. Close fully machine-covered UAT without summary approval; retain durable dispositions and reopen only affected evidence/criteria or actual regressions. Optional play is feedback; named workflow/model pauses remain. See [METHODOLOGY.md](METHODOLOGY.md#shift-left-verification-and-minimal-human-handoff) |
| PROJECT-D-46: Reconcile current evidence before planning more gap work | Prevents stale reports and status routing from generating unchanged plans; ordinary in-scope debugging does not require another whole-phase audit | — Phase 01 routing workaround remains specific to the demonstrated runtime defect in [preparation evidence](preparation/2026-10-04-gsd-verification-loop.md); refreshed phase verdicts remain required for phase acceptance |
| PROJECT-D-47: Keep candidate receipt disposition separate from phase admission | A frozen experiment receipt can remain unqualified while a fresh whole-phase verifier admits the bounded scope; status routing follows the verifier and canonical planning docs | — Phase 01 passed 10/10; candidate receipt remains unchanged and original-silicon saved PC remains unknown |
| PROJECT-D-48: Permit a bounded C++14 ymfm exception for first-playable-game | The user prioritizes reaching playable sound efficiently and accepts this isolated dependency; retain a private C interface so later replacement can proceed incrementally | — User approved 2026-10-07; admitted 2026-10-12 with Phase 04 for the bounded synthetic YM2610 workload behind the private C interface (source/state, isolation, deterministic timing and static/shared consumer evidence). Representative game sound was accepted separately in archived Phase 07; broader audio remains unqualified. On 2026-11-09 the user reaffirmed C as preferred, accepted this one isolated sound dependency, noted broad C++ compiler support, and deferred a potentially substantial port. Avoid C++ expansion; consider a gradual strangler-style C replacement only if a concrete portability problem appears. No rewrite is a milestone prerequisite |
| PROJECT-D-49: Retire finite observation permissions and restore ordinary bounded development | Emulator defects need a reproducible fix/test/review loop; lifetime run quotas and per-run qualification machinery obstructed that loop | — User-directed reset 2026-10-16; use session resource bounds and the current development contract. Historical results remain unchanged; no new capability or phase acceptance is claimed |
| PROJECT-D-50: Solo-maintainer releases use independent exact-SHA GSD review; live fork trial is a deferred observation | Removes the second-account staffing prerequisite without bypassing strict checks, secret isolation, scoped release authority or artifact verification | — Explicit user approval 2026-10-25. Retain the first-time-contributor approval setting; the first live fork event stays unverified until it exists. No human GitHub approval is required when the current SHA has a passing independent GSD review and protected required checks. |
| PROJECT-D-51: Archive v0.1 using recorded acceptance identities and explicit audit debt | All 27 requirements and release flows are supported; current-tree Phase 01/02 fingerprints remain stale | ⚠ User approved 2026-10-25 after readiness review: `override_closeout`, six disclosed AUD-01–06 dispositions and two stale phase projections; no digest rewrite, current-HEAD qualification or new release. See [closeout](workstreams/cpu-bus-diagnostic-sdk-alpha/milestones/v0.1-CLOSEOUT.md) |

## Evolution

Current project decisions use `PROJECT-D-##`; dated preparation decisions use `PREP-D-##`. Phase 1 context and research use `P01-C-##` and `P01-R-##` respectively.

This document evolves at phase transitions and milestone boundaries.

After each phase transition:
1. Move invalidated requirements to Out of Scope with reasons.
2. Move verified shipped requirements to Validated with phase references.
3. Add newly discovered requirements to Active.
4. Record decisions, evidence and supersession links.
5. Check that What This Is describes the actual current product.

After each milestone:
1. Review every section and confirm the core value still guides the work.
2. Audit exclusions and refresh actual user, evidence and integration context.
3. Reconcile compatibility, baseline and release claims with exact receipts.
4. Update the current milestone, next outline and revisable longer horizon.

---
*Last updated: 2026-10-30 after Phase 07 execution/goal refresh: 13/13 goal, 119/119 regression, all four owners pass. Next: `$gsd-verify-work 07 --ws cpu-bus-diagnostic-sdk-alpha` for affected automated UAT reconciliation. No milestone closeout or shipping started.*
