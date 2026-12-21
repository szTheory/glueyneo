/* SPDX-License-Identifier: MIT */
#include "test_support.h"
#include "mvs/mvs_bundle.h"

#include <ctype.h>
#include <stdlib.h>
#include <string.h>

#ifndef GLUEYNEO_SOURCE_REVISION
#define GLUEYNEO_SOURCE_REVISION "unknown"
#endif
#ifndef GLUEYNEO_CONFIGURATION
#define GLUEYNEO_CONFIGURATION "unspecified"
#endif
#ifndef GLUEYNEO_COMPILER_ID
#define GLUEYNEO_COMPILER_ID "unknown"
#endif
#ifndef GLUEYNEO_COMPILER_VERSION
#define GLUEYNEO_COMPILER_VERSION "unknown"
#endif
#ifndef GLUEYNEO_MVS_BUNDLE_SOURCE
#define GLUEYNEO_MVS_BUNDLE_SOURCE "src/mvs/mvs_bundle.c"
#endif

#define TEST_BUFFER_CAPACITY 512u

void setUp(void) {}
void tearDown(void) {}

static void write_u32_be(uint8_t *bytes, uint32_t value) {
    bytes[0] = (uint8_t)(value >> 24);
    bytes[1] = (uint8_t)(value >> 16);
    bytes[2] = (uint8_t)(value >> 8);
    bytes[3] = (uint8_t)value;
}

typedef struct {
    uint32_t role;
    uint32_t size;
} test_region_spec;

/* Write a 16-byte GNMV header and one 12-byte record per region into the
 * caller's stack buffer. Returns the total span size. */
static size_t build_bundle(uint8_t *buffer, uint32_t version, uint32_t profile,
                           const test_region_spec *regions, size_t count,
                           size_t *offsets) {
    size_t cursor = 0u;
    memcpy(buffer + cursor, "GNMV", 4u);
    cursor += 4u;
    write_u32_be(buffer + cursor, version);
    cursor += 4u;
    write_u32_be(buffer + cursor, profile);
    cursor += 4u;
    write_u32_be(buffer + cursor, (uint32_t)count);
    cursor += 4u;
    for (size_t index = 0u; index < count; ++index) {
        write_u32_be(buffer + cursor, regions[index].role);
        cursor += 4u;
        write_u32_be(buffer + cursor, 0u);
        cursor += 4u;
        write_u32_be(buffer + cursor, regions[index].size);
        cursor += 4u;
        if (offsets != NULL) offsets[index] = cursor;
        memset(buffer + cursor, (int)(0x40u + index), regions[index].size);
        cursor += regions[index].size;
    }
    return cursor;
}

static size_t write_header(uint8_t *buffer, uint32_t version, uint32_t profile,
                           uint32_t count) {
    memcpy(buffer, "GNMV", 4u);
    write_u32_be(buffer + 4u, version);
    write_u32_be(buffer + 8u, profile);
    write_u32_be(buffer + 12u, count);
    return 16u;
}

/* Every parse call must leave the caller's span byte-identical. */
static gn_status parse_preserving(const uint8_t *buffer, size_t size,
                                  gn_mvs_manifest_v3 *manifest,
                                  gn_mvs_bundle_reason *reason,
                                  const char *case_id) {
    uint8_t snapshot[TEST_BUFFER_CAPACITY];
    const int snapshot_ok = size <= sizeof(snapshot);
    if (snapshot_ok) memcpy(snapshot, buffer, size);
    const gn_status status =
        gn_mvs_bundle_parse(buffer, size, manifest, reason);
    if (snapshot_ok) {
        char id[96];
        (void)snprintf(id, sizeof(id), "%s.input-unchanged", case_id);
        SDK_CHECK_TRUE(id, memcmp(snapshot, buffer, size) == 0);
    }
    return status;
}

static void case_valid_v3_msx(void) {
    SDK_CASE("sdk.mvs-bundle.v3-msx-valid");
    test_region_spec regions[GN_MVS_V3_MAX_REGIONS - 1u];
    for (size_t index = 0u; index < GN_MVS_V3_MAX_REGIONS - 1u; ++index) {
        regions[index].role = (uint32_t)(index + 1u);
        regions[index].size = (uint32_t)(4u + index);
    }
    uint8_t buffer[TEST_BUFFER_CAPACITY];
    size_t offsets[GN_MVS_V3_MAX_REGIONS - 1u];
    const size_t size = build_bundle(
        buffer, GN_MVS_MANIFEST_VERSION_ZOOM, GN_MVS_PROFILE_MSX, regions,
        GN_MVS_V3_MAX_REGIONS - 1u, offsets);
    gn_mvs_manifest_v3 manifest;
    gn_mvs_bundle_reason reason = GN_MVS_BUNDLE_REASON_INVALID_ARGUMENT;
    const gn_status status =
        parse_preserving(buffer, size, &manifest, &reason, "v3-msx");
    SDK_CHECK_STATUS("sdk.mvs-bundle.v3-msx.status", GN_STATUS_OK, status);
    SDK_CHECK_STATUS("sdk.mvs-bundle.v3-msx.reason",
                     GN_MVS_BUNDLE_REASON_NONE, reason);
    SDK_CHECK_U64("sdk.mvs-bundle.v3-msx.version",
                  GN_MVS_MANIFEST_VERSION_ZOOM, manifest.version);
    SDK_CHECK_U64("sdk.mvs-bundle.v3-msx.profile", GN_MVS_PROFILE_MSX,
                  manifest.profile);
    SDK_CHECK_U64("sdk.mvs-bundle.v3-msx.count",
                  GN_MVS_V3_MAX_REGIONS - 1u, manifest.region_count);
    for (size_t index = 0u; index < GN_MVS_V3_MAX_REGIONS - 1u; ++index) {
        SDK_CHECK_U64("sdk.mvs-bundle.v3-msx.role", regions[index].role,
                      manifest.regions[index].role);
        SDK_CHECK_TRUE("sdk.mvs-bundle.v3-msx.source-borrowed",
                       manifest.regions[index].source == buffer + offsets[index]);
        SDK_CHECK_U64("sdk.mvs-bundle.v3-msx.source-size", regions[index].size,
                      manifest.regions[index].source_size);
        SDK_CHECK_U64("sdk.mvs-bundle.v3-msx.mapped-size", regions[index].size,
                      manifest.regions[index].mapped_size);
        SDK_CHECK_STATUS("sdk.mvs-bundle.v3-msx.layout",
                         GN_MVS_LAYOUT_LINEAR, manifest.regions[index].layout);
    }
}

static void case_valid_v3_generic(void) {
    SDK_CASE("sdk.mvs-bundle.v3-generic-valid");
    test_region_spec regions[GN_MVS_V3_MAX_REGIONS];
    for (size_t index = 0u; index < GN_MVS_V3_MAX_REGIONS; ++index) {
        regions[index].role = (uint32_t)(index + 1u);
        regions[index].size = 8u;
    }
    uint8_t buffer[TEST_BUFFER_CAPACITY];
    size_t offsets[GN_MVS_V3_MAX_REGIONS];
    const size_t size = build_bundle(
        buffer, GN_MVS_MANIFEST_VERSION_ZOOM, GN_MVS_PROFILE_GENERIC, regions,
        GN_MVS_V3_MAX_REGIONS, offsets);
    gn_mvs_manifest_v3 manifest;
    gn_mvs_bundle_reason reason = GN_MVS_BUNDLE_REASON_INVALID_ARGUMENT;
    const gn_status status =
        parse_preserving(buffer, size, &manifest, &reason, "v3-generic");
    SDK_CHECK_STATUS("sdk.mvs-bundle.v3-generic.status", GN_STATUS_OK, status);
    SDK_CHECK_STATUS("sdk.mvs-bundle.v3-generic.reason",
                     GN_MVS_BUNDLE_REASON_NONE, reason);
    SDK_CHECK_U64("sdk.mvs-bundle.v3-generic.profile", GN_MVS_PROFILE_GENERIC,
                  manifest.profile);
    SDK_CHECK_U64("sdk.mvs-bundle.v3-generic.count", GN_MVS_V3_MAX_REGIONS,
                  manifest.region_count);
    for (size_t index = 0u; index < GN_MVS_V3_MAX_REGIONS; ++index) {
        SDK_CHECK_TRUE("sdk.mvs-bundle.v3-generic.source-borrowed",
                       manifest.regions[index].source == buffer + offsets[index]);
        SDK_CHECK_U64("sdk.mvs-bundle.v3-generic.source-size", 8u,
                      manifest.regions[index].source_size);
    }
}

static void case_not_bundle(void) {
    SDK_CASE("sdk.mvs-bundle.not-bundle");
    uint8_t foreign[16];
    memset(foreign, 0xa5, sizeof(foreign));
    memcpy(foreign, "GNFX", 4u);
    gn_mvs_manifest_v3 manifest;
    gn_mvs_bundle_reason reason = GN_MVS_BUNDLE_REASON_NONE;
    const gn_status status =
        parse_preserving(foreign, sizeof(foreign), &manifest, &reason, "gnfx");
    SDK_CHECK_STATUS("sdk.mvs-bundle.not-bundle.status",
                     GN_STATUS_INVALID_MEDIA, status);
    SDK_CHECK_STATUS("sdk.mvs-bundle.not-bundle.reason",
                     GN_MVS_BUNDLE_REASON_NOT_BUNDLE, reason);

    uint8_t short_foreign[4] = {0xdeu, 0xadu, 0xbeu, 0xefu};
    reason = GN_MVS_BUNDLE_REASON_NONE;
    const gn_status short_status = parse_preserving(
        short_foreign, sizeof(short_foreign), &manifest, &reason, "short");
    SDK_CHECK_STATUS("sdk.mvs-bundle.short.status", GN_STATUS_INVALID_MEDIA,
                     short_status);
    SDK_CHECK_STATUS("sdk.mvs-bundle.short.reason",
                     GN_MVS_BUNDLE_REASON_NOT_BUNDLE, reason);

    /* A truncated GNMV magic still cannot be a bundle; the size gate must run
     * before any header read. */
    uint8_t short_magic[4] = {'G', 'N', 'M', 'V'};
    reason = GN_MVS_BUNDLE_REASON_NONE;
    const gn_status magic_status = parse_preserving(
        short_magic, sizeof(short_magic), &manifest, &reason, "short-magic");
    SDK_CHECK_STATUS("sdk.mvs-bundle.short-magic.status",
                     GN_STATUS_INVALID_MEDIA, magic_status);
    SDK_CHECK_STATUS("sdk.mvs-bundle.short-magic.reason",
                     GN_MVS_BUNDLE_REASON_NOT_BUNDLE, reason);
}

static void case_unsupported_profile(void) {
    SDK_CASE("sdk.mvs-bundle.unsupported-profile");
    test_region_spec regions[GN_MVS_V3_MAX_REGIONS];
    for (size_t index = 0u; index < GN_MVS_V3_MAX_REGIONS; ++index) {
        regions[index].role = (uint32_t)(index + 1u);
        regions[index].size = 4u;
    }
    uint8_t buffer[TEST_BUFFER_CAPACITY];
    const size_t size = build_bundle(
        buffer, GN_MVS_MANIFEST_VERSION_ZOOM, UINT32_C(0x12345678), regions,
        GN_MVS_V3_MAX_REGIONS, NULL);
    gn_mvs_manifest_v3 manifest;
    gn_mvs_bundle_reason reason = GN_MVS_BUNDLE_REASON_NONE;
    const gn_status status = parse_preserving(
        buffer, size, &manifest, &reason, "unsupported-profile");
    SDK_CHECK_STATUS("sdk.mvs-bundle.unsupported-profile.status",
                     GN_STATUS_UNSUPPORTED_PROFILE, status);
    SDK_CHECK_STATUS("sdk.mvs-bundle.unsupported-profile.reason",
                     GN_MVS_BUNDLE_REASON_UNSUPPORTED_PROFILE, reason);
}

static void case_unsupported_version_count(void) {
    SDK_CASE("sdk.mvs-bundle.unsupported-version-count");
    test_region_spec regions[GN_MVS_LEGACY_REGIONS];
    for (size_t index = 0u; index < GN_MVS_LEGACY_REGIONS; ++index) {
        regions[index].role = (uint32_t)(index + 1u);
        regions[index].size = 4u;
    }
    uint8_t buffer[TEST_BUFFER_CAPACITY];
    /* v3 requires seven or eight regions; six is a v1-only count. */
    const size_t size = build_bundle(
        buffer, GN_MVS_MANIFEST_VERSION_ZOOM, GN_MVS_PROFILE_MSX, regions,
        GN_MVS_LEGACY_REGIONS, NULL);
    gn_mvs_manifest_v3 manifest;
    gn_mvs_bundle_reason reason = GN_MVS_BUNDLE_REASON_NONE;
    const gn_status status = parse_preserving(
        buffer, size, &manifest, &reason, "unsupported-version-count");
    SDK_CHECK_STATUS("sdk.mvs-bundle.unsupported-version-count.status",
                     GN_STATUS_UNSUPPORTED_PROFILE, status);
    SDK_CHECK_STATUS("sdk.mvs-bundle.unsupported-version-count.reason",
                     GN_MVS_BUNDLE_REASON_UNSUPPORTED_PROFILE, reason);
}

static void case_limit(void) {
    SDK_CASE("sdk.mvs-bundle.limit");
    uint8_t buffer[16];
    (void)write_header(buffer, GN_MVS_MANIFEST_VERSION_ZOOM,
                       GN_MVS_PROFILE_MSX, GN_MVS_V3_MAX_REGIONS - 1u);
    const size_t oversized = GN_MVS_MAX_MEDIA_BYTES + 16u +
                             GN_MVS_V3_MAX_REGIONS * 12u + 1u;
    gn_mvs_manifest_v3 manifest;
    gn_mvs_bundle_reason reason = GN_MVS_BUNDLE_REASON_NONE;
    const gn_status status =
        gn_mvs_bundle_parse(buffer, oversized, &manifest, &reason);
    SDK_CHECK_STATUS("sdk.mvs-bundle.limit.status", GN_STATUS_INVALID_MEDIA,
                     status);
    SDK_CHECK_STATUS("sdk.mvs-bundle.limit.reason", GN_MVS_BUNDLE_REASON_LIMIT,
                     reason);
}

/* The generic profile may span the full 96 MiB media budget plus framing; one
 * byte past the ceiling is rejected before any record is read. */
static void case_generic_limit(void) {
    SDK_CASE("sdk.mvs-bundle.generic-limit");
    const size_t region_size = GN_MVS_GENERIC_MAX_MEDIA_BYTES /
                               GN_MVS_V3_MAX_REGIONS;
    test_region_spec regions[GN_MVS_V3_MAX_REGIONS];
    for (size_t index = 0u; index < GN_MVS_V3_MAX_REGIONS; ++index) {
        regions[index].role = (uint32_t)(index + 1u);
        regions[index].size = (uint32_t)region_size;
    }
    const size_t accepted =
        16u + GN_MVS_V3_MAX_REGIONS * 12u +
        region_size * GN_MVS_V3_MAX_REGIONS;
    uint8_t *buffer = (uint8_t *)malloc(accepted);
    TEST_ASSERT_NOT_NULL_MESSAGE(buffer, "generic limit buffer");
    const size_t size = build_bundle(
        buffer, GN_MVS_MANIFEST_VERSION_ZOOM, GN_MVS_PROFILE_GENERIC, regions,
        GN_MVS_V3_MAX_REGIONS, NULL);
    TEST_ASSERT_EQUAL_size_t(accepted, size);
    gn_mvs_manifest_v3 manifest;
    gn_mvs_bundle_reason reason = GN_MVS_BUNDLE_REASON_NONE;
    const gn_status status =
        gn_mvs_bundle_parse(buffer, size, &manifest, &reason);
    SDK_CHECK_STATUS("sdk.mvs-bundle.generic-limit.status", GN_STATUS_OK,
                     status);
    SDK_CHECK_STATUS("sdk.mvs-bundle.generic-limit.reason",
                     GN_MVS_BUNDLE_REASON_NONE, reason);
    SDK_CHECK_U64("sdk.mvs-bundle.generic-limit.profile",
                  GN_MVS_PROFILE_GENERIC, manifest.profile);
    SDK_CHECK_U64("sdk.mvs-bundle.generic-limit.count",
                  GN_MVS_V3_MAX_REGIONS, manifest.region_count);
    free(buffer);

    uint8_t tiny[16];
    (void)write_header(tiny, GN_MVS_MANIFEST_VERSION_ZOOM,
                       GN_MVS_PROFILE_GENERIC, GN_MVS_V3_MAX_REGIONS);
    const size_t oversized = GN_MVS_GENERIC_MAX_MEDIA_BYTES + 16u +
                             GN_MVS_V3_MAX_REGIONS * 12u + 1u;
    reason = GN_MVS_BUNDLE_REASON_NONE;
    const gn_status over_status =
        gn_mvs_bundle_parse(tiny, oversized, &manifest, &reason);
    SDK_CHECK_STATUS("sdk.mvs-bundle.generic-limit.over-status",
                     GN_STATUS_INVALID_MEDIA, over_status);
    SDK_CHECK_STATUS("sdk.mvs-bundle.generic-limit.over-reason",
                     GN_MVS_BUNDLE_REASON_LIMIT, reason);
}

static void case_malformed(void) {
    SDK_CASE("sdk.mvs-bundle.malformed");
    gn_mvs_manifest_v3 manifest;
    gn_mvs_bundle_reason reason = GN_MVS_BUNDLE_REASON_NONE;

    /* Truncated record: a valid header with no record bytes. */
    uint8_t truncated[16];
    (void)write_header(truncated, GN_MVS_MANIFEST_VERSION_ZOOM,
                       GN_MVS_PROFILE_MSX, GN_MVS_V3_MAX_REGIONS - 1u);
    const gn_status truncated_status = parse_preserving(
        truncated, sizeof(truncated), &manifest, &reason, "truncated");
    SDK_CHECK_STATUS("sdk.mvs-bundle.malformed.truncated.status",
                     GN_STATUS_INVALID_MEDIA, truncated_status);
    SDK_CHECK_STATUS("sdk.mvs-bundle.malformed.truncated.reason",
                     GN_MVS_BUNDLE_REASON_MALFORMED, reason);

    /* Nonzero high word in the first record. */
    uint8_t high_word[28];
    (void)write_header(high_word, GN_MVS_MANIFEST_VERSION_ZOOM,
                       GN_MVS_PROFILE_MSX, GN_MVS_V3_MAX_REGIONS - 1u);
    write_u32_be(high_word + 16u, 1u);
    write_u32_be(high_word + 20u, 1u);
    write_u32_be(high_word + 24u, 4u);
    reason = GN_MVS_BUNDLE_REASON_NONE;
    const gn_status high_status = parse_preserving(
        high_word, sizeof(high_word), &manifest, &reason, "high-word");
    SDK_CHECK_STATUS("sdk.mvs-bundle.malformed.high-word.status",
                     GN_STATUS_INVALID_MEDIA, high_status);
    SDK_CHECK_STATUS("sdk.mvs-bundle.malformed.high-word.reason",
                     GN_MVS_BUNDLE_REASON_MALFORMED, reason);

    /* Zero region size. */
    uint8_t zero_size[28];
    (void)write_header(zero_size, GN_MVS_MANIFEST_VERSION_ZOOM,
                       GN_MVS_PROFILE_MSX, GN_MVS_V3_MAX_REGIONS - 1u);
    write_u32_be(zero_size + 16u, 1u);
    write_u32_be(zero_size + 20u, 0u);
    write_u32_be(zero_size + 24u, 0u);
    reason = GN_MVS_BUNDLE_REASON_NONE;
    const gn_status zero_status = parse_preserving(
        zero_size, sizeof(zero_size), &manifest, &reason, "zero-size");
    SDK_CHECK_STATUS("sdk.mvs-bundle.malformed.zero-size.status",
                     GN_STATUS_INVALID_MEDIA, zero_status);
    SDK_CHECK_STATUS("sdk.mvs-bundle.malformed.zero-size.reason",
                     GN_MVS_BUNDLE_REASON_MALFORMED, reason);

    /* Trailing byte after the last record. */
    test_region_spec regions[GN_MVS_V3_MAX_REGIONS - 1u];
    for (size_t index = 0u; index < GN_MVS_V3_MAX_REGIONS - 1u; ++index) {
        regions[index].role = (uint32_t)(index + 1u);
        regions[index].size = 4u;
    }
    uint8_t trailing[TEST_BUFFER_CAPACITY];
    const size_t size = build_bundle(
        trailing, GN_MVS_MANIFEST_VERSION_ZOOM, GN_MVS_PROFILE_MSX, regions,
        GN_MVS_V3_MAX_REGIONS - 1u, NULL);
    trailing[size] = 0u;
    reason = GN_MVS_BUNDLE_REASON_NONE;
    const gn_status trailing_status = parse_preserving(
        trailing, size + 1u, &manifest, &reason, "trailing");
    SDK_CHECK_STATUS("sdk.mvs-bundle.malformed.trailing.status",
                     GN_STATUS_INVALID_MEDIA, trailing_status);
    SDK_CHECK_STATUS("sdk.mvs-bundle.malformed.trailing.reason",
                     GN_MVS_BUNDLE_REASON_MALFORMED, reason);
}

static void case_legacy_missing_audio_bios(void) {
    SDK_CASE("sdk.mvs-bundle.legacy-missing-audio-bios");
    test_region_spec regions[GN_MVS_LEGACY_REGIONS];
    for (size_t index = 0u; index < GN_MVS_LEGACY_REGIONS; ++index) {
        regions[index].role = (uint32_t)(index + 1u);
        regions[index].size = 4u;
    }
    uint8_t buffer[TEST_BUFFER_CAPACITY];
    const size_t size = build_bundle(
        buffer, GN_MVS_MANIFEST_VERSION_LEGACY, GN_MVS_PROFILE_MSX, regions,
        GN_MVS_LEGACY_REGIONS, NULL);
    gn_mvs_manifest_v3 manifest;
    gn_mvs_bundle_reason reason = GN_MVS_BUNDLE_REASON_NONE;
    const gn_status status = parse_preserving(
        buffer, size, &manifest, &reason, "legacy");
    SDK_CHECK_STATUS("sdk.mvs-bundle.legacy.status",
                     GN_STATUS_UNSUPPORTED_PROFILE, status);
    SDK_CHECK_STATUS("sdk.mvs-bundle.legacy.reason",
                     GN_MVS_BUNDLE_REASON_MISSING_AUDIO_BIOS, reason);
}

static void case_role_passthrough(void) {
    SDK_CASE("sdk.mvs-bundle.role-passthrough");
    test_region_spec regions[GN_MVS_V3_MAX_REGIONS - 1u];
    for (size_t index = 0u; index < GN_MVS_V3_MAX_REGIONS - 1u; ++index) {
        regions[index].role = (uint32_t)(index + 1u);
        regions[index].size = 4u;
    }
    regions[0].role = 99u;
    uint8_t buffer[TEST_BUFFER_CAPACITY];
    const size_t size = build_bundle(
        buffer, GN_MVS_MANIFEST_VERSION_ZOOM, GN_MVS_PROFILE_MSX, regions,
        GN_MVS_V3_MAX_REGIONS - 1u, NULL);
    gn_mvs_manifest_v3 manifest;
    gn_mvs_bundle_reason reason = GN_MVS_BUNDLE_REASON_INVALID_ARGUMENT;
    const gn_status status =
        parse_preserving(buffer, size, &manifest, &reason, "role");
    SDK_CHECK_STATUS("sdk.mvs-bundle.role.status", GN_STATUS_OK, status);
    SDK_CHECK_STATUS("sdk.mvs-bundle.role.reason", GN_MVS_BUNDLE_REASON_NONE,
                     reason);
    SDK_CHECK_U64("sdk.mvs-bundle.role.value", 99u, manifest.regions[0].role);
}

static void case_invalid_argument(void) {
    SDK_CASE("sdk.mvs-bundle.invalid-argument");
    uint8_t buffer[16];
    (void)write_header(buffer, GN_MVS_MANIFEST_VERSION_ZOOM,
                       GN_MVS_PROFILE_MSX, GN_MVS_V3_MAX_REGIONS - 1u);
    gn_mvs_manifest_v3 manifest;
    gn_mvs_bundle_reason reason = GN_MVS_BUNDLE_REASON_NONE;
    SDK_CHECK_STATUS("sdk.mvs-bundle.invalid-argument.bytes",
                     GN_STATUS_INVALID_ARGUMENT,
                     gn_mvs_bundle_parse(NULL, sizeof(buffer), &manifest,
                                         &reason));
    SDK_CHECK_STATUS("sdk.mvs-bundle.invalid-argument.bytes-reason",
                     GN_MVS_BUNDLE_REASON_INVALID_ARGUMENT, reason);
    reason = GN_MVS_BUNDLE_REASON_NONE;
    SDK_CHECK_STATUS("sdk.mvs-bundle.invalid-argument.out",
                     GN_STATUS_INVALID_ARGUMENT,
                     gn_mvs_bundle_parse(buffer, sizeof(buffer), NULL,
                                         &reason));
    SDK_CHECK_STATUS("sdk.mvs-bundle.invalid-argument.out-reason",
                     GN_MVS_BUNDLE_REASON_INVALID_ARGUMENT, reason);
    SDK_CHECK_STATUS("sdk.mvs-bundle.invalid-argument.reason",
                     GN_STATUS_INVALID_ARGUMENT,
                     gn_mvs_bundle_parse(buffer, sizeof(buffer), &manifest,
                                         NULL));
}

static char *read_source_file(const char *path) {
    FILE *file = fopen(path, "rb");
    if (file == NULL) return NULL;
    if (fseek(file, 0, SEEK_END) != 0) {
        (void)fclose(file);
        return NULL;
    }
    const long length = ftell(file);
    if (length < 0 || fseek(file, 0, SEEK_SET) != 0) {
        (void)fclose(file);
        return NULL;
    }
    char *text = (char *)malloc((size_t)length + 1u);
    if (text == NULL) {
        (void)fclose(file);
        return NULL;
    }
    const size_t read = fread(text, 1u, (size_t)length, file);
    (void)fclose(file);
    if (read != (size_t)length) {
        free(text);
        return NULL;
    }
    text[read] = '\0';
    return text;
}

/* Blank C comments while preserving string and character literals. */
static void strip_comments(char *text) {
    size_t index = 0u;
    while (text[index] != '\0') {
        if (text[index] == '"' || text[index] == '\'') {
            const char quote = text[index];
            ++index;
            while (text[index] != '\0') {
                if (text[index] == '\\' && text[index + 1u] != '\0') {
                    index += 2u;
                    continue;
                }
                if (text[index] == quote) {
                    ++index;
                    break;
                }
                ++index;
            }
            continue;
        }
        if (text[index] == '/' && text[index + 1u] == '/') {
            while (text[index] != '\0' && text[index] != '\n') {
                text[index] = ' ';
                ++index;
            }
            continue;
        }
        if (text[index] == '/' && text[index + 1u] == '*') {
            text[index] = ' ';
            text[index + 1u] = ' ';
            index += 2u;
            while (text[index] != '\0' &&
                   !(text[index] == '*' && text[index + 1u] == '/')) {
                if (text[index] != '\n') text[index] = ' ';
                ++index;
            }
            if (text[index] != '\0') {
                text[index] = ' ';
                text[index + 1u] = ' ';
                index += 2u;
            }
            continue;
        }
        ++index;
    }
}

static int source_contains_identifier(const char *text, const char *token) {
    const size_t token_length = strlen(token);
    const char *cursor = text;
    while ((cursor = strstr(cursor, token)) != NULL) {
        const char previous = cursor == text ? ' ' : cursor[-1];
        const char next = cursor[token_length];
        const int left_ok =
            !(isalnum((unsigned char)previous) || previous == '_');
        const int right_ok = !(isalnum((unsigned char)next) || next == '_');
        if (left_ok && right_ok) return 1;
        cursor += token_length;
    }
    return 0;
}

static void case_source_has_no_allocation(void) {
    SDK_CASE("sdk.mvs-bundle.no-allocation");
    char *text = read_source_file(GLUEYNEO_MVS_BUNDLE_SOURCE);
    TEST_ASSERT_NOT_NULL_MESSAGE(text, "read parser source");
    strip_comments(text);
    SDK_CHECK_TRUE("sdk.mvs-bundle.no-allocation.malloc",
                   !source_contains_identifier(text, "malloc"));
    SDK_CHECK_TRUE("sdk.mvs-bundle.no-allocation.calloc",
                   !source_contains_identifier(text, "calloc"));
    SDK_CHECK_TRUE("sdk.mvs-bundle.no-allocation.realloc",
                   !source_contains_identifier(text, "realloc"));
    SDK_CHECK_TRUE("sdk.mvs-bundle.no-allocation.free",
                   !source_contains_identifier(text, "free"));
    free(text);
}

int main(void) {
    UnityBegin("tests/sdk/test_mvs_bundle.c");
    RUN_TEST(case_valid_v3_msx);
    RUN_TEST(case_valid_v3_generic);
    RUN_TEST(case_not_bundle);
    RUN_TEST(case_unsupported_profile);
    RUN_TEST(case_unsupported_version_count);
    RUN_TEST(case_limit);
    RUN_TEST(case_generic_limit);
    RUN_TEST(case_malformed);
    RUN_TEST(case_legacy_missing_audio_bios);
    RUN_TEST(case_role_passthrough);
    RUN_TEST(case_invalid_argument);
    RUN_TEST(case_source_has_no_allocation);
    const int failures = UnityEnd();
    sdk_test_result("sdk-mvs-bundle", failures, GLUEYNEO_SOURCE_REVISION,
                    GLUEYNEO_CONFIGURATION, GLUEYNEO_COMPILER_ID,
                    GLUEYNEO_COMPILER_VERSION);
    return failures == 0 ? 0 : 1;
}
