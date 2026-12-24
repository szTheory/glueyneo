/* SPDX-License-Identifier: MIT */
#include "game.h"

#include <string.h>

/* STAR CATCH runs entirely in the cartridge. These helpers emit just the
 * 68000 forms used by the game, in the board's big-endian byte order. */
enum {
    VRAM = 0x3c0000, DATA = 0x3c0002, MODULO = 0x3c0004, RASTER = 0x3c0006,
    P1 = 0x300000, START = 0x380000, WATCHDOG = 0x300001, SOUND = 0x320000,
    WHITE = 0x1000, GOLD = 0x2000, CYAN = 0x3000, GREEN = 0x4000,
    BLUE = 0x5000, RED = 0x6000,
    STAR = 1, CATCHER = 2, RAIL = 3, GATE = 4,
    LEFT = 9, CENTER = 19, RIGHT = 29, PLAYER_ROW = 22,
    FIRST_ROW = 6, LAST_ROW = 20, DROP_TICKS = 60, CATCH_TICK = 52,
    BRA = 0x6000, BSR = 0x6100, BCS = 0x6500, BNE = 0x6600, BEQ = 0x6700
};

enum label {
    WAIT_START, RESTART, ROUND, NEXT_FRAME,
    LEFT_TEST, RIGHT_TEST, MOVE_DONE, CATCH_TEST, DRAW_GREEN, DRAW_DONE,
    KEEP_TONE, STEP, FINISH_DROP, MISS, SCORED, NEXT_LEFT, NEXT_CENTER,
    WIN, LOSE, RESULT, RESULT_WAIT, RESULT_INPUT, FRAME, LOW, HIGH, LABEL_COUNT
};

typedef struct {
    uint8_t *bytes;
    size_t cursor, capacity;
    size_t labels[LABEL_COUNT];
    struct { size_t offset; enum label target; } jumps[64];
    size_t count;
    int failed;
} cartridge;

static void word(cartridge *rom, uint16_t value) {
    if (rom->capacity - rom->cursor < 2) {
        rom->failed = 1;
        return;
    }
    rom->bytes[rom->cursor++] = (uint8_t)(value >> 8);
    rom->bytes[rom->cursor++] = (uint8_t)value;
}

static void mark(cartridge *rom, enum label target) {
    if (rom->labels[target]) rom->failed = 1;
    rom->labels[target] = rom->cursor;
}

static void branch(cartridge *rom, uint16_t op, enum label target) {
    if (rom->count == sizeof(rom->jumps) / sizeof(rom->jumps[0])) {
        rom->failed = 1;
        return;
    }
    word(rom, op);
    rom->jumps[rom->count].target = target;
    rom->jumps[rom->count++].offset = rom->cursor;
    word(rom, 0);
}

static int resolve(cartridge *rom) {
    if (rom->failed) return 0;
    for (size_t i = 0; i < rom->count; ++i) {
        size_t at = rom->jumps[i].offset;
        size_t target = rom->labels[rom->jumps[i].target];
        if (!target) return 0;
        ptrdiff_t distance = (ptrdiff_t)target - (ptrdiff_t)at;
        if (distance < INT16_MIN || distance > INT16_MAX) return 0;
        rom->bytes[at] = (uint8_t)((uint16_t)distance >> 8);
        rom->bytes[at + 1] = (uint8_t)distance;
    }
    return 1;
}

static void address(cartridge *rom, uint32_t value) {
    word(rom, (uint16_t)(value >> 16));
    word(rom, (uint16_t)value);
}

static void write16(cartridge *rom, uint32_t port, uint16_t value) {
    word(rom, 0x33fc); /* MOVE.W #value,(port).L */
    word(rom, value);
    address(rom, port);
}

static void write8(cartridge *rom, uint32_t port, uint8_t value) {
    word(rom, 0x13fc); /* MOVE.B #value,(port).L */
    word(rom, value);
    address(rom, port);
}

static void write_reg(cartridge *rom, uint32_t port, unsigned reg) {
    word(rom, (uint16_t)(0x33c0 + reg)); /* MOVE.W Dn,(port).L */
    address(rom, port);
}

static void set(cartridge *rom, unsigned reg, uint16_t value) {
    word(rom, (uint16_t)(0x303c + reg * 0x200)); /* MOVE.W #value,Dn */
    word(rom, value);
}

static void compare(cartridge *rom, unsigned reg, uint16_t value) {
    word(rom, (uint16_t)(0x0c40 + reg)); /* CMPI.W #value,Dn */
    word(rom, value);
}

static void test_bit(cartridge *rom, unsigned reg, unsigned bit) {
    word(rom, (uint16_t)(0x0800 + reg)); /* BTST #bit,Dn */
    word(rom, (uint16_t)bit);
}

static void port_bit(cartridge *rom, uint32_t port, unsigned bit) {
    word(rom, 0x0839); /* BTST #bit,(port).L */
    word(rom, (uint16_t)bit);
    address(rom, port);
}

static uint16_t cell(unsigned x, unsigned y) {
    return (uint16_t)(0x7002 + x * 32 + y);
}

static void draw(cartridge *rom, unsigned position, uint16_t tile) {
    write_reg(rom, VRAM, position);
    write16(rom, DATA, tile);
}

static void text(cartridge *rom, unsigned x, unsigned y, uint16_t color,
                 const char *message) {
    write16(rom, VRAM, cell(x, y));
    for (; *message; ++message)
        write16(rom, DATA, *message == ' ' ? 0 : (uint16_t)(color + *message));
}

static void score(cartridge *rom) {
    write16(rom, VRAM, cell(10, 3));
    write_reg(rom, DATA, 5);
    write16(rom, VRAM, cell(31, 3));
    write_reg(rom, DATA, 6);
}

/* Five columns, seven rows, with a blank border. Art and lettering are
 * original. Fixed tiles store pixel pairs in four non-sequential planes. */
static void artwork(uint8_t *fixed) {
    static const struct { unsigned tile; uint8_t row[7]; } glyphs[] = {
        {'A',{14,17,17,31,17,17,17}}, {'B',{30,17,17,30,17,17,30}},
        {'C',{14,17,16,16,16,17,14}}, {'D',{30,17,17,17,17,17,30}},
        {'E',{31,16,16,30,16,16,31}}, {'F',{31,16,16,30,16,16,16}},
        {'G',{14,17,16,23,17,17,14}}, {'H',{17,17,17,31,17,17,17}},
        {'I',{31,4,4,4,4,4,31}}, {'J',{7,2,2,2,2,18,12}},
        {'K',{17,18,20,24,20,18,17}}, {'L',{16,16,16,16,16,16,31}},
        {'M',{17,27,21,21,17,17,17}}, {'N',{17,25,25,21,19,19,17}},
        {'O',{14,17,17,17,17,17,14}}, {'P',{30,17,17,30,16,16,16}},
        {'R',{30,17,17,30,20,18,17}}, {'S',{15,16,16,14,1,1,30}},
        {'T',{31,4,4,4,4,4,4}}, {'U',{17,17,17,17,17,17,14}},
        {'V',{17,17,17,17,17,10,4}}, {'W',{17,17,17,21,21,27,17}},
        {'Y',{17,17,10,4,4,4,4}}, {'Z',{31,1,2,4,8,16,31}},
        {'0',{14,17,19,21,25,17,14}}, {'1',{4,12,4,4,4,4,14}},
        {'2',{14,17,1,2,4,8,31}}, {'3',{30,1,1,14,1,1,30}},
        {STAR,{4,4,31,14,14,10,17}}, {CATCHER,{17,17,17,21,31,14,4}},
        {RAIL,{4,4,4,4,4,4,4}}, {GATE,{0,0,14,31,14,0,0}}
    };
    const unsigned planes[] = {16, 24, 0, 8};
    for (size_t i = 0; i < sizeof(glyphs) / sizeof(glyphs[0]); ++i) {
        for (unsigned y = 0; y < 7; ++y) {
            for (unsigned x = 1; x <= 5; ++x) {
                if (glyphs[i].row[y] & (1u << (5 - x))) {
                    size_t offset = glyphs[i].tile * 32 + planes[x / 2] + y;
                    fixed[offset] |= (uint8_t)(1u << (4 * (x % 2)));
                }
            }
        }
    }
}

static void scene(cartridge *rom) {
    static const uint16_t colors[] = {0x7fff, 0x6ff0, 0x30ff, 0x20f0, 0x045d, 0x4f00};
    for (size_t i = 0; i < sizeof(colors) / sizeof(colors[0]); ++i)
        write16(rom, 0x400022 + (uint32_t)i * 32, colors[i]);
    write16(rom, MODULO, 32);
    text(rom, 15, 1, GOLD, "STAR CATCH");
    text(rom, 4, 3, WHITE, "SCORE");
    text(rom, 24, 3, WHITE, "MISSES");
    text(rom, 5, 25, WHITE, "LEFT RIGHT MOVE  A CATCH IN GATE");
    text(rom, 9, 26, GOLD, "3 CATCHES WIN  2 MISS LOSE");
    /* Vertical runs use the board's auto-increment instead of a write
     * per address. The central lanes stay empty for the moving tiles. */
    write16(rom, MODULO, 1);
    for (unsigned lane = LEFT; lane <= RIGHT; lane += 10) {
        for (unsigned x = lane - 3; x <= lane + 3; x += 6) {
            write16(rom, VRAM, cell(x, FIRST_ROW));
            for (unsigned y = FIRST_ROW; y <= PLAYER_ROW; ++y)
                write16(rom, DATA, BLUE + RAIL);
        }
        for (unsigned x = lane - 1; x <= lane + 1; x += 2) {
            write16(rom, VRAM, cell(x, LAST_ROW - 1));
            write16(rom, DATA, GREEN + GATE);
            write16(rom, DATA, GREEN + GATE);
        }
    }
    write16(rom, MODULO, 32);
}

/* D0/D1 current/previous active-low P1; D2/D3 catcher/star cell;
 * D4 elapsed ticks; D5/D6 score/miss tile; D7 catch latch. */
static void movement(cartridge *rom) {
    word(rom, 0x3200); /* MOVE.W D0,D1 */
    word(rom, 0x1039); address(rom, P1);
    draw(rom, 2, 0);
    test_bit(rom, 0, 2);
    branch(rom, BNE, RIGHT_TEST);
    test_bit(rom, 1, 2);
    branch(rom, BEQ, MOVE_DONE);
    compare(rom, 2, cell(LEFT, PLAYER_ROW));
    branch(rom, BEQ, MOVE_DONE);
    compare(rom, 2, cell(CENTER, PLAYER_ROW));
    branch(rom, BEQ, LEFT_TEST);
    set(rom, 2, cell(CENTER, PLAYER_ROW));
    branch(rom, BRA, MOVE_DONE);
    mark(rom, LEFT_TEST);
    set(rom, 2, cell(LEFT, PLAYER_ROW));
    branch(rom, BRA, MOVE_DONE);
    mark(rom, RIGHT_TEST);
    test_bit(rom, 0, 3);
    branch(rom, BNE, MOVE_DONE);
    test_bit(rom, 1, 3);
    branch(rom, BEQ, MOVE_DONE);
    compare(rom, 2, cell(RIGHT, PLAYER_ROW));
    branch(rom, BEQ, MOVE_DONE);
    compare(rom, 2, cell(CENTER, PLAYER_ROW));
    branch(rom, BEQ, CATCH_TEST);
    set(rom, 2, cell(CENTER, PLAYER_ROW));
    branch(rom, BRA, MOVE_DONE);
    mark(rom, CATCH_TEST);
    set(rom, 2, cell(RIGHT, PLAYER_ROW));
    mark(rom, MOVE_DONE);
    compare(rom, 4, CATCH_TICK);
    branch(rom, BCS, DRAW_DONE);
    test_bit(rom, 0, 4);
    branch(rom, BNE, DRAW_DONE);
    test_bit(rom, 1, 4);
    branch(rom, BEQ, DRAW_DONE);
    /* At rows 19 and 20 the catcher is three or two cells below the star. */
    word(rom, 0x3203); /* MOVE.W D3,D1. Previous input is spent. */
    word(rom, 0x5441); /* ADDQ.W #2,D1 */
    word(rom, 0xb242); /* CMP.W D2,D1 */
    branch(rom, BEQ, DRAW_GREEN);
    word(rom, 0x5241); /* ADDQ.W #1,D1 */
    word(rom, 0xb242);
    branch(rom, BNE, DRAW_DONE);
    mark(rom, DRAW_GREEN);
    set(rom, 7, 1);
    mark(rom, DRAW_DONE);
}

static void emit_round(cartridge *rom, uint8_t silence, uint8_t tone) {
    mark(rom, RESTART);
    write8(rom, SOUND, silence);
    text(rom, 14, 15, WHITE, "            ");
    text(rom, 14, 13, WHITE, "            ");
    /* The replay prompt spans the two rails around the center lane. */
    write16(rom, VRAM, cell(CENTER - 3, 15));
    write16(rom, DATA, BLUE + RAIL);
    write16(rom, VRAM, cell(CENTER + 3, 15));
    write16(rom, DATA, BLUE + RAIL);
    set(rom, 0, 0xff);
    set(rom, 2, cell(CENTER, PLAYER_ROW));
    set(rom, 3, cell(LEFT, FIRST_ROW));
    set(rom, 5, WHITE + '0');
    set(rom, 6, WHITE + '0');
    score(rom);
    mark(rom, ROUND);
    set(rom, 4, 0);
    set(rom, 7, 0);
    draw(rom, 3, GOLD + STAR);
    branch(rom, BRA, STEP);
    mark(rom, NEXT_FRAME);
    branch(rom, BSR, FRAME);
    word(rom, 0x5244); /* ADDQ.W #1,D4 */
    compare(rom, 4, 4);
    branch(rom, BNE, KEEP_TONE);
    write8(rom, SOUND, silence);
    mark(rom, KEEP_TONE);
    compare(rom, 4, DROP_TICKS);
    branch(rom, BEQ, FINISH_DROP);
    test_bit(rom, 4, 0);
    branch(rom, BNE, STEP);
    test_bit(rom, 4, 1);
    branch(rom, BNE, STEP);
    draw(rom, 3, 0);
    word(rom, 0x5243); /* ADDQ.W #1,D3 */
    draw(rom, 3, GOLD + STAR);
    mark(rom, STEP);
    movement(rom);
    draw(rom, 2, CYAN + CATCHER);
    compare(rom, 7, 0);
    branch(rom, BEQ, NEXT_FRAME);
    draw(rom, 2, GREEN + CATCHER);
    branch(rom, BRA, NEXT_FRAME);

    mark(rom, FINISH_DROP);
    draw(rom, 3, 0);
    write8(rom, SOUND, tone);
    compare(rom, 7, 0);
    branch(rom, BEQ, MISS);
    word(rom, 0x5245); /* ADDQ.W #1,D5 */
    score(rom);
    compare(rom, 5, WHITE + '3');
    branch(rom, BEQ, WIN);
    branch(rom, BRA, SCORED);
    mark(rom, MISS);
    word(rom, 0x5246); /* ADDQ.W #1,D6 */
    score(rom);
    compare(rom, 6, WHITE + '2');
    branch(rom, BEQ, LOSE);
    mark(rom, SCORED);
    compare(rom, 3, cell(LEFT, LAST_ROW));
    branch(rom, BEQ, NEXT_CENTER);
    compare(rom, 3, cell(RIGHT, LAST_ROW));
    branch(rom, BEQ, NEXT_LEFT);
    set(rom, 3, cell(RIGHT, FIRST_ROW));
    branch(rom, BRA, ROUND);
    mark(rom, NEXT_CENTER);
    set(rom, 3, cell(CENTER, FIRST_ROW));
    branch(rom, BRA, ROUND);
    mark(rom, NEXT_LEFT);
    set(rom, 3, cell(LEFT, FIRST_ROW));
    branch(rom, BRA, ROUND);
    mark(rom, WIN);
    text(rom, 18, 13, WHITE, "WIN");
    branch(rom, BRA, RESULT);
    mark(rom, LOSE);
    text(rom, 18, 13, WHITE, "LOSS");
    mark(rom, RESULT);
    draw(rom, 2, 0);
    text(rom, 14, 15, WHITE, "START REPLAY");
    set(rom, 4, 4);
    word(rom, 0x1039); address(rom, START);
    mark(rom, RESULT_WAIT);
    branch(rom, BSR, FRAME);
    compare(rom, 4, 0);
    branch(rom, BEQ, RESULT_INPUT);
    word(rom, 0x5344); /* SUBQ.W #1,D4 */
    branch(rom, BNE, RESULT_INPUT);
    write8(rom, SOUND, silence);
    mark(rom, RESULT_INPUT);
    word(rom, 0x3200); /* Previous Start state */
    word(rom, 0x1039); address(rom, START);
    test_bit(rom, 0, 0);
    branch(rom, BNE, RESULT_WAIT);
    test_bit(rom, 1, 0);
    branch(rom, BEQ, RESULT_WAIT);
    branch(rom, BRA, RESTART);
}

int build_game(uint8_t *program, size_t capacity, uint8_t *fixed,
               size_t entry, uint8_t marker, uint8_t silence, uint8_t tone) {
    if (!program || !fixed || entry == 0 || entry >= capacity) return 0;
    artwork(fixed);
    cartridge rom = {.bytes = program, .capacity = capacity, .cursor = entry};
    word(&rom, 0x1039); address(&rom, 0x100100); /* Require firmware handoff. */
    word(&rom, 0x0c00); word(&rom, marker);
    word(&rom, 0x66fe);
    scene(&rom);
    set(&rom, 5, WHITE + '0');
    set(&rom, 6, WHITE + '0');
    score(&rom);
    text(&rom, 14, 13, WHITE, "PRESS START");
    mark(&rom, WAIT_START);
    port_bit(&rom, START, 0);
    branch(&rom, BEQ, RESTART);
    branch(&rom, BSR, FRAME);
    branch(&rom, BRA, WAIT_START);
    emit_round(&rom, silence, tone);

    /* The raster high bit is clear on lines 256–263. One update per
     * rising edge keeps animation and input independent of host pacing. */
    mark(&rom, FRAME);
    write8(&rom, WATCHDOG, 0);
    mark(&rom, LOW);
    port_bit(&rom, RASTER, 7);
    branch(&rom, BNE, LOW);
    mark(&rom, HIGH);
    port_bit(&rom, RASTER, 7);
    branch(&rom, BEQ, HIGH);
    word(&rom, 0x4e75); /* RTS */
    return resolve(&rom);
}
