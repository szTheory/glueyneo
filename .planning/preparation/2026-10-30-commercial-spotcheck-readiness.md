# Commercial Neo Geo spot-check readiness — 2026-10-30

## Decision summary

Glueyneo can already run one accepted commercial **scene** through its local
RetroArch core: the selected Metal Slug X MVS set, selected Europe MVS v2 BIOS,
first-character Mission1 opening segment, with guest-driven controls,
composition/scrolling and representative music/firing. It is not currently an
arbitrary Neo Geo folder loader. Feeding ordinary game ZIPs to RetroArch will
not invoke the selected importer. A different title, set revision, BIOS or
container is not admitted by the current profile.

A brief private sanity play of that existing exact set is useful once the user
supplies it and the matching core is built. It can reveal an actual regression
without reopening the accepted campaign. A useful selected cohort for broader
spot checks should be chosen after inventory; no supported-title count or
full-game outcome can be promised before those attempts.

The useful next deliverable is a small, explicit **commercial compatibility
workbench**: inspect only a user-supplied folder without running games; explain
which sets are recognized and which dependencies/layouts are missing; import
recognized sets into the existing normalized format; then run a bounded,
individually selected native/frontend attempt with useful diagnostics. Start
with the existing exact set and one additional, unencrypted standard-board
candidate chosen from the supplied inventory. Adding that second profile is
essential evidence that the machine has been generalized; merely relaxing the
current media checks would mislabel a Metal Slug X machine as generic support.

This is preparation, not a milestone/phase allocation or authorization to run
media. No folder was supplied. No private media search, GUI launch, emulation,
qualification campaign, rebuild, release inspection over the network, or
runtime test was performed for this note.

## Source and evidence identities

- Inspected local checkout: `fe822b5cc4a938c9ecff6ded45203b775c880db4`.
  Findings below are source inspection at that commit, not a fresh behavioral
  pass. Existing unrelated worktree changes were preserved.
- Current workstream [STATE](../workstreams/cpu-bus-diagnostic-sdk-alpha/STATE.md)
  and [ROADMAP](../workstreams/cpu-bus-diagnostic-sdk-alpha/ROADMAP.md) say v0.2
  was archived on 2026-10-30; final plan was 07-09. No next milestone exists.
  The installed next boundary is
  `$gsd-new-milestone --ws cpu-bus-diagnostic-sdk-alpha`.
- Public SDK v0.2.3 is bound to
  `d030ad1125610fb80ed829bdb3157e589289b53b`, per current STATE and its
  [closeout](../workstreams/cpu-bus-diagnostic-sdk-alpha/milestones/v0.2-CLOSEOUT.md).
  Public v0.2.1 was the earlier diagnostic delivery at
  `fdc241e0f554d61c7a270cad141fd51c2aa2b334`. Neither identity qualifies later
  local HEAD or any uninspected local `.dylib`.
- Commercial scene acceptance belongs to archived First Playable Game
  [Phase06 verification](../milestones/ws-first-playable-game-2026-10-24/phases/06-active-title-control/06-VERIFICATION.md)
  and [Phase07 verification](../milestones/ws-first-playable-game-2026-10-24/phases/07-sound-and-scenario-qualification/07-VERIFICATION.md)
  / [UAT](../milestones/ws-first-playable-game-2026-10-24/phases/07-sound-and-scenario-qualification/07-UAT.md).
  Phase07 UAT records `verified_head: 25064032` and its separate covered-file
  evidence digest. It includes one bound user report of recognizable music and
  firing, plus machine evidence. The reports' own fingerprints, source/input
  graph and scopes govern those passes; they are not retroactive HEAD receipts.
- Current [PROJECT](../PROJECT.md) still describes pre-archive v0.2 routing.
  Current workstream STATE explicitly supersedes that routing. [README](../../README.md:3)
  and the existing SDK capability checker still describe the earlier diagnostic
  alpha. Treat that documentation mismatch as a discoverability repair, not
  evidence that later playable/state/save code is absent or broadly qualified.
  `tests/consumers/check_package.py:1187` (`check_capability_contract`) and
  `:1245` (`case_capabilities`) enforce the bounded diagnostic description;
  there is no general commercial compatibility catalogue established by it.

## What can be loaded today

| Input or behavior | Actual current contract | Consequence for a supplied folder |
|---|---|---|
| RetroArch content | `retro_get_system_info`, `src/libretro/libretro_core.c:513`, advertises `bin\|gnmv`, with in-memory content (`need_fullpath=false`). `retro_load_game:555` accepts original `GNFX` fixture bytes or a `GNMV` bundle. | A `.bin` suffix does not mean raw cartridge support. `.zip` is not a selected-game loader entrypoint. Frontend extraction cannot perform multi-role normalization. |
| Native commercial loader | `gn_build_mvs_candidate`, `src/instance.c:2776`, accepts only `GN_MVS_PROFILE_MSX`; fixed role sizes and required role sets are validated at `:2800–2845`. | The role-bundle API accepts normalized bytes, not a directory, ROM-set name, MAME database or archive. Correct size alone does not establish a title is supported. |
| Selected source importer | `mvs_import_selected_memory`, `tools/mvs/mvs_import.c:537`; `selected_sources:73`, BIOS tables `:89–105`. Exactly 13 Metal Slug X members with pinned names, lengths, CRC and SHA-1; exact `sp-s2.sp1` BIOS. | A renamed ZIP can work if its members match; another dump/revision, merged extras or another title is rejected. No broad MAME/FBNeo/FBA set compatibility follows from using MAME's metadata. |
| Canonical role ZIP | `role_for_name`, `tools/mvs/mvs_import.c:186`, maps `bios.bin`, `program.bin`, `fixed.bin`, `audio.bin`, `samples.bin`, `sprites.bin`, optional `audio-bios.bin`. | This is an already-normalized role archive for the same size/profile contract. It is not a converter for arbitrary raw ROM chips. It must not become a bypass that labels another title MSX. |
| Other formats | Complete loader dispatch is in `retro_load_game:555–703`; `retro_load_game_special:705` returns false. Importer CLI is `tools/mvs/mvs_import.c:764`. | No direct `.neo`, raw-chip folder, arbitrary single ROM, 7z, generic MAME/FBNeo/FBA resolver, merged/split parent dependency resolver, BIOS selector or AES mode is implemented there. Support for each would require an explicit contract and tests. |
| Current machine dimensions | `include/glueyneo/glueyneo.h:30–58`: 512 KiB mapped BIOS, 5 MiB program, 128 KiB fixed, 128 KiB audio program, 10 MiB samples, 48 MiB sprites; total normalized payload at most 64 MiB. | Many otherwise standard Neo Geo games have different layouts/sizes. Padding them into these constants is not admission of their real board behavior. |

The importer transforms selected program/BIOS adjacent bytes, concatenates
sample ROMs and interleaves even/odd C-ROM lanes. The precise role map and
source ancestry are documented in [mvs-media.md:35–211](../../docs/mvs-media.md:35).
This is the difference between an ordinary ROM archive and the input the core
currently consumes.

Selected import is:

```text
mvs_importer --selected <game.zip> <board-bios.zip> <private-output.gnmv>
```

The exact `sm1.sm1` audio BIOS is optional for import, but required for the
useful selected sound/reset path. A v1 bundle is explicitly rejected by
RetroArch with `missing audio BIOS` (`libretro_core.c:611`). Version 3 includes
the exact `000-lo.lo` board Y-zoom table. Without it, v1/v2 cannot render visible
fractional-Y sprites and return unsupported-profile; use the complete selected
v3 bundle for this scene. V3's native schema allows audio BIOS to be absent;
that structural acceptance must not be presented as sound-ready media. Neither
board file is synthesized. See `docs/mvs-media.md:70–132` and `:1548–1579`.

Importer ZIP support is deliberately bounded ZIP32 stored/DEFLATE, not every
ZIP feature: encrypted entries, ZIP64, multidisk archives, descriptors, unsafe
names, overlap/metadata ambiguity and bad integrity are rejected. The selected
game archive permits no extra members; BIOS extras must be flat, bounded and
fully validated. Source ceilings are 96 MiB per archive, 128 MiB combined
compressed/expanded input, 64 entries per archive and 8 MiB per source member.
See `mvs_import.c:24–47`, `:537–682` and `docs/mvs-media.md:105–211`.

## Runtime and frontend limits that importing cannot solve

| Area | Source-backed limit | Required interpretation |
|---|---|---|
| 68000 | `experiments/owned_cpu/SUBSET.md:1–40` owns the expanded supported instruction/EA list. `:295–306` explicitly returns `OWNED_CPU_UNSUPPORTED_OPCODE` for valid unimplemented encodings; exact `0x4afc` remains excluded. `src/instance.c:395` retains a structured CPU failure classification. | Current code is much broader than README's original diagnostic table, but it is still not a complete 68000. Another scene or game may hit an unimplemented form. A real game fault needs a focused reproducer and public synthetic regression. |
| Cartridge hardware/protection | `src/instance.c:1090–1163` implements the Metal Slug X address decoder, command state and table read at program address `0x0dedd2`, including a work-RAM selector at `0x10f00a`. `:1403–1425` implements the selected simple bank selector. | The MSX profile installs title-specific behavior. No general protection/decryption or board-family dispatcher is established by these paths. Before another title, select its board behavior explicitly; do not apply MSX protection indiscriminately. Source/MAME uncertainty in this selector remains uncertainty. |
| Board/input/peripherals | P2 controls are fixed released input (`src/instance.c:761–804`, `:1187`, `:1311`). Header input mask `include/glueyneo/glueyneo.h:31–45` exposes coin1, P1 start/directions/A–D only. Status fixes MVS type and absent memory card. | P2 play, AES behavior, memory cards and other controllers/peripherals need separate work. Mapped bus/register coverage is bounded; unknown reads should remain diagnosed rather than silently guessed. |
| Rendering | `gn_private_mvs_render_frame_preflight`, `src/instance.c:6141`, requires 320×224 and the fixed region size; renderer follows current palette/VRAM/sprite state. `docs/mvs-media.md:1574` explicitly excludes title-specific fixed banking. | Sprite/FIX composition and scrolling are accepted for the opening scene. Full-game, other screen modes, line-exact raster effects, analog RGB and every graphics/protection family remain unqualified. A 320×224 frame is not a compatibility verdict. |
| Audio | `docs/audio-contract.md:1–9`, `:50–117` define 48 kHz caller-owned PCM, per-instance clocks/converter state and partial-error behavior. Public original fixture exercises SSG/ADPCM-B; separate selected scene supplies representative music/fire evidence. | Do not infer full FM/ADPCM-A family accuracy, every sound driver or later music from that fixture or one recognizable scene. Preserve Z80/YM diagnostics, command causality, isolation and timing when extending support. |
| Timing/performance | MVS frame budget is 202,752 68000 clocks; libretro reports `12000000 / budget` (`libretro_core.c:522`). The sound capacity proof and carry account atomic instruction excess (`audio-contract.md:73–87`). Phase07 UAT records unmeasured slowdown under concurrent host development load. | Host-load symptoms have no measured attribution. Preserve guest slowdown and deterministic time; profile representative native/frontend work before optimizing or changing pacing. |
| Frontend errors | Import errors are split at `mvs_import.c:687–705`; load errors at `libretro_core.c:568–650`. `retro_run:795–817` logs a bounded first runtime failure and submits a fresh blank frame. | Missing BIOS, wrong set, malformed container, unsupported CPU/board event, rendering failure and host performance are different findings. A blank screen needs a visible actionable diagnosis; a folder workbench should not label all of these “game failed.” |

The accepted frontend is pinned RetroArch 1.22.2 macOS arm64 with its recorded
configuration, not any app with the same version string. The source has a
self-contained libretro target (`CMakeLists.txt:256–274`); no local installed
core's provenance/freshness was measured for this note. Native continuation,
durable SRAM and frontend save policies were accepted later for their own
bounded profiles/environments; they do not prove new titles. See current
workstream STATE and `docs/frontend-continuation.md`.

## Feasible workflow after a folder is supplied

1. Inspect only the supplied root, with explicit recursion/symlink and resource
   rules. Produce a private local inventory and a public-safe summary of format,
   recognized profile, missing roles/parent/BIOS and unsupported reason. Do not
   launch anything during discovery. Existing `identify_archive` in
   `tools/mvs/qualify_local_boot.py:501` already recognizes only the exact
   selected game/BIOS from bytes; it is a useful bounded primitive, not a
   ready-made general library scanner.
2. For an exact existing set, build the checkout's importer and normal core in
   a fresh build directory, and record their source/configuration identity.
   Existing CMake recipe: configure with `GLUEYNEO_BUILD_TESTS=ON`, then build
   targets `mvs_importer` and `glueyneo_libretro` with bounded parallelism.
   The importer is currently declared inside the test block
   (`CMakeLists.txt:476`, `:845`); it is not an installed user-facing importer.
   This packaging friction should be repaired before promising a simple SDK
   folder workflow. These are proposed future commands, not builds run here.
3. Import to a fresh private output, preserving source archives and distinguishing
   unsupported/missing/invalid/limit errors. Validate that the result contains
   audio BIOS and zoom roles. Load that `.gnmv` in the matching local core in
   RetroArch; retain an isolated config/save directory so experiments do not
   overwrite an existing frontend user's saves or settings.
4. Use a bounded native attempt first when diagnosing a new candidate. Record
   the first fault and consumed guest clocks, then test the actual frontend seam
   where needed. Existing private qualifier is tightly bound to the selected
   title/scene and its acceptance graph; do not relabel another title's result
   through it. Retain failed attempts and create a distinct experimental result.
5. Brief normal gameplay feedback is optional discovery: “this title boots,
   movement feels wrong here, sound drops here” is useful. It is not recurring
   manual acceptance work or proof of deterministic causality. Turn reproducible
   issues into focused synthetic CPU/board/API regressions and bounded private
   integration checks. Preserve accepted earlier scene receipts; rerun only
   affected checks after relevant changes.

This workflow can presently reach the admitted exact set. Arbitrary other files
can presently receive a truthful unsupported result; making them execute is
additional implementation, not a different command-line option.

## Recommended deliverable order and alternatives

| Order / option | Useful output | Tradeoff and acceptance boundary |
|---|---|---|
| First: inventory/import/diagnostics workbench | Read-only scoped folder inspection; explicit set/layout/BIOS recognition; installed standalone importer; safe private outputs; source-bound normal core; clear unsupported and first-fault reports. Existing set remains a regression anchor. | Immediately makes the supplied collection actionable without claiming a compatibility count. Prefer small C metadata/normalization modules plus a host-side local coordinator over embedding filesystem/archive policy in the native core. |
| Then: one additional standard-board candidate | Real variable region extents, explicit board/profile descriptor, conditional protection, input/layout checks and one bounded title/attract/control/sound attempt. Choose an unencrypted, ordinary control title whose exact supplied set is known; smaller media and fewer special devices reduce first-fault ambiguity. | This is the minimum useful test of generalization. Candidate selection needs the actual supplied inventory; no title is declared compatible here. Keep manifest/state/save identities explicit when profile semantics change. |
| Then: a small contrasting candidate matrix | Additional program sizes/banking, sound use, graphics effects and perhaps a second input/player path, each named by exact set and observed progress. | Broader signal than repeatedly extending the same opening scene. Each observed fault chooses the next runtime slice; do not pre-promise full-game completion. |
| Later: protected/encrypted families, alternate BIOS/AES/peripherals | Explicit family-specific decryption/protection, BIOS/platform choices and relevant rendering/audio differences. | More research, rights/provenance review and coverage. A generic ZIP menu cannot substitute for these implementations. |
| Alternative: performance-first | Profile current representative native/frontend scene; repair measured bottlenecks, preserving time and output. | Valuable if current usability is the user's priority, but it does not unlock another set and should not be advertised as broad compatibility. |
| Alternative: real shared-host consumer-first | Exercise the installed native API in the intended shared host, retaining C ownership and deterministic timing. | Improves integration readiness; less direct value for the immediate RetroArch collection request. |

Recommendation: inventory/workbench plus one additional standard-board slice,
then choose compatibility expansion or measured performance from the findings.
Do not make full ISA coverage, universal archive support, full-game certification
or replacing the already-admitted private-interface C++14 ymfm dependency a
prerequisite for this bounded deliverable. Keep owned runtime/default modules in
C; keep archive/filesystem/GUI/device/pacing policy in the host/tool boundary.

## Adversarial review

- **Technical:** accepting arbitrary normalized sizes under MSX can execute with
  the wrong protection map, BIOS overlay or graphics banking. Require explicit
  board semantics and reject unknown families; a loader pass and stable frames
  do not prove meaningful guest progress. CPU subset success on one scene does
  not predict later instructions. Separate input format recognition, native
  load, boot, active controls, sound and observed duration in every result.
- **Safety/privacy:** a supplied folder authorizes scoped local inspection,
  not a disk-wide media search, public upload or redistribution. Keep commercial
  inputs, normalized bundles, save states, hashes, screenshots, PCM and raw logs
  private. Preserve ZIP resource/extent/integrity checks, no path extraction,
  nonoverwriting output and explicit cancellation. Do not silently fetch a BIOS,
  decrypt unknown families or copy emulator implementation without license and
  immutable provenance review. Public metadata is identification evidence,
  not a redistribution right or hardware oracle.
- **UX:** distinguish “unrecognized set/layout,” “missing selected BIOS,”
  “unsupported archive feature,” “recognized but runtime unsupported,” and
  “ran this bounded scene.” Explain the next action in ordinary language.
  Do not present internal qualification campaigns, retired finite observation
  protocols or repeated screenshot labeling as the way to play. Expose the
  ordinary core separately from observation/test builds and record which was
  actually launched. Keep private saves/configuration isolated per experiment.
- **Evidence/cost:** preserve first failures and already accepted receipts;
  use the cheapest direct regression for the defect, then the affected seam.
  No new public CI should need commercial media. Public fixtures can test
  variable extents, board dispatch, import rejection, lifecycle, isolation and
  failure reporting. Local bounded private attempts test actual guest progress;
  optional feedback identifies subjective defects. Neither is hardware truth.

## Verification of this preparation

The report was checked against tracked source entrypoints and archived receipts
at the inspected commit. Relative Markdown targets and cited source line starts
were checked for existence; the report was scanned for private absolute paths,
local media identities and credentials. This is a document/source review only;
it adds no build, runtime, compatibility, current binary, performance or new
release qualification. No canonical scope, phase allocation or runtime code was
changed.
