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

GN_LF_API lf_status gn_lf_load(lf_instance *instance,
                               const lf_load_request *request,
                               lf_load_result *out) {
    (void)instance;
    (void)request;
    (void)out;
    return LF_UNSUPPORTED;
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

GN_LF_API lf_status gn_lf_load_multi(lf_instance *instance,
                                     const gn_lf_load_request_v2 *request,
                                     lf_load_result *out,
                                     gn_lf_error_detail *detail,
                                     size_t detail_size) {
    (void)instance;
    (void)request;
    (void)out;
    (void)detail;
    (void)detail_size;
    return LF_UNSUPPORTED;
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
