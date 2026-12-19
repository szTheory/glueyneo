/* SPDX-License-Identifier: MIT */
/* Headless public-fixture harness.
 *
 * This executable links the installed glueyneo_libfuturo provider and calls
 * only its own proposed lf_* dispatcher. It never compiles adapter.c, includes
 * no provider-private header and calls no provider test hook. It runs the same
 * six-frame public-fixture schedule for the default XRGB8888 configuration and
 * the RGB24 configuration, exercises the snapshot/save/checked-lifecycle
 * topology, and writes one canonical trace per configuration. */
/* Strict C17 hides the POSIX lstat/S_ISREG declarations on glibc. */
#if !defined(_POSIX_C_SOURCE)
#define _POSIX_C_SOURCE 200809L
#endif
#include "glueyneo/gn_lf.h"
#include "glueyneo/glueyneo.h"

#include "lf_dispatch.h"
#include "lf_host.h"
#include "lf_trace.h"
#include "test_support.h"
#include "unity.h"

#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>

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

#define LF_HARNESS_PROFILE_ID "glueyneo-mvs-v1"
#define LF_HARNESS_XRGB_ID "glueyneo-mvs-v1"
#define LF_HARNESS_RGB24_ID "glueyneo-mvs-v1-rgb24"
#define LF_HARNESS_MEDIA_IDENTITY "glueyneo-mvs-sram-v1"
#define LF_HARNESS_INPUT_MASK UINT32_C(0x000FFFFF)

/* The public save guest polls P1 once, on its first execution, and then spins
 * in its terminal self-branch. The six-frame schedule therefore holds P1 A on
 * frames 0-1 and P1 B on frame 3, but only the first poll reaches a writer:
 * the observed SRAM is the documented A pattern. The trace still records the
 * B mask on frame 3, so the held-input schedule is exercised even though the
 * one-shot guest cannot re-enter its B branch. */
static const uint8_t lf_harness_expected_sram[LF_HOST_SRAM_COUNT] = {
    0x12u, 0x34u, 0x56u, 0x78u, 0x9au, 0xbcu
};

static char lf_harness_output_dir[1024];
static char lf_harness_channel[16] = "gnst";
static char lf_harness_witness_path[1100];
static char lf_harness_game_path[1100];
static char lf_harness_bios_path[1100];
static unsigned lf_harness_stage_sequence;
static uint64_t lf_harness_bundle_digest;
static int lf_harness_bundle_digest_set;

/* Publish each exported save through its own bounded staging file so the
 * host commit model performs a real store/readback. */
static int lf_harness_save_export(lf_instance *instance,
                                  lf_host_buffers *buffers,
                                  gn_lf_save_receipt *receipt,
                                  size_t *out_extent) {
    char path[1100];
    const unsigned sequence = ++lf_harness_stage_sequence;
    const int length = snprintf(path, sizeof(path), "%s/save-stage-%u.bin",
                                lf_harness_output_dir, sequence);
    if (length < 0 || (size_t)length >= sizeof(path)) return 0;
    return lf_host_save_export(instance, buffers, receipt, out_extent, path);
}

/* The opt-in private route accepts two caller-supplied ZIP spans. Both inputs
 * are bounded to 64 MiB, must be regular files and are never printed. */
#define LF_PRIVATE_MAX_BYTES ((uintmax_t)64u * 1024u * 1024u)
#define LF_PRIVATE_FRAME_BUDGET 8u

#define LF_HARNESS_XRGB_EXTENT \
    ((uint64_t)LF_HOST_VIDEO_WIDTH * (uint64_t)LF_HOST_VIDEO_HEIGHT * \
     UINT64_C(4))
#define LF_HARNESS_GNST_PREFIX_FRAMES 2u
#define LF_HARNESS_CONTINUATION_FRAMES 4u
#define LF_HARNESS_GNSV_PREFIX_FRAMES 1u

typedef struct lf_harness_fixture {
    lf_instance *instance;
    uint8_t *bundle;
    size_t bundle_size;
    lf_host_buffers buffers;
} lf_harness_fixture;

typedef struct lf_harness_process_meta {
    const char *mode;
    const char *channel;
    uint64_t started_ns;
    uint64_t finished_ns;
    size_t prefix_frames;
    size_t continuation_frames;
    size_t advance_records;
    size_t snapshot_bytes;
    size_t save_bytes;
    uint32_t discarded_pending;
    int destroy_status;
    int baseline_import_before_execution;
} lf_harness_process_meta;

extern size_t public_save_guest_size(void);

void setUp(void) {}
void tearDown(void) {}

static void lf_harness_make_id(char *buffer, size_t capacity, const char *tag,
                               uint32_t frame, const char *suffix) {
    (void)snprintf(buffer, capacity, "lf.harness.%s.frame-%u.%s", tag, frame,
                   suffix);
}

static int lf_harness_sram_matches(const uint8_t bytes[LF_HOST_SRAM_COUNT]) {
    return memcmp(bytes, lf_harness_expected_sram, LF_HOST_SRAM_COUNT) == 0;
}

static int lf_harness_rejected_record(const lf_run_result *result,
                                      uint32_t requested) {
    return result->struct_size == sizeof(*result) &&
           result->stop_reason == LF_STOP_REJECTED &&
           result->requested_units == requested &&
           result->actual_units == 0u && result->overshoot_units == 0u &&
           result->sampled_buttons == 0u && result->video_valid == 0u &&
           result->audio_valid == 0u && result->video_extent_bytes == 0u &&
           result->audio_produced_samples == 0u &&
           result->cumulative_units == 0u &&
           result->cumulative_core_ticks == 0u &&
           result->core_ticks_valid == 0u;
}

static void lf_harness_record_reject(lf_trace *trace, lf_status status,
                                     uint32_t requested) {
    lf_trace_record record;
    memset(&record, 0, sizeof(record));
    record.phase = LF_TRACE_PHASE_REJECT;
    record.status = (uint32_t)status;
    record.requested = requested;
    record.stop = (uint64_t)LF_STOP_REJECTED;
    SDK_CHECK_TRUE("lf.harness.trace.reject", lf_trace_write(trace, &record));
}

static void lf_harness_record_empty(lf_trace *trace, lf_trace_phase phase,
                                    lf_status status) {
    lf_trace_record record;
    memset(&record, 0, sizeof(record));
    record.phase = phase;
    record.status = (uint32_t)status;
    SDK_CHECK_TRUE("lf.harness.trace.phase", lf_trace_write(trace, &record));
}

static int lf_harness_open_instance(lf_instance **instance,
                                    const uint8_t *bundle, size_t bundle_size,
                                    lf_host_buffers *buffers, size_t stride,
                                    size_t row_bytes) {
    *instance = NULL;
    if (lf_create(LF_HARNESS_PROFILE_ID, NULL, instance) != LF_OK) return 0;
    lf_load_request load;
    memset(&load, 0, sizeof(load));
    load.struct_size = sizeof(load);
    load.content_data = bundle;
    load.content_size_bytes = bundle_size;
    load.configuration_id = LF_HARNESS_XRGB_ID;
    lf_load_result loaded;
    memset(&loaded, 0, sizeof(loaded));
    loaded.struct_size = sizeof(loaded);
    if (lf_load(*instance, &load, &loaded) != LF_OK || loaded.loaded != 1u)
        return 0;
    return lf_host_buffers_init(buffers, stride, row_bytes,
                                LF_HOST_AUDIO_SAMPLES);
}

static int lf_harness_fixture_open(lf_harness_fixture *fixture) {
    memset(fixture, 0, sizeof(*fixture));
    if (!lf_host_bundle_build(&fixture->bundle, &fixture->bundle_size))
        return 0;
    return lf_harness_open_instance(&fixture->instance, fixture->bundle,
                                    fixture->bundle_size, &fixture->buffers,
                                    LF_HOST_XRGB_STRIDE, LF_HOST_XRGB_STRIDE);
}

static void lf_harness_fixture_free(lf_harness_fixture *fixture) {
    lf_host_buffers_free(&fixture->buffers);
    lf_host_bundle_free(fixture->bundle);
    fixture->bundle = NULL;
    fixture->bundle_size = 0u;
}

/* One XRGB8888 frame through the provider. The record carries the canonical
 * visible extent and the FNV digests over the visible row bytes and delivered
 * audio prefix. */
static int lf_harness_advance(lf_instance *instance, lf_host_buffers *buffers,
                              uint32_t buttons, lf_trace_record *record) {
    lf_input input;
    memset(&input, 0, sizeof(input));
    input.struct_size = sizeof(input);
    input.buttons = buttons;
    if (lf_set_input(instance, &input) != LF_OK) return 0;
    lf_run_request request;
    lf_host_frame_request(buffers, 1u, &request);
    lf_run_result result;
    memset(&result, 0, sizeof(result));
    result.struct_size = sizeof(result);
    if (lf_advance(instance, &request, &result) != LF_OK) return 0;
    if (result.struct_size != sizeof(result) ||
        result.stop_reason != LF_STOP_BUDGET_REACHED ||
        result.requested_units != 1u || result.actual_units != 1u ||
        result.overshoot_units != 0u || result.sampled_buttons != buttons ||
        result.video_valid != 1u || result.audio_valid != 1u ||
        result.video_extent_bytes != LF_HARNESS_XRGB_EXTENT ||
        result.audio_produced_samples == 0u ||
        result.audio_produced_samples % 2u != 0u ||
        result.audio_produced_samples > LF_HOST_AUDIO_SAMPLES ||
        result.core_ticks_valid != 1u)
        return 0;
    memset(record, 0, sizeof(*record));
    record->phase = LF_TRACE_PHASE_ADVANCE;
    record->status = (uint32_t)LF_OK;
    record->requested = 1u;
    record->actual = 1u;
    record->overshoot = 0u;
    record->sampled = buttons;
    record->video_valid = 1u;
    record->audio_valid = 1u;
    record->video_extent = LF_HARNESS_XRGB_EXTENT;
    record->audio_samples = result.audio_produced_samples;
    record->units = result.cumulative_units;
    record->core_ticks = result.cumulative_core_ticks;
    record->core_ticks_valid = result.core_ticks_valid;
    record->stop = (uint64_t)result.stop_reason;
    record->has_video_xrgb = 1;
    record->video_xrgb = lf_trace_video_digest(
        buffers->video, LF_HOST_XRGB_STRIDE, LF_HOST_XRGB_STRIDE,
        LF_HOST_VIDEO_HEIGHT);
    record->has_audio = 1;
    record->audio = lf_trace_audio_digest(buffers->audio,
                                          result.audio_produced_samples);
    return 1;
}

/* Export the current save state without acknowledging it. The envelope stays
 * dirty, so a checked ALLOW_DISCARD destroy reports the pending loss. */
static int lf_harness_export_sram(lf_instance *instance,
                                  lf_host_buffers *buffers,
                                  uint8_t sram[LF_HOST_SRAM_COUNT]) {
    gn_lf_save_receipt receipt;
    size_t extent = 0u;
    if (!lf_harness_save_export(instance, buffers, &receipt, &extent)) return 0;
    return lf_host_save_read_sram(buffers->save_envelope, extent, sram);
}

static int lf_harness_checked_destroy(lf_instance **instance,
                                      uint32_t expected_pending,
                                      uint32_t *out_pending,
                                      int *out_status) {
    gn_lf_lifecycle_result lifecycle;
    gn_lf_error_detail detail;
    memset(&lifecycle, 0, sizeof(lifecycle));
    lifecycle.struct_size = (uint32_t)sizeof(lifecycle);
    lifecycle.discarded_pending = UINT32_C(0xffffffff);
    memset(&detail, 0, sizeof(detail));
    const lf_status status =
        lf_destroy_v2(instance, GN_LF_LIFECYCLE_ALLOW_DISCARD, 1u, &lifecycle,
                      sizeof(lifecycle), &detail, sizeof(detail));
    if (out_status != NULL) *out_status = (int)status;
    if (status != LF_OK) return 0;
    if (*instance != NULL) return 0;
    *out_pending = lifecycle.discarded_pending;
    return lifecycle.discarded_pending == expected_pending;
}

static int lf_harness_write_process_meta(const char *path,
                                         const lf_harness_process_meta *meta) {
    char text[1024];
    const int length = snprintf(
        text, sizeof(text),
        "{\"schema_version\":1,\"suite\":\"lf_harness_process\","
        "\"mode\":\"%s\",\"channel\":\"%s\",\"pid\":%u,"
        "\"started_ns\":%llu,\"finished_ns\":%llu,"
        "\"source_revision\":\"%s\",\"configuration\":\"%s\","
        "\"prefix_frames\":%llu,\"continuation_frames\":%llu,"
        "\"advance_records\":%llu,\"snapshot_bytes\":%llu,"
        "\"save_bytes\":%llu,\"assertions\":%llu,"
        "\"discarded_pending\":%u,\"destroy_status\":%d,"
        "\"baseline_import_before_execution\":%s}\n",
        meta->mode, meta->channel, (unsigned)lf_host_process_id(),
        (unsigned long long)meta->started_ns,
        (unsigned long long)meta->finished_ns, GLUEYNEO_SOURCE_REVISION,
        GLUEYNEO_CONFIGURATION, (unsigned long long)meta->prefix_frames,
        (unsigned long long)meta->continuation_frames,
        (unsigned long long)meta->advance_records,
        (unsigned long long)meta->snapshot_bytes,
        (unsigned long long)meta->save_bytes,
        (unsigned long long)sdk_assertions, meta->discarded_pending,
        meta->destroy_status,
        meta->baseline_import_before_execution != 0 ? "true" : "false");
    if (length < 0 || (size_t)length >= sizeof(text)) return 0;
    return lf_host_write_file(path, text, (size_t)length);
}

static int lf_harness_parse_witness(const char *path,
                                    lf_trace_record *records,
                                    size_t *out_count) {
    char *bytes = (char *)malloc(LF_HOST_TRACE_MAX_BYTES);
    if (bytes == NULL) return 0;
    size_t size = 0u;
    int ok = lf_host_read_file(path, bytes, LF_HOST_TRACE_MAX_BYTES,
                               LF_HOST_TRACE_MAX_BYTES, &size);
    if (ok != 0)
        ok = lf_trace_parse_bytes(bytes, size, records, LF_TRACE_MAX_RECORDS,
                                  out_count);
    free(bytes);
    return ok;
}

static void lf_harness_profile(const char *configuration_id,
                               uint32_t bytes_per_pixel, size_t min_stride) {
    lf_profile profile;
    memset(&profile, 0, sizeof(profile));
    profile.struct_size = sizeof(profile);
    SDK_CHECK_STATUS("lf.harness.profile.call", LF_OK,
                     lf_get_profile(LF_HARNESS_PROFILE_ID, configuration_id,
                                    &profile));
    SDK_CHECK_TRUE("lf.harness.profile.id",
                   profile.profile_id != NULL &&
                       strcmp(profile.profile_id, LF_HARNESS_PROFILE_ID) == 0);
    SDK_CHECK_TRUE(
        "lf.harness.profile.configuration",
        profile.effective_configuration_id != NULL &&
            strcmp(profile.effective_configuration_id, configuration_id) == 0);
    SDK_CHECK_U64("lf.harness.profile.input-mask", LF_HARNESS_INPUT_MASK,
                  profile.input_mask);
    SDK_CHECK_U64("lf.harness.profile.max-work-units", 1u,
                  profile.max_work_units);
    SDK_CHECK_U64("lf.harness.profile.max-guest-units", UINT32_MAX,
                  profile.max_guest_units);
    SDK_CHECK_U64("lf.harness.profile.max-overshoot-units", 0u,
                  profile.max_overshoot_units);
    SDK_CHECK_U64("lf.harness.profile.time-unit", LF_TIME_FRAME,
                  profile.time_unit);
    SDK_CHECK_U64("lf.harness.profile.video-width", LF_HOST_VIDEO_WIDTH,
                  profile.video_width);
    SDK_CHECK_U64("lf.harness.profile.video-height", LF_HOST_VIDEO_HEIGHT,
                  profile.video_height);
    SDK_CHECK_U64("lf.harness.profile.video-bpp", bytes_per_pixel,
                  profile.video_bytes_per_pixel);
    SDK_CHECK_U64("lf.harness.profile.min-stride", min_stride,
                  profile.min_video_stride_bytes);
    SDK_CHECK_U64("lf.harness.profile.audio-rate-numerator", 48000u,
                  profile.audio_rate_numerator);
    SDK_CHECK_U64("lf.harness.profile.audio-rate-denominator", 1u,
                  profile.audio_rate_denominator);
    SDK_CHECK_U64("lf.harness.profile.audio-channels", 2u,
                  profile.audio_channels);
    SDK_CHECK_U64("lf.harness.profile.audio-capacity", LF_HOST_AUDIO_SAMPLES,
                  profile.max_audio_samples_per_call);
    SDK_CHECK_U64("lf.harness.profile.media-extent", 65632u,
                  profile.media_extent_bytes);
}

static void lf_harness_run_configuration(
    const char *configuration_id, size_t stride, size_t row_bytes,
    uint32_t bytes_per_pixel, uint64_t *expected_rgb24,
    const char *trace_path, const char *tag) {
    lf_instance *instance = NULL;
    uint8_t *bundle = NULL;
    size_t bundle_size = 0u;
    lf_host_buffers buffers;
    uint8_t *snapshot = NULL;
    size_t snapshot_size = 0u;
    lf_trace trace;
    int trace_open = 0;
    uint8_t sram[LF_HOST_SRAM_COUNT];
    const uint64_t canonical_extent =
        (uint64_t)LF_HOST_VIDEO_WIDTH * LF_HOST_VIDEO_HEIGHT * bytes_per_pixel;
    const size_t required_extent =
        stride * (size_t)(LF_HOST_VIDEO_HEIGHT - 1u) + row_bytes;
    uint64_t last_video_digest = 0u;
    size_t last_audio_samples = 0u;
    memset(&buffers, 0, sizeof(buffers));
    memset(&trace, 0, sizeof(trace));
    memset(sram, 0, sizeof(sram));

    lf_harness_profile(configuration_id, bytes_per_pixel, row_bytes);

    SDK_CHECK_TRUE("lf.harness.bundle", lf_host_bundle_build(&bundle,
                                                             &bundle_size));
    if (bundle == NULL) goto cleanup;
    /* Bind the observed bundle bytes, not only the manifest-declared digest,
     * so a generator change that preserves the byte count still changes the
     * recorded identity. */
    const uint64_t bundle_digest = lf_trace_fnv1a64(bundle, bundle_size);
    if (lf_harness_bundle_digest_set == 0) {
        lf_harness_bundle_digest = bundle_digest;
        lf_harness_bundle_digest_set = 1;
    } else {
        SDK_CHECK_U64("lf.harness.bundle.digest-stable",
                      lf_harness_bundle_digest, bundle_digest);
    }
    SDK_CHECK_STATUS("lf.harness.create", LF_OK,
                     lf_create(LF_HARNESS_PROFILE_ID, NULL, &instance));
    if (instance == NULL) goto cleanup;

    lf_load_request load;
    memset(&load, 0, sizeof(load));
    load.struct_size = sizeof(load);
    load.content_data = bundle;
    load.content_size_bytes = bundle_size;
    load.configuration_id = configuration_id;
    lf_load_result loaded;
    memset(&loaded, 0, sizeof(loaded));
    loaded.struct_size = sizeof(loaded);
    SDK_CHECK_STATUS("lf.harness.load", LF_OK,
                     lf_load(instance, &load, &loaded));
    SDK_CHECK_U64("lf.harness.load.loaded", 1u, loaded.loaded);
    SDK_CHECK_U64("lf.harness.load.content-size", bundle_size,
                  loaded.content_size_bytes);
    SDK_CHECK_TRUE(
        "lf.harness.load.effective-configuration",
        loaded.effective_configuration_id != NULL &&
            strcmp(loaded.effective_configuration_id, configuration_id) == 0);

    SDK_CHECK_TRUE("lf.harness.buffers",
                   lf_host_buffers_init(&buffers, stride, row_bytes,
                                        LF_HOST_AUDIO_SAMPLES));
    if (buffers.video == NULL) goto cleanup;

    SDK_CHECK_TRUE("lf.harness.trace.open", lf_trace_open(&trace, trace_path));
    trace_open = trace.file != NULL;
    if (trace_open == 0) goto cleanup;
    SDK_CHECK_TRUE("lf.harness.trace.config",
                   lf_trace_config(&trace, configuration_id));

    /* A short audio capacity is rejected before any guest advance. This exact
     * stable assertion ID is the capacity mutant's intended failure site. */
    lf_run_request short_request;
    lf_host_frame_request(&buffers, 1u, &short_request);
    short_request.audio_capacity_samples = LF_HOST_AUDIO_SAMPLES - 2u;
    lf_run_result rejected;
    memset(&rejected, 0xcc, sizeof(rejected));
    rejected.struct_size = sizeof(rejected);
    SDK_CHECK_STATUS("lf_harness.advance.short-audio-capacity",
                     LF_BUFFER_TOO_SMALL,
                     lf_advance(instance, &short_request, &rejected));
    SDK_CHECK_TRUE("lf.harness.short-audio.rejected-record",
                   lf_harness_rejected_record(&rejected,
                                              short_request.work_units));
    lf_harness_record_reject(&trace, LF_BUFFER_TOO_SMALL,
                             short_request.work_units);

    uint64_t previous_ticks = 0u;
    uint64_t summed_ticks = 0u;
    for (uint32_t frame = 0u; frame < LF_HOST_FRAME_BUDGET; ++frame) {
        const uint32_t buttons = lf_host_schedule_input(frame);
        lf_input input;
        memset(&input, 0, sizeof(input));
        input.struct_size = sizeof(input);
        input.buttons = buttons;
        SDK_CHECK_STATUS("lf.harness.input", LF_OK,
                         lf_set_input(instance, &input));

        if (stride != row_bytes) lf_host_refill_video(&buffers);
        lf_run_request request;
        lf_host_frame_request(&buffers, 1u, &request);
        lf_run_result result;
        memset(&result, 0, sizeof(result));
        result.struct_size = sizeof(result);
        SDK_CHECK_STATUS("lf.harness.advance", LF_OK,
                         lf_advance(instance, &request, &result));

        /* The RGB24 caller stride has padding and a tail canary. Check them
         * before any visible-byte digest so the stride mutant fails at this
         * exact stable assertion ID. */
        if (stride != row_bytes) {
            SDK_CHECK_TRUE("lf_harness.rgb24.stride-padding",
                           lf_host_padding_intact(&buffers) &&
                               lf_host_tail_intact(&buffers));
        }

        SDK_CHECK_U64("lf.harness.result.struct-size", sizeof(result),
                      result.struct_size);
        SDK_CHECK_U64("lf.harness.result.requested", 1u, result.requested_units);
        SDK_CHECK_U64("lf.harness.result.actual", 1u, result.actual_units);
        SDK_CHECK_U64("lf.harness.result.overshoot", 0u,
                      result.overshoot_units);
        SDK_CHECK_U64("lf.harness.result.sampled", buttons,
                      result.sampled_buttons);
        SDK_CHECK_U64("lf.harness.result.video-valid", 1u, result.video_valid);
        SDK_CHECK_U64("lf.harness.result.audio-valid", 1u, result.audio_valid);
        SDK_CHECK_U64("lf.harness.result.video-extent", required_extent,
                      result.video_extent_bytes);
        SDK_CHECK_TRUE("lf.harness.result.audio-even",
                       result.audio_produced_samples % 2u == 0u);
        SDK_CHECK_TRUE("lf.harness.result.audio-positive",
                       result.audio_produced_samples > 0u);
        SDK_CHECK_TRUE("lf.harness.result.audio-bounded",
                       result.audio_produced_samples <= LF_HOST_AUDIO_SAMPLES);
        SDK_CHECK_U64("lf.harness.result.cumulative-units", frame + 1u,
                      result.cumulative_units);
        SDK_CHECK_U64("lf.harness.result.core-ticks-valid", 1u,
                      result.core_ticks_valid);
        SDK_CHECK_U64("lf.harness.result.stop", LF_STOP_BUDGET_REACHED,
                      result.stop_reason);
        SDK_CHECK_TRUE("lf.harness.result.ticks-increment",
                       result.cumulative_core_ticks > previous_ticks);
        summed_ticks += result.cumulative_core_ticks - previous_ticks;
        SDK_CHECK_U64("lf.harness.result.ticks-accumulate",
                      result.cumulative_core_ticks, summed_ticks);
        previous_ticks = result.cumulative_core_ticks;

        /* Canary checks run before the visible-byte digest assertion. */
        char padding_id[96];
        char tail_id[96];
        char audio_id[96];
        lf_harness_make_id(padding_id, sizeof(padding_id), tag, frame,
                           "padding");
        lf_harness_make_id(tail_id, sizeof(tail_id), tag, frame, "tail");
        lf_harness_make_id(audio_id, sizeof(audio_id), tag, frame,
                           "audio-canary");
        SDK_CHECK_TRUE(padding_id, lf_host_padding_intact(&buffers));
        SDK_CHECK_TRUE(tail_id, lf_host_tail_intact(&buffers));
        SDK_CHECK_TRUE(audio_id, lf_host_audio_canary_intact(
                                     &buffers, result.audio_produced_samples));

        const uint64_t video_digest =
            lf_trace_video_digest(buffers.video, stride, row_bytes,
                                  LF_HOST_VIDEO_HEIGHT);
        const uint64_t audio_digest =
            lf_trace_audio_digest(buffers.audio,
                                  result.audio_produced_samples);

        if (bytes_per_pixel == 4u) {
            expected_rgb24[frame] =
                lf_host_rgb24_digest_from_xrgb(buffers.video, stride);
            SDK_CHECK_TRUE("lf.harness.xrgb.expected-rgb24-positive",
                           expected_rgb24[frame] != 0u);
        } else {
            /* The visible-byte digest is the swapped-channel mutant's exact
             * stable failure site. */
            SDK_CHECK_U64("lf_harness.rgb24.video-digest",
                          expected_rgb24[frame], video_digest);
        }

        lf_trace_record record;
        memset(&record, 0, sizeof(record));
        record.phase = LF_TRACE_PHASE_ADVANCE;
        record.status = (uint32_t)LF_OK;
        record.requested = 1u;
        record.actual = 1u;
        record.overshoot = 0u;
        record.sampled = buttons;
        record.video_valid = 1u;
        record.audio_valid = 1u;
        record.video_extent = canonical_extent;
        record.audio_samples = result.audio_produced_samples;
        record.units = result.cumulative_units;
        record.core_ticks = result.cumulative_core_ticks;
        record.core_ticks_valid = result.core_ticks_valid;
        record.stop = (uint64_t)result.stop_reason;
        if (bytes_per_pixel == 4u) {
            record.has_video_xrgb = 1;
            record.video_xrgb = video_digest;
        } else {
            record.has_video_rgb24 = 1;
            record.video_rgb24 = video_digest;
        }
        record.has_audio = 1;
        record.audio = audio_digest;
        SDK_CHECK_TRUE("lf.harness.trace.advance",
                       lf_trace_write(&trace, &record));
        last_video_digest = video_digest;
        last_audio_samples = result.audio_produced_samples;
    }

    /* Snapshot capture and restore start a fresh provider progress baseline.
     * The zero-work-unit advance is rejected before guest mutation and returns
     * the reset counters, so the trace keeps exactly six native-comparable
     * advance records. */
    SDK_CHECK_TRUE("lf.harness.snapshot.capture",
                   lf_host_snapshot_capture(instance, &snapshot,
                                            &snapshot_size));
    if (snapshot == NULL) goto cleanup;
    lf_harness_record_empty(&trace, LF_TRACE_PHASE_SNAPSHOT, LF_OK);
    SDK_CHECK_STATUS("lf.harness.snapshot.restore", LF_OK,
                     lf_restore_snapshot(instance, snapshot, snapshot_size));
    lf_harness_record_empty(&trace, LF_TRACE_PHASE_RESTORE, LF_OK);
    SDK_CHECK_TRUE(
        "lf.harness.restore.audio-canary",
        lf_host_audio_canary_intact(&buffers, last_audio_samples));

    lf_run_request zero_request;
    lf_host_frame_request(&buffers, 0u, &zero_request);
    memset(&rejected, 0xcc, sizeof(rejected));
    rejected.struct_size = sizeof(rejected);
    SDK_CHECK_STATUS("lf.harness.zero-units.status", LF_INVALID_ARGUMENT,
                     lf_advance(instance, &zero_request, &rejected));
    SDK_CHECK_TRUE("lf.harness.zero-units.rejected-record",
                   lf_harness_rejected_record(&rejected,
                                              zero_request.work_units));
    lf_harness_record_reject(&trace, LF_INVALID_ARGUMENT,
                             zero_request.work_units);
    SDK_CHECK_U64("lf.harness.zero-units.video-unchanged", last_video_digest,
                  lf_trace_video_digest(buffers.video, stride, row_bytes,
                                        LF_HOST_VIDEO_HEIGHT));

    /* Durable save export, host stage/readback and ack. */
    gn_lf_save_receipt receipt_a;
    size_t export_extent = 0u;
    SDK_CHECK_TRUE("lf.harness.export-a",
                   lf_harness_save_export(instance, &buffers, &receipt_a,
                                       &export_extent));
    SDK_CHECK_U64("lf.harness.export-a.extent", LF_HOST_SAVE_CAPACITY,
                  export_extent);
    SDK_CHECK_U64("lf.harness.export-a.sequence", 1u,
                  receipt_a.export_sequence);
    const int export_read_ok =
        lf_host_save_read_sram(buffers.save_envelope, export_extent, sram);
    SDK_CHECK_TRUE("lf.harness.export-a.sram",
                   export_read_ok && lf_harness_sram_matches(sram));
    lf_harness_record_empty(&trace, LF_TRACE_PHASE_SAVE, LF_OK);
    SDK_CHECK_TRUE("lf.harness.export-a.ack",
                   lf_host_save_ack(instance, &receipt_a));

    gn_lf_save_receipt receipt_b;
    SDK_CHECK_TRUE("lf.harness.export-b",
                   lf_harness_save_export(instance, &buffers, &receipt_b,
                                       &export_extent));
    SDK_CHECK_TRUE("lf.harness.export-b.advances-sequence",
                   receipt_b.export_sequence > receipt_a.export_sequence);
    lf_harness_record_empty(&trace, LF_TRACE_PHASE_SAVE, LF_OK);

    /* Re-dirty the save lineage through the documented restore path. The
     * restore writes no advance record. */
    SDK_CHECK_STATUS("lf.harness.restore.redirty", LF_OK,
                     lf_restore_snapshot(instance, snapshot, snapshot_size));
    lf_harness_record_empty(&trace, LF_TRACE_PHASE_RESTORE, LF_OK);

    /* A stock media copy supersedes the pending extension receipt but must not
     * clear the dirty SRAM the checked destroy refuses to discard silently. */
    lf_media_info media;
    SDK_CHECK_TRUE("lf.harness.media-copy",
                   lf_host_media_copy(instance, &buffers, &media));
    SDK_CHECK_U64("lf.harness.media-copy.extent", LF_HOST_SAVE_CAPACITY,
                  media.extent_bytes);
    SDK_CHECK_TRUE("lf.harness.media-copy.identity",
                   media.identity != NULL &&
                       strcmp(media.identity, LF_HARNESS_MEDIA_IDENTITY) == 0);
    SDK_CHECK_TRUE("lf.harness.media-copy.sram",
                   lf_host_media_read_sram(buffers.save_envelope,
                                           media.extent_bytes, sram) &&
                       lf_harness_sram_matches(sram));
    lf_harness_record_empty(&trace, LF_TRACE_PHASE_SAVE, LF_OK);

    gn_lf_lifecycle_result lifecycle;
    gn_lf_error_detail detail;
    memset(&lifecycle, 0, sizeof(lifecycle));
    lifecycle.struct_size = (uint32_t)sizeof(lifecycle);
    lifecycle.discarded_pending = UINT32_C(0xffffffff);
    memset(&detail, 0, sizeof(detail));
    SDK_CHECK_STATUS("lf_harness.save.pending-after-copy",
                     LF_INVALID_ARGUMENT,
                     lf_destroy_v2(&instance,
                                   GN_LF_LIFECYCLE_REQUIRE_RESOLVED, 1u,
                                   &lifecycle, sizeof(lifecycle), &detail,
                                   sizeof(detail)));
    SDK_CHECK_TRUE("lf.harness.checked-destroy.require-kept",
                   instance != NULL);
    SDK_CHECK_U64("lf.harness.checked-destroy.require-untouched",
                  UINT32_C(0xffffffff), lifecycle.discarded_pending);
    lf_harness_record_empty(&trace, LF_TRACE_PHASE_DESTROY,
                            LF_INVALID_ARGUMENT);

    memset(&lifecycle, 0, sizeof(lifecycle));
    lifecycle.struct_size = (uint32_t)sizeof(lifecycle);
    lifecycle.discarded_pending = UINT32_C(0xffffffff);
    memset(&detail, 0, sizeof(detail));
    SDK_CHECK_STATUS("lf.harness.checked-destroy.discard", LF_OK,
                     lf_destroy_v2(&instance, GN_LF_LIFECYCLE_ALLOW_DISCARD,
                                   1u, &lifecycle, sizeof(lifecycle), &detail,
                                   sizeof(detail)));
    SDK_CHECK_TRUE("lf.harness.checked-destroy.discard-cleared",
                   instance == NULL);
    SDK_CHECK_U64("lf.harness.checked-destroy.discard-pending", 1u,
                  lifecycle.discarded_pending);
    lf_harness_record_empty(&trace, LF_TRACE_PHASE_DESTROY, LF_OK);

    SDK_CHECK_TRUE("lf.harness.trace.sram", lf_trace_sram(&trace, sram));

cleanup:
    if (instance != NULL)
        SDK_CHECK_STATUS("lf.harness.destroy", LF_OK, lf_destroy(&instance));
    if (trace_open != 0)
        SDK_CHECK_TRUE("lf.harness.trace.close", lf_trace_close(&trace));
    lf_host_snapshot_free(snapshot);
    lf_host_buffers_free(&buffers);
    lf_host_bundle_free(bundle);
}

static int lf_harness_write_meta(const char *path, size_t bundle_bytes) {
    char text[1024];
    const int length = snprintf(
        text, sizeof(text),
        "{\"schema_version\":1,\"mode\":\"sequence\","
        "\"configurations\":[\"" LF_HARNESS_XRGB_ID "\",\"" LF_HARNESS_RGB24_ID
        "\"],\"sub_cases\":[\"lf.harness.xrgb\",\"lf.harness.rgb24\"],"
        "\"instances\":2,\"cases\":%llu,\"assertions\":%llu,"
        "\"bundle_bytes\":%llu,\"bundle_fnv1a64\":\"%016llx\","
        "\"traces\":[\"provider-xrgb.trace\","
        "\"provider-rgb24.trace\"]}\n",
        (unsigned long long)sdk_cases, (unsigned long long)sdk_assertions,
        (unsigned long long)bundle_bytes,
        (unsigned long long)lf_harness_bundle_digest);
    if (length < 0 || (size_t)length >= sizeof(text)) return 0;
    return lf_host_write_file(path, text, (size_t)length);
}

static void lf_harness_sequence(void) {
    uint64_t expected_rgb24[LF_HOST_FRAME_BUDGET];
    memset(expected_rgb24, 0, sizeof(expected_rgb24));
    char path_xrgb[1100];
    char path_rgb24[1100];
    char path_meta[1100];
    (void)snprintf(path_xrgb, sizeof(path_xrgb), "%s/provider-xrgb.trace",
                   lf_harness_output_dir);
    (void)snprintf(path_rgb24, sizeof(path_rgb24), "%s/provider-rgb24.trace",
                   lf_harness_output_dir);
    (void)snprintf(path_meta, sizeof(path_meta), "%s/sequence-meta.json",
                   lf_harness_output_dir);

    /* One SDK_CASE keeps the exact-failure supervisor's single-case contract.
     * The per-configuration sub-case inventory lives in sequence-meta.json. */
    SDK_CASE("lf.harness.sequence");
    lf_harness_run_configuration(LF_HARNESS_XRGB_ID, LF_HOST_XRGB_STRIDE,
                                 LF_HOST_XRGB_STRIDE, 4u, expected_rgb24,
                                 path_xrgb, "xrgb");
    lf_harness_run_configuration(LF_HARNESS_RGB24_ID, LF_HOST_RGB24_STRIDE,
                                 LF_HOST_RGB24_ROW_BYTES, 3u, expected_rgb24,
                                 path_rgb24, "rgb24");

    const size_t bundle_bytes = public_save_guest_size();
    SDK_CHECK_TRUE("lf.harness.meta", lf_harness_write_meta(path_meta,
                                                            bundle_bytes));
}

static void lf_harness_process_export(void) {
    const int gnsv = strcmp(lf_harness_channel, "gnsv") == 0;
    const uint64_t started_ns = lf_host_now_ns();
    lf_harness_fixture fixture;
    uint8_t *snapshot = NULL;
    size_t snapshot_size = 0u;
    size_t snapshot_bytes = 0u;
    size_t save_bytes = 0u;
    size_t prefix_frames = 0u;
    uint32_t pending = UINT32_C(0xffffffff);
    int destroy_status = 0;
    char snapshot_path[1100];
    char save_path[1100];
    char meta_path[1100];
    memset(&fixture, 0, sizeof(fixture));
    (void)snprintf(snapshot_path, sizeof(snapshot_path), "%s/snapshot.bin",
                   lf_harness_output_dir);
    (void)snprintf(save_path, sizeof(save_path), "%s/save.bin",
                   lf_harness_output_dir);
    (void)snprintf(meta_path, sizeof(meta_path), "%s/meta.json",
                   lf_harness_output_dir);

    SDK_CASE(gnsv != 0 ? "lf.harness.process.export.gnsv"
                       : "lf.harness.process.export.gnst");
    SDK_CHECK_TRUE("lf.harness.process.export.fixture",
                   lf_harness_fixture_open(&fixture));

    if (gnsv == 0) {
        lf_trace_record record;
        for (uint32_t frame = 0u; frame < LF_HARNESS_GNST_PREFIX_FRAMES;
             ++frame) {
            char id[96];
            (void)snprintf(id, sizeof(id),
                           "lf.harness.process.export.gnst.prefix-%u", frame);
            SDK_CHECK_TRUE(id, lf_harness_advance(fixture.instance,
                                                  &fixture.buffers,
                                                  GN_MVS_INPUT_P1_A, &record));
        }
        prefix_frames = LF_HARNESS_GNST_PREFIX_FRAMES;
        SDK_CHECK_TRUE("lf.harness.process.export.gnst.snapshot-capture",
                       lf_host_snapshot_capture(fixture.instance, &snapshot,
                                                &snapshot_size));
        if (snapshot != NULL && snapshot_size != 0u) {
            SDK_CHECK_TRUE("lf.harness.process.export.gnst.snapshot-write",
                           lf_host_write_file(snapshot_path, snapshot,
                                              snapshot_size));
            snapshot_bytes = snapshot_size;
        }
        SDK_CHECK_TRUE("lf.harness.process.export.gnst.destroy",
                       lf_harness_checked_destroy(&fixture.instance, 1u,
                                                  &pending, &destroy_status));
    } else {
        lf_trace_record record;
        SDK_CHECK_TRUE("lf.harness.process.export.gnsv.prefix",
                       lf_harness_advance(fixture.instance, &fixture.buffers,
                                          GN_MVS_INPUT_P1_A, &record));
        prefix_frames = LF_HARNESS_GNSV_PREFIX_FRAMES;
        gn_lf_save_receipt receipt;
        size_t extent = 0u;
        memset(&receipt, 0, sizeof(receipt));
        SDK_CHECK_TRUE("lf.harness.process.export.gnsv.export",
                       lf_harness_save_export(fixture.instance, &fixture.buffers,
                                           &receipt, &extent));
        if (extent == LF_HOST_SAVE_CAPACITY) {
            SDK_CHECK_TRUE("lf.harness.process.export.gnsv.save-write",
                           lf_host_write_file(save_path,
                                              fixture.buffers.save_envelope,
                                              extent));
            save_bytes = extent;
        }
        SDK_CHECK_TRUE("lf.harness.process.export.gnsv.ack",
                       lf_host_save_ack(fixture.instance, &receipt));
        SDK_CHECK_TRUE("lf.harness.process.export.gnsv.destroy",
                       lf_harness_checked_destroy(&fixture.instance, 0u,
                                                  &pending, &destroy_status));
    }

    lf_host_snapshot_free(snapshot);
    lf_harness_fixture_free(&fixture);
    lf_harness_process_meta meta;
    memset(&meta, 0, sizeof(meta));
    meta.mode = "process-export";
    meta.channel = lf_harness_channel;
    meta.started_ns = started_ns;
    meta.finished_ns = lf_host_now_ns();
    meta.prefix_frames = prefix_frames;
    meta.snapshot_bytes = snapshot_bytes;
    meta.save_bytes = save_bytes;
    meta.discarded_pending = pending;
    meta.destroy_status = destroy_status;
    SDK_CHECK_TRUE("lf.harness.process.export.meta",
                   lf_harness_write_process_meta(meta_path, &meta));
}

static void lf_harness_process_control(void) {
    const int gnsv = strcmp(lf_harness_channel, "gnsv") == 0;
    const uint64_t started_ns = lf_host_now_ns();
    lf_harness_fixture fixture;
    lf_trace trace;
    int trace_open = 0;
    uint8_t sram[LF_HOST_SRAM_COUNT];
    uint32_t pending = UINT32_C(0xffffffff);
    int destroy_status = 0;
    size_t advance_records = 0u;
    char trace_path[1100];
    char meta_path[1100];
    memset(&fixture, 0, sizeof(fixture));
    memset(&trace, 0, sizeof(trace));
    memset(sram, 0, sizeof(sram));
    (void)snprintf(trace_path, sizeof(trace_path), "%s/witness.trace",
                   lf_harness_output_dir);
    (void)snprintf(meta_path, sizeof(meta_path), "%s/meta.json",
                   lf_harness_output_dir);

    SDK_CASE(gnsv != 0 ? "lf.harness.process.control.gnsv"
                       : "lf.harness.process.control.gnst");
    SDK_CHECK_TRUE("lf.harness.process.control.fixture",
                   lf_harness_fixture_open(&fixture));
    SDK_CHECK_TRUE("lf.harness.process.control.trace-open",
                   lf_trace_open(&trace, trace_path));
    trace_open = trace.file != NULL;
    if (trace_open != 0)
        SDK_CHECK_TRUE("lf.harness.process.control.trace-config",
                       lf_trace_config(&trace, LF_HARNESS_XRGB_ID));

    if (gnsv == 0) {
        for (uint32_t frame = 0u; frame < LF_HOST_FRAME_BUDGET; ++frame) {
            lf_trace_record record;
            char id[96];
            (void)snprintf(id, sizeof(id),
                           "lf.harness.process.control.gnst.frame-%u", frame);
            SDK_CHECK_TRUE(id, lf_harness_advance(
                                   fixture.instance, &fixture.buffers,
                                   lf_host_schedule_input(frame), &record));
            SDK_CHECK_TRUE("lf.harness.process.control.trace-advance",
                           lf_trace_write(&trace, &record));
            ++advance_records;
        }
    } else {
        lf_trace_record prefix;
        SDK_CHECK_TRUE("lf.harness.process.control.gnsv.prefix",
                       lf_harness_advance(fixture.instance, &fixture.buffers,
                                          GN_MVS_INPUT_P1_A, &prefix));
        for (uint32_t frame = 0u; frame < LF_HARNESS_CONTINUATION_FRAMES;
             ++frame) {
            lf_trace_record record;
            char id[96];
            (void)snprintf(id, sizeof(id),
                           "lf.harness.process.control.gnsv.frame-%u", frame);
            SDK_CHECK_TRUE(id, lf_harness_advance(fixture.instance,
                                                  &fixture.buffers, 0u,
                                                  &record));
            SDK_CHECK_TRUE("lf.harness.process.control.trace-advance",
                           lf_trace_write(&trace, &record));
            ++advance_records;
        }
    }

    SDK_CHECK_TRUE("lf.harness.process.control.sram-export",
                   lf_harness_export_sram(fixture.instance, &fixture.buffers,
                                          sram));
    if (trace_open != 0) {
        SDK_CHECK_TRUE("lf.harness.process.control.trace-sram",
                       lf_trace_sram(&trace, sram));
        SDK_CHECK_TRUE("lf.harness.process.control.trace-close",
                       lf_trace_close(&trace));
        trace_open = 0;
    }
    SDK_CHECK_TRUE("lf.harness.process.control.destroy",
                   lf_harness_checked_destroy(&fixture.instance, 1u, &pending,
                                              &destroy_status));

    lf_harness_fixture_free(&fixture);
    lf_harness_process_meta meta;
    memset(&meta, 0, sizeof(meta));
    meta.mode = "process-control";
    meta.channel = lf_harness_channel;
    meta.started_ns = started_ns;
    meta.finished_ns = lf_host_now_ns();
    meta.prefix_frames = gnsv != 0 ? LF_HARNESS_GNSV_PREFIX_FRAMES : 0u;
    meta.continuation_frames = advance_records;
    meta.advance_records = advance_records;
    meta.discarded_pending = pending;
    meta.destroy_status = destroy_status;
    SDK_CHECK_TRUE("lf.harness.process.control.meta",
                   lf_harness_write_process_meta(meta_path, &meta));
}

static void lf_harness_process_import(void) {
    const int gnsv = strcmp(lf_harness_channel, "gnsv") == 0;
    const uint64_t started_ns = lf_host_now_ns();
    lf_harness_fixture fixture;
    lf_trace trace;
    int trace_open = 0;
    uint8_t sram[LF_HOST_SRAM_COUNT];
    uint32_t pending = UINT32_C(0xffffffff);
    lf_trace_record records[LF_HARNESS_CONTINUATION_FRAMES];
    size_t advance_records = 0u;
    uint8_t *payload = NULL;
    size_t payload_size = 0u;
    size_t snapshot_bytes = 0u;
    size_t save_bytes = 0u;
    int baseline_import = 0;
    int destroy_status = 0;
    char payload_path[1100];
    char trace_path[1100];
    char meta_path[1100];
    memset(&fixture, 0, sizeof(fixture));
    memset(&trace, 0, sizeof(trace));
    memset(sram, 0, sizeof(sram));
    memset(records, 0, sizeof(records));
    (void)snprintf(payload_path, sizeof(payload_path), "%s/%s",
                   lf_harness_output_dir,
                   gnsv != 0 ? "save.bin" : "snapshot.bin");
    (void)snprintf(trace_path, sizeof(trace_path), "%s/resumed.trace",
                   lf_harness_output_dir);
    (void)snprintf(meta_path, sizeof(meta_path), "%s/meta.json",
                   lf_harness_output_dir);

    SDK_CASE(gnsv != 0 ? "lf.harness.process.import.gnsv"
                       : "lf.harness.process.import.gnst");
    SDK_CHECK_TRUE("lf.harness.process.import.fixture",
                   lf_harness_fixture_open(&fixture));

    if (gnsv == 0) {
        payload = (uint8_t *)malloc(LF_HOST_SNAPSHOT_MAX_BYTES);
        SDK_CHECK_TRUE("lf.harness.process.import.snapshot-alloc",
                       payload != NULL);
        SDK_CHECK_TRUE("lf.harness.process.import.snapshot-read",
                       lf_host_read_file(payload_path, payload,
                                         LF_HOST_SNAPSHOT_MAX_BYTES,
                                         LF_HOST_SNAPSHOT_MAX_BYTES,
                                         &payload_size));
        SDK_CHECK_TRUE("lf.harness.process.import.snapshot-nonempty",
                       payload_size != 0u);
        snapshot_bytes = payload_size;
        SDK_CHECK_STATUS("lf.harness.process.import.restore", LF_OK,
                         lf_restore_snapshot(fixture.instance, payload,
                                             payload_size));
    } else {
        payload = (uint8_t *)malloc(LF_HOST_SAVE_CAPACITY);
        SDK_CHECK_TRUE("lf.harness.process.import.save-alloc", payload != NULL);
        SDK_CHECK_TRUE("lf.harness.process.import.save-read",
                       lf_host_read_file(payload_path, payload,
                                         LF_HOST_SAVE_CAPACITY,
                                         LF_HOST_SAVE_CAPACITY, &payload_size));
        SDK_CHECK_U64("lf.harness.process.import.save-size",
                      LF_HOST_SAVE_CAPACITY, payload_size);
        save_bytes = payload_size;
        gn_lf_error_detail detail;
        memset(&detail, 0, sizeof(detail));
        SDK_CHECK_STATUS("lf.harness.process.import.baseline-import", LF_OK,
                         lf_save_import(fixture.instance, payload, payload_size,
                                        &detail, sizeof(detail)));
        baseline_import = 1;
    }

    SDK_CHECK_TRUE("lf.harness.process.import.trace-open",
                   lf_trace_open(&trace, trace_path));
    trace_open = trace.file != NULL;
    if (trace_open != 0)
        SDK_CHECK_TRUE("lf.harness.process.import.trace-config",
                       lf_trace_config(&trace, LF_HARNESS_XRGB_ID));

    for (uint32_t index = 0u; index < LF_HARNESS_CONTINUATION_FRAMES; ++index) {
        const uint32_t frame =
            gnsv != 0 ? index : (LF_HARNESS_GNST_PREFIX_FRAMES + index);
        const uint32_t buttons = gnsv != 0 ? 0u : lf_host_schedule_input(frame);
        char id[96];
        (void)snprintf(id, sizeof(id),
                       "lf.harness.process.import.frame-%u", index);
        SDK_CHECK_TRUE(id, lf_harness_advance(fixture.instance,
                                              &fixture.buffers, buttons,
                                              &records[index]));
        SDK_CHECK_TRUE("lf.harness.process.import.trace-advance",
                       lf_trace_write(&trace, &records[index]));
        ++advance_records;
    }

    SDK_CHECK_TRUE("lf.harness.process.import.sram-export",
                   lf_harness_export_sram(fixture.instance, &fixture.buffers,
                                          sram));
    if (trace_open != 0) {
        SDK_CHECK_TRUE("lf.harness.process.import.trace-sram",
                       lf_trace_sram(&trace, sram));
        SDK_CHECK_TRUE("lf.harness.process.import.trace-close",
                       lf_trace_close(&trace));
        trace_open = 0;
    }

    if (lf_harness_witness_path[0] != '\0') {
        lf_trace_record *witness =
            (lf_trace_record *)malloc(LF_TRACE_MAX_RECORDS *
                                      sizeof(lf_trace_record));
        size_t witness_count = 0u;
        SDK_CHECK_TRUE("lf.harness.process.import.witness-alloc",
                       witness != NULL);
        SDK_CHECK_TRUE("lf.harness.process.import.witness-parse",
                       lf_harness_parse_witness(lf_harness_witness_path,
                                                witness, &witness_count));
        SDK_CHECK_U64("lf.harness.process.import.witness-count",
                      gnsv != 0 ? LF_HARNESS_CONTINUATION_FRAMES
                                : LF_HOST_FRAME_BUDGET,
                      witness_count);
        SDK_CHECK_U64("lf.harness.process.import.resumed-count",
                      LF_HARNESS_CONTINUATION_FRAMES, advance_records);
        const size_t offset =
            witness_count >= advance_records ? witness_count - advance_records
                                             : 0u;
        for (size_t index = 0u; index < advance_records; ++index) {
            char id[96];
            (void)snprintf(id, sizeof(id),
                           "lf.harness.process.import.projection-%zu", index);
            SDK_CHECK_TRUE(
                id, lf_trace_projection_equal(
                        &records[index], &witness[offset + index],
                        gnsv != 0 ? LF_TRACE_PROJECTION_GNSV
                                  : LF_TRACE_PROJECTION_GNST));
        }
        free(witness);
    }

    free(payload);
    payload = NULL;
    SDK_CHECK_TRUE("lf.harness.process.import.destroy",
                   lf_harness_checked_destroy(
                       &fixture.instance, gnsv != 0 ? 0u : 1u, &pending,
                       &destroy_status));

    lf_harness_fixture_free(&fixture);
    lf_harness_process_meta meta;
    memset(&meta, 0, sizeof(meta));
    meta.mode = "process-import";
    meta.channel = lf_harness_channel;
    meta.started_ns = started_ns;
    meta.finished_ns = lf_host_now_ns();
    meta.continuation_frames = advance_records;
    meta.advance_records = advance_records;
    meta.snapshot_bytes = snapshot_bytes;
    meta.save_bytes = save_bytes;
    meta.discarded_pending = pending;
    meta.destroy_status = destroy_status;
    meta.baseline_import_before_execution = baseline_import;
    SDK_CHECK_TRUE("lf.harness.process.import.meta",
                   lf_harness_write_process_meta(meta_path, &meta));
}

/* Two instances are proven isolated in one process: each solo run is three
 * zero-input frames, the interleaved run repeats the first two frames on two
 * fresh instances, and the survivor still advances after the other instance is
 * destroyed. Zero input keeps the guest from dirtying SRAM, so the stock
 * destroy is the correct lifecycle call. */
static void lf_harness_two_instance(void) {
    uint8_t *bundle = NULL;
    size_t bundle_size = 0u;
    lf_instance *first = NULL;
    lf_instance *second = NULL;
    lf_host_buffers first_buffers;
    lf_host_buffers second_buffers;
    lf_trace_record solo_first[3];
    lf_trace_record solo_second[3];
    lf_trace_record interleaved_first[2];
    lf_trace_record interleaved_second[3];
    lf_trace trace_first;
    lf_trace trace_second;
    uint8_t sram[LF_HOST_SRAM_COUNT];
    char path_first[1100];
    char path_second[1100];
    memset(&first_buffers, 0, sizeof(first_buffers));
    memset(&second_buffers, 0, sizeof(second_buffers));
    memset(solo_first, 0, sizeof(solo_first));
    memset(solo_second, 0, sizeof(solo_second));
    memset(interleaved_first, 0, sizeof(interleaved_first));
    memset(interleaved_second, 0, sizeof(interleaved_second));
    memset(&trace_first, 0, sizeof(trace_first));
    memset(&trace_second, 0, sizeof(trace_second));
    memset(sram, 0, sizeof(sram));

    SDK_CASE("lf.harness.two-instance");
    SDK_CHECK_TRUE("lf.harness.two-instance.bundle",
                   lf_host_bundle_build(&bundle, &bundle_size));

    /* Solo first. */
    (void)snprintf(path_first, sizeof(path_first), "%s/a-solo.trace",
                   lf_harness_output_dir);
    SDK_CHECK_TRUE("lf.harness.two-instance.solo-first.open",
                   lf_harness_open_instance(&first, bundle, bundle_size,
                                            &first_buffers, LF_HOST_XRGB_STRIDE,
                                            LF_HOST_XRGB_STRIDE));
    SDK_CHECK_TRUE("lf.harness.two-instance.solo-first.trace-open",
                   lf_trace_open(&trace_first, path_first));
    SDK_CHECK_TRUE("lf.harness.two-instance.solo-first.trace-config",
                   lf_trace_config(&trace_first, LF_HARNESS_XRGB_ID));
    for (uint32_t frame = 0u; frame < 3u; ++frame) {
        char id[96];
        (void)snprintf(id, sizeof(id),
                       "lf.harness.two-instance.solo-first.frame-%u", frame);
        SDK_CHECK_TRUE(id, lf_harness_advance(first, &first_buffers, 0u,
                                              &solo_first[frame]));
        SDK_CHECK_TRUE("lf.harness.two-instance.solo-first.trace-advance",
                       lf_trace_write(&trace_first, &solo_first[frame]));
    }
    SDK_CHECK_TRUE("lf.harness.two-instance.solo-first.sram",
                   lf_harness_export_sram(first, &first_buffers, sram));
    SDK_CHECK_TRUE("lf.harness.two-instance.solo-first.trace-sram",
                   lf_trace_sram(&trace_first, sram));
    SDK_CHECK_TRUE("lf.harness.two-instance.solo-first.trace-close",
                   lf_trace_close(&trace_first));
    SDK_CHECK_STATUS("lf.harness.two-instance.solo-first.destroy", LF_OK,
                     lf_destroy(&first));
    lf_host_buffers_free(&first_buffers);

    /* Solo second. */
    (void)snprintf(path_second, sizeof(path_second), "%s/b-solo.trace",
                   lf_harness_output_dir);
    SDK_CHECK_TRUE("lf.harness.two-instance.solo-second.open",
                   lf_harness_open_instance(&second, bundle, bundle_size,
                                            &second_buffers,
                                            LF_HOST_XRGB_STRIDE,
                                            LF_HOST_XRGB_STRIDE));
    SDK_CHECK_TRUE("lf.harness.two-instance.solo-second.trace-open",
                   lf_trace_open(&trace_second, path_second));
    SDK_CHECK_TRUE("lf.harness.two-instance.solo-second.trace-config",
                   lf_trace_config(&trace_second, LF_HARNESS_XRGB_ID));
    for (uint32_t frame = 0u; frame < 3u; ++frame) {
        char id[96];
        (void)snprintf(id, sizeof(id),
                       "lf.harness.two-instance.solo-second.frame-%u", frame);
        SDK_CHECK_TRUE(id, lf_harness_advance(second, &second_buffers, 0u,
                                              &solo_second[frame]));
        SDK_CHECK_TRUE("lf.harness.two-instance.solo-second.trace-advance",
                       lf_trace_write(&trace_second, &solo_second[frame]));
    }
    SDK_CHECK_TRUE("lf.harness.two-instance.solo-second.sram",
                   lf_harness_export_sram(second, &second_buffers, sram));
    SDK_CHECK_TRUE("lf.harness.two-instance.solo-second.trace-sram",
                   lf_trace_sram(&trace_second, sram));
    SDK_CHECK_TRUE("lf.harness.two-instance.solo-second.trace-close",
                   lf_trace_close(&trace_second));
    SDK_CHECK_STATUS("lf.harness.two-instance.solo-second.destroy", LF_OK,
                     lf_destroy(&second));
    lf_host_buffers_free(&second_buffers);

    /* Fresh instances, interleaved first two frames. */
    (void)snprintf(path_first, sizeof(path_first), "%s/a-interleaved.trace",
                   lf_harness_output_dir);
    (void)snprintf(path_second, sizeof(path_second), "%s/b-interleaved.trace",
                   lf_harness_output_dir);
    SDK_CHECK_TRUE("lf.harness.two-instance.interleaved-first.open",
                   lf_harness_open_instance(&first, bundle, bundle_size,
                                            &first_buffers, LF_HOST_XRGB_STRIDE,
                                            LF_HOST_XRGB_STRIDE));
    SDK_CHECK_TRUE("lf.harness.two-instance.interleaved-second.open",
                   lf_harness_open_instance(&second, bundle, bundle_size,
                                            &second_buffers,
                                            LF_HOST_XRGB_STRIDE,
                                            LF_HOST_XRGB_STRIDE));
    SDK_CHECK_TRUE("lf.harness.two-instance.interleaved-first.trace-open",
                   lf_trace_open(&trace_first, path_first));
    SDK_CHECK_TRUE("lf.harness.two-instance.interleaved-first.trace-config",
                   lf_trace_config(&trace_first, LF_HARNESS_XRGB_ID));
    SDK_CHECK_TRUE("lf.harness.two-instance.interleaved-second.trace-open",
                   lf_trace_open(&trace_second, path_second));
    SDK_CHECK_TRUE("lf.harness.two-instance.interleaved-second.trace-config",
                   lf_trace_config(&trace_second, LF_HARNESS_XRGB_ID));
    for (uint32_t frame = 0u; frame < 2u; ++frame) {
        char id_first[96];
        char id_second[96];
        (void)snprintf(id_first, sizeof(id_first),
                       "lf.harness.two-instance.interleaved-first.frame-%u",
                       frame);
        (void)snprintf(id_second, sizeof(id_second),
                       "lf.harness.two-instance.interleaved-second.frame-%u",
                       frame);
        SDK_CHECK_TRUE(id_first, lf_harness_advance(
                                     first, &first_buffers, 0u,
                                     &interleaved_first[frame]));
        SDK_CHECK_TRUE("lf.harness.two-instance.interleaved-first.trace-advance",
                       lf_trace_write(&trace_first,
                                      &interleaved_first[frame]));
        SDK_CHECK_TRUE(id_second, lf_harness_advance(
                                      second, &second_buffers, 0u,
                                      &interleaved_second[frame]));
        SDK_CHECK_TRUE(
            "lf.harness.two-instance.interleaved-second.trace-advance",
            lf_trace_write(&trace_second, &interleaved_second[frame]));
    }
    for (uint32_t frame = 0u; frame < 2u; ++frame) {
        char id_first[96];
        char id_second[96];
        (void)snprintf(id_first, sizeof(id_first),
                       "lf.harness.two-instance.interleaved-first.equals-%u",
                       frame);
        (void)snprintf(id_second, sizeof(id_second),
                       "lf.harness.two-instance.interleaved-second.equals-%u",
                       frame);
        SDK_CHECK_TRUE(id_first, lf_trace_record_equal(
                                     &interleaved_first[frame],
                                     &solo_first[frame]));
        SDK_CHECK_TRUE(id_second, lf_trace_record_equal(
                                      &interleaved_second[frame],
                                      &solo_second[frame]));
    }

    /* Destroy the first instance after the shared prefix, then prove the
     * second still advances and matches its solo third frame. */
    SDK_CHECK_TRUE("lf.harness.two-instance.interleaved-first.sram",
                   lf_harness_export_sram(first, &first_buffers, sram));
    SDK_CHECK_TRUE("lf.harness.two-instance.interleaved-first.trace-sram",
                   lf_trace_sram(&trace_first, sram));
    SDK_CHECK_TRUE("lf.harness.two-instance.interleaved-first.trace-close",
                   lf_trace_close(&trace_first));
    SDK_CHECK_STATUS("lf.harness.two-instance.destroy-first", LF_OK,
                     lf_destroy(&first));
    lf_host_buffers_free(&first_buffers);

    SDK_CHECK_TRUE("lf.harness.two-instance.survivor-advance",
                   lf_harness_advance(second, &second_buffers, 0u,
                                     &interleaved_second[2]));
    SDK_CHECK_TRUE("lf.harness.two-instance.survivor-trace-advance",
                   lf_trace_write(&trace_second, &interleaved_second[2]));
    SDK_CHECK_TRUE("lf.harness.two-instance.survivor-equals-solo",
                   lf_trace_record_equal(&interleaved_second[2],
                                         &solo_second[2]));
    SDK_CHECK_TRUE("lf.harness.two-instance.survivor.sram",
                   lf_harness_export_sram(second, &second_buffers, sram));
    SDK_CHECK_TRUE("lf.harness.two-instance.survivor.trace-sram",
                   lf_trace_sram(&trace_second, sram));
    SDK_CHECK_TRUE("lf.harness.two-instance.survivor.trace-close",
                   lf_trace_close(&trace_second));
    SDK_CHECK_STATUS("lf.harness.two-instance.destroy-second", LF_OK,
                     lf_destroy(&second));
    lf_host_buffers_free(&second_buffers);

    lf_host_bundle_free(bundle);
}

/* Opt-in private route. This mode never prints a path: it reads two
 * caller-supplied ZIP spans, loads them through the proposed lf_load_v2
 * dispatcher (the installed gn_lf_load_multi route), runs a deterministic
 * eight-frame Coin1/P1 Start/P1 A schedule, exercises the snapshot/save/checked
 * lifecycle topology and writes only path-free evidence into the caller's
 * output directory. */
static int lf_harness_private_regular(const char *path, uintmax_t *out_size) {
    if (path == NULL || path[0] == '\0') return 0;
#if defined(_WIN32)
    struct _stat64 info;
    memset(&info, 0, sizeof(info));
    if (_stat64(path, &info) != 0 || (info.st_mode & _S_IFREG) == 0) return 0;
#else
    struct stat info;
    memset(&info, 0, sizeof(info));
    if (lstat(path, &info) != 0 || !S_ISREG(info.st_mode)) return 0;
#endif
    if (info.st_size <= 0 || (uintmax_t)info.st_size > LF_PRIVATE_MAX_BYTES)
        return 0;
    if (out_size != NULL) *out_size = (uintmax_t)info.st_size;
    return 1;
}

static uint32_t lf_harness_private_schedule(uint32_t frame) {
    switch (frame) {
        case 0u:
            return GN_MVS_INPUT_COIN1;
        case 1u:
            return GN_MVS_INPUT_P1_START;
        case 2u:
        case 3u:
            return GN_MVS_INPUT_P1_A;
        default:
            return 0u;
    }
}

static int lf_harness_write_private_meta(const char *path, int outcome,
                                         uint64_t frames,
                                         uint64_t snapshot_bytes,
                                         uint64_t save_bytes, int destroyed) {
    char text[512];
    const int length = snprintf(
        text, sizeof(text),
        "{\"schema_version\":1,\"mode\":\"private-zip\","
        "\"outcome\":\"%s\",\"cases\":%llu,\"assertions\":%llu,"
        "\"frames\":%llu,\"snapshot_bytes\":%llu,\"save_bytes\":%llu,"
        "\"destroyed\":%s}\n",
        outcome != 0 ? "pass" : "fail", (unsigned long long)sdk_cases,
        (unsigned long long)sdk_assertions, (unsigned long long)frames,
        (unsigned long long)snapshot_bytes, (unsigned long long)save_bytes,
        destroyed != 0 ? "true" : "false");
    if (length < 0 || (size_t)length >= sizeof(text)) return 0;
    return lf_host_write_file(path, text, (size_t)length);
}

static void lf_harness_private_zip(void) {
    uint8_t *game = NULL;
    uint8_t *bios = NULL;
    size_t game_size = 0u;
    size_t bios_size = 0u;
    size_t game_read = 0u;
    size_t bios_read = 0u;
    lf_instance *instance = NULL;
    lf_host_buffers buffers;
    lf_trace trace;
    int trace_open = 0;
    uint8_t *snapshot = NULL;
    size_t snapshot_size = 0u;
    size_t save_extent = 0u;
    uint8_t sram[LF_HOST_SRAM_COUNT];
    char path_trace[1100];
    char path_meta[1100];
    uintmax_t game_declared = 0u;
    uintmax_t bios_declared = 0u;
    uint64_t previous_ticks = 0u;
    int destroyed = 0;
    memset(&buffers, 0, sizeof(buffers));
    memset(&trace, 0, sizeof(trace));
    memset(sram, 0, sizeof(sram));
    (void)snprintf(path_trace, sizeof(path_trace), "%s/private.trace",
                   lf_harness_output_dir);
    (void)snprintf(path_meta, sizeof(path_meta), "%s/private.json",
                   lf_harness_output_dir);

    SDK_CASE("lf.harness.private-zip");

    SDK_CHECK_TRUE("lf.harness.private-zip.game-regular",
                   lf_harness_private_regular(lf_harness_game_path,
                                              &game_declared));
    SDK_CHECK_TRUE("lf.harness.private-zip.bios-regular",
                   lf_harness_private_regular(lf_harness_bios_path,
                                              &bios_declared));
    if (game_declared == 0u || bios_declared == 0u) goto cleanup;
    game_size = (size_t)game_declared;
    bios_size = (size_t)bios_declared;
    game = (uint8_t *)malloc(game_size);
    bios = (uint8_t *)malloc(bios_size);
    SDK_CHECK_TRUE("lf.harness.private-zip.allocated",
                   game != NULL && bios != NULL);
    if (game == NULL || bios == NULL) goto cleanup;
    SDK_CHECK_TRUE("lf.harness.private-zip.game-read",
                   lf_host_read_file(lf_harness_game_path, game, game_size,
                                     game_size, &game_read) &&
                       game_read == game_size);
    SDK_CHECK_TRUE("lf.harness.private-zip.bios-read",
                   lf_host_read_file(lf_harness_bios_path, bios, bios_size,
                                     bios_size, &bios_read) &&
                       bios_read == bios_size);
    if (game_read != game_size || bios_read != bios_size) goto cleanup;

    SDK_CHECK_STATUS("lf.harness.private-zip.create", LF_OK,
                     lf_create(LF_HARNESS_PROFILE_ID, NULL, &instance));
    if (instance == NULL) goto cleanup;

    gn_lf_load_span spans[2];
    memset(spans, 0, sizeof(spans));
    spans[0].struct_size = sizeof(spans[0]);
    spans[0].role = GN_LF_REGION_BIOS;
    spans[0].data = bios;
    spans[0].size_bytes = bios_size;
    spans[1].struct_size = sizeof(spans[1]);
    spans[1].role = GN_LF_REGION_PROGRAM;
    spans[1].data = game;
    spans[1].size_bytes = game_size;

    gn_lf_load_request_v2 load;
    memset(&load, 0, sizeof(load));
    load.struct_size = sizeof(load);
    load.spans = spans;
    load.span_count = 2u;
    load.configuration_id = LF_HARNESS_XRGB_ID;
    lf_load_result loaded;
    gn_lf_error_detail detail;
    memset(&loaded, 0, sizeof(loaded));
    loaded.struct_size = sizeof(loaded);
    memset(&detail, 0, sizeof(detail));
    detail.struct_size = sizeof(detail);
    SDK_CHECK_STATUS("lf.harness.private-zip.load", LF_OK,
                     lf_load_v2(instance, &load, &loaded, &detail,
                                sizeof(detail)));
    SDK_CHECK_U64("lf.harness.private-zip.load.loaded", 1u, loaded.loaded);
    SDK_CHECK_TRUE(
        "lf.harness.private-zip.load.effective-configuration",
        loaded.effective_configuration_id != NULL &&
            strcmp(loaded.effective_configuration_id, LF_HARNESS_XRGB_ID) == 0);
    if (loaded.loaded != 1u) goto cleanup;

    SDK_CHECK_TRUE("lf.harness.private-zip.buffers",
                   lf_host_buffers_init(&buffers, LF_HOST_XRGB_STRIDE,
                                        LF_HOST_XRGB_STRIDE,
                                        LF_HOST_AUDIO_SAMPLES));
    if (buffers.video == NULL) goto cleanup;
    SDK_CHECK_TRUE("lf.harness.private-zip.trace.open",
                   lf_trace_open(&trace, path_trace));
    trace_open = trace.file != NULL;
    if (trace_open == 0) goto cleanup;
    SDK_CHECK_TRUE("lf.harness.private-zip.trace.config",
                   lf_trace_config(&trace, LF_HARNESS_XRGB_ID));

    for (uint32_t frame = 0u; frame < LF_PRIVATE_FRAME_BUDGET; ++frame) {
        const uint32_t buttons = lf_harness_private_schedule(frame);
        lf_input input;
        memset(&input, 0, sizeof(input));
        input.struct_size = sizeof(input);
        input.buttons = buttons;
        SDK_CHECK_STATUS("lf.harness.private-zip.input", LF_OK,
                         lf_set_input(instance, &input));

        lf_run_request request;
        lf_host_frame_request(&buffers, 1u, &request);
        lf_run_result result;
        memset(&result, 0, sizeof(result));
        result.struct_size = sizeof(result);
        SDK_CHECK_STATUS("lf.harness.private-zip.advance", LF_OK,
                         lf_advance(instance, &request, &result));
        SDK_CHECK_U64("lf.harness.private-zip.advance.requested", 1u,
                      result.requested_units);
        SDK_CHECK_U64("lf.harness.private-zip.advance.actual", 1u,
                      result.actual_units);
        SDK_CHECK_U64("lf.harness.private-zip.advance.overshoot", 0u,
                      result.overshoot_units);
        SDK_CHECK_U64("lf.harness.private-zip.advance.sampled", buttons,
                      result.sampled_buttons);
        SDK_CHECK_U64("lf.harness.private-zip.advance.video-valid", 1u,
                      result.video_valid);
        SDK_CHECK_U64("lf.harness.private-zip.advance.audio-valid", 1u,
                      result.audio_valid);
        SDK_CHECK_U64("lf.harness.private-zip.advance.video-extent",
                      LF_HARNESS_XRGB_EXTENT, result.video_extent_bytes);
        SDK_CHECK_TRUE("lf.harness.private-zip.advance.audio-positive",
                       result.audio_produced_samples > 0u);
        SDK_CHECK_TRUE("lf.harness.private-zip.advance.audio-bounded",
                       result.audio_produced_samples <= LF_HOST_AUDIO_SAMPLES);
        SDK_CHECK_U64("lf.harness.private-zip.advance.cumulative-units",
                      frame + 1u, result.cumulative_units);
        SDK_CHECK_U64("lf.harness.private-zip.advance.core-ticks-valid", 1u,
                      result.core_ticks_valid);
        SDK_CHECK_U64("lf.harness.private-zip.advance.stop",
                      LF_STOP_BUDGET_REACHED, result.stop_reason);
        SDK_CHECK_TRUE("lf.harness.private-zip.advance.ticks-increment",
                       result.cumulative_core_ticks > previous_ticks);
        previous_ticks = result.cumulative_core_ticks;

        lf_trace_record record;
        memset(&record, 0, sizeof(record));
        record.phase = LF_TRACE_PHASE_ADVANCE;
        record.status = (uint32_t)LF_OK;
        record.requested = 1u;
        record.actual = 1u;
        record.sampled = buttons;
        record.video_valid = 1u;
        record.audio_valid = 1u;
        record.video_extent = LF_HARNESS_XRGB_EXTENT;
        record.audio_samples = result.audio_produced_samples;
        record.units = result.cumulative_units;
        record.core_ticks = result.cumulative_core_ticks;
        record.core_ticks_valid = result.core_ticks_valid;
        record.stop = (uint64_t)result.stop_reason;
        record.has_video_xrgb = 1;
        record.video_xrgb = lf_trace_video_digest(
            buffers.video, LF_HOST_XRGB_STRIDE, LF_HOST_XRGB_STRIDE,
            LF_HOST_VIDEO_HEIGHT);
        record.has_audio = 1;
        record.audio = lf_trace_audio_digest(
            buffers.audio, result.audio_produced_samples);
        SDK_CHECK_TRUE("lf.harness.private-zip.trace.advance",
                       lf_trace_write(&trace, &record));
    }

    SDK_CHECK_TRUE("lf.harness.private-zip.snapshot.capture",
                   lf_host_snapshot_capture(instance, &snapshot,
                                            &snapshot_size));
    if (snapshot == NULL) goto cleanup;
    lf_harness_record_empty(&trace, LF_TRACE_PHASE_SNAPSHOT, LF_OK);
    SDK_CHECK_STATUS("lf.harness.private-zip.snapshot.restore", LF_OK,
                     lf_restore_snapshot(instance, snapshot, snapshot_size));
    lf_harness_record_empty(&trace, LF_TRACE_PHASE_RESTORE, LF_OK);

    gn_lf_save_receipt receipt;
    SDK_CHECK_TRUE("lf.harness.private-zip.save.export",
                   lf_harness_save_export(instance, &buffers, &receipt,
                                       &save_extent));
    SDK_CHECK_U64("lf.harness.private-zip.save.extent", LF_HOST_SAVE_CAPACITY,
                  save_extent);
    SDK_CHECK_TRUE("lf.harness.private-zip.save.sram-read",
                   lf_host_save_read_sram(buffers.save_envelope, save_extent,
                                          sram));
    lf_harness_record_empty(&trace, LF_TRACE_PHASE_SAVE, LF_OK);
    SDK_CHECK_TRUE("lf.harness.private-zip.save.ack",
                   lf_host_save_ack(instance, &receipt));

    gn_lf_lifecycle_result lifecycle;
    memset(&lifecycle, 0, sizeof(lifecycle));
    lifecycle.struct_size = (uint32_t)sizeof(lifecycle);
    memset(&detail, 0, sizeof(detail));
    detail.struct_size = sizeof(detail);
    SDK_CHECK_STATUS("lf.harness.private-zip.destroy", LF_OK,
                     lf_destroy_v2(&instance, GN_LF_LIFECYCLE_ALLOW_DISCARD,
                                   1u, &lifecycle, sizeof(lifecycle),
                                   &detail, sizeof(detail)));
    SDK_CHECK_TRUE("lf.harness.private-zip.destroyed", instance == NULL);
    destroyed = instance == NULL;
    lf_harness_record_empty(&trace, LF_TRACE_PHASE_DESTROY, LF_OK);

    SDK_CHECK_TRUE("lf.harness.private-zip.trace.sram",
                   lf_trace_sram(&trace, sram));

cleanup:
    if (instance != NULL)
        SDK_CHECK_STATUS("lf.harness.private-zip.destroy.cleanup", LF_OK,
                         lf_destroy(&instance));
    if (trace_open != 0)
        SDK_CHECK_TRUE("lf.harness.private-zip.trace.close",
                       lf_trace_close(&trace));
    SDK_CHECK_TRUE("lf.harness.private-zip.meta",
                   lf_harness_write_private_meta(path_meta,
                                                 Unity.TestFailures == 0,
                                                 LF_PRIVATE_FRAME_BUDGET,
                                                 snapshot_size, save_extent,
                                                 destroyed));
    lf_host_snapshot_free(snapshot);
    lf_host_buffers_free(&buffers);
    free(game);
    free(bios);
}

int main(int argc, char **argv) {
    const char *mode = argc > 1 ? argv[1] : "sequence";
    const char *output = NULL;
    const char *witness = NULL;
    for (int index = 2; index + 1 < argc; ++index) {
        if (strcmp(argv[index], "--output") == 0 ||
            strcmp(argv[index], "--output-dir") == 0) {
            output = argv[index + 1];
            ++index;
        } else if (strcmp(argv[index], "--channel") == 0) {
            (void)snprintf(lf_harness_channel, sizeof(lf_harness_channel),
                           "%s", argv[index + 1]);
            ++index;
        } else if (strcmp(argv[index], "--witness") == 0) {
            witness = argv[index + 1];
            ++index;
        } else if (strcmp(argv[index], "--game") == 0) {
            (void)snprintf(lf_harness_game_path,
                           sizeof(lf_harness_game_path), "%s",
                           argv[index + 1]);
            ++index;
        } else if (strcmp(argv[index], "--bios") == 0) {
            (void)snprintf(lf_harness_bios_path,
                           sizeof(lf_harness_bios_path), "%s",
                           argv[index + 1]);
            ++index;
        }
    }
    if (output == NULL) {
        (void)fprintf(stderr,
                      "usage: lf_harness <sequence|two-instance|private-zip|"
                      "process-export|process-control|process-import> "
                      "--output-dir <directory> [--channel gnst|gnsv] "
                      "[--witness <path>] [--game <path> --bios <path>]\n");
        return 2;
    }
    (void)snprintf(lf_harness_output_dir, sizeof(lf_harness_output_dir), "%s",
                   output);
    if (witness != NULL)
        (void)snprintf(lf_harness_witness_path,
                       sizeof(lf_harness_witness_path), "%s", witness);

    UnityBegin("tests/libfuturo/lf_harness.c");
    if (strcmp(mode, "sequence") == 0) {
        RUN_TEST(lf_harness_sequence);
    } else if (strcmp(mode, "two-instance") == 0) {
        RUN_TEST(lf_harness_two_instance);
    } else if (strcmp(mode, "private-zip") == 0) {
        RUN_TEST(lf_harness_private_zip);
    } else if (strcmp(mode, "process-export") == 0) {
        RUN_TEST(lf_harness_process_export);
    } else if (strcmp(mode, "process-control") == 0) {
        RUN_TEST(lf_harness_process_control);
    } else if (strcmp(mode, "process-import") == 0) {
        RUN_TEST(lf_harness_process_import);
    } else {
        (void)fprintf(stderr, "unknown mode: %s\n", mode);
        return 2;
    }
    const int failures = UnityEnd();
    sdk_test_result(mode, failures, GLUEYNEO_SOURCE_REVISION,
                    GLUEYNEO_CONFIGURATION, GLUEYNEO_COMPILER_ID,
                    GLUEYNEO_COMPILER_VERSION);
    return failures == 0 ? 0 : 1;
}
