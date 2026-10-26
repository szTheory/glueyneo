# Native continuation state

## Scope and ownership

`gn_state_*_v1` encodes bounded native continuation for two explicitly
implemented profiles: `GN_PROFILE_DIAGNOSTIC` and the admitted MVS MSX
profile. The diagnostic profile records its 68000 CPU and 4 KiB mapped RAM.
The MVS profile records the current bounded CPU, board, video, memory, Z80,
PCM converter, and YM2610 continuation. Each restore requires a separately
loaded owner with the same profile, configuration, replay behavior, and
normalized media identity. These schemas are not durable saves or replay
files. Their current tests do not establish cross-build compatibility or
broad hardware fidelity.

The caller owns capture storage and may overwrite or release it as soon as
`gn_state_restore_v1` returns. The instance retains no caller buffer. Capture
and restore do not run the guest, call external devices, read or write files,
write output, or read host time. The native core continues to own the loaded
media, CPU, RAM, and callbacks for the full instance lifetime. Calls on one
instance remain single-threaded and non-reentrant.

## Public operations

| Operation | Contract |
| --- | --- |
| `gn_state_capacity_v1` | Requires a loaded diagnostic or MVS image and a naturally aligned writable `size_t`. Diagnostic capacity is 4,336 bytes. MVS capacity is derived once from its loaded memory extents and the checked Z80/YM payload sizes. Run, reset, capture, and restore do not change that loaded-image capacity. |
| `gn_state_capture_v1` | Requires a loaded supported image, a non-null caller buffer with the profile's exact capacity or more, a naturally aligned writable count, and either no detail (`NULL`, size 0) or an aligned v1 detail record of exactly `sizeof(gn_state_detail_v1)`. Success writes exactly the profile capacity; extra bytes stay untouched. A failed capture sets a safe non-overlapping count to zero. |
| `gn_state_restore_v1` | Requires a loaded supported image, a readable caller byte range whose length exactly matches that image's envelope, and an optional detail record using the same exact-size rule. The input is fully validated and staged before live guest state changes. |
| `gn_state_compatibility_v1` | Requires a loaded supported image and an aligned writable `gn_state_compatibility_info_v1` buffer whose size equals `sizeof` that record. Failure leaves the output record untouched. |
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

The capacity and compatibility queries are side-effect free. Capacity is the
maximum emitted length, not a promise that an instance is currently eligible
to capture. For both supported profiles, capture is eligible after successful
load or reset and after a completed raw run or normal STOP. Capture does not
advance the guest, tick a chip, poll input, flush audio, or read host time. A
status-OK `GN_RUN_FAULT` or a latched MVS bus/device failure blocks capture
with `GN_STATUS_INVALID_STATE` until reset or a successful restore. Active CPU
execution, an active PCM call, and invalid nested chip relations fail closed.
Restore can replace a previously faulted continuation only after its entire
profile-specific envelope has validated and all staging/rebind work succeeds.
Reset retains the cached media identity and capacity.

`gn_status` values 0 through 6 remain unchanged. State details use the separate
fixed-width `gn_state_reason` and `gn_state_detail_v1` record. `detail_size`
must be zero when detail is null and must exactly match the v1 record size
otherwise. A detail record reports only numeric `reason`, `section`, `field`,
and byte `offset`; no input strings, addresses, or source bytes are returned.

| Detail reason | Status | Meaning |
| --- | --- | --- |
| `NONE` | `GN_STATUS_OK` | Operation succeeded. |
| `INVALID_ARGUMENT` | `GN_STATUS_INVALID_ARGUMENT` | Required pointer, size, or call argument is invalid. |
| `INVALID_STATE` | `GN_STATUS_INVALID_STATE` | No loaded image or no cached supported-profile identity/capacity. |
| `UNSUPPORTED_PROFILE` | `GN_STATUS_UNSUPPORTED_PROFILE` | Loaded image is outside the diagnostic and MVS MSX codecs, or a requested identity is not implemented. |
| `ACTIVE_CALL` | `GN_STATUS_INVALID_STATE` | CPU execution is active. |
| `GUEST_FAULT` | `GN_STATUS_INVALID_STATE` | A raw status-OK guest fault or MVS bus/device failure is latched since load/reset/restore. |
| `CPU_STATE` | `GN_STATUS_CPU_FAILURE` for capture; `GN_STATUS_INVALID_MEDIA` for an invalid encoded record | CPU capture or semantic CPU relation is invalid. |
| `CAPACITY` | `GN_STATUS_INVALID_ARGUMENT` | Non-null capture buffer capacity is below the loaded profile's exact size; payload bytes are untouched and a separate count is zero. A null capture buffer reports `INVALID_ARGUMENT`, including when capacity is zero. |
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

## MVS MSX continuation profile

MVS MSX uses the shared v1 `GNST` envelope header and five required sections
in fixed order: CPU (1), memory (2), board (3), sound (4), YM2610 (5). Every
integer is fixed-width big-endian; native C structure bytes and pointers are
never serialized. The header uses format ID 1, replay ID 1, profile
`GN_MVS_PROFILE_MSX`, configuration ID 2, the cached MVS media digest, section
count 5, and a zero reserved word. Length must equal the capacity cached for
the loaded image, with no truncated or trailing bytes.

| Section | Payload contract | Current public fixture measurement |
| --- | --- | ---: |
| CPU (1) | Named 68000 CPU fields and counters; 152 bytes. | 152 bytes |
| Memory (2) | Work RAM, backup RAM, palette RAM, then video RAM words encoded big-endian. Length is derived from the loaded allocations. | 217,088 bytes: 65,536 + 65,536 + 16,384 + 34,816 × 2 |
| Board (3) | Fixed schema for registers, protection/banks, input, raster/IRQ/frame carry, watchdog, calendar, scheduler, progress counters, and bounded protocol observations. | 2,794 bytes |
| Sound (4) | Canonical `GZ80` v1 payload followed by guest handshake/RAM/banks, PCM phase, and both filter histories. | 2,781 bytes: 76-byte Z80 + 2,705-byte fixed payload |
| YM2610 (5) | Exact checked private `GYM1` v1 payload; size is queried from the staged/current candidate. | 1,186 bytes for this fixture and source revision |

With the public fixture produced by `public_sound_test --write-fixture`, the
measured envelope capacity is **224,113 bytes**: 72-byte header + 40 bytes of
section headers + the five payload sizes above. Capacity is calculated from
the loaded memory extents plus actual Z80 and YM payload sizes at successful
load, then remains stable across run, reset, capture, restore, and failed media
replacement. The 1,186-byte YM payload is a measurement for this fixture, not
a universal constant. No ROM/BIOS bytes are included in this evidence.

The media identity is SHA-256 over a domain tag, MVS profile/configuration,
then every role from BIOS through Y-zoom in ascending role order. For each
role, it hashes the role number and a presence flag, and, when present, the
effective loaded extent and transformed bytes. Thus manifest descriptor order
and the caller's linear/word-swap selector do not affect identity when the
effective bytes match. Optional audio-BIOS presence, any effective role bytes
or extent, profile, or configuration changes the digest. The digest is cached
only on successful load; a failed replacement preserves the previous image,
identity, and capacity. Reset and restore do not recompute it.

Restore checks outer identities and exact section IDs/lengths before nested
validation. It stages the CPU state, board and sound scalar payloads, GZ80 and
GYM1 candidates, destination callbacks, and owned allocations before changing
the live image. The commit keeps the destination image, allocator, media,
callbacks, and work/save/palette/video allocation addresses; it copies the
historical guest bytes into those existing allocations and transfers staged
chip ownership. The current commit path makes no fallible image allocation or
callback after apply begins. Rejected restores leave the previous state and
backup-RAM address unchanged. The caller may overwrite or free the input as
soon as restore returns; the core never retains it.

MVS capture is eligible after load/reset and completed raw, frame, or STOP
boundaries, provided no active call, bus fault, MVS failure, sound failure, or
active PCM sink/capture is latched. A raw `GN_RUN_FAULT` with `GN_STATUS_OK`
is also fault-latched and blocks capture. A validated restore can recover the
tested raw guest-fault and sound-device-fault classes by installing a clean
continuation; it does not run the guest to repair state. Rejected input does
not advance the guest, tick chips, poll controls, write output, or clear the
fault. Capture failures leave payload bytes untouched and set a safe separate
count to zero. A null payload pointer is `INVALID_ARGUMENT`, even with a zero
capacity; a non-null short buffer is `CAPACITY`; an oversized capture writes
only the exact envelope; and restore rejects short/trailing input before
mutation. Known caller/live-storage aliases are rejected before writing
through the alias.

Exact payload size is measured, but peak aggregate staging allocation across
the C and C++ chip paths is **not measured**. The 224,113-byte envelope is not
a staging-memory cap. This remains a blocking measurement for downstream
qualification; the implementation and current test evidence make no peak
allocation claim. The private MVS transaction suite verifies exact future
guest/video/PCM/time continuation, status-OK raw-fault rejection/recovery,
sound-fault recovery, stable backup-RAM address, and caller transfer-buffer
lifetime. The identity suite verifies normalized role/layout equivalence,
foreign-media/configuration/profile/replay/format/section rejection, optional
role presence, reset/failed-replacement capacity stability, and rejected-load
state-byte equality.

## Diagnostic envelope v1

Every integer is unsigned, fixed-width, and big-endian. The diagnostic
envelope is exactly 4,336 bytes: a 72-byte header followed by the required CPU
and RAM sections in that order. No native C structure layout is serialized.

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
The current format, replay, and public ABI IDs are 1. Diagnostic profile and
configuration IDs are 1; MVS uses `GN_MVS_PROFILE_MSX` and configuration ID 2.
They occupy separate fields and have separate meanings; their values may be
versioned independently. `durable_save_id` is 0 because no durable save is
implemented. No durable save, process-restart portability, network security,
or cross-build guarantee follows from these continuation codecs.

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

For MVS, the normalized identity hashes a separate domain tag, MVS profile and
configuration, then each role in ascending role order: role number, explicit
presence flag, and, when present, effective owned extent and transformed bytes.
The caller's descriptor order and layout selector are excluded after the
loader has copied or word-swapped bytes. Equivalent effective role bytes
therefore produce equal identities when manifest order or layout
representation differs. Optional audio-BIOS or Y-zoom presence is part of the
preimage, as are every role's length and bytes. The v3 MVS manifest requires
Y-zoom in this profile; audio BIOS is optional. The digest is computed once
after successful MVS load and remains cached across reset and restore.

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
trusted length and outer magic/version/header/format; replay/profile/
configuration/media identities; required section count/order/length and
reserved fields; nested CPU, board, sound, Z80, and YM relations; bounded
staging and destination callback rebinding; then the no-fail guest apply and
retained-memory copy. Input strings are never interpreted, and no caller
buffer is retained. Unsupported IDs, malformed bytes, invalid nested state,
and media mismatch are rejected before live mutation.

The codecs remain limited to the implemented diagnostic and bounded MVS MSX
profiles. Plans 04-02 through 04-04 supplied canonical, validated device
sections; later phase work must close its independent compatibility,
portability, staging-bound, and broader phase-goal evidence before making
additional claims. See
[state-inventory.md](state-inventory.md) for the field-by-field ownership,
validation, observer-reset, and downstream-chip obligations.
