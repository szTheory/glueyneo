# Gaming-first scope review — 2026-10-30

Status: independent proposal for the approved gaming-first direction; no canonical requirements, phase allocation, runtime change or new acceptance. Start future numbering after archived Phase 07. This task ran no game, frontend, inventory scan, build or hosted campaign.

## Evidence and changed priority

The owner now prioritizes loading their game ZIPs and discovering BIOS files in RetroArch, then Playstead. The Last Blade 2 is an explicit personal target, not an interchangeable example. This steering supersedes the earlier recommendation's “folder not supplied” and approval-pending assumptions. The new private feedback receipt records a failed Last Blade 2 load in RetroArch and a readable candidate ZIP directory; payload integrity and actual launched core identity were not captured. It does **not** establish corrupt content, missing BIOS, an emulation defect, or a completed gameplay attempt.

Evidence read on 2026-10-30:

| Source | Identity / use |
|---|---|
| `src/libretro/libretro_core.c:513`, `:555`; `include/glueyneo/glueyneo.h:30`; `tools/mvs/mvs_import.c` | Inspected source HEAD `689d2e480bd5a5da084e2f8c744c34f4eeaf7754`: `bin\|gnmv`, in-memory frontend loading, explicit MSX profile and separate importer. ZIP acceptance and another title's machine support are separate changes. |
| [Readiness report](2026-10-30-commercial-spotcheck-readiness.md) | Earlier source `fe822b5cc4a938c9ecff6ded45203b775c880db4`; fixed region extents, selected import/protection, CPU/input/render/audio limits and inherited acceptance. No new hardware claims are inferred. |
| [Release/player check](2026-10-30-release-player-path-check.md) | Public v0.2.3 at `d030ad1125610fb80ed829bdb3157e589289b53b`; downloaded core metadata was checked, no game session. Existing CI/CD works within its recorded scope; player installation is a separate consumer seam. |
| [Muhtari player lessons](2026-10-30-muhtari-player-lessons.md), [integration lessons](2026-10-30-muhtari-integration-lessons.md) | Sibling `a0834db21b2b22f30d2147458aeec27df6ae1530`: brief voluntary feedback, short tested onboarding, actual-host proof and separate directional horizons. Atari formats, policies and budgets do not transfer. |
| Scoped `STATE.md`, `ROADMAP.md`, `milestones/v0.2-CLOSEOUT.md` under `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/` | Current routing: Phases 04–07 archived; existing continuation/SRAM/frontend policies remain accepted only at their recorded identities/scopes. |
| `.planning/METHODOLOGY.md`; private ignored feedback receipt | Standing bounded ordinary development and workflow boundaries; supplied title/load observation and metadata-only inspection. Private location/content identities are deliberately omitted here. |

These are inspected implementation and historical receipts, not fresh runtime qualification. External architecture facts remain owned by the upstream research accompanying this milestone; no new decryption/protection claim about Last Blade 2 is made here.

## The smallest coherent outcome

**Recommended goal:** install the right core, select a supported ordinary game ZIP in RetroArch, resolve its supported BIOS from a documented location, and reach useful interactive play with sound and recoverable progress. Include Last Blade 2 explicitly; retain the accepted Metal Slug X scene as a regression anchor. Explain other unsupported sets without pretending an archive menu creates compatibility.

| Candidate | Benefit | Why it is insufficient alone |
|---|---|---|
| ZIP ingestion and BIOS discovery only | Removes conversion/setup toil; makes the ordinary Load Content flow possible. | The current MSX machine cannot become Last Blade 2 merely by finding its chips. A truthful unsupported error improves diagnosis but does not satisfy the owner's gaming goal. |
| Last Blade 2 profile without player delivery | Proves real compatibility expansion; tests variable media layout and actual board behavior. | An internal normalized bundle and development harness still leave the user with the failed ZIP flow. |
| Release/install polish only | Ensures the user runs the intended build; reuses existing releases. | A correctly installed core still rejects unsupported input and profiles. |

Combine these as vertical slices. Do not build a collection workbench, compatibility catalogue, launcher framework or new download service first. A small host-side normalization module shared by importer and libretro can be justified; archive, filesystem and firmware discovery stay outside the deterministic native core. The exact reuse/dependency choice belongs to phase design after targeted upstream/source research.

## Proposed requirements

These are candidate acceptance statements, not allocated canonical IDs.

1. **Ordinary ZIP launch:** a player chooses an explicitly supported game ZIP through RetroArch Load Content; the adapter resolves its required roles and invokes an admitted native profile without a manual GNMV conversion step. Existing GNMV/public-fixture routes remain valid. Configure archive handoff so the adapter receives the whole multi-member archive rather than a frontend-selected single member. Claim only the selected archive/set layouts.
2. **BIOS discovery:** the adapter uses RetroArch's documented system-directory seam and a clear configured fallback only if needed. It selects supported BIOS/board files by validated identity and role, distinguishes missing from incompatible, and never silently substitutes a different platform/revision. No disk-wide search, firmware download or redistribution. Exact supported filename/layout policy is a design decision, not a promise of arbitrary BIOS compatibility.
3. **Real Last Blade 2 play:** admit the supplied target's exact supported set/board configuration, implement required variable extents/dispatch and in-scope CPU/video/audio behavior, and demonstrate title-to-player-selection-to-active-fight progress with delivered controls and representative sound in actual RetroArch. Choose precise transitions during discussion from source/media evidence; “loads” or a still title frame is insufficient. Preserve the MSX baseline; do not pad other content into its profile or apply its protection indiscriminately.
4. **Safe progress and identities:** preserve existing failed-load/import atomicity, instance isolation and save/state regressions. Bind new profile/content/firmware/configuration identities to continuation compatibility; stale/wrong-game states must reject without mutation. Demonstrate the supported save/load operation and fresh-process durable progress where that capability is advertised. Distinguish historical-state SRAM from preserve-current SRAM and raw frontend saves from native receipt ownership; no state rewrite or universal Continue claim.
5. **Practical failure and feedback:** show an actionable load/runtime message with a useful remedy for missing BIOS, wrong set/layout, malformed archive, unsupported profile and first runtime fault. Capture exact core/configuration identity locally without asking the owner to fill out forms. Brief play reports remain optional; reproduce faults and add public synthetic regressions where possible. Private media, captures, saves and raw diagnostics remain private.
6. **Usable delivery:** the downloaded player artifact installs into the intended existing RetroArch and follows the same ZIP/BIOS route. Include required core metadata, honest version/source identity, controls, save locations and recovery instructions. Keep the README short and usable from the first slice. Reuse release/download checks; test the actual player path rather than rebuilding CI/CD or claiming it passed from dynamic-link metadata alone.
7. **Core-side Playstead readiness:** document supported content, immutable artifact identities, errors, input, lifecycle and progress obligations from the working route. Actual Playstead installer/adapter/UI changes and paired consumer acceptance remain separately owned follow-on work.

## Proposed phase ordering and honest success

**08 — ZIP/BIOS first play:** direct archive handoff, bounded reuse of normalization, BIOS discovery, visible errors and a current optimized player artifact. Integrate brief installation/control docs immediately. Prove an actual existing supported-title path when matching media is available, using public synthetic archive/fault fixtures for recurring checks. Do not report an unsupported Last Blade 2 result as “first play complete.” If no supported baseline is available, name that limitation and arrange the target compatibility slice without inventing a new permission gate or repeatedly running the same rejected ZIP.

**09 — Last Blade 2 compatibility and progress:** explicit new machine profile/board behavior, required runtime repairs, active-fight input/sound and supported progress operations. Use first-fault native reproducers before repeated GUI attempts. Profile changes must carry correct continuation/save compatibility treatment. The exact target's integrity/layout is checked before emulation; a different supplied revision does not silently inherit the result.

**10 — Downloaded player delivery and Playstead handoff:** close the source-to-release-to-install-to-ZIP consumer path, reconcile metadata/docs, retain earlier runtime regressions and finish the core-side handoff. Do not postpone useful local play until this phase, and do not rerun unchanged historical campaigns simply because a new report is needed.

Specify a finite representative gameplay route, expected semantic checkpoints and per-invocation guest/output bounds during phase design. Record actual duration/progress and host configuration. Complete work within session time/resources, iterating focused repairs normally; no lifetime attempt quota or full-game completion promise. An agent-owned scripted route establishes repeatability; voluntary longer owner play supplies additional usability evidence. Neither substitutes for the other, and quiet versus loaded performance is investigated only if an observed symptom affects usability.

## Adversarial synthesis and horizons

Reject scope that produces elaborate accounting while the same ZIP still cannot play. Conversely, reject accepting arbitrary archive bytes through MSX merely to make the menu look successful. No browser/WASM/TAS, generalized replay tools, shared persistence framework, dependency rewrite, broad AES/protection family or entire-library gate is needed for this milestone.

Maintain one directional roadmap alongside the workstream's execution roadmap: **Immediate:** ZIP/BIOS and Last Blade 2 play; **Next:** real Playstead launch/input/progress/return using exact artifacts; **alternative next:** a concrete newly encountered game or pacing blocker; **Mid/Long:** broader evidence-led accuracy, compatibility and integrated host experience. Reorder on actual player findings, refresh at milestone start/close, and keep future horizons explicitly unapproved. This advances the approved direction without changing canonical state or starting discussion, implementation, shipping or another project here.
