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
 * Only the generated fixed-layer transform is implemented in this module.
 * The CMC42/CMC50 graphics decrypts are added additively by a later plan;
 * this module never links MAME and never allocates.
 */
#include "neogeo_cmc.h"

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
