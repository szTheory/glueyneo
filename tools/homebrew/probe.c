/* SPDX-License-Identifier: MIT */
#include <glueyneo/gn_lf.h>
#include <glueyneo/glueyneo.h>
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static const char profile[] = "glueyneo-mvs-v1";
static const char configuration[] = "glueyneo-mvs-v1-rgb24";

enum { WIDTH = 320, HEIGHT = 224, STRIDE = WIDTH * 3, SAMPLES = 1624 };

static size_t read_bundle(const char *path, uint8_t *bytes, size_t capacity) {
    FILE *file = fopen(path, "rb");
    if (!file) return 0;
    size_t size = fread(bytes, 1, capacity, file);
    int valid = !ferror(file) && feof(file);
    return fclose(file) == 0 && valid ? size : 0;
}

static int play(lf_instance *instance, const uint8_t *bytes, size_t size) {
    lf_load_request load = {sizeof(load), bytes, size, configuration};
    lf_load_result loaded = {.struct_size = sizeof(loaded)};
    if (gn_lf_load(instance, &load, &loaded) != LF_OK || !loaded.loaded ||
        loaded.content_size_bytes != size || !loaded.effective_configuration_id ||
        strcmp(loaded.effective_configuration_id, configuration)) {
        fputs("provider rejected bundle or configuration\n", stderr);
        return 0;
    }
    uint8_t video[STRIDE * HEIGHT];
    int16_t audio[SAMPLES];
    lf_run_request request = {sizeof(request), 1, video, sizeof(video), STRIDE, audio, SAMPLES};
    uint64_t ticks = 0;
    for (unsigned frame = 0; frame < 6; ++frame) {
        memset(video, 0xa5, sizeof(video));
        memset(audio, 0xa5, sizeof(audio));
        lf_input input = {sizeof(input), frame == 2 || frame == 3 ? GN_MVS_INPUT_P1_A : 0};
        lf_run_result result = {.struct_size = sizeof(result)};
        if (gn_lf_set_input(instance, &input) != LF_OK) return 0;
        lf_status status = gn_lf_advance(instance, &request, &result);
        if (status != LF_OK ||
            result.stop_reason != LF_STOP_BUDGET_REACHED || result.actual_units != 1 ||
            result.sampled_buttons != input.buttons || !result.video_valid ||
            result.video_format != LF_VIDEO_RGB24 || result.video_width != WIDTH ||
            result.video_height != HEIGHT || result.video_stride_bytes != STRIDE ||
            result.video_extent_bytes != sizeof(video) || !result.audio_valid ||
            !result.audio_produced_samples || result.audio_produced_samples > SAMPLES ||
            result.audio_produced_samples % 2 || result.audio_channels != 2 ||
            result.audio_rate_numerator != 48000 || result.audio_rate_denominator != 1 ||
            !result.core_ticks_valid || result.core_tick_time_unit != GN_LF_TIME_MVS_MASTER_TICK ||
            result.cumulative_core_ticks <= ticks) {
            fprintf(stderr, "invalid frame %u, status %d, stop reason %d, ticks %" PRIu64 "\n",
                    frame, status, result.stop_reason, result.cumulative_core_ticks);
            return 0;
        }
        ticks = result.cumulative_core_ticks;
        for (size_t y = 0; y < HEIGHT; ++y) {
            for (size_t x = 0; x < WIDTH; ++x) {
                const uint8_t *pixel = video + y * STRIDE + x * 3;
                const uint8_t *expected = x < 8 && y < 8 ? video : (const uint8_t *)"\0\0\0";
                if (memcmp(pixel, expected, 3)) {
                    fprintf(stderr, "unexpected pixel at %zu,%zu in frame %u\n", x, y, frame);
                    return 0;
                }
            }
        }
        unsigned peak = 0;
        for (size_t i = 0; i < result.audio_produced_samples; ++i) {
            unsigned magnitude = (unsigned)abs((int)audio[i]);
            if (magnitude > peak) peak = magnitude;
        }
        printf("%u %u %" PRIu64 " %zu %u %02x%02x%02x\n", frame, input.buttons,
               ticks, result.audio_produced_samples, peak, video[3], video[4], video[5]);
    }
    return 1;
}

int main(int argc, char **argv) {
    if (argc != 3) return 1;
    lf_profile info = {.struct_size = sizeof(info)};
    if (gn_lf_get_profile(profile, configuration, &info) != LF_OK ||
        info.max_content_bytes == 0 || info.max_content_bytes > GN_MVS_GENERIC_MAX_MEDIA_BYTES)
        return 1;
    size_t capacity = info.max_content_bytes + 1;
    uint8_t *trusted = malloc(capacity);
    uint8_t *bytes = malloc(capacity);
    int status = 1;
    if (!trusted || !bytes) goto cleanup;
    size_t size = read_bundle(argv[1], trusted, capacity);
    if (!size || size > info.max_content_bytes ||
        size != read_bundle(argv[2], bytes, capacity) || memcmp(bytes, trusted, size)) {
        fputs("bundle identity mismatch before load\n", stderr);
        status = 2;
        goto cleanup;
    }
    lf_instance *instance = NULL;
    if (gn_lf_create(profile, NULL, &instance) != LF_OK) goto cleanup;
    printf("%s %s %zu %s\n", profile, configuration, size, info.build_id);
    if (play(instance, bytes, size)) status = 0;
    if (gn_lf_destroy(&instance) != LF_OK || instance) status = 1;
cleanup:
    free(bytes);
    free(trusted);
    return status;
}
