/* SPDX-License-Identifier: MIT */
#include <glueyneo/gn_lf.h>
#include <glueyneo/glueyneo.h>
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#ifdef _WIN32
#include <fcntl.h>
#include <io.h>
#endif

/* The public macOS measurement uses the monotonic host clock. */
#ifdef __APPLE__
static double elapsed_seconds(void) {
    return (double)clock_gettime_nsec_np(CLOCK_MONOTONIC_RAW) / 1e9;
}
#else
static double elapsed_seconds(void) {
    struct timespec now;
    if (timespec_get(&now, TIME_UTC) != TIME_UTC) return -1;
    return (double)now.tv_sec + (double)now.tv_nsec / 1e9;
}
#endif

enum { WIDTH = 320, HEIGHT = 224, STRIDE = 3 * WIDTH, SAMPLES = 1624, MAX_FRAMES = 1800 };

/* The runner passes the verified bundle on stdin, followed by a bounded
 * sequence of logical input bytes. Never reopen a path after verification. */
static int run(lf_instance *instance, const uint8_t *bundle, size_t size) {
    const char config[] = "glueyneo-mvs-v1-rgb24";
    lf_load_request load = {sizeof(load), bundle, size, config};
    lf_load_result loaded = {.struct_size = sizeof(loaded)};
    if (gn_lf_load(instance, &load, &loaded) != LF_OK || !loaded.loaded ||
        loaded.content_size_bytes != size || !loaded.effective_configuration_id ||
        strcmp(loaded.effective_configuration_id, config)) return 0;

    uint8_t video[STRIDE * HEIGHT];
    int16_t audio[SAMPLES];
    lf_run_request request = {sizeof(request), 1, video, sizeof(video), STRIDE, audio, SAMPLES};
    uint64_t ticks = 0;
    for (unsigned frame = 0; frame < MAX_FRAMES; ++frame) {
        int buttons = getchar();
        if (buttons == EOF) return frame > 0 && !ferror(stdin);
        lf_input input = {sizeof(input), (uint32_t)buttons};
        lf_run_result result = {.struct_size = sizeof(result)};
        memset(video, 0xa5, sizeof(video));
        memset(audio, 0xa5, sizeof(audio));
        if (gn_lf_set_input(instance, &input) != LF_OK) return 0;
        const double begin = elapsed_seconds();
        const clock_t before = clock();
        lf_status status = gn_lf_advance(instance, &request, &result);
        const clock_t after = clock();
        const double end = elapsed_seconds();
        if (status != LF_OK || result.stop_reason != LF_STOP_BUDGET_REACHED ||
            result.actual_units != 1 || result.sampled_buttons != input.buttons ||
            result.video_format != LF_VIDEO_RGB24 || !result.video_valid ||
            result.video_width != WIDTH || result.video_height != HEIGHT ||
            result.video_stride_bytes != STRIDE || result.video_extent_bytes != sizeof(video) ||
            !result.audio_valid || result.audio_channels != 2 ||
            result.audio_rate_numerator != 48000 || result.audio_rate_denominator != 1 ||
            result.audio_encoding != LF_AUDIO_S16_NATIVE || result.audio_layout != LF_AUDIO_INTERLEAVED ||
            !result.audio_produced_samples || result.audio_produced_samples > SAMPLES ||
            result.audio_produced_samples % 2 || !result.core_ticks_valid ||
            result.core_tick_time_unit != GN_LF_TIME_MVS_MASTER_TICK ||
            result.cumulative_core_ticks <= ticks || before == (clock_t)-1 || after < before ||
            begin < 0 || end < begin) {
            fprintf(stderr, "frame %u rejected, status %d, reason %d, ticks %" PRIu64 "\n",
                    frame, status, result.stop_reason, result.cumulative_core_ticks);
            return 0;
        }
        ticks = result.cumulative_core_ticks;
        if (printf("%u %u %" PRIu64 " %zu %.9f %.9f\n", frame, result.sampled_buttons,
                   ticks, result.audio_produced_samples,
                   (double)(after - before) / CLOCKS_PER_SEC, end - begin) < 0 ||
            fwrite(video, 1, sizeof(video), stdout) != sizeof(video) ||
            fwrite(audio, sizeof(*audio), result.audio_produced_samples, stdout) !=
                result.audio_produced_samples) return 0;
    }
    return getchar() == EOF && !ferror(stdin);
}

int main(void) {
#ifdef _WIN32
    if (_setmode(_fileno(stdin), _O_BINARY) < 0 || _setmode(_fileno(stdout), _O_BINARY) < 0)
        return 1;
#endif
    const char profile[] = "glueyneo-mvs-v1";
    lf_profile info = {.struct_size = sizeof(info)};
    if (gn_lf_get_profile(profile, NULL, &info) != LF_OK || !info.build_id) return 1;
    unsigned size;
    if (scanf("%u", &size) != 1 || getchar() != '\n' || size == 0 ||
        size > info.max_content_bytes) return 1;
    uint8_t *bundle = malloc(size);
    if (!bundle) return 1;
    lf_instance *instance = NULL;
    int ok = fread(bundle, 1, size, stdin) == size &&
             gn_lf_create(profile, NULL, &instance) == LF_OK &&
             printf("%s\n", info.build_id) > 0 && run(instance, bundle, size);
    if (instance && gn_lf_destroy(&instance) != LF_OK) ok = 0;
    free(bundle);
    return ok && fflush(stdout) == 0 ? 0 : 1;
}
