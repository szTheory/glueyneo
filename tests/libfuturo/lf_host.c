/* SPDX-License-Identifier: MIT */
#if !defined(_WIN32) && !defined(_POSIX_C_SOURCE)
#define _POSIX_C_SOURCE 200809L
#endif
#include "lf_host.h"

#include "lf_dispatch.h"
#include "lf_trace.h"

#include <stdlib.h>
#include <string.h>
#include <time.h>

#if defined(_WIN32)
#include <fcntl.h>
#include <io.h>
#include <process.h>
#include <share.h>
#include <sys/stat.h>
#else
#include <fcntl.h>
#include <sys/stat.h>
#include <unistd.h>
#endif

/* The public fixture builder. It is linked from tests/fixture and builds the
 * same in-memory GNMV v3 bundle the native reference consumes. */
extern size_t public_save_guest_size(void);
extern int public_save_guest_build(uint8_t *bundle, size_t capacity);

static const uint32_t lf_host_sram_offsets[LF_HOST_SRAM_COUNT] = {
    0u, 1u, 0x1234u, 0x1235u, 0xfffeu, 0xffffu
};

int lf_host_bundle_build(uint8_t **out_bundle, size_t *out_size) {
    if (out_bundle == NULL || out_size == NULL) return 0;
    const size_t size = public_save_guest_size();
    if (size == 0u) return 0;
    uint8_t *bundle = (uint8_t *)malloc(size);
    if (bundle == NULL) return 0;
    if (!public_save_guest_build(bundle, size)) {
        free(bundle);
        return 0;
    }
    *out_bundle = bundle;
    *out_size = size;
    return 1;
}

void lf_host_bundle_free(uint8_t *bundle) {
    free(bundle);
}

int lf_host_buffers_init(lf_host_buffers *buffers, size_t stride,
                         size_t row_bytes, size_t audio_samples) {
    if (buffers == NULL || stride < row_bytes ||
        stride > (SIZE_MAX - row_bytes) / (size_t)(LF_HOST_VIDEO_HEIGHT - 1u))
        return 0;
    memset(buffers, 0, sizeof(*buffers));
    buffers->video_stride = stride;
    buffers->video_row_bytes = row_bytes;
    /* The caller capacity spans every full stride row, including the last
     * row's padding. The provider preflights and reports its own smaller
     * required extent, which the harness asserts separately. */
    if (stride > SIZE_MAX / (size_t)LF_HOST_VIDEO_HEIGHT) return 0;
    buffers->video_capacity = stride * (size_t)LF_HOST_VIDEO_HEIGHT;
    if (buffers->video_capacity > SIZE_MAX - LF_HOST_VIDEO_CANARY_BYTES)
        return 0;
    buffers->video_allocation =
        buffers->video_capacity + LF_HOST_VIDEO_CANARY_BYTES;
    buffers->audio_capacity = audio_samples;
    buffers->audio_allocation = audio_samples + LF_HOST_AUDIO_CANARY_SAMPLES;
    buffers->video = (uint8_t *)malloc(buffers->video_allocation);
    buffers->audio =
        (int16_t *)malloc(buffers->audio_allocation * sizeof(int16_t));
    buffers->save_envelope = (uint8_t *)malloc(LF_HOST_SAVE_CAPACITY);
    buffers->save_stage = (uint8_t *)malloc(LF_HOST_SAVE_CAPACITY);
    if (buffers->video == NULL || buffers->audio == NULL ||
        buffers->save_envelope == NULL || buffers->save_stage == NULL) {
        lf_host_buffers_free(buffers);
        return 0;
    }
    memset(buffers->video, 0xa5, buffers->video_allocation);
    memset(buffers->audio, 0x5a,
           buffers->audio_allocation * sizeof(int16_t));
    memset(buffers->save_envelope, 0, LF_HOST_SAVE_CAPACITY);
    memset(buffers->save_stage, 0, LF_HOST_SAVE_CAPACITY);
    return 1;
}

void lf_host_buffers_free(lf_host_buffers *buffers) {
    if (buffers == NULL) return;
    free(buffers->video);
    free(buffers->audio);
    free(buffers->save_envelope);
    free(buffers->save_stage);
    memset(buffers, 0, sizeof(*buffers));
}

void lf_host_refill_video(lf_host_buffers *buffers) {
    if (buffers == NULL || buffers->video == NULL) return;
    memset(buffers->video, 0xa5, buffers->video_allocation);
}

void lf_host_frame_request(const lf_host_buffers *buffers, uint32_t units,
                           lf_run_request *request) {
    if (buffers == NULL || request == NULL) return;
    memset(request, 0, sizeof(*request));
    request->struct_size = sizeof(*request);
    request->work_units = units;
    request->video_data = buffers->video;
    request->video_capacity_bytes = buffers->video_capacity;
    request->video_stride_bytes = buffers->video_stride;
    request->audio_data = buffers->audio;
    request->audio_capacity_samples = buffers->audio_capacity;
}

uint32_t lf_host_schedule_input(uint32_t frame) {
    switch (frame) {
        case 0u:
        case 1u:
            return GN_MVS_INPUT_P1_A;
        case 3u:
            return GN_MVS_INPUT_P1_B;
        default:
            return 0u;
    }
}

int lf_host_padding_intact(const lf_host_buffers *buffers) {
    if (buffers == NULL || buffers->video == NULL) return 0;
    for (size_t y = 0u; y < LF_HOST_VIDEO_HEIGHT; ++y) {
        const size_t row = y * buffers->video_stride;
        for (size_t x = buffers->video_row_bytes; x < buffers->video_stride;
             ++x) {
            if (buffers->video[row + x] != 0xa5u) return 0;
        }
    }
    return 1;
}

int lf_host_tail_intact(const lf_host_buffers *buffers) {
    if (buffers == NULL || buffers->video == NULL) return 0;
    for (size_t index = buffers->video_capacity;
         index < buffers->video_allocation; ++index) {
        if (buffers->video[index] != 0xa5u) return 0;
    }
    return 1;
}

int lf_host_audio_canary_intact(const lf_host_buffers *buffers,
                                size_t produced_samples) {
    if (buffers == NULL || buffers->audio == NULL) return 0;
    if (produced_samples > buffers->audio_allocation) return 0;
    const uint8_t *bytes = (const uint8_t *)buffers->audio;
    for (size_t index = produced_samples; index < buffers->audio_allocation;
         ++index) {
        if (bytes[index * sizeof(int16_t)] != 0x5au ||
            bytes[index * sizeof(int16_t) + 1u] != 0x5au)
            return 0;
    }
    return 1;
}

uint64_t lf_host_rgb24_digest_from_xrgb(const uint8_t *xrgb,
                                        size_t xrgb_stride) {
    uint64_t state = LF_TRACE_FNV_BASIS;
    for (uint32_t y = 0u; y < LF_HOST_VIDEO_HEIGHT; ++y) {
        const uint8_t *row = xrgb + (size_t)y * xrgb_stride;
        for (uint32_t x = 0u; x < LF_HOST_VIDEO_WIDTH; ++x) {
            uint32_t pixel = 0u;
            memcpy(&pixel, row + (size_t)x * sizeof(pixel), sizeof(pixel));
            uint8_t rgb[3];
            rgb[0] = (uint8_t)((pixel >> 16) & UINT32_C(0xff));
            rgb[1] = (uint8_t)((pixel >> 8) & UINT32_C(0xff));
            rgb[2] = (uint8_t)(pixel & UINT32_C(0xff));
            state = lf_trace_fnv1a64_update(state, rgb, sizeof(rgb));
        }
    }
    return state;
}

int lf_host_snapshot_capture(lf_instance *instance, uint8_t **out_snapshot,
                             size_t *out_size) {
    if (out_snapshot == NULL || out_size == NULL) return 0;
    *out_snapshot = NULL;
    *out_size = 0u;
    size_t required = 0u;
    if (lf_get_snapshot_size(instance, &required) != LF_OK || required == 0u)
        return 0;
    uint8_t *snapshot = (uint8_t *)malloc(required);
    if (snapshot == NULL) return 0;
    if (lf_capture_snapshot(instance, snapshot, required) != LF_OK) {
        free(snapshot);
        return 0;
    }
    *out_snapshot = snapshot;
    *out_size = required;
    return 1;
}

void lf_host_snapshot_free(uint8_t *snapshot) {
    free(snapshot);
}

int lf_host_save_export(lf_instance *instance, lf_host_buffers *buffers,
                        gn_lf_save_receipt *receipt, size_t *out_extent,
                        const char *stage_path) {
    if (buffers == NULL || receipt == NULL || out_extent == NULL ||
        stage_path == NULL)
        return 0;
    size_t extent = 0u;
    gn_lf_error_detail detail;
    memset(&detail, 0, sizeof(detail));
    memset(receipt, 0, sizeof(*receipt));
    if (lf_save_export(instance, buffers->save_envelope, LF_HOST_SAVE_CAPACITY,
                       &extent, receipt, sizeof(*receipt), &detail,
                       sizeof(detail)) != LF_OK)
        return 0;
    if (extent != LF_HOST_SAVE_CAPACITY) return 0;
    /* Host commit model: publish the exported envelope through a bounded
     * staging store and read it back before acking. The digest comparison
     * binds the exported bytes to the bytes the store returned, so a short,
     * truncated or corrupt read fails the commit. */
    if (!lf_host_write_file(stage_path, buffers->save_envelope, extent))
        return 0;
    size_t staged = 0u;
    if (!lf_host_read_file(stage_path, buffers->save_stage,
                           LF_HOST_SAVE_CAPACITY, LF_HOST_SAVE_CAPACITY,
                           &staged) || staged != extent)
        return 0;
    if (lf_trace_fnv1a64(buffers->save_envelope, extent) !=
        lf_trace_fnv1a64(buffers->save_stage, extent))
        return 0;
    *out_extent = extent;
    return 1;
}

int lf_host_save_ack(lf_instance *instance,
                     const gn_lf_save_receipt *receipt) {
    if (receipt == NULL) return 0;
    gn_lf_error_detail detail;
    memset(&detail, 0, sizeof(detail));
    return lf_save_ack(instance, receipt, sizeof(*receipt), &detail,
                       sizeof(detail)) == LF_OK;
}

int lf_host_save_read_sram(const uint8_t *envelope, size_t extent,
                           uint8_t out[LF_HOST_SRAM_COUNT]) {
    if (envelope == NULL || out == NULL ||
        extent < LF_HOST_SAVE_CAPACITY)
        return 0;
    const uint8_t *payload = envelope + GN_MVS_SAVE_HEADER_V1_BYTES;
    for (size_t index = 0u; index < LF_HOST_SRAM_COUNT; ++index) {
        out[index] = payload[lf_host_sram_offsets[index]];
    }
    return 1;
}

int lf_host_media_copy(lf_instance *instance, lf_host_buffers *buffers,
                       lf_media_info *info) {
    if (buffers == NULL || info == NULL) return 0;
    memset(info, 0, sizeof(*info));
    info->struct_size = sizeof(*info);
    return lf_copy_media(instance, buffers->save_envelope, LF_HOST_SAVE_CAPACITY,
                         info) == LF_OK;
}

int lf_host_media_read_sram(const uint8_t *envelope, size_t extent,
                            uint8_t out[LF_HOST_SRAM_COUNT]) {
    return lf_host_save_read_sram(envelope, extent, out);
}

#if defined(_WIN32)
typedef struct _stat64 lf_host_stat;
#define LF_HOST_FSTAT(descriptor, info) _fstat64((descriptor), (info))
#define LF_HOST_ISREG(info) (((info).st_mode & _S_IFREG) != 0)
#define LF_HOST_CLOSE _close
#else
typedef struct stat lf_host_stat;
#define LF_HOST_FSTAT(descriptor, info) fstat((descriptor), (info))
#define LF_HOST_ISREG(info) S_ISREG((info).st_mode)
#define LF_HOST_CLOSE close
#endif

static long long lf_host_read_fd(int descriptor, void *buffer, size_t count) {
#if defined(_WIN32)
    return (long long)_read(descriptor, buffer, (unsigned)count);
#else
    return (long long)read(descriptor, buffer, count);
#endif
}

static long long lf_host_write_fd(int descriptor, const void *buffer,
                                  size_t count) {
#if defined(_WIN32)
    return (long long)_write(descriptor, buffer, (unsigned)count);
#else
    return (long long)write(descriptor, buffer, count);
#endif
}

static int lf_host_open_exclusive(const char *path) {
#if defined(_WIN32)
    int descriptor = -1;
    const errno_t status =
        _sopen_s(&descriptor, path,
                 _O_WRONLY | _O_CREAT | _O_EXCL | _O_BINARY, _SH_DENYWR,
                 _S_IREAD | _S_IWRITE);
    return status == 0 ? descriptor : -1;
#else
    int flags = O_WRONLY | O_CREAT | O_EXCL;
#ifdef O_NOFOLLOW
    flags |= O_NOFOLLOW;
#endif
    return open(path, flags, S_IRUSR | S_IWUSR);
#endif
}

static int lf_host_open_readonly(const char *path) {
#if defined(_WIN32)
    int descriptor = -1;
    const errno_t status =
        _sopen_s(&descriptor, path, _O_RDONLY | _O_BINARY, _SH_DENYWR, 0);
    return status == 0 ? descriptor : -1;
#else
    int flags = O_RDONLY;
#ifdef O_NOFOLLOW
    flags |= O_NOFOLLOW;
#endif
    return open(path, flags);
#endif
}

int lf_host_write_file(const char *path, const void *bytes, size_t size) {
    if (path == NULL || (bytes == NULL && size != 0u)) return 0;
    const int descriptor = lf_host_open_exclusive(path);
    if (descriptor < 0) return 0;
    const uint8_t *cursor = (const uint8_t *)bytes;
    size_t written = 0u;
    while (written < size) {
        const long long count =
            lf_host_write_fd(descriptor, cursor + written, size - written);
        if (count <= 0) {
            (void)LF_HOST_CLOSE(descriptor);
            return 0;
        }
        written += (size_t)count;
    }
    return LF_HOST_CLOSE(descriptor) == 0;
}

int lf_host_read_file(const char *path, void *buffer, size_t capacity,
                      size_t max_size, size_t *out_size) {
    if (path == NULL || buffer == NULL || out_size == NULL ||
        max_size > capacity)
        return 0;
    const int descriptor = lf_host_open_readonly(path);
    if (descriptor < 0) return 0;
    lf_host_stat info;
    memset(&info, 0, sizeof(info));
    if (LF_HOST_FSTAT(descriptor, &info) != 0 || !LF_HOST_ISREG(info) ||
        info.st_size < 0 || (uintmax_t)info.st_size > max_size) {
        (void)LF_HOST_CLOSE(descriptor);
        return 0;
    }
    const size_t size = (size_t)info.st_size;
    size_t read_bytes = 0u;
    while (read_bytes < size) {
        const long long count =
            lf_host_read_fd(descriptor, (uint8_t *)buffer + read_bytes,
                            size - read_bytes);
        if (count <= 0) {
            (void)LF_HOST_CLOSE(descriptor);
            return 0;
        }
        read_bytes += (size_t)count;
    }
    uint8_t extra = 0u;
    if (lf_host_read_fd(descriptor, &extra, 1u) != 0) {
        (void)LF_HOST_CLOSE(descriptor);
        return 0;
    }
    if (LF_HOST_CLOSE(descriptor) != 0) return 0;
    *out_size = size;
    return 1;
}

uint64_t lf_host_now_ns(void) {
    struct timespec now;
    memset(&now, 0, sizeof(now));
    if (timespec_get(&now, TIME_UTC) != TIME_UTC) return 0u;
    return (uint64_t)now.tv_sec * UINT64_C(1000000000) +
           (uint64_t)now.tv_nsec;
}

uint32_t lf_host_process_id(void) {
#if defined(_WIN32)
    return (uint32_t)_getpid();
#else
    return (uint32_t)getpid();
#endif
}
