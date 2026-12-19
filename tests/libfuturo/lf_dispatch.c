/* SPDX-License-Identifier: MIT */
/* Test-only proposed libfuturo dispatcher implementation.
 *
 * Each function forwards its exact arguments to the installed provider and
 * returns the provider status unchanged. This file must not include any
 * provider-private header and must not be compiled into the provider. */
#include "lf_dispatch.h"

lf_status lf_get_profile(const char *profile_id, const char *configuration_id,
                         lf_profile *out) {
    return gn_lf_get_profile(profile_id, configuration_id, out);
}

lf_status lf_create(const char *profile_id, const lf_create_options *options,
                    lf_instance **out) {
    return gn_lf_create(profile_id, options, out);
}

lf_status lf_load(lf_instance *instance, const lf_load_request *request,
                  lf_load_result *out) {
    return gn_lf_load(instance, request, out);
}

lf_status lf_load_v2(lf_instance *instance,
                     const gn_lf_load_request_v2 *request, lf_load_result *out,
                     gn_lf_error_detail *detail, size_t detail_size) {
    return gn_lf_load_multi(instance, request, out, detail, detail_size);
}

lf_status lf_set_input(lf_instance *instance, const lf_input *input) {
    return gn_lf_set_input(instance, input);
}

lf_status lf_advance(lf_instance *instance, const lf_run_request *request,
                     lf_run_result *out) {
    return gn_lf_advance(instance, request, out);
}

lf_status lf_get_snapshot_size(lf_instance *instance, size_t *required_bytes) {
    return gn_lf_get_snapshot_size(instance, required_bytes);
}

lf_status lf_capture_snapshot(lf_instance *instance, uint8_t *destination,
                              size_t capacity_bytes) {
    return gn_lf_capture_snapshot(instance, destination, capacity_bytes);
}

lf_status lf_restore_snapshot(lf_instance *instance, const uint8_t *source,
                              size_t extent_bytes) {
    return gn_lf_restore_snapshot(instance, source, extent_bytes);
}

lf_status lf_copy_media(lf_instance *instance, uint8_t *destination,
                        size_t capacity_bytes, lf_media_info *out) {
    return gn_lf_copy_media(instance, destination, capacity_bytes, out);
}

lf_status lf_save_export(lf_instance *instance, void *destination,
                         size_t capacity_bytes, size_t *extent_bytes,
                         gn_lf_save_receipt *receipt, size_t receipt_size,
                         gn_lf_error_detail *detail, size_t detail_size) {
    return gn_lf_save_export_v1(instance, destination, capacity_bytes,
                                extent_bytes, receipt, receipt_size, detail,
                                detail_size);
}

lf_status lf_save_import(lf_instance *instance, const void *source,
                         size_t extent_bytes, gn_lf_error_detail *detail,
                         size_t detail_size) {
    return gn_lf_save_import_baseline_v1(instance, source, extent_bytes, detail,
                                         detail_size);
}

lf_status lf_save_ack(lf_instance *instance,
                      const gn_lf_save_receipt *receipt, size_t receipt_size,
                      gn_lf_error_detail *detail, size_t detail_size) {
    return gn_lf_save_ack_v1(instance, receipt, receipt_size, detail,
                             detail_size);
}

lf_status lf_destroy(lf_instance **owned) {
    return gn_lf_destroy(owned);
}

lf_status lf_destroy_v2(lf_instance **owned, gn_lf_lifecycle_policy policy,
                        uint32_t host_work_resolved,
                        gn_lf_lifecycle_result *out, size_t out_size,
                        gn_lf_error_detail *detail, size_t detail_size) {
    return gn_lf_destroy_checked_v1(owned, policy, host_work_resolved, out,
                                    out_size, detail, detail_size);
}

lf_status lf_unload_v2(lf_instance *instance, gn_lf_lifecycle_policy policy,
                       uint32_t host_work_resolved,
                       gn_lf_lifecycle_result *out, size_t out_size,
                       gn_lf_error_detail *detail, size_t detail_size) {
    return gn_lf_unload_checked_v1(instance, policy, host_work_resolved, out,
                                   out_size, detail, detail_size);
}
