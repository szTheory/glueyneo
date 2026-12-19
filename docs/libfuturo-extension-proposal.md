# libfuturo extension proposal for glueyneo-mvs-v1

This is a patch-ready proposal against the pinned libfuturo interface at
`libfuturo@3986194fecd41c8e45f7cf0e6d9f2b618898d567:include/libfuturo/libfuturo.h`.
It gives exact header, struct and constant changes plus valid ranges, failure
behavior and postconditions for the eight gaps the `glueyneo-mvs-v1` provider
requires. Every proposal is self-contained against that pin and depends on no
unstated libfuturo behavior.

The machine-applicable form of all eight changes is the committed unified diff
at `tests/libfuturo/glueyneo-contract.diff`; it applies to
`include/libfuturo/libfuturo.h` at the pin and is structurally checked by the
always-on `libfuturo_contract_diff` CTest.

This proposal does not claim that a libfuturo adapter, registration, source
change, or paired launch/play/return route exists. It is read-only against the
pinned revision. No repository URL is included.

This freeze names the record types the requested extensions need, but it does
not invent a provider call for every record. `lf_input_v2`, `lf_save_mode`,
`lf_snapshot_info` and `lf_save_scope` are declared for adapter and host code;
their consuming calls (`lf_set_input_v2`, a mode-bearing save or restore entry
point, `lf_get_snapshot_info` and `lf_save_scope_renew`) are deferred to a later
provider phase and are not part of the Phase 16 provider symbol surface.

The stock mappings and the extension calls with a provider counterpart have
matching provider-side declarations in `include/glueyneo/gn_lf.h`. The
provider-side mapping section below names every upstream call and its
counterpart, or marks it deferred. The effective configuration and
`(operation, status, reason)` postconditions are in `docs/libfuturo-profile.md`.

## Provider-side mapping

`include/glueyneo/gn_lf.h` declares the provider counterparts. Every upstream
call this proposal names maps as follows. "Deferred" means the Phase 16
provider surface declares no call; the operation belongs to a later provider
phase.

| Upstream call | Provider counterpart | Status |
|---|---|---|
| `lf_get_profile` | `gn_lf_get_profile` | Stock mapping. |
| `lf_get_capability` | `gn_lf_get_capability` | Stock mapping. |
| `lf_get_snapshot_size` | `gn_lf_get_snapshot_size` | Stock mapping. |
| `lf_capture_snapshot` | `gn_lf_capture_snapshot` | Stock mapping. |
| `lf_restore_snapshot` | `gn_lf_restore_snapshot` | Stock mapping. |
| `lf_create` | `gn_lf_create` | Stock mapping. |
| `lf_destroy` | `gn_lf_destroy` | Stock mapping. |
| `lf_set_input` | `gn_lf_set_input` | Stock mapping. |
| `lf_load` | `gn_lf_load` | Stock mapping. |
| `lf_advance` | `gn_lf_advance` | Stock mapping. |
| `lf_copy_media` | `gn_lf_copy_media` | Stock mapping. |
| `lf_import_media` | `gn_lf_import_media`; the save-topology baseline is `gn_lf_save_import_baseline_v1` | Stock mapping; the baseline save import takes no scope and uses the current scope. |
| `lf_load_v2` | `gn_lf_load_multi` | Declared extension call. |
| `lf_save_export` | `gn_lf_save_export_v1` | Declared extension call. |
| `lf_save_ack` | `gn_lf_save_ack_v1` | Declared extension call. |
| `lf_destroy_v2` | `gn_lf_destroy_checked_v1` | Declared extension call. |
| `lf_unload_v2` | `gn_lf_unload_checked_v1` | Declared extension call. |
| `lf_save_import` (scope-bearing form) | none | Deferred. |
| `lf_save_scope_renew` | none | Deferred. |
| `lf_get_snapshot_info` | none | Deferred. |
| `lf_get_error_detail` | none | Deferred; the provider declares `gn_lf_error_detail` as a record only. |
| `lf_set_input_v2` | none | Deferred; the provider declares `gn_lf_input_v2` as a record only. |
| mode-bearing save/restore entry point | none | Deferred; `gn_lf_save_mode` is a record only. |

## Gap 1: BIOS and multi-span load

The stock `lf_load_request` carries one content span and has no BIOS slot, so it
cannot carry a game ZIP and a separate BIOS set at the same time.

Exact change:

```c
typedef enum lf_region_role {
  LF_REGION_BIOS = 1,
  LF_REGION_PROGRAM = 2,
  LF_REGION_FIXED = 3,
  LF_REGION_AUDIO_PROGRAM = 4,
  LF_REGION_SAMPLES = 5,
  LF_REGION_SPRITES = 6,
  LF_REGION_AUDIO_BIOS = 7,
  LF_REGION_Y_ZOOM = 8
} lf_region_role;

typedef struct lf_load_span {
  size_t struct_size;
  lf_region_role role;
  const void *data;
  size_t size_bytes;
} lf_load_span;

typedef struct lf_load_request_v2 {
  size_t struct_size;
  const lf_load_span *spans;
  uint32_t span_count;
  const char *configuration_id;
} lf_load_request_v2;

lf_status lf_load_v2(lf_instance *instance,
                     const lf_load_request_v2 *request,
                     lf_load_result *out);
```

Valid range: `span_count` is 1 through 8; each `role` is a defined
`lf_region_role` value; each `data` is non-null and `size_bytes` is positive;
`struct_size` equals `sizeof(lf_load_request_v2)` and each span's `struct_size`
equals `sizeof(lf_load_span)`.

Failure behavior: an invalid span count, role, null span or size returns
`LF_INVALID_ARGUMENT`; a span above the profile's content bound returns
`LF_LIMIT_EXCEEDED`; a profile that does not support multi-span loading returns
`LF_UNSUPPORTED`. A failed or rejected load leaves the live image unchanged and
does not advance the guest.

Postconditions: a raw ZIP needs the BIOS span; successful load clears inputs and
sets `loaded` only on success; the call copies or retains the spans it needs
before returning; no guest execution occurs.

## Gap 2: Multi-region media

The native core expects up to eight role-tagged regions and does not link a ZIP
reader. This gap reuses the `lf_region_role` and `lf_load_span` records from Gap
1; it adds no new symbol.

Exact change: map `lf_region_role` values 1 through 8 one-for-one to the native
`GN_MVS_REGION_BIOS`, `GN_MVS_REGION_PROGRAM`, `GN_MVS_REGION_FIXED`,
`GN_MVS_REGION_AUDIO_PROGRAM`, `GN_MVS_REGION_SAMPLES`, `GN_MVS_REGION_SPRITES`,
`GN_MVS_REGION_AUDIO_BIOS` and `GN_MVS_REGION_Y_ZOOM` roles.

Valid range: each role appears at most once; a role's bytes fit the native
region bound; unknown roles are rejected.

Failure behavior: an unknown or duplicate role returns `LF_INVALID_ARGUMENT`; an
oversized region returns `LF_LIMIT_EXCEEDED`; a rejected load leaves the current
image intact.

Postconditions: the adapter owns ZIP parsing and fills the role-tagged spans;
the native runtime performs no archive parsing; successful load establishes the
eight-role image, and failed validation changes nothing.

## Gap 3: Input ports

`lf_input.buttons` is one `uint32_t` mask, and a generic consumer cannot infer
the two-player split.

Exact change:

```c
typedef enum lf_input_port_id {
  LF_INPUT_PORT_P1 = 1,
  LF_INPUT_PORT_P2 = 2
} lf_input_port_id;

typedef struct lf_input_port_state {
  size_t struct_size;
  lf_input_port_id port;
  uint32_t buttons;
  uint32_t button_mask;
} lf_input_port_state;

typedef struct lf_input_v2 {
  size_t struct_size;
  const lf_input_port_state *ports;
  uint32_t port_count;
} lf_input_v2;
```

Valid range: `port_count` is 1 or 2; `port` is `LF_INPUT_PORT_P1` or
`LF_INPUT_PORT_P2`; `button_mask` is a subset of the profile's `input_mask`;
`buttons` has no bits outside `button_mask`.

Failure behavior: an invalid port, an out-of-profile mask or a null record
returns `LF_INVALID_ARGUMENT` and changes no input state.

Postconditions: inputs remain held until changed and clear on a successful load
or reset; the 20-bit MVS mask maps to the two port records; the profile's
`input_mask` remains `0x000FFFFF`.

The stock `lf_set_input` call carries the same 20-bit mask, and
`docs/libfuturo-profile.md` documents that mask's exact bit layout as the
current integration route. The per-port records above are declarative.

## Gap 4: MVS 12 MHz cadence

`lf_time_unit` lacks an MVS 12 MHz tick, so `core_ticks` cannot be expressed
exactly.

Exact change: add `LF_TIME_MVS_MASTER_TICK = 4` to `lf_time_unit`. One tick is
one 12,000,000 Hz cycle.

Valid range: `cumulative_core_ticks` is the unsigned 64-bit sum of elapsed
12 MHz cycles and must not wrap. This gap adds no `elapsed_cycles` field to
`lf_run_result`; it changes only the `lf_time_unit` value that interprets the
existing `cumulative_core_ticks`.

Failure behavior: an invalid request returns `LF_INVALID_ARGUMENT` before guest
mutation; no partial counter is reported as complete.

Postconditions: `cumulative_core_ticks` sums the actual elapsed cycles;
`core_ticks_valid` is set only when progress occurred; counters reset on a
successful load; the provider never derives ticks as `frames × 202752`; partial
progress remains exact without rounding drift.

## Gap 5: XRGB8888 video

`lf_video_format` has `LF_VIDEO_GRAY8`, `LF_VIDEO_RGB24` and
`LF_VIDEO_INDEX8`; it has no XRGB8888.

Exact change: add `LF_VIDEO_XRGB8888 = 4` to `lf_video_format`. The pixel is a
native-endian `uint32_t` with value `0x00RRGGBB`.

Valid range: `video_bytes_per_pixel=4`; `video_stride_bytes` is at least
`video_width × 4`; `video_capacity_bytes` covers
`(video_height - 1) × video_stride_bytes + video_width × 4`.

Failure behavior: an invalid format, stride or capacity returns
`LF_INVALID_ARGUMENT` or `LF_BUFFER_TOO_SMALL` before guest mutation and writes
no pixel.

Postconditions: `video_valid` is set only when a complete frame was produced;
channel order is documented as `0x00RRGGBB`; an opt-in RGB24 downgrade is a
provider-side option and is documented separately.

## Gap 6: Save topology

One media span cannot express GNST snapshots, the GNSV durable-save receipt and
ack lifecycle, raw SRAM, and the historical-versus-preserve-current modes.

Exact change:

```c
typedef enum lf_save_mode {
  LF_SAVE_HISTORICAL = 1,
  LF_SAVE_PRESERVE_CURRENT = 2
} lf_save_mode;

typedef struct lf_snapshot_info {
  uint32_t size;
  uint32_t format_id;
  uint32_t replay_id;
  uint32_t durable_save_id;
  uint32_t public_abi_id;
  uint32_t profile_id;
  uint32_t configuration_id;
  uint8_t media_identity_sha256[32];
} lf_snapshot_info;

typedef struct lf_save_scope {
  uint32_t size;
  uint32_t reserved;
  uint8_t scope[16];
} lf_save_scope;

typedef struct lf_save_receipt {
  uint32_t size;
  uint32_t reserved;
  uint8_t scope[16];
  uint64_t load_generation;
  uint64_t restore_branch;
  uint64_t mutation_sequence;
  uint64_t export_sequence;
} lf_save_receipt;

/* Defined here, before its first use in document order. Gap 7 adds only the
 * lf_get_error_detail query, so applying the blocks in order compiles. */
typedef struct lf_error_detail {
  uint32_t struct_size;
  uint32_t operation;
  lf_status status;
  uint32_t reason;
  uint32_t field;
  uint32_t offset;
} lf_error_detail;

lf_status lf_save_export(lf_instance *instance, void *destination,
                         size_t capacity_bytes, size_t *extent_bytes,
                         lf_save_receipt *receipt, size_t receipt_size,
                         lf_error_detail *detail, size_t detail_size);
lf_status lf_save_import(lf_instance *instance, const void *source,
                         size_t extent_bytes, lf_save_scope *scope,
                         size_t scope_size, lf_error_detail *detail,
                         size_t detail_size);
lf_status lf_save_ack(lf_instance *instance, const lf_save_receipt *receipt,
                      size_t receipt_size, lf_error_detail *detail,
                      size_t detail_size);
lf_status lf_save_scope_renew(lf_instance *instance, lf_save_scope *scope,
                              size_t scope_size, lf_error_detail *detail,
                              size_t detail_size);
lf_status lf_get_snapshot_info(lf_instance *instance, lf_snapshot_info *out,
                               size_t out_size);
```

Valid range: `scope` is 16 nonzero bytes and is never reused by the host for
another instance lifetime; `receipt_size` equals `sizeof(lf_save_receipt)`;
`out_size` equals `sizeof(lf_snapshot_info)`; the exported envelope is exactly
65,632 bytes (96-byte header plus 65,536-byte payload).

Failure behavior: a stale, duplicate, reordered or restore-invalidated receipt
returns `LF_INVALID_ARGUMENT` with the matching save reason; a short destination
returns `LF_BUFFER_TOO_SMALL`; an oversized source returns `LF_LIMIT_EXCEEDED`.
A rejected import, restore or ack copies no SRAM and does not clear the dirty
state.

Postconditions: export issues the latest receipt only after validation; ack
consumes only the exact latest unconsumed receipt after the host commit; restore
dirties the SRAM and invalidates the prior receipt; dirty state is not cleared
early; preserve-current is additive through `gn_state_restore_v2` and never
patches GNST bytes; historical and preserve-current remain distinct and are
proven separately.

`lf_save_mode` is reserved for a mode-bearing import or restore entry point. No
frozen provider call takes a mode: the stock restore and baseline import paths
are the historical mode. The preserve-current route is additive through
`gn_state_restore_v2`, which is implemented natively in this tree. The provider
still exposes only the historical mode, so a mode-bearing provider entry point
remains deferred to a later provider phase. The two modes remain distinct
native contracts and are proven separately.

Provider-side mapping: `lf_save_export` maps to `gn_lf_save_export_v1` and
`lf_save_ack` maps to `gn_lf_save_ack_v1`. The stock `lf_import_media` call maps
to `gn_lf_import_media`. The save-topology baseline import maps to
`gn_lf_save_import_baseline_v1`; it takes no scope parameter and uses the
current scope. The scope-bearing `lf_save_import` form declared above,
`lf_get_snapshot_info` and `lf_save_scope_renew` have no provider-side
counterpart in the Phase 16 freeze and are deferred; the provider header
declares the record types for naming but not those calls. The call-by-call
table is in "Provider-side mapping" above.

## Gap 7: Error detail

The coarse `lf_status` cannot carry Glueyneo's actionable save and state
reasons.

Exact change:

```c
/* lf_error_detail is defined in Gap 6 so the proposal applies in document
 * order. This gap adds only the query that returns it. */
lf_status lf_get_error_detail(lf_instance *instance, lf_error_detail *out,
                              size_t out_size);
```

Valid range: `out_size` equals `sizeof(lf_error_detail)`; `operation` names the
failed operation; `reason` carries the exact `GN_STATE_REASON_*` or
`GN_MVS_SAVE_REASON_*` numeric value.

Failure behavior: a call with no recorded detail returns `LF_INVALID_ARGUMENT`
and leaves the output unchanged.

Postconditions: the detail describes the most recent failed call; a successful
call clears it; every native status and reason maps to `LF_*` plus the numeric
reason; a guest CPU fault is `LF_STOP_CORE_HALTED` with detail, not a generic
error.

## Gap 8: Lifecycle policy

Checked unload and destroy need a host-work resolution policy that no `lf_*`
call expresses.

Exact change:

```c
typedef enum lf_lifecycle_policy {
  LF_LIFECYCLE_REQUIRE_RESOLVED = 1,
  LF_LIFECYCLE_ALLOW_DISCARD = 2
} lf_lifecycle_policy;

typedef struct lf_lifecycle_result {
  uint32_t struct_size;
  uint32_t discarded_pending;
} lf_lifecycle_result;

lf_status lf_destroy_v2(lf_instance **owned, lf_lifecycle_policy policy,
                        uint32_t host_work_resolved,
                        lf_lifecycle_result *out, size_t out_size,
                        lf_error_detail *detail, size_t detail_size);
lf_status lf_unload_v2(lf_instance *instance, lf_lifecycle_policy policy,
                       uint32_t host_work_resolved,
                       lf_lifecycle_result *out, size_t out_size,
                       lf_error_detail *detail, size_t detail_size);
```

Valid range: `policy` is `LF_LIFECYCLE_REQUIRE_RESOLVED` or
`LF_LIFECYCLE_ALLOW_DISCARD`; `host_work_resolved` is 0 or 1; `out_size` equals
`sizeof(lf_lifecycle_result)`.

Failure behavior: a policy refusal returns `LF_INVALID_ARGUMENT` with
`GN_MVS_SAVE_REASON_HOST_WORK_PENDING`; the refusal keeps the handle usable and
destroys nothing.

Postconditions: both policies require `host_work_resolved=1`; REQUIRE_RESOLVED
refuses pending core SRAM; ALLOW_DISCARD drops pending core SRAM only after a
checked replacement succeeds; `discarded_pending` reports that loss and makes no
durable-completion claim; explicit discard is available only through this
extension.
