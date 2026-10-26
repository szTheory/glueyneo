/* SPDX-License-Identifier: MIT */
#include "guest_fixture.h"
#include "state_fixture.h"

#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

#if defined(_WIN32)
#include <process.h>
#define STATE_PROCESS_ID() ((long long)_getpid())
#else
#include <unistd.h>
#define STATE_PROCESS_ID() ((long long)getpid())
#endif

#ifndef GLUEYNEO_SOURCE_REVISION
#define GLUEYNEO_SOURCE_REVISION "unknown"
#endif
#ifndef GLUEYNEO_SOURCE_CONTENT_ID
#define GLUEYNEO_SOURCE_CONTENT_ID "unknown"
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
#ifndef GLUEYNEO_SANITIZER
#define GLUEYNEO_SANITIZER "NONE"
#endif

#define STATE_PROCESS_MAX_PAYLOAD ((size_t)1024u * 1024u)
#define DIAGNOSTIC_WARMUP_CYCLES UINT64_C(40)

static uint64_t process_assertions;

void setUp(void) {}
void tearDown(void) {}

static const uint64_t diagnostic_future_budgets[] = {
    UINT64_C(4), UINT64_C(8), UINT64_C(20), UINT64_C(4),
    UINT64_C(16), UINT64_C(8), UINT64_C(20), UINT64_C(4),
    UINT64_C(16), UINT64_C(8), UINT64_C(20), UINT64_C(4)
};

static const uint32_t mvs_future_inputs[] = {
    0u, GN_MVS_INPUT_P1_A, GN_MVS_INPUT_P1_B, 0u
};

typedef struct {
    uint64_t observations;
    uint64_t elapsed_cycles;
    uint64_t nonzero_guest_values;
    uint64_t video_frames;
    uint64_t video_bytes;
    uint64_t nonzero_video_bytes;
    uint64_t audio_frames;
    uint64_t audio_samples;
    uint64_t nonzero_audio_samples;
    uint64_t payload_bytes;
    uint8_t media_identity[32];
    uint32_t profile_id;
    uint32_t configuration_id;
} process_metrics;

static int process_check(const char *name, int condition) {
    ++process_assertions;
    if (!condition) {
        (void)fprintf(stderr,
                       "STATE_ASSERT %s expected=1 observed=0\n", name);
        return 0;
    }
    return 1;
}

static int write_bytes(FILE *file, const void *bytes, size_t length) {
    return file != NULL && (length == 0u ||
        fwrite(bytes, 1u, length, file) == length);
}

static int write_u8(FILE *file, uint8_t value) {
    return write_bytes(file, &value, sizeof(value));
}

static int write_u16be(FILE *file, uint16_t value) {
    const uint8_t bytes[2] = {
        (uint8_t)(value >> 8), (uint8_t)value
    };
    return write_bytes(file, bytes, sizeof(bytes));
}

static int write_u32be(FILE *file, uint32_t value) {
    uint8_t bytes[4];
    state_fixture_write_u32be(bytes, value);
    return write_bytes(file, bytes, sizeof(bytes));
}

static int write_u64be(FILE *file, uint64_t value) {
    return write_u32be(file, (uint32_t)(value >> 32)) &&
           write_u32be(file, (uint32_t)value);
}

static int write_trace_header(FILE *file, const char magic[4],
                              uint32_t count) {
    return write_bytes(file, magic, 4u) && write_u32be(file, 1u) &&
           write_u32be(file, count);
}

static int write_state_file(const char *path, const uint8_t *state,
                            size_t state_size) {
    FILE *file = fopen(path, "wb");
    if (file == NULL) return 0;
    int ok = write_bytes(file, state, state_size);
    if (fclose(file) != 0) ok = 0;
    return ok;
}

static int read_state_file(const char *path, uint8_t **out_state,
                           size_t *out_size) {
    if (out_state == NULL || out_size == NULL) return 0;
    *out_state = NULL;
    *out_size = 0u;
    FILE *file = fopen(path, "rb");
    if (file == NULL) return 0;
    int ok = fseek(file, 0L, SEEK_END) == 0;
    const long end = ok ? ftell(file) : -1L;
    if (end <= 0L || (uintmax_t)end > (uintmax_t)STATE_PROCESS_MAX_PAYLOAD)
        ok = 0;
    if (ok && fseek(file, 0L, SEEK_SET) != 0) ok = 0;
    uint8_t *state = ok ? (uint8_t *)malloc((size_t)end) : NULL;
    if (state == NULL) ok = 0;
    if (ok && fread(state, 1u, (size_t)end, file) != (size_t)end) ok = 0;
    if (fclose(file) != 0) ok = 0;
    if (!ok) {
        free(state);
        return 0;
    }
    *out_state = state;
    *out_size = (size_t)end;
    return 1;
}

static int file_contents_equal(const char *left_path,
                               const char *right_path) {
    FILE *left = fopen(left_path, "rb");
    FILE *right = fopen(right_path, "rb");
    int equal = left != NULL && right != NULL;
    uint8_t left_bytes[8192];
    uint8_t right_bytes[8192];
    while (equal) {
        const size_t left_count = fread(left_bytes, 1u, sizeof(left_bytes), left);
        const size_t right_count = fread(right_bytes, 1u, sizeof(right_bytes), right);
        if (left_count != right_count ||
            memcmp(left_bytes, right_bytes, left_count) != 0) {
            equal = 0;
            break;
        }
        if (left_count == 0u) break;
    }
    if (left != NULL && fclose(left) != 0) equal = 0;
    if (right != NULL && fclose(right) != 0) equal = 0;
    return equal;
}

static int append_suffix(const char *path, const char *suffix,
                         char *out_path, size_t capacity) {
    const size_t path_length = strlen(path);
    const size_t suffix_length = strlen(suffix);
    if (path_length > capacity || suffix_length >= capacity - path_length)
        return 0;
    memcpy(out_path, path, path_length);
    memcpy(out_path + path_length, suffix, suffix_length + 1u);
    return 1;
}

static int write_capture(const char *path, gn_instance *instance,
                         size_t *out_size) {
    uint8_t *state = NULL;
    size_t written = 0u;
    if (!state_fixture_capture(instance, &state, &written)) return 0;
    if (written > STATE_PROCESS_MAX_PAYLOAD ||
        !state_fixture_guard_valid(state, written)) {
        memset(state, 0xa5, written);
        free(state);
        return 0;
    }
    const int ok = write_state_file(path, state, written);
    memset(state, 0xa5, written);
    free(state);
    if (ok) *out_size = written;
    return ok;
}

static int read_compatibility(gn_instance *instance,
                              process_metrics *metrics) {
    gn_state_compatibility_info_v1 info;
    memset(&info, 0, sizeof(info));
    info.size = (uint32_t)sizeof(info);
    if (gn_state_compatibility_v1(instance, &info, sizeof(info)) !=
        GN_STATUS_OK)
        return 0;
    memcpy(metrics->media_identity, info.media_identity_sha256,
           sizeof(metrics->media_identity));
    metrics->profile_id = info.profile_id;
    metrics->configuration_id = info.configuration_id;
    return 1;
}

static int load_diagnostic(gn_instance **out_instance, unsigned scenario) {
    *out_instance = NULL;
    if (gn_create(out_instance) != GN_STATUS_OK || *out_instance == NULL)
        return 0;
    guest_fixture_image fixture;
    guest_fixture_build(&fixture, (guest_fixture_scenario)scenario);
    gn_manifest manifest;
    memset(&manifest, 0, sizeof(manifest));
    manifest.version = GN_MANIFEST_VERSION;
    manifest.profile = GN_PROFILE_DIAGNOSTIC;
    manifest.region_count = 2u;
    manifest.regions[0] = (gn_region){
        0u, GUEST_FIXTURE_ROM_SIZE, fixture.rom,
        sizeof(fixture.rom), GN_REGION_ROM
    };
    manifest.regions[1] = (gn_region){
        UINT32_C(0x1000), UINT32_C(4096), fixture.ram_seed,
        sizeof(fixture.ram_seed), GN_REGION_RAM
    };
    const gn_status status = gn_load(*out_instance, &manifest);
    memset(&fixture, 0xa5, sizeof(fixture));
    if (status != GN_STATUS_OK) {
        gn_destroy(*out_instance);
        *out_instance = NULL;
        return 0;
    }
    return 1;
}

static int run_diagnostic(gn_instance *instance, const char *trace_path,
                          process_metrics *metrics) {
    FILE *trace = fopen(trace_path, "wb");
    if (trace == NULL) return 0;
    int ok = write_trace_header(trace, "GNSD",
        (uint32_t)(sizeof(diagnostic_future_budgets) /
                   sizeof(diagnostic_future_budgets[0])));
    uint64_t total_cycles = 0u;
    for (size_t index = 0u; ok && index <
         sizeof(diagnostic_future_budgets) /
         sizeof(diagnostic_future_budgets[0]); ++index) {
        const uint64_t budget = diagnostic_future_budgets[index];
        gn_run_result result;
        gn_observations observations;
        memset(&result, 0, sizeof(result));
        memset(&observations, 0, sizeof(observations));
        ok = gn_run(instance, budget, &result) == GN_STATUS_OK &&
             gn_observe(instance, &observations) == GN_STATUS_OK &&
             UINT64_MAX - total_cycles >= result.elapsed_cycles;
        if (!ok) break;
        total_cycles += result.elapsed_cycles;
        ok = write_u64be(trace, budget) &&
             write_u64be(trace, result.requested_cycles) &&
             write_u64be(trace, result.elapsed_cycles) &&
             write_u64be(trace, result.overshoot_cycles) &&
             write_u64be(trace, result.instructions) &&
             write_u32be(trace, (uint32_t)result.reason) &&
             write_u32be(trace, result.boundary_pc) &&
             write_u32be(trace, result.fault_pc) &&
             write_u32be(trace, result.instruction_register) &&
             write_u32be(trace, observations.arithmetic_result) &&
             write_u32be(trace, observations.initialized_result) &&
             write_u32be(trace, observations.bss_result) &&
             write_u8(trace, observations.ready) &&
             write_u64be(trace, total_cycles);
        if (!ok) break;
        ++metrics->observations;
        metrics->elapsed_cycles += result.elapsed_cycles;
        metrics->nonzero_guest_values +=
            (observations.arithmetic_result != 0u) +
            (observations.initialized_result != 0u) +
            (observations.bss_result != 0u) + (observations.ready != 0u);
    }
    if (fclose(trace) != 0) ok = 0;
    return ok;
}

static int run_mvs(gn_instance *instance, const char *trace_path,
                   process_metrics *metrics) {
    FILE *trace = fopen(trace_path, "wb");
    if (trace == NULL) return 0;
    const uint32_t count = (uint32_t)(sizeof(mvs_future_inputs) /
                                      sizeof(mvs_future_inputs[0]));
    int ok = write_trace_header(trace, "GNSM", count);
    uint64_t total_cycles = 0u;
    for (size_t index = 0u; ok && index < count; ++index) {
        state_fixture_observation observation;
        memset(&observation, 0, sizeof(observation));
        if (!state_fixture_advance(instance, mvs_future_inputs[index],
                                   &observation) ||
            UINT64_MAX - total_cycles < observation.result.elapsed_cycles) {
            ok = 0;
            break;
        }
        total_cycles += observation.result.elapsed_cycles;
        const gn_mvs_frame_result_v1 *result = &observation.result;
        ok = write_u32be(trace, mvs_future_inputs[index]) &&
             write_u32be(trace, result->version) &&
             write_u64be(trace, result->requested_cycles) &&
             write_u64be(trace, result->elapsed_cycles) &&
             write_u64be(trace, result->instructions) &&
             write_u64be(trace, result->frame_time_numerator) &&
             write_u64be(trace, result->frame_time_denominator) &&
             write_u32be(trace, result->machine_clock_hz_numerator) &&
             write_u32be(trace, result->machine_clock_hz_denominator) &&
             write_u32be(trace, (uint32_t)result->reason) &&
             write_u32be(trace, (uint32_t)result->audio_format) &&
             write_u32be(trace, result->audio_sample_rate) &&
             write_u32be(trace, result->audio_channels) &&
             write_u64be(trace, (uint64_t)result->audio_frames_generated) &&
             write_u64be(trace, (uint64_t)result->audio_frames_discarded) &&
             write_u64be(trace, (uint64_t)result->audio_frames_delivered) &&
             write_u64be(trace, (uint64_t)result->video_pixels_produced) &&
             write_u8(trace, observation.guest_reply) &&
             write_u64be(trace, total_cycles) &&
             write_u64be(trace, observation.audio_frames) &&
             write_bytes(trace, observation.pixels,
                         sizeof(observation.pixels));
        for (size_t sample = 0u; ok && sample <
             observation.audio_frames * 2u; ++sample) {
            ok = write_u16be(trace, (uint16_t)observation.audio[sample]);
            if (observation.audio[sample] != 0)
                ++metrics->nonzero_audio_samples;
        }
        if (!ok) break;
        ++metrics->observations;
        ++metrics->video_frames;
        metrics->video_bytes += sizeof(observation.pixels);
        metrics->audio_frames += observation.audio_frames;
        metrics->audio_samples += observation.audio_frames * 2u;
        metrics->elapsed_cycles += observation.result.elapsed_cycles;
        for (size_t pixel = 0u; pixel < sizeof(observation.pixels); ++pixel) {
            if (observation.pixels[pixel] != 0u)
                ++metrics->nonzero_video_bytes;
        }
    }
    if (fclose(trace) != 0) ok = 0;
    return ok;
}

static int load_profile(const char *profile, gn_instance **out_instance,
                        unsigned variant) {
    if (strcmp(profile, "diagnostic") == 0)
        return load_diagnostic(out_instance, variant);
    if (strcmp(profile, "mvs") == 0)
        return state_fixture_load(out_instance, variant);
    return 0;
}

static int same_process_restore_control(const char *profile,
                                        const char *payload_path) {
    gn_instance *control = NULL;
    uint8_t *state = NULL;
    size_t state_size = 0u;
    const int ok = load_profile(profile, &control, 0u) &&
                   read_state_file(payload_path, &state, &state_size) &&
                   state_fixture_restore(control, state, state_size);
    if (state != NULL) {
        memset(state, 0xa5, state_size);
        free(state);
    }
    gn_destroy(control);
    return ok;
}

static int warm_profile(const char *profile, gn_instance *instance) {
    if (strcmp(profile, "diagnostic") == 0) {
        gn_run_result result;
        memset(&result, 0, sizeof(result));
        return gn_run(instance, DIAGNOSTIC_WARMUP_CYCLES, &result) ==
                   GN_STATUS_OK &&
               result.requested_cycles == DIAGNOSTIC_WARMUP_CYCLES;
    }
    state_fixture_observation observation;
    return state_fixture_advance(instance, 0u, &observation) &&
           state_fixture_advance(instance, GN_MVS_INPUT_P1_A, &observation);
}

static int export_process(const char *profile, const char *payload_path,
                          const char *trace_path, process_metrics *metrics) {
    gn_instance *instance = NULL;
    int ok = load_profile(profile, &instance, 0u) &&
             process_check("sdk.state.process.exporter-loads-independent-media",
                           instance != NULL) &&
             warm_profile(profile, instance) &&
             process_check("sdk.state.process.exporter-captures-after-warmup",
                           instance != NULL) &&
             read_compatibility(instance, metrics);
    size_t payload_size = 0u;
    if (ok) ok = write_capture(payload_path, instance, &payload_size);
    if (ok) {
        metrics->payload_bytes = (uint64_t)payload_size;
        ok = process_check("sdk.state.process.same-build-control-restores",
                           same_process_restore_control(profile, payload_path));
    }
    if (ok) {
        ok = strcmp(profile, "diagnostic") == 0
                 ? run_diagnostic(instance, trace_path, metrics)
                 : run_mvs(instance, trace_path, metrics);
    }
    gn_destroy(instance);
    return ok;
}

static int stale_identity_control(const char *profile, const uint8_t *state,
                                  size_t state_size, const char *trace_path) {
    gn_instance *stale_target = NULL;
    gn_instance *reference = NULL;
    char stale_trace[4096] = {0};
    char reference_trace[4096] = {0};
    int ok = load_profile(profile, &stale_target, 1u) &&
             load_profile(profile, &reference, 1u) &&
             append_suffix(trace_path, ".stale", stale_trace,
                           sizeof(stale_trace)) &&
             append_suffix(trace_path, ".stale-reference", reference_trace,
                           sizeof(reference_trace));
    if (ok) {
        gn_state_compatibility_info_v1 wrong_info;
        memset(&wrong_info, 0, sizeof(wrong_info));
        wrong_info.size = (uint32_t)sizeof(wrong_info);
        gn_state_detail_v1 detail;
        memset(&detail, 0, sizeof(detail));
        detail.size = (uint32_t)sizeof(detail);
        const gn_status query_status = gn_state_compatibility_v1(
            stale_target, &wrong_info, sizeof(wrong_info));
        const gn_status restore_status = gn_state_restore_v1(
            stale_target, state, state_size, &detail, sizeof(detail));
        ok = process_check("sdk.state.process.stale-media-identity-differs",
                           query_status == GN_STATUS_OK &&
                           memcmp(wrong_info.media_identity_sha256,
                                  state + 32u, 32u) != 0) &&
             process_check("sdk.state.process.stale-media-import-rejected",
                           restore_status == GN_STATUS_INVALID_MEDIA &&
                           detail.reason == GN_STATE_REASON_MEDIA_IDENTITY);
    }
    if (ok) {
        process_metrics stale_metrics;
        process_metrics reference_metrics;
        memset(&stale_metrics, 0, sizeof(stale_metrics));
        memset(&reference_metrics, 0, sizeof(reference_metrics));
        ok = strcmp(profile, "diagnostic") == 0
            ? run_diagnostic(stale_target, stale_trace, &stale_metrics) &&
              run_diagnostic(reference, reference_trace, &reference_metrics)
            : run_mvs(stale_target, stale_trace, &stale_metrics) &&
              run_mvs(reference, reference_trace, &reference_metrics);
        ok = process_check("sdk.state.process.stale-rejection-preserves-future",
                           ok && file_contents_equal(stale_trace,
                                                     reference_trace));
    }
    if (stale_trace[0] != '\0') (void)remove(stale_trace);
    if (reference_trace[0] != '\0') (void)remove(reference_trace);
    gn_destroy(reference);
    gn_destroy(stale_target);
    return ok;
}

static int distinguishable_peer_control(const char *profile,
                                        gn_instance *peer,
                                        gn_instance *reference,
                                        const char *trace_path) {
    int ok = peer != NULL && reference != NULL;
    if (ok && strcmp(profile, "mvs") == 0) {
        for (size_t index = 0u; ok && index <
             sizeof(mvs_future_inputs) / sizeof(mvs_future_inputs[0]); ++index) {
            state_fixture_observation peer_observation;
            state_fixture_observation reference_observation;
            ok = state_fixture_advance(peer, mvs_future_inputs[index],
                                       &peer_observation) &&
                 state_fixture_advance(reference, mvs_future_inputs[index],
                                       &reference_observation) &&
                 state_fixture_observation_equal(&peer_observation,
                                                 &reference_observation);
        }
        ok = process_check("sdk.state.process.mvs.peer-owner-continuation",
                           ok);
    } else if (ok) {
        char peer_trace[4096] = {0};
        char reference_trace[4096] = {0};
        process_metrics peer_metrics;
        process_metrics reference_metrics;
        memset(&peer_metrics, 0, sizeof(peer_metrics));
        memset(&reference_metrics, 0, sizeof(reference_metrics));
        ok = append_suffix(trace_path, ".peer", peer_trace,
                           sizeof(peer_trace)) &&
             append_suffix(trace_path, ".peer-reference", reference_trace,
                           sizeof(reference_trace)) &&
             run_diagnostic(peer, peer_trace, &peer_metrics) &&
             run_diagnostic(reference, reference_trace, &reference_metrics) &&
             file_contents_equal(peer_trace, reference_trace);
        ok = process_check("sdk.state.process.diagnostic.peer-owner-continuation",
                           ok);
        if (peer_trace[0] != '\0') (void)remove(peer_trace);
        if (reference_trace[0] != '\0') (void)remove(reference_trace);
    }
    return ok;
}

static gn_status restore_import(const char *profile, gn_instance *instance,
                                const uint8_t *state, size_t state_size) {
    if (strcmp(profile, "mvs") == 0)
        return state_fixture_restore(instance, state, state_size)
                   ? GN_STATUS_OK : GN_STATUS_INVALID_MEDIA;
    gn_state_detail_v1 detail;
    memset(&detail, 0, sizeof(detail));
    detail.size = (uint32_t)sizeof(detail);
    return gn_state_restore_v1(instance, state, state_size, &detail,
                               sizeof(detail));
}

static int import_process(const char *profile, const char *payload_path,
                          const char *trace_path, process_metrics *metrics) {
    gn_instance *instance = NULL;
    uint8_t *state = NULL;
    size_t state_size = 0u;
    char repeat_trace[4096];
    int ok = process_check("sdk.state.process.importer-loads-independent-media",
                           load_profile(profile, &instance, 0u)) &&
             read_state_file(payload_path, &state, &state_size) &&
             read_compatibility(instance, metrics);
    if (ok) {
        metrics->payload_bytes = (uint64_t)state_size;
        ok = process_check("sdk.state.process.payload-within-profile-envelope",
                           state_size >= 72u && state_size <=
                               STATE_PROCESS_MAX_PAYLOAD) &&
             stale_identity_control(profile, state, state_size, trace_path);
    }
    gn_instance *peer = NULL;
    gn_instance *peer_reference = NULL;
    process_metrics peer_identity;
    process_metrics peer_reference_identity;
    memset(&peer_identity, 0, sizeof(peer_identity));
    memset(&peer_reference_identity, 0, sizeof(peer_reference_identity));
    if (ok) {
        ok = load_profile(profile, &peer, 1u) &&
             load_profile(profile, &peer_reference, 1u) &&
             read_compatibility(peer, &peer_identity) &&
             read_compatibility(peer_reference, &peer_reference_identity) &&
             process_check("sdk.state.process.peer-media-is-distinguishable",
                           memcmp(metrics->media_identity,
                                  peer_identity.media_identity, 32u) != 0 &&
                           memcmp(peer_identity.media_identity,
                                  peer_reference_identity.media_identity,
                                  32u) == 0);
    }
    if (ok) {
        const gn_status status = restore_import(profile, instance, state,
                                                state_size);
        ok = process_check("sdk.state.process.public-import-succeeds",
                           status == GN_STATUS_OK);
    }
    if (ok) {
        ok = strcmp(profile, "diagnostic") == 0
                 ? run_diagnostic(instance, trace_path, metrics)
                 : run_mvs(instance, trace_path, metrics);
    }
    if (ok && append_suffix(trace_path, ".repeat", repeat_trace,
                            sizeof(repeat_trace))) {
        const gn_status status = restore_import(profile, instance, state,
                                                state_size);
        process_metrics repeat_metrics;
        memset(&repeat_metrics, 0, sizeof(repeat_metrics));
        if (status != GN_STATUS_OK) {
            ok = 0;
        } else {
            ok = strcmp(profile, "diagnostic") == 0
                     ? run_diagnostic(instance, repeat_trace, &repeat_metrics)
                     : run_mvs(instance, repeat_trace, &repeat_metrics);
            ok = ok && file_contents_equal(trace_path, repeat_trace) &&
                 process_check("sdk.state.process.repeated-import-exact-future",
                               ok && file_contents_equal(trace_path,
                                                         repeat_trace));
        }
        (void)remove(repeat_trace);
    } else if (ok) {
        ok = 0;
    }
    if (ok) {
        ok = distinguishable_peer_control(profile, peer, peer_reference,
                                            trace_path);
    }
    if (state != NULL) {
        memset(state, 0xa5, state_size);
        free(state);
    }
    gn_destroy(peer_reference);
    gn_destroy(peer);
    gn_destroy(instance);
    return ok;
}

static void print_hex(const uint8_t *bytes, size_t length, char *out) {
    static const char digits[] = "0123456789abcdef";
    for (size_t index = 0u; index < length; ++index) {
        out[index * 2u] = digits[bytes[index] >> 4];
        out[index * 2u + 1u] = digits[bytes[index] & 15u];
    }
    out[length * 2u] = '\0';
}

static void print_result(const char *mode, const char *profile,
                         const process_metrics *metrics,
                         clock_t cpu_started) {
    char media_identity[65];
    const clock_t cpu_finished = clock();
    double cpu_seconds = -1.0;
    if (cpu_started != (clock_t)-1 && cpu_finished != (clock_t)-1 &&
        cpu_finished >= cpu_started)
        cpu_seconds = (double)(cpu_finished - cpu_started) /
                      (double)CLOCKS_PER_SEC;
    print_hex(metrics->media_identity, sizeof(metrics->media_identity),
              media_identity);
    (void)printf(
        "STATE_RESULT {\"schema_version\":1,\"mode\":\"%s\","
        "\"profile\":\"%s\",\"process_id\":%lld,"
        "\"assertions\":%" PRIu64 ",\"observations\":%" PRIu64 ","
        "\"elapsed_cycles\":%" PRIu64 ",\"nonzero_guest_values\":%" PRIu64 ","
        "\"video_frames\":%" PRIu64 ",\"video_bytes\":%" PRIu64 ","
        "\"nonzero_video_bytes\":%" PRIu64 ",\"audio_frames\":%" PRIu64 ","
        "\"audio_samples\":%" PRIu64 ",\"nonzero_audio_samples\":%" PRIu64 ","
        "\"payload_bytes\":%" PRIu64 ",\"cpu_seconds\":%.6f,"
        "\"profile_id\":%u,"
        "\"configuration_id\":%u,\"media_identity_sha256\":\"%s\","
        "\"source_revision\":\"%s\",\"source_content_sha256\":\"%s\","
        "\"configuration\":\"%s\",\"compiler_id\":\"%s\","
        "\"compiler_version\":\"%s\",\"sanitizer\":\"%s\"}\n",
        mode, profile, STATE_PROCESS_ID(), process_assertions,
        metrics->observations, metrics->elapsed_cycles,
        metrics->nonzero_guest_values, metrics->video_frames,
        metrics->video_bytes, metrics->nonzero_video_bytes,
        metrics->audio_frames, metrics->audio_samples,
        metrics->nonzero_audio_samples, metrics->payload_bytes, cpu_seconds,
        metrics->profile_id, metrics->configuration_id, media_identity,
        GLUEYNEO_SOURCE_REVISION, GLUEYNEO_SOURCE_CONTENT_ID,
        GLUEYNEO_CONFIGURATION, GLUEYNEO_COMPILER_ID,
        GLUEYNEO_COMPILER_VERSION, GLUEYNEO_SANITIZER);
}

int main(int argc, char **argv) {
    if (argc != 5 ||
        (strcmp(argv[1], "export") != 0 && strcmp(argv[1], "import") != 0) ||
        (strcmp(argv[2], "diagnostic") != 0 && strcmp(argv[2], "mvs") != 0)) {
        (void)fprintf(stderr,
                      "usage: sdk_state_process <export|import> "
                      "<diagnostic|mvs> <payload-path> <trace-path>\n");
        return 2;
    }
    const clock_t cpu_started = clock();
    UnityBegin("tests/sdk/state_process.c");
    SDK_CASE("sdk.state.process.fresh-process-continuation");
    process_metrics metrics;
    memset(&metrics, 0, sizeof(metrics));
    const int ok = strcmp(argv[1], "export") == 0
        ? export_process(argv[2], argv[3], argv[4], &metrics)
        : import_process(argv[2], argv[3], argv[4], &metrics);
    SDK_CHECK_TRUE("sdk.state.process.child-completes-observations", ok);
    const int failures = UnityEnd();
    sdk_test_result("sdk-state-process", failures, GLUEYNEO_SOURCE_REVISION,
                    GLUEYNEO_CONFIGURATION, GLUEYNEO_COMPILER_ID,
                    GLUEYNEO_COMPILER_VERSION);
    if (!ok || failures != 0) return 1;
    print_result(argv[1], argv[2], &metrics, cpu_started);
    return 0;
}
