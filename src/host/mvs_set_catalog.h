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

/* Named transform ids. Append-only: the ids are persisted in generated catalog
 * data, so a new transform takes the next id and existing ids never change. */
#define GN_MVS_TRANSFORM_COPY 0u
#define GN_MVS_TRANSFORM_WORD_SWAP 1u
#define GN_MVS_TRANSFORM_EVEN 2u
#define GN_MVS_TRANSFORM_ODD 3u
#define GN_MVS_TRANSFORM_WORD32_SWAP 4u
#define GN_MVS_TRANSFORM_WORD32 5u
#define GN_MVS_TRANSFORM_BYTE32_LANE0 6u
#define GN_MVS_TRANSFORM_BYTE32_LANE1 7u
#define GN_MVS_TRANSFORM_BYTE32_LANE2 8u
#define GN_MVS_TRANSFORM_BYTE32_LANE3 9u
/* Ids 10 and above are reserved for future placement transforms and remain
 * unassigned; an id outside the table above is an unknown placement id, never
 * a recognized-unimplemented one. Whole-region transforms are a separate,
 * append-only id space (below) and never share a number with a placement
 * transform. */
#define GN_MVS_TRANSFORM_UNKNOWN UINT32_MAX

/* Named whole-region transform ids. Append-only and separate from the
 * placement id space: a region id is never accepted by a placement write and
 * a placement id is never accepted as a region transform. */
#define GN_MVS_REGION_TRANSFORM_CMC42_GFX 0u
#define GN_MVS_REGION_TRANSFORM_CMC50_GFX 1u
#define GN_MVS_REGION_TRANSFORM_SFIX_GENERATE 2u
#define GN_MVS_REGION_TRANSFORM_SFIX_GENERATE_512K 3u
#define GN_MVS_REGION_TRANSFORM_KOF98_PROT 4u
#define GN_MVS_REGION_TRANSFORM_SMA_PROT 5u
#define GN_MVS_REGION_TRANSFORM_K2K2_PROT 6u
#define GN_MVS_REGION_TRANSFORM_CMC50_M1 7u
#define GN_MVS_REGION_TRANSFORM_UNKNOWN UINT32_MAX

/* Bound on the declared region-transform list per set. */
#define GN_MVS_CATALOG_MAX_REGION_TRANSFORMS 64u

/* One whole-region load-time transform, applied once after every member has
 * been written and before the bundle is published, in declared order.
 * `role` is the target role (1..8), `source_role` the source role, and `size`
 * the number of bytes written at the start of the target. A zero size is
 * invalid; `key` is transform-specific and must be zero for sfix_generate. */
typedef struct {
    uint16_t set_index;
    uint8_t role;
    uint8_t source_role;
    uint32_t transform;
    uint32_t key;
    uint32_t size;
} gn_mvs_catalog_region_transform;

/* One placement of a member's expanded source bytes. A member with no
 * placement records in its set uses its member-record destination/transform
 * as one implicit placement, preserving the five legacy normalized outputs. */
typedef struct {
    uint16_t member_index; /* global catalog member index */
    uint32_t source_offset;
    uint32_t size;
    uint32_t destination;
    uint32_t transform;
} gn_mvs_catalog_placement;

/* A zero-filled region descriptor. Fill-only roles have no member record. */
typedef struct {
    uint16_t set_index;
    uint8_t role; /* 1..8 */
    uint32_t size;
    uint32_t value; /* nonzero values are rejected until implemented */
} gn_mvs_catalog_fill;

typedef struct {
    const char *set_id;
    uint32_t profile;
    uint16_t member_count;
    uint16_t first_member; /* global candidate base for this set */
    const gn_mvs_catalog_member *members;
    uint32_t region_size[8]; /* roles 1..8; zero means absent */
    const gn_mvs_catalog_placement *placements;
    size_t placement_count;
    const gn_mvs_catalog_fill *fills;
    size_t fill_count;
    const gn_mvs_catalog_region_transform *region_transforms;
    size_t region_transform_count;
} gn_mvs_catalog_set;

/* Named transform table. `gn_mvs_transform_id()` returns
 * GN_MVS_TRANSFORM_UNKNOWN for a name absent from the table. */
uint32_t gn_mvs_transform_id(const char *name);
int gn_mvs_transform_implemented(uint32_t id);
/* Destination bytes written per source byte; 0 for an unknown id. */
uint32_t gn_mvs_transform_span(uint32_t id);

/* Named region-transform table, separate from the placement table.
 * `gn_mvs_region_transform_id()` returns GN_MVS_REGION_TRANSFORM_UNKNOWN for
 * a name absent from the table. `known` is true for a recognized id whether
 * or not it is implemented; `implemented` is true only for ids this build can
 * apply. */
uint32_t gn_mvs_region_transform_id(const char *name);
int gn_mvs_region_transform_known(uint32_t id);
int gn_mvs_region_transform_implemented(uint32_t id);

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

/* Bounded GNSET v1/v2/v3 loader. The returned object owns all catalog storage
 * and must be disposed. The loader validates the header, every record offset
 * and length, every string bound, every member destination against its region,
 * the sorted index order, the body SHA-256 and, for v3, every region-transform
 * record before exposing a catalog. Version 1 and 2 catalogs expose a null
 * region array with a zero count. */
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
