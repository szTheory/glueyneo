# Glueyneo player release — macOS arm64

This is the installation guide for the **official `v0.4.0` player archive**. It
is a schema-v2 release that pairs the matching Libretro core with its `.info`
metadata, and it is separate from the native SDK archives. The macOS arm64
archive is `glueyneo-player-0.4.0-macos-arm64.tar.gz`.

No game or BIOS files are included. Use media only when you have the right to
use it.

## What you need

- macOS on Apple silicon (arm64).
- RetroArch 1.22.2 or a compatible macOS arm64 build.
- An intact supported game ZIP and one complete compatible `neogeo.zip`.
- The official `glueyneo-player-0.4.0-macos-arm64.tar.gz` archive, its
  `.sha256` sidecar, and the release `release-manifest.json`.

The core is unsigned and not notarized. Download it with a command-line client
so macOS does not add a quarantine attribute; if a browser download quarantines
the core, `xattr -d com.apple.quarantine` on the extracted `.dylib` is a local
recovery step only. It does not change the unsigned status, and this guide makes
no notarization claim.

## Verify the download

Download the archive and its sidecar into one directory, verify the sidecar, and
cross-check the release manifest:

```sh
shasum -a 256 -c glueyneo-player-0.4.0-macos-arm64.tar.gz.sha256
tar -xzf glueyneo-player-0.4.0-macos-arm64.tar.gz
# members: core/, info/, docs/first-play.md, LICENSE, licenses/,
# artifact-manifest.json
```

Stop if the sidecar reports `FAILED` or if the extracted bytes disagree with
`release-manifest.json`.

## Install the core and metadata

RetroArch on macOS stores its user files under
`~/Library/Application Support/RetroArch/`. Install the exact core and info
pair from the extracted `core/` and `info/` members:

| File | Destination |
| --- | --- |
| `core/glueyneo_libretro.dylib` | `~/Library/Application Support/RetroArch/cores/glueyneo_libretro.dylib` |
| `info/glueyneo_libretro.info` | `~/Library/Application Support/RetroArch/info/glueyneo_libretro.info` |
| `neogeo.zip` | `~/Library/Application Support/RetroArch/system/neogeo.zip` |

Keep the `.dylib` and `.info` from the same release together. Do not rename the
core. In RetroArch, check **Settings → Directory** and confirm the **Core**,
**Core Info** and **System/BIOS** directories match the destinations above,
then restart RetroArch or refresh the core list. If Glueyneo is not listed,
confirm the core matches this computer (arm64) and that the info file came from
the same archive.

## Firmware for raw MVS ZIP

The `neogeo.zip` metadata entry is marked optional for the core overall because
the legacy `.bin` diagnostic and self-contained `.gnmv` bundle need no external
firmware. The raw MVS `.zip` route requires one complete, compatible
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

## Load and play

1. Start RetroArch.
2. Choose **Load Core → Glueyneo**.
3. Choose **Load Content** and select the intact game ZIP. Do not extract it
   first.
4. The adapter loads the selected MVS ZIP importer with `neogeo.zip` found as
   described above.

Supported sets are the verified Metal Slug X (`mslugx`), The Last Blade 2
(`lastbld2`), Last Resort (`lresort`), Neo Bomberman (`neobombe`) and The Last
Blade (`lastblad`) ZIP32 sets. The bounded acceptance covers the selected
Metal Slug X opening route and loader behavior, not general game compatibility.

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

Frontend keyboard bindings depend on your RetroArch input configuration. Check
**Settings → Input → Port 1 Controls** if you use a keyboard or want to change
the pad mapping.

## If loading fails

RetroArch may unload current content before it tries a replacement. If the new
content is rejected, Glueyneo returns a load error and no machine remains
loaded; the previous machine is not restored automatically. Re-select known
content to retry.

A guest run fault logs one bounded line:

```text
glueyneo: MVS first fault: ...
```

That line identifies the failing component, stage, reason, site, cause, status,
PC and opcode for the first fault only. It does not print local paths, member
names or content hashes.

The separate SRAM and state files are owned by RetroArch. This release makes no
claim about full-game play, other frontends, other platforms, or notarization.
Private media acceptance and general game compatibility remain pending beyond
the retained private evidence.
