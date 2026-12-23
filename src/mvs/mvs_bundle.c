/* SPDX-License-Identifier: MIT */
#include "mvs_bundle.h"

#include <string.h>

static uint32_t read_u32_be(const uint8_t *bytes) {
    return ((uint32_t)bytes[0] << 24) | ((uint32_t)bytes[1] << 16) |
           ((uint32_t)bytes[2] << 8) | (uint32_t)bytes[3];
}

gn_status gn_mvs_bundle_parse(const uint8_t *bytes, size_t size,
                              gn_mvs_manifest_v3 *out,
                              gn_mvs_bundle_reason *out_reason) {
    if (out_reason != NULL) *out_reason = GN_MVS_BUNDLE_REASON_NONE;
    if (bytes == NULL || out == NULL || out_reason == NULL) {
        if (out_reason != NULL)
            *out_reason = GN_MVS_BUNDLE_REASON_INVALID_ARGUMENT;
        return GN_STATUS_INVALID_ARGUMENT;
    }
    memset(out, 0, sizeof(*out));

    /* Anything that is not a GNMV header is "not a bundle" rather than a
     * rejection: libretro keeps loading its GNFX diagnostic content. */
    if (size < 16u || memcmp(bytes, "GNMV", 4u) != 0) {
        *out_reason = GN_MVS_BUNDLE_REASON_NOT_BUNDLE;
        return GN_STATUS_INVALID_MEDIA;
    }

    const uint32_t version = read_u32_be(bytes + 4u);
    const uint32_t profile = read_u32_be(bytes + 8u);
    const uint32_t count = read_u32_be(bytes + 12u);
    const int is_v3 = version == GN_MVS_MANIFEST_VERSION_ZOOM;
    const int is_lb2 = profile == GN_MVS_PROFILE_LB2;
    const int is_generic = profile == GN_MVS_PROFILE_GENERIC;
    const size_t media_limit = is_lb2 ? GN_MVS_LB2_MAX_MEDIA_BYTES
        : is_generic ? GN_MVS_GENERIC_MAX_MEDIA_BYTES
                     : GN_MVS_MAX_MEDIA_BYTES;

    if ((profile != GN_MVS_PROFILE_MSX && !is_lb2 && !is_generic) ||
        !((version == GN_MVS_MANIFEST_VERSION_LEGACY &&
           count == GN_MVS_LEGACY_REGIONS) ||
          (version == GN_MVS_MANIFEST_VERSION &&
           count == GN_MVS_MAX_REGIONS) ||
          (is_v3 && (count == GN_MVS_V3_MAX_REGIONS - 1u ||
                     count == GN_MVS_V3_MAX_REGIONS))) ||
        ((is_lb2 || is_generic) &&
         (!is_v3 || count != GN_MVS_V3_MAX_REGIONS))) {
        *out_reason = GN_MVS_BUNDLE_REASON_UNSUPPORTED_PROFILE;
        return GN_STATUS_UNSUPPORTED_PROFILE;
    }
    if (size > media_limit + 16u + GN_MVS_V3_MAX_REGIONS * 12u) {
        *out_reason = GN_MVS_BUNDLE_REASON_LIMIT;
        return GN_STATUS_INVALID_MEDIA;
    }

    out->version = version;
    out->profile = profile;
    out->region_count = (size_t)count;

    size_t cursor = 16u;
    for (size_t index = 0u; index < (size_t)count; ++index) {
        if (cursor > size || size - cursor < 12u) {
            *out_reason = GN_MVS_BUNDLE_REASON_MALFORMED;
            return GN_STATUS_INVALID_MEDIA;
        }
        const uint32_t role = read_u32_be(bytes + cursor);
        const uint32_t high = read_u32_be(bytes + cursor + 4u);
        const uint32_t low = read_u32_be(bytes + cursor + 8u);
        if (high != 0u) {
            *out_reason = GN_MVS_BUNDLE_REASON_MALFORMED;
            return GN_STATUS_INVALID_MEDIA;
        }
        const size_t region_size = (size_t)low;
        cursor += 12u;
        if (region_size == 0u || region_size > size - cursor) {
            *out_reason = GN_MVS_BUNDLE_REASON_MALFORMED;
            return GN_STATUS_INVALID_MEDIA;
        }
        out->regions[index] = (gn_mvs_region){
            (gn_mvs_region_role)role, bytes + cursor, region_size,
            region_size, GN_MVS_LAYOUT_LINEAR};
        cursor += region_size;
    }
    if (cursor != size) {
        *out_reason = GN_MVS_BUNDLE_REASON_MALFORMED;
        return GN_STATUS_INVALID_MEDIA;
    }
    if (version == GN_MVS_MANIFEST_VERSION_LEGACY) {
        *out_reason = GN_MVS_BUNDLE_REASON_MISSING_AUDIO_BIOS;
        return GN_STATUS_UNSUPPORTED_PROFILE;
    }
    return GN_STATUS_OK;
}
