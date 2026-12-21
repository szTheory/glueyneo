/* SPDX-License-Identifier: MIT */
#ifndef GLUEYNEO_MVS_SET_CATALOG_H
#define GLUEYNEO_MVS_SET_CATALOG_H

#include <stddef.h>
#include <stdint.h>

#include "mvs_archive.h"

/* Host-only set catalog. The native core never links this module: the catalog
 * is consumed by the bounded archive normalizer and the importer only. */

#define GN_MVS_CATALOG_MAX_SETS 512u
#define GN_MVS_CATALOG_MAX_MEMBERS 8192u
#define GN_MVS_CATALOG_MAX_SET_MEMBERS 255u
#define GN_MVS_CATALOG_MAX_STRING_BYTES (256u * 1024u)
#define GN_MVS_CATALOG_MAX_REGION_BYTES (64u * 1024u * 1024u)
#define GN_MVS_CATALOG_MAX_TOTAL_REGION_BYTES (134u * 1024u * 1024u)
#define GN_MVS_CATALOG_MAX_MEMBER_BYTES (8u * 1024u * 1024u)
#define GN_MVS_CATALOG_PROBE_BUDGET 256u

/* GNSET v1 profile identifiers. The shared value marks the BIOS member set. */
#define GN_MVS_CATALOG_PROFILE_SHARED 0u
#define GN_MVS_CATALOG_PROFILE_MSX 1u
#define GN_MVS_CATALOG_PROFILE_LB2 2u
#define GN_MVS_CATALOG_PROFILE_GENERIC 3u

/* Field order matches the generated compatibility tables and the legacy
 * `source_member` struct so the generated include compiles directly. */
typedef struct {
    const char *name;
    uint32_t size;
    uint32_t role;
    uint32_t destination;
    uint32_t transform;
    uint32_t crc;
    const char *sha1;
} gn_mvs_catalog_member;

typedef struct {
    const char *set_id;
    uint32_t profile;
    uint16_t member_count;
    uint16_t first_member; /* global candidate base for this set */
    const gn_mvs_catalog_member *members;
    uint32_t region_size[8]; /* roles 1..8; zero means absent */
} gn_mvs_catalog_set;

/* Sorted ascending by (size, crc32, member_index). */
typedef struct {
    uint32_t size;
    uint32_t crc32;
    uint16_t member_index;
    uint16_t flags;
} gn_mvs_catalog_index;

typedef struct {
    const gn_mvs_catalog_set *sets;
    size_t set_count;
    /* The three shared BIOS members in candidate order (main, audio, zoom).
     * File catalogs allocate this pointer table; the built-in catalog is
     * static. */
    const gn_mvs_catalog_member *const *bios_members;
    size_t bios_count;
    uint16_t bios_first_member;
    const gn_mvs_catalog_index *index;
    size_t index_count;
    size_t probe_budget;
} gn_mvs_set_catalog;

/* The compiled-in catalog, generated from the pinned MAME metadata. */
const gn_mvs_set_catalog *gn_mvs_set_catalog_builtin(void);

/* Catalog-parameterized normalization. `catalog == NULL` means the built-in
 * catalog. `gn_mvs_archive_normalize()` keeps its signature and uses the
 * built-in catalog. */
gn_mvs_archive_result gn_mvs_archive_normalize_with_catalog(
    const gn_mvs_archive_input *input, const gn_mvs_set_catalog *catalog);

/* Same as above, but restricts selected-mode resolution to one named set.
 * An unknown or absent set id returns GN_MVS_ARCHIVE_UNSUPPORTED_SET. */
gn_mvs_archive_result gn_mvs_archive_normalize_with_catalog_set(
    const gn_mvs_archive_input *input, const gn_mvs_set_catalog *catalog,
    const char *set_id);

/* Bounded GNSET v1 loader. The returned object owns all catalog storage and
 * must be disposed. The loader validates the header, every record offset and
 * length, every string bound, every member destination against its region,
 * the sorted index order, and the body SHA-256 before exposing a catalog. */
typedef struct gn_mvs_catalog_file gn_mvs_catalog_file;

gn_mvs_archive_status gn_mvs_set_catalog_file_load(
    const uint8_t *bytes, size_t size, gn_mvs_catalog_file **out_catalog);
const gn_mvs_set_catalog *gn_mvs_set_catalog_file_view(
    const gn_mvs_catalog_file *file);
void gn_mvs_set_catalog_file_dispose(gn_mvs_catalog_file *file);

#if defined(GLUEYNEO_SDK_TEST_HOOKS)
/* Private identity helpers shared with the catalog contract tests. */
void gn_mvs_catalog_test_sha1_hex(const uint8_t *data, size_t length,
                                  char output[41]);
void gn_mvs_catalog_test_sha256(const uint8_t *data, size_t length,
                                uint8_t output[32]);
#endif

#endif
