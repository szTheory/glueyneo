/* SPDX-License-Identifier: BSD-3-Clause */
/* Neo Geo protected-board load-time transforms.
 *
 * Derived from MAME src/devices/bus/neogeo/prot_cmc.cpp and prot_cmc.h at
 * 31e52312c59e4d60d70235118bcbccd220f5232e.
 * copyright-holders: S. Smith, David Haywood, Fabio Priuli
 * Pinned provenance and retained license: corpus/source/PROVENANCE.md and
 * corpus/source/mame-31e52312/BSD-3-Clause.txt. MAME is not a linked
 * dependency. This header is host-only; the native core never includes it.
 */
#ifndef GLUEYNEO_NEOGEO_CMC_H
#define GLUEYNEO_NEOGEO_CMC_H

#include <stddef.h>
#include <stdint.h>

/* Return codes. `0` is success; every failure is negative and distinct so a
 * caller can map unsupported geometry to its own media outcome. */
#define GN_NEOGEO_CMC_OK 0
#define GN_NEOGEO_CMC_INVALID (-1)
#define GN_NEOGEO_CMC_UNSUPPORTED_SIZE (-2)

/* Decrypt one CMC42 or CMC50 graphics region in place.
 *
 * `region` holds `region_size` encrypted bytes; `scratch` must hold at least
 * `region_size` bytes and is overwritten. `region` and `scratch` must not
 * overlap: the data pass would otherwise overwrite bytes it has not read yet.
 * The pinned two-pass algorithm first fills `scratch` with the data-XOR
 * result, then writes `region` from `scratch` using the address permutation.
 * `key` is the board's extra XOR byte. The caller owns both buffers; this
 * function allocates nothing and never permutes `region` in place. No scratch
 * length is passed, so an undersized `scratch` is a caller contract violation
 * rather than a returned error; the normalizer sizes one scratch buffer to the
 * largest CMC target region.
 *
 * Returns GN_NEOGEO_CMC_OK, GN_NEOGEO_CMC_INVALID for a null pointer, a zero
 * size, a size that is not a multiple of 4 or a word count that is not a
 * power of two, or GN_NEOGEO_CMC_UNSUPPORTED_SIZE for the two special sizes
 * 0x3000000 and 0x6000000, whose branch geometry is not implemented. No byte
 * is written on failure. */
int gn_neogeo_cmc42_gfx_decrypt(uint8_t *region, uint32_t region_size,
                                uint8_t key, uint8_t *scratch);
int gn_neogeo_cmc50_gfx_decrypt(uint8_t *region, uint32_t region_size,
                                uint8_t key, uint8_t *scratch);

/* Generate a fixed layer from the last `fixed_size` bytes of `source`.
 *
 * `source` is the already-decrypted source role region of `source_size`
 * bytes; `fixed` receives `fixed_size` bytes. The mapping is MAME's
 * `sfix_decrypt` 32-byte block permutation. The caller owns both buffers;
 * this function allocates nothing and reads only the source tail, so
 * `source` and `fixed` must not overlap.
 *
 * Returns 0 on success, or a negative code when a pointer is null,
 * `fixed_size` is zero or not a multiple of 32, or `fixed_size` exceeds
 * `source_size`. No byte is written on failure. */
int gn_neogeo_sfix_generate(const uint8_t *source, uint32_t source_size,
                            uint8_t *fixed, uint32_t fixed_size);

#endif
