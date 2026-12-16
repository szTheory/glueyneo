/* SPDX-License-Identifier: MIT */
#include "../support/portable_stdio.h"

#include "glueyneo/glueyneo.h"
#include "glueyneo_build_identity.h"
#include "libretro.h"

#if defined(_WIN32)
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <direct.h>
#else
#include <dlfcn.h>
#include <sys/stat.h>
#include <unistd.h>
#endif
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <zlib.h>

#define CONTENT_BYTES 602u
#define FRAME_WIDTH 320u
#define FRAME_HEIGHT 224u
#define FRAME_PITCH (FRAME_WIDTH * sizeof(uint32_t))
#define FRAME_BYTES (FRAME_PITCH * FRAME_HEIGHT)
#define SOUND_AUDIO_CAPACITY GN_MVS_AUDIO_CAPACITY_FRAMES_V1
#define SOUND_CONTENT_LIMIT (GN_MVS_MAX_MEDIA_BYTES + 16u + 8u * 12u)
#define MVS_SAVE_RAM_BYTES ((size_t)0x10000u)
#define MVS_WORK_RAM_BYTES ((size_t)0x10000u)
#define MVS_STATE_HEADER_BYTES 72u
#define MVS_STATE_MEMORY_SECTION 2u

static bool build_info_value_matches(const char *key, const char *expected) {
    FILE *info = fopen(GLUEYNEO_TEST_INFO_PATH, "rb");
    if (info == NULL) return false;

    char prefix[96];
    const int prefix_size = snprintf(prefix, sizeof(prefix), "%s = \"", key);
    if (prefix_size < 0 || (size_t)prefix_size >= sizeof(prefix)) {
        (void)fclose(info);
        return false;
    }
    const size_t prefix_length = (size_t)prefix_size;
    const size_t expected_length = strlen(expected);
    char line[512];
    bool found = false;
    while (fgets(line, sizeof(line), info) != NULL) {
        size_t line_length = strlen(line);
        while (line_length > 0u &&
               (line[line_length - 1u] == '\n' || line[line_length - 1u] == '\r'))
            line[--line_length] = '\0';
        if (line_length < prefix_length + expected_length + 1u ||
            memcmp(line, prefix, prefix_length) != 0)
            continue;
        const char *value = line + prefix_length;
        if (memcmp(value, expected, expected_length) == 0 &&
            value[expected_length] == '"' && value[expected_length + 1u] == '\0') {
            found = true;
            break;
        }
    }
    if (fclose(info) != 0) return false;
    return found;
}

static bool build_identity_metadata_matches(const struct retro_system_info *info) {
    const char *source = GLUEYNEO_BUILD_SOURCE_COMMIT;
    if (strcmp(source, "unknown-development") != 0) {
        if (strlen(source) != 40u) return false;
        for (size_t index = 0u; index < 40u; ++index) {
            if (!((source[index] >= '0' && source[index] <= '9') ||
                  (source[index] >= 'a' && source[index] <= 'f')))
                return false;
        }
    }

    char expected_version[128];
    const int version_size = snprintf(expected_version, sizeof(expected_version),
                                      "%s (source %s)",
                                      GLUEYNEO_BUILD_RELEASE_VERSION, source);
    return info != NULL && info->library_version != NULL &&
           info->valid_extensions != NULL && version_size > 0 &&
           (size_t)version_size < sizeof(expected_version) &&
           strcmp(expected_version, GLUEYNEO_BUILD_DISPLAY_VERSION) == 0 &&
           strcmp(info->library_version, expected_version) == 0 &&
           strcmp(info->valid_extensions, GLUEYNEO_BUILD_SUPPORTED_EXTENSIONS) == 0 &&
           build_info_value_matches("display_version", expected_version) &&
           build_info_value_matches("supported_extensions",
                                    GLUEYNEO_BUILD_SUPPORTED_EXTENSIONS) &&
           build_info_value_matches("firmware0_path", "neogeo.zip") &&
           build_info_value_matches("firmware0_opt", "true") &&
           build_info_value_matches(
               "firmware0_desc",
               "Required for raw MVS ZIP loading (Europe BIOS, SM1 audio BIOS, and zoom data); GNFX and self-contained GNMV need no external copy.");
}

size_t public_save_guest_size(void);
int public_save_guest_build(uint8_t *bundle, size_t capacity);

static uint8_t content[CONTENT_BYTES];
static uint32_t observed_pixels[FRAME_WIDTH * FRAME_HEIGHT];
static unsigned poll_calls;
static unsigned video_calls;
static unsigned audio_calls;
static unsigned audio_batch_calls;
static unsigned format_calls;
static unsigned right_state;
static bool reject_pixel_format;
static bool callback_frame_valid;
static bool content_override_registered;
static unsigned content_override_command_order;
static unsigned environment_command_order;
static bool test_log_interface_available = true;
static bool test_message_version_available = true;
static unsigned test_message_interface_version = 1u;
static bool test_extended_message_available = true;
static bool test_ordinary_message_available = true;
#define FRONTEND_MESSAGES_MAX 64u
#define FRONTEND_MESSAGE_BYTES 256u
static char frontend_messages[FRONTEND_MESSAGES_MAX][FRONTEND_MESSAGE_BYTES];
static bool frontend_message_is_extended[FRONTEND_MESSAGES_MAX];
static size_t frontend_message_count;
static bool test_content_override_available = true;
static bool test_game_info_ext_available = true;
static bool test_vfs_available = true;
static bool test_system_directory_available = true;
static unsigned test_vfs_version = 3u;
static const char *test_system_directory = "system";
static const char *test_content_path = "games/msx.zip";
static struct retro_game_info_ext test_game_info_ext = {.ext = "bin"};
static uint8_t *test_game_zip;
static size_t test_game_zip_size;
static uint8_t *test_system_bios_zip;
static size_t test_system_bios_zip_size;
static uint8_t *test_parent_bios_zip;
static size_t test_parent_bios_zip_size;
static size_t test_vfs_game_opens;
static size_t test_vfs_system_bios_opens;
static size_t test_vfs_parent_bios_opens;
static const uint8_t progress_sram_sentinel[] = {
    0x52u, 0x41u, 0x4du, 0x21u, 0x08u};
static const uint8_t progress_state_sentinel[] = {
    0x47u, 0x4eu, 0x53u, 0x54u, 0x04u};
static const uint8_t progress_archive_sentinel[] = {
    0x50u, 0x4bu, 0x03u, 0x04u, 0x84u};

typedef enum {
    TEST_VFS_NO_FAULT,
    TEST_VFS_SYSTEM_STAT_ABSENT,
    TEST_VFS_SYSTEM_STAT_OVERSIZED,
    TEST_VFS_GAME_OPEN_FAILURE,
    TEST_VFS_BIOS_OPEN_FAILURE,
    TEST_VFS_BIOS_SIZE_MISMATCH,
    TEST_VFS_BIOS_SEEK_FAILURE,
    TEST_VFS_BIOS_READ_FAILURE,
    TEST_VFS_BIOS_CLOSE_FAILURE
} test_vfs_fault;

static test_vfs_fault test_vfs_current_fault;

struct retro_vfs_file_handle {
    const uint8_t *bytes;
    size_t size;
    size_t cursor;
    unsigned path_kind;
};

enum {
    TEST_VFS_GAME_PATH,
    TEST_VFS_SYSTEM_BIOS_PATH,
    TEST_VFS_PARENT_BIOS_PATH
};

typedef struct {
    const char *name;
    const uint8_t *bytes;
    size_t size;
    uint8_t fill;
} fixture_zip_member;

static uint8_t main_bios_fixture[0x20000u];
static const fixture_zip_member selected_game_members[] = {
    {"250-p1.p1", NULL, 0x100000u, 0u},
    {"250-p2.ep1", NULL, 0x400000u, 0u},
    {"250-s1.s1", NULL, 0x020000u, 0u},
    {"250-m1.m1", NULL, 0x020000u, 0u},
    {"250-v1.v1", NULL, 0x400000u, 0u},
    {"250-v2.v2", NULL, 0x400000u, 0u},
    {"250-v3.v3", NULL, 0x200000u, 0u},
    {"250-c1.c1", NULL, 0x800000u, 0u},
    {"250-c2.c2", NULL, 0x800000u, 0u},
    {"250-c3.c3", NULL, 0x800000u, 0u},
    {"250-c4.c4", NULL, 0x800000u, 0u},
    {"250-c5.c5", NULL, 0x800000u, 0u},
    {"250-c6.c6", NULL, 0x800000u, 0u}
};
static const fixture_zip_member selected_bios_members[] = {
    {"sp-s2.sp1", main_bios_fixture, sizeof(main_bios_fixture), 0u},
    {"sm1.sm1", NULL, 0x20000u, 0u},
    {"000-lo.lo", NULL, 0x20000u, 0u}
};

static struct retro_vfs_interface fake_vfs;
static bool fake_vfs_initialized;

static void fixture_put_le16(uint8_t *bytes, uint16_t value) {
    bytes[0] = (uint8_t)value;
    bytes[1] = (uint8_t)(value >> 8);
}

static void fixture_put_le32(uint8_t *bytes, uint32_t value) {
    bytes[0] = (uint8_t)value;
    bytes[1] = (uint8_t)(value >> 8);
    bytes[2] = (uint8_t)(value >> 16);
    bytes[3] = (uint8_t)(value >> 24);
}

static uint32_t fixture_crc(const fixture_zip_member *member) {
    if (member->bytes != NULL)
        return (uint32_t)crc32(0L, member->bytes, (uInt)member->size);
    uint8_t repeated[4096];
    memset(repeated, member->fill, sizeof(repeated));
    uLong value = crc32(0L, Z_NULL, 0u);
    size_t remaining = member->size;
    while (remaining != 0u) {
        const size_t amount = remaining < sizeof(repeated)
            ? remaining : sizeof(repeated);
        value = crc32(value, repeated, (uInt)amount);
        remaining -= amount;
    }
    return (uint32_t)value;
}

static uint8_t *fixture_make_zip(const fixture_zip_member *members,
                                 size_t count, size_t *out_size) {
    if (members == NULL || count == 0u || out_size == NULL || count > 64u)
        return NULL;
    uint64_t total = 0u;
    uint32_t offsets[64];
    uint32_t crcs[64];
    for (size_t index = 0u; index < count; ++index) {
        const size_t name_size = strlen(members[index].name);
        if (name_size == 0u || name_size > UINT16_MAX ||
            members[index].size > UINT32_MAX || total > UINT32_MAX)
            return NULL;
        offsets[index] = (uint32_t)total;
        crcs[index] = fixture_crc(&members[index]);
        total += 30u + name_size + members[index].size;
        if (total > UINT32_MAX) return NULL;
    }
    const uint32_t central_offset = (uint32_t)total;
    for (size_t index = 0u; index < count; ++index)
        total += 46u + strlen(members[index].name);
    if (total > UINT32_MAX || total > SIZE_MAX) return NULL;
    const uint32_t central_size = (uint32_t)(total - central_offset);
    total += 22u;
    if (total > SIZE_MAX) return NULL;
    uint8_t *zip = (uint8_t *)calloc((size_t)total, 1u);
    if (zip == NULL) return NULL;
    size_t cursor = 0u;
    for (size_t index = 0u; index < count; ++index) {
        const fixture_zip_member *member = &members[index];
        const size_t name_size = strlen(member->name);
        uint8_t *record = zip + cursor;
        fixture_put_le32(record, UINT32_C(0x04034b50));
        fixture_put_le16(record + 4u, 20u);
        fixture_put_le32(record + 14u, crcs[index]);
        fixture_put_le32(record + 18u, (uint32_t)member->size);
        fixture_put_le32(record + 22u, (uint32_t)member->size);
        fixture_put_le16(record + 26u, (uint16_t)name_size);
        memcpy(record + 30u, member->name, name_size);
        uint8_t *payload = record + 30u + name_size;
        if (member->bytes != NULL) memcpy(payload, member->bytes, member->size);
        else memset(payload, member->fill, member->size);
        cursor += 30u + name_size + member->size;
    }
    for (size_t index = 0u; index < count; ++index) {
        const fixture_zip_member *member = &members[index];
        const size_t name_size = strlen(member->name);
        uint8_t *record = zip + cursor;
        fixture_put_le32(record, UINT32_C(0x02014b50));
        fixture_put_le16(record + 4u, 20u);
        fixture_put_le16(record + 6u, 20u);
        fixture_put_le32(record + 16u, crcs[index]);
        fixture_put_le32(record + 20u, (uint32_t)member->size);
        fixture_put_le32(record + 24u, (uint32_t)member->size);
        fixture_put_le16(record + 28u, (uint16_t)name_size);
        fixture_put_le32(record + 42u, offsets[index]);
        memcpy(record + 46u, member->name, name_size);
        cursor += 46u + name_size;
    }
    uint8_t *end = zip + cursor;
    fixture_put_le32(end, UINT32_C(0x06054b50));
    fixture_put_le16(end + 8u, (uint16_t)count);
    fixture_put_le16(end + 10u, (uint16_t)count);
    fixture_put_le32(end + 12u, central_size);
    fixture_put_le32(end + 16u, central_offset);
    cursor += 22u;
    if (cursor != (size_t)total) { free(zip); return NULL; }
    *out_size = cursor;
    return zip;
}

static bool fixture_build_selected_archives(void) {
    static const uint8_t reset_vectors[] = {
        0x00u, 0x10u, 0xffu, 0xfeu, 0x00u, 0xc0u, 0x01u, 0x00u};
    static const uint8_t bios_program[] = {
        0x72u, 0x5au, 0x33u, 0xc1u, 0x00u, 0x10u,
        0x00u, 0x00u, 0x4eu, 0x72u, 0x27u, 0x00u};
    memset(main_bios_fixture, 0, sizeof(main_bios_fixture));
    for (size_t index = 0u; index < sizeof(reset_vectors); index += 2u) {
        main_bios_fixture[index] = reset_vectors[index + 1u];
        main_bios_fixture[index + 1u] = reset_vectors[index];
    }
    for (size_t index = 0u; index < sizeof(bios_program); index += 2u) {
        main_bios_fixture[0x100u + index] = bios_program[index + 1u];
        main_bios_fixture[0x101u + index] = bios_program[index];
    }
    test_game_zip = fixture_make_zip(selected_game_members,
        sizeof(selected_game_members) / sizeof(selected_game_members[0]),
        &test_game_zip_size);
    test_system_bios_zip = fixture_make_zip(selected_bios_members,
        sizeof(selected_bios_members) / sizeof(selected_bios_members[0]),
        &test_system_bios_zip_size);
    test_parent_bios_zip = test_system_bios_zip;
    test_parent_bios_zip_size = test_system_bios_zip_size;
    return test_game_zip != NULL && test_system_bios_zip != NULL;
}

static uint8_t *fixture_make_bios_variant(bool wrong_main,
                                          bool include_audio_bios,
                                          bool wrong_audio_bios,
                                          bool include_zoom,
                                          bool wrong_zoom,
                                          size_t *out_size) {
    static uint8_t wrong_bios[0x20000u];
    memset(wrong_bios, 0x5au, sizeof(wrong_bios));
    fixture_zip_member members[3];
    size_t count = 0u;
    members[count++] = wrong_main
        ? (fixture_zip_member){"unrecognized-main.bin", wrong_bios,
                               sizeof(wrong_bios), 0u}
        : selected_bios_members[0];
    if (include_audio_bios) {
        members[count++] = wrong_audio_bios
            ? (fixture_zip_member){"unrecognized-audio.bin", NULL,
                                   0x20000u, 0u}
            : selected_bios_members[1];
    }
    if (include_zoom) {
        members[count++] = wrong_zoom
            ? (fixture_zip_member){"unrecognized-zoom.bin", NULL,
                                   0x20000u, 0u}
            : selected_bios_members[2];
    }
    return fixture_make_zip(members, count, out_size);
}

static uint8_t *fixture_make_bios_with_extra(bool corrupt_extra,
                                             size_t *out_size) {
    static const fixture_zip_member members[] = {
        {"sp-s2.sp1", main_bios_fixture, sizeof(main_bios_fixture), 0u},
        {"sm1.sm1", NULL, 0x20000u, 0u},
        {"000-lo.lo", NULL, 0x20000u, 0u},
        {"safe-extra.dat", NULL, 16u, 0x63u}
    };
    uint8_t *zip = fixture_make_zip(members,
        sizeof(members) / sizeof(members[0]), out_size);
    if (zip != NULL && corrupt_extra) {
        const size_t data_offset = 30u + strlen(members[0].name) +
            members[0].size + 30u + strlen(members[1].name) +
            members[1].size + 30u + strlen(members[2].name) +
            members[2].size + 30u + strlen(members[3].name);
        zip[data_offset] ^= 1u;
    }
    return zip;
}

static const uint8_t *fixture_vfs_file(const char *path, size_t *out_size,
                                       size_t *open_count) {
    if (strcmp(path, test_content_path) == 0) {
        ++test_vfs_game_opens;
        if (open_count != NULL) *open_count = test_vfs_game_opens;
        *out_size = test_game_zip_size;
        return test_game_zip;
    }
    if (strcmp(path, "system/neogeo.zip") == 0) {
        ++test_vfs_system_bios_opens;
        if (open_count != NULL) *open_count = test_vfs_system_bios_opens;
        *out_size = test_system_bios_zip_size;
        return test_system_bios_zip;
    }
    if (strcmp(path, "games/neogeo.zip") == 0) {
        ++test_vfs_parent_bios_opens;
        if (open_count != NULL) *open_count = test_vfs_parent_bios_opens;
        *out_size = test_parent_bios_zip_size;
        return test_parent_bios_zip;
    }
    return NULL;
}

static int fake_vfs_stat(const char *path, int32_t *size) {
    if (path == NULL || size == NULL) return 0;
    if (strcmp(path, test_content_path) == 0) {
        if (test_game_zip_size > INT32_MAX) return 0;
        *size = (int32_t)test_game_zip_size;
        return RETRO_VFS_STAT_IS_VALID;
    }
    if (strcmp(path, "system/neogeo.zip") == 0 &&
        test_vfs_current_fault == TEST_VFS_SYSTEM_STAT_ABSENT) return 0;
    if (strcmp(path, "system/neogeo.zip") == 0 && test_system_bios_zip != NULL) {
        if (test_vfs_current_fault == TEST_VFS_SYSTEM_STAT_OVERSIZED) {
            *size = (int32_t)(96u * 1024u * 1024u + 1u);
            return RETRO_VFS_STAT_IS_VALID;
        }
        if (test_system_bios_zip_size > INT32_MAX) return 0;
        *size = (int32_t)test_system_bios_zip_size;
        return RETRO_VFS_STAT_IS_VALID;
    }
    if (strcmp(path, "games/neogeo.zip") == 0 && test_parent_bios_zip != NULL) {
        if (test_parent_bios_zip_size > INT32_MAX) return 0;
        *size = (int32_t)test_parent_bios_zip_size;
        return RETRO_VFS_STAT_IS_VALID;
    }
    return 0;
}

static struct retro_vfs_file_handle *fake_vfs_open(const char *path,
                                                    unsigned mode,
                                                    unsigned hints) {
    (void)hints;
    if (path == NULL || mode != RETRO_VFS_FILE_ACCESS_READ) return NULL;
    size_t size = 0u;
    const uint8_t *bytes = fixture_vfs_file(path, &size, NULL);
    if (bytes == NULL) return NULL;
    const unsigned path_kind = strcmp(path, test_content_path) == 0
        ? TEST_VFS_GAME_PATH
        : strcmp(path, "system/neogeo.zip") == 0
            ? TEST_VFS_SYSTEM_BIOS_PATH : TEST_VFS_PARENT_BIOS_PATH;
    if ((path_kind == TEST_VFS_GAME_PATH &&
         test_vfs_current_fault == TEST_VFS_GAME_OPEN_FAILURE) ||
        (path_kind != TEST_VFS_GAME_PATH &&
         test_vfs_current_fault == TEST_VFS_BIOS_OPEN_FAILURE)) return NULL;
    struct retro_vfs_file_handle *handle =
        (struct retro_vfs_file_handle *)malloc(sizeof(*handle));
    if (handle == NULL) return NULL;
    *handle = (struct retro_vfs_file_handle){bytes, size, 0u, path_kind};
    return handle;
}

static int fake_vfs_close(struct retro_vfs_file_handle *handle) {
    const bool fail = handle != NULL &&
        handle->path_kind != TEST_VFS_GAME_PATH &&
        test_vfs_current_fault == TEST_VFS_BIOS_CLOSE_FAILURE;
    free(handle);
    return fail ? -1 : 0;
}

static int64_t fake_vfs_size(struct retro_vfs_file_handle *handle) {
    if (handle == NULL) return -1;
    if (handle->path_kind != TEST_VFS_GAME_PATH &&
        test_vfs_current_fault == TEST_VFS_BIOS_SIZE_MISMATCH)
        return (int64_t)handle->size + 1;
    return (int64_t)handle->size;
}

static int64_t fake_vfs_seek(struct retro_vfs_file_handle *handle,
                             int64_t offset, int position) {
    if (handle == NULL || offset != 0 ||
        (handle->path_kind != TEST_VFS_GAME_PATH &&
         test_vfs_current_fault == TEST_VFS_BIOS_SEEK_FAILURE) ||
        position != RETRO_VFS_SEEK_POSITION_START) return -1;
    handle->cursor = 0u;
    return 0;
}

static int64_t fake_vfs_read(struct retro_vfs_file_handle *handle,
                             void *buffer, uint64_t length) {
    if (handle == NULL || buffer == NULL || length > SIZE_MAX ||
        handle->cursor > handle->size) return -1;
    if (handle->path_kind != TEST_VFS_GAME_PATH &&
        test_vfs_current_fault == TEST_VFS_BIOS_READ_FAILURE) return 0;
    const size_t remaining = handle->size - handle->cursor;
    const size_t amount = (size_t)length < remaining ? (size_t)length : remaining;
    memcpy(buffer, handle->bytes + handle->cursor, amount);
    handle->cursor += amount;
    return (int64_t)amount;
}

static void initialize_fake_vfs(void) {
    if (fake_vfs_initialized) return;
    memset(&fake_vfs, 0, sizeof(fake_vfs));
    fake_vfs.stat = fake_vfs_stat;
    fake_vfs.open = fake_vfs_open;
    fake_vfs.close = fake_vfs_close;
    fake_vfs.size = fake_vfs_size;
    fake_vfs.seek = fake_vfs_seek;
    fake_vfs.read = fake_vfs_read;
    fake_vfs_initialized = true;
}
static bool sound_mode;
static uint16_t sound_buttons;
static uint16_t sound_p2_buttons;
static unsigned p2_input_queries;
enum sound_batch_return_mode {
    SOUND_BATCH_FULL = 0,
    SOUND_BATCH_SHORT,
    SOUND_BATCH_ZERO,
    SOUND_BATCH_OVER
};
static enum sound_batch_return_mode sound_batch_return_mode;
static uint8_t *sound_content;
static size_t sound_content_size;
static int16_t observed_audio[SOUND_AUDIO_CAPACITY * 2u];
static size_t observed_audio_frames;
static size_t last_batch_offered_frames;
static size_t last_batch_reported_frames;
static size_t sound_total_submitted_frames;
static size_t sound_total_processed_frames;
static size_t sound_total_discarded_frames;
static size_t sound_total_unsubmitted_frames;
static size_t sound_total_generated_frames;
static uint32_t native_sound_pixels[FRAME_WIDTH * FRAME_HEIGHT];
static int16_t native_sound_audio[SOUND_AUDIO_CAPACITY * 2u];
static char log_lines[32][192];
static size_t log_line_count;
static unsigned failures;
static gn_instance *native_reference;
static uint64_t last_witness_elapsed_cycles;
static size_t last_witness_audio_frames;
static bool tap_output;
static unsigned tap_assertions;
static bool continuation_observer_output;

#define CHECK(condition, label) do { \
    const bool check_passed = (condition) ? true : false; \
    if (tap_output) { \
        ++tap_assertions; \
        fprintf(stdout, "%s %u - %s\n", check_passed ? "ok" : "not ok", \
                tap_assertions, label); \
    } else if (!check_passed) { \
        fprintf(stderr, "FAIL: %s\n", label); \
    } \
    if (!check_passed) ++failures; \
} while (0)

static void capture_log(enum retro_log_level level, const char *format, ...);

static bool environment_callback(unsigned command, void *data) {
    if (command == RETRO_ENVIRONMENT_GET_LOG_INTERFACE && data != NULL) {
        if (!test_log_interface_available) return false;
        ((struct retro_log_callback *)data)->log = capture_log;
        return true;
    }
    if (command == RETRO_ENVIRONMENT_GET_MESSAGE_INTERFACE_VERSION &&
        data != NULL) {
        if (!test_message_version_available) return false;
        *(unsigned *)data = test_message_interface_version;
        return true;
    }
    ++environment_command_order;
    if (command == RETRO_ENVIRONMENT_SET_CONTENT_INFO_OVERRIDE && data != NULL) {
        const struct retro_system_content_info_override *overrides =
            (const struct retro_system_content_info_override *)data;
        content_override_registered =
            overrides[0].extensions != NULL &&
            strcmp(overrides[0].extensions, "bin|gnmv") == 0 &&
            !overrides[0].need_fullpath && !overrides[0].persistent_data &&
            overrides[1].extensions == NULL;
        content_override_command_order = environment_command_order;
        return content_override_registered && test_content_override_available;
    }
    if (command == RETRO_ENVIRONMENT_GET_VFS_INTERFACE && data != NULL) {
        if (!test_vfs_available) return false;
        struct retro_vfs_interface_info *info =
            (struct retro_vfs_interface_info *)data;
        info->required_interface_version = test_vfs_version;
        initialize_fake_vfs();
        info->iface = &fake_vfs;
        return true;
    }
    if (command == RETRO_ENVIRONMENT_GET_SYSTEM_DIRECTORY && data != NULL) {
        if (!test_system_directory_available) return false;
        *(const char **)data = test_system_directory;
        return true;
    }
    if (command == RETRO_ENVIRONMENT_GET_GAME_INFO_EXT && data != NULL) {
        if (!test_game_info_ext_available) return false;
        *(const struct retro_game_info_ext **)data = &test_game_info_ext;
        return true;
    }
    if (command == RETRO_ENVIRONMENT_SET_MESSAGE_EXT && data != NULL) {
        if (!test_extended_message_available) return false;
        const struct retro_message_ext *message =
            (const struct retro_message_ext *)data;
        if (frontend_message_count < FRONTEND_MESSAGES_MAX) {
            const size_t index = frontend_message_count++;
            (void)snprintf(frontend_messages[index], FRONTEND_MESSAGE_BYTES,
                           "%s", message->msg == NULL ? "" : message->msg);
            frontend_message_is_extended[index] = true;
        }
        return true;
    }
    if (command == RETRO_ENVIRONMENT_SET_MESSAGE && data != NULL) {
        if (!test_ordinary_message_available) return false;
        const struct retro_message *message = (const struct retro_message *)data;
        if (frontend_message_count < FRONTEND_MESSAGES_MAX) {
            const size_t index = frontend_message_count++;
            (void)snprintf(frontend_messages[index], FRONTEND_MESSAGE_BYTES,
                           "%s", message->msg == NULL ? "" : message->msg);
            frontend_message_is_extended[index] = false;
        }
        return true;
    }
    if (command != RETRO_ENVIRONMENT_SET_PIXEL_FORMAT || data == NULL) return false;
    ++format_calls;
    if (*(enum retro_pixel_format *)data != RETRO_PIXEL_FORMAT_XRGB8888) return false;
    return !reject_pixel_format;
}

static void reset_fake_vfs_counts(void) {
    test_vfs_game_opens = 0u;
    test_vfs_system_bios_opens = 0u;
    test_vfs_parent_bios_opens = 0u;
    log_line_count = 0u;
    frontend_message_count = 0u;
}

static bool load_zip_candidate_case(const char *label, bool expected_loaded,
                                    size_t expected_system_opens,
                                    size_t expected_parent_opens) {
    reset_fake_vfs_counts();
    test_game_info_ext.full_path = test_content_path;
    test_game_info_ext.ext = "zip";
    test_game_info_ext.data = (const void *)(uintptr_t)1u;
    test_game_info_ext.size = SIZE_MAX;
    const struct retro_game_info game = {
        test_content_path, (const void *)(uintptr_t)1u, SIZE_MAX, NULL};
    const bool loaded = retro_load_game(&game);
    CHECK(loaded == expected_loaded, label);
    if (loaded) {
        CHECK(retro_serialize_size() > 0u,
              "archive normalization admits the native MVS runtime");
        retro_unload_game();
    } else {
        CHECK(retro_serialize_size() == 0u,
              "failed archive selection retains no native instance");
    }
    CHECK(test_vfs_game_opens == 1u,
          "selected fullpath ZIP is opened exactly once");
    CHECK(test_vfs_system_bios_opens == expected_system_opens &&
              test_vfs_parent_bios_opens == expected_parent_opens,
          "BIOS reads follow the fixed system then content-parent candidate order");
    return loaded;
}

static bool log_contains(const char *fragment) {
    if (fragment == NULL) return false;
    for (size_t index = 0u; index < log_line_count &&
         index < sizeof(log_lines) / sizeof(log_lines[0]); ++index)
        if (strstr(log_lines[index], fragment) != NULL) return true;
    return false;
}

static bool prepare_local_fixture_directory(void) {
    static const char directory[] = "glueyneo-08-03-local";
#if defined(_WIN32)
    return _mkdir(directory) == 0;
#else
    return mkdir(directory, 0700) == 0;
#endif
}

static bool write_local_fixture(const char *path, const uint8_t *bytes,
                                size_t size) {
    if (path == NULL || bytes == NULL || size == 0u) return false;
    FILE *file = gn_portable_fopen(path, "wb");
    if (file == NULL) return false;
    const bool wrote_all = fwrite(bytes, 1u, size, file) == size;
    return fclose(file) == 0 && wrote_all;
}

static void remove_local_fixture_directory(void) {
    static const char directory[] = "glueyneo-08-03-local";
    (void)remove("glueyneo-08-03-local/msx.zip");
    (void)remove("glueyneo-08-03-local/neogeo.zip");
    (void)remove("glueyneo-08-03-local/legacy.gnmv");
#if defined(_WIN32)
    (void)_rmdir(directory);
#else
    (void)rmdir(directory);
#endif
}

static bool prepare_progress_sentinels(void) {
    static const char directory[] = "glueyneo-08-04-progress";
#if defined(_WIN32)
    if (_mkdir(directory) != 0) return false;
#else
    if (mkdir(directory, 0700) != 0) return false;
#endif
    return write_local_fixture("glueyneo-08-04-progress/save.srm",
                               progress_sram_sentinel,
                               sizeof(progress_sram_sentinel)) &&
        write_local_fixture("glueyneo-08-04-progress/state.bin",
                            progress_state_sentinel,
                            sizeof(progress_state_sentinel)) &&
        write_local_fixture("glueyneo-08-04-progress/input.zip",
                            progress_archive_sentinel,
                            sizeof(progress_archive_sentinel));
}

static bool progress_sentinels_match(void) {
    static const struct {
        const char *path;
        const uint8_t *bytes;
        size_t size;
    } sentinels[] = {
        {"glueyneo-08-04-progress/save.srm", progress_sram_sentinel,
         sizeof(progress_sram_sentinel)},
        {"glueyneo-08-04-progress/state.bin", progress_state_sentinel,
         sizeof(progress_state_sentinel)},
        {"glueyneo-08-04-progress/input.zip", progress_archive_sentinel,
         sizeof(progress_archive_sentinel)}
    };
    uint8_t actual[8];
    for (size_t index = 0u;
         index < sizeof(sentinels) / sizeof(sentinels[0]); ++index) {
        FILE *file = gn_portable_fopen(sentinels[index].path, "rb");
        if (file == NULL) return false;
        const size_t read = fread(actual, 1u, sizeof(actual), file);
        const int extra = fgetc(file);
        const int close_status = fclose(file);
        const bool matched = read == sentinels[index].size &&
            memcmp(actual, sentinels[index].bytes, read) == 0 &&
            extra == EOF && close_status == 0;
        if (!matched) {
            return false;
        }
    }
    return true;
}

static void remove_progress_sentinels(void) {
    static const char directory[] = "glueyneo-08-04-progress";
    (void)remove("glueyneo-08-04-progress/save.srm");
    (void)remove("glueyneo-08-04-progress/state.bin");
    (void)remove("glueyneo-08-04-progress/input.zip");
#if defined(_WIN32)
    (void)_rmdir(directory);
#else
    (void)rmdir(directory);
#endif
}

static void capture_log(enum retro_log_level level, const char *format, ...) {
    (void)level;
    if (continuation_observer_output) {
        char line[640];
        va_list arguments;
        va_start(arguments, format);
        const int length = vsnprintf(line, sizeof(line), format, arguments);
        va_end(arguments);
        static const char prefix[] = "glueyneo: continuation ";
        if (length > 0 && (size_t)length < sizeof(line) &&
            strncmp(line, prefix, sizeof(prefix) - 1u) == 0)
            (void)fputs(line, stdout);
        return;
    }
    if (log_line_count >= sizeof(log_lines) / sizeof(log_lines[0])) return;
    va_list arguments;
    va_start(arguments, format);
    (void)vsnprintf(log_lines[log_line_count], sizeof(log_lines[0]),
                    format, arguments);
    va_end(arguments);
    ++log_line_count;
}

static void video_callback(const void *data, unsigned width, unsigned height,
                           size_t pitch) {
    ++video_calls;
    callback_frame_valid = data != NULL && width == FRAME_WIDTH &&
        height == FRAME_HEIGHT && pitch == FRAME_PITCH;
    if (callback_frame_valid) memcpy(observed_pixels, data, FRAME_BYTES);
}

static void audio_callback(int16_t left, int16_t right) {
    if (sound_mode && observed_audio_frames < SOUND_AUDIO_CAPACITY) {
        observed_audio[observed_audio_frames * 2u] = left;
        observed_audio[observed_audio_frames * 2u + 1u] = right;
        ++observed_audio_frames;
        ++sound_total_submitted_frames;
        ++sound_total_processed_frames;
    }
    ++audio_calls;
}

static size_t audio_batch_callback(const int16_t *data, size_t frames) {
    size_t reported = frames;
    if (sound_mode) {
        last_batch_offered_frames = frames;
        last_batch_reported_frames = frames;
        if (data != NULL && frames <= SOUND_AUDIO_CAPACITY) {
            memcpy(observed_audio, data, frames * 2u * sizeof(int16_t));
            observed_audio_frames = frames;
        }
        sound_total_submitted_frames += frames;
        switch (sound_batch_return_mode) {
            case SOUND_BATCH_SHORT:
                reported = frames / 2u;
                break;
            case SOUND_BATCH_ZERO:
                reported = 0u;
                break;
            case SOUND_BATCH_OVER:
                reported = frames + 1u;
                break;
            case SOUND_BATCH_FULL:
            default:
                break;
        }
        last_batch_reported_frames = reported;
        const size_t processed = reported < frames ? reported : frames;
        sound_total_processed_frames += processed;
        sound_total_discarded_frames += frames - processed;
    }
    ++audio_batch_calls;
    return reported;
}

static void input_poll_callback(void) { ++poll_calls; }

static int16_t input_state_callback(unsigned port, unsigned device,
                                    unsigned index, unsigned id) {
    if (sound_mode) {
        CHECK(port <= 1u && device == RETRO_DEVICE_JOYPAD && index == 0u,
              "sound input query uses a player RetroPad");
        if (port == 1u) {
            ++p2_input_queries;
            return (sound_p2_buttons & (uint16_t)(UINT16_C(1) << id)) != 0u;
        }
        if (id == RETRO_DEVICE_ID_JOYPAD_B ||
            id == RETRO_DEVICE_ID_JOYPAD_A)
            return (sound_buttons & (uint16_t)(UINT16_C(1) << id)) != 0u;
        if (id == RETRO_DEVICE_ID_JOYPAD_RIGHT)
            return right_state != 0u;
        return 0;
    }
    CHECK(port <= 1u && device == RETRO_DEVICE_JOYPAD && index == 0u,
          "input query uses a player RetroPad");
    if (port == 1u) {
        ++p2_input_queries;
        return 0;
    }
    CHECK(id == RETRO_DEVICE_ID_JOYPAD_RIGHT,
          "input query uses RetroPad RIGHT");
    return id == RETRO_DEVICE_ID_JOYPAD_RIGHT ? (int16_t)right_state : 0;
}

static bool create_native_reference(void) {
    gn_manifest manifest;
    memset(&manifest, 0, sizeof(manifest));
    manifest.version = GN_MANIFEST_VERSION;
    manifest.profile = GN_PROFILE_PUBLIC_FIXTURE;
    manifest.region_count = 1u;
    manifest.regions[0] = (gn_region){
        0u, CONTENT_BYTES, content, sizeof(content), GN_REGION_ROM};
    if (gn_create(&native_reference) != GN_STATUS_OK) return false;
    if (gn_load(native_reference, &manifest) != GN_STATUS_OK) {
        gn_destroy(native_reference);
        native_reference = NULL;
        return false;
    }
    return true;
}

static bool advance_native_reference(uint32_t input, uint32_t *pixels) {
    const gn_frame_request request = {
        input, GN_PIXEL_XRGB8888, FRAME_WIDTH, FRAME_HEIGHT, FRAME_PITCH,
        (uint8_t *)pixels, FRAME_BYTES, NULL, 0u};
    gn_frame_result result;
    const gn_status status = gn_advance_frame(native_reference, &request, &result);
    return status == GN_STATUS_OK && result.reason == GN_RUN_STOPPED;
}

static bool read_content(const char *path) {
    FILE *file = gn_portable_fopen(path, "rb");
    if (file == NULL) return false;
    const size_t count = fread(content, 1u, sizeof(content), file);
    const int extra = fgetc(file);
    const int close_status = fclose(file);
    return count == sizeof(content) && extra == EOF && close_status == 0;
}

static void require_export(const char *name) {
#if defined(_WIN32)
    const HMODULE core = GetModuleHandleA("glueyneo_libretro.dll");
    CHECK(core != NULL && GetProcAddress(core, name) != NULL, name);
#else
    CHECK(dlsym(RTLD_DEFAULT, name) != NULL, name);
#endif
}

static void run_and_compare(bool right_pressed, const char *label) {
    const unsigned old_polls = poll_calls;
    const unsigned old_videos = video_calls;
    right_state = right_pressed ? 1u : 0u;
    callback_frame_valid = false;
    retro_run();
    CHECK(poll_calls == old_polls + 1u, "one input poll per retro_run");
    CHECK(video_calls == old_videos + 1u, "one video callback per retro_run");
    CHECK(callback_frame_valid, "native pixel buffer valid during video callback");
    uint32_t expected[FRAME_WIDTH * FRAME_HEIGHT];
    CHECK(advance_native_reference(right_pressed ? GN_INPUT_RIGHT : 0u, expected),
          "independent native comparison frame is valid");
    if (callback_frame_valid) {
        CHECK(memcmp(observed_pixels, expected, FRAME_BYTES) == 0, label);
    }
}

static uint32_t sound_read_u32_be(const uint8_t *bytes) {
    return ((uint32_t)bytes[0] << 24) | ((uint32_t)bytes[1] << 16) |
           ((uint32_t)bytes[2] << 8) | (uint32_t)bytes[3];
}

static bool read_sound_content(const char *path) {
    FILE *file = gn_portable_fopen(path, "rb");
    if (file == NULL) return false;
    if (fseek(file, 0L, SEEK_END) != 0) {
        (void)fclose(file);
        return false;
    }
    const long measured = ftell(file);
    if (measured < 0L || (uint64_t)measured > SOUND_CONTENT_LIMIT ||
        fseek(file, 0L, SEEK_SET) != 0) {
        (void)fclose(file);
        return false;
    }
    sound_content_size = (size_t)measured;
    sound_content = (uint8_t *)malloc(sound_content_size);
    if (sound_content == NULL) {
        (void)fclose(file);
        return false;
    }
    const size_t count = fread(sound_content, 1u, sound_content_size, file);
    const int extra = fgetc(file);
    const int close_status = fclose(file);
    return count == sound_content_size && extra == EOF && close_status == 0;
}

static bool create_native_sound_reference(void) {
    if (sound_content == NULL || sound_content_size < 16u ||
        memcmp(sound_content, "GNMV", 4u) != 0 ||
        sound_read_u32_be(sound_content + 4u) != GN_MVS_MANIFEST_VERSION_ZOOM ||
        sound_read_u32_be(sound_content + 8u) != GN_MVS_PROFILE_MSX ||
        sound_read_u32_be(sound_content + 12u) != GN_MVS_V3_MAX_REGIONS)
        return false;
    gn_mvs_manifest_v3 manifest;
    memset(&manifest, 0, sizeof(manifest));
    manifest.version = GN_MVS_MANIFEST_VERSION_ZOOM;
    manifest.profile = GN_MVS_PROFILE_MSX;
    manifest.region_count = GN_MVS_V3_MAX_REGIONS;
    size_t cursor = 16u;
    for (size_t index = 0u; index < manifest.region_count; ++index) {
        if (cursor > sound_content_size || sound_content_size - cursor < 12u)
            return false;
        const uint32_t role = sound_read_u32_be(sound_content + cursor);
        const uint32_t high = sound_read_u32_be(sound_content + cursor + 4u);
        const uint32_t low = sound_read_u32_be(sound_content + cursor + 8u);
        cursor += 12u;
        if (high != 0u || low == 0u || (size_t)low > sound_content_size - cursor)
            return false;
        manifest.regions[index] = (gn_mvs_region){
            (gn_mvs_region_role)role, sound_content + cursor, (size_t)low,
            (size_t)low, GN_MVS_LAYOUT_LINEAR};
        cursor += (size_t)low;
    }
    if (cursor != sound_content_size || gn_create(&native_reference) != GN_STATUS_OK)
        return false;
    if (gn_load_mvs_v3(native_reference, &manifest) != GN_STATUS_OK) {
        gn_destroy(native_reference);
        native_reference = NULL;
        return false;
    }
    return true;
}

static void run_and_compare_sound_frame(bool fire_pressed, const char *label) {
    const unsigned old_polls = poll_calls;
    const unsigned old_videos = video_calls;
    const unsigned old_batches = audio_batch_calls;
    const unsigned old_p2_queries = p2_input_queries;
    right_state = 0u;
    sound_buttons = fire_pressed
        ? (uint16_t)(UINT16_C(1) << RETRO_DEVICE_ID_JOYPAD_B) : 0u;
    sound_p2_buttons = 0u;
    callback_frame_valid = false;
    observed_audio_frames = 0u;
    memset(observed_audio, 0, sizeof(observed_audio));
    retro_run();
    CHECK(poll_calls == old_polls + 1u, "one sound input poll per retro_run");
    CHECK(p2_input_queries > old_p2_queries,
          "sound path polls the independent player 2 RetroPad");
    CHECK(video_calls == old_videos + 1u, "one sound video callback per retro_run");
    CHECK(callback_frame_valid, "sound frame pixels are valid during callback");

    const uint32_t input_mask = fire_pressed ? GN_MVS_INPUT_P1_A : 0u;
    const gn_mvs_frame_request_v1 request = {
        GN_MVS_FRAME_REQUEST_V1_VERSION, input_mask, GN_PIXEL_XRGB8888,
        FRAME_WIDTH, FRAME_HEIGHT, FRAME_PITCH,
        (uint8_t *)native_sound_pixels, FRAME_BYTES, native_sound_audio,
        SOUND_AUDIO_CAPACITY
    };
    gn_mvs_frame_result_v1 result;
    memset(&result, 0, sizeof(result));
    CHECK(gn_mvs_advance_frame_v1(native_reference, &request, sizeof(request),
                                  &result, sizeof(result)) == GN_STATUS_OK,
          "native comparison advances one bounded MVS frame");
    CHECK(result.audio_frames_delivered == result.audio_frames_generated,
          "native comparison receives every generated PCM frame");
    sound_total_generated_frames += result.audio_frames_generated;
    CHECK(audio_batch_calls == old_batches + 1u,
          "one batch callback receives each nonempty MVS audio block");
    CHECK(observed_audio_frames == result.audio_frames_delivered,
          "batch callback frame count matches the native result");
    if (callback_frame_valid) {
        CHECK(memcmp(observed_pixels, native_sound_pixels, FRAME_BYTES) == 0,
              "same sound guest and input produce identical native/libretro video");
    }
    if (observed_audio_frames == result.audio_frames_delivered) {
        CHECK(memcmp(observed_audio, native_sound_audio,
                     observed_audio_frames * 2u * sizeof(int16_t)) == 0,
              label);
    }
}

static size_t count_log_lines_containing(const char *needle) {
    size_t matches = 0u;
    for (size_t index = 0u; index < log_line_count; ++index)
        if (strstr(log_lines[index], needle) != NULL) ++matches;
    return matches;
}

static void configure_message_frontend(unsigned version, bool version_available,
                                       bool extended_available,
                                       bool ordinary_available,
                                       bool log_available) {
    retro_deinit();
    test_message_interface_version = version;
    test_message_version_available = version_available;
    test_extended_message_available = extended_available;
    test_ordinary_message_available = ordinary_available;
    test_log_interface_available = log_available;
    retro_set_environment(environment_callback);
    retro_set_video_refresh(video_callback);
    retro_set_audio_sample(audio_callback);
    retro_set_audio_sample_batch(audio_batch_callback);
    retro_set_input_poll(input_poll_callback);
    retro_set_input_state(input_state_callback);
    retro_init();
    reset_fake_vfs_counts();
}

static void test_put_be32(uint8_t *bytes, uint32_t value) {
    bytes[0] = (uint8_t)(value >> 24);
    bytes[1] = (uint8_t)(value >> 16);
    bytes[2] = (uint8_t)(value >> 8);
    bytes[3] = (uint8_t)value;
}

static void build_recovery_gnfx(uint8_t bytes[CONTENT_BYTES]) {
    static const uint16_t program[] = {
        UINT16_C(0x3039), UINT16_C(0x0030), UINT16_C(0x0000),
        UINT16_C(0x3239), UINT16_C(0x0000), UINT16_C(0x1000),
        UINT16_C(0xd240), UINT16_C(0x33c1), UINT16_C(0x0000),
        UINT16_C(0x1000), UINT16_C(0x4e72), UINT16_C(0x2700)
    };
    memset(bytes, 0, CONTENT_BYTES);
    memcpy(bytes, "GNFX", 4u);
    test_put_be32(bytes + 4u, 1u);
    test_put_be32(bytes + 8u, 586u);
    test_put_be32(bytes + 12u, 16u);
    uint8_t *rom = bytes + 16u;
    uint8_t *ram = rom + 512u;
    uint8_t *tile = ram + 10u;
    test_put_be32(rom, UINT32_C(0x2000));
    test_put_be32(rom + 4u, UINT32_C(0x0100));
    for (size_t index = 0u; index < sizeof(program) / sizeof(program[0]);
         ++index) {
        ram[0] = 0u;
        rom[0x100u + index * 2u] = (uint8_t)(program[index] >> 8);
        rom[0x101u + index * 2u] = (uint8_t)program[index];
    }
    ram[0] = 0u;
    ram[1] = 16u;
    ram[2] = 0u;
    ram[3] = 16u;
    memset(tile, 0xff, 64u);
}

static bool malformed_zip_rejected_with_one_fixed_message(void) {
    static uint8_t malformed_zip[] = {'P', 'K', 3u, 4u, 'p', 'r', 'i', 'v', 'a', 't', 'e'};
    static const char private_marker[] = "private-rom-marker";
    test_game_zip = malformed_zip;
    test_game_zip_size = sizeof(malformed_zip);
    test_content_path = "games/private-rom-marker.zip";
    test_game_info_ext.full_path = test_content_path;
    test_game_info_ext.ext = "zip";
    reset_fake_vfs_counts();
    const struct retro_game_info game = {
        test_content_path, (const void *)(uintptr_t)1u, SIZE_MAX, NULL};
    const bool loaded = retro_load_game(&game);
    CHECK(!loaded, "a malformed selected ZIP is rejected before a machine exists");
    CHECK(retro_serialize_size() == 0u,
          "a failed frontend load leaves the machine unloaded");
    const unsigned videos_before = video_calls;
    retro_run();
    CHECK(video_calls == videos_before,
          "a failed load leaves no stale callback-driven machine state");
    const size_t expected_messages = test_ordinary_message_available ||
        (test_message_version_available &&
         test_message_interface_version >= 1u &&
         test_extended_message_available) ? 1u : 0u;
    CHECK(frontend_message_count == expected_messages,
          "a failed ZIP load emits one notification when a frontend route accepts it");
    if (frontend_message_count == 1u) {
        CHECK((strstr(frontend_messages[0], "malformed") != NULL ||
                  strstr(frontend_messages[0], "Malformed") != NULL) &&
                  (strstr(frontend_messages[0], "check") != NULL ||
                   strstr(frontend_messages[0], "Check") != NULL),
              "malformed ZIP notification gives a fixed recovery action");
        CHECK(strstr(frontend_messages[0], private_marker) == NULL,
              "notification does not disclose the selected path or content marker");
    }
    return !loaded && retro_serialize_size() == 0u &&
           frontend_message_count == expected_messages;
}

static void check_load_error_messages_and_recovery(void) {
    static uint8_t malformed_zip[] = {'P', 'K', 3u, 4u, 'p', 'r', 'i', 'v', 'a', 't', 'e'};
    uint8_t gnfx[CONTENT_BYTES];
    uint8_t *gnmv = NULL;
    const size_t gnmv_size = public_save_guest_size();
    const uint8_t *valid_game_zip = test_game_zip;
    const size_t valid_game_zip_size = test_game_zip_size;
    const unsigned videos_before = video_calls;
    const unsigned audio_batches_before = audio_batch_calls;
    static const char malformed_path[] = "games/private-rom-marker.zip";

    build_recovery_gnfx(gnfx);
    gnmv = (uint8_t *)malloc(gnmv_size);
    CHECK(gnmv != NULL && public_save_guest_build(gnmv, gnmv_size),
          "a valid public GNMV recovery fixture is available");
    if (gnmv == NULL) return;

    test_game_zip = malformed_zip;
    test_game_zip_size = sizeof(malformed_zip);
    test_content_path = malformed_path;
    test_game_info_ext.full_path = malformed_path;
    test_game_info_ext.ext = "zip";
    configure_message_frontend(1u, true, true, true, true);
    CHECK(malformed_zip_rejected_with_one_fixed_message(),
          "the preferred notification route explains malformed ZIP failures");
    CHECK(frontend_message_count == 1u && frontend_message_is_extended[0],
          "message interface version one prefers the extended notification");

    configure_message_frontend(0u, true, true, true, true);
    CHECK(malformed_zip_rejected_with_one_fixed_message(),
          "legacy frontends receive the ordinary message fallback");
    CHECK(frontend_message_count == 1u &&
              !frontend_message_is_extended[0],
          "message interface version zero uses SET_MESSAGE");

    configure_message_frontend(1u, true, false, true, true);
    CHECK(malformed_zip_rejected_with_one_fixed_message(),
          "unsupported extended messages fall back to ordinary messages");
    CHECK(frontend_message_count == 1u &&
              !frontend_message_is_extended[0],
          "a rejected extended message is replaced by one ordinary message");

    configure_message_frontend(0u, true, true, false, true);
    CHECK(malformed_zip_rejected_with_one_fixed_message(),
          "load failures remain rejected when the frontend has no message API");
    CHECK(frontend_message_count == 0u &&
              count_log_lines_containing("malformed") == 1u,
          "the existing log interface remains the final notification fallback");

    configure_message_frontend(1u, true, true, true, true);
    test_game_info_ext.ext = "bin";
    const struct retro_game_info gnfx_game = {NULL, gnfx, sizeof(gnfx), NULL};
    CHECK(retro_load_game(&gnfx_game),
          "valid GNFX content loads after a malformed ZIP and frontend unload");
    const unsigned gnfx_videos = video_calls;
    retro_run();
    CHECK(video_calls == gnfx_videos + 1u && callback_frame_valid,
          "GNFX recovery delivers an actual post-failure video frame");
    retro_unload_game();

    test_game_zip = malformed_zip;
    test_game_zip_size = sizeof(malformed_zip);
    test_game_info_ext.ext = "zip";
    CHECK(malformed_zip_rejected_with_one_fixed_message(),
          "a second malformed ZIP leaves no stale frontend machine");
    test_game_info_ext.ext = "gnmv";
    const struct retro_game_info gnmv_game = {NULL, gnmv, gnmv_size, NULL};
    const unsigned gnmv_audio_before = audio_batch_calls;
    CHECK(retro_load_game(&gnmv_game),
          "valid GNMV content loads after another failed ZIP");
    callback_frame_valid = false;
    observed_audio_frames = 0u;
    retro_run();
    CHECK(callback_frame_valid && audio_batch_calls > gnmv_audio_before &&
              observed_audio_frames > 0u,
          "GNMV recovery delivers a real video frame and PCM block");
    retro_unload_game();

    test_game_zip = malformed_zip;
    test_game_zip_size = sizeof(malformed_zip);
    test_game_info_ext.ext = "zip";
    CHECK(malformed_zip_rejected_with_one_fixed_message(),
          "malformed ZIP cleanup is repeatable before a private ZIP retry");
    test_game_zip = (uint8_t *)valid_game_zip;
    test_game_zip_size = valid_game_zip_size;
    test_content_path = "games/msx.zip";
    test_game_info_ext.full_path = test_content_path;
    const struct retro_game_info zip_game = {
        test_content_path, (const void *)(uintptr_t)1u, SIZE_MAX, NULL};
    const unsigned zip_audio_before = audio_batch_calls;
    CHECK(retro_load_game(&zip_game),
          "test-only admitted ZIP loads after a malformed ZIP failure");
    callback_frame_valid = false;
    observed_audio_frames = 0u;
    retro_run();
    CHECK(callback_frame_valid && audio_batch_calls > zip_audio_before &&
              observed_audio_frames > 0u,
          "private ZIP recovery delivers an actual video frame and PCM block");
    retro_unload_game();
    CHECK(video_calls >= videos_before + 3u &&
              audio_batch_calls >= audio_batches_before + 2u,
          "all valid recovery routes advance through the same callback lifecycle");

    test_game_zip = (uint8_t *)valid_game_zip;
    test_game_zip_size = valid_game_zip_size;
    test_content_path = "games/msx.zip";
    test_game_info_ext.full_path = test_content_path;
    free(gnmv);
}

static int write_save_fixture(const char *path) {
    const size_t size = public_save_guest_size();
    if (path == NULL || size == 0u || size > SOUND_CONTENT_LIMIT) return 2;
    uint8_t *bundle = (uint8_t *)malloc(size);
    if (bundle == NULL || !public_save_guest_build(bundle, size)) {
        free(bundle);
        return 2;
    }
    FILE *file = gn_portable_fopen(path, "wb");
    if (file == NULL) {
        free(bundle);
        return 2;
    }
    const bool wrote_all = fwrite(bundle, 1u, size, file) == size;
    const int close_status = fclose(file);
    free(bundle);
    return wrote_all && close_status == 0 ? 0 : 2;
}

static int run_zip_adapter_contract(void) {
    static const uint8_t poisoned_data[32] = "GNMV-not-content";
    CHECK(prepare_progress_sentinels(),
          "private test-owned progress sentinel files are prepared");
    content_override_registered = false;
    content_override_command_order = 0u;
    environment_command_order = 0u;
    memset(&test_game_info_ext, 0, sizeof(test_game_info_ext));
    test_game_info_ext.full_path = test_content_path;
    test_game_info_ext.dir = "games";
    test_game_info_ext.name = "msx";
    test_game_info_ext.ext = "zip";
    test_game_info_ext.data = (const void *)(uintptr_t)1u;
    test_game_info_ext.size = SIZE_MAX;
    retro_set_environment(environment_callback);
    retro_set_video_refresh(video_callback);
    retro_set_audio_sample(audio_callback);
    retro_set_audio_sample_batch(audio_batch_callback);
    retro_set_input_poll(input_poll_callback);
    retro_set_input_state(input_state_callback);
    CHECK(fixture_build_selected_archives(),
          "compiled private synthetic profile fixtures are available");
    retro_init();

    struct retro_system_info system_info;
    memset(&system_info, 0, sizeof(system_info));
    retro_get_system_info(&system_info);
    CHECK(system_info.valid_extensions != NULL &&
              strcmp(system_info.valid_extensions, "bin|gnmv|zip") == 0,
          "whole ZIP is advertised with the existing normalized formats");
    CHECK(system_info.need_fullpath && system_info.block_extract,
          "whole ZIP uses bounded fullpath handoff and blocks frontend extraction");
    CHECK(content_override_registered && content_override_command_order != 0u,
          "memory overrides are registered with callback-owned descriptors");

    struct retro_game_info game = {
        test_content_path, poisoned_data, SIZE_MAX, NULL};
    const bool zip_loaded = retro_load_game(&game);
    if (!zip_loaded) {
        for (size_t index = 0u; index < log_line_count; ++index)
            fprintf(stderr, "ZIP_ADAPTER_LOG %s", log_lines[index]);
    }
    CHECK(zip_loaded,
          "whole ZIP loads through system BIOS to native content admission");
    if (retro_serialize_size() != 0u) {
        const unsigned old_videos = video_calls;
        sound_mode = true;
        sound_buttons = 0u;
        callback_frame_valid = false;
        retro_run();
        CHECK(video_calls == old_videos + 1u && callback_frame_valid,
              "whole ZIP advances and delivers an observable native frame");
        retro_unload_game();
    }
    CHECK(test_vfs_game_opens == 1u && test_vfs_system_bios_opens == 1u &&
              test_vfs_parent_bios_opens == 0u,
          "system BIOS candidate is read once before the content parent");

    /* The selected path fits the frontend's 4096-byte limit, but replacing
     * its short basename with neogeo.zip would exceed that same limit. */
    char near_limit_content_path[4097];
    static const char short_zip_suffix[] = "/g.zip";
    memset(near_limit_content_path, 'p', sizeof(near_limit_content_path) - 1u);
    memcpy(near_limit_content_path + sizeof(near_limit_content_path) -
               sizeof(short_zip_suffix),
           short_zip_suffix, sizeof(short_zip_suffix));
    test_content_path = near_limit_content_path;
    test_game_info_ext.full_path = test_content_path;
    reset_fake_vfs_counts();
    const struct retro_game_info near_limit_game = {
        test_content_path, poisoned_data, SIZE_MAX, NULL};
    const bool near_limit_loaded = retro_load_game(&near_limit_game);
    CHECK(near_limit_loaded,
          "a valid system BIOS loads when the unused adjacent path would overflow");
    if (near_limit_loaded) {
        const unsigned old_videos = video_calls;
        const unsigned old_audio_batches = audio_batch_calls;
        callback_frame_valid = false;
        observed_audio_frames = 0u;
        retro_run();
        CHECK(video_calls == old_videos + 1u && callback_frame_valid &&
                  audio_batch_calls > old_audio_batches &&
                  observed_audio_frames > 0u,
              "near-limit ZIP with system BIOS delivers native video and audio");
        retro_unload_game();
    }
    CHECK(test_vfs_game_opens == 1u && test_vfs_system_bios_opens == 1u &&
              test_vfs_parent_bios_opens == 0u,
          "near-limit game reads only the valid higher-priority system BIOS");

    test_vfs_current_fault = TEST_VFS_SYSTEM_STAT_ABSENT;
    (void)load_zip_candidate_case(
        "an overflowing adjacent path is rejected when system BIOS fallback is required",
        false, 0u, 0u);
    CHECK(log_contains("game directory path is invalid or too long"),
          "required adjacent path overflow reports the fixed path remedy");
    test_vfs_current_fault = TEST_VFS_NO_FAULT;
    test_system_directory_available = false;
    (void)load_zip_candidate_case(
        "an unavailable system directory still rejects required adjacent path overflow",
        false, 0u, 0u);
    CHECK(log_contains("game directory path is invalid or too long"),
          "unavailable system directory preserves the required path bound");
    test_system_directory_available = true;
    test_content_path = "games/msx.zip";
    test_game_info_ext.full_path = test_content_path;

    static const unsigned char invalid_utf8_path_bytes[] = {
        'g', 'a', 'm', 'e', 's', '/', 0xff, '.', 'z', 'i', 'p', '\0'};
    const char *invalid_utf8_path = (const char *)invalid_utf8_path_bytes;
    reset_fake_vfs_counts();
    test_game_info_ext.full_path = invalid_utf8_path;
    test_game_info_ext.ext = "zip";
    const struct retro_game_info invalid_utf8_game = {
        invalid_utf8_path, poisoned_data, SIZE_MAX, NULL};
    CHECK(!retro_load_game(&invalid_utf8_game),
          "invalid UTF-8 selected paths are rejected");
    CHECK(test_vfs_game_opens == 0u && test_vfs_system_bios_opens == 0u &&
              test_vfs_parent_bios_opens == 0u &&
              log_contains("selected ZIP path is invalid or too long"),
          "invalid UTF-8 fails before any host path access with a fixed remedy");

    char overlong_content_path[4098];
    memset(overlong_content_path, 'a', sizeof(overlong_content_path) - 1u);
    overlong_content_path[sizeof(overlong_content_path) - 1u] = '\0';
    reset_fake_vfs_counts();
    test_game_info_ext.full_path = overlong_content_path;
    const struct retro_game_info overlong_game = {
        overlong_content_path, poisoned_data, SIZE_MAX, NULL};
    CHECK(!retro_load_game(&overlong_game),
          "overlong selected paths are rejected");
    CHECK(test_vfs_game_opens == 0u && test_vfs_system_bios_opens == 0u &&
              test_vfs_parent_bios_opens == 0u &&
              log_contains("selected ZIP path is invalid or too long"),
          "overlong fullpaths fail before host access with a fixed remedy");

    test_content_path = "games/msx.zip";
    test_game_info_ext.full_path = test_content_path;
    test_system_directory = invalid_utf8_path;
    (void)load_zip_candidate_case(
        "invalid UTF-8 system directories are rejected without probing the parent",
        false, 0u, 0u);
    CHECK(log_contains("system directory path is invalid or too long"),
          "invalid system path reports a fixed path remedy");
    char overlong_system_directory[4098];
    memset(overlong_system_directory, 's',
           sizeof(overlong_system_directory) - 1u);
    overlong_system_directory[sizeof(overlong_system_directory) - 1u] = '\0';
    test_system_directory = overlong_system_directory;
    (void)load_zip_candidate_case(
        "overlong system directories are rejected without probing the parent",
        false, 0u, 0u);
    CHECK(log_contains("system directory path is invalid or too long"),
          "overlong system path reports a fixed path remedy");

    uint8_t *const valid_system_bios = test_system_bios_zip;
    const size_t valid_system_bios_size = test_system_bios_zip_size;
    uint8_t *const valid_parent_bios = test_parent_bios_zip;
    const size_t valid_parent_bios_size = test_parent_bios_zip_size;
    test_system_directory_available = true;
    test_system_directory = "system";
    test_system_bios_zip = NULL;
    test_system_bios_zip_size = 0u;
    test_parent_bios_zip = valid_parent_bios;
    test_parent_bios_zip_size = valid_parent_bios_size;
    (void)load_zip_candidate_case(
        "an absent system BIOS falls back to the actual content parent", true,
        0u, 1u);

    test_system_directory = NULL;
    (void)load_zip_candidate_case(
        "a null system directory still checks the content parent", true, 0u, 1u);
    test_system_directory = "";
    (void)load_zip_candidate_case(
        "an empty system directory still checks the content parent", true, 0u, 1u);
    test_system_directory_available = false;
    (void)load_zip_candidate_case(
        "an unavailable system directory still checks the content parent", true,
        0u, 1u);
    test_system_directory_available = true;

    test_system_directory = "system";
    test_system_bios_zip = valid_system_bios;
    test_system_bios_zip_size = valid_system_bios_size;
    test_vfs_current_fault = TEST_VFS_SYSTEM_STAT_ABSENT;
    (void)load_zip_candidate_case(
        "a missing system candidate falls through to the content parent", true,
        0u, 1u);
    test_vfs_current_fault = TEST_VFS_NO_FAULT;

    test_system_directory = "games";
    test_parent_bios_zip = valid_system_bios;
    test_parent_bios_zip_size = valid_system_bios_size;
    (void)load_zip_candidate_case(
        "duplicate system and content-parent locations are read once", true,
        0u, 1u);

    test_content_path = "msx.zip";
    test_game_info_ext.full_path = test_content_path;
    test_system_directory = NULL;
    test_system_bios_zip = NULL;
    test_system_bios_zip_size = 0u;
    test_parent_bios_zip = NULL;
    test_parent_bios_zip_size = 0u;
    (void)load_zip_candidate_case(
        "no location or content parent produces a bounded missing-firmware failure",
        false, 0u, 0u);
    test_content_path = "games/msx.zip";
    test_game_info_ext.full_path = test_content_path;

    static const uint8_t malformed_bios_zip[22] = {0u};
    test_system_directory = "system";
    test_system_bios_zip = (uint8_t *)malformed_bios_zip;
    test_system_bios_zip_size = sizeof(malformed_bios_zip);
    test_parent_bios_zip = valid_parent_bios;
    test_parent_bios_zip_size = valid_parent_bios_size;
    (void)load_zip_candidate_case(
        "a malformed present system BIOS never falls through to the parent",
        false, 1u, 0u);

    size_t variant_size = 0u;
    uint8_t *variant = fixture_make_bios_variant(
        true, true, false, true, false, &variant_size);
    CHECK(variant != NULL, "wrong-main BIOS fixture is available");
    if (variant != NULL) {
        test_system_bios_zip = variant;
        test_system_bios_zip_size = variant_size;
        (void)load_zip_candidate_case(
            "a wrong main BIOS identity stops before the valid parent", false,
            1u, 0u);
        CHECK(log_contains("Europe MVS v2 main BIOS"),
              "wrong main BIOS reports its fixed firmware remedy");
        free(variant);
    }

    variant = fixture_make_bios_variant(
        false, false, false, true, false, &variant_size);
    CHECK(variant != NULL, "missing SM1 BIOS fixture is available");
    if (variant != NULL) {
        test_system_bios_zip = variant;
        test_system_bios_zip_size = variant_size;
        (void)load_zip_candidate_case(
            "a system archive missing SM1 cannot borrow it from the parent",
            false, 1u, 0u);
        CHECK(log_contains("SM1 sound BIOS"),
              "missing SM1 reports its fixed firmware remedy");
        free(variant);
    }

    variant = fixture_make_bios_variant(
        false, true, true, true, false, &variant_size);
    CHECK(variant != NULL, "wrong SM1 BIOS fixture is available");
    if (variant != NULL) {
        test_system_bios_zip = variant;
        test_system_bios_zip_size = variant_size;
        (void)load_zip_candidate_case(
            "a wrong SM1 identity stops before the valid parent", false, 1u, 0u);
        free(variant);
    }

    variant = fixture_make_bios_variant(
        false, true, false, false, false, &variant_size);
    CHECK(variant != NULL, "missing zoom BIOS fixture is available");
    if (variant != NULL) {
        test_system_bios_zip = variant;
        test_system_bios_zip_size = variant_size;
        (void)load_zip_candidate_case(
            "a system archive missing zoom cannot borrow it from the parent",
            false, 1u, 0u);
        CHECK(log_contains("zoom data"),
              "missing zoom data reports its fixed firmware remedy");
        free(variant);
    }

    variant = fixture_make_bios_variant(
        false, true, false, true, true, &variant_size);
    CHECK(variant != NULL, "wrong zoom BIOS fixture is available");
    if (variant != NULL) {
        test_system_bios_zip = variant;
        test_system_bios_zip_size = variant_size;
        (void)load_zip_candidate_case(
            "a wrong zoom identity stops before the valid parent", false, 1u, 0u);
        free(variant);
    }

    size_t system_incomplete_size = 0u;
    size_t parent_incomplete_size = 0u;
    uint8_t *system_incomplete = fixture_make_bios_variant(
        false, true, false, false, false, &system_incomplete_size);
    uint8_t *parent_incomplete = fixture_make_bios_variant(
        false, false, false, true, false, &parent_incomplete_size);
    CHECK(system_incomplete != NULL && parent_incomplete != NULL,
          "separate incomplete BIOS archives are available");
    if (system_incomplete != NULL && parent_incomplete != NULL) {
        test_system_bios_zip = system_incomplete;
        test_system_bios_zip_size = system_incomplete_size;
        test_parent_bios_zip = parent_incomplete;
        test_parent_bios_zip_size = parent_incomplete_size;
        (void)load_zip_candidate_case(
            "separate archives never merge their incomplete BIOS roles", false,
            1u, 0u);
    }
    free(system_incomplete);
    free(parent_incomplete);

    variant = fixture_make_bios_with_extra(false, &variant_size);
    CHECK(variant != NULL, "valid BIOS archive with a safe extra is available");
    if (variant != NULL) {
        test_system_bios_zip = variant;
        test_system_bios_zip_size = variant_size;
        test_parent_bios_zip = valid_parent_bios;
        test_parent_bios_zip_size = valid_parent_bios_size;
        (void)load_zip_candidate_case(
            "a complete BIOS archive may contain a validated safe extra", true,
            1u, 0u);
        free(variant);
    }

    variant = fixture_make_bios_with_extra(true, &variant_size);
    CHECK(variant != NULL, "corrupt-extra BIOS fixture is available");
    if (variant != NULL) {
        test_system_bios_zip = variant;
        test_system_bios_zip_size = variant_size;
        (void)load_zip_candidate_case(
            "a corrupt unused BIOS archive member invalidates the whole candidate",
            false, 1u, 0u);
        free(variant);
    }

    test_system_bios_zip = valid_system_bios;
    test_system_bios_zip_size = valid_system_bios_size;
    test_parent_bios_zip = valid_parent_bios;
    test_parent_bios_zip_size = valid_parent_bios_size;
    const test_vfs_fault candidate_faults[] = {
        TEST_VFS_SYSTEM_STAT_OVERSIZED,
        TEST_VFS_BIOS_OPEN_FAILURE,
        TEST_VFS_BIOS_SIZE_MISMATCH,
        TEST_VFS_BIOS_SEEK_FAILURE,
        TEST_VFS_BIOS_READ_FAILURE,
        TEST_VFS_BIOS_CLOSE_FAILURE
    };
    const char *const candidate_fault_labels[] = {
        "oversized system firmware is rejected without trying the parent",
        "unreadable system firmware never falls through to the parent",
        "system firmware size mismatch never falls through to the parent",
        "system firmware seek failure never falls through to the parent",
        "system firmware short read never falls through to the parent",
        "system firmware close failure never falls through to the parent"
    };
    for (size_t index = 0u;
         index < sizeof(candidate_faults) / sizeof(candidate_faults[0]); ++index) {
        test_vfs_current_fault = candidate_faults[index];
        const size_t expected_system_opens =
            candidate_faults[index] == TEST_VFS_SYSTEM_STAT_OVERSIZED ? 0u : 1u;
        (void)load_zip_candidate_case(candidate_fault_labels[index], false,
                                      expected_system_opens, 0u);
    }
    test_vfs_current_fault = TEST_VFS_GAME_OPEN_FAILURE;
    (void)load_zip_candidate_case(
        "a selected ZIP read failure stops before any BIOS lookup", false, 0u, 0u);
    test_vfs_current_fault = TEST_VFS_NO_FAULT;

    static const char local_directory[] = "./glueyneo-08-03-local";
    static const char local_zip_path[] = "./glueyneo-08-03-local/msx.zip";
    static const char local_mvs_path[] = "./glueyneo-08-03-local/legacy.gnmv";
    const bool local_directory_ready = prepare_local_fixture_directory();
    CHECK(local_directory_ready,
          "local fullpath fixtures use a test-owned ignored directory");
    if (local_directory_ready) {
        const bool local_archives_written =
            write_local_fixture(local_zip_path, test_game_zip,
                                test_game_zip_size) &&
            write_local_fixture("./glueyneo-08-03-local/neogeo.zip",
                                valid_parent_bios, valid_parent_bios_size);
        CHECK(local_archives_written,
              "selected ZIP and complete BIOS are written for local fallback");

        test_vfs_available = true;
        test_vfs_version = 2u;
        test_content_override_available = false;
        test_game_info_ext_available = false;
        test_system_directory_available = true;
        test_system_directory = local_directory;
        test_content_path = local_zip_path;
        test_game_info_ext.full_path = test_content_path;
        test_game_info_ext.ext = "zip";
        retro_set_environment(environment_callback);
        retro_init();
        reset_fake_vfs_counts();
        const struct retro_game_info local_zip = {
            local_zip_path, (const void *)(uintptr_t)1u, SIZE_MAX, NULL};
        const bool local_zip_loaded = local_archives_written &&
            retro_load_game(&local_zip);
        CHECK(local_zip_loaded,
              "VFS below version 3 falls back to bounded local ZIP reads");
        CHECK(test_vfs_game_opens == 0u &&
                  test_vfs_system_bios_opens == 0u &&
                  test_vfs_parent_bios_opens == 0u,
              "lower-version VFS is not used for archive reads");
        if (local_zip_loaded) {
            CHECK(retro_serialize_size() > 0u,
                  "local ZIP fallback reaches native MVS admission");
            retro_unload_game();
        }

        const size_t save_guest_size = public_save_guest_size();
        uint8_t *save_guest = (uint8_t *)malloc(save_guest_size);
        const bool save_guest_ready = save_guest != NULL &&
            public_save_guest_build(save_guest, save_guest_size) &&
            write_local_fixture(local_mvs_path, save_guest, save_guest_size);
        CHECK(save_guest_ready,
              "public synthetic GNMV fixture is available for fullpath tests");
        free(save_guest);
        if (save_guest_ready) {
            test_content_path = local_mvs_path;
            test_game_info_ext.full_path = test_content_path;
            test_game_info_ext.ext = "gnmv";
            const struct retro_game_info local_mvs = {
                local_mvs_path, (const void *)(uintptr_t)1u, SIZE_MAX, NULL};
            const bool local_mvs_loaded = retro_load_game(&local_mvs);
            CHECK(local_mvs_loaded,
                  "unsupported overrides and game-info use bounded GNMV fullpath");
            if (local_mvs_loaded) {
                CHECK(retro_serialize_size() > 0u,
                      "GNMV fullpath fallback reaches native MVS admission");
                retro_unload_game();
            }
        }
        retro_deinit();
        remove_local_fixture_directory();
    }
    test_vfs_available = true;
    test_vfs_version = 3u;
    test_content_override_available = true;
    test_game_info_ext_available = true;
    test_system_directory_available = true;
    test_system_directory = "system";
    test_content_path = "games/msx.zip";
    test_game_info_ext.full_path = test_content_path;
    test_game_info_ext.ext = "zip";
    test_system_bios_zip = valid_system_bios;
    test_system_bios_zip_size = valid_system_bios_size;
    test_parent_bios_zip = valid_parent_bios;
    test_parent_bios_zip_size = valid_parent_bios_size;
    test_vfs_current_fault = TEST_VFS_NO_FAULT;
    sound_mode = true;
    check_load_error_messages_and_recovery();
    CHECK(progress_sentinels_match(),
          "failed firmware/archive loads and valid retries leave SRAM, state, and input files unchanged");
    remove_progress_sentinels();

    retro_deinit();
    free(test_game_zip);
    free(test_system_bios_zip);
    test_game_zip = NULL;
    test_system_bios_zip = NULL;
    test_parent_bios_zip = NULL;
    return failures == 0u ? 0 : 1;
}

static bool make_mvs_without_audio_bios(const uint8_t *input_content,
                                        size_t content_size,
                                        uint8_t **out_content,
                                        size_t *out_content_size) {
    if (out_content != NULL) *out_content = NULL;
    if (out_content_size != NULL) *out_content_size = 0u;
    if (input_content == NULL || out_content == NULL || out_content_size == NULL ||
        content_size < 16u || memcmp(input_content, "GNMV", 4u) != 0 ||
        sound_read_u32_be(input_content + 4u) != GN_MVS_MANIFEST_VERSION_ZOOM ||
        sound_read_u32_be(input_content + 8u) != GN_MVS_PROFILE_MSX ||
        sound_read_u32_be(input_content + 12u) != GN_MVS_V3_MAX_REGIONS)
        return false;

    size_t cursor = 16u;
    size_t audio_descriptor = 0u;
    size_t audio_extent = 0u;
    bool found_audio_bios = false;
    bool found_y_zoom = false;
    for (size_t index = 0u; index < GN_MVS_V3_MAX_REGIONS; ++index) {
        if (cursor > content_size || content_size - cursor < 12u)
            return false;
        const size_t descriptor = cursor;
        const uint32_t role = sound_read_u32_be(input_content + cursor);
        const uint32_t extent = sound_read_u32_be(input_content + cursor + 8u);
        cursor += 12u;
        if (extent == 0u || (size_t)extent > content_size - cursor)
            return false;
        if (role == (uint32_t)GN_MVS_REGION_AUDIO_BIOS) {
            audio_descriptor = descriptor;
            audio_extent = (size_t)extent;
            found_audio_bios = true;
        }
        if (role == (uint32_t)GN_MVS_REGION_Y_ZOOM) found_y_zoom = true;
        cursor += (size_t)extent;
    }
    if (cursor != content_size || !found_audio_bios || !found_y_zoom ||
        audio_descriptor == 0u ||
        audio_extent > SIZE_MAX - audio_descriptor - 12u ||
        audio_descriptor + 12u + audio_extent > content_size)
        return false;

    const size_t after_audio = audio_descriptor + 12u + audio_extent;
    const size_t removed_size = 12u + audio_extent;
    const size_t variant_size = content_size - removed_size;
    uint8_t *variant = (uint8_t *)malloc(variant_size);
    if (variant == NULL) return false;
    memcpy(variant, input_content, audio_descriptor);
    memcpy(variant + audio_descriptor, input_content + after_audio,
           content_size - after_audio);
    variant[12] = 0u;
    variant[13] = 0u;
    variant[14] = 0u;
    variant[15] = (uint8_t)(GN_MVS_V3_MAX_REGIONS - 1u);
    *out_content = variant;
    *out_content_size = variant_size;
    return true;
}

static bool create_native_mvs_reference(void) {
    if (sound_content == NULL || sound_content_size < 16u ||
        memcmp(sound_content, "GNMV", 4u) != 0 ||
        sound_read_u32_be(sound_content + 4u) != GN_MVS_MANIFEST_VERSION_ZOOM ||
        sound_read_u32_be(sound_content + 8u) != GN_MVS_PROFILE_MSX ||
        sound_read_u32_be(sound_content + 12u) != GN_MVS_V3_MAX_REGIONS)
        return false;
    gn_mvs_manifest_v3 manifest;
    memset(&manifest, 0, sizeof(manifest));
    manifest.version = GN_MVS_MANIFEST_VERSION_ZOOM;
    manifest.profile = GN_MVS_PROFILE_MSX;
    manifest.region_count = GN_MVS_V3_MAX_REGIONS;
    size_t cursor = 16u;
    for (size_t index = 0u; index < manifest.region_count; ++index) {
        if (cursor > sound_content_size || sound_content_size - cursor < 12u)
            return false;
        const uint32_t role = sound_read_u32_be(sound_content + cursor);
        const uint32_t reserved = sound_read_u32_be(sound_content + cursor + 4u);
        const uint32_t extent = sound_read_u32_be(sound_content + cursor + 8u);
        cursor += 12u;
        if (reserved != 0u || extent == 0u ||
            (size_t)extent > sound_content_size - cursor) return false;
        manifest.regions[index] = (gn_mvs_region){
            (gn_mvs_region_role)role, sound_content + cursor, (size_t)extent,
            (size_t)extent, GN_MVS_LAYOUT_LINEAR};
        cursor += (size_t)extent;
    }
    if (cursor != sound_content_size || gn_create(&native_reference) != GN_STATUS_OK)
        return false;
    if (gn_load_mvs_v3(native_reference, &manifest) != GN_STATUS_OK) {
        gn_destroy(native_reference);
        native_reference = NULL;
        return false;
    }
    return true;
}

static bool load_mvs_callback_fixture(const char *path) {
    if (!read_sound_content(path)) return false;
    sound_mode = true;
    sound_batch_return_mode = SOUND_BATCH_FULL;
    poll_calls = 0u;
    video_calls = 0u;
    audio_calls = 0u;
    audio_batch_calls = 0u;
    observed_audio_frames = 0u;
    sound_buttons = 0u;
    sound_p2_buttons = 0u;
    p2_input_queries = 0u;
    right_state = 0u;
    retro_set_environment(environment_callback);
    retro_set_video_refresh(video_callback);
    retro_set_audio_sample(audio_callback);
    retro_set_audio_sample_batch(audio_batch_callback);
    retro_set_input_poll(input_poll_callback);
    retro_set_input_state(input_state_callback);
    retro_init();
    struct retro_game_info game = {
        NULL, sound_content, sound_content_size, NULL};
    return retro_load_game(&game);
}

static bool mvs_state_memory(const uint8_t *bytes, size_t length,
                             const uint8_t **out_work_ram,
                             const uint8_t **out_save_ram) {
    if (out_work_ram != NULL) *out_work_ram = NULL;
    if (out_save_ram != NULL) *out_save_ram = NULL;
    if (bytes == NULL || out_work_ram == NULL || out_save_ram == NULL ||
        length < MVS_STATE_HEADER_BYTES || memcmp(bytes, "GNST", 4u) != 0 ||
        sound_read_u32_be(bytes + 8u) != MVS_STATE_HEADER_BYTES ||
        sound_read_u32_be(bytes + 12u) != length ||
        sound_read_u32_be(bytes + 24u) != GN_MVS_PROFILE_MSX ||
        sound_read_u32_be(bytes + 64u) != 5u) return false;
    size_t cursor = MVS_STATE_HEADER_BYTES;
    for (uint32_t section = 1u; section <= 5u; ++section) {
        if (cursor > length || length - cursor < 8u) return false;
        const uint32_t id = sound_read_u32_be(bytes + cursor);
        const size_t payload_size = (size_t)sound_read_u32_be(bytes + cursor + 4u);
        cursor += 8u;
        if (id != section || payload_size > length - cursor) return false;
        if (id == MVS_STATE_MEMORY_SECTION) {
            if (payload_size < MVS_WORK_RAM_BYTES + MVS_SAVE_RAM_BYTES)
                return false;
            *out_work_ram = bytes + cursor;
            *out_save_ram = bytes + cursor + MVS_WORK_RAM_BYTES;
            return true;
        }
        cursor += payload_size;
    }
    return false;
}

static uint8_t *capture_adapter_state(size_t expected_size,
                                      const char *label) {
    const size_t size = retro_serialize_size();
    CHECK(size > 0u && size == expected_size, label);
    if (size == 0u || size != expected_size) return NULL;
    uint8_t *state = (uint8_t *)malloc(size);
    CHECK(state != NULL, "adapter state buffer allocation succeeds");
    if (state == NULL) return NULL;
    if (!retro_serialize(state, size)) {
        CHECK(false, "adapter captures exact native GNST bytes");
        free(state);
        return NULL;
    }
    CHECK(true, "adapter captures exact native GNST bytes");
    return state;
}

static uint8_t *capture_native_state(gn_instance *owner, size_t expected_size,
                                    const char *label) {
    size_t size = 0u;
    const gn_status capacity_status = gn_state_capacity_v1(owner, &size);
    CHECK(capacity_status == GN_STATUS_OK && size == expected_size, label);
    if (capacity_status != GN_STATUS_OK || size == 0u ||
        size != expected_size) return NULL;
    uint8_t *state = (uint8_t *)malloc(size);
    CHECK(state != NULL, "native witness state buffer allocation succeeds");
    if (state == NULL) return NULL;
    size_t written = 0u;
    const gn_status capture_status = gn_state_capture_v1(
        owner, state, size, &written, NULL, 0u);
    if (capture_status != GN_STATUS_OK || written != size) {
        CHECK(false, "native witness captures its exact state");
        free(state);
        return NULL;
    }
    CHECK(true, "native witness captures its exact state");
    return state;
}

static void compare_state_bytes(const uint8_t *adapter_state,
                                const uint8_t *native_state, size_t size,
                                const char *label) {
    CHECK(adapter_state != NULL && native_state != NULL && size > 0u &&
              memcmp(adapter_state, native_state, size) == 0,
          label);
}

static void check_mvs_callback_boundaries(size_t capacity,
                                          const uint8_t *initial_state) {
    enum { CANARY_BYTES = 16 };
    CHECK(capacity > 0u && initial_state != NULL,
          "boundary checks receive a loaded MVS state and exact baseline");
    if (capacity == 0u || initial_state == NULL ||
        capacity > SIZE_MAX - CANARY_BYTES) return;

    uint8_t *short_buffer = (uint8_t *)malloc(capacity);
    uint8_t *exact_buffer = (uint8_t *)malloc(capacity);
    uint8_t *large_buffer = (uint8_t *)malloc(capacity + CANARY_BYTES);
    CHECK(short_buffer != NULL && exact_buffer != NULL && large_buffer != NULL,
          "callback boundary buffers allocate within the content bound");
    if (short_buffer == NULL || exact_buffer == NULL || large_buffer == NULL) {
        free(short_buffer);
        free(exact_buffer);
        free(large_buffer);
        return;
    }

    const unsigned polls_before = poll_calls;
    const unsigned videos_before = video_calls;
    const unsigned samples_before = audio_calls;
    const unsigned batches_before = audio_batch_calls;
    void *const retained_save_ram =
        retro_get_memory_data(RETRO_MEMORY_SAVE_RAM);
    const size_t retained_save_ram_size =
        retro_get_memory_size(RETRO_MEMORY_SAVE_RAM);
    memset(short_buffer, 0x5au, capacity);
    memset(exact_buffer, 0x6bu, capacity);
    memset(large_buffer, 0xa5u, capacity + CANARY_BYTES);

    CHECK(!retro_serialize(NULL, capacity),
          "capture rejects a null destination at the exact size");
    CHECK(!retro_serialize(short_buffer, 0u),
          "capture rejects a nonnull zero-size destination");
    CHECK(!retro_serialize(short_buffer, capacity - 1u),
          "capture rejects a destination one byte below exact capacity");
    bool short_buffer_untouched = true;
    for (size_t index = 0u; index < capacity; ++index)
        if (short_buffer[index] != 0x5au) short_buffer_untouched = false;
    CHECK(short_buffer_untouched,
          "rejected short captures leave the entire destination untouched");

    CHECK(retro_serialize(exact_buffer, capacity),
          "capture accepts the exact loaded GNST capacity");
    CHECK(retro_serialize(large_buffer, capacity + CANARY_BYTES),
          "capture accepts a larger frontend buffer");
    CHECK(memcmp(exact_buffer, initial_state, capacity) == 0 &&
              memcmp(large_buffer, initial_state, capacity) == 0,
          "exact and oversized captures contain identical loaded GNST bytes");
    bool suffix_untouched = true;
    for (size_t index = capacity; index < capacity + CANARY_BYTES; ++index)
        if (large_buffer[index] != 0xa5u) suffix_untouched = false;
    CHECK(suffix_untouched,
          "oversized capture leaves every byte beyond logical state untouched");

    CHECK(!retro_unserialize(NULL, capacity),
          "restore rejects a null source with exact logical length");
    CHECK(!retro_unserialize(initial_state, 0u),
          "restore rejects zero logical length");
    CHECK(!retro_unserialize(initial_state, capacity - 1u),
          "restore rejects a truncated logical input");
    CHECK(!retro_unserialize(large_buffer, capacity + CANARY_BYTES),
          "restore rejects a valid state with trailing bytes");
    CHECK(retro_serialize_size() == capacity,
          "loaded state size stays fixed after rejected boundary calls");
    CHECK(retro_get_memory_data(RETRO_MEMORY_SAVE_RAM) == retained_save_ram &&
              retro_get_memory_size(RETRO_MEMORY_SAVE_RAM) ==
                  retained_save_ram_size,
          "rejected restores retain the original SAVE_RAM view");

    uint8_t *after_rejections = (uint8_t *)malloc(capacity);
    CHECK(after_rejections != NULL,
          "post-rejection GNST comparison buffer allocates");
    if (after_rejections != NULL) {
        CHECK(retro_serialize(after_rejections, capacity),
              "state remains capturable after rejected boundary calls");
        CHECK(memcmp(after_rejections, initial_state, capacity) == 0,
              "rejected callback operations preserve guest counters and cycles");
    }

    CHECK(retro_unserialize(initial_state, capacity),
          "restore accepts the exact loaded GNST length");
    CHECK(retro_serialize_size() == capacity,
          "loaded state size stays fixed after exact restore");
    CHECK(retro_get_memory_data(RETRO_MEMORY_SAVE_RAM) == retained_save_ram &&
              retro_get_memory_size(RETRO_MEMORY_SAVE_RAM) ==
                  retained_save_ram_size,
          "successful exact restore retains the original SAVE_RAM view");
    if (after_rejections != NULL) {
        CHECK(retro_serialize(after_rejections, capacity),
              "state remains capturable after exact restore");
        CHECK(memcmp(after_rejections, initial_state, capacity) == 0,
              "repeated exact capture and restore are byte-identical");
    }
    CHECK(poll_calls == polls_before && video_calls == videos_before &&
              audio_calls == samples_before &&
              audio_batch_calls == batches_before,
          "capture and restore invoke no input, video, or audio callbacks");

    free(short_buffer);
    free(exact_buffer);
    free(large_buffer);
    free(after_rejections);
}

static const size_t save_guest_offsets[6] = {
    0u, 1u, 0x1234u, 0x1235u, 0xfffeu, 0xffffu};
static const uint8_t save_guest_a[6] = {
    0x12u, 0x34u, 0x56u, 0x78u, 0x9au, 0xbcu};
static const uint8_t save_guest_b[6] = {
    0xa1u, 0xb2u, 0xc3u, 0xd4u, 0xe5u, 0xf6u};

static void check_sram_values(const uint8_t *save_ram,
                             const uint8_t values[6], const char *prefix) {
    CHECK(save_ram != NULL, "MVS state exposes parsed SRAM bytes");
    if (save_ram == NULL) return;
    for (size_t index = 0u; index < 6u; ++index) {
        const bool matches = save_ram[save_guest_offsets[index]] == values[index];
        if (tap_output) {
            ++tap_assertions;
            fprintf(stdout, "%s %u - %s SRAM byte %zu\n",
                    matches ? "ok" : "not ok", tap_assertions, prefix, index);
        } else if (!matches) {
            fprintf(stderr, "FAIL: %s SRAM byte %zu\n", prefix, index);
        }
        if (!matches) ++failures;
    }
}

static void check_guest_read_values(const uint8_t *work_ram,
                                   const uint8_t *save_ram,
                                   const uint8_t *expected_save_ram,
                                   const char *prefix) {
    CHECK(work_ram != NULL && save_ram != NULL && expected_save_ram != NULL,
          "MVS GNST exposes work RAM and backup RAM payloads");
    if (work_ram == NULL || save_ram == NULL || expected_save_ram == NULL) return;
    for (size_t index = 0u; index < 6u; ++index) {
        const bool matches =
            work_ram[index] == expected_save_ram[save_guest_offsets[index]] &&
            save_ram[save_guest_offsets[index]] ==
                expected_save_ram[save_guest_offsets[index]];
        if (tap_output) {
            ++tap_assertions;
            fprintf(stdout, "%s %u - %s guest-read byte %zu\n",
                    matches ? "ok" : "not ok", tap_assertions, prefix, index);
        } else if (!matches) {
            fprintf(stderr, "FAIL: %s guest-read byte %zu\n", prefix, index);
        }
        if (!matches) ++failures;
    }
}

static bool run_mvs_adapter_and_witness(gn_instance *witness,
                                       uint32_t input_mask,
                                       const char *label) {
    const unsigned old_polls = poll_calls;
    const unsigned old_videos = video_calls;
    const unsigned old_batches = audio_batch_calls;
    const unsigned old_samples = audio_calls;
    sound_buttons = 0u;
    if ((input_mask & GN_MVS_INPUT_P1_A) != 0u)
        sound_buttons |= (uint16_t)(UINT16_C(1) << RETRO_DEVICE_ID_JOYPAD_B);
    if ((input_mask & GN_MVS_INPUT_P1_B) != 0u)
        sound_buttons |= (uint16_t)(UINT16_C(1) << RETRO_DEVICE_ID_JOYPAD_A);
    right_state = (input_mask & GN_MVS_INPUT_P1_RIGHT) != 0u ? 1u : 0u;
    callback_frame_valid = false;
    observed_audio_frames = 0u;
    memset(observed_audio, 0, sizeof(observed_audio));
    retro_run();
    CHECK(poll_calls == old_polls + 1u,
          "one MVS input poll occurs for each retro_run");
    CHECK(video_calls == old_videos + 1u && callback_frame_valid,
          "one valid raw MVS frame is submitted for each retro_run");

    const gn_mvs_frame_request_v1 request = {
        GN_MVS_FRAME_REQUEST_V1_VERSION, input_mask, GN_PIXEL_XRGB8888,
        FRAME_WIDTH, FRAME_HEIGHT, FRAME_PITCH,
        (uint8_t *)native_sound_pixels, FRAME_BYTES, native_sound_audio,
        SOUND_AUDIO_CAPACITY};
    gn_mvs_frame_result_v1 result;
    memset(&result, 0, sizeof(result));
    const gn_status status = gn_mvs_advance_frame_v1(
        witness, &request, sizeof(request), &result, sizeof(result));
    CHECK(status == GN_STATUS_OK, "independent native witness advances one frame");
    if (status != GN_STATUS_OK) return false;
    last_witness_elapsed_cycles = result.elapsed_cycles;
    last_witness_audio_frames = result.audio_frames_delivered;
    CHECK(result.reason == GN_RUN_BUDGET && result.elapsed_cycles > 0u,
          "native witness reaches the requested frame budget with guest cycles");
    CHECK(result.audio_frames_generated == result.audio_frames_delivered,
          "native witness delivers its complete exact core PCM block");
    const unsigned expected_batches = result.audio_frames_delivered > 0u ? 1u : 0u;
    CHECK(audio_batch_calls == old_batches + expected_batches,
          "libretro submits exactly the native PCM block");
    CHECK(audio_calls == old_samples,
          "MVS PCM uses the registered batch callback only");
    CHECK(observed_audio_frames == result.audio_frames_delivered,
          "raw PCM callback count matches the independent native witness");
    if (callback_frame_valid) {
        CHECK(memcmp(observed_pixels, native_sound_pixels, FRAME_BYTES) == 0,
              label);
    }
    if (observed_audio_frames == result.audio_frames_delivered &&
        observed_audio_frames > 0u) {
        CHECK(memcmp(observed_audio, native_sound_audio,
                     observed_audio_frames * 2u * sizeof(int16_t)) == 0,
              "exact submitted PCM matches the independent native witness");
    }
    return result.reason == GN_RUN_BUDGET;
}

static int finish_mvs_tap(void) {
    printf("1..%u\n", tap_assertions);
    printf("# assertions: %u; failures: %u\n", tap_assertions, failures);
    return failures == 0u ? 0 : 1;
}

static int run_mvs_state_contract(const char *path) {
    tap_output = true;
    sound_mode = true;
    (void)puts("TAP version 13");
    CHECK(load_mvs_callback_fixture(path),
          "original MVS save guest loads through libretro");
    CHECK(create_native_mvs_reference(),
          "separately loaded native MVS witness accepts the same fixture");
    const size_t capacity = retro_serialize_size();
    CHECK(capacity > 0u,
          "MVS state capacity is positive before the first guest run");
    size_t native_capacity = 0u;
    const gn_status capacity_status =
        gn_state_capacity_v1(native_reference, &native_capacity);
    CHECK(capacity_status == GN_STATUS_OK && native_capacity == capacity,
          "libretro reports the exact loaded native GNST capacity");
    void *const retained_save_ram = retro_get_memory_data(RETRO_MEMORY_SAVE_RAM);
    const size_t retained_save_ram_size =
        retro_get_memory_size(RETRO_MEMORY_SAVE_RAM);
    CHECK(retained_save_ram != NULL && retained_save_ram_size == MVS_SAVE_RAM_BYTES,
          "loaded MVS SAVE_RAM exposes its retained 65,536-byte allocation");

    uint8_t *initial_adapter = capture_adapter_state(
        capacity, "initial loaded state has its cached capacity");
    uint8_t *initial_native = capture_native_state(
        native_reference, capacity, "initial native capacity matches libretro");
    compare_state_bytes(initial_adapter, initial_native, capacity,
                        "load-bound GNST capture matches an independent native witness");
    check_mvs_callback_boundaries(capacity, initial_adapter);
    free(initial_adapter);
    free(initial_native);

    CHECK(run_mvs_adapter_and_witness(native_reference, GN_MVS_INPUT_P1_A,
                                      "guest A continuation has identical raw video"),
          "original save guest executes its SRAM-A path");
    CHECK(retro_serialize_size() == capacity,
          "loaded state size stays fixed after the first guest run");
    uint8_t *state_a = capture_adapter_state(
        capacity, "state A capture succeeds with the content-bound size");
    uint8_t *native_a = capture_native_state(
        native_reference, capacity, "native state A capture keeps exact capacity");
    compare_state_bytes(state_a, native_a, capacity,
                        "guest-written SRAM-A state matches native capture");
    const uint8_t *work_ram = NULL;
    const uint8_t *state_save_ram = NULL;
    CHECK(mvs_state_memory(state_a, capacity, &work_ram, &state_save_ram),
          "state A has the bounded MVS memory section");
    check_sram_values(state_save_ram, save_guest_a,
                      "guest A writes the original expected values");

    retro_reset();
    const gn_status reset_status = gn_reset(native_reference);
    CHECK(reset_status == GN_STATUS_OK, "native witness resets with libretro");
    CHECK(retro_serialize_size() == capacity,
          "loaded state capacity remains fixed through reset");
    CHECK(retro_get_memory_data(RETRO_MEMORY_SAVE_RAM) == retained_save_ram &&
              retro_get_memory_size(RETRO_MEMORY_SAVE_RAM) == retained_save_ram_size,
          "retained SRAM pointer and extent remain fixed through reset");
    CHECK(run_mvs_adapter_and_witness(native_reference, GN_MVS_INPUT_P1_B,
                                      "guest B continuation has identical raw video"),
          "original save guest executes its SRAM-B path after reset");
    uint8_t *state_b = capture_adapter_state(
        capacity, "state B capture succeeds with unchanged capacity");
    const uint8_t *work_b = NULL;
    const uint8_t *save_b = NULL;
    CHECK(mvs_state_memory(state_b, capacity, &work_b, &save_b),
          "state B has the bounded MVS memory section");
    check_sram_values(save_b, save_guest_b,
                      "guest B replaces the six known SRAM values");

    const bool adapter_restored = state_a != NULL &&
        retro_unserialize(state_a, capacity);
    CHECK(adapter_restored,
          "direct native GNST restore reinstates historical SRAM-A state");
    const gn_status witness_restore = state_a == NULL
        ? GN_STATUS_INVALID_ARGUMENT
        : gn_state_restore_v1(native_reference, state_a, capacity, NULL, 0u);
    CHECK(witness_restore == GN_STATUS_OK,
          "native witness restores the exact adapter-captured GNST payload");
    CHECK(retro_serialize_size() == capacity,
          "loaded state capacity remains fixed through restore");
    CHECK(retro_get_memory_data(RETRO_MEMORY_SAVE_RAM) == retained_save_ram &&
              retro_get_memory_size(RETRO_MEMORY_SAVE_RAM) == retained_save_ram_size,
          "successful restore preserves the retained SRAM pointer and extent");
    if (retained_save_ram != NULL) {
        for (size_t index = 0u; index < 6u; ++index) {
            const bool matches =
                ((const uint8_t *)retained_save_ram)[save_guest_offsets[index]] ==
                    save_guest_a[index];
            if (tap_output) {
                ++tap_assertions;
                fprintf(stdout, "%s %u - restore restores SRAM-A byte %zu\n",
                        matches ? "ok" : "not ok", tap_assertions, index);
            } else if (!matches) {
                fprintf(stderr, "FAIL: restore restores SRAM-A byte %zu\n", index);
            }
            if (!matches) ++failures;
        }
    }
    CHECK(run_mvs_adapter_and_witness(native_reference, 0u,
                                      "restored continuation has identical raw video"),
          "restored adapter and fresh native state continue at the same guest boundary");
    uint8_t *continued_adapter = capture_adapter_state(
        capacity, "post-restore state capture keeps the loaded size");
    uint8_t *continued_native = capture_native_state(
        native_reference, capacity, "post-restore native witness keeps the loaded size");
    compare_state_bytes(continued_adapter, continued_native, capacity,
                        "restored guest effects and deterministic cycles match the native witness");
    const bool repeated_adapter_restore = state_a != NULL &&
        retro_unserialize(state_a, capacity);
    CHECK(repeated_adapter_restore,
          "a repeated restore accepts the same exact historical state");
    const gn_status repeated_native_restore = state_a == NULL
        ? GN_STATUS_INVALID_ARGUMENT
        : gn_state_restore_v1(native_reference, state_a, capacity, NULL, 0u);
    CHECK(repeated_native_restore == GN_STATUS_OK,
          "native witness replays the exact state for repeated continuation");
    CHECK(retro_serialize_size() == capacity,
          "loaded state size stays fixed after repeated restore");
    CHECK(run_mvs_adapter_and_witness(native_reference, 0u,
                                      "replayed continuation has identical raw video"),
          "repeated restore reproduces future guest, video, PCM, and cycles");
    uint8_t *repeated_adapter = capture_adapter_state(
        capacity, "repeated continuation keeps the exact loaded capacity");
    uint8_t *repeated_native = capture_native_state(
        native_reference, capacity,
        "replayed native witness keeps the exact loaded capacity");
    compare_state_bytes(repeated_adapter, repeated_native, capacity,
                        "repeated restore matches future guest state and cycles");

    free(state_a);
    free(native_a);
    free(state_b);
    free(continued_adapter);
    free(continued_native);
    free(repeated_adapter);
    free(repeated_native);
    retro_unload_game();
    gn_destroy(native_reference);
    native_reference = NULL;
    CHECK(retro_serialize_size() == 0u,
          "state capacity clears when the loaded MVS content unloads");
    retro_deinit();
    free(sound_content);
    sound_content = NULL;
    sound_content_size = 0u;
    return finish_mvs_tap();
}

static int run_mvs_save_ram_contract(const char *path) {
    tap_output = true;
    sound_mode = true;
    (void)puts("TAP version 13");
    CHECK(load_mvs_callback_fixture(path),
          "original MVS save guest loads for external SRAM copy capture");
    const size_t capacity = retro_serialize_size();
    CHECK(capacity > 0u,
          "MVS state capacity is available before the first guest call");
    uint8_t *const retained_save_ram =
        (uint8_t *)retro_get_memory_data(RETRO_MEMORY_SAVE_RAM);
    const size_t retained_save_ram_size =
        retro_get_memory_size(RETRO_MEMORY_SAVE_RAM);
    CHECK(retained_save_ram != NULL &&
              retained_save_ram_size == MVS_SAVE_RAM_BYTES,
          "SAVE_RAM exposes exactly the retained 65,536-byte MVS allocation");
    CHECK(retro_get_memory_data(RETRO_MEMORY_SYSTEM_RAM) == NULL &&
              retro_get_memory_size(RETRO_MEMORY_SYSTEM_RAM) == 0u,
          "unsupported system RAM ID remains unavailable");
    CHECK(retro_get_memory_data(RETRO_MEMORY_RTC) == NULL &&
              retro_get_memory_size(RETRO_MEMORY_RTC) == 0u,
          "unsupported RTC ID remains unavailable");
    CHECK(retro_get_memory_data(RETRO_MEMORY_VIDEO_RAM) == NULL &&
              retro_get_memory_size(RETRO_MEMORY_VIDEO_RAM) == 0u,
          "unsupported video RAM ID remains unavailable");

    uint8_t *pattern_p = (uint8_t *)malloc(MVS_SAVE_RAM_BYTES);
    uint8_t *pattern_q = (uint8_t *)malloc(MVS_SAVE_RAM_BYTES);
    CHECK(pattern_p != NULL && pattern_q != NULL,
          "external P/Q patterns allocate within the fixed SRAM bound");
    if (pattern_p != NULL && pattern_q != NULL) {
        for (size_t index = 0u; index < MVS_SAVE_RAM_BYTES; ++index) {
            pattern_p[index] = (uint8_t)(index * 37u + 0x2du);
            pattern_q[index] = (uint8_t)(pattern_p[index] ^ UINT8_C(0xa5));
        }
        if (retained_save_ram != NULL &&
            retained_save_ram_size == MVS_SAVE_RAM_BYTES) {
            memcpy(retained_save_ram, pattern_p, MVS_SAVE_RAM_BYTES);
            CHECK(memcmp(retained_save_ram, pattern_p, MVS_SAVE_RAM_BYTES) == 0,
                  "external P copy reaches the retained frontend pointer");
        }
    }

    uint8_t *captured_p = capture_adapter_state(
        capacity, "external P snapshot captures before any guest call");
    const uint8_t *initial_work = NULL;
    const uint8_t *initial_save = NULL;
    CHECK(mvs_state_memory(captured_p, capacity, &initial_work, &initial_save),
          "external P snapshot contains the loaded MVS memory section");
    CHECK(initial_save != NULL && pattern_p != NULL &&
              memcmp(initial_save, pattern_p, MVS_SAVE_RAM_BYTES) == 0,
          "external P bytes are included in GNST before guest execution");

    CHECK(create_native_mvs_reference(),
          "fresh independently loaded native witness accepts the save guest");
    const gn_status witness_restore = captured_p == NULL
        ? GN_STATUS_INVALID_ARGUMENT
        : gn_state_restore_v1(native_reference, captured_p, capacity, NULL, 0u);
    CHECK(witness_restore == GN_STATUS_OK,
          "fresh native witness restores the exact external-P capture");
    if (retained_save_ram != NULL && pattern_q != NULL &&
        retained_save_ram_size == MVS_SAVE_RAM_BYTES) {
        memcpy(retained_save_ram, pattern_q, MVS_SAVE_RAM_BYTES);
        CHECK(memcmp(retained_save_ram, pattern_q, MVS_SAVE_RAM_BYTES) == 0,
              "external Q copy is established before adapter restore");
    }
    const bool restored_p = captured_p != NULL &&
        retro_unserialize(captured_p, capacity);
    CHECK(restored_p,
          "adapter restores captured P through the native GNST API");
    CHECK(retro_get_memory_data(RETRO_MEMORY_SAVE_RAM) == retained_save_ram &&
              retro_get_memory_size(RETRO_MEMORY_SAVE_RAM) == retained_save_ram_size,
          "P/Q restore preserves the original SAVE_RAM pointer and extent");
    CHECK(retained_save_ram != NULL && pattern_p != NULL &&
              memcmp(retained_save_ram, pattern_p, MVS_SAVE_RAM_BYTES) == 0,
          "restored original pointer exposes captured P instead of Q");
    if (retained_save_ram != NULL && pattern_p != NULL &&
        retained_save_ram_size == MVS_SAVE_RAM_BYTES) {
        memcpy(retained_save_ram, pattern_p, MVS_SAVE_RAM_BYTES);
        memcpy(retained_save_ram, pattern_p, MVS_SAVE_RAM_BYTES);
    }
    CHECK(retained_save_ram != NULL && pattern_p != NULL &&
              memcmp(retained_save_ram, pattern_p, MVS_SAVE_RAM_BYTES) == 0,
          "repeated quiescent same-value SRAM copies remain guest-visible");

    CHECK(run_mvs_adapter_and_witness(native_reference, 0u,
                                      "P/Q guest read has identical raw video"),
          "guest reads restored P before either A/B store path");
    uint8_t *after_p_adapter = capture_adapter_state(
        capacity, "post-P-read adapter state remains capturable");
    uint8_t *after_p_native = capture_native_state(
        native_reference, capacity, "post-P-read native state remains capturable");
    compare_state_bytes(after_p_adapter, after_p_native, capacity,
                        "P guest effects and deterministic cycles match a fresh native witness");
    const uint8_t *read_work = NULL;
    const uint8_t *read_save = NULL;
    CHECK(mvs_state_memory(after_p_adapter, capacity, &read_work, &read_save),
          "post-read state retains the MVS work and save memory sections");
    check_guest_read_values(read_work, read_save, pattern_p,
                            "separately counted external P/Q snapshot case");
    CHECK(retained_save_ram != NULL && pattern_p != NULL &&
              memcmp(retained_save_ram, pattern_p, MVS_SAVE_RAM_BYTES) == 0,
          "read-before-write guest continuation leaves the P allocation intact");
    (void)puts("# external SRAM P/Q snapshot capture/restore cases: 1");
    (void)puts("# repeated same-value frontend SRAM copy cases: 1");

    free(pattern_p);
    free(pattern_q);
    free(captured_p);
    free(after_p_adapter);
    free(after_p_native);
    retro_unload_game();
    CHECK(retro_get_memory_data(RETRO_MEMORY_SAVE_RAM) == NULL &&
              retro_get_memory_size(RETRO_MEMORY_SAVE_RAM) == 0u,
          "SAVE_RAM pointer and extent clear after content unload");
    CHECK(retro_serialize_size() == 0u,
          "state capacity clears after SAVE_RAM content unload");
    gn_destroy(native_reference);
    native_reference = NULL;

    uint8_t *replacement_content = NULL;
    size_t replacement_content_size = 0u;
    const bool replacement_built = make_mvs_without_audio_bios(
        sound_content, sound_content_size, &replacement_content,
        &replacement_content_size);
    CHECK(replacement_built && replacement_content_size < sound_content_size,
          "replacement fixture has a smaller admitted seven-region manifest");
    if (replacement_built) {
        const struct retro_game_info replacement = {
            NULL, replacement_content, replacement_content_size, NULL};
        CHECK(retro_load_game(&replacement),
              "different-sized MVS content loads after unload");
        const size_t replacement_capacity = retro_serialize_size();
        CHECK(replacement_capacity > 0u,
              "replacement MVS load establishes a fresh positive state size");
        CHECK(retro_serialize_size() == replacement_capacity,
              "replacement state size remains fixed before its first run");
        CHECK(retro_get_memory_data(RETRO_MEMORY_SAVE_RAM) != NULL &&
                  retro_get_memory_size(RETRO_MEMORY_SAVE_RAM) ==
                      MVS_SAVE_RAM_BYTES,
              "replacement content exposes its own retained SAVE_RAM allocation");
        retro_unload_game();
        CHECK(retro_serialize_size() == 0u &&
                  retro_get_memory_data(RETRO_MEMORY_SAVE_RAM) == NULL &&
                  retro_get_memory_size(RETRO_MEMORY_SAVE_RAM) == 0u,
              "replacement unload clears state size and SAVE_RAM view");
    }
    free(replacement_content);
    retro_deinit();
    free(sound_content);
    sound_content = NULL;
    sound_content_size = 0u;
    return finish_mvs_tap();
}

static void run_sound_delivery_case(bool fire_pressed,
                                    enum sound_batch_return_mode return_mode,
                                    bool use_batch, bool use_sample_callback,
                                    const char *label) {
    const unsigned old_polls = poll_calls;
    const unsigned old_videos = video_calls;
    const unsigned old_batches = audio_batch_calls;
    const unsigned old_samples = audio_calls;
    const size_t old_submitted = sound_total_submitted_frames;
    const size_t old_processed = sound_total_processed_frames;
    const size_t old_discarded = sound_total_discarded_frames;
    const size_t old_unsubmitted = sound_total_unsubmitted_frames;
    right_state = 0u;
    sound_buttons = fire_pressed
        ? (uint16_t)(UINT16_C(1) << RETRO_DEVICE_ID_JOYPAD_B) : 0u;
    sound_batch_return_mode = return_mode;
    last_batch_offered_frames = 0u;
    last_batch_reported_frames = 0u;
    observed_audio_frames = 0u;
    memset(observed_audio, 0, sizeof(observed_audio));
    retro_set_audio_sample(use_sample_callback ? audio_callback : NULL);
    retro_set_audio_sample_batch(use_batch ? audio_batch_callback : NULL);
    callback_frame_valid = false;
    retro_run();

    CHECK(poll_calls == old_polls + 1u,
          "one sound input poll for each callback-consumption case");
    CHECK(video_calls == old_videos + 1u,
          "one video frame for each callback-consumption case");
    CHECK(callback_frame_valid,
          "callback-consumption frame pixels are valid");

    const uint32_t input_mask = fire_pressed ? GN_MVS_INPUT_P1_A : 0u;
    const gn_mvs_frame_request_v1 request = {
        GN_MVS_FRAME_REQUEST_V1_VERSION, input_mask, GN_PIXEL_XRGB8888,
        FRAME_WIDTH, FRAME_HEIGHT, FRAME_PITCH,
        (uint8_t *)native_sound_pixels, FRAME_BYTES, native_sound_audio,
        SOUND_AUDIO_CAPACITY
    };
    gn_mvs_frame_result_v1 result;
    memset(&result, 0, sizeof(result));
    CHECK(gn_mvs_advance_frame_v1(native_reference, &request, sizeof(request),
                                  &result, sizeof(result)) == GN_STATUS_OK,
          "native frame advances once for callback-consumption control");
    CHECK(result.audio_frames_generated == result.audio_frames_delivered,
          "native control captures all generated frames");
    sound_total_generated_frames += result.audio_frames_generated;

    const size_t expected_batches = use_batch ? 1u : 0u;
    CHECK(audio_batch_calls == old_batches + expected_batches,
          "MVS submits each produced block once to the selected batch path");
    const size_t expected_sample_calls = use_batch || !use_sample_callback
        ? 0u : result.audio_frames_delivered;
    CHECK(audio_calls == old_samples + expected_sample_calls,
          "sample fallback runs only when the batch callback is absent");
    CHECK(observed_audio_frames == (use_batch || use_sample_callback
              ? result.audio_frames_delivered : 0u),
          "callback captures the exact submitted frame count");
    if (use_batch) {
        size_t expected_report = result.audio_frames_delivered;
        if (return_mode == SOUND_BATCH_SHORT)
            expected_report /= 2u;
        else if (return_mode == SOUND_BATCH_ZERO)
            expected_report = 0u;
        else if (return_mode == SOUND_BATCH_OVER)
            ++expected_report;
        const size_t expected_processed = expected_report <
                result.audio_frames_delivered
            ? expected_report : result.audio_frames_delivered;
        CHECK(last_batch_offered_frames == result.audio_frames_generated,
              "batch submission equals the native generated block");
        CHECK(last_batch_reported_frames == expected_report,
              "frontend return scenario is applied to the submitted block");
        CHECK(sound_total_processed_frames - old_processed == expected_processed,
              "processed count is bounded by submitted frames");
        CHECK(sound_total_discarded_frames - old_discarded ==
                  result.audio_frames_delivered - expected_processed,
              "only the unprocessed suffix is discarded");
        CHECK(sound_total_submitted_frames - old_submitted ==
                  result.audio_frames_generated,
              "submitted count matches one native output block");
        CHECK(sound_total_unsubmitted_frames == old_unsubmitted,
              "a callback-present block is not classified as unsubmitted");
        CHECK(observed_audio_frames == result.audio_frames_delivered &&
                  memcmp(observed_audio, native_sound_audio,
                         observed_audio_frames * 2u * sizeof(int16_t)) == 0,
              label);
    } else if (use_sample_callback) {
        CHECK(sound_total_processed_frames - old_processed ==
                  result.audio_frames_delivered,
              "void sample callbacks process the full submitted frame");
        CHECK(sound_total_discarded_frames == old_discarded,
              "per-sample fallback has no unprocessed suffix");
        CHECK(sound_total_submitted_frames - old_submitted ==
                  result.audio_frames_generated,
              "per-sample path submits exactly the native block size");
        CHECK(observed_audio_frames == result.audio_frames_delivered &&
                  memcmp(observed_audio, native_sound_audio,
                         observed_audio_frames * 2u * sizeof(int16_t)) == 0,
              label);
    } else {
        sound_total_unsubmitted_frames += result.audio_frames_generated;
        CHECK(sound_total_unsubmitted_frames - old_unsubmitted ==
                  result.audio_frames_generated,
              "missing callbacks discard this bounded block after execution");
    }
    CHECK(memcmp(observed_pixels, native_sound_pixels, FRAME_BYTES) == 0,
          "callback outcome does not change guest frame time or video");
}

static int run_sound_contract(const char *path) {
    sound_mode = true;
    sound_batch_return_mode = SOUND_BATCH_FULL;
    sound_total_submitted_frames = 0u;
    sound_total_processed_frames = 0u;
    sound_total_discarded_frames = 0u;
    sound_total_unsubmitted_frames = 0u;
    sound_total_generated_frames = 0u;
    log_line_count = 0u;
    if (!read_sound_content(path)) {
        fprintf(stderr, "could not read generated public sound fixture\n");
        return 2;
    }
    retro_set_environment(environment_callback);
    retro_set_video_refresh(video_callback);
    retro_set_audio_sample(audio_callback);
    retro_set_audio_sample_batch(audio_batch_callback);
    retro_set_input_poll(input_poll_callback);
    retro_set_input_state(input_state_callback);
    retro_init();

    struct retro_game_info game = {NULL, sound_content, sound_content_size, NULL};
    CHECK(retro_load_game(&game), "ordinary libretro load accepts generated GNMV v3");
    CHECK(create_native_sound_reference(), "native control loads the same GNMV bytes");
    if (native_reference != NULL) {
        run_and_compare_sound_frame(false,
            "neutral-frame libretro PCM matches native output");
        run_and_compare_sound_frame(false,
            "sustained-tone libretro PCM matches native output");
        run_and_compare_sound_frame(true,
            "fire-burst libretro PCM matches native output");
        run_and_compare_sound_frame(false,
            "released-fire libretro PCM matches native output");
        run_sound_delivery_case(false, SOUND_BATCH_SHORT, true, true,
            "short batch submission preserves the exact offered PCM block");
        run_sound_delivery_case(false, SOUND_BATCH_ZERO, true, true,
            "zero batch return drops only this block");
        run_sound_delivery_case(false, SOUND_BATCH_OVER, true, true,
            "over-reported batch return is bounded to the submitted block");
        run_sound_delivery_case(true, SOUND_BATCH_FULL, false, true,
            "per-sample fallback matches native fire-burst PCM");
        run_sound_delivery_case(false, SOUND_BATCH_FULL, false, false,
            "no callback still advances guest and discards one bounded block");
        retro_set_audio_sample(audio_callback);
        retro_set_audio_sample_batch(audio_batch_callback);
        sound_batch_return_mode = SOUND_BATCH_FULL;
        run_sound_delivery_case(false, SOUND_BATCH_FULL, true, true,
            "full callback after discard has no stale queued audio");
        CHECK(count_log_lines_containing(
                  "MVS audio callback left PCM unprocessed") > 0u,
              "short and zero callbacks produce a bounded drop diagnostic");
        CHECK(count_log_lines_containing(
                  "MVS audio callback count exceeded submitted frames") > 0u,
              "impossible callback count is diagnosed");
        CHECK(sound_total_processed_frames + sound_total_discarded_frames ==
                  sound_total_submitted_frames,
              "processed and discarded frames account for every submission");
        CHECK(sound_total_submitted_frames + sound_total_unsubmitted_frames ==
                  sound_total_generated_frames,
              "generated frames are submitted or deliberately discarded");

        retro_reset();
        CHECK(gn_reset(native_reference) == GN_STATUS_OK,
              "native reference reset clears its converter state");
        run_sound_delivery_case(false, SOUND_BATCH_FULL, true, true,
            "reset frame PCM starts from clean per-instance state");
        const size_t partial_warnings_before_reset = count_log_lines_containing(
            "MVS audio callback left PCM unprocessed");
        run_sound_delivery_case(false, SOUND_BATCH_SHORT, true, true,
            "reset short callback drops only its new suffix");
        CHECK(count_log_lines_containing(
                  "MVS audio callback left PCM unprocessed") ==
                  partial_warnings_before_reset + 1u,
              "reset clears the one-time audio drop diagnostic state");

        retro_unload_game();
        CHECK(retro_load_game(&game), "MVS content reloads after audio discard");
        CHECK(gn_reset(native_reference) == GN_STATUS_OK,
              "native control reload starts with clean converter history");
        run_sound_delivery_case(false, SOUND_BATCH_FULL, true, true,
            "unload and reload leave no stale audio suffix");
    }
    retro_unload_game();
    gn_destroy(native_reference);
    native_reference = NULL;
    retro_deinit();
    free(sound_content);
    sound_content = NULL;
    return failures == 0u ? 0 : 1;
}

static int run_continuation_observer_contract(const char *content_path,
                                              const char *state_path) {
    static const uint32_t future_inputs[] = {
        0u, GN_MVS_INPUT_P1_A, GN_MVS_INPUT_P1_B, GN_MVS_INPUT_P1_RIGHT};
    continuation_observer_output = true;
    sound_mode = true;
    sound_batch_return_mode = SOUND_BATCH_FULL;
    CHECK(load_mvs_callback_fixture(content_path),
          "instrumented adapter loads the public sound fixture");
    CHECK(create_native_sound_reference(),
          "native reference loads the same public sound fixture");
    if (native_reference == NULL || retro_serialize_size() == 0u) goto done;

    CHECK(run_mvs_adapter_and_witness(native_reference, GN_MVS_INPUT_P1_A,
              "pre-capture adapter video and PCM match native output"),
          "pre-capture witness frame completes");
    CHECK(run_mvs_adapter_and_witness(native_reference, 0u,
              "second pre-capture adapter video and PCM match native output"),
          "second pre-capture witness frame completes");

    const size_t capacity = retro_serialize_size();
    uint8_t *const state = capture_adapter_state(
        capacity, "observer checkpoint captures the exact GNST state");
    if (state == NULL) goto done;
    FILE *const output = gn_portable_fopen(state_path, "wb");
    bool wrote_state = false;
    if (output != NULL) {
        wrote_state = fwrite(state, 1u, capacity, output) == capacity;
        if (fclose(output) != 0) wrote_state = false;
    }
    CHECK(wrote_state, "observer checkpoint is available to fresh process");
    if (!wrote_state) {
        free(state);
        goto done;
    }

    CHECK(run_mvs_adapter_and_witness(native_reference, GN_MVS_INPUT_P1_B,
              "distinguishing branch video and PCM match native output"),
          "branch advances beyond the saved boundary");
    const bool adapter_restored = retro_unserialize(state, capacity);
    CHECK(adapter_restored, "adapter restores its saved GNST checkpoint");
    const gn_status native_restored = gn_state_restore_v1(
        native_reference, state, capacity, NULL, 0u);
    CHECK(native_restored == GN_STATUS_OK,
          "native witness restores the same GNST checkpoint");
    for (size_t index = 0u; index < sizeof(future_inputs) / sizeof(future_inputs[0]);
         ++index) {
        CHECK(run_mvs_adapter_and_witness(native_reference,
                  future_inputs[index],
                  "post-restore callback video and PCM match native output"),
              "post-restore adapter and witness frame complete");
    }
    free(state);

done:
    retro_unload_game();
    if (native_reference != NULL) {
        gn_destroy(native_reference);
        native_reference = NULL;
    }
    retro_deinit();
    free(sound_content);
    sound_content = NULL;
    return failures == 0u ? 0 : 1;
}

static bool harness_write_u32be(FILE *file, uint32_t value) {
    const uint8_t bytes[4] = {(uint8_t)(value >> 24),
        (uint8_t)(value >> 16), (uint8_t)(value >> 8), (uint8_t)value};
    return fwrite(bytes, 1u, sizeof(bytes), file) == sizeof(bytes);
}

static bool harness_write_u64be(FILE *file, uint64_t value) {
    return harness_write_u32be(file, (uint32_t)(value >> 32)) &&
           harness_write_u32be(file, (uint32_t)value);
}

static bool harness_read_state(const char *path, uint8_t **out_state,
                               size_t *out_size) {
    *out_state = NULL;
    *out_size = 0u;
    FILE *const file = gn_portable_fopen(path, "rb");
    if (file == NULL) return false;
    bool ok = fseek(file, 0L, SEEK_END) == 0;
    const long measured = ok ? ftell(file) : -1L;
    if (!ok || measured < 72L || measured > 1024L * 1024L ||
        fseek(file, 0L, SEEK_SET) != 0) {
        (void)fclose(file);
        return false;
    }
    const size_t size = (size_t)measured;
    uint8_t *const state = (uint8_t *)malloc(size);
    bool valid = state != NULL;
    if (valid) valid = fread(state, 1u, size, file) == size;
    if (valid) valid = fgetc(file) == EOF;
    if (fclose(file) != 0) valid = false;
    if (valid) valid = memcmp(state, "GNST", 4u) == 0;
    if (!valid) {
        if (state != NULL) { memset(state, 0xa5, size); free(state); }
        return false;
    }
    *out_state = state;
    *out_size = size;
    return true;
}

static int run_continuation_production_contract(const char *content_path,
                                                const char *state_path,
                                                const char *trace_path) {
    static const uint32_t future_inputs[] = {
        0u, GN_MVS_INPUT_P1_A, GN_MVS_INPUT_P1_B, GN_MVS_INPUT_P1_RIGHT};
    sound_mode = true;
    sound_batch_return_mode = SOUND_BATCH_FULL;
    CHECK(load_mvs_callback_fixture(content_path),
          "production adapter loads the public sound fixture");
    CHECK(create_native_sound_reference(),
          "production native reference loads the same public sound fixture");
    uint8_t *state = NULL;
    size_t state_size = 0u;
    CHECK(harness_read_state(state_path, &state, &state_size),
          "production adapter receives a bounded GNST checkpoint");
    if (state != NULL && native_reference != NULL) {
        CHECK(state_size == retro_serialize_size(),
              "production adapter checkpoint size matches the loaded content");
        CHECK(retro_unserialize(state, state_size),
              "production adapter restores the instrumented run checkpoint");
        CHECK(gn_state_restore_v1(native_reference, state, state_size,
                  NULL, 0u) == GN_STATUS_OK,
              "production native reference restores the same checkpoint");
    }
    FILE *const trace = state != NULL && native_reference != NULL
        ? gn_portable_fopen(trace_path, "wb") : NULL;
    static const uint8_t header[12] = {
        'G', 'N', 'F', 'O', 0u, 0u, 0u, 1u, 0u, 0u, 0u, 4u};
    CHECK(trace != NULL && fwrite(header, 1u, sizeof(header), trace) == sizeof(header),
          "production callback trace opens with a bounded frame header");
    for (size_t index = 0u; trace != NULL && native_reference != NULL &&
         index < sizeof(future_inputs) / sizeof(future_inputs[0]); ++index) {
        CHECK(run_mvs_adapter_and_witness(native_reference, future_inputs[index],
                  "production callback video and PCM match native output"),
              "production continuation frame completes");
        const size_t video_bytes = sizeof(observed_pixels);
        const size_t audio_bytes = last_witness_audio_frames * 2u * sizeof(int16_t);
        const bool wrote = observed_audio_frames == last_witness_audio_frames &&
            harness_write_u32be(trace, future_inputs[index]) &&
            harness_write_u64be(trace, last_witness_elapsed_cycles) &&
            harness_write_u32be(trace, (uint32_t)last_witness_audio_frames) &&
            harness_write_u32be(trace, (uint32_t)video_bytes) &&
            harness_write_u32be(trace, (uint32_t)audio_bytes) &&
            fwrite(observed_pixels, 1u, video_bytes, trace) == video_bytes &&
            fwrite(observed_audio, 1u, audio_bytes, trace) == audio_bytes;
        CHECK(wrote, "production raw callback trace records exact bounded bytes");
    }
    bool trace_closed = true;
    if (trace != NULL && fclose(trace) != 0) trace_closed = false;
    CHECK(trace_closed, "production raw callback trace closes successfully");
    if (state != NULL) { memset(state, 0xa5, state_size); free(state); }
    retro_unload_game();
    if (native_reference != NULL) {
        gn_destroy(native_reference);
        native_reference = NULL;
    }
    retro_deinit();
    free(sound_content);
    sound_content = NULL;
    return failures == 0u ? 0 : 1;
}

int main(int argc, char **argv) {
    if (argc == 2 && strcmp(argv[1], "--zip-adapter-contract") == 0)
        return run_zip_adapter_contract();
    if (argc == 3 && strcmp(argv[1], "--write-save-fixture") == 0)
        return write_save_fixture(argv[2]);
    if (argc == 3 && strcmp(argv[1], "--mvs-state") == 0)
        return run_mvs_state_contract(argv[2]);
    if (argc == 3 && strcmp(argv[1], "--mvs-save-ram") == 0)
        return run_mvs_save_ram_contract(argv[2]);
    if (argc == 3 && strcmp(argv[1], "--sound") == 0)
        return run_sound_contract(argv[2]);
    if (argc == 4 && strcmp(argv[1], "--continuation-observations") == 0)
        return run_continuation_observer_contract(argv[2], argv[3]);
    if (argc == 5 && strcmp(argv[1], "--continuation-production") == 0)
        return run_continuation_production_contract(argv[2], argv[3], argv[4]);
    if (argc != 2 || !read_content(argv[1])) {
        fprintf(stderr, "usage: libretro_callback_test <generated-content>\n");
        return 2;
    }

    const char *opted_out[] = {
        "retro_load_game_special", "retro_serialize_size", "retro_serialize",
        "retro_unserialize", "retro_get_memory_data", "retro_get_memory_size",
        "retro_cheat_reset", "retro_cheat_set"};
    for (size_t index = 0u; index < sizeof(opted_out) / sizeof(opted_out[0]); ++index) {
        require_export(opted_out[index]);
    }

    retro_set_environment(environment_callback);
    retro_set_video_refresh(video_callback);
    retro_set_audio_sample(audio_callback);
    retro_set_audio_sample_batch(audio_batch_callback);
    retro_set_input_poll(input_poll_callback);
    retro_set_input_state(input_state_callback);
    retro_init();

    struct retro_system_info system_info;
    memset(&system_info, 0, sizeof(system_info));
    retro_get_system_info(&system_info);
    CHECK(build_identity_metadata_matches(&system_info),
          "runtime identity and installed info metadata agree");
    CHECK(system_info.need_fullpath && system_info.block_extract,
          "global fullpath mode blocks frontend extraction while overrides enable memory content");

    CHECK(!retro_load_game(NULL), "no-content load is rejected");
    struct retro_game_info game = {NULL, content, CONTENT_BYTES, NULL};
    game.size = CONTENT_BYTES - 1u;
    CHECK(!retro_load_game(&game), "truncated content is rejected");
    game.size = CONTENT_BYTES;
    content[7] = 2u;
    CHECK(!retro_load_game(&game), "unsupported content version is rejected");
    content[7] = 1u;
    content[16u + 0x100u] ^= 1u;
    CHECK(!retro_load_game(&game), "native fixture validation failure is rejected");
    content[16u + 0x100u] ^= 1u;
    reject_pixel_format = true;
    CHECK(!retro_load_game(&game), "unsupported pixel format is rejected");
    reject_pixel_format = false;
    CHECK(retro_load_game(&game), "valid generated content loads");
    CHECK(format_calls == 3u, "pixel format negotiation runs for native, rejected, and valid loads");

    struct retro_system_av_info av_info;
    memset(&av_info, 0, sizeof(av_info));
    retro_get_system_av_info(&av_info);
    CHECK(av_info.geometry.base_width == FRAME_WIDTH &&
          av_info.geometry.base_height == FRAME_HEIGHT &&
          av_info.timing.fps == 60.0 && av_info.timing.sample_rate == 48000.0,
          "fixed fixture geometry and nominal rates are reported");

    CHECK(!retro_load_game_special(0u, NULL, 0u),
          "special-content loading is opted out");
    CHECK(retro_serialize_size() == 0u, "serialization size is zero");
    CHECK(!retro_serialize(NULL, 0u), "serialization is opted out");
    CHECK(!retro_unserialize(NULL, 0u), "unserialization is opted out");
    CHECK(!retro_serialize(content, sizeof(content)) &&
              !retro_unserialize(content, sizeof(content)),
          "GNFX serialization and restore remain opted out");
    CHECK(retro_get_memory_data(RETRO_MEMORY_SAVE_RAM) == NULL &&
              retro_get_memory_size(RETRO_MEMORY_SAVE_RAM) == 0u,
          "GNFX SAVE_RAM remains unavailable");
    CHECK(retro_get_memory_data(RETRO_MEMORY_SYSTEM_RAM) == NULL &&
              retro_get_memory_size(RETRO_MEMORY_SYSTEM_RAM) == 0u,
          "GNFX system RAM remains unavailable");
    CHECK(retro_get_memory_data(RETRO_MEMORY_RTC) == NULL &&
              retro_get_memory_size(RETRO_MEMORY_RTC) == 0u,
          "GNFX RTC remains unavailable");
    CHECK(retro_get_memory_data(RETRO_MEMORY_VIDEO_RAM) == NULL &&
              retro_get_memory_size(RETRO_MEMORY_VIDEO_RAM) == 0u,
          "GNFX video RAM remains unavailable");
    retro_cheat_reset();
    retro_cheat_set(0u, true, "fixture-no-op");

    CHECK(create_native_reference(), "independent native instance loads same content");
    run_and_compare(false, "no-input callback pixels match native output");
    run_and_compare(true, "RIGHT callback pixels match native output");
    CHECK(observed_pixels[16u * FRAME_WIDTH + 16u] == 0u &&
          observed_pixels[16u * FRAME_WIDTH + 24u] == UINT32_C(0x00ffffff),
          "RIGHT moves the guest marker by one pixel");
    run_and_compare(false, "no-RIGHT control pixels match native output");
    CHECK(audio_calls == 0u && audio_batch_calls == 0u,
          "zero produced audio frames do not invoke audio callbacks");

    retro_unload_game();
    gn_destroy(native_reference);
    native_reference = NULL;
    CHECK(retro_serialize_size() == 0u &&
              retro_get_memory_data(RETRO_MEMORY_SAVE_RAM) == NULL &&
              retro_get_memory_size(RETRO_MEMORY_SAVE_RAM) == 0u,
          "unloaded GNFX state and memory callbacks remain empty");
    const unsigned old_polls = poll_calls;
    const unsigned old_videos = video_calls;
    retro_run();
    CHECK(poll_calls == old_polls && video_calls == old_videos,
          "run after unload does not access the destroyed instance");

    CHECK(retro_load_game(&game), "same content reloads after unload");
    CHECK(retro_serialize_size() == 0u &&
              retro_get_memory_data(RETRO_MEMORY_SAVE_RAM) == NULL &&
              retro_get_memory_size(RETRO_MEMORY_SAVE_RAM) == 0u,
          "reloaded GNFX profile still has no state or SAVE_RAM view");
    gn_destroy(native_reference);
    native_reference = NULL;
    CHECK(create_native_reference(), "native control instance reloads content");
    run_and_compare(false, "wrong-input control remains equal to native output");
    CHECK(observed_pixels[16u * FRAME_WIDTH + 16u] == UINT32_C(0x00ffffff) &&
          observed_pixels[16u * FRAME_WIDTH + 24u] == 0u,
          "no-RIGHT control does not satisfy the RIGHT movement expectation");

    retro_unload_game();
    gn_destroy(native_reference);
    native_reference = NULL;
    retro_deinit();

    test_content_override_available = false;
    test_game_info_ext_available = false;
    test_vfs_available = false;
    test_system_directory_available = false;
    retro_set_environment(environment_callback);
    retro_set_video_refresh(video_callback);
    retro_set_audio_sample(audio_callback);
    retro_set_audio_sample_batch(audio_batch_callback);
    retro_set_input_poll(input_poll_callback);
    retro_set_input_state(input_state_callback);
    retro_init();
    const struct retro_game_info fullpath_game = {
        argv[1], (const void *)(uintptr_t)1u, SIZE_MAX, NULL};
    const unsigned old_fullpath_videos = video_calls;
    const bool fullpath_loaded = retro_load_game(&fullpath_game);
    CHECK(fullpath_loaded,
          "unsupported override and game-info callbacks load GNFX through its fullpath");
    if (fullpath_loaded) {
        callback_frame_valid = false;
        retro_run();
        CHECK(video_calls == old_fullpath_videos + 1u && callback_frame_valid,
              "legacy GNFX fullpath load produces a native frame");
        retro_unload_game();
    }
    retro_deinit();
    test_content_override_available = true;
    test_game_info_ext_available = true;
    test_vfs_available = true;
    test_system_directory_available = true;
    return failures == 0u ? 0 : 1;
}
