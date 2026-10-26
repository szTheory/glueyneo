/* SPDX-License-Identifier: MIT; original persistence diagnostic guest. */
#include "glueyneo/glueyneo.h"
#include "sdk_private.h"

#include <errno.h>
#include <fcntl.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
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
    return emit32(emit16(at, UINT16_C(0x13c0)),
                  UINT32_C(0x100000) + output_offset);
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

static void patch_short_branch(uint8_t *branch, const uint8_t *target) {
    branch[1] = (uint8_t)(int8_t)(target - (branch + 2));
}

static uint8_t *emit_save_writer(uint8_t *code, const uint16_t *values,
                                 int duplicate_effective_store) {
    /* A locked store must be ignored without advancing persistence lineage. */
    code = emit_write_byte(code, 0x5au, 0x5555u);
    code = emit16(code, UINT16_C(0x13fc));
    code = emit16(code, 0u);
    code = emit32(code, UINT32_C(0x003a001d));
    code = emit_write_byte(code, (uint8_t)values[0], save_offsets[0]);
    code = emit_write_byte(code, (uint8_t)values[1], save_offsets[1]);
    code = emit_write_word(code,
        (uint16_t)(((uint16_t)values[2] << 8) | values[3]),
        save_offsets[2]);
    code = emit_write_word(code,
        (uint16_t)(((uint16_t)values[4] << 8) | values[5]),
        save_offsets[4]);
    if (duplicate_effective_store != 0) {
        /* Same-value byte and word stores must not advance the lineage. */
        code = emit_write_byte(code, (uint8_t)values[0], save_offsets[0]);
        code = emit_write_word(code,
            (uint16_t)(((uint16_t)values[2] << 8) | values[3]),
            save_offsets[2]);
    }
    return code;
}

static void build_save_guest(uint8_t *bios, size_t size) {
    if (bios == NULL || size <= SAVE_GUEST_ENTRY_OFFSET + 128u) return;
    memset(bios, 0, size);
    /* Reset vectors enter this first-party program at the standard BIOS entry. */
    write_u32_be(bios, UINT32_C(0x0010fffe));
    write_u32_be(bios + 4u, UINT32_C(0x00c00100));
    uint8_t *code = bios + SAVE_GUEST_ENTRY_OFFSET;
    for (size_t index = 0u; index < SAVE_OUTPUT_COUNT; ++index)
        code = emit_read_sram(code, save_offsets[index], (uint32_t)index);
    code = emit32(emit16(code, UINT16_C(0x1039)), UINT32_C(0x00300000));
    code = emit16(code, UINT16_C(0x0c00));
    code = emit16(code, UINT16_C(0x00ef));
    uint8_t *branch_a = code;
    code = emit16(code, UINT16_C(0x6700));
    code = emit16(code, UINT16_C(0x0c00));
    code = emit16(code, UINT16_C(0x00df));
    uint8_t *branch_b = code;
    code = emit16(code, UINT16_C(0x6700));
    uint8_t *skip_write = code;
    code = emit16(code, UINT16_C(0x6000));
    uint8_t *write_a = code;
    code = emit_save_writer(code, values_a, 1);
    uint8_t *after_a = code;
    code = emit16(code, UINT16_C(0x6000));
    uint8_t *write_b = code;
    code = emit_save_writer(code, values_b, 0);
    uint8_t *end = code;
    patch_short_branch(branch_a, write_a);
    patch_short_branch(branch_b, write_b);
    patch_short_branch(skip_write, end);
    patch_short_branch(after_a, end);
    /* A tight self-branch gives the bounded run a stable, non-faulting tail. */
    (void)emit16(code, UINT16_C(0x60fe));
}

static int load_guest(gn_instance **out_instance) {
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
    build_save_guest(bios, bios_size);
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
    const gn_status status = gn_run_mvs(instance, UINT64_C(5000), &result);
    if (status != GN_STATUS_OK || result.reason == GN_RUN_ERROR ||
        result.reason == GN_RUN_FAULT || result.reason == GN_RUN_STOPPED) {
        fprintf(stderr, "save.runner-execution status=%u reason=%u instructions=%llu elapsed=%llu\n",
            (unsigned)status, (unsigned)result.reason,
            (unsigned long long)result.instructions,
            (unsigned long long)result.elapsed_cycles);
        return 0;
    }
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

typedef enum {
    HOST_COMMIT_NOT_COMMITTED = 0,
    HOST_COMMIT_COMMITTED,
    HOST_COMMIT_OUTCOME_UNCERTAIN,
    HOST_COMMIT_UNSUPPORTED
} host_commit_outcome;

static int append_stage(char *stages, size_t capacity, const char *stage) {
    const size_t used = strlen(stages);
    const size_t stage_size = strlen(stage);
    const size_t separator = used == 0u ? 0u : 1u;
    if (separator + stage_size >= capacity - used) return 0;
    if (separator != 0u) stages[used] = ',';
    memcpy(stages + used + separator, stage, stage_size + 1u);
    return 1;
}

static int write_all(int descriptor, const uint8_t *bytes, size_t length) {
    size_t written = 0u;
    while (written < length) {
        const ssize_t count = write(descriptor, bytes + written, length - written);
        if (count < 0 && errno == EINTR) continue;
        if (count <= 0) return 0;
        written += (size_t)count;
    }
    return 1;
}

static host_commit_outcome host_commit_darwin(
    const char *path, const uint8_t *bytes, size_t length,
    char *stages, size_t stages_capacity) {
#if defined(__APPLE__) && defined(F_FULLFSYNC)
    char path_copy[4096];
    char temporary[4160];
    char directory[4096];
    if (path == NULL || bytes == NULL || length != GN_MVS_SAVE_ENVELOPE_V1_BYTES ||
        strlen(path) == 0u || strlen(path) >= sizeof(path_copy))
        return HOST_COMMIT_NOT_COMMITTED;
    memcpy(path_copy, path, strlen(path) + 1u);
    char *slash = strrchr(path_copy, '/');
    const char *basename = path_copy;
    if (slash == NULL) {
        memcpy(directory, ".", 2u);
    } else {
        basename = slash + 1;
        if (slash == path_copy) {
            memcpy(directory, "/", 2u);
        } else {
            *slash = '\0';
            memcpy(directory, path_copy, strlen(path_copy) + 1u);
        }
    }
    if (basename[0] == '\0') return HOST_COMMIT_NOT_COMMITTED;
    const int temp_length = snprintf(temporary, sizeof(temporary),
                                     "%s.tmp.%ld", path, (long)getpid());
    if (temp_length < 0 || (size_t)temp_length >= sizeof(temporary))
        return HOST_COMMIT_NOT_COMMITTED;
    const int descriptor = open(temporary, O_WRONLY | O_CREAT | O_EXCL, 0600);
    if (descriptor < 0) return HOST_COMMIT_NOT_COMMITTED;
    if (!append_stage(stages, stages_capacity, "temp-created")) {
        (void)close(descriptor);
        (void)unlink(temporary);
        return HOST_COMMIT_NOT_COMMITTED;
    }
    if (!write_all(descriptor, bytes, length) ||
        !append_stage(stages, stages_capacity, "write")) {
        (void)close(descriptor);
        (void)unlink(temporary);
        return HOST_COMMIT_NOT_COMMITTED;
    }
    if (fcntl(descriptor, F_FULLFSYNC) != 0 ||
        !append_stage(stages, stages_capacity, "file-fullfsync")) {
        (void)close(descriptor);
        (void)unlink(temporary);
        return HOST_COMMIT_NOT_COMMITTED;
    }
    if (close(descriptor) != 0 ||
        !append_stage(stages, stages_capacity, "file-close")) {
        (void)unlink(temporary);
        return HOST_COMMIT_NOT_COMMITTED;
    }
    if (rename(temporary, path) != 0) {
        (void)unlink(temporary);
        return HOST_COMMIT_NOT_COMMITTED;
    }
    if (!append_stage(stages, stages_capacity, "rename"))
        return HOST_COMMIT_OUTCOME_UNCERTAIN;
    const int directory_fd = open(directory, O_RDONLY);
    if (directory_fd < 0 ||
        !append_stage(stages, stages_capacity, "directory-open")) {
        if (directory_fd >= 0) (void)close(directory_fd);
        return HOST_COMMIT_OUTCOME_UNCERTAIN;
    }
    if (fsync(directory_fd) != 0 ||
        !append_stage(stages, stages_capacity, "directory-fsync")) {
        (void)close(directory_fd);
        return HOST_COMMIT_OUTCOME_UNCERTAIN;
    }
    if (close(directory_fd) != 0 ||
        !append_stage(stages, stages_capacity, "directory-close"))
        return HOST_COMMIT_OUTCOME_UNCERTAIN;
    return HOST_COMMIT_COMMITTED;
#else
    (void)path;
    (void)bytes;
    (void)length;
    (void)stages;
    (void)stages_capacity;
    return HOST_COMMIT_UNSUPPORTED;
#endif
}

static int host_read_authoritative(const char *path, uint8_t *bytes,
                                   size_t capacity) {
    if (path == NULL || bytes == NULL ||
        capacity != GN_MVS_SAVE_ENVELOPE_V1_BYTES) return 0;
    const int descriptor = open(path, O_RDONLY);
    if (descriptor < 0) return 0;
    struct stat file_status;
    int ok = fstat(descriptor, &file_status) == 0 &&
        S_ISREG(file_status.st_mode) &&
        file_status.st_size == (off_t)GN_MVS_SAVE_ENVELOPE_V1_BYTES;
    size_t offset = 0u;
    while (ok && offset < capacity) {
        const ssize_t count = read(descriptor, bytes + offset, capacity - offset);
        if (count < 0 && errno == EINTR) continue;
        if (count <= 0) {
            ok = 0;
            break;
        }
        offset += (size_t)count;
    }
    if (close(descriptor) != 0) ok = 0;
    return ok && offset == capacity;
}

static int new_scope(gn_mvs_save_scope_v1 *scope) {
    if (scope == NULL) return 0;
    memset(scope, 0, sizeof(*scope));
    scope->size = (uint32_t)sizeof(*scope);
    arc4random_buf(scope->scope, sizeof(scope->scope));
    uint8_t aggregate = 0u;
    for (size_t index = 0u; index < sizeof(scope->scope); ++index)
        aggregate |= scope->scope[index];
    if (aggregate == 0u) scope->scope[0] = 1u;
    return 1;
}

static int query_save(const gn_instance *instance, gn_mvs_save_info_v1 *info) {
    memset(info, 0, sizeof(*info));
    return gn_mvs_save_query_v1(instance, info, sizeof(*info), NULL, 0u) ==
        GN_STATUS_OK && info->supported != 0u;
}

static int compatibility_has_save_id(const gn_instance *instance) {
    gn_state_compatibility_info_v1 info;
    memset(&info, 0, sizeof(info));
    return gn_state_compatibility_v1(instance, &info, sizeof(info)) ==
        GN_STATUS_OK && info.durable_save_id == GN_MVS_SAVE_ID_V1;
}

static int export_rejection_is_atomic(gn_instance *instance, uint8_t *buffer) {
    gn_mvs_save_receipt_v1 receipt;
    memset(&receipt, 0xa5, sizeof(receipt));
    memset(buffer, 0xa5, GN_MVS_SAVE_ENVELOPE_V1_BYTES);
    size_t written = 123u;
    const gn_status capacity_status = gn_mvs_save_export_v1(instance, buffer,
        GN_MVS_SAVE_ENVELOPE_V1_BYTES - 1u, &written, &receipt,
        sizeof(receipt), NULL, 0u);
    if (capacity_status != GN_STATUS_INVALID_ARGUMENT || written != 0u ||
        buffer[0] != 0xa5u || buffer[GN_MVS_SAVE_ENVELOPE_V1_BYTES - 1u] != 0xa5u)
        return 0;
    for (size_t index = 0u; index < sizeof(receipt); ++index)
        if (((const uint8_t *)&receipt)[index] != 0xa5u) return 0;

    memset(buffer, 0x5au, GN_MVS_SAVE_ENVELOPE_V1_BYTES);
    memset(&receipt, 0x3cu, sizeof(receipt));
    const gn_status alias_status = gn_mvs_save_export_v1(instance, buffer,
        GN_MVS_SAVE_ENVELOPE_V1_BYTES, (size_t *)buffer, &receipt,
        sizeof(receipt), NULL, 0u);
    if (alias_status != GN_STATUS_INVALID_ARGUMENT || buffer[0] != 0x5au ||
        buffer[sizeof(size_t) - 1u] != 0x5au ||
        buffer[GN_MVS_SAVE_ENVELOPE_V1_BYTES - 1u] != 0x5au) return 0;
    for (size_t index = 0u; index < sizeof(receipt); ++index)
        if (((const uint8_t *)&receipt)[index] != 0x3cu) return 0;
    return 1;
}

static int corrupt_import_is_atomic(gn_instance *instance, uint8_t *bytes) {
    const uintptr_t save_address = gn_test_mvs_save_ram_address(instance);
    if (save_address == (uintptr_t)0) return 0;
    const uint8_t saved_digest_byte = bytes[64];
    bytes[64] ^= 1u;
    gn_mvs_save_detail_v1 detail;
    memset(&detail, 0, sizeof(detail));
    const gn_status status = gn_mvs_save_import_baseline_v1(instance, bytes,
        GN_MVS_SAVE_ENVELOPE_V1_BYTES, &detail, sizeof(detail));
    bytes[64] = saved_digest_byte;
    gn_mvs_save_info_v1 info;
    uint8_t first_byte = 0xffu;
    return status == GN_STATUS_INVALID_MEDIA &&
        detail.reason == GN_MVS_SAVE_REASON_INTEGRITY &&
        gn_test_mvs_save_ram_address(instance) == save_address &&
        gn_test_mvs_read_bus8(instance, UINT32_C(0xd00000), &first_byte) ==
            GN_STATUS_OK && first_byte == 0u && query_save(instance, &info) &&
        info.dirty == 0u && info.baseline_known == 0u &&
        info.startup_import_allowed != 0u;
}

static const char *host_outcome_name(host_commit_outcome outcome) {
    switch (outcome) {
        case HOST_COMMIT_NOT_COMMITTED: return "not_committed";
        case HOST_COMMIT_COMMITTED: return "committed";
        case HOST_COMMIT_OUTCOME_UNCERTAIN: return "outcome_uncertain";
        case HOST_COMMIT_UNSUPPORTED: return "unsupported";
        default: return "unknown";
    }
}

static int prepare_latest_export(
    gn_instance *instance, uint8_t *save_bytes,
    gn_mvs_save_receipt_v1 *out_receipt,
    gn_mvs_save_info_v1 *out_export_info,
    int *out_reset_preserved_sram, int *out_restore_branched,
    int *out_stale_ack_preserved_dirty) {
    size_t state_capacity = 0u;
    size_t state_written = 0u;
    if (gn_state_capacity_v1(instance, &state_capacity) != GN_STATUS_OK ||
        state_capacity == 0u) return 0;
    uint8_t *state = (uint8_t *)malloc(state_capacity);
    if (state == NULL) return 0;
    gn_status status = gn_state_capture_v1(instance, state, state_capacity,
                                            &state_written, NULL, 0u);
    if (status == GN_STATUS_OK && state_written != state_capacity)
        status = GN_STATUS_INVALID_MEDIA;
    gn_mvs_save_receipt_v1 old_receipt;
    memset(&old_receipt, 0, sizeof(old_receipt));
    size_t save_written = 0u;
    if (status == GN_STATUS_OK)
        status = gn_mvs_save_export_v1(instance, save_bytes,
            GN_MVS_SAVE_ENVELOPE_V1_BYTES, &save_written, &old_receipt,
            sizeof(old_receipt), NULL, 0u);
    if (status != GN_STATUS_OK || save_written != GN_MVS_SAVE_ENVELOPE_V1_BYTES) {
        free(state);
        return 0;
    }

    gn_mvs_save_info_v1 after_reset;
    uint8_t values_before_reset[SAVE_OUTPUT_COUNT] = {0};
    uint8_t reset_values[SAVE_OUTPUT_COUNT] = {0};
    const int read_before_reset = guest_save_readback(instance,
                                                       values_before_reset);
    *out_reset_preserved_sram = read_before_reset != 0 &&
        gn_reset(instance) == GN_STATUS_OK &&
        query_save(instance, &after_reset) && after_reset.dirty != 0u &&
        after_reset.startup_import_allowed == 0u &&
        guest_save_readback(instance, reset_values) &&
        memcmp(values_before_reset, reset_values, sizeof(reset_values)) == 0;
    if (*out_reset_preserved_sram == 0) {
        free(state);
        return 0;
    }

    status = gn_state_restore_v1(instance, state, state_written, NULL, 0u);
    free(state);
    if (status != GN_STATUS_OK) return 0;
    *out_restore_branched = 1;
    gn_mvs_save_detail_v1 detail;
    memset(&detail, 0, sizeof(detail));
    const gn_status stale_status = gn_mvs_save_ack_v1(
        instance, &old_receipt, sizeof(old_receipt), &detail, sizeof(detail));
    gn_mvs_save_info_v1 after_stale;
    *out_stale_ack_preserved_dirty = stale_status == GN_STATUS_INVALID_STATE &&
        detail.reason == GN_MVS_SAVE_REASON_STALE_RECEIPT &&
        query_save(instance, &after_stale) && after_stale.dirty != 0u;
    if (*out_stale_ack_preserved_dirty == 0) return 0;

    save_written = 0u;
    memset(out_receipt, 0, sizeof(*out_receipt));
    status = gn_mvs_save_export_v1(instance, save_bytes,
        GN_MVS_SAVE_ENVELOPE_V1_BYTES, &save_written, out_receipt,
        sizeof(*out_receipt), NULL, 0u);
    if (status != GN_STATUS_OK || save_written != GN_MVS_SAVE_ENVELOPE_V1_BYTES ||
        out_receipt->mutation_sequence != SAVE_OUTPUT_COUNT - 2u ||
        out_receipt->restore_branch != 1u || out_receipt->export_sequence != 2u ||
        !query_save(instance, out_export_info)) return 0;
    return out_export_info->dirty != 0u;
}

static void print_hex(const char *name, const uint8_t *bytes, size_t length) {
    printf("%s=", name);
    for (size_t index = 0u; index < length; ++index) printf("%02x", bytes[index]);
    fputc('\n', stdout);
}

static void print_observation(const char *mode,
                              const gn_mvs_save_info_v1 *before,
                              const gn_mvs_save_info_v1 *after_import,
                              const gn_mvs_save_info_v1 *after_guest,
                              const gn_mvs_save_info_v1 *after_export,
                              const gn_mvs_save_info_v1 *after_ack,
                              const gn_mvs_save_receipt_v1 *receipt,
                              int reset_preserved_sram,
                              int restore_branched,
                              int stale_ack_preserved_dirty,
                              int duplicate_ack_rejected,
                              int closed_import_rejected,
                              const char *host_outcome,
                              const char *stages) {
    printf("SAVE_OBSERVATION {\"mode\":\"%s\",\"scope_bytes\":%zu,"
           "\"receipt_bytes\":%zu,\"info_bytes\":%zu,\"detail_bytes\":%zu,"
           "\"envelope_bytes\":%zu,\"header_bytes\":%zu,\"payload_bytes\":%zu,"
           "\"before_dirty\":%u,\"before_baseline_known\":%u,"
           "\"before_startup_import_allowed\":%u,"
           "\"after_import_dirty\":%u,\"after_import_baseline_known\":%u,"
           "\"after_import_startup_import_allowed\":%u,"
           "\"after_guest_dirty\":%u,\"after_guest_baseline_known\":%u,"
           "\"after_guest_startup_import_allowed\":%u,"
           "\"after_export_dirty\":%u,\"after_ack_dirty\":%u,"
           "\"after_ack_baseline_known\":%u,"
           "\"receipt_mutation_sequence\":%llu,"
           "\"receipt_restore_branch\":%llu,"
           "\"receipt_export_sequence\":%llu,"
           "\"reset_preserved_sram\":%d,\"restore_branched\":%d,"
           "\"stale_ack_preserved_dirty\":%d,"
           "\"duplicate_ack_rejected\":%d,"
           "\"closed_import_rejected\":%d,\"host_outcome\":\"%s\","
           "\"stages\":\"%s\"}\n",
        mode, sizeof(gn_mvs_save_scope_v1), sizeof(gn_mvs_save_receipt_v1),
        sizeof(gn_mvs_save_info_v1), sizeof(gn_mvs_save_detail_v1),
        GN_MVS_SAVE_ENVELOPE_V1_BYTES, GN_MVS_SAVE_HEADER_V1_BYTES,
        GN_MVS_SAVE_PAYLOAD_V1_BYTES, before->dirty, before->baseline_known,
        before->startup_import_allowed, after_import->dirty,
        after_import->baseline_known, after_import->startup_import_allowed,
        after_guest->dirty, after_guest->baseline_known,
        after_guest->startup_import_allowed, after_export->dirty,
        after_ack->dirty, after_ack->baseline_known,
        (unsigned long long)(receipt != NULL ? receipt->mutation_sequence : 0u),
        (unsigned long long)(receipt != NULL ? receipt->restore_branch : 0u),
        (unsigned long long)(receipt != NULL ? receipt->export_sequence : 0u),
        reset_preserved_sram, restore_branched, stale_ack_preserved_dirty,
        duplicate_ack_rejected, closed_import_rejected, host_outcome, stages);
}

static int expected_guest_output(int use_b, uint8_t output[SAVE_OUTPUT_COUNT]) {
    const uint16_t *values = use_b != 0 ? values_b : values_a;
    for (size_t index = 0u; index < SAVE_OUTPUT_COUNT; ++index)
        output[index] = (uint8_t)values[index];
    return 1;
}

static int run_process(const char *mode, int use_b, const char *save_path,
                       int skip_import) {
    gn_instance *instance = NULL;
    const int writer = strcmp(mode, "write") == 0;
    if ((!writer && strcmp(mode, "read") != 0) || save_path == NULL ||
        strlen(save_path) >= 4096u ||
        !load_guest(&instance)) {
        fputs("save.runner-setup failed\n", stderr);
        return 2;
    }
    if (!compatibility_has_save_id(instance)) {
        gn_destroy(instance);
        fputs("save.compatibility-identity failed\n", stderr);
        return 2;
    }
    if (writer != 0 && gn_set_mvs_inputs(instance,
            use_b != 0 ? GN_MVS_INPUT_P1_B : GN_MVS_INPUT_P1_A) != GN_STATUS_OK) {
        gn_destroy(instance);
        fputs("save.input-setup failed\n", stderr);
        return 2;
    }
    gn_mvs_save_scope_v1 scope;
    gn_mvs_save_detail_v1 detail;
    memset(&detail, 0, sizeof(detail));
    if (!new_scope(&scope) ||
        gn_mvs_save_scope_renew_v1(instance, &scope, sizeof(scope),
                                   &detail, sizeof(detail)) != GN_STATUS_OK) {
        gn_destroy(instance);
        fputs("save.scope-bind failed\n", stderr);
        return 2;
    }
    gn_mvs_save_info_v1 before, after_import, after_guest, after_export, after_ack;
    if (!query_save(instance, &before)) {
        gn_destroy(instance);
        fputs("save.query failed\n", stderr);
        return 2;
    }
    after_import = before;
    after_guest = before;
    after_export = before;
    after_ack = before;
    char stages[256] = {0};
    host_commit_outcome outcome = HOST_COMMIT_NOT_COMMITTED;
    gn_mvs_save_receipt_v1 receipt;
    memset(&receipt, 0, sizeof(receipt));
    int reset_preserved_sram = 0;
    int restore_branched = 0;
    int stale_ack_preserved_dirty = 0;
    int duplicate_ack_rejected = 0;
    int closed_import_rejected = 0;
    uint8_t *save_bytes = (uint8_t *)malloc(GN_MVS_SAVE_ENVELOPE_V1_BYTES);
    if (save_bytes == NULL) {
        gn_destroy(instance);
        fputs("save.runner-allocation failed\n", stderr);
        return 2;
    }
    if (!export_rejection_is_atomic(instance, save_bytes)) {
        free(save_bytes);
        gn_destroy(instance);
        fputs("save.export-rejection-atomic failed\n", stderr);
        return 4;
    }

    if (writer == 0) {
        if (!host_read_authoritative(save_path, save_bytes,
                                    GN_MVS_SAVE_ENVELOPE_V1_BYTES)) {
            free(save_bytes);
            gn_destroy(instance);
            fputs("save.authoritative-read failed\n", stderr);
            return 2;
        }
        (void)append_stage(stages, sizeof(stages), "read");
        if (!corrupt_import_is_atomic(instance, save_bytes)) {
            free(save_bytes);
            gn_destroy(instance);
            fputs("save.import-validation-atomic failed\n", stderr);
            return 4;
        }
        if (skip_import == 0) {
            if (gn_mvs_save_import_baseline_v1(instance, save_bytes,
                    GN_MVS_SAVE_ENVELOPE_V1_BYTES, &detail,
                    sizeof(detail)) != GN_STATUS_OK) {
                fprintf(stderr, "save.baseline-import failed reason=%u (%s)\n",
                    (unsigned)detail.reason,
                    gn_mvs_save_reason_string(detail.reason));
                free(save_bytes);
                gn_destroy(instance);
                return 2;
            }
            (void)append_stage(stages, sizeof(stages), "import");
        }
        if (!query_save(instance, &after_import)) {
            free(save_bytes);
            gn_destroy(instance);
            fputs("save.query failed\n", stderr);
            return 2;
        }
    }

    uint8_t output[SAVE_OUTPUT_COUNT] = {0};
    int ok = guest_output(instance, output);
    if (!ok) {
        free(save_bytes);
        gn_destroy(instance);
        fputs("save.runner-execution failed\n", stderr);
        return 3;
    }
    print_hex("save.guest-output", output, sizeof(output));
    printf("save.process-id=%ld\n", (long)getpid());
    if (writer != 0) {
        uint8_t written[SAVE_OUTPUT_COUNT] = {0};
        const uint16_t *values = use_b != 0 ? values_b : values_a;
        uint8_t expected_write[SAVE_OUTPUT_COUNT];
        for (size_t index = 0u; index < SAVE_OUTPUT_COUNT; ++index)
            expected_write[index] = (uint8_t)values[index];
        ok = guest_save_readback(instance, written) &&
            memcmp(written, expected_write, sizeof(written)) == 0;
        if (ok) print_hex("save.writer-readback", written, sizeof(written));
    }
    if (!ok || !query_save(instance, &after_guest)) {
        free(save_bytes);
        gn_destroy(instance);
        fputs("save.guest-write failed\n", stderr);
        return 3;
    }

    if (writer != 0) {
        if (!prepare_latest_export(instance, save_bytes, &receipt,
                &after_export, &reset_preserved_sram, &restore_branched,
                &stale_ack_preserved_dirty)) {
            free(save_bytes);
            gn_destroy(instance);
            fputs("save.ownership-lineage failed\n", stderr);
            return 4;
        }
        outcome = host_commit_darwin(save_path, save_bytes,
                                     GN_MVS_SAVE_ENVELOPE_V1_BYTES,
                                     stages, sizeof(stages));
        if (outcome == HOST_COMMIT_COMMITTED) {
            if (gn_mvs_save_ack_v1(instance, &receipt, sizeof(receipt),
                                   &detail, sizeof(detail)) == GN_STATUS_OK) {
                (void)append_stage(stages, sizeof(stages), "ack");
                const gn_status duplicate_status = gn_mvs_save_ack_v1(
                    instance, &receipt, sizeof(receipt),
                    &detail, sizeof(detail));
                duplicate_ack_rejected = duplicate_status ==
                    GN_STATUS_INVALID_STATE &&
                    detail.reason == GN_MVS_SAVE_REASON_RECEIPT_CONSUMED;
                if (!duplicate_ack_rejected)
                    outcome = HOST_COMMIT_OUTCOME_UNCERTAIN;
            } else {
                outcome = HOST_COMMIT_OUTCOME_UNCERTAIN;
            }
        }
        if (outcome == HOST_COMMIT_COMMITTED)
            (void)query_save(instance, &after_ack);
        else
            after_ack = after_export;
    } else {
        if (skip_import == 0) {
            memset(&detail, 0, sizeof(detail));
            const gn_status closed_status = gn_mvs_save_import_baseline_v1(
                instance, save_bytes, GN_MVS_SAVE_ENVELOPE_V1_BYTES,
                &detail, sizeof(detail));
            gn_mvs_save_info_v1 after_closed_attempt;
            closed_import_rejected = closed_status == GN_STATUS_INVALID_STATE &&
                detail.reason == GN_MVS_SAVE_REASON_STARTUP_CLOSED &&
                query_save(instance, &after_closed_attempt) &&
                after_closed_attempt.dirty == after_guest.dirty &&
                after_closed_attempt.baseline_known == after_guest.baseline_known &&
                after_closed_attempt.startup_import_allowed ==
                    after_guest.startup_import_allowed;
        }
        after_export = after_guest;
        after_ack = after_guest;
        outcome = HOST_COMMIT_NOT_COMMITTED;
    }

    print_observation(mode, &before, &after_import, &after_guest,
                      &after_export, &after_ack, writer != 0 ? &receipt : NULL,
                      reset_preserved_sram, restore_branched,
                      stale_ack_preserved_dirty, duplicate_ack_rejected,
                      closed_import_rejected,
                      writer != 0 ? host_outcome_name(outcome) : "not_applicable",
                      stages);
    free(save_bytes);
    gn_destroy(instance);

    if (writer == 0) {
        uint8_t expected[SAVE_OUTPUT_COUNT];
        (void)expected_guest_output(use_b, expected);
        if (memcmp(output, expected, sizeof(output)) != 0) {
            fputs("ASSERTION FAILED save.guest-output expected=", stderr);
            for (size_t index = 0u; index < sizeof(expected); ++index)
                fprintf(stderr, "%02x", expected[index]);
            fputs(" actual=", stderr);
            for (size_t index = 0u; index < sizeof(output); ++index)
                fprintf(stderr, "%02x", output[index]);
            fputc('\n', stderr);
            return 1;
        }
    }
    if (writer != 0 && outcome != HOST_COMMIT_COMMITTED) {
        fprintf(stderr, "save.host-outcome=%s\n", host_outcome_name(outcome));
        return outcome == HOST_COMMIT_UNSUPPORTED ? 77 : 4;
    }
    return 0;
}

int main(int argc, char **argv) {
    const char *mode = NULL;
    const char *save_path = NULL;
    int use_b = 0;
    int skip_import = 0;
    for (int index = 1; index < argc; ++index) {
        if (strcmp(argv[index], "--mode") == 0 && index + 1 < argc) {
            mode = argv[++index];
        } else if (strcmp(argv[index], "--value") == 0 && index + 1 < argc) {
            const char *value = argv[++index];
            if (strcmp(value, "A") != 0 && strcmp(value, "B") != 0) return 2;
            use_b = strcmp(value, "B") == 0;
        } else if (strcmp(argv[index], "--save-file") == 0 && index + 1 < argc) {
            save_path = argv[++index];
        } else if (strcmp(argv[index], "--no-import") == 0) {
            skip_import = 1;
        } else {
            fputs("usage: sdk_save_process --mode write|read --save-file PATH "
                  "[--value A|B] [--no-import]\n", stderr);
            return 2;
        }
    }
    if (mode == NULL || save_path == NULL) return 2;
    return run_process(mode, use_b, save_path, skip_import);
}
