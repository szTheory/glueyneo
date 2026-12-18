/* SPDX-License-Identifier: MIT */
/* Always-on compile-time drift test for the pinned libfuturo ABI.
 *
 * One translation unit includes three independently authored artifacts: the
 * installed provider header, the private namespaced mirror, and the committed
 * expectations table. Each fact is asserted three ways:
 *
 *   mirror    <-> table
 *   provider  <-> table
 *   provider  <-> mirror
 *
 * None of the three artifacts includes or generates another, so a change to
 * any one of them fails at least one assertion. The test is compile-time only;
 * main never references an implementation, so nothing needs to link. */
#include <stddef.h>
#include <stdint.h>

#include "glueyneo/gn_lf.h"
#include "libfuturo_abi_mirror.h"
#include "libfuturo_abi_expectations.h"

/* lf_profile layout. */
_Static_assert(sizeof(gn_lf_mirror_lf_profile) == GN_LF_EXPECT_LF_PROFILE_SIZE,
               "mirror lf_profile size differs from the expectations table");
_Static_assert(sizeof(lf_profile) == GN_LF_EXPECT_LF_PROFILE_SIZE,
               "provider lf_profile size differs from the expectations table");
_Static_assert(sizeof(lf_profile) == sizeof(gn_lf_mirror_lf_profile),
               "provider and mirror lf_profile sizes differ");
_Static_assert(
    offsetof(gn_lf_mirror_lf_profile, frame_rate_denominator) ==
        GN_LF_EXPECT_LF_PROFILE_FRAME_RATE_DENOMINATOR_OFFSET,
    "mirror lf_profile frame_rate_denominator offset differs from the table");
_Static_assert(
    offsetof(lf_profile, frame_rate_denominator) ==
        GN_LF_EXPECT_LF_PROFILE_FRAME_RATE_DENOMINATOR_OFFSET,
    "provider lf_profile frame_rate_denominator offset differs from the table");
_Static_assert(offsetof(lf_profile, frame_rate_denominator) ==
                   offsetof(gn_lf_mirror_lf_profile, frame_rate_denominator),
               "provider and mirror lf_profile frame_rate_denominator offsets "
               "differ");

/* lf_status values. Cross-namespace comparisons cast to int so the check is a
 * value comparison, not an enumeration-type comparison. */
_Static_assert((int)GN_LF_MIRROR_LF_OK == GN_LF_EXPECT_LF_STATUS_OK,
               "mirror LF_OK differs from the expectations table");
_Static_assert((int)LF_OK == GN_LF_EXPECT_LF_STATUS_OK,
               "provider LF_OK differs from the expectations table");
_Static_assert((int)LF_OK == (int)GN_LF_MIRROR_LF_OK,
               "provider and mirror LF_OK differ");
_Static_assert((int)GN_LF_MIRROR_LF_INVALID_ARGUMENT ==
                   GN_LF_EXPECT_LF_STATUS_INVALID_ARGUMENT,
               "mirror LF_INVALID_ARGUMENT differs from the table");
_Static_assert((int)LF_INVALID_ARGUMENT ==
                   GN_LF_EXPECT_LF_STATUS_INVALID_ARGUMENT,
               "provider LF_INVALID_ARGUMENT differs from the table");
_Static_assert((int)LF_INVALID_ARGUMENT ==
                   (int)GN_LF_MIRROR_LF_INVALID_ARGUMENT,
               "provider and mirror LF_INVALID_ARGUMENT differ");
_Static_assert((int)GN_LF_MIRROR_LF_UNSUPPORTED ==
                   GN_LF_EXPECT_LF_STATUS_UNSUPPORTED,
               "mirror LF_UNSUPPORTED differs from the expectations table");
_Static_assert((int)LF_UNSUPPORTED == GN_LF_EXPECT_LF_STATUS_UNSUPPORTED,
               "provider LF_UNSUPPORTED differs from the expectations table");
_Static_assert((int)LF_UNSUPPORTED == (int)GN_LF_MIRROR_LF_UNSUPPORTED,
               "provider and mirror LF_UNSUPPORTED differ");
_Static_assert((int)GN_LF_MIRROR_LF_LIMIT_EXCEEDED ==
                   GN_LF_EXPECT_LF_STATUS_LIMIT_EXCEEDED,
               "mirror LF_LIMIT_EXCEEDED differs from the expectations table");
_Static_assert((int)LF_LIMIT_EXCEEDED ==
                   GN_LF_EXPECT_LF_STATUS_LIMIT_EXCEEDED,
               "provider LF_LIMIT_EXCEEDED differs from the table");
_Static_assert((int)LF_LIMIT_EXCEEDED ==
                   (int)GN_LF_MIRROR_LF_LIMIT_EXCEEDED,
               "provider and mirror LF_LIMIT_EXCEEDED differ");
_Static_assert((int)GN_LF_MIRROR_LF_BUFFER_TOO_SMALL ==
                   GN_LF_EXPECT_LF_STATUS_BUFFER_TOO_SMALL,
               "mirror LF_BUFFER_TOO_SMALL differs from the table");
_Static_assert((int)LF_BUFFER_TOO_SMALL ==
                   GN_LF_EXPECT_LF_STATUS_BUFFER_TOO_SMALL,
               "provider LF_BUFFER_TOO_SMALL differs from the table");
_Static_assert((int)LF_BUFFER_TOO_SMALL ==
                   (int)GN_LF_MIRROR_LF_BUFFER_TOO_SMALL,
               "provider and mirror LF_BUFFER_TOO_SMALL differ");
_Static_assert((int)GN_LF_MIRROR_LF_RESOURCE_EXHAUSTED ==
                   GN_LF_EXPECT_LF_STATUS_RESOURCE_EXHAUSTED,
               "mirror LF_RESOURCE_EXHAUSTED differs from the table");
_Static_assert((int)LF_RESOURCE_EXHAUSTED ==
                   GN_LF_EXPECT_LF_STATUS_RESOURCE_EXHAUSTED,
               "provider LF_RESOURCE_EXHAUSTED differs from the table");
_Static_assert((int)LF_RESOURCE_EXHAUSTED ==
                   (int)GN_LF_MIRROR_LF_RESOURCE_EXHAUSTED,
               "provider and mirror LF_RESOURCE_EXHAUSTED differ");

int main(void) {
    return 0;
}
