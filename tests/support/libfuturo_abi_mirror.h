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

/* Call result codes. */
typedef enum gn_lf_mirror_lf_status {
  GN_LF_MIRROR_LF_OK = 0,
  GN_LF_MIRROR_LF_INVALID_ARGUMENT = 1,
  GN_LF_MIRROR_LF_UNSUPPORTED = 2,
  GN_LF_MIRROR_LF_LIMIT_EXCEEDED = 3,
  GN_LF_MIRROR_LF_BUFFER_TOO_SMALL = 4,
  GN_LF_MIRROR_LF_RESOURCE_EXHAUSTED = 5
} gn_lf_mirror_lf_status;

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

/* Profile description returned by the profile query. Field order and types
 * follow the pin exactly; the drift test binds them to the provider header. */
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

#endif /* GLUEYNEO_LIBFUTURO_ABI_MIRROR_H */
