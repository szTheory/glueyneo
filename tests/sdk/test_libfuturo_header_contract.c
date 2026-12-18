/* SPDX-License-Identifier: MIT */
/* Compile-only contract test for the installed libfuturo provider header.
 *
 * Every declaration is checked with an unevaluated _Generic assertion. The
 * controlling expression is not evaluated, so the test never references an
 * implementation and never links the provider library. */

#include <stddef.h>
#include <stdint.h>

#include "glueyneo/gn_lf.h"

_Static_assert(GN_LF_ABI_VERSION == UINT32_C(1), "provider ABI version");
_Static_assert(GN_LF_ABI_VERSION_MAJOR == UINT32_C(1), "provider ABI major");
_Static_assert(GN_LF_ABI_VERSION_MINOR == UINT32_C(0), "provider ABI minor");

_Static_assert(sizeof(lf_profile) == 152, "lf_profile size");
_Static_assert(offsetof(lf_profile, frame_rate_denominator) == 148,
               "lf_profile frame_rate_denominator offset");

_Static_assert(
    _Generic(&gn_lf_get_profile,
             lf_status (*)(const char *, const char *, lf_profile *): 1,
             default: 0),
    "gn_lf_get_profile signature");

int main(void) {
    return 0;
}
