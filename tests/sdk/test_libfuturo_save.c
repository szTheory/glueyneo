/* SPDX-License-Identifier: MIT */
#include "glueyneo/gn_lf.h"
#include "glueyneo/glueyneo.h"
#include "libfuturo/adapter_private.h"
#include "test_support.h"

#include <stdio.h>
#include <stddef.h>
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

extern size_t public_save_guest_size(void);
extern int public_save_guest_build(uint8_t *bundle, size_t capacity);

void setUp(void) {}
void tearDown(void) {}

static const char *const profile_id = "glueyneo-mvs-v1";
static const char *const configuration_id = "glueyneo-mvs-v1";
static const char *const rgb24_configuration_id = "glueyneo-mvs-v1-rgb24";

enum {
    SAVE_VIDEO_WIDTH = 320,
    SAVE_VIDEO_HEIGHT = 224,
    SAVE_VIDEO_STRIDE = 1280,
    SAVE_VIDEO_BYTES = 1280 * 224,
    SAVE_AUDIO_SAMPLES = 1624,
    SAVE_SNAPSHOT_CANARY_BYTES = 16
};

typedef struct {
    uint8_t *video;
    int16_t *audio;
} save_buffers;

static uint8_t *save_public_bundle(size_t *out_size) {
    const size_t size = public_save_guest_size();
    if (out_size == NULL || size == 0u) return NULL;
    uint8_t *bundle = (uint8_t *)malloc(size);
    if (bundle == NULL || !public_save_guest_build(bundle, size)) {
        free(bundle);
        return NULL;
    }
    *out_size = size;
    return bundle;
}

static lf_status save_load_config(lf_instance *instance, const uint8_t *bundle,
                                  size_t bundle_size,
                                  const char *configuration) {
    lf_load_request request;
    memset(&request, 0, sizeof(request));
    request.struct_size = sizeof(request);
    request.content_data = bundle;
    request.content_size_bytes = bundle_size;
    request.configuration_id = configuration;
    lf_load_result result;
    memset(&result, 0, sizeof(result));
    result.struct_size = sizeof(result);
    return gn_lf_load(instance, &request, &result);
}

static lf_status save_load_public(lf_instance *instance, const uint8_t *bundle,
                                  size_t bundle_size) {
    return save_load_config(instance, bundle, bundle_size, configuration_id);
}

static int save_buffers_alloc(save_buffers *buffers) {
    memset(buffers, 0, sizeof(*buffers));
    buffers->video = (uint8_t *)malloc(SAVE_VIDEO_BYTES);
    buffers->audio =
        (int16_t *)malloc((size_t)SAVE_AUDIO_SAMPLES * sizeof(int16_t));
    if (buffers->video == NULL || buffers->audio == NULL) {
        free(buffers->video);
        free(buffers->audio);
        memset(buffers, 0, sizeof(*buffers));
        return 0;
    }
    return 1;
}

static void save_buffers_free(save_buffers *buffers) {
    free(buffers->video);
    free(buffers->audio);
    memset(buffers, 0, sizeof(*buffers));
}

static lf_status save_advance(lf_instance *instance,
                              const save_buffers *buffers, uint32_t units,
                              lf_run_result *out) {
    lf_run_request request;
    memset(&request, 0, sizeof(request));
    request.struct_size = sizeof(request);
    request.work_units = units;
    request.video_data = buffers->video;
    request.video_capacity_bytes = SAVE_VIDEO_BYTES;
    request.video_stride_bytes = SAVE_VIDEO_STRIDE;
    request.audio_data = buffers->audio;
    request.audio_capacity_samples = SAVE_AUDIO_SAMPLES;
    memset(out, 0, sizeof(*out));
    out->struct_size = sizeof(*out);
    return gn_lf_advance(instance, &request, out);
}

static uint32_t save_read_u32_be(const uint8_t *bytes) {
    return ((uint32_t)bytes[0] << 24) | ((uint32_t)bytes[1] << 16) |
           ((uint32_t)bytes[2] << 8) | (uint32_t)bytes[3];
}

static int save_bytes_are(const uint8_t *bytes, size_t size, uint8_t value) {
    for (size_t index = 0u; index < size; ++index) {
        if (bytes[index] != value) return 0;
    }
    return 1;
}

static uint8_t *save_alloc_bytes(size_t size) {
    return (uint8_t *)malloc(size == 0u ? 1u : size);
}

static uint8_t *save_capture_exact(lf_instance *instance, size_t size) {
    uint8_t *bytes = save_alloc_bytes(size);
    if (bytes == NULL) return NULL;
    if (gn_lf_capture_snapshot(instance, bytes, size) != LF_OK) {
        free(bytes);
        return NULL;
    }
    return bytes;
}

static void save_snapshot(void) {
    SDK_CASE("libfuturo.save.snapshot");
    lf_instance *instance = NULL;
    lf_instance *rgb24 = NULL;
    uint8_t *bundle = NULL;
    size_t bundle_size = 0u;
    uint8_t *capture = NULL;
    uint8_t *verify = NULL;
    uint8_t *sentinel = NULL;
    uint8_t *malformed = NULL;
    save_buffers buffers;
    memset(&buffers, 0, sizeof(buffers));

    bundle = save_public_bundle(&bundle_size);
    SDK_CHECK_TRUE("libfuturo.save.snapshot.bundle", bundle != NULL);
    if (bundle == NULL) goto cleanup;

    SDK_CHECK_STATUS("libfuturo.save.snapshot.create", LF_OK,
                     gn_lf_create(profile_id, NULL, &instance));
    if (instance == NULL) goto cleanup;

    /* An unloaded instance has no continuation extent. A rejected query leaves
     * the caller value untouched and a null output is rejected. */
    size_t size = (size_t)1234u;
    SDK_CHECK_STATUS("libfuturo.save.snapshot.size-unloaded",
                     LF_INVALID_ARGUMENT,
                     gn_lf_get_snapshot_size(instance, &size));
    SDK_CHECK_U64("libfuturo.save.snapshot.size-unloaded-untouched",
                  (size_t)1234u, size);
    SDK_CHECK_STATUS("libfuturo.save.snapshot.size-null-output",
                     LF_INVALID_ARGUMENT,
                     gn_lf_get_snapshot_size(instance, NULL));
    SDK_CHECK_STATUS("libfuturo.save.snapshot.size-null-instance",
                     LF_INVALID_ARGUMENT,
                     gn_lf_get_snapshot_size(NULL, &size));

    const lf_status loaded = save_load_public(instance, bundle, bundle_size);
    SDK_CHECK_STATUS("libfuturo.save.snapshot.load", LF_OK, loaded);
    if (loaded != LF_OK) goto cleanup;

    /* The reported size is exactly the native loaded-image capacity. */
    size = 0u;
    SDK_CHECK_STATUS("libfuturo.save.snapshot.size", LF_OK,
                     gn_lf_get_snapshot_size(instance, &size));
    size_t native_capacity = 0u;
    SDK_CHECK_STATUS("libfuturo.save.snapshot.native-capacity", GN_STATUS_OK,
                     gn_state_capacity_v1(gn_lf_test_native_instance(instance),
                                          &native_capacity));
    SDK_CHECK_U64("libfuturo.save.snapshot.size-exact", native_capacity, size);
    SDK_CHECK_TRUE("libfuturo.save.snapshot.size-nonzero", size != 0u);
    if (size == 0u) goto cleanup;

    /* A short destination is rejected before any payload byte is written. */
    const size_t sentinel_bytes = size + SAVE_SNAPSHOT_CANARY_BYTES;
    sentinel = save_alloc_bytes(sentinel_bytes);
    SDK_CHECK_TRUE("libfuturo.save.snapshot.sentinel-alloc",
                   sentinel != NULL);
    if (sentinel == NULL) goto cleanup;
    memset(sentinel, 0xa5, sentinel_bytes);
    SDK_CHECK_STATUS("libfuturo.save.snapshot.short-capacity",
                     LF_BUFFER_TOO_SMALL,
                     gn_lf_capture_snapshot(instance, sentinel, size - 1u));
    SDK_CHECK_TRUE("libfuturo.save.snapshot.short-no-write",
                   save_bytes_are(sentinel, sentinel_bytes, 0xa5u));
    const gn_lf_error_detail short_detail = gn_lf_test_last_detail(instance);
    SDK_CHECK_U64("libfuturo.save.snapshot.short-detail-operation", 6u,
                  short_detail.operation);
    SDK_CHECK_U64("libfuturo.save.snapshot.short-detail-reason",
                  GN_STATE_REASON_CAPACITY, short_detail.reason);

    /* An exact capture writes exactly the reported extent. */
    capture = save_alloc_bytes(size);
    SDK_CHECK_TRUE("libfuturo.save.snapshot.capture-alloc", capture != NULL);
    if (capture == NULL) goto cleanup;
    SDK_CHECK_STATUS("libfuturo.save.snapshot.capture", LF_OK,
                     gn_lf_capture_snapshot(instance, capture, size));

    /* The bytes are raw GNST and carry the native compatibility identity. */
    gn_state_compatibility_info_v1 compatibility;
    memset(&compatibility, 0, sizeof(compatibility));
    compatibility.size = (uint32_t)sizeof(compatibility);
    SDK_CHECK_STATUS("libfuturo.save.snapshot.compatibility", GN_STATUS_OK,
                     gn_state_compatibility_v1(
                         gn_lf_test_native_instance(instance), &compatibility,
                         sizeof(compatibility)));
    SDK_CHECK_TRUE("libfuturo.save.snapshot.magic",
                   memcmp(capture, "GNST", 4u) == 0);
    SDK_CHECK_U64("libfuturo.save.snapshot.version", 1u,
                  save_read_u32_be(capture + 4u));
    SDK_CHECK_U64("libfuturo.save.snapshot.header-bytes",
                  GN_STATE_HEADER_V1_SIZE, save_read_u32_be(capture + 8u));
    SDK_CHECK_U64("libfuturo.save.snapshot.header-capacity", size,
                  save_read_u32_be(capture + 12u));
    SDK_CHECK_U64("libfuturo.save.snapshot.format-id",
                  compatibility.format_id, save_read_u32_be(capture + 16u));
    SDK_CHECK_U64("libfuturo.save.snapshot.replay-id",
                  compatibility.replay_id, save_read_u32_be(capture + 20u));
    SDK_CHECK_U64("libfuturo.save.snapshot.profile-id",
                  compatibility.profile_id, save_read_u32_be(capture + 24u));
    SDK_CHECK_U64("libfuturo.save.snapshot.configuration-id",
                  compatibility.configuration_id,
                  save_read_u32_be(capture + 28u));
    SDK_CHECK_TRUE("libfuturo.save.snapshot.media-identity",
                   memcmp(capture + 32u, compatibility.media_identity_sha256,
                          32u) == 0);

    /* Provider-owned storage is rejected before the native call. */
    SDK_CHECK_STATUS("libfuturo.save.snapshot.capture-record-alias",
                     LF_INVALID_ARGUMENT,
                     gn_lf_capture_snapshot(instance, (uint8_t *)(void *)instance,
                                            8u));
    SDK_CHECK_STATUS("libfuturo.save.snapshot.restore-record-alias",
                     LF_INVALID_ARGUMENT,
                     gn_lf_restore_snapshot(instance,
                                            (const uint8_t *)(void *)instance,
                                            8u));
    SDK_CHECK_STATUS("libfuturo.save.snapshot.size-record-alias",
                     LF_INVALID_ARGUMENT,
                     gn_lf_get_snapshot_size(instance,
                                             (size_t *)(void *)instance));

    /* The RGB24 configuration allocates the per-instance staging span; a
     * caller pointer into it is rejected by both capture and restore. */
    SDK_CHECK_STATUS("libfuturo.save.snapshot.rgb24-create", LF_OK,
                     gn_lf_create(profile_id, NULL, &rgb24));
    if (rgb24 == NULL) goto cleanup;
    SDK_CHECK_STATUS("libfuturo.save.snapshot.rgb24-load", LF_OK,
                     save_load_config(rgb24, bundle, bundle_size,
                                      rgb24_configuration_id));
    SDK_CHECK_TRUE("libfuturo.save.snapshot.rgb24-staging",
                   rgb24->rgb24_staging != NULL &&
                       rgb24->rgb24_staging_bytes != 0u);
    if (rgb24->rgb24_staging == NULL) goto cleanup;
    SDK_CHECK_STATUS("libfuturo.save.snapshot.capture-staging-alias",
                     LF_INVALID_ARGUMENT,
                     gn_lf_capture_snapshot(rgb24, rgb24->rgb24_staging, 16u));
    SDK_CHECK_STATUS("libfuturo.save.snapshot.restore-staging-alias",
                     LF_INVALID_ARGUMENT,
                     gn_lf_restore_snapshot(rgb24, rgb24->rgb24_staging, 16u));

    /* A guest advance changes continuation state; restoring the capture and
     * capturing again reproduces the exact bytes. */
    SDK_CHECK_TRUE("libfuturo.save.snapshot.buffers",
                   save_buffers_alloc(&buffers));
    if (buffers.video == NULL || buffers.audio == NULL) goto cleanup;
    lf_run_result result;
    SDK_CHECK_STATUS("libfuturo.save.snapshot.advance", LF_OK,
                     save_advance(instance, &buffers, 1u, &result));
    SDK_CHECK_STATUS("libfuturo.save.snapshot.restore-round-trip", LF_OK,
                     gn_lf_restore_snapshot(instance, capture, size));
    verify = save_capture_exact(instance, size);
    SDK_CHECK_TRUE("libfuturo.save.snapshot.round-trip-capture",
                   verify != NULL);
    SDK_CHECK_TRUE("libfuturo.save.snapshot.round-trip-equal",
                   verify != NULL && memcmp(verify, capture, size) == 0);

    /* A truncated restore is rejected and changes no continuation byte. */
    free(verify);
    verify = NULL;
    malformed = save_alloc_bytes(size);
    SDK_CHECK_TRUE("libfuturo.save.snapshot.truncated-alloc",
                   malformed != NULL);
    if (malformed == NULL) goto cleanup;
    memcpy(malformed, capture, size);
    SDK_CHECK_STATUS("libfuturo.save.snapshot.restore-truncated",
                     LF_INVALID_ARGUMENT,
                     gn_lf_restore_snapshot(instance, malformed, size - 1u));
    verify = save_capture_exact(instance, size);
    SDK_CHECK_TRUE("libfuturo.save.snapshot.truncated-unchanged",
                   verify != NULL && memcmp(verify, capture, size) == 0);

    /* One trailing byte is rejected and changes no continuation byte. */
    free(verify);
    verify = NULL;
    free(malformed);
    malformed = save_alloc_bytes(size + 1u);
    SDK_CHECK_TRUE("libfuturo.save.snapshot.trailing-alloc",
                   malformed != NULL);
    if (malformed == NULL) goto cleanup;
    memset(malformed, 0, size + 1u);
    memcpy(malformed, capture, size);
    SDK_CHECK_STATUS("libfuturo.save.snapshot.restore-trailing",
                     LF_INVALID_ARGUMENT,
                     gn_lf_restore_snapshot(instance, malformed, size + 1u));
    verify = save_capture_exact(instance, size);
    SDK_CHECK_TRUE("libfuturo.save.snapshot.trailing-unchanged",
                   verify != NULL && memcmp(verify, capture, size) == 0);

    /* A foreign media identity is rejected and changes no continuation byte. */
    free(verify);
    verify = NULL;
    free(malformed);
    malformed = save_alloc_bytes(size);
    SDK_CHECK_TRUE("libfuturo.save.snapshot.foreign-alloc",
                   malformed != NULL);
    if (malformed == NULL) goto cleanup;
    memcpy(malformed, capture, size);
    malformed[32] ^= 0xffu;
    SDK_CHECK_STATUS("libfuturo.save.snapshot.restore-foreign-media",
                     LF_INVALID_ARGUMENT,
                     gn_lf_restore_snapshot(instance, malformed, size));
    const gn_lf_error_detail foreign_detail = gn_lf_test_last_detail(instance);
    SDK_CHECK_U64("libfuturo.save.snapshot.foreign-detail-reason",
                  GN_STATE_REASON_MEDIA_IDENTITY, foreign_detail.reason);
    verify = save_capture_exact(instance, size);
    SDK_CHECK_TRUE("libfuturo.save.snapshot.foreign-unchanged",
                   verify != NULL && memcmp(verify, capture, size) == 0);

    SDK_CHECK_STATUS("libfuturo.save.snapshot.restore-null-source",
                     LF_INVALID_ARGUMENT,
                     gn_lf_restore_snapshot(instance, NULL, size));
    SDK_CHECK_STATUS("libfuturo.save.snapshot.restore-null-instance",
                     LF_INVALID_ARGUMENT,
                     gn_lf_restore_snapshot(NULL, capture, size));

cleanup:
    free(malformed);
    free(verify);
    free(capture);
    free(sentinel);
    save_buffers_free(&buffers);
    free(bundle);
    if (rgb24 != NULL) (void)gn_lf_destroy(&rgb24);
    if (instance != NULL) (void)gn_lf_destroy(&instance);
}

int main(int argc, char **argv) {
    const char *suite = argc > 1 ? argv[1] : "snapshot";
    UnityBegin("tests/sdk/test_libfuturo_save.c");
    if (strcmp(suite, "snapshot") == 0) {
        RUN_TEST(save_snapshot);
    } else {
        (void)fprintf(stderr, "unknown suite: %s\n", suite);
        return 2;
    }
    const int failures = UnityEnd();
    sdk_test_result(suite, failures, GLUEYNEO_SOURCE_REVISION,
                    GLUEYNEO_CONFIGURATION, GLUEYNEO_COMPILER_ID,
                    GLUEYNEO_COMPILER_VERSION);
    return failures == 0 ? 0 : 1;
}
