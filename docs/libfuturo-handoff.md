# libfuturo provider handoff

This is a source-linked handoff for a libfuturo integrator who wants to consume
the Glueyneo native MVS core as a provider. It is pinned to libfuturo revision
`3986194fecd41c8e45f7cf0e6d9f2b618898d567` and to the Glueyneo native SDK in
this source tree. It describes the current contract and the work libfuturo must
add; it does not claim that a libfuturo adapter, registration, or paired
launch/play/return route exists.

Sources are cited as `libfuturo@3986194fecd41c8e45f7cf0e6d9f2b618898d567:<path>`
and as paths in this repository. No repository URL is included.

**Working near-term path:** libretro remains the working consumer path for
playing Glueyneo. This handoff is provider-facing documentation for the native C
API; it is not a replacement for the Libretro adapter and does not qualify
libfuturo gameplay.

**Supersession:** this handoff remains the pinned contract description of the
libfuturo interface and the provider mapping. For the installed-adoption path,
read [libfuturo-integration.md](libfuturo-integration.md); it covers linking
`Glueyneo::libfuturo`, applying `tests/libfuturo/glueyneo-contract.diff`,
choosing a configuration and starting from the shipped consumer example. For
the explicit supported, tested, unimplemented and unqualified capabilities,
read the claims matrix in [libfuturo-profile.md](libfuturo-profile.md). This handoff does not claim that libfuturo supports Glueyneo.

## 1. Pinned libfuturo interface

`libfuturo@3986194fecd41c8e45f7cf0e6d9f2b618898d567:include/libfuturo/libfuturo.h`
declares twelve functions:

| Function | Kind |
|---|---|
| `lf_get_profile` | Profile query |
| `lf_get_capability` | Capability query |
| `lf_get_snapshot_size` | Snapshot extent query |
| `lf_capture_snapshot` | Snapshot capture |
| `lf_restore_snapshot` | Snapshot restore |
| `lf_create` | Instance create |
| `lf_destroy` | Instance destroy |
| `lf_set_input` | Logical input |
| `lf_load` | Content load |
| `lf_advance` | Bounded guest advance |
| `lf_copy_media` | Copy persistent media |
| `lf_import_media` | Import persistent media |

Current shape facts that constrain the mapping:

- `lf_load_request` carries one in-memory content span plus `configuration_id`
  and has no BIOS slot. The current request cannot carry a game ZIP and a
  separate `neogeo.zip` at the same time.
- `lf_input.buttons` is one `uint32_t` mask; bit meanings are profile-defined.
- `lf_time_unit` has `LF_TIME_SYNTHETIC_STEP`, `LF_TIME_FRAME` and
  `LF_TIME_NES_HALF_MASTER_TICK`; it has no MVS 12 MHz tick.
- `lf_video_format` has `LF_VIDEO_GRAY8`, `LF_VIDEO_RGB24` and
  `LF_VIDEO_INDEX8`; it has no XRGB8888.
- `lf_status` has six coarse statuses: `LF_OK`, `LF_INVALID_ARGUMENT`,
  `LF_UNSUPPORTED`, `LF_LIMIT_EXCEEDED`, `LF_BUFFER_TOO_SMALL` and
  `LF_RESOURCE_EXHAUSTED`.
- `lf_profile` declares `frame_rate_numerator`/`frame_rate_denominator`,
  `input_mask`, bounds, media extent, maximum content bytes and the effective
  configuration.
- `lf_run_result` reports requested/actual/overshoot units, sampled buttons,
  video/audio validity, cumulative units, core ticks, time units, formats,
  dimensions, audio rate/channels, strides and produced samples.
- `lf_copy_media` and `lf_import_media` carry one persistent media span with an
  identity, extent and `guest_generation`; the host owns durable I/O.

## 2. Artifact acquisition and layout

The labeled player prerelease `v0.4.1-player.1` is the interim macOS arm64
delivery. It is separate from the stable SDK and is not a stable release. The
release publishes:

- the player archive `glueyneo-player-0.4.1-macos-arm64.tar.gz`;
- the raw `glueyneo_libretro.dylib` and `glueyneo_libretro.info`;
- the source archive `glueyneo-source-0.4.1.tar.gz`;
- the SDK archive `glueyneo-sdk-0.4.1-macos-arm64.tar.gz`;
- `INSTALL.md` and `SHA256SUMS`.

The player archive members are `core/`, `info/`, `docs/first-play.md`,
`LICENSE`, the dependency notices and `artifact-manifest.json`. Verify a
download with `SHA256SUMS` before installing. The `v0.4.1-player.1` source
archive was built before this handoff document existed and excludes
`docs/libfuturo-handoff.md`; the official v0.3 release source archive, built
from the later source tree, includes it.

A libfuturo integrator consumes the native SDK library, not the Libretro core.
The Libretro `.dylib`/`.info` pair is documented here only so the artifact route
is unambiguous; it is not the provider surface.

## 3. Content and BIOS loading

The native load route is `gn_load_mvs_v3`. Its `gn_mvs_manifest_v3` carries up
to 8 role-tagged regions: `GN_MVS_REGION_BIOS`, `GN_MVS_REGION_PROGRAM`,
`GN_MVS_REGION_FIXED`, `GN_MVS_REGION_AUDIO_PROGRAM`, `GN_MVS_REGION_SAMPLES`,
`GN_MVS_REGION_SPRITES`, `GN_MVS_REGION_AUDIO_BIOS` and `GN_MVS_REGION_Y_ZOOM`.
A failed validation leaves the current image intact.

A raw MVS ZIP needs both `neogeo.zip` (the BIOS set) and the game ZIP. The
provider adapter owns ZIP parsing and fills the native regions; the native
runtime does not link a ZIP reader. Because `lf_load_request` carries one
content span and no BIOS slot, the adapter must either be handed both spans by
a new libfuturo load extension or receive a provider-specific pre-parsed
manifest. The current `lf_load` request cannot carry both spans.

## 4. Inputs

`gn_set_mvs_inputs` takes a 20-bit mask. Bits 0-9 are Coin1, P1 Start and P1
UP/DOWN/LEFT/RIGHT/A-D; bits 10-19 are Coin2, P2 Start and P2
UP/DOWN/LEFT/RIGHT/A-D. Inputs belong to one instance, remain held until
changed and clear on a successful MVS load or `gn_reset`.

The provider profile must declare `input_mask` and the exact bit layout. The
20-bit mask fits `lf_input.buttons`, but libfuturo has no port or device
metadata; a generic consumer cannot infer the two-player split from the mask
alone.

## 5. Errors

Map the six `lf_status` values to the native `gn_status`, `gn_mvs_save_reason`
and `gn_state_reason` results:

- `LF_OK` maps to `GN_STATUS_OK`.
- `LF_INVALID_ARGUMENT` maps to `GN_STATUS_INVALID_ARGUMENT`.
- `LF_UNSUPPORTED` maps to `GN_STATUS_UNSUPPORTED_PROFILE`.
- `LF_LIMIT_EXCEEDED` maps to `GN_STATUS_INVALID_MEDIA` or a capacity reason,
  depending on the call.
- `LF_BUFFER_TOO_SMALL` maps to a native capacity reason; the native call does
  not change state.
- `LF_RESOURCE_EXHAUSTED` maps to `GN_STATUS_OUT_OF_MEMORY`.

The coarse `lf_status` cannot carry Glueyneo's actionable save and state
reasons. `gn_mvs_save_reason_string` and `gn_state_reason_string` expose the
detail; a libfuturo consumer that needs it must add an error-detail extension.

## 6. Lifecycle

`lf_create` maps to `gn_create`. `lf_destroy` maps to
`gn_destroy_checked_v1`, which requires the host to resolve all outstanding work
and to pass a `GN_MVS_SAVE_LIFECYCLE_REQUIRE_RESOLVED` or
`GN_MVS_SAVE_LIFECYCLE_ALLOW_DISCARD` policy. Both policies require
`host_work_resolved=1`; `REQUIRE_RESOLVED` also refuses pending core SRAM, and
`ALLOW_DISCARD` drops pending core SRAM only after a checked replacement
succeeds. `lf_destroy` has no policy parameter, so the adapter must document or
add the host precondition.

## 7. Cadence and progress

The MVS frame budget is `202752` cycles at a `12000000` Hz machine clock. The
steady-state cadence is `15625/264` Hz (about 59.185606 Hz). Video is `320x224`
XRGB8888. Audio is 48 kHz interleaved stereo S16 with `812` sample frames per
frame. The durable save envelope is a 96-byte header plus `65536` payload bytes.

`gn_state_capture_v1` and `gn_state_restore_v1` are GNST machine snapshots;
`gn_mvs_save_*` is the durable SRAM receipt/ack API. A `gn_run_result` maps to
`lf_run_result` fields: requested/actual/overshoot units, cumulative units,
core ticks, video/audio validity, format, dimensions, audio rate/channels,
stride and produced samples.

## 8. Save modes and GNSV lifecycle

The frontend continuation contract distinguishes two SRAM modes:

- **Historical SRAM** (`block_sram_overwrite=false`) restores the historical
  SRAM bytes with the historical machine state for exact continuation.
- **Preserve-current SRAM** (`block_sram_overwrite=true`) restores machine
  state while preserving current SRAM. This is a hybrid and is not an exact
  historical whole-machine restore.

The durable save path is the GNSV v1 receipt/ack lifecycle:

1. `gn_mvs_save_export_v1` writes one canonical GNSV v1 envelope and issues the
   latest receipt only after all validation succeeds.
2. The host publishes the exact exported bytes through its own commit protocol.
3. `gn_mvs_save_ack_v1` consumes only that exact latest unconsumed receipt,
   after the host commit completes.
4. A rejected import, restore or ack does not copy SRAM and does not clear the
   dirty state.

The native core performs no filesystem, device, network or clock I/O. The host
owns serialization, staging, commit decisions, exact reopen/readback and
acknowledgments.

## 9. `lf_*` provider mapping

| libfuturo | Glueyneo provider mapping | Required extension |
|---|---|---|
| `lf_get_profile` | New `glueyneo-mvs-v1` profile descriptor from static constants: `input_mask=0x000FFFFF`, `time_unit=LF_TIME_FRAME`, `input_sampling=LF_INPUT_AT_ADVANCE_START`, video `320x224`, audio `48000` stereo, `max_audio_samples_per_call=1624`, frame rate `15625/264`. | Profile registration. |
| `lf_get_capability` | Static capability table: `LF_CAP_LOGICAL_INPUT`, `LF_CAP_BOUNDED_EXECUTION`, `LF_CAP_SOFTWARE_VIDEO`, `LF_CAP_AUDIO`, `LF_CAP_IN_MEMORY_MEDIA_COPY`, `LF_CAP_SNAPSHOT`. | None beyond registration. |
| `lf_load` | `gn_load_mvs_v3` after provider-side ZIP/BIOS parsing. | **BIOS slot / multi-span load** and **multi-region media**. |
| `lf_set_input` | `gn_set_mvs_inputs`. | **Input ports**. |
| `lf_advance` | Loop `gn_mvs_advance_frame_v1` for `work_units` frames; recommend `atomic_quantum_units=1`, `max_overshoot_units=0`. | **Cadence** (MVS 12 MHz tick for `core_ticks`). |
| `lf_run_result` (struct) | Native frame result: validity, format, dimensions, audio rate/channels, produced samples. | **XRGB8888** video format and **cadence**. |
| `lf_get_snapshot_size` | `gn_state_capacity_v1`. | Snapshot compatibility identity. |
| `lf_capture_snapshot` | `gn_state_capture_v1`. | Snapshot compatibility identity. |
| `lf_restore_snapshot` | `gn_state_restore_v1`. | Snapshot compatibility identity. |
| `lf_copy_media` | `gn_mvs_save_export_v1`; the exported span is the 65,632-byte GNSV v1 envelope (96-byte header plus 65,536-byte battery SRAM payload) with the provider-defined span identity `glueyneo-mvs-sram-v1` (the native query exposes only the 32-byte `media_identity_sha256`, not that string). Because the stock copy is a native export, it advances export lineage and supersedes an unconsumed extension receipt; a host must not interleave it with the extension export/ack flow. The provider's `guest_generation` is a per-load payload-change counter, not a native identity: it starts at 1 after each load, the first observation after load establishes the mirror without incrementing, it increments by exactly one when the observed 65,536-byte SRAM payload differs from the retained per-instance mirror, stays unchanged when the bytes are identical, and saturates at `UINT64_MAX`. It is independent of the native `save_id` and the receipt's `load_generation`. | **Save topology**. |
| `lf_import_media` | `gn_mvs_save_import_baseline_v1`. | **Save topology**. |
| `lf_create` | `gn_create`. | None. |
| `lf_destroy` | `gn_destroy_checked_v1` with a host work-resolution policy. | **Lifecycle policy**. |
| `lf_status` | `gn_status`, `gn_mvs_save_reason`, `gn_state_reason`. | **Error detail**. |

The frozen effective configuration, the `(operation, status, reason)`
postcondition table and the save-topology rules are in
[`docs/libfuturo-profile.md`](libfuturo-profile.md). The exact header, struct
and constant changes for the eight extensions are in
[`docs/libfuturo-extension-proposal.md`](libfuturo-extension-proposal.md).

## 10. Required libfuturo-side extensions

Name these explicitly in any libfuturo plan:

1. **BIOS slot** or multi-span load: the current `lf_load_request` has one
   content span and no BIOS.
2. **Multi-region media**: the native core expects up to 8 role-tagged regions;
   express the role set or delegate ZIP parsing to the adapter.
3. **Input ports**: document the 20-bit MVS mask layout or add per-port records.
4. **Cadence**: `frame_rate_numerator/denominator` can carry `15625/264`, but
   `lf_time_unit` lacks an MVS 12 MHz tick for `core_ticks`.
5. **Save topology**: one media span cannot express GNST snapshots, the GNSV
   durable-save receipt/ack lifecycle, raw SRAM, and historical-vs-preserve-current
   policies.
6. **XRGB8888 video format**: absent from `lf_video_format`; add it or document
   a provider-side RGB24 conversion and its cost.
7. **Error detail**: the coarse `lf_status` cannot carry save and state reasons.
8. **Lifecycle policy**: checked unload/destroy host-work resolution has no
   `lf_*` equivalent.

The patch-ready form of all eight changes, including valid ranges, failure
behavior and postconditions, is in
[`docs/libfuturo-extension-proposal.md`](libfuturo-extension-proposal.md). The
provider profile and postcondition table are in
[`docs/libfuturo-profile.md`](libfuturo-profile.md).

## 11. Out of scope

This handoff does not include and does not authorize:

- adapter or registration implementation in libfuturo;
- BIOS or multi-region load extension implementation;
- input-port mapping implementation;
- cadence or save-topology implementation;
- paired launch/play/return acceptance through libfuturo;
- commercial-media qualification through libfuturo;
- any libfuturo source change. This handoff is read-only against the pinned
  revision.

Those items belong to a separately scoped libfuturo step. libretro remains the
working near-term path for playing Glueyneo.
