/* SPDX-License-Identifier: MIT */
#include "mvs_archive.h"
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
    uint64_t candidate_mask;
    uint32_t crc;
    uint32_t compressed;
    uint32_t expanded;
    uint32_t method;
    uint32_t data_offset;
    uint32_t extent_start;
    uint32_t extent_end;
    char name[64];
} zip_entry;

typedef struct {
    const char *name;
    uint32_t size;
    uint32_t role;
    uint32_t destination;
    uint32_t transform;
    uint32_t crc;
    const char *sha1;
} source_member;

typedef struct {
    zip_entry entries[SOURCE_ENTRIES_MAX];
    uint8_t matched_masks[SOURCE_ENTRIES_MAX];
    size_t count;
    int named[3];
} selected_bios_index;

enum { TRANSFORM_COPY, TRANSFORM_WORD_SWAP, TRANSFORM_EVEN, TRANSFORM_ODD };

static const source_member selected_sources[] = {
    {"250-p1.p1", 0x100000u, 2u, 0x000000u, TRANSFORM_WORD_SWAP, 0x81f1f60bu, "4c19f2e9824e606178ac1c9d4b0516fbaa625035"},
    {"250-p2.ep1", 0x400000u, 2u, 0x100000u, TRANSFORM_WORD_SWAP, 0x1fda2e12u, "18aaa7a3ba8da99f78c430e9be69ccde04bc04d9"},
    {"250-s1.s1", 0x020000u, 3u, 0u, TRANSFORM_COPY, 0xfb6f441du, "2cc392ecde5d5afb28ddbaa1030552b48571dcfb"},
    {"250-m1.m1", 0x020000u, 4u, 0u, TRANSFORM_COPY, 0xfd42a842u, "55769bad4860f64ef53a333e0da9e073db483d6a"},
    {"250-v1.v1", 0x400000u, 5u, 0x000000u, TRANSFORM_COPY, 0xc79ede73u, "ebfcc67204ff9677cf7972fd5b6b7faabf07280c"},
    {"250-v2.v2", 0x400000u, 5u, 0x400000u, TRANSFORM_COPY, 0xea9aabe1u, "526c42ca9a388f7435569400e2f132e2724c71ff"},
    {"250-v3.v3", 0x200000u, 5u, 0x800000u, TRANSFORM_COPY, 0x2ca65102u, "45979d1edb1fc774a415d9386f98d7cb252a2043"},
    {"250-c1.c1", 0x800000u, 6u, 0x0000000u, TRANSFORM_EVEN, 0x09a52c6fu, "c3e8a8ccdac0f8bddc4c3413277626532405fae2"},
    {"250-c2.c2", 0x800000u, 6u, 0x0000000u, TRANSFORM_ODD, 0x31679821u, "554f600a3aa09c16c13c625299b087a79d0d15c5"},
    {"250-c3.c3", 0x800000u, 6u, 0x1000000u, TRANSFORM_EVEN, 0xfd602019u, "c56646c62387bc1439d46610258c755beb8d7dd8"},
    {"250-c4.c4", 0x800000u, 6u, 0x1000000u, TRANSFORM_ODD, 0x31354513u, "31be8ea2498001f68ce4b06b8b90acbf2dcab6af"},
    {"250-c5.c5", 0x800000u, 6u, 0x2000000u, TRANSFORM_EVEN, 0xa4b56124u, "d41069856df990a1a99d39fb263c8303389d5475"},
    {"250-c6.c6", 0x800000u, 6u, 0x2000000u, TRANSFORM_ODD, 0x83e3e69du, "39be66287696829d243fb71b3fb8b7dc2bc3298f"},
};

/* Pinned MAME lastbld2 ID-0243 later revision, neogeo.cpp at
 * 31e52312c59e4d60d70235118bcbccd220f5232e. ZIP names are diagnostics only;
 * production selection uses size, CRC and SHA-1 before applying these loads. */
static const source_member selected_lb2_sources[] = {
    {"243-pg1.p1", 0x100000u, 2u, 0x000000u, TRANSFORM_WORD_SWAP, 0xaf1e6554u, "bd8526f60c2472937728a5d933fbd19d899f2cba"},
    {"243-pg2.sp2", 0x400000u, 2u, 0x100000u, TRANSFORM_WORD_SWAP, 0xadd4a30bu, "7db62564db49fe0218cbb35b119d62582a24d658"},
    {"243-s1.s1", 0x020000u, 3u, 0u, TRANSFORM_COPY, 0xc9cd2298u, "a9a18b5347f9dbe29a2ccb63fd4c8fd19537bf8b"},
    {"243-m1.m1", 0x020000u, 4u, 0u, TRANSFORM_COPY, 0xacf12d10u, "6e6b98cc1fa44f24a5168877559b0055e6957b60"},
    {"243-v1.v1", 0x400000u, 5u, 0x000000u, TRANSFORM_COPY, 0xf7ee6fbbu, "55137bcabeeb590e40a9b8a7c07dd106e4d12a90"},
    {"243-v2.v2", 0x400000u, 5u, 0x400000u, TRANSFORM_COPY, 0xaa9e4df6u, "a0b91f63e2552a8ad9e0d1af00e2c38288637161"},
    {"243-v3.v3", 0x400000u, 5u, 0x800000u, TRANSFORM_COPY, 0x4ac750b2u, "585a154acc67bd84ea5b944686b78ed082b768d9"},
    {"243-v4.v4", 0x400000u, 5u, 0xc00000u, TRANSFORM_COPY, 0xf5c64ba6u, "2eac455def8c27090862cc042f65a3a8aad88283"},
    {"243-c1.c1", 0x800000u, 6u, 0x0000000u, TRANSFORM_EVEN, 0x5839444du, "0616921c4cce20422563578bd0e806d359508599"},
    {"243-c2.c2", 0x800000u, 6u, 0x0000000u, TRANSFORM_ODD, 0xdd087428u, "ca27fdb60425664956a18c021ea465f452fb1527"},
    {"243-c3.c3", 0x800000u, 6u, 0x1000000u, TRANSFORM_EVEN, 0x6054cbe0u, "ec2f65e9c930250ee25fd064ee5ae76a7a9c61d9"},
    {"243-c4.c4", 0x800000u, 6u, 0x1000000u, TRANSFORM_ODD, 0x8bd2a9d2u, "0935df65cd2b0891a708bcc0f1c188148058d4b5"},
    {"243-c5.c5", 0x800000u, 6u, 0x2000000u, TRANSFORM_EVEN, 0x6a503dcfu, "23241b16d7e20f923d41186b29487ab922c7f530"},
    {"243-c6.c6", 0x800000u, 6u, 0x2000000u, TRANSFORM_ODD, 0xec9c36d0u, "e145e9e359000dda6e1dfe95a996bc6d29cfca21"},
};

/* Pinned MAME ordinary-MVS source manifests, neogeo.cpp at
 * 31e52312c59e4d60d70235118bcbccd220f5232e. These are verified set manifests,
 * not a general name classifier: production selection requires the exact
 * member size, CRC-32 and SHA-1 before applying the load below. */
static const source_member selected_lresort_sources[] = {
    {"024-p1.p1", 0x080000u, 2u, 0x000000u, TRANSFORM_WORD_SWAP, 0x89c4ab97u, "3a1817c427185ea1b44fe52f009c00b0a9007c85"},
    {"024-s1.s1", 0x020000u, 3u, 0u, TRANSFORM_COPY, 0x5cef5cc6u, "9ec305007bdb356e9f8f279beae5e2bcb3f2cf7b"},
    {"024-m1.m1", 0x020000u, 4u, 0u, TRANSFORM_COPY, 0xcec19742u, "ab6c6ba7737e68d2420a0617719c6d4c89039c45"},
    {"024-v1.v1", 0x100000u, 5u, 0x000000u, TRANSFORM_COPY, 0xefdfa063u, "e4609ecbcc1c820758f229da5145f51285b50555"},
    {"024-v2.v2", 0x100000u, 5u, 0x100000u, TRANSFORM_COPY, 0x3c7997c0u, "8cb7e8e69892b19d318978370dbc510d51b06a69"},
    {"024-c1.c1", 0x100000u, 6u, 0x000000u, TRANSFORM_EVEN, 0x3617c2dcu, "8de2643a618272f8aa1c705363edb007f4a5f5b7"},
    {"024-c2.c2", 0x100000u, 6u, 0x000000u, TRANSFORM_ODD, 0x3f0a7fd8u, "d0c9c7a9dde9ce175fb243d33ec11fa719d0158c"},
    {"024-c3.c3", 0x080000u, 6u, 0x200000u, TRANSFORM_EVEN, 0xe9f745f8u, "bbe6141da28b0db7bf5cf321d69b7e613e2414d7"},
    {"024-c4.c4", 0x080000u, 6u, 0x200000u, TRANSFORM_ODD, 0x7382fefbu, "e916dec5bb5462eb9ae9711f08c7388937abb980"},
};

static const source_member selected_neobombe_sources[] = {
    {"093-p1.p1", 0x100000u, 2u, 0x000000u, TRANSFORM_WORD_SWAP, 0xa1a71d0du, "059284c84f61a825923d86d2f29c91baa2c439cd"},
    {"093-s1.s1", 0x020000u, 3u, 0u, TRANSFORM_COPY, 0x4b3fa119u, "41cb0909bfb017eb6f2c530cb92a423319ed7ab1"},
    {"093-m1.m1", 0x020000u, 4u, 0u, TRANSFORM_COPY, 0xe81e780bu, "c56c53984e0f92e180e850c60a75f550ee84917c"},
    {"093-v1.v1", 0x400000u, 5u, 0x000000u, TRANSFORM_COPY, 0x02abd4b0u, "6bf33ebc9b01cd4a029f6a555694a9835e30ca1b"},
    {"093-v2.v2", 0x200000u, 5u, 0x400000u, TRANSFORM_COPY, 0xa92b8b3du, "b672c97b85d2f52eba3cb26025008ebc7a18312a"},
    {"093-c1.c1", 0x400000u, 6u, 0x000000u, TRANSFORM_EVEN, 0xd1f328f8u, "ddf71280c2ce85225f15fe9e973f330609281878"},
    {"093-c2.c2", 0x400000u, 6u, 0x000000u, TRANSFORM_ODD, 0x82c49540u, "5f37c1bc0d63c98a13967b44da3d2c85e6dbbe50"},
    {"093-c3.c3", 0x080000u, 6u, 0x800000u, TRANSFORM_EVEN, 0xe37578c5u, "20024caa0f09ee887a6418dd02d02a0df93786fd"},
    {"093-c4.c4", 0x080000u, 6u, 0x800000u, TRANSFORM_ODD, 0x59826783u, "0110a2b6186cca95f75225d4d0269d61c2ad25b1"},
};

static const source_member selected_lastblad_sources[] = {
    {"234-p1.p1", 0x100000u, 2u, 0x000000u, TRANSFORM_WORD_SWAP, 0xe123a5a3u, "a3ddabc00feeb54272b145246612ad4632b0e413"},
    {"234-p2.sp2", 0x400000u, 2u, 0x100000u, TRANSFORM_WORD_SWAP, 0x0fdc289eu, "1ff31c0b0f4f9ddbedaf4bcf927faaae81892ec7"},
    {"234-s1.s1", 0x020000u, 3u, 0u, TRANSFORM_COPY, 0x95561412u, "995de272f572fd08d909d3d0af4251b9957b3640"},
    {"234-m1.m1", 0x020000u, 4u, 0u, TRANSFORM_COPY, 0x087628eau, "48dcf739bb16699af4ab8ed632b7dcb25e470e06"},
    {"234-v1.v1", 0x400000u, 5u, 0x000000u, TRANSFORM_COPY, 0xed66b76fu, "8a05ff06d9b6f01c6c16b3026282eaabb0e25b44"},
    {"234-v2.v2", 0x400000u, 5u, 0x400000u, TRANSFORM_COPY, 0xa0e7f6e2u, "753ff74fa9294f695aae511ae01ead119b114a57"},
    {"234-v3.v3", 0x400000u, 5u, 0x800000u, TRANSFORM_COPY, 0xa506e1e2u, "b3e04ba1a5cb50b77c6fbe9fe353b9b64b6f3f74"},
    {"234-v4.v4", 0x400000u, 5u, 0xc00000u, TRANSFORM_COPY, 0x0e34157fu, "20a1f4833e5e29ba0073c1712d7a17ab7a2a035c"},
    {"234-c1.c1", 0x800000u, 6u, 0x0000000u, TRANSFORM_EVEN, 0x9f7e2bd3u, "2828aca0c0f5802110f10453c1cf640f69736554"},
    {"234-c2.c2", 0x800000u, 6u, 0x0000000u, TRANSFORM_ODD, 0x80623d3cu, "ad460615115ec8fb25206f012da59ecfc8059b64"},
    {"234-c3.c3", 0x800000u, 6u, 0x1000000u, TRANSFORM_EVEN, 0x91ab1a30u, "e3cf9133784bef2c8f1bfe45f277ccf82cc6f6a1"},
    {"234-c4.c4", 0x800000u, 6u, 0x1000000u, TRANSFORM_ODD, 0x3d60b037u, "78a50233bcd19e92c7b6f7ee1a53417d9db21f6a"},
    {"234-c5.c5", 0x400000u, 6u, 0x2000000u, TRANSFORM_EVEN, 0x1ba80ceeu, "0c59057183b5279b747e73213b4cd3c6d7ad9eb1"},
    {"234-c6.c6", 0x400000u, 6u, 0x2000000u, TRANSFORM_ODD, 0xbeafd091u, "55df9cc128eb0f00856de3996c946e3efe8f09a5"},
};

enum {
    SELECTED_PROFILE_MSX,
    SELECTED_PROFILE_LB2,
    SELECTED_PROFILE_LRESORT,
    SELECTED_PROFILE_NEOBOMBE,
    SELECTED_PROFILE_LASTBLAD,
    SELECTED_PROFILE_COUNT
};

#define SELECTED_SOURCES_MAX 14u
_Static_assert(sizeof(selected_sources) / sizeof(selected_sources[0]) <=
                   SELECTED_SOURCES_MAX, "MSX source table exceeds mask bound");
_Static_assert(sizeof(selected_lb2_sources) / sizeof(selected_lb2_sources[0]) <=
                   SELECTED_SOURCES_MAX, "LB2 source table exceeds mask bound");
_Static_assert(sizeof(selected_lresort_sources) /
                   sizeof(selected_lresort_sources[0]) <= SELECTED_SOURCES_MAX,
               "lresort source table exceeds mask bound");
_Static_assert(sizeof(selected_neobombe_sources) /
                   sizeof(selected_neobombe_sources[0]) <= SELECTED_SOURCES_MAX,
               "neobombe source table exceeds mask bound");
_Static_assert(sizeof(selected_lastblad_sources) /
                   sizeof(selected_lastblad_sources[0]) <= SELECTED_SOURCES_MAX,
               "lastblad source table exceeds mask bound");

static uint32_t expected_size(uint32_t role);

static const source_member *selected_sources_for_profile(int profile) {
    switch (profile) {
        case SELECTED_PROFILE_LB2: return selected_lb2_sources;
        case SELECTED_PROFILE_LRESORT: return selected_lresort_sources;
        case SELECTED_PROFILE_NEOBOMBE: return selected_neobombe_sources;
        case SELECTED_PROFILE_LASTBLAD: return selected_lastblad_sources;
        default: return selected_sources;
    }
}

static size_t selected_source_count(int profile) {
    switch (profile) {
        case SELECTED_PROFILE_LB2:
            return sizeof(selected_lb2_sources) / sizeof(selected_lb2_sources[0]);
        case SELECTED_PROFILE_LRESORT:
            return sizeof(selected_lresort_sources) /
                   sizeof(selected_lresort_sources[0]);
        case SELECTED_PROFILE_NEOBOMBE:
            return sizeof(selected_neobombe_sources) /
                   sizeof(selected_neobombe_sources[0]);
        case SELECTED_PROFILE_LASTBLAD:
            return sizeof(selected_lastblad_sources) /
                   sizeof(selected_lastblad_sources[0]);
        default:
            return sizeof(selected_sources) / sizeof(selected_sources[0]);
    }
}

static size_t selected_source_base(int profile) {
    switch (profile) {
        case SELECTED_PROFILE_LB2:
            return sizeof(selected_sources) / sizeof(selected_sources[0]);
        case SELECTED_PROFILE_LRESORT:
            return selected_source_base(SELECTED_PROFILE_LB2) +
                   selected_source_count(SELECTED_PROFILE_LB2);
        case SELECTED_PROFILE_NEOBOMBE:
            return selected_source_base(SELECTED_PROFILE_LRESORT) +
                   selected_source_count(SELECTED_PROFILE_LRESORT);
        case SELECTED_PROFILE_LASTBLAD:
            return selected_source_base(SELECTED_PROFILE_NEOBOMBE) +
                   selected_source_count(SELECTED_PROFILE_NEOBOMBE);
        default:
            return 0u;
    }
}

static uint32_t selected_bundle_profile(int profile) {
    switch (profile) {
        case SELECTED_PROFILE_LB2: return GN_MVS_PROFILE_LB2;
        case SELECTED_PROFILE_LRESORT:
        case SELECTED_PROFILE_NEOBOMBE:
        case SELECTED_PROFILE_LASTBLAD:
            return GN_MVS_PROFILE_GENERIC;
        default: return GN_MVS_PROFILE_MSX;
    }
}

static uint32_t expected_selected_size(uint32_t role, int profile) {
    if (role == 0u || role > SELECTED_ROLE_MAX) return 0u;
    if (profile == SELECTED_PROFILE_LB2) {
        static const uint32_t sizes[SELECTED_ROLE_MAX] = {
            0x80000u, 0x500000u, 0x20000u, 0x20000u, 0x1000000u,
            0x3000000u, 0x20000u, 0x20000u};
        return sizes[role - 1u];
    }
    if (profile == SELECTED_PROFILE_LRESORT) {
        static const uint32_t sizes[SELECTED_ROLE_MAX] = {
            0x80000u, 0x080000u, 0x20000u, 0x20000u, 0x200000u,
            0x300000u, 0x20000u, 0x20000u};
        return sizes[role - 1u];
    }
    if (profile == SELECTED_PROFILE_NEOBOMBE) {
        static const uint32_t sizes[SELECTED_ROLE_MAX] = {
            0x80000u, 0x100000u, 0x20000u, 0x20000u, 0x600000u,
            0x900000u, 0x20000u, 0x20000u};
        return sizes[role - 1u];
    }
    if (profile == SELECTED_PROFILE_LASTBLAD) {
        static const uint32_t sizes[SELECTED_ROLE_MAX] = {
            0x80000u, 0x500000u, 0x20000u, 0x20000u, 0x1000000u,
            0x2800000u, 0x20000u, 0x20000u};
        return sizes[role - 1u];
    }
    return expected_size(role);
}

static const source_member selected_bios = {
    "sp-s2.sp1", 0x20000u, 1u, 0u, TRANSFORM_WORD_SWAP,
    0x9036d879u, "4f5ed7105b7128794654ce82b51723e16e389543"
};

/* Metadata from pinned MAME neogeo.cpp at 31e52312c59e4d60d70235118bcbccd220f5232e.
 * When absent, no replacement or generated audio-BIOS content is supplied. */
static const source_member selected_audio_bios = {
    "sm1.sm1", 0x20000u, AUDIO_BIOS_ROLE, 0u, TRANSFORM_COPY,
    0x94416d67u, "42f9d7ddd6c0931fd64226a60dc73602b2819dcf"
};

/* The exact board lookup ROM in the pinned MAME neogeo.cpp source register. */
static const source_member selected_y_zoom = {
    "000-lo.lo", 0x20000u, Y_ZOOM_ROLE, 0u, TRANSFORM_COPY,
    0x5a86cff2u, "5992277debadeb64d1c1c64b0a92d9293eaf7e4a"
};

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
static const source_member *find_source(const char *name, int profile) {
    /* Exact fixture names keep older synthetic loader tests deterministic. */
    const source_member *sources = selected_sources_for_profile(profile);
    for (size_t i = 0u; i < selected_source_count(profile); ++i)
        if (strcmp(name, sources[i].name) == 0) return &sources[i];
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

static const source_member *bios_source_at(size_t index) {
    if (index == 0u) return &selected_bios;
    if (index == 1u) return &selected_audio_bios;
    if (index == 2u) return &selected_y_zoom;
    return NULL;
}

static const source_member *find_bios_source(const char *name) {
    for (size_t index = 0u; index < 3u; ++index) {
        const source_member *member = bios_source_at(index);
        if (member != NULL && strcmp(name, member->name) == 0) return member;
    }
    return NULL;
}

static uint64_t source_candidate_mask(const zip_entry *entry, int bios_archive,
                                     int profile) {
    uint64_t mask = 0u;
    const source_member *sources = selected_sources_for_profile(profile);
    const size_t source_count = selected_source_count(profile);
#if defined(MVS_IMPORT_TEST_IDENTITIES)
    if (bios_archive) {
        for (size_t index = 0u; index < 3u; ++index) {
            const source_member *member = bios_source_at(index);
            if (member != NULL && entry->expanded == member->size)
                mask |= UINT64_C(1) << index;
        }
    } else {
        const size_t base = selected_source_base(profile);
        for (size_t index = 0u; index < source_count; ++index) {
            if (entry->expanded == sources[index].size)
                mask |= UINT64_C(1) << (base + index);
        }
    }
#else
    if (bios_archive) {
        for (size_t index = 0u; index < 3u; ++index) {
            const source_member *member = bios_source_at(index);
            if (entry->expanded == member->size && entry->crc == member->crc)
                mask |= UINT64_C(1) << index;
        }
    } else {
        const size_t base = selected_source_base(profile);
        for (size_t index = 0u; index < source_count; ++index) {
            if (entry->expanded == sources[index].size &&
                entry->crc == sources[index].crc)
                mask |= UINT64_C(1) << (base + index);
        }
    }
#endif
    return mask;
}

static int parse_source_zip(const uint8_t *zip, size_t size, int bios_archive,
                            int profile,
                            zip_entry entries[SOURCE_ENTRIES_MAX], size_t *entry_count) {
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
                if (status == IMPORT_OK)
                    for (size_t i = 0u; i < found; ++i)
                            parsed[i].candidate_mask = source_candidate_mask(
                                &parsed[i], bios_archive, profile);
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

static int source_geometry_equal(const source_member *left,
                                 const source_member *right) {
    return left->role == right->role && left->destination == right->destination &&
           left->size == right->size && left->transform == right->transform;
}

static int source_image_matches(const source_member *member,
                                const uint8_t *region,
                                const uint8_t *source) {
    const uint8_t *destination = region + member->destination;
    if (member->transform == TRANSFORM_COPY)
        return memcmp(destination, source, member->size) == 0;
    if (member->transform == TRANSFORM_WORD_SWAP) {
        for (size_t index = 0u; index < member->size; index += 2u)
            if (destination[index] != source[index + 1u] ||
                destination[index + 1u] != source[index]) return 0;
        return 1;
    }
    const size_t lane = member->transform == TRANSFORM_ODD ? 1u : 0u;
    for (size_t index = 0u; index < member->size; ++index)
        if (destination[index * 2u + lane] != source[index]) return 0;
    return 1;
}

static void source_image_write(const source_member *member,
                               uint8_t *region,
                               const uint8_t *source) {
    uint8_t *destination = region + member->destination;
    if (member->transform == TRANSFORM_COPY) {
        memcpy(destination, source, member->size);
    } else if (member->transform == TRANSFORM_WORD_SWAP) {
        for (size_t index = 0u; index < member->size; index += 2u) {
            destination[index] = source[index + 1u];
            destination[index + 1u] = source[index];
        }
    } else {
        const size_t lane = member->transform == TRANSFORM_ODD ? 1u : 0u;
        for (size_t index = 0u; index < member->size; ++index)
            destination[index * 2u + lane] = source[index];
    }
}

static int selected_bios_index_build(const uint8_t *bios_zip, size_t bios_size,
                                     size_t game_expanded_total,
                                     selected_bios_index *index,
                                     gn_mvs_archive_role *failure_role) {
    if (index == NULL) return IMPORT_MALFORMED;
    memset(index, 0, sizeof(*index));
    int status = parse_source_zip(bios_zip, bios_size, 1,
        SELECTED_PROFILE_MSX, index->entries, &index->count);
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
        main_bios_hint |= (entry->candidate_mask & UINT64_C(1)) != 0u;
        const source_member *named = find_bios_source(entry->name);
        if (named == NULL) continue;
        const size_t source_index = named == &selected_bios ? 0u :
            named == &selected_audio_bios ? 1u : 2u;
        index->named[source_index] = 1;
        if (entry->expanded != named->size) {
            if (failure_role != NULL)
                *failure_role = (gn_mvs_archive_role)named->role;
            return named == &selected_y_zoom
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
        if (entry->candidate_mask == 0u) continue;
        status = source_expand(bios_zip, entry, temporary);
        if (status != IMPORT_OK) goto bios_index_fail;
        char digest[41];
        sha1_hex(temporary, entry->expanded, digest);
        size_t matched[3];
        size_t matched_count = 0u;
#if defined(MVS_IMPORT_TEST_IDENTITIES)
        const source_member *named_fixture = find_bios_source(entry->name);
#endif
        for (size_t candidate = 0u; candidate < 3u; ++candidate) {
            if ((entry->candidate_mask & (UINT64_C(1) << candidate)) == 0u)
                continue;
#if defined(GLUEYNEO_SDK_TEST_HOOKS)
            archive_test_note_candidate_attempt();
#endif
            const source_member *member = bios_source_at(candidate);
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
        const source_member *first = bios_source_at(matched[0]);
        for (size_t candidate_index = 1u; candidate_index < matched_count;
             ++candidate_index) {
            if (!source_geometry_equal(first,
                    bios_source_at(matched[candidate_index]))) {
                if (failure_role != NULL)
                    *failure_role = (gn_mvs_archive_role)first->role;
                status = IMPORT_AMBIGUOUS;
                goto bios_index_fail;
            }
        }
        for (size_t candidate_index = 0u; candidate_index < matched_count;
             ++candidate_index) {
            const size_t candidate = matched[candidate_index];
            const source_member *member = bios_source_at(candidate);
            if (seen[candidate] &&
                strcmp(seen_digests[candidate], digest) != 0) {
                if (failure_role != NULL)
                    *failure_role = (gn_mvs_archive_role)member->role;
                status = IMPORT_AMBIGUOUS;
                goto bios_index_fail;
            }
            for (size_t prior = 0u; prior < 3u; ++prior) {
                if (seen[prior] && source_geometry_equal(
                        member, bios_source_at(prior)) &&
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

static int selected_profile_game_complete(const uint8_t *game_zip,
                                          size_t game_size, int profile,
                                          int *out_complete) {
    if (out_complete == NULL) return IMPORT_MALFORMED;
    *out_complete = 0;
    zip_entry entries[SOURCE_ENTRIES_MAX];
    size_t count = 0u;
    int status = parse_source_zip(game_zip, game_size, 0, profile, entries,
                                  &count);
    if (status != IMPORT_OK) return status;
    const source_member *sources = selected_sources_for_profile(profile);
    const size_t source_count = selected_source_count(profile);
    const size_t source_base = selected_source_base(profile);
    uint8_t seen[SELECTED_SOURCES_MAX] = {0u};
    char seen_digests[SELECTED_SOURCES_MAX][41] = {{0}};
    uint8_t *temporary = (uint8_t *)archive_malloc(0x800000u);
    if (temporary == NULL) return IMPORT_MEMORY;

    for (size_t i = 0u; i < count; ++i) {
#if defined(MVS_IMPORT_TEST_IDENTITIES)
        uint64_t candidate_mask = entries[i].candidate_mask;
#else
        const uint64_t candidate_mask = entries[i].candidate_mask;
#endif
        if (candidate_mask == 0u) continue;
        status = source_expand(game_zip, &entries[i], temporary);
        if (status != IMPORT_OK) goto game_index_fail;
#if defined(MVS_IMPORT_TEST_IDENTITIES)
        const source_member *named_fixture = find_source(entries[i].name,
                                                        profile);
        /* Synthetic masks begin with size-only candidates. Keep expansion,
         * CRC checks and their allocation failures above, but avoid hashing
         * entries that cannot meet the identity rules below. Production
         * already filters candidates by size and CRC during ZIP parsing. */
        uint64_t identity_candidate_mask = 0u;
        for (size_t local = 0u; local < source_count; ++local) {
            const size_t candidate = source_base + local;
            const uint64_t bit = UINT64_C(1) << candidate;
            if ((candidate_mask & bit) == 0u) continue;
            const source_member *member = &sources[local];
            if (entries[i].expanded != member->size) continue;
            uint32_t fixture_crc = 0u;
            char fixture_sha1[41];
            const int has_fixture_identity = test_identity_metadata(
                "GAME", candidate, &fixture_crc, fixture_sha1);
            if (has_fixture_identity) {
                if (entries[i].crc == fixture_crc)
                    identity_candidate_mask |= bit;
            } else if (named_fixture != NULL) {
                if (named_fixture == member)
                    identity_candidate_mask |= bit;
            } else {
#if defined(GLUEYNEO_SDK_TEST_HOOKS)
                if (entries[i].crc == member->crc)
                    identity_candidate_mask |= bit;
#endif
            }
        }
        candidate_mask &= identity_candidate_mask;
        if (candidate_mask == 0u) continue;
#endif
        char digest[41];
        sha1_hex(temporary, entries[i].expanded, digest);
        size_t matched[SELECTED_SOURCES_MAX];
        size_t matched_count = 0u;
        for (size_t local = 0u; local < source_count; ++local) {
            const size_t candidate = source_base + local;
            if ((candidate_mask & (UINT64_C(1) << candidate)) == 0u)
                continue;
#if defined(GLUEYNEO_SDK_TEST_HOOKS)
            archive_test_note_candidate_attempt();
#endif
            const source_member *member = &sources[local];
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
            const source_member *first = &sources[matched[0]];
            for (size_t candidate_index = 1u;
                 candidate_index < matched_count; ++candidate_index) {
                if (!source_geometry_equal(first,
                        &sources[matched[candidate_index]])) {
                    status = IMPORT_AMBIGUOUS;
                    goto game_index_fail;
                }
            }
        }
        for (size_t candidate_index = 0u; candidate_index < matched_count;
             ++candidate_index) {
            const size_t local = matched[candidate_index];
            const source_member *member = &sources[local];
            if (seen[local] && strcmp(seen_digests[local], digest) != 0) {
                status = IMPORT_AMBIGUOUS;
                goto game_index_fail;
            }
            for (size_t prior = 0u; prior < source_count; ++prior) {
                if (seen[prior] && source_geometry_equal(
                        member, &sources[prior]) &&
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

static int normalize_selected_profile(const uint8_t *game_zip, size_t game_size,
                                      const uint8_t *bios_zip, size_t bios_size,
                                      const selected_bios_index *bios_index,
                                      int profile, uint8_t **out_bundle,
                                      size_t *out_size,
                                      gn_mvs_archive_role *failure_role) {
    if (failure_role != NULL) *failure_role = GN_MVS_ARCHIVE_ROLE_NONE;
    if (out_bundle == NULL || out_size == NULL) return IMPORT_MALFORMED;
    *out_bundle = NULL; *out_size = 0u;
    if (bios_index == NULL || game_size > SOURCE_ZIP_MAX || bios_size > SOURCE_ZIP_MAX || game_size > SIZE_MAX - bios_size ||
        game_size + bios_size > 128u * 1024u * 1024u) return IMPORT_LIMIT;
    zip_entry game[SOURCE_ENTRIES_MAX]; size_t game_count = 0u;
    const source_member *sources = selected_sources_for_profile(profile);
    const size_t source_count = selected_source_count(profile);
    const size_t source_base = selected_source_base(profile);
    int status = parse_source_zip(game_zip, game_size, 0, profile, game,
                                  &game_count);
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
    size_t output_size = BUNDLE_HEADER + (size_t)output_count * BUNDLE_ENTRY_HEADER;
    for (uint32_t index = 0u; index < output_count; ++index)
        output_size += expected_selected_size(output_roles[index], profile);
    if (output_size > (profile == SELECTED_PROFILE_LB2 ? LB2_OUTPUT_MAX
                                                       : OUTPUT_MAX))
        return IMPORT_LIMIT;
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
    put32(bundle + 8u, selected_bundle_profile(profile));
    put32(bundle + 12u, output_count);
    uint8_t *regions[SELECTED_ROLE_MAX + 1u] = {NULL}; size_t cursor = BUNDLE_HEADER;
    for (uint32_t index = 0u; index < output_count; ++index) {
        const uint32_t role = output_roles[index];
        const uint32_t role_size = expected_selected_size(role, profile);
        put32(bundle + cursor, role); put64(bundle + cursor + 4u, role_size); cursor += BUNDLE_ENTRY_HEADER;
        regions[role] = bundle + cursor; cursor += role_size;
    }
    uint8_t *temporary = (uint8_t *)archive_malloc(0x800000u);
    if (temporary == NULL) { status = IMPORT_MEMORY; goto selected_fail; }
    uint8_t game_seen[SELECTED_SOURCES_MAX] = {0};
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
            if (status != IMPORT_OK) { archive_free(temporary); goto selected_fail; }
            const uint64_t candidate_mask = z == 0u
                ? entries[i].candidate_mask
                : bios_index->matched_masks[i];
            if (candidate_mask == 0u) continue;
            if (z == 1u) {
                for (size_t candidate = 0u; candidate < 3u; ++candidate) {
                    if ((candidate_mask & (UINT64_C(1) << candidate)) == 0u)
                        continue;
                    const source_member *member = bios_source_at(candidate);
                    if (bios_seen[candidate]) {
                        if (!source_image_matches(member,
                                regions[member->role], temporary)) {
                            if (failure_role != NULL)
                                *failure_role = (gn_mvs_archive_role)member->role;
                            archive_free(temporary);
                            status = IMPORT_AMBIGUOUS;
                            goto selected_fail;
                        }
                    } else {
                        source_image_write(member, regions[member->role],
                                           temporary);
                    }
                    bios_seen[candidate] = 1u;
                }
                continue;
            }
            size_t matched[SELECTED_SOURCES_MAX];
            size_t matched_count = 0u;
#if defined(MVS_IMPORT_TEST_IDENTITIES)
            const source_member *named_fixture = find_source(
                entries[i].name, profile);
#endif
#if !defined(MVS_IMPORT_TEST_IDENTITIES) || \
    defined(GLUEYNEO_SDK_TEST_HOOKS)
            char digest[41];
            sha1_hex(temporary, entries[i].expanded, digest);
#endif
            for (size_t local = 0u; local < source_count; ++local) {
                const size_t candidate = source_base + local;
                if ((candidate_mask & (UINT64_C(1) << candidate)) == 0u)
                    continue;
#if defined(GLUEYNEO_SDK_TEST_HOOKS)
                archive_test_note_candidate_attempt();
#endif
                const source_member *candidate_member = &sources[local];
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
            const source_member *member = &sources[matched[0]];
            for (size_t candidate_index = 1u; candidate_index < matched_count;
                 ++candidate_index) {
                const source_member *candidate_member =
                    &sources[matched[candidate_index]];
                if (!source_geometry_equal(member, candidate_member)) {
                    archive_free(temporary);
                    status = IMPORT_AMBIGUOUS;
                    goto selected_fail;
                }
            }
            for (size_t candidate_index = 0u; candidate_index < matched_count;
                 ++candidate_index) {
                const size_t local = matched[candidate_index];
                const source_member *candidate_member = &sources[local];
                if (game_seen[local]) {
                    if (!source_image_matches(candidate_member,
                            regions[candidate_member->role], temporary)) {
                        if (failure_role != NULL)
                            *failure_role = (gn_mvs_archive_role)candidate_member->role;
                        archive_free(temporary);
                        status = IMPORT_AMBIGUOUS;
                        goto selected_fail;
                    }
                    continue;
                }
                int alias_seen = 0;
                for (size_t prior = 0u; prior < source_count; ++prior) {
                    if (!game_seen[prior] || !source_geometry_equal(
                            candidate_member, &sources[prior])) continue;
                    if (!source_image_matches(&sources[prior],
                            regions[candidate_member->role], temporary)) {
                        if (failure_role != NULL)
                            *failure_role = (gn_mvs_archive_role)candidate_member->role;
                        archive_free(temporary);
                        status = IMPORT_AMBIGUOUS;
                        goto selected_fail;
                    }
                    alias_seen = 1;
                    break;
                }
                if (!alias_seen) {
                    source_image_write(candidate_member,
                                       regions[candidate_member->role],
                                       temporary);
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
    put32(bundle + 4u, GNMV_VERSION_Y_ZOOM);
    put32(bundle + 12u, output_count);
    *out_bundle = bundle; *out_size = output_size;
    return IMPORT_OK;
selected_fail:
    archive_free(bundle);
    return status;
}

static int normalize_selected(const uint8_t *game_zip, size_t game_size,
                              const uint8_t *bios_zip, size_t bios_size,
                              uint8_t **out_bundle, size_t *out_size,
                              gn_mvs_archive_role *failure_role) {
    if (failure_role != NULL) *failure_role = GN_MVS_ARCHIVE_ROLE_NONE;
    if (out_bundle == NULL || out_size == NULL) return IMPORT_MALFORMED;
    *out_bundle = NULL;
    *out_size = 0u;
    if (game_size > SOURCE_ZIP_MAX || bios_size > SOURCE_ZIP_MAX ||
        game_size > SIZE_MAX - bios_size ||
        game_size + bios_size > 128u * 1024u * 1024u)
        return IMPORT_LIMIT;

    /* Preserve the existing malformed-game-before-BIOS error ordering. This
     * structural pass does not expand members or compare candidate identities. */
    zip_entry game_structure[SOURCE_ENTRIES_MAX];
    size_t game_structure_count = 0u;
    int status = parse_source_zip(game_zip, game_size, 0,
        SELECTED_PROFILE_MSX, game_structure, &game_structure_count);
    if (status != IMPORT_OK) return status;
    size_t game_expanded_total = 0u;
    for (size_t i = 0u; i < game_structure_count; ++i)
        game_expanded_total += game_structure[i].expanded;

    selected_bios_index bios_index;
    status = selected_bios_index_build(bios_zip, bios_size,
        game_expanded_total, &bios_index, failure_role);
    if (status != IMPORT_OK) return status;

    /* Try the finite verified set manifests in a stable order. A profile that
     * reports UNSUPPORTED_SET is known incomplete, so only profiles later in
     * this order need a completeness check after one succeeds. A merged archive
     * that also contains a complete later profile is ambiguous regardless of
     * ZIP entry order. */
    static const int profile_order[SELECTED_PROFILE_COUNT] = {
        SELECTED_PROFILE_MSX, SELECTED_PROFILE_LB2, SELECTED_PROFILE_LRESORT,
        SELECTED_PROFILE_NEOBOMBE, SELECTED_PROFILE_LASTBLAD};
    int matched = -1;
    for (int index = 0; index < SELECTED_PROFILE_COUNT; ++index) {
        status = normalize_selected_profile(game_zip, game_size, bios_zip,
            bios_size, &bios_index, profile_order[index], out_bundle, out_size,
            failure_role);
        if (status == IMPORT_UNSUPPORTED_SET) continue;
        if (status != IMPORT_OK) return status;
        matched = index;
        break;
    }
    if (matched < 0) return IMPORT_UNSUPPORTED_SET;

    for (int index = matched + 1; index < SELECTED_PROFILE_COUNT; ++index) {
        int complete = 0;
        status = selected_profile_game_complete(game_zip, game_size,
            profile_order[index], &complete);
        if (status != IMPORT_OK || complete) {
            archive_free(*out_bundle);
            *out_bundle = NULL;
            *out_size = 0u;
            return status != IMPORT_OK ? status : IMPORT_AMBIGUOUS;
        }
    }
    return IMPORT_OK;
}


gn_mvs_archive_result gn_mvs_archive_normalize(const gn_mvs_archive_input *input) {
    gn_mvs_archive_result result = {NULL, 0u, GN_MVS_ARCHIVE_MALFORMED,
                                    GN_MVS_ARCHIVE_ROLE_NONE};
    if (input == NULL) return result;

    uint8_t *bytes = NULL;
    size_t size = 0u;
    gn_mvs_archive_role role = GN_MVS_ARCHIVE_ROLE_NONE;
    int status;
    if (input->kind == GN_MVS_ARCHIVE_CANONICAL &&
        input->bios == NULL && input->bios_size == 0u) {
        status = normalize_canonical(input->media, input->media_size,
                                     &bytes, &size);
    } else if (input->kind == GN_MVS_ARCHIVE_SELECTED) {
        status = normalize_selected(input->media, input->media_size,
                                    input->bios, input->bios_size,
                                    &bytes, &size, &role);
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
        case GN_MVS_ARCHIVE_OK: return "";
        default: return "MVS media import failed";
    }
}
