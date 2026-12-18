/* SPDX-License-Identifier: MIT */
#include "glueyneo/gn_lf.h"
#include "glueyneo/glueyneo.h"
#include "host/mvs_archive.h"
#include "libfuturo/adapter_private.h"
#include "sdk_private.h"
#include "synthetic_zip.h"
#include "test_support.h"

#include <stdio.h>
#include <stddef.h>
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

    /* The opt-in RGB24 configuration is accepted and returns its own static
     * effective id rather than echoing the caller's pointer. */
    lf_load_request rgb24_request = request;
    rgb24_request.configuration_id = "glueyneo-mvs-v1-rgb24";
    lf_load_result rgb24_result;
    memset(&rgb24_result, 0, sizeof(rgb24_result));
    rgb24_result.struct_size = sizeof(rgb24_result);
    SDK_CHECK_STATUS("libfuturo.load.single-span-rgb24", LF_OK,
                     gn_lf_load(instance, &rgb24_request, &rgb24_result));
    SDK_CHECK_U64("libfuturo.load.single-span-rgb24-loaded", 1u,
                  rgb24_result.loaded);
    SDK_CHECK_TRUE("libfuturo.load.single-span-rgb24-configuration",
                   rgb24_result.effective_configuration_id != NULL &&
                       strcmp(rgb24_result.effective_configuration_id,
                              "glueyneo-mvs-v1-rgb24") == 0);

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
    /* The single-span suite never advances the guest, so the stock destroy is
     * safe; the asserted status keeps a refusal from passing silently. */
    if (instance != NULL)
        SDK_CHECK_STATUS("libfuturo.load.destroy", LF_OK,
                         gn_lf_destroy(&instance));
}

typedef struct {
    uint8_t *game;
    size_t game_size;
    uint8_t *bios;
    size_t bios_size;
} load_multi_fixture;

static int load_multi_fixture_build(load_multi_fixture *fixture) {
    memset(fixture, 0, sizeof(*fixture));
    size_t count = 0u;
    const synthetic_zip_member *members = synthetic_zip_game_members(&count);
    fixture->game = synthetic_zip_make(members, count, &fixture->game_size);
    members = synthetic_zip_bios_members(&count);
    fixture->bios = synthetic_zip_make(members, count, &fixture->bios_size);
    return fixture->game != NULL && fixture->bios != NULL;
}

static void load_multi_fixture_free(load_multi_fixture *fixture) {
    free(fixture->game);
    free(fixture->bios);
    memset(fixture, 0, sizeof(*fixture));
}

static int load_multi_detail_matches(const gn_lf_error_detail *detail,
                                     lf_status status) {
    return detail->struct_size == (uint32_t)sizeof(*detail) &&
           detail->operation == 1u && detail->status == status &&
           detail->reason != 0u && detail->field == 0u &&
           detail->offset == 0u;
}

static void load_multi_span_pair(gn_lf_load_span spans[3],
                                 const load_multi_fixture *fixture) {
    memset(spans, 0, 3u * sizeof(spans[0]));
    for (size_t index = 0u; index < 3u; ++index)
        spans[index].struct_size = sizeof(spans[index]);
    spans[0].role = GN_LF_REGION_BIOS;
    spans[0].data = fixture->bios;
    spans[0].size_bytes = fixture->bios_size;
    spans[1].role = GN_LF_REGION_PROGRAM;
    spans[1].data = fixture->game;
    spans[1].size_bytes = fixture->game_size;
    spans[2].role = GN_LF_REGION_FIXED;
    spans[2].data = fixture->bios;
    spans[2].size_bytes = fixture->bios_size;
}

static void load_multi_route(void) {
    SDK_CASE("libfuturo.load.multi-span");
    load_multi_fixture fixture;
    lf_instance *instance = NULL;
    SDK_CHECK_TRUE("libfuturo.load-multi.fixture",
                   load_multi_fixture_build(&fixture));
    if (fixture.game == NULL || fixture.bios == NULL) goto cleanup;
    SDK_CHECK_STATUS("libfuturo.load-multi.create", LF_OK,
                     gn_lf_create(configuration_id, NULL, &instance));
    if (instance == NULL) goto cleanup;

    gn_lf_load_span spans[3];
    load_multi_span_pair(spans, &fixture);
    gn_lf_load_request_v2 request;
    memset(&request, 0, sizeof(request));
    request.struct_size = sizeof(request);
    request.spans = spans;
    request.span_count = 2u;
    request.configuration_id = configuration_id;

    gn_lf_error_detail detail;
    lf_load_result result;
    memset(&result, 0, sizeof(result));
    result.struct_size = sizeof(result);
    memset(&detail, 0, sizeof(detail));
    SDK_CHECK_STATUS("libfuturo.load-multi.bios-program", LF_OK,
                     gn_lf_load_multi(instance, &request, &result, &detail,
                                      sizeof(detail)));
    SDK_CHECK_U64("libfuturo.load-multi.bios-program-loaded", 1u,
                  result.loaded);
    SDK_CHECK_TRUE("libfuturo.load-multi.bios-program-positive",
                   result.content_size_bytes > 0u);
    SDK_CHECK_TRUE("libfuturo.load-multi.bios-program-configuration",
                   result.effective_configuration_id != NULL &&
                   strcmp(result.effective_configuration_id,
                          configuration_id) == 0);

    /* The same two-span route accepts the opt-in RGB24 configuration and
     * returns the static rgb24 id. */
    gn_lf_load_request_v2 rgb24_request = request;
    rgb24_request.configuration_id = "glueyneo-mvs-v1-rgb24";
    memset(&result, 0, sizeof(result));
    result.struct_size = sizeof(result);
    SDK_CHECK_STATUS("libfuturo.load-multi.rgb24", LF_OK,
                     gn_lf_load_multi(instance, &rgb24_request, &result,
                                      &detail, sizeof(detail)));
    SDK_CHECK_U64("libfuturo.load-multi.rgb24-loaded", 1u, result.loaded);
    SDK_CHECK_TRUE("libfuturo.load-multi.rgb24-configuration",
                   result.effective_configuration_id != NULL &&
                       strcmp(result.effective_configuration_id,
                              "glueyneo-mvs-v1-rgb24") == 0);

    /* The same span set in the opposite order must load identically. */
    spans[0].role = GN_LF_REGION_PROGRAM;
    spans[0].data = fixture.game;
    spans[0].size_bytes = fixture.game_size;
    spans[1].role = GN_LF_REGION_BIOS;
    spans[1].data = fixture.bios;
    spans[1].size_bytes = fixture.bios_size;
    memset(&result, 0, sizeof(result));
    result.struct_size = sizeof(result);
    SDK_CHECK_STATUS("libfuturo.load-multi.program-bios", LF_OK,
                     gn_lf_load_multi(instance, &request, &result, &detail,
                                      sizeof(detail)));
    SDK_CHECK_U64("libfuturo.load-multi.program-bios-loaded", 1u,
                  result.loaded);
    SDK_CHECK_TRUE("libfuturo.load-multi.program-bios-positive",
                   result.content_size_bytes > 0u);

    load_multi_span_pair(spans, &fixture);
    memset(&result, 0, sizeof(result));
    result.struct_size = sizeof(result);

    request.span_count = 1u;
    memset(&detail, 0xcc, sizeof(detail));
    SDK_CHECK_STATUS("libfuturo.load-multi.span-count-one", LF_UNSUPPORTED,
                     gn_lf_load_multi(instance, &request, &result, &detail,
                                      sizeof(detail)));
    SDK_CHECK_TRUE("libfuturo.load-multi.span-count-one-detail",
                   load_multi_detail_matches(&detail, LF_UNSUPPORTED));

    request.span_count = 3u;
    memset(&detail, 0xcc, sizeof(detail));
    SDK_CHECK_STATUS("libfuturo.load-multi.span-count-three", LF_UNSUPPORTED,
                     gn_lf_load_multi(instance, &request, &result, &detail,
                                      sizeof(detail)));
    SDK_CHECK_TRUE("libfuturo.load-multi.span-count-three-detail",
                   load_multi_detail_matches(&detail, LF_UNSUPPORTED));
    request.span_count = 2u;

    spans[1].role = GN_LF_REGION_FIXED;
    spans[1].data = fixture.bios;
    spans[1].size_bytes = fixture.bios_size;
    memset(&detail, 0xcc, sizeof(detail));
    SDK_CHECK_STATUS("libfuturo.load-multi.missing-program", LF_UNSUPPORTED,
                     gn_lf_load_multi(instance, &request, &result, &detail,
                                      sizeof(detail)));
    SDK_CHECK_TRUE("libfuturo.load-multi.missing-program-detail",
                   load_multi_detail_matches(&detail, LF_UNSUPPORTED));

    load_multi_span_pair(spans, &fixture);
    spans[1].role = GN_LF_REGION_BIOS;
    spans[1].data = fixture.bios;
    spans[1].size_bytes = fixture.bios_size;
    memset(&detail, 0xcc, sizeof(detail));
    SDK_CHECK_STATUS("libfuturo.load-multi.duplicate-bios", LF_INVALID_ARGUMENT,
                     gn_lf_load_multi(instance, &request, &result, &detail,
                                      sizeof(detail)));
    SDK_CHECK_TRUE("libfuturo.load-multi.duplicate-bios-detail",
                   load_multi_detail_matches(&detail, LF_INVALID_ARGUMENT));

    load_multi_span_pair(spans, &fixture);
    spans[0].data = NULL;
    memset(&detail, 0xcc, sizeof(detail));
    SDK_CHECK_STATUS("libfuturo.load-multi.null-data", LF_INVALID_ARGUMENT,
                     gn_lf_load_multi(instance, &request, &result, &detail,
                                      sizeof(detail)));
    SDK_CHECK_TRUE("libfuturo.load-multi.null-data-detail",
                   load_multi_detail_matches(&detail, LF_INVALID_ARGUMENT));

    load_multi_span_pair(spans, &fixture);
    spans[0].size_bytes = 0u;
    memset(&detail, 0xcc, sizeof(detail));
    SDK_CHECK_STATUS("libfuturo.load-multi.zero-size", LF_INVALID_ARGUMENT,
                     gn_lf_load_multi(instance, &request, &result, &detail,
                                      sizeof(detail)));
    SDK_CHECK_TRUE("libfuturo.load-multi.zero-size-detail",
                   load_multi_detail_matches(&detail, LF_INVALID_ARGUMENT));

    load_multi_span_pair(spans, &fixture);
    spans[0].role = (gn_lf_region_role)99;
    memset(&detail, 0xcc, sizeof(detail));
    SDK_CHECK_STATUS("libfuturo.load-multi.undefined-role",
                     LF_INVALID_ARGUMENT,
                     gn_lf_load_multi(instance, &request, &result, &detail,
                                      sizeof(detail)));
    SDK_CHECK_TRUE("libfuturo.load-multi.undefined-role-detail",
                   load_multi_detail_matches(&detail, LF_INVALID_ARGUMENT));

    load_multi_span_pair(spans, &fixture);
    spans[0].struct_size = sizeof(spans[0]) - 1u;
    memset(&detail, 0xcc, sizeof(detail));
    SDK_CHECK_STATUS("libfuturo.load-multi.span-struct-size",
                     LF_INVALID_ARGUMENT,
                     gn_lf_load_multi(instance, &request, &result, &detail,
                                      sizeof(detail)));
    SDK_CHECK_TRUE("libfuturo.load-multi.span-struct-size-detail",
                   load_multi_detail_matches(&detail, LF_INVALID_ARGUMENT));

    load_multi_span_pair(spans, &fixture);
    gn_lf_load_request_v2 bad_request = request;
    bad_request.struct_size = sizeof(bad_request) - 1u;
    memset(&detail, 0xcc, sizeof(detail));
    SDK_CHECK_STATUS("libfuturo.load-multi.request-struct-size",
                     LF_INVALID_ARGUMENT,
                     gn_lf_load_multi(instance, &bad_request, &result, &detail,
                                      sizeof(detail)));
    SDK_CHECK_TRUE("libfuturo.load-multi.request-struct-size-detail",
                   load_multi_detail_matches(&detail, LF_INVALID_ARGUMENT));

    /* A record truncated before its `spans` field must be rejected by the
     * declared-size check without reading that field. The buffer ends exactly
     * at the spans offset, so the ASan lane sees any access to `spans`. */
    const size_t truncated_size = offsetof(gn_lf_load_request_v2, spans);
    uint8_t *truncated_request = (uint8_t *)malloc(truncated_size);
    SDK_CHECK_TRUE("libfuturo.load-multi.truncated-request-buffer",
                   truncated_request != NULL);
    if (truncated_request != NULL) {
        const uint32_t declared = (uint32_t)truncated_size;
        memcpy(truncated_request, &declared, sizeof(declared));
        memset(&detail, 0xcc, sizeof(detail));
        SDK_CHECK_STATUS("libfuturo.load-multi.truncated-request-struct-size",
                         LF_INVALID_ARGUMENT,
                         gn_lf_load_multi(
                             instance,
                             (const gn_lf_load_request_v2 *)truncated_request,
                             &result, &detail, sizeof(detail)));
        SDK_CHECK_TRUE(
            "libfuturo.load-multi.truncated-request-struct-size-detail",
            load_multi_detail_matches(&detail, LF_INVALID_ARGUMENT));
        free(truncated_request);
    }

    gn_lf_error_detail untouched;
    memset(&untouched, 0xcc, sizeof(untouched));
    gn_lf_error_detail detail_copy = untouched;
    SDK_CHECK_STATUS("libfuturo.load-multi.detail-size", LF_INVALID_ARGUMENT,
                     gn_lf_load_multi(instance, &request, &result, &detail_copy,
                                      sizeof(detail_copy) - 1u));
    SDK_CHECK_TRUE("libfuturo.load-multi.detail-size-untouched",
                   memcmp(&detail_copy, &untouched, sizeof(untouched)) == 0);

    uint8_t corrupt[32];
    memset(corrupt, 0, sizeof(corrupt));
    load_multi_span_pair(spans, &fixture);
    spans[1].data = corrupt;
    spans[1].size_bytes = sizeof(corrupt);
    memset(&detail, 0xcc, sizeof(detail));
    SDK_CHECK_STATUS("libfuturo.load-multi.corrupt-game",
                     LF_INVALID_ARGUMENT,
                     gn_lf_load_multi(instance, &request, &result, &detail,
                                      sizeof(detail)));
    SDK_CHECK_TRUE("libfuturo.load-multi.corrupt-game-detail",
                   load_multi_detail_matches(&detail, LF_INVALID_ARGUMENT));
    SDK_CHECK_U64("libfuturo.load-multi.corrupt-game-reason",
                  GN_MVS_ARCHIVE_MALFORMED, detail.reason);

cleanup:
    load_multi_fixture_free(&fixture);
    /* The multi-span suite loads but never advances, so the stock destroy is
     * safe; the asserted status keeps a refusal from passing silently. */
    if (instance != NULL)
        SDK_CHECK_STATUS("libfuturo.load-multi.destroy", LF_OK,
                         gn_lf_destroy(&instance));
}

/* A rejected load must leave the caller result payload, the native state
 * bytes, the save observation (load generation and dirty flags) and the
 * provider-to-native handle association byte-identical. */
static int load_preservation_holds(
    lf_instance *instance, gn_instance *native, const lf_load_result *result,
    const lf_load_result *sentinel, const uint8_t *state, size_t state_size,
    const gn_test_save_observation *before) {
    if (!load_result_payload_is_sentinel(result, sentinel)) return 0;
    if (gn_lf_test_native_instance(instance) != native) return 0;
    size_t capacity = 0u;
    if (gn_state_capacity_v1(native, &capacity) != GN_STATUS_OK ||
        capacity != state_size)
        return 0;
    uint8_t *current = (uint8_t *)malloc(capacity);
    if (current == NULL) return 0;
    size_t written = 0u;
    gn_state_detail_v1 detail;
    const int captured =
        gn_state_capture_v1(native, current, capacity, &written, &detail,
                            sizeof(detail)) == GN_STATUS_OK &&
        written == state_size && memcmp(current, state, state_size) == 0;
    free(current);
    if (!captured) return 0;
    gn_test_save_observation after;
    if (gn_test_save_observe(native, &after) != GN_STATUS_OK) return 0;
    return memcmp(&after, before, sizeof(after)) == 0;
}

static void load_failed_preservation(void) {
    SDK_CASE("libfuturo.load.failed-preservation");
    lf_instance *instance = NULL;
    size_t bundle_size = 0u;
    uint8_t *bundle = load_public_bundle(&bundle_size);
    uint8_t *state = NULL;
    size_t state_size = 0u;
    size_t state_capacity = 0u;
    uint8_t *snapshot = NULL;
    uint8_t *before_image = NULL;
    uint8_t *after_image = NULL;
    load_multi_fixture replacement;
    memset(&replacement, 0, sizeof(replacement));
    gn_test_save_observation before;
    lf_load_result result;
    lf_load_result sentinel;
    SDK_CHECK_TRUE("libfuturo.preservation.bundle", bundle != NULL);
    if (bundle == NULL) goto cleanup;
    SDK_CHECK_STATUS("libfuturo.preservation.create", LF_OK,
                     gn_lf_create(configuration_id, NULL, &instance));
    if (instance == NULL) goto cleanup;

    lf_load_request request;
    memset(&request, 0, sizeof(request));
    request.struct_size = sizeof(request);
    request.content_data = bundle;
    request.content_size_bytes = bundle_size;
    request.configuration_id = configuration_id;
    memset(&result, 0, sizeof(result));
    result.struct_size = sizeof(result);
    SDK_CHECK_STATUS("libfuturo.preservation.initial-load", LF_OK,
                     gn_lf_load(instance, &request, &result));
    if (result.loaded != 1u) goto cleanup;

    gn_instance *const native = gn_lf_test_native_instance(instance);
    SDK_CHECK_TRUE("libfuturo.preservation.native", native != NULL);
    if (native == NULL) goto cleanup;
    SDK_CHECK_STATUS("libfuturo.preservation.state-capacity", GN_STATUS_OK,
                     gn_state_capacity_v1(native, &state_capacity));
    state = (uint8_t *)malloc(state_capacity);
    SDK_CHECK_TRUE("libfuturo.preservation.state-buffer", state != NULL);
    if (state == NULL) goto cleanup;
    gn_state_detail_v1 state_detail;
    SDK_CHECK_STATUS("libfuturo.preservation.state-capture", GN_STATUS_OK,
                     gn_state_capture_v1(native, state, state_capacity,
                                         &state_size, &state_detail,
                                         sizeof(state_detail)));
    SDK_CHECK_STATUS("libfuturo.preservation.state-observe", GN_STATUS_OK,
                     gn_test_save_observe(native, &before));
    load_sentinel_result(&sentinel);

    uint8_t malformed[16];
    memcpy(malformed, "GNMV", 4u);
    load_write_u32_be(malformed + 4u, GN_MVS_MANIFEST_VERSION_ZOOM);
    load_write_u32_be(malformed + 8u, GN_MVS_PROFILE_MSX);
    load_write_u32_be(malformed + 12u, GN_MVS_V3_MAX_REGIONS);
    lf_load_request bad_request = request;
    bad_request.content_data = malformed;
    bad_request.content_size_bytes = sizeof(malformed);
    result = sentinel;
    SDK_CHECK_STATUS("libfuturo.preservation.malformed", LF_INVALID_ARGUMENT,
                     gn_lf_load(instance, &bad_request, &result));
    SDK_CHECK_TRUE("libfuturo.preservation.malformed-preserved",
                   load_preservation_holds(instance, native, &result, &sentinel,
                                           state, state_size, &before));

    uint8_t version_two[16u + 7u * 12u + 7u];
    load_build_version_two(version_two);
    bad_request = request;
    bad_request.content_data = version_two;
    bad_request.content_size_bytes = sizeof(version_two);
    result = sentinel;
    SDK_CHECK_STATUS("libfuturo.preservation.version-two", LF_UNSUPPORTED,
                     gn_lf_load(instance, &bad_request, &result));
    SDK_CHECK_TRUE("libfuturo.preservation.version-two-preserved",
                   load_preservation_holds(instance, native, &result, &sentinel,
                                           state, state_size, &before));

    bad_request = request;
    bad_request.configuration_id = "glueyneo-mvs-v2";
    result = sentinel;
    SDK_CHECK_STATUS("libfuturo.preservation.unknown-configuration",
                     LF_INVALID_ARGUMENT,
                     gn_lf_load(instance, &bad_request, &result));
    SDK_CHECK_TRUE("libfuturo.preservation.unknown-configuration-preserved",
                   load_preservation_holds(instance, native, &result, &sentinel,
                                           state, state_size, &before));

    /* The shared parser passes roles through; the native loader rejects the
     * unsupported role before it commits a candidate image. */
    uint8_t saved_role[4];
    memcpy(saved_role, bundle + 16u, sizeof(saved_role));
    load_write_u32_be(bundle + 16u, 99u);
    result = sentinel;
    SDK_CHECK_STATUS("libfuturo.preservation.native-role-rejection",
                     LF_LIMIT_EXCEEDED,
                     gn_lf_load(instance, &request, &result));
    SDK_CHECK_TRUE("libfuturo.preservation.native-role-rejection-preserved",
                   load_preservation_holds(instance, native, &result, &sentinel,
                                           state, state_size, &before));
    memcpy(bundle + 16u, saved_role, sizeof(saved_role));

    /* Two defined roles that are not the BIOS/PROGRAM pair are unsupported
     * before the archive normalizer is entered. */
    gn_lf_load_span spans[2];
    memset(spans, 0, sizeof(spans));
    for (size_t index = 0u; index < 2u; ++index)
        spans[index].struct_size = sizeof(spans[index]);
    spans[0].role = GN_LF_REGION_PROGRAM;
    spans[0].data = bundle;
    spans[0].size_bytes = bundle_size;
    spans[1].role = GN_LF_REGION_FIXED;
    spans[1].data = bundle;
    spans[1].size_bytes = bundle_size;
    gn_lf_load_request_v2 multi_request;
    memset(&multi_request, 0, sizeof(multi_request));
    multi_request.struct_size = sizeof(multi_request);
    multi_request.spans = spans;
    multi_request.span_count = 2u;
    multi_request.configuration_id = configuration_id;
    gn_lf_error_detail detail;
    memset(&detail, 0, sizeof(detail));
    result = sentinel;
    SDK_CHECK_STATUS("libfuturo.preservation.multi-missing-bios",
                     LF_UNSUPPORTED,
                     gn_lf_load_multi(instance, &multi_request, &result,
                                      &detail, sizeof(detail)));
    SDK_CHECK_TRUE("libfuturo.preservation.multi-missing-bios-preserved",
                   load_preservation_holds(instance, native, &result, &sentinel,
                                           state, state_size, &before));

    uint8_t corrupt[32];
    memset(corrupt, 0, sizeof(corrupt));
    spans[1].role = GN_LF_REGION_BIOS;
    spans[0].data = corrupt;
    spans[0].size_bytes = sizeof(corrupt);
    spans[1].data = corrupt;
    spans[1].size_bytes = sizeof(corrupt);
    result = sentinel;
    SDK_CHECK_STATUS("libfuturo.preservation.multi-corrupt-game",
                     LF_INVALID_ARGUMENT,
                     gn_lf_load_multi(instance, &multi_request, &result,
                                      &detail, sizeof(detail)));
    SDK_CHECK_TRUE("libfuturo.preservation.multi-corrupt-game-preserved",
                   load_preservation_holds(instance, native, &result, &sentinel,
                                           state, state_size, &before));

    /* A dirty save lineage refuses replacement through the multi-span route
     * with the exact host-work-pending reason. A successful restore of the
     * instance's own captured state is the documented way to dirty the
     * lineage without executing the guest. */
    size_t snapshot_size = 0u;
    SDK_CHECK_STATUS("libfuturo.preservation.snapshot-size", LF_OK,
                     gn_lf_get_snapshot_size(instance, &snapshot_size));
    snapshot = (uint8_t *)malloc(snapshot_size);
    SDK_CHECK_TRUE("libfuturo.preservation.snapshot-buffer",
                   snapshot != NULL);
    if (snapshot == NULL) goto cleanup;
    SDK_CHECK_STATUS("libfuturo.preservation.snapshot-capture", LF_OK,
                     gn_lf_capture_snapshot(instance, snapshot,
                                            snapshot_size));
    SDK_CHECK_STATUS("libfuturo.preservation.snapshot-restore", LF_OK,
                     gn_lf_restore_snapshot(instance, snapshot,
                                            snapshot_size));

    SDK_CHECK_TRUE("libfuturo.preservation.replacement-fixture",
                   load_multi_fixture_build(&replacement));
    if (replacement.game == NULL || replacement.bios == NULL) goto cleanup;
    gn_lf_load_span replacement_spans[3];
    load_multi_span_pair(replacement_spans, &replacement);
    gn_lf_load_request_v2 replacement_request;
    memset(&replacement_request, 0, sizeof(replacement_request));
    replacement_request.struct_size = sizeof(replacement_request);
    replacement_request.spans = replacement_spans;
    replacement_request.span_count = 2u;
    replacement_request.configuration_id = configuration_id;

    before_image = (uint8_t *)malloc(snapshot_size);
    after_image = (uint8_t *)malloc(snapshot_size);
    SDK_CHECK_TRUE("libfuturo.preservation.replacement-image-buffers",
                   before_image != NULL && after_image != NULL);
    if (before_image == NULL || after_image == NULL) goto cleanup;
    SDK_CHECK_STATUS("libfuturo.preservation.replacement-image-before", LF_OK,
                     gn_lf_capture_snapshot(instance, before_image,
                                            snapshot_size));
    result = sentinel;
    memset(&detail, 0, sizeof(detail));
    SDK_CHECK_STATUS("libfuturo.preservation.multi-host-work-pending",
                     LF_INVALID_ARGUMENT,
                     gn_lf_load_multi(instance, &replacement_request, &result,
                                      &detail, sizeof(detail)));
    SDK_CHECK_U64("libfuturo.preservation.multi-host-work-pending-reason",
                  GN_MVS_SAVE_REASON_HOST_WORK_PENDING, detail.reason);
    SDK_CHECK_TRUE("libfuturo.preservation.multi-host-work-pending-preserved",
                   load_result_payload_is_sentinel(&result, &sentinel));
    SDK_CHECK_STATUS("libfuturo.preservation.replacement-image-after", LF_OK,
                     gn_lf_capture_snapshot(instance, after_image,
                                            snapshot_size));
    SDK_CHECK_TRUE("libfuturo.preservation.replacement-image-identical",
                   memcmp(before_image, after_image, snapshot_size) == 0);
    size_t still_required = 0u;
    SDK_CHECK_STATUS("libfuturo.preservation.replacement-handle-usable", LF_OK,
                     gn_lf_get_snapshot_size(instance, &still_required));
    SDK_CHECK_U64("libfuturo.preservation.replacement-handle-size",
                  snapshot_size, still_required);

cleanup:
    free(after_image);
    free(before_image);
    free(snapshot);
    load_multi_fixture_free(&replacement);
    free(state);
    free(bundle);
    /* The successful self-restore in the replacement case dirtied the save
     * lineage; only the explicit discard can release this instance. A clean
     * early exit still succeeds through the same call. */
    if (instance != NULL) {
        gn_lf_lifecycle_result lifecycle;
        gn_lf_error_detail lifecycle_detail;
        memset(&lifecycle, 0, sizeof(lifecycle));
        lifecycle.struct_size = sizeof(lifecycle);
        memset(&lifecycle_detail, 0, sizeof(lifecycle_detail));
        SDK_CHECK_STATUS(
            "libfuturo.preservation.discard", LF_OK,
            gn_lf_destroy_checked_v1(&instance, GN_LF_LIFECYCLE_ALLOW_DISCARD,
                                     1u, &lifecycle, sizeof(lifecycle),
                                     &lifecycle_detail,
                                     sizeof(lifecycle_detail)));
    }
}

int main(int argc, char **argv) {
    const char *suite = argc > 1 ? argv[1] : "load";
    UnityBegin("tests/sdk/test_libfuturo_load.c");
    if (strcmp(suite, "load") == 0) {
        RUN_TEST(load_single_span);
    } else if (strcmp(suite, "load-multi") == 0) {
        RUN_TEST(load_multi_route);
    } else if (strcmp(suite, "preservation") == 0) {
        RUN_TEST(load_failed_preservation);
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
