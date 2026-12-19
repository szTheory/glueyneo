/* SPDX-License-Identifier: MIT */
#include "glueyneo/gn_lf.h"
#include "glueyneo/glueyneo.h"
#include "../mvs/mvs_bundle.h"
#include "../host/mvs_archive.h"
#include "adapter_private.h"

#include <stddef.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

#ifndef GLUEYNEO_SOURCE_REVISION
#define GLUEYNEO_SOURCE_REVISION "unknown"
#endif

/* The frozen provider profile and configuration selectors. These are string
 * literals, not writable storage. */
#define GN_LF_PROFILE_ID "glueyneo-mvs-v1"
#define GN_LF_CONFIGURATION_ID "glueyneo-mvs-v1"
#define GN_LF_CONFIGURATION_RGB24_ID "glueyneo-mvs-v1-rgb24"

/* Private configuration kinds. The public contract selects one through the
 * frozen configuration_id strings; nothing outside this file names the kind. */
enum gn_lf_configuration_kind {
    GN_LF_CONFIGURATION_DEFAULT = 1u,
    GN_LF_CONFIGURATION_RGB24 = 2u
};

/* One read-only entry per accepted configuration. The default writes native
 * XRGB8888 words directly into the caller buffer; RGB24 stages the native
 * frame and converts it. Both entries are static storage. The id is stored
 * inline rather than as a pointer so the table stays in .rodata on ELF hosts:
 * relocatable const data lands in .data.rel.ro, which the writable-storage
 * audit reports as mutable global state. */
#define GN_LF_CONFIGURATION_ID_CAPACITY 24u

typedef struct gn_lf_configuration_entry {
    char id[GN_LF_CONFIGURATION_ID_CAPACITY];
    uint32_t kind;
    uint32_t video_format;
    uint32_t bytes_per_pixel;
    size_t min_stride_bytes;
} gn_lf_configuration_entry;

static const gn_lf_configuration_entry gn_lf_configurations[] = {
    {GN_LF_CONFIGURATION_ID, GN_LF_CONFIGURATION_DEFAULT,
     (uint32_t)GN_LF_VIDEO_XRGB8888, 4u, (size_t)1280u},
    {GN_LF_CONFIGURATION_RGB24_ID, GN_LF_CONFIGURATION_RGB24,
     (uint32_t)LF_VIDEO_RGB24, 3u, (size_t)960u},
};

/* Private gn_lf_error_detail.operation values. The installed header reserves
 * the field but does not define values yet. */
#define GN_LF_OPERATION_LOAD_MULTI UINT32_C(1)
#define GN_LF_OPERATION_LOAD UINT32_C(2)
#define GN_LF_OPERATION_INPUT UINT32_C(3)
#define GN_LF_OPERATION_ADVANCE UINT32_C(4)
#define GN_LF_OPERATION_SNAPSHOT_SIZE UINT32_C(5)
#define GN_LF_OPERATION_SNAPSHOT_CAPTURE UINT32_C(6)
#define GN_LF_OPERATION_SNAPSHOT_RESTORE UINT32_C(7)
#define GN_LF_OPERATION_SAVE_EXPORT UINT32_C(8)
#define GN_LF_OPERATION_SAVE_IMPORT UINT32_C(9)
#define GN_LF_OPERATION_SAVE_ACK UINT32_C(10)
#define GN_LF_OPERATION_LIFECYCLE UINT32_C(11)
#define GN_LF_OPERATION_MEDIA_COPY UINT32_C(12)
#define GN_LF_OPERATION_MEDIA_IMPORT UINT32_C(13)

/* The provider-defined identity of the stock media span. The native query
 * exposes only the 32-byte media digest, so the string is a provider constant,
 * not a native value. It is a string literal in read-only storage. */
#define GN_LF_MEDIA_IDENTITY_ID "glueyneo-mvs-sram-v1"

/* The provider receipt must be a field-for-field native receipt: the adapter
 * copies it without reinterpretation and delegates every equality check to the
 * native ack. A layout drift is a compile error, never a silent mismatch. */
_Static_assert(sizeof(gn_lf_save_receipt) == sizeof(gn_mvs_save_receipt_v1),
               "provider save receipt size must match the native receipt");
_Static_assert(offsetof(gn_lf_save_receipt, scope) ==
                   offsetof(gn_mvs_save_receipt_v1, scope),
               "provider save receipt scope offset must match native");
_Static_assert(offsetof(gn_lf_save_receipt, load_generation) ==
                   offsetof(gn_mvs_save_receipt_v1, load_generation),
               "provider save receipt load_generation offset must match native");
_Static_assert(offsetof(gn_lf_save_receipt, restore_branch) ==
                   offsetof(gn_mvs_save_receipt_v1, restore_branch),
               "provider save receipt restore_branch offset must match native");
_Static_assert(offsetof(gn_lf_save_receipt, mutation_sequence) ==
                   offsetof(gn_mvs_save_receipt_v1, mutation_sequence),
               "provider save receipt mutation_sequence offset must match native");
_Static_assert(offsetof(gn_lf_save_receipt, export_sequence) ==
                   offsetof(gn_mvs_save_receipt_v1, export_sequence),
               "provider save receipt export_sequence offset must match native");

/* The provider lifecycle result is the native result record unchanged: the
 * adapter copies it only after a successful native transition and performs no
 * policy check of its own. A layout or policy drift is a compile error. */
_Static_assert(sizeof(gn_lf_lifecycle_result) ==
                   sizeof(gn_mvs_save_lifecycle_result_v1),
               "provider lifecycle result size must match native");
_Static_assert((uint32_t)GN_LF_LIFECYCLE_REQUIRE_RESOLVED ==
                   (uint32_t)GN_MVS_SAVE_LIFECYCLE_REQUIRE_RESOLVED,
               "provider require-resolved policy must match native");
_Static_assert((uint32_t)GN_LF_LIFECYCLE_ALLOW_DISCARD ==
                   (uint32_t)GN_MVS_SAVE_LIFECYCLE_ALLOW_DISCARD,
               "provider allow-discard policy must match native");

/* The derived per-instance save scope. Two FNV-1a passes over a fixed tag and
 * the explicitly little-endian bytes of the provider record address and the
 * load epoch produce sixteen nonzero bytes. The scope is bound once per load
 * through the native scope-renew call; no static counter participates, so the
 * writable-global audit sees no new mutable storage. The second pass walks the
 * tag in reverse and starts from a second distinct 64-bit basis: the 32-bit
 * halves of the FNV-1a offset basis swapped (not a byte reversal). */
#define GN_LF_SCOPE_TAG "glueyneo-lf-save-scope-v1"
#define GN_LF_SCOPE_FNV_BASIS UINT64_C(14695981039346656037)
#define GN_LF_SCOPE_FNV_BASIS_REVERSED UINT64_C(0x84222325cbf29ce4)
#define GN_LF_SCOPE_FNV_PRIME UINT64_C(1099511628211)
#define GN_LF_SCOPE_BYTES ((size_t)16u)
#define GN_LF_MEDIA_MIRROR_BYTES GN_MVS_SAVE_PAYLOAD_V1_BYTES

/* Every live provider record carries this tag. `gn_lf_destroy` and
 * `gn_lf_destroy_checked_v1` take a caller `lf_instance **owned` slot and read
 * the candidate record pointer from `*owned`. The contract requires `owned` to
 * point at the host's own handle slot; an interior pointer into provider memory
 * is invalid caller use with unspecified behavior (the pinned libfuturo
 * contract: aliasing is invalid caller use and runtime detection is not
 * promised; the native `gn_destroy_checked_v1` has the same contract for its
 * `gn_instance **`). The tag rejects the common in-contract mistake
 * deterministically once a candidate pointer is read. The alignment guard runs
 * on that candidate value, not on the slot, so it only rejects a slot aimed at
 * a field whose stored value happens to be misaligned; it is not a general
 * interior-pointer detector. */
#define GN_LF_RECORD_TAG UINT64_C(0x4c465245434f5244)

/* Private pre-archive rejection reasons reported through
 * gn_lf_error_detail.reason for the two-span load. */
enum {
    GN_LF_DETAIL_REASON_ARGUMENT = 1,
    GN_LF_DETAIL_REASON_SPAN_SET = 2
};

/* The fixed video geometry. Bytes per pixel and the minimum stride depend on
 * the resolved configuration and live in the table above. */
#define GN_LF_VIDEO_WIDTH UINT32_C(320)
#define GN_LF_VIDEO_HEIGHT UINT32_C(224)

/* The stock callback signatures take an allocator context that libc's
 * malloc/free do not, so the fallback path needs thin adapters. */
static void *gn_lf_default_allocate(void *context, size_t bytes) {
    (void)context;
    return malloc(bytes);
}

static void gn_lf_default_deallocate(void *context, void *allocation) {
    (void)context;
    free(allocation);
}

/* The profile and configuration selectors are optional on queries: NULL means
 * "no preference" and the exact frozen value is the only accepted string. */
static int gn_lf_selector_valid(const char *value, const char *expected) {
    return value == NULL || strcmp(value, expected) == 0;
}

/* The single configuration resolver. NULL selects the profile default; every
 * other string must be one of the two frozen public identifiers. */
static int gn_lf_resolve_configuration(const char *configuration_id,
                                       uint32_t *out_kind) {
    const char *const selected = configuration_id == NULL
                                     ? GN_LF_CONFIGURATION_ID
                                     : configuration_id;
    for (size_t index = 0u;
         index < sizeof(gn_lf_configurations) / sizeof(gn_lf_configurations[0]);
         ++index) {
        if (strcmp(selected, gn_lf_configurations[index].id) == 0) {
            if (out_kind != NULL) *out_kind = gn_lf_configurations[index].kind;
            return 1;
        }
    }
    return 0;
}

static const gn_lf_configuration_entry *gn_lf_configuration_for_kind(
    uint32_t kind) {
    for (size_t index = 0u;
         index < sizeof(gn_lf_configurations) / sizeof(gn_lf_configurations[0]);
         ++index) {
        if (gn_lf_configurations[index].kind == kind)
            return &gn_lf_configurations[index];
    }
    return NULL;
}

/* Overflow-safe overlap test over two caller-supplied byte spans. A range that
 * cannot be represented in uintptr_t is treated as overlapping so the caller
 * is rejected rather than trusted. */
static int gn_lf_range_overlaps(const void *first, size_t first_size,
                                const void *second, size_t second_size) {
    if (first == NULL || second == NULL || first_size == 0u ||
        second_size == 0u)
        return 0;
    const uintptr_t first_begin = (uintptr_t)first;
    const uintptr_t second_begin = (uintptr_t)second;
    if (first_size > UINTPTR_MAX - first_begin ||
        second_size > UINTPTR_MAX - second_begin)
        return 1;
    const uintptr_t first_end = first_begin + first_size;
    const uintptr_t second_end = second_begin + second_size;
    return first_begin < second_end && second_begin < first_end;
}

/* Provider-owned storage that a caller pointer must never alias: the opaque
 * instance record, the per-instance RGB24 staging span and the per-instance
 * media mirror. The native codec separately rejects its own owned ranges; these
 * are provider-owned and invisible to it. */
static int gn_lf_overlaps_provider(const lf_instance *instance,
                                   const void *range, size_t range_bytes) {
    if (instance == NULL || range == NULL || range_bytes == 0u) return 0;
    if (gn_lf_range_overlaps(range, range_bytes, (const void *)instance,
                             sizeof(struct lf_instance)))
        return 1;
    if (gn_lf_range_overlaps(range, range_bytes,
                             (const void *)instance->rgb24_staging,
                             instance->rgb24_staging_bytes))
        return 1;
    return gn_lf_range_overlaps(range, range_bytes,
                                (const void *)instance->media_mirror,
                                instance->media_mirror_bytes);
}

/* Forward declarations: the save-topology helpers below map native failures
 * through the shared tables defined later in this file. */
static void gn_lf_set_detail(lf_instance *instance, uint32_t operation,
                             lf_status status, uint32_t reason, uint32_t field,
                             uint32_t offset);
static lf_status gn_lf_map_native_status(gn_status status);
static inline lf_status gn_lf_map_save_reason(gn_mvs_save_reason reason,
                                              uint32_t caller_capacity);

/* One FNV-1a byte step. The prime and basis are the published 64-bit FNV
 * constants; the tag, address and epoch are hashed as explicit byte sequences
 * so the result is independent of host byte order. */
static uint64_t gn_lf_scope_hash_byte(uint64_t hash, uint8_t byte) {
    hash ^= (uint64_t)byte;
    hash *= GN_LF_SCOPE_FNV_PRIME;
    return hash;
}

/* Hash a 64-bit value least-significant byte first, matching the explicit byte
 * order the scope uses. */
static uint64_t gn_lf_scope_hash_u64(uint64_t hash, uint64_t value) {
    for (uint32_t index = 0u; index < 8u; ++index) {
        hash = gn_lf_scope_hash_byte(hash, (uint8_t)(value & UINT64_C(0xff)));
        value >>= 8;
    }
    return hash;
}

/* Derive the sixteen scope bytes from the provider record address, the load
 * epoch and a fixed tag. The address and epoch bytes are written explicitly
 * least-significant first, so the derivation is deterministic on every host.
 * An all-zero result (practically impossible) is corrected to a nonzero scope
 * because the native contract rejects an all-zero scope. */
static void gn_lf_derive_scope(const lf_instance *instance,
                               uint8_t scope[GN_LF_SCOPE_BYTES]) {
    const char *const tag = GN_LF_SCOPE_TAG;
    const size_t tag_bytes = sizeof(GN_LF_SCOPE_TAG) - 1u;
    uint64_t first = GN_LF_SCOPE_FNV_BASIS;
    for (size_t index = 0u; index < tag_bytes; ++index)
        first = gn_lf_scope_hash_byte(first, (uint8_t)tag[index]);
    first = gn_lf_scope_hash_u64(first, (uint64_t)(uintptr_t)instance);
    first = gn_lf_scope_hash_u64(first, instance->load_epoch);

    uint64_t second = GN_LF_SCOPE_FNV_BASIS_REVERSED;
    for (size_t index = tag_bytes; index > 0u; --index)
        second = gn_lf_scope_hash_byte(second, (uint8_t)tag[index - 1u]);
    second = gn_lf_scope_hash_u64(second, (uint64_t)(uintptr_t)instance);
    second = gn_lf_scope_hash_u64(second, instance->load_epoch);

    for (uint32_t index = 0u; index < 8u; ++index) {
        scope[index] = (uint8_t)(first & UINT64_C(0xff));
        first >>= 8;
        scope[8u + index] = (uint8_t)(second & UINT64_C(0xff));
        second >>= 8;
    }
    uint8_t combined = 0u;
    for (size_t index = 0u; index < GN_LF_SCOPE_BYTES; ++index)
        combined |= scope[index];
    if (combined == 0u) scope[GN_LF_SCOPE_BYTES - 1u] = 1u;
}

/* Bind the derived scope through the native scope-renew call. The native
 * requires a bound nonzero scope before any export or import. `save_scope_valid`
 * flips only after the native call succeeds. */
static lf_status gn_lf_ensure_save_scope(lf_instance *instance) {
    if (instance->save_scope_valid != 0u) return LF_OK;
    gn_mvs_save_scope_v1 scope;
    memset(&scope, 0, sizeof(scope));
    scope.size = (uint32_t)sizeof(scope);
    gn_lf_derive_scope(instance, scope.scope);
    gn_mvs_save_detail_v1 native_detail;
    memset(&native_detail, 0, sizeof(native_detail));
    const gn_status status = gn_mvs_save_scope_renew_v1(
        instance->native, &scope, sizeof(scope), &native_detail,
        sizeof(native_detail));
    if (status != GN_STATUS_OK) {
        return native_detail.reason == GN_MVS_SAVE_REASON_NONE
                   ? gn_lf_map_native_status(status)
                   : gn_lf_map_save_reason(native_detail.reason, 0u);
    }
    instance->save_scope_valid = 1u;
    return LF_OK;
}

/* Allocate the per-instance media mirror on first use. The allocation is
 * independent of the native instance; a failure changes no image, scope or
 * generation state and the caller reports LF_RESOURCE_EXHAUSTED. */
static lf_status gn_lf_ensure_media_mirror(lf_instance *instance) {
    if (instance->media_mirror != NULL) return LF_OK;
    void *mirror =
        instance->allocate(instance->allocator_context, GN_LF_MEDIA_MIRROR_BYTES);
    if (mirror == NULL) return LF_RESOURCE_EXHAUSTED;
    if ((uintptr_t)mirror % (uintptr_t)_Alignof(uint64_t) != 0u) {
        instance->deallocate(instance->allocator_context, mirror);
        return LF_INVALID_ARGUMENT;
    }
    instance->media_mirror = (uint8_t *)mirror;
    instance->media_mirror_bytes = GN_LF_MEDIA_MIRROR_BYTES;
    instance->media_mirror_valid = 0u;
    return LF_OK;
}

/* Bind the scope and then the mirror. The first failure is reported and no
 * later step runs. */
static lf_status gn_lf_ensure_save_topology(lf_instance *instance) {
    const lf_status scope_status = gn_lf_ensure_save_scope(instance);
    if (scope_status != LF_OK) return scope_status;
    return gn_lf_ensure_media_mirror(instance);
}

/* Observe the exported or imported 65,536-byte SRAM payload. The first
 * observation establishes the mirror without changing the generation; every
 * later difference increments the generation by exactly one (saturating at
 * UINT64_MAX) and identical bytes leave it unchanged. */
static void gn_lf_observe_media_payload(lf_instance *instance,
                                        const uint8_t *payload) {
    if (instance->media_mirror == NULL || payload == NULL) return;
    if (instance->media_mirror_valid == 0u) {
        memcpy(instance->media_mirror, payload, GN_LF_MEDIA_MIRROR_BYTES);
        instance->media_mirror_valid = 1u;
        return;
    }
    if (memcmp(instance->media_mirror, payload, GN_LF_MEDIA_MIRROR_BYTES) ==
        0)
        return;
    if (instance->guest_generation != UINT64_MAX) ++instance->guest_generation;
    memcpy(instance->media_mirror, payload, GN_LF_MEDIA_MIRROR_BYTES);
}

/* Write the provider-private detail and, when supplied, the caller detail in
 * one place. The provider record always carries the exact numeric reason; the
 * caller record is optional and must have been preflighted. */
static void gn_lf_set_save_detail(lf_instance *instance, uint32_t operation,
                                  gn_lf_error_detail *detail, lf_status status,
                                  uint32_t reason, uint32_t field,
                                  uint32_t offset) {
    gn_lf_set_detail(instance, operation, status, reason, field, offset);
    if (detail == NULL) return;
    detail->struct_size = (uint32_t)sizeof(gn_lf_error_detail);
    detail->operation = operation;
    detail->status = status;
    detail->reason = reason;
    detail->field = field;
    detail->offset = offset;
}

static void gn_lf_set_detail(lf_instance *instance, uint32_t operation,
                             lf_status status, uint32_t reason,
                             uint32_t field, uint32_t offset) {
    if (instance == NULL) return;
    instance->last_detail.struct_size = (uint32_t)sizeof(gn_lf_error_detail);
    instance->last_detail.operation = operation;
    instance->last_detail.status = status;
    instance->last_detail.reason = reason;
    instance->last_detail.field = field;
    instance->last_detail.offset = offset;
}

/* The pin's deterministic rejected record: well-formed metadata, zero actual
 * work, unchanged cumulative state and no caller buffer writes. */
static void gn_lf_init_rejected_result(lf_run_result *out) {
    memset(out, 0, sizeof(*out));
    out->struct_size = sizeof(*out);
    out->stop_reason = LF_STOP_REJECTED;
    out->time_unit = LF_TIME_FRAME;
    out->core_tick_time_unit = (lf_time_unit)GN_LF_TIME_MVS_MASTER_TICK;
    out->video_width = GN_LF_VIDEO_WIDTH;
    out->video_height = GN_LF_VIDEO_HEIGHT;
    out->audio_encoding = LF_AUDIO_S16_NATIVE;
    out->audio_layout = LF_AUDIO_INTERLEAVED;
    out->audio_rate_numerator = UINT32_C(48000);
    out->audio_rate_denominator = 1u;
    out->audio_channels = 2u;
}

/* A successful load starts a fresh provider progress record. The held input
 * mask clears with the native mask, and the audio capacity is re-queried so a
 * later advance preflights the native value rather than a stale constant. */
static void gn_lf_reset_loaded_state(lf_instance *instance) {
    instance->loaded = 1u;
    instance->held_input_mask = 0u;
    instance->cumulative_units = 0u;
    instance->cumulative_core_ticks = 0u;
    instance->core_ticks_valid = 0u;
    memset(&instance->last_detail, 0, sizeof(instance->last_detail));
    /* A successful load starts a new save-topology epoch. The derived scope
     * changes with the epoch, so a pre-reload receipt cannot match; the media
     * generation restarts at 1 and the retained mirror is marked stale so the
     * next observation re-establishes it without an increment. The mirror
     * allocation itself stays for the instance lifetime. */
    if (instance->load_epoch != UINT64_MAX) ++instance->load_epoch;
    instance->save_scope_valid = 0u;
    instance->guest_generation = 1u;
    instance->media_mirror_valid = 0u;
    size_t capacity = GN_MVS_AUDIO_CAPACITY_FRAMES_V1;
    if (gn_mvs_audio_capacity_v1(instance->native, &capacity) != GN_STATUS_OK)
        capacity = GN_MVS_AUDIO_CAPACITY_FRAMES_V1;
    instance->audio_capacity_frames = capacity;
}

/* The one guest-time accumulator. Every populated native result contributes
 * its actual elapsed cycles, including a partial fault or error frame; the sum
 * is never derived from a frame count. Saturation clears the validity claim
 * because a saturated sum is no longer an exact measurement. */
static void gn_lf_accumulate_elapsed(lf_instance *instance,
                                     const gn_mvs_frame_result_v1 *native) {
    if (native->version != GN_MVS_FRAME_RESULT_V1_VERSION) return;
    const uint64_t elapsed = native->elapsed_cycles;
    if (UINT64_MAX - instance->cumulative_core_ticks < elapsed) {
        instance->cumulative_core_ticks = UINT64_MAX;
        instance->core_ticks_valid = 0u;
        return;
    }
    instance->cumulative_core_ticks += elapsed;
    if (elapsed != 0u) instance->core_ticks_valid = 1u;
}

/* A failed frame may already have delivered an audio prefix. The caller
 * capacity is expressed in scalar int16_t channel values, so the count is
 * delivered native frames times two. */
static void gn_lf_report_partial_audio(const lf_run_request *request,
                                       const gn_mvs_frame_result_v1 *native,
                                       lf_run_result *out) {
    const size_t produced_samples = native->audio_frames_delivered * 2u;
    const int produced =
        request->audio_data != NULL && native->audio_frames_delivered > 0u;
    out->audio_valid = produced ? 1u : 0u;
    out->audio_produced_samples = produced ? produced_samples : 0u;
}

/* The RGB24 configuration needs one XRGB8888 scratch buffer per instance.
 * Allocate it through the host allocator on the first RGB24 load, keep it for
 * the instance lifetime, and free it in gn_lf_destroy. A failed allocation
 * changes no image or configuration state. */
static lf_status gn_lf_ensure_rgb24_staging(lf_instance *instance,
                                            uint32_t configuration) {
    if (configuration != GN_LF_CONFIGURATION_RGB24) return LF_OK;
    if (instance->rgb24_staging != NULL) return LF_OK;
    const size_t bytes = (size_t)GN_LF_VIDEO_WIDTH *
                         (size_t)GN_LF_VIDEO_HEIGHT * sizeof(uint32_t);
    void *staging = instance->allocate(instance->allocator_context, bytes);
    if (staging == NULL) return LF_RESOURCE_EXHAUSTED;
    if ((uintptr_t)staging % (uintptr_t)_Alignof(uint32_t) != 0u) {
        instance->deallocate(instance->allocator_context, staging);
        return LF_INVALID_ARGUMENT;
    }
    instance->rgb24_staging = (uint8_t *)staging;
    instance->rgb24_staging_bytes = bytes;
    return LF_OK;
}

/* Convert native XRGB8888 words to R,G,B bytes. The channel values come from
 * the uint32_t value, never from a byte copy, so the result is independent of
 * host endianness. The caller's stride is honored exactly. */
static void gn_lf_convert_xrgb_to_rgb24(const uint8_t *source,
                                        size_t source_stride,
                                        uint8_t *destination,
                                        size_t destination_stride) {
    for (uint32_t y = 0u; y < GN_LF_VIDEO_HEIGHT; ++y) {
        const uint8_t *source_row = source + (size_t)y * source_stride;
        uint8_t *destination_row = destination + (size_t)y * destination_stride;
#if defined(GN_LF_MUTANT_IGNORED_STRIDE)
        /* Test-only mutation: ignore the caller's destination stride and use
         * the visible row byte count. The installed provider never defines
         * this macro. */
        destination_row = destination +
            (size_t)y * ((size_t)GN_LF_VIDEO_WIDTH * 3u);
#endif
        for (uint32_t x = 0u; x < GN_LF_VIDEO_WIDTH; ++x) {
            uint32_t pixel = 0u;
            memcpy(&pixel, source_row + (size_t)x * sizeof(pixel),
                   sizeof(pixel));
            uint8_t red = (uint8_t)((pixel >> 16) & UINT32_C(0xff));
            uint8_t green = (uint8_t)((pixel >> 8) & UINT32_C(0xff));
            uint8_t blue = (uint8_t)(pixel & UINT32_C(0xff));
#if defined(GN_LF_MUTANT_SWAP_RB)
            /* Test-only mutation: swap the computed red and blue channels.
             * The installed provider never defines this macro. */
            {
                uint8_t swap = red;
                red = blue;
                blue = swap;
            }
#endif
            destination_row[(size_t)x * 3u] = red;
            destination_row[(size_t)x * 3u + 1u] = green;
            destination_row[(size_t)x * 3u + 2u] = blue;
        }
    }
}

GN_LF_API lf_status gn_lf_create(const char *profile_id,
                                 const lf_create_options *options,
                                 lf_instance **out) {
    if (out == NULL) return LF_INVALID_ARGUMENT;
    *out = NULL;
    if (profile_id == NULL || strcmp(profile_id, GN_LF_PROFILE_ID) != 0) {
        return LF_INVALID_ARGUMENT;
    }
    lf_allocate_fn allocate = gn_lf_default_allocate;
    lf_deallocate_fn deallocate = gn_lf_default_deallocate;
    void *allocator_context = NULL;
    if (options != NULL) {
        if (options->struct_size != sizeof(lf_create_options)) {
            return LF_INVALID_ARGUMENT;
        }
        if ((options->allocate == NULL) != (options->deallocate == NULL)) {
            return LF_INVALID_ARGUMENT;
        }
        if (options->allocate != NULL) {
            allocate = options->allocate;
            deallocate = options->deallocate;
            allocator_context = options->allocator_context;
        }
    }
    void *record = allocate(allocator_context, sizeof(struct lf_instance));
    if (record == NULL) return LF_RESOURCE_EXHAUSTED;
    if ((uintptr_t)record % _Alignof(struct lf_instance) != 0u) {
        deallocate(allocator_context, record);
        return LF_INVALID_ARGUMENT;
    }
    memset(record, 0, sizeof(struct lf_instance));
    lf_instance *instance = (lf_instance *)record;
    /* The host allocator covers only the provider record. The native core has
     * no public allocator-injection entry point and keeps its own allocator. */
    gn_instance *native = NULL;
    const gn_status created = gn_create(&native);
    if (created != GN_STATUS_OK || native == NULL) {
        deallocate(allocator_context, record);
        return LF_RESOURCE_EXHAUSTED;
    }
    instance->native = native;
    instance->record_tag = GN_LF_RECORD_TAG;
    instance->allocate = allocate;
    instance->deallocate = deallocate;
    instance->allocator_context = allocator_context;
    *out = instance;
    return LF_OK;
}

/* Release the provider record and its per-instance allocations. Only called
 * after a native checked transition succeeded: on a refusal the native handle,
 * the record, the RGB24 staging span and the media mirror all stay intact. */
static void gn_lf_release_instance(lf_instance *instance) {
    lf_deallocate_fn deallocate = instance->deallocate;
    void *allocator_context = instance->allocator_context;
    if (instance->rgb24_staging != NULL) {
        deallocate(allocator_context, instance->rgb24_staging);
        instance->rgb24_staging = NULL;
        instance->rgb24_staging_bytes = 0u;
    }
    if (instance->media_mirror != NULL) {
        deallocate(allocator_context, instance->media_mirror);
        instance->media_mirror = NULL;
        instance->media_mirror_bytes = 0u;
        instance->media_mirror_valid = 0u;
    }
    deallocate(allocator_context, instance);
}

GN_LF_API lf_status gn_lf_destroy(lf_instance **owned) {
    /* `owned` must be the host's own handle slot (see the record-tag note
     * above). Validate the candidate pointer read from it and confirm it is a
     * live record before trusting any field. A refusal changes no provider byte
     * and frees nothing. */
    if (owned == NULL ||
        (uintptr_t)owned % (uintptr_t)_Alignof(lf_instance *) != 0u)
        return LF_INVALID_ARGUMENT;
    lf_instance *instance = *owned;
    if (instance == NULL ||
        (uintptr_t)instance % (uintptr_t)_Alignof(struct lf_instance) != 0u ||
        instance->record_tag != GN_LF_RECORD_TAG)
        return LF_INVALID_ARGUMENT;
    /* The stock destroy carries the frozen profile's implicit
     * host-work-resolved attestation. Pending core SRAM is refused, never
     * silently discarded; ALLOW_DISCARD is reachable only through the checked
     * extension calls. A refusal frees nothing and leaves *owned set. */
    gn_instance *native = instance->native;
    gn_mvs_save_lifecycle_result_v1 native_result;
    gn_mvs_save_detail_v1 native_detail;
    memset(&native_result, 0, sizeof(native_result));
    memset(&native_detail, 0, sizeof(native_detail));
    const gn_status status = gn_destroy_checked_v1(
        &native, GN_MVS_SAVE_LIFECYCLE_REQUIRE_RESOLVED, 1u, &native_result,
        sizeof(native_result), &native_detail, sizeof(native_detail));
    if (status != GN_STATUS_OK) {
        const lf_status mapped =
            native_detail.reason == GN_MVS_SAVE_REASON_NONE
                ? gn_lf_map_native_status(status)
                : gn_lf_map_save_reason(native_detail.reason, 0u);
        /* The record is still live on a refusal, so the provider detail is
         * safe to write. The released record is never touched after the
         * successful release below. */
        gn_lf_set_detail(instance, GN_LF_OPERATION_LIFECYCLE, mapped,
                         (uint32_t)native_detail.reason, 0u, 0u);
        return mapped;
    }
    gn_lf_release_instance(instance);
    *owned = NULL;
    return LF_OK;
}

GN_LF_API lf_status gn_lf_get_profile(const char *profile_id,
                                      const char *configuration_id,
                                      lf_profile *out) {
    if (out == NULL || out->struct_size != sizeof(lf_profile)) {
        return LF_INVALID_ARGUMENT;
    }
    uint32_t configuration = 0u;
    if (!gn_lf_selector_valid(profile_id, GN_LF_PROFILE_ID) ||
        !gn_lf_resolve_configuration(configuration_id, &configuration)) {
        return LF_INVALID_ARGUMENT;
    }
    const gn_lf_configuration_entry *config =
        gn_lf_configuration_for_kind(configuration);
    if (config == NULL) return LF_INVALID_ARGUMENT;
    out->struct_size = sizeof(lf_profile);
    out->profile_id = GN_LF_PROFILE_ID;
    out->core_id = "glueyneo";
    out->build_id = GLUEYNEO_SOURCE_REVISION;
    out->api_revision = 1u;
    out->behavior_revision = 1u;
    out->input_mask = UINT32_C(0x000FFFFF);
    out->max_work_units = 1u;
    out->max_guest_units = UINT32_MAX;
    out->atomic_quantum_units = 1u;
    out->max_overshoot_units = 0u;
    out->time_unit = LF_TIME_FRAME;
    out->input_sampling = LF_INPUT_AT_ADVANCE_START;
    out->video_format = (lf_video_format)config->video_format;
    out->audio_encoding = LF_AUDIO_S16_NATIVE;
    out->audio_layout = LF_AUDIO_INTERLEAVED;
    out->video_width = 320u;
    out->video_height = 224u;
    out->video_bytes_per_pixel = config->bytes_per_pixel;
    out->audio_rate_numerator = 48000u;
    out->audio_rate_denominator = 1u;
    out->audio_channels = 2u;
    out->min_video_stride_bytes = config->min_stride_bytes;
    out->max_audio_samples_per_call = (size_t)1624u;
    out->media_extent_bytes = (size_t)65632u;
    out->max_content_bytes = (size_t)73400320u;
    out->effective_configuration_id = config->id;
    out->frame_rate_numerator = 15625u;
    out->frame_rate_denominator = 264u;
    return LF_OK;
}

GN_LF_API lf_status gn_lf_get_capability(const char *profile_id,
                                         const char *configuration_id,
                                         lf_capability capability,
                                         uint32_t *supported) {
    if (!gn_lf_selector_valid(profile_id, GN_LF_PROFILE_ID) ||
        !gn_lf_resolve_configuration(configuration_id, NULL) ||
        supported == NULL) {
        return LF_INVALID_ARGUMENT;
    }
    if (capability < LF_CAP_LOGICAL_INPUT ||
        capability > LF_CAP_CONCURRENT_USE) {
        return LF_INVALID_ARGUMENT;
    }
    /* Phase 19 implements the play path plus snapshots and in-memory media
     * copy: logical input, bounded frame execution, software video, audio, the
     * stock snapshot size/capture/restore mappings and the stock media
     * copy/import mappings. Hardware video and concurrent use remain
     * unsupported. Both configurations report the same answers. */
    switch (capability) {
        case LF_CAP_LOGICAL_INPUT:
        case LF_CAP_BOUNDED_EXECUTION:
        case LF_CAP_SOFTWARE_VIDEO:
        case LF_CAP_AUDIO:
        case LF_CAP_IN_MEMORY_MEDIA_COPY:
        case LF_CAP_SNAPSHOT:
            *supported = 1u;
            break;
        case LF_CAP_HARDWARE_VIDEO:
        case LF_CAP_CONCURRENT_USE:
        default:
            *supported = 0u;
            break;
    }
    return LF_OK;
}

/* The three stock snapshot mappings forward the native GNST bytes unchanged.
 * The adapter never parses or patches the envelope: the native codec owns
 * capacity, identity validation and atomic staging. The provider adds only
 * pointer/alias preflight, reason-first status mapping and the restore-time
 * reset of provider-only progress state. The two pure mapping tables are
 * defined below; their forward declarations keep the status derivation local
 * to the snapshot calls. */
static lf_status gn_lf_map_native_status(gn_status status);
static inline lf_status gn_lf_map_state_reason(gn_state_reason reason);

GN_LF_API lf_status gn_lf_get_snapshot_size(lf_instance *instance,
                                            size_t *required_bytes) {
    if (instance == NULL || required_bytes == NULL ||
        (uintptr_t)required_bytes % (uintptr_t)_Alignof(size_t) != 0u ||
        gn_lf_overlaps_provider(instance, required_bytes,
                                sizeof(*required_bytes))) {
        gn_lf_set_detail(instance, GN_LF_OPERATION_SNAPSHOT_SIZE,
                         LF_INVALID_ARGUMENT,
                         GN_STATE_REASON_INVALID_ARGUMENT, 0u, 0u);
        return LF_INVALID_ARGUMENT;
    }
    size_t capacity = 0u;
    const gn_status status = gn_state_capacity_v1(instance->native, &capacity);
    if (status != GN_STATUS_OK) {
        const lf_status mapped = gn_lf_map_native_status(status);
        gn_lf_set_detail(
            instance, GN_LF_OPERATION_SNAPSHOT_SIZE, mapped,
            status == GN_STATUS_UNSUPPORTED_PROFILE
                ? GN_STATE_REASON_UNSUPPORTED_PROFILE
                : GN_STATE_REASON_INVALID_STATE,
            0u, 0u);
        return mapped;
    }
    *required_bytes = capacity;
    gn_lf_set_detail(instance, GN_LF_OPERATION_SNAPSHOT_SIZE, LF_OK,
                     GN_STATE_REASON_NONE, 0u, 0u);
    return LF_OK;
}

GN_LF_API lf_status gn_lf_capture_snapshot(lf_instance *instance,
                                           uint8_t *destination,
                                           size_t capacity_bytes) {
    if (instance == NULL || destination == NULL) {
        gn_lf_set_detail(instance, GN_LF_OPERATION_SNAPSHOT_CAPTURE,
                         LF_INVALID_ARGUMENT,
                         GN_STATE_REASON_INVALID_ARGUMENT, 0u, 0u);
        return LF_INVALID_ARGUMENT;
    }
    if (gn_lf_overlaps_provider(instance, destination, capacity_bytes)) {
        gn_lf_set_detail(instance, GN_LF_OPERATION_SNAPSHOT_CAPTURE,
                         LF_INVALID_ARGUMENT, GN_STATE_REASON_ALIAS, 0u, 0u);
        return LF_INVALID_ARGUMENT;
    }
    /* The capacity query is side-effect free and also rejects an unloaded or
     * unsupported instance before the native capture runs. */
    size_t expected = 0u;
    const gn_status capacity_status =
        gn_state_capacity_v1(instance->native, &expected);
    if (capacity_status != GN_STATUS_OK) {
        const lf_status mapped = gn_lf_map_native_status(capacity_status);
        gn_lf_set_detail(
            instance, GN_LF_OPERATION_SNAPSHOT_CAPTURE, mapped,
            capacity_status == GN_STATUS_UNSUPPORTED_PROFILE
                ? GN_STATE_REASON_UNSUPPORTED_PROFILE
                : GN_STATE_REASON_INVALID_STATE,
            0u, 0u);
        return mapped;
    }

    size_t written = 0u;
    gn_state_detail_v1 native_detail;
    memset(&native_detail, 0, sizeof(native_detail));
    const gn_status native_status = gn_state_capture_v1(
        instance->native, destination, capacity_bytes, &written,
        &native_detail, sizeof(native_detail));
    if (native_status != GN_STATUS_OK) {
        /* The native distinguishes a short caller buffer only by the CAPACITY
         * reason; every other failure maps from the native status, and a
         * failed capture is never allowed to report LF_OK. */
        lf_status status =
            native_detail.reason == GN_STATE_REASON_CAPACITY
                ? LF_BUFFER_TOO_SMALL
                : gn_lf_map_native_status(native_status);
        if (status == LF_OK) status = LF_INVALID_ARGUMENT;
        gn_lf_set_detail(instance, GN_LF_OPERATION_SNAPSHOT_CAPTURE, status,
                         (uint32_t)native_detail.reason, native_detail.field,
                         native_detail.offset);
        return status;
    }
    if (written != expected) {
        gn_lf_set_detail(instance, GN_LF_OPERATION_SNAPSHOT_CAPTURE,
                         LF_INVALID_ARGUMENT, GN_STATE_REASON_INVALID_STATE,
                         0u, 0u);
        return LF_INVALID_ARGUMENT;
    }
    gn_lf_set_detail(instance, GN_LF_OPERATION_SNAPSHOT_CAPTURE, LF_OK,
                     GN_STATE_REASON_NONE, 0u, 0u);
    return LF_OK;
}

GN_LF_API lf_status gn_lf_restore_snapshot(lf_instance *instance,
                                           const uint8_t *source,
                                           size_t extent_bytes) {
    if (instance == NULL || source == NULL) {
        gn_lf_set_detail(instance, GN_LF_OPERATION_SNAPSHOT_RESTORE,
                         LF_INVALID_ARGUMENT,
                         GN_STATE_REASON_INVALID_ARGUMENT, 0u, 0u);
        return LF_INVALID_ARGUMENT;
    }
    if (gn_lf_overlaps_provider(instance, source, extent_bytes)) {
        gn_lf_set_detail(instance, GN_LF_OPERATION_SNAPSHOT_RESTORE,
                         LF_INVALID_ARGUMENT, GN_STATE_REASON_ALIAS, 0u, 0u);
        return LF_INVALID_ARGUMENT;
    }
    gn_state_detail_v1 native_detail;
    memset(&native_detail, 0, sizeof(native_detail));
    const gn_status native_status = gn_state_restore_v1(
        instance->native, source, extent_bytes, &native_detail,
        sizeof(native_detail));
    if (native_status != GN_STATUS_OK) {
        /* Allocation failure is the one status that is not a caller error;
         * every other rejection keeps the native reason for the detail. A
         * failed restore never reports LF_OK and changes no provider state. */
        lf_status status =
            native_status == GN_STATUS_OUT_OF_MEMORY
                ? LF_RESOURCE_EXHAUSTED
                : gn_lf_map_state_reason(native_detail.reason);
        if (status == LF_OK) status = LF_INVALID_ARGUMENT;
        gn_lf_set_detail(instance, GN_LF_OPERATION_SNAPSHOT_RESTORE, status,
                         (uint32_t)native_detail.reason, native_detail.field,
                         native_detail.offset);
        return status;
    }
    /* The snapshot carries guest state only. A successful restore starts a new
     * provider progress baseline: the cumulative counters, the tick claim and
     * the held input mask are provider-owned and do not round-trip. */
    instance->cumulative_units = 0u;
    instance->cumulative_core_ticks = 0u;
    instance->core_ticks_valid = 0u;
    instance->held_input_mask = 0u;
    gn_lf_set_detail(instance, GN_LF_OPERATION_SNAPSHOT_RESTORE, LF_OK,
                     GN_STATE_REASON_NONE, 0u, 0u);
    return LF_OK;
}

GN_LF_API lf_status gn_lf_set_input(lf_instance *instance,
                                    const lf_input *input) {
    if (instance == NULL || input == NULL) return LF_INVALID_ARGUMENT;
    if (input->struct_size != sizeof(lf_input)) {
        gn_lf_set_detail(instance, GN_LF_OPERATION_INPUT,
                         LF_INVALID_ARGUMENT,
                         GN_STATE_REASON_INVALID_ARGUMENT, 0u,
                         (uint32_t)offsetof(lf_input, struct_size));
        return LF_INVALID_ARGUMENT;
    }
    if ((input->buttons & ~GN_MVS_INPUT_SUPPORTED_MASK) != 0u) {
        gn_lf_set_detail(instance, GN_LF_OPERATION_INPUT,
                         LF_INVALID_ARGUMENT,
                         GN_STATE_REASON_INVALID_ARGUMENT, 0u,
                         (uint32_t)offsetof(lf_input, buttons));
        return LF_INVALID_ARGUMENT;
    }
    if (instance->loaded == 0u) {
        gn_lf_set_detail(instance, GN_LF_OPERATION_INPUT,
                         LF_INVALID_ARGUMENT, GN_STATE_REASON_INVALID_STATE,
                         0u, 0u);
        return LF_INVALID_ARGUMENT;
    }
    /* The mask is held and applied at advance entry, matching the frozen
     * LF_INPUT_AT_ADVANCE_START sampling contract. The native core is not
     * called here. */
    instance->held_input_mask = input->buttons;
    gn_lf_set_detail(instance, GN_LF_OPERATION_INPUT, LF_OK,
                     GN_STATE_REASON_NONE, 0u, 0u);
    return LF_OK;
}

/* Coarse provider status mapping for the shared parser, the buffer-only
 * archive normalizer and the native checked loader. The numeric detail record
 * keeps the exact private reason; this mapping stays deliberately coarse. */
static lf_status gn_lf_map_bundle_reason(gn_mvs_bundle_reason reason) {
    switch (reason) {
        case GN_MVS_BUNDLE_REASON_LIMIT:
            return LF_LIMIT_EXCEEDED;
        case GN_MVS_BUNDLE_REASON_UNSUPPORTED_PROFILE:
        case GN_MVS_BUNDLE_REASON_MISSING_AUDIO_BIOS:
            return LF_UNSUPPORTED;
        case GN_MVS_BUNDLE_REASON_MALFORMED:
        case GN_MVS_BUNDLE_REASON_NOT_BUNDLE:
        case GN_MVS_BUNDLE_REASON_INVALID_ARGUMENT:
        case GN_MVS_BUNDLE_REASON_NONE:
        default:
            return LF_INVALID_ARGUMENT;
    }
}

/* Every gn_status value has an explicit coarse row. A guest CPU fault is not
 * mapped here: the advance result mapper inspects GN_RUN_FAULT first and
 * reports an honest halt, so a non-fault CPU failure remains the only
 * GN_STATUS_CPU_FAILURE row and maps to the least-committal error. */
static lf_status gn_lf_map_native_status(gn_status status) {
    switch (status) {
        case GN_STATUS_OK:
            return LF_OK;
        case GN_STATUS_INVALID_ARGUMENT:
            return LF_INVALID_ARGUMENT;
        case GN_STATUS_INVALID_STATE:
            return LF_INVALID_ARGUMENT;
        case GN_STATUS_INVALID_MEDIA:
            return LF_LIMIT_EXCEEDED;
        case GN_STATUS_UNSUPPORTED_PROFILE:
            return LF_UNSUPPORTED;
        case GN_STATUS_OUT_OF_MEMORY:
            return LF_RESOURCE_EXHAUSTED;
        case GN_STATUS_CPU_FAILURE:
            return LF_INVALID_ARGUMENT;
        default:
            return LF_INVALID_ARGUMENT;
    }
}

/* The pure state-reason table. Every gn_state_reason value has an explicit
 * row; GN_STATE_REASON_GUEST_FAULT is the honest halt and maps to LF_OK, not
 * an error. `static inline` keeps the pure table available to the private
 * test hook without a release-build unused-function diagnostic. */
static inline lf_status gn_lf_map_state_reason(gn_state_reason reason) {
    switch (reason) {
        case GN_STATE_REASON_NONE:
            return LF_OK;
        case GN_STATE_REASON_UNSUPPORTED_PROFILE:
            return LF_UNSUPPORTED;
        case GN_STATE_REASON_CAPACITY:
            return LF_BUFFER_TOO_SMALL;
        case GN_STATE_REASON_GUEST_FAULT:
            return LF_OK;
        case GN_STATE_REASON_INVALID_ARGUMENT:
        case GN_STATE_REASON_INVALID_STATE:
        case GN_STATE_REASON_ACTIVE_CALL:
        case GN_STATE_REASON_CPU_STATE:
        case GN_STATE_REASON_TRUNCATED:
        case GN_STATE_REASON_TRAILING_BYTES:
        case GN_STATE_REASON_FORMAT:
        case GN_STATE_REASON_SECTION:
        case GN_STATE_REASON_RESERVED:
        case GN_STATE_REASON_REPLAY_IDENTITY:
        case GN_STATE_REASON_PROFILE_IDENTITY:
        case GN_STATE_REASON_CONFIGURATION_IDENTITY:
        case GN_STATE_REASON_MEDIA_IDENTITY:
        case GN_STATE_REASON_ALIAS:
        default:
            return LF_INVALID_ARGUMENT;
    }
}

/* The pure save-reason table. A CAPACITY reason is the one row that depends on
 * who supplied the bound: a non-zero caller capacity is a short caller buffer,
 * while zero means the profile bound was exceeded. Every other value has an
 * explicit row. Phase 19 consumes this table for the save calls. */
static inline lf_status gn_lf_map_save_reason(gn_mvs_save_reason reason,
                                              uint32_t caller_capacity) {
    switch (reason) {
        case GN_MVS_SAVE_REASON_NONE:
            return LF_OK;
        case GN_MVS_SAVE_REASON_UNSUPPORTED_PROFILE:
            return LF_UNSUPPORTED;
        case GN_MVS_SAVE_REASON_CAPACITY:
            return caller_capacity != 0u ? LF_BUFFER_TOO_SMALL
                                         : LF_LIMIT_EXCEEDED;
        case GN_MVS_SAVE_REASON_INVALID_ARGUMENT:
        case GN_MVS_SAVE_REASON_INVALID_STATE:
        case GN_MVS_SAVE_REASON_FORMAT:
        case GN_MVS_SAVE_REASON_VERSION:
        case GN_MVS_SAVE_REASON_RESERVED:
        case GN_MVS_SAVE_REASON_DURABLE_ID:
        case GN_MVS_SAVE_REASON_PROFILE:
        case GN_MVS_SAVE_REASON_MEDIA_IDENTITY:
        case GN_MVS_SAVE_REASON_INTEGRITY:
        case GN_MVS_SAVE_REASON_SCOPE:
        case GN_MVS_SAVE_REASON_STALE_RECEIPT:
        case GN_MVS_SAVE_REASON_RECEIPT_CONSUMED:
        case GN_MVS_SAVE_REASON_STARTUP_CLOSED:
        case GN_MVS_SAVE_REASON_HOST_WORK_PENDING:
        case GN_MVS_SAVE_REASON_COUNTER_EXHAUSTED:
        case GN_MVS_SAVE_REASON_SCOPE_REUSED:
        default:
            return LF_INVALID_ARGUMENT;
    }
}

/* A save failure carries its exact native reason in the detail record; only a
 * failure that populated no reason falls back to the coarse native status. */
static lf_status gn_lf_map_save_failure(
    gn_status status, const gn_mvs_save_detail_v1 *native_detail,
    uint32_t caller_capacity) {
    if (native_detail->reason != GN_MVS_SAVE_REASON_NONE)
        return gn_lf_map_save_reason(native_detail->reason, caller_capacity);
    return gn_lf_map_native_status(status);
}

static lf_status gn_lf_map_archive_status(gn_mvs_archive_status status) {
    switch (status) {
        case GN_MVS_ARCHIVE_OK:
            return LF_OK;
        case GN_MVS_ARCHIVE_LIMIT:
            return LF_LIMIT_EXCEEDED;
        case GN_MVS_ARCHIVE_MEMORY:
            return LF_RESOURCE_EXHAUSTED;
        case GN_MVS_ARCHIVE_UNSUPPORTED:
        case GN_MVS_ARCHIVE_UNSUPPORTED_SET:
        case GN_MVS_ARCHIVE_PROFILE:
        case GN_MVS_ARCHIVE_ZOOM_INCOMPATIBLE:
        case GN_MVS_ARCHIVE_BIOS_INCOMPATIBLE:
            return LF_UNSUPPORTED;
        case GN_MVS_ARCHIVE_MALFORMED:
        case GN_MVS_ARCHIVE_DECOMPRESS:
        case GN_MVS_ARCHIVE_AMBIGUOUS:
        case GN_MVS_ARCHIVE_MISSING_INPUT:
        case GN_MVS_ARCHIVE_BIOS_MISSING:
        case GN_MVS_ARCHIVE_OUTPUT:
        default:
            return LF_INVALID_ARGUMENT;
    }
}

GN_LF_API lf_status gn_lf_load(lf_instance *instance,
                               const lf_load_request *request,
                               lf_load_result *out) {
    if (instance == NULL || request == NULL || out == NULL) {
        gn_lf_set_detail(instance, GN_LF_OPERATION_LOAD,
                         LF_INVALID_ARGUMENT,
                         GN_STATE_REASON_INVALID_ARGUMENT, 0u, 0u);
        return LF_INVALID_ARGUMENT;
    }
    if (request->struct_size != sizeof(lf_load_request) ||
        out->struct_size != sizeof(lf_load_result)) {
        gn_lf_set_detail(instance, GN_LF_OPERATION_LOAD,
                         LF_INVALID_ARGUMENT,
                         GN_STATE_REASON_INVALID_ARGUMENT, 0u,
                         (uint32_t)offsetof(lf_load_request, struct_size));
        return LF_INVALID_ARGUMENT;
    }
    if (request->content_data == NULL || request->content_size_bytes == 0u) {
        gn_lf_set_detail(instance, GN_LF_OPERATION_LOAD,
                         LF_INVALID_ARGUMENT,
                         GN_STATE_REASON_INVALID_ARGUMENT, 0u,
                         (uint32_t)offsetof(lf_load_request, content_data));
        return LF_INVALID_ARGUMENT;
    }
    uint32_t configuration = 0u;
    if (!gn_lf_resolve_configuration(request->configuration_id,
                                     &configuration)) {
        gn_lf_set_detail(instance, GN_LF_OPERATION_LOAD,
                         LF_INVALID_ARGUMENT,
                         GN_STATE_REASON_CONFIGURATION_IDENTITY, 0u, 0u);
        return LF_INVALID_ARGUMENT;
    }
    const gn_lf_configuration_entry *config =
        gn_lf_configuration_for_kind(configuration);
    if (config == NULL) {
        gn_lf_set_detail(instance, GN_LF_OPERATION_LOAD,
                         LF_INVALID_ARGUMENT,
                         GN_STATE_REASON_CONFIGURATION_IDENTITY, 0u, 0u);
        return LF_INVALID_ARGUMENT;
    }

    /* The shared parser owns every GNMV check, including the media limit plus
     * the fixed header/record overhead. The adapter adds no second size check. */
    gn_mvs_manifest_v3 manifest;
    gn_mvs_bundle_reason reason = GN_MVS_BUNDLE_REASON_NONE;
    const gn_status parsed = gn_mvs_bundle_parse(
        (const uint8_t *)request->content_data, request->content_size_bytes,
        &manifest, &reason);
    if (parsed != GN_STATUS_OK) {
        const lf_status status = gn_lf_map_bundle_reason(reason);
        gn_lf_set_detail(instance, GN_LF_OPERATION_LOAD, status,
                         status == LF_UNSUPPORTED
                             ? GN_STATE_REASON_UNSUPPORTED_PROFILE
                             : GN_STATE_REASON_INVALID_ARGUMENT,
                         0u, 0u);
        return status;
    }
    if (manifest.version != GN_MVS_MANIFEST_VERSION_ZOOM) {
        gn_lf_set_detail(instance, GN_LF_OPERATION_LOAD, LF_UNSUPPORTED,
                         GN_STATE_REASON_UNSUPPORTED_PROFILE, 0u, 0u);
        return LF_UNSUPPORTED;
    }

    /* Allocate the RGB24 staging buffer before the native load so an
     * allocation failure preserves the previous image and configuration. */
    const lf_status staging_status =
        gn_lf_ensure_rgb24_staging(instance, configuration);
    if (staging_status != LF_OK) {
        gn_lf_set_detail(instance, GN_LF_OPERATION_LOAD, staging_status,
                         GN_STATE_REASON_INVALID_STATE, 0u, 0u);
        return staging_status;
    }

    /* Local native records keep the caller's result untouched until the
     * checked loader has committed a fully validated candidate image. */
    gn_mvs_save_lifecycle_result_v1 lifecycle;
    gn_mvs_save_detail_v1 detail;
    memset(&lifecycle, 0, sizeof(lifecycle));
    memset(&detail, 0, sizeof(detail));
    const gn_status loaded = gn_load_mvs_v3_checked_v1(
        instance->native, &manifest, GN_MVS_SAVE_LIFECYCLE_REQUIRE_RESOLVED,
        1u, &lifecycle, sizeof(lifecycle), &detail, sizeof(detail));
    if (loaded != GN_STATUS_OK) {
        const lf_status native_mapped = gn_lf_map_native_status(loaded);
        const lf_status status =
            detail.reason == GN_MVS_SAVE_REASON_NONE
                ? native_mapped
                : gn_lf_map_save_reason(detail.reason, 0u);
        gn_lf_set_detail(instance, GN_LF_OPERATION_LOAD, status,
                         (uint32_t)detail.reason, 0u, 0u);
        return status;
    }

    instance->configuration = configuration;
    gn_lf_reset_loaded_state(instance);
    out->loaded = 1u;
    out->content_size_bytes = request->content_size_bytes;
    out->effective_configuration_id = config->id;
    return LF_OK;
}

GN_LF_API lf_status gn_lf_advance(lf_instance *instance,
                                  const lf_run_request *request,
                                  lf_run_result *out) {
    if (out == NULL || out->struct_size != sizeof(lf_run_result))
        return LF_INVALID_ARGUMENT;
    /* An out/request overlap is the one rejection that must leave the out
     * record untouched, so it is checked before the deterministic write. */
    if (request != NULL &&
        gn_lf_range_overlaps(out, sizeof(*out), request, sizeof(*request)))
        return LF_INVALID_ARGUMENT;

    /* Local native records are distinct storage. They are declared here so the
     * pre-write overlap pass can prove the caller's out record is disjoint from
     * them before the deterministic write. */
    gn_mvs_frame_request_v1 native_request;
    gn_mvs_frame_result_v1 native_result;
    memset(&native_request, 0, sizeof(native_request));
    memset(&native_result, 0, sizeof(native_result));

    const void *const instance_record = (const void *)instance;
    const size_t instance_bytes = sizeof(struct lf_instance);
    const void *const staging =
        instance == NULL ? NULL : (const void *)instance->rgb24_staging;
    const size_t staging_bytes =
        instance == NULL ? 0u : instance->rgb24_staging_bytes;

    /* Provider-owned storage is rejected before the deterministic write so an
     * out pointer into the instance, the staging buffer or a local native
     * record is never written, not even once. The out/request overlap above is
     * the same class of rejection and must also leave the out record untouched. */
    if (instance != NULL &&
        (gn_lf_range_overlaps(out, sizeof(*out), instance_record,
                              instance_bytes) ||
         gn_lf_range_overlaps(out, sizeof(*out), staging, staging_bytes) ||
         gn_lf_range_overlaps(out, sizeof(*out), &native_request,
                              sizeof(native_request)) ||
         gn_lf_range_overlaps(out, sizeof(*out), &native_result,
                              sizeof(native_result))))
        return LF_INVALID_ARGUMENT;

    gn_lf_init_rejected_result(out);

    if (instance == NULL || request == NULL ||
        request->struct_size != sizeof(lf_run_request)) {
        gn_lf_set_detail(instance, GN_LF_OPERATION_ADVANCE,
                         LF_INVALID_ARGUMENT,
                         GN_STATE_REASON_INVALID_ARGUMENT, 0u, 0u);
        return LF_INVALID_ARGUMENT;
    }

    /* The audio span is expressed in scalar int16_t values. An unrepresentable
     * byte extent is not a usable span; the audio preflight below rejects it,
     * so the aliasing pass simply skips the audio comparisons in that case. */
    size_t audio_span_bytes = 0u;
    if (request->audio_data != NULL &&
        request->audio_capacity_samples <= SIZE_MAX / sizeof(int16_t)) {
        audio_span_bytes = request->audio_capacity_samples * sizeof(int16_t);
    }

    const int aliasing =
        gn_lf_range_overlaps(out, sizeof(*out), request->video_data,
                             request->video_capacity_bytes) ||
        gn_lf_range_overlaps(out, sizeof(*out), request->audio_data,
                             audio_span_bytes) ||
        gn_lf_range_overlaps(request, sizeof(*request), request->video_data,
                             request->video_capacity_bytes) ||
        gn_lf_range_overlaps(request, sizeof(*request), request->audio_data,
                             audio_span_bytes) ||
        gn_lf_range_overlaps(request->video_data,
                             request->video_capacity_bytes,
                             request->audio_data, audio_span_bytes) ||
        gn_lf_range_overlaps(request, sizeof(*request), instance_record,
                             instance_bytes) ||
        gn_lf_range_overlaps(request->video_data,
                             request->video_capacity_bytes, instance_record,
                             instance_bytes) ||
        gn_lf_range_overlaps(request->audio_data, audio_span_bytes,
                             instance_record, instance_bytes) ||
        gn_lf_range_overlaps(request, sizeof(*request), staging,
                             staging_bytes) ||
        gn_lf_range_overlaps(request->video_data,
                             request->video_capacity_bytes, staging,
                             staging_bytes) ||
        gn_lf_range_overlaps(request->audio_data, audio_span_bytes, staging,
                             staging_bytes) ||
        gn_lf_range_overlaps(request, sizeof(*request), &native_request,
                             sizeof(native_request)) ||
        gn_lf_range_overlaps(request, sizeof(*request), &native_result,
                             sizeof(native_result)) ||
        gn_lf_range_overlaps(request->video_data,
                             request->video_capacity_bytes, &native_request,
                             sizeof(native_request)) ||
        gn_lf_range_overlaps(request->video_data,
                             request->video_capacity_bytes, &native_result,
                             sizeof(native_result)) ||
        gn_lf_range_overlaps(request->audio_data, audio_span_bytes,
                             &native_request, sizeof(native_request)) ||
        gn_lf_range_overlaps(request->audio_data, audio_span_bytes,
                             &native_result, sizeof(native_result));
    if (aliasing) {
        gn_lf_set_detail(instance, GN_LF_OPERATION_ADVANCE,
                         LF_INVALID_ARGUMENT, GN_STATE_REASON_ALIAS, 0u, 0u);
        return LF_INVALID_ARGUMENT;
    }

    /* Only after the aliasing pass may instance-derived fields be written. */
    const gn_lf_configuration_entry *config =
        gn_lf_configuration_for_kind(instance->configuration);
    if (config == NULL) config = &gn_lf_configurations[0];
    out->video_format = (lf_video_format)config->video_format;
    out->cumulative_units = instance->cumulative_units;
    out->cumulative_core_ticks = instance->cumulative_core_ticks;
    out->core_ticks_valid = instance->core_ticks_valid;
    out->requested_units = request->work_units;
    out->video_stride_bytes = request->video_stride_bytes;

    if (instance->loaded == 0u) {
        gn_lf_set_detail(instance, GN_LF_OPERATION_ADVANCE,
                         LF_INVALID_ARGUMENT,
                         GN_STATE_REASON_INVALID_STATE, 0u, 0u);
        return LF_INVALID_ARGUMENT;
    }
    if (request->work_units == 0u) {
        gn_lf_set_detail(instance, GN_LF_OPERATION_ADVANCE,
                         LF_INVALID_ARGUMENT,
                         GN_STATE_REASON_INVALID_ARGUMENT, 0u,
                         (uint32_t)offsetof(lf_run_request, work_units));
        return LF_INVALID_ARGUMENT;
    }
    if (request->work_units > 1u) {
        gn_lf_set_detail(instance, GN_LF_OPERATION_ADVANCE, LF_LIMIT_EXCEEDED,
                         GN_STATE_REASON_INVALID_ARGUMENT, 0u,
                         (uint32_t)offsetof(lf_run_request, work_units));
        return LF_LIMIT_EXCEEDED;
    }

    /* Video preflight: the native returns INVALID_ARGUMENT for a short span,
     * while libfuturo distinguishes caller capacity as BUFFER_TOO_SMALL. */
    if (request->video_data == NULL) {
        gn_lf_set_detail(instance, GN_LF_OPERATION_ADVANCE,
                         LF_INVALID_ARGUMENT,
                         GN_STATE_REASON_INVALID_ARGUMENT, 0u,
                         (uint32_t)offsetof(lf_run_request, video_data));
        return LF_INVALID_ARGUMENT;
    }
    const size_t row_bytes =
        (size_t)GN_LF_VIDEO_WIDTH * (size_t)config->bytes_per_pixel;
    if (request->video_stride_bytes < row_bytes ||
        request->video_stride_bytes >
            (SIZE_MAX - row_bytes) / (size_t)(GN_LF_VIDEO_HEIGHT - 1u)) {
        gn_lf_set_detail(instance, GN_LF_OPERATION_ADVANCE,
                         gn_lf_map_state_reason(GN_STATE_REASON_CAPACITY),
                         GN_STATE_REASON_CAPACITY, 0u,
                         (uint32_t)offsetof(lf_run_request,
                                            video_stride_bytes));
        return LF_BUFFER_TOO_SMALL;
    }
    const size_t required_video_bytes =
        request->video_stride_bytes * (size_t)(GN_LF_VIDEO_HEIGHT - 1u) +
        row_bytes;
    if (request->video_capacity_bytes < required_video_bytes) {
        gn_lf_set_detail(instance, GN_LF_OPERATION_ADVANCE,
                         gn_lf_map_state_reason(GN_STATE_REASON_CAPACITY),
                         GN_STATE_REASON_CAPACITY, 0u,
                         (uint32_t)offsetof(lf_run_request,
                                            video_capacity_bytes));
        return LF_BUFFER_TOO_SMALL;
    }

    /* Audio preflight: scalar int16_t channel values, an even count, natural
     * alignment and a capacity of at least the native frame count times two. */
    if (request->audio_data == NULL) {
        if (request->audio_capacity_samples != 0u) {
            gn_lf_set_detail(instance, GN_LF_OPERATION_ADVANCE,
                             LF_INVALID_ARGUMENT,
                             GN_STATE_REASON_INVALID_ARGUMENT, 0u,
                             (uint32_t)offsetof(lf_run_request,
                                                audio_capacity_samples));
            return LF_INVALID_ARGUMENT;
        }
    } else {
        if ((uintptr_t)request->audio_data % (uintptr_t)_Alignof(int16_t) != 0u ||
            (request->audio_capacity_samples % 2u) != 0u ||
            request->audio_capacity_samples > SIZE_MAX / sizeof(int16_t)) {
            gn_lf_set_detail(instance, GN_LF_OPERATION_ADVANCE,
                             LF_INVALID_ARGUMENT,
                             GN_STATE_REASON_INVALID_ARGUMENT, 0u,
                             (uint32_t)offsetof(lf_run_request,
                                                audio_capacity_samples));
            return LF_INVALID_ARGUMENT;
        }
#if defined(GN_LF_MUTANT_CAPACITY_SAMPLES)
        /* Test-only mutation: compare the scalar sample capacity with the
         * native frame count instead of twice the frame count. The installed
         * provider never defines this macro. */
        const size_t required_audio_samples =
            instance->audio_capacity_frames;
#else
        const size_t required_audio_samples =
            instance->audio_capacity_frames > SIZE_MAX / 2u
                ? SIZE_MAX
                : instance->audio_capacity_frames * 2u;
#endif
        if (request->audio_capacity_samples < required_audio_samples) {
            gn_lf_set_detail(instance, GN_LF_OPERATION_ADVANCE,
                             gn_lf_map_state_reason(GN_STATE_REASON_CAPACITY),
                             GN_STATE_REASON_CAPACITY, 0u,
                             (uint32_t)offsetof(lf_run_request,
                                                audio_capacity_samples));
            return LF_BUFFER_TOO_SMALL;
        }
    }

    /* The default configuration writes native XRGB8888 straight into the
     * caller buffer. RGB24 renders into the per-instance staging buffer and
     * converts after the native call succeeds. */
    uint8_t *native_pixels = request->video_data;
    size_t native_pitch_bytes = request->video_stride_bytes;
    size_t native_capacity_bytes = request->video_capacity_bytes;
    if (config->kind == GN_LF_CONFIGURATION_RGB24) {
        const size_t staging_required = (size_t)GN_LF_VIDEO_WIDTH *
            (size_t)GN_LF_VIDEO_HEIGHT * sizeof(uint32_t);
        if (instance->rgb24_staging == NULL ||
            instance->rgb24_staging_bytes < staging_required) {
            gn_lf_set_detail(instance, GN_LF_OPERATION_ADVANCE,
                             LF_RESOURCE_EXHAUSTED,
                             GN_STATE_REASON_INVALID_STATE, 0u, 0u);
            return LF_RESOURCE_EXHAUSTED;
        }
        native_pixels = instance->rgb24_staging;
        native_pitch_bytes =
            (size_t)GN_LF_VIDEO_WIDTH * sizeof(uint32_t);
        native_capacity_bytes = instance->rgb24_staging_bytes;
    }

    native_request.version = GN_MVS_FRAME_REQUEST_V1_VERSION;
    native_request.input_mask = instance->held_input_mask;
    native_request.pixel_format = GN_PIXEL_XRGB8888;
    native_request.width = GN_LF_VIDEO_WIDTH;
    native_request.height = GN_LF_VIDEO_HEIGHT;
    native_request.pitch_bytes = native_pitch_bytes;
    native_request.pixels = native_pixels;
    native_request.pixel_capacity_bytes = native_capacity_bytes;
    native_request.audio = request->audio_data;
    native_request.audio_capacity_frames =
        request->audio_data == NULL
            ? 0u
            : request->audio_capacity_samples / 2u;

    /* The native frame applies native_request.input_mask itself, and
     * gn_lf_set_input already validated the held mask, so no separate input
     * call is needed. Applying it here would mutate input state before the
     * native preflight has a chance to reject the frame. */
    const gn_status native_status = gn_mvs_advance_frame_v1(
        instance->native, &native_request, sizeof(native_request),
        &native_result, sizeof(native_result));

    /* Guest time is the exact sum of every populated native result, including
     * a partial fault or error frame; it is never derived from a frame count.
     * The accumulation happens before the outcome branch so a failed call
     * still contributes the cycles it actually executed. */
    gn_lf_accumulate_elapsed(instance, &native_result);

    /* A guest CPU fault arrives as GN_STATUS_CPU_FAILURE but is an honest
     * halt, not an error: the machine stopped, no unit completed and the
     * native rendered nothing. This check must precede the coarse status
     * mapping so the fault is never erased into LF_INVALID_ARGUMENT or
     * LF_UNSUPPORTED. */
    const int guest_fault =
        native_status == GN_STATUS_CPU_FAILURE &&
        native_result.reason == GN_RUN_FAULT;
    if (guest_fault) {
        gn_lf_report_partial_audio(request, &native_result, out);
        out->stop_reason = LF_STOP_CORE_HALTED;
        out->actual_units = 0u;
        out->overshoot_units = 0u;
        out->sampled_buttons = 0u;
        out->video_valid = 0u;
        out->video_extent_bytes = 0u;
        out->cumulative_units = instance->cumulative_units;
        out->cumulative_core_ticks = instance->cumulative_core_ticks;
        out->core_ticks_valid = instance->core_ticks_valid;
        gn_lf_set_detail(instance, GN_LF_OPERATION_ADVANCE,
                         gn_lf_map_state_reason(GN_STATE_REASON_GUEST_FAULT),
                         GN_STATE_REASON_GUEST_FAULT, 0u, 0u);
        return LF_OK;
    }

    const int frame_completed =
        native_status == GN_STATUS_OK &&
        (native_result.reason == GN_RUN_BUDGET ||
         native_result.reason == GN_RUN_STOPPED);
    if (!frame_completed) {
        /* A populated result means the guest executed before the failure, so
         * the partial audio prefix and the partial elapsed cycles are real. A
         * pre-execution rejection leaves the deterministic rejected record. */
        const int executed =
            native_result.version == GN_MVS_FRAME_RESULT_V1_VERSION;
        const lf_status mapped = native_status == GN_STATUS_OK
                                     ? LF_INVALID_ARGUMENT
                                     : gn_lf_map_native_status(native_status);
        uint32_t detail_reason;
        if (executed) {
            gn_lf_report_partial_audio(request, &native_result, out);
            detail_reason = GN_STATE_REASON_CPU_STATE;
        } else if (mapped == LF_UNSUPPORTED) {
            detail_reason = GN_STATE_REASON_UNSUPPORTED_PROFILE;
        } else if (native_status == GN_STATUS_INVALID_STATE) {
            detail_reason = GN_STATE_REASON_INVALID_STATE;
        } else {
            detail_reason = GN_STATE_REASON_INVALID_ARGUMENT;
        }
        out->cumulative_core_ticks = instance->cumulative_core_ticks;
        out->core_ticks_valid = instance->core_ticks_valid;
        gn_lf_set_detail(instance, GN_LF_OPERATION_ADVANCE, mapped,
                         detail_reason, 0u, 0u);
        return mapped;
    }

    /* A caller capacity at or above the queried native capacity must deliver
     * every generated frame, so the audio preflight above already guarantees
     * audio_frames_generated == audio_frames_delivered. There is no separate
     * partial-block branch to defend here. */
    const int frame_complete =
        native_result.video_pixels_produced ==
        (size_t)GN_LF_VIDEO_WIDTH * (size_t)GN_LF_VIDEO_HEIGHT;
    if (config->kind == GN_LF_CONFIGURATION_RGB24 && frame_complete) {
        gn_lf_convert_xrgb_to_rgb24(instance->rgb24_staging,
                                    native_pitch_bytes, request->video_data,
                                    request->video_stride_bytes);
    }
    out->actual_units = 1u;
    out->overshoot_units = 0u;
    out->sampled_buttons = instance->held_input_mask;
    out->stop_reason = LF_STOP_BUDGET_REACHED;
    out->video_valid = frame_complete ? 1u : 0u;
    /* The caller capacity is expressed in scalar int16_t channel values, so
     * the produced count is delivered native frames times two. */
    const size_t produced_samples = native_result.audio_frames_delivered * 2u;
    const int audio_produced =
        request->audio_data != NULL &&
        native_result.audio_frames_delivered > 0u;
    out->audio_valid = audio_produced ? 1u : 0u;
    out->audio_produced_samples = audio_produced ? produced_samples : 0u;
    out->video_extent_bytes = required_video_bytes;

    if (instance->cumulative_units != UINT64_MAX)
        instance->cumulative_units += 1u;
    out->cumulative_units = instance->cumulative_units;
    out->cumulative_core_ticks = instance->cumulative_core_ticks;
    out->core_ticks_valid = instance->core_ticks_valid;
    gn_lf_set_detail(instance, GN_LF_OPERATION_ADVANCE, LF_OK,
                     GN_STATE_REASON_NONE, 0u, 0u);
    return LF_OK;
}

/* Stock media copy maps to a native GNSV export. The native call owns the
 * envelope and issues a receipt, so the copy advances export lineage and
 * supersedes an unconsumed extension receipt; a host must not interleave this
 * call with the extension export/ack flow. The provider adds pointer/alias
 * preflight, the reason-first status mapping and the payload observation that
 * drives `guest_generation`. The caller record is written only on success. */
GN_LF_API lf_status gn_lf_copy_media(lf_instance *instance,
                                     uint8_t *destination,
                                     size_t capacity_bytes,
                                     lf_media_info *out) {
    if (instance == NULL || out == NULL ||
        (uintptr_t)out % (uintptr_t)_Alignof(lf_media_info) != 0u) {
        gn_lf_set_detail(instance, GN_LF_OPERATION_MEDIA_COPY,
                         LF_INVALID_ARGUMENT,
                         GN_MVS_SAVE_REASON_INVALID_ARGUMENT, 0u, 0u);
        return LF_INVALID_ARGUMENT;
    }
    /* Reject every provider alias before reading the caller record or writing
     * any byte. The record, the RGB24 staging span and the media mirror are
     * provider-owned and invisible to the native codec. */
    if (gn_lf_overlaps_provider(instance, out, sizeof(*out))) {
        gn_lf_set_detail(instance, GN_LF_OPERATION_MEDIA_COPY,
                         LF_INVALID_ARGUMENT,
                         GN_MVS_SAVE_REASON_INVALID_ARGUMENT, 0u, 0u);
        return LF_INVALID_ARGUMENT;
    }
    if (out->struct_size != sizeof(lf_media_info)) {
        gn_lf_set_detail(instance, GN_LF_OPERATION_MEDIA_COPY,
                         LF_INVALID_ARGUMENT,
                         GN_MVS_SAVE_REASON_INVALID_ARGUMENT, 0u,
                         (uint32_t)offsetof(lf_media_info, struct_size));
        return LF_INVALID_ARGUMENT;
    }
    if (destination != NULL && capacity_bytes != 0u &&
        (gn_lf_overlaps_provider(instance, destination, capacity_bytes) ||
         gn_lf_range_overlaps(destination, capacity_bytes, out,
                              sizeof(*out)))) {
        gn_lf_set_detail(instance, GN_LF_OPERATION_MEDIA_COPY,
                         LF_INVALID_ARGUMENT,
                         GN_MVS_SAVE_REASON_INVALID_ARGUMENT, 0u, 0u);
        return LF_INVALID_ARGUMENT;
    }
    /* The provider binds its derived scope and the media mirror before the
     * native call. A failure here writes no envelope and no caller record. */
    const lf_status topology = gn_lf_ensure_save_topology(instance);
    if (topology != LF_OK) {
        gn_lf_set_detail(instance, GN_LF_OPERATION_MEDIA_COPY, topology,
                         GN_MVS_SAVE_REASON_NONE, 0u, 0u);
        return topology;
    }

    gn_mvs_save_receipt_v1 native_receipt;
    gn_mvs_save_detail_v1 native_detail;
    memset(&native_receipt, 0, sizeof(native_receipt));
    memset(&native_detail, 0, sizeof(native_detail));
    size_t native_written = 0u;
    const gn_status native_status = gn_mvs_save_export_v1(
        instance->native, destination, capacity_bytes, &native_written,
        &native_receipt, sizeof(native_receipt), &native_detail,
        sizeof(native_detail));
    if (native_status != GN_STATUS_OK) {
        /* The destination bound is the caller's, so a CAPACITY reason is
         * always a short caller buffer here, including a zero capacity. Every
         * other reason maps through the shared save-reason table. */
        const lf_status status =
            native_detail.reason == GN_MVS_SAVE_REASON_CAPACITY
                ? LF_BUFFER_TOO_SMALL
                : gn_lf_map_save_failure(
                      native_status, &native_detail,
                      capacity_bytes != 0u ? UINT32_C(1) : UINT32_C(0));
        gn_lf_set_detail(instance, GN_LF_OPERATION_MEDIA_COPY, status,
                         (uint32_t)native_detail.reason, native_detail.field,
                         native_detail.offset);
        return status;
    }
#if defined(GN_LF_MUTANT_ACK_INSIDE_COPY)
    /* Test-only mutation: acknowledge the internal native receipt immediately
     * after the stock export and ignore its status. The installed provider
     * never defines this macro. */
    {
        gn_mvs_save_detail_v1 mutant_detail;
        memset(&mutant_detail, 0, sizeof(mutant_detail));
        (void)gn_mvs_save_ack_v1(instance->native, &native_receipt,
                                 sizeof(native_receipt), &mutant_detail,
                                 sizeof(mutant_detail));
    }
#endif
    if (destination != NULL &&
        native_written >= GN_MVS_SAVE_ENVELOPE_V1_BYTES)
        gn_lf_observe_media_payload(
            instance, destination + GN_MVS_SAVE_HEADER_V1_BYTES);
    out->identity = GN_LF_MEDIA_IDENTITY_ID;
    out->extent_bytes = native_written;
    out->guest_generation = instance->guest_generation;
    gn_lf_set_detail(instance, GN_LF_OPERATION_MEDIA_COPY, LF_OK,
                     GN_MVS_SAVE_REASON_NONE, 0u, 0u);
    return LF_OK;
}

/* Stock media import maps to the native baseline import. It requires the exact
 * provider media identity and is startup-only: the native gate refuses it once
 * guest work has advanced. A rejected import copies no SRAM and changes no
 * generation; the payload is observed only after the native call succeeds. */
GN_LF_API lf_status gn_lf_import_media(lf_instance *instance,
                                       const char *identity,
                                       const uint8_t *source,
                                       size_t extent_bytes) {
    if (instance == NULL) {
        gn_lf_set_detail(instance, GN_LF_OPERATION_MEDIA_IMPORT,
                         LF_INVALID_ARGUMENT,
                         GN_MVS_SAVE_REASON_INVALID_ARGUMENT, 0u, 0u);
        return LF_INVALID_ARGUMENT;
    }
    if (identity == NULL || strcmp(identity, GN_LF_MEDIA_IDENTITY_ID) != 0) {
        gn_lf_set_detail(instance, GN_LF_OPERATION_MEDIA_IMPORT,
                         LF_INVALID_ARGUMENT,
                         GN_MVS_SAVE_REASON_MEDIA_IDENTITY, 0u, 0u);
        return LF_INVALID_ARGUMENT;
    }
    if (source == NULL) {
        gn_lf_set_detail(instance, GN_LF_OPERATION_MEDIA_IMPORT,
                         LF_INVALID_ARGUMENT,
                         GN_MVS_SAVE_REASON_INVALID_ARGUMENT, 0u, 0u);
        return LF_INVALID_ARGUMENT;
    }
    /* A source range that cannot be represented is rejected, as is any alias
     * of provider-owned storage. Neither copies a byte. */
    if ((uintptr_t)source > UINTPTR_MAX - extent_bytes ||
        gn_lf_overlaps_provider(instance, source, extent_bytes)) {
        gn_lf_set_detail(instance, GN_LF_OPERATION_MEDIA_IMPORT,
                         LF_INVALID_ARGUMENT,
                         GN_MVS_SAVE_REASON_INVALID_ARGUMENT, 0u, 0u);
        return LF_INVALID_ARGUMENT;
    }
    const lf_status topology = gn_lf_ensure_save_topology(instance);
    if (topology != LF_OK) {
        gn_lf_set_detail(instance, GN_LF_OPERATION_MEDIA_IMPORT, topology,
                         GN_MVS_SAVE_REASON_NONE, 0u, 0u);
        return topology;
    }

    gn_mvs_save_detail_v1 native_detail;
    memset(&native_detail, 0, sizeof(native_detail));
    const gn_status native_status = gn_mvs_save_import_baseline_v1(
        instance->native, source, extent_bytes, &native_detail,
        sizeof(native_detail));
    if (native_status != GN_STATUS_OK) {
        const lf_status status =
            gn_lf_map_save_failure(native_status, &native_detail, 0u);
        gn_lf_set_detail(instance, GN_LF_OPERATION_MEDIA_IMPORT, status,
                         (uint32_t)native_detail.reason, native_detail.field,
                         native_detail.offset);
        return status;
    }
    if (extent_bytes >= GN_MVS_SAVE_ENVELOPE_V1_BYTES)
        gn_lf_observe_media_payload(
            instance, source + GN_MVS_SAVE_HEADER_V1_BYTES);
    gn_lf_set_detail(instance, GN_LF_OPERATION_MEDIA_IMPORT, LF_OK,
                     GN_MVS_SAVE_REASON_NONE, 0u, 0u);
    return LF_OK;
}

GN_LF_API lf_status gn_lf_extension_query(uint32_t extension_id,
                                          gn_lf_extension_info *out,
                                          size_t out_size) {
    if (out == NULL || out_size != sizeof(gn_lf_extension_info)) {
        return LF_INVALID_ARGUMENT;
    }
    if (extension_id < (uint32_t)GN_LF_EXTENSION_BIOS_MULTI_SPAN_LOAD ||
        extension_id > (uint32_t)GN_LF_EXTENSION_LIFECYCLE_POLICY) {
        return LF_INVALID_ARGUMENT;
    }
    out->struct_size = (uint32_t)sizeof(gn_lf_extension_info);
    out->extension_id = extension_id;
    /* Phase 19 implements the multi-span BIOS load, the MVS cadence, the
     * XRGB8888 video extension, the save topology and the checked lifecycle
     * policy. Multi-region media, input ports and the public error-detail
     * query remain unsupported. `behavior_revision` stays 1: these queries
     * signal the implemented surface. */
    switch (extension_id) {
        case GN_LF_EXTENSION_BIOS_MULTI_SPAN_LOAD:
        case GN_LF_EXTENSION_MVS_CADENCE:
        case GN_LF_EXTENSION_XRGB8888:
        case GN_LF_EXTENSION_SAVE_TOPOLOGY:
        case GN_LF_EXTENSION_LIFECYCLE_POLICY:
            out->version = 1u;
            out->supported = 1u;
            break;
        default:
            out->version = 0u;
            out->supported = 0u;
            break;
    }
    return LF_OK;
}

static void gn_lf_set_load_multi_detail(lf_instance *instance,
                                        gn_lf_error_detail *detail,
                                        lf_status status, uint32_t reason) {
    if (detail != NULL) {
        detail->struct_size = (uint32_t)sizeof(gn_lf_error_detail);
        detail->operation = GN_LF_OPERATION_LOAD_MULTI;
        detail->status = status;
        detail->reason = reason;
        detail->field = 0u;
        detail->offset = 0u;
    }
    /* The per-instance record is the private route Phase 19 consumes; it is
     * populated even when the caller supplies no detail record. */
    gn_lf_set_detail(instance, GN_LF_OPERATION_LOAD_MULTI, status, reason, 0u,
                     0u);
}

GN_LF_API lf_status gn_lf_load_multi(lf_instance *instance,
                                     const gn_lf_load_request_v2 *request,
                                     lf_load_result *out,
                                     gn_lf_error_detail *detail,
                                     size_t detail_size) {
    /* A supplied detail record must be exactly the pinned ABI size; a null
     * record must carry a zero size. Never write an untrusted extent. */
    if ((detail == NULL && detail_size != 0u) ||
        (detail != NULL && detail_size != sizeof(gn_lf_error_detail))) {
        gn_lf_set_detail(instance, GN_LF_OPERATION_LOAD_MULTI,
                         LF_INVALID_ARGUMENT,
                         GN_STATE_REASON_INVALID_ARGUMENT, 0u, 0u);
        return LF_INVALID_ARGUMENT;
    }

    if (instance == NULL || request == NULL || out == NULL) {
        gn_lf_set_load_multi_detail(instance, detail, LF_INVALID_ARGUMENT,
                                    GN_LF_DETAIL_REASON_ARGUMENT);
        return LF_INVALID_ARGUMENT;
    }

    /* Validate the declared extents before reading any field beyond them. A
     * record whose struct_size stops before the `spans` offset must be
     * rejected by this check, never by dereferencing the truncated record. */
    if (request->struct_size != sizeof(gn_lf_load_request_v2) ||
        out->struct_size != sizeof(lf_load_result)) {
        gn_lf_set_load_multi_detail(instance, detail, LF_INVALID_ARGUMENT,
                                    GN_LF_DETAIL_REASON_ARGUMENT);
        return LF_INVALID_ARGUMENT;
    }

    uint32_t configuration = 0u;
    if (request->spans == NULL ||
        !gn_lf_resolve_configuration(request->configuration_id,
                                     &configuration)) {
        gn_lf_set_load_multi_detail(instance, detail, LF_INVALID_ARGUMENT,
                                    GN_LF_DETAIL_REASON_ARGUMENT);
        return LF_INVALID_ARGUMENT;
    }
    const gn_lf_configuration_entry *config =
        gn_lf_configuration_for_kind(configuration);
    if (config == NULL) {
        gn_lf_set_load_multi_detail(instance, detail, LF_INVALID_ARGUMENT,
                                    GN_LF_DETAIL_REASON_ARGUMENT);
        return LF_INVALID_ARGUMENT;
    }

    /* Exactly one BIOS span and one PROGRAM span are required. A different
     * count is a structurally valid but unsupported span set, so it is
     * rejected before any span record is read. */
    if (request->span_count != 2u) {
        gn_lf_set_load_multi_detail(instance, detail, LF_UNSUPPORTED,
                                    GN_LF_DETAIL_REASON_SPAN_SET);
        return LF_UNSUPPORTED;
    }

    const gn_lf_load_span *bios_span = NULL;
    const gn_lf_load_span *program_span = NULL;
    uint32_t seen_roles = 0u;
    for (uint32_t index = 0u; index < 2u; ++index) {
        const gn_lf_load_span *span = &request->spans[index];
        const uint32_t role = (uint32_t)span->role;
        if (span->struct_size != sizeof(gn_lf_load_span) ||
            span->data == NULL || span->size_bytes == 0u ||
            role < (uint32_t)GN_LF_REGION_BIOS ||
            role > (uint32_t)GN_LF_REGION_Y_ZOOM ||
            (seen_roles & (UINT32_C(1) << role)) != 0u) {
            gn_lf_set_load_multi_detail(instance, detail, LF_INVALID_ARGUMENT,
                                        GN_LF_DETAIL_REASON_ARGUMENT);
            return LF_INVALID_ARGUMENT;
        }
        seen_roles |= UINT32_C(1) << role;
        if (span->role == GN_LF_REGION_BIOS) bios_span = span;
        if (span->role == GN_LF_REGION_PROGRAM) program_span = span;
    }
    if (bios_span == NULL || program_span == NULL) {
        gn_lf_set_load_multi_detail(instance, detail, LF_UNSUPPORTED,
                                    GN_LF_DETAIL_REASON_SPAN_SET);
        return LF_UNSUPPORTED;
    }

    gn_mvs_archive_input input;
    memset(&input, 0, sizeof(input));
    input.kind = GN_MVS_ARCHIVE_SELECTED;
    input.media = (const uint8_t *)program_span->data;
    input.media_size = program_span->size_bytes;
    input.bios = (const uint8_t *)bios_span->data;
    input.bios_size = bios_span->size_bytes;
    gn_mvs_archive_result normalized = gn_mvs_archive_normalize(&input);
    if (normalized.status != GN_MVS_ARCHIVE_OK) {
        const gn_mvs_archive_status archive_status = normalized.status;
        const lf_status status = gn_lf_map_archive_status(archive_status);
        gn_mvs_archive_result_dispose(&normalized);
        gn_lf_set_load_multi_detail(instance, detail, status,
                                    (uint32_t)archive_status);
        return status;
    }

    /* The normalized bundle is parsed by the same shared module as the
     * single-span route; the adapter defines no second GNMV parser. The media
     * limit was already enforced by the normalizer, so no second size check. */
    gn_mvs_manifest_v3 manifest;
    gn_mvs_bundle_reason reason = GN_MVS_BUNDLE_REASON_NONE;
    const gn_status parsed = gn_mvs_bundle_parse(
        normalized.bytes, normalized.size, &manifest, &reason);
    if (parsed != GN_STATUS_OK) {
        const lf_status status = gn_lf_map_bundle_reason(reason);
        gn_mvs_archive_result_dispose(&normalized);
        gn_lf_set_load_multi_detail(instance, detail, status, (uint32_t)reason);
        return status;
    }
    if (manifest.version != GN_MVS_MANIFEST_VERSION_ZOOM) {
        gn_mvs_archive_result_dispose(&normalized);
        gn_lf_set_load_multi_detail(
            instance, detail, LF_UNSUPPORTED,
            (uint32_t)GN_MVS_BUNDLE_REASON_UNSUPPORTED_PROFILE);
        return LF_UNSUPPORTED;
    }

    /* Allocate the RGB24 staging buffer before the native load so an
     * allocation failure preserves the previous image and configuration. */
    const lf_status staging_status =
        gn_lf_ensure_rgb24_staging(instance, configuration);
    if (staging_status != LF_OK) {
        gn_mvs_archive_result_dispose(&normalized);
        gn_lf_set_load_multi_detail(instance, detail, staging_status, 0u);
        return staging_status;
    }

    gn_mvs_save_lifecycle_result_v1 lifecycle;
    gn_mvs_save_detail_v1 native_detail;
    memset(&lifecycle, 0, sizeof(lifecycle));
    memset(&native_detail, 0, sizeof(native_detail));
    const gn_status loaded = gn_load_mvs_v3_checked_v1(
        instance->native, &manifest, GN_MVS_SAVE_LIFECYCLE_REQUIRE_RESOLVED,
        1u, &lifecycle, sizeof(lifecycle), &native_detail,
        sizeof(native_detail));
    if (loaded != GN_STATUS_OK) {
        const lf_status native_mapped = gn_lf_map_native_status(loaded);
        const uint32_t native_reason = (uint32_t)native_detail.reason;
        const lf_status status =
            native_detail.reason == GN_MVS_SAVE_REASON_NONE
                ? native_mapped
                : gn_lf_map_save_reason(native_detail.reason, 0u);
        gn_mvs_archive_result_dispose(&normalized);
        gn_lf_set_load_multi_detail(instance, detail, status, native_reason);
        return status;
    }

    instance->configuration = configuration;
    gn_lf_reset_loaded_state(instance);
    out->loaded = 1u;
    out->content_size_bytes = normalized.size;
    out->effective_configuration_id = config->id;
    gn_mvs_archive_result_dispose(&normalized);
    return LF_OK;
}

GN_LF_API lf_status gn_lf_save_export_v1(lf_instance *instance,
                                         void *destination,
                                         size_t capacity_bytes,
                                         size_t *extent_bytes,
                                         gn_lf_save_receipt *receipt,
                                         size_t receipt_size,
                                         gn_lf_error_detail *detail,
                                         size_t detail_size) {
    /* A supplied caller detail must be exactly the pinned record; a null
     * record must carry a zero size. A rejected detail cannot be written. */
    if ((detail == NULL && detail_size != 0u) ||
        (detail != NULL &&
         (detail_size != sizeof(gn_lf_error_detail) ||
          (uintptr_t)detail % (uintptr_t)_Alignof(gn_lf_error_detail) != 0u))) {
        gn_lf_set_detail(instance, GN_LF_OPERATION_SAVE_EXPORT,
                         LF_INVALID_ARGUMENT,
                         GN_MVS_SAVE_REASON_INVALID_ARGUMENT, 0u, 0u);
        return LF_INVALID_ARGUMENT;
    }
    if (extent_bytes == NULL ||
        (uintptr_t)extent_bytes % (uintptr_t)_Alignof(size_t) != 0u ||
        receipt == NULL || receipt_size != sizeof(gn_lf_save_receipt) ||
        (uintptr_t)receipt % (uintptr_t)_Alignof(gn_lf_save_receipt) != 0u) {
        gn_lf_set_save_detail(instance, GN_LF_OPERATION_SAVE_EXPORT, detail,
                              LF_INVALID_ARGUMENT,
                              GN_MVS_SAVE_REASON_INVALID_ARGUMENT, 0u, 0u);
        return LF_INVALID_ARGUMENT;
    }
    /* Reject every caller alias before any write, including the zero extent
     * write. The provider record, the RGB24 staging span and the media mirror
     * are provider-owned; the native codec rejects its own owned ranges. */
    const int aliasing =
        gn_lf_range_overlaps(extent_bytes, sizeof(*extent_bytes), receipt,
                             sizeof(*receipt)) ||
        (detail != NULL &&
         (gn_lf_range_overlaps(extent_bytes, sizeof(*extent_bytes), detail,
                               sizeof(*detail)) ||
          gn_lf_range_overlaps(receipt, sizeof(*receipt), detail,
                               sizeof(*detail)))) ||
        gn_lf_overlaps_provider(instance, extent_bytes, sizeof(*extent_bytes)) ||
        gn_lf_overlaps_provider(instance, receipt, sizeof(*receipt)) ||
        (detail != NULL &&
         gn_lf_overlaps_provider(instance, detail, sizeof(*detail))) ||
        (destination != NULL && capacity_bytes != 0u &&
         (gn_lf_overlaps_provider(instance, destination, capacity_bytes) ||
          gn_lf_range_overlaps(destination, capacity_bytes, extent_bytes,
                               sizeof(*extent_bytes)) ||
          gn_lf_range_overlaps(destination, capacity_bytes, receipt,
                               sizeof(*receipt)) ||
          (detail != NULL &&
           gn_lf_range_overlaps(destination, capacity_bytes, detail,
                                sizeof(*detail)))));
    if (aliasing) {
        gn_lf_set_save_detail(instance, GN_LF_OPERATION_SAVE_EXPORT, detail,
                              LF_INVALID_ARGUMENT,
                              GN_MVS_SAVE_REASON_INVALID_ARGUMENT, 0u, 0u);
        return LF_INVALID_ARGUMENT;
    }
    *extent_bytes = 0u;
    if (instance == NULL) {
        gn_lf_set_save_detail(instance, GN_LF_OPERATION_SAVE_EXPORT, detail,
                              LF_INVALID_ARGUMENT,
                              GN_MVS_SAVE_REASON_INVALID_ARGUMENT, 0u, 0u);
        return LF_INVALID_ARGUMENT;
    }
    /* The provider binds its derived scope and the media mirror before the
     * native call. A failure here changes no receipt and writes no envelope. */
    const lf_status topology = gn_lf_ensure_save_topology(instance);
    if (topology != LF_OK) {
        gn_lf_set_save_detail(instance, GN_LF_OPERATION_SAVE_EXPORT, detail,
                              topology, GN_MVS_SAVE_REASON_NONE, 0u, 0u);
        return topology;
    }

    gn_mvs_save_receipt_v1 native_receipt;
    gn_mvs_save_detail_v1 native_detail;
    memset(&native_receipt, 0, sizeof(native_receipt));
    memset(&native_detail, 0, sizeof(native_detail));
    size_t native_written = 0u;
    const gn_status native_status = gn_mvs_save_export_v1(
        instance->native, destination, capacity_bytes, &native_written,
        &native_receipt, sizeof(native_receipt), &native_detail,
        sizeof(native_detail));
    if (native_status != GN_STATUS_OK) {
        /* The destination bound is always the caller's, so a CAPACITY reason is
         * a short caller buffer here too, including a zero capacity. This is the
         * same host-visible status the stock gn_lf_copy_media route reports for
         * the same condition; every other reason maps through the shared table.
         * The native receipt is untouched. */
        const lf_status status =
            native_detail.reason == GN_MVS_SAVE_REASON_CAPACITY
                ? LF_BUFFER_TOO_SMALL
                : gn_lf_map_save_failure(native_status, &native_detail, 0u);
        gn_lf_set_save_detail(instance, GN_LF_OPERATION_SAVE_EXPORT, detail,
                              status, (uint32_t)native_detail.reason,
                              native_detail.field, native_detail.offset);
        return status;
    }
    /* Copy the native receipt field by field; the compile-time layout
     * assertions above make the copy exact. The native call already issued the
     * receipt, so a later export supersedes it. */
    receipt->size = native_receipt.size;
    receipt->reserved = native_receipt.reserved;
    memcpy(receipt->scope, native_receipt.scope, sizeof(receipt->scope));
    receipt->load_generation = native_receipt.load_generation;
    receipt->restore_branch = native_receipt.restore_branch;
    receipt->mutation_sequence = native_receipt.mutation_sequence;
    receipt->export_sequence = native_receipt.export_sequence;
    *extent_bytes = native_written;
    if (destination != NULL &&
        native_written >= GN_MVS_SAVE_ENVELOPE_V1_BYTES)
        gn_lf_observe_media_payload(
            instance,
            (const uint8_t *)destination + GN_MVS_SAVE_HEADER_V1_BYTES);
    gn_lf_set_save_detail(instance, GN_LF_OPERATION_SAVE_EXPORT, detail, LF_OK,
                          GN_MVS_SAVE_REASON_NONE, 0u, 0u);
    return LF_OK;
}

GN_LF_API lf_status gn_lf_save_import_baseline_v1(
    lf_instance *instance, const void *source, size_t extent_bytes,
    gn_lf_error_detail *detail, size_t detail_size) {
    if ((detail == NULL && detail_size != 0u) ||
        (detail != NULL &&
         (detail_size != sizeof(gn_lf_error_detail) ||
          (uintptr_t)detail % (uintptr_t)_Alignof(gn_lf_error_detail) != 0u))) {
        gn_lf_set_detail(instance, GN_LF_OPERATION_SAVE_IMPORT,
                         LF_INVALID_ARGUMENT,
                         GN_MVS_SAVE_REASON_INVALID_ARGUMENT, 0u, 0u);
        return LF_INVALID_ARGUMENT;
    }
    if (source == NULL) {
        gn_lf_set_save_detail(instance, GN_LF_OPERATION_SAVE_IMPORT, detail,
                              LF_INVALID_ARGUMENT,
                              GN_MVS_SAVE_REASON_INVALID_ARGUMENT, 0u, 0u);
        return LF_INVALID_ARGUMENT;
    }
    /* Reject every caller alias before the native call. A rejected import
     * copies no SRAM byte and leaves dirty unchanged. */
    if (gn_lf_overlaps_provider(instance, source, extent_bytes) ||
        (detail != NULL &&
         (gn_lf_range_overlaps(source, extent_bytes, detail,
                               sizeof(*detail)) ||
          gn_lf_overlaps_provider(instance, detail, sizeof(*detail))))) {
        gn_lf_set_save_detail(instance, GN_LF_OPERATION_SAVE_IMPORT, detail,
                              LF_INVALID_ARGUMENT,
                              GN_MVS_SAVE_REASON_INVALID_ARGUMENT, 0u, 0u);
        return LF_INVALID_ARGUMENT;
    }
    if (instance == NULL) {
        gn_lf_set_save_detail(instance, GN_LF_OPERATION_SAVE_IMPORT, detail,
                              LF_INVALID_ARGUMENT,
                              GN_MVS_SAVE_REASON_INVALID_ARGUMENT, 0u, 0u);
        return LF_INVALID_ARGUMENT;
    }
    /* The native import requires a bound scope; the provider binds its derived
     * scope and the mirror before the call. */
    const lf_status topology = gn_lf_ensure_save_topology(instance);
    if (topology != LF_OK) {
        gn_lf_set_save_detail(instance, GN_LF_OPERATION_SAVE_IMPORT, detail,
                              topology, GN_MVS_SAVE_REASON_NONE, 0u, 0u);
        return topology;
    }

    gn_mvs_save_detail_v1 native_detail;
    memset(&native_detail, 0, sizeof(native_detail));
    const gn_status native_status = gn_mvs_save_import_baseline_v1(
        instance->native, source, extent_bytes, &native_detail,
        sizeof(native_detail));
    if (native_status != GN_STATUS_OK) {
        const lf_status status =
            gn_lf_map_save_failure(native_status, &native_detail, 0u);
        gn_lf_set_save_detail(instance, GN_LF_OPERATION_SAVE_IMPORT, detail,
                              status, (uint32_t)native_detail.reason,
                              native_detail.field, native_detail.offset);
        return status;
    }
    if (extent_bytes >= GN_MVS_SAVE_ENVELOPE_V1_BYTES)
        gn_lf_observe_media_payload(
            instance,
            (const uint8_t *)source + GN_MVS_SAVE_HEADER_V1_BYTES);
    gn_lf_set_save_detail(instance, GN_LF_OPERATION_SAVE_IMPORT, detail, LF_OK,
                          GN_MVS_SAVE_REASON_NONE, 0u, 0u);
    return LF_OK;
}

GN_LF_API lf_status gn_lf_save_ack_v1(lf_instance *instance,
                                      const gn_lf_save_receipt *receipt,
                                      size_t receipt_size,
                                      gn_lf_error_detail *detail,
                                      size_t detail_size) {
    if ((detail == NULL && detail_size != 0u) ||
        (detail != NULL &&
         (detail_size != sizeof(gn_lf_error_detail) ||
          (uintptr_t)detail % (uintptr_t)_Alignof(gn_lf_error_detail) != 0u))) {
        gn_lf_set_detail(instance, GN_LF_OPERATION_SAVE_ACK,
                         LF_INVALID_ARGUMENT,
                         GN_MVS_SAVE_REASON_INVALID_ARGUMENT, 0u, 0u);
        return LF_INVALID_ARGUMENT;
    }
    if (receipt == NULL || receipt_size != sizeof(gn_lf_save_receipt) ||
        (uintptr_t)receipt % (uintptr_t)_Alignof(gn_lf_save_receipt) != 0u) {
        gn_lf_set_save_detail(instance, GN_LF_OPERATION_SAVE_ACK, detail,
                              LF_INVALID_ARGUMENT,
                              GN_MVS_SAVE_REASON_INVALID_ARGUMENT, 0u, 0u);
        return LF_INVALID_ARGUMENT;
    }
    const int aliasing =
        (detail != NULL &&
         gn_lf_range_overlaps(receipt, sizeof(*receipt), detail,
                              sizeof(*detail))) ||
        gn_lf_overlaps_provider(instance, receipt, sizeof(*receipt)) ||
        (detail != NULL &&
         gn_lf_overlaps_provider(instance, detail, sizeof(*detail)));
    if (aliasing) {
        gn_lf_set_save_detail(instance, GN_LF_OPERATION_SAVE_ACK, detail,
                              LF_INVALID_ARGUMENT,
                              GN_MVS_SAVE_REASON_INVALID_ARGUMENT, 0u, 0u);
        return LF_INVALID_ARGUMENT;
    }
    if (instance == NULL) {
        gn_lf_set_save_detail(instance, GN_LF_OPERATION_SAVE_ACK, detail,
                              LF_INVALID_ARGUMENT,
                              GN_MVS_SAVE_REASON_INVALID_ARGUMENT, 0u, 0u);
        return LF_INVALID_ARGUMENT;
    }
    /* The ack delegates every equality check to the native lineage: the exact
     * latest unconsumed receipt is the only accepted value, and only that
     * success clears dirty. The adapter copies the caller receipt field by
     * field and never invents or repairs a sequence. */
    gn_mvs_save_receipt_v1 native_receipt;
    memset(&native_receipt, 0, sizeof(native_receipt));
    native_receipt.size = receipt->size;
    native_receipt.reserved = receipt->reserved;
    memcpy(native_receipt.scope, receipt->scope,
           sizeof(native_receipt.scope));
    native_receipt.load_generation = receipt->load_generation;
    native_receipt.restore_branch = receipt->restore_branch;
    native_receipt.mutation_sequence = receipt->mutation_sequence;
    native_receipt.export_sequence = receipt->export_sequence;
    gn_mvs_save_detail_v1 native_detail;
    memset(&native_detail, 0, sizeof(native_detail));
    const gn_status native_status = gn_mvs_save_ack_v1(
        instance->native, &native_receipt, sizeof(native_receipt),
        &native_detail, sizeof(native_detail));
    if (native_status != GN_STATUS_OK) {
        const lf_status status =
            gn_lf_map_save_failure(native_status, &native_detail, 0u);
        gn_lf_set_save_detail(instance, GN_LF_OPERATION_SAVE_ACK, detail,
                              status, (uint32_t)native_detail.reason,
                              native_detail.field, native_detail.offset);
        return status;
    }
    gn_lf_set_save_detail(instance, GN_LF_OPERATION_SAVE_ACK, detail, LF_OK,
                          GN_MVS_SAVE_REASON_NONE, 0u, 0u);
    return LF_OK;
}

/* A caller detail record is optional: null must carry a zero size, and a
 * non-null record must be exactly the pinned type and naturally aligned. */
static int gn_lf_detail_args_valid(const gn_lf_error_detail *detail,
                                   size_t detail_size) {
    return (detail == NULL && detail_size == 0u) ||
           (detail != NULL && detail_size == sizeof(gn_lf_error_detail) &&
            (uintptr_t)detail % (uintptr_t)_Alignof(gn_lf_error_detail) == 0u);
}

/* Reject every alias among the caller's lifecycle records and the
 * provider-owned storage before the native transition. `owned` is the caller's
 * handle slot and is NULL for the unload route. */
static int gn_lf_lifecycle_overlaps(const lf_instance *instance,
                                    const void *owned,
                                    const gn_lf_lifecycle_result *out,
                                    const gn_lf_error_detail *detail) {
    if (gn_lf_overlaps_provider(instance, out, sizeof(*out))) return 1;
    if (detail != NULL &&
        gn_lf_overlaps_provider(instance, detail, sizeof(*detail)))
        return 1;
    if (owned != NULL) {
        if (gn_lf_overlaps_provider(instance, owned, sizeof(lf_instance *)))
            return 1;
        if (gn_lf_range_overlaps(owned, sizeof(lf_instance *), out,
                                 sizeof(*out)))
            return 1;
        if (detail != NULL &&
            gn_lf_range_overlaps(owned, sizeof(lf_instance *), detail,
                                 sizeof(*detail)))
            return 1;
    }
    if (detail != NULL &&
        gn_lf_range_overlaps(out, sizeof(*out), detail, sizeof(*detail)))
        return 1;
    return 0;
}

/* Map a native lifecycle failure through the save-reason table and write both
 * the provider and the optional caller detail. The caller's result record is
 * never written on a failure. */
static lf_status gn_lf_lifecycle_failure(lf_instance *instance,
                                         gn_lf_error_detail *detail,
                                         gn_status status,
                                         const gn_mvs_save_detail_v1 *native) {
    const lf_status mapped =
        native->reason == GN_MVS_SAVE_REASON_NONE
            ? gn_lf_map_native_status(status)
            : gn_lf_map_save_reason(native->reason, 0u);
    gn_lf_set_save_detail(instance, GN_LF_OPERATION_LIFECYCLE, detail, mapped,
                          (uint32_t)native->reason, native->field,
                          native->offset);
    return mapped;
}

GN_LF_API lf_status gn_lf_destroy_checked_v1(
    lf_instance **owned, gn_lf_lifecycle_policy policy,
    uint32_t host_work_resolved, gn_lf_lifecycle_result *out, size_t out_size,
    gn_lf_error_detail *detail, size_t detail_size) {
    /* `owned` must be the host's own handle slot (see the record-tag note
     * above). Validate the candidate pointer read from it and confirm it is a
     * live record before trusting or writing any field. */
    if (owned == NULL ||
        (uintptr_t)owned % (uintptr_t)_Alignof(lf_instance *) != 0u)
        return LF_INVALID_ARGUMENT;
    lf_instance *instance = *owned;
    if (instance == NULL ||
        (uintptr_t)instance % (uintptr_t)_Alignof(struct lf_instance) != 0u ||
        instance->record_tag != GN_LF_RECORD_TAG)
        return LF_INVALID_ARGUMENT;
    /* Validate the result record before reading its struct_size: the natural
     * alignment guard must precede the dereference so a misaligned `out` is
     * rejected without an unaligned load. */
    if (!gn_lf_detail_args_valid(detail, detail_size) || out == NULL ||
        (uintptr_t)out % (uintptr_t)_Alignof(gn_lf_lifecycle_result) != 0u ||
        out_size != sizeof(gn_lf_lifecycle_result) ||
        out->struct_size != sizeof(gn_lf_lifecycle_result) ||
        gn_lf_lifecycle_overlaps(instance, owned, out, detail)) {
        gn_lf_set_detail(instance, GN_LF_OPERATION_LIFECYCLE,
                         LF_INVALID_ARGUMENT,
                         GN_MVS_SAVE_REASON_INVALID_ARGUMENT, 0u, 0u);
        return LF_INVALID_ARGUMENT;
    }
    /* Local native records: a refusal leaves the caller result record and
     * every provider allocation untouched. */
    gn_instance *native = instance->native;
    gn_mvs_save_lifecycle_result_v1 native_result;
    gn_mvs_save_detail_v1 native_detail;
    memset(&native_result, 0, sizeof(native_result));
    memset(&native_detail, 0, sizeof(native_detail));
    const gn_status status = gn_destroy_checked_v1(
        &native, (gn_mvs_save_lifecycle_policy_v1)policy, host_work_resolved,
        &native_result, sizeof(native_result), &native_detail,
        sizeof(native_detail));
    if (status != GN_STATUS_OK)
        return gn_lf_lifecycle_failure(instance, detail, status,
                                       &native_detail);
    const uint32_t discarded_pending = native_result.discarded_pending;
    gn_lf_release_instance(instance);
    *owned = NULL;
    /* The caller record is written only after the native destroy and the
     * provider release both succeeded. */
    out->struct_size = (uint32_t)sizeof(gn_lf_lifecycle_result);
    out->discarded_pending = discarded_pending;
    return LF_OK;
}

GN_LF_API lf_status gn_lf_unload_checked_v1(
    lf_instance *instance, gn_lf_lifecycle_policy policy,
    uint32_t host_work_resolved, gn_lf_lifecycle_result *out, size_t out_size,
    gn_lf_error_detail *detail, size_t detail_size) {
    if (instance == NULL) return LF_INVALID_ARGUMENT;
    if (!gn_lf_detail_args_valid(detail, detail_size) || out == NULL ||
        (uintptr_t)out % (uintptr_t)_Alignof(gn_lf_lifecycle_result) != 0u ||
        out_size != sizeof(gn_lf_lifecycle_result) ||
        out->struct_size != sizeof(gn_lf_lifecycle_result) ||
        gn_lf_lifecycle_overlaps(instance, NULL, out, detail)) {
        gn_lf_set_detail(instance, GN_LF_OPERATION_LIFECYCLE,
                         LF_INVALID_ARGUMENT,
                         GN_MVS_SAVE_REASON_INVALID_ARGUMENT, 0u, 0u);
        return LF_INVALID_ARGUMENT;
    }
    gn_mvs_save_lifecycle_result_v1 native_result;
    gn_mvs_save_detail_v1 native_detail;
    memset(&native_result, 0, sizeof(native_result));
    memset(&native_detail, 0, sizeof(native_detail));
    const gn_status status = gn_unload_checked_v1(
        instance->native, (gn_mvs_save_lifecycle_policy_v1)policy,
        host_work_resolved, &native_result, sizeof(native_result),
        &native_detail, sizeof(native_detail));
    if (status != GN_STATUS_OK)
        return gn_lf_lifecycle_failure(instance, detail, status,
                                       &native_detail);
    const uint32_t discarded_pending = native_result.discarded_pending;
    /* A successful unload clears every provider field that describes the
     * loaded image and starts a fresh guest generation. The RGB24 staging span
     * and the media mirror stay allocated for the instance lifetime. */
    instance->loaded = 0u;
    instance->configuration = 0u;
    instance->held_input_mask = 0u;
    instance->cumulative_units = 0u;
    instance->cumulative_core_ticks = 0u;
    instance->core_ticks_valid = 0u;
    instance->audio_capacity_frames = 0u;
    instance->save_scope_valid = 0u;
    instance->guest_generation = 1u;
    instance->media_mirror_valid = 0u;
    memset(&instance->last_detail, 0, sizeof(instance->last_detail));
    out->struct_size = (uint32_t)sizeof(gn_lf_lifecycle_result);
    out->discarded_pending = discarded_pending;
    return LF_OK;
}

#if defined(GLUEYNEO_SDK_TEST_HOOKS)
gn_instance *gn_lf_test_native_instance(const lf_instance *instance) {
    return instance == NULL ? NULL : instance->native;
}

gn_lf_error_detail gn_lf_test_last_detail(const lf_instance *instance) {
    gn_lf_error_detail detail;
    memset(&detail, 0, sizeof(detail));
    if (instance != NULL) detail = instance->last_detail;
    return detail;
}

lf_status gn_lf_test_map_native_status(gn_status status) {
    return gn_lf_map_native_status(status);
}

lf_status gn_lf_test_map_state_reason(gn_state_reason reason) {
    return gn_lf_map_state_reason(reason);
}

lf_status gn_lf_test_map_save_reason(gn_mvs_save_reason reason,
                                     uint32_t caller_capacity) {
    return gn_lf_map_save_reason(reason, caller_capacity);
}
#endif
