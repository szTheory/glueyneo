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
    if (length < 0 || (size_t)length >= sizeof(line)) return 0;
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
    if (length < 0 || (size_t)length >= sizeof(line)) return 0;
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
    if (length < 0 || (size_t)length >= sizeof(line)) return 0;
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

static int lf_trace_parse_digits(const char **cursor, uint64_t *out) {
    const char *p = *cursor;
    if (*p < '0' || *p > '9') return 0;
    uint64_t value = 0u;
    while (*p >= '0' && *p <= '9') {
        const uint64_t digit = (uint64_t)(*p - '0');
        if (value > (UINT64_MAX - digit) / UINT64_C(10)) return 0;
        value = value * UINT64_C(10) + digit;
        ++p;
    }
    *out = value;
    *cursor = p;
    return 1;
}

static int lf_trace_parse_u64(const char *text, uint64_t *out) {
    const char *cursor = text;
    uint64_t value = 0u;
    if (!lf_trace_parse_digits(&cursor, &value) || *cursor != '\0') return 0;
    *out = value;
    return 1;
}

static int lf_trace_parse_field(const char **cursor, const char *key,
                                char *value, size_t capacity) {
    const char *p = *cursor;
    if (*p != ' ') return 0;
    ++p;
    const size_t key_length = strlen(key);
    if (strncmp(p, key, key_length) != 0 || p[key_length] != '=') return 0;
    p += key_length + 1u;
    const char *end = p;
    while (*end != '\0' && *end != ' ') ++end;
    const size_t length = (size_t)(end - p);
    if (length == 0u || length >= capacity) return 0;
    memcpy(value, p, length);
    value[length] = '\0';
    *cursor = end;
    return 1;
}

static int lf_trace_parse_phase(const char *text, lf_trace_phase *out) {
    for (uint32_t phase = (uint32_t)LF_TRACE_PHASE_ADVANCE;
         phase <= (uint32_t)LF_TRACE_PHASE_DESTROY; ++phase) {
        const char *name = lf_trace_phase_name((lf_trace_phase)phase);
        if (name != NULL && strcmp(text, name) == 0) {
            *out = (lf_trace_phase)phase;
            return 1;
        }
    }
    return 0;
}

static int lf_trace_parse_digest(const char *text, int *present, uint64_t *out) {
    if (strcmp(text, "-") == 0) {
        *present = 0;
        *out = 0u;
        return 1;
    }
    if (strlen(text) != 16u) return 0;
    uint64_t value = 0u;
    for (size_t index = 0u; index < 16u; ++index) {
        const char digit = text[index];
        uint64_t nibble = 0u;
        if (digit >= '0' && digit <= '9')
            nibble = (uint64_t)(digit - '0');
        else if (digit >= 'a' && digit <= 'f')
            nibble = (uint64_t)(digit - 'a' + 10);
        else
            return 0;
        value = (value << 4) | nibble;
    }
    *present = 1;
    *out = value;
    return 1;
}

static int lf_trace_parse_number_field(const char **cursor, const char *key,
                                       uint64_t *out) {
    char value[32];
    uint64_t number = 0u;
    if (!lf_trace_parse_field(cursor, key, value, sizeof(value)) ||
        !lf_trace_parse_u64(value, &number))
        return 0;
    *out = number;
    return 1;
}

static int lf_trace_parse_record(const char *line, lf_trace_record *record) {
    memset(record, 0, sizeof(*record));
    const char *cursor = line;
    uint64_t number = 0u;
    if (!lf_trace_parse_digits(&cursor, &number)) return 0;
    record->index = number;

    char value[32];
    if (!lf_trace_parse_field(&cursor, "phase", value, sizeof(value)) ||
        !lf_trace_parse_phase(value, &record->phase))
        return 0;
    if (!lf_trace_parse_number_field(&cursor, "status", &number)) return 0;
    record->status = (uint32_t)number;
    if (!lf_trace_parse_number_field(&cursor, "requested", &record->requested))
        return 0;
    if (!lf_trace_parse_number_field(&cursor, "actual", &record->actual))
        return 0;
    if (!lf_trace_parse_number_field(&cursor, "overshoot", &record->overshoot))
        return 0;
    if (!lf_trace_parse_number_field(&cursor, "sampled", &record->sampled))
        return 0;
    if (!lf_trace_parse_number_field(&cursor, "video_valid",
                                     &record->video_valid))
        return 0;
    if (!lf_trace_parse_number_field(&cursor, "audio_valid",
                                     &record->audio_valid))
        return 0;
    if (!lf_trace_parse_number_field(&cursor, "video_extent",
                                     &record->video_extent))
        return 0;
    if (!lf_trace_parse_number_field(&cursor, "audio_samples",
                                     &record->audio_samples))
        return 0;
    if (!lf_trace_parse_number_field(&cursor, "units", &record->units))
        return 0;
    if (!lf_trace_parse_number_field(&cursor, "core_ticks",
                                     &record->core_ticks))
        return 0;
    if (!lf_trace_parse_number_field(&cursor, "core_ticks_valid",
                                     &record->core_ticks_valid))
        return 0;
    if (!lf_trace_parse_number_field(&cursor, "stop", &record->stop))
        return 0;
    if (!lf_trace_parse_field(&cursor, "video_xrgb", value, sizeof(value)) ||
        !lf_trace_parse_digest(value, &record->has_video_xrgb,
                               &record->video_xrgb))
        return 0;
    if (!lf_trace_parse_field(&cursor, "video_rgb24", value, sizeof(value)) ||
        !lf_trace_parse_digest(value, &record->has_video_rgb24,
                               &record->video_rgb24))
        return 0;
    if (!lf_trace_parse_field(&cursor, "audio", value, sizeof(value)) ||
        !lf_trace_parse_digest(value, &record->has_audio, &record->audio))
        return 0;
    return *cursor == '\0';
}

static int lf_trace_next_line(const char **cursor, const char **line,
                              size_t *length, const char *end) {
    const char *start = *cursor;
    if (start >= end) return 0;
    const char *newline = (const char *)memchr(start, '\n',
                                               (size_t)(end - start));
    const char *line_end = newline != NULL ? newline : end;
    *line = start;
    *length = (size_t)(line_end - start);
    *cursor = newline != NULL ? newline + 1 : end;
    return 1;
}

int lf_trace_parse_bytes(const char *data, size_t size,
                         lf_trace_record *records, size_t capacity,
                         size_t *out_count) {
    if (data == NULL || records == NULL || out_count == NULL || size == 0u ||
        size > LF_TRACE_MAX_BYTES)
        return 0;
    const char *cursor = data;
    const char *end = data + size;
    const char *line = NULL;
    size_t length = 0u;
    int header = 0;
    int config = 0;
    int sram = 0;
    size_t count = 0u;
    while (lf_trace_next_line(&cursor, &line, &length, end)) {
        if (length == 0u) continue;
        if (length >= 512u) return 0;
        char buffer[512];
        memcpy(buffer, line, length);
        buffer[length] = '\0';
        if (header == 0) {
            if (strcmp(buffer, "LFTRACE 1") != 0) return 0;
            header = 1;
        } else if (strncmp(buffer, "CONFIG ", 7u) == 0) {
            if (config != 0 || count != 0u) return 0;
            config = 1;
        } else if (strncmp(buffer, "SRAM ", 5u) == 0) {
            if (sram != 0) return 0;
            const char *hex = buffer + 5;
            if (strlen(hex) != 12u) return 0;
            for (size_t index = 0u; index < 12u; ++index) {
                if (!((hex[index] >= '0' && hex[index] <= '9') ||
                      (hex[index] >= 'a' && hex[index] <= 'f')))
                    return 0;
            }
            sram = 1;
        } else if (strncmp(buffer, "REC ", 4u) == 0) {
            if (sram != 0 || count >= capacity ||
                count >= LF_TRACE_MAX_RECORDS)
                return 0;
            if (!lf_trace_parse_record(buffer + 4, &records[count])) return 0;
            if (records[count].index != count) return 0;
            ++count;
        } else {
            return 0;
        }
    }
    if (header == 0 || config == 0 || sram == 0 || count == 0u) return 0;
    *out_count = count;
    return 1;
}

int lf_trace_record_equal(const lf_trace_record *left,
                          const lf_trace_record *right) {
    if (left == NULL || right == NULL) return 0;
    return left->index == right->index && left->phase == right->phase &&
           left->status == right->status &&
           left->requested == right->requested &&
           left->actual == right->actual &&
           left->overshoot == right->overshoot &&
           left->sampled == right->sampled &&
           left->video_valid == right->video_valid &&
           left->audio_valid == right->audio_valid &&
           left->video_extent == right->video_extent &&
           left->audio_samples == right->audio_samples &&
           left->units == right->units &&
           left->core_ticks == right->core_ticks &&
           left->core_ticks_valid == right->core_ticks_valid &&
           left->stop == right->stop &&
           left->has_video_xrgb == right->has_video_xrgb &&
           left->video_xrgb == right->video_xrgb &&
           left->has_video_rgb24 == right->has_video_rgb24 &&
           left->video_rgb24 == right->video_rgb24 &&
           left->has_audio == right->has_audio && left->audio == right->audio;
}

int lf_trace_projection_equal(const lf_trace_record *restored,
                              const lf_trace_record *control,
                              lf_trace_projection projection) {
    if (restored == NULL || control == NULL) return 0;
    if (restored->phase != control->phase ||
        restored->status != control->status ||
        restored->requested != control->requested ||
        restored->actual != control->actual ||
        restored->overshoot != control->overshoot ||
        restored->sampled != control->sampled || restored->stop != control->stop)
        return 0;
    if (projection == LF_TRACE_PROJECTION_GNSV) return 1;
    if (restored->video_valid != control->video_valid ||
        restored->audio_valid != control->audio_valid ||
        restored->video_extent != control->video_extent ||
        restored->audio_samples != control->audio_samples ||
        restored->has_video_xrgb != control->has_video_xrgb ||
        restored->video_xrgb != control->video_xrgb ||
        restored->has_video_rgb24 != control->has_video_rgb24 ||
        restored->video_rgb24 != control->video_rgb24 ||
        restored->has_audio != control->has_audio ||
        restored->audio != control->audio)
        return 0;
    return 1;
}
