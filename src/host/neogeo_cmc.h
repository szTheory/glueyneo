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
