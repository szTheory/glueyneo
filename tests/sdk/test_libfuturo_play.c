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

enum {
    PLAY_VIDEO_WIDTH = 320,
    PLAY_VIDEO_HEIGHT = 224,
    PLAY_VIDEO_STRIDE = 1280,
    PLAY_VIDEO_BYTES = 1280 * 224,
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

static lf_status play_load_public(lf_instance *instance, const uint8_t *bundle,
                                  size_t bundle_size) {
    lf_load_request request;
    memset(&request, 0, sizeof(request));
    request.struct_size = sizeof(request);
    request.content_data = bundle;
    request.content_size_bytes = bundle_size;
    request.configuration_id = configuration_id;
    lf_load_result result;
    memset(&result, 0, sizeof(result));
    result.struct_size = sizeof(result);
    return gn_lf_load(instance, &request, &result);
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
    if (instance != NULL) (void)gn_lf_destroy(&instance);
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
    if (instance != NULL) (void)gn_lf_destroy(&instance);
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
    SDK_CHECK_U64("libfuturo.play.limits.zero-units-detail-operation", 3u,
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
    if (instance != NULL) (void)gn_lf_destroy(&instance);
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
