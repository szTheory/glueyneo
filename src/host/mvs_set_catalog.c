/* SPDX-License-Identifier: MIT */
#include "mvs_set_catalog.h"

#include <string.h>

/* The v2 include pulls the frozen v1 table include exactly once and then adds
 * the extended catalog arrays. It is compiled here rather than in the
 * normalizer so the engine consumes a catalog view. Including the v1 include
 * directly as well would redefine every legacy table in this translation
 * unit. */
typedef gn_mvs_catalog_member source_member;
enum { TRANSFORM_COPY, TRANSFORM_WORD_SWAP, TRANSFORM_EVEN, TRANSFORM_ODD };
#include "../../corpus/generated/mvs_set_catalog_v2.inc"

#define CATALOG_COUNT(table) (sizeof(table) / sizeof((table)[0]))

/* The single named transform table. Ids are append-only and match the
 * manifest `transform` names; plan 06 flips the unimplemented word32/byte32
 * entries on without changing their ids or spans. */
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
    {"word32_swap", GN_MVS_TRANSFORM_WORD32_SWAP, 2u, 0},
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

const gn_mvs_set_catalog *gn_mvs_set_catalog_builtin(void) {
    return &gn_generated_catalog;
}
