/* SPDX-License-Identifier: MIT */
#include "glueyneo/gn_lf.h"
#include "test_support.h"

#include <stdio.h>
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

void setUp(void) {}
void tearDown(void) {}

static void provider_lifecycle(void) {
    SDK_CASE("libfuturo.lifecycle.create-destroy");
    lf_instance *first = NULL;
    lf_instance *second = NULL;
    SDK_CHECK_STATUS("libfuturo.lifecycle.create-null-options", LF_OK,
                     gn_lf_create("glueyneo-mvs-v1", NULL, &first));
    SDK_CHECK_TRUE("libfuturo.lifecycle.first-non-null", first != NULL);
    SDK_CHECK_STATUS("libfuturo.lifecycle.create-second", LF_OK,
                     gn_lf_create("glueyneo-mvs-v1", NULL, &second));
    SDK_CHECK_TRUE("libfuturo.lifecycle.second-non-null", second != NULL);
    SDK_CHECK_TRUE("libfuturo.lifecycle.distinct-handles", first != second);
    SDK_CHECK_STATUS("libfuturo.lifecycle.destroy-first", LF_OK,
                     gn_lf_destroy(&first));
    SDK_CHECK_TRUE("libfuturo.lifecycle.first-cleared", first == NULL);
    SDK_CHECK_TRUE("libfuturo.lifecycle.second-survives", second != NULL);
    SDK_CHECK_STATUS("libfuturo.lifecycle.destroy-second", LF_OK,
                     gn_lf_destroy(&second));
    SDK_CHECK_TRUE("libfuturo.lifecycle.second-cleared", second == NULL);
    SDK_CHECK_STATUS("libfuturo.lifecycle.destroy-null-owned",
                     LF_INVALID_ARGUMENT, gn_lf_destroy(NULL));
    SDK_CHECK_STATUS("libfuturo.lifecycle.destroy-null-handle",
                     LF_INVALID_ARGUMENT, gn_lf_destroy(&first));
}

int main(void) {
    UnityBegin("tests/sdk/test_libfuturo_provider.c");
    RUN_TEST(provider_lifecycle);
    const int failures = UnityEnd();
    sdk_test_result("sdk-libfuturo-provider", failures, GLUEYNEO_SOURCE_REVISION,
                    GLUEYNEO_CONFIGURATION, GLUEYNEO_COMPILER_ID,
                    GLUEYNEO_COMPILER_VERSION);
    return failures == 0 ? 0 : 1;
}
