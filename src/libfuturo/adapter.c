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

/* Private gn_lf_error_detail.operation value for the two-span load. The
 * installed header reserves the field but does not define values yet. */
#define GN_LF_OPERATION_LOAD_MULTI UINT32_C(1)

/* Private pre-archive rejection reasons reported through
 * gn_lf_error_detail.reason for the two-span load. */
enum {
    GN_LF_DETAIL_REASON_ARGUMENT = 1,
    GN_LF_DETAIL_REASON_SPAN_SET = 2
};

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
    instance->allocate = allocate;
    instance->deallocate = deallocate;
    instance->allocator_context = allocator_context;
    *out = instance;
    return LF_OK;
}

GN_LF_API lf_status gn_lf_destroy(lf_instance **owned) {
    if (owned == NULL || *owned == NULL) return LF_INVALID_ARGUMENT;
    lf_instance *instance = *owned;
    gn_instance *native = instance->native;
    lf_deallocate_fn deallocate = instance->deallocate;
    void *allocator_context = instance->allocator_context;
    gn_destroy(native);
    deallocate(allocator_context, instance);
    *owned = NULL;
    return LF_OK;
}

GN_LF_API lf_status gn_lf_get_profile(const char *profile_id,
                                      const char *configuration_id,
                                      lf_profile *out) {
    if (out == NULL || out->struct_size != sizeof(lf_profile)) {
        return LF_INVALID_ARGUMENT;
    }
    if (!gn_lf_selector_valid(profile_id, GN_LF_PROFILE_ID) ||
        !gn_lf_selector_valid(configuration_id, GN_LF_CONFIGURATION_ID)) {
        return LF_INVALID_ARGUMENT;
    }
    out->struct_size = sizeof(lf_profile);
    out->profile_id = GN_LF_PROFILE_ID;
    out->core_id = "glueyneo";
    out->build_id = GLUEYNEO_SOURCE_REVISION;
    out->api_revision = 1u;
    out->behavior_revision = 1u;
    out->input_mask = UINT32_C(0x000FFFFF);
    out->max_work_units = 1u;
    out->max_guest_units = 1u;
    out->atomic_quantum_units = 1u;
    out->max_overshoot_units = 0u;
    out->time_unit = LF_TIME_FRAME;
    out->input_sampling = LF_INPUT_AT_ADVANCE_START;
    out->video_format = (lf_video_format)GN_LF_VIDEO_XRGB8888;
    out->audio_encoding = LF_AUDIO_S16_NATIVE;
    out->audio_layout = LF_AUDIO_INTERLEAVED;
    out->video_width = 320u;
    out->video_height = 224u;
    out->video_bytes_per_pixel = 4u;
    out->audio_rate_numerator = 48000u;
    out->audio_rate_denominator = 1u;
    out->audio_channels = 2u;
    out->min_video_stride_bytes = (size_t)1280u;
    out->max_audio_samples_per_call = (size_t)1624u;
    out->media_extent_bytes = (size_t)65632u;
    out->max_content_bytes = (size_t)73400320u;
    out->effective_configuration_id = GN_LF_CONFIGURATION_ID;
    out->frame_rate_numerator = 15625u;
    out->frame_rate_denominator = 264u;
    return LF_OK;
}

GN_LF_API lf_status gn_lf_get_capability(const char *profile_id,
                                         const char *configuration_id,
                                         lf_capability capability,
                                         uint32_t *supported) {
    if (!gn_lf_selector_valid(profile_id, GN_LF_PROFILE_ID) ||
        !gn_lf_selector_valid(configuration_id, GN_LF_CONFIGURATION_ID) ||
        supported == NULL) {
        return LF_INVALID_ARGUMENT;
    }
    if (capability < LF_CAP_LOGICAL_INPUT ||
        capability > LF_CAP_CONCURRENT_USE) {
        return LF_INVALID_ARGUMENT;
    }
    /* Phase 17 implements lifecycle and queries only. Every play, snapshot,
     * media-copy and concurrent-use capability is reported unsupported. */
    *supported = 0u;
    return LF_OK;
}

GN_LF_API lf_status gn_lf_get_snapshot_size(lf_instance *instance,
                                            size_t *required_bytes) {
    (void)instance;
    (void)required_bytes;
    return LF_UNSUPPORTED;
}

GN_LF_API lf_status gn_lf_capture_snapshot(lf_instance *instance,
                                           uint8_t *destination,
                                           size_t capacity_bytes) {
    (void)instance;
    (void)destination;
    (void)capacity_bytes;
    return LF_UNSUPPORTED;
}

GN_LF_API lf_status gn_lf_restore_snapshot(lf_instance *instance,
                                           const uint8_t *source,
                                           size_t extent_bytes) {
    (void)instance;
    (void)source;
    (void)extent_bytes;
    return LF_UNSUPPORTED;
}

GN_LF_API lf_status gn_lf_set_input(lf_instance *instance,
                                    const lf_input *input) {
    (void)instance;
    (void)input;
    return LF_UNSUPPORTED;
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

static lf_status gn_lf_map_native_status(gn_status status) {
    switch (status) {
        case GN_STATUS_OK:
            return LF_OK;
        case GN_STATUS_OUT_OF_MEMORY:
            return LF_RESOURCE_EXHAUSTED;
        case GN_STATUS_INVALID_MEDIA:
            return LF_LIMIT_EXCEEDED;
        case GN_STATUS_UNSUPPORTED_PROFILE:
            return LF_UNSUPPORTED;
        case GN_STATUS_INVALID_ARGUMENT:
        case GN_STATUS_INVALID_STATE:
        case GN_STATUS_CPU_FAILURE:
        default:
            return LF_INVALID_ARGUMENT;
    }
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
    if (instance == NULL || request == NULL || out == NULL)
        return LF_INVALID_ARGUMENT;
    if (request->struct_size != sizeof(lf_load_request) ||
        out->struct_size != sizeof(lf_load_result))
        return LF_INVALID_ARGUMENT;
    if (request->content_data == NULL || request->content_size_bytes == 0u)
        return LF_INVALID_ARGUMENT;
    if (!gn_lf_selector_valid(request->configuration_id,
                              GN_LF_CONFIGURATION_ID))
        return LF_INVALID_ARGUMENT;

    /* The shared parser owns every GNMV check, including the media limit plus
     * the fixed header/record overhead. The adapter adds no second size check. */
    gn_mvs_manifest_v3 manifest;
    gn_mvs_bundle_reason reason = GN_MVS_BUNDLE_REASON_NONE;
    const gn_status parsed = gn_mvs_bundle_parse(
        (const uint8_t *)request->content_data, request->content_size_bytes,
        &manifest, &reason);
    if (parsed != GN_STATUS_OK) return gn_lf_map_bundle_reason(reason);
    if (manifest.version != GN_MVS_MANIFEST_VERSION_ZOOM) return LF_UNSUPPORTED;

    /* Local native records keep the caller's result untouched until the
     * checked loader has committed a fully validated candidate image. */
    gn_mvs_save_lifecycle_result_v1 lifecycle;
    gn_mvs_save_detail_v1 detail;
    memset(&lifecycle, 0, sizeof(lifecycle));
    memset(&detail, 0, sizeof(detail));
    const gn_status loaded = gn_load_mvs_v3_checked_v1(
        instance->native, &manifest, GN_MVS_SAVE_LIFECYCLE_REQUIRE_RESOLVED,
        1u, &lifecycle, sizeof(lifecycle), &detail, sizeof(detail));
    if (loaded != GN_STATUS_OK) return gn_lf_map_native_status(loaded);

    out->loaded = 1u;
    out->content_size_bytes = request->content_size_bytes;
    out->effective_configuration_id = GN_LF_CONFIGURATION_ID;
    return LF_OK;
}

GN_LF_API lf_status gn_lf_advance(lf_instance *instance,
                                  const lf_run_request *request,
                                  lf_run_result *out) {
    (void)instance;
    (void)request;
    (void)out;
    return LF_UNSUPPORTED;
}

GN_LF_API lf_status gn_lf_copy_media(lf_instance *instance,
                                     uint8_t *destination,
                                     size_t capacity_bytes,
                                     lf_media_info *out) {
    (void)instance;
    (void)destination;
    (void)capacity_bytes;
    (void)out;
    return LF_UNSUPPORTED;
}

GN_LF_API lf_status gn_lf_import_media(lf_instance *instance,
                                       const char *identity,
                                       const uint8_t *source,
                                       size_t extent_bytes) {
    (void)instance;
    (void)identity;
    (void)source;
    (void)extent_bytes;
    return LF_UNSUPPORTED;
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
    out->version = 0u;
    out->supported = 0u;
    /* Only the two-span BIOS load extension is implemented in Phase 17. */
    if (extension_id == (uint32_t)GN_LF_EXTENSION_BIOS_MULTI_SPAN_LOAD) {
        out->version = 1u;
        out->supported = 1u;
    }
    return LF_OK;
}

static void gn_lf_set_load_multi_detail(gn_lf_error_detail *detail,
                                        lf_status status, uint32_t reason) {
    if (detail == NULL) return;
    detail->struct_size = (uint32_t)sizeof(gn_lf_error_detail);
    detail->operation = GN_LF_OPERATION_LOAD_MULTI;
    detail->status = status;
    detail->reason = reason;
    detail->field = 0u;
    detail->offset = 0u;
}

GN_LF_API lf_status gn_lf_load_multi(lf_instance *instance,
                                     const gn_lf_load_request_v2 *request,
                                     lf_load_result *out,
                                     gn_lf_error_detail *detail,
                                     size_t detail_size) {
    /* A supplied detail record must be exactly the pinned ABI size; a null
     * record must carry a zero size. Never write an untrusted extent. */
    if ((detail == NULL && detail_size != 0u) ||
        (detail != NULL && detail_size != sizeof(gn_lf_error_detail)))
        return LF_INVALID_ARGUMENT;

    if (instance == NULL || request == NULL || out == NULL) {
        gn_lf_set_load_multi_detail(detail, LF_INVALID_ARGUMENT,
                                    GN_LF_DETAIL_REASON_ARGUMENT);
        return LF_INVALID_ARGUMENT;
    }

    /* Validate the declared extents before reading any field beyond them. A
     * record whose struct_size stops before the `spans` offset must be
     * rejected by this check, never by dereferencing the truncated record. */
    if (request->struct_size != sizeof(gn_lf_load_request_v2) ||
        out->struct_size != sizeof(lf_load_result)) {
        gn_lf_set_load_multi_detail(detail, LF_INVALID_ARGUMENT,
                                    GN_LF_DETAIL_REASON_ARGUMENT);
        return LF_INVALID_ARGUMENT;
    }

    if (request->spans == NULL ||
        !gn_lf_selector_valid(request->configuration_id,
                              GN_LF_CONFIGURATION_ID)) {
        gn_lf_set_load_multi_detail(detail, LF_INVALID_ARGUMENT,
                                    GN_LF_DETAIL_REASON_ARGUMENT);
        return LF_INVALID_ARGUMENT;
    }

    /* Exactly one BIOS span and one PROGRAM span are required. A different
     * count is a structurally valid but unsupported span set, so it is
     * rejected before any span record is read. */
    if (request->span_count != 2u) {
        gn_lf_set_load_multi_detail(detail, LF_UNSUPPORTED,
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
            gn_lf_set_load_multi_detail(detail, LF_INVALID_ARGUMENT,
                                        GN_LF_DETAIL_REASON_ARGUMENT);
            return LF_INVALID_ARGUMENT;
        }
        seen_roles |= UINT32_C(1) << role;
        if (span->role == GN_LF_REGION_BIOS) bios_span = span;
        if (span->role == GN_LF_REGION_PROGRAM) program_span = span;
    }
    if (bios_span == NULL || program_span == NULL) {
        gn_lf_set_load_multi_detail(detail, LF_UNSUPPORTED,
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
        gn_lf_set_load_multi_detail(detail, status, (uint32_t)archive_status);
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
        gn_lf_set_load_multi_detail(detail, status, (uint32_t)reason);
        return status;
    }
    if (manifest.version != GN_MVS_MANIFEST_VERSION_ZOOM) {
        gn_mvs_archive_result_dispose(&normalized);
        gn_lf_set_load_multi_detail(
            detail, LF_UNSUPPORTED,
            (uint32_t)GN_MVS_BUNDLE_REASON_UNSUPPORTED_PROFILE);
        return LF_UNSUPPORTED;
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
        const lf_status status = gn_lf_map_native_status(loaded);
        const uint32_t native_reason = (uint32_t)native_detail.reason;
        gn_mvs_archive_result_dispose(&normalized);
        gn_lf_set_load_multi_detail(detail, status, native_reason);
        return status;
    }

    out->loaded = 1u;
    out->content_size_bytes = normalized.size;
    out->effective_configuration_id = GN_LF_CONFIGURATION_ID;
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
    (void)instance;
    (void)destination;
    (void)capacity_bytes;
    (void)extent_bytes;
    (void)receipt;
    (void)receipt_size;
    (void)detail;
    (void)detail_size;
    return LF_UNSUPPORTED;
}

GN_LF_API lf_status gn_lf_save_import_baseline_v1(
    lf_instance *instance, const void *source, size_t extent_bytes,
    gn_lf_error_detail *detail, size_t detail_size) {
    (void)instance;
    (void)source;
    (void)extent_bytes;
    (void)detail;
    (void)detail_size;
    return LF_UNSUPPORTED;
}

GN_LF_API lf_status gn_lf_save_ack_v1(lf_instance *instance,
                                      const gn_lf_save_receipt *receipt,
                                      size_t receipt_size,
                                      gn_lf_error_detail *detail,
                                      size_t detail_size) {
    (void)instance;
    (void)receipt;
    (void)receipt_size;
    (void)detail;
    (void)detail_size;
    return LF_UNSUPPORTED;
}

GN_LF_API lf_status gn_lf_destroy_checked_v1(
    lf_instance **owned, gn_lf_lifecycle_policy policy,
    uint32_t host_work_resolved, gn_lf_lifecycle_result *out, size_t out_size,
    gn_lf_error_detail *detail, size_t detail_size) {
    (void)owned;
    (void)policy;
    (void)host_work_resolved;
    (void)out;
    (void)out_size;
    (void)detail;
    (void)detail_size;
    return LF_UNSUPPORTED;
}

GN_LF_API lf_status gn_lf_unload_checked_v1(
    lf_instance *instance, gn_lf_lifecycle_policy policy,
    uint32_t host_work_resolved, gn_lf_lifecycle_result *out, size_t out_size,
    gn_lf_error_detail *detail, size_t detail_size) {
    (void)instance;
    (void)policy;
    (void)host_work_resolved;
    (void)out;
    (void)out_size;
    (void)detail;
    (void)detail_size;
    return LF_UNSUPPORTED;
}

#if defined(GLUEYNEO_SDK_TEST_HOOKS)
gn_instance *gn_lf_test_native_instance(const lf_instance *instance) {
    return instance == NULL ? NULL : instance->native;
}
#endif
