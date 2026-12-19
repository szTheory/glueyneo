/* SPDX-License-Identifier: MIT */
/* Independent native-reference trace producer.
 *
 * This executable links only the native Glueyneo::glueyneo surface. It builds
 * the public fixture bundle in memory, parses it with the test-only GNMV v3
 * parser, runs the same six-frame schedule as the provider harness through
 * gn_load_mvs_v3 / gn_set_mvs_inputs / gn_mvs_advance_frame_v1, and writes the
 * same LFTRACE 1 schema. It never links the provider and never calls a provider
 * or test-hook symbol. The comparison proves the adapter does not distort
 * native guest-visible output; it is not a second emulator or a hardware
 * oracle. */
#include "glueyneo/glueyneo.h"

#include "lf_bundle.h"
#include "lf_trace.h"

#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#ifndef GLUEYNEO_SOURCE_REVISION
#define GLUEYNEO_SOURCE_REVISION "unknown"
#endif

#define LF_NATIVE_CONFIGURATION "glueyneo-mvs-v1"
#define LF_NATIVE_FRAME_BUDGET 6u
#define LF_NATIVE_WIDTH 320u
#define LF_NATIVE_HEIGHT 224u
#define LF_NATIVE_STRIDE ((size_t)1280u)
#define LF_NATIVE_VIDEO_BYTES \
    ((size_t)LF_NATIVE_WIDTH * (size_t)LF_NATIVE_HEIGHT * sizeof(uint32_t))
#define LF_NATIVE_VIDEO_CANARY ((size_t)16u)
#define LF_NATIVE_SAVE_CAPACITY \
    (GN_MVS_SAVE_HEADER_V1_BYTES + GN_MVS_SAVE_PAYLOAD_V1_BYTES)
#define LF_NATIVE_SRAM_COUNT ((size_t)6u)

extern size_t public_save_guest_size(void);
extern int public_save_guest_build(uint8_t *bundle, size_t capacity);

static const uint32_t lf_native_sram_offsets[LF_NATIVE_SRAM_COUNT] = {
    0u, 1u, 0x1234u, 0x1235u, 0xfffeu, 0xffffu
};

static unsigned long long lf_native_assertions;

static uint32_t lf_native_schedule_input(uint32_t frame) {
    switch (frame) {
        case 0u:
        case 1u:
            return GN_MVS_INPUT_P1_A;
        case 3u:
            return GN_MVS_INPUT_P1_B;
        default:
            return 0u;
    }
}

/* Independent RGB24 conversion of the native visible pixels. The adapter's
 * converter is not linked here, so a swapped-channel provider mutant cannot
 * reproduce this digest. */
static uint64_t lf_native_rgb24_digest(const uint8_t *xrgb) {
    uint64_t state = LF_TRACE_FNV_BASIS;
    for (uint32_t y = 0u; y < LF_NATIVE_HEIGHT; ++y) {
        const uint8_t *row = xrgb + (size_t)y * LF_NATIVE_STRIDE;
        for (uint32_t x = 0u; x < LF_NATIVE_WIDTH; ++x) {
            uint32_t pixel = 0u;
            memcpy(&pixel, row + (size_t)x * sizeof(pixel), sizeof(pixel));
            uint8_t rgb[3];
            rgb[0] = (uint8_t)((pixel >> 16) & UINT32_C(0xff));
            rgb[1] = (uint8_t)((pixel >> 8) & UINT32_C(0xff));
            rgb[2] = (uint8_t)(pixel & UINT32_C(0xff));
            state = lf_trace_fnv1a64_update(state, rgb, sizeof(rgb));
        }
    }
    return state;
}

static uint64_t lf_native_canonical_stop(gn_run_reason reason) {
    switch (reason) {
        case GN_RUN_BUDGET:
        case GN_RUN_STOPPED:
            return (uint64_t)1u; /* LF_STOP_BUDGET_REACHED */
        case GN_RUN_FAULT:
            return (uint64_t)3u; /* LF_STOP_CORE_HALTED */
        default:
            return (uint64_t)2u; /* LF_STOP_REJECTED */
    }
}

#define LF_NATIVE_REQUIRE(id, expression)                                    \
    do {                                                                     \
        ++lf_native_assertions;                                              \
        if (!(expression)) {                                                 \
            (void)fprintf(stderr, "NATIVE_FAIL %s\n", (id));                 \
            ok = 0;                                                          \
            goto cleanup;                                                    \
        }                                                                    \
    } while (0)

static int lf_native_run(const char *output_dir) {
    int ok = 1;
    uint8_t *bundle = NULL;
    size_t bundle_size = 0u;
    gn_instance *instance = NULL;
    uint8_t *video = NULL;
    int16_t *audio = NULL;
    uint8_t *envelope = NULL;
    lf_bundle parsed;
    lf_trace trace;
    int trace_open = 0;
    size_t audio_frames = 0u;
    size_t audio_samples = 0u;
    uint64_t cumulative_ticks = 0u;
    char trace_path[1100];
    uint8_t sram[LF_NATIVE_SRAM_COUNT];
    memset(&parsed, 0, sizeof(parsed));
    memset(&trace, 0, sizeof(trace));
    memset(sram, 0, sizeof(sram));

    (void)snprintf(trace_path, sizeof(trace_path), "%s/native.trace",
                   output_dir);

    bundle_size = public_save_guest_size();
    LF_NATIVE_REQUIRE("bundle.size", bundle_size != 0u);
    bundle = (uint8_t *)malloc(bundle_size);
    LF_NATIVE_REQUIRE("bundle.alloc", bundle != NULL);
    LF_NATIVE_REQUIRE("bundle.build",
                      public_save_guest_build(bundle, bundle_size));
    LF_NATIVE_REQUIRE("bundle.parse",
                      lf_bundle_parse(bundle, bundle_size, &parsed));

    LF_NATIVE_REQUIRE("create", gn_create(&instance) == GN_STATUS_OK);
    LF_NATIVE_REQUIRE("load", gn_load_mvs_v3(instance, &parsed.manifest) ==
                                  GN_STATUS_OK);

    LF_NATIVE_REQUIRE("audio.capacity",
                      gn_mvs_audio_capacity_v1(instance, &audio_frames) ==
                              GN_STATUS_OK &&
                          audio_frames > 0u);
    audio_samples = audio_frames * 2u;
    video = (uint8_t *)malloc(LF_NATIVE_VIDEO_BYTES + LF_NATIVE_VIDEO_CANARY);
    audio = (int16_t *)malloc(audio_samples * sizeof(int16_t));
    envelope = (uint8_t *)malloc(LF_NATIVE_SAVE_CAPACITY);
    LF_NATIVE_REQUIRE("buffers", video != NULL && audio != NULL &&
                                    envelope != NULL);
    memset(video, 0xa5, LF_NATIVE_VIDEO_BYTES + LF_NATIVE_VIDEO_CANARY);
    memset(audio, 0x5a, audio_samples * sizeof(int16_t));

    trace_open = lf_trace_open(&trace, trace_path);
    LF_NATIVE_REQUIRE("trace.open", trace_open != 0);
    LF_NATIVE_REQUIRE("trace.config",
                      lf_trace_config(&trace, LF_NATIVE_CONFIGURATION));

    for (uint32_t frame = 0u; frame < LF_NATIVE_FRAME_BUDGET; ++frame) {
        const uint32_t buttons = lf_native_schedule_input(frame);
        LF_NATIVE_REQUIRE("input",
                          gn_set_mvs_inputs(instance, buttons) ==
                              GN_STATUS_OK);
        memset(video, 0xa5, LF_NATIVE_VIDEO_BYTES + LF_NATIVE_VIDEO_CANARY);
        memset(audio, 0x5a, audio_samples * sizeof(int16_t));
        gn_mvs_frame_request_v1 request;
        memset(&request, 0, sizeof(request));
        request.version = GN_MVS_FRAME_REQUEST_V1_VERSION;
        request.input_mask = buttons;
        request.pixel_format = GN_PIXEL_XRGB8888;
        request.width = LF_NATIVE_WIDTH;
        request.height = LF_NATIVE_HEIGHT;
        request.pitch_bytes = LF_NATIVE_STRIDE;
        request.pixels = video;
        request.pixel_capacity_bytes = LF_NATIVE_VIDEO_BYTES;
        request.audio = audio;
        request.audio_capacity_frames = audio_frames;
        gn_mvs_frame_result_v1 result;
        memset(&result, 0, sizeof(result));
        LF_NATIVE_REQUIRE("advance",
                          gn_mvs_advance_frame_v1(instance, &request,
                                                  sizeof(request), &result,
                                                  sizeof(result)) ==
                              GN_STATUS_OK);
        LF_NATIVE_REQUIRE("frame.reason",
                          result.reason == GN_RUN_BUDGET ||
                              result.reason == GN_RUN_STOPPED);
        LF_NATIVE_REQUIRE("frame.video",
                          result.video_pixels_produced ==
                              (size_t)LF_NATIVE_WIDTH *
                                  (size_t)LF_NATIVE_HEIGHT);
        LF_NATIVE_REQUIRE("frame.audio",
                          result.audio_frames_delivered <= audio_frames);
        for (size_t index = LF_NATIVE_VIDEO_BYTES;
             index < LF_NATIVE_VIDEO_BYTES + LF_NATIVE_VIDEO_CANARY;
             ++index) {
            LF_NATIVE_REQUIRE("frame.canary", video[index] == 0xa5u);
        }

        cumulative_ticks += result.elapsed_cycles;
        lf_trace_record record;
        memset(&record, 0, sizeof(record));
        record.phase = LF_TRACE_PHASE_ADVANCE;
        record.status = (uint32_t)0u; /* canonical LF_OK */
        record.requested = 1u;
        record.actual = 1u;
        record.overshoot = 0u;
        record.sampled = buttons;
        record.video_valid = 1u;
        record.audio_valid = result.audio_frames_delivered > 0u ? 1u : 0u;
        record.video_extent =
            (uint64_t)LF_NATIVE_WIDTH * LF_NATIVE_HEIGHT * sizeof(uint32_t);
        record.audio_samples = result.audio_frames_delivered * 2u;
        record.units = (uint64_t)(frame + 1u);
        record.core_ticks = cumulative_ticks;
        record.core_ticks_valid = result.elapsed_cycles != 0u ? 1u : 0u;
        record.stop = lf_native_canonical_stop(result.reason);
        record.has_video_xrgb = 1;
        record.video_xrgb = lf_trace_video_digest(video, LF_NATIVE_STRIDE,
                                                  LF_NATIVE_STRIDE,
                                                  LF_NATIVE_HEIGHT);
        record.has_video_rgb24 = 1;
        record.video_rgb24 = lf_native_rgb24_digest(video);
        record.has_audio = 1;
        record.audio = lf_trace_audio_digest(
            audio, result.audio_frames_delivered * 2u);
        LF_NATIVE_REQUIRE("trace.advance",
                          lf_trace_write(&trace, &record));
    }

    gn_mvs_save_scope_v1 scope;
    memset(&scope, 0, sizeof(scope));
    scope.size = (uint32_t)sizeof(scope);
    memset(scope.scope, 0x5a, sizeof(scope.scope));
    gn_mvs_save_detail_v1 detail;
    memset(&detail, 0, sizeof(detail));
    LF_NATIVE_REQUIRE("save.scope",
                      gn_mvs_save_scope_renew_v1(instance, &scope,
                                                 sizeof(scope), &detail,
                                                 sizeof(detail)) ==
                          GN_STATUS_OK);
    gn_mvs_save_receipt_v1 receipt;
    memset(&receipt, 0, sizeof(receipt));
    size_t written = 0u;
    memset(&detail, 0, sizeof(detail));
    LF_NATIVE_REQUIRE("save.export",
                      gn_mvs_save_export_v1(instance, envelope,
                                            LF_NATIVE_SAVE_CAPACITY, &written,
                                            &receipt, sizeof(receipt),
                                            &detail, sizeof(detail)) ==
                              GN_STATUS_OK &&
                          written == LF_NATIVE_SAVE_CAPACITY);
    const uint8_t *payload = envelope + GN_MVS_SAVE_HEADER_V1_BYTES;
    for (size_t index = 0u; index < LF_NATIVE_SRAM_COUNT; ++index) {
        sram[index] = payload[lf_native_sram_offsets[index]];
    }
    LF_NATIVE_REQUIRE("trace.sram", lf_trace_sram(&trace, sram));

cleanup:
    if (trace_open != 0 && lf_trace_close(&trace) == 0) ok = 0;
    free(envelope);
    free(audio);
    free(video);
    if (instance != NULL) gn_destroy(instance);
    free(bundle);
    return ok;
}

int main(int argc, char **argv) {
    const char *output = NULL;
    for (int index = 1; index + 1 < argc; ++index) {
        if (strcmp(argv[index], "--output") == 0) {
            output = argv[index + 1];
            ++index;
        }
    }
    if (output == NULL) {
        (void)fprintf(stderr, "usage: lf_native_reference --output <dir>\n");
        return 2;
    }
    const int ok = lf_native_run(output);
    (void)printf(
        "NATIVE_RESULT {\"schema_version\":1,\"suite\":\"lf_native_reference\","
        "\"outcome\":\"%s\",\"configuration\":\"" LF_NATIVE_CONFIGURATION
        "\",\"frames\":%u,\"assertions\":%llu,\"source_revision\":\"%s\"}\n",
        ok != 0 ? "pass" : "fail", LF_NATIVE_FRAME_BUDGET, lf_native_assertions,
        GLUEYNEO_SOURCE_REVISION);
    return ok != 0 ? 0 : 1;
}
