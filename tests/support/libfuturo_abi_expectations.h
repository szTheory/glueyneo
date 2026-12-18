/* SPDX-License-Identifier: MIT */
/* Hand-transcribed expectations for the pinned libfuturo ABI.
 *
 * Every value here was read from libfuturo@3986194fecd41c8e45f7cf0e6d9f2b618898d567
 * (installed header include/libfuturo/libfuturo.h, SHA-256
 * f02dfea378c724a1ba752ec262604d2c937cb6140f155889e5314dcc18d4bc9c) and
 * measured on the supported 64-bit ABIs. The table is committed source and is
 * never generated: a build-time generator would make the drift test
 * tautological.
 *
 * This header includes no provider or mirror header. It is the third,
 * independently authored artifact the drift test compares against the other
 * two. Sizes and offsets are size_t expressions; enum values are plain
 * integers. */
#ifndef GLUEYNEO_LIBFUTURO_ABI_EXPECTATIONS_H
#define GLUEYNEO_LIBFUTURO_ABI_EXPECTATIONS_H

#include <stddef.h>

/* Profile record: 152 bytes; the frame-rate denominator closes the record. */
#define GN_LF_EXPECT_LF_PROFILE_SIZE ((size_t)152)
#define GN_LF_EXPECT_LF_PROFILE_FRAME_RATE_DENOMINATOR_OFFSET ((size_t)148)

/* Status values. */
#define GN_LF_EXPECT_LF_STATUS_OK 0
#define GN_LF_EXPECT_LF_STATUS_INVALID_ARGUMENT 1
#define GN_LF_EXPECT_LF_STATUS_UNSUPPORTED 2
#define GN_LF_EXPECT_LF_STATUS_LIMIT_EXCEEDED 3
#define GN_LF_EXPECT_LF_STATUS_BUFFER_TOO_SMALL 4
#define GN_LF_EXPECT_LF_STATUS_RESOURCE_EXHAUSTED 5

#endif /* GLUEYNEO_LIBFUTURO_ABI_EXPECTATIONS_H */
