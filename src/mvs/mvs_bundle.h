/* SPDX-License-Identifier: MIT */
#ifndef GLUEYNEO_MVS_BUNDLE_H
#define GLUEYNEO_MVS_BUNDLE_H

#include <stddef.h>
#include <stdint.h>

#include "glueyneo/glueyneo.h"

/* Append-only parse outcome. A parser success always reports
 * GN_MVS_BUNDLE_REASON_NONE; every other value names the first failed check.
 * The enum is private to the native tree and is not installed. */
typedef enum {
    GN_MVS_BUNDLE_REASON_NONE = 0,
    GN_MVS_BUNDLE_REASON_MALFORMED = 1,
    GN_MVS_BUNDLE_REASON_UNSUPPORTED_PROFILE = 2,
    GN_MVS_BUNDLE_REASON_MISSING_AUDIO_BIOS = 3,
    GN_MVS_BUNDLE_REASON_LIMIT = 4,
    GN_MVS_BUNDLE_REASON_NOT_BUNDLE = 5,
    GN_MVS_BUNDLE_REASON_INVALID_ARGUMENT = 6
} gn_mvs_bundle_reason;

/* Zero-copy GNMV parser. On success the caller-owned manifest is filled with
 * borrowed pointers into bytes; nothing is allocated and the input span is
 * never written. Region roles are passed through without validation because
 * the native loader owns that check. */
gn_status gn_mvs_bundle_parse(const uint8_t *bytes, size_t size,
                              gn_mvs_manifest_v3 *out,
                              gn_mvs_bundle_reason *out_reason);

#endif
