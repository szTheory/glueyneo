/* SPDX-License-Identifier: MIT */
#include "save_fixture.h"
#include "test_support.h"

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

static int invalid_suite;
static const uint8_t saved_a[SAVE_FIXTURE_OUTPUT_COUNT] = {
    0x12u, 0x34u, 0x56u, 0x78u, 0x9au, 0xbcu
};
static const uint8_t saved_b[SAVE_FIXTURE_OUTPUT_COUNT] = {
    0xa1u, 0xb2u, 0xc3u, 0xd4u, 0xe5u, 0xf6u
};

void setUp(void) {}
void tearDown(void) {}

static void lifecycle_repeated_baseline_import_before_guest(void) {
    SDK_CASE("save.lifecycle.repeated-baseline-import-before-guest");
    gn_instance *target = NULL;
    gn_instance *producer = NULL;
    uint8_t *envelope_a = (uint8_t *)malloc(GN_MVS_SAVE_ENVELOPE_V1_BYTES);
    uint8_t *envelope_b = (uint8_t *)malloc(GN_MVS_SAVE_ENVELOPE_V1_BYTES);
    size_t written = 0u;
    uint8_t sram[SAVE_FIXTURE_OUTPUT_COUNT];
    gn_mvs_save_receipt_v1 receipt;
    gn_mvs_save_detail_v1 detail;
    gn_mvs_save_info_v1 info;

    SDK_CHECK_TRUE("save.lifecycle.target-load", save_fixture_load(&target));
    SDK_CHECK_TRUE("save.lifecycle.producer-load",
                   save_fixture_load(&producer));
    SDK_CHECK_TRUE("save.lifecycle.envelopes-allocated",
                   envelope_a != NULL && envelope_b != NULL);
    if (target == NULL || producer == NULL || envelope_a == NULL ||
        envelope_b == NULL) goto cleanup;

    SDK_CHECK_STATUS("save.lifecycle.target-scope", GN_STATUS_OK,
                     save_fixture_scope(target, 61u, &detail));
    SDK_CHECK_STATUS("save.lifecycle.producer-scope", GN_STATUS_OK,
                     save_fixture_scope(producer, 62u, &detail));
    SDK_CHECK_TRUE("save.lifecycle.producer-a-run",
                   save_fixture_run_guest(producer, GN_MVS_INPUT_P1_A));
    SDK_CHECK_TRUE("save.lifecycle.producer-a-readback",
                   save_fixture_read_sram(producer, sram) &&
                   memcmp(sram, saved_a, sizeof(saved_a)) == 0);
    SDK_CHECK_STATUS("save.lifecycle.export-a", GN_STATUS_OK,
                     save_fixture_export(producer, envelope_a,
                         GN_MVS_SAVE_ENVELOPE_V1_BYTES, &written, &receipt,
                         &detail));
    SDK_CHECK_U64("save.lifecycle.export-a-size",
                  GN_MVS_SAVE_ENVELOPE_V1_BYTES, written);

    SDK_CHECK_TRUE("save.lifecycle.producer-reload",
                   save_fixture_reload(producer));
    SDK_CHECK_TRUE("save.lifecycle.producer-b-run",
                   save_fixture_run_guest(producer, GN_MVS_INPUT_P1_B));
    SDK_CHECK_TRUE("save.lifecycle.producer-b-readback",
                   save_fixture_read_sram(producer, sram) &&
                   memcmp(sram, saved_b, sizeof(saved_b)) == 0);
    SDK_CHECK_STATUS("save.lifecycle.export-b", GN_STATUS_OK,
                     save_fixture_export(producer, envelope_b,
                         GN_MVS_SAVE_ENVELOPE_V1_BYTES, &written, &receipt,
                         &detail));
    SDK_CHECK_U64("save.lifecycle.export-b-size",
                  GN_MVS_SAVE_ENVELOPE_V1_BYTES, written);

    SDK_CHECK_STATUS("save.lifecycle.first-pre-execution-import",
                     GN_STATUS_OK,
                     gn_mvs_save_import_baseline_v1(target, envelope_a,
                         GN_MVS_SAVE_ENVELOPE_V1_BYTES, &detail,
                         sizeof(detail)));
    SDK_CHECK_TRUE("save.lifecycle.first-import-a-bytes",
                   save_fixture_read_sram(target, sram) &&
                   memcmp(sram, saved_a, sizeof(saved_a)) == 0);
    SDK_CHECK_STATUS("save.lifecycle.repeated-pre-execution-import",
                     GN_STATUS_OK,
                     gn_mvs_save_import_baseline_v1(target, envelope_b,
                         GN_MVS_SAVE_ENVELOPE_V1_BYTES, &detail,
                         sizeof(detail)));
    SDK_CHECK_TRUE("save.lifecycle-repeated-import-b-bytes",
                   save_fixture_read_sram(target, sram) &&
                   memcmp(sram, saved_b, sizeof(saved_b)) == 0);
    SDK_CHECK_STATUS("save.lifecycle.query-after-repeated-import",
                     GN_STATUS_OK,
                     save_fixture_query(target, &info, &detail));
    SDK_CHECK_U64("save.lifecycle-repeated-import-keeps-startup-open", 1u,
                  info.startup_import_allowed);
    SDK_CHECK_U64("save.lifecycle-repeated-import-baseline-known", 1u,
                  info.baseline_known);

    SDK_CHECK_TRUE("save.lifecycle.target-first-guest-run",
                   save_fixture_run_guest(target, GN_MVS_INPUT_P1_A));
    SDK_CHECK_TRUE("save.lifecycle.target-guest-replaces-sram",
                   save_fixture_read_sram(target, sram) &&
                   memcmp(sram, saved_a, sizeof(saved_a)) == 0);
    SDK_CHECK_STATUS("save.lifecycle.import-after-guest-closed",
                     GN_STATUS_INVALID_STATE,
                     gn_mvs_save_import_baseline_v1(target, envelope_a,
                         GN_MVS_SAVE_ENVELOPE_V1_BYTES, &detail,
                         sizeof(detail)));
    SDK_CHECK_U64("save.lifecycle.import-after-guest-reason",
                  GN_MVS_SAVE_REASON_STARTUP_CLOSED, detail.reason);

cleanup:
    free(envelope_a);
    free(envelope_b);
    gn_destroy(target);
    gn_destroy(producer);
}

static void run_suite(const char *suite) {
    UnityBegin("tests/sdk/test_save_lifecycle.c");
    if (strcmp(suite, "repeat-import") == 0 ||
        strcmp(suite, "lifecycle") == 0) {
        RUN_TEST(lifecycle_repeated_baseline_import_before_guest);
    } else {
        (void)fprintf(stderr, "unknown sdk save lifecycle suite: %s\n", suite);
        invalid_suite = 1;
        (void)UnityEnd();
        return;
    }
    const int failures = UnityEnd();
    sdk_test_result("sdk-save-lifecycle", failures, GLUEYNEO_SOURCE_REVISION,
                    GLUEYNEO_CONFIGURATION, GLUEYNEO_COMPILER_ID,
                    GLUEYNEO_COMPILER_VERSION);
}

int main(int argc, char **argv) {
    if (argc != 2) {
        (void)fprintf(stderr,
                      "usage: sdk_save_lifecycle_test <repeat-import|lifecycle>\n");
        return 2;
    }
    run_suite(argv[1]);
    if (invalid_suite != 0) return 2;
    return Unity.TestFailures == 0 ? 0 : 1;
}
