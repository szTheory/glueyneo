# Phase 08: ZIP and BIOS first play - Context

**Gathered:** 2026-10-31
**Status:** Strategy review decisions captured. Phase 08 remains incomplete.
Plans 08-01–08-05 and 08-07–08-15 have summaries; Task 08-06-02 remains
incomplete. This discussion started no runtime campaign. Reconcile the existing
plans with `$gsd-plan-phase 08 --ws cpu-bus-diagnostic-sdk-alpha` before another
execution attempt.

<domain>
## Phase Boundary

Make normal RetroArch Load Content accept the selected Metal Slug X ZIP,
resolve and validate the admitted MVS firmware, and preserve the accepted
opening scene's controls, composition/scrolling and representative sound.
Provide recoverable errors, matching installable core metadata and short
first-play instructions. Own LOAD-01, LOAD-03, LOAD-04, PLAY-01, DEL-07 and
DOC-04 under the approved requirements and roadmap.

Phase 09 owns genuine Last Blade 2 runtime/match/progress and final acceptance
of both games' layouts. Phase 08 still has to handle the selected MSX layout;
that cannot be deferred to Phase 09. Phase 10 owns complete downloaded-byte
player-route proof and the Playstead provider handoff. Useful Phase 08 delivery
does not wait for those phases, but publication remains a separately invoked
shipping step. No new GUI, whole-collection support or broader hardware claim.
</domain>

<decisions>
## Implementation Decisions

The user selected all relevant areas and explicitly delegated synthesis and
application of coherent recommendations after role-based research and an
adversarial pass. These are delegated discussion decisions, not fabricated
individual interview answers. Apply the existing methodology and preference
for small, flat dependency trees. No automatic workflow advancement was enabled.

### Shared archive normalization and dependencies

- **D8-01:** Extract the useful bounded C archive/selected-media logic from
  `tools/mvs/mvs_import.c` into a small host-side component shared by the CLI
  importer and libretro adapter. Reuse the already pinned zlib inflater/CRC
  subset and existing hashing/transforms. Keep source tables, memory parsing
  and normalization separate from file discovery and CLI output. Link archive
  support into its consumers, not the deterministic native runtime. The native
  loader continues to accept validated caller-owned region descriptions and
  own its copies. No new archive library, system-zlib requirement, subprocess
  unzip tool, on-disk extraction or general plugin/framework is justified.
- **D8-02:** Retain bounded ZIP32 stored/DEFLATE support and explicit refusals
  for ZIP64, encryption, multi-disk, unsupported methods, descriptors and other
  unsupported features. Validate the entire container's local/central records,
  arithmetic, extra fields, names, end records and nonoverlapping extents before
  selection. Keep duplicate names and ambiguous interpretations explicit
  rejections. Preserve legitimate DEFLATE hint handling. A refusal is a
  supported-subset decision, not a claim that the ZIP standard forbids a feature.
  Add a feature only if the selected layout actually requires it and bounded
  evidence justifies it; do not quietly broaden the parser to accept a sample.
  Planning preflight should inspect the selected ZIP's structure without
  decompressing commercial members. If bit-3 data descriptors are needed,
  support the bounded signed/unsigned forms with central/descriptor consistency,
  exact extents and overlap tests before admitting that layout. Their absence
  permits keeping the current named refusal.
- **D8-03:** Start from current entry, archive, aggregate expanded/input and
  output limits; do not remove ceilings. During planning account separately
  for selected output, extras, scratch, compressed bytes, native owned media,
  decode buffers and any prior live instance during replacement. Check sizes
  before allocation and during decompression, require complete stream/input
  consumption and exact output size, and clean up every failure. Keep work
  bounded by actual bytes, entries and candidate attempts, with host test
  timeouts as additional protection. Audit mutable globals, zlib initialization
  and independent calls; a shared helper does not establish reentrancy by name.

### Set recognition, aliases and stable identity

- **D8-04:** Separate structural ZIP validation from set membership. Use pinned
  public metadata to identify one complete admitted MSX profile. Names and
  central-directory sizes/CRC are candidate hints; verify decompressed length,
  CRC and pinned payload digest before transformation. Support the selected
  layout's renamed members and unambiguous extra revisions without archive
  renaming/rebuilding. No filename-only, size-only, CRC-only or first-match
  admission. SHA-1 here is established metadata matching, not authenticity or
  a new security trust mechanism.
- **D8-05:** Require a unique normalized role image and complete admitted profile.
  Do not break ties using ZIP order or the game's basename. Duplicate names,
  overlapping members, conflicting role candidates and multiple distinct
  viable normalized images reject with a useful ambiguity reason. Distinct-name
  aliases may collapse only after full identity validation and byte-for-byte
  equality of the resulting role bytes; duplicate raw names still reject.
  Irrelevant safe
  flat members may remain only under bounded validation; retain the existing
  decompression/CRC validation of ignored extras. Do not introduce universal
  clone/parent resolution, recursive search or collection indexing. If the
  exact MSX input needs a parent, investigate a fixed metadata-declared lookup
  with aggregate limits rather than silently widening search.
- **D8-06:** Equivalent source bytes must normalize to the same admitted native
  media identity regardless of archive basename, member order, compression or
  supported aliases. Keep game/BIOS/configuration identity distinct from ZIP
  storage identity, release source and artifact digest. Preserve existing MSX,
  GNFX/GNMV, state, replay, SRAM and ABI contracts. Do not bump an unrelated
  compatibility identity, rewrite old snapshots or disable serialization to
  conceal a loading change. Compare normalized output against the established
  importer path and test continuation across equivalent packaging.

### Whole-archive frontend handoff and BIOS precedence

- **D8-07:** Advertise ZIP only with whole-archive handoff implemented:
  `block_extract=true`, ZIP path loading, and bounded host reads. Prefer global
  `need_fullpath=true` with negotiated per-extension memory overrides for the
  existing `bin|gnmv` routes in `retro_set_environment`. If overrides are
  unsupported, use the tested bounded fullpath reader for those formats too;
  retain memory loading where legitimately supplied. Do not use invalid
  data/size fields in fullpath mode or require a path in negotiated memory mode.
  Own any needed bytes through native admission, then release temporary input.
  Prefer supported frontend VFS with a deliberate tested local-file fallback;
  no new filesystem abstraction dependency. Do not assume metadata extension
  lists alone control archive extraction.
- **D8-08:** For ordinary game ZIPs, look for exactly the documented board
  archive `neogeo.zip` first in the frontend system directory, then in the real
  content parent when that location is available. A null/empty/unavailable
  system directory or absent candidate permits the next location; an existing
  unreadable, malformed, incomplete or incompatible system candidate stops
  with its remedy. Never silently shadow that error with an adjacent copy.
  Do not combine members from different BIOS archives. Deduplicate identical
  candidate locations, bound paths/reads, and derive the content parent from
  actual content information, not deprecated GET_CONTENT_DIRECTORY/core-assets
  semantics, CWD, archive-member names or a disk-wide search.
- **D8-09:** Retain the admitted Europe MVS firmware and board-data choices.
  The ZIP happy path for the accepted scene requires validated main BIOS,
  `sm1.sm1` audio BIOS and `000-lo.lo` zoom data. Distinguish missing roles
  from wrong length/identity and unsupported alternate firmware. Do not silently
  select UniBIOS/AES, replace SM1 with M1, synthesize firmware/tables or download
  inputs. Legacy normalized formats keep their documented contracts; their
  narrower behavior is not sound-ready ZIP acceptance.
- **D8-10:** The earlier supplied-board-archive note said SM1 was missing and
  its other payloads were unverified. That uncertainty is superseded for the
  established MSX baseline: the current scoped state records the exact accepted
  input pair with the pinned main BIOS, SM1 and zoom roles. Revalidate those
  exact bytes through the new ZIP/BIOS route; do not infer validity for another
  archive, substitute another BIOS/title, or search a collection. An older
  GNMV run can supply a comparison/sound reference, never close new ZIP
  normalization, discovery or actual ZIP-path acceptance. If the established
  inputs are unavailable, continue independent public work and leave the
  affected private claim blocked. Do not downgrade acceptance or repeat an
  unchanged failed campaign.

### Errors, lifecycle and player progress

- **D8-11:** Use a small stable error taxonomy shared by CLI and adapter, with
  bounded cause/role information and fixed actionable player messages. Preserve
  published CLI exit values; append rather than renumber where new reasons
  are needed. Distinguish malformed/unsupported/oversized archives, corruption,
  incomplete/unknown/ambiguous set, missing/incompatible firmware, host read or
  allocation failure and first unsupported runtime event. Report through
  supported frontend notification interfaces with logging fallback, and verify
  the pinned RetroArch actually presents a useful load failure. Messages must
  not print private paths, payload bytes, archive-controlled strings or local
  content hashes. Preserve useful detailed private diagnostic evidence locally.
- **D8-12:** Rejected native replacement must preserve the previous usable
  machine, SRAM, pointers/receipt ownership and subsequent behavior. Libretro
  may already have unloaded a prior instance; do not promise to resurrect it.
  A failed frontend load must clean temporary state and permit a subsequent
  valid load. Never modify input archives, existing save/state files or save
  directories while probing/rejecting media. Runtime faults get one useful
  first-fault indication, bounded diagnostics and the established safe fault
  behavior rather than message spam, silent fake frames or automatic retries.
- **D8-13:** Keep existing historical-SRAM versus preserve-current-SRAM
  frontend policies and native receipt ownership distinct. Test failure recovery
  with isolated progress directories and sentinel saves; avoid using personal
  progress as test scratch. Explain that renaming a content archive can change
  RetroArch's filename-based progress association even when native media
  identity is unchanged. No save migration, new durable format or universal
  game-save promise follows from ZIP convenience.

### Player delivery and first-play documentation

- **D8-14:** Make a small player archive containing the optimized platform core,
  matching `glueyneo_libretro.info`, concise installation/first-play guidance,
  notices and source/artifact identity through the existing release pipeline.
  Derive it from the same qualified install tree; retain SDK/source consumers
  and add exact manifest/member checks rather than another build/release lane.
  Provide honest platform selection and extraction locations. Keep a player
  archive only if that existing pipeline can stage/verify it coherently; if a
  concrete infrastructure constraint prevents it, use the already distributed
  SDK core plus exact extraction instructions and report the limitation rather
  than inventing an installer/service or postponing all useful delivery.
- **D8-15:** Core info, runtime extensions, displayed version and first-play
  docs must agree with actual content support. Replace the misleading fixed
  runtime version with build-linked release/source identity; package semver
  remains under the existing version authority. `.info` describes capabilities
  and firmware, not runtime archive negotiation or content validation. If
  listing `neogeo.zip`, mark its metadata entry optional with a clear raw-MVS-ZIP
  qualification: GNFX and self-contained GNMV do not require an external copy.
  The ZIP loader still enforces required roles. Presence in Core Information
  does not establish payload validity or compatibility. No universal Neo Geo
  compatibility, updater availability or extra platform claim.
- **D8-16:** Keep README short and player-first: current support, get the right
  core, install/load it, place BIOS, select supported ZIP, controls, progress,
  recovery. Link a focused first-play guide for exact RetroArch core/info/system
  directory discovery, bounded supported sets/firmware, P1 coin/start/actions,
  where SRAM and states differ, and common errors. Developer SDK/evidence
  detail belongs in linked guides. Use placeholder paths and public metadata;
  no private paths/media/captures. Update existing owning docs when extraction,
  frontend I/O or dependency linkage changes; retain historical sections as
  clearly superseded evidence rather than competing current contracts.
- **D8-17:** DEL-07 includes a useful early qualifying release at the separately
  invoked shipping boundary. Preserve protected current-revision checks,
  independent review, exact sanitized intended-publication source, complete
  staged manifests, rights/notices, isolated downloaded consumers and anonymous
  post-publication verification. Do not push private history or publish from a
  dirty development identity. Phase 10's complete player campaign cannot delay
  this release, and also cannot be claimed complete from Phase 08 packaging,
  dynamic loading, build-tree playback or public-fixture-only results.

### Acceptance, independent controls and development cost

- **D8-18:** Shift evidence left into existing CTest/Unity, importer mutation/
  fuzz, callback and package consumers. Use original synthetic public archives
  and firmware-shaped bytes behind test-only metadata to cover malformed
  offsets/flags/overlaps/duplicates, truncation, decompression limits, alias
  matching, wrong digest, missing dependencies, BIOS precedence/null paths,
  overrides/VFS fallbacks, cleanup, native atomic rejection and failed-then-valid
  frontend recovery. Synthetic fixtures must never enter production admission
  tables. Add controls that fail the relevant assertion, not just any crash.
- **D8-19:** For PLAY-01, prove the changed ZIP/BIOS route in actual pinned
  RetroArch on the existing macOS arm64 environment. Reuse the accepted
  first-character Mission 1 opening route and existing causal controls for
  movement, firing/actions, release/combined input, composition/scrolling and
  representative music/firing audio. Bind the changed input route, native
  media equivalence, core/frontend/configuration and outputs locally. Preserve
  the finite scene and per-invocation limits from its owning evidence; select
  exact affected checkpoints/commands in planning. A ZIP load return, title
  screenshot, nonzero audio or metadata probe cannot replace the behavioral
  assertions. Do not rerun unrelated unchanged campaigns or widen to full game.
- **D8-20:** Keep commercial media/BIOS, locally derived identities, captures,
  saves and raw results outside Git/public CI. Reconcile rights and source
  inventories for extraction/new first-party helpers and reused zlib before
  publication. Reuse existing CI/release consumers and sanitizer configurations,
  measure added cost, and serialize shared build-output mutations. Target zero
  required human UAT for machine-observable claims. Optional ordinary play is
  welcome; agents own reproducible defects, regressions and in-scope repair.
  Scope decisions, material security/architecture changes and actual resource
  blockers use the installed escalation path rather than weakening criteria.

### Actual frontend evidence and replay cost

- **D8-21:** Keep all ten frozen action/control cases as separate, cold runs in
  the pinned RetroArch ZIP/BIOS route, including the scripted start and full
  3,600-frame active horizon. Keep the existing `ReplayCheckpointSession` only
  as an identity-bound accelerator for the separate post-hoc visual replay
  verifier. It restores native state in a fresh direct-core child that loads
  normalized GNMV; it does not run RetroArch or prove the actual ZIP/BIOS route.
  A cache miss, rejected restore or prefix mismatch must retain its cold
  fallback. Audio replay remains cold. Do not use the current verifier cache to
  replace any actual frontend case, sound/control, notification/retry,
  recovery/sentinel or memory evidence, and do not change frozen predicates.
- A new actual-RetroArch seed/branch route is deferred. Reconsider it only if a
  concrete host-cost blocker remains or a bounded prototype first establishes
  cold-versus-branch equivalence at the exact core, ZIP, BIOS, frontend and
  configuration identities. Every branch would need to load the real ZIP and
  BIOS in a fresh pinned RetroArch process, restore before the earliest input
  divergence with a positive restore/frame witness, reproduce the exact input
  prefix and full required horizon, and retain the existing behavioral
  predicates. Audio, invalid-BIOS notification plus valid retry,
  recovery/sentinel and memory high-water remain separate actual evidence
  unless that route proves them independently. Reject or fall back cold on any
  mismatch or unsupported restore. Do not add a network-control endpoint
  without separately establishing its pinned-build binding and isolation.
- **Evidence and cost:** the current native replay helper measured 78.661 s for
  cold replay and 4.466 s for a restored branch at the same identity and prefix;
  the estimated 9–14 minute full campaign and roughly 11 minute visual-replay
  reduction are projections, not a measured end-to-end run. The previous
  frontend report cannot close current acceptance because it has a different
  core identity and its receipt exceeded the report limit. A fresh report is
  still required. This discussion did not launch a frontend or test campaign.

### Agent discretion, confidence and reopening

Research/planning choose exact private module/API names, minimal helper
extraction, candidate bookkeeping, numeric bounds justified from the actual
selected inputs and peak allocation, VFS operations, notification fallback,
first-play guide filename and focused check registration. These choices must
not expand the accepted hardware/profile scope or introduce another dependency
without concrete value, provenance, notices, ownership and an update plan.

Confidence is high that the current cache accelerates only post-hoc direct-core
visual replay and cannot replace the ten actual RetroArch ZIP/BIOS cases; the
code path makes that boundary explicit. Confidence remains medium in the new
route's actual selected-media/frontend behavior, notification, peak memory and
package closure until the fresh accepted campaign completes. Reopen the narrow
affected choice if that campaign finds a concrete resource blocker, the
selected layout needs a refused feature or parent chain, unique role assignment
cannot be established, frontend callbacks cannot preserve the loading route,
or release members cannot be staged/verified. The previously missing SM1 note
does not describe the established MSX baseline and does not weaken the sound
requirement.

The user asked for broad role-based analysis and automatic adoption of the
coherent recommendation; the actual frontend cases therefore remain cold, with
the existing cache limited to replay verification. The next named step is
planning to reconcile the 15 existing plans. This discussion does not complete
Phase 08 or start execution, a new frontend campaign, verification, publication
or Phase 09.
</decisions>

<canonical_refs>
## Canonical References

Downstream agents MUST read current scope and applicable owning references.
Archived receipts qualify their own identities. Shared PROJECT.md retains
pre-archive v0.2 routing; the active workstream supersedes it for current scope.
No Phase 08 SPEC exists. This existing context is being updated; 15 plans now
exist, with Task 08-06-02 incomplete. There was no blocking checkpoint or
matching todo at this discussion's initialization. The user's `prompt.txt`
label refers to inline instructions; no repository file of that name was found.

### Scope and researched provenance

- `AGENTS.md`, `.planning/PROJECT.md`, `.planning/METHODOLOGY.md` — product,
  native boundaries, synthesis/dependency preferences and workflow handoffs.
- `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/STATE.md` — current handoff.
- `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/REQUIREMENTS.md` — approved
  requirements and acceptance interpretation; no new SPEC lock is implied.
- `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/ROADMAP.md` and
  `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/PRODUCT-ROADMAP.md` — phase
  ownership, early shipping boundary and directional horizons.
- `.planning/preparation/README.md` and `.planning/preparation/DECISIONS.md` —
  dated evidence retrieval/provenance, not current implementation assertions.
- `.planning/preparation/2026-10-30-zip-profile-discovery.md` — pinned upstream
  media map, current parser/frontend gaps and private-input uncertainty.
- `.planning/preparation/2026-10-30-player-delivery-host-discovery.md` and
  `.planning/preparation/2026-10-30-gaming-scope-review.md` — existing delivery
  seams and independent scope review; proposals superseded by approved scope.
- `.planning/preparation/2026-10-30-release-player-path-check.md` — prior download
  and dynamic-loading result, not actual gameplay through this proposed path.

### Current execution and strategy evidence

- `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-06-PLAN.md` — frozen actual-scene and evidence contract; current implementation work remains incomplete at Task 08-06-02.
- `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-VERIFICATION.md` and `08-UAT.md` — current gaps, retained failures and separation between synthetic coverage, actual frontend evidence and publication.
- `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-06-SUMMARY.md` and `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/STATE.md` — latest accepted limits, exact next action, stale-report cause and measured-versus-estimated campaign cost.
- `.planning/preparation/2026-10-31-fast-feedback-research.md` — prior optimization investigation; estimates and candidate methods are not acceptance evidence.

### Existing implementation and evidence

- `tools/mvs/mvs_import.c`, `src/libretro/libretro_core.c`,
  `include/glueyneo/glueyneo.h`, `src/instance.c` and `src/sdk_private.h` —
  extraction seams, media/resource ownership, first-fault and progress behavior.
- `third_party/libretro/libretro.h`, `third_party/libretro/NOTICE.md`,
  `third_party/zlib/LICENSE`, `third_party/zlib/zlib.h` and `CMakeLists.txt` —
  pinned upstream interfaces, existing inflater subset and target boundaries.
- `docs/mvs-media.md`, `docs/ownership-and-errors.md`, `docs/audio-contract.md`,
  `docs/frontend-continuation.md`, `docs/native-state.md`, `docs/native-save.md`
  and `docs/state-inventory.md` — owning media, errors, audio and progress contracts.
- `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/milestones/v0.2-phases/05-durable-mvs-backup-ram/05-CONTEXT.md`,
  `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/milestones/v0.2-phases/06-retroarch-continuation-and-save-policies/06-CONTEXT.md`
  and `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/milestones/v0.2-phases/07-usable-source-bound-sdk-delivery/07-CONTEXT.md`
  — prior ownership, frontend policies and source-bound delivery decisions.
- `.planning/milestones/ws-first-playable-game-2026-10-24/phases/06-active-title-control/06-VERIFICATION.md`,
  `.planning/milestones/ws-first-playable-game-2026-10-24/phases/06-active-title-control/06-UAT.md`,
  `.planning/milestones/ws-first-playable-game-2026-10-24/phases/07-sound-and-scenario-qualification/07-VERIFICATION.md`
  and `.planning/milestones/ws-first-playable-game-2026-10-24/phases/07-sound-and-scenario-qualification/07-UAT.md`
  — accepted finite MSX route, sound, causal controls and exact covered identities.
- `tests/mvs/test_mvs.c`, `tests/mvs/fuzz_import.c`,
  `tests/libretro/callback_harness.c`, `tests/libretro/state_safety.c`,
  `tests/libretro/retroarch_smoke.py`, `tools/mvs/frontend_replay.py` and
  `tests/fixture/rights-manifest.json` — existing boundary, actual frontend,
  negative-control and rights/oracle mechanisms to extend proportionately.
- `README.md`, `docs/releasing.md`, `docs/rights-inventory.md`,
  `docs/public-content.md`, `tools/public_content.py`, `tools/release_manifest.py`,
  `tests/consumers/test_release_consumer.py`, `.github/workflows/ci.yml` and
  `.github/workflows/release.yml` — player entry, package inventories,
  protected delivery, public-source hygiene and existing verification lanes.

### External primary sources checked 2026-10-30

- [PKWARE APPNOTE 6.3.10, revised 2022-11-01](https://pkware.cachefly.net/webdocs/casestudies/APPNOTE.TXT)
  — container structure and feature distinctions. The project's supported
  subset and refusal policy are narrower than the full specification.
- [zlib manual](https://zlib.net/manual.html) — raw DEFLATE and caller-owned
  stream/input/output checks. The fetched manual labels itself 1.3.1; use the
  repository's pinned source/header for its actual dependency revision.
- [libretro core-info example](https://github.com/libretro/libretro-core-info/blob/master/00_example_libretro.info)
  — firmware metadata fields and optionality. Moving example, not a pinned
  frontend behavior result; local pinned header owns callback semantics.
- [FBNeo core documentation](https://docs.libretro.com/library/fbneo/)
  — analogous BIOS lookup and metadata/runtime mismatch lessons. Its lookup
  order differs; Glueyneo retains its explicitly approved system-first policy
  and inherits no FBNeo game/firmware compatibility.
- [Pinned libretro header](https://github.com/libretro/libretro-common/blob/2b96a82bd8479bb3547d271e1eefadc82dd2161e/include/libretro.h)
  — whole-archive/path/override/system-dir interface. Browser fetch failed;
  the pinned local copy above was read directly instead.

### External primary sources checked 2026-11-01 UTC

- [Libretro core development guide](https://docs.libretro.com/development/cores/developing-cores/) — serialization is optional; the core owns the state implementation and the API defines size/success contracts. The live guide is not pinned and cannot establish completeness for Glueyneo.
- [RetroArch Netplay documentation](https://docs.libretro.com/development/retroarch/netplay/) — describes deterministic replay with matching core, content and frame inputs, while explicitly disclaiming an unconditional guarantee. This is a related design pattern, not evidence that a new Phase 08 frontend branch route works.
- [RetroArch Network Control Interface](https://docs.libretro.com/development/retroarch/network-control-interface/) — documents UDP commands including save/load state. This is a possible control mechanism only; it adds a local control endpoint whose binding and isolation must be verified against the pinned frontend before use. The documentation is live and was last updated 2026-09-25.
</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets

- Existing source and canonical ZIP parsers, CRC/digest checks, source transform
  tables and GNMV generation in the importer; pinned inflater already builds.
- Atomic native candidate admission, original public sound/save guests,
  callback/state safety tests and bounded actual RetroArch observation routes.
- `ReplayCheckpointSession` in `tools/mvs/frontend_replay.py` for private,
  bounded post-hoc visual replay reuse keyed by core, normalized bundle,
  implementation, checkpoint frame and effective input prefix.
- Source/platform SDK packaging, release manifest/consumer/privacy checks and
  existing optimized libretro install target.

### Established Patterns

- C17 concrete modules, explicit sizes and ownership; private C++ ymfm exception
  unchanged. Emulator time and host I/O/pacing remain separate.
- Existing GNFX/GNMV memory loading; native APIs copy validated media; guest
  snapshots, durable ownership and frontend raw SRAM have distinct policies.
- Synthetic public recurring evidence versus exact private commercial proof;
  failed results retained, affected reruns and exact-source claims.
- Actual RetroArch captures and direct-core replay receipts have separate
  roles: the latter compare captured output but cannot establish frontend or
  ZIP/BIOS route behavior.

### Integration Points and Inspection Gaps

- `qualify_local_boot.py::run_active_scene_frontend` still calls
  `smoke.run_mvs_active_scene` for each of the five action/control pairs through
  the actual ZIP route; it then invokes the separate replay verifier.
- `frontend_replay.py` directly initializes the core in a fresh child, loads a
  normalized GNMV bundle and uses fixed callbacks. Its checkpoint is not an
  actual RetroArch save state and does not shorten the ten live frontend runs.
- `src/libretro/libretro_core.c` exposes native state capture/restore. A
  successful core API result alone does not prove RetroArch input alignment,
  output capture, audio queues, frontend notifications or memory peaks.
- Existing ZIP/BIOS parsing, frontend routing, metadata, release staging and
  docs are implemented; their remaining Phase 08 actual-frontend, fresh-receipt
  and publication claims stay bounded by the current reports and state.
</code_context>

<specifics>
## Specific Ideas

Happy path: install the platform core plus matching info file, put the complete
admitted `neogeo.zip` in RetroArch's configured system directory, select the
supported game ZIP through Load Content and play the existing opening route.
No extraction/conversion command is a player prerequisite. Example failure:
“Required audio BIOS sm1.sm1 is missing. Supply the complete supported BIOS
archive in RetroArch's System/BIOS directory.” This is proposed copy, subject
to the frontend's supported notification presentation.

The exact established MSX baseline contains the pinned main BIOS, SM1 and zoom
roles, per the current scoped state. The prior “missing SM1” note is historical;
the new ZIP route still needs a fresh source-bound frontend receipt. Do not
substitute firmware or use an older GNMV run as actual ZIP evidence. The
existing checkpoint cache is only a post-hoc visual replay accelerator. Detailed
alternatives and role analysis remain in the human discussion log; this file is
the downstream decision contract.
</specifics>

<deferred>
## Deferred Ideas

- Last Blade 2 genuine profile, final both-games layout acceptance, bounded
  match and fresh-process progress: already approved Phase 09, not new scope.
- Complete delivered-byte player proof and Playstead provider handoff: Phase 10;
  actual Playstead implementation requires its own consumer scope.
- Universal clone/parent/collection resolution, ZIP64/7z, alternate BIOS/AES,
  P2, memory cards, full-game/hardware claims and broad frontend platforms.
- New installer/archive framework, firmware acquisition, generalized save
  migration, speculative optimization and dependency replacement projects.
- Replacing the ten actual RetroArch cases with a new state-branch harness; only
  reconsider with a concrete host-cost blocker and independent cold/branch
  equivalence evidence.

No matching todo was found or folded. No recurring owner UAT was added.
</deferred>
