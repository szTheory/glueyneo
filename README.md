# Glueyneo

Glueyneo is a C17 Neo Geo MVS/AES core and SDK project. The source tree contains
a Libretro adapter and a bounded MVS ZIP loader, but no released Libretro
core/info package. The published SDK packages are native C libraries; they
cannot be installed as RetroArch cores. Build the adapter from source with the
[first-play guide](docs/first-play.md).

The adapter recognizes `.bin`, `.gnmv`, and `.zip` content. The source includes
selected MSX and later-revision Last Blade 2 ZIP profiles, each requiring its
matching game set and complete Europe MVS BIOS, SM1 audio BIOS, and zoom data.
This is bounded importer support, not general game compatibility. Current-source
private Last Blade 2 route, audio, and restore receipts remain unverified in
Phase 09 Plan 09-05. Private media acceptance remains pending there. No game or
BIOS files are included.

## Start here

- [Build, install, load content, controls, saves, and recovery](docs/first-play.md)
- [Selected MVS media format and host-side ZIP processing](docs/mvs-media.md)
- [Native state and save format boundaries](docs/frontend-continuation.md)

## SDK developers

- [Runnable native SDK examples](docs/sdk-examples.md)
- [Ownership, lifecycle, and errors](docs/ownership-and-errors.md)
- [Native state format](docs/native-state.md)
- [Native durable-save contract](docs/native-save.md)
- [Build and test instructions](docs/testing.md)

## Releases

- [Source, SDK/player archives, and publication checks](docs/releasing.md)
