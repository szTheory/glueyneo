# glueyneo-mvs-v1 provider profile

This document is the frozen integrator-facing profile for the libfuturo
provider that Glueyneo will ship. It is pinned to libfuturo revision
`3986194fecd41c8e45f7cf0e6d9f2b618898d567` and to the Glueyneo native SDK in
this source tree. It states the effective configurations `glueyneo-mvs-v1` and
`glueyneo-mvs-v1-rgb24`, the `(operation, status, reason)` postconditions and
the save-topology rules.

The document remains the frozen integrator contract. The tree implements the
Phase 18 play subset through the installed provider: `lf_set_input`,
`lf_advance`, both video configurations, scalar audio, exact guest time and the
status mapping. Phase 19 implements the stock snapshot size, capture and
restore mappings as raw GNST pass-through, the stock media copy and import
mappings, the save-topology export, ack and baseline import calls over the
native receipt lineage, and the checked `gn_lf_destroy_checked_v1` and
`gn_lf_unload_checked_v1` lifecycle calls over the native checked transitions.
All twelve stock mappings are functional on the opaque handle. The stock
`lf_destroy` uses `REQUIRE_RESOLVED` with the implicit host-work-resolved
attestation, so it refuses pending core SRAM and keeps the handle usable.

`gn_lf_destroy` and `gn_lf_destroy_checked_v1` take an `lf_instance **owned`
slot. `owned` must point at the host's own handle variable: the provider reads
the candidate record pointer from `*owned`. Passing an interior pointer into
provider memory (for example the address of a record field) is invalid caller
use with unspecified behavior. The provider rejects the in-contract mistake
where the slot holds a value that is not a live record, but it does not promise
to detect every interior pointer. This is the same rule the pinned libfuturo
contract applies to aliased caller spans ("Aliasing those spans is invalid
caller use; runtime detection is not promised"), and the native
`gn_destroy_checked_v1` has the same contract for its `gn_instance **`.

The document does not claim that libfuturo supports Glueyneo, that an adapter is
registered, or that any libfuturo source change exists.

Sources are cited as `libfuturo@3986194fecd41c8e45f7cf0e6d9f2b618898d567:<path>`
and as paths in this repository. No repository URL is included.

## 1. Effective configuration

`profile_id` is exactly `glueyneo-mvs-v1`. `effective_configuration_id` is the
configuration selected at load: `glueyneo-mvs-v1` by default, or the opt-in
`glueyneo-mvs-v1-rgb24` downgrade. `core_id` is `glueyneo`. `build_id` is the
installed build's 12-hex `GLUEYNEO_SOURCE_REVISION`, or `unknown` when the
build did not resolve one.

| `lf_profile` field | Value | Notes |
|---|---|---|
| `profile_id` | `glueyneo-mvs-v1` | Exact profile selector. |
| `effective_configuration_id` | `glueyneo-mvs-v1` or `glueyneo-mvs-v1-rgb24` | Resolved configuration id. |
| `core_id` | `glueyneo` | Provider identity. |
| `build_id` | 12-hex `GLUEYNEO_SOURCE_REVISION`, or `unknown` | Installed build identity. |
| `api_revision` | `1` | Provider ABI starts at `GN_LF_ABI_VERSION 1`. |
| `behavior_revision` | `1` | First provider behavior revision. |
| `input_mask` | `0x000FFFFF` | 20-bit MVS input mask. |
| `max_work_units` | `1` | One native frame per advance. |
| `max_guest_units` | `UINT32_MAX` | Session cap, not a per-call limit. Corrected from the Phase 16 `[ASSUMED]` value `1`: the pinned host refuses to advance once `cumulative_units >= max_guest_units`, so `1` would stop play after one frame. |
| `atomic_quantum_units` | `1` | One frame is the atomic unit. |
| `max_overshoot_units` | `0` | Successful advances do not overshoot. |
| `time_unit` | `LF_TIME_FRAME` (2) | Completed frame-advance intervals. |
| `input_sampling` | `LF_INPUT_AT_ADVANCE_START` (1) | Sampled once at advance entry. |
| `video_format` | `LF_VIDEO_XRGB8888` (4) by default; `LF_VIDEO_RGB24` (2) for `glueyneo-mvs-v1-rgb24` | Native-endian `uint32_t 0x00RRGGBB`, or R,G,B bytes. |
| `audio_encoding` | `LF_AUDIO_S16_NATIVE` (1) | Signed 16-bit native endian. |
| `audio_layout` | `LF_AUDIO_INTERLEAVED` (1) | Interleaved channels. |
| `video_width` | `320` | Pixels. |
| `video_height` | `224` | Pixels. |
| `video_bytes_per_pixel` | `4` by default; `3` for `glueyneo-mvs-v1-rgb24` | 32-bit pixels or packed R,G,B bytes. |
| `audio_rate_numerator` | `48000` | Hz numerator. |
| `audio_rate_denominator` | `1` | Hz denominator. |
| `audio_channels` | `2` | Stereo. |
| `min_video_stride_bytes` | `1280` by default; `960` for `glueyneo-mvs-v1-rgb24` | 320 pixels times 4 or 3 bytes. |
| `max_audio_samples_per_call` | `1624` | Scalar `int16_t` channel values. |
| `media_extent_bytes` | `65632` | 96-byte header plus 65,536-byte payload. |
| `max_content_bytes` | `73400320` | 70 MiB content bound. |
| `frame_rate_numerator` | `15625` | Exact steady-state cadence numerator. |
| `frame_rate_denominator` | `264` | Exact steady-state cadence denominator. |

The two configurations share every profile value except `video_format`,
`video_bytes_per_pixel`, `min_video_stride_bytes` and the reported
`effective_configuration_id`. `lf_get_profile`, `lf_get_capability`, `lf_load`
and `lf_load_multi` all accept `glueyneo-mvs-v1-rgb24`; `lf_load` returns the
static `effective_configuration_id` for the resolved configuration rather than
echoing the caller's pointer. The default `glueyneo-mvs-v1` writes native
XRGB8888 words directly into the caller buffer. The opt-in
`glueyneo-mvs-v1-rgb24` renders into a per-instance staging buffer and emits
R,G,B bytes in that order (the low 24 bits of the native word), honoring the
caller's `video_stride_bytes`; it never byte-copies the XRGB word. Its minimum
stride is 960 bytes (320 pixels times 3 bytes).

The cadence is exactly `15625/264` Hz (about 59.185606 Hz). The MVS frame budget
is 202,752 cycles at a 12,000,000 Hz machine clock.

`max_audio_samples_per_call=1624` counts scalar `int16_t` channel values, not
sample frames. It is 812 frames times 2 channels. A host that sizes its buffer
from the profile must allocate 1624 `int16_t` values (or 3248 bytes) per
advance call. Allocating 812 `int16_t` values instead of 1624 under-allocates
the buffer: `lf_advance` returns `LF_BUFFER_TOO_SMALL`, writes no sample, and
does not advance the guest.

`media_extent_bytes=65632` is the fixed GNSV v1 envelope: a 96-byte header plus
a 65,536-byte battery-SRAM payload. The native core performs no filesystem,
device, network or clock I/O; the host owns all durable I/O.

### Include order

Include `libfuturo.h` first, then `gn_lf.h`. The provider header guards its
stock `lf_*` declarations on the pin's `LIBFUTURO_LIBFUTURO_H` include guard, so
a translation unit that includes both headers sees one set of declarations. The
reverse order is unsupported: including `gn_lf.h` first defines the stock
records without the pin's guard, and a later `libfuturo.h` redefines them.

### Input mask layout

`input_mask=0x000FFFFF` is the complete 20-bit MVS input mask. Bits 0-9 are
P1 and coin 1; bits 10-19 are P2 and coin 2:

| Bit | Mask | Input |
|---|---|---|
| 0 | `0x00000001` | Coin 1 |
| 1 | `0x00000002` | P1 Start |
| 2 | `0x00000004` | P1 Up |
| 3 | `0x00000008` | P1 Down |
| 4 | `0x00000010` | P1 Left |
| 5 | `0x00000020` | P1 Right |
| 6 | `0x00000040` | P1 A |
| 7 | `0x00000080` | P1 B |
| 8 | `0x00000100` | P1 C |
| 9 | `0x00000200` | P1 D |
| 10 | `0x00000400` | Coin 2 |
| 11 | `0x00000800` | P2 Start |
| 12 | `0x00001000` | P2 Up |
| 13 | `0x00002000` | P2 Down |
| 14 | `0x00004000` | P2 Left |
| 15 | `0x00008000` | P2 Right |
| 16 | `0x00010000` | P2 A |
| 17 | `0x00020000` | P2 B |
| 18 | `0x00040000` | P2 C |
| 19 | `0x00080000` | P2 D |

The stock `lf_set_input` call carries this mask. The provider header's
`gn_lf_input_v2` per-port records restate the same mask as two port records;
the stock call is the current integration route.

## 2. Coarse status mapping

| `lf_status` | Native result | Rule |
|---|---|---|
| `LF_OK` | `GN_STATUS_OK` | The operation completed. |
| `LF_INVALID_ARGUMENT` | `GN_STATUS_INVALID_ARGUMENT`, or `GN_STATUS_INVALID_STATE` on a non-advance call | Numeric detail carries the exact `GN_STATE_REASON_*` or `GN_MVS_SAVE_REASON_*` value. |
| `LF_UNSUPPORTED` | `GN_STATUS_UNSUPPORTED_PROFILE` | Reserved for an operation that is itself unsupported; not a generic failure. |
| `LF_LIMIT_EXCEEDED` | `GN_STATUS_INVALID_MEDIA`, or `GN_MVS_SAVE_REASON_CAPACITY` | Media or capacity bound exceeded, depending on the call. |
| `LF_BUFFER_TOO_SMALL` | `GN_STATE_REASON_CAPACITY` or `GN_MVS_SAVE_REASON_CAPACITY` | The call changed no state. |
| `LF_RESOURCE_EXHAUSTED` | `GN_STATUS_OUT_OF_MEMORY` | Allocation or resource failure. |
| `LF_OK` (fault) or `LF_INVALID_ARGUMENT` (other failure) | `GN_STATUS_CPU_FAILURE` | `GN_RUN_FAULT` reports `LF_OK` with `LF_STOP_CORE_HALTED`; any other execution failure maps to `LF_INVALID_ARGUMENT`. |

A guest CPU fault is not a coarse provider error. It is reported as
`LF_STOP_CORE_HALTED` in `lf_run_result.stop_reason`, with
`GN_STATE_REASON_GUEST_FAULT` available as numeric detail. `LF_UNSUPPORTED` is
never used for a guest fault. A non-fault execution failure is a genuine
`LF_INVALID_ARGUMENT` with `LF_STOP_REJECTED`; it is never reported as a halt or
as `LF_UNSUPPORTED`, and it preserves the partial elapsed and audio prefix.

`GN_STATUS_INVALID_STATE` maps to `LF_INVALID_ARGUMENT` with numeric detail on
non-advance calls. The detail names the exact native reason, for example
`GN_STATE_REASON_INVALID_STATE`, `GN_STATE_REASON_ACTIVE_CALL` or
`GN_MVS_SAVE_REASON_HOST_WORK_PENDING`.

## 3. `(operation, status, reason)` postconditions

| Operation | Success | Failure status | Native reason detail | Postconditions |
|---|---|---|---|---|
| `lf_get_profile` | `LF_OK` | `LF_INVALID_ARGUMENT` | `GN_STATE_REASON_INVALID_ARGUMENT`, `GN_STATE_REASON_PROFILE_IDENTITY`, `GN_STATE_REASON_CONFIGURATION_IDENTITY` | Fills the profile; unknown profile or configuration is rejected; no instance required. |
| `lf_get_capability` | `LF_OK` | `LF_INVALID_ARGUMENT` | `GN_STATE_REASON_PROFILE_IDENTITY`, `GN_STATE_REASON_CONFIGURATION_IDENTITY` | Reports `supported` 0 or 1; does not inspect a live instance. |
| `lf_get_snapshot_size` | `LF_OK` | `LF_INVALID_ARGUMENT`, `LF_UNSUPPORTED` | `GN_STATE_REASON_INVALID_STATE`, `GN_STATE_REASON_CAPACITY` | Reports the exact extent; unloaded instance or unsupported profile is rejected; does not advance the guest. |
| `lf_capture_snapshot` | `LF_OK` | `LF_BUFFER_TOO_SMALL`, `LF_INVALID_ARGUMENT`, `LF_UNSUPPORTED`, `LF_RESOURCE_EXHAUSTED` | `GN_STATE_REASON_CAPACITY`, `GN_STATE_REASON_INVALID_STATE`, `GN_STATE_REASON_GUEST_FAULT`, `GN_STATE_REASON_FORMAT` | A short capacity writes nothing; a latched guest fault blocks capture with `LF_INVALID_ARGUMENT` and `GN_STATE_REASON_GUEST_FAULT`; a native allocation failure reports `LF_RESOURCE_EXHAUSTED`; capture writes exactly the reported extent and does not advance the guest. |
| `lf_restore_snapshot` | `LF_OK` | `LF_INVALID_ARGUMENT`, `LF_UNSUPPORTED` | `GN_STATE_REASON_FORMAT`, `GN_STATE_REASON_TRUNCATED`, `GN_STATE_REASON_REPLAY_IDENTITY`, `GN_STATE_REASON_PROFILE_IDENTITY`, `GN_STATE_REASON_CONFIGURATION_IDENTITY`, `GN_STATE_REASON_MEDIA_IDENTITY` | A rejected restore leaves the active machine and media state unchanged; does not change host save files or acknowledgments. |
| `lf_create` | `LF_OK` | `LF_INVALID_ARGUMENT`, `LF_RESOURCE_EXHAUSTED` | `GN_STATE_REASON_INVALID_ARGUMENT`, `GN_STATUS_OUT_OF_MEMORY` | Creates one independent instance; invalid profile or options are rejected. |
| `lf_destroy` | `LF_OK` | `LF_INVALID_ARGUMENT` | `GN_MVS_SAVE_REASON_HOST_WORK_PENDING`, `GN_MVS_SAVE_REASON_INVALID_STATE` | Both lifecycle policies require `host_work_resolved=1`; a refusal keeps the handle usable. |
| `lf_set_input` | `LF_OK` | `LF_INVALID_ARGUMENT` | `GN_STATE_REASON_INVALID_ARGUMENT`, `GN_STATE_REASON_INVALID_STATE` | Inputs remain held until changed and clear on a successful load or reset. |
| `lf_load` | `LF_OK` | `LF_INVALID_ARGUMENT`, `LF_LIMIT_EXCEEDED`, `LF_UNSUPPORTED`, `LF_RESOURCE_EXHAUSTED` | `GN_STATE_REASON_INVALID_ARGUMENT`, `GN_MVS_SAVE_REASON_MEDIA_IDENTITY`, `GN_MVS_SAVE_REASON_CAPACITY` | A failed or rejected load leaves the live image unchanged and does not advance the guest; the stock single-span request cannot carry a BIOS set, so the extension is required. |
| `lf_advance` | `LF_OK` | `LF_INVALID_ARGUMENT`, `LF_BUFFER_TOO_SMALL`, `LF_UNSUPPORTED` | `GN_STATE_REASON_INVALID_ARGUMENT`, `GN_STATE_REASON_ACTIVE_CALL`, `GN_STATE_REASON_CAPACITY` | Invalid requests fail before guest mutation; an unsupported render profile returns `LF_UNSUPPORTED`; a short video or audio buffer returns `LF_BUFFER_TOO_SMALL` and writes no pixel or sample; a guest CPU fault is `LF_STOP_CORE_HALTED` in `stop_reason`; progress counters are exact. |
| `lf_copy_media` | `LF_OK` | `LF_BUFFER_TOO_SMALL`, `LF_INVALID_ARGUMENT`, `LF_UNSUPPORTED` | `GN_MVS_SAVE_REASON_CAPACITY`, `GN_MVS_SAVE_REASON_INVALID_STATE`, `GN_MVS_SAVE_REASON_MEDIA_IDENTITY` | Writes the exact 65,632-byte GNSV v1 envelope and reports the `glueyneo-mvs-sram-v1` identity, the 65,632-byte extent and the current `guest_generation`; a short capacity writes nothing and leaves the caller record untouched. The copy is a native export, so it advances export lineage and supersedes an unconsumed extension receipt. |
| `lf_import_media` | `LF_OK` | `LF_INVALID_ARGUMENT`, `LF_LIMIT_EXCEEDED`, `LF_UNSUPPORTED` | `GN_MVS_SAVE_REASON_STARTUP_CLOSED`, `GN_MVS_SAVE_REASON_MEDIA_IDENTITY`, `GN_MVS_SAVE_REASON_INTEGRITY`, `GN_MVS_SAVE_REASON_CAPACITY` | Requires the exact `glueyneo-mvs-sram-v1` identity. Allowed after a successful load and before the first positive guest advance; a rejected import copies no bytes and changes no generation. |

## 4. Save topology

The native contract separates two kinds of state:

- **GNST** machine snapshots from `gn_state_capture_v1` and
  `gn_state_restore_v1`. These are continuation state for the supported
  source-derived profiles. Their identity is unchanged by this profile.
- **GNSV** durable battery-SRAM saves from the `gn_mvs_save_*` receipt and ack
  API. The v1 envelope is a 96-byte header plus a 65,536-byte payload, exactly
  65,632 bytes.

The native continuation contract distinguishes two SRAM modes. The frozen
provider surface exposes the historical mode through the stock restore/import
path; `gn_lf_save_mode` is reserved for a mode-bearing entry point that is
deferred to a later provider phase:

- **Historical SRAM** (`lf_save_mode` value `LF_SAVE_HISTORICAL`) restores the
  historical SRAM bytes together with the historical machine state for exact
  continuation.
- **Preserve-current SRAM** (`lf_save_mode` value `LF_SAVE_PRESERVE_CURRENT`)
  restores machine state while preserving the current SRAM. It is a hybrid and
  is not an exact historical whole-machine restore.

The stock `gn_lf_restore_snapshot` and the save-topology
`gn_lf_save_import_baseline_v1` calls take no mode and use the historical mode.
A host cannot request preserve-current through the frozen Phase 16 surface;
that route requires the deferred mode-bearing entry point.

The stock snapshot calls are raw GNST pass-through. `lf_get_snapshot_size`
reports the loaded image's native capacity, `lf_capture_snapshot` writes exactly
those native bytes, and `lf_restore_snapshot` forwards the caller bytes unchanged
to the native validator. The GNST header carries the native format, replay,
profile, configuration and media identity, so the provider snapshot is
media-bound rather than instance- or load-session-bound. The provider's own
progress state is not part of the snapshot: a successful restore resets
`cumulative_units`, `cumulative_core_ticks`, `core_ticks_valid` and the held
input mask, so the continuation starts a new progress baseline. A rejected
restore leaves the live machine, the held mask and the counters unchanged.
GNST bytes are never parsed or patched by the provider.

The GNSV v1 lifecycle is:

1. `lf_save_export` (provider call `gn_lf_save_export_v1`, wrapping the native
   `gn_mvs_save_export_v1`) writes one canonical GNSV v1 envelope and issues
   the latest receipt only after all validation succeeds.
2. The host publishes the exact exported bytes through its own commit protocol.
3. `lf_save_ack` (provider call `gn_lf_save_ack_v1`, wrapping the native
   `gn_mvs_save_ack_v1`) consumes only that exact latest unconsumed receipt,
   after the host commit completes.
4. A rejected import, restore or ack does not copy SRAM and does not clear the
   dirty state. Dirty state is cleared only by a successful ack of the exact
   committed receipt.

`lf_import_media` has the stock provider call `gn_lf_import_media`; the
save-topology baseline is `gn_lf_save_import_baseline_v1`, which wraps the
native `gn_mvs_save_import_baseline_v1`. These are the same provider names the
extension proposal's mapping table uses.

A restore dirties the SRAM and invalidates the prior receipt. The native reason
names are `GN_MVS_SAVE_REASON_STALE_RECEIPT`,
`GN_MVS_SAVE_REASON_RECEIPT_CONSUMED`, `GN_MVS_SAVE_REASON_INTEGRITY`,
`GN_MVS_SAVE_REASON_SCOPE`, `GN_MVS_SAVE_REASON_SCOPE_REUSED`,
`GN_MVS_SAVE_REASON_STARTUP_CLOSED`, `GN_MVS_SAVE_REASON_HOST_WORK_PENDING` and
`GN_MVS_SAVE_REASON_CAPACITY`. The host owns serialization, staging, commit
decisions, exact reopen and readback, and acknowledgments.

### Stock media copy, identity and `guest_generation`

The provider save scope is derived per instance from the provider record
address, the load epoch and a fixed tag, and is bound once per load. It is not a
durable identity: a reload derives a different scope, so a pre-reload receipt
cannot match. The scope lives only for the provider instance lifetime; a host
that recreates the instance must re-export.

The provider binds its derived scope lazily, on the first export, import or copy
after a successful load. Binding renews the native scope and resets
`restore_branch`, `mutation_sequence` and `export_sequence` to zero. Those
lineage counters are therefore relative to the first save operation after load,
not to the load itself: a restore or guest mutation that happens between load
and the first save operation is not reflected in the first receipt's counters.
The receipt stays internally consistent and stale-receipt detection is
unaffected, because no receipt can exist before the scope is bound.

Stock `lf_copy_media` maps to the native `gn_mvs_save_export_v1`, not to a
separate read-only copy. It therefore advances `export_sequence` and supersedes
an unconsumed extension receipt. A host must not interleave stock copy with the
extension export/ack flow: a receipt captured before a stock copy acks as
`GN_MVS_SAVE_REASON_STALE_RECEIPT`, and the dirty state is retained. The copied
span is the canonical 65,632-byte GNSV v1 envelope with the provider-defined
identity `glueyneo-mvs-sram-v1` and extent 65,632 bytes.

A destination bound shorter than the envelope is a short caller buffer on both
`lf_copy_media` and `lf_save_export`, because in both routes the bound is the
caller's. Both report the same host-visible status, `LF_BUFFER_TOO_SMALL`, for
the same condition — including a zero-capacity probe. The stock route does not
have a separate profile-capacity concept, so it never maps a short destination
to `LF_LIMIT_EXCEEDED`.

`guest_generation` is a per-load payload-change counter, not a native identity.
It is 1 immediately after a successful load. The first observation after load
establishes the per-instance 65,536-byte SRAM mirror without incrementing; every
later observation increments it by exactly one when the observed payload differs
from the mirror, stays unchanged when the bytes are identical, and saturates at
`UINT64_MAX`. It is independent of the native `save_id` and the receipt's
`load_generation`.

Stock `lf_import_media` maps to the native baseline import and requires the same
`glueyneo-mvs-sram-v1` identity. It is a startup operation: it is accepted
before the first positive advance and refused afterwards with
`GN_MVS_SAVE_REASON_STARTUP_CLOSED`. A rejected import copies no SRAM and
changes no generation.

`gn_state_restore_v2` is implemented in the current native header with
`GN_STATE_RESTORE_HISTORICAL_SRAM` (1) and
`GN_STATE_RESTORE_PRESERVE_CURRENT_SRAM` (2). It shares the entire v1
validation and staging path and differs only in whether the historical
backup-RAM slice is copied. The stock provider restore and import calls keep
using the historical mode, and a mode-bearing provider call remains deferred.
`gn_state_restore_v1`, the GNST and GNSV identities are unchanged, and GNST
bytes are never patched to emulate preserve-current behavior.

### Declared records without a consuming call

The provider header declares `gn_lf_input_v2`, `gn_lf_save_mode`,
`gn_lf_snapshot_info` and `gn_lf_save_scope` as extension record types. In the
Phase 16 freeze no provider call accepts or returns them: the input-port
consuming call, `gn_lf_get_snapshot_info`, `gn_lf_save_scope_renew` and the
mode-bearing save/restore entry point are deferred to a later provider phase.
The current calls are the stock `gn_lf_set_input` 20-bit mask,
`gn_lf_restore_snapshot` and `gn_lf_save_import_baseline_v1`. The records are
declared so adapter and host code can name the intended shapes before the
consuming calls exist; they add no exported symbol by themselves.

## 5. Claims matrix

The provider's delivered status is separated from the capabilities that remain
outside this delivery. `Supported` means implemented and covered by an
always-on test; `Tested` means exercised by a delivered consumer test;
`Unimplemented` means no provider or libfuturo-side code exists; `Unqualified`
means no claim is made beyond the stated evidence.

| Capability | Status | Evidence | Limit |
|---|---|---|---|
| Provider library and `gn_lf_*` surface | Supported | `libfuturo_lifecycle`, `libfuturo_load_contract`, `libfuturo_header_contract`, `libfuturo_load_multi`, `libfuturo_play_*`, `libfuturo_save_snapshot`, `libfuturo_save_topology`, `libfuturo_save_lifecycle`, `libfuturo_save_stock` and the installed package consumers | The provider ABI is `GN_LF_ABI_VERSION 1`; no broader ABI compatibility is claimed. |
| Installed relocated consumers | Tested | `static-libfuturo-consumer` and `shared-libfuturo-consumer` against the relocated SDK prefix | Tested on the build hosts in the support rows, not on every platform. |
| The twelve stock `lf_*` mappings | Supported | `libfuturo_save_stock` and the profile postcondition table | Functional on the opaque handle; the stock single-span `lf_load` cannot carry a BIOS set. |
| libfuturo registration and paired play | Unimplemented | none | No libfuturo-side adapter, registration or paired launch/play/return route exists. |
| Broad commercial titles | Unqualified | none | No broad title qualification exists. |
| Hardware fidelity | Unqualified | none | The core is a bounded emulation, not a hardware-fidelity claim. |
| Performance | Unqualified | none | No performance claim is made. |
| Concurrency / multi-thread use | Unqualified | none | Instances are independent; concurrent host use is not qualified. |
| Stable snapshot format, crash durability and cross-build portability | Unqualified | none | The GNST snapshot is continuation state, not a durable format; the host owns durable I/O; portability beyond the stated evidence is not claimed. |

This matrix does not claim that libfuturo supports Glueyneo.

## 6. Out of scope

This profile does not include and does not authorize:

- provider implementation, adapter code, registration, or a paired
  launch/play/return route in libfuturo;
- BIOS, multi-region load, input-port, cadence, video-format, save-topology,
  error-detail or lifecycle implementation in libfuturo;
- commercial-media qualification through libfuturo;
- a stable snapshot format, crash or power-loss durability, fsync behavior,
  authentication, or cross-build portability beyond the stated evidence;
- any libfuturo source change. The pinned revision is read-only for this
  contract freeze.
