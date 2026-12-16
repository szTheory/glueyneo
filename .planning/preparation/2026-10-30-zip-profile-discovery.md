# Ordinary ZIP loading and Last Blade 2 discovery — 2026-10-30

## Recommendation and boundary

Make the immediate product path **load an ordinary supported game ZIP in
RetroArch, resolve the required BIOS archive, play, and receive actionable
errors**. Last Blade 2 is the chosen next commercial target. Retain Metal Slug X
as the existing regression anchor; replacing Last Blade 2 with it, or another
easier title, is a scope decision requiring the user. A successful ZIP adapter
alone cannot deliver Last Blade 2: the native machine currently admits only
the fixed MSX profile.

Build this as a shared, bounded C media-normalization component used by the
standalone importer and libretro host adapter. Keep the native emulator's
existing caller-owned region interface free of filesystems, archives, GUI,
devices and host time. This gives Playstead the same media pipeline later
without making Playstead integration a prerequisite for personal RetroArch use.
An early usable delivery can expose ordinary ZIP/BIOS loading for the existing
MSX scene before Last Blade 2 is accepted. Label those delivery scopes
separately; Last Blade 2 remains the explicit second target, with no arbitrary
extra cohort or compatibility-count promise.

Research inspected source while local HEAD advanced from
`fe822b5cc4a938c9ecff6ded45203b775c880db4` to
`689d2e480bd5a5da084e2f8c744c34f4eeaf7754`. No runtime implementation was changed.
Only the two relevant supplied ZIP directories were read; no ROM payload was
decompressed, collection hashed or game executed. Private inventory details and
the supplied absolute root remain outside this report. Directory names/sizes
cannot validate bytes or establish a compatible revision. Earlier accepted
scene/release claims remain bound to their own receipts, as summarized in the
[readiness note](2026-10-30-commercial-spotcheck-readiness.md).

## Loading contract: avoid a frontend extraction trap

Current `retro_get_system_info` advertises `bin|gnmv`,
`need_fullpath=false`, `block_extract=false`; `retro_load_game` requires
`game->data` and parses GNFX/GNMV only
([libretro_core.c:513](../../src/libretro/libretro_core.c:513), `:555`).
Merely adding `zip` would leave frontend extraction and BIOS acquisition
undefined.

The pinned [official libretro header](https://github.com/libretro/libretro-common/blob/2b96a82bd8479bb3547d271e1eefadc82dd2161e/include/libretro.h)
owns these rules; local copies are at
`third_party/libretro/libretro.h:6760–6803`, `:2180–2265`, `:835–854`:

- `block_extract=true` keeps the archive intact for the core's parser.
- `need_fullpath=false` guarantees bytes but permits a null path. This is enough
  for a complete game ZIP plus BIOS found in the system directory; it cannot
  guarantee discovering a sibling parent archive.
- `need_fullpath=true` guarantees a path; bytes/size are invalid. The adapter
  must perform bounded file reads, preferably through frontend VFS when
  supported. A path is not permission to follow archive member paths or search
  the filesystem.
- `SET_CONTENT_INFO_OVERRIDE` permits per-extension loading modes, negotiated
  during `retro_set_environment`; unsupported callbacks need a deliberate
  fallback. `GET_GAME_INFO_EXT` supplies archive/path details when negotiated.
- `GET_SYSTEM_DIRECTORY` may succeed with a null directory. It is the intended
  BIOS/configuration location. `GET_CONTENT_DIRECTORY` is a deprecated alias for
  the **core assets** directory, not the selected game's parent directory
  (`libretro.h:1277`). Derive a sibling directory from a real content path.

Recommendation: ordinary ZIP content uses fullpath and blocks extraction;
preserve GNFX/GNMV in-memory behavior through an extension override where
supported, with a tested fullpath reader fallback. This slightly broadens host
I/O but gives dependable adjacent BIOS/parent resolution. Keep both loading
modes in the shared adapter seam tests. If shortest initial implementation
instead keeps ZIP in memory, explicitly require BIOS in the system directory
and reject unresolved split sets rather than claiming sibling discovery.

BIOS search should have documented precedence: configured frontend system
directory, then selected content's directory when available. Validate the
chosen bytes against the admitted BIOS profile. Report a wrong/incomplete
system archive and the next action instead of silently selecting a different
BIOS from elsewhere. No recursive search, automatic downloads, or implicit
UniBIOS/AES selection. Saves belong in the frontend save policy, never the BIOS
directory. Include named missing members and user-facing frontend messages;
ordinary users should not need debug logs to distinguish missing firmware from
unsupported guest execution.

## Last Blade 2 is feasible as a standard-board target, not proven playable

The pinned primary metadata is MAME
`31e52312c59e4d60d70235118bcbccd220f5232e`,
[`ROM_START(lastbld2)` at lines 8452–8478](https://github.com/mamedev/mame/blob/31e52312c59e4d60d70235118bcbccd220f5232e/src/mame/snk/neogeo.cpp#L8452-L8478).
Its declaration has word-swapped P ROMs, ordinary interleaved C ROMs, 128 KiB
S/M ROMs and four contiguous 4 MiB sample ROMs. The `GAME` registration at
line 12015 selects `neobase`/`empty_init`, unlike MSX's specialized machine.
The [standard cartridge source](https://github.com/mamedev/mame/blob/31e52312c59e4d60d70235118bcbccd220f5232e/src/devices/bus/neogeo/rom.cpp)
provides ordinary ROM access. This supports a standard-board/no-MSX-protection
implementation hypothesis; it is reference-emulator evidence, not hardware or
Glueyneo gameplay evidence. Upstream implementation code was not copied.

| Region/resource | Current MSX profile | Last Blade 2 metadata / implication |
|---|---:|---|
| Program | 5 MiB | 5 MiB; existing ordinary 1 MiB banking is a candidate for reuse. |
| FIX/audio program | 128 KiB each | Same source extents; preserve existing Z80 bank mapping rather than copying MAME's expanded/reloaded allocation literally. |
| Samples | 10 MiB | 16 MiB: exact loader size and importer allocation must change per profile. |
| Sprites | 48 MiB | 48 MiB: decoder extent is familiar, but other scene effects remain untested. |
| Complete normalized payload | At most 64 MiB | **70 MiB** with the existing 512 KiB mapped BIOS plus SM1 and Y-zoom roles. All three layers' caps need coherent changes. |

The 70 MiB figure follows public region declarations and existing normalized
board-role sizes, not supplied archive contents. Current caps are in
`include/glueyneo/glueyneo.h:49–58`, `tools/mvs/mvs_import.c:35–47`,
`src/libretro/libretro_core.c:567–575`; exact sizes/profile rejection are in
`gn_build_mvs_candidate`, `src/instance.c:2776–2845`. Use explicit per-profile
limits with checked aggregate arithmetic; do not globally remove ceilings.
Measure peak memory because archive bytes, normalized storage, native owned
copies, prior image during replacement and sprite decode storage can coexist.

The selected BIOS remains a separate identity decision. The current Europe
MVS v2 BIOS is a sensible first retained choice. MAME's
`NEO_BIOS_AUDIO_128K` macro (`neogeo.cpp:2304`) explicitly loads `sm1.sm1`.
The current accepted sound baseline boots Z80 from audio BIOS, so an archive
lacking that dependency cannot become sound-ready by substituting game M1 or
synthesizing SM1. Directory-only inspection found `sm1.sm1` absent from the
supplied board ZIP; this is a private-media prerequisite, not a code failure.
No download or synthesized replacement is proposed. New hardware/source
evidence could justify a different future reset contract, but this research
does not establish one. Y-zoom remains required for fractional scaling.

Modern MAME and primary FBNeo
[`lastbld2RomDesc`](https://github.com/finalburnneo/FBNeo/blob/14b0051398ff173f73ba0dba304c55db68f17582/src/burn/drv/neogeo/d_neogeo.cpp#L7321-L7350)
agree on this public layout. Do not infer bytes from extensions or a ZIP's
basename. Support safe renamed members by unique verified length/CRC plus
payload SHA-1 against pinned metadata, with explicit alias/ambiguity rules.
Only decompress/hash the selected candidate during authorized loading, not the
whole collection during discovery. A different revision needs its own metadata.

Runtime work extends beyond media: disable MSX's protection decoder/table
addresses (`src/instance.c:1090–1163`) for the standard board; test ordinary
bank switching (`:1403–1425`, `src/mvs/mvs_bus.c:144–187`). The renderer already
handles the matching FIX/sprite extents, but line-specific effects and actual
fight composition need evidence (`instance.c:6141`). Sample callbacks accept
addresses against owned size (`mvs_bus.c:447`); that is not proof of this sound
driver or all sample-bank behavior. The owned 68000 remains a supported subset
(`experiments/owned_cpu/SUBSET.md:295`); new opcodes/board reads must produce
focused regressions. P1 controls exist; P2 currently stays released
(`instance.c:1187`, `:1311`). Decide whether initial personal gaming requires
two-player play explicitly rather than burying the omission.

## Reuse and tradeoffs

| Option | Advantage | Cost / recommendation |
|---|---|---|
| Shared existing C ZIP32 parser + pinned zlib inflater, profile metadata, adapter I/O | Small dependency tree; reuses extent, CRC, bounds and mutation tests; same importer for RetroArch and later Playstead. | Recommended. Extract parser from CLI/source-table coupling; replace `find_source`/`expected_size` with explicit profile data. Keep emulator target free of zlib. |
| External import to GNMV only | Cheapest technical reuse; existing adapter unchanged. | Useful developer tool, fails the user's ordinary-ZIP gaming goal as the final product. |
| New general archive library/database | Broader compression/catalogue machinery. | Additional code/licensing/update burden without solving CPU or board gaps; defer until demonstrated unsupported container demand. |
| Universal merged/split/clone support immediately | Broad collection convenience. | More ambiguity, parent search and resource accounting. Start complete recognized parent set + BIOS; add explicit named parent lookup only when a selected target requires it. |

Current `parse_source_zip` (`mvs_import.c:438`) rejects unknown game members
before profile identification. Separate structural parsing from membership
selection. Preserve duplicate/unsafe-name, local/central consistency, overlap,
ZIP64/encryption/descriptor rejection, stored/DEFLATE handling and decompression
limits. Accept legitimate DEFLATE hint bits consistently. Merged archives may
contain extra revisions; select a unique complete profile or report ambiguity.
Split clones require a bounded metadata-declared parent chain and aggregate
limits, not directory-wide guessing. No extraction to disk is needed. Reuse
existing selected-import, fuzz/mutation, native load/recovery and libretro
callback tests, with synthetic public bytes; keep private game outputs private.

## State/API consequences and testable product requirements

Introduce an explicit standard-board/title profile rather than masquerading as
`GN_MVS_PROFILE_MSX`. Existing media identity, state envelope, compatibility
query, durable-save and frontend gates hardcode MSX
(`instance.c:1913`, `:3794`, `:3853`, `:4080`, `:4471–4494`, `:6325`).
Region descriptors already carry extents; adding a profile need not change
existing C struct layout. Preserve old loading behavior, document new bounds,
and add APIs/versioned descriptors only where existing contracts cannot express
the new profile. State format, replay behavior, public ABI and durable-save IDs
are distinct decisions. Never relabel old snapshots; retain explicit rejection
of foreign media/board/configuration. Avoid disabling serialization merely to
hide missing integration: current adapter load requires valid state capacity
and save RAM (`libretro_core.c:641–659`).

Minimum acceptance should require loading the selected ordinary ZIP without a
user conversion step; deterministic BIOS lookup and actionable missing-file
errors; exact profile recognition and atomic failure recovery; Last Blade 2
boot/title, coin/start, character selection, an interactive fight with attacks,
release and representative audio; reset/unload/reload and bounded state/save
continuation; retained MSX regression behavior. Automate causal controls and
fault regressions first. Brief normal play can identify subjective defects;
full-game completion, every fighter/stage, universal sets, AES, hardware fidelity
and broad host performance remain outside those claims unless separately
required and measured.

Unknowns now are exact supplied bytes, complete firmware availability, first
unsupported guest events, later fight/render/audio paths, frontend path/VFS
behavior and measured memory/performance. Implement a bounded first-fault path
before a long campaign. If Last Blade 2 proves substantially harder, report the
concrete blocker and choices; an easier fallback must not silently replace the
selected goal. Stop at the user's milestone boundary with these choices clear.
