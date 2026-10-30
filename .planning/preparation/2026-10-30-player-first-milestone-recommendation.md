# Player-first milestone recommendation — 2026-10-30

**Superseded direction:** subsequent owner feedback selected ordinary ZIP/BIOS
gaming and Last Blade 2 explicitly. The supplied folder is now recorded
privately. Current proposed scope lives in the workstream
[requirements](../workstreams/cpu-bus-diagnostic-sdk-alpha/REQUIREMENTS.md) and
[rolling roadmap](../workstreams/cpu-bus-diagnostic-sdk-alpha/PRODUCT-ROADMAP.md).
The original recommendation and validation below are retained as dated
provenance, not current absent-folder/approval routing.

Status: researched proposal within `$gsd-new-milestone --ws cpu-bus-diagnostic-sdk-alpha`.
The user has selected the direction for investigation; the milestone summary,
requirements and execution roadmap have not yet been approved. No new milestone
or phase is allocated. This record does not qualify an emulator build.

## User direction

The owner wants to try commercial Neo Geo games in RetroArch, give brief ordinary
feedback about what works, understand current readiness, and use those results to
scope development toward Playstead. They will prepare a private media folder;
no folder was supplied or searched in this investigation. They asked for recent
Muhtari feedback and lessons, including README usability and rolling milestones,
with parallel research, primary sources, relevant specialist perspectives and an
adversarial synthesis. Small, flat dependencies remain the preference.

This makes playing games and removing setup friction the product priority.
Machine-covered acceptance stays automated; voluntary play feedback is useful
additional evidence and does not create recurring manual UAT.

## Where Glueyneo stands

- v0.1 diagnostic SDK and v0.2 continuation/durable-save milestones are archived.
  The separate First Playable Game workstream also completed; do not recreate it
  as pending work. The scoped [ledger](../workstreams/cpu-bus-diagnostic-sdk-alpha/MILESTONES.md)
  and [state](../workstreams/cpu-bus-diagnostic-sdk-alpha/STATE.md) own current routing.
- Accepted commercial play is the selected Metal Slug X first-character Mission 1
  opening segment, with controls, scrolling/composition and representative sound
  in the recorded RetroArch configuration. It is a useful starting point for
  voluntary play, without establishing the complete title or a compatible library.
- The current source admits one commercial MVS profile with fixed role sizes.
  Its selected importer identifies the expected game/BIOS members. The libretro
  content path consumes GNFX/GNMV containers; ordinary game ZIPs and `.neo` are
  not directly supported. A generic folder cannot yet be treated as playable.
- Native continuation, durable SRAM and actual RetroArch state/save policies
  already exist for their accepted bounded scopes. Do not repeat Muhtari's
  proposed state work or replace these contracts to imitate its milestone order.
- The public SDK v0.2.3 and later local checkout have distinct source identities.
  The root README still introduces the older diagnostic SDK and needs a truthful
  player entry point. A local core, downloaded package and accepted historical
  capture must never be presented as the same tested artifact without evidence.

Detailed source references and limitations: [readiness report](2026-10-30-commercial-spotcheck-readiness.md).

## Muhtari lessons worth receiving

| Finding | Apply here | Transfer limit |
|---|---|---|
| Owner's successful voluntary play revealed a useful product direction while its formal library ledger remained mostly unknown | Welcome short game-specific feedback; record what was actually tried and turn reproducible faults into regressions | A play report does not qualify an entire game, library, speed or hardware fidelity |
| README starts with downloading, loading and controls; build/maintainer material lives deeper | Give Glueyneo a short player-first entry, honest current status and separate developer links | Do not copy Muhtari cartridge/BIOS instructions or claim current Neo Geo ZIP support |
| Local core/seam suites passed while actual packaged RetroArch input remained unresolved | Check the exact installed core, ordinary input path, picture/sound and lifecycle; preserve failures | Its live-test halt is not a Glueyneo halt; do not import finite attempts, deadlines or permission counters |
| Playstead quick route and one-app hosting have different owners and proofs | Deliver core-side contracts/artifacts and a source-bound handoff; require actual consumer launch/return evidence for integration acceptance | A handoff, harness or direct RetroArch pass alone is not a Playstead pass |
| Rolling horizons preserve direction without committing every future feature | Maintain current accepted scope, preferred next scope, alternatives and evidence that would change their order | Muhtari's browser/state priorities and version numbers do not decide Glueyneo's priorities |

See [player/feedback research](2026-10-30-muhtari-player-lessons.md) and
[integration/roadmap research](2026-10-30-muhtari-integration-lessons.md) for
exact sibling revisions, source paths, mutable-tree caveats and historical receipts.
Sibling source was inspected read-only; no sibling results were reproduced here.

## Decision synthesis

| Decision and relevant lenses | Recommendation | Strongest alternative / cost / revisit trigger |
|---|---|---|
| Product sequence: player, emulator, host integrator | Make useful commercial-game spot-checking the next milestone, with a clear current-title happy path early | Full Playstead integration first would expose host issues but entangle loader/core/host faults; promote if actual host integration becomes the immediate requirement |
| Loading: arcade media, safety, usability, licensing | Inspect the supplied folder privately, distinguish layout/BIOS/profile failures, then choose the smallest useful set of profiles; keep normalization outside the deterministic core | Direct ZIP loading is convenient but adds parser/decompression and set-resolution obligations; select format support only after inventory rather than promising every archive layout |
| Compatibility: CPU/video/audio, QA, accuracy | Expand from demonstrated failures and distinct board needs; preserve unsupported/unknown outcomes and the selected-title baseline | An all-library campaign gives broad accounting but many uninformative failures and unbounded repairs at this stage; reconsider after representative profiles work |
| User feedback: player, QA, privacy | Accept plain reports such as “boots, controls work, music crackles”; collect build/media identity and bounded diagnostics automatically where possible, locally | Mandatory per-game forms or capture labeling would increase burden without guaranteeing fidelity; add fields only when they change a diagnosis |
| README: player, documentation, delivery | Lead with what can be played today, exact install/load/controls, BIOS/content requirements, save/state distinction and next link; retain runnable developer commands in their owning guide | A documentation-only milestone fixes discovery but not loading; include docs alongside the path they describe and test executable instructions |
| Playstead: architecture, lifecycle, devices, product | Prepare a narrow core-side handoff for an external RetroArch path first; Playstead owns installer/cache, focus, controllers, windows, device pacing and return-to-library | A Playstead-owned native libretro host may improve one-app play/Continue but is a separate host project decision and validation effort; no Playstead edits are authorized here |
| Saves/Continue: state, persistence, safety | Reuse accepted GNST/native save/raw SRAM/frontend policies and document which host operation provides which promise | State-file existence or a recent-play shelf does not establish exact Continue or safe durable progress; test the actual chosen host flow |
| Performance: emulation timing, host scheduling, maintainability | Use optimized play builds; investigate reported stutter with quiet/loaded measurements that separate guest slowdown, core cost and host pacing | QoS, realtime priority, threading or dependency changes without a measured cause can obscure the problem; defer them until the retained pacing seed is triggered |
| Dependencies: C ownership, supply chain, portability | Reuse existing parsers/host facilities first; compare a small local or audited permissive copy with a dependency using actual correctness and update cost | A decompressor or other dependency can be justified if the selected media workflow needs it; no dependency is selected by this research |

## Proposed milestone summary for approval

**Planning v0.3 — Commercial-game spot-checking and host readiness.** This is a
planning name/version proposal, independent of public package versioning.

**Goal:** Make it straightforward to try the supported Neo Geo content in
RetroArch, learn from a small selection of the owner's commercial games, repair
the selected compatibility gaps, and leave clear documentation and a usable
core-side Playstead handoff.

Proposed delivery order, to turn into requirements and phases after approval:

1. **Easy first play and private media inventory.** Establish the actual optimized
   core/artifact, a clean reversible launch route, controls and save locations.
   Restore the existing selected-title happy path before widening profiles.
   Inspect the supplied folder read-only, report recognized/missing/unsupported
   layouts and choose a bounded initial cohort during phase discussion. A small
   local launcher/normalizer may help; no new GUI belongs in the core repository.
2. **Evidence-led compatibility and feedback loop.** Add the chosen loading/profile
   capabilities and in-scope CPU/board/video/audio fixes from real failures.
   Preserve rejection behavior, instance isolation and continuation/save regressions.
   Produce actionable per-title outcomes and accept brief voluntary play feedback.
   Choose exact titles and acceptance scope from the inventory, rather than
   promising an arbitrary number of titles or universal MVS/AES support now.
   Prove generalization with at least one additional ordinary board/profile,
   selected after inventory; accepting different bytes through the MSX profile
   or padding them to its role sizes does not establish another title works.
3. **Player documentation, delivery and core-side host readiness.** Keep the README
   useful from the first playable slice, finish the tested install/load/recovery
   guide, reconcile artifact metadata with its real identity, and provide a
   Playstead handoff with explicit host obligations and unresolved consumer work.
   Actual Playstead changes and acceptance require the separate consumer project.

Exclusions: entire-library qualification, full-game completion claims, a GUI in
Glueyneo, native Playstead-host implementation, broad platform qualification,
speculative threading/QoS work, a state-system rewrite and redistribution of
commercial game/BIOS inputs. A selected game's required hardware work may enter
the bounded cohort; large unrelated protection/raster/peripheral families remain
later candidates rather than silent additions.

## Proposed rolling horizons

| Horizon | Direction | Promotion / reorder trigger |
|---|---|---|
| Current completed baseline | Diagnostic SDK; bounded playable scene; continuation, durable saves and source-bound delivery | Retain accepted identities and limitations |
| Immediate candidate | v0.3 spot-check workflow, selected commercial cohort, README and core-side Playstead handoff | Owner approves milestone summary, then requirements and roadmap |
| Next preferred | A real Playstead consumer route using the readiness contracts and exact artifacts | Core happy path is usable; separately authorize consumer work and verify actual launch, controls, save/load and return |
| Competing next | More compatible titles/board families or measured pacing fixes | Supplied games reveal a concrete blocker that matters more than host integration |
| Later | Broader MVS/AES/protection/raster/audio/peripheral accuracy and additional host/platform evidence | Prioritize reproducible played-title failures and independent oracles |
| Longer term | Integrated one-app play/Continue, representative performance/energy work and broader portable hosts | Host requirements, measured workloads and explicit scope justify the cost |

After approval, put rolling horizons in a single workstream-owned
`PRODUCT-ROADMAP.md`, linked from its execution roadmap. Refresh at every milestone
start/close and when player evidence changes priority; retain rationale,
alternatives, unknowns and promotion triggers. Snapshot it with milestone history.
Do not duplicate detailed future phases or equate planning and package versions.

## External primary-source checks

Inspected 2026-10-30. These explain ecosystem constraints, not Glueyneo support:

- [MAME: About ROMs and Sets](https://docs.mamedev.org/usingmame/aboutromsets.html),
  documentation labelled 0.289: arcade content may involve parent/clone layouts,
  split/merged sets and a separate Neo Geo BIOS set. This supports preflight and
  useful missing-content errors; no MAME implementation or compatibility is copied.
- [Libretro: Getting Started with Arcade Emulation](https://docs.libretro.com/guides/arcade-getting-started/):
  arcade cores expect their particular supported ROM sets. A working file in
  another core is useful input context, without proving Glueyneo should accept it.
  Moving documentation must be rechecked/pinned for implementation decisions.

## Open repository work and scope of this investigation

Read-only connected GitHub triage found no open issues and one open historical
[PR #2](https://github.com/szTheory/glueyneo/pull/2), “bind hosted MVS qualification
receipt,” created 2026-10-09. Metadata reports it open, unmerged and nonmergeable;
its old selected-game blocker predates later accepted local evidence. Retain it
as separate public-history cleanup for shipping, with exact-head review if ever
revived. Do not merge it, close it or treat it as current gameplay truth here.

No emulator, frontend, commercial media, benchmarks, sanitizer, hosted CI or
release campaign ran in this investigation. Current capability statements above
are source inspection plus prior accepted evidence. New research is limited to
Muhtari/Glueyneo local documents/source and the cited primary documentation.
No change was made to Muhtari or Playstead. Research stops here because further
enumeration would not select the owner's desired milestone scope or reveal the
not-yet-supplied media layout.

## Resume

Continue `$gsd-new-milestone --ws cpu-bus-diagnostic-sdk-alpha` with the proposed
summary above: ask whether to adopt it or adjust it. The next scope decision is
whether commercial-game playtesting and core-side Playstead readiness are the
milestone, leaving actual Playstead implementation to its separate project.
Once approved, gather/confirm testable requirements, create the execution roadmap
continuing after Phase 07, and preserve the normal discussion/planning/execution
boundaries. This research is not approval to start those later steps.

## Validation and handoff evidence

- Document readback checked the four research/proposal reports and the three
  changed methodology/index/state documents. A Python check resolved 19 local
  Markdown targets (including cited line targets), checked nonempty complete
  files and trailing whitespace, and reported no errors. Existing unrelated
  historical links were not included in the changed-link check.
- The existing `tools.public_content.scan_tree` ran only on these seven files:
  zero content findings. This is a limited source-document check, not a full
  repository/history, rights, archive or publication clearance.
- Independent player/evidence review found no actionable issue in the four
  reports. A separate integration/handoff review found this validation section
  missing; it was added before handoff. It found no other actionable issue.
- Installed `@opengsd/gsd-core` identity is 1.19.0. Its read-only
  `query init.new-milestone --ws=cpu-bus-diagnostic-sdk-alpha` resolves the scoped
  state/roadmap/ledger with zero active phase directories and the shared-project
  milestone-write guard excluded. The scoped ledger owns v0.2 completion;
  the helper's null latest-completed field is the previously recorded root-ledger
  limitation. No milestone-switch/archive/phase mutation was invoked.
- Only the seven named documents belong to this research change. Existing user
  config/preparation edits, root HANDOFF deletion and untracked older sibling
  notes/checkpoints remain outside it. No public push, PR mutation or release.

The complete next-scope decision is saved here and in current scoped STATE.
Context can be cleared in this checkout after these documents are saved; resume
with the exact command above. No new runtime evidence depends on ignored build
outputs from this investigation. Older acceptance still depends on the local
evidence retained by its separate closeout; do not delete or relabel it.
