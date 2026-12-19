/* SPDX-License-Identifier: MIT */
/* Deterministic host model for the test-only provider harness.
 *
 * The host owns the public fixture bundle, the canary-guarded video and audio
 * buffers, the fixed input schedule, the staged save commit/ack model and the
 * bounded media readback. It never includes a provider-private header and it
 * never calls a native gn_* symbol. */
#ifndef GLUEYNEO_LF_HOST_H
#define GLUEYNEO_LF_HOST_H

#include "glueyneo/gn_lf.h"
#include "glueyneo/glueyneo.h"

#include <stddef.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

#define LF_HOST_FRAME_BUDGET 6u
#define LF_HOST_VIDEO_CANARY_BYTES ((size_t)16u)
#define LF_HOST_AUDIO_CANARY_SAMPLES ((size_t)8u)
#define LF_HOST_VIDEO_WIDTH 320u
#define LF_HOST_VIDEO_HEIGHT 224u
#define LF_HOST_XRGB_STRIDE ((size_t)1280u)
#define LF_HOST_RGB24_STRIDE ((size_t)992u)
#define LF_HOST_RGB24_ROW_BYTES ((size_t)960u)
#define LF_HOST_AUDIO_SAMPLES ((size_t)1624u)
#define LF_HOST_SRAM_COUNT ((size_t)6u)
#define LF_HOST_SAVE_CAPACITY \
    (GN_MVS_SAVE_HEADER_V1_BYTES + GN_MVS_SAVE_PAYLOAD_V1_BYTES)
#define LF_HOST_SNAPSHOT_MAX_BYTES ((size_t)64u * 1024u * 1024u)
#define LF_HOST_META_MAX_BYTES ((size_t)8192u)
#define LF_HOST_TRACE_MAX_BYTES ((size_t)1u * 1024u * 1024u)

typedef struct lf_host_buffers {
    uint8_t *video;
    size_t video_capacity;
    size_t video_allocation;
    size_t video_stride;
    size_t video_row_bytes;
    int16_t *audio;
    size_t audio_capacity;
    size_t audio_allocation;
    uint8_t *save_envelope;
    uint8_t *save_stage;
} lf_host_buffers;

/* The public fixture bundle, built once in memory per process. */
int lf_host_bundle_build(uint8_t **out_bundle, size_t *out_size);
void lf_host_bundle_free(uint8_t *bundle);

int lf_host_buffers_init(lf_host_buffers *buffers, size_t stride,
                         size_t row_bytes, size_t audio_samples);
void lf_host_buffers_free(lf_host_buffers *buffers);
void lf_host_refill_video(lf_host_buffers *buffers);
void lf_host_frame_request(const lf_host_buffers *buffers, uint32_t units,
                           lf_run_request *request);

/* Frames 0-1 hold P1 A, frame 2 holds nothing, frame 3 holds P1 B and frames
 * 4-5 hold nothing. */
uint32_t lf_host_schedule_input(uint32_t frame);

int lf_host_padding_intact(const lf_host_buffers *buffers);
int lf_host_tail_intact(const lf_host_buffers *buffers);
int lf_host_audio_canary_intact(const lf_host_buffers *buffers,
                                size_t produced_samples);

/* Harness-local XRGB to RGB24 conversion digest. This is deliberately not the
 * adapter's converter: it derives the expected RGB24 visible bytes from the
 * provider's own XRGB frame so a swapped-channel mutant cannot pass. */
uint64_t lf_host_rgb24_digest_from_xrgb(const uint8_t *xrgb,
                                        size_t xrgb_stride);

int lf_host_snapshot_capture(lf_instance *instance, uint8_t **out_snapshot,
                             size_t *out_size);
void lf_host_snapshot_free(uint8_t *snapshot);

/* Export into the caller buffer, publish the envelope through a bounded
 * staging file, read it back, compare the read-back bytes and only then let
 * the caller ack. A failed or short store/read fails the commit. */
int lf_host_save_export(lf_instance *instance, lf_host_buffers *buffers,
                        gn_lf_save_receipt *receipt, size_t *out_extent,
                        const char *stage_path);
int lf_host_save_ack(lf_instance *instance,
                     const gn_lf_save_receipt *receipt);
int lf_host_save_read_sram(const uint8_t *envelope, size_t extent,
                           uint8_t out[LF_HOST_SRAM_COUNT]);

int lf_host_media_copy(lf_instance *instance, lf_host_buffers *buffers,
                       lf_media_info *info);
int lf_host_media_read_sram(const uint8_t *envelope, size_t extent,
                            uint8_t out[LF_HOST_SRAM_COUNT]);

/* Bounded file I/O for process evidence. Writes use exclusive create with
 * POSIX O_CREAT|O_EXCL|O_NOFOLLOW and mode 0o600 (the Windows equivalent uses
 * exclusive sharing). Reads reject a non-regular file, a symlink, an oversized
 * file and any file that grows during the read. */
int lf_host_write_file(const char *path, const void *bytes, size_t size);
int lf_host_read_file(const char *path, void *buffer, size_t capacity,
                      size_t max_size, size_t *out_size);

/* Host wall-clock nanoseconds since the Unix epoch and the process id, used
 * only to bind process evidence, never for emulated time. */
uint64_t lf_host_now_ns(void);
uint32_t lf_host_process_id(void);

#ifdef __cplusplus
}
#endif

#endif /* GLUEYNEO_LF_HOST_H */
