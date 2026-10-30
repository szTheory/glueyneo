# First play from a local build

This guide installs the Libretro adapter built from this source tree. The
published native SDK archives are not RetroArch cores, and this project has no
released Libretro core/info pair yet. A recognized `.zip` extension is not a
general compatibility claim: selected ZIP and private media acceptance remain
pending. No game or BIOS files are included. Use media only when you have the
right to use it.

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

The loader checks archive structure, required members, sizes and public
source-metadata identities before preparing content. Passing those checks
would establish only this bounded source route. It does not establish general
Neo Geo support or a public playable-game result.

## Load content

Select **Load Core → Glueyneo**, then **Load Content** and choose a file with a
supported suffix:

| Suffix | Route |
| --- | --- |
| `.bin` | Legacy bounded diagnostic content; it is not a game image. |
| `.gnmv` | A self-contained normalized MVS bundle in a supported version. |
| `.zip` | The selected MVS ZIP importer, with `neogeo.zip` found as described above. |

The ZIP route needs the frontend to provide the selected file's full path. Use
**Load Content** with the ZIP file itself; do not extract it first. The set,
BIOS bytes, and acceptance status remain narrow and source-controlled. A
content load can fail even though RetroArch lists `.zip` as a recognized
extension.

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

Frontend keyboard bindings depend on your RetroArch input configuration.
Check **Settings → Input → Port 1 Controls** if you use a keyboard or want to
change the pad mapping.

## SRAM and save states

RetroArch's SRAM file and a save-state file hold different things. SRAM is the
game's battery-backed progress. A save state captures the machine and can also
restore the older SRAM bytes from the moment the state was saved.

| RetroArch setting | Loading an older state does this |
| --- | --- |
| `block_sram_overwrite = false` | Restores historical machine state and historical SRAM. |
| `block_sram_overwrite = true` | Restores machine state but preserves current SRAM, creating a hybrid. This is not an exact historical continuation. |

These are the two observed policies for the pinned local RetroArch route; the
second also depends on the frontend's SRAM backup allocation. The core does
not write or rename the frontend's save files. RetroArch may associate SRAM and
state files with the selected archive path, so moving or renaming a ZIP can
change which progress files it finds. Keep the content path stable, and back up
your own SRAM and state files before reorganizing them.

## If loading fails

RetroArch may unload current content before it tries a replacement. If the new
content is rejected, Glueyneo returns a load error and no machine remains
loaded; the previous machine is not restored automatically. Re-select known
content to retry. The separate SRAM and state files are owned by RetroArch.

| Message or symptom | Check |
| --- | --- |
| Europe firmware was not found | Put a complete `neogeo.zip` in the configured System/BIOS directory, or beside the selected game ZIP. |
| Europe BIOS, SM1, or zoom data is missing or incompatible | Confirm the `neogeo.zip` contains the required member and that its bytes match the supported source metadata. |
| Game ZIP is unsupported or incomplete | The loader accepts only its selected set. Check the archive and use a supported ZIP32 archive with the expected complete set. |
| ZIP cannot be read, is malformed, or exceeds limits | Check file access and archive integrity; use a plain ZIP32 archive within the documented limits. |
| `.bin` or `.gnmv` cannot be read | Check the selected file path, permissions, and whether the file is the expected bounded format. |

The adapter reports fixed recovery text without printing local paths, member
names, or content hashes. For native SDK lifecycle details and developer
evidence, see [ownership and errors](ownership-and-errors.md),
[frontend continuation](frontend-continuation.md), and the
[SDK testing guide](testing.md).
