/* SPDX-License-Identifier: MIT */
/* Canonical provider-versus-native trace schema.
 *
 * One line-oriented text file per executable:
 *
 *   LFTRACE 1
 *   CONFIG <configuration-id>
 *   REC <index> phase=<advance|reject|snapshot|restore|save|destroy> \
 *       status=<n> requested=<n> actual=<n> overshoot=<n> sampled=<n> \
 *       video_valid=<n> audio_valid=<n> video_extent=<n> audio_samples=<n> \
 *       units=<n> core_ticks=<n> core_ticks_valid=<n> stop=<n> \
 *       video_xrgb=<16 hex or -> video_rgb24=<16 hex or -> audio=<16 hex or ->
 *   ...
 *   SRAM <12 hex>
 *
 * `video_extent` is the canonical visible pixel byte extent for the record's
 * configuration (width * height * bytes per pixel), never the caller stride
 * extent. `video_xrgb` and `video_rgb24` are FNV-1a 64 digests over the visible
 * row bytes only, excluding stride padding. `audio` is FNV-1a 64 over the
 * delivered scalar sample prefix. A `-` field is absent for that record.
 *
 * The writer creates the trace with one exclusive-create helper (POSIX
 * O_CREAT|O_EXCL|O_NOFOLLOW and mode 0o600; Windows _sopen_s with
 * _O_CREAT|_O_EXCL|_O_BINARY and write-only sharing) and refuses to exceed a
 * bounded byte count. */
#ifndef GLUEYNEO_LF_TRACE_H
#define GLUEYNEO_LF_TRACE_H

#include <stddef.h>
#include <stdint.h>
#include <stdio.h>

#ifdef __cplusplus
extern "C" {
#endif

#define LF_TRACE_FNV_BASIS UINT64_C(14695981039346656037)
#define LF_TRACE_FNV_PRIME UINT64_C(1099511628211)
#define LF_TRACE_MAX_BYTES ((size_t)1u * 1024u * 1024u)

typedef enum lf_trace_phase {
    LF_TRACE_PHASE_ADVANCE = 1,
    LF_TRACE_PHASE_REJECT = 2,
    LF_TRACE_PHASE_SNAPSHOT = 3,
    LF_TRACE_PHASE_RESTORE = 4,
    LF_TRACE_PHASE_SAVE = 5,
    LF_TRACE_PHASE_DESTROY = 6
} lf_trace_phase;

typedef struct lf_trace_record {
    uint64_t index;
    lf_trace_phase phase;
    uint32_t status;
    uint64_t requested;
    uint64_t actual;
    uint64_t overshoot;
    uint64_t sampled;
    uint64_t video_valid;
    uint64_t audio_valid;
    uint64_t video_extent;
    uint64_t audio_samples;
    uint64_t units;
    uint64_t core_ticks;
    uint64_t core_ticks_valid;
    uint64_t stop;
    int has_video_xrgb;
    uint64_t video_xrgb;
    int has_video_rgb24;
    uint64_t video_rgb24;
    int has_audio;
    uint64_t audio;
} lf_trace_record;

typedef struct lf_trace {
    FILE *file;
    uint64_t next_index;
    size_t bytes;
    int failed;
} lf_trace;

/* The two continuation projections. A GNST snapshot restore reproduces the
 * guest-visible stream including video and audio, but resets the provider's
 * progress counters. A GNSV durable-save import restores only the SRAM
 * payload, so the narrower projection compares the work/stop fields and never
 * claims video or audio continuation. */
typedef enum lf_trace_projection {
    LF_TRACE_PROJECTION_GNST = 1,
    LF_TRACE_PROJECTION_GNSV = 2
} lf_trace_projection;

#define LF_TRACE_MAX_RECORDS ((size_t)64u)

uint64_t lf_trace_fnv1a64_update(uint64_t state, const void *bytes,
                                 size_t count);
uint64_t lf_trace_fnv1a64(const void *bytes, size_t count);
uint64_t lf_trace_video_digest(const uint8_t *pixels, size_t stride_bytes,
                               size_t row_bytes, uint32_t height);
uint64_t lf_trace_audio_digest(const int16_t *samples, size_t sample_count);

int lf_trace_open(lf_trace *trace, const char *path);
int lf_trace_config(lf_trace *trace, const char *configuration_id);
int lf_trace_write(lf_trace *trace, const lf_trace_record *record);
int lf_trace_sram(lf_trace *trace, const uint8_t bytes[6]);
int lf_trace_close(lf_trace *trace);

/* Strict reader for canonical trace bytes this project produced. It requires
 * the header, one CONFIG, contiguous records from zero and one SRAM record,
 * and rejects a malformed or oversized buffer. */
int lf_trace_parse_bytes(const char *data, size_t size,
                         lf_trace_record *records, size_t capacity,
                         size_t *out_count);

/* Exact record equality includes the provider progress counters. The
 * projection equality ignores `units`, `core_ticks` and `core_ticks_valid`,
 * which a snapshot restore resets, and compares the fields each channel can
 * legitimately continue. */
int lf_trace_record_equal(const lf_trace_record *left,
                          const lf_trace_record *right);
int lf_trace_projection_equal(const lf_trace_record *restored,
                              const lf_trace_record *control,
                              lf_trace_projection projection);

#ifdef __cplusplus
}
#endif

#endif /* GLUEYNEO_LF_TRACE_H */
