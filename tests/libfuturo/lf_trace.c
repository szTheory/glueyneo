/* SPDX-License-Identifier: MIT */
#if !defined(_WIN32) && !defined(_POSIX_C_SOURCE)
#define _POSIX_C_SOURCE 200809L
#endif
#include "lf_trace.h"

#include <inttypes.h>
#include <string.h>

#if defined(_WIN32)
#include <fcntl.h>
#include <io.h>
#include <share.h>
#include <sys/stat.h>
#else
#include <fcntl.h>
#include <sys/stat.h>
#include <unistd.h>
#endif

static const char *lf_trace_phase_name(lf_trace_phase phase) {
    switch (phase) {
        case LF_TRACE_PHASE_ADVANCE: return "advance";
        case LF_TRACE_PHASE_REJECT: return "reject";
        case LF_TRACE_PHASE_SNAPSHOT: return "snapshot";
        case LF_TRACE_PHASE_RESTORE: return "restore";
        case LF_TRACE_PHASE_SAVE: return "save";
        case LF_TRACE_PHASE_DESTROY: return "destroy";
        default: return NULL;
    }
}

uint64_t lf_trace_fnv1a64_update(uint64_t state, const void *bytes,
                                 size_t count) {
    const uint8_t *cursor = (const uint8_t *)bytes;
    for (size_t index = 0u; index < count; ++index) {
        state ^= (uint64_t)cursor[index];
        state *= LF_TRACE_FNV_PRIME;
    }
    return state;
}

uint64_t lf_trace_fnv1a64(const void *bytes, size_t count) {
    return lf_trace_fnv1a64_update(LF_TRACE_FNV_BASIS, bytes, count);
}

uint64_t lf_trace_video_digest(const uint8_t *pixels, size_t stride_bytes,
                               size_t row_bytes, uint32_t height) {
    uint64_t state = LF_TRACE_FNV_BASIS;
    for (uint32_t y = 0u; y < height; ++y) {
        state = lf_trace_fnv1a64_update(
            state, pixels + (size_t)y * stride_bytes, row_bytes);
    }
    return state;
}

uint64_t lf_trace_audio_digest(const int16_t *samples, size_t sample_count) {
    return lf_trace_fnv1a64(samples, sample_count * sizeof(int16_t));
}

static int lf_trace_open_exclusive(const char *path) {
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

static FILE *lf_trace_fdopen(int descriptor) {
#if defined(_WIN32)
    return _fdopen(descriptor, "wb");
#else
    return fdopen(descriptor, "w");
#endif
}

static int lf_trace_append(lf_trace *trace, const char *text, int length) {
    if (trace->failed != 0) return 0;
    if (length < 0) {
        trace->failed = 1;
        return 0;
    }
    const size_t written = (size_t)length;
    if (trace->bytes > LF_TRACE_MAX_BYTES ||
        written > LF_TRACE_MAX_BYTES - trace->bytes) {
        trace->failed = 1;
        return 0;
    }
    if (fwrite(text, 1u, written, trace->file) != written) {
        trace->failed = 1;
        return 0;
    }
    trace->bytes += written;
    return 1;
}

int lf_trace_open(lf_trace *trace, const char *path) {
    if (trace == NULL || path == NULL) return 0;
    memset(trace, 0, sizeof(*trace));
    const int descriptor = lf_trace_open_exclusive(path);
    if (descriptor < 0) return 0;
    trace->file = lf_trace_fdopen(descriptor);
    if (trace->file == NULL) {
#if defined(_WIN32)
        (void)_close(descriptor);
#else
        (void)close(descriptor);
#endif
        return 0;
    }
    static const char header[] = "LFTRACE 1\n";
    return lf_trace_append(trace, header, (int)(sizeof(header) - 1u));
}

int lf_trace_config(lf_trace *trace, const char *configuration_id) {
    if (trace == NULL || configuration_id == NULL) return 0;
    char line[128];
    const int length = snprintf(line, sizeof(line), "CONFIG %s\n",
                                configuration_id);
    return lf_trace_append(trace, line, length);
}

static int lf_trace_digest(char *buffer, size_t capacity, int present,
                           uint64_t digest) {
    if (present == 0) return snprintf(buffer, capacity, "-");
    return snprintf(buffer, capacity, "%016" PRIx64, digest);
}

int lf_trace_write(lf_trace *trace, const lf_trace_record *record) {
    if (trace == NULL || record == NULL) return 0;
    const char *phase = lf_trace_phase_name(record->phase);
    if (phase == NULL) return 0;
    char video_xrgb[17];
    char video_rgb24[17];
    char audio[17];
    (void)lf_trace_digest(video_xrgb, sizeof(video_xrgb),
                          record->has_video_xrgb, record->video_xrgb);
    (void)lf_trace_digest(video_rgb24, sizeof(video_rgb24),
                          record->has_video_rgb24, record->video_rgb24);
    (void)lf_trace_digest(audio, sizeof(audio), record->has_audio,
                          record->audio);
    char line[512];
    const int length = snprintf(
        line, sizeof(line),
        "REC %" PRIu64
        " phase=%s status=%" PRIu32 " requested=%" PRIu64
        " actual=%" PRIu64 " overshoot=%" PRIu64 " sampled=%" PRIu64
        " video_valid=%" PRIu64 " audio_valid=%" PRIu64
        " video_extent=%" PRIu64 " audio_samples=%" PRIu64
        " units=%" PRIu64 " core_ticks=%" PRIu64
        " core_ticks_valid=%" PRIu64 " stop=%" PRIu64
        " video_xrgb=%s video_rgb24=%s audio=%s\n",
        trace->next_index, phase, record->status, record->requested,
        record->actual, record->overshoot, record->sampled,
        record->video_valid, record->audio_valid, record->video_extent,
        record->audio_samples, record->units, record->core_ticks,
        record->core_ticks_valid, record->stop, video_xrgb, video_rgb24,
        audio);
    if (!lf_trace_append(trace, line, length)) return 0;
    ++trace->next_index;
    return 1;
}

int lf_trace_sram(lf_trace *trace, const uint8_t bytes[6]) {
    if (trace == NULL || bytes == NULL) return 0;
    char line[32];
    const int length = snprintf(line, sizeof(line),
                                "SRAM %02x%02x%02x%02x%02x%02x\n", bytes[0],
                                bytes[1], bytes[2], bytes[3], bytes[4],
                                bytes[5]);
    return lf_trace_append(trace, line, length);
}

int lf_trace_close(lf_trace *trace) {
    if (trace == NULL) return 0;
    int ok = trace->failed == 0;
    if (trace->file != NULL) {
        if (fclose(trace->file) != 0) ok = 0;
        trace->file = NULL;
    } else {
        ok = 0;
    }
    return ok;
}
