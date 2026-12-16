/* SPDX-License-Identifier: MIT. Experimental diagnostic, not native runtime. */
#ifndef GN_SCHEDULED_SNAPSHOT_H
#define GN_SCHEDULED_SNAPSHOT_H
#include "submission_snapshot.h"
typedef struct { uint32_t offset, mask; } gn_scheduled_capture;
typedef struct {
    uint32_t origin, next, count, last;
    bool failed;
    const gn_scheduled_capture *captures;
} gn_scheduled_snapshot;
typedef bool (*gn_schedule_request_fn)(const gn_snapshot_request_spec *);
bool gn_schedule_init(gn_scheduled_snapshot *, const gn_scheduled_capture *, uint32_t);
/* Called once per VALID successful callback, before its metadata/video delivery.
 * Existing start observation gates the first neutral callback as source origin.
 * This origin is separate from the collector's asynchronously observed origin. */
bool gn_schedule_tick(gn_scheduled_snapshot *, uint32_t sequence, uint32_t mask,
                      bool started, gn_schedule_request_fn request);
bool gn_schedule_edge_valid(uint32_t expected_offset, uint32_t actual_offset,
                            bool overlap_certified, bool burst,
                            uint32_t last_capture);
bool gn_schedule_context_valid(uint32_t sequence, uint32_t hold_until, bool burst);
#endif
