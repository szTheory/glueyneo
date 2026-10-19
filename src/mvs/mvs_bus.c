/* SPDX-License-Identifier: MIT */
#include "glueyneo/glueyneo.h"
#include "../sdk_private.h"
#include "../chips/z80_candidate.h"
#include "../chips/ym2610_candidate.h"

#include <stddef.h>
#include <stdint.h>
#include <string.h>

typedef struct {
    uint8_t *bytes;
    size_t size;
    gn_mvs_region_role role;
} gn_mvs_owned_region;

static const gn_mvs_owned_region *find_region(
    const gn_mvs_owned_region *regions, size_t count, gn_mvs_region_role role) {
    for (size_t index = 0u; index < count; ++index) {
        if (regions[index].role == role) return &regions[index];
    }
    return NULL;
}

/* Cartridge P1 fixed window. The 68000 reads 0x000080-0x0fffff as the cartridge
 * program bytes at the same offset (the BIOS reaches the "NEO-GEO" signature at
 * 0x100 and the USER entry jump at 0x122 here). Sources, docs/mvs-media.md
 * "Predicate sources (fetched)": S6 (68k program header, oldid 9154) for the
 * header offsets, and S7 (pinned MAME neogeo.cpp install_rom of 0x000080-0x0fffff
 * from the cartridge base, differential evidence only per D-02). 0x000000-0x00007f
 * keeps the vector-latch selection handled by the callers. The window is
 * read-only; writes are dropped by the caller as MAME's unmapped-write default.
 * The MSX profile requires a program region larger than the window, so no read
 * inside it falls beyond the loaded bytes; the bound check keeps that explicit. */
#define GN_MVS_P1_WINDOW_START UINT32_C(0x000080)
#define GN_MVS_P1_WINDOW_END UINT32_C(0x0fffff)

/* Cartridge P2/bank window. Pinned MAME 31e52312 neogeo.cpp, neogeo_main_map
 * comment at line 1728 ("it appears to map to cart space") and the cartridge
 * install_* handlers at 0x200000-0x2fffff (lines 1515-1535) bound this window
 * to 0x200000-0x2fffff. Everything from $300000 up belongs to the I/O map
 * (lines 1709-1736), so those reads must not fall through to program bytes
 * (plan 05-12, D-07: an I/O address is served by a cited register or faults). */
#define GN_MVS_P2_WINDOW_START UINT32_C(0x200000)
#define GN_MVS_P2_WINDOW_END UINT32_C(0x2fffff)
#define GN_MVS_PROGRAM_BANK_BYTES UINT64_C(0x100000)

int gn_mvs_bus_read8(const gn_mvs_owned_region *regions, size_t count,
                     uint8_t *work_ram, size_t work_ram_size,
                     uint8_t *save_ram, size_t save_ram_size,
                     uint8_t program_bank,
                     uint32_t address, uint8_t *value) {
    if (regions == NULL || value == NULL) return 0;
    if (save_ram != NULL && save_ram_size >= UINT32_C(0x10000) &&
        address >= UINT32_C(0xd00000) && address <= UINT32_C(0xdfffff)) {
        *value = save_ram[(size_t)(address & UINT32_C(0xffff))];
        return 1;
    }
    const gn_mvs_owned_region *bios = find_region(regions, count,
                                                  GN_MVS_REGION_BIOS);
    if (bios != NULL && bios->size >= UINT32_C(0x20000) &&
        address >= UINT32_C(0xc00000) && address <= UINT32_C(0xcfffff)) {
        const size_t offset = (size_t)(address - UINT32_C(0xc00000)) & 0x1ffffu;
        *value = bios->bytes[offset];
        return 1;
    }
    if (work_ram != NULL && address >= UINT32_C(0x100000) &&
        (uint64_t)address - UINT32_C(0x100000) < work_ram_size) {
        *value = work_ram[(size_t)(address - UINT32_C(0x100000))];
        return 1;
    }
    const gn_mvs_owned_region *program = find_region(regions, count,
                                                     GN_MVS_REGION_PROGRAM);
    if (program != NULL && address >= GN_MVS_P1_WINDOW_START &&
        address <= GN_MVS_P1_WINDOW_END && address < program->size) {
        *value = program->bytes[(size_t)address];
        return 1;
    }
    if (program != NULL && address >= GN_MVS_P2_WINDOW_START &&
        address <= GN_MVS_P2_WINDOW_END) {
        const uint64_t offset =
            ((uint64_t)program_bank + UINT64_C(1)) * GN_MVS_PROGRAM_BANK_BYTES +
            ((uint64_t)address - GN_MVS_P2_WINDOW_START);
        if (offset < program->size) {
            *value = program->bytes[(size_t)offset];
            return 1;
        }
    }
    return 0;
}

int gn_mvs_bus_read16(const gn_mvs_owned_region *regions, size_t count,
                      uint8_t *work_ram, size_t work_ram_size,
                      uint8_t *save_ram, size_t save_ram_size,
                      uint8_t program_bank,
                      uint32_t address, uint16_t *value) {
    if (regions == NULL || value == NULL || (address & UINT32_C(1)) != 0u) {
        return 0;
    }
    if (save_ram != NULL && save_ram_size >= UINT32_C(0x10000) &&
        address >= UINT32_C(0xd00000) && address <= UINT32_C(0xdffffe)) {
        const size_t offset = (size_t)(address & UINT32_C(0xffff));
        *value = (uint16_t)(((uint16_t)save_ram[offset] << 8) | save_ram[offset + 1u]);
        return 1;
    }
    const gn_mvs_owned_region *bios = find_region(regions, count,
                                                  GN_MVS_REGION_BIOS);
    /* MAME neogeo_main_map exposes only the banked vector words in this low
     * window; the remaining BIOS bytes are available at the high mirror. */
    if (bios != NULL && bios->size >= UINT32_C(0x80) &&
        address <= UINT32_C(0x7e)) {
        *value = (uint16_t)(((uint16_t)bios->bytes[address] << 8) |
                            bios->bytes[address + 1u]);
        return 1;
    }
    /* MAME neogeo.cpp at 31e52312c59e4d60d70235118bcbccd220f5232e,
     * ngarcade_base_state::neogeo_main_map lines 1722-1736, maps the BIOS
     * at 0xc00000-0xc1ffff mirrored by 0x0e0000. This is differential source
     * evidence; physical board behavior still needs independent validation. */
    if (bios != NULL && bios->size >= UINT32_C(0x20000) &&
        address >= UINT32_C(0xc00000) && address <= UINT32_C(0xcffffe)) {
        const size_t offset = (size_t)(address - UINT32_C(0xc00000)) & 0x1ffffu;
        *value = (uint16_t)(((uint16_t)bios->bytes[offset] << 8) |
                            bios->bytes[offset + 1u]);
        return 1;
    }
    if (work_ram_size >= 2u && address >= UINT32_C(0x100000) &&
        (uint64_t)address - UINT32_C(0x100000) <= work_ram_size - 2u) {
        const size_t offset = (size_t)(address - UINT32_C(0x100000));
        *value = (uint16_t)(((uint16_t)work_ram[offset] << 8) |
                            work_ram[offset + 1u]);
        return 1;
    }
    const gn_mvs_owned_region *program = find_region(regions, count,
                                                     GN_MVS_REGION_PROGRAM);
    if (program != NULL && program->size >= 2u &&
        address >= GN_MVS_P1_WINDOW_START && address < GN_MVS_P1_WINDOW_END &&
        address <= program->size - 2u) {
        *value = (uint16_t)(((uint16_t)program->bytes[address] << 8) |
                            program->bytes[address + 1u]);
        return 1;
    }
    if (program != NULL && program->size >= 2u &&
        address >= GN_MVS_P2_WINDOW_START && address < GN_MVS_P2_WINDOW_END) {
        const uint64_t offset =
            ((uint64_t)program_bank + UINT64_C(1)) * GN_MVS_PROGRAM_BANK_BYTES +
            ((uint64_t)address - GN_MVS_P2_WINDOW_START);
        if (offset <= (uint64_t)program->size - 2u) {
            const size_t byte_offset = (size_t)offset;
            *value = (uint16_t)(((uint16_t)program->bytes[byte_offset] << 8) |
                                program->bytes[byte_offset + 1u]);
            return 1;
        }
    }
    return 0;
}

int gn_mvs_bus_write16(uint8_t *work_ram, size_t work_ram_size,
                       uint32_t address, uint16_t value) {
    if (work_ram == NULL || (address & UINT32_C(1)) != 0u ||
        address < UINT32_C(0x100000) || work_ram_size < 2u ||
        (uint64_t)address - UINT32_C(0x100000) > work_ram_size - 2u) {
        return 0;
    }
    const size_t offset = (size_t)(address - UINT32_C(0x100000));
    work_ram[offset] = (uint8_t)(value >> 8);
    work_ram[offset + 1u] = (uint8_t)value;
    return 1;
}

int gn_mvs_bus_write8(uint8_t *work_ram, size_t work_ram_size,
                      uint32_t address, uint8_t value) {
    if (work_ram == NULL || address < UINT32_C(0x100000) ||
        (uint64_t)address - UINT32_C(0x100000) >= work_ram_size) return 0;
    work_ram[(size_t)(address - UINT32_C(0x100000))] = value;
    return 1;
}

/* Pinned MAME 31e52312 audio_map uses a fixed 0x0000-0x7fff bank, four
 * cartridge windows, and 0xf800-0xffff RAM. Its initial cartridge-bank values
 * are emulator defaults for non-banked cartridges; reads from the bank ports
 * update those windows from the Z80 port address. This remains emulator-
 * differential evidence, not measured board behavior. */
static int gn_mvs_sound_rom_offset(const gn_mvs_sound *sound, uint16_t address,
                                   size_t *out_offset) {
    size_t window_base;
    unsigned region;
    unsigned shift;
    if (address < UINT16_C(0x8000)) {
        *out_offset = (size_t)address;
        return *out_offset < sound->program_size;
    }
    if (address >= UINT16_C(0xf000)) {
        window_base = 0xf000u;
        region = 0u;
        shift = 11u;
    } else if (address >= UINT16_C(0xe000)) {
        window_base = 0xe000u;
        region = 1u;
        shift = 12u;
    } else if (address >= UINT16_C(0xc000)) {
        window_base = 0xc000u;
        region = 2u;
        shift = 13u;
    } else {
        window_base = 0x8000u;
        region = 3u;
        shift = 14u;
    }
    if (sound->program_size <= 0x10000u) return 0;
    const size_t bank_mask = (sound->program_size - 0x10000u - 1u) & 0x3ffffu;
    const size_t bank_base = ((size_t)sound->banks[region] << shift) & bank_mask;
    *out_offset = 0x10000u + bank_base + ((size_t)address - window_base);
    return *out_offset < sound->program_size;
}

static void gn_mvs_sound_record_failure(gn_mvs_sound *sound,
                                        gn_mvs_failure_stage stage,
                                        gn_mvs_failure_reason reason,
                                        gn_mvs_failure_status status,
                                        gn_mvs_failure_site site,
                                        gn_mvs_failure_cause cause) {
    if (sound == NULL || sound->failure_reason != GN_MVS_FAILURE_REASON_NONE) return;
    sound->failure_stage = (uint8_t)stage;
    sound->failure_reason = (uint8_t)reason;
    sound->failure_status = status;
    sound->failure_site = (uint8_t)site;
    sound->failure_cause = (uint8_t)cause;
}

static gn_mvs_failure_status gn_mvs_sound_z80_status(
    z80_candidate_status status) {
    switch (status) {
        case Z80_CANDIDATE_INVALID_ARGUMENT:
            return GN_MVS_FAILURE_STATUS_Z80_INVALID_ARGUMENT;
        case Z80_CANDIDATE_OUT_OF_MEMORY:
            return GN_MVS_FAILURE_STATUS_Z80_OUT_OF_MEMORY;
        case Z80_CANDIDATE_CYCLE_LIMIT:
            return GN_MVS_FAILURE_STATUS_Z80_CYCLE_LIMIT;
        case Z80_CANDIDATE_BUS_FAILURE:
            return GN_MVS_FAILURE_STATUS_Z80_BUS_FAILURE;
        case Z80_CANDIDATE_INVALID_SNAPSHOT:
            return GN_MVS_FAILURE_STATUS_Z80_INVALID_SNAPSHOT;
        case Z80_CANDIDATE_OK:
        default:
            return GN_MVS_FAILURE_STATUS_UNKNOWN;
    }
}

static gn_mvs_failure_status gn_mvs_sound_ym_status(
    ym2610_candidate_status status) {
    switch (status) {
        case YM2610_CANDIDATE_INVALID_ARGUMENT:
            return GN_MVS_FAILURE_STATUS_YM2610_INVALID_ARGUMENT;
        case YM2610_CANDIDATE_NO_MEMORY:
            return GN_MVS_FAILURE_STATUS_YM2610_NO_MEMORY;
        case YM2610_CANDIDATE_CALLBACK_FAILURE:
            return GN_MVS_FAILURE_STATUS_YM2610_CALLBACK_FAILURE;
        case YM2610_CANDIDATE_EXCEPTION:
            return GN_MVS_FAILURE_STATUS_YM2610_EXCEPTION;
        case YM2610_CANDIDATE_CAPACITY:
            return GN_MVS_FAILURE_STATUS_YM2610_CAPACITY;
        case YM2610_CANDIDATE_LIMIT:
            return GN_MVS_FAILURE_STATUS_YM2610_LIMIT;
        case YM2610_CANDIDATE_OK:
        default:
            return GN_MVS_FAILURE_STATUS_UNKNOWN;
    }
}

static int gn_mvs_sound_bus_failure(gn_mvs_sound *sound,
                                    z80_candidate_bus_kind kind,
                                    uint16_t address) {
    if (sound == NULL) return 0;
    gn_mvs_failure_site site = GN_MVS_FAILURE_SITE_UNKNOWN;
    gn_mvs_failure_bus_operation operation = GN_MVS_FAILURE_BUS_UNKNOWN;
    switch (kind) {
        case Z80_CANDIDATE_BUS_MEMORY_READ:
            site = GN_MVS_FAILURE_SITE_SOUND_MEMORY_READ;
            operation = GN_MVS_FAILURE_BUS_READ;
            break;
        case Z80_CANDIDATE_BUS_MEMORY_WRITE:
            site = GN_MVS_FAILURE_SITE_SOUND_MEMORY_WRITE;
            operation = GN_MVS_FAILURE_BUS_WRITE;
            break;
        case Z80_CANDIDATE_BUS_IO_READ:
            site = GN_MVS_FAILURE_SITE_SOUND_IO_READ;
            operation = GN_MVS_FAILURE_BUS_READ;
            break;
        case Z80_CANDIDATE_BUS_IO_WRITE:
            site = GN_MVS_FAILURE_SITE_SOUND_IO_WRITE;
            operation = GN_MVS_FAILURE_BUS_WRITE;
            break;
        case Z80_CANDIDATE_BUS_INTERRUPT_ACK:
            site = GN_MVS_FAILURE_SITE_SOUND_INTERRUPT_ACK;
            operation = GN_MVS_FAILURE_BUS_INTERRUPT_ACK;
            break;
    }
    const int is_first = sound->failure_reason == GN_MVS_FAILURE_REASON_NONE;
    gn_mvs_sound_record_failure(
        sound, GN_MVS_FAILURE_STAGE_BUS_ACCESS,
        GN_MVS_FAILURE_REASON_BUS_FAILURE,
        GN_MVS_FAILURE_STATUS_Z80_BUS_FAILURE, site,
        GN_MVS_FAILURE_CAUSE_SOUND_BUS_CALLBACK);
    if (is_first && site != GN_MVS_FAILURE_SITE_UNKNOWN &&
        operation != GN_MVS_FAILURE_BUS_UNKNOWN) {
        sound->failure_bus_valid = 1u;
        sound->failure_operation = (uint8_t)operation;
        sound->failure_address = address;
        sound->failure_width = 1u;
    }
    return 0;
}

static int gn_mvs_sound_ym_bus_failure(gn_mvs_sound *sound,
                                      z80_candidate_bus_kind kind,
                                      uint16_t address,
                                      ym2610_candidate_status status) {
    if (sound == NULL) return 0;
    const gn_mvs_failure_site site = kind == Z80_CANDIDATE_BUS_IO_READ
        ? GN_MVS_FAILURE_SITE_SOUND_IO_READ
        : GN_MVS_FAILURE_SITE_SOUND_IO_WRITE;
    const gn_mvs_failure_bus_operation operation =
        kind == Z80_CANDIDATE_BUS_IO_READ ? GN_MVS_FAILURE_BUS_READ
                                          : GN_MVS_FAILURE_BUS_WRITE;
    const int is_first = sound->failure_reason == GN_MVS_FAILURE_REASON_NONE;
    gn_mvs_sound_record_failure(
        sound, GN_MVS_FAILURE_STAGE_BUS_ACCESS,
        GN_MVS_FAILURE_REASON_BUS_FAILURE, gn_mvs_sound_ym_status(status),
        site, GN_MVS_FAILURE_CAUSE_YM2610_CALLBACK);
    if (is_first) {
        sound->failure_bus_valid = 1u;
        sound->failure_operation = (uint8_t)operation;
        sound->failure_address = address;
        sound->failure_width = 1u;
    }
    return 0;
}

static int gn_mvs_sound_sample_read(void *userdata, uint32_t access,
                                    uint32_t address, uint8_t *value);

static int gn_mvs_sound_sample_read(void *userdata, uint32_t access,
                                    uint32_t address, uint8_t *value) {
    gn_mvs_sound *sound = (gn_mvs_sound *)userdata;
    /* Selected normalized media has one ADPCM-A region. Pinned MAME
     * ymopn.cpp device_start maps absent ADPCM-B to that same region. */
    if (sound == NULL || value == NULL || sound->samples == NULL ||
        (access != YM2610_CANDIDATE_ACCESS_ADPCM_A &&
         access != YM2610_CANDIDATE_ACCESS_ADPCM_B) ||
        address >= sound->samples_size) {
        gn_mvs_sound_record_failure(
            sound, GN_MVS_FAILURE_STAGE_SOUND_CATCHUP,
            GN_MVS_FAILURE_REASON_INTERNAL_FAILURE,
            GN_MVS_FAILURE_STATUS_YM2610_CALLBACK_FAILURE,
            GN_MVS_FAILURE_SITE_YM2610_SAMPLE_READ,
            GN_MVS_FAILURE_CAUSE_YM2610_CALLBACK);
        return 1;
    }
    *value = sound->samples[address];
    return 0;
}

static void gn_mvs_sound_ym_irq(void *userdata, int asserted) {
    gn_mvs_sound *sound = (gn_mvs_sound *)userdata;
    sound->ym_irq = (uint8_t)(asserted != 0);
}

static int gn_mvs_sound_bus(void *userdata, z80_candidate_bus_kind kind,
                            uint16_t address, uint8_t *data) {
    gn_mvs_sound *sound = (gn_mvs_sound *)userdata;
    if (sound == NULL || data == NULL)
        return gn_mvs_sound_bus_failure(sound, kind, address);
#if defined(GLUEYNEO_SDK_TEST_HOOKS)
    if (sound->test_fail_bus != 0u &&
        (kind == Z80_CANDIDATE_BUS_IO_READ ||
         kind == Z80_CANDIDATE_BUS_IO_WRITE)) {
        sound->test_fail_bus = 0u;
        return gn_mvs_sound_bus_failure(sound, kind, address);
    }
#endif
    if (kind == Z80_CANDIDATE_BUS_MEMORY_READ ||
        kind == Z80_CANDIDATE_BUS_MEMORY_WRITE) {
        if (address >= UINT16_C(0xf800)) {
            const size_t offset = (size_t)(address - UINT16_C(0xf800));
            if (kind == Z80_CANDIDATE_BUS_MEMORY_READ) *data = sound->ram[offset];
            else sound->ram[offset] = *data;
            return 1;
        }
        size_t offset = 0u;
        if (!gn_mvs_sound_rom_offset(sound, address, &offset))
            return gn_mvs_sound_bus_failure(sound, kind, address);
        if (address < UINT16_C(0x8000) && sound->cart_selected == 0u) {
            /* S25n-S25p: a missing normalized BIOS is an unsupported source,
             * never permission to substitute cartridge bytes. */
            if (sound->bios_program == NULL || offset >= sound->bios_program_size)
                return gn_mvs_sound_bus_failure(sound, kind, address);
            if (kind == Z80_CANDIDATE_BUS_MEMORY_READ)
                *data = sound->bios_program[offset];
        } else if (kind == Z80_CANDIDATE_BUS_MEMORY_READ) {
            *data = sound->program[offset];
        }
        /* The mapped audio program is ROM; writes are discarded by this
         * read-only window, as with the source map's banked ROM entries. */
        return 1;
    }
    if (kind == Z80_CANDIDATE_BUS_IO_READ) {
        const uint8_t port = (uint8_t)address;
        if (port >= 4u && port <= 7u) {
            const ym2610_candidate_status status =
                ym2610_candidate_read(sound->ym, port - 4u, data);
            if (status != YM2610_CANDIDATE_OK)
                return gn_mvs_sound_ym_bus_failure(sound, kind, address, status);
            return 1;
        }
        if (port == 0u) {
            *data = sound->command;
            sound->command_pending = 0u;
            return 1;
        }
        const uint8_t port_low = (uint8_t)(port & 0x0fu);
        if (port_low >= 8u && port_low <= 11u) {
            const unsigned region = (unsigned)(port_low - 8u);
            sound->banks[region] = (uint8_t)(address >> 8);
            *data = 0u;
            return 1;
        }
        return gn_mvs_sound_bus_failure(sound, kind, address);
    }
    if (kind == Z80_CANDIDATE_BUS_IO_WRITE) {
        const uint8_t port = (uint8_t)address;
        if (port == 0u) {
            sound->command_pending = 0u;
            return 1;
        }
        if ((port & UINT8_C(0xef)) == UINT8_C(0x08)) {
            sound->nmi_enabled = (uint8_t)((port & UINT8_C(0x10)) == 0u);
            return 1;
        }
        if (port == UINT8_C(0x0c)) {
            sound->reply = *data;
            return 1;
        }
        if (port >= 4u && port <= 7u) {
            const ym2610_candidate_status status =
                ym2610_candidate_write(sound->ym, port - 4u, *data);
            if (status != YM2610_CANDIDATE_OK)
                return gn_mvs_sound_ym_bus_failure(sound, kind, address, status);
            return 1;
        }
        /* S31-S31e: the pinned audio I/O map leaves other writes on MAME's
         * default unmapped-write handler, which discards their data. A port
         * with no write target is not a transport failure. This is emulator-
         * differential behavior; reads retain their explicit boundary. */
        return 1;
    }
    if (kind == Z80_CANDIDATE_BUS_INTERRUPT_ACK) {
        *data = UINT8_C(0xff);
        return 1;
    }
    return gn_mvs_sound_bus_failure(sound, kind, address);
}

gn_status gn_mvs_sound_create(gn_mvs_sound *sound, const uint8_t *program,
                              size_t program_size) {
    if (sound == NULL || program == NULL || program_size < 0x20000u)
        return GN_STATUS_INVALID_MEDIA;
    memset(sound, 0, sizeof(*sound));
    sound->program = program;
    sound->program_size = program_size;
    const z80_candidate_status status = z80_candidate_create(
        gn_mvs_sound_bus, sound, &sound->cpu);
    if (status == Z80_CANDIDATE_OUT_OF_MEMORY) return GN_STATUS_OUT_OF_MEMORY;
    if (status != Z80_CANDIDATE_OK) return GN_STATUS_CPU_FAILURE;
    const ym2610_candidate_callbacks callbacks = {
        gn_mvs_sound_sample_read, NULL, gn_mvs_sound_ym_irq,
        (uint32_t)GN_MVS_SAMPLES_BYTES, (uint32_t)GN_MVS_SAMPLES_BYTES, 0u
    };
    const ym2610_candidate_status ym_status = ym2610_candidate_create(
        &callbacks, sound, &sound->ym);
    if (ym_status != YM2610_CANDIDATE_OK) {
        gn_mvs_sound_destroy(sound);
        return ym_status == YM2610_CANDIDATE_NO_MEMORY
            ? GN_STATUS_OUT_OF_MEMORY : GN_STATUS_CPU_FAILURE;
    }
    const gn_status reset_status = gn_mvs_sound_reset(sound);
    if (reset_status != GN_STATUS_OK) gn_mvs_sound_destroy(sound);
    return reset_status;
}

void gn_mvs_sound_destroy(gn_mvs_sound *sound) {
    if (sound == NULL) return;
    z80_candidate_destroy(sound->cpu);
    ym2610_candidate_destroy(sound->ym);
    sound->ym = NULL;
    sound->cpu = NULL;
    sound->program = NULL;
    sound->program_size = 0u;
}

gn_status gn_mvs_sound_reset(gn_mvs_sound *sound) {
    if (sound == NULL || sound->cpu == NULL || sound->program == NULL)
        return GN_STATUS_INVALID_STATE;
    memset(sound->ram, 0, sizeof(sound->ram));
    sound->banks[0] = UINT8_C(0x1e);
    sound->banks[1] = UINT8_C(0x0e);
    sound->banks[2] = UINT8_C(0x06);
    sound->banks[3] = UINT8_C(0x02);
    sound->command = 0u;
    sound->reply = 0u;
    sound->command_pending = 0u;
    sound->nmi_enabled = 0u;
    sound->ym_irq = 0u;
    /* S25r: HC259 reset clears output5, selecting the audio BIOS. Slot-init
     * entry1 (S25o) is not the reset source. Missing BIOS stays unsupported. */
    sound->cart_selected = 0u;
    sound->main_clock_remainder = 0u;
    sound->failed = 0u;
    sound->failure_stage = 0u;
    sound->failure_reason = 0u;
    sound->failure_status = GN_MVS_FAILURE_STATUS_UNKNOWN;
    sound->failure_site = GN_MVS_FAILURE_SITE_UNKNOWN;
    sound->failure_cause = GN_MVS_FAILURE_CAUSE_UNKNOWN;
    sound->failure_bus_valid = 0u;
    sound->failure_operation = GN_MVS_FAILURE_BUS_UNKNOWN;
    sound->failure_address = 0u;
    sound->failure_width = 0u;
#if defined(GLUEYNEO_SDK_TEST_HOOKS)
    sound->test_fail_bus = 0u;
    sound->test_fail_tick_limit = 0u;
#endif
    const ym2610_candidate_status ym_status =
        ym2610_candidate_reset(sound->ym);
    if (ym_status != YM2610_CANDIDATE_OK) {
        gn_mvs_sound_record_failure(sound, GN_MVS_FAILURE_STAGE_SOUND_CATCHUP,
                                    GN_MVS_FAILURE_REASON_INTERNAL_FAILURE,
                                    gn_mvs_sound_ym_status(ym_status),
                                    GN_MVS_FAILURE_SITE_SOUND_RESET,
                                    GN_MVS_FAILURE_CAUSE_YM2610_CALLBACK);
        sound->failed = 1u;
        return GN_STATUS_CPU_FAILURE;
    }
    const z80_candidate_status status = z80_candidate_reset(sound->cpu);
    if (status != Z80_CANDIDATE_OK) {
        gn_mvs_sound_record_failure(sound, GN_MVS_FAILURE_STAGE_SOUND_CATCHUP,
                                    GN_MVS_FAILURE_REASON_INVALID_STATE,
                                    gn_mvs_sound_z80_status(status),
                                    GN_MVS_FAILURE_SITE_SOUND_RESET,
                                    GN_MVS_FAILURE_CAUSE_Z80_RESET);
        sound->failed = 1u;
        return GN_STATUS_CPU_FAILURE;
    }
    return GN_STATUS_OK;
}

gn_status gn_mvs_sound_advance(gn_mvs_sound *sound, uint64_t main_cycles) {
    if (sound == NULL || sound->cpu == NULL || sound->failed != 0u)
        return GN_STATUS_CPU_FAILURE;
    if (main_cycles > UINT64_MAX - sound->main_clock_remainder) {
        sound->failed = 1u;
        gn_mvs_sound_record_failure(sound, GN_MVS_FAILURE_STAGE_SOUND_CATCHUP,
                                    GN_MVS_FAILURE_REASON_CLOCK_OVERFLOW,
                                    GN_MVS_FAILURE_STATUS_UNKNOWN,
                                    GN_MVS_FAILURE_SITE_SOUND_TICK,
                                    GN_MVS_FAILURE_CAUSE_Z80_TICK);
        return GN_STATUS_CPU_FAILURE;
    }
    /* S25q with S9/S9b: master/2 main, master/6 audio. Emulator
     * differential clock contract; not a physical timing qualification. */
    const uint64_t scaled = main_cycles + sound->main_clock_remainder;
    const uint64_t ticks = scaled / UINT64_C(3);
    sound->main_clock_remainder = (uint8_t)(scaled % UINT64_C(3));
#if defined(GLUEYNEO_SDK_TEST_HOOKS)
    if (sound->test_fail_tick_limit != 0u && ticks != 0u) {
        sound->test_fail_tick_limit = 0u;
        sound->failed = 1u;
        gn_mvs_sound_record_failure(sound, GN_MVS_FAILURE_STAGE_SOUND_CATCHUP,
                                    GN_MVS_FAILURE_REASON_CYCLE_LIMIT,
                                    GN_MVS_FAILURE_STATUS_Z80_CYCLE_LIMIT,
                                    GN_MVS_FAILURE_SITE_SOUND_TICK,
                                    GN_MVS_FAILURE_CAUSE_Z80_TICK);
        return GN_STATUS_CPU_FAILURE;
    }
#endif
    for (uint64_t tick = 0u; tick < ticks; ++tick) {
        /* Pinned neogeo.h: YM master/3, Z80 master/6. Advance the old
         * register/timer state to the Z80 bus edge before servicing it.
         * MAX fidelity generates at most one sample per two input clocks;
         * discard locally until a separate audio-output contract exists. */
        int32_t samples[3];
        size_t produced = 0u;
        const ym2610_candidate_status ym_status =
            ym2610_candidate_clock(sound->ym, 2u, samples, 1u, &produced);
        if (ym_status != YM2610_CANDIDATE_OK) {
            sound->failed = 1u;
            gn_mvs_sound_record_failure(sound, GN_MVS_FAILURE_STAGE_SOUND_CATCHUP,
                                        GN_MVS_FAILURE_REASON_INTERNAL_FAILURE,
                                        gn_mvs_sound_ym_status(ym_status),
                                        GN_MVS_FAILURE_SITE_SOUND_TICK,
                                        GN_MVS_FAILURE_CAUSE_YM2610_CALLBACK);
            return GN_STATUS_CPU_FAILURE;
        }
        z80_candidate_tick_result result;
        const z80_candidate_status status = z80_candidate_tick(
            sound->cpu, sound->ym_irq != 0u,
            sound->command_pending != 0u && sound->nmi_enabled != 0u,
            &result);
        if (status != Z80_CANDIDATE_OK) {
            sound->failed = 1u;
            if (status == Z80_CANDIDATE_CYCLE_LIMIT) {
                gn_mvs_sound_record_failure(
                    sound, GN_MVS_FAILURE_STAGE_SOUND_CATCHUP,
                    GN_MVS_FAILURE_REASON_CYCLE_LIMIT,
                    gn_mvs_sound_z80_status(status),
                    GN_MVS_FAILURE_SITE_SOUND_TICK,
                    GN_MVS_FAILURE_CAUSE_Z80_TICK);
            } else if (status == Z80_CANDIDATE_BUS_FAILURE) {
                gn_mvs_sound_record_failure(
                    sound, GN_MVS_FAILURE_STAGE_BUS_ACCESS,
                    GN_MVS_FAILURE_REASON_BUS_FAILURE,
                    gn_mvs_sound_z80_status(status),
                    GN_MVS_FAILURE_SITE_SOUND_TICK,
                    GN_MVS_FAILURE_CAUSE_Z80_TICK);
            } else {
                gn_mvs_sound_record_failure(
                    sound, GN_MVS_FAILURE_STAGE_SOUND_CATCHUP,
                    GN_MVS_FAILURE_REASON_INVALID_STATE,
                    gn_mvs_sound_z80_status(status),
                    GN_MVS_FAILURE_SITE_SOUND_TICK,
                    GN_MVS_FAILURE_CAUSE_Z80_TICK);
            }
            return GN_STATUS_CPU_FAILURE;
        }
    }
    return GN_STATUS_OK;
}

int gn_mvs_sound_write_command(gn_mvs_sound *sound, uint32_t address,
                               uint8_t command) {
    if (sound == NULL || sound->cpu == NULL ||
        (address & ~UINT32_C(0x01fffe)) != UINT32_C(0x320000)) return 0;
    sound->command = command;
    sound->command_pending = 1u;
    return 1;
}

int gn_mvs_sound_read_reply(const gn_mvs_sound *sound, uint32_t address,
                            uint8_t *reply) {
    if (sound == NULL || reply == NULL ||
        (address & ~UINT32_C(0x01fffe)) != UINT32_C(0x320000)) return 0;
    *reply = sound->reply;
    return 1;
}
