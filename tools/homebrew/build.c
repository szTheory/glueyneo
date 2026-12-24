/* SPDX-License-Identifier: MIT */
#include "glueyneo/glueyneo.h"
#ifdef GN_HOMEBREW_GAME
#include "game.h"
#endif

#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

enum {
    ENTRY = 0x100,
    MARKER = 0x5a,
    SILENCE = 0x10,
    TONE = 0x11,
#ifdef GN_HOMEBREW_GAME
    PROGRAM_BYTES = 0x2000,
#else
    PROGRAM_BYTES = 0x1000,
#endif
    /* The renderer requires its full fixed layer even for generic media. */
    FIXED_BYTES = GN_MVS_FIXED_BYTES
};

static const size_t role_sizes[] = {
    GN_MVS_BIOS_BYTES, PROGRAM_BYTES, FIXED_BYTES, GN_MVS_AUDIO_PROGRAM_BYTES,
    256, 128, GN_MVS_AUDIO_BIOS_BYTES, GN_MVS_Y_ZOOM_BYTES
};
_Static_assert(sizeof(role_sizes) / sizeof(role_sizes[0]) == GN_MVS_V3_MAX_REGIONS,
               "GNMV v3 generic bundles require all eight roles");

static void put32(uint8_t *out, uint32_t value) {
    out[0] = (uint8_t)(value >> 24);
    out[1] = (uint8_t)(value >> 16);
    out[2] = (uint8_t)(value >> 8);
    out[3] = (uint8_t)value;
}

static void put_words(uint8_t *out, const uint16_t *words, size_t count) {
    for (size_t i = 0; i < count; ++i) {
        out[2 * i] = (uint8_t)(words[i] >> 8);
        out[2 * i + 1] = (uint8_t)words[i];
    }
}

static void build_firmware(uint8_t *bios, int bad_marker) {
    put32(bios, 0x0010fffe); /* Initial supervisor stack in work RAM. */
    put32(bios + 4, 0x00c00100);
    const uint16_t reset[] = {
        0x13fc, bad_marker ? 0 : MARKER, 0x0010, 0x0100, /* MOVE.B #marker,$100100 */
        0x4ef9, 0x0000, ENTRY                            /* JMP cartridge entry */
    };
    put_words(bios + ENTRY, reset, sizeof(reset) / sizeof(reset[0]));
}

static void build_audio_firmware(uint8_t *bios) {
    /* The reset-selected audio BIOS handles this probe's two commands.
     * Set up SSG A while muted, then enable command NMI and wait. */
    static const uint8_t reset[] = {
        0x31, 0xff, 0xff,                         /* LD SP,$ffff */
        0x3e, 0x00, 0xd3, 0x04, 0x3e, 0x7d, 0xd3, 0x05, /* period low */
        0x3e, 0x01, 0xd3, 0x04, 0x3e, 0x00, 0xd3, 0x05, /* period high */
        0x3e, 0x07, 0xd3, 0x04, 0x3e, 0x3e, 0xd3, 0x05, /* enable A */
        0x3e, 0x00, 0xd3, 0x08,                  /* enable command NMI */
        0xfb, 0x76, 0x18, 0xfd                   /* EI; HALT; JR HALT */
    };
    static const uint8_t nmi[] = {
        0xdb, 0x00, 0xd3, 0x0c,                  /* read command and acknowledge */
        0xfe, TONE, 0x28, 0x04,                  /* CP TONE; JR Z, audible */
        0x3e, 0x00, 0x18, 0x02,                  /* LD A,0; JR volume */
        0x3e, 0x0f,                              /* audible: LD A,15 */
        0x47, 0x3e, 0x08, 0xd3, 0x04,            /* volume: select SSG A */
        0x78, 0xd3, 0x05, 0xed, 0x45             /* write volume; RETN */
    };
    _Static_assert(sizeof(reset) <= 0x66, "reset overlaps Z80 NMI vector");
    memcpy(bios, reset, sizeof(reset));
    memcpy(bios + 0x66, nmi, sizeof(nmi));
}

#ifndef GN_HOMEBREW_GAME
static void build_cartridge(uint8_t *program, uint8_t *fixed) {
    /* One solid pen-1 tile. Map word $7002 covers the top-left 8x8 pixels. */
    memset(fixed + 32, 0x11, 32);
    static const uint16_t code[] = {
        0x1039, 0x0010, 0x0100,         /* MOVE.B $100100,D0 */
        0x0c00, MARKER,                 /* CMP.B #marker,D0 */
        0x66fe,                         /* Wrong marker: spin before any output. */
        0x33fc, 0x7002, 0x003c, 0x0000, /* Select fixed-layer map address. */
        0x33fc, 0x1001, 0x003c, 0x0002, /* Palette 1, tile 1. */
        /* poll */
        0x13fc, 0, 0x0030, 0x0001,      /* Service watchdog. */
        0x1039, 0x0030, 0x0000,         /* Read active-low P1. */
        0x0c00, 0x00ef,                 /* P1 A alone */
        0x661c,                         /* BNE.s idle */
        0x33fc, 0x4f00, 0x0040, 0x0022, /* Red */
        0x0c39, TONE, 0x0032, 0x0000,   /* CMP.B #TONE,$320000 */
        0x67da,                         /* BEQ.s poll */
        0x13fc, TONE, 0x0032, 0x0000,
        0x60d0,                         /* BRA.s poll */
        /* idle */
        0x33fc, 0x7fff, 0x0040, 0x0022, /* White */
        0x0c39, SILENCE, 0x0032, 0x0000,
        0x67be,                         /* BEQ.s poll */
        0x13fc, SILENCE, 0x0032, 0x0000,
        0x60b4                          /* BRA.s poll */
    };
    _Static_assert(ENTRY + sizeof(code) <= PROGRAM_BYTES, "program exceeds role");
    put_words(program + ENTRY, code, sizeof(code) / sizeof(code[0]));
}
#endif

static int write_bundle(const char *path, int bad_marker) {
    size_t size = 16;
    for (size_t i = 0; i < GN_MVS_V3_MAX_REGIONS; ++i)
        size += 12 + role_sizes[i];
    uint8_t *bundle = calloc(size, 1);
    if (!bundle) return 0;

    memcpy(bundle, "GNMV", 4);
    put32(bundle + 4, GN_MVS_MANIFEST_VERSION_ZOOM);
    put32(bundle + 8, GN_MVS_PROFILE_GENERIC);
    put32(bundle + 12, GN_MVS_V3_MAX_REGIONS);
    uint8_t *role[GN_MVS_V3_MAX_REGIONS + 1];
    uint8_t *cursor = bundle + 16;
    for (size_t i = 0; i < GN_MVS_V3_MAX_REGIONS; ++i) {
        put32(cursor, (uint32_t)(i + 1));
        put32(cursor + 8, (uint32_t)role_sizes[i]);
        role[i + 1] = cursor + 12;
        cursor = role[i + 1] + role_sizes[i];
    }
    build_firmware(role[GN_MVS_REGION_BIOS], bad_marker);
#ifdef GN_HOMEBREW_GAME
    if (!build_game(role[GN_MVS_REGION_PROGRAM], PROGRAM_BYTES,
                    role[GN_MVS_REGION_FIXED], ENTRY, MARKER, SILENCE, TONE)) {
        free(bundle);
        return 0;
    }
#else
    build_cartridge(role[GN_MVS_REGION_PROGRAM], role[GN_MVS_REGION_FIXED]);
#endif
    build_audio_firmware(role[GN_MVS_REGION_AUDIO_BIOS]);
    /* Unused audio program, samples, sprites, zoom and padding stay zero. */
    FILE *file = fopen(path, "wb");
    int ok = file != NULL && fwrite(bundle, 1, size, file) == size;
    if (file != NULL && fclose(file) != 0) ok = 0;
    free(bundle);
    return ok;
}

int main(int argc, char **argv) {
#ifdef GN_HOMEBREW_GAME
    const int bad_marker = 0;
    if (argc != 2) {
        fprintf(stderr, "usage: %s OUTPUT\n", argv[0]);
        return EXIT_FAILURE;
    }
#else
    const int bad_marker = argc == 3 && strcmp(argv[2], "--bad-marker") == 0;
    if (argc != 2 && !bad_marker) {
        fprintf(stderr, "usage: %s OUTPUT [--bad-marker]\n", argv[0]);
        return EXIT_FAILURE;
    }
#endif
    if (!write_bundle(argv[1], bad_marker)) {
        fprintf(stderr, "failed to write bundle\n");
        return EXIT_FAILURE;
    }
    return EXIT_SUCCESS;
}
