/* SPDX-License-Identifier: MIT */
#include "glueyneo/glueyneo.h"
#include "libretro.h"

#if defined(_WIN32)
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#else
#include <dlfcn.h>
#endif
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define CONTENT_BYTES 602u
#define FRAME_WIDTH 320u
#define FRAME_HEIGHT 224u
#define FRAME_PITCH (FRAME_WIDTH * sizeof(uint32_t))
#define FRAME_BYTES (FRAME_PITCH * FRAME_HEIGHT)
#define SOUND_AUDIO_CAPACITY GN_MVS_AUDIO_CAPACITY_FRAMES_V1
#define SOUND_CONTENT_LIMIT (GN_MVS_MAX_MEDIA_BYTES + 16u + 8u * 12u)

static uint8_t content[CONTENT_BYTES];
static uint32_t observed_pixels[FRAME_WIDTH * FRAME_HEIGHT];
static unsigned poll_calls;
static unsigned video_calls;
static unsigned audio_calls;
static unsigned audio_batch_calls;
static unsigned format_calls;
static unsigned right_state;
static bool reject_pixel_format;
static bool callback_frame_valid;
static bool sound_mode;
static uint16_t sound_buttons;
enum sound_batch_return_mode {
    SOUND_BATCH_FULL = 0,
    SOUND_BATCH_SHORT,
    SOUND_BATCH_ZERO,
    SOUND_BATCH_OVER
};
static enum sound_batch_return_mode sound_batch_return_mode;
static uint8_t *sound_content;
static size_t sound_content_size;
static int16_t observed_audio[SOUND_AUDIO_CAPACITY * 2u];
static size_t observed_audio_frames;
static size_t last_batch_offered_frames;
static size_t last_batch_reported_frames;
static size_t sound_total_submitted_frames;
static size_t sound_total_processed_frames;
static size_t sound_total_discarded_frames;
static size_t sound_total_unsubmitted_frames;
static size_t sound_total_generated_frames;
static uint32_t native_sound_pixels[FRAME_WIDTH * FRAME_HEIGHT];
static int16_t native_sound_audio[SOUND_AUDIO_CAPACITY * 2u];
static char log_lines[32][192];
static size_t log_line_count;
static unsigned failures;
static gn_instance *native_reference;

#define CHECK(condition, label) do { \
    if (!(condition)) { \
        fprintf(stderr, "FAIL: %s\n", label); \
        ++failures; \
    } \
} while (0)

static void capture_log(enum retro_log_level level, const char *format, ...);

static bool environment_callback(unsigned command, void *data) {
    if (command == RETRO_ENVIRONMENT_GET_LOG_INTERFACE && data != NULL) {
        ((struct retro_log_callback *)data)->log = capture_log;
        return true;
    }
    if (command != RETRO_ENVIRONMENT_SET_PIXEL_FORMAT || data == NULL) return false;
    ++format_calls;
    if (*(enum retro_pixel_format *)data != RETRO_PIXEL_FORMAT_XRGB8888) return false;
    return !reject_pixel_format;
}

static void capture_log(enum retro_log_level level, const char *format, ...) {
    (void)level;
    if (log_line_count >= sizeof(log_lines) / sizeof(log_lines[0])) return;
    va_list arguments;
    va_start(arguments, format);
    (void)vsnprintf(log_lines[log_line_count], sizeof(log_lines[0]),
                    format, arguments);
    va_end(arguments);
    ++log_line_count;
}

static void video_callback(const void *data, unsigned width, unsigned height,
                           size_t pitch) {
    ++video_calls;
    callback_frame_valid = data != NULL && width == FRAME_WIDTH &&
        height == FRAME_HEIGHT && pitch == FRAME_PITCH;
    if (callback_frame_valid) memcpy(observed_pixels, data, FRAME_BYTES);
}

static void audio_callback(int16_t left, int16_t right) {
    if (sound_mode && observed_audio_frames < SOUND_AUDIO_CAPACITY) {
        observed_audio[observed_audio_frames * 2u] = left;
        observed_audio[observed_audio_frames * 2u + 1u] = right;
        ++observed_audio_frames;
        ++sound_total_submitted_frames;
        ++sound_total_processed_frames;
    }
    ++audio_calls;
}

static size_t audio_batch_callback(const int16_t *data, size_t frames) {
    size_t reported = frames;
    if (sound_mode) {
        last_batch_offered_frames = frames;
        last_batch_reported_frames = frames;
        if (data != NULL && frames <= SOUND_AUDIO_CAPACITY) {
            memcpy(observed_audio, data, frames * 2u * sizeof(int16_t));
            observed_audio_frames = frames;
        }
        sound_total_submitted_frames += frames;
        switch (sound_batch_return_mode) {
            case SOUND_BATCH_SHORT:
                reported = frames / 2u;
                break;
            case SOUND_BATCH_ZERO:
                reported = 0u;
                break;
            case SOUND_BATCH_OVER:
                reported = frames + 1u;
                break;
            case SOUND_BATCH_FULL:
            default:
                break;
        }
        last_batch_reported_frames = reported;
        const size_t processed = reported < frames ? reported : frames;
        sound_total_processed_frames += processed;
        sound_total_discarded_frames += frames - processed;
    }
    ++audio_batch_calls;
    return reported;
}

static void input_poll_callback(void) { ++poll_calls; }

static int16_t input_state_callback(unsigned port, unsigned device,
                                    unsigned index, unsigned id) {
    if (sound_mode) {
        CHECK(port == 0u && device == RETRO_DEVICE_JOYPAD && index == 0u,
              "sound input query uses player 1 RetroPad");
        if (id == RETRO_DEVICE_ID_JOYPAD_B)
            return (sound_buttons & (uint16_t)(UINT16_C(1) << id)) != 0u;
        if (id == RETRO_DEVICE_ID_JOYPAD_RIGHT)
            return right_state != 0u;
        return 0;
    }
    CHECK(port == 0u && device == RETRO_DEVICE_JOYPAD && index == 0u,
          "input query uses player 1 RetroPad");
    CHECK(id == RETRO_DEVICE_ID_JOYPAD_RIGHT,
          "input query uses RetroPad RIGHT");
    return id == RETRO_DEVICE_ID_JOYPAD_RIGHT ? (int16_t)right_state : 0;
}

static bool create_native_reference(void) {
    gn_manifest manifest;
    memset(&manifest, 0, sizeof(manifest));
    manifest.version = GN_MANIFEST_VERSION;
    manifest.profile = GN_PROFILE_PUBLIC_FIXTURE;
    manifest.region_count = 1u;
    manifest.regions[0] = (gn_region){
        0u, CONTENT_BYTES, content, sizeof(content), GN_REGION_ROM};
    if (gn_create(&native_reference) != GN_STATUS_OK) return false;
    if (gn_load(native_reference, &manifest) != GN_STATUS_OK) {
        gn_destroy(native_reference);
        native_reference = NULL;
        return false;
    }
    return true;
}

static bool advance_native_reference(uint32_t input, uint32_t *pixels) {
    const gn_frame_request request = {
        input, GN_PIXEL_XRGB8888, FRAME_WIDTH, FRAME_HEIGHT, FRAME_PITCH,
        (uint8_t *)pixels, FRAME_BYTES, NULL, 0u};
    gn_frame_result result;
    const gn_status status = gn_advance_frame(native_reference, &request, &result);
    return status == GN_STATUS_OK && result.reason == GN_RUN_STOPPED;
}

static bool read_content(const char *path) {
    FILE *file = fopen(path, "rb");
    if (file == NULL) return false;
    const size_t count = fread(content, 1u, sizeof(content), file);
    const int extra = fgetc(file);
    const int close_status = fclose(file);
    return count == sizeof(content) && extra == EOF && close_status == 0;
}

static void require_export(const char *name) {
#if defined(_WIN32)
    const HMODULE core = GetModuleHandleA("glueyneo_libretro.dll");
    CHECK(core != NULL && GetProcAddress(core, name) != NULL, name);
#else
    CHECK(dlsym(RTLD_DEFAULT, name) != NULL, name);
#endif
}

static void run_and_compare(bool right_pressed, const char *label) {
    const unsigned old_polls = poll_calls;
    const unsigned old_videos = video_calls;
    right_state = right_pressed ? 1u : 0u;
    callback_frame_valid = false;
    retro_run();
    CHECK(poll_calls == old_polls + 1u, "one input poll per retro_run");
    CHECK(video_calls == old_videos + 1u, "one video callback per retro_run");
    CHECK(callback_frame_valid, "native pixel buffer valid during video callback");
    uint32_t expected[FRAME_WIDTH * FRAME_HEIGHT];
    CHECK(advance_native_reference(right_pressed ? GN_INPUT_RIGHT : 0u, expected),
          "independent native comparison frame is valid");
    if (callback_frame_valid) {
        CHECK(memcmp(observed_pixels, expected, FRAME_BYTES) == 0, label);
    }
}

static uint32_t sound_read_u32_be(const uint8_t *bytes) {
    return ((uint32_t)bytes[0] << 24) | ((uint32_t)bytes[1] << 16) |
           ((uint32_t)bytes[2] << 8) | (uint32_t)bytes[3];
}

static bool read_sound_content(const char *path) {
    FILE *file = fopen(path, "rb");
    if (file == NULL) return false;
    if (fseek(file, 0L, SEEK_END) != 0) {
        (void)fclose(file);
        return false;
    }
    const long measured = ftell(file);
    if (measured < 0L || (uint64_t)measured > SOUND_CONTENT_LIMIT ||
        fseek(file, 0L, SEEK_SET) != 0) {
        (void)fclose(file);
        return false;
    }
    sound_content_size = (size_t)measured;
    sound_content = (uint8_t *)malloc(sound_content_size);
    if (sound_content == NULL) {
        (void)fclose(file);
        return false;
    }
    const size_t count = fread(sound_content, 1u, sound_content_size, file);
    const int extra = fgetc(file);
    const int close_status = fclose(file);
    return count == sound_content_size && extra == EOF && close_status == 0;
}

static bool create_native_sound_reference(void) {
    if (sound_content == NULL || sound_content_size < 16u ||
        memcmp(sound_content, "GNMV", 4u) != 0 ||
        sound_read_u32_be(sound_content + 4u) != GN_MVS_MANIFEST_VERSION_ZOOM ||
        sound_read_u32_be(sound_content + 8u) != GN_MVS_PROFILE_MSX ||
        sound_read_u32_be(sound_content + 12u) != GN_MVS_V3_MAX_REGIONS)
        return false;
    gn_mvs_manifest_v3 manifest;
    memset(&manifest, 0, sizeof(manifest));
    manifest.version = GN_MVS_MANIFEST_VERSION_ZOOM;
    manifest.profile = GN_MVS_PROFILE_MSX;
    manifest.region_count = GN_MVS_V3_MAX_REGIONS;
    size_t cursor = 16u;
    for (size_t index = 0u; index < manifest.region_count; ++index) {
        if (cursor > sound_content_size || sound_content_size - cursor < 12u)
            return false;
        const uint32_t role = sound_read_u32_be(sound_content + cursor);
        const uint32_t high = sound_read_u32_be(sound_content + cursor + 4u);
        const uint32_t low = sound_read_u32_be(sound_content + cursor + 8u);
        cursor += 12u;
        if (high != 0u || low == 0u || (size_t)low > sound_content_size - cursor)
            return false;
        manifest.regions[index] = (gn_mvs_region){
            (gn_mvs_region_role)role, sound_content + cursor, (size_t)low,
            (size_t)low, GN_MVS_LAYOUT_LINEAR};
        cursor += (size_t)low;
    }
    if (cursor != sound_content_size || gn_create(&native_reference) != GN_STATUS_OK)
        return false;
    if (gn_load_mvs_v3(native_reference, &manifest) != GN_STATUS_OK) {
        gn_destroy(native_reference);
        native_reference = NULL;
        return false;
    }
    return true;
}

static void run_and_compare_sound_frame(bool fire_pressed, const char *label) {
    const unsigned old_polls = poll_calls;
    const unsigned old_videos = video_calls;
    const unsigned old_batches = audio_batch_calls;
    right_state = 0u;
    sound_buttons = fire_pressed
        ? (uint16_t)(UINT16_C(1) << RETRO_DEVICE_ID_JOYPAD_B) : 0u;
    callback_frame_valid = false;
    observed_audio_frames = 0u;
    memset(observed_audio, 0, sizeof(observed_audio));
    retro_run();
    CHECK(poll_calls == old_polls + 1u, "one sound input poll per retro_run");
    CHECK(video_calls == old_videos + 1u, "one sound video callback per retro_run");
    CHECK(callback_frame_valid, "sound frame pixels are valid during callback");

    const uint32_t input_mask = fire_pressed ? GN_MVS_INPUT_P1_A : 0u;
    const gn_mvs_frame_request_v1 request = {
        GN_MVS_FRAME_REQUEST_V1_VERSION, input_mask, GN_PIXEL_XRGB8888,
        FRAME_WIDTH, FRAME_HEIGHT, FRAME_PITCH,
        (uint8_t *)native_sound_pixels, FRAME_BYTES, native_sound_audio,
        SOUND_AUDIO_CAPACITY
    };
    gn_mvs_frame_result_v1 result;
    memset(&result, 0, sizeof(result));
    CHECK(gn_mvs_advance_frame_v1(native_reference, &request, sizeof(request),
                                  &result, sizeof(result)) == GN_STATUS_OK,
          "native comparison advances one bounded MVS frame");
    CHECK(result.audio_frames_delivered == result.audio_frames_generated,
          "native comparison receives every generated PCM frame");
    sound_total_generated_frames += result.audio_frames_generated;
    CHECK(audio_batch_calls == old_batches + 1u,
          "one batch callback receives each nonempty MVS audio block");
    CHECK(observed_audio_frames == result.audio_frames_delivered,
          "batch callback frame count matches the native result");
    if (callback_frame_valid) {
        CHECK(memcmp(observed_pixels, native_sound_pixels, FRAME_BYTES) == 0,
              "same sound guest and input produce identical native/libretro video");
    }
    if (observed_audio_frames == result.audio_frames_delivered) {
        CHECK(memcmp(observed_audio, native_sound_audio,
                     observed_audio_frames * 2u * sizeof(int16_t)) == 0,
              label);
    }
}

static size_t count_log_lines_containing(const char *needle) {
    size_t matches = 0u;
    for (size_t index = 0u; index < log_line_count; ++index)
        if (strstr(log_lines[index], needle) != NULL) ++matches;
    return matches;
}

static void run_sound_delivery_case(bool fire_pressed,
                                    enum sound_batch_return_mode return_mode,
                                    bool use_batch, bool use_sample_callback,
                                    const char *label) {
    const unsigned old_polls = poll_calls;
    const unsigned old_videos = video_calls;
    const unsigned old_batches = audio_batch_calls;
    const unsigned old_samples = audio_calls;
    const size_t old_submitted = sound_total_submitted_frames;
    const size_t old_processed = sound_total_processed_frames;
    const size_t old_discarded = sound_total_discarded_frames;
    const size_t old_unsubmitted = sound_total_unsubmitted_frames;
    right_state = 0u;
    sound_buttons = fire_pressed
        ? (uint16_t)(UINT16_C(1) << RETRO_DEVICE_ID_JOYPAD_B) : 0u;
    sound_batch_return_mode = return_mode;
    last_batch_offered_frames = 0u;
    last_batch_reported_frames = 0u;
    observed_audio_frames = 0u;
    memset(observed_audio, 0, sizeof(observed_audio));
    retro_set_audio_sample(use_sample_callback ? audio_callback : NULL);
    retro_set_audio_sample_batch(use_batch ? audio_batch_callback : NULL);
    callback_frame_valid = false;
    retro_run();

    CHECK(poll_calls == old_polls + 1u,
          "one sound input poll for each callback-consumption case");
    CHECK(video_calls == old_videos + 1u,
          "one video frame for each callback-consumption case");
    CHECK(callback_frame_valid,
          "callback-consumption frame pixels are valid");

    const uint32_t input_mask = fire_pressed ? GN_MVS_INPUT_P1_A : 0u;
    const gn_mvs_frame_request_v1 request = {
        GN_MVS_FRAME_REQUEST_V1_VERSION, input_mask, GN_PIXEL_XRGB8888,
        FRAME_WIDTH, FRAME_HEIGHT, FRAME_PITCH,
        (uint8_t *)native_sound_pixels, FRAME_BYTES, native_sound_audio,
        SOUND_AUDIO_CAPACITY
    };
    gn_mvs_frame_result_v1 result;
    memset(&result, 0, sizeof(result));
    CHECK(gn_mvs_advance_frame_v1(native_reference, &request, sizeof(request),
                                  &result, sizeof(result)) == GN_STATUS_OK,
          "native frame advances once for callback-consumption control");
    CHECK(result.audio_frames_generated == result.audio_frames_delivered,
          "native control captures all generated frames");
    sound_total_generated_frames += result.audio_frames_generated;

    const size_t expected_batches = use_batch ? 1u : 0u;
    CHECK(audio_batch_calls == old_batches + expected_batches,
          "MVS submits each produced block once to the selected batch path");
    const size_t expected_sample_calls = use_batch || !use_sample_callback
        ? 0u : result.audio_frames_delivered;
    CHECK(audio_calls == old_samples + expected_sample_calls,
          "sample fallback runs only when the batch callback is absent");
    CHECK(observed_audio_frames == (use_batch || use_sample_callback
              ? result.audio_frames_delivered : 0u),
          "callback captures the exact submitted frame count");
    if (use_batch) {
        size_t expected_report = result.audio_frames_delivered;
        if (return_mode == SOUND_BATCH_SHORT)
            expected_report /= 2u;
        else if (return_mode == SOUND_BATCH_ZERO)
            expected_report = 0u;
        else if (return_mode == SOUND_BATCH_OVER)
            ++expected_report;
        const size_t expected_processed = expected_report <
                result.audio_frames_delivered
            ? expected_report : result.audio_frames_delivered;
        CHECK(last_batch_offered_frames == result.audio_frames_generated,
              "batch submission equals the native generated block");
        CHECK(last_batch_reported_frames == expected_report,
              "frontend return scenario is applied to the submitted block");
        CHECK(sound_total_processed_frames - old_processed == expected_processed,
              "processed count is bounded by submitted frames");
        CHECK(sound_total_discarded_frames - old_discarded ==
                  result.audio_frames_delivered - expected_processed,
              "only the unprocessed suffix is discarded");
        CHECK(sound_total_submitted_frames - old_submitted ==
                  result.audio_frames_generated,
              "submitted count matches one native output block");
        CHECK(sound_total_unsubmitted_frames == old_unsubmitted,
              "a callback-present block is not classified as unsubmitted");
        CHECK(observed_audio_frames == result.audio_frames_delivered &&
                  memcmp(observed_audio, native_sound_audio,
                         observed_audio_frames * 2u * sizeof(int16_t)) == 0,
              label);
    } else if (use_sample_callback) {
        CHECK(sound_total_processed_frames - old_processed ==
                  result.audio_frames_delivered,
              "void sample callbacks process the full submitted frame");
        CHECK(sound_total_discarded_frames == old_discarded,
              "per-sample fallback has no unprocessed suffix");
        CHECK(sound_total_submitted_frames - old_submitted ==
                  result.audio_frames_generated,
              "per-sample path submits exactly the native block size");
        CHECK(observed_audio_frames == result.audio_frames_delivered &&
                  memcmp(observed_audio, native_sound_audio,
                         observed_audio_frames * 2u * sizeof(int16_t)) == 0,
              label);
    } else {
        sound_total_unsubmitted_frames += result.audio_frames_generated;
        CHECK(sound_total_unsubmitted_frames - old_unsubmitted ==
                  result.audio_frames_generated,
              "missing callbacks discard this bounded block after execution");
    }
    CHECK(memcmp(observed_pixels, native_sound_pixels, FRAME_BYTES) == 0,
          "callback outcome does not change guest frame time or video");
}

static int run_sound_contract(const char *path) {
    sound_mode = true;
    sound_batch_return_mode = SOUND_BATCH_FULL;
    sound_total_submitted_frames = 0u;
    sound_total_processed_frames = 0u;
    sound_total_discarded_frames = 0u;
    sound_total_unsubmitted_frames = 0u;
    sound_total_generated_frames = 0u;
    log_line_count = 0u;
    if (!read_sound_content(path)) {
        fprintf(stderr, "could not read generated public sound fixture\n");
        return 2;
    }
    retro_set_environment(environment_callback);
    retro_set_video_refresh(video_callback);
    retro_set_audio_sample(audio_callback);
    retro_set_audio_sample_batch(audio_batch_callback);
    retro_set_input_poll(input_poll_callback);
    retro_set_input_state(input_state_callback);
    retro_init();

    struct retro_game_info game = {NULL, sound_content, sound_content_size, NULL};
    CHECK(retro_load_game(&game), "ordinary libretro load accepts generated GNMV v3");
    CHECK(create_native_sound_reference(), "native control loads the same GNMV bytes");
    if (native_reference != NULL) {
        run_and_compare_sound_frame(false,
            "neutral-frame libretro PCM matches native output");
        run_and_compare_sound_frame(false,
            "sustained-tone libretro PCM matches native output");
        run_and_compare_sound_frame(true,
            "fire-burst libretro PCM matches native output");
        run_and_compare_sound_frame(false,
            "released-fire libretro PCM matches native output");
        run_sound_delivery_case(false, SOUND_BATCH_SHORT, true, true,
            "short batch submission preserves the exact offered PCM block");
        run_sound_delivery_case(false, SOUND_BATCH_ZERO, true, true,
            "zero batch return drops only this block");
        run_sound_delivery_case(false, SOUND_BATCH_OVER, true, true,
            "over-reported batch return is bounded to the submitted block");
        run_sound_delivery_case(true, SOUND_BATCH_FULL, false, true,
            "per-sample fallback matches native fire-burst PCM");
        run_sound_delivery_case(false, SOUND_BATCH_FULL, false, false,
            "no callback still advances guest and discards one bounded block");
        retro_set_audio_sample(audio_callback);
        retro_set_audio_sample_batch(audio_batch_callback);
        sound_batch_return_mode = SOUND_BATCH_FULL;
        run_sound_delivery_case(false, SOUND_BATCH_FULL, true, true,
            "full callback after discard has no stale queued audio");
        CHECK(count_log_lines_containing(
                  "MVS audio callback left PCM unprocessed") > 0u,
              "short and zero callbacks produce a bounded drop diagnostic");
        CHECK(count_log_lines_containing(
                  "MVS audio callback count exceeded submitted frames") > 0u,
              "impossible callback count is diagnosed");
        CHECK(sound_total_processed_frames + sound_total_discarded_frames ==
                  sound_total_submitted_frames,
              "processed and discarded frames account for every submission");
        CHECK(sound_total_submitted_frames + sound_total_unsubmitted_frames ==
                  sound_total_generated_frames,
              "generated frames are submitted or deliberately discarded");

        retro_reset();
        CHECK(gn_reset(native_reference) == GN_STATUS_OK,
              "native reference reset clears its converter state");
        run_sound_delivery_case(false, SOUND_BATCH_FULL, true, true,
            "reset frame PCM starts from clean per-instance state");
        const size_t partial_warnings_before_reset = count_log_lines_containing(
            "MVS audio callback left PCM unprocessed");
        run_sound_delivery_case(false, SOUND_BATCH_SHORT, true, true,
            "reset short callback drops only its new suffix");
        CHECK(count_log_lines_containing(
                  "MVS audio callback left PCM unprocessed") ==
                  partial_warnings_before_reset + 1u,
              "reset clears the one-time audio drop diagnostic state");

        retro_unload_game();
        CHECK(retro_load_game(&game), "MVS content reloads after audio discard");
        CHECK(gn_reset(native_reference) == GN_STATUS_OK,
              "native control reload starts with clean converter history");
        run_sound_delivery_case(false, SOUND_BATCH_FULL, true, true,
            "unload and reload leave no stale audio suffix");
    }
    retro_unload_game();
    gn_destroy(native_reference);
    native_reference = NULL;
    retro_deinit();
    free(sound_content);
    sound_content = NULL;
    return failures == 0u ? 0 : 1;
}

int main(int argc, char **argv) {
    if (argc == 3 && strcmp(argv[1], "--sound") == 0)
        return run_sound_contract(argv[2]);
    if (argc != 2 || !read_content(argv[1])) {
        fprintf(stderr, "usage: libretro_callback_test <generated-content>\n");
        return 2;
    }

    const char *opted_out[] = {
        "retro_load_game_special", "retro_serialize_size", "retro_serialize",
        "retro_unserialize", "retro_get_memory_data", "retro_get_memory_size",
        "retro_cheat_reset", "retro_cheat_set"};
    for (size_t index = 0u; index < sizeof(opted_out) / sizeof(opted_out[0]); ++index) {
        require_export(opted_out[index]);
    }

    retro_set_environment(environment_callback);
    retro_set_video_refresh(video_callback);
    retro_set_audio_sample(audio_callback);
    retro_set_audio_sample_batch(audio_batch_callback);
    retro_set_input_poll(input_poll_callback);
    retro_set_input_state(input_state_callback);
    retro_init();

    struct retro_system_info system_info;
    memset(&system_info, 0, sizeof(system_info));
    retro_get_system_info(&system_info);
    CHECK(system_info.need_fullpath == false, "in-memory content is requested");

    CHECK(!retro_load_game(NULL), "no-content load is rejected");
    struct retro_game_info game = {NULL, content, CONTENT_BYTES, NULL};
    game.size = CONTENT_BYTES - 1u;
    CHECK(!retro_load_game(&game), "truncated content is rejected");
    game.size = CONTENT_BYTES;
    content[7] = 2u;
    CHECK(!retro_load_game(&game), "unsupported content version is rejected");
    content[7] = 1u;
    content[16u + 0x100u] ^= 1u;
    CHECK(!retro_load_game(&game), "native fixture validation failure is rejected");
    content[16u + 0x100u] ^= 1u;
    reject_pixel_format = true;
    CHECK(!retro_load_game(&game), "unsupported pixel format is rejected");
    reject_pixel_format = false;
    CHECK(retro_load_game(&game), "valid generated content loads");
    CHECK(format_calls == 3u, "pixel format negotiation runs for native, rejected, and valid loads");

    struct retro_system_av_info av_info;
    memset(&av_info, 0, sizeof(av_info));
    retro_get_system_av_info(&av_info);
    CHECK(av_info.geometry.base_width == FRAME_WIDTH &&
          av_info.geometry.base_height == FRAME_HEIGHT &&
          av_info.timing.fps == 60.0 && av_info.timing.sample_rate == 48000.0,
          "fixed fixture geometry and nominal rates are reported");

    CHECK(!retro_load_game_special(0u, NULL, 0u),
          "special-content loading is opted out");
    CHECK(retro_serialize_size() == 0u, "serialization size is zero");
    CHECK(!retro_serialize(NULL, 0u), "serialization is opted out");
    CHECK(!retro_unserialize(NULL, 0u), "unserialization is opted out");
    CHECK(retro_get_memory_data(RETRO_MEMORY_SYSTEM_RAM) == NULL,
          "raw memory data is unavailable");
    CHECK(retro_get_memory_size(RETRO_MEMORY_SYSTEM_RAM) == 0u,
          "raw memory size is zero");
    retro_cheat_reset();
    retro_cheat_set(0u, true, "fixture-no-op");

    CHECK(create_native_reference(), "independent native instance loads same content");
    run_and_compare(false, "no-input callback pixels match native output");
    run_and_compare(true, "RIGHT callback pixels match native output");
    CHECK(observed_pixels[16u * FRAME_WIDTH + 16u] == 0u &&
          observed_pixels[16u * FRAME_WIDTH + 24u] == UINT32_C(0x00ffffff),
          "RIGHT moves the guest marker by one pixel");
    run_and_compare(false, "no-RIGHT control pixels match native output");
    CHECK(audio_calls == 0u && audio_batch_calls == 0u,
          "zero produced audio frames do not invoke audio callbacks");

    retro_unload_game();
    gn_destroy(native_reference);
    native_reference = NULL;
    const unsigned old_polls = poll_calls;
    const unsigned old_videos = video_calls;
    retro_run();
    CHECK(poll_calls == old_polls && video_calls == old_videos,
          "run after unload does not access the destroyed instance");

    CHECK(retro_load_game(&game), "same content reloads after unload");
    gn_destroy(native_reference);
    native_reference = NULL;
    CHECK(create_native_reference(), "native control instance reloads content");
    run_and_compare(false, "wrong-input control remains equal to native output");
    CHECK(observed_pixels[16u * FRAME_WIDTH + 16u] == UINT32_C(0x00ffffff) &&
          observed_pixels[16u * FRAME_WIDTH + 24u] == 0u,
          "no-RIGHT control does not satisfy the RIGHT movement expectation");

    retro_unload_game();
    gn_destroy(native_reference);
    native_reference = NULL;
    retro_deinit();
    return failures == 0u ? 0 : 1;
}
