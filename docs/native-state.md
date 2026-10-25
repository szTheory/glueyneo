# Native diagnostic continuation state

## Scope and ownership

`gn_state_*_v1` is a native continuation tracer for the bounded
`GN_PROFILE_DIAGNOSTIC` profile. It records the diagnostic 68000 CPU and its
4 KiB mapped RAM so a separately loaded owner of the same normalized media can
continue from the same completed API call. It does not encode a complete MVS
machine, the YM2610/Z80/calendar/video devices, a durable save, or a replay
file. The behavior proved here belongs to this diagnostic implementation and
its current test evidence; it does not establish cross-build compatibility or
hardware fidelity.

The caller owns capture storage and may overwrite or release it as soon as
`gn_state_restore_v1` returns. The instance retains no caller buffer. Capture
and restore do not run the guest, call external devices, read or write files,
write output, or read host time. The native core continues to own the loaded
media, CPU, RAM, and callbacks for the full instance lifetime. Calls on one
instance remain single-threaded and non-reentrant.

## Public operations

| Operation | Contract |
| --- | --- |
| `gn_state_capacity_v1` | Requires a loaded diagnostic image and a naturally aligned writable `size_t`. Returns the fixed maximum `GN_STATE_MAX_SIZE_V1` (4,336 bytes). Reset, run, capture, and restore do not change it. |
| `gn_state_capture_v1` | Requires a loaded diagnostic image, caller buffer with at least the maximum capacity, a naturally aligned writable count, and either no detail (`NULL`, size 0) or an aligned v1 detail record of exactly `sizeof(gn_state_detail_v1)`. Success writes exactly 4,336 bytes; extra capacity stays untouched. A failed capture sets a safe non-overlapping count to zero. |
| `gn_state_restore_v1` | Requires a loaded diagnostic image, a readable caller byte range of exactly 4,336 bytes, and an optional detail record using the same exact-size rule. The input is fully validated before live guest state changes. |
| `gn_state_compatibility_v1` | Requires a loaded diagnostic image and an aligned writable `gn_state_compatibility_info_v1` buffer whose size equals `sizeof` that record. Failure leaves the output record untouched. |
| `gn_state_reason_string` | Returns static fixed text for a reason value; unknown values return `unknown state reason`. The strings contain no guest input, host pointer, or path. |

All non-null pointers must refer to valid readable or writable host memory for
their advertised size and full call. Input, output, and detail ranges must not
overlap each other or live instance storage. The implementation detects known
instance, image, media, RAM, and CPU allocation ranges with overflow-safe
address arithmetic. It does not validate arbitrary, dangling, or fabricated
pointers. On an aliased output range, the function returns
`GN_STATUS_INVALID_ARGUMENT` without writing through the alias; the caller's
non-overlap precondition is not met. State input is consumed only during the
call and never retained.

The capacity query and compatibility query are side-effect free. The capacity
is the maximum emitted length, not a promise that an instance is currently
eligible to capture. Capture is eligible after successful diagnostic load or
reset and after a completed raw run or normal STOP. It does not advance the
guest. A status-OK `GN_RUN_FAULT` latches a guest fault; capture then returns
`GN_STATUS_INVALID_STATE` until reset or a successful restore. Active CPU
execution, host CPU faults, and invalid CPU relations fail closed. Restore can
replace a previously faulted guest continuation after its entire envelope is
validated. Reset retains the cached media identity.

`gn_status` values 0 through 6 remain unchanged. State details use the separate
fixed-width `gn_state_reason` and `gn_state_detail_v1` record. `detail_size`
must be zero when detail is null and must exactly match the v1 record size
otherwise. A detail record reports only numeric `reason`, `section`, `field`,
and byte `offset`; no input strings, addresses, or source bytes are returned.

| Detail reason | Status | Meaning |
| --- | --- | --- |
| `NONE` | `GN_STATUS_OK` | Operation succeeded. |
| `INVALID_ARGUMENT` | `GN_STATUS_INVALID_ARGUMENT` | Required pointer, size, or call argument is invalid. |
| `INVALID_STATE` | `GN_STATUS_INVALID_STATE` | No loaded image or no cached diagnostic identity. |
| `UNSUPPORTED_PROFILE` | `GN_STATUS_UNSUPPORTED_PROFILE` | Loaded image is outside this diagnostic codec. |
| `ACTIVE_CALL` | `GN_STATUS_INVALID_STATE` | CPU execution is active. |
| `GUEST_FAULT` | `GN_STATUS_INVALID_STATE` | A guest fault was returned with status OK since reset/load/restore. |
| `CPU_STATE` | `GN_STATUS_CPU_FAILURE` for capture; `GN_STATUS_INVALID_MEDIA` for an invalid encoded record | CPU capture or semantic CPU relation is invalid. |
| `CAPACITY` | `GN_STATUS_INVALID_ARGUMENT` | Capture capacity is below 4,336 bytes; payload bytes are untouched and count is zero. |
| `TRUNCATED` / `TRAILING_BYTES` | `GN_STATUS_INVALID_ARGUMENT` | Restore length is smaller/larger than the exact envelope. |
| `FORMAT` | `GN_STATUS_INVALID_ARGUMENT` | Magic, envelope version, header size, total size, or format ID does not match. |
| `SECTION` / `RESERVED` | `GN_STATUS_INVALID_MEDIA` | Required section shape/order or zero-reserved field is invalid. |
| `REPLAY_IDENTITY` / `PROFILE_IDENTITY` / `CONFIGURATION_IDENTITY` | `GN_STATUS_UNSUPPORTED_PROFILE` | The corresponding semantic identity is not implemented by this reader. |
| `MEDIA_IDENTITY` | `GN_STATUS_INVALID_MEDIA` | The loaded immutable normalized media differs from the envelope. |
| `ALIAS` | `GN_STATUS_INVALID_ARGUMENT` | A known live-owned range overlaps capture input/output. |

Some precondition failures that make the detail destination itself unsafe or
aliased leave that detail destination untouched. Aliased count/payload ranges
are rejected before any attempted write. A valid, separate count is set to
zero before capacity, lifecycle, eligibility, or CPU-state failures.

## Envelope v1

Every integer is unsigned, fixed-width, and big-endian. The envelope is exactly
4,336 bytes: a 72-byte header followed by the required CPU and RAM sections in
that order. No native C structure layout is serialized.

| Offset | Size | Field | Value |
| ---: | ---: | --- | --- |
| 0 | 4 | Magic | ASCII `GNST` |
| 4 | 4 | Envelope version | 1 |
| 8 | 4 | Header size | 72 |
| 12 | 4 | Total length | 4,336 |
| 16 | 4 | Format ID | 1 |
| 20 | 4 | Replay behavior ID | 1 |
| 24 | 4 | Profile ID | `GN_PROFILE_DIAGNOSTIC` (1) |
| 28 | 4 | Configuration ID | Diagnostic configuration v1 (1) |
| 32 | 32 | Media identity | Cached SHA-256 digest |
| 64 | 4 | Required section count | 2 |
| 68 | 4 | Reserved | Must be zero |

Each section starts with a big-endian `(section_id, payload_length)` pair. CPU
section ID 1 has a 152-byte payload; RAM section ID 2 has a 4,096-byte payload.
The RAM section is the mapped diagnostic region at guest address `0x1000`.
Reserved header and CPU bytes must be zero. Missing, reordered, duplicate,
unknown, or incorrectly sized sections are rejected.

The CPU payload encodes named D0-D7 and A0-A7 registers, PC, previous PC, USP,
SSP, fault PC, SR, instruction register, stopped/IRQ/reset/exception fields,
then completed instruction, instruction, reset, exception, idle, total-cycle,
and reset-signal counters. Its 3 reserved bytes follow the five one-byte
control fields. Validation checks CPU scalar domains, active stack relation,
reset debt, and counter arithmetic before apply. Capture and restore preserve
the current diagnostic backend's exact integer counters; the implementation
does not infer fractional sound phase or MVS frame carry.

The envelope includes only future-affecting guest state and required immutable
identity. Private CPU pointers, callbacks, allocator bindings, trace history,
host observations, frontend output, and test hooks are not serialized. CPU
apply preserves the destination's bus and allocator bindings and clears its
observation-only fetch trace. RAM and CPU are staged and validated before a
no-allocation, no-callback apply. A successful restore copies staged RAM and
clears the diagnostic guest-fault latch; rejection leaves live CPU and RAM
unchanged.

## Independent compatibility identities

`gn_state_compatibility_info_v1` exposes separate fields for format, replay
behavior, durable-save, public ABI, profile, and configuration compatibility.
The current format/replay/public ABI/profile/configuration IDs are each 1.
They occupy separate fields and have separate meanings; their values may be
versioned independently. `durable_save_id` is 0 because no durable save is
implemented. No durable save, process-restart portability, network security,
or cross-build guarantee follows from this tracer.

The format, replay, profile, and configuration IDs are import gates. A
reader rejects unsupported values before nested CPU or RAM state can be
applied. The public ABI ID is descriptive compatibility metadata; it is not a
claim that a state byte buffer is a C ABI. The media SHA-256 is also an import
gate, but it is not a source-code hash, MAC, signature, proof of authenticity,
proof of distribution rights, or evidence that two implementations are
equivalent.

At successful diagnostic load, the core hashes one canonical role order:

1. A domain tag, profile and configuration IDs.
2. ROM role, guest base, mapped length, source length, and all immutable ROM
   bytes.
3. RAM role, guest base, mapped length, supplied initialization-prefix length,
   and all 4,096 effective initial RAM bytes after zero-fill.

Manifest descriptor order and host source pointers are excluded. Role, base,
extent, source-prefix presence/length, effective mapped bytes, profile, or
configuration changes alter the normalized preimage. The digest is cached
after load and remains fixed through reset, run, capture, and restore; unload
or replacement ends that cache lifetime.

SHA-256 follows the algorithm in [RFC 6234](https://www.rfc-editor.org/rfc/rfc6234.html),
published May 2011, sections 4.1, 5.1, 6.1, and 6.2. This small C17
implementation was written from the algorithm specification; no RFC sample
code was copied and no new dependency was introduced. Empty, `abc`, the
56-byte padding-boundary vector, and a 640-byte exact-block-multiple vector
are checked against the RFC 6234 Section 8.5 SHA-256 test driver vectors.
These vectors establish implementation correctness for those tested cases,
not authenticity of a captured envelope.

## Validation and mutation boundary

Restore validates in this order: API/lifecycle and pointer contract; exact
trusted length and outer magic/version/header/format; required sections and
zero-reserved fields; replay/profile/configuration/media compatibility; CPU
relations and counter arithmetic; bounded RAM staging; then named CPU apply
and RAM commit. Input strings are never interpreted, and no caller buffer is
retained. Unsupported IDs, malformed bytes, invalid CPU state, and media
mismatch are rejected before live mutation.

The current codec is deliberately limited to this diagnostic profile. Plans
04-02 through 04-04 must supply canonical and validated device-state codecs
before any broader MVS machine snapshot can be claimed. See
[state-inventory.md](state-inventory.md) for the field-by-field ownership,
validation, observer-reset, and downstream-chip obligations.
