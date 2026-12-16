/* SPDX-License-Identifier: MIT. Public synthetic diagnostic only; not an ABI. */
#ifndef GN_SUBMISSION_SNAPSHOT_H
#define GN_SUBMISSION_SNAPSHOT_H
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#define GN_SNAPSHOT_ENV 0x47534e50u
#define GN_SNAPSHOT_REQUEST_ENV 0x47534e51u
#define GN_SNAPSHOT_VERSION 1u
#define GN_SNAPSHOT_PIXELS (320u * 224u)
typedef struct {
    uint32_t version, size, sequence, mask;
} gn_snapshot_metadata;
enum { GN_SNAPSHOT_ABSOLUTE = 2, GN_SNAPSHOT_TRANSITION = 3 };
typedef struct {
    uint32_t version, size, mode, target_sequence, transition_mask, offset,
             deadline_sequence;
} gn_snapshot_request_spec;
bool gn_snapshot_arm(const gn_snapshot_request_spec *request);
bool gn_snapshot_metadata_set(const gn_snapshot_metadata *metadata);
bool gn_snapshot_enabled(void);
bool gn_snapshot_request(void);
uint32_t gn_snapshot_target(void);
bool gn_snapshot_submit(const void *pixels, unsigned width, unsigned height,
                        size_t pitch);
typedef void (*gn_snapshot_render_fn)(const void *, unsigned, unsigned, size_t);
typedef void (*gn_snapshot_capture_fn)(void);
/* Frontend's actual core callback wrapper. Cached redraws call render directly. */
void gn_snapshot_dispatch(const void *pixels, unsigned width, unsigned height,
                          size_t pitch, bool xrgb8888,
                          gn_snapshot_render_fn render,
                          gn_snapshot_capture_fn capture);
bool gn_snapshot_ready(void);
const uint32_t *gn_snapshot_begin_encode(gn_snapshot_metadata *metadata);
bool gn_snapshot_release(const void *pixels);
/* Only for a fresh, single-load synthetic invocation/test. Never while encoding. */
bool gn_snapshot_reset(void);
#endif
