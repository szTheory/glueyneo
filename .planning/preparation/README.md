# Glueyneo preparation index

**Current entry policy — 2026-10-16:** This directory preserves dated research.
Current scope and routing live in [PROJECT.md](../PROJECT.md) and each active
[workstream](../workstreams/). The former Phase05 development-run permission
process is retired; use its [current development policy](../milestones/ws-first-playable-game-2026-10-24/DEVELOPMENT.md).
Historical initialization and workflow commands below are provenance, not resume
instructions. Apply a historical routing workaround only after reproducing the
same defect in the current runtime.

**Supersession note — 2026-10-01:** OpenGSD initialization promotes active scope into [PROJECT.md](../PROJECT.md), [REQUIREMENTS.md](../REQUIREMENTS.md), [ROADMAP.md](../ROADMAP.md) and [STATE.md](../STATE.md). This directory remains the dated preparation record; the original initialization instructions and proposed sequence below are historical provenance. Initialization does not establish an implemented emulator or measured baseline.

**Supersession note — 2026-10-02:** The owner has clarified that no emulator-core repository will own a GUI or windowed host. Each core repository targets a library, headless diagnostic runner, and thin libretro adapter; RetroArch is the interactive frontend until Playstead or a separate shared host is ready. This supersedes all conditional SDL3-host suggestions in the dated preparation material, including the brief, decision register, quality/CI report, hardware/ecosystem report and roadmap seed. See the current contracts in [PROJECT.md](../PROJECT.md), [REQUIREMENTS.md](../REQUIREMENTS.md), and [ROADMAP.md](../ROADMAP.md); the dated source documents remain unchanged as provenance.

**Supersession note — 2026-10-04:** Phase 01 exposed a stale-negative verification loop. It was initially attributed to installed OpenGSD 1.14.0 based on old preparation notes; the environment had since updated to 1.15.0. The same behavior was reproduced on 1.15.0. The correction and reproduction remain in [the dated diagnosis](2026-10-04-gsd-verification-loop.md). Current [METHODOLOGY.md](../METHODOLOGY.md) limits that workaround to a demonstrated current-runtime routing defect; ordinary in-scope debugging does not require a whole-phase verifier before each iteration.

Research date: **2026-10-01**. Status: preparation ready for initialization; review and dispositions are recorded in [ADVERSARIAL-REVIEW.md](ADVERSARIAL-REVIEW.md). Implementation and OpenGSD initialization remain ahead. Intended reader: a fresh agent or contributor planning the first useful Glueyneo release.

## Start here

Read [BRIEF.md](BRIEF.md), then [DECISIONS.md](DECISIONS.md). The [handoff](OPENGSD-HANDOFF.md) gives the verified command and the [roadmap seed](ROADMAP-SEED.md) proposes small deliverables. These documents distinguish the user's stated goals, adopted planning recommendations, open feasibility questions and absent measurements.

```text
$gsd-new-project --auto @.planning/preparation/BRIEF.md
```

Paste that into a fresh Codex conversation with this project as its working directory. It is a skill invocation. The installed OpenGSD was verified as @opengsd/gsd-core 1.14.0; the handoff explains the configuration and auto-advance behavior.

## Retrieve the evidence for the task

| Question / search terms | Read | Source namespace |
|---|---|---|
| Ordinary ZIP loading, BIOS lookup, Last Blade 2, early playable releases, Playstead, current milestone scope | [ZIP/profile discovery](2026-10-30-zip-profile-discovery.md), [delivery/host discovery](2026-10-30-player-delivery-host-discovery.md), [scope review](2026-10-30-gaming-scope-review.md); current [proposed requirements](../workstreams/cpu-bus-diagnostic-sdk-alpha/REQUIREMENTS.md) and [rolling roadmap](../workstreams/cpu-bus-diagnostic-sdk-alpha/PRODUCT-ROADMAP.md) | 2026-10-30 owner-selected gaming-first direction; source-inspected design recommendations, no new runtime result |
| Current readiness, Muhtari feedback, commercial-game spot checks, README, Playstead, rolling milestones | [2026-10-30 milestone recommendation](2026-10-30-player-first-milestone-recommendation.md) and its three specialist reports | Owner direction, sibling source/receipt inspection, current Glueyneo source; proposal awaiting scope approval |
| Vision, constraints, user authorization, public privacy, first consumer | [Brief](BRIEF.md) | User instruction and synthesis |
| Alternatives, stakeholder lenses, accepted defaults, reopening a choice | [Decision register](DECISIONS.md) | PREP-D-01 through PREP-D-44 |
| 68000, Z80, YM2610, clocks, MVS, AES, video, protection, BIOS, emulator complaints | [Hardware and ecosystem](NEOGEO-HARDWARE-AND-ECOSYSTEM.md) | HW source IDs |
| C17, ABI, allocation, scheduler, CMake, CTest, Unity, state, persistence, FFI | [C core architecture](C-CORE-ARCHITECTURE.md) | C source IDs |
| Playstead, LatticeStripe, ExifCleaner, Lockspire, real past failures, fixture provenance | [Project DNA](PROJECT-DNA.md) | DNA source IDs with repository-relative paths and commit/date snapshots |
| Correctness, corpus, fuzzing, p99.999, benchmarks, CI time, cache, auto-merge, release-please | [Quality performance and CI](QUALITY-PERFORMANCE-AND-CI.md) | Q source IDs |
| Current/next/long-term milestones, feasibility spike, SDK alpha, interactive diagnostic | [Roadmap seed](ROADMAP-SEED.md) | Proposed sequence, no completion claims |
| OpenGSD identity, command syntax, config defaults, preserving preparation | [OpenGSD handoff](OPENGSD-HANDOFF.md) | GSD source IDs and local runtime hashes |
| Stale phase verdicts, repeated `--gaps` plans, verifier/status routing | [GSD verification-loop diagnosis](2026-10-04-gsd-verification-loop.md) | Reproduced on installed OpenGSD 1.15.0; active rule is PROJECT-D-46 / METHODOLOGY.md |
| Contradictions, evidence gaps, unresolved gates, cold-reader findings | [Adversarial review](ADVERSARIAL-REVIEW.md) | Review findings and dispositions |

Use headings and stable IDs as retrieval keys. Read the applicable domain report rather than loading every file into every agent. Follow its source ledger for claim provenance. The root [AGENTS.md](../../AGENTS.md) contains concise durable working rules; future canonical project docs govern implemented behavior.

The [validation receipt](VALIDATION.md) records the scope and limits of the final document checks.

## Source and knowledge policy

Prefer original hardware/vendor documents and direct measurements. Use maintained emulator source and issue trackers as primary evidence about those implementations, not automatic proof of the physical machine. Community hardware research is valuable but must retain its experimental limits. User reports show symptoms and priorities; they are not a representative market survey or controlled benchmark.

For each material fact retain the exact URL or repository-relative path, revision where available, access/inspection date, claim supported and caveat. Moving URLs remain discovery references until pinned for implementation. Source dates and access dates have different meanings. Preserve licensing of copied material; the reports mostly paraphrase findings and link to sources rather than archive entire manuals.

For each recommendation retain the practical alternative, benefit/cost, failure mode, evidence and trigger for revisiting it. Unsupported guesses are hypotheses. For each result retain workload/input identity, tool/build identity, command, actual outcome and its limits. A repeated claim in several reports is not independent evidence.

Do not silently rewrite the historical record when a recommendation is superseded. Add a short dated supersession link and put the current contract in the canonical owning document. Avoid duplicating volatile version/support tables across instructions, README and planning. Compile examples and validate important seams rather than freeze incidental prose.

## Preparation scope and limits

Research used three parallel specialist investigations—hardware/ecosystem, portable C/core design, and local project DNA—plus primary CI/performance/OpenGSD research and an independent adversarial pass. Local inspection sampled active projects and selected history; it did not audit every evolutionary decision or re-run their CI. Local repositories were read-only.

No emulator code, game/BIOS downloads, timing benchmarks, hardware capture, GitHub repository creation, releases or GSD initialization were performed. The package contains actionable recommendations and a plan to generate those forms of evidence. Reports identify dependency reentrancy, test-asset rights, timing uncertainties and account-dependent release setup as explicit future gates.

Public preparation excludes private machine/account details, secrets and proprietary inputs. Keep local ROMs, BIOS, save states, private captures and automation credentials outside tracked content. The index intentionally uses repository labels rather than personal remote URLs.
