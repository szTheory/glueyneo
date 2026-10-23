/* SPDX-License-Identifier: MIT. No media, title-memory or position oracle. */
#include "scheduled_snapshot.h"
#include <string.h>
bool gn_schedule_context_valid(uint32_t seq, uint32_t until, bool burst) {
    return seq > until || burst;
}
bool gn_schedule_edge_valid(uint32_t expected, uint32_t actual, bool overlap,
                            bool burst, uint32_t last) {
    if (actual < expected || actual - expected > 32u || actual > last) return false;
    return !overlap || (burst && last - actual >= 7u);
}
bool gn_schedule_init(gn_scheduled_snapshot *s, const gn_scheduled_capture *c,
                      uint32_t count) {
    if (!s || !c || count == 0u || count > 6u) return false;
    memset(s, 0, sizeof(*s));
    for (uint32_t n = 0; n < count; ++n)
        if (c[n].offset == 0u || c[n].offset > 3600u || c[n].mask > 1023u ||
            (n && c[n].offset <= c[n-1].offset)) return false;
    s->captures = c; s->count = count;
    return true;
}
bool gn_schedule_tick(gn_scheduled_snapshot *s, uint32_t seq, uint32_t mask,
                      bool started, gn_schedule_request_fn request) {
    if (!s || !s->captures || !request || s->failed) return false;
    if (!seq || seq != s->last + 1u || mask > 1023u) goto fail;
    s->last = seq;
    if (!s->origin && started && mask == 0u) s->origin = seq;
    if (!s->origin) return true;
    /* Verify expected masks at every selected callback, including requests
     * already accepted by the frontend. A mismatch shuts the diagnostic down. */
    for (uint32_t n = 0; n < s->count; ++n) {
        if (s->origin > UINT32_MAX - s->captures[n].offset) goto fail;
        if (seq == s->origin + s->captures[n].offset &&
            mask != s->captures[n].mask) goto fail;
    }
    if (s->next == s->count) return true;
    const uint32_t target = s->origin + s->captures[s->next].offset;
    /* Arm strictly before target. Busy worker may retry, but never fall back
     * to a later callback when target is missed. */
    if (target <= seq) goto fail;
    const gn_snapshot_request_spec r = {1u, sizeof(r), GN_SNAPSHOT_ABSOLUTE,
                                       target, 0u, 0u, target};
    if (request(&r)) ++s->next;
    return true;
fail:
    s->failed = true;
    return false;
}
