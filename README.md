# Glueyneo

Glueyneo is a C17 Neo Geo MVS/AES core and SDK project. The source tree contains
a Libretro adapter and a bounded MVS ZIP loader, but no released Libretro
core/info package. The labeled `v0.4.1-player.1` prerelease is interim, separate
from the SDK and not a stable release. The published SDK packages are native C
libraries; they cannot be installed as RetroArch cores. Build the adapter from
source with the [first-play guide](docs/first-play.md), or use the
[macOS install guide](docs/install-macos.md) for the labeled prerelease.

The adapter recognizes `.bin`, `.gnmv`, and `.zip` content. The source includes
selected MSX and later-revision Last Blade 2 ZIP profiles, each requiring its
matching game set and complete Europe MVS BIOS, SM1 audio BIOS, and zoom data.
The selected Metal Slug X opening route passes local RetroArch qualification
for movement, firing, scrolling/composition and representative sound on macOS
arm64. Start with that route in the first-play guide. The current-source Last
Blade 2 route, audio, fresh-process restore and both SRAM policies pass the
same bounded local macOS arm64 qualification; their receipts are retained
privately, and its private media acceptance remains pending. Player-package publication has a
separate post-verification shipping gate. The bounded acceptance covers loader
routes, not general game compatibility. Private media acceptance and package
publication remain pending. No game or BIOS files are included.

The owned CPU candidate documents a bounded subset: `MOVEQ #imm8,Dn`,
`ADDQ.L #1..8,Dn`, `MOVE.L Dn,(abs.L)`, `NOP`, `RESET`, `RTE`, `TRAP #0`,
`MOVE.W #imm16,SR`, `MOVE.W (abs.L),Dn`, and `STOP #imm16`.
This instruction subset does not establish physical pin behavior, general
board behavior, commercial game or BIOS compatibility beyond the selected
profiles, broad video or audio coverage, public
snapshots, replay, durable saves, CPU plugins, or gameplay performance.

## Start here

- [Build, install, load content, controls, saves, and recovery](docs/first-play.md)
- [Selected MVS media format and host-side ZIP processing](docs/mvs-media.md)
- [Native state and save format boundaries](docs/frontend-continuation.md)

## SDK developers

- [Runnable native SDK examples](docs/sdk-examples.md)
- [Ownership, lifecycle, and errors](docs/ownership-and-errors.md)
- [Native state format](docs/native-state.md)
- [Native durable-save contract](docs/native-save.md)
- [libfuturo provider handoff](docs/libfuturo-handoff.md)
- [Build and test instructions](docs/testing.md)

The commands below build and install separate static and shared packages, then
compile and run installed C and C++ consumers with the generated diagnostic
fixture.

<!-- docs:installed-commands:start -->
```sh
# Static package and out-of-tree C/C++ consumers
cmake -S . -B build/sdk-static \
  -DCMAKE_BUILD_TYPE=Release \
  -DBUILD_SHARED_LIBS=OFF \
  -DGLUEYNEO_BUILD_TESTS=OFF \
  -DBUILD_TESTING=OFF \
  -DCMAKE_INSTALL_PREFIX="$PWD/build/install-static"
cmake --build build/sdk-static --parallel 2
cmake --install build/sdk-static
cmake -S tests/consumers -B build/consumer-static \
  -DGlueyneo_DIR="$PWD/build/install-static/lib/cmake/Glueyneo" \
  -DGLUEYNEO_CONSUMER_C_SOURCE="$PWD/examples/diagnostic.c"
cmake --build build/consumer-static --parallel 2
./build/consumer-static/glueyneo-installed-c \
  build/install-static/share/glueyneo/diagnostic-original-a.bin
./build/consumer-static/glueyneo-installed-cxx
./build/consumer-static/glueyneo-installed-c \
  build/install-static/share/glueyneo/diagnostic-original-a.bin --recovery

# Shared package and out-of-tree C/C++ consumers
cmake -S . -B build/sdk-shared \
  -DCMAKE_BUILD_TYPE=Release \
  -DBUILD_SHARED_LIBS=ON \
  -DGLUEYNEO_BUILD_TESTS=OFF \
  -DBUILD_TESTING=OFF \
  -DCMAKE_INSTALL_PREFIX="$PWD/build/install-shared"
cmake --build build/sdk-shared --parallel 2
cmake --install build/sdk-shared
cmake -S tests/consumers -B build/consumer-shared \
  -DGlueyneo_DIR="$PWD/build/install-shared/lib/cmake/Glueyneo" \
  -DGLUEYNEO_CONSUMER_C_SOURCE="$PWD/examples/diagnostic.c"
cmake --build build/consumer-shared --parallel 2
./build/consumer-shared/glueyneo-installed-c \
  build/install-shared/share/glueyneo/diagnostic-original-a.bin
./build/consumer-shared/glueyneo-installed-cxx
./build/consumer-shared/glueyneo-installed-c \
  build/install-shared/share/glueyneo/diagnostic-original-a.bin --recovery
```
<!-- docs:installed-commands:end -->

## Releases

- [Source, SDK/player archives, and publication checks](docs/releasing.md)
