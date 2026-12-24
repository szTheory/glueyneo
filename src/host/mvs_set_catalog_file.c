/* SPDX-License-Identifier: MIT */
#include "mvs_set_catalog.h"

#include <stdlib.h>
#include <string.h>

#define GNSET_HEADER_BYTES_V1 64u
#define GNSET_HEADER_BYTES_V2 72u
#define GNSET_HEADER_BYTES_V3 76u
#define GNSET_VERSION_V1 1u
#define GNSET_VERSION_V2 2u
#define GNSET_VERSION_V3 3u
#define GNSET_SET_RECORD_BYTES 44u
#define GNSET_MEMBER_RECORD_BYTES 44u
#define GNSET_INDEX_RECORD_BYTES 12u
#define GNSET_PLACEMENT_RECORD_BYTES 18u
#define GNSET_FILL_RECORD_BYTES 12u
#define GNSET_REGION_TRANSFORM_RECORD_BYTES 12u
#define GNSET_MAGIC "GNSET\0"

struct gn_mvs_catalog_file {
    gn_mvs_set_catalog catalog;
    gn_mvs_catalog_set *sets;
    gn_mvs_catalog_member *members;
    gn_mvs_catalog_index *index;
    gn_mvs_catalog_placement *placements;
    gn_mvs_catalog_fill *fills;
    gn_mvs_catalog_region_transform *region_transforms;
    const gn_mvs_catalog_member **bios_members;
    char *strings;
    char *sha1_storage;
};

static uint16_t load16(const uint8_t *p) {
    return (uint16_t)((uint16_t)p[0] | ((uint16_t)p[1] << 8));
}

static uint32_t load32(const uint8_t *p) {
    return (uint32_t)p[0] | ((uint32_t)p[1] << 8) | ((uint32_t)p[2] << 16) |
           ((uint32_t)p[3] << 24);
}

static int body_span_add(size_t *total, uint32_t count, size_t record_bytes) {
    if (count != 0u && record_bytes > (SIZE_MAX - *total) / (size_t)count)
        return 0;
    *total += (size_t)count * record_bytes;
    return 1;
}

static uint32_t ror32(uint32_t value, unsigned count) {
    return (value >> count) | (value << (32u - count));
}

/* SHA-256 for the descriptor body digest. SHA-1 remains the member identity
 * check; this is a canonical digest, not a signature. */
typedef struct {
    uint32_t state[8];
    uint64_t bytes;
    uint8_t block[64];
    size_t used;
} sha256_context;

static const uint32_t sha256_k[64] = {
    0x428a2f98u, 0x71374491u, 0xb5c0fbcfu, 0xe9b5dba5u, 0x3956c25bu,
    0x59f111f1u, 0x923f82a4u, 0xab1c5ed5u, 0xd807aa98u, 0x12835b01u,
    0x243185beu, 0x550c7dc3u, 0x72be5d74u, 0x80deb1feu, 0x9bdc06a7u,
    0xc19bf174u, 0xe49b69c1u, 0xefbe4786u, 0x0fc19dc6u, 0x240ca1ccu,
    0x2de92c6fu, 0x4a7484aau, 0x5cb0a9dcu, 0x76f988dau, 0x983e5152u,
    0xa831c66du, 0xb00327c8u, 0xbf597fc7u, 0xc6e00bf3u, 0xd5a79147u,
    0x06ca6351u, 0x14292967u, 0x27b70a85u, 0x2e1b2138u, 0x4d2c6dfcu,
    0x53380d13u, 0x650a7354u, 0x766a0abbu, 0x81c2c92eu, 0x92722c85u,
    0xa2bfe8a1u, 0xa81a664bu, 0xc24b8b70u, 0xc76c51a3u, 0xd192e819u,
    0xd6990624u, 0xf40e3585u, 0x106aa070u, 0x19a4c116u, 0x1e376c08u,
    0x2748774cu, 0x34b0bcb5u, 0x391c0cb3u, 0x4ed8aa4au, 0x5b9cca4fu,
    0x682e6ff3u, 0x748f82eeu, 0x78a5636fu, 0x84c87814u, 0x8cc70208u,
    0x90befffau, 0xa4506cebu, 0xbef9a3f7u, 0xc67178f2u};

static void sha256_transform(sha256_context *context, const uint8_t block[64]) {
    uint32_t w[64];
    for (size_t i = 0u; i < 16u; ++i) {
        w[i] = ((uint32_t)block[i * 4u] << 24) |
               ((uint32_t)block[i * 4u + 1u] << 16) |
               ((uint32_t)block[i * 4u + 2u] << 8) | block[i * 4u + 3u];
    }
    for (size_t i = 16u; i < 64u; ++i) {
        const uint32_t s0 = ror32(w[i - 15u], 7u) ^ ror32(w[i - 15u], 18u) ^
                            (w[i - 15u] >> 3u);
        const uint32_t s1 = ror32(w[i - 2u], 17u) ^ ror32(w[i - 2u], 19u) ^
                            (w[i - 2u] >> 10u);
        w[i] = w[i - 16u] + s0 + w[i - 7u] + s1;
    }
    uint32_t a = context->state[0], b = context->state[1];
    uint32_t c = context->state[2], d = context->state[3];
    uint32_t e = context->state[4], f = context->state[5];
    uint32_t g = context->state[6], h = context->state[7];
    for (size_t i = 0u; i < 64u; ++i) {
        const uint32_t s1 = ror32(e, 6u) ^ ror32(e, 11u) ^ ror32(e, 25u);
        const uint32_t choose = (e & f) ^ (~e & g);
        const uint32_t temp1 = h + s1 + choose + sha256_k[i] + w[i];
        const uint32_t s0 = ror32(a, 2u) ^ ror32(a, 13u) ^ ror32(a, 22u);
        const uint32_t majority = (a & b) ^ (a & c) ^ (b & c);
        const uint32_t temp2 = s0 + majority;
        h = g; g = f; f = e; e = d + temp1;
        d = c; c = b; b = a; a = temp1 + temp2;
    }
    context->state[0] += a; context->state[1] += b;
    context->state[2] += c; context->state[3] += d;
    context->state[4] += e; context->state[5] += f;
    context->state[6] += g; context->state[7] += h;
}

static void sha256_update(sha256_context *context, const uint8_t *data,
                          size_t length) {
    context->bytes += length;
    while (length != 0u) {
        size_t amount = sizeof(context->block) - context->used;
        if (amount > length) amount = length;
        memcpy(context->block + context->used, data, amount);
        context->used += amount;
        data += amount;
        length -= amount;
        if (context->used == sizeof(context->block)) {
            sha256_transform(context, context->block);
            context->used = 0u;
        }
    }
}

static void sha256_final(sha256_context *context, uint8_t output[32]) {
    const uint64_t bits = context->bytes * 8u;
    const uint8_t marker = 0x80u;
    sha256_update(context, &marker, 1u);
    const uint8_t zero = 0u;
    while (context->used != 56u) sha256_update(context, &zero, 1u);
    uint8_t tail[8];
    for (size_t i = 0u; i < 8u; ++i)
        tail[7u - i] = (uint8_t)(bits >> (i * 8u));
    sha256_update(context, tail, sizeof(tail));
    for (size_t i = 0u; i < 8u; ++i) {
        output[i * 4u] = (uint8_t)(context->state[i] >> 24);
        output[i * 4u + 1u] = (uint8_t)(context->state[i] >> 16);
        output[i * 4u + 2u] = (uint8_t)(context->state[i] >> 8);
        output[i * 4u + 3u] = (uint8_t)context->state[i];
    }
}

static void sha256_digest(const uint8_t *data, size_t length, uint8_t output[32]) {
    sha256_context context = {
        {0x6a09e667u, 0xbb67ae85u, 0x3c6ef372u, 0xa54ff53au,
         0x510e527fu, 0x9b05688cu, 0x1f83d9abu, 0x5be0cd19u},
        0u, {0u}, 0u};
    sha256_update(&context, data, length);
    sha256_final(&context, output);
}

#if defined(GLUEYNEO_SDK_TEST_HOOKS)
void gn_mvs_catalog_test_sha256(const uint8_t *data, size_t length,
                                uint8_t output[32]) {
    sha256_digest(data, length, output);
}
#endif

static int string_span_valid(const char *strings, size_t string_bytes,
                             uint16_t offset, uint16_t length) {
    if (length == 0u) return 0;
    if ((size_t)offset >= string_bytes) return 0;
    if ((size_t)length >= string_bytes - (size_t)offset) return 0;
    if (strings[offset + length] != '\0') return 0;
    if (memchr(strings + offset, '\0', length) != NULL) return 0;
    return 1;
}

static void file_free(gn_mvs_catalog_file *file) {
    if (file == NULL) return;
    free(file->sets);
    free(file->members);
    free(file->index);
    free(file->placements);
    free(file->fills);
    free(file->region_transforms);
    free(file->bios_members);
    free(file->strings);
    free(file->sha1_storage);
    free(file);
}

void gn_mvs_set_catalog_file_dispose(gn_mvs_catalog_file *file) {
    file_free(file);
}

const gn_mvs_set_catalog *gn_mvs_set_catalog_file_view(
    const gn_mvs_catalog_file *file) {
    return file == NULL ? NULL : &file->catalog;
}

gn_mvs_archive_status gn_mvs_set_catalog_file_load(
    const uint8_t *bytes, size_t size, gn_mvs_catalog_file **out_catalog) {
    if (out_catalog == NULL) return GN_MVS_ARCHIVE_MALFORMED;
    *out_catalog = NULL;
    if (bytes == NULL || size < GNSET_HEADER_BYTES_V1)
        return GN_MVS_ARCHIVE_MALFORMED;
    if (memcmp(bytes, GNSET_MAGIC, 6u) != 0) return GN_MVS_ARCHIVE_MALFORMED;
    const uint16_t version = load16(bytes + 6u);
    if (version != GNSET_VERSION_V1 && version != GNSET_VERSION_V2 &&
        version != GNSET_VERSION_V3)
        return GN_MVS_ARCHIVE_MALFORMED;
    const size_t header_bytes = version == GNSET_VERSION_V3
                                    ? GNSET_HEADER_BYTES_V3
                                    : version == GNSET_VERSION_V2
                                          ? GNSET_HEADER_BYTES_V2
                                          : GNSET_HEADER_BYTES_V1;
    if (size < header_bytes) return GN_MVS_ARCHIVE_MALFORMED;
    if (load16(bytes + 8u) != 0u) return GN_MVS_ARCHIVE_MALFORMED;
    if (load32(bytes + 10u) != header_bytes)
        return GN_MVS_ARCHIVE_MALFORMED;
    const uint32_t set_count = load32(bytes + 14u);
    const uint32_t member_count = load32(bytes + 18u);
    const uint32_t index_count = load32(bytes + 22u);
    const uint32_t string_bytes = load32(bytes + 26u);
    const uint16_t probe_budget = load16(bytes + 30u);
    const int has_sections = version != GNSET_VERSION_V1;
    const uint32_t placement_count =
        has_sections ? load32(bytes + 64u) : 0u;
    const uint32_t fill_count =
        has_sections ? load32(bytes + 68u) : 0u;
    const uint32_t region_transform_count =
        version == GNSET_VERSION_V3 ? load32(bytes + 72u) : 0u;
    if (region_transform_count > GN_MVS_CATALOG_MAX_REGION_TRANSFORMS)
        return GN_MVS_ARCHIVE_MALFORMED;
    if (set_count == 0u || set_count > GN_MVS_CATALOG_MAX_SETS)
        return GN_MVS_ARCHIVE_MALFORMED;
    if (member_count == 0u || member_count > GN_MVS_CATALOG_MAX_MEMBERS)
        return GN_MVS_ARCHIVE_MALFORMED;
    if (index_count != member_count || index_count > GN_MVS_CATALOG_MAX_MEMBERS)
        return GN_MVS_ARCHIVE_MALFORMED;
    if (string_bytes == 0u || string_bytes > GN_MVS_CATALOG_MAX_STRING_BYTES)
        return GN_MVS_ARCHIVE_MALFORMED;
    if (probe_budget == 0u) return GN_MVS_ARCHIVE_MALFORMED;
    size_t body_bytes = 0u;
    if (!body_span_add(&body_bytes, set_count, GNSET_SET_RECORD_BYTES) ||
        !body_span_add(&body_bytes, member_count, GNSET_MEMBER_RECORD_BYTES) ||
        !body_span_add(&body_bytes, index_count, GNSET_INDEX_RECORD_BYTES) ||
        !body_span_add(&body_bytes, placement_count,
                       GNSET_PLACEMENT_RECORD_BYTES) ||
        !body_span_add(&body_bytes, fill_count, GNSET_FILL_RECORD_BYTES) ||
        !body_span_add(&body_bytes, region_transform_count,
                       GNSET_REGION_TRANSFORM_RECORD_BYTES) ||
        !body_span_add(&body_bytes, string_bytes, 1u))
        return GN_MVS_ARCHIVE_MALFORMED;
    if (body_bytes != size - header_bytes)
        return GN_MVS_ARCHIVE_MALFORMED;
    uint8_t digest[32];
    sha256_digest(bytes + header_bytes, body_bytes, digest);
    if (memcmp(digest, bytes + 32u, sizeof(digest)) != 0)
        return GN_MVS_ARCHIVE_MALFORMED;

    gn_mvs_catalog_file *file = (gn_mvs_catalog_file *)calloc(1u, sizeof(*file));
    if (file == NULL) return GN_MVS_ARCHIVE_MEMORY;
    file->sets = (gn_mvs_catalog_set *)calloc(set_count, sizeof(*file->sets));
    file->members = (gn_mvs_catalog_member *)calloc(member_count,
                                                    sizeof(*file->members));
    file->index = (gn_mvs_catalog_index *)calloc(index_count,
                                                 sizeof(*file->index));
    file->placements = placement_count == 0u
        ? NULL
        : (gn_mvs_catalog_placement *)calloc(placement_count,
                                             sizeof(*file->placements));
    file->fills = fill_count == 0u
        ? NULL
        : (gn_mvs_catalog_fill *)calloc(fill_count, sizeof(*file->fills));
    file->region_transforms = region_transform_count == 0u
        ? NULL
        : (gn_mvs_catalog_region_transform *)calloc(
              region_transform_count, sizeof(*file->region_transforms));
    file->bios_members = (const gn_mvs_catalog_member **)calloc(
        3u, sizeof(*file->bios_members));
    file->strings = (char *)calloc((size_t)string_bytes + 1u, 1u);
    file->sha1_storage = (char *)calloc((size_t)member_count * 41u, 1u);
    if (file->sets == NULL || file->members == NULL || file->index == NULL ||
        (placement_count != 0u && file->placements == NULL) ||
        (fill_count != 0u && file->fills == NULL) ||
        (region_transform_count != 0u && file->region_transforms == NULL) ||
        file->bios_members == NULL || file->strings == NULL ||
        file->sha1_storage == NULL) {
        file_free(file);
        return GN_MVS_ARCHIVE_MEMORY;
    }
    memcpy(file->strings, bytes + header_bytes +
               (size_t)set_count * GNSET_SET_RECORD_BYTES +
               (size_t)member_count * GNSET_MEMBER_RECORD_BYTES +
               (size_t)index_count * GNSET_INDEX_RECORD_BYTES +
               (size_t)placement_count * GNSET_PLACEMENT_RECORD_BYTES +
               (size_t)fill_count * GNSET_FILL_RECORD_BYTES +
               (size_t)region_transform_count *
                   GNSET_REGION_TRANSFORM_RECORD_BYTES,
           string_bytes);

    const uint8_t *set_records = bytes + header_bytes;
    const uint8_t *member_records =
        set_records + (size_t)set_count * GNSET_SET_RECORD_BYTES;
    const uint8_t *index_records =
        member_records + (size_t)member_count * GNSET_MEMBER_RECORD_BYTES;
    const uint8_t *placement_records =
        index_records + (size_t)index_count * GNSET_INDEX_RECORD_BYTES;
    const uint8_t *fill_records =
        placement_records + (size_t)placement_count * GNSET_PLACEMENT_RECORD_BYTES;
    const uint8_t *region_transform_records =
        fill_records + (size_t)fill_count * GNSET_FILL_RECORD_BYTES;

    size_t expected_first_member = 0u;
    size_t shared_index = set_count;
    for (size_t index = 0u; index < set_count; ++index) {
        const uint8_t *record = set_records + index * GNSET_SET_RECORD_BYTES;
        gn_mvs_catalog_set *set = &file->sets[index];
        const uint16_t id_offset = load16(record);
        const uint16_t id_length = load16(record + 2u);
        const uint32_t profile = record[4u];
        const uint16_t member_total = record[5u];
        const uint16_t first_member = load16(record + 6u);
        if (!string_span_valid(file->strings, string_bytes, id_offset,
                               id_length))
            goto malformed;
        /* A repeated set id would make catalog_find_set() resolve to the
         * first of two indistinguishable sets. */
        for (size_t previous = 0u; previous < index; ++previous) {
            if (strcmp(file->sets[previous].set_id,
                       file->strings + id_offset) == 0)
                goto malformed;
        }
        if (profile > GN_MVS_CATALOG_PROFILE_GENERIC) goto malformed;
        if (member_total == 0u ||
            member_total > GN_MVS_CATALOG_MAX_SET_MEMBERS)
            goto malformed;
        if ((size_t)first_member != expected_first_member) goto malformed;
        if ((size_t)first_member + member_total > member_count)
            goto malformed;
        uint32_t total_region = 0u;
        for (size_t role = 0u; role < 8u; ++role) {
            const uint32_t region = load32(record + 8u + role * 4u);
            if (region > GN_MVS_CATALOG_MAX_REGION_BYTES) goto malformed;
            if (region > GN_MVS_CATALOG_MAX_TOTAL_REGION_BYTES - total_region)
                goto malformed;
            total_region += region;
            set->region_size[role] = region;
        }
        if (load32(record + 40u) != 0u) goto malformed;
        if (profile == GN_MVS_CATALOG_PROFILE_SHARED) {
            if (shared_index != set_count || index + 1u != set_count)
                goto malformed;
            if (member_total != 3u) goto malformed;
            shared_index = index;
        }
        set->set_id = file->strings + id_offset;
        set->profile = profile;
        set->member_count = member_total;
        set->first_member = first_member;
        set->members = &file->members[first_member];
        /* Placement and fill records are global; consumers filter by
         * member_index/set_index, so every set can view the whole array. */
        set->placements = file->placements;
        set->placement_count = placement_count;
        set->fills = file->fills;
        set->fill_count = fill_count;
        expected_first_member += member_total;
    }
    if (shared_index == set_count || expected_first_member != member_count)
        goto malformed;

    for (size_t index = 0u; index < member_count; ++index) {
        const uint8_t *record =
            member_records + index * GNSET_MEMBER_RECORD_BYTES;
        gn_mvs_catalog_member *member = &file->members[index];
        const uint16_t name_offset = load16(record);
        const uint16_t name_length = load16(record + 2u);
        const uint32_t size_value = load32(record + 4u);
        const uint32_t crc = load32(record + 8u);
        const uint8_t role = record[32u];
        const uint8_t transform = record[33u];
        const uint16_t set_index = load16(record + 34u);
        const uint32_t destination = load32(record + 36u);
        if (!string_span_valid(file->strings, string_bytes, name_offset,
                               name_length))
            goto malformed;
        if (size_value > GN_MVS_CATALOG_MAX_MEMBER_BYTES) goto malformed;
        if (role < 1u || role > 8u) goto malformed;
        if (version == GNSET_VERSION_V1) {
            if (transform > 3u) goto malformed;
        } else if (gn_mvs_transform_span(transform) == 0u) {
            goto malformed;
        }
        if (set_index >= set_count) goto malformed;
        if (load32(record + 40u) != 0u) goto malformed;
        const gn_mvs_catalog_set *set = &file->sets[set_index];
        if (index < set->first_member ||
            index >= (size_t)set->first_member + set->member_count)
            goto malformed;
        /* A split member's record destination mirrors its first placement;
         * the full member size is validated against the placement list (or
         * as one implicit placement) after the placement section is read. */
        const uint32_t region = set->region_size[role - 1u];
        if (destination > region) goto malformed;
        char *sha1 = file->sha1_storage + index * 41u;
        static const char digits[] = "0123456789abcdef";
        for (size_t byte = 0u; byte < 20u; ++byte) {
            sha1[byte * 2u] = digits[record[12u + byte] >> 4];
            sha1[byte * 2u + 1u] = digits[record[12u + byte] & 15u];
        }
        sha1[40] = '\0';
        member->name = file->strings + name_offset;
        member->size = size_value;
        member->role = role;
        member->destination = destination;
        member->transform = transform;
        member->crc = crc;
        member->sha1 = sha1;
    }

    const gn_mvs_catalog_set *shared = &file->sets[shared_index];
    for (size_t index = 0u; index < set_count; ++index) {
        if (index == shared_index) continue;
        /* The resolver writes the shared BIOS/audio/zoom members into the
         * selected game set's output regions, so every game set must provide
         * at least the shared set's role 1/7/8 capacity. */
        static const size_t shared_roles[3] = {0u, 6u, 7u};
        for (size_t role_index = 0u; role_index < 3u; ++role_index) {
            const size_t role = shared_roles[role_index];
            if (file->sets[index].region_size[role] <
                shared->region_size[role])
                goto malformed;
        }
        /* The normalized bundle has no zero-length region representation and
         * gn_mvs_bundle_parse rejects one. A game set with an absent role 2-6
         * can therefore never produce a loadable bundle, so reject the catalog
         * here instead of admitting it and failing during normalization. */
        for (size_t role = 1u; role < 6u; ++role) {
            if (file->sets[index].region_size[role] == 0u) goto malformed;
        }
    }
    for (size_t index = 0u; index < 3u; ++index) {
        file->bios_members[index] = &file->members[shared->first_member + index];
        if (file->bios_members[index]->role !=
            (uint32_t)(index == 0u ? 1u : index == 1u ? 7u : 8u))
            goto malformed;
    }

    size_t previous_size = 0u;
    uint32_t previous_crc = 0u;
    size_t previous_member = 0u;
    uint8_t *seen = (uint8_t *)calloc(member_count, 1u);
    if (seen == NULL) {
        file_free(file);
        return GN_MVS_ARCHIVE_MEMORY;
    }
    for (size_t index = 0u; index < index_count; ++index) {
        const uint8_t *record =
            index_records + index * GNSET_INDEX_RECORD_BYTES;
        const uint32_t entry_size = load32(record);
        const uint32_t entry_crc = load32(record + 4u);
        const uint16_t member_index = load16(record + 8u);
        const uint16_t flags = load16(record + 10u);
        if (flags != 0u) { free(seen); goto malformed; }
        if (member_index >= member_count) { free(seen); goto malformed; }
        if (seen[member_index]) { free(seen); goto malformed; }
        seen[member_index] = 1u;
        /* The index row must describe the referenced member record, not a
         * stale size or CRC that would mask a valid candidate. */
        if (entry_size != file->members[member_index].size ||
            entry_crc != file->members[member_index].crc) {
            free(seen);
            goto malformed;
        }
        if (index != 0u) {
            const int ordered =
                entry_size > previous_size ||
                (entry_size == previous_size &&
                 (entry_crc > previous_crc ||
                  (entry_crc == previous_crc &&
                   member_index > previous_member)));
            if (!ordered) { free(seen); goto malformed; }
        }
        previous_size = entry_size;
        previous_crc = entry_crc;
        previous_member = member_index;
        file->index[index].size = entry_size;
        file->index[index].crc32 = entry_crc;
        file->index[index].member_index = member_index;
        file->index[index].flags = flags;
    }
    free(seen);

    for (size_t index = 0u; index < placement_count; ++index) {
        const uint8_t *record =
            placement_records + index * GNSET_PLACEMENT_RECORD_BYTES;
        const uint16_t member_index = load16(record);
        const uint32_t source_offset = load32(record + 2u);
        const uint32_t record_size = load32(record + 6u);
        const uint32_t destination = load32(record + 10u);
        const uint32_t transform = record[14u];
        if (record[15u] != 0u || record[16u] != 0u || record[17u] != 0u)
            goto malformed;
        if (member_index >= member_count) goto malformed;
        const gn_mvs_catalog_member *member = &file->members[member_index];
        const gn_mvs_catalog_set *owner = NULL;
        for (size_t set_index = 0u; set_index < set_count; ++set_index) {
            if (member_index >= file->sets[set_index].first_member &&
                member_index <
                    (size_t)file->sets[set_index].first_member +
                        file->sets[set_index].member_count) {
                owner = &file->sets[set_index];
                break;
            }
        }
        if (owner == NULL) goto malformed;
        const uint32_t span_factor = gn_mvs_transform_span(transform);
        if (span_factor == 0u) goto malformed;
        if (record_size == 0u) goto malformed;
        if (transform == GN_MVS_TRANSFORM_WORD_SWAP && (record_size & 1u) != 0u)
            goto malformed;
        if (transform == GN_MVS_TRANSFORM_WORD32_SWAP &&
            ((record_size & 1u) != 0u || (destination & 1u) != 0u))
            goto malformed;
        if (source_offset > member->size ||
            record_size > member->size - source_offset)
            goto malformed;
        const uint32_t region = owner->region_size[member->role - 1u];
        const size_t span = (size_t)record_size * (size_t)span_factor;
        if (destination > region ||
            span > (size_t)region - destination)
            goto malformed;
        file->placements[index].member_index = member_index;
        file->placements[index].source_offset = source_offset;
        file->placements[index].size = record_size;
        file->placements[index].destination = destination;
        file->placements[index].transform = transform;
    }

    for (size_t index = 0u; index < fill_count; ++index) {
        const uint8_t *record = fill_records + index * GNSET_FILL_RECORD_BYTES;
        const uint16_t set_index = load16(record);
        const uint8_t role = record[2u];
        const uint32_t record_size = load32(record + 4u);
        const uint32_t value = record[8u];
        if (record[3u] != 0u || record[9u] != 0u || record[10u] != 0u ||
            record[11u] != 0u)
            goto malformed;
        if (set_index >= set_count) goto malformed;
        if (role < 1u || role > 8u) goto malformed;
        const uint32_t region = file->sets[set_index].region_size[role - 1u];
        if (record_size == 0u || record_size > region) goto malformed;
        if (value != 0u) goto malformed;
        file->fills[index].set_index = set_index;
        file->fills[index].role = role;
        file->fills[index].size = record_size;
        file->fills[index].value = value;
    }

    /* Every region-transform record is validated against its owning set before
     * any catalog is exposed: counts, roles, ids, key, geometry, duplicates and
     * the body digest above. Records are grouped by ascending set index so a
     * set can expose a contiguous view; any out-of-order or unknown set record
     * fails closed. */
    for (size_t index = 0u; index < region_transform_count; ++index) {
        const uint8_t *record =
            region_transform_records + index * GNSET_REGION_TRANSFORM_RECORD_BYTES;
        const uint16_t set_index = load16(record);
        const uint8_t role = record[2u];
        const uint8_t source_role = record[3u];
        const uint8_t transform = record[4u];
        const uint8_t key = record[5u];
        const uint16_t flags = load16(record + 6u);
        const uint32_t record_size = load32(record + 8u);
        if (flags != 0u) goto malformed;
        if (set_index >= set_count) goto malformed;
        if (role < 1u || role > 8u) goto malformed;
        if (source_role < 1u || source_role > 8u) goto malformed;
        if (!gn_mvs_region_transform_known(transform)) goto malformed;
        const gn_mvs_catalog_set *set = &file->sets[set_index];
        const uint32_t target_region = set->region_size[role - 1u];
        const uint32_t source_region = set->region_size[source_role - 1u];
        if (target_region == 0u || source_region == 0u) goto malformed;
        const int cmc = transform == GN_MVS_REGION_TRANSFORM_CMC42_GFX ||
                        transform == GN_MVS_REGION_TRANSFORM_CMC50_GFX;
        if (!cmc && key != 0u) goto malformed;
        if (record_size == 0u || record_size > target_region) goto malformed;
        if (transform == GN_MVS_REGION_TRANSFORM_SFIX_GENERATE ||
            transform == GN_MVS_REGION_TRANSFORM_SFIX_GENERATE_512K) {
            if ((record_size & 31u) != 0u) goto malformed;
        }
        if (transform == GN_MVS_REGION_TRANSFORM_SFIX_GENERATE) {
            /* The runtime generates the fixed layer from a distinct source
             * role. Mirroring the rule here keeps a loadable catalog from
             * being rejected later at import. */
            if (role == source_role) goto malformed;
            if (record_size > source_region) goto malformed;
        }
        if (cmc) {
            if (record_size != target_region) goto malformed;
            if (record_size == UINT32_C(0x3000000) || record_size == UINT32_C(0x6000000))
                goto malformed;
            /* The module works on 32-bit longwords. Sharing its predicate here
             * keeps a loadable catalog from being rejected later at import. */
            if ((record_size & 3u) != 0u) goto malformed;
            const uint32_t words = record_size / 4u;
            if (words == 0u || (words & (words - 1u)) != 0u) goto malformed;
        }
        file->region_transforms[index].set_index = set_index;
        file->region_transforms[index].role = role;
        file->region_transforms[index].source_role = source_role;
        file->region_transforms[index].transform = transform;
        file->region_transforms[index].key = key;
        file->region_transforms[index].size = record_size;
    }
    {
        size_t cursor = 0u;
        for (size_t set_index = 0u; set_index < set_count; ++set_index) {
            const size_t start = cursor;
            while (cursor < region_transform_count &&
                   file->region_transforms[cursor].set_index == set_index)
                ++cursor;
            const size_t count = cursor - start;
            for (size_t left = 0u; left < count; ++left) {
                for (size_t right = left + 1u; right < count; ++right) {
                    if (file->region_transforms[start + left].role ==
                        file->region_transforms[start + right].role)
                        goto malformed;
                }
            }
            file->sets[set_index].region_transforms =
                count == 0u ? NULL : &file->region_transforms[start];
            file->sets[set_index].region_transform_count = count;
        }
        if (cursor != region_transform_count) goto malformed;
    }

    /* Every member either has placement records that exactly cover its source
     * bytes or, like the five legacy sets, one implicit placement from its
     * member-record destination/transform. */
    for (size_t member_index = 0u; member_index < member_count;
         ++member_index) {
        const gn_mvs_catalog_member *member = &file->members[member_index];
        const gn_mvs_catalog_set *owner = NULL;
        for (size_t set_index = 0u; set_index < set_count; ++set_index) {
            if (member_index >= file->sets[set_index].first_member &&
                member_index <
                    (size_t)file->sets[set_index].first_member +
                        file->sets[set_index].member_count) {
                owner = &file->sets[set_index];
                break;
            }
        }
        if (owner == NULL) goto malformed;
        size_t placement_total = 0u;
        size_t placement_bytes = 0u;
        for (size_t index = 0u; index < placement_count; ++index) {
            if (file->placements[index].member_index != member_index) continue;
            ++placement_total;
            placement_bytes += file->placements[index].size;
        }
        if (placement_total == 0u) {
            const uint32_t span_factor =
                gn_mvs_transform_span(member->transform);
            if (span_factor == 0u) goto malformed;
            /* Mirror the explicit-placement size checks: the whole member is
             * one implicit placement, so a zero-size member or an odd
             * word_swap size is the same catalog defect as its explicit form
             * and must fail here rather than later in placement_apply. */
            if (member->size == 0u) goto malformed;
            if (member->transform == GN_MVS_TRANSFORM_WORD_SWAP &&
                (member->size & 1u) != 0u)
                goto malformed;
            if (member->transform == GN_MVS_TRANSFORM_WORD32_SWAP &&
                ((member->size & 1u) != 0u ||
                 (member->destination & 1u) != 0u))
                goto malformed;
            const uint32_t region = owner->region_size[member->role - 1u];
            if (member->destination > region) goto malformed;
            const size_t span = (size_t)member->size * (size_t)span_factor;
            if (span > (size_t)region - member->destination) goto malformed;
        } else if (placement_bytes != member->size) {
            goto malformed;
        }
    }

    file->catalog.sets = file->sets;
    file->catalog.set_count = set_count;
    file->catalog.bios_members = file->bios_members;
    file->catalog.bios_count = 3u;
    file->catalog.bios_first_member = shared->first_member;
    file->catalog.index = file->index;
    file->catalog.index_count = index_count;
    file->catalog.probe_budget = probe_budget;
    *out_catalog = file;
    return GN_MVS_ARCHIVE_OK;

malformed:
    file_free(file);
    return GN_MVS_ARCHIVE_MALFORMED;
}
