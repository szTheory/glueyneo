/* SPDX-License-Identifier: MIT */
#include "mvs_archive.h"
#include "mvs_set_catalog.h"
#include "neogeo_cmc.h"
#include "glueyneo/glueyneo.h"
#include <zlib.h>

#include <limits.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#if defined(GLUEYNEO_SDK_TEST_HOOKS)
#include <stdatomic.h>
#include <stdio.h>
#elif defined(MVS_IMPORT_TEST_IDENTITIES)
#include <stdio.h>
#endif

#define IMPORT_OK GN_MVS_ARCHIVE_OK
#define IMPORT_MALFORMED GN_MVS_ARCHIVE_MALFORMED
#define IMPORT_UNSUPPORTED GN_MVS_ARCHIVE_UNSUPPORTED
#define IMPORT_LIMIT GN_MVS_ARCHIVE_LIMIT
#define IMPORT_PROFILE GN_MVS_ARCHIVE_PROFILE
#define IMPORT_DECOMPRESS GN_MVS_ARCHIVE_DECOMPRESS
#define IMPORT_MEMORY GN_MVS_ARCHIVE_MEMORY
#define IMPORT_AMBIGUOUS GN_MVS_ARCHIVE_AMBIGUOUS
#define IMPORT_MISSING_INPUT GN_MVS_ARCHIVE_MISSING_INPUT
#define IMPORT_UNSUPPORTED_SET GN_MVS_ARCHIVE_UNSUPPORTED_SET
#define IMPORT_BIOS_MISSING GN_MVS_ARCHIVE_BIOS_MISSING
#define IMPORT_BIOS_INCOMPATIBLE GN_MVS_ARCHIVE_BIOS_INCOMPATIBLE
#define IMPORT_OUTPUT GN_MVS_ARCHIVE_OUTPUT
#define IMPORT_ZOOM_INCOMPATIBLE GN_MVS_ARCHIVE_ZOOM_INCOMPATIBLE
#define IMPORT_PROBE_BUDGET GN_MVS_ARCHIVE_PROBE_BUDGET
#define IMPORT_TRANSFORM_UNSUPPORTED GN_MVS_ARCHIVE_TRANSFORM_UNSUPPORTED

/* Stable process exit codes: `--selected` returns the status value itself, so
 * the numeric values are an interface (docs/ownership-and-errors.md "MVS import
 * and load errors"). Append new classes; never renumber. IMPORT_PROFILE is
 * returned only by the canonical profile mode; the selected mode reports the
 * split classes instead so one code never covers two distinct causes. */
#define ZIP_LEGACY_ENTRIES 6u
#define ZIP_ENTRIES_MAX 7u
#define SELECTED_ROLE_MAX 8u
#define AUDIO_BIOS_ROLE 7u
#define Y_ZOOM_ROLE 8u
#define GNMV_VERSION_LEGACY 1u
#define GNMV_VERSION_AUDIO_BIOS 2u
#define GNMV_VERSION_Y_ZOOM 3u
#define SOURCE_ENTRIES_MAX 64u
#define SOURCE_ZIP_MAX (96u * 1024u * 1024u)
#define ZIP_INPUT_MAX (64u * 1024u * 1024u)
#define SELECTED_EXPANDED_MAX (134u * 1024u * 1024u)
#define REGION_MAX (48u * 1024u * 1024u)
#define OUTPUT_MAX (64u * 1024u * 1024u + 16u + SELECTED_ROLE_MAX * 12u)
#define LB2_OUTPUT_MAX (70u * 1024u * 1024u + 16u + SELECTED_ROLE_MAX * 12u)
#define GENERIC_OUTPUT_MAX (96u * 1024u * 1024u + 16u + SELECTED_ROLE_MAX * 12u)
_Static_assert(GENERIC_OUTPUT_MAX >= GN_MVS_GENERIC_MAX_MEDIA_BYTES + 112u,
               "generic output ceiling must cover the media ceiling");
#define BUNDLE_HEADER 16u
#define BUNDLE_ENTRY_HEADER 12u

#if defined(GLUEYNEO_SDK_TEST_HOOKS)
#define ARCHIVE_TRACKED_ALLOCATIONS 1024u
typedef struct {
    void *pointer;
    size_t bytes;
} archive_allocation_record;

static _Atomic size_t archive_live_bytes;
static _Atomic size_t archive_peak_bytes;
static _Atomic size_t archive_allocation_attempts;
static _Atomic size_t archive_candidate_attempts;
static archive_allocation_record archive_allocations[ARCHIVE_TRACKED_ALLOCATIONS];
static atomic_flag archive_allocations_lock = ATOMIC_FLAG_INIT;
static _Thread_local size_t archive_fail_at;
static _Thread_local size_t archive_thread_allocation_attempts;

void gn_mvs_archive_test_stats_reset(void) {
    atomic_store_explicit(&archive_live_bytes, 0u, memory_order_relaxed);
    atomic_store_explicit(&archive_peak_bytes, 0u, memory_order_relaxed);
    atomic_store_explicit(&archive_allocation_attempts, 0u, memory_order_relaxed);
    atomic_store_explicit(&archive_candidate_attempts, 0u, memory_order_relaxed);
    archive_fail_at = 0u;
    archive_thread_allocation_attempts = 0u;
}

void gn_mvs_archive_test_stats_read(gn_mvs_archive_test_stats *out_stats) {
    if (out_stats == NULL) return;
    out_stats->live_bytes = atomic_load_explicit(&archive_live_bytes,
                                                  memory_order_relaxed);
    out_stats->peak_bytes = atomic_load_explicit(&archive_peak_bytes,
                                                  memory_order_relaxed);
    out_stats->allocation_attempts = atomic_load_explicit(
        &archive_allocation_attempts, memory_order_relaxed);
    out_stats->candidate_attempts = atomic_load_explicit(
        &archive_candidate_attempts, memory_order_relaxed);
}

void gn_mvs_archive_test_fail_allocation_after(size_t attempt) {
    archive_fail_at = attempt;
    archive_thread_allocation_attempts = 0u;
}

static void archive_test_note_candidate_attempt(void) {
    (void)atomic_fetch_add_explicit(&archive_candidate_attempts, 1u,
                                    memory_order_relaxed);
}

static int archive_test_allocation_fails(void) {
    const size_t global_attempt = atomic_fetch_add_explicit(
        &archive_allocation_attempts, 1u, memory_order_relaxed) + 1u;
    (void)global_attempt;
    ++archive_thread_allocation_attempts;
    return archive_fail_at != 0u &&
           archive_thread_allocation_attempts == archive_fail_at;
}

static void archive_test_charge(size_t bytes) {
    const size_t live = atomic_fetch_add_explicit(&archive_live_bytes, bytes,
                                                   memory_order_relaxed) + bytes;
    size_t peak = atomic_load_explicit(&archive_peak_bytes, memory_order_relaxed);
    while (peak < live && !atomic_compare_exchange_weak_explicit(
               &archive_peak_bytes, &peak, live, memory_order_relaxed,
               memory_order_relaxed)) { }
}

static void archive_test_release(size_t bytes) {
    (void)atomic_fetch_sub_explicit(&archive_live_bytes, bytes,
                                    memory_order_relaxed);
}

static void archive_allocations_lock_acquire(void) {
    while (atomic_flag_test_and_set_explicit(&archive_allocations_lock,
                                              memory_order_acquire)) { }
}

static void archive_allocations_lock_release(void) {
    atomic_flag_clear_explicit(&archive_allocations_lock, memory_order_release);
}

static int archive_allocation_record_add(void *pointer, size_t bytes) {
    int recorded = 0;
    archive_allocations_lock_acquire();
    for (size_t index = 0u; index < ARCHIVE_TRACKED_ALLOCATIONS; ++index) {
        if (archive_allocations[index].pointer == NULL) {
            archive_allocations[index].pointer = pointer;
            archive_allocations[index].bytes = bytes;
            recorded = 1;
            break;
        }
    }
    archive_allocations_lock_release();
    return recorded;
}

static size_t archive_allocation_record_remove(void *pointer) {
    size_t bytes = 0u;
    archive_allocations_lock_acquire();
    for (size_t index = 0u; index < ARCHIVE_TRACKED_ALLOCATIONS; ++index) {
        if (archive_allocations[index].pointer == pointer) {
            bytes = archive_allocations[index].bytes;
            archive_allocations[index].pointer = NULL;
            archive_allocations[index].bytes = 0u;
            break;
        }
    }
    archive_allocations_lock_release();
    return bytes;
}
#endif

static void *archive_allocate(size_t bytes, int clear) {
#if defined(GLUEYNEO_SDK_TEST_HOOKS)
    if (archive_test_allocation_fails()) return NULL;
    const size_t actual_bytes = bytes == 0u ? 1u : bytes;
    void *memory = clear ? calloc(1u, actual_bytes) : malloc(actual_bytes);
    if (memory == NULL) return NULL;
    if (!archive_allocation_record_add(memory, bytes)) {
        free(memory);
        return NULL;
    }
    archive_test_charge(bytes);
    return memory;
#else
    return clear ? calloc(1u, bytes) : malloc(bytes);
#endif
}

static void *archive_malloc(size_t bytes) {
    return archive_allocate(bytes, 0);
}

static void *archive_calloc(size_t count, size_t bytes) {
    if (count != 0u && bytes > SIZE_MAX / count) {
#if defined(GLUEYNEO_SDK_TEST_HOOKS)
        (void)archive_test_allocation_fails();
#endif
        return NULL;
    }
    return archive_allocate(count * bytes, 1);
}

static void archive_free(void *memory) {
    if (memory == NULL) return;
#if defined(GLUEYNEO_SDK_TEST_HOOKS)
    archive_test_release(archive_allocation_record_remove(memory));
    free(memory);
#else
    free(memory);
#endif
}

static voidpf archive_zalloc(voidpf opaque, uInt items, uInt bytes) {
    (void)opaque;
    return archive_calloc((size_t)items, (size_t)bytes);
}

static void archive_zfree(voidpf opaque, voidpf memory) {
    (void)opaque;
    archive_free(memory);
}

#if defined(GLUEYNEO_SDK_TEST_HOOKS)
static void archive_test_report(void) {
    const char *enabled = getenv("MVS_IMPORT_TEST_STATS");
    if (enabled == NULL || strcmp(enabled, "1") != 0) return;
    gn_mvs_archive_test_stats stats;
    gn_mvs_archive_test_stats_read(&stats);
    (void)fprintf(stderr,
        "MVS_ARCHIVE_TEST_STATS {\"live_bytes\":%zu,\"peak_bytes\":%zu,"
        "\"allocation_attempts\":%zu,\"candidate_attempts\":%zu}\n",
        stats.live_bytes, stats.peak_bytes, stats.allocation_attempts,
        stats.candidate_attempts);
}
#endif

typedef struct {
    uint32_t role;
    uint8_t candidate_mask[(GN_MVS_CATALOG_MAX_SET_MEMBERS + 7u) / 8u];
    uint32_t crc;
    uint32_t compressed;
    uint32_t expanded;
    uint32_t method;
    uint32_t data_offset;
    uint32_t extent_start;
    uint32_t extent_end;
    char name[64];
} zip_entry;

#define CANDIDATE_MASK_BYTES ((GN_MVS_CATALOG_MAX_SET_MEMBERS + 7u) / 8u)

static void candidate_mask_clear(uint8_t mask[CANDIDATE_MASK_BYTES]) {
    memset(mask, 0, CANDIDATE_MASK_BYTES);
}

static void candidate_mask_set(uint8_t mask[CANDIDATE_MASK_BYTES],
                               size_t index) {
    mask[index / 8u] |= (uint8_t)(1u << (index % 8u));
}

#if defined(MVS_IMPORT_TEST_IDENTITIES)
static void candidate_mask_unset(uint8_t mask[CANDIDATE_MASK_BYTES],
                                 size_t index) {
    mask[index / 8u] &= (uint8_t)~(1u << (index % 8u));
}
#endif

static int candidate_mask_test(const uint8_t mask[CANDIDATE_MASK_BYTES],
                               size_t index) {
    return (mask[index / 8u] & (uint8_t)(1u << (index % 8u))) != 0u;
}

static int candidate_mask_empty(const uint8_t mask[CANDIDATE_MASK_BYTES]) {
    for (size_t index = 0u; index < CANDIDATE_MASK_BYTES; ++index)
        if (mask[index] != 0u) return 0;
    return 1;
}

typedef struct {
    zip_entry entries[SOURCE_ENTRIES_MAX];
    uint8_t matched_masks[SOURCE_ENTRIES_MAX];
    size_t count;
    int named[3];
} selected_bios_index;

enum {
    TRANSFORM_COPY,
    TRANSFORM_WORD_SWAP,
    TRANSFORM_EVEN,
    TRANSFORM_ODD,
    TRANSFORM_WORD32_SWAP
};

typedef struct {
    size_t used;
    size_t budget;
} catalog_probe_state;

static uint32_t expected_size(uint32_t role);

#if !defined(MVS_IMPORT_TEST_IDENTITIES)
static int catalog_probe_charge(catalog_probe_state *probes, size_t count) {
    if (probes == NULL || probes->budget == 0u) return 1;
    if (probes->used > probes->budget ||
        count > probes->budget - probes->used)
        return 0;
    probes->used += count;
    return 1;
}
#endif

static const gn_mvs_catalog_member *catalog_bios_member(
    const gn_mvs_set_catalog *catalog, size_t index) {
    if (catalog == NULL || catalog->bios_members == NULL ||
        index >= catalog->bios_count)
        return NULL;
    return catalog->bios_members[index];
}

static const gn_mvs_catalog_set *catalog_find_set(
    const gn_mvs_set_catalog *catalog, const char *set_id) {
    if (catalog == NULL || set_id == NULL) return NULL;
    for (size_t index = 0u; index < catalog->set_count; ++index) {
        const gn_mvs_catalog_set *set = &catalog->sets[index];
        if (set->profile == GN_MVS_CATALOG_PROFILE_SHARED) continue;
        if (strcmp(set->set_id, set_id) == 0) return set;
    }
    return NULL;
}

static uint32_t catalog_bundle_profile(uint32_t profile) {
    if (profile == GN_MVS_CATALOG_PROFILE_LB2) return GN_MVS_PROFILE_LB2;
    if (profile == GN_MVS_CATALOG_PROFILE_GENERIC)
        return GN_MVS_PROFILE_GENERIC;
    return GN_MVS_PROFILE_MSX;
}

static uint32_t catalog_region_size(const gn_mvs_catalog_set *set,
                                    uint32_t role) {
    if (set == NULL || role == 0u || role > SELECTED_ROLE_MAX) return 0u;
    return set->region_size[role - 1u];
}

#if defined(MVS_IMPORT_TEST_IDENTITIES)
static int catalog_game_candidate_mask(const gn_mvs_set_catalog *catalog,
                                       const gn_mvs_catalog_set *set,
                                       const zip_entry *entry,
                                       catalog_probe_state *probes,
                                       uint8_t mask[CANDIDATE_MASK_BYTES]) {
    (void)catalog;
    (void)probes;
    candidate_mask_clear(mask);
    for (size_t local = 0u; local < set->member_count; ++local) {
        if (entry->expanded == set->members[local].size)
            candidate_mask_set(mask, local);
    }
    return IMPORT_OK;
}
#else
static int catalog_game_candidate_mask(const gn_mvs_set_catalog *catalog,
                                       const gn_mvs_catalog_set *set,
                                       const zip_entry *entry,
                                       catalog_probe_state *probes,
                                       uint8_t mask[CANDIDATE_MASK_BYTES]) {
    candidate_mask_clear(mask);
    size_t matches = 0u;
    if (catalog->index != NULL && catalog->index_count != 0u) {
        size_t low = 0u;
        size_t high = catalog->index_count;
        while (low < high) {
            const size_t middle = low + (high - low) / 2u;
            const gn_mvs_catalog_index *candidate = &catalog->index[middle];
            if (candidate->size < entry->expanded ||
                (candidate->size == entry->expanded &&
                 candidate->crc32 < entry->crc))
                low = middle + 1u;
            else
                high = middle;
        }
        for (size_t index = low; index < catalog->index_count; ++index) {
            const gn_mvs_catalog_index *candidate = &catalog->index[index];
            if (candidate->size != entry->expanded ||
                candidate->crc32 != entry->crc)
                break;
            const size_t member_index = candidate->member_index;
            if (member_index < set->first_member ||
                member_index >= (size_t)set->first_member + set->member_count)
                continue;
            candidate_mask_set(mask, member_index - set->first_member);
            ++matches;
        }
    } else {
        for (size_t local = 0u; local < set->member_count; ++local) {
            const gn_mvs_catalog_member *member = &set->members[local];
            if (entry->expanded != member->size || entry->crc != member->crc)
                continue;
            candidate_mask_set(mask, local);
            ++matches;
        }
    }
    if (matches != 0u && !catalog_probe_charge(probes, matches))
        return IMPORT_PROBE_BUDGET;
    return IMPORT_OK;
}
#endif

#if defined(MVS_IMPORT_TEST_IDENTITIES)
static int catalog_bios_candidate_mask(const gn_mvs_set_catalog *catalog,
                                       const zip_entry *entry,
                                       catalog_probe_state *probes,
                                       uint8_t mask[CANDIDATE_MASK_BYTES]) {
    (void)probes;
    candidate_mask_clear(mask);
    for (size_t index = 0u; index < catalog->bios_count; ++index) {
        if (entry->expanded == catalog->bios_members[index]->size)
            candidate_mask_set(mask, index);
    }
    return IMPORT_OK;
}
#else
static int catalog_bios_candidate_mask(const gn_mvs_set_catalog *catalog,
                                       const zip_entry *entry,
                                       catalog_probe_state *probes,
                                       uint8_t mask[CANDIDATE_MASK_BYTES]) {
    candidate_mask_clear(mask);
    size_t matches = 0u;
    if (catalog->index != NULL && catalog->index_count != 0u) {
        size_t low = 0u;
        size_t high = catalog->index_count;
        while (low < high) {
            const size_t middle = low + (high - low) / 2u;
            const gn_mvs_catalog_index *candidate = &catalog->index[middle];
            if (candidate->size < entry->expanded ||
                (candidate->size == entry->expanded &&
                 candidate->crc32 < entry->crc))
                low = middle + 1u;
            else
                high = middle;
        }
        for (size_t index = low; index < catalog->index_count; ++index) {
            const gn_mvs_catalog_index *candidate = &catalog->index[index];
            if (candidate->size != entry->expanded ||
                candidate->crc32 != entry->crc)
                break;
            const size_t member_index = candidate->member_index;
            if (member_index < catalog->bios_first_member ||
                member_index >= (size_t)catalog->bios_first_member +
                                    catalog->bios_count)
                continue;
            candidate_mask_set(mask, member_index - catalog->bios_first_member);
            ++matches;
        }
    } else {
        for (size_t index = 0u; index < catalog->bios_count; ++index) {
            const gn_mvs_catalog_member *member = catalog->bios_members[index];
            if (entry->expanded != member->size || entry->crc != member->crc)
                continue;
            candidate_mask_set(mask, index);
            ++matches;
        }
    }
    if (matches != 0u && !catalog_probe_charge(probes, matches))
        return IMPORT_PROBE_BUDGET;
    return IMPORT_OK;
}
#endif

typedef struct {
    uint32_t state[5];
    uint64_t bytes;
    uint8_t block[64];
    size_t used;
} sha1_context;

static uint32_t rol32(uint32_t value, unsigned count) {
    return (value << count) | (value >> (32u - count));
}
static void sha1_transform(sha1_context *context, const uint8_t block[64]) {
    uint32_t w[80];
    for (size_t i = 0u; i < 16u; ++i)
        w[i] = ((uint32_t)block[i * 4u] << 24) | ((uint32_t)block[i * 4u + 1u] << 16) |
               ((uint32_t)block[i * 4u + 2u] << 8) | block[i * 4u + 3u];
    for (size_t i = 16u; i < 80u; ++i) w[i] = rol32(w[i - 3u] ^ w[i - 8u] ^ w[i - 14u] ^ w[i - 16u], 1u);
    uint32_t a = context->state[0], b = context->state[1], c = context->state[2], d = context->state[3], e = context->state[4];
    for (size_t i = 0u; i < 80u; ++i) {
        uint32_t f, k;
        if (i < 20u) { f = (b & c) | (~b & d); k = 0x5a827999u; }
        else if (i < 40u) { f = b ^ c ^ d; k = 0x6ed9eba1u; }
        else if (i < 60u) { f = (b & c) | (b & d) | (c & d); k = 0x8f1bbcdcu; }
        else { f = b ^ c ^ d; k = 0xca62c1d6u; }
        const uint32_t temp = rol32(a, 5u) + f + e + k + w[i];
        e = d; d = c; c = rol32(b, 30u); b = a; a = temp;
    }
    context->state[0] += a; context->state[1] += b; context->state[2] += c; context->state[3] += d; context->state[4] += e;
}
static void sha1_update(sha1_context *context, const uint8_t *data, size_t length) {
    context->bytes += length;
    while (length != 0u) {
        size_t amount = sizeof(context->block) - context->used;
        if (amount > length) amount = length;
        memcpy(context->block + context->used, data, amount);
        context->used += amount; data += amount; length -= amount;
        if (context->used == sizeof(context->block)) { sha1_transform(context, context->block); context->used = 0u; }
    }
}
static void sha1_hex(const uint8_t *data, size_t length, char output[41]) {
    static const char digits[] = "0123456789abcdef";
    sha1_context context = {{0x67452301u, 0xefcdab89u, 0x98badcfeu, 0x10325476u, 0xc3d2e1f0u}, 0u, {0u}, 0u};
    sha1_update(&context, data, length);
    const uint64_t bits = context.bytes * 8u;
    const uint8_t marker = 0x80u; sha1_update(&context, &marker, 1u);
    const uint8_t zero = 0u;
    while (context.used != 56u) sha1_update(&context, &zero, 1u);
    uint8_t tail[8];
    for (size_t i = 0u; i < 8u; ++i) tail[7u - i] = (uint8_t)(bits >> (i * 8u));
    sha1_update(&context, tail, sizeof(tail));
    for (size_t i = 0u; i < 5u; ++i)
        for (size_t j = 0u; j < 4u; ++j) { const uint8_t byte = (uint8_t)(context.state[i] >> (24u - j * 8u)); *output++ = digits[byte >> 4]; *output++ = digits[byte & 15u]; }
    *output = '\0';
}

#if defined(GLUEYNEO_SDK_TEST_HOOKS)
void gn_mvs_catalog_test_sha1_hex(const uint8_t *data, size_t length,
                                  char output[41]) {
    sha1_hex(data, length, output);
}
#endif

static uint16_t get16(const uint8_t *p) {
    return (uint16_t)((uint16_t)p[0] | ((uint16_t)p[1] << 8));
}
static uint32_t get32(const uint8_t *p) {
    return (uint32_t)p[0] | ((uint32_t)p[1] << 8) |
           ((uint32_t)p[2] << 16) | ((uint32_t)p[3] << 24);
}
static void put32(uint8_t *p, uint32_t v) {
    p[0] = (uint8_t)(v >> 24); p[1] = (uint8_t)(v >> 16);
    p[2] = (uint8_t)(v >> 8); p[3] = (uint8_t)v;
}
static void put64(uint8_t *p, uint64_t v) {
    put32(p, (uint32_t)(v >> 32)); put32(p + 4, (uint32_t)v);
}
static int span(size_t total, uint32_t offset, size_t length) {
    return (size_t)offset <= total && length <= total - (size_t)offset;
}

static int zip_flags_valid(uint16_t flags, uint16_t method) {
    /* UTF-8 names are unnecessary for this ASCII profile. Permit only the
     * standard DEFLATE compression-level hints on DEFLATE entries. */
    if ((flags & (uint16_t)~UINT16_C(0x0806)) != 0u) return 0;
    return method == 8u || (flags & UINT16_C(0x0006)) == 0u;
}

static uint32_t role_for_name(const uint8_t *name, size_t length) {
    static const char *const names[ZIP_ENTRIES_MAX] = {
        "bios.bin", "program.bin", "fixed.bin", "audio.bin",
        "samples.bin", "sprites.bin", "audio-bios.bin"};
    for (uint32_t index = 0u; index < ZIP_ENTRIES_MAX; ++index) {
        if (strlen(names[index]) == length &&
            memcmp(name, names[index], length) == 0) return index + 1u;
    }
    return 0u;
}

static uint32_t expected_size(uint32_t role) {
    static const uint32_t sizes[SELECTED_ROLE_MAX] = {
        0x80000u, 0x500000u, 0x20000u, 0x20000u, 0xa00000u, 0x3000000u,
        0x20000u, 0x20000u};
    return role == 0u || role > SELECTED_ROLE_MAX ? 0u : sizes[role - 1u];
}

static int safe_name(const uint8_t *name, size_t length) {
    if (length == 0u || length >= 64u) return 0;
    for (size_t i = 0u; i < length; ++i) {
        const uint8_t c = name[i];
        if (!((c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') ||
              (c >= '0' && c <= '9') || c == '.' || c == '_' || c == '-')) {
            return 0;
        }
    }
    return name[0] != '.';
}

static int extra_fields_valid(const uint8_t *extra, size_t length) {
    size_t cursor = 0u;
    int unsupported = 0;
    while (cursor < length) {
        if (length - cursor < 4u) return IMPORT_MALFORMED;
        const uint16_t identifier = get16(extra + cursor);
        const uint16_t field_size = get16(extra + cursor + 2u);
        cursor += 4u;
        if (field_size > length - cursor) return IMPORT_MALFORMED;
        if (identifier == 1u) unsupported = 1; /* ZIP64; keep validating the complete list. */
        cursor += field_size;
    }
    return unsupported ? IMPORT_UNSUPPORTED : IMPORT_OK;
}

static int parse_candidate(const uint8_t *zip, size_t size, size_t eocd,
                           zip_entry entries[ZIP_ENTRIES_MAX], size_t *entry_count) {
    if (!span(size, (uint32_t)eocd, 22u)) return IMPORT_MALFORMED;
    const uint8_t *end = zip + eocd;
    const uint16_t comment = get16(end + 20u);
    if ((size_t)eocd + 22u + comment != size) return IMPORT_MALFORMED;
    if (get16(end + 4u) != 0u || get16(end + 6u) != 0u ||
        get16(end + 8u) != get16(end + 10u)) return IMPORT_UNSUPPORTED;
    const uint16_t count = get16(end + 10u);
    const uint32_t central_size = get32(end + 12u);
    const uint32_t central_offset = get32(end + 16u);
    if (count < ZIP_LEGACY_ENTRIES || count > ZIP_ENTRIES_MAX)
        return IMPORT_PROFILE;
    if (central_offset > eocd || central_size != eocd - central_offset ||
        !span(size, central_offset, central_size)) return IMPORT_MALFORMED;
    size_t compressed_total = 0u;
    size_t pos = central_offset;
    zip_entry parsed[ZIP_ENTRIES_MAX];
    memset(parsed, 0, sizeof(parsed));
    for (size_t i = 0u; i < count; ++i) {
        if (pos > size || size - pos < 46u || get32(zip + pos) != UINT32_C(0x02014b50))
            return IMPORT_MALFORMED;
        const uint8_t *record = zip + pos;
        const uint16_t flags = get16(record + 8u);
        const uint16_t method = get16(record + 10u);
        const uint32_t crc = get32(record + 16u);
        const uint32_t compressed = get32(record + 20u);
        const uint32_t expanded = get32(record + 24u);
        const uint16_t name_length = get16(record + 28u);
        const uint16_t extra_length = get16(record + 30u);
        const uint16_t comment_length = get16(record + 32u);
        const uint32_t disk = get16(record + 34u);
        const uint32_t local_offset = get32(record + 42u);
        const size_t rec_size = 46u + (size_t)name_length + extra_length + comment_length;
        if (!span(size, (uint32_t)pos, rec_size) || pos + rec_size > eocd) return IMPORT_MALFORMED;
        const uint8_t *name = record + 46u;
        if (!safe_name(name, name_length)) return IMPORT_UNSUPPORTED;
        if (!zip_flags_valid(flags, method) || disk != 0u ||
            compressed == UINT32_MAX || expanded == UINT32_MAX ||
            method > 8u || (method != 0u && method != 8u))
            return IMPORT_UNSUPPORTED;
        if (expanded > REGION_MAX || compressed > ZIP_INPUT_MAX) return IMPORT_LIMIT;
        if (compressed > ZIP_INPUT_MAX - compressed_total) return IMPORT_LIMIT;
        compressed_total += compressed;
        const int central_extra_status = extra_fields_valid(
            record + 46u + name_length, extra_length);
        if (central_extra_status != IMPORT_OK) return central_extra_status;
        if (!span(size, local_offset, 30u) || get32(zip + local_offset) != UINT32_C(0x04034b50))
            return IMPORT_MALFORMED;
        const uint8_t *local = zip + local_offset;
        const uint16_t local_flags = get16(local + 6u);
        const uint16_t local_method = get16(local + 8u);
        const uint16_t local_name_length = get16(local + 26u);
        const uint16_t local_extra_length = get16(local + 28u);
        const size_t local_variable_size = (size_t)local_name_length + local_extra_length;
        if (!span(size, local_offset + 30u, local_variable_size)) return IMPORT_MALFORMED;
        const size_t payload_size = (size_t)local_offset + 30u + local_variable_size;
        if (payload_size > UINT32_MAX) return IMPORT_MALFORMED;
        const uint32_t payload = (uint32_t)payload_size;
        const int local_extra_status = extra_fields_valid(
            local + 30u + local_name_length, local_extra_length);
        if (local_extra_status != IMPORT_OK) return local_extra_status;
        if (local_flags != flags || local_method != method ||
            local_name_length != name_length ||
            !span(size, local_offset + 30u, (size_t)local_name_length + local_extra_length) ||
            memcmp(local + 30u, name, name_length) != 0 ||
            get32(local + 14u) != crc || get32(local + 18u) != compressed ||
            get32(local + 22u) != expanded || !span(size, payload, compressed) ||
            payload + compressed > central_offset) return IMPORT_MALFORMED;
        zip_entry *entry = &parsed[i];
        entry->crc = crc; entry->compressed = compressed;
        entry->expanded = expanded; entry->method = method; entry->data_offset = payload;
        entry->extent_start = local_offset; entry->extent_end = payload + compressed;
        memcpy(entry->name, name, name_length); entry->name[name_length] = '\0';
        pos += rec_size;
    }
    if (pos != (size_t)central_offset + central_size) return IMPORT_MALFORMED;
    for (size_t i = 0u; i < count; ++i) {
        for (size_t j = i + 1u; j < count; ++j) {
            if (parsed[i].extent_start < parsed[j].extent_end &&
                parsed[j].extent_start < parsed[i].extent_end) return IMPORT_MALFORMED;
        }
    }
    uint32_t seen = 0u;
    for (size_t i = 0u; i < count; ++i) {
        zip_entry *entry = &parsed[i];
        const uint32_t role = role_for_name((const uint8_t *)entry->name,
                                             strlen(entry->name));
        if (role == 0u) return IMPORT_PROFILE;
        if ((seen & (UINT32_C(1) << role)) != 0u) return IMPORT_AMBIGUOUS;
        if (entry->expanded != expected_size(role)) return IMPORT_LIMIT;
        entry->role = role;
        seen |= UINT32_C(1) << role;
    }
    if (seen != UINT32_C(0x7e) && seen != UINT32_C(0xfe)) return IMPORT_PROFILE;
    memcpy(entries, parsed, (size_t)count * sizeof(entries[0]));
    *entry_count = count;
    return IMPORT_OK;
}

static int parse_zip(const uint8_t *zip, size_t size,
                     zip_entry entries[ZIP_ENTRIES_MAX],
                     size_t *entry_count) {
    if (zip == NULL) return IMPORT_MALFORMED;
    if (size > ZIP_INPUT_MAX) return IMPORT_LIMIT;
    if (size < 22u) return IMPORT_MALFORMED;
    const size_t lower = size > 65557u ? size - 65557u : 0u;
    size_t valid_candidates = 0u;
    int last_status = IMPORT_MALFORMED;
    zip_entry candidate_entries[ZIP_ENTRIES_MAX];
    size_t candidate_count = 0u;
    for (size_t pos = size - 22u;; --pos) {
        if (get32(zip + pos) == UINT32_C(0x06054b50) &&
            (size_t)pos + 22u + get16(zip + pos + 20u) == size) {
            last_status = parse_candidate(zip, size, pos, candidate_entries,
                                          &candidate_count);
            if (last_status == IMPORT_OK) {
                ++valid_candidates;
                if (valid_candidates == 1u) {
                    memcpy(entries, candidate_entries,
                           candidate_count * sizeof(entries[0]));
                    *entry_count = candidate_count;
                }
            }
        }
        if (pos == lower) break;
    }
    if (valid_candidates > 1u) return IMPORT_AMBIGUOUS;
    return valid_candidates == 1u ? IMPORT_OK : last_status;
}

static int normalize_canonical(const uint8_t *zip, size_t zip_size,
                      uint8_t **out_bundle, size_t *out_size) {
    if (out_bundle == NULL || out_size == NULL) return IMPORT_MALFORMED;
    *out_bundle = NULL; *out_size = 0u;
    zip_entry entries[ZIP_ENTRIES_MAX];
    size_t count = 0u;
    int status = parse_zip(zip, zip_size, entries, &count);
    if (status != IMPORT_OK) return status;
    size_t output_size = BUNDLE_HEADER;
    for (size_t i = 0u; i < count; ++i) {
        if (output_size > OUTPUT_MAX - BUNDLE_ENTRY_HEADER ||
            entries[i].expanded > OUTPUT_MAX - output_size - BUNDLE_ENTRY_HEADER)
            return IMPORT_LIMIT;
        output_size += BUNDLE_ENTRY_HEADER + entries[i].expanded;
    }
    uint8_t *bundle = (uint8_t *)archive_malloc(output_size);
    if (bundle == NULL) return IMPORT_MEMORY;
    int has_audio_bios = 0;
    for (size_t index = 0u; index < count; ++index)
        if (entries[index].role == AUDIO_BIOS_ROLE) has_audio_bios = 1;
    const uint32_t output_count = ZIP_LEGACY_ENTRIES + (uint32_t)has_audio_bios;
    memcpy(bundle, "GNMV", 4u);
    put32(bundle + 4u, has_audio_bios
        ? GNMV_VERSION_AUDIO_BIOS : GNMV_VERSION_LEGACY);
    put32(bundle + 8u, UINT32_C(0x4d53584d));
    put32(bundle + 12u, output_count);
    size_t cursor = BUNDLE_HEADER;
    for (uint32_t role = 1u; role <= output_count; ++role) {
        size_t found = count;
        for (size_t index = 0u; index < count; ++index)
            if (entries[index].role == role) found = index;
        if (found == count) { status = IMPORT_PROFILE; goto fail; }
        const zip_entry *entry = &entries[found];
        put32(bundle + cursor, role); put64(bundle + cursor + 4u, entry->expanded);
        cursor += BUNDLE_ENTRY_HEADER;
        if (entry->method == 0u) {
            if (entry->compressed != entry->expanded) { status = IMPORT_MALFORMED; goto fail; }
            memcpy(bundle + cursor, zip + entry->data_offset, entry->expanded);
        } else {
            z_stream stream;
            memset(&stream, 0, sizeof(stream));
            stream.zalloc = archive_zalloc;
            stream.zfree = archive_zfree;
            const int init_status = entry->compressed > UINT_MAX ||
                entry->expanded > UINT_MAX ? Z_STREAM_ERROR
                                           : inflateInit2(&stream, -MAX_WBITS);
            if (init_status != Z_OK) {
                status = init_status == Z_MEM_ERROR ? IMPORT_MEMORY
                                                    : IMPORT_DECOMPRESS;
                goto fail;
            }
            stream.next_in = (Bytef *)(zip + entry->data_offset);
            stream.avail_in = entry->compressed;
            stream.next_out = bundle + cursor;
            stream.avail_out = entry->expanded;
            const int rc = inflate(&stream, Z_FINISH);
            const int valid = rc == Z_STREAM_END && stream.total_in == entry->compressed &&
                              stream.total_out == entry->expanded;
            (void)inflateEnd(&stream);
            if (!valid) {
                status = rc == Z_MEM_ERROR ? IMPORT_MEMORY : IMPORT_DECOMPRESS;
                goto fail;
            }
        }
        const uint32_t crc = (uint32_t)crc32(0L, bundle + cursor,
                                             (uInt)entry->expanded);
        if (crc != entry->crc) { status = IMPORT_DECOMPRESS; goto fail; }
        /* Normalize the word-swapped program ROM after validating its archive
         * CRC. The GNMV contract stores this region in bus order. */
        if (entry->role == 2u) {
            for (size_t byte = 0u; byte < entry->expanded; byte += 2u) {
                const uint8_t first = bundle[cursor + byte];
                bundle[cursor + byte] = bundle[cursor + byte + 1u];
                bundle[cursor + byte + 1u] = first;
            }
        }
        cursor += entry->expanded;
    }
    *out_bundle = bundle; *out_size = output_size;
    return IMPORT_OK;
fail:
    archive_free(bundle);
    return status;
}

#if defined(MVS_IMPORT_TEST_IDENTITIES)
static const gn_mvs_catalog_member *find_catalog_source(
    const gn_mvs_catalog_set *set, const char *name) {
    /* Exact fixture names keep older synthetic loader tests deterministic. */
    if (set == NULL) return NULL;
    for (size_t index = 0u; index < set->member_count; ++index)
        if (strcmp(name, set->members[index].name) == 0)
            return &set->members[index];
    return NULL;
}

static int test_hex_value(char digit) {
    if (digit >= '0' && digit <= '9') return digit - '0';
    if (digit >= 'a' && digit <= 'f') return digit - 'a' + 10;
    if (digit >= 'A' && digit <= 'F') return digit - 'A' + 10;
    return -1;
}

/* The marker selects a private CRC/SHA-1 metadata entry for synthetic opaque
 * fixtures; it is never accepted as identity by itself. Expanded bytes still
 * pass the same CRC and SHA-1 comparisons as production input. */
static int test_identity_metadata(const char *archive_kind, size_t candidate,
                                  uint32_t *crc_out, char sha1_out[41]) {
    char variable[64];
    (void)snprintf(variable, sizeof(variable),
                   "MVS_IMPORT_TEST_%s_IDENTITY_%zu", archive_kind, candidate);
    const char *value = getenv(variable);
    if (value == NULL || strlen(value) != 49u || value[8] != ':') return 0;
    uint32_t crc = 0u;
    for (size_t index = 0u; index < 8u; ++index) {
        const int digit = test_hex_value(value[index]);
        if (digit < 0) return 0;
        crc = (crc << 4) | (uint32_t)digit;
    }
    for (size_t index = 0u; index < 40u; ++index) {
        const int digit = test_hex_value(value[index + 9u]);
        if (digit < 0) return 0;
        char normalized = value[index + 9u];
        if (normalized >= 'A' && normalized <= 'F')
            normalized = (char)(normalized - 'A' + 'a');
        sha1_out[index] = normalized;
    }
    sha1_out[40] = '\0';
    *crc_out = crc;
    return 1;
}
#endif

static const gn_mvs_catalog_member *find_bios_source(
    const gn_mvs_set_catalog *catalog, const char *name) {
    if (catalog == NULL) return NULL;
    for (size_t index = 0u; index < catalog->bios_count; ++index) {
        const gn_mvs_catalog_member *member = catalog->bios_members[index];
        if (member != NULL && strcmp(name, member->name) == 0) return member;
    }
    return NULL;
}

static int parse_source_zip(const uint8_t *zip, size_t size,
                            const gn_mvs_set_catalog *catalog,
                            const gn_mvs_catalog_set *set, int bios_archive,
                            catalog_probe_state *probes,
                            zip_entry entries[SOURCE_ENTRIES_MAX],
                            size_t *entry_count) {
    if (zip == NULL || size < 22u) return IMPORT_MALFORMED;
    if (size > SOURCE_ZIP_MAX) return IMPORT_LIMIT;
    const size_t lower = size > 65557u ? size - 65557u : 0u;
    size_t candidates = 0u;
    int candidate_status = IMPORT_MALFORMED;
    zip_entry accepted[SOURCE_ENTRIES_MAX]; size_t accepted_count = 0u;
    for (size_t eocd = size - 22u;; --eocd) {
        if (get32(zip + eocd) == UINT32_C(0x06054b50) &&
            eocd + 22u + get16(zip + eocd + 20u) == size) {
            const uint8_t *end = zip + eocd;
            const uint16_t count = get16(end + 10u);
            const uint32_t central_size = get32(end + 12u), central_offset = get32(end + 16u);
            if (get16(end + 4u) || get16(end + 6u) || get16(end + 8u) != count)
                candidate_status = IMPORT_UNSUPPORTED; /* multi-disk archive */
            else if (count == 0u || central_offset > eocd || central_size != eocd - central_offset)
                candidate_status = IMPORT_MALFORMED;
            else if (count > SOURCE_ENTRIES_MAX) candidate_status = IMPORT_LIMIT;
            else {
                size_t pos = central_offset, found = 0u, expanded_total = 0u;
                size_t compressed_total = 0u;
                int status = IMPORT_OK;
                zip_entry parsed[SOURCE_ENTRIES_MAX];
                for (size_t i = 0u; i < count && status == IMPORT_OK; ++i) {
                    if (!span(size, (uint32_t)pos, 46u) || get32(zip + pos) != UINT32_C(0x02014b50)) { status = IMPORT_MALFORMED; break; }
                    const uint8_t *record = zip + pos;
                    const uint16_t flags = get16(record + 8u), method = get16(record + 10u);
                    const uint16_t name_length = get16(record + 28u), extra_length = get16(record + 30u), comment_length = get16(record + 32u);
                    const size_t record_size = 46u + (size_t)name_length + extra_length + comment_length;
                    const uint32_t local_offset = get32(record + 42u), compressed = get32(record + 20u), expanded = get32(record + 24u);
                    if (!span(size, (uint32_t)pos, record_size) || pos + record_size > eocd ||
                        !safe_name(record + 46u, name_length) || name_length >= sizeof(parsed[0].name)) { status = IMPORT_MALFORMED; break; }
                    if (!zip_flags_valid(flags, method) || (method != 0u && method != 8u) ||
                        get16(record + 34u) != 0u || compressed == UINT32_MAX || expanded == UINT32_MAX) { status = IMPORT_UNSUPPORTED; break; }
                    if (expanded > 0x800000u || compressed > SOURCE_ZIP_MAX) { status = IMPORT_LIMIT; break; }
                    if (compressed > SOURCE_ZIP_MAX - compressed_total) {
                        status = IMPORT_LIMIT;
                        break;
                    }
                    compressed_total += compressed;
                    const int extra_status = extra_fields_valid(record + 46u + name_length, extra_length);
                    if (extra_status != IMPORT_OK) { status = extra_status; break; } /* ZIP64 is unsupported, not a limit */
                    if (expanded > SELECTED_EXPANDED_MAX - expanded_total) { status = IMPORT_LIMIT; break; }
                    expanded_total += expanded;
                    zip_entry *entry = &parsed[found]; memset(entry, 0, sizeof(*entry));
                    entry->crc = get32(record + 16u); entry->compressed = compressed; entry->expanded = expanded;
                    entry->method = method; entry->extent_start = local_offset;
                    memcpy(entry->name, record + 46u, name_length); entry->name[name_length] = '\0';
                    if (!span(size, local_offset, 30u) || get32(zip + local_offset) != UINT32_C(0x04034b50)) { status = IMPORT_MALFORMED; break; }
                    const uint8_t *local = zip + local_offset;
                    const uint16_t local_name = get16(local + 26u), local_extra = get16(local + 28u);
                    if (get16(local + 6u) != flags || get16(local + 8u) != method || local_name != name_length ||
                        !span(size, local_offset + 30u, (size_t)local_name + local_extra) ||
                        memcmp(local + 30u, entry->name, name_length) != 0 ||
                        get32(local + 14u) != entry->crc || get32(local + 18u) != compressed ||
                        get32(local + 22u) != expanded) { status = IMPORT_MALFORMED; break; }
                    const int local_extra_status = extra_fields_valid(local + 30u + local_name, local_extra);
                    if (local_extra_status != IMPORT_OK) { status = local_extra_status; break; }
                    const size_t payload = (size_t)local_offset + 30u + local_name + local_extra;
                    if (payload > UINT32_MAX || !span(size, (uint32_t)payload, compressed) || payload + compressed > central_offset) { status = IMPORT_MALFORMED; break; }
                    entry->data_offset = (uint32_t)payload; entry->extent_end = (uint32_t)(payload + compressed);
                    ++found; pos += record_size;
                }
                if (status == IMPORT_OK && pos != (size_t)central_offset + central_size) status = IMPORT_MALFORMED;
                if (status == IMPORT_OK) {
                    for (size_t i = 0u; i < found; ++i) {
                        for (size_t j = i + 1u; j < found; ++j) {
                            if (strcmp(parsed[i].name, parsed[j].name) == 0) {
                                status = IMPORT_AMBIGUOUS;
                            } else if (parsed[i].extent_start < parsed[j].extent_end &&
                                       parsed[j].extent_start < parsed[i].extent_end) {
                                status = IMPORT_MALFORMED;
                            }
                        }
                    }
                }
                /* Candidate hints are recorded only after structural validation.
                 * Payload identity is resolved after exact expansion and CRC. */
                if (status == IMPORT_OK && catalog != NULL) {
                    for (size_t i = 0u; i < found; ++i) {
                        const int mask_status = bios_archive
                            ? catalog_bios_candidate_mask(
                                  catalog, &parsed[i], probes,
                                  parsed[i].candidate_mask)
                            : catalog_game_candidate_mask(
                                  catalog, set, &parsed[i], probes,
                                  parsed[i].candidate_mask);
                        if (mask_status != IMPORT_OK) {
                            status = mask_status;
                            break;
                        }
                    }
                }
                candidate_status = status;
                if (status == IMPORT_OK) { ++candidates; memcpy(accepted, parsed, found * sizeof(parsed[0])); accepted_count = found; }
            }
        }
        if (eocd == lower) break;
    }
    if (candidates != 1u) return candidates > 1u ? IMPORT_AMBIGUOUS : candidate_status;
    memcpy(entries, accepted, accepted_count * sizeof(entries[0])); *entry_count = accepted_count;
    return IMPORT_OK;
}

static int source_expand(const uint8_t *zip, const zip_entry *entry, uint8_t *output) {
    if (entry->method == 0u) {
        if (entry->compressed != entry->expanded) return IMPORT_MALFORMED;
        memcpy(output, zip + entry->data_offset, entry->expanded);
    } else {
        z_stream stream; memset(&stream, 0, sizeof(stream));
        stream.zalloc = archive_zalloc;
        stream.zfree = archive_zfree;
        const int init_status = inflateInit2(&stream, -MAX_WBITS);
        if (init_status != Z_OK)
            return init_status == Z_MEM_ERROR ? IMPORT_MEMORY : IMPORT_DECOMPRESS;
        stream.next_in = (Bytef *)(zip + entry->data_offset); stream.avail_in = entry->compressed;
        stream.next_out = output; stream.avail_out = entry->expanded;
        const int rc = inflate(&stream, Z_FINISH);
        const int valid = rc == Z_STREAM_END && stream.total_in == entry->compressed && stream.total_out == entry->expanded;
        (void)inflateEnd(&stream);
        if (!valid) return rc == Z_MEM_ERROR ? IMPORT_MEMORY : IMPORT_DECOMPRESS;
    }
    return (uint32_t)crc32(0L, output, (uInt)entry->expanded) == entry->crc ? IMPORT_OK : IMPORT_DECOMPRESS;
}

static int source_geometry_equal(const gn_mvs_catalog_member *left,
                                 const gn_mvs_catalog_member *right) {
    return left->role == right->role && left->destination == right->destination &&
           left->size == right->size && left->transform == right->transform;
}

/* Classify one transform id before any byte is written. A named id that the
 * table does not implement is a distinct media outcome, never a fallback. */
static int transform_status(uint32_t transform) {
    if (gn_mvs_transform_implemented(transform)) return IMPORT_OK;
    return gn_mvs_transform_span(transform) == 0u ? IMPORT_MALFORMED
                                                  : IMPORT_TRANSFORM_UNSUPPORTED;
}

/* The named transform table is the single source of implemented ids. A
 * recognized-but-unimplemented id fails closed with its own status; an id
 * outside the table is malformed. Neither path copies bytes. */
static int transform_write(uint8_t *region, uint32_t destination,
                           uint32_t transform, const uint8_t *source,
                           uint32_t size) {
    const int state = transform_status(transform);
    if (state != IMPORT_OK) return state;
    uint8_t *target = region + destination;
    if (transform == TRANSFORM_COPY) {
        memcpy(target, source, size);
    } else if (transform == TRANSFORM_WORD_SWAP) {
        for (size_t index = 0u; index < size; index += 2u) {
            target[index] = source[index + 1u];
            target[index + 1u] = source[index];
        }
    } else if (transform == TRANSFORM_WORD32_SWAP) {
        /* Each source 2-byte group is reversed at a 4-byte stride; the
         * destination (0 or 2) selects the 16-bit half of the 32-bit word. */
        for (size_t group = 0u; group < (size_t)size / 2u; ++group) {
            target[group * 4u] = source[group * 2u + 1u];
            target[group * 4u + 1u] = source[group * 2u];
        }
    } else {
        const size_t lane = transform == TRANSFORM_ODD ? 1u : 0u;
        for (size_t index = 0u; index < size; ++index)
            target[index * 2u + lane] = source[index];
    }
    return IMPORT_OK;
}

static int transform_matches(const uint8_t *region, uint32_t destination,
                             uint32_t transform, const uint8_t *source,
                             uint32_t size) {
    const uint8_t *target = region + destination;
    if (transform == TRANSFORM_COPY)
        return memcmp(target, source, size) == 0;
    if (transform == TRANSFORM_WORD_SWAP) {
        for (size_t index = 0u; index < size; index += 2u)
            if (target[index] != source[index + 1u] ||
                target[index + 1u] != source[index]) return 0;
        return 1;
    }
    if (transform == TRANSFORM_WORD32_SWAP) {
        for (size_t group = 0u; group < (size_t)size / 2u; ++group)
            if (target[group * 4u] != source[group * 2u + 1u] ||
                target[group * 4u + 1u] != source[group * 2u]) return 0;
        return 1;
    }
    const size_t lane = transform == TRANSFORM_ODD ? 1u : 0u;
    for (size_t index = 0u; index < size; ++index)
        if (target[index * 2u + lane] != source[index]) return 0;
    return 1;
}

/* Apply one placement after checking its source extent and written span.
 * `source_size` is the expanded member size; `region_size` is the role
 * capacity. No byte is written before every bound has passed. */
static int placement_apply(const gn_mvs_catalog_placement *placement,
                           uint8_t *region, uint32_t region_size,
                           const uint8_t *source, size_t source_size,
                           uint32_t role,
                           gn_mvs_archive_role *failure_role) {
    const int transform_state = transform_status(placement->transform);
    const int odd_word_size =
        (placement->transform == TRANSFORM_WORD_SWAP ||
         placement->transform == TRANSFORM_WORD32_SWAP) &&
        (placement->size & 1u) != 0u;
    const int odd_word32_destination =
        placement->transform == TRANSFORM_WORD32_SWAP &&
        (placement->destination & 1u) != 0u;
    if (transform_state != IMPORT_OK || placement->size == 0u ||
        odd_word_size || odd_word32_destination) {
        if (failure_role != NULL) *failure_role = (gn_mvs_archive_role)role;
        return transform_state != IMPORT_OK ? transform_state : IMPORT_MALFORMED;
    }
    if ((size_t)placement->source_offset > source_size ||
        (size_t)placement->size >
            source_size - (size_t)placement->source_offset) {
        if (failure_role != NULL) *failure_role = (gn_mvs_archive_role)role;
        return IMPORT_MALFORMED;
    }
    const size_t span =
        (size_t)placement->size * gn_mvs_transform_span(placement->transform);
    if (placement->destination > region_size ||
        span > (size_t)region_size - placement->destination) {
        if (failure_role != NULL) *failure_role = (gn_mvs_archive_role)role;
        return IMPORT_LIMIT;
    }
    return transform_write(region, placement->destination, placement->transform,
                           source + placement->source_offset, placement->size);
}

/* Apply every placement record for `member_index` in its owning set. A member
 * with no record uses one implicit placement from its member record, so the
 * five legacy sets keep their existing single-destination output. */
static int apply_placements(uint16_t member_index,
                            const gn_mvs_catalog_set *set,
                            const gn_mvs_catalog_member *member,
                            const uint8_t *source, size_t source_size,
                            uint8_t *const regions[SELECTED_ROLE_MAX + 1u],
                            gn_mvs_archive_role *failure_role) {
    if (member == NULL || member->role == 0u ||
        member->role > SELECTED_ROLE_MAX)
        return IMPORT_MALFORMED;
    uint8_t *region = regions[member->role];
    if (region == NULL) return IMPORT_MALFORMED;
    const uint32_t region_size =
        set == NULL ? 0u : set->region_size[member->role - 1u];
    size_t applied = 0u;
    if (set != NULL && set->placements != NULL) {
        for (size_t index = 0u; index < set->placement_count; ++index) {
            const gn_mvs_catalog_placement *placement = &set->placements[index];
            if (placement->member_index != member_index) continue;
            ++applied;
            const int status = placement_apply(
                placement, region, region_size, source, source_size,
                member->role, failure_role);
            if (status != IMPORT_OK) return status;
        }
    }
    if (applied != 0u) return IMPORT_OK;
    gn_mvs_catalog_placement implicit;
    implicit.member_index = member_index;
    implicit.source_offset = 0u;
    implicit.size = member->size;
    implicit.destination = member->destination;
    implicit.transform = member->transform;
    return placement_apply(&implicit, region, region_size, source, source_size,
                           member->role, failure_role);
}

static int source_image_write(const gn_mvs_catalog_set *set,
                              uint16_t member_index,
                              const gn_mvs_catalog_member *member,
                              uint8_t *const regions[SELECTED_ROLE_MAX + 1u],
                              const uint8_t *source, size_t source_size,
                              gn_mvs_archive_role *failure_role) {
    return apply_placements(member_index, set, member, source, source_size,
                            regions, failure_role);
}

/* Validate the whole region-transform list before applying any of it. A
 * later defect must prevent every earlier transform, so this pass writes no
 * byte. A recognized-unimplemented id is its own media outcome; an unknown
 * id, a bad role, key, size, duplicate target or geometry is malformed. */
static int region_transforms_validate(const gn_mvs_catalog_set *set,
                                      gn_mvs_archive_role *failure_role) {
    if (set->region_transform_count == 0u) return IMPORT_OK;
    if (set->region_transforms == NULL ||
        set->region_transform_count > GN_MVS_CATALOG_MAX_REGION_TRANSFORMS)
        return IMPORT_MALFORMED;
    for (size_t index = 0u; index < set->region_transform_count; ++index) {
        const gn_mvs_catalog_region_transform *transform =
            &set->region_transforms[index];
        const uint32_t role = transform->role;
        const uint32_t source_role = transform->source_role;
        if (failure_role != NULL) *failure_role = (gn_mvs_archive_role)role;
        if (role == 0u || role > SELECTED_ROLE_MAX ||
            source_role == 0u || source_role > SELECTED_ROLE_MAX)
            return IMPORT_MALFORMED;
        if (set->region_size[role - 1u] == 0u ||
            set->region_size[source_role - 1u] == 0u)
            return IMPORT_MALFORMED;
        for (size_t prior = 0u; prior < index; ++prior) {
            if (set->region_transforms[prior].role == transform->role)
                return IMPORT_MALFORMED;
        }
        if (!gn_mvs_region_transform_known(transform->transform))
            return IMPORT_MALFORMED;
        if (!gn_mvs_region_transform_implemented(transform->transform))
            return IMPORT_TRANSFORM_UNSUPPORTED;
        if (transform->transform == GN_MVS_REGION_TRANSFORM_SFIX_GENERATE) {
            /* The fixed layer is generated from a distinct source role. */
            if (role == source_role) return IMPORT_MALFORMED;
            if (transform->size == 0u ||
                (transform->size & UINT32_C(0x1f)) != 0u ||
                transform->size > set->region_size[source_role - 1u] ||
                transform->size > set->region_size[role - 1u])
                return IMPORT_MALFORMED;
            if (transform->key != 0u) return IMPORT_MALFORMED;
        } else if (transform->transform == GN_MVS_REGION_TRANSFORM_CMC42_GFX ||
                   transform->transform == GN_MVS_REGION_TRANSFORM_CMC50_GFX) {
            /* The CMC decrypts its target region in place, so the descriptor
             * size is exactly that region. The module classifies the word
             * count and the two special sizes. */
            if (transform->size != set->region_size[role - 1u] ||
                (transform->size & UINT32_C(0x3)) != 0u)
                return IMPORT_MALFORMED;
            /* The module takes a one-byte key. A caller-built catalog must
             * fail closed rather than have its key silently truncated. */
            if (transform->key > UINT32_C(0xff)) return IMPORT_MALFORMED;
        } else {
            /* Validation rejected every other id above. */
            return IMPORT_MALFORMED;
        }
    }
    return IMPORT_OK;
}

/* Apply every validated descriptor once, in declared order. The source is
 * read-only; the transform writes the target region in place. No member
 * placement can express or trigger these writes. One scratch buffer sized to
 * the largest CMC target region serves every CMC descriptor; it is allocated
 * after every other allocation and freed on every path. */
static int region_transforms_apply(
    const gn_mvs_catalog_set *set,
    uint8_t *const regions[SELECTED_ROLE_MAX + 1u],
    gn_mvs_archive_role *failure_role) {
    if (set == NULL) return IMPORT_MALFORMED;
    const int validation = region_transforms_validate(set, failure_role);
    if (validation != IMPORT_OK) return validation;
    uint32_t scratch_size = 0u;
    for (size_t index = 0u; index < set->region_transform_count; ++index) {
        const gn_mvs_catalog_region_transform *transform =
            &set->region_transforms[index];
        if (transform->transform == GN_MVS_REGION_TRANSFORM_CMC42_GFX ||
            transform->transform == GN_MVS_REGION_TRANSFORM_CMC50_GFX) {
            const uint32_t target = set->region_size[transform->role - 1u];
            if (target > scratch_size) scratch_size = target;
        }
    }
    uint8_t *scratch = scratch_size == 0u
        ? NULL : (uint8_t *)archive_malloc((size_t)scratch_size);
    if (scratch_size != 0u && scratch == NULL) return IMPORT_MEMORY;
    int status = IMPORT_OK;
    for (size_t index = 0u; index < set->region_transform_count; ++index) {
        const gn_mvs_catalog_region_transform *transform =
            &set->region_transforms[index];
        uint8_t *target = regions[transform->role];
        const uint8_t *source = regions[transform->source_role];
        if (failure_role != NULL)
            *failure_role = (gn_mvs_archive_role)transform->role;
        if (target == NULL || source == NULL) {
            status = IMPORT_MALFORMED;
            break;
        }
        if (transform->transform == GN_MVS_REGION_TRANSFORM_SFIX_GENERATE) {
            if (gn_neogeo_sfix_generate(
                    source, set->region_size[transform->source_role - 1u],
                    target, transform->size) != 0) {
                status = IMPORT_MALFORMED;
                break;
            }
        } else if (transform->transform == GN_MVS_REGION_TRANSFORM_CMC42_GFX ||
                   transform->transform ==
                       GN_MVS_REGION_TRANSFORM_CMC50_GFX) {
            const uint32_t region_size = set->region_size[transform->role - 1u];
            const int result = transform->transform ==
                    GN_MVS_REGION_TRANSFORM_CMC42_GFX
                ? gn_neogeo_cmc42_gfx_decrypt(target, region_size,
                                              (uint8_t)transform->key, scratch)
                : gn_neogeo_cmc50_gfx_decrypt(target, region_size,
                                              (uint8_t)transform->key, scratch);
            if (result == GN_NEOGEO_CMC_UNSUPPORTED_SIZE) {
                status = IMPORT_TRANSFORM_UNSUPPORTED;
                break;
            }
            if (result != GN_NEOGEO_CMC_OK) {
                status = IMPORT_MALFORMED;
                break;
            }
        } else {
            /* Validation rejects every other id, so this is unreachable. */
            status = IMPORT_MALFORMED;
            break;
        }
    }
    archive_free(scratch);
    return status;
}

static int source_image_matches(const gn_mvs_catalog_set *set,
                                uint16_t member_index,
                                const gn_mvs_catalog_member *member,
                                const uint8_t *region, const uint8_t *source,
                                size_t source_size) {
    if (member == NULL || region == NULL) return 0;
    size_t applied = 0u;
    if (set != NULL && set->placements != NULL) {
        for (size_t index = 0u; index < set->placement_count; ++index) {
            const gn_mvs_catalog_placement *placement = &set->placements[index];
            if (placement->member_index != member_index) continue;
            ++applied;
            if (!gn_mvs_transform_implemented(placement->transform) ||
                (size_t)placement->source_offset > source_size ||
                (size_t)placement->size >
                    source_size - (size_t)placement->source_offset)
                return 0;
            if (!transform_matches(region, placement->destination,
                                   placement->transform,
                                   source + placement->source_offset,
                                   placement->size))
                return 0;
        }
    }
    if (applied != 0u) return 1;
    if (source_size < member->size) return 0;
    return transform_matches(region, member->destination, member->transform,
                             source, member->size);
}

/* Two catalog members share output geometry only when their placement lists
 * match too; a continue split is not interchangeable with its first chunk. */
static int member_placements_equal(const gn_mvs_catalog_set *set,
                                   uint16_t left_index,
                                   uint16_t right_index) {
    if (set == NULL) return 1;
    size_t left_count = 0u, right_count = 0u;
    if (set->placements != NULL) {
        for (size_t index = 0u; index < set->placement_count; ++index) {
            const gn_mvs_catalog_placement *placement = &set->placements[index];
            if (placement->member_index == left_index) ++left_count;
            if (placement->member_index == right_index) ++right_count;
        }
    }
    if (left_count != right_count) return 0;
    if (left_count == 0u) return 1;
    size_t left_seen = 0u;
    for (size_t index = 0u; index < set->placement_count; ++index) {
        const gn_mvs_catalog_placement *left = &set->placements[index];
        if (left->member_index != left_index) continue;
        size_t right_seen = 0u;
        int matched = 0;
        for (size_t other = 0u; other < set->placement_count; ++other) {
            const gn_mvs_catalog_placement *right = &set->placements[other];
            if (right->member_index != right_index) continue;
            if (right_seen++ == left_seen) {
                matched = left->source_offset == right->source_offset &&
                          left->size == right->size &&
                          left->destination == right->destination &&
                          left->transform == right->transform;
                break;
            }
        }
        if (!matched) return 0;
        ++left_seen;
    }
    return 1;
}

static int game_geometry_equal(const gn_mvs_catalog_set *set,
                               uint16_t left_index,
                               const gn_mvs_catalog_member *left,
                               uint16_t right_index,
                               const gn_mvs_catalog_member *right) {
    return source_geometry_equal(left, right) &&
           member_placements_equal(set, left_index, right_index);
}

static int selected_bios_index_build(const uint8_t *bios_zip, size_t bios_size,
                                     size_t game_expanded_total,
                                     const gn_mvs_set_catalog *catalog,
                                     catalog_probe_state *probes,
                                     selected_bios_index *index,
                                     gn_mvs_archive_role *failure_role) {
    if (index == NULL) return IMPORT_MALFORMED;
    memset(index, 0, sizeof(*index));
    int status = parse_source_zip(bios_zip, bios_size, catalog, NULL, 1,
                                  probes, index->entries, &index->count);
    if (status != IMPORT_OK) return status;
    size_t expanded_total = game_expanded_total;
    for (size_t i = 0u; i < index->count; ++i) {
        if (index->entries[i].expanded >
            SELECTED_EXPANDED_MAX - expanded_total) return IMPORT_LIMIT;
        expanded_total += index->entries[i].expanded;
    }

    int main_bios_hint = 0;
    for (size_t i = 0u; i < index->count; ++i) {
        zip_entry *entry = &index->entries[i];
        main_bios_hint |= candidate_mask_test(entry->candidate_mask, 0u);
        const gn_mvs_catalog_member *named = find_bios_source(catalog,
                                                              entry->name);
        if (named == NULL) continue;
        const size_t source_index =
            named == catalog->bios_members[0] ? 0u :
            named == catalog->bios_members[1] ? 1u : 2u;
        index->named[source_index] = 1;
        if (entry->expanded != named->size) {
            if (failure_role != NULL)
                *failure_role = (gn_mvs_archive_role)named->role;
            return named == catalog->bios_members[2]
                ? IMPORT_ZOOM_INCOMPATIBLE : IMPORT_BIOS_INCOMPATIBLE;
        }
    }
    if (!main_bios_hint) {
        if (failure_role != NULL)
            *failure_role = GN_MVS_ARCHIVE_ROLE_MAIN_BIOS;
        return index->named[0] ? IMPORT_BIOS_INCOMPATIBLE
                               : IMPORT_BIOS_MISSING;
    }

    uint8_t *temporary = (uint8_t *)archive_malloc(0x800000u);
    if (temporary == NULL) return IMPORT_MEMORY;
    uint8_t seen[3] = {0u};
    char seen_digests[3][41] = {{0}};
    for (size_t i = 0u; i < index->count; ++i) {
        zip_entry *entry = &index->entries[i];
        if (candidate_mask_empty(entry->candidate_mask)) continue;
        status = source_expand(bios_zip, entry, temporary);
        if (status != IMPORT_OK) goto bios_index_fail;
        char digest[41];
        sha1_hex(temporary, entry->expanded, digest);
        size_t matched[3];
        size_t matched_count = 0u;
#if defined(MVS_IMPORT_TEST_IDENTITIES)
        const gn_mvs_catalog_member *named_fixture =
            find_bios_source(catalog, entry->name);
#endif
        for (size_t candidate = 0u; candidate < 3u; ++candidate) {
            if (!candidate_mask_test(entry->candidate_mask, candidate))
                continue;
#if defined(GLUEYNEO_SDK_TEST_HOOKS)
            archive_test_note_candidate_attempt();
#endif
            const gn_mvs_catalog_member *member =
                catalog_bios_member(catalog, candidate);
            if (member == NULL || entry->expanded != member->size) continue;
#if defined(MVS_IMPORT_TEST_IDENTITIES)
            uint32_t fixture_crc = 0u;
            char fixture_sha1[41];
            const int has_fixture_identity = test_identity_metadata(
                "BIOS", candidate, &fixture_crc, fixture_sha1);
            if (has_fixture_identity) {
                if (entry->crc != fixture_crc ||
                    strcmp(digest, fixture_sha1) != 0) continue;
            } else if (named_fixture != NULL) {
                if (named_fixture != member) continue;
            } else {
#if defined(GLUEYNEO_SDK_TEST_HOOKS)
                if (entry->crc != member->crc ||
                    strcmp(digest, member->sha1) != 0) continue;
#else
                continue;
#endif
            }
#else
            if (entry->crc != member->crc ||
                strcmp(digest, member->sha1) != 0) continue;
#endif
            matched[matched_count++] = candidate;
        }
        if (matched_count == 0u) continue;
        const gn_mvs_catalog_member *first =
            catalog_bios_member(catalog, matched[0]);
        for (size_t candidate_index = 1u; candidate_index < matched_count;
             ++candidate_index) {
            if (!source_geometry_equal(first,
                    catalog_bios_member(catalog, matched[candidate_index]))) {
                if (failure_role != NULL)
                    *failure_role = (gn_mvs_archive_role)first->role;
                status = IMPORT_AMBIGUOUS;
                goto bios_index_fail;
            }
        }
        for (size_t candidate_index = 0u; candidate_index < matched_count;
             ++candidate_index) {
            const size_t candidate = matched[candidate_index];
            const gn_mvs_catalog_member *member =
                catalog_bios_member(catalog, candidate);
            if (seen[candidate] &&
                strcmp(seen_digests[candidate], digest) != 0) {
                if (failure_role != NULL)
                    *failure_role = (gn_mvs_archive_role)member->role;
                status = IMPORT_AMBIGUOUS;
                goto bios_index_fail;
            }
            for (size_t prior = 0u; prior < 3u; ++prior) {
                if (seen[prior] && source_geometry_equal(
                        member, catalog_bios_member(catalog, prior)) &&
                    strcmp(seen_digests[prior], digest) != 0) {
                    if (failure_role != NULL)
                        *failure_role = (gn_mvs_archive_role)member->role;
                    status = IMPORT_AMBIGUOUS;
                    goto bios_index_fail;
                }
            }
            if (!seen[candidate])
                memcpy(seen_digests[candidate], digest, sizeof(digest));
            seen[candidate] = 1u;
            index->matched_masks[i] |= (uint8_t)(1u << candidate);
        }
    }
    archive_free(temporary);
    if (!seen[0]) {
        if (failure_role != NULL)
            *failure_role = GN_MVS_ARCHIVE_ROLE_MAIN_BIOS;
        return index->named[0] ? IMPORT_BIOS_INCOMPATIBLE
                               : IMPORT_BIOS_MISSING;
    }
    if (!seen[1]) {
        if (failure_role != NULL)
            *failure_role = GN_MVS_ARCHIVE_ROLE_AUDIO_BIOS;
        return IMPORT_BIOS_MISSING;
    }
    if (!seen[2]) {
        if (failure_role != NULL)
            *failure_role = GN_MVS_ARCHIVE_ROLE_Y_ZOOM;
        return IMPORT_ZOOM_INCOMPATIBLE;
    }
    return IMPORT_OK;

bios_index_fail:
    archive_free(temporary);
    return status;
}

static int selected_profile_game_complete(
    const uint8_t *game_zip, size_t game_size,
    const gn_mvs_set_catalog *catalog, const gn_mvs_catalog_set *set,
    catalog_probe_state *probes, int *out_complete) {
    if (out_complete == NULL || set == NULL) return IMPORT_MALFORMED;
    *out_complete = 0;
    zip_entry entries[SOURCE_ENTRIES_MAX];
    size_t count = 0u;
    int status = parse_source_zip(game_zip, game_size, catalog, set, 0,
                                  probes, entries, &count);
    if (status != IMPORT_OK) return status;
    const gn_mvs_catalog_member *sources = set->members;
    const size_t source_count = set->member_count;
    const size_t source_base = set->first_member;
    uint8_t seen[GN_MVS_CATALOG_MAX_SET_MEMBERS] = {0u};
    char seen_digests[GN_MVS_CATALOG_MAX_SET_MEMBERS][41] = {{0}};
    uint8_t *temporary = (uint8_t *)archive_malloc(0x800000u);
    if (temporary == NULL) return IMPORT_MEMORY;

    for (size_t i = 0u; i < count; ++i) {
        if (candidate_mask_empty(entries[i].candidate_mask)) continue;
        status = source_expand(game_zip, &entries[i], temporary);
        if (status != IMPORT_OK) goto game_index_fail;
#if defined(MVS_IMPORT_TEST_IDENTITIES)
        const gn_mvs_catalog_member *named_fixture =
            find_catalog_source(set, entries[i].name);
        /* Synthetic masks begin with size-only candidates. Keep expansion,
         * CRC checks and their allocation failures above, but avoid hashing
         * entries that cannot meet the identity rules below. Production
         * already filters candidates by size and CRC during ZIP parsing. */
        uint8_t identity_mask[CANDIDATE_MASK_BYTES];
        candidate_mask_clear(identity_mask);
        for (size_t local = 0u; local < source_count; ++local) {
            const size_t candidate = source_base + local;
            if (!candidate_mask_test(entries[i].candidate_mask, local)) continue;
            const gn_mvs_catalog_member *member = &sources[local];
            if (entries[i].expanded != member->size) continue;
            uint32_t fixture_crc = 0u;
            char fixture_sha1[41];
            const int has_fixture_identity = test_identity_metadata(
                "GAME", candidate, &fixture_crc, fixture_sha1);
            if (has_fixture_identity) {
                if (entries[i].crc == fixture_crc)
                    candidate_mask_set(identity_mask, local);
            } else if (named_fixture != NULL) {
                if (named_fixture == member)
                    candidate_mask_set(identity_mask, local);
            } else {
#if defined(GLUEYNEO_SDK_TEST_HOOKS)
                if (entries[i].crc == member->crc)
                    candidate_mask_set(identity_mask, local);
#endif
            }
        }
        for (size_t local = 0u; local < source_count; ++local)
            if (!candidate_mask_test(identity_mask, local))
                candidate_mask_unset(entries[i].candidate_mask, local);
        if (candidate_mask_empty(entries[i].candidate_mask)) continue;
#endif
        char digest[41];
        sha1_hex(temporary, entries[i].expanded, digest);
        size_t matched[GN_MVS_CATALOG_MAX_SET_MEMBERS];
        size_t matched_count = 0u;
        for (size_t local = 0u; local < source_count; ++local) {
            const size_t candidate = source_base + local;
            (void)candidate;
            if (!candidate_mask_test(entries[i].candidate_mask, local))
                continue;
#if defined(GLUEYNEO_SDK_TEST_HOOKS)
            archive_test_note_candidate_attempt();
#endif
            const gn_mvs_catalog_member *member = &sources[local];
            if (entries[i].expanded != member->size) continue;
#if defined(MVS_IMPORT_TEST_IDENTITIES)
            uint32_t fixture_crc = 0u;
            char fixture_sha1[41];
            const int has_fixture_identity = test_identity_metadata(
                "GAME", candidate, &fixture_crc, fixture_sha1);
            if (has_fixture_identity) {
                if (entries[i].crc != fixture_crc ||
                    strcmp(digest, fixture_sha1) != 0) continue;
            } else if (named_fixture != NULL) {
                if (named_fixture != member) continue;
            } else {
#if defined(GLUEYNEO_SDK_TEST_HOOKS)
                if (entries[i].crc != member->crc ||
                    strcmp(digest, member->sha1) != 0) continue;
#else
                continue;
#endif
            }
#else
            if (entries[i].crc != member->crc ||
                strcmp(digest, member->sha1) != 0) continue;
#endif
            matched[matched_count++] = local;
        }
        if (matched_count > 1u) {
            const gn_mvs_catalog_member *first = &sources[matched[0]];
            for (size_t candidate_index = 1u;
                 candidate_index < matched_count; ++candidate_index) {
                if (!game_geometry_equal(
                        set, (uint16_t)(source_base + matched[0]), first,
                        (uint16_t)(source_base + matched[candidate_index]),
                        &sources[matched[candidate_index]])) {
                    status = IMPORT_AMBIGUOUS;
                    goto game_index_fail;
                }
            }
        }
        for (size_t candidate_index = 0u; candidate_index < matched_count;
             ++candidate_index) {
            const size_t local = matched[candidate_index];
            const gn_mvs_catalog_member *member = &sources[local];
            if (seen[local] && strcmp(seen_digests[local], digest) != 0) {
                status = IMPORT_AMBIGUOUS;
                goto game_index_fail;
            }
            for (size_t prior = 0u; prior < source_count; ++prior) {
                if (seen[prior] && game_geometry_equal(
                        set, (uint16_t)(source_base + local), member,
                        (uint16_t)(source_base + prior), &sources[prior]) &&
                    strcmp(seen_digests[prior], digest) != 0) {
                    status = IMPORT_AMBIGUOUS;
                    goto game_index_fail;
                }
            }
            if (!seen[local])
                memcpy(seen_digests[local], digest, sizeof(digest));
            seen[local] = 1u;
        }
    }
    archive_free(temporary);
    *out_complete = 1;
    for (size_t i = 0u; i < source_count; ++i)
        if (!seen[i]) *out_complete = 0;
    return IMPORT_OK;

game_index_fail:
    archive_free(temporary);
    return status;
}

static int normalize_selected_profile(
    const uint8_t *game_zip, size_t game_size,
    const uint8_t *bios_zip, size_t bios_size,
    const selected_bios_index *bios_index,
    const gn_mvs_set_catalog *catalog, const gn_mvs_catalog_set *set,
    catalog_probe_state *probes, uint8_t **out_bundle, size_t *out_size,
    gn_mvs_archive_role *failure_role) {
    if (failure_role != NULL) *failure_role = GN_MVS_ARCHIVE_ROLE_NONE;
    if (out_bundle == NULL || out_size == NULL || set == NULL)
        return IMPORT_MALFORMED;
    *out_bundle = NULL; *out_size = 0u;
    if (bios_index == NULL || game_size > SOURCE_ZIP_MAX ||
        bios_size > SOURCE_ZIP_MAX || game_size > SIZE_MAX - bios_size ||
        game_size + bios_size > 128u * 1024u * 1024u) return IMPORT_LIMIT;
    zip_entry game[SOURCE_ENTRIES_MAX]; size_t game_count = 0u;
    const gn_mvs_catalog_member *sources = set->members;
    const size_t source_count = set->member_count;
    const size_t source_base = set->first_member;
    int status = parse_source_zip(game_zip, game_size, catalog, set, 0,
                                  probes, game, &game_count);
    if (status != IMPORT_OK) return status;
    size_t expanded_total = 0u;
    for (size_t i = 0u; i < game_count; ++i) expanded_total += game[i].expanded;
    for (size_t i = 0u; i < bios_index->count; ++i) {
        if (bios_index->entries[i].expanded >
            SELECTED_EXPANDED_MAX - expanded_total) return IMPORT_LIMIT;
        expanded_total += bios_index->entries[i].expanded;
    }
    uint32_t output_roles[SELECTED_ROLE_MAX] = {0u};
    uint32_t output_count = SELECTED_ROLE_MAX;
    for (uint32_t role = 1u; role <= ZIP_LEGACY_ENTRIES; ++role)
        output_roles[role - 1u] = role;
    output_roles[AUDIO_BIOS_ROLE - 1u] = AUDIO_BIOS_ROLE;
    output_roles[Y_ZOOM_ROLE - 1u] = Y_ZOOM_ROLE;
    size_t output_size = BUNDLE_HEADER +
                         (size_t)output_count * BUNDLE_ENTRY_HEADER;
    const size_t output_max = set->profile == GN_MVS_CATALOG_PROFILE_LB2
                                  ? LB2_OUTPUT_MAX
                                  : set->profile == GN_MVS_CATALOG_PROFILE_GENERIC
                                        ? GENERIC_OUTPUT_MAX
                                        : OUTPUT_MAX;
    for (uint32_t index = 0u; index < output_count; ++index) {
        const uint32_t role_size = catalog_region_size(set, output_roles[index]);
        if (role_size > output_max - output_size) return IMPORT_LIMIT;
        output_size += role_size;
    }
    if (output_size > output_max) return IMPORT_LIMIT;
#if defined(MVS_IMPORT_TEST_IDENTITIES)
    /* Test-only allocation-failure seam, absent from the shipping importer. */
    const char *fail_mode = getenv("MVS_IMPORT_TEST_FAIL_ALLOC");
#if defined(GLUEYNEO_SDK_TEST_HOOKS)
    if (fail_mode != NULL && strcmp(fail_mode, "bundle") == 0)
        gn_mvs_archive_test_fail_allocation_after(1u);
    uint8_t *bundle = (uint8_t *)archive_calloc(1u, output_size);
#else
    uint8_t *bundle = fail_mode != NULL && strcmp(fail_mode, "bundle") == 0
        ? NULL : (uint8_t *)archive_calloc(1u, output_size);
#endif
#else
    uint8_t *bundle = (uint8_t *)archive_calloc(1u, output_size);
#endif
    if (bundle == NULL) return IMPORT_MEMORY;
    memcpy(bundle, "GNMV", 4u);
    put32(bundle + 4u, GNMV_VERSION_Y_ZOOM);
    put32(bundle + 8u, catalog_bundle_profile(set->profile));
    put32(bundle + 12u, output_count);
    uint8_t *regions[SELECTED_ROLE_MAX + 1u] = {NULL};
    size_t cursor = BUNDLE_HEADER;
    for (uint32_t index = 0u; index < output_count; ++index) {
        const uint32_t role = output_roles[index];
        const uint32_t role_size = catalog_region_size(set, role);
        put32(bundle + cursor, role);
        put64(bundle + cursor + 4u, role_size);
        cursor += BUNDLE_ENTRY_HEADER;
        regions[role] = bundle + cursor;
        cursor += role_size;
    }
    uint8_t *temporary = (uint8_t *)archive_malloc(0x800000u);
    if (temporary == NULL) { status = IMPORT_MEMORY; goto selected_fail; }
    uint8_t game_seen[GN_MVS_CATALOG_MAX_SET_MEMBERS] = {0};
    uint8_t bios_seen[3] = {0};
    /* The shared BIOS identity set was verified once before either profile is
     * considered, keeping the candidate-work ceiling independent of fallback. */
    for (size_t pass = 0u; pass < 2u; ++pass) {
        const size_t z = 1u - pass;
        const zip_entry *entries = z == 0u ? game : bios_index->entries;
        const size_t count = z == 0u ? game_count : bios_index->count;
        const uint8_t *zip = z == 0u ? game_zip : bios_zip;
        for (size_t i = 0u; i < count; ++i) {
            status = source_expand(zip, &entries[i], temporary);
            if (status != IMPORT_OK) {
                archive_free(temporary);
                goto selected_fail;
            }
            if (z == 1u) {
                const uint8_t candidate_mask = bios_index->matched_masks[i];
                if (candidate_mask == 0u) continue;
                for (size_t candidate = 0u; candidate < 3u; ++candidate) {
                    if ((candidate_mask & (uint8_t)(1u << candidate)) == 0u)
                        continue;
                    const gn_mvs_catalog_member *member =
                        catalog_bios_member(catalog, candidate);
                    const uint16_t member_index = (uint16_t)(
                        catalog->bios_first_member + candidate);
                    if (bios_seen[candidate]) {
                        if (!source_image_matches(set, member_index, member,
                                regions[member->role], temporary,
                                (size_t)entries[i].expanded)) {
                            if (failure_role != NULL)
                                *failure_role = (gn_mvs_archive_role)member->role;
                            archive_free(temporary);
                            status = IMPORT_AMBIGUOUS;
                            goto selected_fail;
                        }
                    } else {
                        status = source_image_write(
                            set, member_index, member, regions, temporary,
                            (size_t)entries[i].expanded, failure_role);
                        if (status != IMPORT_OK) {
                            archive_free(temporary);
                            goto selected_fail;
                        }
                    }
                    bios_seen[candidate] = 1u;
                }
                continue;
            }
            if (candidate_mask_empty(entries[i].candidate_mask)) continue;
            size_t matched[GN_MVS_CATALOG_MAX_SET_MEMBERS];
            size_t matched_count = 0u;
#if defined(MVS_IMPORT_TEST_IDENTITIES)
            const gn_mvs_catalog_member *named_fixture =
                find_catalog_source(set, entries[i].name);
#endif
#if !defined(MVS_IMPORT_TEST_IDENTITIES) || \
    defined(GLUEYNEO_SDK_TEST_HOOKS)
            char digest[41];
            sha1_hex(temporary, entries[i].expanded, digest);
#endif
            for (size_t local = 0u; local < source_count; ++local) {
                const size_t candidate = source_base + local;
                (void)candidate;
                if (!candidate_mask_test(entries[i].candidate_mask, local))
                    continue;
#if defined(GLUEYNEO_SDK_TEST_HOOKS)
                archive_test_note_candidate_attempt();
#endif
                const gn_mvs_catalog_member *candidate_member = &sources[local];
                if (entries[i].expanded != candidate_member->size) continue;
#if defined(MVS_IMPORT_TEST_IDENTITIES)
                uint32_t fixture_crc = 0u;
                char fixture_sha1[41];
                const int has_fixture_identity = test_identity_metadata(
                    "GAME", candidate, &fixture_crc, fixture_sha1);
                if (has_fixture_identity) {
                    if (entries[i].crc != fixture_crc ||
                        strcmp(digest, fixture_sha1) != 0) continue;
                } else if (named_fixture != NULL) {
                    if (named_fixture != candidate_member) continue;
                } else {
#if defined(GLUEYNEO_SDK_TEST_HOOKS)
                    if (entries[i].crc != candidate_member->crc ||
                        strcmp(digest, candidate_member->sha1) != 0) continue;
#else
                    continue;
#endif
                }
#else
                if (entries[i].crc != candidate_member->crc ||
                    strcmp(digest, candidate_member->sha1) != 0) continue;
#endif
                matched[matched_count++] = local;
            }
            if (matched_count == 0u) {
                /* Size and CRC are candidate hints only. A fully validated
                 * extra with a false hint stays an extra after SHA-1 fails. */
                continue;
            }
            const gn_mvs_catalog_member *member = &sources[matched[0]];
            for (size_t candidate_index = 1u; candidate_index < matched_count;
                 ++candidate_index) {
                const gn_mvs_catalog_member *candidate_member =
                    &sources[matched[candidate_index]];
                if (!game_geometry_equal(
                        set, (uint16_t)(source_base + matched[0]), member,
                        (uint16_t)(source_base + matched[candidate_index]),
                        candidate_member)) {
                    archive_free(temporary);
                    status = IMPORT_AMBIGUOUS;
                    goto selected_fail;
                }
            }
            for (size_t candidate_index = 0u; candidate_index < matched_count;
                 ++candidate_index) {
                const size_t local = matched[candidate_index];
                const gn_mvs_catalog_member *candidate_member = &sources[local];
                const uint16_t member_index = (uint16_t)(source_base + local);
                if (game_seen[local]) {
                    if (!source_image_matches(set, member_index,
                            candidate_member,
                            regions[candidate_member->role], temporary,
                            (size_t)entries[i].expanded)) {
                        if (failure_role != NULL)
                            *failure_role =
                                (gn_mvs_archive_role)candidate_member->role;
                        archive_free(temporary);
                        status = IMPORT_AMBIGUOUS;
                        goto selected_fail;
                    }
                    continue;
                }
                int alias_seen = 0;
                for (size_t prior = 0u; prior < source_count; ++prior) {
                    if (!game_seen[prior] || !game_geometry_equal(
                            set, member_index, candidate_member,
                            (uint16_t)(source_base + prior),
                            &sources[prior])) continue;
                    if (!source_image_matches(
                            set, (uint16_t)(source_base + prior),
                            &sources[prior], regions[candidate_member->role],
                            temporary, (size_t)entries[i].expanded)) {
                        if (failure_role != NULL)
                            *failure_role =
                                (gn_mvs_archive_role)candidate_member->role;
                        archive_free(temporary);
                        status = IMPORT_AMBIGUOUS;
                        goto selected_fail;
                    }
                    alias_seen = 1;
                    break;
                }
                if (!alias_seen) {
                    status = source_image_write(
                        set, member_index, candidate_member, regions, temporary,
                        (size_t)entries[i].expanded, failure_role);
                    if (status != IMPORT_OK) {
                        archive_free(temporary);
                        goto selected_fail;
                    }
                }
                game_seen[local] = 1u;
            }
        }
    }
    archive_free(temporary);
    if (!bios_seen[0]) {
        if (failure_role != NULL) *failure_role = GN_MVS_ARCHIVE_ROLE_MAIN_BIOS;
        status = bios_index->named[0] ? IMPORT_BIOS_INCOMPATIBLE
                                      : IMPORT_BIOS_MISSING;
        goto selected_fail;
    }
    if (!bios_seen[1]) {
        if (failure_role != NULL) *failure_role = GN_MVS_ARCHIVE_ROLE_AUDIO_BIOS;
        status = bios_index->named[1] ? IMPORT_BIOS_INCOMPATIBLE
                                      : IMPORT_BIOS_MISSING;
        goto selected_fail;
    }
    if (!bios_seen[2]) {
        if (failure_role != NULL) *failure_role = GN_MVS_ARCHIVE_ROLE_Y_ZOOM;
        status = IMPORT_ZOOM_INCOMPATIBLE;
        goto selected_fail;
    }
    for (size_t index = 0u; index < source_count; ++index) {
        if (!game_seen[index]) {
            status = IMPORT_UNSUPPORTED_SET;
            goto selected_fail;
        }
    }
    /* Region transforms run once over whole roles after every member is
     * written and before the bundle is published, in declared order. */
    status = region_transforms_apply(set, regions, failure_role);
    if (status != IMPORT_OK) goto selected_fail;
    put32(bundle + 4u, GNMV_VERSION_Y_ZOOM);
    put32(bundle + 12u, output_count);
    *out_bundle = bundle; *out_size = output_size;
    return IMPORT_OK;
selected_fail:
    archive_free(bundle);
    return status;
}

static int normalize_selected(const gn_mvs_archive_input *input,
                              const gn_mvs_set_catalog *catalog,
                              const char *set_id,
                              uint8_t **out_bundle, size_t *out_size,
                              gn_mvs_archive_role *failure_role) {
    if (failure_role != NULL) *failure_role = GN_MVS_ARCHIVE_ROLE_NONE;
    if (out_bundle == NULL || out_size == NULL || catalog == NULL)
        return IMPORT_MALFORMED;
    *out_bundle = NULL;
    *out_size = 0u;
    const uint8_t *game_zip = input->media;
    const size_t game_size = input->media_size;
    const uint8_t *bios_zip = input->bios;
    const size_t bios_size = input->bios_size;
    if (game_size > SOURCE_ZIP_MAX || bios_size > SOURCE_ZIP_MAX ||
        game_size > SIZE_MAX - bios_size ||
        game_size + bios_size > 128u * 1024u * 1024u)
        return IMPORT_LIMIT;

    catalog_probe_state probes = {0u, catalog->probe_budget};
    if (probes.budget == 0u) probes.budget = GN_MVS_CATALOG_PROBE_BUDGET;

    /* Preserve the existing malformed-game-before-BIOS error ordering. This
     * structural pass does not expand members or compare candidate identities. */
    zip_entry game_structure[SOURCE_ENTRIES_MAX];
    size_t game_structure_count = 0u;
    int status = parse_source_zip(game_zip, game_size, NULL, NULL, 0, NULL,
                                  game_structure, &game_structure_count);
    if (status != IMPORT_OK) return status;
    size_t game_expanded_total = 0u;
    for (size_t i = 0u; i < game_structure_count; ++i)
        game_expanded_total += game_structure[i].expanded;

    selected_bios_index bios_index;
    status = selected_bios_index_build(bios_zip, bios_size,
        game_expanded_total, catalog, &probes, &bios_index, failure_role);
    if (status != IMPORT_OK) return status;

    if (set_id != NULL) {
        const gn_mvs_catalog_set *only = catalog_find_set(catalog, set_id);
        if (only == NULL) return IMPORT_UNSUPPORTED_SET;
        return normalize_selected_profile(game_zip, game_size, bios_zip,
            bios_size, &bios_index, catalog, only, &probes, out_bundle,
            out_size, failure_role);
    }

    /* Try the catalog sets in a stable order. A set that reports
     * UNSUPPORTED_SET is known incomplete, so only later sets need a
     * completeness check after one succeeds. A merged archive that also
     * contains a complete later set is ambiguous regardless of ZIP order. */
    const gn_mvs_catalog_set *matched = NULL;
    size_t matched_index = 0u;
    for (size_t index = 0u; index < catalog->set_count; ++index) {
        const gn_mvs_catalog_set *set = &catalog->sets[index];
        if (set->profile == GN_MVS_CATALOG_PROFILE_SHARED) continue;
        status = normalize_selected_profile(game_zip, game_size, bios_zip,
            bios_size, &bios_index, catalog, set, &probes, out_bundle,
            out_size, failure_role);
        if (status == IMPORT_UNSUPPORTED_SET) continue;
        if (status != IMPORT_OK) return status;
        matched = set;
        matched_index = index;
        break;
    }
    if (matched == NULL) return IMPORT_UNSUPPORTED_SET;

    for (size_t index = matched_index + 1u; index < catalog->set_count;
         ++index) {
        const gn_mvs_catalog_set *set = &catalog->sets[index];
        if (set->profile == GN_MVS_CATALOG_PROFILE_SHARED) continue;
        int complete = 0;
        status = selected_profile_game_complete(game_zip, game_size, catalog,
                                                set, &probes, &complete);
        if (status != IMPORT_OK || complete) {
            archive_free(*out_bundle);
            *out_bundle = NULL;
            *out_size = 0u;
            return status != IMPORT_OK ? status : IMPORT_AMBIGUOUS;
        }
    }
    return IMPORT_OK;
}

gn_mvs_archive_result gn_mvs_archive_normalize_with_catalog_set(
    const gn_mvs_archive_input *input, const gn_mvs_set_catalog *catalog,
    const char *set_id) {
    gn_mvs_archive_result result = {NULL, 0u, GN_MVS_ARCHIVE_MALFORMED,
                                    GN_MVS_ARCHIVE_ROLE_NONE};
    if (input == NULL) return result;
    if (catalog == NULL) catalog = gn_mvs_set_catalog_builtin();

    uint8_t *bytes = NULL;
    size_t size = 0u;
    gn_mvs_archive_role role = GN_MVS_ARCHIVE_ROLE_NONE;
    int status;
    if (input->kind == GN_MVS_ARCHIVE_CANONICAL &&
        input->bios == NULL && input->bios_size == 0u) {
        status = normalize_canonical(input->media, input->media_size,
                                     &bytes, &size);
    } else if (input->kind == GN_MVS_ARCHIVE_SELECTED) {
        status = normalize_selected(input, catalog, set_id, &bytes, &size,
                                    &role);
    } else {
        status = IMPORT_MALFORMED;
    }

    result.status = (gn_mvs_archive_status)status;
    if (status == IMPORT_OK) {
        result.bytes = bytes;
        result.size = size;
        result.role = role;
    } else {
        archive_free(bytes);
        result.role = role;
    }
#if defined(GLUEYNEO_SDK_TEST_HOOKS)
    archive_test_report();
#endif
    return result;
}

gn_mvs_archive_result gn_mvs_archive_normalize_with_catalog(
    const gn_mvs_archive_input *input, const gn_mvs_set_catalog *catalog) {
    return gn_mvs_archive_normalize_with_catalog_set(input, catalog, NULL);
}

gn_mvs_archive_result gn_mvs_archive_normalize(const gn_mvs_archive_input *input) {
    return gn_mvs_archive_normalize_with_catalog(input,
                                                 gn_mvs_set_catalog_builtin());
}

#if defined(GLUEYNEO_SDK_TEST_HOOKS)
gn_mvs_archive_result gn_mvs_archive_test_normalize_with_set(
    const gn_mvs_archive_input *input, const char *set_id) {
    return gn_mvs_archive_normalize_with_catalog_set(input,
                                                     gn_mvs_set_catalog_builtin(),
                                                     set_id);
}
#endif

void gn_mvs_archive_result_dispose(gn_mvs_archive_result *result) {
    if (result == NULL) return;
    archive_free(result->bytes);
    memset(result, 0, sizeof(*result));
}

const char *gn_mvs_archive_error_message(gn_mvs_archive_status status,
                                         gn_mvs_archive_role role) {
    (void)role;
    switch (status) {
        case GN_MVS_ARCHIVE_MALFORMED: return "malformed ZIP32 media archive";
        case GN_MVS_ARCHIVE_UNSUPPORTED: return "archive uses an unsupported ZIP feature";
        case GN_MVS_ARCHIVE_LIMIT: return "media exceeds selected profile or resource limits";
        case GN_MVS_ARCHIVE_PROFILE: return "required MVS profile regions are missing or incompatible";
        case GN_MVS_ARCHIVE_DECOMPRESS: return "DEFLATE stream, expanded size, or CRC validation failed";
        case GN_MVS_ARCHIVE_MEMORY: return "insufficient memory for bounded media import";
        case GN_MVS_ARCHIVE_AMBIGUOUS: return "archive contains ambiguous MVS region entries";
        case GN_MVS_ARCHIVE_MISSING_INPUT: return "selected media input is missing or unreadable";
        case GN_MVS_ARCHIVE_UNSUPPORTED_SET: return "game archive is not the supported game set; supply the supported game archive";
        case GN_MVS_ARCHIVE_BIOS_MISSING: return "BIOS archive lacks the required BIOS member; supply the Europe MVS v2 BIOS archive";
        case GN_MVS_ARCHIVE_BIOS_INCOMPATIBLE: return "BIOS member does not match the required BIOS; supply the Europe MVS v2 BIOS archive";
        case GN_MVS_ARCHIVE_OUTPUT: return "normalized media could not be published atomically";
        case GN_MVS_ARCHIVE_ZOOM_INCOMPATIBLE: return "board zoom lookup does not match the required MVS data";
        case GN_MVS_ARCHIVE_PROBE_BUDGET: return "media set catalog probe budget exceeded";
        case GN_MVS_ARCHIVE_TRANSFORM_UNSUPPORTED:
            return "media requires an unimplemented load-time transform";
        case GN_MVS_ARCHIVE_OK: return "";
        default: return "MVS media import failed";
    }
}
