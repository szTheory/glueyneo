/* SPDX-License-Identifier: MIT */
#include "lf_bundle.h"

#include <string.h>

enum {
    LF_BUNDLE_HEADER_BYTES = 16,
    LF_BUNDLE_DESCRIPTOR_BYTES = 12
};

static uint32_t lf_bundle_read_u32_be(const uint8_t *bytes) {
    return ((uint32_t)bytes[0] << 24) | ((uint32_t)bytes[1] << 16) |
           ((uint32_t)bytes[2] << 8) | (uint32_t)bytes[3];
}

int lf_bundle_parse(const uint8_t *bytes, size_t size, lf_bundle *out) {
    if (bytes == NULL || out == NULL ||
        size < LF_BUNDLE_HEADER_BYTES)
        return 0;
    memset(out, 0, sizeof(*out));
    if (memcmp(bytes, "GNMV", 4u) != 0 ||
        lf_bundle_read_u32_be(bytes + 4u) != GN_MVS_MANIFEST_VERSION_ZOOM ||
        lf_bundle_read_u32_be(bytes + 8u) != GN_MVS_PROFILE_MSX)
        return 0;
    const uint32_t region_count = lf_bundle_read_u32_be(bytes + 12u);
    if (region_count != GN_MVS_V3_MAX_REGIONS) return 0;

    size_t cursor = LF_BUNDLE_HEADER_BYTES;
    int bios_found = 0;
    for (uint32_t index = 0u; index < region_count; ++index) {
        if (cursor > size ||
            size - cursor < (size_t)LF_BUNDLE_DESCRIPTOR_BYTES)
            return 0;
        const uint32_t role = lf_bundle_read_u32_be(bytes + cursor);
        const uint32_t reserved = lf_bundle_read_u32_be(bytes + cursor + 4u);
        const uint32_t extent = lf_bundle_read_u32_be(bytes + cursor + 8u);
        cursor += LF_BUNDLE_DESCRIPTOR_BYTES;
        if (role == 0u || role > GN_MVS_V3_MAX_REGIONS) return 0;
        if (reserved != 0u || extent == 0u) return 0;
        if ((size_t)extent > size - cursor) return 0;
        gn_mvs_region *region = &out->manifest.regions[role - 1u];
        if (region->source != NULL) return 0; /* duplicate role */
        region->role = (gn_mvs_region_role)role;
        region->source = bytes + cursor;
        region->source_size = (size_t)extent;
        region->mapped_size = (size_t)extent;
        region->layout = GN_MVS_LAYOUT_LINEAR;
        if (role == GN_MVS_REGION_BIOS) bios_found = 1;
        cursor += (size_t)extent;
    }
    if (cursor != size || bios_found == 0) return 0;
    out->manifest.version = GN_MVS_MANIFEST_VERSION_ZOOM;
    out->manifest.profile = GN_MVS_PROFILE_MSX;
    out->manifest.region_count = (size_t)region_count;
    out->bundle_bytes = size;
    return 1;
}
