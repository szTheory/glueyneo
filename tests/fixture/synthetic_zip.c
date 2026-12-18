/* SPDX-License-Identifier: MIT */
/* Synthetic stored-ZIP32 builder for the buffer-only MVS normalizer. The
 * selected member names mirror the verified MSX source manifest so the test
 * archive routes through the real selection path; every payload is a fill, not
 * a game or production BIOS byte. */
#include "synthetic_zip.h"

#include <stdlib.h>
#include <string.h>

#include <zlib.h>

enum { SYNTHETIC_ZIP_MEMBER_MAX = 64u };

static const synthetic_zip_member synthetic_game_members[] = {
    {"250-p1.p1", NULL, 0x100000u, 0u},
    {"250-p2.ep1", NULL, 0x400000u, 0u},
    {"250-s1.s1", NULL, 0x020000u, 0u},
    {"250-m1.m1", NULL, 0x020000u, 0u},
    {"250-v1.v1", NULL, 0x400000u, 0u},
    {"250-v2.v2", NULL, 0x400000u, 0u},
    {"250-v3.v3", NULL, 0x200000u, 0u},
    {"250-c1.c1", NULL, 0x800000u, 0u},
    {"250-c2.c2", NULL, 0x800000u, 0u},
    {"250-c3.c3", NULL, 0x800000u, 0u},
    {"250-c4.c4", NULL, 0x800000u, 0u},
    {"250-c5.c5", NULL, 0x800000u, 0u},
    {"250-c6.c6", NULL, 0x800000u, 0u}
};

static const synthetic_zip_member synthetic_bios_members[] = {
    {"sp-s2.sp1", NULL, 0x20000u, 0u},
    {"sm1.sm1", NULL, 0x20000u, 0u},
    {"000-lo.lo", NULL, 0x20000u, 0u}
};

const synthetic_zip_member *synthetic_zip_game_members(size_t *out_count) {
    if (out_count == NULL) return NULL;
    *out_count = sizeof(synthetic_game_members) /
                 sizeof(synthetic_game_members[0]);
    return synthetic_game_members;
}

const synthetic_zip_member *synthetic_zip_bios_members(size_t *out_count) {
    if (out_count == NULL) return NULL;
    *out_count = sizeof(synthetic_bios_members) /
                 sizeof(synthetic_bios_members[0]);
    return synthetic_bios_members;
}

static void synthetic_zip_put_le16(uint8_t *bytes, uint16_t value) {
    bytes[0] = (uint8_t)value;
    bytes[1] = (uint8_t)(value >> 8);
}

static void synthetic_zip_put_le32(uint8_t *bytes, uint32_t value) {
    bytes[0] = (uint8_t)value;
    bytes[1] = (uint8_t)(value >> 8);
    bytes[2] = (uint8_t)(value >> 16);
    bytes[3] = (uint8_t)(value >> 24);
}

static uint32_t synthetic_zip_crc(const synthetic_zip_member *member) {
    if (member->bytes != NULL)
        return (uint32_t)crc32(0L, member->bytes, (uInt)member->size);
    uint8_t repeated[4096];
    memset(repeated, member->fill, sizeof(repeated));
    uLong value = crc32(0L, Z_NULL, 0u);
    size_t remaining = member->size;
    while (remaining != 0u) {
        const size_t amount = remaining < sizeof(repeated)
            ? remaining : sizeof(repeated);
        value = crc32(value, repeated, (uInt)amount);
        remaining -= amount;
    }
    return (uint32_t)value;
}

uint8_t *synthetic_zip_make(const synthetic_zip_member *members, size_t count,
                            size_t *out_size) {
    if (members == NULL || count == 0u || out_size == NULL ||
        count > SYNTHETIC_ZIP_MEMBER_MAX)
        return NULL;
    uint64_t total = 0u;
    uint32_t offsets[SYNTHETIC_ZIP_MEMBER_MAX];
    uint32_t crcs[SYNTHETIC_ZIP_MEMBER_MAX];
    for (size_t index = 0u; index < count; ++index) {
        const size_t name_size = strlen(members[index].name);
        if (name_size == 0u || name_size > UINT16_MAX || total > UINT32_MAX)
            return NULL;
        /* Do the record-size arithmetic in 64 bits so a 32-bit size_t host
         * cannot wrap before the UINT32_MAX bound is applied. */
        const uint64_t record_size = (uint64_t)30u + (uint64_t)name_size +
                                     (uint64_t)members[index].size;
        if (record_size > (uint64_t)UINT32_MAX - total) return NULL;
        offsets[index] = (uint32_t)total;
        crcs[index] = synthetic_zip_crc(&members[index]);
        total += record_size;
    }
    const uint32_t central_offset = (uint32_t)total;
    for (size_t index = 0u; index < count; ++index)
        total += 46u + strlen(members[index].name);
    if (total > UINT32_MAX || total > SIZE_MAX) return NULL;
    const uint32_t central_size = (uint32_t)(total - central_offset);
    total += 22u;
    if (total > SIZE_MAX) return NULL;
    uint8_t *zip = (uint8_t *)calloc((size_t)total, 1u);
    if (zip == NULL) return NULL;
    size_t cursor = 0u;
    for (size_t index = 0u; index < count; ++index) {
        const synthetic_zip_member *member = &members[index];
        const size_t name_size = strlen(member->name);
        uint8_t *record = zip + cursor;
        synthetic_zip_put_le32(record, UINT32_C(0x04034b50));
        synthetic_zip_put_le16(record + 4u, 20u);
        synthetic_zip_put_le32(record + 14u, crcs[index]);
        synthetic_zip_put_le32(record + 18u, (uint32_t)member->size);
        synthetic_zip_put_le32(record + 22u, (uint32_t)member->size);
        synthetic_zip_put_le16(record + 26u, (uint16_t)name_size);
        memcpy(record + 30u, member->name, name_size);
        uint8_t *payload = record + 30u + name_size;
        if (member->bytes != NULL) memcpy(payload, member->bytes, member->size);
        else memset(payload, member->fill, member->size);
        cursor += 30u + name_size + member->size;
    }
    for (size_t index = 0u; index < count; ++index) {
        const synthetic_zip_member *member = &members[index];
        const size_t name_size = strlen(member->name);
        uint8_t *record = zip + cursor;
        synthetic_zip_put_le32(record, UINT32_C(0x02014b50));
        synthetic_zip_put_le16(record + 4u, 20u);
        synthetic_zip_put_le16(record + 6u, 20u);
        synthetic_zip_put_le32(record + 16u, crcs[index]);
        synthetic_zip_put_le32(record + 20u, (uint32_t)member->size);
        synthetic_zip_put_le32(record + 24u, (uint32_t)member->size);
        synthetic_zip_put_le16(record + 28u, (uint16_t)name_size);
        synthetic_zip_put_le32(record + 42u, offsets[index]);
        memcpy(record + 46u, member->name, name_size);
        cursor += 46u + name_size;
    }
    uint8_t *end = zip + cursor;
    synthetic_zip_put_le32(end, UINT32_C(0x06054b50));
    synthetic_zip_put_le16(end + 8u, (uint16_t)count);
    synthetic_zip_put_le16(end + 10u, (uint16_t)count);
    synthetic_zip_put_le32(end + 12u, central_size);
    synthetic_zip_put_le32(end + 16u, central_offset);
    cursor += 22u;
    if (cursor != (size_t)total) {
        free(zip);
        return NULL;
    }
    *out_size = cursor;
    return zip;
}
