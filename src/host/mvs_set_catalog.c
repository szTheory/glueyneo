/* SPDX-License-Identifier: MIT */
#include "mvs_set_catalog.h"

#include <string.h>

/* The v3 include pulls the frozen v1 table include exactly once and then adds
 * the extended catalog arrays, including the whole-region transform rows. It
 * is compiled here rather than in the normalizer so the engine consumes a
 * catalog view. Including the v1 include directly as well would redefine every
 * legacy table in this translation unit. The v2 include stays generated and
 * pinned as the compatibility oracle but is not compiled. */
typedef gn_mvs_catalog_member source_member;
/* The generator emits bare `TRANSFORM_<NAME>` tokens for every manifest
 * transform name, so each one must be defined in this translation unit (the
 * only one that includes the generated table). Bind every symbol to the
 * persisted macro id so the emitted row and the runtime transform table can
 * never drift. */
enum {
    TRANSFORM_COPY = GN_MVS_TRANSFORM_COPY,
    TRANSFORM_WORD_SWAP = GN_MVS_TRANSFORM_WORD_SWAP,
    TRANSFORM_EVEN = GN_MVS_TRANSFORM_EVEN,
    TRANSFORM_ODD = GN_MVS_TRANSFORM_ODD,
    TRANSFORM_WORD32_SWAP = GN_MVS_TRANSFORM_WORD32_SWAP,
    TRANSFORM_WORD32 = GN_MVS_TRANSFORM_WORD32,
    TRANSFORM_BYTE32_LANE0 = GN_MVS_TRANSFORM_BYTE32_LANE0,
    TRANSFORM_BYTE32_LANE1 = GN_MVS_TRANSFORM_BYTE32_LANE1,
    TRANSFORM_BYTE32_LANE2 = GN_MVS_TRANSFORM_BYTE32_LANE2,
    TRANSFORM_BYTE32_LANE3 = GN_MVS_TRANSFORM_BYTE32_LANE3,
};
_Static_assert(TRANSFORM_WORD32_SWAP == GN_MVS_TRANSFORM_WORD32_SWAP,
               "generated word32_swap symbol must match the persisted id");
/* Region rows use their own persisted id space. A region id is never a
 * placement id, so these symbols are deliberately distinct. */
enum {
    TRANSFORM_REGION_CMC42_GFX = GN_MVS_REGION_TRANSFORM_CMC42_GFX,
    TRANSFORM_REGION_CMC50_GFX = GN_MVS_REGION_TRANSFORM_CMC50_GFX,
    TRANSFORM_REGION_SFIX_GENERATE = GN_MVS_REGION_TRANSFORM_SFIX_GENERATE,
    TRANSFORM_REGION_SFIX_GENERATE_512K = GN_MVS_REGION_TRANSFORM_SFIX_GENERATE_512K,
    TRANSFORM_REGION_KOF98_PROT = GN_MVS_REGION_TRANSFORM_KOF98_PROT,
    TRANSFORM_REGION_SMA_PROT = GN_MVS_REGION_TRANSFORM_SMA_PROT,
    TRANSFORM_REGION_K2K2_PROT = GN_MVS_REGION_TRANSFORM_K2K2_PROT,
    TRANSFORM_REGION_CMC50_M1 = GN_MVS_REGION_TRANSFORM_CMC50_M1,
};
_Static_assert(TRANSFORM_REGION_SFIX_GENERATE ==
                   GN_MVS_REGION_TRANSFORM_SFIX_GENERATE,
               "generated region symbol must match the persisted id");
#include "../../corpus/generated/mvs_set_catalog_v3.inc"

#define CATALOG_COUNT(table) (sizeof(table) / sizeof((table)[0]))

/* The single named transform table. Ids are append-only and match the
 * manifest `transform` names; plan 06 implements `word32_swap` additively
 * without changing any id or span. */
typedef struct {
    const char *name;
    uint32_t id;
    uint32_t span;
    int implemented;
} named_transform;

static const named_transform named_transforms[] = {
    {"copy", GN_MVS_TRANSFORM_COPY, 1u, 1},
    {"word_swap", GN_MVS_TRANSFORM_WORD_SWAP, 1u, 1},
    {"even", GN_MVS_TRANSFORM_EVEN, 2u, 1},
    {"odd", GN_MVS_TRANSFORM_ODD, 2u, 1},
    {"word32_swap", GN_MVS_TRANSFORM_WORD32_SWAP, 2u, 1},
    {"word32", GN_MVS_TRANSFORM_WORD32, 2u, 0},
    {"byte32_lane0", GN_MVS_TRANSFORM_BYTE32_LANE0, 4u, 0},
    {"byte32_lane1", GN_MVS_TRANSFORM_BYTE32_LANE1, 4u, 0},
    {"byte32_lane2", GN_MVS_TRANSFORM_BYTE32_LANE2, 4u, 0},
    {"byte32_lane3", GN_MVS_TRANSFORM_BYTE32_LANE3, 4u, 0},
};

static const named_transform *named_transform_lookup(uint32_t id) {
    for (size_t index = 0u;
         index < CATALOG_COUNT(named_transforms); ++index) {
        if (named_transforms[index].id == id) return &named_transforms[index];
    }
    return NULL;
}

uint32_t gn_mvs_transform_id(const char *name) {
    if (name == NULL) return GN_MVS_TRANSFORM_UNKNOWN;
    for (size_t index = 0u;
         index < CATALOG_COUNT(named_transforms); ++index) {
        if (strcmp(named_transforms[index].name, name) == 0)
            return named_transforms[index].id;
    }
    return GN_MVS_TRANSFORM_UNKNOWN;
}

int gn_mvs_transform_implemented(uint32_t id) {
    const named_transform *transform = named_transform_lookup(id);
    return transform != NULL && transform->implemented;
}

uint32_t gn_mvs_transform_span(uint32_t id) {
    const named_transform *transform = named_transform_lookup(id);
    return transform == NULL ? 0u : transform->span;
}

/* The region-transform table is separate from the placement table. The
 * CMC42/CMC50 graphics decrypts and `sfix_generate` are implemented here;
 * every other named id is recognized so the importer can fail closed with its
 * distinct transform-unsupported outcome instead of treating it as an unknown
 * id. */
typedef struct {
    const char *name;
    uint32_t id;
    int implemented;
} named_region_transform;

static const named_region_transform named_region_transforms[] = {
    {"cmc42_gfx", GN_MVS_REGION_TRANSFORM_CMC42_GFX, 1},
    {"cmc50_gfx", GN_MVS_REGION_TRANSFORM_CMC50_GFX, 1},
    {"sfix_generate", GN_MVS_REGION_TRANSFORM_SFIX_GENERATE, 1},
    {"sfix_generate_512k", GN_MVS_REGION_TRANSFORM_SFIX_GENERATE_512K, 0},
    {"kof98_prot", GN_MVS_REGION_TRANSFORM_KOF98_PROT, 0},
    {"sma_prot", GN_MVS_REGION_TRANSFORM_SMA_PROT, 0},
    {"k2k2_prot", GN_MVS_REGION_TRANSFORM_K2K2_PROT, 0},
    {"cmc50_m1", GN_MVS_REGION_TRANSFORM_CMC50_M1, 0},
};

static const named_region_transform *named_region_transform_lookup(uint32_t id) {
    for (size_t index = 0u;
         index < CATALOG_COUNT(named_region_transforms); ++index) {
        if (named_region_transforms[index].id == id)
            return &named_region_transforms[index];
    }
    return NULL;
}

uint32_t gn_mvs_region_transform_id(const char *name) {
    if (name == NULL) return GN_MVS_REGION_TRANSFORM_UNKNOWN;
    for (size_t index = 0u;
         index < CATALOG_COUNT(named_region_transforms); ++index) {
        if (strcmp(named_region_transforms[index].name, name) == 0)
            return named_region_transforms[index].id;
    }
    return GN_MVS_REGION_TRANSFORM_UNKNOWN;
}

int gn_mvs_region_transform_known(uint32_t id) {
    return named_region_transform_lookup(id) != NULL;
}

int gn_mvs_region_transform_implemented(uint32_t id) {
    const named_region_transform *transform = named_region_transform_lookup(id);
    return transform != NULL && transform->implemented;
}

const gn_mvs_set_catalog *gn_mvs_set_catalog_builtin(void) {
    return &gn_generated_catalog;
}
