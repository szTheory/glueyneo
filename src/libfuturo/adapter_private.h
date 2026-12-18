/* SPDX-License-Identifier: MIT */
#ifndef GLUEYNEO_LF_ADAPTER_PRIVATE_H
#define GLUEYNEO_LF_ADAPTER_PRIVATE_H

#include "glueyneo/glueyneo.h"
#include "glueyneo/gn_lf.h"

/* One provider-owned wrapper around one native instance. All provider state
 * lives in this record; the provider keeps no mutable globals. The record is
 * allocated through the host callbacks when supplied (otherwise malloc) and is
 * released through the matching deallocator in gn_lf_destroy. */
struct lf_instance {
    gn_instance *native;
    lf_allocate_fn allocate;
    lf_deallocate_fn deallocate;
    void *allocator_context;
    /* Phase 18 play-path state. All of it is per-instance and zeroed by the
     * create-time memset; a successful load resets the progress counters. */
    uint32_t loaded;
    uint32_t configuration;
    uint32_t held_input_mask;
    uint64_t cumulative_units;
    uint64_t cumulative_core_ticks;
    uint32_t core_ticks_valid;
    size_t audio_capacity_frames;
    gn_lf_error_detail last_detail;
    uint8_t *rgb24_staging;
    size_t rgb24_staging_bytes;
};

#if defined(GLUEYNEO_SDK_TEST_HOOKS)
/* Adapter-local test access. Compiled only into test-hook translation units;
 * the installed provider never defines it. */
gn_instance *gn_lf_test_native_instance(const lf_instance *instance);
gn_lf_error_detail gn_lf_test_last_detail(const lf_instance *instance);
lf_status gn_lf_test_map_native_status(gn_status status);
lf_status gn_lf_test_map_state_reason(gn_state_reason reason);
lf_status gn_lf_test_map_save_reason(gn_mvs_save_reason reason,
                                     uint32_t caller_capacity);
#endif

#endif /* GLUEYNEO_LF_ADAPTER_PRIVATE_H */
