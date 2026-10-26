/* SPDX-License-Identifier: MIT; original persistence diagnostic guest. */
#if !defined(__APPLE__)

#include <stdio.h>

int main(int argc, char **argv) {
    (void)argc;
    (void)argv;
    fputs("save.process.unsupported: Darwin host commit protocol required\n", stderr);
    return 77;
}

#else

#include "glueyneo/glueyneo.h"
#include "sdk_private.h"

#include <errno.h>
#include <fcntl.h>
#include <limits.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <unistd.h>

size_t public_save_guest_size(void);
int public_save_guest_build(uint8_t *bundle, size_t capacity);

enum {
    SAVE_BUNDLE_HEADER_BYTES = 16u,
    SAVE_BUNDLE_DESCRIPTOR_BYTES = 12u,
    SAVE_OUTPUT_COUNT = 6u,
    SAVE_FIXTURE_MAX_BYTES = 67108976u,
    SAVE_SLOT_PATH_CAPACITY = 4096u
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

static int load_guest(gn_instance **out_instance) {
    const size_t bundle_size = public_save_guest_size();
    uint8_t *bundle = bundle_size != 0u ? (uint8_t *)malloc(bundle_size) : NULL;
    if (bundle == NULL || !public_save_guest_build(bundle, bundle_size)) {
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
    int bios_found = 0;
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
        if (role == GN_MVS_REGION_BIOS) bios_found = 1;
        cursor += extent;
    }
    if (cursor != bundle_size || bios_found == 0) {
        free(bundle);
        return 0;
    }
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

typedef enum {
    HOST_READ_INVALID = 0,
    HOST_READ_MISSING,
    HOST_READ_READY,
    HOST_READ_NOT_APPLICABLE
} host_read_outcome;

typedef struct {
    char slot[SAVE_SLOT_PATH_CAPACITY];
    const uint8_t *immutable_bytes;
    size_t bytes_length;
    gn_mvs_save_receipt_v1 receipt;
    gn_instance *owner;
    int active;
    int unresolved;
} host_pending_transaction;

static int host_pending_begin(host_pending_transaction *transaction,
                              const char *slot, const uint8_t *immutable_bytes,
                              size_t bytes_length,
                              const gn_mvs_save_receipt_v1 *receipt,
                              gn_instance *owner) {
    if (transaction == NULL || slot == NULL || immutable_bytes == NULL ||
        receipt == NULL || owner == NULL || bytes_length !=
            GN_MVS_SAVE_ENVELOPE_V1_BYTES || slot[0] == '\0' ||
        strlen(slot) >= sizeof(transaction->slot)) return 0;
    memset(transaction, 0, sizeof(*transaction));
    memcpy(transaction->slot, slot, strlen(slot) + 1u);
    transaction->immutable_bytes = immutable_bytes;
    transaction->bytes_length = bytes_length;
    transaction->receipt = *receipt;
    transaction->owner = owner;
    transaction->active = 1;
    return 1;
}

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

static int write_fixture_file(const char *path) {
    const size_t size = public_save_guest_size();
    if (path == NULL || path[0] == '\0' || strlen(path) >= 4096u ||
        size == 0u || size > SAVE_FIXTURE_MAX_BYTES) {
        fputs("save.fixture-setup failed\n", stderr);
        return 2;
    }
    uint8_t *bundle = (uint8_t *)malloc(size);
    if (bundle == NULL || !public_save_guest_build(bundle, size)) {
        free(bundle);
        fputs("save.fixture-build failed\n", stderr);
        return 2;
    }
    const int descriptor = open(path, O_WRONLY | O_CREAT | O_EXCL, 0600);
    if (descriptor < 0) {
        free(bundle);
        fputs("save.fixture-open failed\n", stderr);
        return 2;
    }
    const int write_succeeded = write_all(descriptor, bundle, size);
    const int close_succeeded = close(descriptor) == 0;
    if (write_succeeded == 0 || close_succeeded == 0) {
        (void)unlink(path);
        free(bundle);
        fputs("save.fixture-write failed\n", stderr);
        return 2;
    }
    free(bundle);
    return 0;
}

static host_commit_outcome host_commit_darwin(
    const char *path, const uint8_t *bytes, size_t length,
    char *stages, size_t stages_capacity, int fail_after_rename) {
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
    if (fail_after_rename != 0) return HOST_COMMIT_OUTCOME_UNCERTAIN;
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
    (void)fail_after_rename;
    return HOST_COMMIT_UNSUPPORTED;
#endif
}

static int host_retry_uncertain_transaction(
    host_pending_transaction *transaction, char *stages,
    size_t stages_capacity, unsigned *test_fsync_failures_remaining) {
#if defined(__APPLE__)
    if (transaction == NULL || transaction->active == 0 ||
        transaction->unresolved == 0 || transaction->owner == NULL ||
        transaction->immutable_bytes == NULL || transaction->bytes_length !=
            GN_MVS_SAVE_ENVELOPE_V1_BYTES) return 0;
    char path_copy[SAVE_SLOT_PATH_CAPACITY];
    char directory[SAVE_SLOT_PATH_CAPACITY];
    memcpy(path_copy, transaction->slot, strlen(transaction->slot) + 1u);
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
    if (basename[0] == '\0') return 0;
    const int directory_fd = open(directory, O_RDONLY);
    if (directory_fd < 0) return 0;
    (void)append_stage(stages, stages_capacity, "retry-directory-open");
    int fsync_status;
    if (test_fsync_failures_remaining != NULL &&
        *test_fsync_failures_remaining != 0u) {
        --*test_fsync_failures_remaining;
        errno = EIO;
        fsync_status = -1;
    } else {
        fsync_status = fsync(directory_fd);
    }
    (void)append_stage(stages, stages_capacity, "retry-directory-fsync");
    if (fsync_status != 0) {
        (void)close(directory_fd);
        return 0;
    }
    const int close_status = close(directory_fd);
    (void)append_stage(stages, stages_capacity, "retry-directory-close");
    if (close_status != 0) return 0;

    gn_mvs_save_detail_v1 detail;
    memset(&detail, 0, sizeof(detail));
    const gn_status ack_status = gn_mvs_save_ack_v1(transaction->owner,
        &transaction->receipt, sizeof(transaction->receipt), &detail,
        sizeof(detail));
    (void)append_stage(stages, stages_capacity, "ack-retry");
    if (ack_status != GN_STATUS_OK) return 0;
    transaction->unresolved = 0;
    return 1;
#else
    (void)transaction;
    (void)stages;
    (void)stages_capacity;
    (void)test_fsync_failures_remaining;
    return 0;
#endif
}

static host_commit_outcome host_resolve_uncertain_transaction(
    host_pending_transaction *transaction, const char *initial_action,
    char *stages, size_t stages_capacity, char *resolution,
    size_t resolution_capacity, unsigned *test_fsync_failures_remaining) {
    if (transaction == NULL || transaction->unresolved == 0 ||
        resolution == NULL || resolution_capacity < sizeof("discard"))
        return HOST_COMMIT_OUTCOME_UNCERTAIN;
    fputs("save.host-outcome=outcome_uncertain; type retry or discard to resolve\n",
          stderr);
    fflush(stderr);
    const size_t retry_stage_base_length = strlen(stages);
    int use_initial_action = initial_action != NULL;
    while (transaction->unresolved != 0) {
        char action[32] = {0};
        if (use_initial_action != 0) {
            const size_t action_length = strlen(initial_action);
            if (action_length >= sizeof(action)) {
                use_initial_action = 0;
                continue;
            }
            memcpy(action, initial_action, action_length + 1u);
            use_initial_action = 0;
        } else if (fgets(action, (int)sizeof(action), stdin) == NULL) {
            clearerr(stdin);
            (void)sleep(1u);
            continue;
        }
        char *newline = strchr(action, '\n');
        if (newline != NULL) *newline = '\0';
        if (strcmp(action, "retry") == 0) {
            if (host_retry_uncertain_transaction(transaction, stages,
                    stages_capacity, test_fsync_failures_remaining)) {
                memcpy(resolution, "retry", sizeof("retry"));
                return HOST_COMMIT_COMMITTED;
            }
            stages[retry_stage_base_length] = '\0';
            fputs("save.host-retry=still_uncertain; type retry or discard\n", stderr);
            fflush(stderr);
        } else if (strcmp(action, "discard") == 0) {
            transaction->unresolved = 0;
            memcpy(resolution, "discard", sizeof("discard"));
            return HOST_COMMIT_OUTCOME_UNCERTAIN;
        } else {
            fputs("save.host-resolution=invalid; type retry or discard\n", stderr);
            fflush(stderr);
        }
    }
    return HOST_COMMIT_OUTCOME_UNCERTAIN;
}

static host_read_outcome host_read_authoritative(
    const char *path, uint8_t *bytes, size_t capacity) {
    if (path == NULL || bytes == NULL ||
        capacity != GN_MVS_SAVE_ENVELOPE_V1_BYTES) return HOST_READ_INVALID;
    const int descriptor = open(path, O_RDONLY | O_NONBLOCK);
    if (descriptor < 0)
        return errno == ENOENT ? HOST_READ_MISSING : HOST_READ_INVALID;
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
    uint8_t trailing = 0u;
    if (ok) {
        ssize_t count;
        do {
            count = read(descriptor, &trailing, sizeof(trailing));
        } while (count < 0 && errno == EINTR);
        ok = count == 0;
    }
    if (close(descriptor) != 0) ok = 0;
    return ok && offset == capacity ? HOST_READ_READY : HOST_READ_INVALID;
}

static const char *host_read_outcome_name(host_read_outcome outcome) {
    switch (outcome) {
        case HOST_READ_MISSING: return "missing";
        case HOST_READ_READY: return "readable";
        case HOST_READ_NOT_APPLICABLE: return "not_applicable";
        case HOST_READ_INVALID:
        default: return "invalid";
    }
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
                              host_read_outcome startup_read,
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
                              const char *host_resolution,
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
           "\"closed_import_rejected\":%d,\"startup_read_result\":\"%s\","
           "\"host_outcome\":\"%s\",\"host_resolution\":\"%s\","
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
        duplicate_ack_rejected, closed_import_rejected,
        host_read_outcome_name(startup_read), host_outcome, host_resolution,
        stages);
}

static int expected_guest_output(int use_b, uint8_t output[SAVE_OUTPUT_COUNT]) {
    const uint16_t *values = use_b != 0 ? values_b : values_a;
    for (size_t index = 0u; index < SAVE_OUTPUT_COUNT; ++index)
        output[index] = (uint8_t)values[index];
    return 1;
}

static int run_process(const char *mode, int use_b, const char *save_path,
                       int skip_import, int fail_after_rename,
                       const char *resolve_action,
                       unsigned test_fsync_failures) {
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
    host_pending_transaction pending_transaction;
    memset(&pending_transaction, 0, sizeof(pending_transaction));
    char host_resolution[16] = "none";
    int reset_preserved_sram = 0;
    int restore_branched = 0;
    int stale_ack_preserved_dirty = 0;
    int duplicate_ack_rejected = 0;
    int closed_import_rejected = 0;
    host_read_outcome startup_read = HOST_READ_NOT_APPLICABLE;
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
        startup_read = host_read_authoritative(save_path, save_bytes,
                                                GN_MVS_SAVE_ENVELOPE_V1_BYTES);
        if (startup_read == HOST_READ_INVALID) {
            free(save_bytes);
            gn_destroy(instance);
            fputs("save.authoritative-read failed outcome=invalid\n", stderr);
            return 2;
        }
        (void)append_stage(stages, sizeof(stages),
                           startup_read == HOST_READ_MISSING ? "missing" : "read");
        if (startup_read == HOST_READ_READY) {
            if (!corrupt_import_is_atomic(instance, save_bytes)) {
                free(save_bytes);
                gn_destroy(instance);
                fputs("save.import-validation-atomic failed\n", stderr);
                return 4;
            }
        }
        if (skip_import == 0 && startup_read == HOST_READ_READY) {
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
        if (!host_pending_begin(&pending_transaction, save_path, save_bytes,
                GN_MVS_SAVE_ENVELOPE_V1_BYTES, &receipt, instance)) {
            free(save_bytes);
            gn_destroy(instance);
            fputs("save.transaction-setup failed\n", stderr);
            return 4;
        }
        outcome = host_commit_darwin(pending_transaction.slot,
                                     pending_transaction.immutable_bytes,
                                     pending_transaction.bytes_length,
                                     stages, sizeof(stages), fail_after_rename);
        if (outcome == HOST_COMMIT_COMMITTED) {
            if (gn_mvs_save_ack_v1(pending_transaction.owner,
                                   &pending_transaction.receipt,
                                   sizeof(pending_transaction.receipt),
                                   &detail, sizeof(detail)) == GN_STATUS_OK) {
                (void)append_stage(stages, sizeof(stages), "ack");
            } else {
                outcome = HOST_COMMIT_OUTCOME_UNCERTAIN;
                pending_transaction.unresolved = 1;
            }
        }
        if (outcome == HOST_COMMIT_OUTCOME_UNCERTAIN) {
            pending_transaction.unresolved = 1;
            outcome = host_resolve_uncertain_transaction(&pending_transaction,
                resolve_action, stages, sizeof(stages), host_resolution,
                sizeof(host_resolution), &test_fsync_failures);
        }
        if (outcome == HOST_COMMIT_COMMITTED) {
            const gn_status duplicate_status = gn_mvs_save_ack_v1(
                pending_transaction.owner, &pending_transaction.receipt,
                sizeof(pending_transaction.receipt), &detail, sizeof(detail));
            duplicate_ack_rejected = duplicate_status == GN_STATUS_INVALID_STATE &&
                detail.reason == GN_MVS_SAVE_REASON_RECEIPT_CONSUMED;
            (void)query_save(instance, &after_ack);
        } else {
            after_ack = after_export;
        }
    } else {
        if (skip_import == 0 && startup_read == HOST_READ_READY) {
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

    print_observation(mode, startup_read, &before, &after_import, &after_guest,
                      &after_export, &after_ack, writer != 0 ? &receipt : NULL,
                      reset_preserved_sram, restore_branched,
                      stale_ack_preserved_dirty, duplicate_ack_rejected,
                      closed_import_rejected,
                      writer != 0 ? host_outcome_name(outcome) : "not_applicable",
                      host_resolution,
                      stages);
    if (pending_transaction.unresolved != 0) {
        fputs("save.lifecycle-blocked: unresolved host transaction\n", stderr);
        for (;;) (void)sleep(1u);
    }
    free(save_bytes);
    gn_destroy(instance);

    if (writer == 0) {
        uint8_t expected[SAVE_OUTPUT_COUNT];
        (void)expected_guest_output(use_b, expected);
        if (startup_read == HOST_READ_MISSING)
            memset(expected, 0, sizeof(expected));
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
    if (argc == 3 && strcmp(argv[1], "--write-fixture") == 0)
        return write_fixture_file(argv[2]);
    const char *mode = NULL;
    const char *save_path = NULL;
    const char *resolve_action = NULL;
    int use_b = 0;
    int skip_import = 0;
    int fail_after_rename = 0;
    unsigned test_fsync_failures = 0u;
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
        } else if (strcmp(argv[index], "--test-fail-after-rename") == 0) {
            fail_after_rename = 1;
        } else if (strcmp(argv[index], "--test-retry-fsync-failures") == 0 &&
                   index + 1 < argc) {
            char *end = NULL;
            errno = 0;
            const unsigned long parsed = strtoul(argv[++index], &end, 10);
            if (errno != 0 || end == argv[index] || *end != '\0' ||
                parsed > UINT_MAX) return 2;
            test_fsync_failures = (unsigned)parsed;
        } else if (strcmp(argv[index], "--resolve-uncertain") == 0 &&
                   index + 1 < argc) {
            resolve_action = argv[++index];
            if (strcmp(resolve_action, "retry") != 0 &&
                strcmp(resolve_action, "discard") != 0) return 2;
        } else {
            fputs("usage: sdk_save_process --mode write|read --save-file PATH "
                  "[--value A|B] [--no-import] [--test-fail-after-rename] "
                  "[--test-retry-fsync-failures N] "
                  "[--resolve-uncertain retry|discard]\n", stderr);
            return 2;
        }
    }
    if (mode == NULL || save_path == NULL) return 2;
    return run_process(mode, use_b, save_path, skip_import,
                       fail_after_rename, resolve_action, test_fsync_failures);
}

#endif
