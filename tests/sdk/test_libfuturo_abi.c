/* SPDX-License-Identifier: MIT */
/* Always-on compile-time drift test for the pinned libfuturo ABI.
 *
 * One translation unit includes three independently authored artifacts: the
 * installed provider header, the private namespaced mirror, and the committed
 * expectations table. Every measured pin fact is asserted three ways:
 *
 *   mirror    <-> table
 *   provider  <-> table
 *   provider  <-> mirror
 *
 * None of the three artifacts includes or generates another, so a change to
 * any one of them fails at least one assertion. The test is compile-time only;
 * main never references an implementation, so nothing needs to link. */
#include <stddef.h>
#include <stdint.h>

#include "glueyneo/gn_lf.h"
#include "libfuturo_abi_mirror.h"
#include "libfuturo_abi_expectations.h"

/* Size and alignment of one record, checked against the table and across the
 * two namespaces. */
#define GN_LF_ASSERT_STRUCT(MIRROR, STOCK, SIZE, ALIGN)                     \
  _Static_assert(sizeof(MIRROR) == (SIZE),                                  \
                 #MIRROR " size differs from the expectations table");      \
  _Static_assert(sizeof(STOCK) == (SIZE),                                   \
                 #STOCK " size differs from the expectations table");       \
  _Static_assert(sizeof(STOCK) == sizeof(MIRROR),                           \
                 #STOCK " size differs from the mirror");                   \
  _Static_assert(_Alignof(MIRROR) == (ALIGN),                               \
                 #MIRROR " alignment differs from the expectations table"); \
  _Static_assert(_Alignof(STOCK) == (ALIGN),                                \
                 #STOCK " alignment differs from the expectations table");  \
  _Static_assert(_Alignof(STOCK) == _Alignof(MIRROR),                       \
                 #STOCK " alignment differs from the mirror")

/* Offset and width of one field, checked against the table and across the two
 * namespaces. The sizeof operands are unevaluated. */
#define GN_LF_ASSERT_FIELD(MIRROR, STOCK, FIELD, OFFSET, BYTES)              \
  _Static_assert(offsetof(MIRROR, FIELD) == (OFFSET),                        \
                 #MIRROR "." #FIELD " offset differs from the table");       \
  _Static_assert(offsetof(STOCK, FIELD) == (OFFSET),                         \
                 #STOCK "." #FIELD " offset differs from the table");        \
  _Static_assert(offsetof(STOCK, FIELD) == offsetof(MIRROR, FIELD),          \
                 #STOCK "." #FIELD " offset differs from the mirror");       \
  _Static_assert(sizeof(((MIRROR *)0)->FIELD) == (BYTES),                    \
                 #MIRROR "." #FIELD " width differs from the table");        \
  _Static_assert(sizeof(((STOCK *)0)->FIELD) == (BYTES),                     \
                 #STOCK "." #FIELD " width differs from the table");         \
  _Static_assert(sizeof(((STOCK *)0)->FIELD) ==                              \
                     sizeof(((MIRROR *)0)->FIELD),                           \
                 #STOCK "." #FIELD " width differs from the mirror")

/* One enumerator value, checked against the table and across the two
 * namespaces. The int casts compare values, not enumeration types. */
#define GN_LF_ASSERT_ENUM(MIRROR, STOCK, VALUE)                             \
  _Static_assert((int)(MIRROR) == (VALUE),                                  \
                 #MIRROR " value differs from the expectations table");     \
  _Static_assert((int)(STOCK) == (VALUE),                                   \
                 #STOCK " value differs from the expectations table");      \
  _Static_assert((int)(STOCK) == (int)(MIRROR),                             \
                 #STOCK " value differs from the mirror")

/* Storage size of one enumeration type. */
#define GN_LF_ASSERT_ENUM_SIZE(MIRROR, STOCK, BYTES)                        \
  _Static_assert(sizeof(MIRROR) == (BYTES),                                 \
                 #MIRROR " size differs from the expectations table");      \
  _Static_assert(sizeof(STOCK) == (BYTES),                                  \
                 #STOCK " size differs from the expectations table");       \
  _Static_assert(sizeof(STOCK) == sizeof(MIRROR),                           \
                 #STOCK " size differs from the mirror")

/* Function signature shape, checked against the table for both namespaces.
 * The controlling expression is unevaluated, so no implementation is
 * referenced. */
#define GN_LF_ASSERT_SIGNATURE(STOCK_FN, STOCK_SHAPE, MIRROR_FN, MIRROR_SHAPE) \
  _Static_assert(_Generic(&STOCK_FN, STOCK_SHAPE: 1, default: 0),              \
                 #STOCK_FN " signature differs from the table");              \
  _Static_assert(_Generic(&MIRROR_FN, MIRROR_SHAPE: 1, default: 0),            \
                 #MIRROR_FN " signature differs from the table")

/* -------------------------------------------------------------------------
 * Record layout.
 * ------------------------------------------------------------------------- */

GN_LF_ASSERT_STRUCT(gn_lf_mirror_lf_create_options, lf_create_options,
                    GN_LF_EXPECT_LF_CREATE_OPTIONS_SIZE,
                    GN_LF_EXPECT_LF_CREATE_OPTIONS_ALIGN);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_create_options, lf_create_options,
                   struct_size,
                   GN_LF_EXPECT_LF_CREATE_OPTIONS_STRUCT_SIZE_OFFSET,
                   GN_LF_EXPECT_LF_CREATE_OPTIONS_STRUCT_SIZE_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_create_options, lf_create_options, allocate,
                   GN_LF_EXPECT_LF_CREATE_OPTIONS_ALLOCATE_OFFSET,
                   GN_LF_EXPECT_LF_CREATE_OPTIONS_ALLOCATE_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_create_options, lf_create_options,
                   deallocate,
                   GN_LF_EXPECT_LF_CREATE_OPTIONS_DEALLOCATE_OFFSET,
                   GN_LF_EXPECT_LF_CREATE_OPTIONS_DEALLOCATE_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_create_options, lf_create_options,
                   allocator_context,
                   GN_LF_EXPECT_LF_CREATE_OPTIONS_ALLOCATOR_CONTEXT_OFFSET,
                   GN_LF_EXPECT_LF_CREATE_OPTIONS_ALLOCATOR_CONTEXT_BYTES);

GN_LF_ASSERT_STRUCT(gn_lf_mirror_lf_input, lf_input,
                    GN_LF_EXPECT_LF_INPUT_SIZE,
                    GN_LF_EXPECT_LF_INPUT_ALIGN);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_input, lf_input, struct_size,
                   GN_LF_EXPECT_LF_INPUT_STRUCT_SIZE_OFFSET,
                   GN_LF_EXPECT_LF_INPUT_STRUCT_SIZE_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_input, lf_input, buttons,
                   GN_LF_EXPECT_LF_INPUT_BUTTONS_OFFSET,
                   GN_LF_EXPECT_LF_INPUT_BUTTONS_BYTES);

GN_LF_ASSERT_STRUCT(gn_lf_mirror_lf_load_request, lf_load_request,
                    GN_LF_EXPECT_LF_LOAD_REQUEST_SIZE,
                    GN_LF_EXPECT_LF_LOAD_REQUEST_ALIGN);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_load_request, lf_load_request, struct_size,
                   GN_LF_EXPECT_LF_LOAD_REQUEST_STRUCT_SIZE_OFFSET,
                   GN_LF_EXPECT_LF_LOAD_REQUEST_STRUCT_SIZE_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_load_request, lf_load_request, content_data,
                   GN_LF_EXPECT_LF_LOAD_REQUEST_CONTENT_DATA_OFFSET,
                   GN_LF_EXPECT_LF_LOAD_REQUEST_CONTENT_DATA_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_load_request, lf_load_request,
                   content_size_bytes,
                   GN_LF_EXPECT_LF_LOAD_REQUEST_CONTENT_SIZE_BYTES_OFFSET,
                   GN_LF_EXPECT_LF_LOAD_REQUEST_CONTENT_SIZE_BYTES_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_load_request, lf_load_request,
                   configuration_id,
                   GN_LF_EXPECT_LF_LOAD_REQUEST_CONFIGURATION_ID_OFFSET,
                   GN_LF_EXPECT_LF_LOAD_REQUEST_CONFIGURATION_ID_BYTES);

GN_LF_ASSERT_STRUCT(gn_lf_mirror_lf_load_result, lf_load_result,
                    GN_LF_EXPECT_LF_LOAD_RESULT_SIZE,
                    GN_LF_EXPECT_LF_LOAD_RESULT_ALIGN);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_load_result, lf_load_result, struct_size,
                   GN_LF_EXPECT_LF_LOAD_RESULT_STRUCT_SIZE_OFFSET,
                   GN_LF_EXPECT_LF_LOAD_RESULT_STRUCT_SIZE_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_load_result, lf_load_result, loaded,
                   GN_LF_EXPECT_LF_LOAD_RESULT_LOADED_OFFSET,
                   GN_LF_EXPECT_LF_LOAD_RESULT_LOADED_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_load_result, lf_load_result,
                   content_size_bytes,
                   GN_LF_EXPECT_LF_LOAD_RESULT_CONTENT_SIZE_BYTES_OFFSET,
                   GN_LF_EXPECT_LF_LOAD_RESULT_CONTENT_SIZE_BYTES_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_load_result, lf_load_result,
                   effective_configuration_id,
                   GN_LF_EXPECT_LF_LOAD_RESULT_EFFECTIVE_CONFIGURATION_ID_OFFSET,
                   GN_LF_EXPECT_LF_LOAD_RESULT_EFFECTIVE_CONFIGURATION_ID_BYTES);

GN_LF_ASSERT_STRUCT(gn_lf_mirror_lf_run_request, lf_run_request,
                    GN_LF_EXPECT_LF_RUN_REQUEST_SIZE,
                    GN_LF_EXPECT_LF_RUN_REQUEST_ALIGN);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_run_request, lf_run_request, struct_size,
                   GN_LF_EXPECT_LF_RUN_REQUEST_STRUCT_SIZE_OFFSET,
                   GN_LF_EXPECT_LF_RUN_REQUEST_STRUCT_SIZE_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_run_request, lf_run_request, work_units,
                   GN_LF_EXPECT_LF_RUN_REQUEST_WORK_UNITS_OFFSET,
                   GN_LF_EXPECT_LF_RUN_REQUEST_WORK_UNITS_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_run_request, lf_run_request, video_data,
                   GN_LF_EXPECT_LF_RUN_REQUEST_VIDEO_DATA_OFFSET,
                   GN_LF_EXPECT_LF_RUN_REQUEST_VIDEO_DATA_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_run_request, lf_run_request,
                   video_capacity_bytes,
                   GN_LF_EXPECT_LF_RUN_REQUEST_VIDEO_CAPACITY_BYTES_OFFSET,
                   GN_LF_EXPECT_LF_RUN_REQUEST_VIDEO_CAPACITY_BYTES_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_run_request, lf_run_request,
                   video_stride_bytes,
                   GN_LF_EXPECT_LF_RUN_REQUEST_VIDEO_STRIDE_BYTES_OFFSET,
                   GN_LF_EXPECT_LF_RUN_REQUEST_VIDEO_STRIDE_BYTES_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_run_request, lf_run_request, audio_data,
                   GN_LF_EXPECT_LF_RUN_REQUEST_AUDIO_DATA_OFFSET,
                   GN_LF_EXPECT_LF_RUN_REQUEST_AUDIO_DATA_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_run_request, lf_run_request,
                   audio_capacity_samples,
                   GN_LF_EXPECT_LF_RUN_REQUEST_AUDIO_CAPACITY_SAMPLES_OFFSET,
                   GN_LF_EXPECT_LF_RUN_REQUEST_AUDIO_CAPACITY_SAMPLES_BYTES);

GN_LF_ASSERT_STRUCT(gn_lf_mirror_lf_run_result, lf_run_result,
                    GN_LF_EXPECT_LF_RUN_RESULT_SIZE,
                    GN_LF_EXPECT_LF_RUN_RESULT_ALIGN);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_run_result, lf_run_result, struct_size,
                   GN_LF_EXPECT_LF_RUN_RESULT_STRUCT_SIZE_OFFSET,
                   GN_LF_EXPECT_LF_RUN_RESULT_STRUCT_SIZE_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_run_result, lf_run_result, requested_units,
                   GN_LF_EXPECT_LF_RUN_RESULT_REQUESTED_UNITS_OFFSET,
                   GN_LF_EXPECT_LF_RUN_RESULT_REQUESTED_UNITS_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_run_result, lf_run_result, actual_units,
                   GN_LF_EXPECT_LF_RUN_RESULT_ACTUAL_UNITS_OFFSET,
                   GN_LF_EXPECT_LF_RUN_RESULT_ACTUAL_UNITS_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_run_result, lf_run_result, overshoot_units,
                   GN_LF_EXPECT_LF_RUN_RESULT_OVERSHOOT_UNITS_OFFSET,
                   GN_LF_EXPECT_LF_RUN_RESULT_OVERSHOOT_UNITS_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_run_result, lf_run_result, sampled_buttons,
                   GN_LF_EXPECT_LF_RUN_RESULT_SAMPLED_BUTTONS_OFFSET,
                   GN_LF_EXPECT_LF_RUN_RESULT_SAMPLED_BUTTONS_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_run_result, lf_run_result, video_valid,
                   GN_LF_EXPECT_LF_RUN_RESULT_VIDEO_VALID_OFFSET,
                   GN_LF_EXPECT_LF_RUN_RESULT_VIDEO_VALID_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_run_result, lf_run_result, audio_valid,
                   GN_LF_EXPECT_LF_RUN_RESULT_AUDIO_VALID_OFFSET,
                   GN_LF_EXPECT_LF_RUN_RESULT_AUDIO_VALID_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_run_result, lf_run_result,
                   cumulative_units,
                   GN_LF_EXPECT_LF_RUN_RESULT_CUMULATIVE_UNITS_OFFSET,
                   GN_LF_EXPECT_LF_RUN_RESULT_CUMULATIVE_UNITS_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_run_result, lf_run_result, core_ticks_valid,
                   GN_LF_EXPECT_LF_RUN_RESULT_CORE_TICKS_VALID_OFFSET,
                   GN_LF_EXPECT_LF_RUN_RESULT_CORE_TICKS_VALID_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_run_result, lf_run_result,
                   cumulative_core_ticks,
                   GN_LF_EXPECT_LF_RUN_RESULT_CUMULATIVE_CORE_TICKS_OFFSET,
                   GN_LF_EXPECT_LF_RUN_RESULT_CUMULATIVE_CORE_TICKS_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_run_result, lf_run_result, time_unit,
                   GN_LF_EXPECT_LF_RUN_RESULT_TIME_UNIT_OFFSET,
                   GN_LF_EXPECT_LF_RUN_RESULT_TIME_UNIT_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_run_result, lf_run_result,
                   core_tick_time_unit,
                   GN_LF_EXPECT_LF_RUN_RESULT_CORE_TICK_TIME_UNIT_OFFSET,
                   GN_LF_EXPECT_LF_RUN_RESULT_CORE_TICK_TIME_UNIT_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_run_result, lf_run_result, stop_reason,
                   GN_LF_EXPECT_LF_RUN_RESULT_STOP_REASON_OFFSET,
                   GN_LF_EXPECT_LF_RUN_RESULT_STOP_REASON_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_run_result, lf_run_result, video_format,
                   GN_LF_EXPECT_LF_RUN_RESULT_VIDEO_FORMAT_OFFSET,
                   GN_LF_EXPECT_LF_RUN_RESULT_VIDEO_FORMAT_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_run_result, lf_run_result, audio_encoding,
                   GN_LF_EXPECT_LF_RUN_RESULT_AUDIO_ENCODING_OFFSET,
                   GN_LF_EXPECT_LF_RUN_RESULT_AUDIO_ENCODING_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_run_result, lf_run_result, audio_layout,
                   GN_LF_EXPECT_LF_RUN_RESULT_AUDIO_LAYOUT_OFFSET,
                   GN_LF_EXPECT_LF_RUN_RESULT_AUDIO_LAYOUT_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_run_result, lf_run_result, video_width,
                   GN_LF_EXPECT_LF_RUN_RESULT_VIDEO_WIDTH_OFFSET,
                   GN_LF_EXPECT_LF_RUN_RESULT_VIDEO_WIDTH_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_run_result, lf_run_result, video_height,
                   GN_LF_EXPECT_LF_RUN_RESULT_VIDEO_HEIGHT_OFFSET,
                   GN_LF_EXPECT_LF_RUN_RESULT_VIDEO_HEIGHT_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_run_result, lf_run_result,
                   audio_rate_numerator,
                   GN_LF_EXPECT_LF_RUN_RESULT_AUDIO_RATE_NUMERATOR_OFFSET,
                   GN_LF_EXPECT_LF_RUN_RESULT_AUDIO_RATE_NUMERATOR_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_run_result, lf_run_result,
                   audio_rate_denominator,
                   GN_LF_EXPECT_LF_RUN_RESULT_AUDIO_RATE_DENOMINATOR_OFFSET,
                   GN_LF_EXPECT_LF_RUN_RESULT_AUDIO_RATE_DENOMINATOR_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_run_result, lf_run_result, audio_channels,
                   GN_LF_EXPECT_LF_RUN_RESULT_AUDIO_CHANNELS_OFFSET,
                   GN_LF_EXPECT_LF_RUN_RESULT_AUDIO_CHANNELS_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_run_result, lf_run_result,
                   video_stride_bytes,
                   GN_LF_EXPECT_LF_RUN_RESULT_VIDEO_STRIDE_BYTES_OFFSET,
                   GN_LF_EXPECT_LF_RUN_RESULT_VIDEO_STRIDE_BYTES_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_run_result, lf_run_result,
                   video_extent_bytes,
                   GN_LF_EXPECT_LF_RUN_RESULT_VIDEO_EXTENT_BYTES_OFFSET,
                   GN_LF_EXPECT_LF_RUN_RESULT_VIDEO_EXTENT_BYTES_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_run_result, lf_run_result,
                   audio_produced_samples,
                   GN_LF_EXPECT_LF_RUN_RESULT_AUDIO_PRODUCED_SAMPLES_OFFSET,
                   GN_LF_EXPECT_LF_RUN_RESULT_AUDIO_PRODUCED_SAMPLES_BYTES);

GN_LF_ASSERT_STRUCT(gn_lf_mirror_lf_media_info, lf_media_info,
                    GN_LF_EXPECT_LF_MEDIA_INFO_SIZE,
                    GN_LF_EXPECT_LF_MEDIA_INFO_ALIGN);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_media_info, lf_media_info, struct_size,
                   GN_LF_EXPECT_LF_MEDIA_INFO_STRUCT_SIZE_OFFSET,
                   GN_LF_EXPECT_LF_MEDIA_INFO_STRUCT_SIZE_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_media_info, lf_media_info, identity,
                   GN_LF_EXPECT_LF_MEDIA_INFO_IDENTITY_OFFSET,
                   GN_LF_EXPECT_LF_MEDIA_INFO_IDENTITY_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_media_info, lf_media_info, extent_bytes,
                   GN_LF_EXPECT_LF_MEDIA_INFO_EXTENT_BYTES_OFFSET,
                   GN_LF_EXPECT_LF_MEDIA_INFO_EXTENT_BYTES_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_media_info, lf_media_info, guest_generation,
                   GN_LF_EXPECT_LF_MEDIA_INFO_GUEST_GENERATION_OFFSET,
                   GN_LF_EXPECT_LF_MEDIA_INFO_GUEST_GENERATION_BYTES);

GN_LF_ASSERT_STRUCT(gn_lf_mirror_lf_profile, lf_profile,
                    GN_LF_EXPECT_LF_PROFILE_SIZE,
                    GN_LF_EXPECT_LF_PROFILE_ALIGN);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_profile, lf_profile, struct_size,
                   GN_LF_EXPECT_LF_PROFILE_STRUCT_SIZE_OFFSET,
                   GN_LF_EXPECT_LF_PROFILE_STRUCT_SIZE_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_profile, lf_profile, profile_id,
                   GN_LF_EXPECT_LF_PROFILE_PROFILE_ID_OFFSET,
                   GN_LF_EXPECT_LF_PROFILE_PROFILE_ID_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_profile, lf_profile, core_id,
                   GN_LF_EXPECT_LF_PROFILE_CORE_ID_OFFSET,
                   GN_LF_EXPECT_LF_PROFILE_CORE_ID_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_profile, lf_profile, build_id,
                   GN_LF_EXPECT_LF_PROFILE_BUILD_ID_OFFSET,
                   GN_LF_EXPECT_LF_PROFILE_BUILD_ID_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_profile, lf_profile, api_revision,
                   GN_LF_EXPECT_LF_PROFILE_API_REVISION_OFFSET,
                   GN_LF_EXPECT_LF_PROFILE_API_REVISION_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_profile, lf_profile, behavior_revision,
                   GN_LF_EXPECT_LF_PROFILE_BEHAVIOR_REVISION_OFFSET,
                   GN_LF_EXPECT_LF_PROFILE_BEHAVIOR_REVISION_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_profile, lf_profile, input_mask,
                   GN_LF_EXPECT_LF_PROFILE_INPUT_MASK_OFFSET,
                   GN_LF_EXPECT_LF_PROFILE_INPUT_MASK_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_profile, lf_profile, max_work_units,
                   GN_LF_EXPECT_LF_PROFILE_MAX_WORK_UNITS_OFFSET,
                   GN_LF_EXPECT_LF_PROFILE_MAX_WORK_UNITS_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_profile, lf_profile, max_guest_units,
                   GN_LF_EXPECT_LF_PROFILE_MAX_GUEST_UNITS_OFFSET,
                   GN_LF_EXPECT_LF_PROFILE_MAX_GUEST_UNITS_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_profile, lf_profile, atomic_quantum_units,
                   GN_LF_EXPECT_LF_PROFILE_ATOMIC_QUANTUM_UNITS_OFFSET,
                   GN_LF_EXPECT_LF_PROFILE_ATOMIC_QUANTUM_UNITS_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_profile, lf_profile, max_overshoot_units,
                   GN_LF_EXPECT_LF_PROFILE_MAX_OVERSHOOT_UNITS_OFFSET,
                   GN_LF_EXPECT_LF_PROFILE_MAX_OVERSHOOT_UNITS_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_profile, lf_profile, time_unit,
                   GN_LF_EXPECT_LF_PROFILE_TIME_UNIT_OFFSET,
                   GN_LF_EXPECT_LF_PROFILE_TIME_UNIT_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_profile, lf_profile, input_sampling,
                   GN_LF_EXPECT_LF_PROFILE_INPUT_SAMPLING_OFFSET,
                   GN_LF_EXPECT_LF_PROFILE_INPUT_SAMPLING_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_profile, lf_profile, video_format,
                   GN_LF_EXPECT_LF_PROFILE_VIDEO_FORMAT_OFFSET,
                   GN_LF_EXPECT_LF_PROFILE_VIDEO_FORMAT_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_profile, lf_profile, audio_encoding,
                   GN_LF_EXPECT_LF_PROFILE_AUDIO_ENCODING_OFFSET,
                   GN_LF_EXPECT_LF_PROFILE_AUDIO_ENCODING_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_profile, lf_profile, audio_layout,
                   GN_LF_EXPECT_LF_PROFILE_AUDIO_LAYOUT_OFFSET,
                   GN_LF_EXPECT_LF_PROFILE_AUDIO_LAYOUT_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_profile, lf_profile, video_width,
                   GN_LF_EXPECT_LF_PROFILE_VIDEO_WIDTH_OFFSET,
                   GN_LF_EXPECT_LF_PROFILE_VIDEO_WIDTH_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_profile, lf_profile, video_height,
                   GN_LF_EXPECT_LF_PROFILE_VIDEO_HEIGHT_OFFSET,
                   GN_LF_EXPECT_LF_PROFILE_VIDEO_HEIGHT_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_profile, lf_profile, video_bytes_per_pixel,
                   GN_LF_EXPECT_LF_PROFILE_VIDEO_BYTES_PER_PIXEL_OFFSET,
                   GN_LF_EXPECT_LF_PROFILE_VIDEO_BYTES_PER_PIXEL_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_profile, lf_profile, audio_rate_numerator,
                   GN_LF_EXPECT_LF_PROFILE_AUDIO_RATE_NUMERATOR_OFFSET,
                   GN_LF_EXPECT_LF_PROFILE_AUDIO_RATE_NUMERATOR_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_profile, lf_profile, audio_rate_denominator,
                   GN_LF_EXPECT_LF_PROFILE_AUDIO_RATE_DENOMINATOR_OFFSET,
                   GN_LF_EXPECT_LF_PROFILE_AUDIO_RATE_DENOMINATOR_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_profile, lf_profile, audio_channels,
                   GN_LF_EXPECT_LF_PROFILE_AUDIO_CHANNELS_OFFSET,
                   GN_LF_EXPECT_LF_PROFILE_AUDIO_CHANNELS_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_profile, lf_profile, min_video_stride_bytes,
                   GN_LF_EXPECT_LF_PROFILE_MIN_VIDEO_STRIDE_BYTES_OFFSET,
                   GN_LF_EXPECT_LF_PROFILE_MIN_VIDEO_STRIDE_BYTES_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_profile, lf_profile,
                   max_audio_samples_per_call,
                   GN_LF_EXPECT_LF_PROFILE_MAX_AUDIO_SAMPLES_PER_CALL_OFFSET,
                   GN_LF_EXPECT_LF_PROFILE_MAX_AUDIO_SAMPLES_PER_CALL_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_profile, lf_profile, media_extent_bytes,
                   GN_LF_EXPECT_LF_PROFILE_MEDIA_EXTENT_BYTES_OFFSET,
                   GN_LF_EXPECT_LF_PROFILE_MEDIA_EXTENT_BYTES_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_profile, lf_profile, max_content_bytes,
                   GN_LF_EXPECT_LF_PROFILE_MAX_CONTENT_BYTES_OFFSET,
                   GN_LF_EXPECT_LF_PROFILE_MAX_CONTENT_BYTES_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_profile, lf_profile,
                   effective_configuration_id,
                   GN_LF_EXPECT_LF_PROFILE_EFFECTIVE_CONFIGURATION_ID_OFFSET,
                   GN_LF_EXPECT_LF_PROFILE_EFFECTIVE_CONFIGURATION_ID_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_profile, lf_profile, frame_rate_numerator,
                   GN_LF_EXPECT_LF_PROFILE_FRAME_RATE_NUMERATOR_OFFSET,
                   GN_LF_EXPECT_LF_PROFILE_FRAME_RATE_NUMERATOR_BYTES);
GN_LF_ASSERT_FIELD(gn_lf_mirror_lf_profile, lf_profile, frame_rate_denominator,
                   GN_LF_EXPECT_LF_PROFILE_FRAME_RATE_DENOMINATOR_OFFSET,
                   GN_LF_EXPECT_LF_PROFILE_FRAME_RATE_DENOMINATOR_BYTES);

/* -------------------------------------------------------------------------
 * Enumeration values and storage sizes.
 * ------------------------------------------------------------------------- */

GN_LF_ASSERT_ENUM(GN_LF_MIRROR_LF_OK, LF_OK, GN_LF_EXPECT_LF_STATUS_OK);
GN_LF_ASSERT_ENUM(GN_LF_MIRROR_LF_INVALID_ARGUMENT, LF_INVALID_ARGUMENT,
                  GN_LF_EXPECT_LF_STATUS_INVALID_ARGUMENT);
GN_LF_ASSERT_ENUM(GN_LF_MIRROR_LF_UNSUPPORTED, LF_UNSUPPORTED,
                  GN_LF_EXPECT_LF_STATUS_UNSUPPORTED);
GN_LF_ASSERT_ENUM(GN_LF_MIRROR_LF_LIMIT_EXCEEDED, LF_LIMIT_EXCEEDED,
                  GN_LF_EXPECT_LF_STATUS_LIMIT_EXCEEDED);
GN_LF_ASSERT_ENUM(GN_LF_MIRROR_LF_BUFFER_TOO_SMALL, LF_BUFFER_TOO_SMALL,
                  GN_LF_EXPECT_LF_STATUS_BUFFER_TOO_SMALL);
GN_LF_ASSERT_ENUM(GN_LF_MIRROR_LF_RESOURCE_EXHAUSTED, LF_RESOURCE_EXHAUSTED,
                  GN_LF_EXPECT_LF_STATUS_RESOURCE_EXHAUSTED);

GN_LF_ASSERT_ENUM(GN_LF_MIRROR_LF_CAP_LOGICAL_INPUT, LF_CAP_LOGICAL_INPUT,
                  GN_LF_EXPECT_LF_CAP_LOGICAL_INPUT);
GN_LF_ASSERT_ENUM(GN_LF_MIRROR_LF_CAP_BOUNDED_EXECUTION,
                  LF_CAP_BOUNDED_EXECUTION,
                  GN_LF_EXPECT_LF_CAP_BOUNDED_EXECUTION);
GN_LF_ASSERT_ENUM(GN_LF_MIRROR_LF_CAP_SOFTWARE_VIDEO, LF_CAP_SOFTWARE_VIDEO,
                  GN_LF_EXPECT_LF_CAP_SOFTWARE_VIDEO);
GN_LF_ASSERT_ENUM(GN_LF_MIRROR_LF_CAP_AUDIO, LF_CAP_AUDIO,
                  GN_LF_EXPECT_LF_CAP_AUDIO);
GN_LF_ASSERT_ENUM(GN_LF_MIRROR_LF_CAP_IN_MEMORY_MEDIA_COPY,
                  LF_CAP_IN_MEMORY_MEDIA_COPY,
                  GN_LF_EXPECT_LF_CAP_IN_MEMORY_MEDIA_COPY);
GN_LF_ASSERT_ENUM(GN_LF_MIRROR_LF_CAP_SNAPSHOT, LF_CAP_SNAPSHOT,
                  GN_LF_EXPECT_LF_CAP_SNAPSHOT);
GN_LF_ASSERT_ENUM(GN_LF_MIRROR_LF_CAP_HARDWARE_VIDEO, LF_CAP_HARDWARE_VIDEO,
                  GN_LF_EXPECT_LF_CAP_HARDWARE_VIDEO);
GN_LF_ASSERT_ENUM(GN_LF_MIRROR_LF_CAP_CONCURRENT_USE, LF_CAP_CONCURRENT_USE,
                  GN_LF_EXPECT_LF_CAP_CONCURRENT_USE);

GN_LF_ASSERT_ENUM(GN_LF_MIRROR_LF_TIME_SYNTHETIC_STEP, LF_TIME_SYNTHETIC_STEP,
                  GN_LF_EXPECT_LF_TIME_SYNTHETIC_STEP);
GN_LF_ASSERT_ENUM(GN_LF_MIRROR_LF_TIME_FRAME, LF_TIME_FRAME,
                  GN_LF_EXPECT_LF_TIME_FRAME);
GN_LF_ASSERT_ENUM(GN_LF_MIRROR_LF_TIME_NES_HALF_MASTER_TICK,
                  LF_TIME_NES_HALF_MASTER_TICK,
                  GN_LF_EXPECT_LF_TIME_NES_HALF_MASTER_TICK);

GN_LF_ASSERT_ENUM(GN_LF_MIRROR_LF_INPUT_AT_ADVANCE_START,
                  LF_INPUT_AT_ADVANCE_START,
                  GN_LF_EXPECT_LF_INPUT_AT_ADVANCE_START);

GN_LF_ASSERT_ENUM(GN_LF_MIRROR_LF_VIDEO_GRAY8, LF_VIDEO_GRAY8,
                  GN_LF_EXPECT_LF_VIDEO_GRAY8);
GN_LF_ASSERT_ENUM(GN_LF_MIRROR_LF_VIDEO_RGB24, LF_VIDEO_RGB24,
                  GN_LF_EXPECT_LF_VIDEO_RGB24);
GN_LF_ASSERT_ENUM(GN_LF_MIRROR_LF_VIDEO_INDEX8, LF_VIDEO_INDEX8,
                  GN_LF_EXPECT_LF_VIDEO_INDEX8);

GN_LF_ASSERT_ENUM(GN_LF_MIRROR_LF_AUDIO_S16_NATIVE, LF_AUDIO_S16_NATIVE,
                  GN_LF_EXPECT_LF_AUDIO_S16_NATIVE);
GN_LF_ASSERT_ENUM(GN_LF_MIRROR_LF_AUDIO_INTERLEAVED, LF_AUDIO_INTERLEAVED,
                  GN_LF_EXPECT_LF_AUDIO_INTERLEAVED);

GN_LF_ASSERT_ENUM(GN_LF_MIRROR_LF_STOP_BUDGET_REACHED, LF_STOP_BUDGET_REACHED,
                  GN_LF_EXPECT_LF_STOP_BUDGET_REACHED);
GN_LF_ASSERT_ENUM(GN_LF_MIRROR_LF_STOP_REJECTED, LF_STOP_REJECTED,
                  GN_LF_EXPECT_LF_STOP_REJECTED);
GN_LF_ASSERT_ENUM(GN_LF_MIRROR_LF_STOP_CORE_HALTED, LF_STOP_CORE_HALTED,
                  GN_LF_EXPECT_LF_STOP_CORE_HALTED);

GN_LF_ASSERT_ENUM_SIZE(gn_lf_mirror_lf_status, lf_status,
                       GN_LF_EXPECT_LF_STATUS_SIZE);
GN_LF_ASSERT_ENUM_SIZE(gn_lf_mirror_lf_capability, lf_capability,
                       GN_LF_EXPECT_LF_CAPABILITY_SIZE);
GN_LF_ASSERT_ENUM_SIZE(gn_lf_mirror_lf_time_unit, lf_time_unit,
                       GN_LF_EXPECT_LF_TIME_UNIT_SIZE);
GN_LF_ASSERT_ENUM_SIZE(gn_lf_mirror_lf_stop_reason, lf_stop_reason,
                       GN_LF_EXPECT_LF_STOP_REASON_SIZE);

/* -------------------------------------------------------------------------
 * Console-input masks.
 * ------------------------------------------------------------------------- */

_Static_assert(GN_LF_MIRROR_LF_MUHTARI_NTSC_V1_INPUT_CONSOLE_RESET ==
                   GN_LF_EXPECT_LF_MUHTARI_NTSC_V1_INPUT_CONSOLE_RESET,
               "mirror console Reset differs from the table");
_Static_assert(LF_MUHTARI_NTSC_V1_INPUT_CONSOLE_RESET ==
                   GN_LF_EXPECT_LF_MUHTARI_NTSC_V1_INPUT_CONSOLE_RESET,
               "provider console Reset differs from the table");
_Static_assert(LF_MUHTARI_NTSC_V1_INPUT_CONSOLE_RESET ==
                   GN_LF_MIRROR_LF_MUHTARI_NTSC_V1_INPUT_CONSOLE_RESET,
               "provider and mirror console Reset differ");
_Static_assert(GN_LF_MIRROR_LF_MUHTARI_NTSC_V1_INPUT_CONSOLE_SELECT ==
                   GN_LF_EXPECT_LF_MUHTARI_NTSC_V1_INPUT_CONSOLE_SELECT,
               "mirror console Select differs from the table");
_Static_assert(LF_MUHTARI_NTSC_V1_INPUT_CONSOLE_SELECT ==
                   GN_LF_EXPECT_LF_MUHTARI_NTSC_V1_INPUT_CONSOLE_SELECT,
               "provider console Select differs from the table");
_Static_assert(LF_MUHTARI_NTSC_V1_INPUT_CONSOLE_SELECT ==
                   GN_LF_MIRROR_LF_MUHTARI_NTSC_V1_INPUT_CONSOLE_SELECT,
               "provider and mirror console Select differ");

/* -------------------------------------------------------------------------
 * Callback shapes.
 * ------------------------------------------------------------------------- */

_Static_assert(_Generic((gn_lf_mirror_lf_allocate_fn)0,
                        gn_lf_expect_allocate_fn: 1, default: 0),
               "mirror allocate callback differs from the table");
_Static_assert(_Generic((lf_allocate_fn)0, gn_lf_expect_allocate_fn: 1,
                        default: 0),
               "provider allocate callback differs from the table");
_Static_assert(_Generic((lf_allocate_fn)0, gn_lf_mirror_lf_allocate_fn: 1,
                        default: 0),
               "provider allocate callback differs from the mirror");
_Static_assert(_Generic((gn_lf_mirror_lf_deallocate_fn)0,
                        gn_lf_expect_deallocate_fn: 1, default: 0),
               "mirror deallocate callback differs from the table");
_Static_assert(_Generic((lf_deallocate_fn)0, gn_lf_expect_deallocate_fn: 1,
                        default: 0),
               "provider deallocate callback differs from the table");
_Static_assert(_Generic((lf_deallocate_fn)0, gn_lf_mirror_lf_deallocate_fn: 1,
                        default: 0),
               "provider deallocate callback differs from the mirror");

/* -------------------------------------------------------------------------
 * Function signature shapes. The controlling expressions are unevaluated.
 * ------------------------------------------------------------------------- */

GN_LF_ASSERT_SIGNATURE(
    gn_lf_get_profile,
    GN_LF_EXPECT_SIG_LF_GET_PROFILE(lf_status, lf_profile),
    gn_lf_mirror_lf_get_profile,
    GN_LF_EXPECT_SIG_LF_GET_PROFILE(gn_lf_mirror_lf_status,
                                    gn_lf_mirror_lf_profile));
GN_LF_ASSERT_SIGNATURE(
    gn_lf_get_capability,
    GN_LF_EXPECT_SIG_LF_GET_CAPABILITY(lf_status, lf_capability),
    gn_lf_mirror_lf_get_capability,
    GN_LF_EXPECT_SIG_LF_GET_CAPABILITY(gn_lf_mirror_lf_status,
                                       gn_lf_mirror_lf_capability));
GN_LF_ASSERT_SIGNATURE(
    gn_lf_get_snapshot_size,
    GN_LF_EXPECT_SIG_LF_GET_SNAPSHOT_SIZE(lf_status, lf_instance),
    gn_lf_mirror_lf_get_snapshot_size,
    GN_LF_EXPECT_SIG_LF_GET_SNAPSHOT_SIZE(gn_lf_mirror_lf_status,
                                          gn_lf_mirror_lf_instance));
GN_LF_ASSERT_SIGNATURE(
    gn_lf_capture_snapshot,
    GN_LF_EXPECT_SIG_LF_CAPTURE_SNAPSHOT(lf_status, lf_instance),
    gn_lf_mirror_lf_capture_snapshot,
    GN_LF_EXPECT_SIG_LF_CAPTURE_SNAPSHOT(gn_lf_mirror_lf_status,
                                         gn_lf_mirror_lf_instance));
GN_LF_ASSERT_SIGNATURE(
    gn_lf_restore_snapshot,
    GN_LF_EXPECT_SIG_LF_RESTORE_SNAPSHOT(lf_status, lf_instance),
    gn_lf_mirror_lf_restore_snapshot,
    GN_LF_EXPECT_SIG_LF_RESTORE_SNAPSHOT(gn_lf_mirror_lf_status,
                                         gn_lf_mirror_lf_instance));
GN_LF_ASSERT_SIGNATURE(
    gn_lf_create,
    GN_LF_EXPECT_SIG_LF_CREATE(lf_status, lf_create_options, lf_instance),
    gn_lf_mirror_lf_create,
    GN_LF_EXPECT_SIG_LF_CREATE(gn_lf_mirror_lf_status,
                               gn_lf_mirror_lf_create_options,
                               gn_lf_mirror_lf_instance));
GN_LF_ASSERT_SIGNATURE(
    gn_lf_destroy,
    GN_LF_EXPECT_SIG_LF_DESTROY(lf_status, lf_instance),
    gn_lf_mirror_lf_destroy,
    GN_LF_EXPECT_SIG_LF_DESTROY(gn_lf_mirror_lf_status,
                                gn_lf_mirror_lf_instance));
GN_LF_ASSERT_SIGNATURE(
    gn_lf_set_input,
    GN_LF_EXPECT_SIG_LF_SET_INPUT(lf_status, lf_instance, lf_input),
    gn_lf_mirror_lf_set_input,
    GN_LF_EXPECT_SIG_LF_SET_INPUT(gn_lf_mirror_lf_status,
                                  gn_lf_mirror_lf_instance,
                                  gn_lf_mirror_lf_input));
GN_LF_ASSERT_SIGNATURE(
    gn_lf_load,
    GN_LF_EXPECT_SIG_LF_LOAD(lf_status, lf_instance, lf_load_request,
                             lf_load_result),
    gn_lf_mirror_lf_load,
    GN_LF_EXPECT_SIG_LF_LOAD(gn_lf_mirror_lf_status,
                             gn_lf_mirror_lf_instance,
                             gn_lf_mirror_lf_load_request,
                             gn_lf_mirror_lf_load_result));
GN_LF_ASSERT_SIGNATURE(
    gn_lf_advance,
    GN_LF_EXPECT_SIG_LF_ADVANCE(lf_status, lf_instance, lf_run_request,
                                lf_run_result),
    gn_lf_mirror_lf_advance,
    GN_LF_EXPECT_SIG_LF_ADVANCE(gn_lf_mirror_lf_status,
                                gn_lf_mirror_lf_instance,
                                gn_lf_mirror_lf_run_request,
                                gn_lf_mirror_lf_run_result));
GN_LF_ASSERT_SIGNATURE(
    gn_lf_copy_media,
    GN_LF_EXPECT_SIG_LF_COPY_MEDIA(lf_status, lf_instance, lf_media_info),
    gn_lf_mirror_lf_copy_media,
    GN_LF_EXPECT_SIG_LF_COPY_MEDIA(gn_lf_mirror_lf_status,
                                   gn_lf_mirror_lf_instance,
                                   gn_lf_mirror_lf_media_info));
GN_LF_ASSERT_SIGNATURE(
    gn_lf_import_media,
    GN_LF_EXPECT_SIG_LF_IMPORT_MEDIA(lf_status, lf_instance),
    gn_lf_mirror_lf_import_media,
    GN_LF_EXPECT_SIG_LF_IMPORT_MEDIA(gn_lf_mirror_lf_status,
                                     gn_lf_mirror_lf_instance));

int main(void) {
    return 0;
}
