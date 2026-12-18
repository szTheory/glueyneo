/* SPDX-License-Identifier: MIT */
#ifndef GLUEYNEO_GN_LF_H
#define GLUEYNEO_GN_LF_H

#include <stddef.h>
#include <stdint.h>

/* Provider ABI identity. The libfuturo provider is versioned separately from
 * the native glueyneo ABI, so the two version numbers never share a value
 * space. This header starts the provider at ABI version 1; the installed
 * provider library carries its own SOVERSION 1, added with the library target
 * in a later phase. */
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
 * declarations; when both headers are used, include libfuturo.h first. The
 * reverse order is unsupported. This header is installed; the private ABI
 * mirror used by the tests is not.
 *
 * The provider exports only the namespaced gn_lf_* entry points below. It
 * never exports a bare lf_* symbol. */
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

typedef enum lf_capability {
  LF_CAP_LOGICAL_INPUT = 1,
  LF_CAP_BOUNDED_EXECUTION = 2,
  LF_CAP_SOFTWARE_VIDEO = 3,
  LF_CAP_AUDIO = 4,
  LF_CAP_IN_MEMORY_MEDIA_COPY = 5,
  LF_CAP_SNAPSHOT = 6,
  LF_CAP_HARDWARE_VIDEO = 7,
  LF_CAP_CONCURRENT_USE = 8
} lf_capability;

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

typedef enum lf_stop_reason {
  LF_STOP_BUDGET_REACHED = 1,
  LF_STOP_REJECTED = 2,
  LF_STOP_CORE_HALTED = 3
} lf_stop_reason;

typedef void *(*lf_allocate_fn)(void *context, size_t bytes);
typedef void (*lf_deallocate_fn)(void *context, void *allocation);

typedef struct lf_create_options {
  size_t struct_size;
  lf_allocate_fn allocate;
  lf_deallocate_fn deallocate;
  void *allocator_context;
} lf_create_options;

#define LF_MUHTARI_NTSC_V1_INPUT_CONSOLE_RESET UINT32_C(0x00010000)
#define LF_MUHTARI_NTSC_V1_INPUT_CONSOLE_SELECT UINT32_C(0x00020000)

typedef struct lf_input {
  size_t struct_size;
  uint32_t buttons;
} lf_input;

typedef struct lf_load_request {
  size_t struct_size;
  const void *content_data;
  size_t content_size_bytes;
  const char *configuration_id;
} lf_load_request;

typedef struct lf_load_result {
  size_t struct_size;
  uint32_t loaded;
  size_t content_size_bytes;
  const char *effective_configuration_id;
} lf_load_result;

typedef struct lf_run_request {
  size_t struct_size;
  uint32_t work_units;
  uint8_t *video_data;
  size_t video_capacity_bytes;
  size_t video_stride_bytes;
  int16_t *audio_data;
  size_t audio_capacity_samples;
} lf_run_request;

typedef struct lf_run_result {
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
  lf_time_unit time_unit;
  lf_time_unit core_tick_time_unit;
  lf_stop_reason stop_reason;
  lf_video_format video_format;
  lf_audio_encoding audio_encoding;
  lf_audio_layout audio_layout;
  uint32_t video_width;
  uint32_t video_height;
  uint32_t audio_rate_numerator;
  uint32_t audio_rate_denominator;
  uint32_t audio_channels;
  size_t video_stride_bytes;
  size_t video_extent_bytes;
  size_t audio_produced_samples;
} lf_run_result;

typedef struct lf_media_info {
  size_t struct_size;
  const char *identity;
  size_t extent_bytes;
  uint64_t guest_generation;
} lf_media_info;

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

/* The twelve stock mappings. Each takes the stock record types and returns a
 * stock lf_status. The provider owns all state behind the opaque instance. */
GN_LF_API lf_status gn_lf_get_profile(const char *profile_id,
                                      const char *configuration_id,
                                      lf_profile *out);
GN_LF_API lf_status gn_lf_get_capability(const char *profile_id,
                                         const char *configuration_id,
                                         lf_capability capability,
                                         uint32_t *supported);
GN_LF_API lf_status gn_lf_get_snapshot_size(lf_instance *instance,
                                            size_t *required_bytes);
GN_LF_API lf_status gn_lf_capture_snapshot(lf_instance *instance,
                                           uint8_t *destination,
                                           size_t capacity_bytes);
GN_LF_API lf_status gn_lf_restore_snapshot(lf_instance *instance,
                                           const uint8_t *source,
                                           size_t extent_bytes);
GN_LF_API lf_status gn_lf_create(const char *profile_id,
                                 const lf_create_options *options,
                                 lf_instance **out);
GN_LF_API lf_status gn_lf_destroy(lf_instance **owned);
GN_LF_API lf_status gn_lf_set_input(lf_instance *instance,
                                    const lf_input *input);
GN_LF_API lf_status gn_lf_load(lf_instance *instance,
                               const lf_load_request *request,
                               lf_load_result *out);
GN_LF_API lf_status gn_lf_advance(lf_instance *instance,
                                  const lf_run_request *request,
                                  lf_run_result *out);
GN_LF_API lf_status gn_lf_copy_media(lf_instance *instance,
                                     uint8_t *destination,
                                     size_t capacity_bytes,
                                     lf_media_info *out);
GN_LF_API lf_status gn_lf_import_media(lf_instance *instance,
                                       const char *identity,
                                       const uint8_t *source,
                                       size_t extent_bytes);

/* Extension points. The reserved enum names every requested extension; the
 * versioned query reports whether a given id is supported and at what version.
 * A provider may support an extension without adding a symbol for it. */
typedef enum gn_lf_extension_id {
  GN_LF_EXTENSION_BIOS_MULTI_SPAN_LOAD = 1,
  GN_LF_EXTENSION_MULTI_REGION_MEDIA = 2,
  GN_LF_EXTENSION_INPUT_PORTS = 3,
  GN_LF_EXTENSION_MVS_CADENCE = 4,
  GN_LF_EXTENSION_XRGB8888 = 5,
  GN_LF_EXTENSION_SAVE_TOPOLOGY = 6,
  GN_LF_EXTENSION_ERROR_DETAIL = 7,
  GN_LF_EXTENSION_LIFECYCLE_POLICY = 8
} gn_lf_extension_id;

typedef struct gn_lf_extension_info {
  uint32_t struct_size;
  uint32_t extension_id;
  uint32_t version;
  uint32_t supported;
} gn_lf_extension_info;

GN_LF_API lf_status gn_lf_extension_query(uint32_t extension_id,
                                          gn_lf_extension_info *out,
                                          size_t out_size);

/* Provider-side values requested from libfuturo by the extension proposal.
 * They are declared here so adapter and host code can name them before the
 * upstream header carries them. */
#define GN_LF_VIDEO_XRGB8888 UINT32_C(4)
#define GN_LF_TIME_MVS_MASTER_TICK UINT32_C(4)

/* Region roles used by multi-span and multi-region loads. The values match the
 * native MVS region roles one-for-one. */
typedef enum gn_lf_region_role {
  GN_LF_REGION_BIOS = 1,
  GN_LF_REGION_PROGRAM = 2,
  GN_LF_REGION_FIXED = 3,
  GN_LF_REGION_AUDIO_PROGRAM = 4,
  GN_LF_REGION_SAMPLES = 5,
  GN_LF_REGION_SPRITES = 6,
  GN_LF_REGION_AUDIO_BIOS = 7,
  GN_LF_REGION_Y_ZOOM = 8
} gn_lf_region_role;

typedef struct gn_lf_load_span {
  size_t struct_size;
  gn_lf_region_role role;
  const void *data;
  size_t size_bytes;
} gn_lf_load_span;

typedef struct gn_lf_load_request_v2 {
  size_t struct_size;
  const gn_lf_load_span *spans;
  uint32_t span_count;
  const char *configuration_id;
} gn_lf_load_request_v2;

typedef enum gn_lf_input_port_id {
  GN_LF_INPUT_PORT_P1 = 1,
  GN_LF_INPUT_PORT_P2 = 2
} gn_lf_input_port_id;

typedef struct gn_lf_input_port_state {
  size_t struct_size;
  gn_lf_input_port_id port;
  uint32_t buttons;
  uint32_t button_mask;
} gn_lf_input_port_state;

typedef struct gn_lf_input_v2 {
  size_t struct_size;
  const gn_lf_input_port_state *ports;
  uint32_t port_count;
} gn_lf_input_v2;

typedef enum gn_lf_save_mode {
  GN_LF_SAVE_HISTORICAL = 1,
  GN_LF_SAVE_PRESERVE_CURRENT = 2
} gn_lf_save_mode;

/* The save records below reproduce the native compatibility and save-scope
 * layouts field-for-field so a host can move identity and receipt data between
 * the provider and the native save API without reinterpretation. */
typedef struct gn_lf_snapshot_info {
  uint32_t size;
  uint32_t format_id;
  uint32_t replay_id;
  uint32_t durable_save_id;
  uint32_t public_abi_id;
  uint32_t profile_id;
  uint32_t configuration_id;
  uint8_t media_identity_sha256[32];
} gn_lf_snapshot_info;

typedef struct gn_lf_save_scope {
  uint32_t size;
  uint32_t reserved;
  uint8_t scope[16];
} gn_lf_save_scope;

typedef struct gn_lf_save_receipt {
  uint32_t size;
  uint32_t reserved;
  uint8_t scope[16];
  uint64_t load_generation;
  uint64_t restore_branch;
  uint64_t mutation_sequence;
  uint64_t export_sequence;
} gn_lf_save_receipt;

typedef struct gn_lf_error_detail {
  uint32_t struct_size;
  uint32_t operation;
  lf_status status;
  uint32_t reason;
  uint32_t field;
  uint32_t offset;
} gn_lf_error_detail;

typedef enum gn_lf_lifecycle_policy {
  GN_LF_LIFECYCLE_REQUIRE_RESOLVED = 1,
  GN_LF_LIFECYCLE_ALLOW_DISCARD = 2
} gn_lf_lifecycle_policy;

typedef struct gn_lf_lifecycle_result {
  uint32_t struct_size;
  uint32_t discarded_pending;
} gn_lf_lifecycle_result;

/* Explicit extension calls. Only the operations that cannot be expressed as a
 * stock record plus the reserved id get a dedicated symbol. */
GN_LF_API lf_status gn_lf_load_multi(lf_instance *instance,
                                     const gn_lf_load_request_v2 *request,
                                     lf_load_result *out,
                                     gn_lf_error_detail *detail,
                                     size_t detail_size);
GN_LF_API lf_status gn_lf_save_export_v1(lf_instance *instance,
                                         void *destination,
                                         size_t capacity_bytes,
                                         size_t *extent_bytes,
                                         gn_lf_save_receipt *receipt,
                                         size_t receipt_size,
                                         gn_lf_error_detail *detail,
                                         size_t detail_size);
GN_LF_API lf_status gn_lf_save_import_baseline_v1(lf_instance *instance,
                                                  const void *source,
                                                  size_t extent_bytes,
                                                  gn_lf_error_detail *detail,
                                                  size_t detail_size);
GN_LF_API lf_status gn_lf_save_ack_v1(lf_instance *instance,
                                      const gn_lf_save_receipt *receipt,
                                      size_t receipt_size,
                                      gn_lf_error_detail *detail,
                                      size_t detail_size);
/* Checked lifecycle calls. `host_work_resolved` is an attestation, not a
 * bit-flag set: both policies require 1, and 0 is refused with
 * GN_MVS_SAVE_REASON_HOST_WORK_PENDING. No other value is defined. */
GN_LF_API lf_status gn_lf_destroy_checked_v1(lf_instance **owned,
                                             gn_lf_lifecycle_policy policy,
                                             uint32_t host_work_resolved,
                                             gn_lf_lifecycle_result *out,
                                             size_t out_size,
                                             gn_lf_error_detail *detail,
                                             size_t detail_size);
GN_LF_API lf_status gn_lf_unload_checked_v1(lf_instance *instance,
                                            gn_lf_lifecycle_policy policy,
                                            uint32_t host_work_resolved,
                                            gn_lf_lifecycle_result *out,
                                            size_t out_size,
                                            gn_lf_error_detail *detail,
                                            size_t detail_size);

#ifdef __cplusplus
}
#endif
#endif /* GLUEYNEO_GN_LF_H */
