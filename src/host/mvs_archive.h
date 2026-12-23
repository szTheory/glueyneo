/* SPDX-License-Identifier: MIT */
#ifndef GLUEYNEO_MVS_ARCHIVE_H
#define GLUEYNEO_MVS_ARCHIVE_H

#include <stddef.h>
#include <stdint.h>

typedef enum {
    GN_MVS_ARCHIVE_OK = 0,
    GN_MVS_ARCHIVE_MALFORMED = 1,
    GN_MVS_ARCHIVE_UNSUPPORTED = 2,
    GN_MVS_ARCHIVE_LIMIT = 3,
    GN_MVS_ARCHIVE_PROFILE = 4,
    GN_MVS_ARCHIVE_DECOMPRESS = 5,
    GN_MVS_ARCHIVE_MEMORY = 6,
    GN_MVS_ARCHIVE_AMBIGUOUS = 7,
    GN_MVS_ARCHIVE_MISSING_INPUT = 8,
    GN_MVS_ARCHIVE_UNSUPPORTED_SET = 9,
    GN_MVS_ARCHIVE_BIOS_MISSING = 10,
    GN_MVS_ARCHIVE_BIOS_INCOMPATIBLE = 11,
    GN_MVS_ARCHIVE_OUTPUT = 12,
    GN_MVS_ARCHIVE_ZOOM_INCOMPATIBLE = 13,
    GN_MVS_ARCHIVE_PROBE_BUDGET = 14,
    GN_MVS_ARCHIVE_TRANSFORM_UNSUPPORTED = 15
} gn_mvs_archive_status;

typedef enum {
    GN_MVS_ARCHIVE_ROLE_NONE = 0,
    GN_MVS_ARCHIVE_ROLE_MAIN_BIOS = 1,
    GN_MVS_ARCHIVE_ROLE_AUDIO_BIOS = 7,
    GN_MVS_ARCHIVE_ROLE_Y_ZOOM = 8
} gn_mvs_archive_role;

typedef enum {
    GN_MVS_ARCHIVE_CANONICAL = 0,
    GN_MVS_ARCHIVE_SELECTED = 1
} gn_mvs_archive_kind;

typedef struct {
    gn_mvs_archive_kind kind;
    const uint8_t *media;
    size_t media_size;
    const uint8_t *bios;
    size_t bios_size;
} gn_mvs_archive_input;

typedef struct {
    uint8_t *bytes;
    size_t size;
    gn_mvs_archive_status status;
    gn_mvs_archive_role role;
} gn_mvs_archive_result;

/* Host-only buffer API. A successful result owns bytes until disposed. */
gn_mvs_archive_result gn_mvs_archive_normalize(const gn_mvs_archive_input *input);
void gn_mvs_archive_result_dispose(gn_mvs_archive_result *result);
const char *gn_mvs_archive_error_message(gn_mvs_archive_status status,
                                         gn_mvs_archive_role role);

#if defined(GLUEYNEO_SDK_TEST_HOOKS)
typedef struct {
    size_t live_bytes;
    size_t peak_bytes;
    size_t allocation_attempts;
    size_t candidate_attempts;
} gn_mvs_archive_test_stats;

/* Private parser instrumentation. These declarations are absent from normal
 * builds and do not change the installed core ABI. */
void gn_mvs_archive_test_stats_reset(void);
void gn_mvs_archive_test_stats_read(gn_mvs_archive_test_stats *out_stats);
void gn_mvs_archive_test_fail_allocation_after(size_t attempt);
/* Private pinned-set normalize. The allocation-lifecycle control exercises
 * failure recovery, not catalog-wide set resolution, so it resolves one named
 * set instead of expanding the archive once per catalog set. */
gn_mvs_archive_result gn_mvs_archive_test_normalize_with_set(
    const gn_mvs_archive_input *input, const char *set_id);
#endif

#endif
