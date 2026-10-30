# Phase 08: ZIP and BIOS first play - Research

**Researched:** 2026-10-30
**Domain:** Bounded ZIP32 media normalization, libretro host I/O, MVS BIOS discovery and first-play delivery
**Confidence:** MEDIUM

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions and Delegated Discretion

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
- **D8-10:** The supplied board archive was recorded as lacking SM1; directory
  inspection did not validate its other payloads. That prerequisite remains
  unresolved. During later authorized execution, use explicitly supplied
  matching local inputs or an already established accepted baseline when
  available, without substituting another BIOS/title or searching a collection.
  Reused raw inputs still have to pass the new ZIP/BIOS route. An older GNMV
  run can supply a comparison/sound reference, never close new ZIP normalization,
  discovery or actual ZIP-path acceptance.
  If required bytes remain unavailable, continue public parser/frontend/docs
  work and report the private playable claim blocked. No acceptance downgrade,
  repeated unchanged failed campaign or mandatory new owner testing session.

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

### Agent discretion, confidence and reopening

Research/planning choose exact private module/API names, minimal helper
extraction, candidate bookkeeping, numeric bounds justified from the actual
selected inputs and peak allocation, VFS operations, notification fallback,
first-play guide filename and focused check registration. These choices must
not expand the accepted hardware/profile scope or introduce another dependency
without concrete value, provenance, notices, ownership and an update plan.

Confidence is high in reuse, host/core separation, deterministic BIOS/error
policy and preserving the existing scene. Confidence remains medium in actual
selected payload/layout integrity, frontend VFS/notification behavior, peak
memory and package closure until exercised. Reopen the narrow affected choice
if the selected layout requires a refused feature or parent chain, unique
verified role assignment cannot be established, supported frontend callbacks
cannot preserve the loading routes, measured memory exceeds host capacity,
or release members cannot be staged/verified by the existing pipeline. Missing
SM1 changes evidence availability, not the accepted sound requirement.

No unresolved product preference needs another interview. The next named step
is planning; discussion completion does not complete Phase 08 or start code,
emulation, verification, publication or Phase 09.

### Deferred Ideas (OUT OF SCOPE)

## Deferred Ideas

- Last Blade 2 genuine profile, final both-games layout acceptance, bounded
  match and fresh-process progress: already approved Phase 09, not new scope.
- Complete delivered-byte player proof and Playstead provider handoff: Phase 10;
  actual Playstead implementation requires its own consumer scope.
- Universal clone/parent/collection resolution, ZIP64/7z, alternate BIOS/AES,
  P2, memory cards, full-game/hardware claims and broad frontend platforms.
- New installer/archive framework, firmware acquisition, generalized save
  migration, speculative optimization and dependency replacement projects.

No matching todo was found or folded. No recurring owner UAT was added.
</user_constraints>

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|------------------|
| LOAD-01 | A RetroArch player can select an admitted game ZIP through normal Load Content and reach the matching native machine without extracting ROM chips or manually generating a GNMV bundle. | Whole-archive handoff, bounded parser, unique profile normalization, native admission, actual pinned frontend route. [VERIFIED: REQUIREMENTS.md:34] |
| LOAD-03 | A player can supply the admitted board/BIOS files in documented RetroArch locations and have them found and validated deterministically, with a clear missing-member or incompatible-firmware message when they cannot be used. | System-first BIOS resolution, content-parent fallback, exact role validation and actionable failures. [VERIFIED: REQUIREMENTS.md:36] |
| LOAD-04 | A player receives an actionable explanation of malformed/oversized archives, unknown or ambiguous sets, missing dependencies and first runtime faults; rejected native replacements preserve the loaded machine, while a failed frontend load permits a subsequent valid load without modifying existing saved progress or input archives. | Parser mutations, native atomicity, failed-then-valid frontend lifecycle and progress sentinels. [VERIFIED: REQUIREMENTS.md:37] |
| PLAY-01 | A player can use the ordinary ZIP path for the existing selected Metal Slug X opening scenario with the accepted movement, actions, scrolling/composition and representative sound preserved. | Reuse the finite accepted scene, causal controls, scrolling/composition and representative sound checks. [VERIFIED: REQUIREMENTS.md:41] |
| DEL-07 | A player can obtain a source-bound release containing the correct platform core and matching RetroArch core information, identify its release/source relationship, and install it without building the SDK. | Staged platform core, matching info, notices, source/artifact identity and member/consumer checks. [VERIFIED: REQUIREMENTS.md:51] |
| DOC-04 | A player can follow a short current README and linked first-play guide to install the core, place BIOS files, load a supported ZIP, use controls, distinguish SRAM from states, and recover from common failures. | Update player-first README/guide and run current docs verification. [VERIFIED: REQUIREMENTS.md:53] |

Requirement descriptions are copied verbatim. Phase 09 owns Last Blade 2 gameplay; Phase 10 owns the full downloaded-byte route and Playstead handoff. [VERIFIED: 08-CONTEXT.md:9-21]
</phase_requirements>

## Summary

Extract the bounded parser/media normalization into a small host-side C component shared by the CLI and libretro adapter. Keep BIOS discovery, file access, frontend negotiation and notifications in the adapter; keep deterministic machine ownership, state and ABI unchanged. Reuse pinned zlib. The native API continues to receive validated caller-owned regions and copy them into its existing candidate. [VERIFIED: 08-CONTEXT.md:35-43; CMakeLists.txt:253-272,831-837; src/instance.c:2777-2805,2949-2955]

A central-directory-only check of the selected MSX ZIP on 2026-10-30 found no bit-3 descriptors, encryption, ZIP64 or unsafe/duplicate entries, and did not open or decompress a member. This supports retaining the named descriptor refusal for this selected layout; it proves no payload identity, CRC, digest, normalization or play result. [VERIFIED: selected archive central-directory-only preflight, 2026-10-30; 08-CONTEXT.md:44-57]

The existing libretro adapter advertises bin|gnmv, memory input and frontend extraction; its current load entry requires game data. ZIP should not be advertised until whole-archive path loading, block-extract behavior, bounded reads and the memory-override/fallback routes are implemented and tested. [VERIFIED: src/libretro/libretro_core.c:513-520,555-568; third_party/libretro/libretro.h:6777-6803; 08-CONTEXT.md:101-111]

**Primary recommendation:** implement the existing-media host pipeline, test with synthetic public archives, then route the existing finite MSX opening scenario through ordinary ZIP and BIOS loading in pinned RetroArch. Missing SM1 remains an unresolved private-media prerequisite for sound-ready acceptance; it does not lower the requirement or authorize a substitute. [VERIFIED: 08-CONTEXT.md:122-139,211-228]

## Architectural Responsibility Map

| Capability | Primary Tier | Secondary Tier | Rationale |
|------------|-------------|----------------|-----------|
| ZIP handoff, BIOS lookup and bounded host reads | Browser / Client (libretro adapter) | Database / Storage (frontend filesystem) | Content paths and VFS are host responsibilities; native core remains filesystem independent. [VERIFIED: AGENTS.md:7-10; 08-CONTEXT.md:99-121] |
| ZIP validation, role selection and normalization | API / Backend (host media component) | — | Shared by importer and adapter, before native admission. [VERIFIED: 08-CONTEXT.md:35-43] |
| Machine ownership and rejected replacement | API / Backend (native C core) | — | Existing native candidate copy/commit owns media and preserves old image on failure. [VERIFIED: src/instance.c:2777-2805,2949-2955] |
| Inputs, video, sound and frontend errors | Browser / Client (libretro adapter) | API / Backend (native outputs) | Preserve existing input/video/audio contracts and report bounded, actionable errors. [VERIFIED: src/libretro/libretro_core.c:27-50; 08-CONTEXT.md:143-160,219-228] |
| Installable player bundle and guidance | CDN / Static (release pipeline) | — | Stage from the existing install tree and validate exact members. [VERIFIED: 08-CONTEXT.md:169-199] |

## Standard Stack

### Core

| Library / Tool | Version | Purpose | Why Standard |
|----------------|---------|---------|--------------|
| C17, target CMake and CTest | Existing defaults | Host parser and frontend integration | Matches project constraints and keeps host code out of native deterministic runtime. [VERIFIED: AGENTS.md:7-11] |
| Vendored zlib | 1.3.2 | Stored/DEFLATE ZIP member handling and CRC | Already pinned; exact header value: “#define ZLIB_VERSION "1.3.2"”. [VERIFIED: third_party/zlib/zlib.h:44; docs/mvs-media.md:197-201] |
| Vendored libretro header | API 1; revision 2b96a82bd8479bb3547d271e1eefadc82dd2161e | Path, VFS, content-info override, messages and logging | Use the local pinned interface; confirm behavior against installed RetroArch 1.22.2. [VERIFIED: third_party/libretro/libretro.h:92,6777-6825; third_party/libretro/NOTICE.md:1-8; local bundle metadata] |

### Supporting

| Tool | Purpose | Use |
|------|---------|-----|
| Unity and existing CTest targets | C boundary, mutation and lifecycle tests | Extend current test owners. [VERIFIED: CMakeLists.txt:895-933] |
| Existing Python qualification/package tooling | Frontend scenario, docs and release consumer | Extend existing routes, not a second CI/package lane. [VERIFIED: docs/testing.md:129-141; docs/releasing.md:59-67] |

### Alternatives Considered

| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| Existing parser and pinned zlib | New ZIP library | Adds dependency tree and update/license work; locked decision rejects without concrete need. [VERIFIED: 08-CONTEXT.md:35-57] |
| Bounded host read | Unzip subprocess or extracted files | Adds path, temporary-file, cleanup and subprocess behavior. [VERIFIED: 08-CONTEXT.md:35-43,101-111] |
| Existing release pipeline | New installer/package lane | Duplicates staging and source/artifact checks. [VERIFIED: 08-CONTEXT.md:171-180] |

**Installation:** none. No new external packages are recommended, so package-legitimacy audit is not applicable. Keep the existing vendored zlib and its notice. [VERIFIED: 08-CONTEXT.md:35-43; docs/mvs-media.md:197-201]

**Version verification:** zlib header reports 1.3.2. The fetched official manual labels itself 1.3.1, so use it for API semantics only, not the project’s installed version. [VERIFIED: third_party/zlib/zlib.h:44; CITED: https://zlib.net/manual.html]

## Architecture Patterns

### System Architecture Diagram

~~~mermaid
flowchart TD
    A[RetroArch Load Content: game ZIP] --> B[Libretro adapter: whole archive path]
    B --> C{System directory neogeo.zip}
    C -->|present and valid| D[Use one BIOS archive]
    C -->|absent or unavailable| E[Try actual content parent]
    C -->|present but invalid| X[Actionable load error]
    E -->|missing or invalid| X
    E -->|valid| D
    D --> F[Bounded host reader: VFS or file fallback]
    F --> G[Validate complete ZIP structure]
    G --> H[Resolve unique MSX profile and BIOS roles]
    H --> I[Expand, CRC/digest-check and transform]
    I --> J[Native candidate copies validated regions]
    J -->|success| K[Existing machine/input/video/audio behavior]
    J -->|failure| X
~~~

The diagram follows the locked system-first policy: an invalid system candidate stops with its remedy instead of silently shadowing it with a content-parent archive. [VERIFIED: 08-CONTEXT.md:101-128]

### Recommended Structure

Keep the native C library responsible only for emulation and owned copies. Extract a small host-only C target shared by the importer and libretro adapter. Keep file discovery, frontend negotiation and user messages in the adapter. Extend existing importer, callback, qualification and package test owners. Exact file names are a planning decision. [VERIFIED: AGENTS.md:7-13; CMakeLists.txt:253-272,831-837; 08-CONTEXT.md:35-43,211-218]

### Pattern 1: Validate then normalize

Parse every local/central record and extent before selection. Check names, arithmetic, extra fields, duplicate names and overlap. Expand one entry at a time into the bounded scratch buffer; require complete stream/input consumption, exact output length, CRC and pinned digest before writing transformed bytes directly to normalized output. Validate ignored extras too. [VERIFIED: tools/mvs/mvs_import.c:438-535,618-657; 08-CONTEXT.md:58-89]

Current raw-DEFLATE code pattern:
~~~c
z_stream stream;
memset(&stream, 0, sizeof(stream));
if (inflateInit2(&stream, -MAX_WBITS) != Z_OK) return IMPORT_DECOMPRESS;
stream.next_in = (Bytef *)(zip + entry->data_offset);
stream.avail_in = entry->compressed;
stream.next_out = output;
stream.avail_out = entry->expanded;
const int rc = inflate(&stream, Z_FINISH);
const int valid = rc == Z_STREAM_END &&
                  stream.total_in == entry->compressed &&
                  stream.total_out == entry->expanded;
(void)inflateEnd(&stream);
~~~
Retain stream cleanup and exact consumption. Official zlib manual documents stream counters and inflateEnd; its version is 1.3.1, while the project source is pinned to 1.3.2. [VERIFIED: tools/mvs/mvs_import.c:520-534; CITED: https://zlib.net/manual.html]

### Pattern 2: Negotiate frontend loading first

In fullpath mode, use the valid path and never read data/size; in negotiated memory mode, data/size are valid and path can be null. Enable whole-archive behavior only with bounded reading, VFS when supported, and tested local fallback. Current values copied exactly from source: “info->valid_extensions = "bin|gnmv";”, “info->need_fullpath = false;”, “info->block_extract = false;”. Current adapter load requires data. [VERIFIED: src/libretro/libretro_core.c:513-520,555-568; third_party/libretro/libretro.h:6777-6825]

### Pattern 3: Preserve native and frontend ownership separately

The native candidate API copies validated region descriptions and only frees the previous image after successful commit. The libretro adapter uses static callbacks and a singleton instance, so the reusable archive helper must keep per-call mutable state. Frontend content switching may unload the prior instance before a load failure; only native replacement promises old-instance retention. [VERIFIED: src/instance.c:2777-2805,2949-2955; src/libretro/libretro_core.c:27-50; 08-CONTEXT.md:90-97,153-167]

### Pattern 4: Resolve one BIOS archive deterministically

Use exactly system-directory neogeo.zip first. Only an absent/unavailable directory or absent file permits the real content-parent fallback. A present unreadable, malformed, incomplete or incompatible candidate stops. Do not merge archives, recurse, use CWD, or treat GET_CONTENT_DIRECTORY as the game parent. [VERIFIED: 08-CONTEXT.md:112-128; third_party/libretro/libretro.h:854,1281-1287]

### Anti-Patterns to Avoid

- No native filesystem access, unzip subprocess or extracted chip files. [VERIFIED: AGENTS.md:7-10; 08-CONTEXT.md:35-43]
- No filename/size/CRC/order-only member acceptance; validate bytes and require one normalized image. [VERIFIED: 08-CONTEXT.md:68-89]
- No SHA-1-as-authenticity claim, alternate BIOS, M1 substitution, synthesis or firmware download. [VERIFIED: 08-CONTEXT.md:70-77,122-139]
- No speculative sprite decode cache: current renderer computes pens from packed sprite bytes. [VERIFIED: src/instance.c:5992-6014,6257-6267]
- No gameplay/release claim from public fixture smoke or metadata alone. [VERIFIED: 08-CONTEXT.md:200-228]

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| DEFLATE and CRC | New inflater or dependency | Existing pinned zlib stream/CRC subset | Already integrated and bounded. [VERIFIED: tools/mvs/mvs_import.c:520-535; docs/mvs-media.md:197-201] |
| Native machine ownership | ZIP-aware native loader | Existing caller-owned regions and native candidate commit | Preserves ABI, state and rejected-replacement behavior. [VERIFIED: src/instance.c:2777-2805,2949-2955] |
| BIOS/file search | Recursive scan or CWD lookup | Adapter’s fixed system/content locations | Keeps behavior deterministic and core portable. [VERIFIED: AGENTS.md:7-10; 08-CONTEXT.md:112-121] |
| Package/release process | New release lane | Existing staged release plus exact manifest checks | Preserves source-bound artifact and consumer evidence. [VERIFIED: docs/releasing.md:47-67; 08-CONTEXT.md:171-180] |

**Key insight:** Media normalization and native admission already exist. The phase work is the missing libretro archive/BIOS handoff, player metadata/package coherence and concise documentation. [VERIFIED: 08-CONTEXT.md:35-43; src/instance.c:2777-2805]

## Common Pitfalls

### ZIP metadata treated as membership
Current parser associates known names with the selected table, and then verifies expansion and identity. The new path must separate full structural validation from role resolution; renamed candidates/extra revisions must still map uniquely. [VERIFIED: tools/mvs/mvs_import.c:478-487,549-595; 08-CONTEXT.md:68-97]

### Unsupported feature support broadened unnecessarily
A selected archive structural check found no bit-3 descriptors. PKWARE APPNOTE 6.3.10, revised 2022-11-01, defines signed/unsigned descriptors and ZIP32/ZIP64 size differences; keep the current refusal unless the selected layout needs it and add exact extent/overlap tests before supporting it. [VERIFIED: selected archive central-directory-only preflight, 2026-10-30; CITED: https://pkware.cachefly.net/webdocs/casestudies/APPNOTE.TXT; 08-CONTEXT.md:44-57]

### Resource peak ignores extras or replacement

Source values, quoted verbatim: “#define SOURCE_ENTRIES_MAX 64u”, “#define SOURCE_ZIP_MAX (96u * 1024u * 1024u)”, “#define OUTPUT_MAX (64u * 1024u * 1024u + 16u + SELECTED_ROLE_MAX * 12u)”; current implementation checks combined ZIP bytes and aggregate expanded bytes against “128u * 1024u * 1024u” and allocates “malloc(0x800000u)”. [VERIFIED: tools/mvs/mvs_import.c:41-45,542-543,578-583,618-619]

Native values, quoted verbatim: “#define GN_MVS_MAX_MEDIA_BYTES ((size_t)64u * 1024u * 1024u)”, “#define GN_MVS_SAVE_RAM_BYTES ((size_t)0x10000u)”, “#define GN_MVS_PALETTE_RAM_BYTES ((size_t)0x4000u)”, “#define GN_MVS_VIDEO_RAM_WORDS ((size_t)0x8800u)”; candidate work RAM is “(size_t)0x10000u”. [VERIFIED: include/glueyneo/glueyneo.h:49-50; src/instance.c:57-59,2853-2865]

Stage-specific derived bounds: during normalization, both compressed ZIPs (128 MiB) + normalized output (64 MiB +112 bytes) + one 8 MiB scratch buffer reach 200 MiB +112 bytes, plus parser metadata and zlib workspace. If an old machine is concurrently live, add its 64 MiB media and per-image overhead, for 264 MiB +112 bytes +O+Z. During native replacement after parser scratch is released, normalized output + old media + new media reach 192 MiB +112 bytes +2O. If the adapter also retains both ZIP inputs until native copy, that stage can reach 320 MiB +112 bytes +2O; release the raw inputs before admission to avoid this. These are source-based bounds, not measured peaks. [VERIFIED: tools/mvs/mvs_import.c:41-45,542-543,618-619; include/glueyneo/glueyneo.h:49-58; src/instance.c:2853-2865,2949-2955]

O includes 212 KiB of known fixed per-image auxiliary RAM (64 KiB work +64 KiB save +16 KiB palette +68 KiB video), plus the image structure, CPU/Z80/YM2610 state and allocator overhead. Exact source values: “candidate->mvs_work_ram_size = (size_t)0x10000u”, “#define GN_MVS_SAVE_RAM_BYTES ((size_t)0x10000u)”, “#define GN_MVS_PALETTE_RAM_BYTES ((size_t)0x4000u)”, and “#define GN_MVS_VIDEO_RAM_WORDS ((size_t)0x8800u)”. [VERIFIED: src/instance.c:2853-2865; src/instance.c:57-59]

Extras are expanded and CRC-checked one at a time through the same scratch; lane/word transforms write directly into normalized output. Current renderer reads packed sprite bytes; its cited code computes decoded capacity without allocating a full decoded sprite cache. Include the adapter’s static pixel and audio arrays; the audio capacity is “#define GN_MVS_AUDIO_CAPACITY_FRAMES_V1 ((size_t)812u)” and the output declaration is “static int16_t mvs_audio_samples[GN_MVS_AUDIO_MAX_FRAMES * 2u]”. Measure zlib workspace and CPU/audio structures rather than assuming zero cost. [VERIFIED: tools/mvs/mvs_import.c:618-657; src/instance.c:5992-6014,6257-6267; src/libretro/libretro_core.c:41-45; include/glueyneo/glueyneo.h:386]

### Other failure modes

- Shared helper is not automatically reentrant: frontend adapter has process-global callback state; audit per-call parser/zlib state. [VERIFIED: src/libretro/libretro_core.c:27-50; 08-CONTEXT.md:58-66]
- Errors may leak content names/paths/hashes: fixed player messages and bounded private diagnostics only. [VERIFIED: 08-CONTEXT.md:143-152; AGENTS.md:37-43]
- Frontend unload may destroy an old instance: test failed-load cleanup and next good load separately from native atomic replacement. [VERIFIED: 08-CONTEXT.md:153-167]
- Core version, info metadata and player archive can drift: bind all to one tested release/source identity. [VERIFIED: src/libretro/libretro_core.c:513-520; 08-CONTEXT.md:181-199]

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| Memory-only Libretro content and possible frontend extraction | Whole-archive path handoff and block-extract with negotiated memory overrides for existing formats | Locked Phase 08 decision, 2026-10-30 | ZIP reaches parser without losing existing memory routes. [VERIFIED: src/libretro/libretro_core.c:513-520; 08-CONTEXT.md:101-111] |
| Selected importer matches names to known source table | Shared helper separates container validation from full-identity set recognition | Locked Phase 08 decision, 2026-10-30 | Supports only unique verified role resolution. [VERIFIED: tools/mvs/mvs_import.c:438-517; 08-CONTEXT.md:68-89] |
| Fixed displayed version and incomplete player metadata | Build-linked version, matching info, package members and guide | Locked Phase 08 decision, 2026-10-30 | Installed artifacts describe the same supported content. [VERIFIED: src/libretro/libretro_core.c:513-520; 08-CONTEXT.md:181-199] |

## Environment Availability

| Dependency | Required By | Available | Version | Fallback |
|------------|-------------|-----------|---------|----------|
| CMake / Ninja / CTest | Build and focused checks | ✓ | 4.4.3 / 1.13.2 / 4.4.3 | — |
| Python 3 | Existing scripts | ✓ | 3.14.4 | compatibility not exercised |
| Apple Clang | macOS build | ✓ | 21.0.0 | — |
| RetroArch app | Actual selected scene | ✓ | 1.22.2 | none for actual frontend acceptance; not launched |
| Vendored zlib | ZIP inflate/CRC | ✓ | 1.3.2 | — |
| Matching sound-ready BIOS bytes | Private sound acceptance | Unknown | — | The recorded supplied board archive lacks SM1; check only for explicitly supplied matching bytes or an already-established accepted baseline during execution. [VERIFIED: 08-CONTEXT.md:129-139] |

Availability is from tool version and application bundle metadata checks. No build, tests, emulator, frontend or game were run in research. [VERIFIED: local availability probes, 2026-10-30]

## Validation Architecture

### Test Framework

| Property | Value |
|----------|-------|
| Framework | CMake/CTest with Unity; existing Python qualification scripts |
| Config file | CMakePresets.json |
| Quick run command | Build owned-debug then run focused CTest selection |
| Full suite command | python3 tools/verify_sdk.py --suite frontend; add focused importer, lifecycle and release-consumer checks |

### Phase Requirements → Test Map

| Req ID | Behavior | Test Type | Automated Owner / Gap |
|--------|----------|-----------|------------------------|
| LOAD-01 | Whole ZIP path through normal Load Content | Synthetic parser/callback tests; actual pinned frontend | Extend importer/callback tests and local scene runner with ZIP input. Existing frontend tests do not prove ZIP. [VERIFIED: CMakeLists.txt:901-930,1758-1773; 08-CONTEXT.md:101-111] |
| LOAD-03 | BIOS precedence, validation and errors | Synthetic path/BIOS tests | Add null path, absent fallback, existing invalid stop, wrong identity, no-merge and VFS fallback cases. [VERIFIED: 08-CONTEXT.md:112-139] |
| LOAD-04 | Failures preserve state and allow later success | CTest/callback/lifecycle | Extend importer mutation/failure, native rejection/retention, and failed-then-valid frontend checks. [VERIFIED: CMakeLists.txt:781-828,923-930; 08-CONTEXT.md:143-167] |
| PLAY-01 | Selected opening movement/actions/scroll/composition/sound | Actual pinned frontend route | Reuse finite Phase 06 scene and Phase 07 sound contracts and causal controls; no new broad campaign. [VERIFIED: 08-CONTEXT.md:219-228; Phase 06/07 UAT] |
| DEL-07 | Correct platform artifact and matching info | Package/member/consumer tests | Extend existing source-bound release consumers and exact staged-member checks. [VERIFIED: docs/releasing.md:47-67; 08-CONTEXT.md:169-190] |
| DOC-04 | README and first-play instructions | Docs/source check | Update player guidance and run docs contract. [VERIFIED: 08-CONTEXT.md:191-199] |

Existing runnable commands, for implementation only:
~~~sh
cmake --build --preset owned-debug
ctest --preset owned-debug -R '^(mvs_media_contract|mvs_import_contract|mvs_failure_diagnostics|mvs_import_mutation|mvs_callback_contract|libretro_callback|libretro_mvs_state_rejection|libretro_mvs_retention|qualification_frontend_smoke|libretro_frontend_registration)$' --output-on-failure --no-tests=error
ctest --preset sdk-asan-ubsan -R '^(mvs_board_behavior|mvs_callback_contract|mvs_input_observations|mvs_import_contract|mvs_failure_diagnostics)$' --output-on-failure --no-tests=error
python3 tools/verify_sdk.py --suite frontend
python3 tools/verify_sdk.py --suite release-consumer
python3 tools/verify_playable.py --check-docs
~~~

The existing actual-scene runner is tools/mvs/qualify_local_boot.py with active-scene frontend plus the retained Phase 06 scene and Phase 07 sound contracts. Path values and outputs are intentionally omitted from this tracked file. Extend that route to bind the changed ZIP input, normalized-media equivalence, core/frontend/config identity, causal controls, output and sound. Do not run it during planning. The installed pinned frontend is RetroArch 1.22.2; public synthetic smoke is not private game acceptance. [VERIFIED: Phase 06 UAT; Phase 07 UAT; tools/mvs/qualify_local_boot.py:6804-6831; 08-CONTEXT.md:219-228]

### Sampling Rate and Wave 0 Gaps

- Per task: rebuild affected target and run its focused CTest.
- Per wave: parser, callback, lifecycle, package and sanitizer selections.
- Phase gate: frontend/release-consumer suites, docs contract and one changed-route actual pinned frontend run before verify-work. [VERIFIED: AGENTS.md:17-20; 08-CONTEXT.md:211-228]

Wave 0 additions belong in existing owners:
- Public synthetic ZIP/BIOS fixtures for malformed records/flags/offsets, overlap, duplicate names, truncation, expansion limits, wrong CRC/digest, missing roles, aliases and packaging-equivalence.
- Callback/path tests for fullpath vs memory override, avoiding invalid fields, null system directory, BIOS precedence, invalid-system stop, VFS and local fallback.
- Native old-machine/SRAM/receipt retention and frontend failed-then-valid recovery with isolated progress sentinels and unchanged input archives.
- High-water memory accounting for both archive buffers, all extras, one scratch, normalized output, native copies, old machine, frontend buffers, zlib and CPU/audio state.
- Player package/member tests matching core, info, docs, notices and source identity through existing consumers.
- No new framework. Exact info-file source/generator and player archive staging path remain to be traced through the existing release/install tree. [VERIFIED: 08-CONTEXT.md:211-218; docs/releasing.md:47-67; ASSUMED: exact info/package staging source not established here]

## Security Domain

Scoped configuration enables security enforcement at Level 1. OWASP ASVS 5.0.0 was published 2025-05-30; its current structure places validation in V2.2 and memory/string/unmanaged code in V1.4. [VERIFIED: .planning/config.json:48; CITED: https://asvs.owasp.org/; https://github.com/OWASP/ASVS/blob/master/5.0/docs_en/OWASP_Application_Security_Verification_Standard_5.0.0_en.xml]

### Applicable ASVS Categories

| ASVS Category | Applies | Control |
|---------------|---------|---------|
| V2 Validation and Business Logic, V2.2 Input Validation | Yes | Allowlist structures; checked offsets, lengths and total limits; complete input/output consumption. [CITED: official ASVS 5.0.0 XML] |
| V1 Encoding and Sanitization, V1.4 Memory/String/Unmanaged Code | Yes | Checked arithmetic, bounded copies, cleanup and malformed-input sanitizer regressions. [CITED: official ASVS 5.0.0 XML] |
| V11 Cryptography | Limited | CRC/SHA-1 are established media matching metadata, not authenticity or firmware trust. [VERIFIED: 08-CONTEXT.md:70-77] |
| Authentication/session/access-control flows | No | Phase is local content and host filesystem handling without login/network identity flow. [VERIFIED: AGENTS.md:7-10; 08-CONTEXT.md:9-21] |

### Known Threat Patterns

| Pattern | STRIDE | Mitigation |
|---------|--------|------------|
| Malformed offsets, integer overflow, cross-record overlap | Tampering | Validate all record spans and overlaps before selection. [VERIFIED: tools/mvs/mvs_import.c:438-517] |
| Expansion bomb and many ignored extras | Denial of service | Retain entry/archive/aggregate/output ceilings and one scratch buffer; bounded mutation tests. [VERIFIED: tools/mvs/mvs_import.c:41-45,471-475,578-583,618-619] |
| Path traversal or broad filesystem probing | Elevation / Information disclosure | No extraction; bounded fixed system/content locations only. [VERIFIED: 08-CONTEXT.md:112-121] |
| Archive-controlled/private details in errors | Information disclosure | Fixed player messages, bounded internal codes, no paths, raw bytes or local hashes. [VERIFIED: 08-CONTEXT.md:143-152] |
| Partial candidate mutation/use-after-free | Tampering / Denial of service | Candidate commit after success, cleanup tests, retention and sanitizers. [VERIFIED: src/instance.c:2777-2805,2949-2955; 08-CONTEXT.md:153-160] |

## Assumptions Log

| # | Claim | Section | Risk if Wrong |
|---|-------|---------|---------------|
| A1 (RESOLVED — planning ownership selected) | Plans 08-05-01 and 08-07-01 select canonical src/libretro/glueyneo_libretro.info, cmake/glueyneo_build_identity.h.in, the existing CMake install tree, and tools/release_manifest.py::build_archives. The player copies core/info/guide/notices from that same optimized static Release install; it has no second build lane. | DEL-07 | Actual member/identity closure remains unobserved until the planned installed/package consumers run. Stop package acceptance on missing/mismatched members; do not substitute a second metadata owner or report staging as publication. |

## Open Questions (RESOLVED — planning dispositions; observations remain unknown)

1. Will the already-established accepted sound-ready baseline be available during execution? The recorded supplied BIOS archive lacks SM1. If unavailable, continue public/synthetic ZIP work and report only private sound-ready play blocked. [VERIFIED: 08-CONTEXT.md:129-139]
2. Does expanded selected payload uniquely match the pinned MSX profile? Directory metadata did not open members; full identity must be checked during authorized execution without storing private values. [VERIFIED: local structural preflight; 08-CONTEXT.md:68-89]
3. Do installed RetroArch callbacks support the negotiated overrides and VFS behavior as expected? Header contract was read, but no frontend was run here. Verify callback variants synthetically and actual pinned route in execution. [VERIFIED: third_party/libretro/libretro.h:1715,2183-2194,6777-6825; local bundle metadata]
4. What is the measured memory high-water for this path? Source bounds are above; zlib/native/allocator overhead requires measurement during execution. [VERIFIED: 08-CONTEXT.md:58-66,248-256]

### Evidence-based planning dispositions

1. **(RESOLVED — planning disposition; observation remains UNKNOWN/BLOCKED):** Sound-ready private input availability is not established. The supplied archive's missing SM1 remains evidence, and no new matching raw baseline was inspected. Owner: 08-06-02 checks only explicitly supplied paths or the already-established accepted baseline. Stop the private ZIP-play claim if required matching main BIOS/SM1/zoom bytes are unavailable; retain blocked status and continue independent parser/frontend/docs/package work. No acquisition, synthesis, alternate BIOS or reset substitute is authorized.
2. **(RESOLVED — planning disposition; observation remains UNKNOWN):** Central-directory preflight establishes only selected structure, not expanded payload integrity. Owners: 08-02-01 implements length/CRC/pinned-digest and unique normalized-role validation; 08-06-02 applies it to the exact private route. Stop admission on wrong/missing/ambiguous identity and keep private acceptance incomplete. Metadata, helper tests and older GNMV runs cannot supply the missing observation.
3. **(RESOLVED — planning disposition; observation remains UNKNOWN):** The pinned header supplies callback semantics; installed VFS/override/notification behavior has not been exercised. Owners: 08-03-01/02 cover negotiated memory/fullpath, VFS/local fallback and deterministic BIOS lookup synthetically; 08-04-01 covers notification/fault lifecycle; 08-06-02 checks actual pinned frontend presentation and ZIP behavior. Stop the affected frontend claim if the contract cannot be honored, retaining the exact failing variant and repairing in-scope code rather than assuming support or requiring owner UAT.
4. **(RESOLVED — planning disposition; observation remains UNKNOWN/unmeasured):** The resource section supplies derived bounds, not RSS or a measured peak. Owners: 08-02-02 measures owned/zlib allocation stages and isolation; 08-03-01 releases raw buffers before native copy; 08-06-02 measures actual frontend high-water. Stop the affected invocation on source ceilings or actual host capacity; record measurement limits and escalate a concrete resource blocker without removing bounds or weakening acceptance.

These dispositions resolve planning routing only. They do not close any missing
input, payload, callback or memory observation, pass a requirement, authorize
execution, or start verification/shipping.

## Sources

### Primary (HIGH confidence)
- Local source: tools/mvs/mvs_import.c, src/libretro/libretro_core.c, src/instance.c, include/glueyneo/glueyneo.h, CMakeLists.txt and pinned local headers — current parser, ownership and target boundaries.
- [PKWARE APPNOTE 6.3.10, revised 2022-11-01](https://pkware.cachefly.net/webdocs/casestudies/APPNOTE.TXT) — descriptor forms and supported-feature distinction.
- [OWASP ASVS 5.0.0](https://asvs.owasp.org/) and [official requirements XML](https://github.com/OWASP/ASVS/blob/master/5.0/docs_en/OWASP_Application_Security_Verification_Standard_5.0.0_en.xml) — current categories.
- [RetroArch v1.22.2 libretro header](https://github.com/libretro/RetroArch/blob/v1.22.2/libretro-common/include/libretro.h) cross-checked against vendored pinned header.
- [zlib manual](https://zlib.net/manual.html) — API semantics only; fetched manual is 1.3.1, repository pin is 1.3.2.

### Secondary (MEDIUM confidence)
- Existing media/ownership docs and archived Phase 06/07 UAT — prior bounded controls and actual frontend receipt only; no new acceptance is claimed here.

### Tertiary (LOW confidence)
- Direct retrieval of the pinned MAME source returned a web cache miss. Current profile metadata ancestry is the existing local source/comment and media contract; MAME is a ROM-map reference, not hardware truth. [VERIFIED: tools/mvs/mvs_import.c:94-104; docs/mvs-media.md:1516-1518]

## Project Constraints (from AGENTS.md)

- Keep runtime code and dependencies in C by default; use C17, target CMake, CTest and existing pinned Unity. Prove platform support. Keep the native core independent from frontend/filesystem/devices/network/secrets/wall clock; use opaque per-instance state, explicit ownership, bounded buffers and deterministic time. Audit reused globals/callbacks/races/state. Keep dependencies small, pinned, licensed and documented. [VERIFIED: AGENTS.md:7-13]
- Use checked sizes and byte order; separate emulated time from host pacing; preserve hardware behavior. Keep ABI, snapshots/replay, SRAM and durable-save identities distinct and test continuation/isolation. [VERIFIED: AGENTS.md:11-13]
- Use primary sources with revision/date, uncertainty and oracle ancestry. Pair behavior changes with automated regressions and docs; retain failed/unknown outcomes and never weaken acceptance to get green. Bind release claims to exact source/config/input identities. [VERIFIED: AGENTS.md:17-21]
- Preserve licenses/notices and dependency/fixture provenance. Keep commercial media, BIOS, saves, captures and raw test results out of Git/public CI; do not expose personal absolute paths or machine/account identifiers. [VERIFIED: AGENTS.md:37-43]
- Keep CI bounded and memory-aware; reuse package consumers, measure added cost, bind releases to tested artifacts and retain the separate shipping pause. [VERIFIED: AGENTS.md:25-35; 08-CONTEXT.md:18-21,200-207]

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH — current pinned local dependencies and targets were read directly; no new package is proposed.
- Architecture: HIGH — host/native split and candidate commit are grounded in code and locked decisions.
- Pitfalls: HIGH for parser/API contracts; MEDIUM for payload membership, BIOS availability, VFS behavior and measured memory.

**Research date:** 2026-10-30  
**Valid until:** 2026-11-29, or earlier if selected input, API pin, release pipeline or phase scope changes.


