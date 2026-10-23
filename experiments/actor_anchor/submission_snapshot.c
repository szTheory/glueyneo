/* SPDX-License-Identifier: MIT. One bounded producer-owned synthetic snapshot. */
#include "submission_snapshot.h"
#include <stdatomic.h>
#include <string.h>

enum { SNAP_IDLE, SNAP_ARMED, SNAP_READY, SNAP_ENCODING };
static atomic_uint lifecycle;
static bool enabled, pending_metadata, fault;
static uint32_t last_sequence, target_sequence;
static gn_snapshot_metadata next_metadata, captured_metadata;
static uint32_t snapshot[GN_SNAPSHOT_PIXELS];

static bool reject(void) { fault = true; return false; }

bool gn_snapshot_reset(void) {
    if (atomic_load(&lifecycle) == SNAP_ENCODING) return false;
    enabled = pending_metadata = fault = false;
    last_sequence = target_sequence = 0u;
    memset(&next_metadata, 0, sizeof(next_metadata));
    memset(&captured_metadata, 0, sizeof(captured_metadata));
    atomic_store(&lifecycle, SNAP_IDLE);
    return true;
}

bool gn_snapshot_metadata_set(const gn_snapshot_metadata *m) {
    if (fault) return false;
    if (!m || m->version != GN_SNAPSHOT_VERSION || m->size != sizeof(*m) ||
        m->sequence == 0u || m->mask > 1023u || pending_metadata ||
        last_sequence == UINT32_MAX || m->sequence != last_sequence + 1u)
        return reject();
    next_metadata = *m;
    enabled = pending_metadata = true;
    return true;
}

bool gn_snapshot_enabled(void) { return enabled; }

bool gn_snapshot_request(void) {
    if (fault || !enabled || last_sequence == UINT32_MAX ||
        atomic_load(&lifecycle) != SNAP_IDLE) return false;
    target_sequence = last_sequence + 1u;
    atomic_store(&lifecycle, SNAP_ARMED);
    return true;
}

uint32_t gn_snapshot_target(void) {
    return atomic_load(&lifecycle) == SNAP_IDLE ? 0u : target_sequence;
}

/* Called only at the core video callback boundary, never for cached redraws. */
bool gn_snapshot_submit(const void *pixels, unsigned width, unsigned height,
                        size_t pitch) {
    if (fault || !enabled) return false;
    if (!pending_metadata) return reject();
    pending_metadata = false;
    if (!pixels || pixels == (const void *)(intptr_t)-1 ||
        width != 320u || height != 224u || pitch != 320u * sizeof(uint32_t))
        return reject();
    last_sequence = next_metadata.sequence;
    if (atomic_load(&lifecycle) != SNAP_ARMED) return false;
    if (last_sequence != target_sequence) return reject();
    memcpy(snapshot, pixels, sizeof(snapshot));
    captured_metadata = next_metadata;
    atomic_store(&lifecycle, SNAP_READY);
    return true;
}

bool gn_snapshot_ready(void) {
    return !fault && atomic_load(&lifecycle) == SNAP_READY;
}

void gn_snapshot_dispatch(const void *pixels, unsigned width, unsigned height,
                          size_t pitch, bool xrgb8888,
                          gn_snapshot_render_fn render,
                          gn_snapshot_capture_fn capture) {
    bool copied;
    if (!render || !capture) { reject(); return; }
    copied = gn_snapshot_submit(pixels, xrgb8888 ? width : 0u, height, pitch);
    render(pixels, width, height, pitch);
    if (copied) capture();
}

const uint32_t *gn_snapshot_begin_encode(gn_snapshot_metadata *m) {
    if (!m || !gn_snapshot_ready()) return NULL;
    *m = captured_metadata;
    atomic_store(&lifecycle, SNAP_ENCODING);
    return snapshot;
}

/* Worker releases after encoding; producer releases on failed enqueue before
 * handoff. Producer never writes
 * snapshot while READY/ENCODING; seq-cst release publishes availability. */
bool gn_snapshot_release(const void *pixels) {
    if (pixels != snapshot || atomic_load(&lifecycle) != SNAP_ENCODING)
        return false;
    atomic_store(&lifecycle, SNAP_IDLE);
    return true;
}
