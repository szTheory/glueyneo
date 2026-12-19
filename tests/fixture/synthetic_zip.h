/* SPDX-License-Identifier: MIT */
#ifndef GLUEYNEO_SYNTHETIC_ZIP_H
#define GLUEYNEO_SYNTHETIC_ZIP_H

#include <stddef.h>
#include <stdint.h>

/* One stored (uncompressed) ZIP32 member. A NULL `bytes` fills the member with
 * `fill`; otherwise the first `size` bytes of `bytes` are copied. The selected
 * sets below carry no game or production BIOS bytes. */
typedef struct synthetic_zip_member {
    const char *name;
    const uint8_t *bytes;
    size_t size;
    uint8_t fill;
} synthetic_zip_member;

/* Build a stored ZIP32 archive for `members`. Returns a malloc-owned buffer
 * and its size, or NULL on an invalid or oversized member set. */
uint8_t *synthetic_zip_make(const synthetic_zip_member *members, size_t count,
                            size_t *out_size);

/* The selected game and BIOS member sets the buffer-only normalizer accepts.
 * The member names match the verified MSX source manifest; the payload bytes
 * are synthetic fills, never commercial media. */
const synthetic_zip_member *synthetic_zip_game_members(size_t *out_count);
const synthetic_zip_member *synthetic_zip_bios_members(size_t *out_count);

#endif
