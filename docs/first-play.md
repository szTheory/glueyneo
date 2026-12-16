# First play from a local build

This guide installs the Libretro adapter, either from the official v0.4.0 player
archive or from this source tree. The official v0.4.0 player archive is a
schema-v2 release that pairs the matching Libretro core with its `.info`
metadata; the published native SDK archives are not RetroArch cores. Start with
the selected Metal Slug X (MSX) ZIP and its locally qualified opening route
below. Qualification covers that bounded route in RetroArch 1.22.2 on macOS
arm64; other titles, routes and frontend platforms remain unqualified. The
later-revision Last Blade 2 source profile is also implemented; its
current-source route, audio, fresh-process restore and both SRAM policies pass
the same bounded local macOS arm64 qualification with privately retained
receipts. Its private media acceptance, other frontend platforms and general
game compatibility remain pending. No game or BIOS files are included.
Use media only when you have the right to use it.

## Install the official player archive

The official v0.4.0 player archive is an unsigned and not-notarized schema-v2
release. It is separate from the native SDK archives. Download
`glueyneo-player-0.4.0-<platform>.tar.gz` and its `.sha256` sidecar, verify the
sidecar, then extract the `core/` and `info/` members and cross-check the
release `release-manifest.json`:

```sh
shasum -a 256 -c glueyneo-player-0.4.0-macos-arm64.tar.gz.sha256
tar -xzf glueyneo-player-0.4.0-macos-arm64.tar.gz
# archive members: core/, info/, docs/first-play.md, LICENSE, licenses/,
# artifact-manifest.json; release-manifest.json lists the exact digests
```

Follow the [macOS install guide](install-macos.md) for the `cores/`, `info/`
and `system/` destinations. That guide also covers the `neogeo.zip` roles, the
Load Core → Glueyneo → Load Content route, and the `glueyneo: MVS first fault:`
line. It contains no game or BIOS files. The source-build route below remains
the development path.

## Build the core and metadata

Build on the same operating system and architecture where you will run
RetroArch:

```sh
cmake --preset owned-debug
cmake --build --preset owned-debug --target glueyneo_libretro
```

The core and matching metadata are generated together. The expected core file
name by platform is:

| Platform | Core file |
| --- | --- |
| macOS | `glueyneo_libretro.dylib` |
| Linux | `glueyneo_libretro.so` |
| Windows | `glueyneo_libretro.dll` |

The build places the core at `build/owned-debug/glueyneo_libretro` with the
platform extension and the matching info file at
`build/owned-debug/generated/glueyneo_libretro.info`. The info file's display
version includes the release version and exact source identity when Git is
available; a Gitless development build says `unknown-development`. Keep this
core/info pair together.

When installing with CMake, the core goes under
`${CMAKE_INSTALL_LIBDIR}/libretro`, the info file under
`${CMAKE_INSTALL_DATADIR}/libretro/info`, and this guide under
`${CMAKE_INSTALL_DATADIR}/doc/Glueyneo` within the install prefix. For a manual
install, copy the built core to RetroArch's core directory and the generated
info file to its core-info directory.

In RetroArch, open **Settings → Directory** and check the configured **Core**,
**Core Info**, and **System/BIOS** directories. Install the matching files in
the first two directories, then refresh the core list or restart RetroArch.
If Glueyneo is not listed, confirm the core file matches this computer and the
info file came from the same build.

## Place firmware for raw MVS ZIP

The `neogeo.zip` metadata entry is marked optional (`firmware0_opt = true`)
for the core overall because the legacy `.bin` diagnostic and self-contained
`.gnmv` bundle need no external firmware. The raw MVS `.zip` route does require one complete, compatible
`neogeo.zip` containing all three roles:

| Required role | Member in `neogeo.zip` |
| --- | --- |
| Europe MVS main BIOS | `sp-s2.sp1` |
| SM1 audio BIOS | `sm1.sm1` |
| Zoom lookup data | `000-lo.lo` |

Keep the firmware files inside the single ZIP archive; do not extract them.
Place `neogeo.zip` in RetroArch's **System/BIOS** directory. Search order is
system directory first; the adapter checks beside the selected game ZIP only
when there is no `neogeo.zip` there. A present but unreadable or incompatible
system copy is reported as an error; it does not silently fall back to the
neighboring copy.

### Selected Last Blade 2 profile

The selected later-revision Last Blade 2 profile is MVS/AES ID-0243
(`lastbld2`); the exact pinned member identities and transforms are listed in
the [media contract](mvs-media.md#later-revision-last-blade-2-source-map).
The importer uses all eight normalized roles: BIOS, program, fixed, audio
program, samples, sprites, audio BIOS and Y-zoom. It verifies member identity
by pinned content metadata, so verified renamed members are allowed. Safe flat
extras and an unambiguous merged archive can be accepted only when the pinned
members produce one complete target image. Competing complete images,
conflicting aliases, incompatible role members, malformed ZIP structure and
resource-limit overruns are rejected. The selected importer limits both ZIPs
to 96 MiB each and 128 MiB combined, 64 entries per archive, 8 MiB per expanded
entry, 134 MiB combined expanded input, 3,968 identity comparisons, and a
70 MiB plus 112-byte normalized LB2 bundle. These are parser bounds, not an RSS
cap or a claim about arbitrary archives.

To try this additional source profile, use **Load Content → select the intact
Last Blade 2 ZIP**. RetroArch looks for `neogeo.zip` in System/BIOS first and checks beside
the selected game ZIP only if no system copy exists. These source and loader
checks do not publish a private-media route or establish general Neo Geo
compatibility. The current-source actual route/audio and restore acceptance
passed at the settled source with privately retained receipts; Plan 09-01's
earlier local route/audio evidence remains historical provenance.

## Load content

Select **Load Core → Glueyneo**, then **Load Content** and choose a file with a
supported suffix:

| Suffix | Route |
| --- | --- |
| `.bin` | Legacy bounded diagnostic content; it is not a game image. |
| `.gnmv` | A self-contained normalized MVS bundle in a supported version. |
| `.zip` | The selected MVS ZIP importer, with `neogeo.zip` found as described above. |

The ZIP route needs the frontend to provide the selected file's full path. Use
**Load Content** with the ZIP file itself; do not extract it first. The game
and BIOS bytes remain user-supplied. A content load can fail even though
RetroArch lists `.zip` as a recognized extension.

## Play the qualified Metal Slug X opening

With the matching core/info pair installed and the complete `neogeo.zip` in
place, choose **Load Core → Glueyneo**, then **Load Content** and select the
intact supported Metal Slug X ZIP. No manual extraction or GNMV conversion is
needed. Use **Select** to insert a P1 coin, **Start** to begin, and **B**
(Neo Geo Button A) to confirm the first character. Use Left/Right and **B** to
move and fire through the Mission 1 opening; the control table below shows the
full P1 mapping.

Local qualification covers that first-character opening's movement, firing and
release, combined movement/fire, scrolling/composition and representative
music/firing sound. It does not establish full-game, other-character, other-host
or original-hardware accuracy. The local source result also does not qualify
an unpublished or differently built player archive.

## Controls

The core reports these P1 controls through the Libretro input descriptors:

| RetroPad input | Emulated line |
| --- | --- |
| Up | P1 Up |
| Down | P1 Down |
| Left | P1 Left |
| Right | P1 Right |
| B | P1 Button A |
| A | P1 Button B |
| Y | P1 Button C |
| X | P1 Button D |
| Select | Coin 1 |
| Start | P1 Start |

For the additional Last Blade 2 first-match route, use **Select** for P1 coin, **Start**,
direction and **B** for P1 Button A, then release each control between the
scheduled inputs.
The actual current-source Last Blade 2 first-match route passed the bounded
local qualification with privately retained receipts; the earlier route remains
historical provenance. This limited
first-exchange route does not establish a full game, later stage, roster,
opponent-two route, or hardware result. Frontend keyboard bindings depend on
your RetroArch input configuration. Check **Settings → Input → Port 1
Controls** if you use a keyboard or want to change the pad mapping.

## SRAM and save states

RetroArch's raw `SAVE_RAM` view and a save-state file hold different things.
Raw SRAM is the 65,536-byte battery-backed MVS region exposed by the adapter.
A save state captures machine state and may restore the historical SRAM bytes
from its capture point. These frontend files are separate from the native
`GNSV` v1 durable-save envelope and receipt/acknowledgement API.

| RetroArch setting | Loading an older state does this |
| --- | --- |
| `block_sram_overwrite = false` | Restores historical machine state and historical SRAM. |
| `block_sram_overwrite = true` | Restores machine state but preserves current SRAM, creating a hybrid. This is not an exact historical continuation. |

The second policy depends on the frontend's SRAM backup allocation. Current
LB2 fresh-process restore and both policies passed the bounded local
qualification at the settled source with privately retained receipts. State capture is
requested at a neutral completed-frame boundary. The continuation check uses a
fresh process with the same pinned input and an independent reset-prefix
witness. Periodic autosave is disabled during state operations so a background
writer does not overlap restore. None of these state operations demonstrates
crash durability or a native `GNSV` acknowledgement. Native GNST snapshot,
replay, durable-save, public-ABI, profile and configuration compatibility
identities remain separate; see [frontend continuation](frontend-continuation.md)
and the [native save contract](native-save.md). The core does not write or
rename RetroArch's files. RetroArch may associate SRAM and state files with the
selected archive path, so keep that path stable and back up personal files
before reorganizing them. Keep in mind that renaming a ZIP can change which
SRAM and state files RetroArch associates with it.

## If loading fails

RetroArch may unload current content before it tries a replacement. If the new
content is rejected, Glueyneo returns a load error and no machine remains
loaded; the previous machine is not restored automatically. Re-select known
content to retry. The separate SRAM and state files are owned by RetroArch.

| Message or symptom | Check |
| --- | --- |
| Europe firmware was not found | Put a complete `neogeo.zip` in the configured System/BIOS directory, or beside the selected game ZIP. |
| Europe BIOS, SM1, or zoom data is missing or incompatible | Confirm the `neogeo.zip` contains the required member and that its bytes match the supported source metadata. |
| Game ZIP is unsupported or incomplete | Glueyneo loads the verified Metal Slug X (`mslugx`), The Last Blade 2 (`lastbld2`), Last Resort (`lresort`), Neo Bomberman (`neobombe`) and The Last Blade (`lastblad`) sets. Check the archive and use one of those complete ZIP32 sets. |
| ZIP cannot be read, is malformed, or exceeds limits | Check file access and archive integrity; use a plain ZIP32 archive within the documented limits. |
| `.bin` or `.gnmv` cannot be read | Check the selected file path, permissions, and whether the file is the expected bounded format. |

The adapter reports fixed recovery text without printing local paths, member
names, or content hashes. For native SDK lifecycle details and developer
evidence, see [ownership and errors](ownership-and-errors.md),
[frontend continuation](frontend-continuation.md), and the
[SDK testing guide](testing.md).
