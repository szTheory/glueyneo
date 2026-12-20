/* SPDX-License-Identifier: MIT */
#ifndef _WIN32
#define _POSIX_C_SOURCE 200809L
#endif
#include "../../tests/support/portable_stdio.h"
#include "../../src/host/mvs_archive.h"
#include "../../src/host/mvs_set_catalog.h"

#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#ifdef _WIN32
#include <fcntl.h>
#include <io.h>
#include <sys/stat.h>
#include <windows.h>
#else
#include <fcntl.h>
#include <unistd.h>
#endif

#define IMPORT_OK GN_MVS_ARCHIVE_OK
#define IMPORT_MALFORMED GN_MVS_ARCHIVE_MALFORMED
#define IMPORT_UNSUPPORTED GN_MVS_ARCHIVE_UNSUPPORTED
#define IMPORT_LIMIT GN_MVS_ARCHIVE_LIMIT
#define IMPORT_PROFILE GN_MVS_ARCHIVE_PROFILE
#define IMPORT_DECOMPRESS GN_MVS_ARCHIVE_DECOMPRESS
#define IMPORT_MEMORY GN_MVS_ARCHIVE_MEMORY
#define IMPORT_AMBIGUOUS GN_MVS_ARCHIVE_AMBIGUOUS
#define IMPORT_MISSING_INPUT GN_MVS_ARCHIVE_MISSING_INPUT
#define IMPORT_UNSUPPORTED_SET GN_MVS_ARCHIVE_UNSUPPORTED_SET
#define IMPORT_BIOS_MISSING GN_MVS_ARCHIVE_BIOS_MISSING
#define IMPORT_BIOS_INCOMPATIBLE GN_MVS_ARCHIVE_BIOS_INCOMPATIBLE
#define IMPORT_OUTPUT GN_MVS_ARCHIVE_OUTPUT
#define IMPORT_ZOOM_INCOMPATIBLE GN_MVS_ARCHIVE_ZOOM_INCOMPATIBLE
#define IMPORT_PROBE_BUDGET GN_MVS_ARCHIVE_PROBE_BUDGET

int mvs_import_selected_catalog_memory(const uint8_t *game_zip,
                                       size_t game_size,
                                       const uint8_t *bios_zip,
                                       size_t bios_size,
                                       const gn_mvs_set_catalog *catalog,
                                       const char *set_id,
                                       uint8_t **out_bundle, size_t *out_size);
#define ZIP_INPUT_MAX (64u * 1024u * 1024u)
#define SOURCE_ZIP_MAX (96u * 1024u * 1024u)

/* Compatibility entry points used by existing CLI callers, tests, and fuzzers. */
int mvs_import_memory(const uint8_t *zip, size_t zip_size,
                      uint8_t **out_bundle, size_t *out_size) {
    if (out_bundle == NULL || out_size == NULL) return IMPORT_MALFORMED;
    *out_bundle = NULL;
    *out_size = 0u;
    const gn_mvs_archive_input input = {
        GN_MVS_ARCHIVE_CANONICAL, zip, zip_size, NULL, 0u
    };
    gn_mvs_archive_result result = gn_mvs_archive_normalize(&input);
    const int status = result.status;
    if (status == IMPORT_OK) {
        *out_bundle = result.bytes;
        *out_size = result.size;
        result.bytes = NULL;
        result.size = 0u;
    }
    gn_mvs_archive_result_dispose(&result);
    return status;
}

int mvs_import_selected_memory(const uint8_t *game_zip, size_t game_size,
                               const uint8_t *bios_zip, size_t bios_size,
                               uint8_t **out_bundle, size_t *out_size) {
    return mvs_import_selected_catalog_memory(game_zip, game_size, bios_zip,
                                               bios_size, NULL, NULL,
                                               out_bundle, out_size);
}

int mvs_import_selected_catalog_memory(const uint8_t *game_zip,
                                       size_t game_size,
                                       const uint8_t *bios_zip,
                                       size_t bios_size,
                                       const gn_mvs_set_catalog *catalog,
                                       const char *set_id,
                                       uint8_t **out_bundle, size_t *out_size) {
    if (out_bundle == NULL || out_size == NULL) return IMPORT_MALFORMED;
    *out_bundle = NULL;
    *out_size = 0u;
    const gn_mvs_archive_input input = {
        GN_MVS_ARCHIVE_SELECTED, game_zip, game_size, bios_zip, bios_size
    };
    gn_mvs_archive_result result = gn_mvs_archive_normalize_with_catalog_set(
        &input, catalog, set_id);
    const int status = result.status;
    if (status == IMPORT_OK) {
        *out_bundle = result.bytes;
        *out_size = result.size;
        result.bytes = NULL;
        result.size = 0u;
    }
    gn_mvs_archive_result_dispose(&result);
    return status;
}

#if !defined(MVS_IMPORT_NO_MAIN)
static const char *status_message(int status) {
    return gn_mvs_archive_error_message((gn_mvs_archive_status)status,
                                        GN_MVS_ARCHIVE_ROLE_NONE);
}

/* Reads one selected input. An absent or unreadable path is IMPORT_MISSING_INPUT,
 * kept separate from a file over SOURCE_ZIP_MAX (IMPORT_LIMIT). */
static int read_bounded(const char *path, uint8_t **bytes, size_t *length) {
    FILE *input = gn_portable_fopen(path, "rb");
    if (input == NULL) return IMPORT_MISSING_INPUT;
    int ok = fseek(input, 0, SEEK_END) == 0;
    const long measured = ok ? ftell(input) : -1L;
    if (!ok || measured < 0) { fclose(input); return IMPORT_MISSING_INPUT; }
    if ((unsigned long)measured > SOURCE_ZIP_MAX) { fclose(input); return IMPORT_LIMIT; }
    if (fseek(input, 0, SEEK_SET) != 0) { fclose(input); return IMPORT_MISSING_INPUT; }
    const size_t size = (size_t)measured;
    uint8_t *data = (uint8_t *)malloc(size == 0u ? 1u : size);
    if (data == NULL) { fclose(input); return IMPORT_MEMORY; }
    const int read_ok = fread(data, 1u, size, input) == size;
    const int closed = fclose(input) == 0;
    if (!read_ok || !closed) {
        free(data); return IMPORT_MISSING_INPUT;
    }
    *bytes = data; *length = size; return IMPORT_OK;
}

static int write_atomic(const char *path, const uint8_t *bytes, size_t length) {
    const size_t path_length = strlen(path);
    if (path_length > SIZE_MAX - 13u) return 0;
    char *temporary = (char *)malloc(path_length + 13u);
    if (temporary == NULL) return 0;
    memcpy(temporary, path, path_length); memcpy(temporary + path_length, ".tmp-XXXXXX", 12u);
#ifdef _WIN32
    if (_mktemp_s(temporary, path_length + 12u) != 0) { free(temporary); return 0; }
    const int descriptor = _open(temporary, _O_WRONLY | _O_CREAT | _O_EXCL | _O_BINARY,
                                 _S_IREAD | _S_IWRITE);
    FILE *output = descriptor < 0 ? NULL : _fdopen(descriptor, "wb");
#else
    const int descriptor = mkstemp(temporary);
    FILE *output = descriptor < 0 ? NULL : fdopen(descriptor, "wb");
#endif
    if (output == NULL) {
#ifdef _WIN32
        if (descriptor >= 0) _close(descriptor);
#else
        if (descriptor >= 0) close(descriptor);
#endif
        free(temporary); return 0;
    }
    const int written = fwrite(bytes, 1u, length, output) == length;
    const int closed = fclose(output) == 0;
#ifdef _WIN32
    const int renamed = written && closed && MoveFileExA(temporary, path,
        MOVEFILE_REPLACE_EXISTING | MOVEFILE_WRITE_THROUGH) != 0;
#else
    const int renamed = written && closed && rename(temporary, path) == 0;
#endif
    if (!renamed) (void)remove(temporary);
    free(temporary);
    return renamed;
}

int main(int argc, char **argv) {
    if (argc >= 5 && strcmp(argv[1], "--selected") == 0) {
        const char *catalog_path = NULL;
        const char *set_id = NULL;
        int argument = 2;
        while (argument < argc && strncmp(argv[argument], "--", 2u) == 0) {
            if (strcmp(argv[argument], "--catalog") == 0 &&
                argument + 1 < argc) {
                catalog_path = argv[argument + 1];
                argument += 2;
            } else if (strcmp(argv[argument], "--set") == 0 &&
                       argument + 1 < argc) {
                set_id = argv[argument + 1];
                argument += 2;
            } else {
                fputs("usage: mvs_importer --selected [--catalog <path>] "
                      "[--set <id>] game.zip bios.zip output.gnmv\n", stderr);
                return 2;
            }
        }
        if (argc - argument != 3) {
            fputs("usage: mvs_importer --selected [--catalog <path>] "
                  "[--set <id>] game.zip bios.zip output.gnmv\n", stderr);
            return 2;
        }
        gn_mvs_catalog_file *catalog_file = NULL;
        const gn_mvs_set_catalog *catalog = NULL;
        if (catalog_path != NULL) {
            uint8_t *catalog_bytes = NULL;
            size_t catalog_size = 0u;
            int status = read_bounded(catalog_path, &catalog_bytes,
                                      &catalog_size);
            if (status != IMPORT_OK) {
                fprintf(stderr, "%s\n", status_message(status));
                return status;
            }
            status = gn_mvs_set_catalog_file_load(catalog_bytes,
                                                  catalog_size,
                                                  &catalog_file);
            free(catalog_bytes);
            if (status != IMPORT_OK) {
                const int mapped = status == IMPORT_MEMORY
                                       ? status : IMPORT_MALFORMED;
                fprintf(stderr, "%s\n", status_message(mapped));
                return mapped;
            }
            catalog = gn_mvs_set_catalog_file_view(catalog_file);
        }
        uint8_t *game = NULL, *bios = NULL, *bundle = NULL;
        size_t game_size = 0u, bios_size = 0u, bundle_size = 0u;
        int status = read_bounded(argv[argument], &game, &game_size);
        if (status == IMPORT_OK)
            status = read_bounded(argv[argument + 1], &bios, &bios_size);
        if (status != IMPORT_OK) {
            free(game); free(bios);
            gn_mvs_set_catalog_file_dispose(catalog_file);
            fprintf(stderr, "%s\n", status_message(status));
            return status;
        }
        status = mvs_import_selected_catalog_memory(
            game, game_size, bios, bios_size, catalog, set_id, &bundle,
            &bundle_size);
        free(game); free(bios);
        gn_mvs_set_catalog_file_dispose(catalog_file);
        if (status != IMPORT_OK) {
            fprintf(stderr, "%s\n", status_message(status));
            return status;
        }
        const int written = write_atomic(argv[argument + 2], bundle,
                                         bundle_size);
        free(bundle);
        if (!written) {
            fprintf(stderr, "%s\n", status_message(IMPORT_OUTPUT));
            return IMPORT_OUTPUT;
        }
        return 0;
    }
    if (argc != 3) { fputs("usage: mvs_importer input.zip output.gnmv\n", stderr); return 2; }
    FILE *input = gn_portable_fopen(argv[1], "rb");
    if (input == NULL) { fputs("input archive is unavailable\n", stderr); return 1; }
    if (fseek(input, 0, SEEK_END) != 0) {
        fclose(input); fputs("input archive could not be inspected\n", stderr); return 1;
    }
    const long length = ftell(input);
    if (length < 0 || (unsigned long)length > ZIP_INPUT_MAX || fseek(input, 0, SEEK_SET) != 0) {
        fclose(input); fputs("import input exceeds supported limit\n", stderr); return 1;
    }
    uint8_t *bytes = (uint8_t *)malloc((size_t)length);
    if (bytes == NULL || fread(bytes, 1u, (size_t)length, input) != (size_t)length) {
        free(bytes); fclose(input); fputs("import input could not be read\n", stderr); return 1;
    }
    fclose(input);
    uint8_t *bundle = NULL; size_t bundle_size = 0u;
    const int status = mvs_import_memory(bytes, (size_t)length, &bundle, &bundle_size);
    free(bytes);
    if (status != IMPORT_OK) {
        fprintf(stderr, "%s\n", status_message(status));
        return status;
    }
    FILE *output = gn_portable_fopen(argv[2], "wb");
    if (output == NULL) {
        free(bundle); fputs("normalized media could not be written\n", stderr); return 1;
    }
    const int written = fwrite(bundle, 1u, bundle_size, output) == bundle_size;
    const int closed = fclose(output) == 0;
    if (!written || !closed) {
        free(bundle); fputs("normalized media could not be written\n", stderr); return 1;
    }
    free(bundle);
    return 0;
}
#endif
