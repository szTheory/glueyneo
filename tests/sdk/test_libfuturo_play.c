/* SPDX-License-Identifier: MIT */
#include "glueyneo/gn_lf.h"
#include "glueyneo/glueyneo.h"
#include "libfuturo/adapter_private.h"
#include "sdk_private.h"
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

static const char *const configuration_id = "glueyneo-mvs-v1";
static const char *const rgb24_configuration_id = "glueyneo-mvs-v1-rgb24";

enum {
    PLAY_VIDEO_WIDTH = 320,
    PLAY_VIDEO_HEIGHT = 224,
    PLAY_VIDEO_STRIDE = 1280,
    PLAY_VIDEO_STRIDE_PADDED = 1344,
    PLAY_VIDEO_RGB24_STRIDE = 960,
    PLAY_VIDEO_RGB24_STRIDE_PADDED = 992,
    PLAY_VIDEO_BYTES = 1280 * 224,
    PLAY_VIDEO_RGB24_BYTES = 960 * 224,
    PLAY_AUDIO_SAMPLES = 1624,
    PLAY_VIDEO_CANARY_BYTES = 16,
    PLAY_AUDIO_CANARY_SAMPLES = 8
};

typedef struct {
    uint8_t *video;
    size_t video_capacity;
    size_t video_alloc;
    int16_t *audio;
    size_t audio_capacity;
    size_t audio_alloc;
} play_buffers;

static uint8_t *play_public_bundle(size_t *out_size) {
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

static lf_status play_load_config(lf_instance *instance, const uint8_t *bundle,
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

static lf_status play_load_public(lf_instance *instance, const uint8_t *bundle,
                                  size_t bundle_size) {
    return play_load_config(instance, bundle, bundle_size, configuration_id);
}

static int play_buffers_alloc(play_buffers *buffers) {
    memset(buffers, 0, sizeof(*buffers));
    buffers->video_capacity = PLAY_VIDEO_BYTES;
    buffers->video_alloc = PLAY_VIDEO_BYTES + PLAY_VIDEO_CANARY_BYTES;
    buffers->audio_capacity = PLAY_AUDIO_SAMPLES;
    buffers->audio_alloc = PLAY_AUDIO_SAMPLES + PLAY_AUDIO_CANARY_SAMPLES;
    buffers->video = (uint8_t *)malloc(buffers->video_alloc);
    buffers->audio =
        (int16_t *)malloc(buffers->audio_alloc * sizeof(int16_t));
    if (buffers->video == NULL || buffers->audio == NULL) {
        free(buffers->video);
        free(buffers->audio);
        memset(buffers, 0, sizeof(*buffers));
        return 0;
    }
    memset(buffers->video, 0xa5, buffers->video_alloc);
    memset(buffers->audio, 0x5a, buffers->audio_alloc * sizeof(int16_t));
    return 1;
}

static void play_buffers_free(play_buffers *buffers) {
    free(buffers->video);
    free(buffers->audio);
    memset(buffers, 0, sizeof(*buffers));
}

static void play_make_request(const play_buffers *buffers, uint32_t units,
                              lf_run_request *request) {
    memset(request, 0, sizeof(*request));
    request->struct_size = sizeof(*request);
    request->work_units = units;
    request->video_data = buffers->video;
    request->video_capacity_bytes = buffers->video_capacity;
    request->video_stride_bytes = PLAY_VIDEO_STRIDE;
    request->audio_data = buffers->audio;
    request->audio_capacity_samples = buffers->audio_capacity;
}

static lf_status play_advance(lf_instance *instance,
                              const play_buffers *buffers, uint32_t units,
                              lf_run_result *out) {
    lf_run_request request;
    play_make_request(buffers, units, &request);
    memset(out, 0, sizeof(*out));
    out->struct_size = sizeof(*out);
    return gn_lf_advance(instance, &request, out);
}

/* Every byte past the advertised video capacity must still be the 0xA5
 * sentinel: the renderer may write only inside the preflighted extent. */
static int play_video_canary_intact(const play_buffers *buffers) {
    for (size_t index = buffers->video_capacity;
         index < buffers->video_alloc; ++index) {
        if (buffers->video[index] != 0xa5u) return 0;
    }
    return 1;
}

/* Every scalar value past the reported produced prefix must still be the
 * 0x5A sentinel, including the canary beyond the advertised capacity. */
static int play_audio_canary_intact(const play_buffers *buffers,
                                    size_t produced_samples) {
    const uint8_t *bytes = (const uint8_t *)buffers->audio;
    for (size_t index = produced_samples; index < buffers->audio_alloc;
         ++index) {
        if (bytes[index * sizeof(int16_t)] != 0x5au ||
            bytes[index * sizeof(int16_t) + 1u] != 0x5au)
            return 0;
    }
    return 1;
}

static int play_video_was_written(const play_buffers *buffers) {
    for (size_t index = 0u; index < buffers->video_capacity; ++index) {
        if (buffers->video[index] != 0xa5u) return 1;
    }
    return 0;
}

static int play_rejected_record_holds(const lf_run_result *result) {
    return result->struct_size == sizeof(*result) &&
           result->stop_reason == LF_STOP_REJECTED &&
           result->requested_units == 0u && result->actual_units == 0u &&
           result->overshoot_units == 0u && result->sampled_buttons == 0u &&
           result->video_valid == 0u && result->audio_valid == 0u &&
           result->video_extent_bytes == 0u &&
           result->audio_produced_samples == 0u;
}

typedef struct {
    uint8_t *bytes;
    size_t capacity;
    size_t allocation;
    size_t stride;
} play_video_buffer;

static int play_video_buffer_alloc(play_video_buffer *buffer, size_t stride,
                                   size_t bytes_per_pixel) {
    memset(buffer, 0, sizeof(*buffer));
    const size_t row_bytes = (size_t)PLAY_VIDEO_WIDTH * bytes_per_pixel;
    buffer->capacity =
        stride * (size_t)(PLAY_VIDEO_HEIGHT - 1) + row_bytes;
    buffer->allocation = buffer->capacity + PLAY_VIDEO_CANARY_BYTES;
    buffer->stride = stride;
    buffer->bytes = (uint8_t *)malloc(buffer->allocation);
    if (buffer->bytes == NULL) {
        memset(buffer, 0, sizeof(*buffer));
        return 0;
    }
    memset(buffer->bytes, 0xa5, buffer->allocation);
    return 1;
}

static void play_video_buffer_free(play_video_buffer *buffer) {
    free(buffer->bytes);
    memset(buffer, 0, sizeof(*buffer));
}

static lf_status play_advance_video_units(lf_instance *instance,
                                          const play_video_buffer *buffer,
                                          uint32_t units,
                                          lf_run_result *out) {
    lf_run_request request;
    memset(&request, 0, sizeof(request));
    request.struct_size = sizeof(request);
    request.work_units = units;
    request.video_data = buffer->bytes;
    request.video_capacity_bytes = buffer->capacity;
    request.video_stride_bytes = buffer->stride;
    request.audio_data = NULL;
    request.audio_capacity_samples = 0u;
    memset(out, 0, sizeof(*out));
    out->struct_size = sizeof(*out);
    return gn_lf_advance(instance, &request, out);
}

static lf_status play_advance_video(lf_instance *instance,
                                    const play_video_buffer *buffer,
                                    lf_run_result *out) {
    return play_advance_video_units(instance, buffer, 1u, out);
}

static int play_seed_backdrop(gn_instance *native) {
    return native != NULL &&
           gn_test_mvs_write_bus8(native, UINT32_C(0x401ffe), 0x4fu) ==
               GN_STATUS_OK &&
           gn_test_mvs_write_bus8(native, UINT32_C(0x401fff), 0x00u) ==
               GN_STATUS_OK;
}

static lf_instance *play_video_instance(const uint8_t *bundle,
                                        size_t bundle_size,
                                        const char *configuration,
                                        const lf_create_options *options) {
    lf_instance *instance = NULL;
    if (gn_lf_create(configuration_id, options, &instance) != LF_OK)
        return NULL;
    if (play_load_config(instance, bundle, bundle_size, configuration) !=
            LF_OK ||
        !play_seed_backdrop(gn_lf_test_native_instance(instance))) {
        /* The helper never advances, so a refusal here would be a bug; the
         * asserted status makes that visible instead of leaking. */
        SDK_CHECK_STATUS("libfuturo.play.video-instance.destroy", LF_OK,
                         gn_lf_destroy(&instance));
        return NULL;
    }
    return instance;
}

/* Bytes the renderer must never touch: the per-row padding and the tail past
 * the advertised capacity. The last row's padding is covered by the tail
 * check because the allocation ends at capacity plus the canary. */
static int play_video_buffer_intact(const play_video_buffer *buffer,
                                    size_t bytes_per_pixel) {
    const size_t row_bytes = (size_t)PLAY_VIDEO_WIDTH * bytes_per_pixel;
    for (size_t y = 0u; y + 1u < PLAY_VIDEO_HEIGHT; ++y) {
        const size_t row = y * buffer->stride;
        for (size_t x = row_bytes; x < buffer->stride; ++x) {
            if (buffer->bytes[row + x] != 0xa5u) return 0;
        }
    }
    for (size_t index = buffer->capacity; index < buffer->allocation;
         ++index) {
        if (buffer->bytes[index] != 0xa5u) return 0;
    }
    return 1;
}

static int play_video_buffer_written(const play_video_buffer *buffer) {
    for (size_t index = 0u; index < buffer->capacity; ++index) {
        if (buffer->bytes[index] != 0xa5u) return 1;
    }
    return 0;
}

static int play_video_buffer_pristine(const play_video_buffer *buffer) {
    for (size_t index = 0u; index < buffer->allocation; ++index) {
        if (buffer->bytes[index] != 0xa5u) return 0;
    }
    return 1;
}

static int play_video_rows_equal(const play_video_buffer *first,
                                 const play_video_buffer *second,
                                 size_t bytes_per_pixel) {
    const size_t row_bytes = (size_t)PLAY_VIDEO_WIDTH * bytes_per_pixel;
    for (size_t y = 0u; y < PLAY_VIDEO_HEIGHT; ++y) {
        if (memcmp(first->bytes + y * first->stride,
                   second->bytes + y * second->stride, row_bytes) != 0)
            return 0;
    }
    return 1;
}

static uint32_t play_native_pixel(const uint8_t *pixels, size_t stride,
                                  size_t x, size_t y) {
    uint32_t value = 0u;
    memcpy(&value, pixels + y * stride + x * sizeof(value), sizeof(value));
    return value;
}

static int play_rgb24_matches_native(const play_video_buffer *rgb24,
                                     const play_video_buffer *native) {
    for (size_t y = 0u; y < PLAY_VIDEO_HEIGHT; ++y) {
        const uint8_t *rgb_row = rgb24->bytes + y * rgb24->stride;
        for (size_t x = 0u; x < PLAY_VIDEO_WIDTH; ++x) {
            const uint32_t pixel =
                play_native_pixel(native->bytes, native->stride, x, y);
            if (rgb_row[x * 3u] != (uint8_t)((pixel >> 16) & UINT32_C(0xff)) ||
                rgb_row[x * 3u + 1u] !=
                    (uint8_t)((pixel >> 8) & UINT32_C(0xff)) ||
                rgb_row[x * 3u + 2u] != (uint8_t)(pixel & UINT32_C(0xff)))
                return 0;
        }
    }
    return 1;
}

static gn_status play_native_frame(lf_instance *instance,
                                   play_video_buffer *out, int16_t *audio,
                                   size_t audio_capacity_frames,
                                   gn_mvs_frame_result_v1 *result) {
    gn_instance *const native = gn_lf_test_native_instance(instance);
    if (native == NULL) return GN_STATUS_INVALID_STATE;
    gn_mvs_frame_request_v1 request;
    memset(&request, 0, sizeof(request));
    request.version = GN_MVS_FRAME_REQUEST_V1_VERSION;
    request.input_mask = 0u;
    request.pixel_format = GN_PIXEL_XRGB8888;
    request.width = PLAY_VIDEO_WIDTH;
    request.height = PLAY_VIDEO_HEIGHT;
    request.pitch_bytes = out->stride;
    request.pixels = out->bytes;
    request.pixel_capacity_bytes = out->capacity;
    request.audio = audio;
    request.audio_capacity_frames = audio_capacity_frames;
    memset(result, 0, sizeof(*result));
    return gn_mvs_advance_frame_v1(native, &request, sizeof(request), result,
                                   sizeof(*result));
}

static int play_native_reference(lf_instance *instance, play_video_buffer *out,
                                 gn_mvs_frame_result_v1 *result) {
    return play_native_frame(instance, out, NULL, 0u, result) == GN_STATUS_OK &&
           result->video_pixels_produced ==
               (size_t)PLAY_VIDEO_WIDTH * (size_t)PLAY_VIDEO_HEIGHT;
}

static uint32_t play_read_u32_be(const uint8_t *bytes) {
    return ((uint32_t)bytes[0] << 24) | ((uint32_t)bytes[1] << 16) |
           ((uint32_t)bytes[2] << 8) | (uint32_t)bytes[3];
}

/* A copy of the public bundle whose BIOS entry starts with a NOP followed by
 * an unsupported instruction. Loading succeeds; the first advance completes
 * the NOP, faults on the next instruction and renders nothing. */
static uint8_t *play_faulting_bundle(size_t *out_size) {
    uint8_t *bundle = play_public_bundle(out_size);
    if (bundle == NULL) return NULL;
    const uint32_t region_count = play_read_u32_be(bundle + 12u);
    const size_t entry =
        16u + (size_t)region_count * 12u + (size_t)0x100u;
    if (entry + 4u > *out_size) {
        free(bundle);
        return NULL;
    }
    bundle[entry] = 0x4eu;
    bundle[entry + 1u] = 0x71u;
    bundle[entry + 2u] = 0xffu;
    bundle[entry + 3u] = 0xffu;
    return bundle;
}

typedef struct {
    size_t allocations;
    size_t deallocations;
} play_allocator;

static void *play_test_allocate(void *context, size_t bytes) {
    play_allocator *const allocator = (play_allocator *)context;
    ++allocator->allocations;
    return malloc(bytes);
}

static void play_test_deallocate(void *context, void *allocation) {
    play_allocator *const allocator = (play_allocator *)context;
    ++allocator->deallocations;
    free(allocation);
}

static void play_smoke(void) {
    SDK_CASE("libfuturo.play.smoke");
    lf_instance *instance = NULL;
    uint8_t *bundle = NULL;
    size_t bundle_size = 0u;
    play_buffers buffers;
    memset(&buffers, 0, sizeof(buffers));

    bundle = play_public_bundle(&bundle_size);
    SDK_CHECK_TRUE("libfuturo.play.bundle-built", bundle != NULL);
    if (bundle == NULL) goto cleanup;
    SDK_CHECK_STATUS("libfuturo.play.create", LF_OK,
                     gn_lf_create(configuration_id, NULL, &instance));
    if (instance == NULL) goto cleanup;
    SDK_CHECK_STATUS("libfuturo.play.load", LF_OK,
                     play_load_public(instance, bundle, bundle_size));
    SDK_CHECK_TRUE("libfuturo.play.buffers", play_buffers_alloc(&buffers));
    if (buffers.video == NULL || buffers.audio == NULL) goto cleanup;

    lf_input input;
    memset(&input, 0, sizeof(input));
    input.struct_size = sizeof(input);
    input.buttons = GN_MVS_INPUT_P1_START;
    SDK_CHECK_STATUS("libfuturo.play.set-input", LF_OK,
                     gn_lf_set_input(instance, &input));

    lf_run_result result;
    SDK_CHECK_STATUS("libfuturo.play.advance-ok", LF_OK,
                     play_advance(instance, &buffers, 1u, &result));
    SDK_CHECK_U64("libfuturo.play.result-struct-size", sizeof(result),
                  result.struct_size);
    SDK_CHECK_U64("libfuturo.play.requested-units", 1u, result.requested_units);
    SDK_CHECK_U64("libfuturo.play.actual-units", 1u, result.actual_units);
    SDK_CHECK_U64("libfuturo.play.overshoot-units", 0u,
                  result.overshoot_units);
    SDK_CHECK_U64("libfuturo.play.sampled-buttons", GN_MVS_INPUT_P1_START,
                  result.sampled_buttons);
    SDK_CHECK_U64("libfuturo.play.video-valid", 1u, result.video_valid);
    SDK_CHECK_U64("libfuturo.play.video-format", GN_LF_VIDEO_XRGB8888,
                  result.video_format);
    SDK_CHECK_U64("libfuturo.play.video-width", PLAY_VIDEO_WIDTH,
                  result.video_width);
    SDK_CHECK_U64("libfuturo.play.video-height", PLAY_VIDEO_HEIGHT,
                  result.video_height);
    SDK_CHECK_U64("libfuturo.play.video-stride", PLAY_VIDEO_STRIDE,
                  result.video_stride_bytes);
    SDK_CHECK_U64("libfuturo.play.video-extent", PLAY_VIDEO_BYTES,
                  result.video_extent_bytes);
    SDK_CHECK_U64("libfuturo.play.audio-encoding", LF_AUDIO_S16_NATIVE,
                  result.audio_encoding);
    SDK_CHECK_U64("libfuturo.play.audio-layout", LF_AUDIO_INTERLEAVED,
                  result.audio_layout);
    SDK_CHECK_U64("libfuturo.play.audio-rate-numerator", 48000u,
                  result.audio_rate_numerator);
    SDK_CHECK_U64("libfuturo.play.audio-rate-denominator", 1u,
                  result.audio_rate_denominator);
    SDK_CHECK_U64("libfuturo.play.audio-channels", 2u, result.audio_channels);
    SDK_CHECK_U64("libfuturo.play.audio-valid", 1u, result.audio_valid);
    SDK_CHECK_TRUE("libfuturo.play.audio-produced-even",
                   result.audio_produced_samples % 2u == 0u);
    SDK_CHECK_TRUE("libfuturo.play.audio-produced-positive",
                   result.audio_produced_samples > 0u);
    SDK_CHECK_TRUE("libfuturo.play.audio-produced-bounded",
                   result.audio_produced_samples <= PLAY_AUDIO_SAMPLES);
    SDK_CHECK_U64("libfuturo.play.cumulative-units", 1u,
                  result.cumulative_units);
    SDK_CHECK_TRUE("libfuturo.play.cumulative-ticks-positive",
                   result.cumulative_core_ticks > 0u);
    SDK_CHECK_U64("libfuturo.play.core-ticks-valid", 1u,
                  result.core_ticks_valid);
    SDK_CHECK_U64("libfuturo.play.stop-reason", LF_STOP_BUDGET_REACHED,
                  result.stop_reason);
    SDK_CHECK_U64("libfuturo.play.time-unit", LF_TIME_FRAME,
                  result.time_unit);
    SDK_CHECK_U64("libfuturo.play.core-tick-time-unit",
                  GN_LF_TIME_MVS_MASTER_TICK, result.core_tick_time_unit);
    SDK_CHECK_TRUE("libfuturo.play.video-written",
                   play_video_was_written(&buffers));
    SDK_CHECK_TRUE("libfuturo.play.video-canary-intact",
                   play_video_canary_intact(&buffers));
    SDK_CHECK_TRUE("libfuturo.play.audio-canary-intact",
                   play_audio_canary_intact(&buffers,
                                            result.audio_produced_samples));

    lf_run_request request;
    play_make_request(&buffers, 1u, &request);
    lf_run_result rejected;

    memset(&rejected, 0xcc, sizeof(rejected));
    rejected.struct_size = sizeof(rejected);
    SDK_CHECK_STATUS("libfuturo.play.null-instance", LF_INVALID_ARGUMENT,
                     gn_lf_advance(NULL, &request, &rejected));
    SDK_CHECK_TRUE("libfuturo.play.null-instance-rejected-record",
                   play_rejected_record_holds(&rejected));

    memset(&rejected, 0xcc, sizeof(rejected));
    rejected.struct_size = sizeof(rejected);
    SDK_CHECK_STATUS("libfuturo.play.null-request", LF_INVALID_ARGUMENT,
                     gn_lf_advance(instance, NULL, &rejected));
    SDK_CHECK_TRUE("libfuturo.play.null-request-rejected-record",
                   play_rejected_record_holds(&rejected));

    lf_run_request bad_request = request;
    bad_request.struct_size = sizeof(bad_request) - 1u;
    memset(&rejected, 0xcc, sizeof(rejected));
    rejected.struct_size = sizeof(rejected);
    SDK_CHECK_STATUS("libfuturo.play.request-struct-size",
                     LF_INVALID_ARGUMENT,
                     gn_lf_advance(instance, &bad_request, &rejected));
    SDK_CHECK_TRUE("libfuturo.play.request-struct-size-rejected-record",
                   play_rejected_record_holds(&rejected));

    /* An out/request overlap is rejected before the deterministic write, so
     * the shared storage must remain byte-identical to its sentinel. */
    const size_t overlap_size = sizeof(lf_run_result) + sizeof(lf_run_request);
    uint8_t *overlap = (uint8_t *)malloc(overlap_size);
    uint8_t *overlap_copy = (uint8_t *)malloc(overlap_size);
    SDK_CHECK_TRUE("libfuturo.play.overlap-buffer",
                   overlap != NULL && overlap_copy != NULL);
    if (overlap != NULL && overlap_copy != NULL) {
        memset(overlap, 0xcc, overlap_size);
        const size_t declared = sizeof(lf_run_result);
        memcpy(overlap, &declared, sizeof(declared));
        memcpy(overlap_copy, overlap, overlap_size);
        SDK_CHECK_STATUS("libfuturo.play.out-request-overlap",
                         LF_INVALID_ARGUMENT,
                         gn_lf_advance(instance,
                                       (const lf_run_request *)overlap,
                                       (lf_run_result *)overlap));
        SDK_CHECK_TRUE("libfuturo.play.out-request-overlap-untouched",
                       memcmp(overlap, overlap_copy, overlap_size) == 0);
    }
    free(overlap_copy);
    free(overlap);

    /* A later aliasing overlap leaves the deterministic rejected record as
     * written and fills no instance-derived fields (the instance has already
     * completed one unit, so a filled record would report 1). */
    lf_run_request alias_request;
    play_make_request(&buffers, 1u, &alias_request);
    memset(&rejected, 0xcc, sizeof(rejected));
    rejected.struct_size = sizeof(rejected);
    alias_request.video_data = (uint8_t *)&rejected;
    alias_request.video_capacity_bytes = sizeof(rejected);
    SDK_CHECK_STATUS("libfuturo.play.aliasing-overlap", LF_INVALID_ARGUMENT,
                     gn_lf_advance(instance, &alias_request, &rejected));
    SDK_CHECK_TRUE("libfuturo.play.aliasing-overlap-rejected-record",
                   play_rejected_record_holds(&rejected) &&
                       rejected.cumulative_units == 0u);

cleanup:
    play_buffers_free(&buffers);
    free(bundle);
    /* The fixture's first execution ran with P1 Start only, which does not
     * match the A or B write branch, so the instance is clean. */
    if (instance != NULL)
        SDK_CHECK_STATUS("libfuturo.play.smoke.destroy", LF_OK,
                         gn_lf_destroy(&instance));
}

static void play_input(void) {
    SDK_CASE("libfuturo.play.input");
    lf_instance *instance = NULL;
    uint8_t *bundle = NULL;
    size_t bundle_size = 0u;
    play_buffers buffers;
    memset(&buffers, 0, sizeof(buffers));

    bundle = play_public_bundle(&bundle_size);
    SDK_CHECK_TRUE("libfuturo.play.input.bundle", bundle != NULL);
    if (bundle == NULL) goto cleanup;
    SDK_CHECK_STATUS("libfuturo.play.input.create", LF_OK,
                     gn_lf_create(configuration_id, NULL, &instance));
    if (instance == NULL) goto cleanup;
    SDK_CHECK_STATUS("libfuturo.play.input.load", LF_OK,
                     play_load_public(instance, bundle, bundle_size));
    SDK_CHECK_TRUE("libfuturo.play.input.buffers",
                   play_buffers_alloc(&buffers));
    if (buffers.video == NULL || buffers.audio == NULL) goto cleanup;

    lf_input input;
    memset(&input, 0, sizeof(input));
    input.struct_size = sizeof(input);

    input.buttons = 0u;
    SDK_CHECK_STATUS("libfuturo.play.input.zero-accepted", LF_OK,
                     gn_lf_set_input(instance, &input));
    input.buttons = GN_MVS_INPUT_SUPPORTED_MASK;
    SDK_CHECK_STATUS("libfuturo.play.input.mask-accepted", LF_OK,
                     gn_lf_set_input(instance, &input));

    input.buttons = UINT32_C(0x00100000);
    SDK_CHECK_STATUS("libfuturo.play.input.bit20-rejected",
                     LF_INVALID_ARGUMENT,
                     gn_lf_set_input(instance, &input));
    input.buttons = UINT32_C(0x80000000);
    SDK_CHECK_STATUS("libfuturo.play.input.high-bit-rejected",
                     LF_INVALID_ARGUMENT,
                     gn_lf_set_input(instance, &input));
    input.buttons = UINT32_MAX;
    SDK_CHECK_STATUS("libfuturo.play.input.all-bits-rejected",
                     LF_INVALID_ARGUMENT,
                     gn_lf_set_input(instance, &input));

    input.buttons = 0u;
    input.struct_size = sizeof(input) - 1u;
    SDK_CHECK_STATUS("libfuturo.play.input.struct-size-rejected",
                     LF_INVALID_ARGUMENT,
                     gn_lf_set_input(instance, &input));
    SDK_CHECK_STATUS("libfuturo.play.input.null-input-rejected",
                     LF_INVALID_ARGUMENT, gn_lf_set_input(instance, NULL));
    SDK_CHECK_STATUS("libfuturo.play.input.null-instance-rejected",
                     LF_INVALID_ARGUMENT, gn_lf_set_input(NULL, &input));

    /* The rejected masks above leave the last accepted value held: the full
     * supported mask survives two completed advances. */
    lf_run_result result;
    SDK_CHECK_STATUS("libfuturo.play.input.held-advance-1", LF_OK,
                     play_advance(instance, &buffers, 1u, &result));
    SDK_CHECK_U64("libfuturo.play.input.held", GN_MVS_INPUT_SUPPORTED_MASK,
                  result.sampled_buttons);
    SDK_CHECK_STATUS("libfuturo.play.input.held-advance-2", LF_OK,
                     play_advance(instance, &buffers, 1u, &result));
    SDK_CHECK_U64("libfuturo.play.input.held-across-advances",
                  GN_MVS_INPUT_SUPPORTED_MASK, result.sampled_buttons);

    /* A rejected advance must not disturb the held mask. */
    memset(&input, 0, sizeof(input));
    input.struct_size = sizeof(input);
    input.buttons = GN_MVS_INPUT_P1_B;
    SDK_CHECK_STATUS("libfuturo.play.input.set-p1-b", LF_OK,
                     gn_lf_set_input(instance, &input));
    lf_run_result rejected;
    SDK_CHECK_STATUS("libfuturo.play.input.rejected-advance",
                     LF_INVALID_ARGUMENT,
                     play_advance(instance, &buffers, 0u, &rejected));
    SDK_CHECK_STATUS("libfuturo.play.input.held-after-rejection", LF_OK,
                     play_advance(instance, &buffers, 1u, &result));
    SDK_CHECK_U64("libfuturo.play.input.held-survives-rejection",
                  GN_MVS_INPUT_P1_B, result.sampled_buttons);

    /* A successful load clears the held mask and resets the counters. */
    SDK_CHECK_STATUS("libfuturo.play.input.reload", LF_OK,
                     play_load_public(instance, bundle, bundle_size));
    SDK_CHECK_STATUS("libfuturo.play.input.cleared-advance", LF_OK,
                     play_advance(instance, &buffers, 1u, &result));
    SDK_CHECK_U64("libfuturo.play.input.cleared-on-load", 0u,
                  result.sampled_buttons);
    SDK_CHECK_U64("libfuturo.play.input.reload-cumulative-units", 1u,
                  result.cumulative_units);

cleanup:
    play_buffers_free(&buffers);
    free(bundle);
    /* The first guest execution ran with the full supported mask, which does
     * not match the fixture's A or B write branch, so the instance is clean. */
    if (instance != NULL)
        SDK_CHECK_STATUS("libfuturo.play.input.destroy", LF_OK,
                         gn_lf_destroy(&instance));
}

typedef struct {
    uint8_t *bytes;
    size_t size;
} play_state;

static int play_state_capture(gn_instance *native, play_state *state) {
    memset(state, 0, sizeof(*state));
    size_t capacity = 0u;
    if (gn_state_capacity_v1(native, &capacity) != GN_STATUS_OK ||
        capacity == 0u)
        return 0;
    state->bytes = (uint8_t *)malloc(capacity);
    if (state->bytes == NULL) return 0;
    state->size = capacity;
    size_t written = 0u;
    gn_state_detail_v1 detail;
    memset(&detail, 0, sizeof(detail));
    if (gn_state_capture_v1(native, state->bytes, state->size, &written,
                            &detail, sizeof(detail)) != GN_STATUS_OK ||
        written != state->size) {
        free(state->bytes);
        memset(state, 0, sizeof(*state));
        return 0;
    }
    return 1;
}

static void play_state_free(play_state *state) {
    free(state->bytes);
    memset(state, 0, sizeof(*state));
}

static int play_state_matches(gn_instance *native, const play_state *baseline) {
    size_t capacity = 0u;
    if (gn_state_capacity_v1(native, &capacity) != GN_STATUS_OK ||
        capacity != baseline->size)
        return 0;
    uint8_t *current = (uint8_t *)malloc(capacity);
    if (current == NULL) return 0;
    size_t written = 0u;
    gn_state_detail_v1 detail;
    memset(&detail, 0, sizeof(detail));
    const int same =
        gn_state_capture_v1(native, current, capacity, &written, &detail,
                            sizeof(detail)) == GN_STATUS_OK &&
        written == baseline->size &&
        memcmp(current, baseline->bytes, baseline->size) == 0;
    free(current);
    return same;
}

static int play_buffers_pristine(const play_buffers *buffers) {
    for (size_t index = 0u; index < buffers->video_alloc; ++index) {
        if (buffers->video[index] != 0xa5u) return 0;
    }
    const uint8_t *bytes = (const uint8_t *)buffers->audio;
    const size_t audio_bytes = buffers->audio_alloc * sizeof(int16_t);
    for (size_t index = 0u; index < audio_bytes; ++index) {
        if (bytes[index] != 0x5au) return 0;
    }
    return 1;
}

/* Run one rejected advance and prove the deterministic record, zero work,
 * unchanged progress counters, pristine caller buffers and unchanged native
 * state. */
static int play_rejection_case(lf_instance *instance, gn_instance *native,
                               const lf_run_request *request,
                               lf_status expected_status,
                               const play_state *baseline,
                               const play_buffers *buffers) {
    lf_run_result result;
    memset(&result, 0xcc, sizeof(result));
    result.struct_size = sizeof(result);
    const lf_status status = gn_lf_advance(instance, request, &result);
    return status == expected_status &&
           result.struct_size == sizeof(result) &&
           result.stop_reason == LF_STOP_REJECTED &&
           result.actual_units == 0u && result.overshoot_units == 0u &&
           result.sampled_buttons == 0u && result.video_valid == 0u &&
           result.audio_valid == 0u && result.video_extent_bytes == 0u &&
           result.audio_produced_samples == 0u &&
           result.cumulative_units == 0u &&
           result.cumulative_core_ticks == 0u &&
           result.core_ticks_valid == 0u &&
           play_buffers_pristine(buffers) &&
           play_state_matches(native, baseline);
}

static void play_advance_limits(void) {
    SDK_CASE("libfuturo.play.advance-limits");
    lf_instance *instance = NULL;
    uint8_t *bundle = NULL;
    size_t bundle_size = 0u;
    play_buffers buffers;
    play_state baseline;
    memset(&buffers, 0, sizeof(buffers));
    memset(&baseline, 0, sizeof(baseline));

    bundle = play_public_bundle(&bundle_size);
    SDK_CHECK_TRUE("libfuturo.play.limits.bundle", bundle != NULL);
    if (bundle == NULL) goto cleanup;
    SDK_CHECK_STATUS("libfuturo.play.limits.create", LF_OK,
                     gn_lf_create(configuration_id, NULL, &instance));
    if (instance == NULL) goto cleanup;
    SDK_CHECK_STATUS("libfuturo.play.limits.load", LF_OK,
                     play_load_public(instance, bundle, bundle_size));
    SDK_CHECK_TRUE("libfuturo.play.limits.buffers",
                   play_buffers_alloc(&buffers));
    if (buffers.video == NULL || buffers.audio == NULL) goto cleanup;

    gn_instance *const native = gn_lf_test_native_instance(instance);
    SDK_CHECK_TRUE("libfuturo.play.limits.native", native != NULL);
    if (native == NULL) goto cleanup;
    SDK_CHECK_TRUE("libfuturo.play.limits.state-capture",
                   play_state_capture(native, &baseline));
    if (baseline.bytes == NULL) goto cleanup;

    lf_run_request base;
    play_make_request(&buffers, 1u, &base);
    lf_run_request variant;

    variant = base;
    variant.work_units = 0u;
    SDK_CHECK_TRUE("libfuturo.play.limits.zero-units",
                   play_rejection_case(instance, native, &variant,
                                       LF_INVALID_ARGUMENT, &baseline,
                                       &buffers));
    const gn_lf_error_detail zero_detail =
        gn_lf_test_last_detail(instance);
    SDK_CHECK_U64("libfuturo.play.limits.zero-units-detail-operation", 4u,
                  zero_detail.operation);
    SDK_CHECK_U64("libfuturo.play.limits.zero-units-detail-status",
                  LF_INVALID_ARGUMENT, zero_detail.status);

    variant = base;
    variant.work_units = 2u;
    SDK_CHECK_TRUE("libfuturo.play.limits.two-units",
                   play_rejection_case(instance, native, &variant,
                                       LF_LIMIT_EXCEEDED, &baseline, &buffers));

    variant = base;
    variant.video_data = NULL;
    SDK_CHECK_TRUE("libfuturo.play.limits.null-video",
                   play_rejection_case(instance, native, &variant,
                                       LF_INVALID_ARGUMENT, &baseline,
                                       &buffers));

    variant = base;
    variant.video_stride_bytes = PLAY_VIDEO_STRIDE - 1u;
    SDK_CHECK_TRUE("libfuturo.play.limits.short-stride",
                   play_rejection_case(instance, native, &variant,
                                       LF_BUFFER_TOO_SMALL, &baseline,
                                       &buffers));

    variant = base;
    variant.video_stride_bytes = SIZE_MAX;
    SDK_CHECK_TRUE("libfuturo.play.limits.overflow-stride",
                   play_rejection_case(instance, native, &variant,
                                       LF_BUFFER_TOO_SMALL, &baseline,
                                       &buffers));

    variant = base;
    variant.video_capacity_bytes = PLAY_VIDEO_BYTES - 1u;
    SDK_CHECK_TRUE("libfuturo.play.limits.short-video",
                   play_rejection_case(instance, native, &variant,
                                       LF_BUFFER_TOO_SMALL, &baseline,
                                       &buffers));

    variant = base;
    variant.audio_data = NULL;
    variant.audio_capacity_samples = PLAY_AUDIO_SAMPLES;
    SDK_CHECK_TRUE("libfuturo.play.limits.null-audio-nonzero",
                   play_rejection_case(instance, native, &variant,
                                       LF_INVALID_ARGUMENT, &baseline,
                                       &buffers));

    variant = base;
    variant.audio_capacity_samples = PLAY_AUDIO_SAMPLES - 1u;
    SDK_CHECK_TRUE("libfuturo.play.limits.odd-audio",
                   play_rejection_case(instance, native, &variant,
                                       LF_INVALID_ARGUMENT, &baseline,
                                       &buffers));

    variant = base;
    variant.audio_data =
        (int16_t *)(void *)((uint8_t *)buffers.audio + 1u);
    SDK_CHECK_TRUE("libfuturo.play.limits.misaligned-audio",
                   play_rejection_case(instance, native, &variant,
                                       LF_INVALID_ARGUMENT, &baseline,
                                       &buffers));

    variant = base;
    variant.audio_capacity_samples = SIZE_MAX - 1u;
    SDK_CHECK_TRUE("libfuturo.play.limits.overflow-audio",
                   play_rejection_case(instance, native, &variant,
                                       LF_INVALID_ARGUMENT, &baseline,
                                       &buffers));

    variant = base;
    variant.audio_capacity_samples = PLAY_AUDIO_SAMPLES - 2u;
    SDK_CHECK_TRUE("libfuturo.play.limits.short-audio",
                   play_rejection_case(instance, native, &variant,
                                       LF_BUFFER_TOO_SMALL, &baseline,
                                       &buffers));

    /* A later aliasing overlap leaves the deterministic rejected record as
     * written, fills no instance-derived fields and never reaches the core. */
    lf_run_result alias_out;
    memset(&alias_out, 0xcc, sizeof(alias_out));
    alias_out.struct_size = sizeof(alias_out);
    variant = base;
    variant.video_data = (uint8_t *)&alias_out;
    variant.video_capacity_bytes = sizeof(alias_out);
    SDK_CHECK_STATUS("libfuturo.play.limits.alias-video-out",
                     LF_INVALID_ARGUMENT,
                     gn_lf_advance(instance, &variant, &alias_out));
    SDK_CHECK_TRUE("libfuturo.play.limits.alias-video-out-record",
                   play_rejected_record_holds(&alias_out) &&
                       alias_out.cumulative_units == 0u &&
                       play_state_matches(native, &baseline));

    /* An out/request overlap is rejected before the deterministic write. */
    const size_t overlap_size = sizeof(lf_run_result) + sizeof(lf_run_request);
    uint8_t *overlap = (uint8_t *)malloc(overlap_size);
    uint8_t *overlap_copy = (uint8_t *)malloc(overlap_size);
    SDK_CHECK_TRUE("libfuturo.play.limits.overlap-buffer",
                   overlap != NULL && overlap_copy != NULL);
    if (overlap != NULL && overlap_copy != NULL) {
        memset(overlap, 0xcc, overlap_size);
        const size_t declared = sizeof(lf_run_result);
        memcpy(overlap, &declared, sizeof(declared));
        memcpy(overlap_copy, overlap, overlap_size);
        SDK_CHECK_STATUS("libfuturo.play.limits.out-request-overlap",
                         LF_INVALID_ARGUMENT,
                         gn_lf_advance(instance,
                                       (const lf_run_request *)overlap,
                                       (lf_run_result *)overlap));
        SDK_CHECK_TRUE("libfuturo.play.limits.out-request-overlap-untouched",
                       memcmp(overlap, overlap_copy, overlap_size) == 0);
    }
    free(overlap_copy);
    free(overlap);

    /* An out record that aliases the opaque instance must be rejected before
     * the deterministic write. The base case below is a size-gate case: it
     * makes out->struct_size read instance->native, which is never the record
     * size, so it exercises the untouched-out rejection, not the
     * provider-memory overlap check (IN-05). The offset case is the
     * load-bearing regression: it makes out->struct_size read cumulative_units,
     * which is set to sizeof(lf_run_result) so the size gate passes and only
     * the overlap predicate can reject it; the write it prevents would
     * overflow the 120-byte instance record. */
    struct lf_instance instance_snapshot;
    memcpy(&instance_snapshot, instance, sizeof(instance_snapshot));
    lf_run_result *const instance_base_out =
        (lf_run_result *)(void *)instance;
    SDK_CHECK_STATUS("libfuturo.play.limits.alias-instance-base",
                     LF_INVALID_ARGUMENT,
                     gn_lf_advance(instance, &base, instance_base_out));
    SDK_CHECK_TRUE("libfuturo.play.limits.alias-instance-base-untouched",
                   memcmp(instance, &instance_snapshot,
                          sizeof(instance_snapshot)) == 0);

    instance->cumulative_units = (uint64_t)sizeof(lf_run_result);
    memcpy(&instance_snapshot, instance, sizeof(instance_snapshot));
    lf_run_result *const instance_offset_out = (lf_run_result *)(void *)(
        (uint8_t *)instance +
        offsetof(struct lf_instance, cumulative_units));
    SDK_CHECK_STATUS("libfuturo.play.limits.alias-instance-offset",
                     LF_INVALID_ARGUMENT,
                     gn_lf_advance(instance, &base, instance_offset_out));
    SDK_CHECK_TRUE("libfuturo.play.limits.alias-instance-offset-untouched",
                   memcmp(instance, &instance_snapshot,
                          sizeof(instance_snapshot)) == 0);
    instance->cumulative_units = 0u;

    /* The rejections did not mutate the machine: a valid advance still runs
     * and writes both outputs. */
    lf_run_result result;
    SDK_CHECK_STATUS("libfuturo.play.limits.valid-after-rejections", LF_OK,
                     play_advance(instance, &buffers, 1u, &result));
    SDK_CHECK_U64("libfuturo.play.limits.valid-actual-units", 1u,
                  result.actual_units);
    SDK_CHECK_TRUE("libfuturo.play.limits.valid-video-written",
                   play_video_was_written(&buffers));
    SDK_CHECK_TRUE("libfuturo.play.limits.valid-audio-written",
                   result.audio_produced_samples > 0u);
    SDK_CHECK_TRUE("libfuturo.play.limits.valid-state-changed",
                   !play_state_matches(native, &baseline));

cleanup:
    play_state_free(&baseline);
    play_buffers_free(&buffers);
    free(bundle);
    /* No input is held, so the guest takes its no-write branch. */
    if (instance != NULL)
        SDK_CHECK_STATUS("libfuturo.play.limits.destroy", LF_OK,
                         gn_lf_destroy(&instance));
}

static void play_video(void) {
    SDK_CASE("libfuturo.play.video");
    uint8_t *bundle = NULL;
    size_t bundle_size = 0u;
    uint8_t *fault_bundle = NULL;
    size_t fault_bundle_size = 0u;
    lf_instance *default_single = NULL;
    lf_instance *default_padded = NULL;
    lf_instance *rgb24_single = NULL;
    lf_instance *rgb24_padded = NULL;
    lf_instance *native_instance = NULL;
    lf_instance *faulting = NULL;
    play_video_buffer default_buffer;
    play_video_buffer default_padded_buffer;
    play_video_buffer rgb24_buffer;
    play_video_buffer rgb24_padded_buffer;
    play_video_buffer native_buffer;
    play_video_buffer fault_buffer;
    play_allocator allocator;
    memset(&default_buffer, 0, sizeof(default_buffer));
    memset(&default_padded_buffer, 0, sizeof(default_padded_buffer));
    memset(&rgb24_buffer, 0, sizeof(rgb24_buffer));
    memset(&rgb24_padded_buffer, 0, sizeof(rgb24_padded_buffer));
    memset(&native_buffer, 0, sizeof(native_buffer));
    memset(&fault_buffer, 0, sizeof(fault_buffer));
    memset(&allocator, 0, sizeof(allocator));

    bundle = play_public_bundle(&bundle_size);
    SDK_CHECK_TRUE("libfuturo.play.video.bundle", bundle != NULL);
    if (bundle == NULL) goto cleanup;

    /* Default configuration at the minimum stride. */
    default_single =
        play_video_instance(bundle, bundle_size, configuration_id, NULL);
    SDK_CHECK_TRUE("libfuturo.play.video.default-instance",
                   default_single != NULL);
    SDK_CHECK_TRUE("libfuturo.play.video.default-buffer",
                   play_video_buffer_alloc(&default_buffer, PLAY_VIDEO_STRIDE,
                                           sizeof(uint32_t)));
    if (default_single == NULL || default_buffer.bytes == NULL) goto cleanup;

    lf_run_result result;
    SDK_CHECK_STATUS("libfuturo.play.video.default-advance", LF_OK,
                     play_advance_video(default_single, &default_buffer,
                                        &result));
    SDK_CHECK_U64("libfuturo.play.video.default-format",
                  GN_LF_VIDEO_XRGB8888, result.video_format);
    SDK_CHECK_U64("libfuturo.play.video.default-valid", 1u,
                  result.video_valid);
    SDK_CHECK_U64("libfuturo.play.video.default-extent",
                  (size_t)PLAY_VIDEO_STRIDE * (size_t)PLAY_VIDEO_HEIGHT,
                  result.video_extent_bytes);
    SDK_CHECK_TRUE("libfuturo.play.video.default-written",
                   play_video_buffer_written(&default_buffer));
    SDK_CHECK_TRUE("libfuturo.play.video.default-canary",
                   play_video_buffer_intact(&default_buffer,
                                            sizeof(uint32_t)));

    /* The same configuration honors a padded caller stride. */
    default_padded =
        play_video_instance(bundle, bundle_size, configuration_id, NULL);
    SDK_CHECK_TRUE("libfuturo.play.video.default-padded-instance",
                   default_padded != NULL);
    SDK_CHECK_TRUE("libfuturo.play.video.default-padded-buffer",
                   play_video_buffer_alloc(&default_padded_buffer,
                                           PLAY_VIDEO_STRIDE_PADDED,
                                           sizeof(uint32_t)));
    if (default_padded == NULL || default_padded_buffer.bytes == NULL)
        goto cleanup;
    SDK_CHECK_STATUS("libfuturo.play.video.default-padded-advance", LF_OK,
                     play_advance_video(default_padded,
                                        &default_padded_buffer, &result));
    SDK_CHECK_U64("libfuturo.play.video.default-padded-stride",
                  PLAY_VIDEO_STRIDE_PADDED, result.video_stride_bytes);
    SDK_CHECK_U64(
        "libfuturo.play.video.default-padded-extent",
        (size_t)PLAY_VIDEO_STRIDE_PADDED * (size_t)(PLAY_VIDEO_HEIGHT - 1) +
            (size_t)PLAY_VIDEO_STRIDE,
        result.video_extent_bytes);
    SDK_CHECK_TRUE("libfuturo.play.video.default-padded-same-pixels",
                   play_video_rows_equal(&default_buffer,
                                         &default_padded_buffer,
                                         sizeof(uint32_t)));
    SDK_CHECK_TRUE("libfuturo.play.video.default-padded-canary",
                   play_video_buffer_intact(&default_padded_buffer,
                                            sizeof(uint32_t)));

    /* RGB24 at the minimum stride, through a counting host allocator. The
     * record and the staging buffer are the only two allocations, and no
     * advance allocates. */
    lf_create_options options = {
        sizeof(lf_create_options),
        play_test_allocate,
        play_test_deallocate,
        &allocator,
    };
    rgb24_single = play_video_instance(bundle, bundle_size,
                                       rgb24_configuration_id, &options);
    SDK_CHECK_TRUE("libfuturo.play.video.rgb24-instance",
                   rgb24_single != NULL);
    SDK_CHECK_U64("libfuturo.play.video.rgb24-host-allocations", 2u,
                  allocator.allocations);
    SDK_CHECK_TRUE("libfuturo.play.video.rgb24-buffer",
                   play_video_buffer_alloc(&rgb24_buffer,
                                           PLAY_VIDEO_RGB24_STRIDE, 3u));
    if (rgb24_single == NULL || rgb24_buffer.bytes == NULL) goto cleanup;
    SDK_CHECK_STATUS("libfuturo.play.video.rgb24-advance", LF_OK,
                     play_advance_video(rgb24_single, &rgb24_buffer, &result));
    SDK_CHECK_U64("libfuturo.play.video.rgb24-format", LF_VIDEO_RGB24,
                  result.video_format);
    SDK_CHECK_U64("libfuturo.play.video.rgb24-valid", 1u,
                  result.video_valid);
    SDK_CHECK_U64("libfuturo.play.video.rgb24-extent",
                  (size_t)PLAY_VIDEO_RGB24_STRIDE *
                      (size_t)PLAY_VIDEO_HEIGHT,
                  result.video_extent_bytes);
    SDK_CHECK_U64("libfuturo.play.video.rgb24-no-per-frame-allocation", 2u,
                  allocator.allocations);
    SDK_CHECK_TRUE("libfuturo.play.video.rgb24-written",
                   play_video_buffer_written(&rgb24_buffer));
    SDK_CHECK_TRUE("libfuturo.play.video.rgb24-canary",
                   play_video_buffer_intact(&rgb24_buffer, 3u));

    /* RGB24 honors a padded caller stride. */
    rgb24_padded = play_video_instance(bundle, bundle_size,
                                       rgb24_configuration_id, NULL);
    SDK_CHECK_TRUE("libfuturo.play.video.rgb24-padded-instance",
                   rgb24_padded != NULL);
    SDK_CHECK_TRUE("libfuturo.play.video.rgb24-padded-buffer",
                   play_video_buffer_alloc(&rgb24_padded_buffer,
                                           PLAY_VIDEO_RGB24_STRIDE_PADDED,
                                           3u));
    if (rgb24_padded == NULL || rgb24_padded_buffer.bytes == NULL)
        goto cleanup;
    SDK_CHECK_STATUS("libfuturo.play.video.rgb24-padded-advance", LF_OK,
                     play_advance_video(rgb24_padded, &rgb24_padded_buffer,
                                        &result));
    SDK_CHECK_U64(
        "libfuturo.play.video.rgb24-padded-extent",
        (size_t)PLAY_VIDEO_RGB24_STRIDE_PADDED *
                (size_t)(PLAY_VIDEO_HEIGHT - 1) +
            (size_t)PLAY_VIDEO_RGB24_STRIDE,
        result.video_extent_bytes);
    SDK_CHECK_TRUE("libfuturo.play.video.rgb24-padded-same-pixels",
                   play_video_rows_equal(&rgb24_buffer,
                                         &rgb24_padded_buffer, 3u));
    SDK_CHECK_TRUE("libfuturo.play.video.rgb24-padded-canary",
                   play_video_buffer_intact(&rgb24_padded_buffer, 3u));

    /* The oracle: a second default instance advanced through the native API
     * with the same seeded backdrop and input. */
    native_instance =
        play_video_instance(bundle, bundle_size, configuration_id, NULL);
    SDK_CHECK_TRUE("libfuturo.play.video.native-instance",
                   native_instance != NULL);
    SDK_CHECK_TRUE("libfuturo.play.video.native-buffer",
                   play_video_buffer_alloc(&native_buffer, PLAY_VIDEO_STRIDE,
                                           sizeof(uint32_t)));
    if (native_instance == NULL || native_buffer.bytes == NULL) goto cleanup;
    gn_mvs_frame_result_v1 native_result;
    SDK_CHECK_TRUE("libfuturo.play.video.native-reference",
                   play_native_reference(native_instance, &native_buffer,
                                         &native_result));
    const uint32_t backdrop =
        play_native_pixel(native_buffer.bytes, native_buffer.stride,
                          PLAY_VIDEO_WIDTH - 1u, PLAY_VIDEO_HEIGHT - 1u);
    SDK_CHECK_TRUE(
        "libfuturo.play.video.oracle-non-degenerate",
        ((backdrop >> 16) & UINT32_C(0xff)) !=
            (backdrop & UINT32_C(0xff)));
    SDK_CHECK_TRUE("libfuturo.play.video.rgb24-matches-native",
                   play_rgb24_matches_native(&rgb24_buffer, &native_buffer));
    SDK_CHECK_TRUE(
        "libfuturo.play.video.rgb24-padded-matches-native",
        play_rgb24_matches_native(&rgb24_padded_buffer, &native_buffer));

    /* Destroy the counting instance: both allocations are released. */
    SDK_CHECK_STATUS("libfuturo.play.video.rgb24-destroy", LF_OK,
                     gn_lf_destroy(&rgb24_single));
    SDK_CHECK_U64("libfuturo.play.video.rgb24-host-deallocations", 2u,
                  allocator.deallocations);

    /* A native guest fault must leave the caller buffer untouched. */
    fault_bundle = play_faulting_bundle(&fault_bundle_size);
    SDK_CHECK_TRUE("libfuturo.play.video.fault-bundle", fault_bundle != NULL);
    faulting = play_video_instance(fault_bundle, fault_bundle_size,
                                   rgb24_configuration_id, NULL);
    SDK_CHECK_TRUE("libfuturo.play.video.fault-instance", faulting != NULL);
    SDK_CHECK_TRUE("libfuturo.play.video.fault-buffer",
                   play_video_buffer_alloc(&fault_buffer,
                                           PLAY_VIDEO_RGB24_STRIDE, 3u));
    if (faulting != NULL && fault_buffer.bytes != NULL) {
        (void)play_advance_video(faulting, &fault_buffer, &result);
        SDK_CHECK_U64("libfuturo.play.video.fault-video-valid", 0u,
                      result.video_valid);
        SDK_CHECK_TRUE("libfuturo.play.video.fault-caller-untouched",
                       play_video_buffer_pristine(&fault_buffer));
    }

cleanup:
    play_video_buffer_free(&fault_buffer);
    play_video_buffer_free(&native_buffer);
    play_video_buffer_free(&rgb24_padded_buffer);
    play_video_buffer_free(&rgb24_buffer);
    play_video_buffer_free(&default_padded_buffer);
    play_video_buffer_free(&default_buffer);
    free(fault_bundle);
    free(bundle);
    /* Every instance below either never advanced or advanced without a guest
     * SRAM write, so the stock destroy must succeed. */
    if (faulting != NULL)
        SDK_CHECK_STATUS("libfuturo.play.video.faulting-destroy", LF_OK,
                         gn_lf_destroy(&faulting));
    if (native_instance != NULL)
        SDK_CHECK_STATUS("libfuturo.play.video.native-destroy", LF_OK,
                         gn_lf_destroy(&native_instance));
    if (rgb24_padded != NULL)
        SDK_CHECK_STATUS("libfuturo.play.video.rgb24-padded-destroy", LF_OK,
                         gn_lf_destroy(&rgb24_padded));
    if (rgb24_single != NULL)
        SDK_CHECK_STATUS("libfuturo.play.video.rgb24-single-destroy", LF_OK,
                         gn_lf_destroy(&rgb24_single));
    if (default_padded != NULL)
        SDK_CHECK_STATUS("libfuturo.play.video.default-padded-destroy", LF_OK,
                         gn_lf_destroy(&default_padded));
    if (default_single != NULL)
        SDK_CHECK_STATUS("libfuturo.play.video.default-single-destroy", LF_OK,
                         gn_lf_destroy(&default_single));
}

static void play_audio(void) {
    SDK_CASE("libfuturo.play.audio");
    uint8_t *bundle = NULL;
    size_t bundle_size = 0u;
    lf_instance *instance = NULL;
    lf_instance *reference = NULL;
    lf_instance *discard = NULL;
    play_buffers buffers;
    play_buffers discard_buffers;
    play_video_buffer reference_video;
    const size_t reference_audio_alloc =
        PLAY_AUDIO_SAMPLES + PLAY_AUDIO_CANARY_SAMPLES;
    int16_t *reference_audio = NULL;
    memset(&buffers, 0, sizeof(buffers));
    memset(&discard_buffers, 0, sizeof(discard_buffers));
    memset(&reference_video, 0, sizeof(reference_video));

    bundle = play_public_bundle(&bundle_size);
    SDK_CHECK_TRUE("libfuturo.play.audio.bundle", bundle != NULL);
    if (bundle == NULL) goto cleanup;
    instance = play_video_instance(bundle, bundle_size, configuration_id, NULL);
    SDK_CHECK_TRUE("libfuturo.play.audio.instance", instance != NULL);
    SDK_CHECK_TRUE("libfuturo.play.audio.buffers",
                   play_buffers_alloc(&buffers));
    if (instance == NULL || buffers.video == NULL || buffers.audio == NULL)
        goto cleanup;

    /* The queried native capacity is the single source of truth; the profile
     * declares the same frame count in scalar int16_t channel values. */
    gn_instance *const native = gn_lf_test_native_instance(instance);
    SDK_CHECK_TRUE("libfuturo.play.audio.native", native != NULL);
    if (native == NULL) goto cleanup;
    size_t capacity_frames = 0u;
    SDK_CHECK_STATUS("libfuturo.play.audio.capacity-query", GN_STATUS_OK,
                     gn_mvs_audio_capacity_v1(native, &capacity_frames));
    SDK_CHECK_U64("libfuturo.play.audio.capacity-native",
                  GN_MVS_AUDIO_CAPACITY_FRAMES_V1, capacity_frames);
    lf_profile profile;
    memset(&profile, 0, sizeof(profile));
    profile.struct_size = sizeof(profile);
    SDK_CHECK_STATUS("libfuturo.play.audio.profile", LF_OK,
                     gn_lf_get_profile(NULL, configuration_id, &profile));
    SDK_CHECK_U64("libfuturo.play.audio.profile-samples", 1624u,
                  profile.max_audio_samples_per_call);
    SDK_CHECK_U64("libfuturo.play.audio.capacity-scalar",
                  profile.max_audio_samples_per_call, capacity_frames * 2u);

    /* Every capacity rejection leaves the machine intact and writes nothing. */
    play_state baseline;
    memset(&baseline, 0, sizeof(baseline));
    SDK_CHECK_TRUE("libfuturo.play.audio.state-capture",
                   play_state_capture(native, &baseline));
    if (baseline.bytes == NULL) goto cleanup;

    lf_run_request base;
    play_make_request(&buffers, 1u, &base);
    lf_run_request variant;

    variant = base;
    variant.audio_capacity_samples = PLAY_AUDIO_SAMPLES - 1u;
    SDK_CHECK_TRUE("libfuturo.play.audio.odd-capacity",
                   play_rejection_case(instance, native, &variant,
                                       LF_INVALID_ARGUMENT, &baseline,
                                       &buffers));
    variant = base;
    variant.audio_capacity_samples = PLAY_AUDIO_SAMPLES - 2u;
    SDK_CHECK_TRUE("libfuturo.play.audio.short-capacity",
                   play_rejection_case(instance, native, &variant,
                                       LF_BUFFER_TOO_SMALL, &baseline,
                                       &buffers));
    variant = base;
    variant.audio_data = NULL;
    variant.audio_capacity_samples = PLAY_AUDIO_SAMPLES;
    SDK_CHECK_TRUE("libfuturo.play.audio.null-pointer-capacity",
                   play_rejection_case(instance, native, &variant,
                                       LF_INVALID_ARGUMENT, &baseline,
                                       &buffers));
    variant = base;
    variant.audio_data = (int16_t *)(void *)((uint8_t *)buffers.audio + 1u);
    SDK_CHECK_TRUE("libfuturo.play.audio.misaligned",
                   play_rejection_case(instance, native, &variant,
                                       LF_INVALID_ARGUMENT, &baseline,
                                       &buffers));
    play_state_free(&baseline);

    /* One valid frame delivers the exact scalar count and leaves the tail. */
    lf_run_result result;
    SDK_CHECK_STATUS("libfuturo.play.audio.advance", LF_OK,
                     play_advance(instance, &buffers, 1u, &result));
    SDK_CHECK_U64("libfuturo.play.audio.valid", 1u, result.audio_valid);
    SDK_CHECK_TRUE("libfuturo.play.audio.produced-even",
                   result.audio_produced_samples % 2u == 0u);
    SDK_CHECK_TRUE("libfuturo.play.audio.produced-positive",
                   result.audio_produced_samples > 0u);
    SDK_CHECK_TRUE("libfuturo.play.audio.produced-bounded",
                   result.audio_produced_samples <= PLAY_AUDIO_SAMPLES);
    SDK_CHECK_U64("libfuturo.play.audio.encoding", LF_AUDIO_S16_NATIVE,
                  result.audio_encoding);
    SDK_CHECK_U64("libfuturo.play.audio.layout", LF_AUDIO_INTERLEAVED,
                  result.audio_layout);
    SDK_CHECK_U64("libfuturo.play.audio.rate-numerator", 48000u,
                  result.audio_rate_numerator);
    SDK_CHECK_U64("libfuturo.play.audio.rate-denominator", 1u,
                  result.audio_rate_denominator);
    SDK_CHECK_U64("libfuturo.play.audio.channels", 2u,
                  result.audio_channels);
    SDK_CHECK_TRUE("libfuturo.play.audio.canary",
                   play_audio_canary_intact(&buffers,
                                            result.audio_produced_samples));
    const size_t produced_samples = result.audio_produced_samples;
    const uint64_t valid_units = result.cumulative_units;
    const uint64_t valid_ticks = result.cumulative_core_ticks;
    const lf_stop_reason valid_stop = result.stop_reason;

    /* The native reference proves the provider delivered the same PCM. */
    reference =
        play_video_instance(bundle, bundle_size, configuration_id, NULL);
    SDK_CHECK_TRUE("libfuturo.play.audio.reference-instance",
                   reference != NULL);
    SDK_CHECK_TRUE("libfuturo.play.audio.reference-video",
                   play_video_buffer_alloc(&reference_video, PLAY_VIDEO_STRIDE,
                                           sizeof(uint32_t)));
    reference_audio =
        (int16_t *)malloc(reference_audio_alloc * sizeof(int16_t));
    SDK_CHECK_TRUE("libfuturo.play.audio.reference-audio",
                   reference_audio != NULL);
    if (reference == NULL || reference_video.bytes == NULL ||
        reference_audio == NULL)
        goto cleanup;
    memset(reference_audio, 0x5a, reference_audio_alloc * sizeof(int16_t));
    gn_mvs_frame_result_v1 native_result;
    SDK_CHECK_STATUS("libfuturo.play.audio.reference-status", GN_STATUS_OK,
                     play_native_frame(reference, &reference_video,
                                       reference_audio,
                                       GN_MVS_AUDIO_CAPACITY_FRAMES_V1,
                                       &native_result));
    SDK_CHECK_U64("libfuturo.play.audio.generated-equals-delivered",
                  native_result.audio_frames_generated,
                  native_result.audio_frames_delivered);
    SDK_CHECK_U64("libfuturo.play.audio.discarded", 0u,
                  native_result.audio_frames_discarded);
    SDK_CHECK_U64("libfuturo.play.audio.produced-matches-native",
                  native_result.audio_frames_delivered * 2u, produced_samples);
    SDK_CHECK_TRUE(
        "libfuturo.play.audio.pcm-matches-native",
        produced_samples == native_result.audio_frames_delivered * 2u &&
            memcmp(buffers.audio, reference_audio,
                   produced_samples * sizeof(int16_t)) == 0);

    /* The null-audio discard path advances the same video and guest time. */
    discard = play_video_instance(bundle, bundle_size, configuration_id, NULL);
    SDK_CHECK_TRUE("libfuturo.play.audio.discard-instance", discard != NULL);
    SDK_CHECK_TRUE("libfuturo.play.audio.discard-buffers",
                   play_buffers_alloc(&discard_buffers));
    if (discard == NULL || discard_buffers.video == NULL) goto cleanup;
    lf_run_request discard_request;
    play_make_request(&discard_buffers, 1u, &discard_request);
    discard_request.audio_data = NULL;
    discard_request.audio_capacity_samples = 0u;
    lf_run_result discard_result;
    memset(&discard_result, 0, sizeof(discard_result));
    discard_result.struct_size = sizeof(discard_result);
    SDK_CHECK_STATUS("libfuturo.play.audio.discard-advance", LF_OK,
                     gn_lf_advance(discard, &discard_request,
                                   &discard_result));
    SDK_CHECK_U64("libfuturo.play.audio.discard-audio-valid", 0u,
                  discard_result.audio_valid);
    SDK_CHECK_U64("libfuturo.play.audio.discard-produced", 0u,
                  discard_result.audio_produced_samples);
    SDK_CHECK_U64("libfuturo.play.audio.discard-units", valid_units,
                  discard_result.cumulative_units);
    SDK_CHECK_U64("libfuturo.play.audio.discard-ticks", valid_ticks,
                  discard_result.cumulative_core_ticks);
    SDK_CHECK_U64("libfuturo.play.audio.discard-stop", valid_stop,
                  discard_result.stop_reason);
    SDK_CHECK_TRUE("libfuturo.play.audio.discard-video-matches",
                   memcmp(buffers.video, discard_buffers.video,
                          PLAY_VIDEO_BYTES) == 0);

cleanup:
    free(reference_audio);
    play_video_buffer_free(&reference_video);
    play_buffers_free(&discard_buffers);
    play_buffers_free(&buffers);
    free(bundle);
    /* No input is held in this suite, so no guest SRAM write occurred. */
    if (discard != NULL)
        SDK_CHECK_STATUS("libfuturo.play.audio.discard-destroy", LF_OK,
                         gn_lf_destroy(&discard));
    if (reference != NULL)
        SDK_CHECK_STATUS("libfuturo.play.audio.reference-destroy", LF_OK,
                         gn_lf_destroy(&reference));
    if (instance != NULL)
        SDK_CHECK_STATUS("libfuturo.play.audio.destroy", LF_OK,
                         gn_lf_destroy(&instance));
}

static void play_time(void) {
    SDK_CASE("libfuturo.play.time");
    uint8_t *bundle = NULL;
    size_t bundle_size = 0u;
    uint8_t *fault_bundle = NULL;
    size_t fault_bundle_size = 0u;
    lf_instance *instance = NULL;
    lf_instance *reference = NULL;
    lf_instance *faulting = NULL;
    lf_instance *fault_reference = NULL;
    play_video_buffer buffer;
    play_video_buffer reference_buffer;
    play_video_buffer fault_buffer;
    play_video_buffer fault_reference_buffer;
    memset(&buffer, 0, sizeof(buffer));
    memset(&reference_buffer, 0, sizeof(reference_buffer));
    memset(&fault_buffer, 0, sizeof(fault_buffer));
    memset(&fault_reference_buffer, 0, sizeof(fault_reference_buffer));

    lf_profile profile;
    memset(&profile, 0, sizeof(profile));
    profile.struct_size = sizeof(profile);
    SDK_CHECK_STATUS("libfuturo.play.time.profile", LF_OK,
                     gn_lf_get_profile(NULL, configuration_id, &profile));
    SDK_CHECK_U64("libfuturo.play.time.cadence-numerator", 15625u,
                  profile.frame_rate_numerator);
    SDK_CHECK_U64("libfuturo.play.time.cadence-denominator", 264u,
                  profile.frame_rate_denominator);

    bundle = play_public_bundle(&bundle_size);
    SDK_CHECK_TRUE("libfuturo.play.time.bundle", bundle != NULL);
    if (bundle == NULL) goto cleanup;
    instance = play_video_instance(bundle, bundle_size, configuration_id, NULL);
    reference = play_video_instance(bundle, bundle_size, configuration_id, NULL);
    SDK_CHECK_TRUE("libfuturo.play.time.instance", instance != NULL);
    SDK_CHECK_TRUE("libfuturo.play.time.reference-instance",
                   reference != NULL);
    SDK_CHECK_TRUE("libfuturo.play.time.buffer",
                   play_video_buffer_alloc(&buffer, PLAY_VIDEO_STRIDE,
                                           sizeof(uint32_t)));
    SDK_CHECK_TRUE("libfuturo.play.time.reference-buffer",
                   play_video_buffer_alloc(&reference_buffer, PLAY_VIDEO_STRIDE,
                                           sizeof(uint32_t)));
    if (instance == NULL || reference == NULL || buffer.bytes == NULL ||
        reference_buffer.bytes == NULL)
        goto cleanup;

    /* Nothing has advanced yet: a preflight rejection reports the reset
     * counters copied from the instance and the declared time units. */
    lf_run_result result;
    SDK_CHECK_STATUS("libfuturo.play.time.before-advance", LF_INVALID_ARGUMENT,
                     play_advance_video_units(instance, &buffer, 0u, &result));
    SDK_CHECK_U64("libfuturo.play.time.before-units", 0u,
                  result.cumulative_units);
    SDK_CHECK_U64("libfuturo.play.time.before-ticks", 0u,
                  result.cumulative_core_ticks);
    SDK_CHECK_U64("libfuturo.play.time.before-valid", 0u,
                  result.core_ticks_valid);
    SDK_CHECK_U64("libfuturo.play.time.rejection-time-unit", LF_TIME_FRAME,
                  result.time_unit);
    SDK_CHECK_U64("libfuturo.play.time.rejection-core-tick-unit",
                  GN_LF_TIME_MVS_MASTER_TICK, result.core_tick_time_unit);

    /* One frame: the provider total is the native elapsed value exactly. */
    gn_mvs_frame_result_v1 native_one;
    SDK_CHECK_TRUE(
        "libfuturo.play.time.native-one",
        play_native_frame(reference, &reference_buffer, NULL, 0u, &native_one) ==
                GN_STATUS_OK &&
            native_one.video_pixels_produced ==
                (size_t)PLAY_VIDEO_WIDTH * (size_t)PLAY_VIDEO_HEIGHT);
    SDK_CHECK_STATUS("libfuturo.play.time.advance-one", LF_OK,
                     play_advance_video(instance, &buffer, &result));
    SDK_CHECK_U64("libfuturo.play.time.units-one", 1u,
                  result.cumulative_units);
    SDK_CHECK_U64("libfuturo.play.time.actual-units-one", 1u,
                  result.actual_units);
    SDK_CHECK_U64("libfuturo.play.time.ticks-one", native_one.elapsed_cycles,
                  result.cumulative_core_ticks);
    SDK_CHECK_U64("libfuturo.play.time.valid-one", 1u, result.core_ticks_valid);
    SDK_CHECK_U64("libfuturo.play.time.frame-time-unit", LF_TIME_FRAME,
                  result.time_unit);
    SDK_CHECK_U64("libfuturo.play.time.frame-core-tick-unit",
                  GN_LF_TIME_MVS_MASTER_TICK, result.core_tick_time_unit);

    /* Two frames: the provider total is the sum of both native results. */
    gn_mvs_frame_result_v1 native_two;
    SDK_CHECK_TRUE(
        "libfuturo.play.time.native-two",
        play_native_frame(reference, &reference_buffer, NULL, 0u, &native_two) ==
                GN_STATUS_OK &&
            native_two.video_pixels_produced ==
                (size_t)PLAY_VIDEO_WIDTH * (size_t)PLAY_VIDEO_HEIGHT);
    SDK_CHECK_STATUS("libfuturo.play.time.advance-two", LF_OK,
                     play_advance_video(instance, &buffer, &result));
    SDK_CHECK_U64("libfuturo.play.time.units-two", 2u,
                  result.cumulative_units);
    SDK_CHECK_U64("libfuturo.play.time.ticks-two",
                  native_one.elapsed_cycles + native_two.elapsed_cycles,
                  result.cumulative_core_ticks);
    SDK_CHECK_TRUE("libfuturo.play.time.not-frames-times-budget",
                   result.cumulative_core_ticks != UINT64_C(2) * UINT64_C(202752));
    const uint64_t two_frame_ticks = result.cumulative_core_ticks;

    /* A rejected advance changes no counter. */
    SDK_CHECK_STATUS("libfuturo.play.time.rejection", LF_INVALID_ARGUMENT,
                     play_advance_video_units(instance, &buffer, 0u, &result));
    SDK_CHECK_U64("libfuturo.play.time.rejection-units", 2u,
                  result.cumulative_units);
    SDK_CHECK_U64("libfuturo.play.time.rejection-ticks", two_frame_ticks,
                  result.cumulative_core_ticks);
    SDK_CHECK_U64("libfuturo.play.time.rejection-valid", 1u,
                  result.core_ticks_valid);

    /* A successful load resets every counter. */
    SDK_CHECK_STATUS("libfuturo.play.time.reload", LF_OK,
                     play_load_public(instance, bundle, bundle_size));
    SDK_CHECK_STATUS("libfuturo.play.time.after-reload", LF_INVALID_ARGUMENT,
                     play_advance_video_units(instance, &buffer, 0u, &result));
    SDK_CHECK_U64("libfuturo.play.time.reload-units", 0u,
                  result.cumulative_units);
    SDK_CHECK_U64("libfuturo.play.time.reload-ticks", 0u,
                  result.cumulative_core_ticks);
    SDK_CHECK_U64("libfuturo.play.time.reload-valid", 0u,
                  result.core_ticks_valid);

    /* A faulting guest contributes its partial elapsed cycles and completes
     * no unit; the partial value is not a whole frame budget. */
    fault_bundle = play_faulting_bundle(&fault_bundle_size);
    SDK_CHECK_TRUE("libfuturo.play.time.fault-bundle", fault_bundle != NULL);
    if (fault_bundle == NULL) goto cleanup;
    faulting = play_video_instance(fault_bundle, fault_bundle_size,
                                   configuration_id, NULL);
    fault_reference = play_video_instance(fault_bundle, fault_bundle_size,
                                          configuration_id, NULL);
    SDK_CHECK_TRUE("libfuturo.play.time.fault-instance", faulting != NULL);
    SDK_CHECK_TRUE("libfuturo.play.time.fault-reference-instance",
                   fault_reference != NULL);
    SDK_CHECK_TRUE("libfuturo.play.time.fault-buffer",
                   play_video_buffer_alloc(&fault_buffer, PLAY_VIDEO_STRIDE,
                                           sizeof(uint32_t)));
    SDK_CHECK_TRUE("libfuturo.play.time.fault-reference-buffer",
                   play_video_buffer_alloc(&fault_reference_buffer,
                                           PLAY_VIDEO_STRIDE,
                                           sizeof(uint32_t)));
    if (faulting == NULL || fault_reference == NULL ||
        fault_buffer.bytes == NULL || fault_reference_buffer.bytes == NULL)
        goto cleanup;
    gn_mvs_frame_result_v1 native_fault;
    const gn_status fault_status =
        play_native_frame(fault_reference, &fault_reference_buffer, NULL, 0u,
                          &native_fault);
    SDK_CHECK_TRUE("libfuturo.play.time.fault-native",
                   fault_status != GN_STATUS_OK &&
                       native_fault.reason == GN_RUN_FAULT);
    SDK_CHECK_TRUE("libfuturo.play.time.fault-native-partial",
                   native_fault.elapsed_cycles > 0u &&
                       native_fault.elapsed_cycles < UINT64_C(202752));
    (void)play_advance_video(faulting, &fault_buffer, &result);
    SDK_CHECK_U64("libfuturo.play.time.fault-units", 0u,
                  result.cumulative_units);
    SDK_CHECK_U64("libfuturo.play.time.fault-ticks",
                  native_fault.elapsed_cycles, result.cumulative_core_ticks);
    SDK_CHECK_U64("libfuturo.play.time.fault-valid", 1u,
                  result.core_ticks_valid);
    SDK_CHECK_TRUE("libfuturo.play.time.fault-not-frames-times-budget",
                   result.cumulative_core_ticks != UINT64_C(202752));

cleanup:
    play_video_buffer_free(&fault_reference_buffer);
    play_video_buffer_free(&fault_buffer);
    play_video_buffer_free(&reference_buffer);
    play_video_buffer_free(&buffer);
    free(fault_bundle);
    free(bundle);
    /* No input is held in this suite, so no guest SRAM write occurred. */
    if (fault_reference != NULL)
        SDK_CHECK_STATUS("libfuturo.play.time.fault-reference-destroy", LF_OK,
                         gn_lf_destroy(&fault_reference));
    if (faulting != NULL)
        SDK_CHECK_STATUS("libfuturo.play.time.faulting-destroy", LF_OK,
                         gn_lf_destroy(&faulting));
    if (reference != NULL)
        SDK_CHECK_STATUS("libfuturo.play.time.reference-destroy", LF_OK,
                         gn_lf_destroy(&reference));
    if (instance != NULL)
        SDK_CHECK_STATUS("libfuturo.play.time.destroy", LF_OK,
                         gn_lf_destroy(&instance));
}

/* Every native status, state reason and save reason has exactly one coarse
 * lf_status row. The expected arrays are written in enum order so a new enum
 * value changes the array length and the loop fails loudly rather than
 * silently skipping the value. */
static void play_status(void) {
    SDK_CASE("libfuturo.play.status");

    static const struct {
        gn_status native;
        lf_status expected;
    } statuses[] = {
        {GN_STATUS_OK, LF_OK},
        {GN_STATUS_INVALID_ARGUMENT, LF_INVALID_ARGUMENT},
        {GN_STATUS_INVALID_STATE, LF_INVALID_ARGUMENT},
        {GN_STATUS_INVALID_MEDIA, LF_LIMIT_EXCEEDED},
        {GN_STATUS_UNSUPPORTED_PROFILE, LF_UNSUPPORTED},
        {GN_STATUS_OUT_OF_MEMORY, LF_RESOURCE_EXHAUSTED},
        {GN_STATUS_CPU_FAILURE, LF_INVALID_ARGUMENT},
    };
    for (size_t index = 0u; index < sizeof(statuses) / sizeof(statuses[0]);
         ++index) {
        char label[64];
        (void)snprintf(label, sizeof(label),
                       "libfuturo.play.status.native-%u", (unsigned)index);
        SDK_CHECK_STATUS(label, statuses[index].expected,
                         gn_lf_test_map_native_status(statuses[index].native));
    }

    /* GN_STATE_REASON_NONE through GN_STATE_REASON_ALIAS. */
    static const lf_status state_expected[18] = {
        LF_OK,               /* NONE */
        LF_INVALID_ARGUMENT, /* INVALID_ARGUMENT */
        LF_INVALID_ARGUMENT, /* INVALID_STATE */
        LF_UNSUPPORTED,      /* UNSUPPORTED_PROFILE */
        LF_INVALID_ARGUMENT, /* ACTIVE_CALL */
        LF_OK,               /* GUEST_FAULT: the honest halt */
        LF_INVALID_ARGUMENT, /* CPU_STATE */
        LF_BUFFER_TOO_SMALL, /* CAPACITY */
        LF_INVALID_ARGUMENT, /* TRUNCATED */
        LF_INVALID_ARGUMENT, /* TRAILING_BYTES */
        LF_INVALID_ARGUMENT, /* FORMAT */
        LF_INVALID_ARGUMENT, /* SECTION */
        LF_INVALID_ARGUMENT, /* RESERVED */
        LF_INVALID_ARGUMENT, /* REPLAY_IDENTITY */
        LF_INVALID_ARGUMENT, /* PROFILE_IDENTITY */
        LF_INVALID_ARGUMENT, /* CONFIGURATION_IDENTITY */
        LF_INVALID_ARGUMENT, /* MEDIA_IDENTITY */
        LF_INVALID_ARGUMENT, /* ALIAS */
    };
    for (uint32_t reason = 0u; reason < 18u; ++reason) {
        char label[64];
        (void)snprintf(label, sizeof(label),
                       "libfuturo.play.status.state-reason-%u", reason);
        SDK_CHECK_STATUS(label, state_expected[reason],
                         gn_lf_test_map_state_reason(reason));
    }

    /* GN_MVS_SAVE_REASON_NONE through GN_MVS_SAVE_REASON_SCOPE_REUSED, with no
     * caller capacity so CAPACITY is the profile bound. */
    static const lf_status save_expected[19] = {
        LF_OK,               /* NONE */
        LF_INVALID_ARGUMENT, /* INVALID_ARGUMENT */
        LF_INVALID_ARGUMENT, /* INVALID_STATE */
        LF_UNSUPPORTED,      /* UNSUPPORTED_PROFILE */
        LF_LIMIT_EXCEEDED,   /* CAPACITY: profile bound */
        LF_INVALID_ARGUMENT, /* FORMAT */
        LF_INVALID_ARGUMENT, /* VERSION */
        LF_INVALID_ARGUMENT, /* RESERVED */
        LF_INVALID_ARGUMENT, /* DURABLE_ID */
        LF_INVALID_ARGUMENT, /* PROFILE */
        LF_INVALID_ARGUMENT, /* MEDIA_IDENTITY */
        LF_INVALID_ARGUMENT, /* INTEGRITY */
        LF_INVALID_ARGUMENT, /* SCOPE */
        LF_INVALID_ARGUMENT, /* STALE_RECEIPT */
        LF_INVALID_ARGUMENT, /* RECEIPT_CONSUMED */
        LF_INVALID_ARGUMENT, /* STARTUP_CLOSED */
        LF_INVALID_ARGUMENT, /* HOST_WORK_PENDING */
        LF_INVALID_ARGUMENT, /* COUNTER_EXHAUSTED */
        LF_INVALID_ARGUMENT, /* SCOPE_REUSED */
    };
    for (uint32_t reason = 0u; reason < 19u; ++reason) {
        char label[64];
        (void)snprintf(label, sizeof(label),
                       "libfuturo.play.status.save-reason-%u", reason);
        SDK_CHECK_STATUS(label, save_expected[reason],
                         gn_lf_test_map_save_reason(
                             (gn_mvs_save_reason)reason, 0u));
    }

    /* A CAPACITY reason distinguishes a short caller buffer from the profile
     * bound: the same numeric reason maps to two different statuses. */
    SDK_CHECK_STATUS("libfuturo.play.status.save-capacity-profile",
                     LF_LIMIT_EXCEEDED,
                     gn_lf_test_map_save_reason(GN_MVS_SAVE_REASON_CAPACITY,
                                                0u));
    SDK_CHECK_STATUS("libfuturo.play.status.save-capacity-caller",
                     LF_BUFFER_TOO_SMALL,
                     gn_lf_test_map_save_reason(GN_MVS_SAVE_REASON_CAPACITY,
                                                1u));

    uint8_t *bundle = NULL;
    size_t bundle_size = 0u;
    uint8_t *fault_bundle = NULL;
    size_t fault_bundle_size = 0u;
    lf_instance *instance = NULL;
    lf_instance *faulting = NULL;
    lf_instance *fault_reference = NULL;
    lf_instance *erroring = NULL;
    play_buffers buffers;
    play_buffers fault_buffers;
    play_buffers error_buffers;
    play_video_buffer fault_reference_buffer;
    int16_t *reference_audio = NULL;
    memset(&buffers, 0, sizeof(buffers));
    memset(&fault_buffers, 0, sizeof(fault_buffers));
    memset(&error_buffers, 0, sizeof(error_buffers));
    memset(&fault_reference_buffer, 0, sizeof(fault_reference_buffer));

    bundle = play_public_bundle(&bundle_size);
    SDK_CHECK_TRUE("libfuturo.play.status.bundle", bundle != NULL);
    if (bundle == NULL) goto cleanup;
    SDK_CHECK_STATUS("libfuturo.play.status.create", LF_OK,
                     gn_lf_create(configuration_id, NULL, &instance));
    if (instance == NULL) goto cleanup;
    SDK_CHECK_STATUS("libfuturo.play.status.load", LF_OK,
                     play_load_public(instance, bundle, bundle_size));
    SDK_CHECK_TRUE("libfuturo.play.status.buffers",
                   play_buffers_alloc(&buffers));
    if (buffers.video == NULL || buffers.audio == NULL) goto cleanup;

    /* An input rejection records the operation, coarse status, exact reason
     * and the failing field offset. */
    lf_input input;
    memset(&input, 0, sizeof(input));
    input.struct_size = sizeof(input);
    input.buttons = UINT32_C(0x00100000);
    SDK_CHECK_STATUS("libfuturo.play.status.input-rejected",
                     LF_INVALID_ARGUMENT, gn_lf_set_input(instance, &input));
    const gn_lf_error_detail input_detail = gn_lf_test_last_detail(instance);
    SDK_CHECK_U64("libfuturo.play.status.input-detail-struct-size",
                  sizeof(gn_lf_error_detail), input_detail.struct_size);
    SDK_CHECK_U64("libfuturo.play.status.input-detail-operation", 3u,
                  input_detail.operation);
    SDK_CHECK_U64("libfuturo.play.status.input-detail-status",
                  LF_INVALID_ARGUMENT, input_detail.status);
    SDK_CHECK_U64("libfuturo.play.status.input-detail-reason",
                  GN_STATE_REASON_INVALID_ARGUMENT, input_detail.reason);
    SDK_CHECK_U64("libfuturo.play.status.input-detail-offset",
                  offsetof(lf_input, buttons), input_detail.offset);

    /* An advance rejection records the same fields for the advance operation. */
    lf_run_result result;
    SDK_CHECK_STATUS("libfuturo.play.status.advance-rejected",
                     LF_INVALID_ARGUMENT,
                     play_advance(instance, &buffers, 0u, &result));
    const gn_lf_error_detail rejected_detail =
        gn_lf_test_last_detail(instance);
    SDK_CHECK_U64("libfuturo.play.status.advance-detail-operation", 4u,
                  rejected_detail.operation);
    SDK_CHECK_U64("libfuturo.play.status.advance-detail-status",
                  LF_INVALID_ARGUMENT, rejected_detail.status);
    SDK_CHECK_U64("libfuturo.play.status.advance-detail-reason",
                  GN_STATE_REASON_INVALID_ARGUMENT, rejected_detail.reason);
    SDK_CHECK_U64("libfuturo.play.status.advance-detail-offset",
                  offsetof(lf_run_request, work_units),
                  rejected_detail.offset);

    /* A successful call clears the failure reason. */
    SDK_CHECK_STATUS("libfuturo.play.status.advance-ok", LF_OK,
                     play_advance(instance, &buffers, 1u, &result));
    const gn_lf_error_detail ok_detail = gn_lf_test_last_detail(instance);
    SDK_CHECK_U64("libfuturo.play.status.ok-detail-operation", 4u,
                  ok_detail.operation);
    SDK_CHECK_U64("libfuturo.play.status.ok-detail-status", LF_OK,
                  ok_detail.status);
    SDK_CHECK_U64("libfuturo.play.status.ok-detail-reason",
                  GN_STATE_REASON_NONE, ok_detail.reason);

    /* A guest CPU fault is an honest halt: LF_OK, LF_STOP_CORE_HALTED, zero
     * completed work and no video, with the partial elapsed/audio prefix. */
    fault_bundle = play_faulting_bundle(&fault_bundle_size);
    SDK_CHECK_TRUE("libfuturo.play.status.fault-bundle",
                   fault_bundle != NULL);
    if (fault_bundle == NULL) goto cleanup;
    faulting = play_video_instance(fault_bundle, fault_bundle_size,
                                   configuration_id, NULL);
    SDK_CHECK_TRUE("libfuturo.play.status.fault-instance", faulting != NULL);
    SDK_CHECK_TRUE("libfuturo.play.status.fault-buffers",
                   play_buffers_alloc(&fault_buffers));
    if (faulting == NULL || fault_buffers.video == NULL ||
        fault_buffers.audio == NULL)
        goto cleanup;
    lf_run_result fault_result;
    SDK_CHECK_STATUS("libfuturo.play.status.fault-status", LF_OK,
                     play_advance(faulting, &fault_buffers, 1u,
                                  &fault_result));
    SDK_CHECK_U64("libfuturo.play.status.fault-stop-reason",
                  LF_STOP_CORE_HALTED, fault_result.stop_reason);
    SDK_CHECK_U64("libfuturo.play.status.fault-actual-units", 0u,
                  fault_result.actual_units);
    SDK_CHECK_U64("libfuturo.play.status.fault-overshoot-units", 0u,
                  fault_result.overshoot_units);
    SDK_CHECK_U64("libfuturo.play.status.fault-sampled-buttons", 0u,
                  fault_result.sampled_buttons);
    SDK_CHECK_U64("libfuturo.play.status.fault-video-valid", 0u,
                  fault_result.video_valid);
    SDK_CHECK_U64("libfuturo.play.status.fault-video-extent", 0u,
                  fault_result.video_extent_bytes);
    SDK_CHECK_U64("libfuturo.play.status.fault-cumulative-units", 0u,
                  fault_result.cumulative_units);
    SDK_CHECK_TRUE("libfuturo.play.status.fault-ticks-positive",
                   fault_result.cumulative_core_ticks > 0u);
    SDK_CHECK_U64("libfuturo.play.status.fault-ticks-valid", 1u,
                  fault_result.core_ticks_valid);
    SDK_CHECK_TRUE("libfuturo.play.status.fault-video-pristine",
                   !play_video_was_written(&fault_buffers));
    SDK_CHECK_TRUE(
        "libfuturo.play.status.fault-audio-canary",
        play_audio_canary_intact(&fault_buffers,
                                 fault_result.audio_produced_samples));
    const gn_lf_error_detail fault_detail =
        gn_lf_test_last_detail(faulting);
    SDK_CHECK_U64("libfuturo.play.status.fault-detail-operation", 4u,
                  fault_detail.operation);
    SDK_CHECK_U64("libfuturo.play.status.fault-detail-status", LF_OK,
                  fault_detail.status);
    SDK_CHECK_U64("libfuturo.play.status.fault-detail-reason",
                  GN_STATE_REASON_GUEST_FAULT, fault_detail.reason);

    /* The partial tick sum is exactly the native elapsed value for the same
     * patched bundle, input and audio capacity. */
    fault_reference = play_video_instance(fault_bundle, fault_bundle_size,
                                          configuration_id, NULL);
    SDK_CHECK_TRUE("libfuturo.play.status.fault-reference-instance",
                   fault_reference != NULL);
    SDK_CHECK_TRUE("libfuturo.play.status.fault-reference-buffer",
                   play_video_buffer_alloc(&fault_reference_buffer,
                                           PLAY_VIDEO_STRIDE,
                                           sizeof(uint32_t)));
    reference_audio =
        (int16_t *)malloc(PLAY_AUDIO_SAMPLES * sizeof(int16_t));
    SDK_CHECK_TRUE("libfuturo.play.status.fault-reference-audio",
                   reference_audio != NULL);
    if (fault_reference == NULL || fault_reference_buffer.bytes == NULL ||
        reference_audio == NULL)
        goto cleanup;
    memset(reference_audio, 0x5a, PLAY_AUDIO_SAMPLES * sizeof(int16_t));
    gn_mvs_frame_result_v1 native_fault;
    const gn_status native_fault_status =
        play_native_frame(fault_reference, &fault_reference_buffer,
                          reference_audio, PLAY_AUDIO_SAMPLES / 2u,
                          &native_fault);
    SDK_CHECK_TRUE("libfuturo.play.status.fault-native-reason",
                   native_fault_status == GN_STATUS_CPU_FAILURE &&
                       native_fault.reason == GN_RUN_FAULT);
    SDK_CHECK_TRUE("libfuturo.play.status.fault-native-partial",
                   native_fault.elapsed_cycles > 0u);
    SDK_CHECK_U64("libfuturo.play.status.fault-ticks-match-native",
                  native_fault.elapsed_cycles,
                  fault_result.cumulative_core_ticks);

    /* A non-fault execution failure is a genuine error, never a halt and never
     * LF_UNSUPPORTED, with the partial tick sum preserved. */
    erroring = play_video_instance(bundle, bundle_size, configuration_id,
                                   NULL);
    SDK_CHECK_TRUE("libfuturo.play.status.error-instance", erroring != NULL);
    if (erroring == NULL) goto cleanup;
    gn_instance *const error_native = gn_lf_test_native_instance(erroring);
    SDK_CHECK_STATUS("libfuturo.play.status.error-arm", GN_STATUS_OK,
                     gn_test_mvs_set_failure(
                         error_native, GN_TEST_MVS_FAILURE_MAIN_IRQ_UPDATE));
    SDK_CHECK_TRUE("libfuturo.play.status.error-buffers",
                   play_buffers_alloc(&error_buffers));
    if (error_buffers.video == NULL || error_buffers.audio == NULL)
        goto cleanup;
    lf_run_result error_result;
    const lf_status error_status =
        play_advance(erroring, &error_buffers, 1u, &error_result);
    SDK_CHECK_STATUS("libfuturo.play.status.error-status",
                     LF_INVALID_ARGUMENT, error_status);
    SDK_CHECK_TRUE("libfuturo.play.status.error-not-unsupported",
                   error_status != LF_UNSUPPORTED);
    SDK_CHECK_U64("libfuturo.play.status.error-stop-reason",
                  LF_STOP_REJECTED, error_result.stop_reason);
    SDK_CHECK_TRUE("libfuturo.play.status.error-not-halt",
                   error_result.stop_reason != LF_STOP_CORE_HALTED);
    SDK_CHECK_U64("libfuturo.play.status.error-actual-units", 0u,
                  error_result.actual_units);
    SDK_CHECK_U64("libfuturo.play.status.error-video-valid", 0u,
                  error_result.video_valid);
    SDK_CHECK_TRUE("libfuturo.play.status.error-ticks-positive",
                   error_result.cumulative_core_ticks > 0u);
    SDK_CHECK_TRUE("libfuturo.play.status.error-video-pristine",
                   !play_video_was_written(&error_buffers));
    const gn_lf_error_detail error_detail =
        gn_lf_test_last_detail(erroring);
    SDK_CHECK_U64("libfuturo.play.status.error-detail-operation", 4u,
                  error_detail.operation);
    SDK_CHECK_U64("libfuturo.play.status.error-detail-status",
                  LF_INVALID_ARGUMENT, error_detail.status);
    SDK_CHECK_TRUE("libfuturo.play.status.error-detail-not-guest-fault",
                   error_detail.reason != GN_STATE_REASON_GUEST_FAULT);

cleanup:
    free(reference_audio);
    play_video_buffer_free(&fault_reference_buffer);
    play_buffers_free(&error_buffers);
    play_buffers_free(&fault_buffers);
    play_buffers_free(&buffers);
    free(fault_bundle);
    free(bundle);
    /* No input is held in this suite, so no guest SRAM write occurred. */
    if (erroring != NULL)
        SDK_CHECK_STATUS("libfuturo.play.status.erroring-destroy", LF_OK,
                         gn_lf_destroy(&erroring));
    if (fault_reference != NULL)
        SDK_CHECK_STATUS("libfuturo.play.status.fault-reference-destroy",
                         LF_OK, gn_lf_destroy(&fault_reference));
    if (faulting != NULL)
        SDK_CHECK_STATUS("libfuturo.play.status.faulting-destroy", LF_OK,
                         gn_lf_destroy(&faulting));
    if (instance != NULL)
        SDK_CHECK_STATUS("libfuturo.play.status.destroy", LF_OK,
                         gn_lf_destroy(&instance));
}

int main(int argc, char **argv) {
    const char *suite = argc > 1 ? argv[1] : "smoke";
    UnityBegin("tests/sdk/test_libfuturo_play.c");
    if (strcmp(suite, "smoke") == 0) {
        RUN_TEST(play_smoke);
    } else if (strcmp(suite, "input") == 0) {
        RUN_TEST(play_input);
    } else if (strcmp(suite, "advance-limits") == 0) {
        RUN_TEST(play_advance_limits);
    } else if (strcmp(suite, "video") == 0) {
        RUN_TEST(play_video);
    } else if (strcmp(suite, "audio") == 0) {
        RUN_TEST(play_audio);
    } else if (strcmp(suite, "time") == 0) {
        RUN_TEST(play_time);
    } else if (strcmp(suite, "status") == 0) {
        RUN_TEST(play_status);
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
