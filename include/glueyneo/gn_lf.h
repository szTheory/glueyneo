/* SPDX-License-Identifier: MIT */
#ifndef GLUEYNEO_GN_LF_H
#define GLUEYNEO_GN_LF_H

#include <stddef.h>
#include <stdint.h>

/* Provider ABI identity. The libfuturo provider is versioned separately from
 * the native glueyneo ABI, so the two version numbers never share a value
 * space. The installed provider library carries its own SOVERSION, added with
 * the library target in a later phase. */
#define GN_LF_ABI_VERSION UINT32_C(1)
#define GN_LF_ABI_VERSION_MAJOR UINT32_C(1)
#define GN_LF_ABI_VERSION_MINOR UINT32_C(0)

#if defined(_WIN32) && defined(GLUEYNEO_LF_SHARED)
#  if defined(GLUEYNEO_LF_BUILDING)
#    define GN_LF_API __declspec(dllexport)
#  else
#    define GN_LF_API __declspec(dllimport)
#  endif
#elif defined(__GNUC__) || defined(__clang__)
#  define GN_LF_API __attribute__((visibility("default")))
#else
#  define GN_LF_API
#endif

#ifdef __cplusplus
extern "C" {
#endif

/* The stock records below restate the public libfuturo interface facts at the
 * pinned revision. A consumer that already included libfuturo.h keeps its
 * declarations; when both headers are used, include libfuturo.h first. This
 * header is installed; the provider implementation is not part of the native
 * glueyneo library. */
#ifndef LIBFUTURO_LIBFUTURO_H

typedef struct lf_instance lf_instance;

typedef enum lf_status {
  LF_OK = 0,
  LF_INVALID_ARGUMENT = 1,
  LF_UNSUPPORTED = 2,
  LF_LIMIT_EXCEEDED = 3,
  LF_BUFFER_TOO_SMALL = 4,
  LF_RESOURCE_EXHAUSTED = 5
} lf_status;

typedef enum lf_time_unit {
  LF_TIME_SYNTHETIC_STEP = 1,
  LF_TIME_FRAME = 2,
  LF_TIME_NES_HALF_MASTER_TICK = 3
} lf_time_unit;

typedef enum lf_input_sampling {
  LF_INPUT_AT_ADVANCE_START = 1
} lf_input_sampling;

typedef enum lf_video_format {
  LF_VIDEO_GRAY8 = 1,
  LF_VIDEO_RGB24 = 2,
  LF_VIDEO_INDEX8 = 3
} lf_video_format;

typedef enum lf_audio_encoding {
  LF_AUDIO_S16_NATIVE = 1
} lf_audio_encoding;

typedef enum lf_audio_layout {
  LF_AUDIO_INTERLEAVED = 1
} lf_audio_layout;

typedef struct lf_profile {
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
  lf_time_unit time_unit;
  lf_input_sampling input_sampling;
  lf_video_format video_format;
  lf_audio_encoding audio_encoding;
  lf_audio_layout audio_layout;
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
} lf_profile;

#endif /* LIBFUTURO_LIBFUTURO_H */

/* Stock mapping, namespaced so the provider never exports a bare lf_* symbol.
 * The remaining stock mappings and the extension surface arrive with the
 * completed contract. */
GN_LF_API lf_status gn_lf_get_profile(const char *profile_id,
                                      const char *configuration_id,
                                      lf_profile *out);

#ifdef __cplusplus
}
#endif
#endif /* GLUEYNEO_GN_LF_H */
