/* SPDX-License-Identifier: BSD-3-Clause */
/* Neo Geo protected-board load-time transforms.
 *
 * Derived from MAME src/devices/bus/neogeo/prot_cmc.cpp at
 * 31e52312c59e4d60d70235118bcbccd220f5232e.
 * copyright-holders: S. Smith, David Haywood, Fabio Priuli
 * Pinned provenance and retained license: corpus/source/PROVENANCE.md and
 * corpus/source/mame-31e52312/BSD-3-Clause.txt. MAME is not a linked
 * dependency.
 *
 * This module implements the CMC42/CMC50 graphics decrypts and the generated
 * fixed-layer transform. The table data is generated into
 * corpus/generated/neogeo_cmc_tables.h from the tracked pinned snapshot; no
 * table byte is copied by hand and no media byte is read. The module never
 * links MAME and never allocates.
 */
#include "neogeo_cmc.h"

#include "../../corpus/generated/neogeo_cmc_tables.h"

/* The nine tables one chip selects: four data tables and five address
 * tables. Both chips share the same algorithm and differ only here. */
typedef struct {
    const uint8_t *type0_t03;
    const uint8_t *type0_t12;
    const uint8_t *type1_t03;
    const uint8_t *type1_t12;
    const uint8_t *address_8_15_xor1;
    const uint8_t *address_8_15_xor2;
    const uint8_t *address_16_23_xor1;
    const uint8_t *address_16_23_xor2;
    const uint8_t *address_0_7_xor;
} gn_cmc_table_set;

static const gn_cmc_table_set gn_cmc42_tables = {
    gn_cmc_kof99_type0_t03,
    gn_cmc_kof99_type0_t12,
    gn_cmc_kof99_type1_t03,
    gn_cmc_kof99_type1_t12,
    gn_cmc_kof99_address_8_15_xor1,
    gn_cmc_kof99_address_8_15_xor2,
    gn_cmc_kof99_address_16_23_xor1,
    gn_cmc_kof99_address_16_23_xor2,
    gn_cmc_kof99_address_0_7_xor,
};

static const gn_cmc_table_set gn_cmc50_tables = {
    gn_cmc_kof2000_type0_t03,
    gn_cmc_kof2000_type0_t12,
    gn_cmc_kof2000_type1_t03,
    gn_cmc_kof2000_type1_t12,
    gn_cmc_kof2000_address_8_15_xor1,
    gn_cmc_kof2000_address_8_15_xor2,
    gn_cmc_kof2000_address_16_23_xor1,
    gn_cmc_kof2000_address_16_23_xor2,
    gn_cmc_kof2000_address_0_7_xor,
};

/* One pinned `decrypt` call: derive the two XOR bytes from the table set at
 * the 32-bit word index `base`, then XOR the byte pair, swapping it when
 * `invert` is set. `base` is always the word index, never a byte offset. */
static void cmc_decrypt(const gn_cmc_table_set *tables,
                        uint8_t *out0, uint8_t *out1,
                        uint8_t c0, uint8_t c1,
                        const uint8_t *table0hi, const uint8_t *table0lo,
                        const uint8_t *table1, uint32_t base, int invert) {
    const uint32_t high = (base >> 8) & UINT32_C(0xff);
    const uint8_t tmp = table1[(base & UINT32_C(0xff)) ^
                               tables->address_0_7_xor[high]];
    const uint8_t xor0 =
        (uint8_t)((table0hi[high] & UINT8_C(0xfe)) | (tmp & UINT8_C(0x01)));
    const uint8_t xor1 =
        (uint8_t)((tmp & UINT8_C(0xfe)) | (table0lo[high] & UINT8_C(0x01)));
    if (invert) {
        *out0 = (uint8_t)(c1 ^ xor0);
        *out1 = (uint8_t)(c0 ^ xor1);
    } else {
        *out0 = (uint8_t)(c0 ^ xor0);
        *out1 = (uint8_t)(c1 ^ xor1);
    }
}

static int cmc_gfx_decrypt(const gn_cmc_table_set *tables, uint8_t *region,
                           uint32_t region_size, uint8_t key,
                           uint8_t *scratch) {
    if (tables == NULL || region == NULL || scratch == NULL)
        return GN_NEOGEO_CMC_INVALID;
    /* The special sizes take a different clamp branch; they are recognized
     * and rejected before any geometry that would otherwise look valid. */
    if (region_size == UINT32_C(0x3000000) ||
        region_size == UINT32_C(0x6000000))
        return GN_NEOGEO_CMC_UNSUPPORTED_SIZE;
    if (region_size == 0u || (region_size & UINT32_C(0x3)) != 0u)
        return GN_NEOGEO_CMC_INVALID;
    const uint32_t words = region_size / UINT32_C(4);
    if ((words & (words - UINT32_C(1))) != 0u)
        return GN_NEOGEO_CMC_INVALID;

    /* Data pass: read the original region into the caller's scratch. */
    for (uint32_t rpos = 0u; rpos < words; ++rpos) {
        const uint32_t offset = UINT32_C(4) * rpos;
        cmc_decrypt(tables, &scratch[offset + 0u], &scratch[offset + 3u],
                    region[offset + 0u], region[offset + 3u],
                    tables->type0_t03, tables->type0_t12, tables->type1_t03,
                    rpos, (int)((rpos >> 8) & UINT32_C(1)));
        const uint32_t invert =
            ((rpos >> 16) ^
             (uint32_t)tables->address_16_23_xor2[(rpos >> 8) & UINT32_C(0xff)]) &
            UINT32_C(1);
        cmc_decrypt(tables, &scratch[offset + 1u], &scratch[offset + 2u],
                    region[offset + 1u], region[offset + 2u],
                    tables->type0_t12, tables->type0_t03, tables->type1_t12,
                    rpos, (int)invert);
    }

    /* Address pass: write the region from the scratch using the word-index
     * permutation and the general power-of-two clamp. */
    const uint32_t mask = words - UINT32_C(1);
    for (uint32_t rpos = 0u; rpos < words; ++rpos) {
        uint32_t baser = rpos ^ (uint32_t)key;
        baser ^= (uint32_t)tables->address_8_15_xor1[(baser >> 16) &
                                                     UINT32_C(0xff)] << 8;
        baser ^= (uint32_t)tables->address_8_15_xor2[baser & UINT32_C(0xff)] << 8;
        baser ^= (uint32_t)tables->address_16_23_xor1[baser & UINT32_C(0xff)]
                 << 16;
        baser ^= (uint32_t)tables->address_16_23_xor2[(baser >> 8) &
                                                      UINT32_C(0xff)] << 16;
        baser ^= (uint32_t)tables->address_0_7_xor[(baser >> 8) & UINT32_C(0xff)];
        baser &= mask;
        const uint32_t offset = UINT32_C(4) * rpos;
        const uint32_t source = UINT32_C(4) * baser;
        region[offset + 0u] = scratch[source + 0u];
        region[offset + 1u] = scratch[source + 1u];
        region[offset + 2u] = scratch[source + 2u];
        region[offset + 3u] = scratch[source + 3u];
    }
    return GN_NEOGEO_CMC_OK;
}

int gn_neogeo_cmc42_gfx_decrypt(uint8_t *region, uint32_t region_size,
                                uint8_t key, uint8_t *scratch) {
    return cmc_gfx_decrypt(&gn_cmc42_tables, region, region_size, key,
                           scratch);
}

int gn_neogeo_cmc50_gfx_decrypt(uint8_t *region, uint32_t region_size,
                                uint8_t key, uint8_t *scratch) {
    return cmc_gfx_decrypt(&gn_cmc50_tables, region, region_size, key,
                           scratch);
}

int gn_neogeo_sfix_generate(const uint8_t *source, uint32_t source_size,
                            uint8_t *fixed, uint32_t fixed_size) {
    if (source == NULL || fixed == NULL) return -1;
    if (fixed_size == 0u || (fixed_size & UINT32_C(0x1f)) != 0u) return -1;
    if (fixed_size > source_size) return -1;
    /* MAME's sfix_decrypt reads the last fixed_size bytes of the source and
     * writes a fixed 32-byte block permutation. The word index and masks are
     * the pinned algorithm; no byte offset is substituted for the block. */
    const uint8_t *tail = source + (source_size - fixed_size);
    for (uint32_t i = 0u; i < fixed_size; ++i) {
        const uint32_t index = (i & ~UINT32_C(0x1f)) +
                               ((i & UINT32_C(7)) << 2) +
                               ((~i & UINT32_C(8)) >> 2) +
                               ((i & UINT32_C(0x10)) >> 4);
        fixed[i] = tail[index];
    }
    return 0;
}
