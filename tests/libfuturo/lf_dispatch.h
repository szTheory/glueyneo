/* SPDX-License-Identifier: MIT */
/* Test-only proposed libfuturo dispatcher.
 *
 * The harness owns these proposed lf_* names. Every function is one mechanical
 * call into the installed gn_lf_* surface; no argument or result is changed and
 * no behavior is added. This header includes only the installed provider
 * header. It is never installed and the provider never exports a bare lf_*
 * symbol. */
#ifndef GLUEYNEO_LF_DISPATCH_H
#define GLUEYNEO_LF_DISPATCH_H

#include "glueyneo/gn_lf.h"

#include <stddef.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

lf_status lf_get_profile(const char *profile_id, const char *configuration_id,
                         lf_profile *out);
lf_status lf_create(const char *profile_id, const lf_create_options *options,
                    lf_instance **out);
lf_status lf_load(lf_instance *instance, const lf_load_request *request,
                  lf_load_result *out);
lf_status lf_load_v2(lf_instance *instance,
                     const gn_lf_load_request_v2 *request, lf_load_result *out,
                     gn_lf_error_detail *detail, size_t detail_size);
lf_status lf_set_input(lf_instance *instance, const lf_input *input);
lf_status lf_advance(lf_instance *instance, const lf_run_request *request,
                     lf_run_result *out);
lf_status lf_get_snapshot_size(lf_instance *instance, size_t *required_bytes);
lf_status lf_capture_snapshot(lf_instance *instance, uint8_t *destination,
                              size_t capacity_bytes);
lf_status lf_restore_snapshot(lf_instance *instance, const uint8_t *source,
                              size_t extent_bytes);
lf_status lf_copy_media(lf_instance *instance, uint8_t *destination,
                        size_t capacity_bytes, lf_media_info *out);
lf_status lf_save_export(lf_instance *instance, void *destination,
                         size_t capacity_bytes, size_t *extent_bytes,
                         gn_lf_save_receipt *receipt, size_t receipt_size,
                         gn_lf_error_detail *detail, size_t detail_size);
lf_status lf_save_import(lf_instance *instance, const void *source,
                         size_t extent_bytes, gn_lf_error_detail *detail,
                         size_t detail_size);
lf_status lf_save_ack(lf_instance *instance,
                      const gn_lf_save_receipt *receipt, size_t receipt_size,
                      gn_lf_error_detail *detail, size_t detail_size);
lf_status lf_destroy(lf_instance **owned);
lf_status lf_destroy_v2(lf_instance **owned, gn_lf_lifecycle_policy policy,
                        uint32_t host_work_resolved,
                        gn_lf_lifecycle_result *out, size_t out_size,
                        gn_lf_error_detail *detail, size_t detail_size);
lf_status lf_unload_v2(lf_instance *instance, gn_lf_lifecycle_policy policy,
                       uint32_t host_work_resolved,
                       gn_lf_lifecycle_result *out, size_t out_size,
                       gn_lf_error_detail *detail, size_t detail_size);

#ifdef __cplusplus
}
#endif

#endif /* GLUEYNEO_LF_DISPATCH_H */
