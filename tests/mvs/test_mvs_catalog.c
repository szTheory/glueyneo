/* Catalog contract and bounded GNSET loader tests.
 *
 * `--contract` compiles with the synthetic identity seam and proves the
 * built-in catalog preserves the legacy candidate numbering and normalizes a
 * public lresort fixture identically through both entry points.
 *
 * `--loader <gnset-v1.bin>` compiles the production resolver path and proves
 * the loader rejects every malformed descriptor, the sorted index resolves a
 * 307-set catalog, and the probe budget fails closed.
 */

#include "mvs_archive.h"
#include "mvs_set_catalog.h"
#include "neogeo_cmc.h"

#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <zlib.h>

#if defined(MVS_IMPORT_TEST_IDENTITIES)
/* Compile the generated catalog in the test translation unit so every count
 * and region assertion is derived from the same generated data. */
typedef gn_mvs_catalog_member source_member;
enum { TRANSFORM_COPY, TRANSFORM_WORD_SWAP, TRANSFORM_EVEN, TRANSFORM_ODD };
enum {
    TRANSFORM_REGION_CMC42_GFX,
    TRANSFORM_REGION_CMC50_GFX,
    TRANSFORM_REGION_SFIX_GENERATE,
    TRANSFORM_REGION_SFIX_GENERATE_512K,
    TRANSFORM_REGION_KOF98_PROT,
    TRANSFORM_REGION_SMA_PROT,
    TRANSFORM_REGION_K2K2_PROT,
    TRANSFORM_REGION_CMC50_M1,
};
#define CATALOG_COUNT(table) (sizeof(table) / sizeof((table)[0]))
#include "mvs_set_catalog_v3.inc"
#include "cmc_vectors.h"
#endif

static int failures;

#define CHECK(condition)                                                       \
    do {                                                                       \
        if (!(condition)) {                                                    \
            (void)fprintf(stderr, "FAIL %s:%d: %s\n", __FILE__, __LINE__,      \
                          #condition);                                         \
            ++failures;                                                        \
        }                                                                      \
    } while (0)

typedef struct {
    const char *name;
    const uint8_t *data;
    uint32_t size;
} zip_member;

static void put16le(uint8_t *p, uint16_t value) {
    p[0] = (uint8_t)value;
    p[1] = (uint8_t)(value >> 8);
}

static void put32le(uint8_t *p, uint32_t value) {
    p[0] = (uint8_t)value;
    p[1] = (uint8_t)(value >> 8);
    p[2] = (uint8_t)(value >> 16);
    p[3] = (uint8_t)(value >> 24);
}

#if !defined(MVS_IMPORT_TEST_IDENTITIES)
static uint16_t get16le(const uint8_t *p) {
    return (uint16_t)((uint16_t)p[0] | ((uint16_t)p[1] << 8));
}

static uint32_t get32le(const uint8_t *p) {
    return (uint32_t)p[0] | ((uint32_t)p[1] << 8) | ((uint32_t)p[2] << 16) |
           ((uint32_t)p[3] << 24);
}
#endif

/* Build a stored ZIP32 archive. The test fixtures are small and public. */
static uint8_t *build_zip(const zip_member *members, size_t count,
                          size_t *out_size) {
    size_t capacity = 22u;
    for (size_t index = 0u; index < count; ++index)
        capacity += 76u + 2u * strlen(members[index].name) + members[index].size;
    uint8_t *zip = (uint8_t *)malloc(capacity);
    if (zip == NULL) return NULL;
    uint32_t offsets[64] = {0u};
    uint32_t crcs[64] = {0u};
    size_t cursor = 0u;
    for (size_t index = 0u; index < count; ++index) {
        const size_t name_length = strlen(members[index].name);
        offsets[index] = (uint32_t)cursor;
        uint8_t *record = zip + cursor;
        put32le(record, UINT32_C(0x04034b50));
        put16le(record + 4u, 20u);
        put16le(record + 6u, 0u);
        put16le(record + 8u, 0u);
        put16le(record + 10u, 0u);
        crcs[index] = (uint32_t)crc32(0L, members[index].data,
                                      (uInt)members[index].size);
        put32le(record + 14u, crcs[index]);
        put32le(record + 18u, members[index].size);
        put32le(record + 22u, members[index].size);
        put16le(record + 26u, (uint16_t)name_length);
        put16le(record + 28u, 0u);
        memcpy(record + 30u, members[index].name, name_length);
        memcpy(record + 30u + name_length, members[index].data,
               members[index].size);
        cursor += 30u + name_length + members[index].size;
    }
    const size_t central_offset = cursor;
    for (size_t index = 0u; index < count; ++index) {
        const size_t name_length = strlen(members[index].name);
        uint8_t *record = zip + cursor;
        put32le(record, UINT32_C(0x02014b50));
        put16le(record + 4u, 20u);
        put16le(record + 6u, 20u);
        put16le(record + 8u, 0u);
        put16le(record + 10u, 0u);
        put32le(record + 16u, crcs[index]);
        put32le(record + 20u, members[index].size);
        put32le(record + 24u, members[index].size);
        put16le(record + 28u, (uint16_t)name_length);
        put16le(record + 30u, 0u);
        put16le(record + 32u, 0u);
        put16le(record + 34u, 0u);
        put32le(record + 38u, 0u);
        put32le(record + 42u, offsets[index]);
        memcpy(record + 46u, members[index].name, name_length);
        cursor += 46u + name_length;
    }
    const size_t central_size = cursor - central_offset;
    uint8_t *eocd = zip + cursor;
    put32le(eocd, UINT32_C(0x06054b50));
    put16le(eocd + 4u, 0u);
    put16le(eocd + 6u, 0u);
    put16le(eocd + 8u, (uint16_t)count);
    put16le(eocd + 10u, (uint16_t)count);
    put32le(eocd + 12u, (uint32_t)central_size);
    put32le(eocd + 16u, (uint32_t)central_offset);
    put16le(eocd + 20u, 0u);
    *out_size = cursor + 22u;
    return zip;
}

static void fill_payload(uint8_t *data, size_t size, uint32_t seed) {
    uint32_t state = (uint32_t)seed * 2654435761u + 0x9e3779b9u;
    for (size_t index = 0u; index < size; ++index) {
        state = state * 1664525u + 1013904223u;
        data[index] = (uint8_t)(state >> 24);
    }
}

#if !defined(MVS_IMPORT_TEST_IDENTITIES)
static uint8_t *read_file(const char *path, size_t *out_size) {
    FILE *input = fopen(path, "rb");
    if (input == NULL) return NULL;
    if (fseek(input, 0, SEEK_END) != 0) { fclose(input); return NULL; }
    const long length = ftell(input);
    if (length < 0 || fseek(input, 0, SEEK_SET) != 0) {
        fclose(input);
        return NULL;
    }
    uint8_t *bytes = (uint8_t *)malloc((size_t)length);
    if (bytes == NULL) { fclose(input); return NULL; }
    if (fread(bytes, 1u, (size_t)length, input) != (size_t)length) {
        free(bytes);
        fclose(input);
        return NULL;
    }
    fclose(input);
    *out_size = (size_t)length;
    return bytes;
}

static void refresh_body_digest(uint8_t *data, size_t size, size_t header) {
    uint8_t digest[32];
    gn_mvs_catalog_test_sha256(data + header, size - header, digest);
    memcpy(data + 32u, digest, sizeof(digest));
}
#endif

static uint32_t crc_of(const uint8_t *data, size_t size) {
    return (uint32_t)crc32(0L, data, (uInt)size);
}

static void sha1_of(const uint8_t *data, size_t size, char output[41]) {
    gn_mvs_catalog_test_sha1_hex(data, size, output);
}

#if defined(MVS_IMPORT_TEST_IDENTITIES)
static void check_builtin_catalog(void) {
    const gn_mvs_set_catalog *catalog = gn_mvs_set_catalog_builtin();
    CHECK(catalog != NULL);
    if (catalog == NULL) return;
    const size_t generated_set_count = CATALOG_COUNT(gn_generated_sets);
    const size_t generated_member_count = CATALOG_COUNT(gn_generated_index);
    CHECK(catalog->set_count == generated_set_count);
    CHECK(catalog->bios_count == CATALOG_COUNT(gn_generated_bios_members));
    CHECK(catalog->bios_first_member == gn_generated_catalog.bios_first_member);
    CHECK(catalog->index_count == generated_member_count);
    CHECK(catalog->probe_budget == GN_MVS_CATALOG_PROBE_BUDGET);
    /* The built-in catalog is the generated aggregate, not a hand copy. */
    for (size_t set = 0u; set < generated_set_count; ++set) {
        const gn_mvs_catalog_set *built = &catalog->sets[set];
        const gn_mvs_catalog_set *source = &gn_generated_sets[set];
        CHECK(strcmp(built->set_id, source->set_id) == 0);
        CHECK(built->profile == source->profile);
        CHECK(built->member_count == source->member_count);
        CHECK(built->first_member == source->first_member);
        CHECK(built->placement_count == source->placement_count);
        CHECK(built->fill_count == source->fill_count);
        for (size_t role = 0u; role < 8u; ++role)
            CHECK(built->region_size[role] == source->region_size[role]);
        for (size_t placement = 0u; placement < built->placement_count;
             ++placement) {
            CHECK(built->placements[placement].member_index ==
                  source->placements[placement].member_index);
            CHECK(built->placements[placement].source_offset ==
                  source->placements[placement].source_offset);
            CHECK(built->placements[placement].size ==
                  source->placements[placement].size);
            CHECK(built->placements[placement].destination ==
                  source->placements[placement].destination);
            CHECK(built->placements[placement].transform ==
                  source->placements[placement].transform);
        }
        for (size_t fill = 0u; fill < built->fill_count; ++fill) {
            CHECK(built->fills[fill].set_index ==
                  source->fills[fill].set_index);
            CHECK(built->fills[fill].role == source->fills[fill].role);
            CHECK(built->fills[fill].size == source->fills[fill].size);
            CHECK(built->fills[fill].value == source->fills[fill].value);
        }
        CHECK(built->region_transform_count == source->region_transform_count);
        for (size_t transform = 0u; transform < built->region_transform_count;
             ++transform) {
            CHECK(built->region_transforms[transform].set_index ==
                  source->region_transforms[transform].set_index);
            CHECK(built->region_transforms[transform].role ==
                  source->region_transforms[transform].role);
            CHECK(built->region_transforms[transform].source_role ==
                  source->region_transforms[transform].source_role);
            CHECK(built->region_transforms[transform].transform ==
                  source->region_transforms[transform].transform);
            CHECK(built->region_transforms[transform].key ==
                  source->region_transforms[transform].key);
            CHECK(built->region_transforms[transform].size ==
                  source->region_transforms[transform].size);
        }
    }
    for (size_t index = 0u; index < generated_member_count; ++index) {
        CHECK(catalog->index[index].size == gn_generated_index[index].size);
        CHECK(catalog->index[index].crc32 == gn_generated_index[index].crc32);
        CHECK(catalog->index[index].member_index ==
              gn_generated_index[index].member_index);
        CHECK(catalog->index[index].flags == gn_generated_index[index].flags);
    }
    static const uint16_t bases[] = {0u, 13u, 27u, 36u, 45u};
    static const uint16_t counts[] = {13u, 14u, 9u, 9u, 14u};
    for (size_t index = 0u; index < 5u; ++index) {
        CHECK(catalog->sets[index].first_member == bases[index]);
        CHECK(catalog->sets[index].member_count == counts[index]);
        CHECK(catalog->sets[index].members != NULL);
    }
    const size_t member_total = generated_member_count;
    uint8_t seen[GN_MVS_CATALOG_MAX_MEMBERS] = {0u};
    uint32_t previous_size = 0u;
    uint32_t previous_crc = 0u;
    uint16_t previous_member = 0u;
    for (size_t index = 0u; index < catalog->index_count; ++index) {
        const gn_mvs_catalog_index *entry = &catalog->index[index];
        CHECK(entry->member_index < member_total);
        CHECK(!seen[entry->member_index]);
        if (entry->member_index < member_total) seen[entry->member_index] = 1u;
        if (index != 0u) {
            const int ordered =
                entry->size > previous_size ||
                (entry->size == previous_size &&
                 (entry->crc32 > previous_crc ||
                  (entry->crc32 == previous_crc &&
                   entry->member_index > previous_member)));
            CHECK(ordered);
        }
        previous_size = entry->size;
        previous_crc = entry->crc32;
        previous_member = entry->member_index;
        const gn_mvs_catalog_member *member = NULL;
        if (entry->member_index < catalog->bios_first_member) {
            for (size_t set = 0u; set < catalog->set_count; ++set) {
                const gn_mvs_catalog_set *candidate = &catalog->sets[set];
                if (entry->member_index >= candidate->first_member &&
                    entry->member_index <
                        (uint16_t)(candidate->first_member +
                                   candidate->member_count)) {
                    member = &candidate->members[
                        entry->member_index - candidate->first_member];
                    break;
                }
            }
        } else {
            member = catalog->bios_members[
                entry->member_index - catalog->bios_first_member];
        }
        CHECK(member != NULL);
        if (member != NULL) {
            CHECK(entry->size == member->size);
            CHECK(entry->crc32 == member->crc);
        }
    }
    for (size_t index = 0u; index < member_total; ++index)
        CHECK(seen[index] == 1u);

    /* Bind every generated region size to the written-span extent of its
     * placements (or one implicit placement) plus any fill, matching the
     * generator's region_sizes() rule. The shared set carries the BIOS board
     * capacities and no member array. */
    for (size_t set_index = 0u; set_index < catalog->set_count; ++set_index) {
        const gn_mvs_catalog_set *set = &catalog->sets[set_index];
        if (set->profile == GN_MVS_CATALOG_PROFILE_SHARED) {
            CHECK(set->region_size[0] == 0x80000u);
            CHECK(set->region_size[6] == 0x20000u);
            CHECK(set->region_size[7] == 0x20000u);
            continue;
        }
        uint32_t expected[8] = {0u};
        expected[0] = 0x80000u; /* BIOS board capacity */
        expected[6] = 0x20000u; /* shared audio-BIOS capacity */
        expected[7] = 0x20000u; /* shared Y-zoom capacity */
        for (size_t member_index = 0u;
             member_index < set->member_count; ++member_index) {
            const gn_mvs_catalog_member *member = &set->members[member_index];
            CHECK(member->role >= 1u && member->role <= 8u);
            if (member->role < 1u || member->role > 8u) continue;
            size_t applied = 0u;
            for (size_t placement_index = 0u;
                 placement_index < set->placement_count; ++placement_index) {
                const gn_mvs_catalog_placement *placement =
                    &set->placements[placement_index];
                if (placement->member_index !=
                    (uint16_t)(set->first_member + member_index))
                    continue;
                ++applied;
                const size_t span =
                    (size_t)placement->size *
                    gn_mvs_transform_span(placement->transform);
                const size_t end = (size_t)placement->destination + span;
                CHECK(end <= 0xffffffffu);
                if (end > expected[member->role - 1u])
                    expected[member->role - 1u] = (uint32_t)end;
            }
            if (applied == 0u) {
                const size_t span =
                    (size_t)member->size *
                    gn_mvs_transform_span(member->transform);
                const size_t end = (size_t)member->destination + span;
                CHECK(end <= 0xffffffffu);
                if (end > expected[member->role - 1u])
                    expected[member->role - 1u] = (uint32_t)end;
            }
        }
        for (size_t fill_index = 0u; fill_index < set->fill_count;
             ++fill_index) {
            const gn_mvs_catalog_fill *fill = &set->fills[fill_index];
            if (fill->set_index != set_index) continue;
            if (fill->size > expected[fill->role - 1u])
                expected[fill->role - 1u] = fill->size;
        }
        for (size_t role = 0u; role < 8u; ++role)
            CHECK(set->region_size[role] == expected[role]);
    }
}

static void check_transforms(void) {
    CHECK(gn_mvs_transform_id("copy") == GN_MVS_TRANSFORM_COPY);
    CHECK(gn_mvs_transform_id("word_swap") == GN_MVS_TRANSFORM_WORD_SWAP);
    CHECK(gn_mvs_transform_id("even") == GN_MVS_TRANSFORM_EVEN);
    CHECK(gn_mvs_transform_id("odd") == GN_MVS_TRANSFORM_ODD);
    CHECK(gn_mvs_transform_id("word32_swap") ==
          GN_MVS_TRANSFORM_WORD32_SWAP);
    CHECK(gn_mvs_transform_id("byte32_lane3") ==
          GN_MVS_TRANSFORM_BYTE32_LANE3);
    CHECK(gn_mvs_transform_id("not-a-transform") ==
          GN_MVS_TRANSFORM_UNKNOWN);
    CHECK(gn_mvs_transform_id(NULL) == GN_MVS_TRANSFORM_UNKNOWN);
    CHECK(gn_mvs_transform_span(GN_MVS_TRANSFORM_COPY) == 1u);
    CHECK(gn_mvs_transform_span(GN_MVS_TRANSFORM_WORD_SWAP) == 1u);
    CHECK(gn_mvs_transform_span(GN_MVS_TRANSFORM_ODD) == 2u);
    CHECK(gn_mvs_transform_span(GN_MVS_TRANSFORM_WORD32_SWAP) == 2u);
    CHECK(gn_mvs_transform_span(GN_MVS_TRANSFORM_BYTE32_LANE0) == 4u);
    CHECK(gn_mvs_transform_span(GN_MVS_TRANSFORM_UNKNOWN) == 0u);
    CHECK(gn_mvs_transform_implemented(GN_MVS_TRANSFORM_COPY));
    CHECK(gn_mvs_transform_implemented(GN_MVS_TRANSFORM_ODD));
    CHECK(gn_mvs_transform_implemented(GN_MVS_TRANSFORM_WORD32_SWAP));
    /* Recognized but deferred to a later phase. */
    CHECK(!gn_mvs_transform_implemented(GN_MVS_TRANSFORM_WORD32));
    CHECK(!gn_mvs_transform_implemented(GN_MVS_TRANSFORM_BYTE32_LANE0));
    CHECK(!gn_mvs_transform_implemented(GN_MVS_TRANSFORM_UNKNOWN));
    /* The region-transform id space is separate from the placement space. */
    CHECK(gn_mvs_region_transform_id("cmc42_gfx") ==
          GN_MVS_REGION_TRANSFORM_CMC42_GFX);
    CHECK(gn_mvs_region_transform_id("cmc50_gfx") ==
          GN_MVS_REGION_TRANSFORM_CMC50_GFX);
    CHECK(gn_mvs_region_transform_id("sfix_generate") ==
          GN_MVS_REGION_TRANSFORM_SFIX_GENERATE);
    CHECK(gn_mvs_region_transform_id("sfix_generate_512k") ==
          GN_MVS_REGION_TRANSFORM_SFIX_GENERATE_512K);
    CHECK(gn_mvs_region_transform_id("not-a-region-transform") ==
          GN_MVS_REGION_TRANSFORM_UNKNOWN);
    CHECK(gn_mvs_region_transform_id(NULL) ==
          GN_MVS_REGION_TRANSFORM_UNKNOWN);
    CHECK(gn_mvs_region_transform_known(GN_MVS_REGION_TRANSFORM_CMC42_GFX));
    CHECK(gn_mvs_region_transform_known(GN_MVS_REGION_TRANSFORM_SFIX_GENERATE));
    CHECK(!gn_mvs_region_transform_known(GN_MVS_REGION_TRANSFORM_UNKNOWN));
    CHECK(gn_mvs_region_transform_implemented(
        GN_MVS_REGION_TRANSFORM_SFIX_GENERATE));
    CHECK(gn_mvs_region_transform_implemented(
        GN_MVS_REGION_TRANSFORM_CMC42_GFX));
    CHECK(gn_mvs_region_transform_implemented(
        GN_MVS_REGION_TRANSFORM_CMC50_GFX));
    /* Recognized but unimplemented: fail closed, never a silent copy. */
    CHECK(!gn_mvs_region_transform_implemented(
        GN_MVS_REGION_TRANSFORM_SFIX_GENERATE_512K));
    CHECK(!gn_mvs_region_transform_implemented(
        GN_MVS_REGION_TRANSFORM_KOF98_PROT));
    CHECK(!gn_mvs_region_transform_implemented(
        GN_MVS_REGION_TRANSFORM_UNKNOWN));
    /* A region id is never a placement id, and vice versa. */
    CHECK(gn_mvs_transform_id("sfix_generate") == GN_MVS_TRANSFORM_UNKNOWN);
    CHECK(gn_mvs_region_transform_id("copy") ==
          GN_MVS_REGION_TRANSFORM_UNKNOWN);
}

static void check_region_transforms(void);
static void check_cmc_vectors(void);

static void check_contract(void) {
    static const struct {
        const char *name;
        uint32_t size;
    } lresort[] = {
        {"024-p1.p1", 0x80000u}, {"024-s1.s1", 0x20000u},
        {"024-m1.m1", 0x20000u}, {"024-v1.v1", 0x100000u},
        {"024-v2.v2", 0x100000u}, {"024-c1.c1", 0x100000u},
        {"024-c2.c2", 0x100000u}, {"024-c3.c3", 0x80000u},
        {"024-c4.c4", 0x80000u},
    };
    static const struct {
        const char *name;
        uint32_t size;
    } bios[] = {
        {"sp-s2.sp1", 0x20000u}, {"sm1.sm1", 0x20000u},
        {"000-lo.lo", 0x20000u},
    };
    uint8_t *game_payloads[9] = {NULL};
    uint8_t *bios_payloads[3] = {NULL};
    zip_member game_members[9];
    zip_member bios_members[3];
    for (size_t index = 0u; index < 9u; ++index) {
        game_payloads[index] = (uint8_t *)malloc(lresort[index].size);
        CHECK(game_payloads[index] != NULL);
        if (game_payloads[index] == NULL) return;
        fill_payload(game_payloads[index], lresort[index].size,
                     0x11u + (uint32_t)index);
        game_members[index] = (zip_member){lresort[index].name,
                                           game_payloads[index],
                                           lresort[index].size};
    }
    for (size_t index = 0u; index < 3u; ++index) {
        bios_payloads[index] = (uint8_t *)malloc(bios[index].size);
        CHECK(bios_payloads[index] != NULL);
        if (bios_payloads[index] == NULL) return;
        fill_payload(bios_payloads[index], bios[index].size,
                     0x71u + (uint32_t)index);
        bios_members[index] = (zip_member){bios[index].name,
                                           bios_payloads[index],
                                           bios[index].size};
    }
    size_t game_size = 0u, bios_size = 0u;
    uint8_t *game = build_zip(game_members, 9u, &game_size);
    uint8_t *bios_zip = build_zip(bios_members, 3u, &bios_size);
    CHECK(game != NULL && bios_zip != NULL);
    if (game != NULL && bios_zip != NULL) {
        const gn_mvs_archive_input input = {
            GN_MVS_ARCHIVE_SELECTED, game, game_size, bios_zip, bios_size};
        gn_mvs_archive_result builtin = gn_mvs_archive_normalize(&input);
        gn_mvs_archive_result with_catalog = gn_mvs_archive_normalize_with_catalog(
            &input, gn_mvs_set_catalog_builtin());
        CHECK(builtin.status == GN_MVS_ARCHIVE_OK);
        CHECK(with_catalog.status == GN_MVS_ARCHIVE_OK);
        CHECK(builtin.size == with_catalog.size);
        CHECK(builtin.bytes != NULL && with_catalog.bytes != NULL);
        if (builtin.bytes != NULL && with_catalog.bytes != NULL)
            CHECK(memcmp(builtin.bytes, with_catalog.bytes, builtin.size) == 0);
        gn_mvs_archive_result filtered = gn_mvs_archive_normalize_with_catalog_set(
            &input, gn_mvs_set_catalog_builtin(), "lresort");
        CHECK(filtered.status == GN_MVS_ARCHIVE_OK);
        CHECK(filtered.size == builtin.size);
        if (filtered.bytes != NULL && builtin.bytes != NULL)
            CHECK(memcmp(filtered.bytes, builtin.bytes, builtin.size) == 0);
        gn_mvs_archive_result wrong_set = gn_mvs_archive_normalize_with_catalog_set(
            &input, gn_mvs_set_catalog_builtin(), "mslugx");
        CHECK(wrong_set.status == GN_MVS_ARCHIVE_UNSUPPORTED_SET);
        gn_mvs_archive_result unknown_set = gn_mvs_archive_normalize_with_catalog_set(
            &input, gn_mvs_set_catalog_builtin(), "unknown");
        CHECK(unknown_set.status == GN_MVS_ARCHIVE_UNSUPPORTED_SET);
        gn_mvs_archive_result_dispose(&builtin);
        gn_mvs_archive_result_dispose(&with_catalog);
        gn_mvs_archive_result_dispose(&filtered);
        gn_mvs_archive_result_dispose(&wrong_set);
        gn_mvs_archive_result_dispose(&unknown_set);
    }
    free(game);
    free(bios_zip);
    for (size_t index = 0u; index < 9u; ++index) free(game_payloads[index]);
    for (size_t index = 0u; index < 3u; ++index) free(bios_payloads[index]);
    check_region_transforms();
    check_cmc_vectors();
}

static uint32_t get32be(const uint8_t *p) {
    return ((uint32_t)p[0] << 24) | ((uint32_t)p[1] << 16) |
           ((uint32_t)p[2] << 8) | (uint32_t)p[3];
}

static uint64_t get64be(const uint8_t *p) {
    return ((uint64_t)get32be(p) << 32) | get32be(p + 4u);
}

/* The normalized GNMV bundle stores a big-endian role table. */
static const uint8_t *bundle_region(const uint8_t *bundle, size_t size,
                                    uint32_t role, size_t *out_size) {
    if (bundle == NULL || size < 16u || memcmp(bundle, "GNMV", 4u) != 0)
        return NULL;
    const uint32_t count = get32be(bundle + 12u);
    size_t cursor = 16u;
    for (uint32_t index = 0u; index < count; ++index) {
        if (cursor > size || size - cursor < 12u) return NULL;
        const uint32_t entry_role = get32be(bundle + cursor);
        const uint64_t entry_size = get64be(bundle + cursor + 4u);
        cursor += 12u;
        if (entry_size > size - cursor) return NULL;
        if (entry_role == role) {
            *out_size = (size_t)entry_size;
            return bundle + cursor;
        }
        cursor += (size_t)entry_size;
    }
    return NULL;
}

static void sort_index_rows(gn_mvs_catalog_index *rows, size_t count) {
    for (size_t left = 0u; left < count; ++left) {
        for (size_t right = left + 1u; right < count; ++right) {
            gn_mvs_catalog_index *a = &rows[left];
            gn_mvs_catalog_index *b = &rows[right];
            const int ordered =
                a->size < b->size ||
                (a->size == b->size &&
                 (a->crc32 < b->crc32 ||
                  (a->crc32 == b->crc32 &&
                   a->member_index < b->member_index)));
            if (!ordered) {
                const gn_mvs_catalog_index saved = *a;
                *a = *b;
                *b = saved;
            }
        }
    }
}

static void make_placement_catalog(
    gn_mvs_catalog_member *game_member,
    const gn_mvs_catalog_placement *placements, size_t placement_count,
    uint32_t program_region, gn_mvs_catalog_member *bios_members,
    const gn_mvs_catalog_member *const *bios_ptrs,
    gn_mvs_catalog_set sets[2], gn_mvs_catalog_index index[4],
    gn_mvs_set_catalog *catalog) {
    sets[0] = (gn_mvs_catalog_set){
        .set_id = "split",
        .profile = GN_MVS_CATALOG_PROFILE_GENERIC,
        .member_count = 1u,
        .first_member = 0u,
        .members = game_member,
        .region_size = {0x20000u, program_region, 0u, 0u, 0u, 0u,
                        0x20000u, 0x20000u},
        .placements = placements,
        .placement_count = placement_count,
        .fills = NULL,
        .fill_count = 0u};
    sets[1] = (gn_mvs_catalog_set){
        .set_id = "shared",
        .profile = GN_MVS_CATALOG_PROFILE_SHARED,
        .member_count = 3u,
        .first_member = 1u,
        .members = bios_members,
        .region_size = {0x20000u, 0u, 0u, 0u, 0u, 0u, 0x20000u, 0x20000u},
        .placements = NULL,
        .placement_count = 0u,
        .fills = NULL,
        .fill_count = 0u};
    index[0] = (gn_mvs_catalog_index){
        game_member->size, game_member->crc, 0u, 0u};
    for (size_t member = 0u; member < 3u; ++member)
        index[1u + member] = (gn_mvs_catalog_index){
            bios_members[member].size, bios_members[member].crc,
            (uint16_t)(1u + member), 0u};
    sort_index_rows(index, 4u);
    *catalog = (gn_mvs_set_catalog){
        sets, 2u, bios_ptrs, 3u, 1u, index, 4u, 256u};
}

static gn_mvs_archive_result normalize_one(
    const gn_mvs_set_catalog *catalog, const zip_member *game_entry,
    const zip_member *bios_entries) {
    size_t game_size = 0u, bios_size = 0u;
    uint8_t *game = build_zip(game_entry, 1u, &game_size);
    uint8_t *bios = build_zip(bios_entries, 3u, &bios_size);
    gn_mvs_archive_result result = {
        NULL, 0u, GN_MVS_ARCHIVE_MALFORMED, GN_MVS_ARCHIVE_ROLE_NONE};
    if (game != NULL && bios != NULL) {
        const gn_mvs_archive_input input = {
            GN_MVS_ARCHIVE_SELECTED, game, game_size, bios, bios_size};
        result = gn_mvs_archive_normalize_with_catalog(&input, catalog);
    }
    free(game);
    free(bios);
    return result;
}

static void check_placements(void) {
    enum { PROGRAM = 0x200000u, HALF = 0x100000u, BIOS_SIZE = 0x20000u };
    static uint8_t program[PROGRAM];
    static uint8_t bios_payloads[3][BIOS_SIZE];
    fill_payload(program, PROGRAM, 0x31u);
    for (size_t index = 0u; index < 3u; ++index)
        fill_payload(bios_payloads[index], BIOS_SIZE,
                     0x41u + (uint32_t)index);
    char program_sha1[41];
    sha1_of(program, PROGRAM, program_sha1);
    char bios_sha1[3][41];
    for (size_t index = 0u; index < 3u; ++index)
        sha1_of(bios_payloads[index], BIOS_SIZE, bios_sha1[index]);
    gn_mvs_catalog_member bios_members[3] = {
        {"sp-s2.sp1", BIOS_SIZE, 1u, 0u, 1u,
         crc_of(bios_payloads[0], BIOS_SIZE), bios_sha1[0]},
        {"sm1.sm1", BIOS_SIZE, 7u, 0u, 0u,
         crc_of(bios_payloads[1], BIOS_SIZE), bios_sha1[1]},
        {"000-lo.lo", BIOS_SIZE, 8u, 0u, 0u,
         crc_of(bios_payloads[2], BIOS_SIZE), bios_sha1[2]},
    };
    const gn_mvs_catalog_member *bios_ptrs[3] = {
        &bios_members[0], &bios_members[1], &bios_members[2]};
    zip_member bios_entries[3] = {
        {"sp-s2.sp1", bios_payloads[0], BIOS_SIZE},
        {"sm1.sm1", bios_payloads[1], BIOS_SIZE},
        {"000-lo.lo", bios_payloads[2], BIOS_SIZE}};

    /* Case 1: chunk A moves to destination X, chunk B moves to destination 0. */
    gn_mvs_catalog_member game_member = {
        "program.bin", PROGRAM, 2u, HALF, 1u,
        crc_of(program, PROGRAM), program_sha1};
    gn_mvs_catalog_placement placements[2] = {
        {0u, 0u, HALF, HALF, 1u},
        {0u, HALF, HALF, 0u, 1u},
    };
    gn_mvs_catalog_set sets[2];
    gn_mvs_catalog_index index[4];
    gn_mvs_set_catalog catalog;
    make_placement_catalog(&game_member, placements, 2u, PROGRAM, bios_members,
                           bios_ptrs, sets, index, &catalog);
    zip_member game_entry = {"program.bin", program, PROGRAM};
    gn_mvs_archive_result split = normalize_one(&catalog, &game_entry,
                                                bios_entries);
    CHECK(split.status == GN_MVS_ARCHIVE_OK);
    if (split.status == GN_MVS_ARCHIVE_OK) {
        size_t region_size = 0u;
        const uint8_t *region = bundle_region(split.bytes, split.size, 2u,
                                              &region_size);
        CHECK(region != NULL);
        if (region != NULL) {
            CHECK(region_size == PROGRAM);
            int chunk_a_ok = 1, chunk_b_ok = 1;
            for (size_t byte = 0u; byte < HALF; byte += 2u) {
                if (region[HALF + byte] != program[byte + 1u] ||
                    region[HALF + byte + 1u] != program[byte])
                    chunk_a_ok = 0;
                if (region[byte] != program[HALF + byte + 1u] ||
                    region[byte + 1u] != program[HALF + byte])
                    chunk_b_ok = 0;
            }
            CHECK(chunk_a_ok);
            CHECK(chunk_b_ok);
            /* The split must not reproduce chunk A at both destinations. */
            CHECK(memcmp(region, program, HALF) != 0);
        }
    }
    gn_mvs_archive_result_dispose(&split);

    /* Case 2: a member with no placement record uses its implicit placement. */
    gn_mvs_catalog_member implicit_member = {
        "program.bin", BIOS_SIZE, 2u, 0u, 0u,
        crc_of(program, BIOS_SIZE), program_sha1};
    make_placement_catalog(&implicit_member, NULL, 0u, BIOS_SIZE, bios_members,
                           bios_ptrs, sets, index, &catalog);
    zip_member implicit_entry = {"program.bin", program, BIOS_SIZE};
    gn_mvs_archive_result implicit = normalize_one(&catalog, &implicit_entry,
                                                   bios_entries);
    CHECK(implicit.status == GN_MVS_ARCHIVE_OK);
    if (implicit.status == GN_MVS_ARCHIVE_OK) {
        size_t region_size = 0u;
        const uint8_t *region = bundle_region(implicit.bytes, implicit.size,
                                              2u, &region_size);
        CHECK(region != NULL);
        if (region != NULL) {
            CHECK(region_size == BIOS_SIZE);
            CHECK(memcmp(region, program, BIOS_SIZE) == 0);
        }
    }
    gn_mvs_archive_result_dispose(&implicit);

    /* Case 3a: source_offset + size exceeds the member size. */
    placements[0] = (gn_mvs_catalog_placement){0u, 0x180000u, HALF, 0u, 1u};
    make_placement_catalog(&game_member, placements, 1u, PROGRAM, bios_members,
                           bios_ptrs, sets, index, &catalog);
    gn_mvs_archive_result source_oob = normalize_one(&catalog, &game_entry,
                                                     bios_entries);
    CHECK(source_oob.status == GN_MVS_ARCHIVE_MALFORMED ||
          source_oob.status == GN_MVS_ARCHIVE_LIMIT);
    gn_mvs_archive_result_dispose(&source_oob);

    /* Case 3b: the written span exceeds the region. */
    placements[0] = (gn_mvs_catalog_placement){0u, 0u, PROGRAM, 0x10000u, 0u};
    make_placement_catalog(&game_member, placements, 1u, PROGRAM, bios_members,
                           bios_ptrs, sets, index, &catalog);
    gn_mvs_archive_result span_oob = normalize_one(&catalog, &game_entry,
                                                   bios_entries);
    CHECK(span_oob.status == GN_MVS_ARCHIVE_MALFORMED ||
          span_oob.status == GN_MVS_ARCHIVE_LIMIT);
    gn_mvs_archive_result_dispose(&span_oob);
}

/* word32_swap is proven with an independently authored four-byte source
 * vector: each source 2-byte group is reversed at a 4-byte stride, and the
 * placement destination (0 or 2) selects the 16-bit half of the 32-bit word.
 * The vector uses no private ROM bytes. */
static void check_word32_swap(void) {
    enum { SOURCE = 4u, SPAN_REGION = 12u, BIOS_SIZE = 0x20000u };
    static const uint8_t source[SOURCE] = {0x00u, 0x01u, 0x02u, 0x03u};
    static uint8_t bios_payloads[3][BIOS_SIZE];
    for (size_t index = 0u; index < 3u; ++index)
        fill_payload(bios_payloads[index], BIOS_SIZE,
                     0x61u + (uint32_t)index);
    char source_sha1[41];
    sha1_of(source, SOURCE, source_sha1);
    char bios_sha1[3][41];
    for (size_t index = 0u; index < 3u; ++index)
        sha1_of(bios_payloads[index], BIOS_SIZE, bios_sha1[index]);
    gn_mvs_catalog_member bios_members[3] = {
        {"sp-s2.sp1", BIOS_SIZE, 1u, 0u, 1u,
         crc_of(bios_payloads[0], BIOS_SIZE), bios_sha1[0]},
        {"sm1.sm1", BIOS_SIZE, 7u, 0u, 0u,
         crc_of(bios_payloads[1], BIOS_SIZE), bios_sha1[1]},
        {"000-lo.lo", BIOS_SIZE, 8u, 0u, 0u,
         crc_of(bios_payloads[2], BIOS_SIZE), bios_sha1[2]},
    };
    const gn_mvs_catalog_member *bios_ptrs[3] = {
        &bios_members[0], &bios_members[1], &bios_members[2]};
    zip_member bios_entries[3] = {
        {"sp-s2.sp1", bios_payloads[0], BIOS_SIZE},
        {"sm1.sm1", bios_payloads[1], BIOS_SIZE},
        {"000-lo.lo", bios_payloads[2], BIOS_SIZE}};
    gn_mvs_catalog_member game_member = {
        "program.bin", SOURCE, 2u, 0u, GN_MVS_TRANSFORM_WORD32_SWAP,
        crc_of(source, SOURCE), source_sha1};
    zip_member game_entry = {"program.bin", source, SOURCE};
    gn_mvs_catalog_placement placements[1];
    gn_mvs_catalog_set sets[2];
    gn_mvs_catalog_index index[4];
    gn_mvs_set_catalog catalog;

    /* Destination 0 selects the low 16-bit half of each word. */
    placements[0] = (gn_mvs_catalog_placement){
        0u, 0u, SOURCE, 0u, GN_MVS_TRANSFORM_WORD32_SWAP};
    make_placement_catalog(&game_member, placements, 1u, SPAN_REGION,
                           bios_members, bios_ptrs, sets, index, &catalog);
    gn_mvs_archive_result low = normalize_one(&catalog, &game_entry,
                                              bios_entries);
    CHECK(low.status == GN_MVS_ARCHIVE_OK);
    if (low.status == GN_MVS_ARCHIVE_OK) {
        size_t region_size = 0u;
        const uint8_t *region =
            bundle_region(low.bytes, low.size, 2u, &region_size);
        CHECK(region != NULL && region_size == SPAN_REGION);
        if (region != NULL) {
            CHECK(region[0] == 0x01u && region[1] == 0x00u);
            CHECK(region[4] == 0x03u && region[5] == 0x02u);
        }
    }
    gn_mvs_archive_result_dispose(&low);

    /* Destination 2 selects the high 16-bit half of each word. */
    placements[0] = (gn_mvs_catalog_placement){
        0u, 0u, SOURCE, 2u, GN_MVS_TRANSFORM_WORD32_SWAP};
    make_placement_catalog(&game_member, placements, 1u, SPAN_REGION,
                           bios_members, bios_ptrs, sets, index, &catalog);
    gn_mvs_archive_result high = normalize_one(&catalog, &game_entry,
                                               bios_entries);
    CHECK(high.status == GN_MVS_ARCHIVE_OK);
    if (high.status == GN_MVS_ARCHIVE_OK) {
        size_t region_size = 0u;
        const uint8_t *region =
            bundle_region(high.bytes, high.size, 2u, &region_size);
        CHECK(region != NULL && region_size == SPAN_REGION);
        if (region != NULL) {
            CHECK(region[2] == 0x01u && region[3] == 0x00u);
            CHECK(region[6] == 0x03u && region[7] == 0x02u);
        }
    }
    gn_mvs_archive_result_dispose(&high);

    /* Mutation control: a copy placement drops the per-group reverse, so its
     * output must not match the word32_swap vector. */
    placements[0] = (gn_mvs_catalog_placement){
        0u, 0u, SOURCE, 0u, GN_MVS_TRANSFORM_COPY};
    make_placement_catalog(&game_member, placements, 1u, SPAN_REGION,
                           bios_members, bios_ptrs, sets, index, &catalog);
    gn_mvs_archive_result mutation = normalize_one(&catalog, &game_entry,
                                                   bios_entries);
    CHECK(mutation.status == GN_MVS_ARCHIVE_OK);
    if (mutation.status == GN_MVS_ARCHIVE_OK) {
        size_t region_size = 0u;
        const uint8_t *region =
            bundle_region(mutation.bytes, mutation.size, 2u, &region_size);
        CHECK(region != NULL);
        if (region != NULL) {
            const int matches = region[0] == 0x01u && region[1] == 0x00u &&
                                region[4] == 0x03u && region[5] == 0x02u;
            CHECK(!matches);
        }
    }
    gn_mvs_archive_result_dispose(&mutation);

    /* The written span is 2 x size: an undersized region is a limit. */
    placements[0] = (gn_mvs_catalog_placement){
        0u, 0u, SOURCE, 0u, GN_MVS_TRANSFORM_WORD32_SWAP};
    make_placement_catalog(&game_member, placements, 1u, SOURCE + 2u,
                           bios_members, bios_ptrs, sets, index, &catalog);
    gn_mvs_archive_result span_limit = normalize_one(&catalog, &game_entry,
                                                     bios_entries);
    CHECK(span_limit.status == GN_MVS_ARCHIVE_LIMIT);
    gn_mvs_archive_result_dispose(&span_limit);

    /* An odd size or an odd destination is malformed. */
    {
        static const uint8_t odd_source[3] = {0x10u, 0x11u, 0x12u};
        char odd_sha1[41];
        sha1_of(odd_source, 3u, odd_sha1);
        gn_mvs_catalog_member odd_member = {
            "program.bin", 3u, 2u, 0u, GN_MVS_TRANSFORM_WORD32_SWAP,
            crc_of(odd_source, 3u), odd_sha1};
        zip_member odd_entry = {"program.bin", odd_source, 3u};
        placements[0] = (gn_mvs_catalog_placement){
            0u, 0u, 3u, 0u, GN_MVS_TRANSFORM_WORD32_SWAP};
        make_placement_catalog(&odd_member, placements, 1u, SPAN_REGION,
                               bios_members, bios_ptrs, sets, index, &catalog);
        gn_mvs_archive_result odd_size = normalize_one(&catalog, &odd_entry,
                                                       bios_entries);
        CHECK(odd_size.status == GN_MVS_ARCHIVE_MALFORMED);
        gn_mvs_archive_result_dispose(&odd_size);
    }
    placements[0] = (gn_mvs_catalog_placement){
        0u, 0u, SOURCE, 1u, GN_MVS_TRANSFORM_WORD32_SWAP};
    make_placement_catalog(&game_member, placements, 1u, SPAN_REGION,
                           bios_members, bios_ptrs, sets, index, &catalog);
    gn_mvs_archive_result odd_destination = normalize_one(&catalog, &game_entry,
                                                          bios_entries);
    CHECK(odd_destination.status == GN_MVS_ARCHIVE_MALFORMED);
    gn_mvs_archive_result_dispose(&odd_destination);
}

enum {
    REGION_FIXED_BYTES = 0x20000u,
    REGION_SPRITE_BYTES = 4096u,
    REGION_FIXED_TAIL = 128u
};

/* Build the same two-set catalog shape as make_placement_catalog, but with a
 * fixed (role 3) and sprite (role 6) region and a declared region-transform
 * list. The BIOS roles keep their required sizes. */
static void make_region_catalog(
    gn_mvs_catalog_member *game_member,
    const gn_mvs_catalog_placement *placements, size_t placement_count,
    uint32_t sprite_region,
    const gn_mvs_catalog_region_transform *region_transforms,
    size_t region_transform_count,
    gn_mvs_catalog_member *bios_members,
    const gn_mvs_catalog_member *const *bios_ptrs,
    gn_mvs_catalog_set sets[2], gn_mvs_catalog_index index[4],
    gn_mvs_set_catalog *catalog) {
    make_placement_catalog(game_member, placements, placement_count, 0u,
                           bios_members, bios_ptrs, sets, index, catalog);
    sets[0].region_size[2] = REGION_FIXED_BYTES; /* role 3 fixed */
    sets[0].region_size[5] = sprite_region;      /* role 6 sprites */
    sets[0].region_transforms = region_transforms;
    sets[0].region_transform_count = region_transform_count;
}

/* Independently written sfix permutation. It mirrors the pinned MAME rule but
 * is authored here so the module is checked against a second implementation,
 * not against itself. */
static void sfix_reference(const uint8_t *source, uint32_t source_size,
                           uint8_t *fixed, uint32_t fixed_size) {
    const uint8_t *tail = source + (source_size - fixed_size);
    for (uint32_t i = 0u; i < fixed_size; ++i) {
        const uint32_t source_index =
            (i & ~UINT32_C(0x1f)) + ((i & UINT32_C(7)) << 2) +
            ((~i & UINT32_C(8)) >> 2) + ((i & UINT32_C(0x10)) >> 4);
        fixed[i] = tail[source_index];
    }
}

/* Every rejected descriptor list must publish no bytes at all, so a partial
 * application can never be observed. */
static void expect_region_rejection(
    gn_mvs_catalog_member *game_member, zip_member *game_entry,
    gn_mvs_catalog_member *bios_members,
    const gn_mvs_catalog_member *const *bios_ptrs, zip_member *bios_entries,
    const gn_mvs_catalog_region_transform *transforms, size_t transform_count,
    gn_mvs_archive_status expected, const char *label) {
    gn_mvs_catalog_placement placements[1] = {
        {0u, 0u, REGION_SPRITE_BYTES, 0u, GN_MVS_TRANSFORM_COPY}};
    gn_mvs_catalog_set sets[2];
    gn_mvs_catalog_index index[4];
    gn_mvs_set_catalog catalog;
    make_region_catalog(game_member, placements, 1u, REGION_SPRITE_BYTES,
                        transforms, transform_count, bios_members, bios_ptrs,
                        sets, index, &catalog);
    gn_mvs_archive_result result = normalize_one(&catalog, game_entry,
                                                 bios_entries);
    if (result.status != expected) {
        (void)fprintf(stderr, "FAIL region rejection %s: status %d\n", label,
                      (int)result.status);
        ++failures;
    }
    CHECK(result.bytes == NULL);
    CHECK(result.size == 0u);
    gn_mvs_archive_result_dispose(&result);
}

/* A synthetic protected set proves the region-transform pipeline end to end:
 * a copy placement fills the sprite region, one sfix_generate descriptor
 * generates the fixed layer from the sprite tail, and the bundle carries the
 * exact 32-byte-block permutation. No private ROM bytes are used. */
static void check_region_transforms(void) {
    static uint8_t sprite_payload[REGION_SPRITE_BYTES];
    static uint8_t bios_payloads[3][REGION_FIXED_BYTES];
    fill_payload(sprite_payload, REGION_SPRITE_BYTES, 0x51u);
    for (size_t index = 0u; index < 3u; ++index)
        fill_payload(bios_payloads[index], REGION_FIXED_BYTES,
                     0x71u + (uint32_t)index);
    char sprite_sha1[41];
    sha1_of(sprite_payload, REGION_SPRITE_BYTES, sprite_sha1);
    char bios_sha1[3][41];
    for (size_t index = 0u; index < 3u; ++index)
        sha1_of(bios_payloads[index], REGION_FIXED_BYTES, bios_sha1[index]);
    gn_mvs_catalog_member bios_members[3] = {
        {"sp-s2.sp1", REGION_FIXED_BYTES, 1u, 0u, GN_MVS_TRANSFORM_COPY,
         crc_of(bios_payloads[0], REGION_FIXED_BYTES), bios_sha1[0]},
        {"sm1.sm1", REGION_FIXED_BYTES, 7u, 0u, GN_MVS_TRANSFORM_COPY,
         crc_of(bios_payloads[1], REGION_FIXED_BYTES), bios_sha1[1]},
        {"000-lo.lo", REGION_FIXED_BYTES, 8u, 0u, GN_MVS_TRANSFORM_COPY,
         crc_of(bios_payloads[2], REGION_FIXED_BYTES), bios_sha1[2]},
    };
    const gn_mvs_catalog_member *bios_ptrs[3] = {
        &bios_members[0], &bios_members[1], &bios_members[2]};
    zip_member bios_entries[3] = {
        {"sp-s2.sp1", bios_payloads[0], REGION_FIXED_BYTES},
        {"sm1.sm1", bios_payloads[1], REGION_FIXED_BYTES},
        {"000-lo.lo", bios_payloads[2], REGION_FIXED_BYTES}};
    gn_mvs_catalog_member game_member = {
        "sprites.bin", REGION_SPRITE_BYTES, 6u, 0u, GN_MVS_TRANSFORM_COPY,
        crc_of(sprite_payload, REGION_SPRITE_BYTES), sprite_sha1};
    zip_member game_entry = {"sprites.bin", sprite_payload,
                             REGION_SPRITE_BYTES};
    gn_mvs_catalog_placement placements[1] = {
        {0u, 0u, REGION_SPRITE_BYTES, 0u, GN_MVS_TRANSFORM_COPY}};
    gn_mvs_catalog_region_transform transforms[2];
    gn_mvs_catalog_set sets[2];
    gn_mvs_catalog_index index[4];
    gn_mvs_set_catalog catalog;

    /* Case 1: one sfix_generate descriptor generates the fixed layer from the
     * last 128 bytes of the sprite region. */
    transforms[0] = (gn_mvs_catalog_region_transform){
        0u, 3u, 6u, GN_MVS_REGION_TRANSFORM_SFIX_GENERATE, 0u,
        REGION_FIXED_TAIL};
    make_region_catalog(&game_member, placements, 1u, REGION_SPRITE_BYTES,
                        transforms, 1u, bios_members, bios_ptrs, sets, index,
                        &catalog);
    gn_mvs_archive_result generated = normalize_one(&catalog, &game_entry,
                                                    bios_entries);
    CHECK(generated.status == GN_MVS_ARCHIVE_OK);
    if (generated.status == GN_MVS_ARCHIVE_OK) {
        size_t region_size = 0u;
        const uint8_t *fixed = bundle_region(generated.bytes, generated.size,
                                             3u, &region_size);
        CHECK(fixed != NULL && region_size == REGION_FIXED_BYTES);
        if (fixed != NULL) {
            uint8_t expected[REGION_FIXED_TAIL];
            sfix_reference(sprite_payload, REGION_SPRITE_BYTES, expected,
                           REGION_FIXED_TAIL);
            CHECK(memcmp(fixed, expected, REGION_FIXED_TAIL) == 0);
            int remainder_zero = 1;
            for (size_t byte = REGION_FIXED_TAIL; byte < REGION_FIXED_BYTES;
                 ++byte) {
                if (fixed[byte] != 0u) {
                    remainder_zero = 0;
                    break;
                }
            }
            CHECK(remainder_zero);
        }
        size_t sprite_size = 0u;
        const uint8_t *sprites = bundle_region(generated.bytes, generated.size,
                                               6u, &sprite_size);
        CHECK(sprites != NULL && sprite_size == REGION_SPRITE_BYTES);
        if (sprites != NULL)
            CHECK(memcmp(sprites, sprite_payload, REGION_SPRITE_BYTES) == 0);
    }
    gn_mvs_archive_result_dispose(&generated);

    /* Case 2: the no-descriptor control leaves the fixed region zero. */
    make_region_catalog(&game_member, placements, 1u, REGION_SPRITE_BYTES,
                        NULL, 0u, bios_members, bios_ptrs, sets, index,
                        &catalog);
    gn_mvs_archive_result control = normalize_one(&catalog, &game_entry,
                                                  bios_entries);
    CHECK(control.status == GN_MVS_ARCHIVE_OK);
    if (control.status == GN_MVS_ARCHIVE_OK) {
        size_t region_size = 0u;
        const uint8_t *fixed = bundle_region(control.bytes, control.size, 3u,
                                             &region_size);
        CHECK(fixed != NULL && region_size == REGION_FIXED_BYTES);
        if (fixed != NULL) {
            int all_zero = 1;
            for (size_t byte = 0u; byte < REGION_FIXED_BYTES; ++byte) {
                if (fixed[byte] != 0u) {
                    all_zero = 0;
                    break;
                }
            }
            CHECK(all_zero);
        }
    }
    gn_mvs_archive_result_dispose(&control);

    /* Case 3: a 32-byte descriptor writes only its first 32 bytes. */
    transforms[0].size = 32u;
    make_region_catalog(&game_member, placements, 1u, REGION_SPRITE_BYTES,
                        transforms, 1u, bios_members, bios_ptrs, sets, index,
                        &catalog);
    gn_mvs_archive_result short_size = normalize_one(&catalog, &game_entry,
                                                     bios_entries);
    CHECK(short_size.status == GN_MVS_ARCHIVE_OK);
    if (short_size.status == GN_MVS_ARCHIVE_OK) {
        size_t region_size = 0u;
        const uint8_t *fixed = bundle_region(short_size.bytes, short_size.size,
                                             3u, &region_size);
        CHECK(fixed != NULL && region_size == REGION_FIXED_BYTES);
        if (fixed != NULL) {
            uint8_t expected[32];
            sfix_reference(sprite_payload, REGION_SPRITE_BYTES, expected, 32u);
            CHECK(memcmp(fixed, expected, 32u) == 0);
            int remainder_zero = 1;
            for (size_t byte = 32u; byte < REGION_FIXED_BYTES; ++byte) {
                if (fixed[byte] != 0u) {
                    remainder_zero = 0;
                    break;
                }
            }
            CHECK(remainder_zero);
        }
    }
    gn_mvs_archive_result_dispose(&short_size);

    /* Fail-closed and geometry controls. Each rejected list publishes no
     * bundle, so a later defect always prevents an earlier transform. */
    const gn_mvs_catalog_region_transform valid = {
        0u, 3u, 6u, GN_MVS_REGION_TRANSFORM_SFIX_GENERATE, 0u,
        REGION_FIXED_TAIL};
    transforms[0] = valid;

    /* A recognized-unimplemented id has its own classified outcome. */
    transforms[0].transform = GN_MVS_REGION_TRANSFORM_KOF98_PROT;
    expect_region_rejection(&game_member, &game_entry, bios_members, bios_ptrs,
                            bios_entries, transforms, 1u,
                            GN_MVS_ARCHIVE_TRANSFORM_UNSUPPORTED,
                            "unimplemented");

    /* An id outside the region table is malformed, never unsupported. */
    transforms[0] = valid;
    transforms[0].transform = 999u;
    expect_region_rejection(&game_member, &game_entry, bios_members, bios_ptrs,
                            bios_entries, transforms, 1u,
                            GN_MVS_ARCHIVE_MALFORMED, "unknown-id");

    /* A duplicate target role is malformed. */
    transforms[0] = valid;
    transforms[1] = valid;
    expect_region_rejection(&game_member, &game_entry, bios_members, bios_ptrs,
                            bios_entries, transforms, 2u,
                            GN_MVS_ARCHIVE_MALFORMED, "duplicate-target");

    /* An absent target role (role 4 audio_program has no region). */
    transforms[0] = valid;
    transforms[0].role = 4u;
    expect_region_rejection(&game_member, &game_entry, bios_members, bios_ptrs,
                            bios_entries, transforms, 1u,
                            GN_MVS_ARCHIVE_MALFORMED, "absent-target");

    /* An absent source role (role 5 samples has no region). */
    transforms[0] = valid;
    transforms[0].source_role = 5u;
    expect_region_rejection(&game_member, &game_entry, bios_members, bios_ptrs,
                            bios_entries, transforms, 1u,
                            GN_MVS_ARCHIVE_MALFORMED, "absent-source");

    /* The source role must differ from the target role. */
    transforms[0] = valid;
    transforms[0].source_role = transforms[0].role;
    expect_region_rejection(&game_member, &game_entry, bios_members, bios_ptrs,
                            bios_entries, transforms, 1u,
                            GN_MVS_ARCHIVE_MALFORMED, "same-role");

    /* A nonzero key on sfix_generate is malformed. */
    transforms[0] = valid;
    transforms[0].key = 1u;
    expect_region_rejection(&game_member, &game_entry, bios_members, bios_ptrs,
                            bios_entries, transforms, 1u,
                            GN_MVS_ARCHIVE_MALFORMED, "nonzero-key");

    /* A size that is not a multiple of 32 is malformed. */
    transforms[0] = valid;
    transforms[0].size = 100u;
    expect_region_rejection(&game_member, &game_entry, bios_members, bios_ptrs,
                            bios_entries, transforms, 1u,
                            GN_MVS_ARCHIVE_MALFORMED, "odd-size");

    /* A size larger than the source region is malformed. */
    transforms[0] = valid;
    transforms[0].size = REGION_SPRITE_BYTES * 2u;
    expect_region_rejection(&game_member, &game_entry, bios_members, bios_ptrs,
                            bios_entries, transforms, 1u,
                            GN_MVS_ARCHIVE_MALFORMED, "oversized");

    /* A zero-size descriptor is malformed. */
    transforms[0] = valid;
    transforms[0].size = 0u;
    expect_region_rejection(&game_member, &game_entry, bios_members, bios_ptrs,
                            bios_entries, transforms, 1u,
                            GN_MVS_ARCHIVE_MALFORMED, "zero-size");

    /* A recognized-unimplemented id later in the list prevents the earlier
     * implemented transform from running: validation precedes application. */
    transforms[0] = valid;
    transforms[1] = (gn_mvs_catalog_region_transform){
        0u, 1u, 6u, GN_MVS_REGION_TRANSFORM_KOF98_PROT, 0u,
        REGION_FIXED_TAIL};
    expect_region_rejection(&game_member, &game_entry, bios_members, bios_ptrs,
                            bios_entries, transforms, 2u,
                            GN_MVS_ARCHIVE_TRANSFORM_UNSUPPORTED,
                            "later-unimplemented");

    /* A CMC key outside one byte is malformed, never silently truncated: a
     * caller-built catalog that declares 0x1fe must not decrypt with 0xfe. */
    transforms[0] = (gn_mvs_catalog_region_transform){
        0u, 6u, 6u, GN_MVS_REGION_TRANSFORM_CMC42_GFX, 0x1feu,
        REGION_SPRITE_BYTES};
    expect_region_rejection(&game_member, &game_entry, bios_members, bios_ptrs,
                            bios_entries, transforms, 1u,
                            GN_MVS_ARCHIVE_MALFORMED, "cmc-key-range");

    /* Case 4: cmc42_gfx then sfix_generate in declared order. The sprite
     * payload is the synthetic CMC42 vector, so the sprite region and the
     * chained fixed layer must equal the independent Python expectations. */
    {
        char vector_sha1[41];
        sha1_of(gn_cmc42_input, GN_CMC_VECTOR_BYTES, vector_sha1);
        gn_mvs_catalog_member vector_member = {
            "sprites.bin", GN_CMC_VECTOR_BYTES, 6u, 0u, GN_MVS_TRANSFORM_COPY,
            crc_of(gn_cmc42_input, GN_CMC_VECTOR_BYTES), vector_sha1};
        zip_member vector_entry = {"sprites.bin", gn_cmc42_input,
                                   GN_CMC_VECTOR_BYTES};
        transforms[0] = (gn_mvs_catalog_region_transform){
            0u, 6u, 6u, GN_MVS_REGION_TRANSFORM_CMC42_GFX,
            GN_CMC_VECTOR_CMC42_KEY, GN_CMC_VECTOR_BYTES};
        transforms[1] = (gn_mvs_catalog_region_transform){
            0u, 3u, 6u, GN_MVS_REGION_TRANSFORM_SFIX_GENERATE, 0u,
            GN_CMC_VECTOR_SFIX_BYTES};
        make_region_catalog(&vector_member, placements, 1u,
                            GN_CMC_VECTOR_BYTES, transforms, 2u, bios_members,
                            bios_ptrs, sets, index, &catalog);
        gn_mvs_archive_result chained = normalize_one(&catalog, &vector_entry,
                                                      bios_entries);
        CHECK(chained.status == GN_MVS_ARCHIVE_OK);
        if (chained.status == GN_MVS_ARCHIVE_OK) {
            size_t sprite_size = 0u;
            const uint8_t *sprites = bundle_region(chained.bytes, chained.size,
                                                   6u, &sprite_size);
            CHECK(sprites != NULL && sprite_size == GN_CMC_VECTOR_BYTES);
            if (sprites != NULL)
                CHECK(memcmp(sprites, gn_cmc42_expected,
                             GN_CMC_VECTOR_BYTES) == 0);
            size_t fixed_size = 0u;
            const uint8_t *fixed = bundle_region(chained.bytes, chained.size,
                                                 3u, &fixed_size);
            CHECK(fixed != NULL && fixed_size == REGION_FIXED_BYTES);
            if (fixed != NULL) {
                CHECK(memcmp(fixed, gn_cmc_sfix_expected,
                             GN_CMC_VECTOR_SFIX_BYTES) == 0);
                int remainder_zero = 1;
                for (size_t byte = GN_CMC_VECTOR_SFIX_BYTES;
                     byte < REGION_FIXED_BYTES; ++byte) {
                    if (fixed[byte] != 0u) {
                        remainder_zero = 0;
                        break;
                    }
                }
                CHECK(remainder_zero);
            }
        }
        gn_mvs_archive_result_dispose(&chained);

        /* The CMC scratch is allocated after every other allocation on the
         * success path, so failing exactly the last attempt must publish no
         * bundle. */
        gn_mvs_archive_test_stats_reset();
        gn_mvs_archive_result counted = normalize_one(&catalog, &vector_entry,
                                                      bios_entries);
        CHECK(counted.status == GN_MVS_ARCHIVE_OK);
        gn_mvs_archive_result_dispose(&counted);
        gn_mvs_archive_test_stats counted_stats;
        gn_mvs_archive_test_stats_read(&counted_stats);
        CHECK(counted_stats.allocation_attempts > 0u);
        gn_mvs_archive_test_fail_allocation_after(
            counted_stats.allocation_attempts);
        gn_mvs_archive_result starved = normalize_one(&catalog, &vector_entry,
                                                      bios_entries);
        CHECK(starved.status == GN_MVS_ARCHIVE_MEMORY);
        CHECK(starved.bytes == NULL);
        CHECK(starved.size == 0u);
        gn_mvs_archive_result_dispose(&starved);
        gn_mvs_archive_test_fail_allocation_after(0u);
    }

    /* The transform-unsupported message stays one fixed, input-free string. */
    CHECK(strcmp(gn_mvs_archive_error_message(
                     GN_MVS_ARCHIVE_TRANSFORM_UNSUPPORTED,
                     GN_MVS_ARCHIVE_ROLE_NONE),
                 "media requires an unimplemented load-time transform") == 0);
}

/* 64-bit FNV-1a. The positioned vector is 512 KiB, so its expected output is
 * pinned as one checksum generated by tools/mvs/cmc_reference.py rather than
 * as literal bytes. */
static uint64_t fnv1a64(const uint8_t *bytes, size_t size) {
    uint64_t value = UINT64_C(0xcbf29ce484222325);
    for (size_t index = 0u; index < size; ++index) {
        value ^= bytes[index];
        value *= UINT64_C(0x100000001b3);
    }
    return value;
}

/* The generated vectors are computed by tools/mvs/cmc_reference.py, an
 * independent Python implementation. The module must reproduce them exactly,
 * the mutations must not, and every invalid geometry must fail closed before
 * a byte is written. */
static void check_cmc_vectors(void) {
    static uint8_t cmc42[GN_CMC_VECTOR_BYTES];
    static uint8_t cmc50[GN_CMC_VECTOR_BYTES];
    static uint8_t scratch[GN_CMC_VECTOR_BYTES];
    uint8_t fixed[GN_CMC_VECTOR_SFIX_BYTES];

    memcpy(cmc42, gn_cmc42_input, sizeof(cmc42));
    CHECK(gn_neogeo_cmc42_gfx_decrypt(cmc42, GN_CMC_VECTOR_BYTES,
                                      GN_CMC_VECTOR_CMC42_KEY, scratch) ==
          GN_NEOGEO_CMC_OK);
    CHECK(memcmp(cmc42, gn_cmc42_expected, sizeof(cmc42)) == 0);

    memcpy(cmc50, gn_cmc50_input, sizeof(cmc50));
    CHECK(gn_neogeo_cmc50_gfx_decrypt(cmc50, GN_CMC_VECTOR_BYTES,
                                      GN_CMC_VECTOR_CMC50_KEY, scratch) ==
          GN_NEOGEO_CMC_OK);
    CHECK(memcmp(cmc50, gn_cmc50_expected, sizeof(cmc50)) == 0);

    /* The fixed layer is generated from the decrypted CMC42 tail. */
    CHECK(gn_neogeo_sfix_generate(cmc42, GN_CMC_VECTOR_BYTES, fixed,
                                  GN_CMC_VECTOR_SFIX_BYTES) == 0);
    CHECK(memcmp(fixed, gn_cmc_sfix_expected, sizeof(fixed)) == 0);

    /* Mutation: the CMC50 tables applied to the CMC42 input differ. */
    memcpy(cmc42, gn_cmc42_input, sizeof(cmc42));
    CHECK(gn_neogeo_cmc50_gfx_decrypt(cmc42, GN_CMC_VECTOR_BYTES,
                                      GN_CMC_VECTOR_CMC42_KEY, scratch) ==
          GN_NEOGEO_CMC_OK);
    CHECK(memcmp(cmc42, gn_cmc42_expected, sizeof(cmc42)) != 0);

    /* Mutation: sfix applied before the decrypt differs. */
    CHECK(gn_neogeo_sfix_generate(gn_cmc42_input, GN_CMC_VECTOR_BYTES, fixed,
                                  GN_CMC_VECTOR_SFIX_BYTES) == 0);
    CHECK(memcmp(fixed, gn_cmc_sfix_expected, sizeof(fixed)) != 0);

    /* The positioned vector: a 512 KiB input generated from the documented
     * formula. Its word index reaches 0x1ffff, so the data-pass index spans
     * 0-255 and the (rpos >> 16) invert term takes both values, which the
     * 4096-byte vectors above cannot reach. The expectation is the
     * independent Python checksum; the wrong-key control proves the address
     * permutation contributes to it. */
    {
        static uint8_t positioned[GN_CMC_POSITIONED_BYTES];
        static uint8_t positioned_scratch[GN_CMC_POSITIONED_BYTES];
        for (size_t index = 0u; index < GN_CMC_POSITIONED_BYTES; ++index) {
            positioned[index] =
                (uint8_t)((index * GN_CMC_POSITIONED_STRIDE +
                           GN_CMC_POSITIONED_OFFSET) & 0xffu);
        }
        CHECK(gn_neogeo_cmc42_gfx_decrypt(positioned, GN_CMC_POSITIONED_BYTES,
                                          GN_CMC_POSITIONED_KEY,
                                          positioned_scratch) ==
              GN_NEOGEO_CMC_OK);
        CHECK(fnv1a64(positioned, GN_CMC_POSITIONED_BYTES) ==
              GN_CMC_POSITIONED_FNV1A64);
        for (size_t index = 0u; index < GN_CMC_POSITIONED_BYTES; ++index) {
            positioned[index] =
                (uint8_t)((index * GN_CMC_POSITIONED_STRIDE +
                           GN_CMC_POSITIONED_OFFSET) & 0xffu);
        }
        CHECK(gn_neogeo_cmc42_gfx_decrypt(
                  positioned, GN_CMC_POSITIONED_BYTES,
                  (uint8_t)(GN_CMC_POSITIONED_KEY ^ 1u),
                  positioned_scratch) == GN_NEOGEO_CMC_OK);
        CHECK(fnv1a64(positioned, GN_CMC_POSITIONED_BYTES) !=
              GN_CMC_POSITIONED_FNV1A64);
    }

    /* Geometry controls fail closed before any buffer is written. */
    {
        static uint8_t region[64];
        static uint8_t guard[64];
        memset(region, 0xa5, sizeof(region));
        memset(guard, 0xa5, sizeof(guard));
        CHECK(gn_neogeo_cmc42_gfx_decrypt(NULL, 64u, 0u, guard) ==
              GN_NEOGEO_CMC_INVALID);
        CHECK(gn_neogeo_cmc42_gfx_decrypt(region, 64u, 0u, NULL) ==
              GN_NEOGEO_CMC_INVALID);
        CHECK(gn_neogeo_cmc42_gfx_decrypt(region, 0u, 0u, guard) ==
              GN_NEOGEO_CMC_INVALID);
        CHECK(gn_neogeo_cmc42_gfx_decrypt(region, 62u, 0u, guard) ==
              GN_NEOGEO_CMC_INVALID);
        CHECK(gn_neogeo_cmc42_gfx_decrypt(region, 12u, 0u, guard) ==
              GN_NEOGEO_CMC_INVALID);
        CHECK(gn_neogeo_cmc50_gfx_decrypt(region, UINT32_C(0x3000000), 0u,
                                          guard) ==
              GN_NEOGEO_CMC_UNSUPPORTED_SIZE);
        CHECK(gn_neogeo_cmc50_gfx_decrypt(region, UINT32_C(0x6000000), 0u,
                                          guard) ==
              GN_NEOGEO_CMC_UNSUPPORTED_SIZE);
        int untouched = 1;
        for (size_t byte = 0u; byte < sizeof(region); ++byte) {
            if (region[byte] != 0xa5u || guard[byte] != 0xa5u)
                untouched = 0;
        }
        CHECK(untouched);
    }
}
#endif

#if !defined(MVS_IMPORT_TEST_IDENTITIES)
static void expect_loader_rejection(const uint8_t *bytes, size_t size,
                                    const char *label) {
    gn_mvs_catalog_file *file = NULL;
    const gn_mvs_archive_status status =
        gn_mvs_set_catalog_file_load(bytes, size, &file);
    if (status != GN_MVS_ARCHIVE_MALFORMED) {
        (void)fprintf(stderr, "FAIL loader rejection %s: status %d\n", label,
                      (int)status);
        ++failures;
    }
    gn_mvs_set_catalog_file_dispose(file);
}

static void expect_loader_acceptance(const uint8_t *bytes, size_t size,
                                     const char *label) {
    gn_mvs_catalog_file *file = NULL;
    const gn_mvs_archive_status status =
        gn_mvs_set_catalog_file_load(bytes, size, &file);
    if (status != GN_MVS_ARCHIVE_OK) {
        (void)fprintf(stderr, "FAIL loader acceptance %s: status %d\n", label,
                      (int)status);
        ++failures;
    }
    gn_mvs_set_catalog_file_dispose(file);
}

/* A v3 catalog places its region-transform records after the fill section and
 * before the string blob. */
static size_t v3_region_offset(const uint8_t *bytes) {
    const size_t set_count = get32le(bytes + 14u);
    const size_t member_count = get32le(bytes + 18u);
    const size_t index_count = get32le(bytes + 22u);
    const size_t placement_count = get32le(bytes + 64u);
    const size_t fill_count = get32le(bytes + 68u);
    return 76u + set_count * 44u + member_count * 44u + index_count * 12u +
           placement_count * 18u + fill_count * 12u;
}

static void put_region_record(uint8_t *p, uint16_t set_index, uint8_t role,
                              uint8_t source_role, uint8_t transform,
                              uint8_t key, uint16_t flags, uint32_t size) {
    put16le(p, set_index);
    p[2] = role;
    p[3] = source_role;
    p[4] = transform;
    p[5] = key;
    put16le(p + 6u, flags);
    put32le(p + 8u, size);
}

/* Insert a region-transform section into a valid v3 catalog and rebind the
 * body digest, so each mutation starts from an otherwise loadable descriptor.
 * The inserted records precede the catalog's own declared records. */
static uint8_t *v3_insert_region_records(const uint8_t *bytes, size_t size,
                                         const uint8_t *records,
                                         size_t record_count,
                                         size_t *out_size) {
    const size_t offset = v3_region_offset(bytes);
    const size_t added = record_count * 12u;
    const size_t existing = get32le(bytes + 72u);
    uint8_t *copy = (uint8_t *)malloc(size + added);
    if (copy == NULL) return NULL;
    memcpy(copy, bytes, offset);
    memcpy(copy + offset, records, added);
    memcpy(copy + offset + added, bytes + offset, size - offset);
    put32le(copy + 72u, (uint32_t)(existing + record_count));
    refresh_body_digest(copy, size + added, 76u);
    *out_size = size + added;
    return copy;
}

/* Append region-transform records after the catalog's own declared records,
 * keeping the ascending set-index order the loader requires. */
static uint8_t *v3_append_region_records(const uint8_t *bytes, size_t size,
                                         const uint8_t *records,
                                         size_t record_count,
                                         size_t *out_size) {
    const size_t offset = v3_region_offset(bytes);
    const size_t existing = get32le(bytes + 72u);
    const size_t added = record_count * 12u;
    const size_t insert = offset + existing * 12u;
    uint8_t *copy = (uint8_t *)malloc(size + added);
    if (copy == NULL) return NULL;
    memcpy(copy, bytes, insert);
    memcpy(copy + insert, records, added);
    memcpy(copy + insert + added, bytes + insert, size - insert);
    put32le(copy + 72u, (uint32_t)(existing + record_count));
    refresh_body_digest(copy, size + added, 76u);
    *out_size = size + added;
    return copy;
}

static void check_loader(const char *path) {
    size_t size = 0u;
    uint8_t *bytes = read_file(path, &size);
    CHECK(bytes != NULL);
    if (bytes == NULL) return;
    const uint16_t version = get16le(bytes + 6u);
    gn_mvs_catalog_file *file = NULL;
    CHECK(gn_mvs_set_catalog_file_load(bytes, size, &file) == GN_MVS_ARCHIVE_OK);
    const gn_mvs_set_catalog *catalog = gn_mvs_set_catalog_file_view(file);
    CHECK(catalog != NULL);
    if (catalog != NULL) {
        CHECK(catalog->bios_count == 3u);
        CHECK(catalog->probe_budget == 256u);
        if (version == 1u) {
            CHECK(catalog->set_count == 6u);
            CHECK(catalog->bios_first_member == 59u);
            CHECK(catalog->index_count == 62u);
            CHECK(strcmp(catalog->sets[2].set_id, "lresort") == 0);
            CHECK(strcmp(catalog->sets[0].set_id, "mslugx") == 0);
            CHECK(catalog->sets[2].member_count == 9u);
        } else if (version == 2u) {
            CHECK(catalog->set_count == 21u);
            CHECK(catalog->bios_first_member == 241u);
            CHECK(catalog->index_count == 244u);
            CHECK(catalog->sets[20].profile == GN_MVS_CATALOG_PROFILE_SHARED);
            CHECK(catalog->sets[5].placement_count == 190u);
            CHECK(catalog->sets[5].placements != NULL);
            CHECK(catalog->sets[5].fill_count == 4u);
            CHECK(catalog->sets[5].fills != NULL);
            /* A v2 catalog carries no region transforms. */
            CHECK(catalog->sets[0].region_transforms == NULL);
            CHECK(catalog->sets[0].region_transform_count == 0u);
        } else {
            CHECK(version == 3u);
            CHECK(catalog->set_count == 21u);
            CHECK(catalog->bios_first_member == 241u);
            CHECK(catalog->index_count == 244u);
            CHECK(catalog->sets[20].profile == GN_MVS_CATALOG_PROFILE_SHARED);
            CHECK(catalog->sets[5].placement_count == 190u);
            CHECK(catalog->sets[5].fill_count == 4u);
            /* Sengoku 3 is the first declared protected board; the four
             * deferred boards declare their recognized-unimplemented
             * transforms. Every record loads through the same generic path. */
            static const char *const declared[] = {
                "sengoku3", "kof98", "garou", "mslug3", "kof2002"};
            static const size_t declared_counts[] = {2u, 1u, 3u, 3u, 3u};
            size_t sengoku = catalog->set_count;
            for (size_t set = 0u; set < catalog->set_count; ++set) {
                if (strcmp(catalog->sets[set].set_id, "sengoku3") == 0) {
                    sengoku = set;
                }
            }
            CHECK(sengoku < catalog->set_count);
            for (size_t set = 0u; set < catalog->set_count; ++set) {
                size_t expected = 0u;
                for (size_t entry = 0u;
                     entry < sizeof(declared) / sizeof(declared[0]); ++entry) {
                    if (strcmp(catalog->sets[set].set_id, declared[entry]) == 0) {
                        expected = declared_counts[entry];
                    }
                }
                CHECK(catalog->sets[set].region_transform_count == expected);
                CHECK((catalog->sets[set].region_transforms == NULL) ==
                      (expected == 0u));
            }
            if (sengoku < catalog->set_count &&
                catalog->sets[sengoku].region_transforms != NULL) {
                const gn_mvs_catalog_region_transform *record =
                    catalog->sets[sengoku].region_transforms;
                CHECK(record[0].role == 6u);
                CHECK(record[0].source_role == 6u);
                CHECK(record[0].transform == GN_MVS_REGION_TRANSFORM_CMC42_GFX);
                CHECK(record[0].key == 254u);
                CHECK(record[0].size == 0x2000000u);
                CHECK(record[1].role == 3u);
                CHECK(record[1].source_role == 6u);
                CHECK(record[1].transform == GN_MVS_REGION_TRANSFORM_SFIX_GENERATE);
                CHECK(record[1].key == 0u);
                CHECK(record[1].size == 0x20000u);
            }
        }
    }
    gn_mvs_set_catalog_file_dispose(file);

    uint8_t *copy = (uint8_t *)malloc(size);
    CHECK(copy != NULL);
    if (copy == NULL) { free(bytes); return; }
    const size_t header_bytes = version == 3u ? 76u
                                 : version == 2u ? 72u
                                                 : 64u;

#define MUTATE(label, statement, refresh)                                      \
    do {                                                                       \
        memcpy(copy, bytes, size);                                             \
        statement;                                                             \
        if (refresh) refresh_body_digest(copy, size, header_bytes);            \
        expect_loader_rejection(copy, size, label);                            \
    } while (0)

    if (version == 1u) {
        const size_t set_records = 64u;
        const size_t member_records = set_records + 6u * 44u;
        const size_t index_records = member_records + 62u * 44u;

        MUTATE("magic", copy[0] ^= 0x01u, 0);
        MUTATE("version", put16le(copy + 6u, 3u), 0);
        MUTATE("flags", put16le(copy + 8u, 1u), 0);
        MUTATE("header", put32le(copy + 10u, 63u), 0);
        MUTATE("set-count-zero", put32le(copy + 14u, 0u), 0);
        MUTATE("set-count-over", put32le(copy + 14u, 513u), 0);
        MUTATE("member-count-zero", put32le(copy + 18u, 0u), 0);
        MUTATE("member-count-over", put32le(copy + 18u, 8193u), 0);
        MUTATE("index-count", put32le(copy + 22u, 61u), 0);
        MUTATE("string-zero", put32le(copy + 26u, 0u), 0);
        MUTATE("string-over", put32le(copy + 26u, 262145u), 0);
        MUTATE("probe-zero", put16le(copy + 30u, 0u), 0);
        MUTATE("body-digest", copy[64] ^= 0x01u, 0);
        MUTATE("set-id-overflow", put16le(copy + set_records, 0xffffu), 1);
        /* WR-03: a game set with an absent role 2-6 cannot produce a loadable
         * bundle, so the loader must reject the catalog. */
        MUTATE("set-region-zero",
               put32le(copy + set_records + 8u + 4u, 0u), 1);
        MUTATE("member-name-overflow",
               put16le(copy + member_records, 0xffffu), 1);
        MUTATE("member-destination",
               put32le(copy + member_records + 36u, 0xffffffffu), 1);
        MUTATE("member-role", copy[member_records + 32u] = 0u, 1);
        MUTATE("member-transform", copy[member_records + 33u] = 4u, 1);
        MUTATE("member-set-index",
               put16le(copy + member_records + 34u, 1u), 1);
        MUTATE("index-flags", put16le(copy + index_records + 10u, 1u), 1);
        MUTATE("index-duplicate",
               put16le(copy + index_records + 12u + 8u,
                       get16le(copy + index_records + 8u)), 1);
        MUTATE("index-unsorted", {
            uint8_t saved[12];
            memcpy(saved, copy + index_records, sizeof(saved));
            memcpy(copy + index_records, copy + index_records + 12u,
                   sizeof(saved));
            memcpy(copy + index_records + 12u, saved, sizeof(saved));
        }, 1);
        /* The last row carries the largest size, so a size or CRC change keeps
         * the sorted order and is rejected only by the member cross-check. */
        MUTATE("index-size-mismatch",
               put32le(copy + index_records + 61u * 12u,
                       get32le(copy + index_records + 61u * 12u) + 1u), 1);
        MUTATE("index-crc-mismatch",
               put32le(copy + index_records + 61u * 12u + 4u,
                       get32le(copy + index_records + 61u * 12u + 4u) ^ 1u), 1);
        MUTATE("set-id-duplicate",
               memcpy(copy + set_records + 2u * 44u,
                      copy + set_records + 1u * 44u, 4u), 1);
        MUTATE("shared-not-last", {
            uint8_t saved[44];
            memcpy(saved, copy + set_records + 4u * 44u, sizeof(saved));
            memcpy(copy + set_records + 4u * 44u,
                   copy + set_records + 5u * 44u, sizeof(saved));
            memcpy(copy + set_records + 5u * 44u, saved, sizeof(saved));
        }, 1);
    } else if (version == 2u) {
        const size_t set_count = get32le(bytes + 14u);
        const size_t member_count = get32le(bytes + 18u);
        const size_t index_count = get32le(bytes + 22u);
        const size_t placement_count = get32le(bytes + 64u);
        const size_t fill_count = get32le(bytes + 68u);
        const size_t set_records = header_bytes;
        const size_t member_records = set_records + set_count * 44u;
        const size_t index_records = member_records + member_count * 44u;
        const size_t placement_records = index_records + index_count * 12u;
        const size_t fill_records =
            placement_records + placement_count * 18u;
        CHECK(placement_count > 0u && fill_count > 0u);

        MUTATE("v2-version", put16le(copy + 6u, 3u), 0);
        MUTATE("v2-header", put32le(copy + 10u, 64u), 0);
        MUTATE("v2-placement-count",
               put32le(copy + 64u, (uint32_t)(placement_count + 1u)), 0);
        MUTATE("v2-fill-count",
               put32le(copy + 68u, (uint32_t)(fill_count + 1u)), 0);
        MUTATE("v2-body-digest", copy[header_bytes] ^= 0x01u, 0);
        MUTATE("v2-placement-member",
               put16le(copy + placement_records, 0xffffu), 1);
        MUTATE("v2-placement-source",
               put32le(copy + placement_records + 2u, 0xffffffffu), 1);
        MUTATE("v2-placement-size-zero",
               put32le(copy + placement_records + 6u, 0u), 1);
        MUTATE("v2-placement-destination",
               put32le(copy + placement_records + 10u, 0xffffffffu), 1);
        MUTATE("v2-placement-transform",
               copy[placement_records + 14u] = 0xffu, 1);
        MUTATE("v2-member-transform-unknown",
               copy[member_records + 33u] = 10u, 1);
        /* WR-03: an absent role 2-6 on a game set is rejected at load. */
        MUTATE("v2-set-region-zero",
               put32le(copy + set_records + 8u + 4u, 0u), 1);
        /* A recognized-but-unimplemented id stays loadable: the loader only
         * requires a named table entry, and the importer reports exit 15. */
        {
            size_t even_placement = placement_count;
            for (size_t index = 0u; index < placement_count; ++index) {
                if (copy[placement_records + index * 18u + 14u] == 2u) {
                    even_placement = index;
                    break;
                }
            }
            CHECK(even_placement < placement_count);
            if (even_placement < placement_count) {
                memcpy(copy, bytes, size);
                copy[placement_records + even_placement * 18u + 14u] = 5u;
                refresh_body_digest(copy, size, header_bytes);
                expect_loader_acceptance(copy, size,
                                         "v2-placement-transform-unimplemented");
            }
        }
        MUTATE("v2-fill-set-index",
               put16le(copy + fill_records, 0xffffu), 1);
        MUTATE("v2-fill-role", copy[fill_records + 2u] = 9u, 1);
        MUTATE("v2-fill-size",
               put32le(copy + fill_records + 4u, 0xffffffffu), 1);
        MUTATE("v2-fill-value", copy[fill_records + 8u] = 1u, 1);
    } else if (version == 3u) {
        const size_t shared_index = 20u;
        uint8_t record[12];
        size_t valid_size = 0u;
        put_region_record(record, 0u, 3u, 6u,
                          (uint8_t)GN_MVS_REGION_TRANSFORM_SFIX_GENERATE, 0u, 0u,
                          0x20000u);
        uint8_t *valid = v3_insert_region_records(bytes, size, record, 1u,
                                                  &valid_size);
        CHECK(valid != NULL);
        if (valid == NULL) { free(copy); free(bytes); return; }
        /* The valid record is exposed through the file view; the real
         * Sengoku 3 declaration keeps its two records and every other set
         * keeps a null region array. */
        {
            gn_mvs_catalog_file *loaded = NULL;
            CHECK(gn_mvs_set_catalog_file_load(valid, valid_size, &loaded) ==
                  GN_MVS_ARCHIVE_OK);
            const gn_mvs_set_catalog *view =
                gn_mvs_set_catalog_file_view(loaded);
            CHECK(view != NULL);
            if (view != NULL) {
                CHECK(view->sets[0].region_transform_count == 1u);
                CHECK(view->sets[0].region_transforms != NULL);
                if (view->sets[0].region_transforms != NULL) {
                    CHECK(view->sets[0].region_transforms[0].role == 3u);
                    CHECK(view->sets[0].region_transforms[0].source_role == 6u);
                    CHECK(view->sets[0].region_transforms[0].transform ==
                          GN_MVS_REGION_TRANSFORM_SFIX_GENERATE);
                    CHECK(view->sets[0].region_transforms[0].key == 0u);
                    CHECK(view->sets[0].region_transforms[0].size == 0x20000u);
                }
                size_t sengoku = view->set_count;
                for (size_t set = 0u; set < view->set_count; ++set) {
                    if (strcmp(view->sets[set].set_id, "sengoku3") == 0) {
                        sengoku = set;
                    }
                }
                CHECK(sengoku < view->set_count);
                static const char *const declared[] = {
                    "sengoku3", "kof98", "garou", "mslug3", "kof2002"};
                static const size_t declared_counts[] = {2u, 1u, 3u, 3u, 3u};
                for (size_t set = 1u; set < view->set_count; ++set) {
                    size_t expected = 0u;
                    for (size_t entry = 0u;
                         entry < sizeof(declared) / sizeof(declared[0]);
                         ++entry) {
                        if (strcmp(view->sets[set].set_id, declared[entry]) == 0) {
                            expected = declared_counts[entry];
                        }
                    }
                    CHECK(view->sets[set].region_transform_count == expected);
                    CHECK((view->sets[set].region_transforms == NULL) ==
                          (expected == 0u));
                }
            }
            gn_mvs_set_catalog_file_dispose(loaded);
        }
        uint8_t *v3_copy = (uint8_t *)malloc(valid_size);
        CHECK(v3_copy != NULL);
        if (v3_copy != NULL) {
            const size_t region_pos = v3_region_offset(valid);
            /* A wrong v3 header size, an extra count without bytes, and a
             * changed body byte are rejected before any record is read. */
            memcpy(v3_copy, valid, valid_size);
            put32le(v3_copy + 10u, 72u);
            expect_loader_rejection(v3_copy, valid_size, "v3-header");
            memcpy(v3_copy, valid, valid_size);
            put32le(v3_copy + 72u, 2u);
            expect_loader_rejection(v3_copy, valid_size, "v3-body-length");
            memcpy(v3_copy, valid, valid_size);
            v3_copy[76] ^= 0x01u;
            expect_loader_rejection(v3_copy, valid_size, "v3-digest");

#define V3_MUTATE(label, statement)                                            \
    do {                                                                       \
        memcpy(v3_copy, valid, valid_size);                                    \
        statement;                                                             \
        refresh_body_digest(v3_copy, valid_size, 76u);                         \
        expect_loader_rejection(v3_copy, valid_size, label);                   \
    } while (0)

            V3_MUTATE("v3-set-index",
                      put16le(v3_copy + region_pos, 0xffffu));
            V3_MUTATE("v3-role-zero", v3_copy[region_pos + 2u] = 0u);
            V3_MUTATE("v3-role-nine", v3_copy[region_pos + 2u] = 9u);
            V3_MUTATE("v3-source-absent",
                      put_region_record(v3_copy + region_pos,
                                        (uint16_t)shared_index, 1u, 2u,
                                        (uint8_t)GN_MVS_REGION_TRANSFORM_SFIX_GENERATE,
                                        0u, 0u, 0x20000u));
            V3_MUTATE("v3-target-absent",
                      put_region_record(v3_copy + region_pos,
                                        (uint16_t)shared_index, 2u, 1u,
                                        (uint8_t)GN_MVS_REGION_TRANSFORM_SFIX_GENERATE,
                                        0u, 0u, 0x20000u));
            V3_MUTATE("v3-transform-unknown", v3_copy[region_pos + 4u] = 8u);
            V3_MUTATE("v3-flags",
                      put16le(v3_copy + region_pos + 6u, 1u));
            V3_MUTATE("v3-key", v3_copy[region_pos + 5u] = 1u);
            V3_MUTATE("v3-size-zero",
                      put32le(v3_copy + region_pos + 8u, 0u));
            V3_MUTATE("v3-size-over",
                      put32le(v3_copy + region_pos + 8u, 0x40000u));
            V3_MUTATE("v3-sfix-multiple",
                      put32le(v3_copy + region_pos + 8u, 0x10010u));
            V3_MUTATE("v3-sfix-same-role",
                      put_region_record(v3_copy + region_pos, 0u, 3u, 3u,
                                        (uint8_t)GN_MVS_REGION_TRANSFORM_SFIX_GENERATE,
                                        0u, 0u, 0x20000u));
            V3_MUTATE("v3-cmc-size",
                      put_region_record(v3_copy + region_pos, 0u, 3u, 3u,
                                        (uint8_t)GN_MVS_REGION_TRANSFORM_CMC42_GFX,
                                        0u, 0u, 0x10000u));
            V3_MUTATE("v3-cmc-special",
                      put_region_record(v3_copy + region_pos, 0u, 6u, 6u,
                                        (uint8_t)GN_MVS_REGION_TRANSFORM_CMC42_GFX,
                                        0u, 0u, 0x3000000u));
#undef V3_MUTATE
            free(v3_copy);
        }
        /* A CMC record whose size is the target region with a power-of-two word
         * count is accepted, and its key byte is permitted. */
        put_region_record(record, 0u, 3u, 3u,
                          (uint8_t)GN_MVS_REGION_TRANSFORM_CMC42_GFX, 0x5au, 0u,
                          0x20000u);
        {
            size_t cmc_size = 0u;
            uint8_t *cmc = v3_insert_region_records(bytes, size, record, 1u,
                                                    &cmc_size);
            CHECK(cmc != NULL);
            if (cmc != NULL) {
                expect_loader_acceptance(cmc, cmc_size, "v3-cmc-key");
                free(cmc);
            }
        }
        /* A 2-byte CMC target is rejected at load, matching the module's
         * longword geometry, instead of loading and failing at import. The
         * shared set has no member or fill writer for role 3, so its region can
         * be shrunk to the descriptor size without a second rejection masking
         * the predicate. */
        {
            uint8_t cmc_short[12];
            put_region_record(cmc_short, (uint16_t)shared_index, 3u, 3u,
                              (uint8_t)GN_MVS_REGION_TRANSFORM_CMC42_GFX, 0u,
                              0u, 2u);
            size_t short_size = 0u;
            uint8_t *short_catalog = v3_append_region_records(
                bytes, size, cmc_short, 1u, &short_size);
            CHECK(short_catalog != NULL);
            if (short_catalog != NULL) {
                put32le(short_catalog + 76u + shared_index * 44u + 8u + 2u * 4u,
                        2u);
                refresh_body_digest(short_catalog, short_size, 76u);
                expect_loader_rejection(short_catalog, short_size,
                                        "v3-cmc-two-byte");
                free(short_catalog);
            }
        }
        /* A repeated target role within one set is rejected. */
        {
            uint8_t records[24];
            put_region_record(records, 0u, 3u, 6u,
                              (uint8_t)GN_MVS_REGION_TRANSFORM_SFIX_GENERATE, 0u,
                              0u, 0x20000u);
            put_region_record(records + 12u, 0u, 3u, 6u,
                              (uint8_t)GN_MVS_REGION_TRANSFORM_SFIX_GENERATE, 0u,
                              0u, 0x20000u);
            size_t duplicate_size = 0u;
            uint8_t *duplicate = v3_insert_region_records(bytes, size, records,
                                                          2u, &duplicate_size);
            CHECK(duplicate != NULL);
            if (duplicate != NULL) {
                expect_loader_rejection(duplicate, duplicate_size,
                                        "v3-duplicate-role");
                free(duplicate);
            }
        }
        free(valid);
    }
#undef MUTATE

    expect_loader_rejection(bytes, size - 1u, "truncated");
    free(copy);
    free(bytes);
}

static void check_index_and_probe(void) {
    enum { GAME_COUNT = 307, PAYLOAD = 0x1000, BIOS_PAYLOAD = 0x20000 };
    static const char *game_names[GAME_COUNT];
    static char game_name_storage[GAME_COUNT][16];
    static uint8_t game_payloads[GAME_COUNT][PAYLOAD];
    static char game_sha1[GAME_COUNT][41];
    static char game_set_ids[GAME_COUNT][16];
    static gn_mvs_catalog_member game_members[GAME_COUNT];
    static gn_mvs_catalog_set sets[GAME_COUNT + 1];
    static gn_mvs_catalog_index index[GAME_COUNT + 3];
    static uint8_t bios_payloads[3][BIOS_PAYLOAD];
    static char bios_sha1[3][41];
    static const char *bios_names[3] = {"sp-s2.sp1", "sm1.sm1", "000-lo.lo"};
    static const uint32_t bios_roles[3] = {1u, 7u, 8u};
    static const uint32_t bios_transforms[3] = {1u, 0u, 0u};
    gn_mvs_catalog_member bios_members[3];
    const gn_mvs_catalog_member *bios_ptrs[3];
    gn_mvs_set_catalog catalog;

    for (size_t index_value = 0u; index_value < GAME_COUNT; ++index_value) {
        (void)snprintf(game_name_storage[index_value],
                       sizeof(game_name_storage[index_value]), "g%zu",
                       index_value);
        game_names[index_value] = game_name_storage[index_value];
        fill_payload(game_payloads[index_value], PAYLOAD,
                     (uint32_t)(index_value + 1u));
        sha1_of(game_payloads[index_value], PAYLOAD,
                game_sha1[index_value]);
        game_members[index_value] = (gn_mvs_catalog_member){
            game_names[index_value], PAYLOAD, 2u, 0u, 0u,
            crc_of(game_payloads[index_value], PAYLOAD),
            game_sha1[index_value]};
        (void)snprintf(game_set_ids[index_value],
                       sizeof(game_set_ids[index_value]), "s%zu",
                       index_value);
        sets[index_value] = (gn_mvs_catalog_set){
            game_set_ids[index_value], GN_MVS_CATALOG_PROFILE_GENERIC, 1u,
            (uint16_t)index_value, &game_members[index_value],
            {0x20000u, PAYLOAD, 0u, 0u, 0u, 0u, 0x20000u, 0x20000u},
            NULL, 0u, NULL, 0u, NULL, 0u};
        index[index_value] = (gn_mvs_catalog_index){
            PAYLOAD, game_members[index_value].crc,
            (uint16_t)index_value, 0u};
    }
    for (size_t index_value = 0u; index_value < 3u; ++index_value) {
        fill_payload(bios_payloads[index_value], BIOS_PAYLOAD,
                     0xa1u + (uint32_t)index_value);
        sha1_of(bios_payloads[index_value], BIOS_PAYLOAD,
                bios_sha1[index_value]);
        bios_members[index_value] = (gn_mvs_catalog_member){
            bios_names[index_value], BIOS_PAYLOAD, bios_roles[index_value], 0u,
            bios_transforms[index_value],
            crc_of(bios_payloads[index_value], BIOS_PAYLOAD),
            bios_sha1[index_value]};
        index[GAME_COUNT + index_value] = (gn_mvs_catalog_index){
            BIOS_PAYLOAD, bios_members[index_value].crc,
            (uint16_t)(GAME_COUNT + index_value), 0u};
        bios_ptrs[index_value] = &bios_members[index_value];
    }
    sets[GAME_COUNT] = (gn_mvs_catalog_set){
        "shared", GN_MVS_CATALOG_PROFILE_SHARED, 3u, (uint16_t)GAME_COUNT,
        bios_members, {0x20000u, 0u, 0u, 0u, 0u, 0u, 0x20000u, 0x20000u},
        NULL, 0u, NULL, 0u, NULL, 0u};
    for (size_t left = 0u; left < GAME_COUNT + 3u; ++left) {
        for (size_t right = left + 1u; right < GAME_COUNT + 3u; ++right) {
            gn_mvs_catalog_index *a = &index[left];
            gn_mvs_catalog_index *b = &index[right];
            const int ordered =
                a->size < b->size ||
                (a->size == b->size &&
                 (a->crc32 < b->crc32 ||
                  (a->crc32 == b->crc32 &&
                   a->member_index < b->member_index)));
            if (!ordered) {
                const gn_mvs_catalog_index saved = *a;
                *a = *b;
                *b = saved;
            }
        }
    }
    catalog = (gn_mvs_set_catalog){
        sets, GAME_COUNT + 1u, bios_ptrs, 3u, (uint16_t)GAME_COUNT,
        index, GAME_COUNT + 3u, 256u};

    zip_member game_entry = {game_names[GAME_COUNT - 1u],
                             game_payloads[GAME_COUNT - 1u], PAYLOAD};
    zip_member bios_entries[3] = {
        {bios_names[0], bios_payloads[0], BIOS_PAYLOAD},
        {bios_names[1], bios_payloads[1], BIOS_PAYLOAD},
        {bios_names[2], bios_payloads[2], BIOS_PAYLOAD}};
    size_t game_size = 0u, bios_size = 0u;
    uint8_t *game = build_zip(&game_entry, 1u, &game_size);
    uint8_t *bios_zip = build_zip(bios_entries, 3u, &bios_size);
    CHECK(game != NULL && bios_zip != NULL);
    if (game != NULL && bios_zip != NULL) {
        const gn_mvs_archive_input input = {
            GN_MVS_ARCHIVE_SELECTED, game, game_size, bios_zip, bios_size};
        gn_mvs_archive_result result =
            gn_mvs_archive_normalize_with_catalog(&input, &catalog);
        CHECK(result.status == GN_MVS_ARCHIVE_OK);
        CHECK(result.size > 0u);
        gn_mvs_archive_result_dispose(&result);
    }
    free(game);
    free(bios_zip);

    /* Probe budget: the BIOS pass charges three probes; the game lookup adds
     * one probe per alias. 253 aliases + 3 = 256 passes the budget but leaves
     * the set incomplete; 254 aliases + 3 = 257 trips the distinct status. */
    for (size_t alias_count = 253u; alias_count <= 254u; ++alias_count) {
        static gn_mvs_catalog_member aliases[254];
        static gn_mvs_catalog_index alias_index[257];
        static gn_mvs_catalog_set probe_sets[2];
        static uint8_t alias_payload[PAYLOAD];
        static const char alias_sha1[] =
            "0000000000000000000000000000000000000000";
        fill_payload(alias_payload, PAYLOAD, 0x5au);
        const uint32_t alias_crc = crc_of(alias_payload, PAYLOAD);
        for (size_t alias = 0u; alias < alias_count; ++alias) {
            aliases[alias] = (gn_mvs_catalog_member){
                "alias", PAYLOAD, 2u, 0u, 0u, alias_crc, alias_sha1};
            alias_index[alias] = (gn_mvs_catalog_index){
                PAYLOAD, alias_crc, (uint16_t)alias, 0u};
        }
        for (size_t index_value = 0u; index_value < 3u; ++index_value) {
            alias_index[alias_count + index_value] = (gn_mvs_catalog_index){
                BIOS_PAYLOAD, bios_members[index_value].crc,
                (uint16_t)(alias_count + index_value), 0u};
        }
        probe_sets[0] = (gn_mvs_catalog_set){
            "probe", GN_MVS_CATALOG_PROFILE_GENERIC, (uint16_t)alias_count,
            0u, aliases,
            {0x20000u, PAYLOAD, 0u, 0u, 0u, 0u, 0x20000u, 0x20000u},
            NULL, 0u, NULL, 0u, NULL, 0u};
        probe_sets[1] = (gn_mvs_catalog_set){
            "shared", GN_MVS_CATALOG_PROFILE_SHARED, 3u, (uint16_t)alias_count,
            bios_members,
            {0x20000u, 0u, 0u, 0u, 0u, 0u, 0x20000u, 0x20000u},
            NULL, 0u, NULL, 0u, NULL, 0u};
        for (size_t left = 0u; left < alias_count + 3u; ++left) {
            for (size_t right = left + 1u; right < alias_count + 3u; ++right) {
                gn_mvs_catalog_index *a = &alias_index[left];
                gn_mvs_catalog_index *b = &alias_index[right];
                const int ordered =
                    a->size < b->size ||
                    (a->size == b->size &&
                     (a->crc32 < b->crc32 ||
                      (a->crc32 == b->crc32 &&
                       a->member_index < b->member_index)));
                if (!ordered) {
                    const gn_mvs_catalog_index saved = *a;
                    *a = *b;
                    *b = saved;
                }
            }
        }
        gn_mvs_set_catalog probe_catalog = {
            probe_sets, 2u, bios_ptrs, 3u, (uint16_t)alias_count,
            alias_index, alias_count + 3u, 256u};
        zip_member probe_entry = {"alias", alias_payload, PAYLOAD};
        size_t probe_game_size = 0u, probe_bios_size = 0u;
        uint8_t *probe_game = build_zip(&probe_entry, 1u, &probe_game_size);
        uint8_t *probe_bios = build_zip(bios_entries, 3u, &probe_bios_size);
        CHECK(probe_game != NULL && probe_bios != NULL);
        if (probe_game != NULL && probe_bios != NULL) {
            const gn_mvs_archive_input probe_input = {
                GN_MVS_ARCHIVE_SELECTED, probe_game, probe_game_size,
                probe_bios, probe_bios_size};
            gn_mvs_archive_result probe_result =
                gn_mvs_archive_normalize_with_catalog(&probe_input,
                                                      &probe_catalog);
            const gn_mvs_archive_status expected =
                alias_count == 253u ? GN_MVS_ARCHIVE_UNSUPPORTED_SET
                                    : GN_MVS_ARCHIVE_PROBE_BUDGET;
            if (probe_result.status != expected) {
                (void)fprintf(stderr,
                              "FAIL probe budget aliases=%zu: status %d\n",
                              alias_count, (int)probe_result.status);
                ++failures;
            }
            gn_mvs_archive_result_dispose(&probe_result);
        }
        free(probe_game);
        free(probe_bios);
    }
}
#endif

int main(int argc, char **argv) {
    if (argc >= 2 && strcmp(argv[1], "--contract") == 0) {
#if defined(MVS_IMPORT_TEST_IDENTITIES)
        check_builtin_catalog();
        check_transforms();
        check_contract();
        check_placements();
        check_word32_swap();
#else
        (void)fprintf(stderr, "contract mode requires the identity seam\n");
        return 2;
#endif
    } else if (argc >= 3 && strcmp(argv[1], "--loader") == 0) {
#if defined(MVS_IMPORT_TEST_IDENTITIES)
        (void)fprintf(stderr, "loader mode requires the production resolver\n");
        return 2;
#else
        for (int index = 2; index < argc; ++index) check_loader(argv[index]);
        check_index_and_probe();
#endif
    } else {
        (void)fprintf(stderr, "usage: %s --contract | --loader <gnset>\n",
                      argv[0]);
        return 2;
    }
    if (failures != 0) {
        (void)fprintf(stderr, "%d catalog failure(s)\n", failures);
        return 1;
    }
    (void)printf("mvs catalog tests passed\n");
    return 0;
}
