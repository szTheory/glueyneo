/* SPDX-License-Identifier: MIT; original persistence diagnostic guest. */
#include "glueyneo/glueyneo.h"
#include "sdk_private.h"

#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

size_t public_sound_guest_size(void);
int public_sound_guest_build(uint8_t *bundle, size_t capacity);

enum {
    SAVE_BUNDLE_HEADER_BYTES = 16u,
    SAVE_BUNDLE_DESCRIPTOR_BYTES = 12u,
    SAVE_GUEST_ENTRY_OFFSET = 0x100u,
    SAVE_OUTPUT_COUNT = 6u
};

static const uint16_t values_a[SAVE_OUTPUT_COUNT] = {
    0x12u, 0x34u, 0x56u, 0x78u, 0x9au, 0xbcu
};
static const uint16_t values_b[SAVE_OUTPUT_COUNT] = {
    0xa1u, 0xb2u, 0xc3u, 0xd4u, 0xe5u, 0xf6u
};
static const uint32_t save_offsets[SAVE_OUTPUT_COUNT] = {
    0u, 1u, 0x1234u, 0x1235u, 0xfffeu, 0xffffu
};

static uint32_t read_u32_be(const uint8_t *bytes) {
    return ((uint32_t)bytes[0] << 24) | ((uint32_t)bytes[1] << 16) |
           ((uint32_t)bytes[2] << 8) | (uint32_t)bytes[3];
}

static void write_u32_be(uint8_t *bytes, uint32_t value) {
    bytes[0] = (uint8_t)(value >> 24);
    bytes[1] = (uint8_t)(value >> 16);
    bytes[2] = (uint8_t)(value >> 8);
    bytes[3] = (uint8_t)value;
}

static uint8_t *emit16(uint8_t *at, uint16_t value) {
    at[0] = (uint8_t)(value >> 8);
    at[1] = (uint8_t)value;
    return at + 2;
}

static uint8_t *emit32(uint8_t *at, uint32_t value) {
    return emit16(emit16(at, (uint16_t)(value >> 16)), (uint16_t)value);
}

static uint8_t *emit_read_sram(uint8_t *at, uint32_t offset,
                               uint32_t output_offset) {
    at = emit32(emit16(at, UINT16_C(0x1039)), UINT32_C(0xd00000) + offset);
    return emit32(emit16(at, UINT16_C(0x13c0)), UINT32_C(0x100000) + output_offset);
}

static uint8_t *emit_write_byte(uint8_t *at, uint8_t value, uint32_t offset) {
    at = emit16(at, UINT16_C(0x13fc));
    at = emit16(at, value);
    return emit32(at, UINT32_C(0xd00000) + offset);
}

static uint8_t *emit_write_word(uint8_t *at, uint16_t value, uint32_t offset) {
    at = emit16(at, UINT16_C(0x33fc));
    at = emit16(at, value);
    return emit32(at, UINT32_C(0xd00000) + offset);
}

static void build_save_guest(uint8_t *bios, size_t size, int writer, int use_b) {
    if (bios == NULL || size <= SAVE_GUEST_ENTRY_OFFSET + 128u) return;
    memset(bios, 0, size);
    /* Reset vectors enter this first-party program at the standard BIOS entry. */
    write_u32_be(bios, UINT32_C(0x0010fffe));
    write_u32_be(bios + 4u, UINT32_C(0x00c00100));
    uint8_t *code = bios + SAVE_GUEST_ENTRY_OFFSET;
    for (size_t index = 0u; index < SAVE_OUTPUT_COUNT; ++index)
        code = emit_read_sram(code, save_offsets[index], (uint32_t)index);
    if (writer != 0) {
        /* MVS system latch output 6 unlocks backup RAM. */
        code = emit16(code, UINT16_C(0x13fc));
        code = emit16(code, 0u);
        code = emit32(code, UINT32_C(0x003a001d));
        const uint16_t *values = use_b != 0 ? values_b : values_a;
        code = emit_write_byte(code, (uint8_t)values[0], save_offsets[0]);
        code = emit_write_byte(code, (uint8_t)values[1], save_offsets[1]);
        code = emit_write_word(code,
            (uint16_t)(((uint16_t)values[2] << 8) | values[3]),
            save_offsets[2]);
        code = emit_write_byte(code, (uint8_t)values[4], save_offsets[4]);
        code = emit_write_byte(code, (uint8_t)values[5], save_offsets[5]);
    }
    /* A tight self-branch gives the bounded run a stable, non-faulting tail. */
    (void)emit16(code, UINT16_C(0x60fe));
}

static int load_guest(gn_instance **out_instance, int writer, int use_b) {
    const size_t bundle_size = public_sound_guest_size();
    uint8_t *bundle = bundle_size != 0u ? (uint8_t *)malloc(bundle_size) : NULL;
    if (bundle == NULL || !public_sound_guest_build(bundle, bundle_size)) {
        free(bundle);
        return 0;
    }
    gn_mvs_manifest_v3 manifest;
    memset(&manifest, 0, sizeof(manifest));
    manifest.version = GN_MVS_MANIFEST_VERSION_ZOOM;
    manifest.profile = GN_MVS_PROFILE_MSX;
    const uint32_t region_count = read_u32_be(bundle + 12u);
    if (region_count != GN_MVS_V3_MAX_REGIONS) {
        free(bundle);
        return 0;
    }
    size_t cursor = SAVE_BUNDLE_HEADER_BYTES;
    uint8_t *bios = NULL;
    size_t bios_size = 0u;
    for (size_t index = 0u; index < region_count; ++index) {
        const uint32_t role = read_u32_be(bundle + cursor);
        const uint32_t extent = read_u32_be(bundle + cursor + 8u);
        cursor += SAVE_BUNDLE_DESCRIPTOR_BYTES;
        if ((size_t)extent > bundle_size - cursor || role == 0u ||
            role > GN_MVS_V3_MAX_REGIONS) {
            free(bundle);
            return 0;
        }
        gn_mvs_region *region = &manifest.regions[role - 1u];
        region->role = (gn_mvs_region_role)role;
        region->source = bundle + cursor;
        region->source_size = extent;
        region->mapped_size = extent;
        region->layout = GN_MVS_LAYOUT_LINEAR;
        if (role == GN_MVS_REGION_BIOS) {
            bios = bundle + cursor;
            bios_size = extent;
        }
        cursor += extent;
    }
    if (cursor != bundle_size || bios == NULL) {
        free(bundle);
        return 0;
    }
    build_save_guest(bios, bios_size, writer, use_b);
    manifest.region_count = region_count;
    gn_instance *instance = NULL;
    const gn_status created = gn_create(&instance);
    const gn_status loaded = created == GN_STATUS_OK
        ? gn_load_mvs_v3(instance, &manifest) : created;
    free(bundle);
    if (loaded != GN_STATUS_OK) {
        gn_destroy(instance);
        return 0;
    }
    *out_instance = instance;
    return 1;
}

static int guest_output(gn_instance *instance, uint8_t output[SAVE_OUTPUT_COUNT]) {
    gn_run_result result;
    memset(&result, 0, sizeof(result));
    if (gn_run_mvs(instance, UINT64_C(5000), &result) != GN_STATUS_OK ||
        result.reason == GN_RUN_ERROR || result.reason == GN_RUN_FAULT ||
        result.reason == GN_RUN_STOPPED) return 0;
    for (size_t index = 0u; index < SAVE_OUTPUT_COUNT; ++index) {
        if (gn_test_mvs_read_bus8(instance, UINT32_C(0x100000) +
                                  (uint32_t)index, &output[index]) != GN_STATUS_OK)
            return 0;
    }
    return 1;
}

static int guest_save_readback(gn_instance *instance,
                               uint8_t output[SAVE_OUTPUT_COUNT]) {
    for (size_t index = 0u; index < SAVE_OUTPUT_COUNT; ++index) {
        if (gn_test_mvs_read_bus8(instance, UINT32_C(0xd00000) +
                                  save_offsets[index], &output[index]) != GN_STATUS_OK)
            return 0;
    }
    return 1;
}

static int run_process(const char *mode, int use_b) {
    gn_instance *instance = NULL;
    const int writer = strcmp(mode, "write") == 0;
    if ((!writer && strcmp(mode, "read") != 0) ||
        !load_guest(&instance, writer, use_b)) {
        fputs("save.runner-setup failed\n", stderr);
        return 2;
    }
    uint8_t output[SAVE_OUTPUT_COUNT] = {0};
    int ok = guest_output(instance, output);
    if (ok) {
        fputs("save.guest-output=", stdout);
        for (size_t index = 0u; index < SAVE_OUTPUT_COUNT; ++index)
            printf("%02x", output[index]);
        fputc('\n', stdout);
        printf("save.process-id=%ld\n", (long)getpid());
        if (writer != 0) {
            uint8_t written[SAVE_OUTPUT_COUNT] = {0};
            ok = guest_save_readback(instance, written);
            if (ok) {
                fputs("save.writer-readback=", stdout);
                for (size_t index = 0u; index < SAVE_OUTPUT_COUNT; ++index)
                    printf("%02x", written[index]);
                fputc('\n', stdout);
            }
        }
    }
    gn_destroy(instance);
    if (!ok) {
        fputs("save.guest-write failed\n", stderr);
        return 3;
    }
    return 0;
}

int main(int argc, char **argv) {
    const char *mode = NULL;
    int use_b = 0;
    for (int index = 1; index < argc; ++index) {
        if (strcmp(argv[index], "--mode") == 0 && index + 1 < argc)
            mode = argv[++index];
        else if (strcmp(argv[index], "--value") == 0 && index + 1 < argc) {
            use_b = strcmp(argv[++index], "B") == 0;
        } else if (strcmp(argv[index], "--save-file") == 0 && index + 1 < argc) {
            ++index;
        } else {
            fputs("usage: sdk_save_process --mode write|read [--value A|B] [--save-file PATH]\n",
                  stderr);
            return 2;
        }
    }
    if (mode == NULL) return 2;
    return run_process(mode, use_b);
}
