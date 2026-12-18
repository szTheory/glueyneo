/* SPDX-License-Identifier: MIT */
/* Private ABI mirror of the pinned libfuturo public interface.
 *
 * This header is test-only: it is never installed and never linked by
 * production code. It restates the public type, constant and signature facts
 * of libfuturo@3986194fecd41c8e45f7cf0e6d9f2b618898d567 (installed header
 * include/libfuturo/libfuturo.h, 16264 bytes, SHA-256
 * f02dfea378c724a1ba752ec262604d2c937cb6140f155889e5314dcc18d4bc9c) under a
 * gn_lf_mirror_* / GN_LF_MIRROR_* namespace.
 *
 * The namespace exists because the installed provider header reproduces the
 * stock lf_* type names; declaring those same tags again in one translation
 * unit is a redefinition. Every comment here is original Glueyneo text; only
 * the interface facts are transcribed.
 *
 * This header must not include the provider header or any pin header, and the
 * provider header must not include this one. The drift test compares the two
 * independently authored artifacts at compile time. */
#ifndef GLUEYNEO_LIBFUTURO_ABI_MIRROR_H
#define GLUEYNEO_LIBFUTURO_ABI_MIRROR_H

#include <stddef.h>
#include <stdint.h>

/* Opaque per-instance handle. */
typedef struct gn_lf_mirror_lf_instance gn_lf_mirror_lf_instance;

/* Call result codes. */
typedef enum gn_lf_mirror_lf_status {
  GN_LF_MIRROR_LF_OK = 0,
  GN_LF_MIRROR_LF_INVALID_ARGUMENT = 1,
  GN_LF_MIRROR_LF_UNSUPPORTED = 2,
  GN_LF_MIRROR_LF_LIMIT_EXCEEDED = 3,
  GN_LF_MIRROR_LF_BUFFER_TOO_SMALL = 4,
  GN_LF_MIRROR_LF_RESOURCE_EXHAUSTED = 5
} gn_lf_mirror_lf_status;

/* Optional profile capabilities. */
typedef enum gn_lf_mirror_lf_capability {
  GN_LF_MIRROR_LF_CAP_LOGICAL_INPUT = 1,
  GN_LF_MIRROR_LF_CAP_BOUNDED_EXECUTION = 2,
  GN_LF_MIRROR_LF_CAP_SOFTWARE_VIDEO = 3,
  GN_LF_MIRROR_LF_CAP_AUDIO = 4,
  GN_LF_MIRROR_LF_CAP_IN_MEMORY_MEDIA_COPY = 5,
  GN_LF_MIRROR_LF_CAP_SNAPSHOT = 6,
  GN_LF_MIRROR_LF_CAP_HARDWARE_VIDEO = 7,
  GN_LF_MIRROR_LF_CAP_CONCURRENT_USE = 8
} gn_lf_mirror_lf_capability;

/* Unit in which completed guest work is reported. */
typedef enum gn_lf_mirror_lf_time_unit {
  GN_LF_MIRROR_LF_TIME_SYNTHETIC_STEP = 1,
  GN_LF_MIRROR_LF_TIME_FRAME = 2,
  GN_LF_MIRROR_LF_TIME_NES_HALF_MASTER_TICK = 3
} gn_lf_mirror_lf_time_unit;

/* When pending logical input is sampled. */
typedef enum gn_lf_mirror_lf_input_sampling {
  GN_LF_MIRROR_LF_INPUT_AT_ADVANCE_START = 1
} gn_lf_mirror_lf_input_sampling;

/* Pixel format of a produced video frame. */
typedef enum gn_lf_mirror_lf_video_format {
  GN_LF_MIRROR_LF_VIDEO_GRAY8 = 1,
  GN_LF_MIRROR_LF_VIDEO_RGB24 = 2,
  GN_LF_MIRROR_LF_VIDEO_INDEX8 = 3
} gn_lf_mirror_lf_video_format;

/* Sample encoding of produced audio. */
typedef enum gn_lf_mirror_lf_audio_encoding {
  GN_LF_MIRROR_LF_AUDIO_S16_NATIVE = 1
} gn_lf_mirror_lf_audio_encoding;

/* Channel layout of produced audio. */
typedef enum gn_lf_mirror_lf_audio_layout {
  GN_LF_MIRROR_LF_AUDIO_INTERLEAVED = 1
} gn_lf_mirror_lf_audio_layout;

/* Why an advance call stopped. */
typedef enum gn_lf_mirror_lf_stop_reason {
  GN_LF_MIRROR_LF_STOP_BUDGET_REACHED = 1,
  GN_LF_MIRROR_LF_STOP_REJECTED = 2,
  GN_LF_MIRROR_LF_STOP_CORE_HALTED = 3
} gn_lf_mirror_lf_stop_reason;

/* Host-supplied allocator callbacks. */
typedef void *(*gn_lf_mirror_lf_allocate_fn)(void *context, size_t bytes);
typedef void (*gn_lf_mirror_lf_deallocate_fn)(void *context, void *allocation);

/* Instance creation options. */
typedef struct gn_lf_mirror_lf_create_options {
  size_t struct_size;
  gn_lf_mirror_lf_allocate_fn allocate;
  gn_lf_mirror_lf_deallocate_fn deallocate;
  void *allocator_context;
} gn_lf_mirror_lf_create_options;

/* Console-switch input bits of the muhtari-ntsc-v1 profile. */
#define GN_LF_MIRROR_LF_MUHTARI_NTSC_V1_INPUT_CONSOLE_RESET UINT32_C(0x00010000)
#define GN_LF_MIRROR_LF_MUHTARI_NTSC_V1_INPUT_CONSOLE_SELECT UINT32_C(0x00020000)

/* Logical input state. */
typedef struct gn_lf_mirror_lf_input {
  size_t struct_size;
  uint32_t buttons;
} gn_lf_mirror_lf_input;

/* Content load request. */
typedef struct gn_lf_mirror_lf_load_request {
  size_t struct_size;
  const void *content_data;
  size_t content_size_bytes;
  const char *configuration_id;
} gn_lf_mirror_lf_load_request;

/* Content load result. */
typedef struct gn_lf_mirror_lf_load_result {
  size_t struct_size;
  uint32_t loaded;
  size_t content_size_bytes;
  const char *effective_configuration_id;
} gn_lf_mirror_lf_load_result;

/* Advance request with caller-owned output spans. */
typedef struct gn_lf_mirror_lf_run_request {
  size_t struct_size;
  uint32_t work_units;
  uint8_t *video_data;
  size_t video_capacity_bytes;
  size_t video_stride_bytes;
  int16_t *audio_data;
  size_t audio_capacity_samples;
} gn_lf_mirror_lf_run_request;

/* Advance result. */
typedef struct gn_lf_mirror_lf_run_result {
  size_t struct_size;
  uint32_t requested_units;
  uint32_t actual_units;
  uint32_t overshoot_units;
  uint32_t sampled_buttons;
  uint32_t video_valid;
  uint32_t audio_valid;
  uint64_t cumulative_units;
  uint32_t core_ticks_valid;
  uint64_t cumulative_core_ticks;
  gn_lf_mirror_lf_time_unit time_unit;
  gn_lf_mirror_lf_time_unit core_tick_time_unit;
  gn_lf_mirror_lf_stop_reason stop_reason;
  gn_lf_mirror_lf_video_format video_format;
  gn_lf_mirror_lf_audio_encoding audio_encoding;
  gn_lf_mirror_lf_audio_layout audio_layout;
  uint32_t video_width;
  uint32_t video_height;
  uint32_t audio_rate_numerator;
  uint32_t audio_rate_denominator;
  uint32_t audio_channels;
  size_t video_stride_bytes;
  size_t video_extent_bytes;
  size_t audio_produced_samples;
} gn_lf_mirror_lf_run_result;

/* Persistent-media description. */
typedef struct gn_lf_mirror_lf_media_info {
  size_t struct_size;
  const char *identity;
  size_t extent_bytes;
  uint64_t guest_generation;
} gn_lf_mirror_lf_media_info;

/* Profile description returned by the profile query. */
typedef struct gn_lf_mirror_lf_profile {
  size_t struct_size;
  const char *profile_id;
  const char *core_id;
  const char *build_id;
  uint32_t api_revision;
  uint32_t behavior_revision;
  uint32_t input_mask;
  uint32_t max_work_units;
  uint32_t max_guest_units;
  uint32_t atomic_quantum_units;
  uint32_t max_overshoot_units;
  gn_lf_mirror_lf_time_unit time_unit;
  gn_lf_mirror_lf_input_sampling input_sampling;
  gn_lf_mirror_lf_video_format video_format;
  gn_lf_mirror_lf_audio_encoding audio_encoding;
  gn_lf_mirror_lf_audio_layout audio_layout;
  uint32_t video_width;
  uint32_t video_height;
  uint32_t video_bytes_per_pixel;
  uint32_t audio_rate_numerator;
  uint32_t audio_rate_denominator;
  uint32_t audio_channels;
  size_t min_video_stride_bytes;
  size_t max_audio_samples_per_call;
  size_t media_extent_bytes;
  size_t max_content_bytes;
  const char *effective_configuration_id;
  uint32_t frame_rate_numerator;
  uint32_t frame_rate_denominator;
} gn_lf_mirror_lf_profile;

/* The twelve stock operations, restated with mirror types so the drift test
 * can compare each signature shape against the provider header. These are
 * declarations only; nothing here is implemented or linked. */
gn_lf_mirror_lf_status gn_lf_mirror_lf_get_profile(
    const char *profile_id, const char *configuration_id,
    gn_lf_mirror_lf_profile *out);
gn_lf_mirror_lf_status gn_lf_mirror_lf_get_capability(
    const char *profile_id, const char *configuration_id,
    gn_lf_mirror_lf_capability capability, uint32_t *supported);
gn_lf_mirror_lf_status gn_lf_mirror_lf_get_snapshot_size(
    gn_lf_mirror_lf_instance *instance, size_t *required_bytes);
gn_lf_mirror_lf_status gn_lf_mirror_lf_capture_snapshot(
    gn_lf_mirror_lf_instance *instance, uint8_t *destination,
    size_t capacity_bytes);
gn_lf_mirror_lf_status gn_lf_mirror_lf_restore_snapshot(
    gn_lf_mirror_lf_instance *instance, const uint8_t *source,
    size_t extent_bytes);
gn_lf_mirror_lf_status gn_lf_mirror_lf_create(
    const char *profile_id, const gn_lf_mirror_lf_create_options *options,
    gn_lf_mirror_lf_instance **out);
gn_lf_mirror_lf_status gn_lf_mirror_lf_destroy(
    gn_lf_mirror_lf_instance **owned);
gn_lf_mirror_lf_status gn_lf_mirror_lf_set_input(
    gn_lf_mirror_lf_instance *instance, const gn_lf_mirror_lf_input *input);
gn_lf_mirror_lf_status gn_lf_mirror_lf_load(
    gn_lf_mirror_lf_instance *instance,
    const gn_lf_mirror_lf_load_request *request,
    gn_lf_mirror_lf_load_result *out);
gn_lf_mirror_lf_status gn_lf_mirror_lf_advance(
    gn_lf_mirror_lf_instance *instance,
    const gn_lf_mirror_lf_run_request *request,
    gn_lf_mirror_lf_run_result *out);
gn_lf_mirror_lf_status gn_lf_mirror_lf_copy_media(
    gn_lf_mirror_lf_instance *instance, uint8_t *destination,
    size_t capacity_bytes, gn_lf_mirror_lf_media_info *out);
gn_lf_mirror_lf_status gn_lf_mirror_lf_import_media(
    gn_lf_mirror_lf_instance *instance, const char *identity,
    const uint8_t *source, size_t extent_bytes);

#endif /* GLUEYNEO_LIBFUTURO_ABI_MIRROR_H */
