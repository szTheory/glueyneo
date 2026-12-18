/* SPDX-License-Identifier: MIT */
#include "glueyneo/gn_lf.h"
#include "test_support.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#ifndef GLUEYNEO_SOURCE_REVISION
#define GLUEYNEO_SOURCE_REVISION "unknown"
#endif
#ifndef GLUEYNEO_CONFIGURATION
#define GLUEYNEO_CONFIGURATION "unspecified"
#endif
#ifndef GLUEYNEO_COMPILER_ID
#define GLUEYNEO_COMPILER_ID "unknown"
#endif
#ifndef GLUEYNEO_COMPILER_VERSION
#define GLUEYNEO_COMPILER_VERSION "unknown"
#endif

void setUp(void) {}
void tearDown(void) {}

static void provider_lifecycle(void) {
    SDK_CASE("libfuturo.lifecycle.create-destroy");
    lf_instance *first = NULL;
    lf_instance *second = NULL;
    SDK_CHECK_STATUS("libfuturo.lifecycle.create-null-options", LF_OK,
                     gn_lf_create("glueyneo-mvs-v1", NULL, &first));
    SDK_CHECK_TRUE("libfuturo.lifecycle.first-non-null", first != NULL);
    SDK_CHECK_STATUS("libfuturo.lifecycle.create-second", LF_OK,
                     gn_lf_create("glueyneo-mvs-v1", NULL, &second));
    SDK_CHECK_TRUE("libfuturo.lifecycle.second-non-null", second != NULL);
    SDK_CHECK_TRUE("libfuturo.lifecycle.distinct-handles", first != second);
    SDK_CHECK_STATUS("libfuturo.lifecycle.destroy-first", LF_OK,
                     gn_lf_destroy(&first));
    SDK_CHECK_TRUE("libfuturo.lifecycle.first-cleared", first == NULL);
    SDK_CHECK_TRUE("libfuturo.lifecycle.second-survives", second != NULL);
    SDK_CHECK_STATUS("libfuturo.lifecycle.destroy-second", LF_OK,
                     gn_lf_destroy(&second));
    SDK_CHECK_TRUE("libfuturo.lifecycle.second-cleared", second == NULL);
    SDK_CHECK_STATUS("libfuturo.lifecycle.destroy-null-owned",
                     LF_INVALID_ARGUMENT, gn_lf_destroy(NULL));
    SDK_CHECK_STATUS("libfuturo.lifecycle.destroy-null-handle",
                     LF_INVALID_ARGUMENT, gn_lf_destroy(&first));
    SDK_CHECK_STATUS("libfuturo.lifecycle.create-null-profile",
                     LF_INVALID_ARGUMENT,
                     gn_lf_create(NULL, NULL, &first));
    SDK_CHECK_TRUE("libfuturo.lifecycle.null-profile-cleared", first == NULL);
    SDK_CHECK_STATUS("libfuturo.lifecycle.create-unknown-profile",
                     LF_INVALID_ARGUMENT,
                     gn_lf_create("glueyneo-mvs-v2", NULL, &first));
    SDK_CHECK_STATUS("libfuturo.lifecycle.create-null-out",
                     LF_INVALID_ARGUMENT,
                     gn_lf_create("glueyneo-mvs-v1", NULL, NULL));
}

static void provider_profile(void) {
    SDK_CASE("libfuturo.profile.frozen");
    lf_profile profile;
    memset(&profile, 0, sizeof(profile));
    profile.struct_size = sizeof(profile);
    SDK_CHECK_STATUS("libfuturo.profile.query", LF_OK,
                     gn_lf_get_profile(NULL, NULL, &profile));
    SDK_CHECK_TRUE("libfuturo.profile.profile-id",
                   strcmp(profile.profile_id, "glueyneo-mvs-v1") == 0);
    SDK_CHECK_TRUE("libfuturo.profile.core-id",
                   strcmp(profile.core_id, "glueyneo") == 0);
    SDK_CHECK_TRUE("libfuturo.profile.build-id",
                   strcmp(profile.build_id, GLUEYNEO_SOURCE_REVISION) == 0);
    SDK_CHECK_U64("libfuturo.profile.struct-size", sizeof(lf_profile),
                  profile.struct_size);
    SDK_CHECK_U64("libfuturo.profile.api-revision", 1u, profile.api_revision);
    SDK_CHECK_U64("libfuturo.profile.behavior-revision", 1u,
                  profile.behavior_revision);
    SDK_CHECK_U64("libfuturo.profile.input-mask", UINT32_C(0x000FFFFF),
                  profile.input_mask);
    SDK_CHECK_U64("libfuturo.profile.max-work-units", 1u,
                  profile.max_work_units);
    SDK_CHECK_U64("libfuturo.profile.max-guest-units", UINT32_MAX,
                  profile.max_guest_units);
    SDK_CHECK_U64("libfuturo.profile.atomic-quantum-units", 1u,
                  profile.atomic_quantum_units);
    SDK_CHECK_U64("libfuturo.profile.max-overshoot-units", 0u,
                  profile.max_overshoot_units);
    SDK_CHECK_U64("libfuturo.profile.time-unit", LF_TIME_FRAME,
                  profile.time_unit);
    SDK_CHECK_U64("libfuturo.profile.input-sampling",
                  LF_INPUT_AT_ADVANCE_START, profile.input_sampling);
    SDK_CHECK_U64("libfuturo.profile.video-format", GN_LF_VIDEO_XRGB8888,
                  profile.video_format);
    SDK_CHECK_U64("libfuturo.profile.audio-encoding",
                  LF_AUDIO_S16_NATIVE, profile.audio_encoding);
    SDK_CHECK_U64("libfuturo.profile.audio-layout", LF_AUDIO_INTERLEAVED,
                  profile.audio_layout);
    SDK_CHECK_U64("libfuturo.profile.video-width", 320u, profile.video_width);
    SDK_CHECK_U64("libfuturo.profile.video-height", 224u, profile.video_height);
    SDK_CHECK_U64("libfuturo.profile.video-bytes-per-pixel", 4u,
                  profile.video_bytes_per_pixel);
    SDK_CHECK_U64("libfuturo.profile.audio-rate-numerator", 48000u,
                  profile.audio_rate_numerator);
    SDK_CHECK_U64("libfuturo.profile.audio-rate-denominator", 1u,
                  profile.audio_rate_denominator);
    SDK_CHECK_U64("libfuturo.profile.audio-channels", 2u,
                  profile.audio_channels);
    SDK_CHECK_U64("libfuturo.profile.min-video-stride-bytes", 1280u,
                  profile.min_video_stride_bytes);
    SDK_CHECK_U64("libfuturo.profile.max-audio-samples-per-call", 1624u,
                  profile.max_audio_samples_per_call);
    SDK_CHECK_U64("libfuturo.profile.media-extent-bytes", 65632u,
                  profile.media_extent_bytes);
    SDK_CHECK_U64("libfuturo.profile.max-content-bytes", 73400320u,
                  profile.max_content_bytes);
    SDK_CHECK_TRUE("libfuturo.profile.effective-configuration-id",
                   strcmp(profile.effective_configuration_id,
                          "glueyneo-mvs-v1") == 0);
    SDK_CHECK_U64("libfuturo.profile.frame-rate-numerator", 15625u,
                  profile.frame_rate_numerator);
    SDK_CHECK_U64("libfuturo.profile.frame-rate-denominator", 264u,
                  profile.frame_rate_denominator);

    /* The opt-in RGB24 configuration reports its own video format, pixel size
     * and minimum stride while sharing every other profile value. */
    lf_profile rgb24;
    memset(&rgb24, 0, sizeof(rgb24));
    rgb24.struct_size = sizeof(rgb24);
    SDK_CHECK_STATUS("libfuturo.profile.rgb24-query", LF_OK,
                     gn_lf_get_profile(NULL, "glueyneo-mvs-v1-rgb24",
                                       &rgb24));
    SDK_CHECK_U64("libfuturo.profile.rgb24-video-format", LF_VIDEO_RGB24,
                  rgb24.video_format);
    SDK_CHECK_U64("libfuturo.profile.rgb24-video-bytes-per-pixel", 3u,
                  rgb24.video_bytes_per_pixel);
    SDK_CHECK_U64("libfuturo.profile.rgb24-min-video-stride-bytes", 960u,
                  rgb24.min_video_stride_bytes);
    SDK_CHECK_U64("libfuturo.profile.rgb24-max-guest-units", UINT32_MAX,
                  rgb24.max_guest_units);
    SDK_CHECK_TRUE("libfuturo.profile.rgb24-effective-configuration-id",
                   rgb24.effective_configuration_id != NULL &&
                       strcmp(rgb24.effective_configuration_id,
                              "glueyneo-mvs-v1-rgb24") == 0);

    profile.struct_size = sizeof(profile);
    SDK_CHECK_STATUS("libfuturo.profile.exact-selectors", LF_OK,
                     gn_lf_get_profile("glueyneo-mvs-v1",
                                       "glueyneo-mvs-v1", &profile));
    SDK_CHECK_STATUS("libfuturo.profile.unknown-profile",
                     LF_INVALID_ARGUMENT,
                     gn_lf_get_profile("glueyneo-mvs-v2", NULL, &profile));
    SDK_CHECK_STATUS("libfuturo.profile.unknown-configuration",
                     LF_INVALID_ARGUMENT,
                     gn_lf_get_profile(NULL, "glueyneo-mvs-v2", &profile));
    SDK_CHECK_STATUS("libfuturo.profile.null-out", LF_INVALID_ARGUMENT,
                     gn_lf_get_profile(NULL, NULL, NULL));
    profile.struct_size = sizeof(profile) - 1u;
    SDK_CHECK_STATUS("libfuturo.profile.wrong-struct-size",
                     LF_INVALID_ARGUMENT,
                     gn_lf_get_profile(NULL, NULL, &profile));
}

static void provider_queries(void) {
    /* Phase 19 advertises the play path plus snapshots and media copy. */
    static const uint32_t expected_capabilities[8] = {
        1u, 1u, 1u, 1u, /* input, bounded execution, software video, audio */
        1u, 1u, 0u, 0u  /* media copy, snapshot, hardware video, concurrent */
    };
    static const uint32_t expected_extensions[8] = {
        1u, 0u, 0u, 1u, 1u, 1u, 0u, 1u
        /* multi-span, multi-region, input ports, cadence, XRGB8888,
         * save topology, error detail, lifecycle policy */
    };

    SDK_CASE("libfuturo.capability.phase19");
    for (int capability = 1; capability <= 8; ++capability) {
        uint32_t supported = 2u;
        uint32_t rgb24_supported = 2u;
        SDK_CHECK_STATUS("libfuturo.capability.query", LF_OK,
                         gn_lf_get_capability(NULL, NULL,
                                              (lf_capability)capability,
                                              &supported));
        SDK_CHECK_U64("libfuturo.capability.supported",
                      expected_capabilities[capability - 1], supported);
        SDK_CHECK_STATUS("libfuturo.capability.rgb24-query", LF_OK,
                         gn_lf_get_capability(NULL, "glueyneo-mvs-v1-rgb24",
                                              (lf_capability)capability,
                                              &rgb24_supported));
        SDK_CHECK_U64("libfuturo.capability.configurations-agree",
                      supported, rgb24_supported);
    }
    uint32_t supported = 1u;
    SDK_CHECK_STATUS("libfuturo.capability.below-range",
                     LF_INVALID_ARGUMENT,
                     gn_lf_get_capability(NULL, NULL, (lf_capability)0,
                                          &supported));
    SDK_CHECK_STATUS("libfuturo.capability.above-range",
                     LF_INVALID_ARGUMENT,
                     gn_lf_get_capability(NULL, NULL, (lf_capability)9,
                                          &supported));
    SDK_CHECK_STATUS("libfuturo.capability.null-supported",
                     LF_INVALID_ARGUMENT,
                     gn_lf_get_capability(NULL, NULL, LF_CAP_LOGICAL_INPUT,
                                          NULL));
    SDK_CHECK_STATUS("libfuturo.capability.unknown-profile",
                     LF_INVALID_ARGUMENT,
                     gn_lf_get_capability("glueyneo-mvs-v2", NULL,
                                          LF_CAP_LOGICAL_INPUT, &supported));
    SDK_CHECK_STATUS("libfuturo.capability.unknown-configuration",
                     LF_INVALID_ARGUMENT,
                     gn_lf_get_capability(NULL, "glueyneo-mvs-v2",
                                          LF_CAP_LOGICAL_INPUT, &supported));

    SDK_CASE("libfuturo.extension.phase19");
    for (uint32_t id = 1u; id <= 8u; ++id) {
        gn_lf_extension_info info;
        memset(&info, 0, sizeof(info));
        SDK_CHECK_STATUS("libfuturo.extension.query", LF_OK,
                         gn_lf_extension_query(id, &info, sizeof(info)));
        SDK_CHECK_U64("libfuturo.extension.struct-size",
                      sizeof(gn_lf_extension_info), info.struct_size);
        SDK_CHECK_U64("libfuturo.extension.id", id, info.extension_id);
        SDK_CHECK_U64("libfuturo.extension.version",
                      expected_extensions[id - 1u], info.version);
        SDK_CHECK_U64("libfuturo.extension.supported",
                      expected_extensions[id - 1u], info.supported);
    }
    gn_lf_extension_info info;
    memset(&info, 0, sizeof(info));
    SDK_CHECK_STATUS("libfuturo.extension.below-range", LF_INVALID_ARGUMENT,
                     gn_lf_extension_query(0u, &info, sizeof(info)));
    SDK_CHECK_STATUS("libfuturo.extension.above-range", LF_INVALID_ARGUMENT,
                     gn_lf_extension_query(9u, &info, sizeof(info)));
    SDK_CHECK_STATUS("libfuturo.extension.null-out", LF_INVALID_ARGUMENT,
                     gn_lf_extension_query(1u, NULL, sizeof(info)));
    SDK_CHECK_STATUS("libfuturo.extension.wrong-size", LF_INVALID_ARGUMENT,
                     gn_lf_extension_query(1u, &info, sizeof(info) - 1u));
}

typedef struct {
    size_t allocations;
    size_t deallocations;
    void *last_allocation;
    int fail;
    int misalign;
} provider_allocator;

static void *provider_test_allocate(void *context, size_t bytes) {
    provider_allocator *allocator = (provider_allocator *)context;
    ++allocator->allocations;
    if (allocator->fail != 0) return NULL;
    unsigned char *base = (unsigned char *)malloc(bytes + 16u);
    if (base == NULL) return NULL;
    allocator->last_allocation = base;
    if (allocator->misalign != 0) return base + 1;
    return base;
}

static void provider_test_deallocate(void *context, void *allocation) {
    provider_allocator *allocator = (provider_allocator *)context;
    ++allocator->deallocations;
    if (allocation == NULL) return;
    if (allocator->misalign != 0) {
        free(allocator->last_allocation);
        allocator->last_allocation = NULL;
        return;
    }
    free(allocation);
}

static void provider_allocator_contract(void) {
    SDK_CASE("libfuturo.allocator.host-callbacks");
    provider_allocator counting;
    memset(&counting, 0, sizeof(counting));
    lf_create_options options = {
        sizeof(lf_create_options),
        provider_test_allocate,
        provider_test_deallocate,
        &counting,
    };
    lf_instance *instance = NULL;
    SDK_CHECK_STATUS("libfuturo.allocator.create", LF_OK,
                     gn_lf_create("glueyneo-mvs-v1", &options, &instance));
    SDK_CHECK_TRUE("libfuturo.allocator.instance", instance != NULL);
    SDK_CHECK_U64("libfuturo.allocator.allocate-count", 1u,
                  counting.allocations);
    SDK_CHECK_U64("libfuturo.allocator.deallocate-before-destroy", 0u,
                  counting.deallocations);
    SDK_CHECK_STATUS("libfuturo.allocator.destroy", LF_OK,
                     gn_lf_destroy(&instance));
    SDK_CHECK_U64("libfuturo.allocator.deallocate-count", 1u,
                  counting.deallocations);

    SDK_CASE("libfuturo.allocator.rejections");
    lf_create_options half_allocate = {
        sizeof(lf_create_options), provider_test_allocate, NULL, NULL,
    };
    lf_instance *rejected = NULL;
    SDK_CHECK_STATUS("libfuturo.allocator.half-allocate",
                     LF_INVALID_ARGUMENT,
                     gn_lf_create("glueyneo-mvs-v1", &half_allocate,
                                  &rejected));
    SDK_CHECK_TRUE("libfuturo.allocator.half-allocate-cleared",
                   rejected == NULL);
    lf_create_options half_deallocate = {
        sizeof(lf_create_options), NULL, provider_test_deallocate, NULL,
    };
    SDK_CHECK_STATUS("libfuturo.allocator.half-deallocate",
                     LF_INVALID_ARGUMENT,
                     gn_lf_create("glueyneo-mvs-v1", &half_deallocate,
                                  &rejected));
    lf_create_options wrong_size = {
        sizeof(lf_create_options) - 1u, NULL, NULL, NULL,
    };
    SDK_CHECK_STATUS("libfuturo.allocator.wrong-options-size",
                     LF_INVALID_ARGUMENT,
                     gn_lf_create("glueyneo-mvs-v1", &wrong_size, &rejected));

    provider_allocator misaligned;
    memset(&misaligned, 0, sizeof(misaligned));
    misaligned.misalign = 1;
    lf_create_options misaligned_options = {
        sizeof(lf_create_options),
        provider_test_allocate,
        provider_test_deallocate,
        &misaligned,
    };
    SDK_CHECK_STATUS("libfuturo.allocator.misaligned", LF_INVALID_ARGUMENT,
                     gn_lf_create("glueyneo-mvs-v1", &misaligned_options,
                                  &rejected));
    SDK_CHECK_TRUE("libfuturo.allocator.misaligned-cleared",
                   rejected == NULL);
    SDK_CHECK_U64("libfuturo.allocator.misaligned-allocated", 1u,
                  misaligned.allocations);
    SDK_CHECK_U64("libfuturo.allocator.misaligned-released", 1u,
                  misaligned.deallocations);

    provider_allocator failing;
    memset(&failing, 0, sizeof(failing));
    failing.fail = 1;
    lf_create_options failing_options = {
        sizeof(lf_create_options),
        provider_test_allocate,
        provider_test_deallocate,
        &failing,
    };
    SDK_CHECK_STATUS("libfuturo.allocator.exhausted", LF_RESOURCE_EXHAUSTED,
                     gn_lf_create("glueyneo-mvs-v1", &failing_options,
                                  &rejected));
    SDK_CHECK_TRUE("libfuturo.allocator.exhausted-cleared", rejected == NULL);
    SDK_CHECK_U64("libfuturo.allocator.exhausted-allocated", 1u,
                  failing.allocations);
    SDK_CHECK_U64("libfuturo.allocator.exhausted-released", 0u,
                  failing.deallocations);
}

static void provider_stubs(void) {
    SDK_CASE("libfuturo.stubs.unsupported");
    lf_instance *instance = NULL;
    SDK_CHECK_STATUS("libfuturo.stubs.create", LF_OK,
                     gn_lf_create("glueyneo-mvs-v1", NULL, &instance));

    size_t required_bytes = 0u;
    uint8_t byte = 0u;
    lf_input input;
    memset(&input, 0, sizeof(input));
    lf_load_request load_request;
    memset(&load_request, 0, sizeof(load_request));
    lf_load_result load_result;
    memset(&load_result, 0, sizeof(load_result));
    lf_run_request run_request;
    memset(&run_request, 0, sizeof(run_request));
    lf_run_result run_result;
    memset(&run_result, 0, sizeof(run_result));
    lf_media_info media_info;
    memset(&media_info, 0, sizeof(media_info));
    gn_lf_load_request_v2 multi_request;
    memset(&multi_request, 0, sizeof(multi_request));
    gn_lf_save_receipt receipt;
    memset(&receipt, 0, sizeof(receipt));
    gn_lf_error_detail detail;
    memset(&detail, 0, sizeof(detail));
    gn_lf_lifecycle_result lifecycle;
    memset(&lifecycle, 0, sizeof(lifecycle));

    SDK_CHECK_STATUS("libfuturo.stubs.get-snapshot-size.null",
                     LF_INVALID_ARGUMENT,
                     gn_lf_get_snapshot_size(NULL, NULL));
    SDK_CHECK_STATUS("libfuturo.stubs.get-snapshot-size.live",
                     LF_INVALID_ARGUMENT,
                     gn_lf_get_snapshot_size(instance, &required_bytes));
    SDK_CHECK_STATUS("libfuturo.stubs.capture-snapshot.null",
                     LF_INVALID_ARGUMENT,
                     gn_lf_capture_snapshot(NULL, NULL, 0u));
    SDK_CHECK_STATUS("libfuturo.stubs.capture-snapshot.live",
                     LF_INVALID_ARGUMENT,
                     gn_lf_capture_snapshot(instance, &byte, 1u));
    SDK_CHECK_STATUS("libfuturo.stubs.restore-snapshot.null",
                     LF_INVALID_ARGUMENT,
                     gn_lf_restore_snapshot(NULL, NULL, 0u));
    SDK_CHECK_STATUS("libfuturo.stubs.restore-snapshot.live",
                     LF_INVALID_ARGUMENT,
                     gn_lf_restore_snapshot(instance, &byte, 1u));
    /* The play path is implemented in Phase 18, so set_input and advance
     * validate their arguments instead of reporting an unsupported stub. */
    SDK_CHECK_STATUS("libfuturo.stubs.set-input.null", LF_INVALID_ARGUMENT,
                     gn_lf_set_input(NULL, NULL));
    SDK_CHECK_STATUS("libfuturo.stubs.set-input.live", LF_INVALID_ARGUMENT,
                     gn_lf_set_input(instance, &input));
    /* The two load routes are implemented in Phase 17, so they validate their
     * arguments instead of reporting the later-phase unsupported stub. */
    SDK_CHECK_STATUS("libfuturo.load-arguments.null", LF_INVALID_ARGUMENT,
                     gn_lf_load(NULL, NULL, NULL));
    SDK_CHECK_STATUS("libfuturo.load-arguments.empty", LF_INVALID_ARGUMENT,
                     gn_lf_load(instance, &load_request, &load_result));
    SDK_CHECK_STATUS("libfuturo.stubs.advance.null", LF_INVALID_ARGUMENT,
                     gn_lf_advance(NULL, NULL, NULL));
    SDK_CHECK_STATUS("libfuturo.stubs.advance.live", LF_INVALID_ARGUMENT,
                     gn_lf_advance(instance, &run_request, &run_result));
    /* Media copy and import are implemented in Phase 19, so they validate
     * their arguments and the live image state instead of reporting an
     * unsupported stub. */
    SDK_CHECK_STATUS("libfuturo.stubs.copy-media.null", LF_INVALID_ARGUMENT,
                     gn_lf_copy_media(NULL, NULL, 0u, NULL));
    media_info.struct_size = sizeof(media_info) - 1u;
    SDK_CHECK_STATUS("libfuturo.stubs.copy-media.wrong-size",
                     LF_INVALID_ARGUMENT,
                     gn_lf_copy_media(instance, &byte, 1u, &media_info));
    media_info.struct_size = sizeof(media_info);
    SDK_CHECK_STATUS("libfuturo.stubs.copy-media.live", LF_INVALID_ARGUMENT,
                     gn_lf_copy_media(instance, &byte, 1u, &media_info));
    SDK_CHECK_STATUS("libfuturo.stubs.import-media.null", LF_INVALID_ARGUMENT,
                     gn_lf_import_media(NULL, NULL, NULL, 0u));
    SDK_CHECK_STATUS("libfuturo.stubs.import-media.wrong-identity",
                     LF_INVALID_ARGUMENT,
                     gn_lf_import_media(instance, "media", &byte, 1u));
    SDK_CHECK_STATUS("libfuturo.stubs.import-media.live", LF_INVALID_ARGUMENT,
                     gn_lf_import_media(instance, "glueyneo-mvs-sram-v1",
                                        &byte, 1u));
    SDK_CHECK_STATUS("libfuturo.load-arguments.multi-null",
                     LF_INVALID_ARGUMENT,
                     gn_lf_load_multi(NULL, NULL, NULL, NULL, 0u));
    SDK_CHECK_STATUS("libfuturo.load-arguments.multi-empty",
                     LF_INVALID_ARGUMENT,
                     gn_lf_load_multi(instance, &multi_request, &load_result,
                                      &detail, sizeof(detail)));
    SDK_CHECK_STATUS("libfuturo.stubs.save-export.null", LF_INVALID_ARGUMENT,
                     gn_lf_save_export_v1(NULL, NULL, 0u, NULL, NULL, 0u,
                                          NULL, 0u));
    SDK_CHECK_STATUS("libfuturo.stubs.save-export.live", LF_INVALID_ARGUMENT,
                     gn_lf_save_export_v1(instance, &byte, 1u, &required_bytes,
                                          &receipt, sizeof(receipt), &detail,
                                          sizeof(detail)));
    SDK_CHECK_STATUS("libfuturo.stubs.save-import-baseline.null",
                     LF_INVALID_ARGUMENT,
                     gn_lf_save_import_baseline_v1(NULL, NULL, 0u, NULL, 0u));
    SDK_CHECK_STATUS("libfuturo.stubs.save-import-baseline.live",
                     LF_INVALID_ARGUMENT,
                     gn_lf_save_import_baseline_v1(instance, &byte, 1u, &detail,
                                                   sizeof(detail)));
    SDK_CHECK_STATUS("libfuturo.stubs.save-export.null-receipt",
                     LF_INVALID_ARGUMENT,
                     gn_lf_save_export_v1(instance, &byte, 1u,
                                          &required_bytes, NULL, 0u, &detail,
                                          sizeof(detail)));
    SDK_CHECK_STATUS("libfuturo.stubs.save-export.wrong-receipt-size",
                     LF_INVALID_ARGUMENT,
                     gn_lf_save_export_v1(instance, &byte, 1u,
                                          &required_bytes, &receipt,
                                          sizeof(receipt) - 1u, &detail,
                                          sizeof(detail)));
    SDK_CHECK_STATUS("libfuturo.stubs.save-ack.null", LF_INVALID_ARGUMENT,
                     gn_lf_save_ack_v1(NULL, NULL, 0u, NULL, 0u));
    SDK_CHECK_STATUS("libfuturo.stubs.save-ack.live", LF_INVALID_ARGUMENT,
                     gn_lf_save_ack_v1(instance, &receipt, sizeof(receipt),
                                       &detail, sizeof(detail)));
    SDK_CHECK_STATUS("libfuturo.stubs.save-ack.null-receipt",
                     LF_INVALID_ARGUMENT,
                     gn_lf_save_ack_v1(instance, NULL, sizeof(receipt),
                                       &detail, sizeof(detail)));
    SDK_CHECK_STATUS("libfuturo.stubs.save-ack.wrong-receipt-size",
                     LF_INVALID_ARGUMENT,
                     gn_lf_save_ack_v1(instance, &receipt,
                                       sizeof(receipt) - 1u, &detail,
                                       sizeof(detail)));
    SDK_CHECK_STATUS("libfuturo.stubs.destroy-checked.null", LF_INVALID_ARGUMENT,
                     gn_lf_destroy_checked_v1(
                         NULL, GN_LF_LIFECYCLE_REQUIRE_RESOLVED, 1u, NULL, 0u,
                         NULL, 0u));
    SDK_CHECK_STATUS("libfuturo.stubs.unload-checked.null", LF_INVALID_ARGUMENT,
                     gn_lf_unload_checked_v1(
                         NULL, GN_LF_LIFECYCLE_REQUIRE_RESOLVED, 1u, NULL, 0u,
                         NULL, 0u));
    /* The never-loaded instance has nothing to discard: a clean checked
     * unload succeeds with discarded_pending 0 and keeps the handle. */
    lifecycle.struct_size = sizeof(lifecycle);
    lifecycle.discarded_pending = UINT32_C(0xffffffff);
    memset(&detail, 0, sizeof(detail));
    SDK_CHECK_STATUS("libfuturo.stubs.unload-checked.live", LF_OK,
                     gn_lf_unload_checked_v1(
                         instance, GN_LF_LIFECYCLE_REQUIRE_RESOLVED, 1u,
                         &lifecycle, sizeof(lifecycle), &detail,
                         sizeof(detail)));
    SDK_CHECK_U64("libfuturo.stubs.unload-checked.size",
                  sizeof(lifecycle), lifecycle.struct_size);
    SDK_CHECK_U64("libfuturo.stubs.unload-checked.pending", 0u,
                  lifecycle.discarded_pending);
    SDK_CHECK_TRUE("libfuturo.stubs.unload-checked.handle-still-live",
                   instance != NULL);

    /* A separate clean instance proves the checked-destroy success route. */
    lf_instance *checked = NULL;
    SDK_CHECK_STATUS("libfuturo.stubs.destroy-checked.create", LF_OK,
                     gn_lf_create("glueyneo-mvs-v1", NULL, &checked));
    SDK_CHECK_TRUE("libfuturo.stubs.destroy-checked.instance",
                   checked != NULL);
    gn_lf_lifecycle_result checked_result;
    memset(&checked_result, 0, sizeof(checked_result));
    checked_result.struct_size = sizeof(checked_result);
    memset(&detail, 0, sizeof(detail));
    SDK_CHECK_STATUS("libfuturo.stubs.destroy-checked.live", LF_OK,
                     gn_lf_destroy_checked_v1(
                         &checked, GN_LF_LIFECYCLE_REQUIRE_RESOLVED, 1u,
                         &checked_result, sizeof(checked_result), &detail,
                         sizeof(detail)));
    SDK_CHECK_TRUE("libfuturo.stubs.destroy-checked.cleared", checked == NULL);
    SDK_CHECK_U64("libfuturo.stubs.destroy-checked.size",
                  sizeof(checked_result), checked_result.struct_size);
    SDK_CHECK_U64("libfuturo.stubs.destroy-checked.pending", 0u,
                  checked_result.discarded_pending);
    SDK_CHECK_TRUE("libfuturo.stubs.handle-still-live", instance != NULL);
    SDK_CHECK_STATUS("libfuturo.stubs.destroy", LF_OK, gn_lf_destroy(&instance));
}

int main(void) {
    UnityBegin("tests/sdk/test_libfuturo_provider.c");
    RUN_TEST(provider_lifecycle);
    RUN_TEST(provider_profile);
    RUN_TEST(provider_queries);
    RUN_TEST(provider_allocator_contract);
    RUN_TEST(provider_stubs);
    const int failures = UnityEnd();
    sdk_test_result("sdk-libfuturo-provider", failures, GLUEYNEO_SOURCE_REVISION,
                    GLUEYNEO_CONFIGURATION, GLUEYNEO_COMPILER_ID,
                    GLUEYNEO_COMPILER_VERSION);
    return failures == 0 ? 0 : 1;
}
