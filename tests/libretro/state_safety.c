/* SPDX-License-Identifier: MIT */
#include "glueyneo/glueyneo.h"
#include "libretro.h"
#include "save_fixture.h"
#include "sdk_private.h"
#include "chips/ym2610_candidate.h"
#include "unity.h"

#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

enum {
    SAFETY_WIDTH = 320,
    SAFETY_HEIGHT = 224,
    SAFETY_SAVE_RAM_BYTES = 65536,
    SAFETY_STATE_HEADER_BYTES = 72,
    SAFETY_SECTION_HEADER_BYTES = 8,
    SAFETY_YM_SECTION = 5
};

#define SAFETY_PITCH ((size_t)SAFETY_WIDTH * sizeof(uint32_t))
#define SAFETY_FRAME_BYTES (SAFETY_PITCH * (size_t)SAFETY_HEIGHT)

static uint32_t captured_pixels[SAFETY_WIDTH * SAFETY_HEIGHT];
static int16_t captured_audio[GN_MVS_AUDIO_CAPACITY_FRAMES_V1 * 2u];
static size_t captured_audio_frames;
static bool captured_frame_valid;
static uint32_t sampled_input;
static unsigned video_callbacks;
static unsigned audio_callbacks;
static unsigned assertion_count;
static unsigned assertion_failures;

#define SAFETY_CHECK(condition, label) \
    safety_check((condition) ? 1 : 0, (label), (unsigned)__LINE__)

static void safety_check(int passed, const char *label, unsigned line) {
    ++assertion_count;
    if (!passed) {
        ++assertion_failures;
        (void)fprintf(stderr, "FAIL line %u: %s\n", line, label);
    }
}

static bool environment_callback(unsigned command, void *data) {
    if (command == RETRO_ENVIRONMENT_SET_PIXEL_FORMAT && data != NULL)
        return *(enum retro_pixel_format *)data == RETRO_PIXEL_FORMAT_XRGB8888;
    if (command == RETRO_ENVIRONMENT_SET_SYSTEM_AV_INFO && data != NULL)
        return true;
    return false;
}

static void video_callback(const void *data, unsigned width, unsigned height,
                           size_t pitch) {
    ++video_callbacks;
    captured_frame_valid = data != NULL && width == SAFETY_WIDTH &&
        height == SAFETY_HEIGHT && pitch == SAFETY_PITCH;
    if (captured_frame_valid) memcpy(captured_pixels, data, SAFETY_FRAME_BYTES);
}

static void audio_callback(int16_t left, int16_t right) {
    if (captured_audio_frames < GN_MVS_AUDIO_CAPACITY_FRAMES_V1) {
        captured_audio[captured_audio_frames * 2u] = left;
        captured_audio[captured_audio_frames * 2u + 1u] = right;
        ++captured_audio_frames;
    }
    ++audio_callbacks;
}

static size_t audio_batch_callback(const int16_t *data, size_t frames) {
    if (data != NULL && frames <= GN_MVS_AUDIO_CAPACITY_FRAMES_V1) {
        memcpy(captured_audio, data, frames * 2u * sizeof(int16_t));
        captured_audio_frames = frames;
    } else {
        captured_audio_frames = 0u;
    }
    ++audio_callbacks;
    return frames;
}

static void input_poll_callback(void) {}

static int16_t input_state_callback(unsigned port, unsigned device,
                                    unsigned index, unsigned id) {
    if (port != 0u || device != RETRO_DEVICE_JOYPAD || index != 0u)
        return 0;
    if (id == RETRO_DEVICE_ID_JOYPAD_B &&
        (sampled_input & GN_MVS_INPUT_P1_A) != 0u)
        return 1;
    if (id == RETRO_DEVICE_ID_JOYPAD_A &&
        (sampled_input & GN_MVS_INPUT_P1_B) != 0u)
        return 1;
    if (id == RETRO_DEVICE_ID_JOYPAD_RIGHT &&
        (sampled_input & GN_MVS_INPUT_P1_RIGHT) != 0u)
        return 1;
    return 0;
}

static uint32_t read_u32be(const uint8_t *bytes) {
    return ((uint32_t)bytes[0] << 24) | ((uint32_t)bytes[1] << 16) |
           ((uint32_t)bytes[2] << 8) | (uint32_t)bytes[3];
}

static int find_state_section(const uint8_t *state, size_t size,
                              uint32_t wanted, size_t *out_offset,
                              size_t *out_length) {
    if (state == NULL || out_offset == NULL || out_length == NULL ||
        size < SAFETY_STATE_HEADER_BYTES)
        return 0;
    size_t cursor = SAFETY_STATE_HEADER_BYTES;
    for (size_t index = 0u; index < 5u; ++index) {
        if (cursor > size || size - cursor < SAFETY_SECTION_HEADER_BYTES)
            return 0;
        const uint32_t section = read_u32be(state + cursor);
        const uint32_t length = read_u32be(state + cursor + 4u);
        cursor += SAFETY_SECTION_HEADER_BYTES;
        if ((size_t)length > size - cursor) return 0;
        if (section == wanted) {
            *out_offset = cursor;
            *out_length = (size_t)length;
            return 1;
        }
        cursor += (size_t)length;
    }
    return 0;
}

static bool initialize_pair(uint8_t **out_bundle, size_t *out_bundle_size,
                            gn_instance **out_witness) {
    if (out_bundle == NULL || out_bundle_size == NULL || out_witness == NULL)
        return false;
    *out_bundle = NULL;
    *out_bundle_size = 0u;
    *out_witness = NULL;
    const size_t bundle_size = public_save_guest_size();
    if (bundle_size == 0u) return false;
    uint8_t *bundle = (uint8_t *)malloc(bundle_size);
    if (bundle == NULL || !public_save_guest_build(bundle, bundle_size)) {
        free(bundle);
        return false;
    }

    retro_set_environment(environment_callback);
    retro_set_video_refresh(video_callback);
    retro_set_audio_sample(audio_callback);
    retro_set_audio_sample_batch(audio_batch_callback);
    retro_set_input_poll(input_poll_callback);
    retro_set_input_state(input_state_callback);
    retro_init();
    const struct retro_game_info game = {NULL, bundle, bundle_size, NULL};
    if (!retro_load_game(&game) || !save_fixture_load(out_witness)) {
        retro_deinit();
        gn_destroy(*out_witness);
        *out_witness = NULL;
        free(bundle);
        return false;
    }

    *out_bundle = bundle;
    *out_bundle_size = bundle_size;
    return true;
}

static void destroy_pair(uint8_t *bundle, gn_instance *witness) {
    /* Stop every SAVE_RAM access before the adapter unload releases its owner. */
    retro_deinit();
    gn_destroy(witness);
    free(bundle);
}

static uint8_t *capture_adapter_state(size_t expected_size) {
    const size_t size = retro_serialize_size();
    if (size == 0u || size != expected_size) return NULL;
    uint8_t *state = (uint8_t *)malloc(size);
    if (state == NULL || !retro_serialize(state, size)) {
        free(state);
        return NULL;
    }
    return state;
}

static int state_pair_equal(gn_instance *witness, size_t capacity,
                            const char *label) {
    uint8_t *adapter_state = capture_adapter_state(capacity);
    uint8_t *native_state = NULL;
    size_t native_size = 0u;
    const int native_captured = save_fixture_capture(
        witness, &native_state, &native_size);
    const int equal = adapter_state != NULL && native_captured &&
        native_size == capacity && memcmp(adapter_state, native_state,
                                           capacity) == 0;
    SAFETY_CHECK(equal, label);
    free(adapter_state);
    free(native_state);
    return equal;
}

static int run_adapter_and_witness(gn_instance *witness, uint32_t input_mask) {
    sampled_input = input_mask;
    captured_audio_frames = 0u;
    captured_frame_valid = false;
    memset(captured_pixels, 0, sizeof(captured_pixels));
    memset(captured_audio, 0, sizeof(captured_audio));
    const unsigned old_video_callbacks = video_callbacks;
    const unsigned old_audio_callbacks = audio_callbacks;
    retro_run();
    const unsigned adapter_video_callbacks = video_callbacks - old_video_callbacks;
    const unsigned adapter_audio_callbacks = audio_callbacks - old_audio_callbacks;

    uint32_t native_pixels[SAFETY_WIDTH * SAFETY_HEIGHT];
    int16_t native_audio[GN_MVS_AUDIO_CAPACITY_FRAMES_V1 * 2u];
    memset(native_pixels, 0, sizeof(native_pixels));
    memset(native_audio, 0, sizeof(native_audio));
    const gn_mvs_frame_request_v1 request = {
        GN_MVS_FRAME_REQUEST_V1_VERSION, input_mask, GN_PIXEL_XRGB8888,
        SAFETY_WIDTH, SAFETY_HEIGHT, SAFETY_PITCH,
        (uint8_t *)native_pixels, sizeof(native_pixels), native_audio,
        GN_MVS_AUDIO_CAPACITY_FRAMES_V1
    };
    gn_mvs_frame_result_v1 result;
    memset(&result, 0, sizeof(result));
    const gn_status status = gn_mvs_advance_frame_v1(
        witness, &request, sizeof(request), &result, sizeof(result));
    SAFETY_CHECK(status == GN_STATUS_OK, "native witness advances the same frame");
    if (status != GN_STATUS_OK) return 0;
    SAFETY_CHECK(adapter_video_callbacks == 1u && captured_frame_valid,
                 "adapter submits one valid raw frame");
    SAFETY_CHECK(adapter_audio_callbacks == 1u,
                 "adapter submits one exact core audio batch");
    SAFETY_CHECK(result.reason == GN_RUN_BUDGET && result.elapsed_cycles > 0u,
                 "native witness reports deterministic completed-frame cycles");
    SAFETY_CHECK(memcmp(captured_pixels, native_pixels,
                        sizeof(native_pixels)) == 0,
                 "adapter raw pixels match the native witness");
    SAFETY_CHECK(captured_audio_frames == result.audio_frames_delivered &&
                     result.audio_frames_generated ==
                         result.audio_frames_delivered &&
                     memcmp(captured_audio, native_audio,
                            captured_audio_frames * 2u * sizeof(int16_t)) == 0,
                 "adapter PCM matches the native witness byte-for-byte");
    return 1;
}

static int check_pair_loaded(gn_instance *witness, size_t *out_capacity,
                             uint8_t **out_sram, size_t *out_sram_size) {
    size_t native_capacity = 0u;
    uint8_t *sram = (uint8_t *)retro_get_memory_data(RETRO_MEMORY_SAVE_RAM);
    const size_t sram_size = retro_get_memory_size(RETRO_MEMORY_SAVE_RAM);
    const gn_status capacity_status = gn_state_capacity_v1(
        witness, &native_capacity);
    const bool valid = retro_serialize_size() > 0u &&
        retro_serialize_size() == native_capacity &&
        capacity_status == GN_STATUS_OK && sram != NULL &&
        sram_size == SAFETY_SAVE_RAM_BYTES;
    SAFETY_CHECK(valid,
                 "adapter and independent witness load the same bounded MVS content");
    if (!valid) return 0;
    *out_capacity = native_capacity;
    *out_sram = sram;
    *out_sram_size = sram_size;
    return 1;
}

static void state_rejection_and_continuation(void) {
    uint8_t *bundle = NULL;
    size_t bundle_size = 0u;
    gn_instance *witness = NULL;
    uint8_t *valid_state = NULL;
    uint8_t *corrupt_state = NULL;
    uint8_t *sram_before = NULL;
    uint8_t *retained_sram = NULL;
    size_t capacity = 0u;
    size_t sram_size = 0u;
    size_t ym_offset = 0u;
    size_t ym_length = 0u;
    const bool loaded = initialize_pair(&bundle, &bundle_size, &witness);
    SAFETY_CHECK(loaded, "original save guest loads in adapter and native witness");
    if (!loaded) goto cleanup;
    if (!check_pair_loaded(witness, &capacity, &retained_sram, &sram_size))
        goto cleanup;

    SAFETY_CHECK(run_adapter_and_witness(witness, GN_MVS_INPUT_P1_A),
                 "guest A establishes a matched completed-call boundary");
    valid_state = capture_adapter_state(capacity);
    SAFETY_CHECK(valid_state != NULL,
                 "adapter captures a valid state before nested corruption");
    if (valid_state == NULL) goto cleanup;
    SAFETY_CHECK(state_pair_equal(witness, capacity,
                                  "adapter and witness baseline bytes match"),
                 "independent witness has the same baseline state");
    corrupt_state = (uint8_t *)malloc(capacity);
    sram_before = (uint8_t *)malloc(sram_size);
    SAFETY_CHECK(corrupt_state != NULL && sram_before != NULL,
                 "bounded corruption and retained-memory snapshots allocate");
    if (corrupt_state == NULL || sram_before == NULL) goto cleanup;
    memcpy(corrupt_state, valid_state, capacity);
    memcpy(sram_before, retained_sram, sram_size);

    const int located = find_state_section(corrupt_state, capacity,
        SAFETY_YM_SECTION, &ym_offset, &ym_length);
    SAFETY_CHECK(located && ym_length > 0u,
                 "valid GNST mutation locates the nested YM2610 payload");
    if (!located || ym_length == 0u) goto cleanup;
    ym2610_candidate_state_detail nested_detail;
    memset(&nested_detail, 0, sizeof(nested_detail));
    const ym2610_candidate_status valid_nested =
        ym2610_candidate_state_validate(corrupt_state + ym_offset,
                                        ym_length, &nested_detail);
    SAFETY_CHECK(valid_nested == YM2610_CANDIDATE_OK,
                 "unmodified nested YM2610 payload validates");
    corrupt_state[ym_offset] ^= 1u;
    memset(&nested_detail, 0, sizeof(nested_detail));
    const ym2610_candidate_status invalid_nested =
        ym2610_candidate_state_validate(corrupt_state + ym_offset,
                                        ym_length, &nested_detail);
    SAFETY_CHECK(invalid_nested == YM2610_CANDIDATE_INVALID_ARGUMENT &&
                     nested_detail.reason ==
                         YM2610_CANDIDATE_STATE_REASON_MAGIC,
                 "mutated state reaches the nested validator's magic rejection");

    SAFETY_CHECK(!retro_unserialize(corrupt_state, capacity),
                 "libretro callback rejects the real nested-invalid GNST payload");
    SAFETY_CHECK(retro_get_memory_data(RETRO_MEMORY_SAVE_RAM) == retained_sram &&
                     retro_get_memory_size(RETRO_MEMORY_SAVE_RAM) == sram_size,
                 "rejected restore retains the original SRAM pointer and extent");
    SAFETY_CHECK(memcmp(retained_sram, sram_before, sram_size) == 0,
                 "rejected restore leaves all retained SRAM bytes unchanged");
    SAFETY_CHECK(state_pair_equal(witness, capacity,
                                  "rejected restore leaves guest state and cycles unchanged"),
                 "rejected adapter and uninterrupted witness remain byte-identical");

    SAFETY_CHECK(run_adapter_and_witness(witness, 0u),
                 "both machines continue after nested restore rejection");
    SAFETY_CHECK(state_pair_equal(witness, capacity,
                                  "future guest, raw frame, PCM, and GNST timing match"),
                 "post-rejection continuation matches the independent witness");
    SAFETY_CHECK(retro_get_memory_data(RETRO_MEMORY_SAVE_RAM) == retained_sram &&
                     retro_get_memory_size(RETRO_MEMORY_SAVE_RAM) == sram_size,
                 "original frontend pointer and extent remain available after continuation");

cleanup:
    destroy_pair(bundle, witness);
    free(sram_before);
    free(corrupt_state);
    free(valid_state);
    TEST_ASSERT_EQUAL_MESSAGE(0u, assertion_failures,
                              "state rejection safety assertions pass");
}

static void retained_pointer_success_rejection_and_quiescence(void) {
    uint8_t *bundle = NULL;
    size_t bundle_size = 0u;
    gn_instance *witness = NULL;
    uint8_t *valid_state = NULL;
    uint8_t *corrupt_state = NULL;
    uint8_t *saved_sram = NULL;
    uint8_t *retained_sram = NULL;
    size_t capacity = 0u;
    size_t sram_size = 0u;
    size_t ym_offset = 0u;
    size_t ym_length = 0u;
    const bool loaded = initialize_pair(&bundle, &bundle_size, &witness);
    SAFETY_CHECK(loaded, "retention scenario loads original public guest content");
    if (!loaded) goto cleanup;
    if (!check_pair_loaded(witness, &capacity, &retained_sram, &sram_size))
        goto cleanup;

    SAFETY_CHECK(run_adapter_and_witness(witness, GN_MVS_INPUT_P1_A),
                 "retention scenario executes guest A before capture");
    valid_state = capture_adapter_state(capacity);
    saved_sram = (uint8_t *)malloc(sram_size);
    SAFETY_CHECK(valid_state != NULL && saved_sram != NULL,
                 "state and original SRAM snapshots fit their fixed bounds");
    if (valid_state == NULL || saved_sram == NULL) goto cleanup;
    memcpy(saved_sram, retained_sram, sram_size);
    SAFETY_CHECK(state_pair_equal(witness, capacity,
                                  "retention baseline matches native witness"),
                 "independent witness remains aligned with retained baseline");

    retained_sram[0x4321u] ^= UINT8_C(0x5a);
    SAFETY_CHECK(retro_get_memory_data(RETRO_MEMORY_SAVE_RAM) == retained_sram &&
                     retained_sram[0x4321u] ==
                         (uint8_t)(saved_sram[0x4321u] ^ UINT8_C(0x5a)),
                 "quiescent frontend write remains readable through its saved pointer");
    uint8_t *native_sram = NULL;
    size_t native_sram_size = 0u;
    SAFETY_CHECK(gn_private_mvs_save_ram_view(witness, &native_sram,
                                               &native_sram_size) == GN_STATUS_OK &&
                     native_sram != NULL && native_sram_size == sram_size,
                 "native witness exposes the same modeled SRAM extent");
    if (native_sram != NULL && native_sram_size == sram_size)
        native_sram[0x4321u] ^= UINT8_C(0x5a);

    SAFETY_CHECK(retro_unserialize(valid_state, capacity),
                 "successful callback restore applies captured historical state");
    SAFETY_CHECK(gn_state_restore_v1(witness, valid_state, capacity, NULL, 0u) ==
                     GN_STATUS_OK,
                 "native witness applies the same successful restore");
    SAFETY_CHECK(retro_get_memory_data(RETRO_MEMORY_SAVE_RAM) == retained_sram &&
                     retro_get_memory_size(RETRO_MEMORY_SAVE_RAM) == sram_size,
                 "successful restore preserves the original pointer and extent");
    SAFETY_CHECK(memcmp(retained_sram, saved_sram, sram_size) == 0,
                 "successful historical restore updates the retained allocation in place");

    corrupt_state = (uint8_t *)malloc(capacity);
    SAFETY_CHECK(corrupt_state != NULL,
                 "rejection payload stays within the loaded state capacity");
    if (corrupt_state == NULL) goto cleanup;
    memcpy(corrupt_state, valid_state, capacity);
    const int located = find_state_section(corrupt_state, capacity,
        SAFETY_YM_SECTION, &ym_offset, &ym_length);
    SAFETY_CHECK(located && ym_length > 0u,
                 "retention rejection locates nested YM2610 bytes");
    if (!located || ym_length == 0u) goto cleanup;
    corrupt_state[ym_offset] ^= 1u;
    SAFETY_CHECK(!retro_unserialize(corrupt_state, capacity),
                 "rejected callback restore is exercised through the adapter");
    SAFETY_CHECK(retro_get_memory_data(RETRO_MEMORY_SAVE_RAM) == retained_sram &&
                     retro_get_memory_size(RETRO_MEMORY_SAVE_RAM) == sram_size,
                 "rejected restore continues to retain the original pointer extent");
    SAFETY_CHECK(memcmp(retained_sram, saved_sram, sram_size) == 0,
                 "rejected restore does not replace or rewrite retained backing");
    SAFETY_CHECK(state_pair_equal(witness, capacity,
                                  "accepted and rejected restore preserve usable state"),
                 "continued adapter and independent witness remain aligned");
    SAFETY_CHECK(run_adapter_and_witness(witness, 0u),
                 "retained pointer remains usable across restore and rejection");
    SAFETY_CHECK(state_pair_equal(witness, capacity,
                                  "retained-pointer continuation matches native output"),
                 "guest, raw frame, exact PCM, and serialized timing still match");
    retained_sram[0x1234u] ^= UINT8_C(0xa5);
    SAFETY_CHECK(retained_sram[0x1234u] ==
                     (uint8_t)(saved_sram[0x1234u] ^ UINT8_C(0xa5)) &&
                     retro_get_memory_data(RETRO_MEMORY_SAVE_RAM) == retained_sram,
                 "same saved pointer remains writable at the quiescent test seam");

cleanup:
    destroy_pair(bundle, witness);
    free(corrupt_state);
    free(saved_sram);
    free(valid_state);
    TEST_ASSERT_EQUAL_MESSAGE(0u, assertion_failures,
                              "retained-memory safety assertions pass");
}

void setUp(void) {}
void tearDown(void) {}

int main(int argc, char **argv) {
    if (argc != 2) {
        (void)fprintf(stderr, "usage: libretro_mvs_state_safety_test "
            "--state-rejection|--retention\n");
        return 2;
    }
    assertion_count = 0u;
    assertion_failures = 0u;
    (void)UnityBegin("libretro_mvs_state_safety_test");
    if (strcmp(argv[1], "--state-rejection") == 0) {
        RUN_TEST(state_rejection_and_continuation);
    } else if (strcmp(argv[1], "--retention") == 0) {
        RUN_TEST(retained_pointer_success_rejection_and_quiescence);
    } else {
        (void)fprintf(stderr, "unknown state-safety selection: %s\n", argv[1]);
        (void)UnityEnd();
        return 2;
    }
    const int result = UnityEnd();
    (void)printf("LIBRETRO_MVS_SAFETY_COUNTS cases=1 assertions=%u failures=%u\n",
                 assertion_count, assertion_failures);
    return result;
}
