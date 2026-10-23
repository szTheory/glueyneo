/* SPDX-License-Identifier: MIT */
#include "glueyneo/glueyneo.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "unity.h"

enum {
    SOUND_HEADER_BYTES = 16u,
    SOUND_REGION_COUNT = 8u,
    SOUND_DESCRIPTOR_BYTES = 12u,
    SOUND_WIDTH = 320u,
    SOUND_HEIGHT = 224u
};

#define SOUND_PITCH ((size_t)SOUND_WIDTH * sizeof(uint32_t))
#define SOUND_PIXEL_BYTES (SOUND_PITCH * (size_t)SOUND_HEIGHT)

static gn_instance *instance;
static uint8_t *content;
static size_t content_size;
static uint32_t *pixels;
static int16_t *audio;
static size_t audio_capacity;
static const char *fixture_path;

/* Declared here to keep this original fixture's format private to its C consumer. */
size_t public_sound_guest_size(void);
int public_sound_guest_build(uint8_t *bundle, size_t capacity);
int public_sound_guest_write(const char *path);

void setUp(void) {
    instance = NULL;
    content = NULL;
    content_size = 0u;
    pixels = NULL;
    audio = NULL;
    audio_capacity = 0u;
}

void tearDown(void) {
    gn_destroy(instance);
    instance = NULL;
    free(content);
    free(pixels);
    free(audio);
    content = NULL;
    pixels = NULL;
    audio = NULL;
}

static uint32_t read_u32_be(const uint8_t *bytes) {
    return ((uint32_t)bytes[0] << 24) | ((uint32_t)bytes[1] << 16) |
           ((uint32_t)bytes[2] << 8) | (uint32_t)bytes[3];
}

static int read_fixture(void) {
    FILE *file = fopen(fixture_path, "rb");
    if (file == NULL) return 0;
    if (fseek(file, 0L, SEEK_END) != 0) {
        (void)fclose(file);
        return 0;
    }
    const long measured = ftell(file);
    if (measured < 0L || (uint64_t)measured != public_sound_guest_size() ||
        fseek(file, 0L, SEEK_SET) != 0) {
        (void)fclose(file);
        return 0;
    }
    content_size = (size_t)measured;
    content = (uint8_t *)malloc(content_size);
    if (content == NULL) {
        (void)fclose(file);
        return 0;
    }
    const size_t count = fread(content, 1u, content_size, file);
    const int extra = fgetc(file);
    const int close_status = fclose(file);
    return count == content_size && extra == EOF && close_status == 0;
}

static int load_fixture(gn_instance **out_instance) {
    if (content == NULL || content_size < SOUND_HEADER_BYTES ||
        memcmp(content, "GNMV", 4u) != 0 ||
        read_u32_be(content + 4u) != GN_MVS_MANIFEST_VERSION_ZOOM ||
        read_u32_be(content + 8u) != GN_MVS_PROFILE_MSX ||
        read_u32_be(content + 12u) != SOUND_REGION_COUNT) return 0;

    gn_mvs_manifest_v3 manifest;
    memset(&manifest, 0, sizeof(manifest));
    manifest.version = GN_MVS_MANIFEST_VERSION_ZOOM;
    manifest.profile = GN_MVS_PROFILE_MSX;
    manifest.region_count = SOUND_REGION_COUNT;
    size_t cursor = SOUND_HEADER_BYTES;
    for (size_t index = 0u; index < SOUND_REGION_COUNT; ++index) {
        if (cursor > content_size ||
            content_size - cursor < SOUND_DESCRIPTOR_BYTES) return 0;
        const uint32_t role = read_u32_be(content + cursor);
        const uint32_t high = read_u32_be(content + cursor + 4u);
        const uint32_t low = read_u32_be(content + cursor + 8u);
        cursor += SOUND_DESCRIPTOR_BYTES;
        if (high != 0u || low == 0u || (size_t)low > content_size - cursor)
            return 0;
        manifest.regions[index] = (gn_mvs_region){
            (gn_mvs_region_role)role, content + cursor, (size_t)low,
            (size_t)low, GN_MVS_LAYOUT_LINEAR};
        cursor += (size_t)low;
    }
    if (cursor != content_size || gn_create(out_instance) != GN_STATUS_OK)
        return 0;
    return gn_load_mvs_v3(*out_instance, &manifest) == GN_STATUS_OK;
}

static int prepare_buffers(void) {
    pixels = (uint32_t *)malloc(SOUND_PIXEL_BYTES);
    if (pixels == NULL || instance == NULL ||
        gn_mvs_audio_capacity_v1(instance, &audio_capacity) != GN_STATUS_OK ||
        audio_capacity == 0u || audio_capacity > SIZE_MAX / (2u * sizeof(int16_t)))
        return 0;
    audio = (int16_t *)malloc(audio_capacity * 2u * sizeof(int16_t));
    return audio != NULL;
}

static int advance(uint32_t input_mask, gn_mvs_frame_result_v1 *result) {
    const gn_mvs_frame_request_v1 request = {
        GN_MVS_FRAME_REQUEST_V1_VERSION, input_mask, GN_PIXEL_XRGB8888,
        SOUND_WIDTH, SOUND_HEIGHT, SOUND_PITCH, (uint8_t *)pixels,
        SOUND_PIXEL_BYTES, audio, audio_capacity
    };
    memset(result, 0, sizeof(*result));
    return gn_mvs_advance_frame_v1(instance, &request, sizeof(request), result,
                                   sizeof(*result)) == GN_STATUS_OK;
}

static uint32_t pixel_at(size_t x, size_t y) {
    uint32_t pixel = 0u;
    memcpy(&pixel, (const uint8_t *)pixels + y * SOUND_PITCH +
                    x * sizeof(pixel), sizeof(pixel));
    return pixel;
}

static int has_source_derived_ssg_tone(const int16_t *samples, size_t frames) {
    if (frames < 800u) return 0;
    int64_t best = 0;
    for (size_t phase = 0u; phase < 48u; ++phase) {
        int64_t correlation = 0;
        for (size_t frame = 32u; frame < 800u; ++frame) {
            const int sign = ((frame + phase) % 48u) < 24u ? 1 : -1;
            if (samples[frame * 2u] != samples[frame * 2u + 1u]) return 0;
            correlation += (int64_t)samples[frame * 2u] * sign;
        }
        const int64_t magnitude = correlation < 0 ? -correlation : correlation;
        if (magnitude > best) best = magnitude;
    }
    return best / INT64_C(768) >= INT64_C(256);
}

static size_t different_audio_frames(const int16_t *left, const int16_t *right,
                                    size_t frames) {
    size_t different = 0u;
    for (size_t frame = 0u; frame < frames; ++frame) {
        if (left[frame * 2u] != right[frame * 2u] ||
            left[frame * 2u + 1u] != right[frame * 2u + 1u]) ++different;
    }
    return different;
}

static void public_sound_guest_runs_sustained_tone_and_fire_burst(void) {
    TEST_ASSERT_TRUE(read_fixture());
    TEST_ASSERT_TRUE(load_fixture(&instance));
    TEST_ASSERT_TRUE(prepare_buffers());

    gn_mvs_frame_result_v1 result;
    TEST_ASSERT_TRUE(advance(0u, &result));
    TEST_ASSERT_EQUAL_UINT32(GN_MVS_FRAME_RESULT_V1_VERSION, result.version);
    TEST_ASSERT_EQUAL_UINT32(48000u, result.audio_sample_rate);
    TEST_ASSERT_EQUAL_UINT32(2u, result.audio_channels);
    TEST_ASSERT_TRUE(result.audio_frames_generated >= 800u);
    TEST_ASSERT_TRUE(result.audio_frames_generated <= audio_capacity);
    TEST_ASSERT_EQUAL_UINT(result.audio_frames_generated,
                           result.audio_frames_delivered);
    TEST_ASSERT_EQUAL_UINT((SOUND_WIDTH * SOUND_HEIGHT),
                           result.video_pixels_produced);
    TEST_ASSERT_EQUAL_UINT64(result.elapsed_cycles, result.frame_time_numerator);
    TEST_ASSERT_EQUAL_UINT64(UINT64_C(12000000), result.frame_time_denominator);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x00000000), pixel_at(0u, 0u));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x00ffffff), pixel_at(1u, 0u));

    TEST_ASSERT_TRUE(advance(0u, &result));
    TEST_ASSERT_TRUE(has_source_derived_ssg_tone(audio,
                                                result.audio_frames_delivered));

    int16_t neutral[GN_MVS_AUDIO_CAPACITY_FRAMES_V1 * 2u];
    const size_t neutral_frames = result.audio_frames_delivered;
    memcpy(neutral, audio, neutral_frames * 2u * sizeof(int16_t));
    TEST_ASSERT_TRUE(advance(GN_MVS_INPUT_P1_A, &result));
    TEST_ASSERT_TRUE(result.audio_frames_delivered >= 800u);
    TEST_ASSERT_TRUE(different_audio_frames(neutral, audio,
                                           result.audio_frames_delivered) > 0u);
}

static void generated_sound_fixture_matches_its_tracked_recipe(void) {
    TEST_ASSERT_TRUE(read_fixture());
    uint8_t *rebuilt = (uint8_t *)malloc(content_size);
    TEST_ASSERT_NOT_NULL(rebuilt);
    TEST_ASSERT_TRUE(public_sound_guest_build(rebuilt, content_size));
    TEST_ASSERT_EQUAL_MEMORY(content, rebuilt, content_size);
    free(rebuilt);
}

int main(int argc, char **argv) {
    if (argc == 3 && strcmp(argv[1], "--write-fixture") == 0)
        return public_sound_guest_write(argv[2]) ? 0 : 1;
    if (argc != 2) {
        (void)fprintf(stderr,
            "usage: %s <public-sound-mvs.bin> | --write-fixture <path>\n", argv[0]);
        return 2;
    }
    fixture_path = argv[1];
    UNITY_BEGIN();
    RUN_TEST(public_sound_guest_runs_sustained_tone_and_fire_burst);
    RUN_TEST(generated_sound_fixture_matches_its_tracked_recipe);
    return UNITY_END();
}
