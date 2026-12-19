/* SPDX-License-Identifier: MIT */
/* Test-only public GNMV v3 bundle-to-native-manifest parser.
 *
 * The native reference links only the native Glueyneo::glueyneo surface. This
 * parser validates the public container and points each native region at the
 * caller's immutable bundle bytes; it copies no media and touches no
 * provider-private header. */
#ifndef GLUEYNEO_LF_BUNDLE_H
#define GLUEYNEO_LF_BUNDLE_H

#include "glueyneo/glueyneo.h"

#include <stddef.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

typedef struct lf_bundle {
    gn_mvs_manifest_v3 manifest;
    size_t bundle_bytes;
} lf_bundle;

/* Validate the 16-byte header, the eight 12-byte descriptors, every role and
 * extent, and the required BIOS role. On success the manifest regions point
 * into `bytes`, which must outlive the load call. */
int lf_bundle_parse(const uint8_t *bytes, size_t size, lf_bundle *out);

#ifdef __cplusplus
}
#endif

#endif /* GLUEYNEO_LF_BUNDLE_H */
