# Installing the Glueyneo provider into libfuturo

This is the installed-adoption guide for a libfuturo integrator who wants to
consume the Glueyneo native MVS core through the shipped `Glueyneo::libfuturo`
provider target. It is pinned to libfuturo revision
`3986194fecd41c8e45f7cf0e6d9f2b618898d567` and to the Glueyneo native SDK in
this source tree.

This document does not claim that libfuturo supports Glueyneo. It describes
what the shipped SDK provides, the changes an integrator must apply on the
libfuturo side, and the capabilities that remain unqualified. The frozen
contract is in [libfuturo-profile.md](libfuturo-profile.md); the pinned
interface description is in [libfuturo-handoff.md](libfuturo-handoff.md); the
patch-ready libfuturo-side changes are in
[libfuturo-extension-proposal.md](libfuturo-extension-proposal.md).

## 1. Link the installed provider

The SDK installs a CMake package config and an exported target. Consume it from
the libfuturo build with:

```cmake
find_package(Glueyneo CONFIG REQUIRED)
target_link_libraries(<target> PRIVATE Glueyneo::libfuturo)
```

The provider library carries its own `SOVERSION 1`, added with the library
target, and its public headers are installed under `include/glueyneo/`. The
provider ABI starts at `GN_LF_ABI_VERSION 1` (`GN_LF_ABI_VERSION_MAJOR 1`,
`GN_LF_ABI_VERSION_MINOR 0`). An integrator that links `Glueyneo::libfuturo`
gets the provider calls declared in `gn_lf.h`; it does not link the Libretro
core, and the Libretro `.dylib`/`.info` pair is not this surface.

## 2. Apply the contract diff

The stock libfuturo interface at the pin lacks the eight extensions the
provider needs. The committed machine-applicable diff is
`tests/libfuturo/glueyneo-contract.diff` in the Glueyneo source archive or
checkout; it is not in the installed SDK archive. Apply it against the pinned
libfuturo checkout:

```sh
# GLUEYNEO_SOURCE is the extracted Glueyneo source archive or a checkout.
GLUEYNEO_SOURCE=/path/to/glueyneo
git -C /path/to/libfuturo apply --check "$GLUEYNEO_SOURCE/tests/libfuturo/glueyneo-contract.diff"
git -C /path/to/libfuturo apply         "$GLUEYNEO_SOURCE/tests/libfuturo/glueyneo-contract.diff"
```

The diff applies to `include/libfuturo/libfuturo.h` at the pin. It adds the
`LF_TIME_MVS_MASTER_TICK` time unit, `LF_VIDEO_XRGB8888`, the load, input,
save-topology, error-detail and lifecycle records, and the extension markers
listed in [libfuturo-extension-proposal.md](libfuturo-extension-proposal.md).
The always-on `libfuturo_contract_diff` CTest checks that the committed diff
stays structurally valid against the pin.

## 3. Include order

Include the pinned libfuturo header first, then the provider header:

```c
#include "libfuturo/libfuturo.h"
#include "glueyneo/gn_lf.h"
```

Include `libfuturo.h` first and then `gn_lf.h`. The provider header guards its
stock `lf_*` declarations on the pin's `LIBFUTURO_LIBFUTURO_H` include guard, so
a translation unit that includes both headers sees one set of declarations. The
reverse order is unsupported: including `gn_lf.h` first defines the stock
records without the pin's guard, and a later `libfuturo.h` redefines them.

## 4. Choose the configuration

Both configurations share every profile value except the video format, the
bytes per pixel, the minimum stride and the reported `effective_configuration_id`:

| Configuration id | Video | Bytes per pixel | Minimum stride |
|---|---|---|---|
| `glueyneo-mvs-v1` | Native XRGB8888 (`0x00RRGGBB`) | 4 | 1280 |
| `glueyneo-mvs-v1-rgb24` | Packed R,G,B bytes | 3 | 960 |

`glueyneo-mvs-v1` is the default. The opt-in `glueyneo-mvs-v1-rgb24` downgrade
renders into a per-instance staging buffer and emits R,G,B bytes in that order,
honoring the caller's `video_stride_bytes`; it never byte-copies the XRGB word.
The minimum stride is 960 bytes (320 pixels times 3 bytes). Both ids are
accepted by `lf_get_profile`, `lf_get_capability`, `lf_load` and
`lf_load_multi`. The full frozen profile, the input mask layout and the
`(operation, status, reason)` postconditions are in
[libfuturo-profile.md](libfuturo-profile.md).

## 5. Start from the shipped consumer

The repository ships one integration example, `tests/consumers/libfuturo_consumer.c`,
also packaged in the SDK archive under `consumer-example/source/`. It walks the
create, profile, capability, extension and destroy flow on an opaque handle.
Build it against the installed package the same way any other consumer links
`Glueyneo::libfuturo`:

```cmake
find_package(Glueyneo CONFIG REQUIRED)
add_executable(libfuturo_consumer libfuturo_consumer.c)
target_link_libraries(libfuturo_consumer PRIVATE Glueyneo::libfuturo)
```

The SDK archive carries the example under `consumer-example/source/` and this
guide under `docs/`. The linked libfuturo documents also ship in the archive
`docs/` directory, so the pointers from [testing.md](testing.md) and
[sdk-examples.md](sdk-examples.md) resolve inside the archive.

## 6. What remains unqualified

The provider library and the twelve stock `lf_*` mappings are implemented and
tested on the opaque handle. The following capabilities outside the delivered
provider surface are not qualified by this delivery:

- libfuturo registration and dispatch: unimplemented; the pinned revision does
  not register Glueyneo as a provider.
- paired launch, play and return through libfuturo: unimplemented; libretro
  remains the working near-term path.
- broad commercial titles: unqualified; no broad title qualification exists.
- hardware fidelity: unqualified; the core is a bounded emulation, not a
  hardware-fidelity claim.
- performance: unqualified; no performance claim is made.
- concurrency and multi-thread use: unqualified; instances are independent but
  concurrent host use is not qualified.
- a stable snapshot format: unqualified; the GNST snapshot is continuation state,
  not a durable format.
- crash or power-loss durability: unqualified; the host owns all durable I/O and
  the core performs none.
- cross-build portability: unqualified beyond the stated evidence.
- commercial-media qualification: unqualified; no commercial-media route is
  qualified through libfuturo.

Those items belong to a separately scoped libfuturo step. The native provider
contract stays separate from the Libretro core/info package, and this
repository ships no libfuturo-side adapter or registration.
