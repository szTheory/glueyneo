/* SPDX-License-Identifier: MIT */
#include "mvs_set_catalog.h"

#include <string.h>

/* The generated include is the single source of truth for the five
 * compatibility tables and the three shared rows. It is compiled here rather
 * than in the normalizer so the engine consumes a catalog view. */
typedef gn_mvs_catalog_member source_member;
enum { TRANSFORM_COPY, TRANSFORM_WORD_SWAP, TRANSFORM_EVEN, TRANSFORM_ODD };
#include "../../corpus/generated/mvs_set_tables_v1.inc"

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

static const gn_mvs_catalog_set builtin_sets[] = {
    {"mslugx", GN_MVS_CATALOG_PROFILE_MSX,
     (uint16_t)CATALOG_COUNT(gn_generated_selected_sources), 0u,
     gn_generated_selected_sources,
     {0x80000u, 0x500000u, 0x20000u, 0x20000u, 0xa00000u, 0x3000000u,
      0x20000u, 0x20000u}, NULL, 0u, NULL, 0u},
    {"lastbld2", GN_MVS_CATALOG_PROFILE_LB2,
     (uint16_t)CATALOG_COUNT(gn_generated_selected_lb2_sources), 13u,
     gn_generated_selected_lb2_sources,
     {0x80000u, 0x500000u, 0x20000u, 0x20000u, 0x1000000u, 0x3000000u,
      0x20000u, 0x20000u}, NULL, 0u, NULL, 0u},
    {"lresort", GN_MVS_CATALOG_PROFILE_GENERIC,
     (uint16_t)CATALOG_COUNT(gn_generated_selected_lresort_sources), 27u,
     gn_generated_selected_lresort_sources,
     {0x80000u, 0x80000u, 0x20000u, 0x20000u, 0x200000u, 0x300000u,
      0x20000u, 0x20000u}, NULL, 0u, NULL, 0u},
    {"neobombe", GN_MVS_CATALOG_PROFILE_GENERIC,
     (uint16_t)CATALOG_COUNT(gn_generated_selected_neobombe_sources), 36u,
     gn_generated_selected_neobombe_sources,
     {0x80000u, 0x100000u, 0x20000u, 0x20000u, 0x600000u, 0x900000u,
      0x20000u, 0x20000u}, NULL, 0u, NULL, 0u},
    {"lastblad", GN_MVS_CATALOG_PROFILE_GENERIC,
     (uint16_t)CATALOG_COUNT(gn_generated_selected_lastblad_sources), 45u,
     gn_generated_selected_lastblad_sources,
     {0x80000u, 0x500000u, 0x20000u, 0x20000u, 0x1000000u, 0x2800000u,
      0x20000u, 0x20000u}, NULL, 0u, NULL, 0u},
};

static const gn_mvs_catalog_member *const builtin_bios_members[] = {
    &gn_generated_selected_bios,
    &gn_generated_selected_audio_bios,
    &gn_generated_selected_y_zoom,
};

/* Sorted (size, CRC-32, member index) view of the generated member order.
 * tests/mvs/test_mvs_catalog.c proves this view matches a sort of the catalog
 * members, so it cannot drift silently from the generated include. */
static const gn_mvs_catalog_index builtin_index[] = {
    {0x00020000u, 0x087628eau, 48u, 0u},
    {0x00020000u, 0x4b3fa119u, 37u, 0u},
    {0x00020000u, 0x5a86cff2u, 61u, 0u},
    {0x00020000u, 0x5cef5cc6u, 28u, 0u},
    {0x00020000u, 0x9036d879u, 59u, 0u},
    {0x00020000u, 0x94416d67u, 60u, 0u},
    {0x00020000u, 0x95561412u, 47u, 0u},
    {0x00020000u, 0xacf12d10u, 16u, 0u},
    {0x00020000u, 0xc9cd2298u, 15u, 0u},
    {0x00020000u, 0xcec19742u, 29u, 0u},
    {0x00020000u, 0xe81e780bu, 38u, 0u},
    {0x00020000u, 0xfb6f441du, 2u, 0u},
    {0x00020000u, 0xfd42a842u, 3u, 0u},
    {0x00080000u, 0x59826783u, 44u, 0u},
    {0x00080000u, 0x7382fefbu, 35u, 0u},
    {0x00080000u, 0x89c4ab97u, 27u, 0u},
    {0x00080000u, 0xe37578c5u, 43u, 0u},
    {0x00080000u, 0xe9f745f8u, 34u, 0u},
    {0x00100000u, 0x3617c2dcu, 32u, 0u},
    {0x00100000u, 0x3c7997c0u, 31u, 0u},
    {0x00100000u, 0x3f0a7fd8u, 33u, 0u},
    {0x00100000u, 0x81f1f60bu, 0u, 0u},
    {0x00100000u, 0xa1a71d0du, 36u, 0u},
    {0x00100000u, 0xaf1e6554u, 13u, 0u},
    {0x00100000u, 0xe123a5a3u, 45u, 0u},
    {0x00100000u, 0xefdfa063u, 30u, 0u},
    {0x00200000u, 0x2ca65102u, 6u, 0u},
    {0x00200000u, 0xa92b8b3du, 40u, 0u},
    {0x00400000u, 0x02abd4b0u, 39u, 0u},
    {0x00400000u, 0x0e34157fu, 52u, 0u},
    {0x00400000u, 0x0fdc289eu, 46u, 0u},
    {0x00400000u, 0x1ba80ceeu, 57u, 0u},
    {0x00400000u, 0x1fda2e12u, 1u, 0u},
    {0x00400000u, 0x4ac750b2u, 19u, 0u},
    {0x00400000u, 0x82c49540u, 42u, 0u},
    {0x00400000u, 0xa0e7f6e2u, 50u, 0u},
    {0x00400000u, 0xa506e1e2u, 51u, 0u},
    {0x00400000u, 0xaa9e4df6u, 18u, 0u},
    {0x00400000u, 0xadd4a30bu, 14u, 0u},
    {0x00400000u, 0xbeafd091u, 58u, 0u},
    {0x00400000u, 0xc79ede73u, 4u, 0u},
    {0x00400000u, 0xd1f328f8u, 41u, 0u},
    {0x00400000u, 0xea9aabe1u, 5u, 0u},
    {0x00400000u, 0xed66b76fu, 49u, 0u},
    {0x00400000u, 0xf5c64ba6u, 20u, 0u},
    {0x00400000u, 0xf7ee6fbbu, 17u, 0u},
    {0x00800000u, 0x09a52c6fu, 7u, 0u},
    {0x00800000u, 0x31354513u, 10u, 0u},
    {0x00800000u, 0x31679821u, 8u, 0u},
    {0x00800000u, 0x3d60b037u, 56u, 0u},
    {0x00800000u, 0x5839444du, 21u, 0u},
    {0x00800000u, 0x6054cbe0u, 23u, 0u},
    {0x00800000u, 0x6a503dcfu, 25u, 0u},
    {0x00800000u, 0x80623d3cu, 54u, 0u},
    {0x00800000u, 0x83e3e69du, 12u, 0u},
    {0x00800000u, 0x8bd2a9d2u, 24u, 0u},
    {0x00800000u, 0x91ab1a30u, 55u, 0u},
    {0x00800000u, 0x9f7e2bd3u, 53u, 0u},
    {0x00800000u, 0xa4b56124u, 11u, 0u},
    {0x00800000u, 0xdd087428u, 22u, 0u},
    {0x00800000u, 0xec9c36d0u, 26u, 0u},
    {0x00800000u, 0xfd602019u, 9u, 0u},
};

static const gn_mvs_set_catalog builtin_catalog = {
    builtin_sets,
    CATALOG_COUNT(builtin_sets),
    builtin_bios_members,
    CATALOG_COUNT(builtin_bios_members),
    59u,
    builtin_index,
    CATALOG_COUNT(builtin_index),
    GN_MVS_CATALOG_PROBE_BUDGET,
};

const gn_mvs_set_catalog *gn_mvs_set_catalog_builtin(void) {
    return &builtin_catalog;
}
