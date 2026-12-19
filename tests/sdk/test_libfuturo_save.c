/* SPDX-License-Identifier: MIT */
#include "glueyneo/gn_lf.h"
#include "glueyneo/glueyneo.h"
#include "libfuturo/adapter_private.h"
#include "save_fixture.h"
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

static const char *const profile_id = "glueyneo-mvs-v1";
static const char *const configuration_id = "glueyneo-mvs-v1";
static const char *const rgb24_configuration_id = "glueyneo-mvs-v1-rgb24";

enum {
    SAVE_VIDEO_WIDTH = 320,
    SAVE_VIDEO_HEIGHT = 224,
    SAVE_VIDEO_STRIDE = 1280,
    SAVE_VIDEO_BYTES = 1280 * 224,
    SAVE_AUDIO_SAMPLES = 1624,
    SAVE_SNAPSHOT_CANARY_BYTES = 16
};

/* The six SRAM offsets and the two byte patterns the public save guest writes.
 * They match tests/sdk/save_fixture.c and tests/fixture/public_save_guest.c. */
static const uint32_t save_sram_offsets[SAVE_FIXTURE_OUTPUT_COUNT] = {
    0u, 1u, 0x1234u, 0x1235u, 0xfffeu, 0xffffu};
static const uint8_t save_expected_a[SAVE_FIXTURE_OUTPUT_COUNT] = {
    0x12u, 0x34u, 0x56u, 0x78u, 0x9au, 0xbcu};
static const uint8_t save_expected_b[SAVE_FIXTURE_OUTPUT_COUNT] = {
    0xa1u, 0xb2u, 0xc3u, 0xd4u, 0xe5u, 0xf6u};

typedef struct {
    uint8_t *video;
    int16_t *audio;
} save_buffers;

static uint8_t *save_public_bundle(size_t *out_size) {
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

static lf_status save_load_config(lf_instance *instance, const uint8_t *bundle,
                                  size_t bundle_size,
                                  const char *configuration) {
    lf_load_request request;
    memset(&request, 0, sizeof(request));
    request.struct_size = sizeof(request);
    request.content_data = bundle;
    request.content_size_bytes = bundle_size;
    request.configuration_id = configuration;
    lf_load_result result;
    memset(&result, 0, sizeof(result));
    result.struct_size = sizeof(result);
    return gn_lf_load(instance, &request, &result);
}

static lf_status save_load_public(lf_instance *instance, const uint8_t *bundle,
                                  size_t bundle_size) {
    return save_load_config(instance, bundle, bundle_size, configuration_id);
}

static int save_buffers_alloc(save_buffers *buffers) {
    memset(buffers, 0, sizeof(*buffers));
    buffers->video = (uint8_t *)malloc(SAVE_VIDEO_BYTES);
    buffers->audio =
        (int16_t *)malloc((size_t)SAVE_AUDIO_SAMPLES * sizeof(int16_t));
    if (buffers->video == NULL || buffers->audio == NULL) {
        free(buffers->video);
        free(buffers->audio);
        memset(buffers, 0, sizeof(*buffers));
        return 0;
    }
    return 1;
}

static void save_buffers_free(save_buffers *buffers) {
    free(buffers->video);
    free(buffers->audio);
    memset(buffers, 0, sizeof(*buffers));
}

static lf_status save_advance(lf_instance *instance,
                              const save_buffers *buffers, uint32_t units,
                              lf_run_result *out) {
    lf_run_request request;
    memset(&request, 0, sizeof(request));
    request.struct_size = sizeof(request);
    request.work_units = units;
    request.video_data = buffers->video;
    request.video_capacity_bytes = SAVE_VIDEO_BYTES;
    request.video_stride_bytes = SAVE_VIDEO_STRIDE;
    request.audio_data = buffers->audio;
    request.audio_capacity_samples = SAVE_AUDIO_SAMPLES;
    memset(out, 0, sizeof(*out));
    out->struct_size = sizeof(*out);
    return gn_lf_advance(instance, &request, out);
}

static lf_status save_set_input(lf_instance *instance, uint32_t buttons) {
    lf_input input;
    memset(&input, 0, sizeof(input));
    input.struct_size = sizeof(input);
    input.buttons = buttons;
    return gn_lf_set_input(instance, &input);
}

static uint32_t save_read_u32_be(const uint8_t *bytes) {
    return ((uint32_t)bytes[0] << 24) | ((uint32_t)bytes[1] << 16) |
           ((uint32_t)bytes[2] << 8) | (uint32_t)bytes[3];
}

static int save_bytes_are(const uint8_t *bytes, size_t size, uint8_t value) {
    for (size_t index = 0u; index < size; ++index) {
        if (bytes[index] != value) return 0;
    }
    return 1;
}

static uint8_t *save_alloc_bytes(size_t size) {
    return (uint8_t *)malloc(size == 0u ? 1u : size);
}

/* A copy of the public bundle whose BIOS entry starts with a NOP followed by
 * an unsupported instruction, so the first advance completes the NOP and then
 * latches a guest fault. Loading succeeds. */
static uint8_t *save_faulting_bundle(size_t *out_size) {
    uint8_t *bundle = save_public_bundle(out_size);
    if (bundle == NULL) return NULL;
    const uint32_t region_count = save_read_u32_be(bundle + 12u);
    const size_t entry =
        16u + (size_t)region_count * 12u + (size_t)0x100u;
    if (entry + 4u > *out_size) {
        free(bundle);
        return NULL;
    }
    bundle[entry] = 0x4eu;
    bundle[entry + 1u] = 0x71u;
    bundle[entry + 2u] = 0xffu;
    bundle[entry + 3u] = 0xffu;
    return bundle;
}

static uint8_t *save_capture_exact(lf_instance *instance, size_t size) {
    uint8_t *bytes = save_alloc_bytes(size);
    if (bytes == NULL) return NULL;
    if (gn_lf_capture_snapshot(instance, bytes, size) != LF_OK) {
        free(bytes);
        return NULL;
    }
    return bytes;
}

/* The native save query is the independent observer for dirty, the startup
 * gate and the scope binding. It adds no provider call. */
static int save_native_query(lf_instance *instance,
                             gn_mvs_save_info_v1 *out_info) {
    gn_mvs_save_detail_v1 detail;
    memset(&detail, 0, sizeof(detail));
    memset(out_info, 0, sizeof(*out_info));
    return gn_mvs_save_query_v1(gn_lf_test_native_instance(instance), out_info,
                                sizeof(*out_info), &detail,
                                sizeof(detail)) == GN_STATUS_OK;
}

static int save_native_dirty(lf_instance *instance, uint8_t *out_dirty) {
    gn_mvs_save_info_v1 info;
    if (!save_native_query(instance, &info)) return 0;
    *out_dirty = info.dirty;
    return 1;
}

static lf_status save_export(lf_instance *instance, void *destination,
                             size_t capacity_bytes, size_t *extent_bytes,
                             gn_lf_save_receipt *receipt,
                             gn_lf_error_detail *detail) {
    memset(receipt, 0, sizeof(*receipt));
    memset(detail, 0, sizeof(*detail));
    return gn_lf_save_export_v1(instance, destination, capacity_bytes,
                                extent_bytes, receipt, sizeof(*receipt),
                                detail, sizeof(*detail));
}

static lf_status save_ack(lf_instance *instance,
                          const gn_lf_save_receipt *receipt,
                          gn_lf_error_detail *detail) {
    memset(detail, 0, sizeof(*detail));
    return gn_lf_save_ack_v1(instance, receipt, sizeof(*receipt), detail,
                             sizeof(*detail));
}

static int save_scope_is_nonzero(const uint8_t scope[16]) {
    uint8_t combined = 0u;
    for (size_t index = 0u; index < 16u; ++index) combined |= scope[index];
    return combined != 0u;
}

/* The six diagnostic SRAM bytes inside a canonical GNSV payload. */
static int save_payload_matches(
    const uint8_t *envelope,
    const uint8_t expected[SAVE_FIXTURE_OUTPUT_COUNT]) {
    for (size_t index = 0u; index < SAVE_FIXTURE_OUTPUT_COUNT; ++index) {
        if (envelope[GN_MVS_SAVE_HEADER_V1_BYTES + save_sram_offsets[index]] !=
            expected[index])
            return 0;
    }
    return 1;
}

static int save_live_sram_matches(
    lf_instance *instance,
    const uint8_t expected[SAVE_FIXTURE_OUTPUT_COUNT]) {
    uint8_t sram[SAVE_FIXTURE_OUTPUT_COUNT];
    if (!save_fixture_read_sram(gn_lf_test_native_instance(instance), sram))
        return 0;
    return memcmp(sram, expected, sizeof(sram)) == 0;
}

static lf_status save_copy_media(lf_instance *instance, uint8_t *destination,
                                 size_t capacity_bytes, lf_media_info *out) {
    memset(out, 0, sizeof(*out));
    out->struct_size = sizeof(*out);
    return gn_lf_copy_media(instance, destination, capacity_bytes, out);
}

/* A counting allocator around libc's malloc/free. The provider record, the
 * RGB24 staging span and the media mirror all come from these callbacks, so a
 * balanced pair of counts proves no provider allocation leaked across a
 * refusal or a successful lifecycle transition. */
typedef struct {
    size_t allocations;
    size_t deallocations;
} save_allocator;

static void *save_test_allocate(void *context, size_t bytes) {
    save_allocator *allocator = (save_allocator *)context;
    void *allocation = malloc(bytes);
    if (allocation != NULL) ++allocator->allocations;
    return allocation;
}

static void save_test_deallocate(void *context, void *allocation) {
    save_allocator *allocator = (save_allocator *)context;
    if (allocation != NULL) ++allocator->deallocations;
    free(allocation);
}

static lf_status save_create_counted(save_allocator *allocator,
                                     lf_instance **out) {
    lf_create_options options;
    memset(&options, 0, sizeof(options));
    options.struct_size = sizeof(options);
    options.allocate = save_test_allocate;
    options.deallocate = save_test_deallocate;
    options.allocator_context = allocator;
    return gn_lf_create(profile_id, &options, out);
}

/* An exactly 8-byte allocator context. The provider record tag lives at offset
 * 8 of `struct lf_instance`, so an `owned` slot aimed at `allocator_context`
 * makes the tag read run one past this object: that interior-pointer case is
 * genuinely out of bounds. The destroy contract makes such a slot invalid
 * caller use with unspecified behavior, so the case is documented below and
 * deliberately not exercised. */
typedef struct {
    size_t deallocations;
} save_tiny_allocator;

static void *save_tiny_allocate(void *context, size_t bytes) {
    (void)context;
    return malloc(bytes);
}

static void save_tiny_deallocate(void *context, void *allocation) {
    save_tiny_allocator *allocator = (save_tiny_allocator *)context;
    if (allocation != NULL) ++allocator->deallocations;
    free(allocation);
}

static lf_status save_create_tiny(save_tiny_allocator *allocator,
                                  lf_instance **out) {
    lf_create_options options;
    memset(&options, 0, sizeof(options));
    options.struct_size = sizeof(options);
    options.allocate = save_tiny_allocate;
    options.deallocate = save_tiny_deallocate;
    options.allocator_context = allocator;
    return gn_lf_create(profile_id, &options, out);
}

/* A caller result record must be pre-initialized with its exact struct size;
 * the sentinel pending value proves a refusal never writes the record. */
static void save_lifecycle_result_sentinel(gn_lf_lifecycle_result *result) {
    result->struct_size = (uint32_t)sizeof(*result);
    result->discarded_pending = UINT32_C(0xffffffff);
}

static lf_status save_destroy_checked(lf_instance **instance,
                                      gn_lf_lifecycle_policy policy,
                                      uint32_t host_work_resolved,
                                      gn_lf_lifecycle_result *out,
                                      gn_lf_error_detail *detail) {
    return gn_lf_destroy_checked_v1(instance, policy, host_work_resolved, out,
                                    sizeof(*out), detail, sizeof(*detail));
}

static lf_status save_unload_checked(lf_instance *instance,
                                     gn_lf_lifecycle_policy policy,
                                     uint32_t host_work_resolved,
                                     gn_lf_lifecycle_result *out,
                                     gn_lf_error_detail *detail) {
    return gn_lf_unload_checked_v1(instance, policy, host_work_resolved, out,
                                   sizeof(*out), detail, sizeof(*detail));
}

/* Resolve pending core SRAM through the documented host protocol: export the
 * canonical envelope and ack the exact latest receipt. */
static lf_status save_resolve_pending(lf_instance *instance) {
    uint8_t *envelope = save_alloc_bytes(GN_MVS_SAVE_ENVELOPE_V1_BYTES);
    if (envelope == NULL) return LF_RESOURCE_EXHAUSTED;
    size_t extent = 0u;
    gn_lf_save_receipt receipt;
    gn_lf_error_detail detail;
    lf_status status = save_export(instance, envelope,
                                   GN_MVS_SAVE_ENVELOPE_V1_BYTES, &extent,
                                   &receipt, &detail);
    if (status == LF_OK) status = save_ack(instance, &receipt, &detail);
    free(envelope);
    return status;
}

/* The only cleanup that cannot leak a dirty instance: an explicit discard with
 * the host-work-resolved attestation. Used by every audited cleanup below. */
static void save_discard_instance(lf_instance **instance) {
    if (instance == NULL || *instance == NULL) return;
    gn_lf_lifecycle_result result;
    gn_lf_error_detail detail;
    save_lifecycle_result_sentinel(&result);
    memset(&detail, 0, sizeof(detail));
    (void)save_destroy_checked(instance, GN_LF_LIFECYCLE_ALLOW_DISCARD, 1u,
                               &result, &detail);
}

/* The host commit model: export one envelope, copy it to separate staging,
 * read it back byte-for-byte and only then mark the commit complete. Dirty is
 * queried after every step and must remain 1 until the explicit ack. */
static void save_topology(void) {
    SDK_CASE("libfuturo.save.topology");
    lf_instance *instance = NULL;
    uint8_t *bundle = NULL;
    size_t bundle_size = 0u;
    uint8_t *envelope = NULL;
    uint8_t *staging = NULL;
    uint8_t *envelope_b = NULL;
    uint8_t *envelope_c = NULL;
    uint8_t *sentinel = NULL;
    size_t sentinel_bytes = 0u;
    save_buffers buffers;
    memset(&buffers, 0, sizeof(buffers));

    bundle = save_public_bundle(&bundle_size);
    SDK_CHECK_TRUE("libfuturo.save.topology.bundle", bundle != NULL);
    if (bundle == NULL) goto cleanup;
    SDK_CHECK_STATUS("libfuturo.save.topology.create", LF_OK,
                     gn_lf_create(profile_id, NULL, &instance));
    if (instance == NULL) goto cleanup;
    const lf_status loaded = save_load_public(instance, bundle, bundle_size);
    SDK_CHECK_STATUS("libfuturo.save.topology.load", LF_OK, loaded);
    if (loaded != LF_OK) goto cleanup;
    SDK_CHECK_TRUE("libfuturo.save.topology.buffers",
                   save_buffers_alloc(&buffers));
    if (buffers.video == NULL || buffers.audio == NULL) goto cleanup;

    /* A fresh load has no bound scope, no pending save and a generation of 1. */
    gn_mvs_save_info_v1 info;
    SDK_CHECK_TRUE("libfuturo.save.topology.query-loaded",
                   save_native_query(instance, &info));
    SDK_CHECK_U64("libfuturo.save.topology.load-clean", 0u, info.dirty);
    SDK_CHECK_U64("libfuturo.save.topology.load-scope-unbound", 0u,
                  info.scope_valid);
    SDK_CHECK_U64("libfuturo.save.topology.load-startup-open", 1u,
                  info.startup_import_allowed);
    SDK_CHECK_U64("libfuturo.save.topology.load-envelope", 65632u,
                  info.envelope_bytes);
    SDK_CHECK_U64("libfuturo.save.topology.generation-baseline", 1u,
                  instance->guest_generation);

    /* Input A makes the guest write its A SRAM bytes; the native query then
     * reports the pending durable save. */
    SDK_CHECK_STATUS("libfuturo.save.topology.input-a", LF_OK,
                     save_set_input(instance, GN_MVS_INPUT_P1_A));
    lf_run_result result;
    SDK_CHECK_STATUS("libfuturo.save.topology.advance", LF_OK,
                     save_advance(instance, &buffers, 1u, &result));
    SDK_CHECK_TRUE("libfuturo.save.topology.guest-dirty",
                   save_native_query(instance, &info));
    SDK_CHECK_U64("libfuturo.save.topology.guest-dirty-value", 1u, info.dirty);
    SDK_CHECK_U64("libfuturo.save.topology.guest-closes-startup", 0u,
                  info.startup_import_allowed);

    envelope = save_alloc_bytes(GN_MVS_SAVE_ENVELOPE_V1_BYTES);
    staging = save_alloc_bytes(GN_MVS_SAVE_ENVELOPE_V1_BYTES);
    envelope_b = save_alloc_bytes(GN_MVS_SAVE_ENVELOPE_V1_BYTES);
    envelope_c = save_alloc_bytes(GN_MVS_SAVE_ENVELOPE_V1_BYTES);
    SDK_CHECK_TRUE("libfuturo.save.topology.envelope-alloc",
                   envelope != NULL && staging != NULL &&
                       envelope_b != NULL && envelope_c != NULL);
    if (envelope == NULL || staging == NULL || envelope_b == NULL ||
        envelope_c == NULL)
        goto cleanup;

    /* First export: one canonical 65,632-byte GNSV envelope and a receipt
     * with export_sequence 1. */
    size_t extent = 0u;
    gn_lf_save_receipt receipt_a;
    gn_lf_error_detail detail;
    SDK_CHECK_STATUS("libfuturo.save.topology.export-a", LF_OK,
                     save_export(instance, envelope,
                                 GN_MVS_SAVE_ENVELOPE_V1_BYTES, &extent,
                                 &receipt_a, &detail));
    SDK_CHECK_U64("libfuturo.save.topology.export-a-extent", 65632u, extent);
    SDK_CHECK_TRUE("libfuturo.save.topology.export-a-magic",
                   memcmp(envelope, "GNSV", 4u) == 0);
    SDK_CHECK_U64("libfuturo.save.topology.export-a-header", 96u,
                  save_read_u32_be(envelope + 8u));
    SDK_CHECK_U64("libfuturo.save.topology.export-a-envelope", 65632u,
                  save_read_u32_be(envelope + 12u));
    SDK_CHECK_U64("libfuturo.save.topology.export-a-payload", 65536u,
                  save_read_u32_be(envelope + 16u));
    SDK_CHECK_U64("libfuturo.save.topology.export-a-save-id", 1u,
                  save_read_u32_be(envelope + 20u));
    SDK_CHECK_U64("libfuturo.save.topology.export-a-receipt-size",
                  sizeof(gn_lf_save_receipt), receipt_a.size);
    SDK_CHECK_U64("libfuturo.save.topology.export-a-sequence", 1u,
                  receipt_a.export_sequence);
    SDK_CHECK_TRUE("libfuturo.save.topology.export-a-scope",
                   save_scope_is_nonzero(receipt_a.scope));
    SDK_CHECK_U64("libfuturo.save.topology.generation-after-export", 1u,
                  instance->guest_generation);

    /* Host stage: copy the exact envelope, read it back, then mark the commit
     * complete. Dirty stays 1 through all three steps. */
    memcpy(staging, envelope, GN_MVS_SAVE_ENVELOPE_V1_BYTES);
    SDK_CHECK_TRUE("libfuturo.save.topology.stage-equal",
                   memcmp(staging, envelope, GN_MVS_SAVE_ENVELOPE_V1_BYTES) ==
                       0);
    SDK_CHECK_TRUE("libfuturo.save.topology.stage-dirty",
                   save_native_dirty(instance, &info.dirty));
    SDK_CHECK_U64("libfuturo.save.topology.stage-dirty-value", 1u, info.dirty);
    const int commit_complete =
        memcmp(staging, envelope, GN_MVS_SAVE_ENVELOPE_V1_BYTES) == 0;
    SDK_CHECK_U64("libfuturo.save.topology.commit-flag", 1, commit_complete);
    SDK_CHECK_TRUE("libfuturo.save.topology.commit-dirty",
                   save_native_dirty(instance, &info.dirty));
    SDK_CHECK_U64("libfuturo.save.topology.commit-dirty-value", 1u, info.dirty);

    /* A second export before ack supersedes the first receipt. */
    gn_lf_save_receipt receipt_b;
    size_t extent_b = 0u;
    SDK_CHECK_STATUS("libfuturo.save.topology.export-b", LF_OK,
                     save_export(instance, envelope_b,
                                 GN_MVS_SAVE_ENVELOPE_V1_BYTES, &extent_b,
                                 &receipt_b, &detail));
    SDK_CHECK_U64("libfuturo.save.topology.export-b-extent", 65632u, extent_b);
    SDK_CHECK_U64("libfuturo.save.topology.export-b-sequence", 2u,
                  receipt_b.export_sequence);
    SDK_CHECK_TRUE("libfuturo.save.topology.export-b-same-scope",
                   memcmp(receipt_a.scope, receipt_b.scope, 16u) == 0);
    SDK_CHECK_TRUE("libfuturo.save.topology.export-b-dirty",
                   save_native_dirty(instance, &info.dirty));
    SDK_CHECK_U64("libfuturo.save.topology.export-b-dirty-value", 1u,
                  info.dirty);

    /* Only the explicit ack of the exact latest receipt clears dirty. */
    SDK_CHECK_STATUS("libfuturo.save.topology.ack-b", LF_OK,
                     save_ack(instance, &receipt_b, &detail));
    SDK_CHECK_TRUE("libfuturo.save.topology.ack-dirty",
                   save_native_query(instance, &info));
    SDK_CHECK_U64("libfuturo.save.topology.ack-dirty-value", 0u, info.dirty);
    SDK_CHECK_U64("libfuturo.save.topology.ack-baseline", 1u,
                  info.baseline_known);

    /* A duplicate ack is the consumed-receipt rejection and changes nothing. */
    SDK_CHECK_STATUS("libfuturo.save.topology.ack-duplicate",
                     LF_INVALID_ARGUMENT,
                     save_ack(instance, &receipt_b, &detail));
    SDK_CHECK_U64("libfuturo.save.topology.ack-duplicate-reason",
                  GN_MVS_SAVE_REASON_RECEIPT_CONSUMED, detail.reason);
    SDK_CHECK_U64("libfuturo.save.topology.ack-duplicate-operation", 10u,
                  detail.operation);

    /* A short destination writes nothing and preserves the prior receipt. */
    SDK_CHECK_STATUS("libfuturo.save.topology.export-c", LF_OK,
                     save_export(instance, envelope_c,
                                 GN_MVS_SAVE_ENVELOPE_V1_BYTES, &extent,
                                 &receipt_a, &detail));
    SDK_CHECK_U64("libfuturo.save.topology.export-c-sequence", 3u,
                  receipt_a.export_sequence);
    sentinel_bytes = 64u;
    sentinel = save_alloc_bytes(sentinel_bytes);
    SDK_CHECK_TRUE("libfuturo.save.topology.sentinel-alloc",
                   sentinel != NULL);
    if (sentinel == NULL) goto cleanup;
    memset(sentinel, 0xa5, sentinel_bytes);
    extent = (size_t)1234u;
    SDK_CHECK_STATUS("libfuturo.save.topology.export-short",
                     LF_BUFFER_TOO_SMALL,
                     save_export(instance, sentinel, 1u, &extent, &receipt_b,
                                 &detail));
    SDK_CHECK_U64("libfuturo.save.topology.export-short-extent", 0u, extent);
    SDK_CHECK_TRUE("libfuturo.save.topology.export-short-no-write",
                   save_bytes_are(sentinel, sentinel_bytes, 0xa5u));
    SDK_CHECK_U64("libfuturo.save.topology.export-short-reason",
                  GN_MVS_SAVE_REASON_CAPACITY, detail.reason);
    /* A zero-capacity probe is the same short-destination condition and reports
     * the same host-visible status as a capacity of one. */
    extent = (size_t)1234u;
    SDK_CHECK_STATUS("libfuturo.save.topology.export-zero",
                     LF_BUFFER_TOO_SMALL,
                     save_export(instance, NULL, 0u, &extent, &receipt_b,
                                 &detail));
    SDK_CHECK_U64("libfuturo.save.topology.export-zero-extent", 0u, extent);
    SDK_CHECK_U64("libfuturo.save.topology.export-zero-reason",
                  GN_MVS_SAVE_REASON_CAPACITY, detail.reason);
    /* The ack above already cleared dirty; a failed export neither dirties nor
     * clears it. The prior receipt remains the latest unconsumed receipt. */
    SDK_CHECK_TRUE("libfuturo.save.topology.export-short-dirty",
                   save_native_dirty(instance, &info.dirty));
    SDK_CHECK_U64("libfuturo.save.topology.export-short-dirty-value", 0u,
                  info.dirty);
    SDK_CHECK_STATUS("libfuturo.save.topology.export-c-still-acks", LF_OK,
                     save_ack(instance, &receipt_a, &detail));

    /* Caller record rejections leave the provider unchanged. */
    SDK_CHECK_STATUS("libfuturo.save.topology.ack-wrong-size",
                     LF_INVALID_ARGUMENT,
                     gn_lf_save_ack_v1(instance, &receipt_a,
                                       sizeof(receipt_a) - 1u, &detail,
                                       sizeof(detail)));
    SDK_CHECK_STATUS("libfuturo.save.topology.ack-null",
                     LF_INVALID_ARGUMENT,
                     gn_lf_save_ack_v1(instance, NULL, sizeof(receipt_a),
                                       &detail, sizeof(detail)));
    SDK_CHECK_STATUS(
        "libfuturo.save.topology.ack-record-alias", LF_INVALID_ARGUMENT,
        gn_lf_save_ack_v1(instance,
                          (const gn_lf_save_receipt *)(void *)instance,
                          sizeof(gn_lf_save_receipt), &detail,
                          sizeof(detail)));
    SDK_CHECK_STATUS("libfuturo.save.topology.export-wrong-receipt-size",
                     LF_INVALID_ARGUMENT,
                     gn_lf_save_export_v1(
                         instance, envelope, GN_MVS_SAVE_ENVELOPE_V1_BYTES,
                         &extent, &receipt_a, sizeof(receipt_a) - 1u, &detail,
                         sizeof(detail)));
    SDK_CHECK_STATUS("libfuturo.save.topology.export-null-receipt",
                     LF_INVALID_ARGUMENT,
                     gn_lf_save_export_v1(
                         instance, envelope, GN_MVS_SAVE_ENVELOPE_V1_BYTES,
                         &extent, NULL, sizeof(gn_lf_save_receipt), &detail,
                         sizeof(detail)));
    SDK_CHECK_STATUS("libfuturo.save.topology.export-extent-alias",
                     LF_INVALID_ARGUMENT,
                     gn_lf_save_export_v1(
                         instance, envelope, GN_MVS_SAVE_ENVELOPE_V1_BYTES,
                         (size_t *)(void *)instance, &receipt_a,
                         sizeof(receipt_a), &detail, sizeof(detail)));

cleanup:
    free(sentinel);
    free(envelope_c);
    free(envelope_b);
    free(staging);
    free(envelope);
    save_buffers_free(&buffers);
    free(bundle);
    /* The final ack above cleared dirty, so the stock destroy is safe; the
     * asserted status keeps a future refusal from passing silently. */
    if (instance != NULL)
        SDK_CHECK_STATUS("libfuturo.save.topology.destroy", LF_OK,
                         gn_lf_destroy(&instance));
}

static void save_snapshot(void) {
    SDK_CASE("libfuturo.save.snapshot");
    lf_instance *instance = NULL;
    lf_instance *rgb24 = NULL;
    uint8_t *bundle = NULL;
    size_t bundle_size = 0u;
    uint8_t *capture = NULL;
    uint8_t *verify = NULL;
    uint8_t *sentinel = NULL;
    uint8_t *malformed = NULL;
    save_buffers buffers;
    memset(&buffers, 0, sizeof(buffers));

    bundle = save_public_bundle(&bundle_size);
    SDK_CHECK_TRUE("libfuturo.save.snapshot.bundle", bundle != NULL);
    if (bundle == NULL) goto cleanup;

    SDK_CHECK_STATUS("libfuturo.save.snapshot.create", LF_OK,
                     gn_lf_create(profile_id, NULL, &instance));
    if (instance == NULL) goto cleanup;

    /* An unloaded instance has no continuation extent. A rejected query leaves
     * the caller value untouched and a null output is rejected. */
    size_t size = (size_t)1234u;
    SDK_CHECK_STATUS("libfuturo.save.snapshot.size-unloaded",
                     LF_INVALID_ARGUMENT,
                     gn_lf_get_snapshot_size(instance, &size));
    SDK_CHECK_U64("libfuturo.save.snapshot.size-unloaded-untouched",
                  (size_t)1234u, size);
    SDK_CHECK_STATUS("libfuturo.save.snapshot.size-null-output",
                     LF_INVALID_ARGUMENT,
                     gn_lf_get_snapshot_size(instance, NULL));
    SDK_CHECK_STATUS("libfuturo.save.snapshot.size-null-instance",
                     LF_INVALID_ARGUMENT,
                     gn_lf_get_snapshot_size(NULL, &size));

    const lf_status loaded = save_load_public(instance, bundle, bundle_size);
    SDK_CHECK_STATUS("libfuturo.save.snapshot.load", LF_OK, loaded);
    if (loaded != LF_OK) goto cleanup;

    /* The reported size is exactly the native loaded-image capacity. */
    size = 0u;
    SDK_CHECK_STATUS("libfuturo.save.snapshot.size", LF_OK,
                     gn_lf_get_snapshot_size(instance, &size));
    size_t native_capacity = 0u;
    SDK_CHECK_STATUS("libfuturo.save.snapshot.native-capacity", GN_STATUS_OK,
                     gn_state_capacity_v1(gn_lf_test_native_instance(instance),
                                          &native_capacity));
    SDK_CHECK_U64("libfuturo.save.snapshot.size-exact", native_capacity, size);
    SDK_CHECK_TRUE("libfuturo.save.snapshot.size-nonzero", size != 0u);
    if (size == 0u) goto cleanup;

    /* A short destination is rejected before any payload byte is written. */
    const size_t sentinel_bytes = size + SAVE_SNAPSHOT_CANARY_BYTES;
    sentinel = save_alloc_bytes(sentinel_bytes);
    SDK_CHECK_TRUE("libfuturo.save.snapshot.sentinel-alloc",
                   sentinel != NULL);
    if (sentinel == NULL) goto cleanup;
    memset(sentinel, 0xa5, sentinel_bytes);
    SDK_CHECK_STATUS("libfuturo.save.snapshot.short-capacity",
                     LF_BUFFER_TOO_SMALL,
                     gn_lf_capture_snapshot(instance, sentinel, size - 1u));
    SDK_CHECK_TRUE("libfuturo.save.snapshot.short-no-write",
                   save_bytes_are(sentinel, sentinel_bytes, 0xa5u));
    const gn_lf_error_detail short_detail = gn_lf_test_last_detail(instance);
    SDK_CHECK_U64("libfuturo.save.snapshot.short-detail-operation", 6u,
                  short_detail.operation);
    SDK_CHECK_U64("libfuturo.save.snapshot.short-detail-reason",
                  GN_STATE_REASON_CAPACITY, short_detail.reason);

    /* An exact capture writes exactly the reported extent. */
    capture = save_alloc_bytes(size);
    SDK_CHECK_TRUE("libfuturo.save.snapshot.capture-alloc", capture != NULL);
    if (capture == NULL) goto cleanup;
    SDK_CHECK_STATUS("libfuturo.save.snapshot.capture", LF_OK,
                     gn_lf_capture_snapshot(instance, capture, size));

    /* The bytes are raw GNST and carry the native compatibility identity. */
    gn_state_compatibility_info_v1 compatibility;
    memset(&compatibility, 0, sizeof(compatibility));
    compatibility.size = (uint32_t)sizeof(compatibility);
    SDK_CHECK_STATUS("libfuturo.save.snapshot.compatibility", GN_STATUS_OK,
                     gn_state_compatibility_v1(
                         gn_lf_test_native_instance(instance), &compatibility,
                         sizeof(compatibility)));
    SDK_CHECK_TRUE("libfuturo.save.snapshot.magic",
                   memcmp(capture, "GNST", 4u) == 0);
    SDK_CHECK_U64("libfuturo.save.snapshot.version", 1u,
                  save_read_u32_be(capture + 4u));
    SDK_CHECK_U64("libfuturo.save.snapshot.header-bytes",
                  GN_STATE_HEADER_V1_SIZE, save_read_u32_be(capture + 8u));
    SDK_CHECK_U64("libfuturo.save.snapshot.header-capacity", size,
                  save_read_u32_be(capture + 12u));
    SDK_CHECK_U64("libfuturo.save.snapshot.format-id",
                  compatibility.format_id, save_read_u32_be(capture + 16u));
    SDK_CHECK_U64("libfuturo.save.snapshot.replay-id",
                  compatibility.replay_id, save_read_u32_be(capture + 20u));
    SDK_CHECK_U64("libfuturo.save.snapshot.profile-id",
                  compatibility.profile_id, save_read_u32_be(capture + 24u));
    SDK_CHECK_U64("libfuturo.save.snapshot.configuration-id",
                  compatibility.configuration_id,
                  save_read_u32_be(capture + 28u));
    SDK_CHECK_TRUE("libfuturo.save.snapshot.media-identity",
                   memcmp(capture + 32u, compatibility.media_identity_sha256,
                          32u) == 0);

    /* Provider-owned storage is rejected before the native call. */
    SDK_CHECK_STATUS("libfuturo.save.snapshot.capture-record-alias",
                     LF_INVALID_ARGUMENT,
                     gn_lf_capture_snapshot(instance, (uint8_t *)(void *)instance,
                                            8u));
    SDK_CHECK_STATUS("libfuturo.save.snapshot.restore-record-alias",
                     LF_INVALID_ARGUMENT,
                     gn_lf_restore_snapshot(instance,
                                            (const uint8_t *)(void *)instance,
                                            8u));
    SDK_CHECK_STATUS("libfuturo.save.snapshot.size-record-alias",
                     LF_INVALID_ARGUMENT,
                     gn_lf_get_snapshot_size(instance,
                                             (size_t *)(void *)instance));

    /* The RGB24 configuration allocates the per-instance staging span; a
     * caller pointer into it is rejected by both capture and restore. */
    SDK_CHECK_STATUS("libfuturo.save.snapshot.rgb24-create", LF_OK,
                     gn_lf_create(profile_id, NULL, &rgb24));
    if (rgb24 == NULL) goto cleanup;
    SDK_CHECK_STATUS("libfuturo.save.snapshot.rgb24-load", LF_OK,
                     save_load_config(rgb24, bundle, bundle_size,
                                      rgb24_configuration_id));
    SDK_CHECK_TRUE("libfuturo.save.snapshot.rgb24-staging",
                   rgb24->rgb24_staging != NULL &&
                       rgb24->rgb24_staging_bytes != 0u);
    if (rgb24->rgb24_staging == NULL) goto cleanup;
    SDK_CHECK_STATUS("libfuturo.save.snapshot.capture-staging-alias",
                     LF_INVALID_ARGUMENT,
                     gn_lf_capture_snapshot(rgb24, rgb24->rgb24_staging, 16u));
    SDK_CHECK_STATUS("libfuturo.save.snapshot.restore-staging-alias",
                     LF_INVALID_ARGUMENT,
                     gn_lf_restore_snapshot(rgb24, rgb24->rgb24_staging, 16u));

    /* A guest advance changes continuation state; restoring the capture and
     * capturing again reproduces the exact bytes. */
    SDK_CHECK_TRUE("libfuturo.save.snapshot.buffers",
                   save_buffers_alloc(&buffers));
    if (buffers.video == NULL || buffers.audio == NULL) goto cleanup;
    lf_run_result result;
    SDK_CHECK_STATUS("libfuturo.save.snapshot.advance", LF_OK,
                     save_advance(instance, &buffers, 1u, &result));
    SDK_CHECK_STATUS("libfuturo.save.snapshot.restore-round-trip", LF_OK,
                     gn_lf_restore_snapshot(instance, capture, size));
    verify = save_capture_exact(instance, size);
    SDK_CHECK_TRUE("libfuturo.save.snapshot.round-trip-capture",
                   verify != NULL);
    SDK_CHECK_TRUE("libfuturo.save.snapshot.round-trip-equal",
                   verify != NULL && memcmp(verify, capture, size) == 0);

    /* A truncated restore is rejected and changes no continuation byte. */
    free(verify);
    verify = NULL;
    malformed = save_alloc_bytes(size);
    SDK_CHECK_TRUE("libfuturo.save.snapshot.truncated-alloc",
                   malformed != NULL);
    if (malformed == NULL) goto cleanup;
    memcpy(malformed, capture, size);
    SDK_CHECK_STATUS("libfuturo.save.snapshot.restore-truncated",
                     LF_INVALID_ARGUMENT,
                     gn_lf_restore_snapshot(instance, malformed, size - 1u));
    verify = save_capture_exact(instance, size);
    SDK_CHECK_TRUE("libfuturo.save.snapshot.truncated-unchanged",
                   verify != NULL && memcmp(verify, capture, size) == 0);

    /* One trailing byte is rejected and changes no continuation byte. */
    free(verify);
    verify = NULL;
    free(malformed);
    malformed = save_alloc_bytes(size + 1u);
    SDK_CHECK_TRUE("libfuturo.save.snapshot.trailing-alloc",
                   malformed != NULL);
    if (malformed == NULL) goto cleanup;
    memset(malformed, 0, size + 1u);
    memcpy(malformed, capture, size);
    SDK_CHECK_STATUS("libfuturo.save.snapshot.restore-trailing",
                     LF_INVALID_ARGUMENT,
                     gn_lf_restore_snapshot(instance, malformed, size + 1u));
    verify = save_capture_exact(instance, size);
    SDK_CHECK_TRUE("libfuturo.save.snapshot.trailing-unchanged",
                   verify != NULL && memcmp(verify, capture, size) == 0);

    /* A foreign media identity is rejected and changes no continuation byte. */
    free(verify);
    verify = NULL;
    free(malformed);
    malformed = save_alloc_bytes(size);
    SDK_CHECK_TRUE("libfuturo.save.snapshot.foreign-alloc",
                   malformed != NULL);
    if (malformed == NULL) goto cleanup;
    memcpy(malformed, capture, size);
    malformed[32] ^= 0xffu;
    SDK_CHECK_STATUS("libfuturo.save.snapshot.restore-foreign-media",
                     LF_INVALID_ARGUMENT,
                     gn_lf_restore_snapshot(instance, malformed, size));
    const gn_lf_error_detail foreign_detail = gn_lf_test_last_detail(instance);
    SDK_CHECK_U64("libfuturo.save.snapshot.foreign-detail-reason",
                  GN_STATE_REASON_MEDIA_IDENTITY, foreign_detail.reason);
    verify = save_capture_exact(instance, size);
    SDK_CHECK_TRUE("libfuturo.save.snapshot.foreign-unchanged",
                   verify != NULL && memcmp(verify, capture, size) == 0);

    SDK_CHECK_STATUS("libfuturo.save.snapshot.restore-null-source",
                     LF_INVALID_ARGUMENT,
                     gn_lf_restore_snapshot(instance, NULL, size));
    SDK_CHECK_STATUS("libfuturo.save.snapshot.restore-null-instance",
                     LF_INVALID_ARGUMENT,
                     gn_lf_restore_snapshot(NULL, capture, size));

cleanup:
    free(malformed);
    free(verify);
    free(capture);
    free(sentinel);
    save_buffers_free(&buffers);
    free(bundle);
    /* The RGB24 instance never restored, so it stays clean; the round-trip
     * restore dirtied the default instance and needs the explicit discard. */
    if (rgb24 != NULL)
        SDK_CHECK_STATUS("libfuturo.save.snapshot.rgb24-destroy", LF_OK,
                         gn_lf_destroy(&rgb24));
    save_discard_instance(&instance);
}

/* A successful restore starts a new provider progress baseline; a rejected
 * restore leaves the held mask and counters untouched. */
static void save_snapshot_progress(void) {
    SDK_CASE("libfuturo.save.snapshot.progress");
    lf_instance *instance = NULL;
    uint8_t *bundle = NULL;
    size_t bundle_size = 0u;
    uint8_t *capture = NULL;
    uint8_t *verify = NULL;
    uint8_t *truncated = NULL;
    save_buffers buffers;
    memset(&buffers, 0, sizeof(buffers));

    bundle = save_public_bundle(&bundle_size);
    SDK_CHECK_TRUE("libfuturo.save.snapshot.progress.bundle", bundle != NULL);
    if (bundle == NULL) goto cleanup;
    SDK_CHECK_STATUS("libfuturo.save.snapshot.progress.create", LF_OK,
                     gn_lf_create(profile_id, NULL, &instance));
    if (instance == NULL) goto cleanup;
    const lf_status loaded = save_load_public(instance, bundle, bundle_size);
    SDK_CHECK_STATUS("libfuturo.save.snapshot.progress.load", LF_OK, loaded);
    if (loaded != LF_OK) goto cleanup;
    size_t size = 0u;
    SDK_CHECK_STATUS("libfuturo.save.snapshot.progress.size", LF_OK,
                     gn_lf_get_snapshot_size(instance, &size));
    SDK_CHECK_TRUE("libfuturo.save.snapshot.progress.buffers",
                   save_buffers_alloc(&buffers));
    if (size == 0u || buffers.video == NULL || buffers.audio == NULL)
        goto cleanup;

    /* Two completed frames with a held mask establish a non-zero baseline. */
    SDK_CHECK_STATUS("libfuturo.save.snapshot.progress.input-start", LF_OK,
                     save_set_input(instance, GN_MVS_INPUT_P1_START));
    lf_run_result result;
    SDK_CHECK_STATUS("libfuturo.save.snapshot.progress.advance-one", LF_OK,
                     save_advance(instance, &buffers, 1u, &result));
    SDK_CHECK_STATUS("libfuturo.save.snapshot.progress.advance-two", LF_OK,
                     save_advance(instance, &buffers, 1u, &result));
    SDK_CHECK_U64("libfuturo.save.snapshot.progress.units-before", 2u,
                  result.cumulative_units);
    SDK_CHECK_TRUE("libfuturo.save.snapshot.progress.ticks-before",
                   result.cumulative_core_ticks > 0u);
    const lf_run_result before_restore = result;

    capture = save_capture_exact(instance, size);
    SDK_CHECK_TRUE("libfuturo.save.snapshot.progress.capture", capture != NULL);
    if (capture == NULL) goto cleanup;

    SDK_CHECK_STATUS("libfuturo.save.snapshot.progress.input-before-restore",
                     LF_OK, save_set_input(instance, GN_MVS_INPUT_P1_A));
    SDK_CHECK_STATUS("libfuturo.save.snapshot.progress.restore", LF_OK,
                     gn_lf_restore_snapshot(instance, capture, size));
    verify = save_capture_exact(instance, size);
    SDK_CHECK_TRUE("libfuturo.save.snapshot.progress.restore-capture",
                   verify != NULL);
    SDK_CHECK_TRUE("libfuturo.save.snapshot.progress.restore-equal",
                   verify != NULL && memcmp(verify, capture, size) == 0);
    free(verify);
    verify = NULL;

    /* The first post-restore frame is a fresh baseline: one unit, a one-frame
     * tick sum and a cleared held mask. */
    SDK_CHECK_STATUS("libfuturo.save.snapshot.progress.advance-after", LF_OK,
                     save_advance(instance, &buffers, 1u, &result));
    SDK_CHECK_U64("libfuturo.save.snapshot.progress.units-after-restore", 1u,
                  result.cumulative_units);
    SDK_CHECK_U64("libfuturo.save.snapshot.progress.sampled-after-restore", 0u,
                  result.sampled_buttons);
    SDK_CHECK_U64("libfuturo.save.snapshot.progress.ticks-valid-after-restore",
                  1u, result.core_ticks_valid);
    SDK_CHECK_TRUE("libfuturo.save.snapshot.progress.ticks-reset",
                   result.cumulative_core_ticks <
                       before_restore.cumulative_core_ticks);
    const uint64_t units_before_rejection = result.cumulative_units;

    /* A rejected restore changes neither the held mask nor the counters. */
    const uint32_t held = GN_MVS_INPUT_P1_B;
    SDK_CHECK_STATUS("libfuturo.save.snapshot.progress.input-before-reject",
                     LF_OK, save_set_input(instance, held));
    truncated = save_alloc_bytes(size);
    SDK_CHECK_TRUE("libfuturo.save.snapshot.progress.truncated-alloc",
                   truncated != NULL);
    if (truncated == NULL) goto cleanup;
    memcpy(truncated, capture, size);
    SDK_CHECK_STATUS("libfuturo.save.snapshot.progress.truncated-rejected",
                     LF_INVALID_ARGUMENT,
                     gn_lf_restore_snapshot(instance, truncated, size - 1u));
    SDK_CHECK_STATUS("libfuturo.save.snapshot.progress.advance-after-reject",
                     LF_OK, save_advance(instance, &buffers, 1u, &result));
    SDK_CHECK_U64("libfuturo.save.snapshot.progress.sampled-preserved", held,
                  result.sampled_buttons);
    SDK_CHECK_U64("libfuturo.save.snapshot.progress.units-preserved",
                  units_before_rejection + 1u, result.cumulative_units);

cleanup:
    free(truncated);
    free(verify);
    free(capture);
    save_buffers_free(&buffers);
    free(bundle);
    /* The successful restore dirtied the save lineage. */
    save_discard_instance(&instance);
}

/* A latched guest fault blocks capture; a clean restore clears the fault and
 * makes capture eligible again. */
static void save_snapshot_fault(void) {
    SDK_CASE("libfuturo.save.snapshot.fault");
    lf_instance *faulting = NULL;
    lf_instance *clean = NULL;
    uint8_t *bundle = NULL;
    size_t bundle_size = 0u;
    uint8_t *fault_buffer = NULL;
    uint8_t *clean_capture = NULL;
    uint8_t *after_capture = NULL;
    save_buffers buffers;
    memset(&buffers, 0, sizeof(buffers));

    bundle = save_faulting_bundle(&bundle_size);
    SDK_CHECK_TRUE("libfuturo.save.snapshot.fault.bundle", bundle != NULL);
    if (bundle == NULL) goto cleanup;
    SDK_CHECK_STATUS("libfuturo.save.snapshot.fault.create", LF_OK,
                     gn_lf_create(profile_id, NULL, &faulting));
    if (faulting == NULL) goto cleanup;
    const lf_status loaded = save_load_public(faulting, bundle, bundle_size);
    SDK_CHECK_STATUS("libfuturo.save.snapshot.fault.load", LF_OK, loaded);
    if (loaded != LF_OK) goto cleanup;
    SDK_CHECK_TRUE("libfuturo.save.snapshot.fault.buffers",
                   save_buffers_alloc(&buffers));
    if (buffers.video == NULL || buffers.audio == NULL) goto cleanup;

    lf_run_result result;
    SDK_CHECK_STATUS("libfuturo.save.snapshot.fault.advance", LF_OK,
                     save_advance(faulting, &buffers, 1u, &result));
    SDK_CHECK_U64("libfuturo.save.snapshot.fault.stop-reason",
                  LF_STOP_CORE_HALTED, result.stop_reason);

    size_t size = 0u;
    SDK_CHECK_STATUS("libfuturo.save.snapshot.fault.size", LF_OK,
                     gn_lf_get_snapshot_size(faulting, &size));
    if (size == 0u) goto cleanup;
    fault_buffer = save_alloc_bytes(size);
    SDK_CHECK_TRUE("libfuturo.save.snapshot.fault.capture-alloc",
                   fault_buffer != NULL);
    if (fault_buffer == NULL) goto cleanup;
    memset(fault_buffer, 0xa5, size);
    SDK_CHECK_STATUS("libfuturo.save.snapshot.fault.capture-rejected",
                     LF_INVALID_ARGUMENT,
                     gn_lf_capture_snapshot(faulting, fault_buffer, size));
    SDK_CHECK_TRUE("libfuturo.save.snapshot.fault.capture-no-write",
                   save_bytes_are(fault_buffer, size, 0xa5u));
    const gn_lf_error_detail fault_detail =
        gn_lf_test_last_detail(faulting);
    SDK_CHECK_U64("libfuturo.save.snapshot.fault.detail-operation", 6u,
                  fault_detail.operation);
    SDK_CHECK_U64("libfuturo.save.snapshot.fault.detail-status",
                  LF_INVALID_ARGUMENT, fault_detail.status);
    SDK_CHECK_U64("libfuturo.save.snapshot.fault.detail-reason",
                  GN_STATE_REASON_GUEST_FAULT, fault_detail.reason);

    /* A clean instance loaded with the same bundle supplies a valid state; the
     * restore clears the fault and capture becomes eligible again. */
    SDK_CHECK_STATUS("libfuturo.save.snapshot.fault.clean-create", LF_OK,
                     gn_lf_create(profile_id, NULL, &clean));
    if (clean == NULL) goto cleanup;
    const lf_status clean_loaded =
        save_load_public(clean, bundle, bundle_size);
    SDK_CHECK_STATUS("libfuturo.save.snapshot.fault.clean-load", LF_OK,
                     clean_loaded);
    if (clean_loaded != LF_OK) goto cleanup;
    clean_capture = save_capture_exact(clean, size);
    SDK_CHECK_TRUE("libfuturo.save.snapshot.fault.clean-capture",
                   clean_capture != NULL);
    if (clean_capture == NULL) goto cleanup;
    SDK_CHECK_STATUS("libfuturo.save.snapshot.fault.clean-restore", LF_OK,
                     gn_lf_restore_snapshot(faulting, clean_capture, size));
    after_capture = save_capture_exact(faulting, size);
    SDK_CHECK_TRUE("libfuturo.save.snapshot.fault.capture-after-restore",
                   after_capture != NULL);
    SDK_CHECK_TRUE("libfuturo.save.snapshot.fault.capture-after-equal",
                   after_capture != NULL &&
                       memcmp(after_capture, clean_capture, size) == 0);

cleanup:
    free(after_capture);
    free(clean_capture);
    free(fault_buffer);
    save_buffers_free(&buffers);
    free(bundle);
    /* The clean instance never restored; the faulting instance restored a
     * clean capture, which dirties the save lineage. */
    if (clean != NULL)
        SDK_CHECK_STATUS("libfuturo.save.snapshot.fault.clean-destroy", LF_OK,
                         gn_lf_destroy(&clean));
    save_discard_instance(&faulting);
}

/* Every receipt that is not the exact latest unconsumed receipt of this
 * instance in this load epoch is rejected, and no rejection clears dirty. */
static void save_topology_rejections(void) {
    SDK_CASE("libfuturo.save.topology.rejections");
    lf_instance *instance = NULL;
    lf_instance *peer = NULL;
    uint8_t *bundle = NULL;
    size_t bundle_size = 0u;
    uint8_t *envelope = NULL;
    uint8_t *peer_envelope = NULL;
    uint8_t *state = NULL;
    size_t state_size = 0u;
    save_buffers buffers;
    memset(&buffers, 0, sizeof(buffers));

    bundle = save_public_bundle(&bundle_size);
    SDK_CHECK_TRUE("libfuturo.save.topology.rejections.bundle", bundle != NULL);
    if (bundle == NULL) goto cleanup;
    SDK_CHECK_STATUS("libfuturo.save.topology.rejections.create", LF_OK,
                     gn_lf_create(profile_id, NULL, &instance));
    if (instance == NULL) goto cleanup;
    SDK_CHECK_STATUS("libfuturo.save.topology.rejections.peer-create", LF_OK,
                     gn_lf_create(profile_id, NULL, &peer));
    if (peer == NULL) goto cleanup;
    SDK_CHECK_STATUS("libfuturo.save.topology.rejections.load", LF_OK,
                     save_load_public(instance, bundle, bundle_size));
    SDK_CHECK_STATUS("libfuturo.save.topology.rejections.peer-load", LF_OK,
                     save_load_public(peer, bundle, bundle_size));
    SDK_CHECK_TRUE("libfuturo.save.topology.rejections.buffers",
                   save_buffers_alloc(&buffers));
    if (buffers.video == NULL || buffers.audio == NULL) goto cleanup;
    envelope = save_alloc_bytes(GN_MVS_SAVE_ENVELOPE_V1_BYTES);
    peer_envelope = save_alloc_bytes(GN_MVS_SAVE_ENVELOPE_V1_BYTES);
    SDK_CHECK_TRUE("libfuturo.save.topology.rejections.envelope-alloc",
                   envelope != NULL && peer_envelope != NULL);
    if (envelope == NULL || peer_envelope == NULL) goto cleanup;

    /* The receipt is exported while the save is clean, before the guest ever
     * executes. The first guest execution then writes the A SRAM bytes, which
     * advances the mutation sequence and makes the receipt stale. */
    size_t extent = 0u;
    gn_lf_save_receipt receipt_a;
    gn_lf_error_detail detail;
    SDK_CHECK_STATUS("libfuturo.save.topology.rejections.export-a", LF_OK,
                     save_export(instance, envelope,
                                 GN_MVS_SAVE_ENVELOPE_V1_BYTES, &extent,
                                 &receipt_a, &detail));
    SDK_CHECK_U64("libfuturo.save.topology.rejections.export-a-sequence", 1u,
                  receipt_a.export_sequence);
    SDK_CHECK_U64("libfuturo.save.topology.rejections.generation-baseline", 1u,
                  instance->guest_generation);
    SDK_CHECK_STATUS("libfuturo.save.topology.rejections.input-a", LF_OK,
                     save_set_input(instance, GN_MVS_INPUT_P1_A));
    lf_run_result result;
    SDK_CHECK_STATUS("libfuturo.save.topology.rejections.advance-a", LF_OK,
                     save_advance(instance, &buffers, 1u, &result));

    /* A guest mutation after export makes the receipt stale; dirty remains. */
    SDK_CHECK_STATUS("libfuturo.save.topology.rejections.ack-after-mutation",
                     LF_INVALID_ARGUMENT,
                     save_ack(instance, &receipt_a, &detail));
    SDK_CHECK_U64(
        "libfuturo.save.topology.rejections.ack-after-mutation-reason",
        GN_MVS_SAVE_REASON_STALE_RECEIPT, detail.reason);
    gn_mvs_save_info_v1 info;
    SDK_CHECK_TRUE("libfuturo.save.topology.rejections.ack-after-mutation-query",
                   save_native_query(instance, &info));
    SDK_CHECK_U64(
        "libfuturo.save.topology.rejections.ack-after-mutation-dirty", 1u,
        info.dirty);

    /* The first observation of the changed payload increments the generation
     * by exactly one; an identical repeat leaves it unchanged. */
    gn_lf_save_receipt receipt_r1;
    size_t extent_r1 = 0u;
    SDK_CHECK_STATUS("libfuturo.save.topology.rejections.export-r1", LF_OK,
                     save_export(instance, envelope,
                                 GN_MVS_SAVE_ENVELOPE_V1_BYTES, &extent_r1,
                                 &receipt_r1, &detail));
    SDK_CHECK_U64("libfuturo.save.topology.rejections.generation-changed", 2u,
                  instance->guest_generation);
    gn_lf_save_receipt receipt_r2;
    size_t extent_r2 = 0u;
    SDK_CHECK_STATUS("libfuturo.save.topology.rejections.export-r2", LF_OK,
                     save_export(instance, envelope,
                                 GN_MVS_SAVE_ENVELOPE_V1_BYTES, &extent_r2,
                                 &receipt_r2, &detail));
    SDK_CHECK_U64("libfuturo.save.topology.rejections.generation-identical",
                  2u, instance->guest_generation);
    SDK_CHECK_TRUE("libfuturo.save.topology.rejections.reordered-supersedes",
                   receipt_r1.export_sequence != receipt_r2.export_sequence);

    /* Reordered ack: only the latest receipt is accepted. */
    SDK_CHECK_STATUS("libfuturo.save.topology.rejections.ack-reordered",
                     LF_INVALID_ARGUMENT,
                     save_ack(instance, &receipt_r1, &detail));
    SDK_CHECK_U64("libfuturo.save.topology.rejections.ack-reordered-reason",
                  GN_MVS_SAVE_REASON_STALE_RECEIPT, detail.reason);
    SDK_CHECK_TRUE("libfuturo.save.topology.rejections.ack-reordered-query",
                   save_native_query(instance, &info));
    SDK_CHECK_U64("libfuturo.save.topology.rejections.ack-reordered-dirty", 1u,
                  info.dirty);
    SDK_CHECK_STATUS("libfuturo.save.topology.rejections.ack-latest", LF_OK,
                     save_ack(instance, &receipt_r2, &detail));

    /* A restore invalidates the prior provider receipt. */
    size_t snapshot_size = 0u;
    SDK_CHECK_STATUS("libfuturo.save.topology.rejections.size", LF_OK,
                     gn_lf_get_snapshot_size(instance, &snapshot_size));
    state = save_capture_exact(instance, snapshot_size);
    SDK_CHECK_TRUE("libfuturo.save.topology.rejections.capture",
                   state != NULL);
    if (state == NULL) goto cleanup;
    state_size = snapshot_size;
    gn_lf_save_receipt receipt_restore;
    size_t extent_restore = 0u;
    SDK_CHECK_STATUS("libfuturo.save.topology.rejections.export-restore",
                     LF_OK,
                     save_export(instance, envelope,
                                 GN_MVS_SAVE_ENVELOPE_V1_BYTES,
                                 &extent_restore, &receipt_restore, &detail));
    SDK_CHECK_STATUS("libfuturo.save.topology.rejections.advance-restore",
                     LF_OK, save_advance(instance, &buffers, 1u, &result));
    SDK_CHECK_STATUS("libfuturo.save.topology.rejections.restore", LF_OK,
                     gn_lf_restore_snapshot(instance, state, state_size));
    SDK_CHECK_STATUS("libfuturo.save.topology.rejections.ack-after-restore",
                     LF_INVALID_ARGUMENT,
                     save_ack(instance, &receipt_restore, &detail));
    SDK_CHECK_U64(
        "libfuturo.save.topology.rejections.ack-after-restore-reason",
        GN_MVS_SAVE_REASON_STALE_RECEIPT, detail.reason);
    SDK_CHECK_TRUE("libfuturo.save.topology.rejections.ack-after-restore-query",
                   save_native_query(instance, &info));
    SDK_CHECK_U64("libfuturo.save.topology.rejections.ack-after-restore-dirty",
                  1u, info.dirty);

    /* A foreign instance's receipt is rejected by scope even when both
     * instances have bound a scope; the primary receipt still acks. */
    SDK_CHECK_STATUS("libfuturo.save.topology.rejections.export-primary", LF_OK,
                     save_export(instance, envelope,
                                 GN_MVS_SAVE_ENVELOPE_V1_BYTES, &extent,
                                 &receipt_a, &detail));
    SDK_CHECK_STATUS("libfuturo.save.topology.rejections.export-peer", LF_OK,
                     save_export(peer, peer_envelope,
                                 GN_MVS_SAVE_ENVELOPE_V1_BYTES, &extent,
                                 &receipt_r1, &detail));
    SDK_CHECK_TRUE("libfuturo.save.topology.rejections.foreign-distinct-scope",
                   memcmp(receipt_a.scope, receipt_r1.scope, 16u) != 0);
    SDK_CHECK_STATUS("libfuturo.save.topology.rejections.ack-foreign",
                     LF_INVALID_ARGUMENT,
                     save_ack(instance, &receipt_r1, &detail));
    SDK_CHECK_U64("libfuturo.save.topology.rejections.ack-foreign-reason",
                  GN_MVS_SAVE_REASON_STALE_RECEIPT, detail.reason);
    SDK_CHECK_TRUE("libfuturo.save.topology.rejections.ack-foreign-query",
                   save_native_query(instance, &info));
    SDK_CHECK_U64("libfuturo.save.topology.rejections.ack-foreign-dirty", 1u,
                  info.dirty);
    SDK_CHECK_STATUS("libfuturo.save.topology.rejections.ack-primary", LF_OK,
                     save_ack(instance, &receipt_a, &detail));

    /* A reload starts a new load epoch; the pre-reload receipt is stale. */
    SDK_CHECK_STATUS("libfuturo.save.topology.rejections.export-reload", LF_OK,
                     save_export(instance, envelope,
                                 GN_MVS_SAVE_ENVELOPE_V1_BYTES, &extent,
                                 &receipt_r2, &detail));
    SDK_CHECK_STATUS("libfuturo.save.topology.rejections.ack-reload", LF_OK,
                     save_ack(instance, &receipt_r2, &detail));
    SDK_CHECK_STATUS("libfuturo.save.topology.rejections.reload", LF_OK,
                     save_load_public(instance, bundle, bundle_size));
    SDK_CHECK_STATUS("libfuturo.save.topology.rejections.ack-after-reload",
                     LF_INVALID_ARGUMENT,
                     save_ack(instance, &receipt_r2, &detail));
    SDK_CHECK_U64("libfuturo.save.topology.rejections.ack-after-reload-reason",
                  GN_MVS_SAVE_REASON_STALE_RECEIPT, detail.reason);
    SDK_CHECK_U64("libfuturo.save.topology.rejections.generation-after-reload",
                  1u, instance->guest_generation);

cleanup:
    free(state);
    free(peer_envelope);
    free(envelope);
    save_buffers_free(&buffers);
    free(bundle);
    /* The peer wrote A SRAM and exported without acking, so it is dirty; the
     * primary instance acked after its final reload and is clean. */
    save_discard_instance(&peer);
    if (instance != NULL)
        SDK_CHECK_STATUS("libfuturo.save.topology.rejections.destroy", LF_OK,
                         gn_lf_destroy(&instance));
}

/* Baseline import is a startup operation: it is accepted before the first
 * positive advance, may be repeated while no guest or host work is pending,
 * and refuses every later call. A malformed import copies no SRAM. */
static void save_topology_import(void) {
    SDK_CASE("libfuturo.save.topology.import");
    lf_instance *instance = NULL;
    lf_instance *peer = NULL;
    uint8_t *bundle = NULL;
    size_t bundle_size = 0u;
    uint8_t *envelope = NULL;
    uint8_t *malformed = NULL;
    save_buffers buffers;
    memset(&buffers, 0, sizeof(buffers));

    bundle = save_public_bundle(&bundle_size);
    SDK_CHECK_TRUE("libfuturo.save.topology.import.bundle", bundle != NULL);
    if (bundle == NULL) goto cleanup;
    SDK_CHECK_STATUS("libfuturo.save.topology.import.create", LF_OK,
                     gn_lf_create(profile_id, NULL, &instance));
    if (instance == NULL) goto cleanup;
    SDK_CHECK_STATUS("libfuturo.save.topology.import.peer-create", LF_OK,
                     gn_lf_create(profile_id, NULL, &peer));
    if (peer == NULL) goto cleanup;
    SDK_CHECK_STATUS("libfuturo.save.topology.import.load", LF_OK,
                     save_load_public(instance, bundle, bundle_size));
    SDK_CHECK_STATUS("libfuturo.save.topology.import.peer-load", LF_OK,
                     save_load_public(peer, bundle, bundle_size));
    SDK_CHECK_TRUE("libfuturo.save.topology.import.buffers",
                   save_buffers_alloc(&buffers));
    if (buffers.video == NULL || buffers.audio == NULL) goto cleanup;
    envelope = save_alloc_bytes(GN_MVS_SAVE_ENVELOPE_V1_BYTES);
    malformed = save_alloc_bytes(GN_MVS_SAVE_ENVELOPE_V1_BYTES);
    SDK_CHECK_TRUE("libfuturo.save.topology.import.envelope-alloc",
                   envelope != NULL && malformed != NULL);
    if (envelope == NULL || malformed == NULL) goto cleanup;

    /* The peer writes A SRAM and exports a valid envelope with the same media
     * identity as the fresh instance. */
    SDK_CHECK_STATUS("libfuturo.save.topology.import.peer-input", LF_OK,
                     save_set_input(peer, GN_MVS_INPUT_P1_A));
    lf_run_result result;
    SDK_CHECK_STATUS("libfuturo.save.topology.import.peer-advance", LF_OK,
                     save_advance(peer, &buffers, 1u, &result));
    size_t extent = 0u;
    gn_lf_save_receipt receipt;
    gn_lf_error_detail detail;
    SDK_CHECK_STATUS("libfuturo.save.topology.import.peer-export", LF_OK,
                     save_export(peer, envelope,
                                 GN_MVS_SAVE_ENVELOPE_V1_BYTES, &extent,
                                 &receipt, &detail));
    uint8_t peer_sram[SAVE_FIXTURE_OUTPUT_COUNT];
    SDK_CHECK_TRUE("libfuturo.save.topology.import.peer-sram",
                   save_fixture_read_sram(gn_lf_test_native_instance(peer),
                                          peer_sram));

    gn_mvs_save_info_v1 info;
    SDK_CHECK_TRUE("libfuturo.save.topology.import.query-before",
                   save_native_query(instance, &info));
    SDK_CHECK_U64("libfuturo.save.topology.import.before-dirty", 0u,
                  info.dirty);
    SDK_CHECK_U64("libfuturo.save.topology.import.before-startup", 1u,
                  info.startup_import_allowed);
    SDK_CHECK_U64("libfuturo.save.topology.import.before-scope", 0u,
                  info.scope_valid);

    SDK_CHECK_STATUS("libfuturo.save.topology.import.valid", LF_OK,
                     gn_lf_save_import_baseline_v1(
                         instance, envelope, GN_MVS_SAVE_ENVELOPE_V1_BYTES,
                         &detail, sizeof(detail)));
    SDK_CHECK_TRUE("libfuturo.save.topology.import.after-query",
                   save_native_query(instance, &info));
    SDK_CHECK_U64("libfuturo.save.topology.import.after-dirty", 0u, info.dirty);
    SDK_CHECK_U64("libfuturo.save.topology.import.after-baseline", 1u,
                  info.baseline_known);
    SDK_CHECK_U64("libfuturo.save.topology.import.after-scope", 1u,
                  info.scope_valid);
    uint8_t imported_sram[SAVE_FIXTURE_OUTPUT_COUNT];
    SDK_CHECK_TRUE("libfuturo.save.topology.import.after-sram",
                   save_fixture_read_sram(gn_lf_test_native_instance(instance),
                                          imported_sram));
    SDK_CHECK_TRUE("libfuturo.save.topology.import.copied-payload",
                   memcmp(imported_sram, peer_sram, sizeof(peer_sram)) == 0);

    /* The native contract allows a repeated authoritative startup import while
     * no guest or host work is pending. */
    SDK_CHECK_STATUS("libfuturo.save.topology.import.repeat", LF_OK,
                     gn_lf_save_import_baseline_v1(
                         instance, envelope, GN_MVS_SAVE_ENVELOPE_V1_BYTES,
                         &detail, sizeof(detail)));

    /* The first positive advance closes the startup gate permanently. Input B
     * differs from the imported A bytes, so the save lineage is dirty. */
    SDK_CHECK_STATUS("libfuturo.save.topology.import.input-b", LF_OK,
                     save_set_input(instance, GN_MVS_INPUT_P1_B));
    SDK_CHECK_STATUS("libfuturo.save.topology.import.advance", LF_OK,
                     save_advance(instance, &buffers, 1u, &result));
    SDK_CHECK_TRUE("libfuturo.save.topology.import.closed-query",
                   save_native_query(instance, &info));
    SDK_CHECK_U64("libfuturo.save.topology.import.closed-startup", 0u,
                  info.startup_import_allowed);
    SDK_CHECK_U64("libfuturo.save.topology.import.closed-dirty", 1u,
                  info.dirty);
    SDK_CHECK_STATUS("libfuturo.save.topology.import.closed",
                     LF_INVALID_ARGUMENT,
                     gn_lf_save_import_baseline_v1(
                         instance, envelope, GN_MVS_SAVE_ENVELOPE_V1_BYTES,
                         &detail, sizeof(detail)));
    SDK_CHECK_U64("libfuturo.save.topology.import.closed-reason",
                  GN_MVS_SAVE_REASON_STARTUP_CLOSED, detail.reason);

    /* A malformed magic and a malformed digest are rejected before any SRAM
     * copy; the six live SRAM bytes and dirty state are unchanged. */
    uint8_t sram_before[SAVE_FIXTURE_OUTPUT_COUNT];
    SDK_CHECK_TRUE("libfuturo.save.topology.import.sram-before",
                   save_fixture_read_sram(gn_lf_test_native_instance(instance),
                                          sram_before));
    memcpy(malformed, envelope, GN_MVS_SAVE_ENVELOPE_V1_BYTES);
    malformed[0] = (uint8_t)(malformed[0] ^ 0xffu);
    SDK_CHECK_STATUS("libfuturo.save.topology.import.bad-magic",
                     LF_INVALID_ARGUMENT,
                     gn_lf_save_import_baseline_v1(
                         instance, malformed, GN_MVS_SAVE_ENVELOPE_V1_BYTES,
                         &detail, sizeof(detail)));
    SDK_CHECK_U64("libfuturo.save.topology.import.bad-magic-reason",
                  GN_MVS_SAVE_REASON_FORMAT, detail.reason);
    memcpy(malformed, envelope, GN_MVS_SAVE_ENVELOPE_V1_BYTES);
    malformed[64] = (uint8_t)(malformed[64] ^ 0xffu);
    SDK_CHECK_STATUS("libfuturo.save.topology.import.bad-digest",
                     LF_INVALID_ARGUMENT,
                     gn_lf_save_import_baseline_v1(
                         instance, malformed, GN_MVS_SAVE_ENVELOPE_V1_BYTES,
                         &detail, sizeof(detail)));
    SDK_CHECK_U64("libfuturo.save.topology.import.bad-digest-reason",
                  GN_MVS_SAVE_REASON_INTEGRITY, detail.reason);
    uint8_t sram_after[SAVE_FIXTURE_OUTPUT_COUNT];
    SDK_CHECK_TRUE("libfuturo.save.topology.import.sram-after",
                   save_fixture_read_sram(gn_lf_test_native_instance(instance),
                                          sram_after));
    SDK_CHECK_TRUE("libfuturo.save.topology.import.malformed-no-copy",
                   memcmp(sram_before, sram_after, sizeof(sram_before)) == 0);
    SDK_CHECK_TRUE("libfuturo.save.topology.import.malformed-query",
                   save_native_query(instance, &info));
    SDK_CHECK_U64("libfuturo.save.topology.import.malformed-dirty", 1u,
                  info.dirty);

cleanup:
    free(malformed);
    free(envelope);
    save_buffers_free(&buffers);
    free(bundle);
    /* Both instances advanced after a guest SRAM write and never acked. */
    save_discard_instance(&peer);
    save_discard_instance(&instance);
}

/* The checked lifecycle: stock destroy refuses pending core SRAM through the
 * implicit REQUIRE_RESOLVED policy, the extension calls expose the explicit
 * policy, and ALLOW_DISCARD is the only route that reports the loss. A refusal
 * keeps the handle and every provider allocation usable. */
static void save_lifecycle(void) {
    SDK_CASE("libfuturo.save.lifecycle");
    lf_instance *instance = NULL;
    uint8_t *bundle = NULL;
    size_t bundle_size = 0u;
    uint8_t *before_state = NULL;
    uint8_t *after_state = NULL;
    size_t state_capacity = 0u;
    save_buffers buffers;
    memset(&buffers, 0, sizeof(buffers));

    bundle = save_public_bundle(&bundle_size);
    SDK_CHECK_TRUE("libfuturo.save.lifecycle.bundle", bundle != NULL);
    if (bundle == NULL) goto cleanup;
    SDK_CHECK_STATUS("libfuturo.save.lifecycle.create", LF_OK,
                     gn_lf_create(profile_id, NULL, &instance));
    if (instance == NULL) goto cleanup;
    SDK_CHECK_STATUS("libfuturo.save.lifecycle.load", LF_OK,
                     save_load_public(instance, bundle, bundle_size));
    SDK_CHECK_TRUE("libfuturo.save.lifecycle.buffers",
                   save_buffers_alloc(&buffers));
    if (buffers.video == NULL || buffers.audio == NULL) goto cleanup;

    /* Input A makes the guest write SRAM on its one execution; the stock
     * destroy must refuse and keep the handle usable. */
    SDK_CHECK_STATUS("libfuturo.save.lifecycle.input-a", LF_OK,
                     save_set_input(instance, GN_MVS_INPUT_P1_A));
    lf_run_result result;
    SDK_CHECK_STATUS("libfuturo.save.lifecycle.advance", LF_OK,
                     save_advance(instance, &buffers, 1u, &result));
    gn_mvs_save_info_v1 info;
    SDK_CHECK_TRUE("libfuturo.save.lifecycle.dirty-query",
                   save_native_query(instance, &info));
    SDK_CHECK_U64("libfuturo.save.lifecycle.dirty", 1u, info.dirty);
    SDK_CHECK_STATUS("libfuturo.save.lifecycle.stock-refused",
                     LF_INVALID_ARGUMENT, gn_lf_destroy(&instance));
    SDK_CHECK_TRUE("libfuturo.save.lifecycle.stock-kept", instance != NULL);
    if (instance == NULL) goto cleanup;
    const gn_lf_error_detail stock_detail = gn_lf_test_last_detail(instance);
    SDK_CHECK_U64("libfuturo.save.lifecycle.stock-reason",
                  GN_MVS_SAVE_REASON_HOST_WORK_PENDING, stock_detail.reason);
    SDK_CHECK_U64("libfuturo.save.lifecycle.stock-operation", 11u,
                  stock_detail.operation);
    /* The refused handle is still usable: resolving the pending work through
     * the host protocol and destroying again succeeds. */
    SDK_CHECK_STATUS("libfuturo.save.lifecycle.stock-resolve", LF_OK,
                     save_resolve_pending(instance));
    SDK_CHECK_STATUS("libfuturo.save.lifecycle.stock-destroy", LF_OK,
                     gn_lf_destroy(&instance));
    SDK_CHECK_TRUE("libfuturo.save.lifecycle.stock-cleared", instance == NULL);

    /* Checked destroy on a second dirty instance: REQUIRE_RESOLVED and a
     * missing attestation both refuse without touching the caller result
     * record or freeing anything; ALLOW_DISCARD with the attestation succeeds
     * and reports the discarded work. */
    save_allocator destroy_allocator;
    memset(&destroy_allocator, 0, sizeof(destroy_allocator));
    SDK_CHECK_STATUS("libfuturo.save.lifecycle.checked-create", LF_OK,
                     save_create_counted(&destroy_allocator, &instance));
    if (instance == NULL) goto cleanup;
    SDK_CHECK_STATUS("libfuturo.save.lifecycle.checked-load", LF_OK,
                     save_load_public(instance, bundle, bundle_size));
    SDK_CHECK_STATUS("libfuturo.save.lifecycle.checked-input-a", LF_OK,
                     save_set_input(instance, GN_MVS_INPUT_P1_A));
    SDK_CHECK_STATUS("libfuturo.save.lifecycle.checked-advance", LF_OK,
                     save_advance(instance, &buffers, 1u, &result));
    gn_lf_lifecycle_result lifecycle;
    gn_lf_error_detail detail;
    save_lifecycle_result_sentinel(&lifecycle);
    memset(&detail, 0, sizeof(detail));
    SDK_CHECK_STATUS("libfuturo.save.lifecycle.checked-require-refused",
                     LF_INVALID_ARGUMENT,
                     save_destroy_checked(&instance,
                                          GN_LF_LIFECYCLE_REQUIRE_RESOLVED, 1u,
                                          &lifecycle, &detail));
    SDK_CHECK_TRUE("libfuturo.save.lifecycle.checked-require-kept",
                   instance != NULL);
    SDK_CHECK_U64("libfuturo.save.lifecycle.checked-require-reason",
                  GN_MVS_SAVE_REASON_HOST_WORK_PENDING, detail.reason);
    SDK_CHECK_U64("libfuturo.save.lifecycle.checked-require-untouched",
                  UINT32_C(0xffffffff), lifecycle.discarded_pending);
    SDK_CHECK_U64("libfuturo.save.lifecycle.checked-require-no-free", 0u,
                  destroy_allocator.deallocations);

    save_lifecycle_result_sentinel(&lifecycle);
    memset(&detail, 0, sizeof(detail));
    SDK_CHECK_STATUS("libfuturo.save.lifecycle.checked-attestation-refused",
                     LF_INVALID_ARGUMENT,
                     save_destroy_checked(&instance,
                                          GN_LF_LIFECYCLE_ALLOW_DISCARD, 0u,
                                          &lifecycle, &detail));
    SDK_CHECK_TRUE("libfuturo.save.lifecycle.checked-attestation-kept",
                   instance != NULL);
    SDK_CHECK_U64("libfuturo.save.lifecycle.checked-attestation-reason",
                  GN_MVS_SAVE_REASON_HOST_WORK_PENDING, detail.reason);
    SDK_CHECK_U64("libfuturo.save.lifecycle.checked-attestation-untouched",
                  UINT32_C(0xffffffff), lifecycle.discarded_pending);

    /* Destroy contract: `owned` must point at the host's own handle slot. An
     * interior pointer into provider memory is invalid caller use with
     * unspecified behavior (the pinned libfuturo contract: aliasing is invalid
     * caller use and runtime detection is not promised; the native
     * gn_destroy_checked_v1 has the same contract). Only the deterministic
     * in-contract rejections are exercised here: the record base, and an offset
     * onto a field that holds a readable pointer. Two interior offsets are out
     * of contract and deliberately not covered, so no gate claims to detect
     * them: `allocator_context` (the context below is exactly 8 bytes, so the
     * tag read at +8 is out of bounds) and `last_detail` (the candidate pointer
     * becomes an interior integer and the tag read is arbitrary). */
    save_tiny_allocator tiny_allocator;
    memset(&tiny_allocator, 0, sizeof(tiny_allocator));
    lf_instance *alias_instance = NULL;
    SDK_CHECK_STATUS("libfuturo.save.lifecycle.alias-create", LF_OK,
                     save_create_tiny(&tiny_allocator, &alias_instance));
    if (alias_instance == NULL) goto cleanup;
    lf_instance *const alias_record = alias_instance;
    gn_instance *const alias_native = alias_record->native;
    save_lifecycle_result_sentinel(&lifecycle);
    memset(&detail, 0, sizeof(detail));
    /* Base: the slot holds the record address itself, so the candidate pointer
     * is the real native handle and the tag read is in bounds. */
    SDK_CHECK_STATUS("libfuturo.save.lifecycle.alias-base-rejected",
                     LF_INVALID_ARGUMENT,
                     save_destroy_checked((lf_instance **)(void *)alias_record,
                                          GN_LF_LIFECYCLE_REQUIRE_RESOLVED, 1u,
                                          &lifecycle, &detail));
    /* Safe offset: `allocate` holds a function pointer, so the candidate
     * pointer is a readable code address (or is rejected by the alignment
     * guard) and no out-of-bounds read occurs. */
    SDK_CHECK_STATUS(
        "libfuturo.save.lifecycle.alias-safe-offset-rejected",
        LF_INVALID_ARGUMENT,
        save_destroy_checked(
            (lf_instance **)(void *)((uint8_t *)alias_record +
                                     offsetof(lf_instance, allocate)),
            GN_LF_LIFECYCLE_REQUIRE_RESOLVED, 1u, &lifecycle, &detail));
    SDK_CHECK_STATUS("libfuturo.save.lifecycle.alias-stock-base-rejected",
                     LF_INVALID_ARGUMENT,
                     gn_lf_destroy((lf_instance **)(void *)alias_record));
    SDK_CHECK_STATUS(
        "libfuturo.save.lifecycle.alias-stock-offset-rejected",
        LF_INVALID_ARGUMENT,
        gn_lf_destroy(
            (lf_instance **)(void *)((uint8_t *)alias_record +
                                     offsetof(lf_instance, allocate))));
    SDK_CHECK_TRUE("libfuturo.save.lifecycle.alias-kept",
                   alias_instance == alias_record &&
                       alias_record->native == alias_native);
    SDK_CHECK_U64("libfuturo.save.lifecycle.alias-no-free", 0u,
                  tiny_allocator.deallocations);
    SDK_CHECK_STATUS("libfuturo.save.lifecycle.alias-destroy", LF_OK,
                     gn_lf_destroy(&alias_instance));
    SDK_CHECK_TRUE("libfuturo.save.lifecycle.alias-cleared",
                   alias_instance == NULL);
    SDK_CHECK_U64("libfuturo.save.lifecycle.alias-destroy-balanced", 1u,
                  tiny_allocator.deallocations);

    save_lifecycle_result_sentinel(&lifecycle);
    memset(&detail, 0, sizeof(detail));
    SDK_CHECK_STATUS("libfuturo.save.lifecycle.checked-discard", LF_OK,
                     save_destroy_checked(&instance,
                                          GN_LF_LIFECYCLE_ALLOW_DISCARD, 1u,
                                          &lifecycle, &detail));
    SDK_CHECK_TRUE("libfuturo.save.lifecycle.checked-discard-cleared",
                   instance == NULL);
    SDK_CHECK_U64("libfuturo.save.lifecycle.checked-discard-size",
                  sizeof(gn_lf_lifecycle_result), lifecycle.struct_size);
    SDK_CHECK_U64("libfuturo.save.lifecycle.checked-discard-pending", 1u,
                  lifecycle.discarded_pending);
    SDK_CHECK_U64("libfuturo.save.lifecycle.checked-discard-balanced",
                  (uint64_t)destroy_allocator.allocations,
                  destroy_allocator.deallocations);

    /* Checked unload: REQUIRE_RESOLVED refuses and the instance keeps
     * advancing; ALLOW_DISCARD unloads, reports the loss and leaves a handle
     * that a stock destroy can still release. */
    save_allocator unload_allocator;
    memset(&unload_allocator, 0, sizeof(unload_allocator));
    SDK_CHECK_STATUS("libfuturo.save.lifecycle.unload-create", LF_OK,
                     save_create_counted(&unload_allocator, &instance));
    if (instance == NULL) goto cleanup;
    SDK_CHECK_STATUS("libfuturo.save.lifecycle.unload-load", LF_OK,
                     save_load_public(instance, bundle, bundle_size));
    SDK_CHECK_STATUS("libfuturo.save.lifecycle.unload-input-a", LF_OK,
                     save_set_input(instance, GN_MVS_INPUT_P1_A));
    SDK_CHECK_STATUS("libfuturo.save.lifecycle.unload-advance", LF_OK,
                     save_advance(instance, &buffers, 1u, &result));
    save_lifecycle_result_sentinel(&lifecycle);
    memset(&detail, 0, sizeof(detail));
    SDK_CHECK_STATUS("libfuturo.save.lifecycle.unload-refused",
                     LF_INVALID_ARGUMENT,
                     save_unload_checked(instance,
                                         GN_LF_LIFECYCLE_REQUIRE_RESOLVED, 1u,
                                         &lifecycle, &detail));
    SDK_CHECK_U64("libfuturo.save.lifecycle.unload-refused-reason",
                  GN_MVS_SAVE_REASON_HOST_WORK_PENDING, detail.reason);
    SDK_CHECK_U64("libfuturo.save.lifecycle.unload-refused-untouched",
                  UINT32_C(0xffffffff), lifecycle.discarded_pending);
    SDK_CHECK_STATUS("libfuturo.save.lifecycle.unload-advance-after-refusal",
                     LF_OK, save_advance(instance, &buffers, 1u, &result));

    save_lifecycle_result_sentinel(&lifecycle);
    memset(&detail, 0, sizeof(detail));
    SDK_CHECK_STATUS("libfuturo.save.lifecycle.unload-discard", LF_OK,
                     save_unload_checked(instance,
                                         GN_LF_LIFECYCLE_ALLOW_DISCARD, 1u,
                                         &lifecycle, &detail));
    SDK_CHECK_U64("libfuturo.save.lifecycle.unload-discard-size",
                  sizeof(gn_lf_lifecycle_result), lifecycle.struct_size);
    SDK_CHECK_U64("libfuturo.save.lifecycle.unload-discard-pending", 1u,
                  lifecycle.discarded_pending);
    SDK_CHECK_STATUS("libfuturo.save.lifecycle.unload-advance-rejected",
                     LF_INVALID_ARGUMENT,
                     save_advance(instance, &buffers, 1u, &result));
    SDK_CHECK_STATUS("libfuturo.save.lifecycle.unload-destroy", LF_OK,
                     gn_lf_destroy(&instance));
    SDK_CHECK_TRUE("libfuturo.save.lifecycle.unload-cleared",
                   instance == NULL);
    SDK_CHECK_U64("libfuturo.save.lifecycle.unload-balanced",
                  (uint64_t)unload_allocator.allocations,
                  unload_allocator.deallocations);

    /* Replacement refuses pending core SRAM: the refused load leaves a
     * byte-identical native capture and a handle that still advances. */
    SDK_CHECK_STATUS("libfuturo.save.lifecycle.replace-create", LF_OK,
                     gn_lf_create(profile_id, NULL, &instance));
    if (instance == NULL) goto cleanup;
    SDK_CHECK_STATUS("libfuturo.save.lifecycle.replace-load", LF_OK,
                     save_load_public(instance, bundle, bundle_size));
    SDK_CHECK_STATUS("libfuturo.save.lifecycle.replace-input-a", LF_OK,
                     save_set_input(instance, GN_MVS_INPUT_P1_A));
    SDK_CHECK_STATUS("libfuturo.save.lifecycle.replace-advance", LF_OK,
                     save_advance(instance, &buffers, 1u, &result));
    gn_instance *const native = gn_lf_test_native_instance(instance);
    SDK_CHECK_TRUE("libfuturo.save.lifecycle.replace-native", native != NULL);
    if (native == NULL) goto cleanup;
    SDK_CHECK_STATUS("libfuturo.save.lifecycle.replace-capacity", GN_STATUS_OK,
                     gn_state_capacity_v1(native, &state_capacity));
    before_state = (uint8_t *)save_alloc_bytes(state_capacity);
    after_state = (uint8_t *)save_alloc_bytes(state_capacity);
    SDK_CHECK_TRUE("libfuturo.save.lifecycle.replace-state-buffers",
                   before_state != NULL && after_state != NULL);
    if (before_state == NULL || after_state == NULL) goto cleanup;
    size_t before_written = 0u;
    gn_state_detail_v1 state_detail;
    memset(&state_detail, 0, sizeof(state_detail));
    SDK_CHECK_STATUS("libfuturo.save.lifecycle.replace-capture",
                     GN_STATUS_OK,
                     gn_state_capture_v1(native, before_state, state_capacity,
                                         &before_written, &state_detail,
                                         sizeof(state_detail)));
    SDK_CHECK_STATUS("libfuturo.save.lifecycle.replace-refused",
                     LF_INVALID_ARGUMENT,
                     save_load_public(instance, bundle, bundle_size));
    SDK_CHECK_TRUE("libfuturo.save.lifecycle.replace-kept", instance != NULL);
    if (instance == NULL) goto cleanup;
    const gn_lf_error_detail replace_detail = gn_lf_test_last_detail(instance);
    SDK_CHECK_U64("libfuturo.save.lifecycle.replace-reason",
                  GN_MVS_SAVE_REASON_HOST_WORK_PENDING, replace_detail.reason);
    size_t after_written = 0u;
    memset(&state_detail, 0, sizeof(state_detail));
    SDK_CHECK_STATUS("libfuturo.save.lifecycle.replace-recapture",
                     GN_STATUS_OK,
                     gn_state_capture_v1(native, after_state, state_capacity,
                                         &after_written, &state_detail,
                                         sizeof(state_detail)));
    SDK_CHECK_U64("libfuturo.save.lifecycle.replace-extent", before_written,
                  after_written);
    SDK_CHECK_TRUE("libfuturo.save.lifecycle.replace-identical",
                   memcmp(before_state, after_state, state_capacity) == 0);
    SDK_CHECK_STATUS("libfuturo.save.lifecycle.replace-usable", LF_OK,
                     save_advance(instance, &buffers, 1u, &result));
    SDK_CHECK_STATUS("libfuturo.save.lifecycle.replace-resolve", LF_OK,
                     save_resolve_pending(instance));
    SDK_CHECK_STATUS("libfuturo.save.lifecycle.replace-reload", LF_OK,
                     save_load_public(instance, bundle, bundle_size));
    SDK_CHECK_STATUS("libfuturo.save.lifecycle.replace-destroy", LF_OK,
                     gn_lf_destroy(&instance));

cleanup:
    free(after_state);
    free(before_state);
    save_buffers_free(&buffers);
    free(bundle);
    if (instance != NULL) save_discard_instance(&instance);
}

/* The twelve stock mappings must all be functional on the opaque handle. This
 * case calls each one with a valid request and asserts the exact status; none
 * may return LF_UNSUPPORTED. It also checks the media identity, extent and
 * generation contract on the copy call. */
static void save_stock_mappings(void) {
    SDK_CASE("libfuturo.save.stock.mappings");
    lf_instance *instance = NULL;
    lf_instance *importer = NULL;
    lf_instance *clean = NULL;
    uint8_t *bundle = NULL;
    size_t bundle_size = 0u;
    uint8_t *snapshot = NULL;
    size_t snapshot_size = 0u;
    uint8_t *envelope = NULL;
    save_buffers buffers;
    memset(&buffers, 0, sizeof(buffers));

    bundle = save_public_bundle(&bundle_size);
    SDK_CHECK_TRUE("libfuturo.save.stock.mappings.bundle", bundle != NULL);
    if (bundle == NULL) goto cleanup;

    SDK_CHECK_STATUS("libfuturo.save.stock.mappings.create", LF_OK,
                     gn_lf_create(profile_id, NULL, &instance));
    if (instance == NULL) goto cleanup;
    lf_profile profile;
    memset(&profile, 0, sizeof(profile));
    profile.struct_size = sizeof(profile);
    SDK_CHECK_STATUS("libfuturo.save.stock.mappings.get-profile", LF_OK,
                     gn_lf_get_profile(profile_id, configuration_id,
                                       &profile));
    uint32_t supported = 0u;
    SDK_CHECK_STATUS("libfuturo.save.stock.mappings.get-capability", LF_OK,
                     gn_lf_get_capability(profile_id, configuration_id,
                                          LF_CAP_IN_MEMORY_MEDIA_COPY,
                                          &supported));
    /* The supported value is flipped and asserted by the provider lane; this
     * case only proves the mapping itself is functional. */
    SDK_CHECK_TRUE("libfuturo.save.stock.mappings.get-capability-valid",
                   supported <= 1u);
    SDK_CHECK_STATUS("libfuturo.save.stock.mappings.load", LF_OK,
                     save_load_public(instance, bundle, bundle_size));

    SDK_CHECK_STATUS("libfuturo.save.stock.mappings.get-snapshot-size", LF_OK,
                     gn_lf_get_snapshot_size(instance, &snapshot_size));
    snapshot = save_alloc_bytes(snapshot_size);
    SDK_CHECK_TRUE("libfuturo.save.stock.mappings.snapshot-alloc",
                   snapshot != NULL && snapshot_size != 0u);
    if (snapshot == NULL || snapshot_size == 0u) goto cleanup;
    SDK_CHECK_STATUS("libfuturo.save.stock.mappings.capture-snapshot", LF_OK,
                     gn_lf_capture_snapshot(instance, snapshot,
                                            snapshot_size));
    SDK_CHECK_STATUS("libfuturo.save.stock.mappings.restore-snapshot", LF_OK,
                     gn_lf_restore_snapshot(instance, snapshot,
                                            snapshot_size));

    SDK_CHECK_STATUS("libfuturo.save.stock.mappings.set-input", LF_OK,
                     save_set_input(instance, GN_MVS_INPUT_P1_A));
    SDK_CHECK_TRUE("libfuturo.save.stock.mappings.buffers",
                   save_buffers_alloc(&buffers));
    if (buffers.video == NULL || buffers.audio == NULL) goto cleanup;
    lf_run_result result;
    SDK_CHECK_STATUS("libfuturo.save.stock.mappings.advance", LF_OK,
                     save_advance(instance, &buffers, 1u, &result));

    envelope = save_alloc_bytes(GN_MVS_SAVE_ENVELOPE_V1_BYTES);
    SDK_CHECK_TRUE("libfuturo.save.stock.mappings.envelope-alloc",
                   envelope != NULL);
    if (envelope == NULL) goto cleanup;
    lf_media_info media_info;
    SDK_CHECK_STATUS("libfuturo.save.stock.mappings.copy-media", LF_OK,
                     save_copy_media(instance, envelope,
                                     GN_MVS_SAVE_ENVELOPE_V1_BYTES,
                                     &media_info));
    SDK_CHECK_TRUE("libfuturo.save.stock.mappings.copy-identity",
                   media_info.identity != NULL &&
                       strcmp(media_info.identity,
                              "glueyneo-mvs-sram-v1") == 0);
    SDK_CHECK_U64("libfuturo.save.stock.mappings.copy-extent",
                  GN_MVS_SAVE_ENVELOPE_V1_BYTES, media_info.extent_bytes);
    SDK_CHECK_U64("libfuturo.save.stock.mappings.copy-generation",
                  instance->guest_generation, media_info.guest_generation);

    /* Import is a startup operation: a fresh loaded instance accepts the
     * canonical envelope before its first advance. */
    SDK_CHECK_STATUS("libfuturo.save.stock.mappings.import-create", LF_OK,
                     gn_lf_create(profile_id, NULL, &importer));
    if (importer == NULL) goto cleanup;
    SDK_CHECK_STATUS("libfuturo.save.stock.mappings.import-load", LF_OK,
                     save_load_public(importer, bundle, bundle_size));
    SDK_CHECK_STATUS("libfuturo.save.stock.mappings.import-media", LF_OK,
                     gn_lf_import_media(importer, "glueyneo-mvs-sram-v1",
                                        envelope,
                                        GN_MVS_SAVE_ENVELOPE_V1_BYTES));

    /* Destroy is proven on a separate clean instance so the primary handle
     * remains available for the cleanup below. */
    SDK_CHECK_STATUS("libfuturo.save.stock.mappings.destroy-create", LF_OK,
                     gn_lf_create(profile_id, NULL, &clean));
    if (clean == NULL) goto cleanup;
    SDK_CHECK_STATUS("libfuturo.save.stock.mappings.destroy", LF_OK,
                     gn_lf_destroy(&clean));
    SDK_CHECK_TRUE("libfuturo.save.stock.mappings.destroy-cleared",
                   clean == NULL);

cleanup:
    save_buffers_free(&buffers);
    free(envelope);
    free(snapshot);
    free(bundle);
    save_discard_instance(&instance);
    save_discard_instance(&importer);
    if (clean != NULL)
        SDK_CHECK_STATUS("libfuturo.save.stock.mappings.destroy-cleanup",
                         LF_OK, gn_lf_destroy(&clean));
}

/* Every copy/import caller error is rejected before any write. A short
 * destination writes nothing and leaves the caller record untouched. */
static void save_stock_rejections(void) {
    SDK_CASE("libfuturo.save.stock.rejections");
    lf_instance *instance = NULL;
    uint8_t *bundle = NULL;
    size_t bundle_size = 0u;

    bundle = save_public_bundle(&bundle_size);
    SDK_CHECK_TRUE("libfuturo.save.stock.rejections.bundle", bundle != NULL);
    if (bundle == NULL) goto cleanup;
    SDK_CHECK_STATUS("libfuturo.save.stock.rejections.create", LF_OK,
                     gn_lf_create(profile_id, NULL, &instance));
    if (instance == NULL) goto cleanup;
    SDK_CHECK_STATUS("libfuturo.save.stock.rejections.load", LF_OK,
                     save_load_public(instance, bundle, bundle_size));

    uint8_t destination[64];
    memset(destination, 0xa5, sizeof(destination));
    lf_media_info out;
    memset(&out, 0, sizeof(out));
    out.struct_size = sizeof(out);
    out.identity = "sentinel";
    out.extent_bytes = (size_t)1234u;
    out.guest_generation = UINT64_C(77);
    const lf_media_info before = out;
    SDK_CHECK_STATUS("libfuturo.save.stock.rejections.short-capacity",
                     LF_BUFFER_TOO_SMALL,
                     gn_lf_copy_media(instance, destination, 1u, &out));
    SDK_CHECK_TRUE("libfuturo.save.stock.rejections.short-no-write",
                   save_bytes_are(destination, sizeof(destination), 0xa5u));
    SDK_CHECK_TRUE("libfuturo.save.stock.rejections.short-out-untouched",
                   memcmp(&out, &before, sizeof(out)) == 0);
    /* A zero-capacity destination is the same short-buffer condition and reports
     * the same host-visible status as a capacity of one. */
    SDK_CHECK_STATUS("libfuturo.save.stock.rejections.zero-capacity",
                     LF_BUFFER_TOO_SMALL,
                     gn_lf_copy_media(instance, destination, 0u, &out));
    SDK_CHECK_TRUE("libfuturo.save.stock.rejections.zero-no-write",
                   save_bytes_are(destination, sizeof(destination), 0xa5u));
    SDK_CHECK_TRUE("libfuturo.save.stock.rejections.zero-out-untouched",
                   memcmp(&out, &before, sizeof(out)) == 0);
    const gn_lf_error_detail short_detail = gn_lf_test_last_detail(instance);
    SDK_CHECK_U64("libfuturo.save.stock.rejections.short-operation", 12u,
                  short_detail.operation);
    SDK_CHECK_U64("libfuturo.save.stock.rejections.short-reason",
                  GN_MVS_SAVE_REASON_CAPACITY, short_detail.reason);

    SDK_CHECK_STATUS("libfuturo.save.stock.rejections.null-out",
                     LF_INVALID_ARGUMENT,
                     gn_lf_copy_media(instance, destination,
                                      sizeof(destination), NULL));
    lf_media_info wrong_size;
    memset(&wrong_size, 0, sizeof(wrong_size));
    wrong_size.struct_size = sizeof(wrong_size) - 1u;
    SDK_CHECK_STATUS("libfuturo.save.stock.rejections.wrong-out-size",
                     LF_INVALID_ARGUMENT,
                     gn_lf_copy_media(instance, destination,
                                      sizeof(destination), &wrong_size));
    SDK_CHECK_STATUS("libfuturo.save.stock.rejections.out-record-alias",
                     LF_INVALID_ARGUMENT,
                     gn_lf_copy_media(instance, destination,
                                      sizeof(destination),
                                      (lf_media_info *)(void *)instance));
    SDK_CHECK_STATUS(
        "libfuturo.save.stock.rejections.destination-record-alias",
        LF_INVALID_ARGUMENT,
        gn_lf_copy_media(instance, (uint8_t *)(void *)instance, 8u, &out));

    SDK_CHECK_STATUS("libfuturo.save.stock.rejections.import-null-instance",
                     LF_INVALID_ARGUMENT,
                     gn_lf_import_media(NULL, "glueyneo-mvs-sram-v1",
                                        destination, 1u));
    SDK_CHECK_STATUS("libfuturo.save.stock.rejections.import-null-identity",
                     LF_INVALID_ARGUMENT,
                     gn_lf_import_media(instance, NULL, destination, 1u));
    SDK_CHECK_STATUS("libfuturo.save.stock.rejections.import-wrong-identity",
                     LF_INVALID_ARGUMENT,
                     gn_lf_import_media(instance, "glueyneo-mvs-sram-v0",
                                        destination, 1u));
    SDK_CHECK_U64("libfuturo.save.stock.rejections.import-identity-reason",
                  GN_MVS_SAVE_REASON_MEDIA_IDENTITY,
                  gn_lf_test_last_detail(instance).reason);
    SDK_CHECK_STATUS("libfuturo.save.stock.rejections.import-null-source",
                     LF_INVALID_ARGUMENT,
                     gn_lf_import_media(instance, "glueyneo-mvs-sram-v1",
                                        NULL,
                                        GN_MVS_SAVE_ENVELOPE_V1_BYTES));
    SDK_CHECK_STATUS(
        "libfuturo.save.stock.rejections.import-unrepresentable",
        LF_INVALID_ARGUMENT,
        gn_lf_import_media(instance, "glueyneo-mvs-sram-v1", destination,
                           SIZE_MAX));

cleanup:
    free(bundle);
    save_discard_instance(&instance);
}

/* The generation is a payload-change counter: 1 after load, unchanged on the
 * first observation and on identical bytes, +1 when the observed 65,536-byte
 * payload differs, and saturated at UINT64_MAX. */
static void save_stock_generation(void) {
    SDK_CASE("libfuturo.save.stock.generation");
    lf_instance *instance = NULL;
    lf_instance *peer = NULL;
    uint8_t *bundle = NULL;
    size_t bundle_size = 0u;
    uint8_t *envelope = NULL;
    uint8_t *state_a = NULL;
    uint8_t *state_b = NULL;
    size_t state_a_size = 0u;
    size_t state_b_size = 0u;
    save_buffers buffers;
    memset(&buffers, 0, sizeof(buffers));

    bundle = save_public_bundle(&bundle_size);
    SDK_CHECK_TRUE("libfuturo.save.stock.generation.bundle", bundle != NULL);
    if (bundle == NULL) goto cleanup;
    SDK_CHECK_STATUS("libfuturo.save.stock.generation.create", LF_OK,
                     gn_lf_create(profile_id, NULL, &instance));
    if (instance == NULL) goto cleanup;
    SDK_CHECK_STATUS("libfuturo.save.stock.generation.load", LF_OK,
                     save_load_public(instance, bundle, bundle_size));
    SDK_CHECK_TRUE("libfuturo.save.stock.generation.buffers",
                   save_buffers_alloc(&buffers));
    if (buffers.video == NULL || buffers.audio == NULL) goto cleanup;
    envelope = save_alloc_bytes(GN_MVS_SAVE_ENVELOPE_V1_BYTES);
    SDK_CHECK_TRUE("libfuturo.save.stock.generation.envelope-alloc",
                   envelope != NULL);
    if (envelope == NULL) goto cleanup;

    /* The first observation establishes the mirror without incrementing. */
    lf_media_info media_info;
    SDK_CHECK_STATUS("libfuturo.save.stock.generation.copy-first", LF_OK,
                     save_copy_media(instance, envelope,
                                     GN_MVS_SAVE_ENVELOPE_V1_BYTES,
                                     &media_info));
    SDK_CHECK_U64("libfuturo.save.stock.generation.first-generation", 1u,
                  media_info.guest_generation);
    SDK_CHECK_U64("libfuturo.save.stock.generation.first-extent",
                  GN_MVS_SAVE_ENVELOPE_V1_BYTES, media_info.extent_bytes);
    SDK_CHECK_TRUE("libfuturo.save.stock.generation.first-identity",
                   media_info.identity != NULL &&
                       strcmp(media_info.identity,
                              "glueyneo-mvs-sram-v1") == 0);
    SDK_CHECK_STATUS("libfuturo.save.stock.generation.copy-repeat", LF_OK,
                     save_copy_media(instance, envelope,
                                     GN_MVS_SAVE_ENVELOPE_V1_BYTES,
                                     &media_info));
    SDK_CHECK_U64("libfuturo.save.stock.generation.repeat-generation", 1u,
                  media_info.guest_generation);

    /* Input A makes the guest write its A bytes on its first execution. */
    SDK_CHECK_STATUS("libfuturo.save.stock.generation.input-a", LF_OK,
                     save_set_input(instance, GN_MVS_INPUT_P1_A));
    lf_run_result result;
    SDK_CHECK_STATUS("libfuturo.save.stock.generation.advance-a", LF_OK,
                     save_advance(instance, &buffers, 1u, &result));
    SDK_CHECK_TRUE("libfuturo.save.stock.generation.live-a",
                   save_live_sram_matches(instance, save_expected_a));
    SDK_CHECK_STATUS("libfuturo.save.stock.generation.size-a", LF_OK,
                     gn_lf_get_snapshot_size(instance, &state_a_size));
    state_a = save_capture_exact(instance, state_a_size);
    SDK_CHECK_TRUE("libfuturo.save.stock.generation.capture-a",
                   state_a != NULL);
    if (state_a == NULL) goto cleanup;
    SDK_CHECK_STATUS("libfuturo.save.stock.generation.copy-a", LF_OK,
                     save_copy_media(instance, envelope,
                                     GN_MVS_SAVE_ENVELOPE_V1_BYTES,
                                     &media_info));
    SDK_CHECK_U64("libfuturo.save.stock.generation.changed-generation", 2u,
                  media_info.guest_generation);
    SDK_CHECK_TRUE("libfuturo.save.stock.generation.payload-a",
                   save_payload_matches(envelope, save_expected_a));
    SDK_CHECK_STATUS("libfuturo.save.stock.generation.copy-a-repeat", LF_OK,
                     save_copy_media(instance, envelope,
                                     GN_MVS_SAVE_ENVELOPE_V1_BYTES,
                                     &media_info));
    SDK_CHECK_U64("libfuturo.save.stock.generation.a-repeat-generation", 2u,
                  media_info.guest_generation);

    /* A peer instance runs B from its first execution, so its capture carries
     * the B bytes even though the primary guest has already self-branched. */
    SDK_CHECK_STATUS("libfuturo.save.stock.generation.peer-create", LF_OK,
                     gn_lf_create(profile_id, NULL, &peer));
    if (peer == NULL) goto cleanup;
    SDK_CHECK_STATUS("libfuturo.save.stock.generation.peer-load", LF_OK,
                     save_load_public(peer, bundle, bundle_size));
    SDK_CHECK_STATUS("libfuturo.save.stock.generation.peer-input", LF_OK,
                     save_set_input(peer, GN_MVS_INPUT_P1_B));
    SDK_CHECK_STATUS("libfuturo.save.stock.generation.peer-advance", LF_OK,
                     save_advance(peer, &buffers, 1u, &result));
    SDK_CHECK_TRUE("libfuturo.save.stock.generation.live-b",
                   save_live_sram_matches(peer, save_expected_b));
    SDK_CHECK_STATUS("libfuturo.save.stock.generation.size-b", LF_OK,
                     gn_lf_get_snapshot_size(peer, &state_b_size));
    state_b = save_capture_exact(peer, state_b_size);
    SDK_CHECK_TRUE("libfuturo.save.stock.generation.capture-b",
                   state_b != NULL);
    if (state_b == NULL) goto cleanup;

    /* A historical restore whose bytes equal the last observation leaves the
     * generation unchanged; a restore that changes them increments once. */
    SDK_CHECK_STATUS("libfuturo.save.stock.generation.restore-a", LF_OK,
                     gn_lf_restore_snapshot(instance, state_a, state_a_size));
    SDK_CHECK_STATUS("libfuturo.save.stock.generation.copy-restored-a", LF_OK,
                     save_copy_media(instance, envelope,
                                     GN_MVS_SAVE_ENVELOPE_V1_BYTES,
                                     &media_info));
    SDK_CHECK_U64("libfuturo.save.stock.generation.identical-restore", 2u,
                  media_info.guest_generation);
    SDK_CHECK_STATUS("libfuturo.save.stock.generation.restore-b", LF_OK,
                     gn_lf_restore_snapshot(instance, state_b, state_b_size));
    SDK_CHECK_STATUS("libfuturo.save.stock.generation.copy-restored-b", LF_OK,
                     save_copy_media(instance, envelope,
                                     GN_MVS_SAVE_ENVELOPE_V1_BYTES,
                                     &media_info));
    SDK_CHECK_U64("libfuturo.save.stock.generation.changed-restore", 3u,
                  media_info.guest_generation);
    SDK_CHECK_TRUE("libfuturo.save.stock.generation.payload-b",
                   save_payload_matches(envelope, save_expected_b));

    /* Saturation: a changed payload at UINT64_MAX stays UINT64_MAX and the
     * mirror still tracks the observed bytes. */
    instance->guest_generation = UINT64_MAX;
    SDK_CHECK_STATUS("libfuturo.save.stock.generation.restore-a-again", LF_OK,
                     gn_lf_restore_snapshot(instance, state_a, state_a_size));
    SDK_CHECK_STATUS("libfuturo.save.stock.generation.copy-saturated", LF_OK,
                     save_copy_media(instance, envelope,
                                     GN_MVS_SAVE_ENVELOPE_V1_BYTES,
                                     &media_info));
    SDK_CHECK_U64("libfuturo.save.stock.generation.saturated", UINT64_MAX,
                  media_info.guest_generation);
    SDK_CHECK_U64("libfuturo.save.stock.generation.saturated-instance",
                  UINT64_MAX, instance->guest_generation);
    SDK_CHECK_TRUE(
        "libfuturo.save.stock.generation.mirror-tracks-payload",
        instance->media_mirror != NULL && instance->media_mirror_valid != 0u &&
            memcmp(instance->media_mirror,
                   envelope + GN_MVS_SAVE_HEADER_V1_BYTES,
                   GN_MVS_SAVE_PAYLOAD_V1_BYTES) == 0);

cleanup:
    free(state_b);
    free(state_a);
    free(envelope);
    save_buffers_free(&buffers);
    free(bundle);
    save_discard_instance(&instance);
    save_discard_instance(&peer);
}

/* Import is startup-only and establishes the mirror without incrementing; a
 * rejected import copies no SRAM and changes no generation. */
static void save_stock_import(void) {
    SDK_CASE("libfuturo.save.stock.import");
    lf_instance *peer = NULL;
    lf_instance *peer_b = NULL;
    lf_instance *import_first = NULL;
    lf_instance *copy_first = NULL;
    uint8_t *bundle = NULL;
    size_t bundle_size = 0u;
    uint8_t *envelope = NULL;
    uint8_t *envelope_b = NULL;
    uint8_t *malformed = NULL;
    save_buffers buffers;
    memset(&buffers, 0, sizeof(buffers));

    bundle = save_public_bundle(&bundle_size);
    SDK_CHECK_TRUE("libfuturo.save.stock.import.bundle", bundle != NULL);
    if (bundle == NULL) goto cleanup;
    envelope = save_alloc_bytes(GN_MVS_SAVE_ENVELOPE_V1_BYTES);
    envelope_b = save_alloc_bytes(GN_MVS_SAVE_ENVELOPE_V1_BYTES);
    malformed = save_alloc_bytes(GN_MVS_SAVE_ENVELOPE_V1_BYTES);
    SDK_CHECK_TRUE("libfuturo.save.stock.import.envelope-alloc",
                   envelope != NULL && envelope_b != NULL &&
                       malformed != NULL);
    if (envelope == NULL || envelope_b == NULL || malformed == NULL)
        goto cleanup;

    /* The peer writes A bytes and exports the canonical envelope. */
    SDK_CHECK_STATUS("libfuturo.save.stock.import.peer-create", LF_OK,
                     gn_lf_create(profile_id, NULL, &peer));
    if (peer == NULL) goto cleanup;
    SDK_CHECK_STATUS("libfuturo.save.stock.import.peer-load", LF_OK,
                     save_load_public(peer, bundle, bundle_size));
    SDK_CHECK_TRUE("libfuturo.save.stock.import.buffers",
                   save_buffers_alloc(&buffers));
    if (buffers.video == NULL || buffers.audio == NULL) goto cleanup;
    SDK_CHECK_STATUS("libfuturo.save.stock.import.peer-input", LF_OK,
                     save_set_input(peer, GN_MVS_INPUT_P1_A));
    lf_run_result result;
    SDK_CHECK_STATUS("libfuturo.save.stock.import.peer-advance", LF_OK,
                     save_advance(peer, &buffers, 1u, &result));
    SDK_CHECK_TRUE("libfuturo.save.stock.import.peer-sram-a",
                   save_live_sram_matches(peer, save_expected_a));
    size_t extent = 0u;
    gn_lf_save_receipt receipt;
    gn_lf_error_detail detail;
    SDK_CHECK_STATUS("libfuturo.save.stock.import.peer-export", LF_OK,
                     save_export(peer, envelope,
                                 GN_MVS_SAVE_ENVELOPE_V1_BYTES, &extent,
                                 &receipt, &detail));
    SDK_CHECK_TRUE("libfuturo.save.stock.import.peer-payload-a",
                   save_payload_matches(envelope, save_expected_a));

    /* A second peer produces the B-bytes envelope. A second baseline import is
     * allowed while no guest or host work is pending, so it can establish a
     * different observed payload without a copy (an export would close the
     * native host-work gate). */
    SDK_CHECK_STATUS("libfuturo.save.stock.import.peer-b-create", LF_OK,
                     gn_lf_create(profile_id, NULL, &peer_b));
    if (peer_b == NULL) goto cleanup;
    SDK_CHECK_STATUS("libfuturo.save.stock.import.peer-b-load", LF_OK,
                     save_load_public(peer_b, bundle, bundle_size));
    SDK_CHECK_STATUS("libfuturo.save.stock.import.peer-b-input", LF_OK,
                     save_set_input(peer_b, GN_MVS_INPUT_P1_B));
    SDK_CHECK_STATUS("libfuturo.save.stock.import.peer-b-advance", LF_OK,
                     save_advance(peer_b, &buffers, 1u, &result));
    SDK_CHECK_TRUE("libfuturo.save.stock.import.peer-b-sram",
                   save_live_sram_matches(peer_b, save_expected_b));
    SDK_CHECK_STATUS("libfuturo.save.stock.import.peer-b-export", LF_OK,
                     save_export(peer_b, envelope_b,
                                 GN_MVS_SAVE_ENVELOPE_V1_BYTES, &extent,
                                 &receipt, &detail));
    SDK_CHECK_TRUE("libfuturo.save.stock.import.peer-payload-b",
                   save_payload_matches(envelope_b, save_expected_b));

    /* Import before the first observation establishes the mirror without an
     * increment, so the following copy still reports generation 1. */
    SDK_CHECK_STATUS("libfuturo.save.stock.import.first-create", LF_OK,
                     gn_lf_create(profile_id, NULL, &import_first));
    if (import_first == NULL) goto cleanup;
    SDK_CHECK_STATUS("libfuturo.save.stock.import.first-load", LF_OK,
                     save_load_public(import_first, bundle, bundle_size));
    uint8_t sram_before[SAVE_FIXTURE_OUTPUT_COUNT];
    SDK_CHECK_TRUE("libfuturo.save.stock.import.first-sram-before",
                   save_fixture_read_sram(
                       gn_lf_test_native_instance(import_first), sram_before));
    SDK_CHECK_STATUS("libfuturo.save.stock.import.wrong-identity",
                     LF_INVALID_ARGUMENT,
                     gn_lf_import_media(import_first,
                                        "glueyneo-mvs-sram-v0", envelope,
                                        GN_MVS_SAVE_ENVELOPE_V1_BYTES));
    SDK_CHECK_U64("libfuturo.save.stock.import.wrong-identity-reason",
                  GN_MVS_SAVE_REASON_MEDIA_IDENTITY,
                  gn_lf_test_last_detail(import_first).reason);
    uint8_t sram_after[SAVE_FIXTURE_OUTPUT_COUNT];
    SDK_CHECK_TRUE("libfuturo.save.stock.import.first-sram-after",
                   save_fixture_read_sram(
                       gn_lf_test_native_instance(import_first), sram_after));
    SDK_CHECK_TRUE("libfuturo.save.stock.import.wrong-identity-no-copy",
                   memcmp(sram_before, sram_after, sizeof(sram_before)) == 0);
    SDK_CHECK_U64("libfuturo.save.stock.import.wrong-identity-generation", 1u,
                  import_first->guest_generation);

    SDK_CHECK_STATUS("libfuturo.save.stock.import.valid", LF_OK,
                     gn_lf_import_media(import_first,
                                        "glueyneo-mvs-sram-v1", envelope,
                                        GN_MVS_SAVE_ENVELOPE_V1_BYTES));
    SDK_CHECK_TRUE("libfuturo.save.stock.import.imported-a",
                   save_live_sram_matches(import_first, save_expected_a));
    lf_media_info media_info;
    SDK_CHECK_STATUS("libfuturo.save.stock.import.copy-after-import", LF_OK,
                     save_copy_media(import_first, envelope,
                                     GN_MVS_SAVE_ENVELOPE_V1_BYTES,
                                     &media_info));
    SDK_CHECK_U64("libfuturo.save.stock.import.copy-generation", 1u,
                  media_info.guest_generation);
    SDK_CHECK_TRUE("libfuturo.save.stock.import.copy-payload",
                   save_payload_matches(envelope, save_expected_a));

    /* The first positive advance closes the startup gate permanently. */
    SDK_CHECK_STATUS("libfuturo.save.stock.import.input-b", LF_OK,
                     save_set_input(import_first, GN_MVS_INPUT_P1_B));
    SDK_CHECK_STATUS("libfuturo.save.stock.import.advance", LF_OK,
                     save_advance(import_first, &buffers, 1u, &result));
    SDK_CHECK_STATUS("libfuturo.save.stock.import.closed", LF_INVALID_ARGUMENT,
                     gn_lf_import_media(import_first,
                                        "glueyneo-mvs-sram-v1", envelope,
                                        GN_MVS_SAVE_ENVELOPE_V1_BYTES));
    SDK_CHECK_U64("libfuturo.save.stock.import.closed-reason",
                  GN_MVS_SAVE_REASON_STARTUP_CLOSED,
                  gn_lf_test_last_detail(import_first).reason);

    /* A second import changes an already-established mirror: the first import
     * establishes A without incrementing, the second observes B and increments
     * once. The native baseline gate forbids an export between the two imports
     * because an unconsumed receipt is pending host work, so the observation is
     * driven by imports rather than a stock copy. */
    SDK_CHECK_STATUS("libfuturo.save.stock.import.second-create", LF_OK,
                     gn_lf_create(profile_id, NULL, &copy_first));
    if (copy_first == NULL) goto cleanup;
    SDK_CHECK_STATUS("libfuturo.save.stock.import.second-load", LF_OK,
                     save_load_public(copy_first, bundle, bundle_size));
    SDK_CHECK_STATUS("libfuturo.save.stock.import.second-import-a", LF_OK,
                     gn_lf_import_media(copy_first, "glueyneo-mvs-sram-v1",
                                        envelope,
                                        GN_MVS_SAVE_ENVELOPE_V1_BYTES));
    SDK_CHECK_U64("libfuturo.save.stock.import.second-generation-a", 1u,
                  copy_first->guest_generation);
    SDK_CHECK_STATUS("libfuturo.save.stock.import.second-import-b", LF_OK,
                     gn_lf_import_media(copy_first, "glueyneo-mvs-sram-v1",
                                        envelope_b,
                                        GN_MVS_SAVE_ENVELOPE_V1_BYTES));
    SDK_CHECK_U64("libfuturo.save.stock.import.second-generation-b", 2u,
                  copy_first->guest_generation);
    SDK_CHECK_STATUS("libfuturo.save.stock.import.second-copy-after", LF_OK,
                     save_copy_media(copy_first, envelope,
                                     GN_MVS_SAVE_ENVELOPE_V1_BYTES,
                                     &media_info));
    SDK_CHECK_U64("libfuturo.save.stock.import.second-generation", 2u,
                  media_info.guest_generation);
    SDK_CHECK_TRUE("libfuturo.save.stock.import.second-payload",
                   save_payload_matches(envelope, save_expected_b));

    /* A flipped magic and a flipped digest are rejected before any SRAM copy;
     * the live bytes and the generation are unchanged. */
    SDK_CHECK_TRUE("libfuturo.save.stock.import.second-sram-before",
                   save_fixture_read_sram(
                       gn_lf_test_native_instance(copy_first), sram_before));
    memcpy(malformed, envelope, GN_MVS_SAVE_ENVELOPE_V1_BYTES);
    malformed[0] = (uint8_t)(malformed[0] ^ 0xffu);
    SDK_CHECK_STATUS("libfuturo.save.stock.import.bad-magic",
                     LF_INVALID_ARGUMENT,
                     gn_lf_import_media(copy_first,
                                        "glueyneo-mvs-sram-v1", malformed,
                                        GN_MVS_SAVE_ENVELOPE_V1_BYTES));
    SDK_CHECK_U64("libfuturo.save.stock.import.bad-magic-reason",
                  GN_MVS_SAVE_REASON_FORMAT,
                  gn_lf_test_last_detail(copy_first).reason);
    SDK_CHECK_TRUE("libfuturo.save.stock.import.bad-magic-no-copy",
                   save_fixture_read_sram(
                       gn_lf_test_native_instance(copy_first), sram_after) &&
                       memcmp(sram_before, sram_after,
                              sizeof(sram_before)) == 0);
    SDK_CHECK_U64("libfuturo.save.stock.import.bad-magic-generation", 2u,
                  copy_first->guest_generation);
    memcpy(malformed, envelope, GN_MVS_SAVE_ENVELOPE_V1_BYTES);
    malformed[64] = (uint8_t)(malformed[64] ^ 0xffu);
    SDK_CHECK_STATUS("libfuturo.save.stock.import.bad-digest",
                     LF_INVALID_ARGUMENT,
                     gn_lf_import_media(copy_first,
                                        "glueyneo-mvs-sram-v1", malformed,
                                        GN_MVS_SAVE_ENVELOPE_V1_BYTES));
    SDK_CHECK_U64("libfuturo.save.stock.import.bad-digest-reason",
                  GN_MVS_SAVE_REASON_INTEGRITY,
                  gn_lf_test_last_detail(copy_first).reason);
    SDK_CHECK_TRUE("libfuturo.save.stock.import.bad-digest-no-copy",
                   save_fixture_read_sram(
                       gn_lf_test_native_instance(copy_first), sram_after) &&
                       memcmp(sram_before, sram_after,
                              sizeof(sram_before)) == 0);
    SDK_CHECK_U64("libfuturo.save.stock.import.bad-digest-generation", 2u,
                  copy_first->guest_generation);

cleanup:
    free(malformed);
    free(envelope_b);
    free(envelope);
    save_buffers_free(&buffers);
    free(bundle);
    save_discard_instance(&peer);
    save_discard_instance(&peer_b);
    save_discard_instance(&import_first);
    save_discard_instance(&copy_first);
}

/* Stock copy is a native export: it advances export lineage and supersedes an
 * unconsumed extension receipt, which then acks as stale. Dirty is retained. */
static void save_stock_lineage(void) {
    SDK_CASE("libfuturo.save.stock.lineage");
    lf_instance *instance = NULL;
    uint8_t *bundle = NULL;
    size_t bundle_size = 0u;
    uint8_t *envelope = NULL;
    save_buffers buffers;
    memset(&buffers, 0, sizeof(buffers));

    bundle = save_public_bundle(&bundle_size);
    SDK_CHECK_TRUE("libfuturo.save.stock.lineage.bundle", bundle != NULL);
    if (bundle == NULL) goto cleanup;
    SDK_CHECK_STATUS("libfuturo.save.stock.lineage.create", LF_OK,
                     gn_lf_create(profile_id, NULL, &instance));
    if (instance == NULL) goto cleanup;
    SDK_CHECK_STATUS("libfuturo.save.stock.lineage.load", LF_OK,
                     save_load_public(instance, bundle, bundle_size));
    SDK_CHECK_TRUE("libfuturo.save.stock.lineage.buffers",
                   save_buffers_alloc(&buffers));
    if (buffers.video == NULL || buffers.audio == NULL) goto cleanup;
    envelope = save_alloc_bytes(GN_MVS_SAVE_ENVELOPE_V1_BYTES);
    SDK_CHECK_TRUE("libfuturo.save.stock.lineage.envelope-alloc",
                   envelope != NULL);
    if (envelope == NULL) goto cleanup;

    SDK_CHECK_STATUS("libfuturo.save.stock.lineage.input", LF_OK,
                     save_set_input(instance, GN_MVS_INPUT_P1_A));
    lf_run_result result;
    SDK_CHECK_STATUS("libfuturo.save.stock.lineage.advance", LF_OK,
                     save_advance(instance, &buffers, 1u, &result));
    size_t extent = 0u;
    gn_lf_save_receipt receipt;
    gn_lf_error_detail detail;
    SDK_CHECK_STATUS("libfuturo.save.stock.lineage.export", LF_OK,
                     save_export(instance, envelope,
                                 GN_MVS_SAVE_ENVELOPE_V1_BYTES, &extent,
                                 &receipt, &detail));
    lf_media_info media_info;
    SDK_CHECK_STATUS("libfuturo.save.stock.lineage.copy", LF_OK,
                     save_copy_media(instance, envelope,
                                     GN_MVS_SAVE_ENVELOPE_V1_BYTES,
                                     &media_info));
    SDK_CHECK_STATUS("libfuturo.save.stock.lineage.pre-copy-receipt-stale",
                     LF_INVALID_ARGUMENT,
                     save_ack(instance, &receipt, &detail));
    SDK_CHECK_U64("libfuturo.save.stock.lineage.stale-reason",
                  GN_MVS_SAVE_REASON_STALE_RECEIPT, detail.reason);
    gn_mvs_save_info_v1 info;
    SDK_CHECK_TRUE("libfuturo.save.stock.lineage.dirty-query",
                   save_native_query(instance, &info));
    SDK_CHECK_U64("libfuturo.save.stock.lineage.dirty-retained", 1u,
                  info.dirty);

cleanup:
    free(envelope);
    save_buffers_free(&buffers);
    free(bundle);
    save_discard_instance(&instance);
}

int main(int argc, char **argv) {
    const char *suite = argc > 1 ? argv[1] : "snapshot";
    UnityBegin("tests/sdk/test_libfuturo_save.c");
    if (strcmp(suite, "snapshot") == 0) {
        RUN_TEST(save_snapshot);
        RUN_TEST(save_snapshot_progress);
        RUN_TEST(save_snapshot_fault);
    } else if (strcmp(suite, "topology") == 0) {
        RUN_TEST(save_topology);
        RUN_TEST(save_topology_rejections);
        RUN_TEST(save_topology_import);
    } else if (strcmp(suite, "lifecycle") == 0) {
        RUN_TEST(save_lifecycle);
    } else if (strcmp(suite, "stock") == 0) {
        RUN_TEST(save_stock_mappings);
        RUN_TEST(save_stock_rejections);
        RUN_TEST(save_stock_generation);
        RUN_TEST(save_stock_import);
        RUN_TEST(save_stock_lineage);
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
