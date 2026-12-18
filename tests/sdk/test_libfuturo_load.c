/* SPDX-License-Identifier: MIT */
#include "glueyneo/gn_lf.h"
#include "glueyneo/glueyneo.h"
#include "libfuturo/adapter_private.h"
#include "test_support.h"

#include <stdio.h>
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

extern size_t public_save_guest_size(void);
extern int public_save_guest_build(uint8_t *bundle, size_t capacity);

void setUp(void) {}
void tearDown(void) {}

static const char *const configuration_id = "glueyneo-mvs-v1";

static void load_write_u32_be(uint8_t *bytes, uint32_t value) {
    bytes[0] = (uint8_t)(value >> 24);
    bytes[1] = (uint8_t)(value >> 16);
    bytes[2] = (uint8_t)(value >> 8);
    bytes[3] = (uint8_t)value;
}

static uint8_t *load_public_bundle(size_t *out_size) {
    const size_t size = public_save_guest_size();
    if (out_size == NULL || size == 0u) return NULL;
    uint8_t *bundle = (uint8_t *)malloc(size);
    if (bundle == NULL || !public_save_guest_build(bundle, size)) {
        free(bundle);
        return NULL;
    }
    *out_size = size;
    return bundle;
}

/* A structurally valid version-2 bundle: the shared parser accepts it, and the
 * adapter must refuse it because only the v3 (Y-zoom) manifest is supported. */
static void load_build_version_two(uint8_t bytes[16u + 7u * 12u + 7u]) {
    memcpy(bytes, "GNMV", 4u);
    load_write_u32_be(bytes + 4u, GN_MVS_MANIFEST_VERSION);
    load_write_u32_be(bytes + 8u, GN_MVS_PROFILE_MSX);
    load_write_u32_be(bytes + 12u, GN_MVS_MAX_REGIONS);
    size_t cursor = 16u;
    for (uint32_t index = 0u; index < GN_MVS_MAX_REGIONS; ++index) {
        load_write_u32_be(bytes + cursor, index + 1u);
        load_write_u32_be(bytes + cursor + 4u, 0u);
        load_write_u32_be(bytes + cursor + 8u, 1u);
        cursor += 12u;
        bytes[cursor] = 0x5au;
        cursor += 1u;
    }
}

static void load_sentinel_result(lf_load_result *result) {
    memset(result, 0xaa, sizeof(*result));
    result->struct_size = sizeof(*result);
}

static int load_result_payload_is_sentinel(const lf_load_result *result,
                                           const lf_load_result *sentinel) {
    return result->loaded == sentinel->loaded &&
           result->content_size_bytes == sentinel->content_size_bytes &&
           result->effective_configuration_id ==
               sentinel->effective_configuration_id;
}

static void load_single_span(void) {
    SDK_CASE("libfuturo.load.single-span");
    lf_instance *instance = NULL;
    size_t bundle_size = 0u;
    uint8_t *bundle = load_public_bundle(&bundle_size);
    SDK_CHECK_TRUE("libfuturo.load.bundle-built", bundle != NULL);
    SDK_CHECK_STATUS("libfuturo.load.create", LF_OK,
                     gn_lf_create(configuration_id, NULL, &instance));
    if (instance == NULL || bundle == NULL) goto cleanup;

    lf_load_request request;
    memset(&request, 0, sizeof(request));
    request.struct_size = sizeof(request);
    request.content_data = bundle;
    request.content_size_bytes = bundle_size;
    request.configuration_id = configuration_id;
    lf_load_result result;
    memset(&result, 0, sizeof(result));
    result.struct_size = sizeof(result);
    SDK_CHECK_STATUS("libfuturo.load.single-span-ok", LF_OK,
                     gn_lf_load(instance, &request, &result));
    SDK_CHECK_U64("libfuturo.load.single-span-loaded", 1u, result.loaded);
    SDK_CHECK_U64("libfuturo.load.single-span-size", bundle_size,
                  result.content_size_bytes);
    SDK_CHECK_TRUE("libfuturo.load.single-span-configuration",
                   result.effective_configuration_id != NULL &&
                   strcmp(result.effective_configuration_id,
                          configuration_id) == 0);

    lf_load_result sentinel;
    load_sentinel_result(&sentinel);
    lf_load_result rejected;

    rejected = sentinel;
    SDK_CHECK_STATUS("libfuturo.load.null-instance", LF_INVALID_ARGUMENT,
                     gn_lf_load(NULL, &request, &rejected));
    SDK_CHECK_TRUE("libfuturo.load.null-instance-preserved",
                   load_result_payload_is_sentinel(&rejected, &sentinel));

    rejected = sentinel;
    SDK_CHECK_STATUS("libfuturo.load.null-request", LF_INVALID_ARGUMENT,
                     gn_lf_load(instance, NULL, &rejected));
    SDK_CHECK_TRUE("libfuturo.load.null-request-preserved",
                   load_result_payload_is_sentinel(&rejected, &sentinel));

    SDK_CHECK_STATUS("libfuturo.load.null-out", LF_INVALID_ARGUMENT,
                     gn_lf_load(instance, &request, NULL));

    lf_load_request bad_request = request;
    bad_request.struct_size = sizeof(bad_request) - 1u;
    rejected = sentinel;
    SDK_CHECK_STATUS("libfuturo.load.request-struct-size",
                     LF_INVALID_ARGUMENT,
                     gn_lf_load(instance, &bad_request, &rejected));
    SDK_CHECK_TRUE("libfuturo.load.request-struct-size-preserved",
                   load_result_payload_is_sentinel(&rejected, &sentinel));

    rejected = sentinel;
    rejected.struct_size = 0u;
    SDK_CHECK_STATUS("libfuturo.load.result-struct-size",
                     LF_INVALID_ARGUMENT,
                     gn_lf_load(instance, &request, &rejected));
    SDK_CHECK_TRUE("libfuturo.load.result-struct-size-preserved",
                   load_result_payload_is_sentinel(&rejected, &sentinel));

    bad_request = request;
    bad_request.content_data = NULL;
    rejected = sentinel;
    SDK_CHECK_STATUS("libfuturo.load.null-data", LF_INVALID_ARGUMENT,
                     gn_lf_load(instance, &bad_request, &rejected));
    SDK_CHECK_TRUE("libfuturo.load.null-data-preserved",
                   load_result_payload_is_sentinel(&rejected, &sentinel));

    bad_request = request;
    bad_request.content_size_bytes = 0u;
    rejected = sentinel;
    SDK_CHECK_STATUS("libfuturo.load.zero-size", LF_INVALID_ARGUMENT,
                     gn_lf_load(instance, &bad_request, &rejected));
    SDK_CHECK_TRUE("libfuturo.load.zero-size-preserved",
                   load_result_payload_is_sentinel(&rejected, &sentinel));

    bad_request = request;
    bad_request.configuration_id = "glueyneo-mvs-v2";
    rejected = sentinel;
    SDK_CHECK_STATUS("libfuturo.load.unknown-configuration",
                     LF_INVALID_ARGUMENT,
                     gn_lf_load(instance, &bad_request, &rejected));
    SDK_CHECK_TRUE("libfuturo.load.unknown-configuration-preserved",
                   load_result_payload_is_sentinel(&rejected, &sentinel));

    uint8_t malformed[16];
    memcpy(malformed, "GNMV", 4u);
    load_write_u32_be(malformed + 4u, GN_MVS_MANIFEST_VERSION_ZOOM);
    load_write_u32_be(malformed + 8u, GN_MVS_PROFILE_MSX);
    load_write_u32_be(malformed + 12u, GN_MVS_V3_MAX_REGIONS);
    bad_request = request;
    bad_request.content_data = malformed;
    bad_request.content_size_bytes = sizeof(malformed);
    rejected = sentinel;
    SDK_CHECK_STATUS("libfuturo.load.malformed", LF_INVALID_ARGUMENT,
                     gn_lf_load(instance, &bad_request, &rejected));
    SDK_CHECK_TRUE("libfuturo.load.malformed-preserved",
                   load_result_payload_is_sentinel(&rejected, &sentinel));

    uint8_t version_two[16u + 7u * 12u + 7u];
    load_build_version_two(version_two);
    bad_request = request;
    bad_request.content_data = version_two;
    bad_request.content_size_bytes = sizeof(version_two);
    rejected = sentinel;
    SDK_CHECK_STATUS("libfuturo.load.version-two", LF_UNSUPPORTED,
                     gn_lf_load(instance, &bad_request, &rejected));
    SDK_CHECK_TRUE("libfuturo.load.version-two-preserved",
                   load_result_payload_is_sentinel(&rejected, &sentinel));

cleanup:
    free(bundle);
    if (instance != NULL) (void)gn_lf_destroy(&instance);
}

int main(int argc, char **argv) {
    const char *suite = argc > 1 ? argv[1] : "load";
    UnityBegin("tests/sdk/test_libfuturo_load.c");
    if (strcmp(suite, "load") == 0) {
        RUN_TEST(load_single_span);
    } else {
        (void)fprintf(stderr, "unknown suite: %s\n", suite);
        return 2;
    }
    const int failures = UnityEnd();
    sdk_test_result(suite, failures, GLUEYNEO_SOURCE_REVISION,
                    GLUEYNEO_CONFIGURATION, GLUEYNEO_COMPILER_ID,
                    GLUEYNEO_COMPILER_VERSION);
    return failures == 0 ? 0 : 1;
}
