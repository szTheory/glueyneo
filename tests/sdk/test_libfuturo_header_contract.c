/* SPDX-License-Identifier: MIT */
/* Compile-only contract test for the installed libfuturo provider header.
 *
 * Every declaration is checked with an unevaluated _Generic assertion. The
 * controlling expression is not evaluated, so the test never references an
 * implementation and never links the provider library. The native save records
 * are included to bind the mirrored extension records to their native
 * counterparts at compile time. */

#include <stddef.h>
#include <stdint.h>

#include "glueyneo/gn_lf.h"
#include "glueyneo/glueyneo.h"

/* ABI identity. */
_Static_assert(GN_LF_ABI_VERSION == UINT32_C(1), "provider ABI version");
_Static_assert(GN_LF_ABI_VERSION_MAJOR == UINT32_C(1), "provider ABI major");
_Static_assert(GN_LF_ABI_VERSION_MINOR == UINT32_C(0), "provider ABI minor");

/* Stock record layout. */
_Static_assert(sizeof(lf_profile) == 152, "lf_profile size");
_Static_assert(offsetof(lf_profile, frame_rate_denominator) == 148,
               "lf_profile frame_rate_denominator offset");

/* The twelve stock mappings. */
_Static_assert(
    _Generic(&gn_lf_get_profile,
             lf_status (*)(const char *, const char *, lf_profile *): 1,
             default: 0),
    "gn_lf_get_profile signature");
_Static_assert(
    _Generic(&gn_lf_get_capability,
             lf_status (*)(const char *, const char *, lf_capability,
                           uint32_t *): 1,
             default: 0),
    "gn_lf_get_capability signature");
_Static_assert(
    _Generic(&gn_lf_get_snapshot_size,
             lf_status (*)(lf_instance *, size_t *): 1,
             default: 0),
    "gn_lf_get_snapshot_size signature");
_Static_assert(
    _Generic(&gn_lf_capture_snapshot,
             lf_status (*)(lf_instance *, uint8_t *, size_t): 1,
             default: 0),
    "gn_lf_capture_snapshot signature");
_Static_assert(
    _Generic(&gn_lf_restore_snapshot,
             lf_status (*)(lf_instance *, const uint8_t *, size_t): 1,
             default: 0),
    "gn_lf_restore_snapshot signature");
_Static_assert(
    _Generic(&gn_lf_create,
             lf_status (*)(const char *, const lf_create_options *,
                           lf_instance **): 1,
             default: 0),
    "gn_lf_create signature");
_Static_assert(
    _Generic(&gn_lf_destroy, lf_status (*)(lf_instance **): 1, default: 0),
    "gn_lf_destroy signature");
_Static_assert(
    _Generic(&gn_lf_set_input,
             lf_status (*)(lf_instance *, const lf_input *): 1,
             default: 0),
    "gn_lf_set_input signature");
_Static_assert(
    _Generic(&gn_lf_load,
             lf_status (*)(lf_instance *, const lf_load_request *,
                           lf_load_result *): 1,
             default: 0),
    "gn_lf_load signature");
_Static_assert(
    _Generic(&gn_lf_advance,
             lf_status (*)(lf_instance *, const lf_run_request *,
                           lf_run_result *): 1,
             default: 0),
    "gn_lf_advance signature");
_Static_assert(
    _Generic(&gn_lf_copy_media,
             lf_status (*)(lf_instance *, uint8_t *, size_t,
                           lf_media_info *): 1,
             default: 0),
    "gn_lf_copy_media signature");
_Static_assert(
    _Generic(&gn_lf_import_media,
             lf_status (*)(lf_instance *, const char *, const uint8_t *,
                           size_t): 1,
             default: 0),
    "gn_lf_import_media signature");

/* The extension query and the six explicit extension calls. */
_Static_assert(
    _Generic(&gn_lf_extension_query,
             lf_status (*)(uint32_t, gn_lf_extension_info *, size_t): 1,
             default: 0),
    "gn_lf_extension_query signature");
_Static_assert(
    _Generic(&gn_lf_load_multi,
             lf_status (*)(lf_instance *, const gn_lf_load_request_v2 *,
                           lf_load_result *, gn_lf_error_detail *, size_t): 1,
             default: 0),
    "gn_lf_load_multi signature");
_Static_assert(
    _Generic(&gn_lf_save_export_v1,
             lf_status (*)(lf_instance *, void *, size_t, size_t *,
                           gn_lf_save_receipt *, size_t, gn_lf_error_detail *,
                           size_t): 1,
             default: 0),
    "gn_lf_save_export_v1 signature");
_Static_assert(
    _Generic(&gn_lf_save_import_baseline_v1,
             lf_status (*)(lf_instance *, const void *, size_t,
                           gn_lf_error_detail *, size_t): 1,
             default: 0),
    "gn_lf_save_import_baseline_v1 signature");
_Static_assert(
    _Generic(&gn_lf_save_ack_v1,
             lf_status (*)(lf_instance *, const gn_lf_save_receipt *, size_t,
                           gn_lf_error_detail *, size_t): 1,
             default: 0),
    "gn_lf_save_ack_v1 signature");
_Static_assert(
    _Generic(&gn_lf_destroy_checked_v1,
             lf_status (*)(lf_instance **, gn_lf_lifecycle_policy, uint32_t,
                           gn_lf_lifecycle_result *, size_t,
                           gn_lf_error_detail *, size_t): 1,
             default: 0),
    "gn_lf_destroy_checked_v1 signature");
_Static_assert(
    _Generic(&gn_lf_unload_checked_v1,
             lf_status (*)(lf_instance *, gn_lf_lifecycle_policy, uint32_t,
                           gn_lf_lifecycle_result *, size_t,
                           gn_lf_error_detail *, size_t): 1,
             default: 0),
    "gn_lf_unload_checked_v1 signature");

/* Extension identity and provider-side values. */
_Static_assert(GN_LF_EXTENSION_BIOS_MULTI_SPAN_LOAD == 1, "extension 1");
_Static_assert(GN_LF_EXTENSION_MULTI_REGION_MEDIA == 2, "extension 2");
_Static_assert(GN_LF_EXTENSION_INPUT_PORTS == 3, "extension 3");
_Static_assert(GN_LF_EXTENSION_MVS_CADENCE == 4, "extension 4");
_Static_assert(GN_LF_EXTENSION_XRGB8888 == 5, "extension 5");
_Static_assert(GN_LF_EXTENSION_SAVE_TOPOLOGY == 6, "extension 6");
_Static_assert(GN_LF_EXTENSION_ERROR_DETAIL == 7, "extension 7");
_Static_assert(GN_LF_EXTENSION_LIFECYCLE_POLICY == 8, "extension 8");
_Static_assert(GN_LF_VIDEO_XRGB8888 == UINT32_C(4), "provider XRGB8888 value");
_Static_assert(GN_LF_TIME_MVS_MASTER_TICK == UINT32_C(4),
               "provider MVS master tick value");

/* Extension info record layout. */
_Static_assert(sizeof(gn_lf_extension_info) == 16, "gn_lf_extension_info size");
_Static_assert(offsetof(gn_lf_extension_info, struct_size) == 0,
               "gn_lf_extension_info struct_size offset");

/* Native-layout binding: the mirrored save records must match the native
 * records field-for-field so a host can move them without reinterpretation. */
_Static_assert(sizeof(gn_lf_snapshot_info) ==
                   sizeof(gn_state_compatibility_info_v1),
               "gn_lf_snapshot_info size");
_Static_assert(offsetof(gn_lf_snapshot_info, size) ==
                   offsetof(gn_state_compatibility_info_v1, size),
               "gn_lf_snapshot_info size offset");
_Static_assert(offsetof(gn_lf_snapshot_info, format_id) ==
                   offsetof(gn_state_compatibility_info_v1, format_id),
               "gn_lf_snapshot_info format_id offset");
_Static_assert(offsetof(gn_lf_snapshot_info, replay_id) ==
                   offsetof(gn_state_compatibility_info_v1, replay_id),
               "gn_lf_snapshot_info replay_id offset");
_Static_assert(offsetof(gn_lf_snapshot_info, durable_save_id) ==
                   offsetof(gn_state_compatibility_info_v1, durable_save_id),
               "gn_lf_snapshot_info durable_save_id offset");
_Static_assert(offsetof(gn_lf_snapshot_info, public_abi_id) ==
                   offsetof(gn_state_compatibility_info_v1, public_abi_id),
               "gn_lf_snapshot_info public_abi_id offset");
_Static_assert(offsetof(gn_lf_snapshot_info, profile_id) ==
                   offsetof(gn_state_compatibility_info_v1, profile_id),
               "gn_lf_snapshot_info profile_id offset");
_Static_assert(offsetof(gn_lf_snapshot_info, configuration_id) ==
                   offsetof(gn_state_compatibility_info_v1, configuration_id),
               "gn_lf_snapshot_info configuration_id offset");
_Static_assert(offsetof(gn_lf_snapshot_info, media_identity_sha256) ==
                   offsetof(gn_state_compatibility_info_v1,
                            media_identity_sha256),
               "gn_lf_snapshot_info media_identity_sha256 offset");

_Static_assert(sizeof(gn_lf_save_scope) == sizeof(gn_mvs_save_scope_v1),
               "gn_lf_save_scope size");
_Static_assert(offsetof(gn_lf_save_scope, size) ==
                   offsetof(gn_mvs_save_scope_v1, size),
               "gn_lf_save_scope size offset");
_Static_assert(offsetof(gn_lf_save_scope, reserved) ==
                   offsetof(gn_mvs_save_scope_v1, reserved),
               "gn_lf_save_scope reserved offset");
_Static_assert(offsetof(gn_lf_save_scope, scope) ==
                   offsetof(gn_mvs_save_scope_v1, scope),
               "gn_lf_save_scope scope offset");

_Static_assert(sizeof(gn_lf_save_receipt) == sizeof(gn_mvs_save_receipt_v1),
               "gn_lf_save_receipt size");
_Static_assert(offsetof(gn_lf_save_receipt, size) ==
                   offsetof(gn_mvs_save_receipt_v1, size),
               "gn_lf_save_receipt size offset");
_Static_assert(offsetof(gn_lf_save_receipt, reserved) ==
                   offsetof(gn_mvs_save_receipt_v1, reserved),
               "gn_lf_save_receipt reserved offset");
_Static_assert(offsetof(gn_lf_save_receipt, scope) ==
                   offsetof(gn_mvs_save_receipt_v1, scope),
               "gn_lf_save_receipt scope offset");
_Static_assert(offsetof(gn_lf_save_receipt, load_generation) ==
                   offsetof(gn_mvs_save_receipt_v1, load_generation),
               "gn_lf_save_receipt load_generation offset");
_Static_assert(offsetof(gn_lf_save_receipt, restore_branch) ==
                   offsetof(gn_mvs_save_receipt_v1, restore_branch),
               "gn_lf_save_receipt restore_branch offset");
_Static_assert(offsetof(gn_lf_save_receipt, mutation_sequence) ==
                   offsetof(gn_mvs_save_receipt_v1, mutation_sequence),
               "gn_lf_save_receipt mutation_sequence offset");
_Static_assert(offsetof(gn_lf_save_receipt, export_sequence) ==
                   offsetof(gn_mvs_save_receipt_v1, export_sequence),
               "gn_lf_save_receipt export_sequence offset");

int main(void) {
    return 0;
}
