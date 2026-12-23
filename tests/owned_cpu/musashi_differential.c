/* SPDX-License-Identifier: MIT */
/* Test-only Musashi differential.
 *
 * Runs the owned MC68000 core and the pinned Musashi adapter over one bounded,
 * deterministic one-instruction case set on identical sparse RAM, and compares
 * the architectural result: D0-D7, A0-A7, PC, SR and every RAM word. Cycle
 * comparison is exclusion-driven; each listed exclusion must fire.
 *
 * The executable compiles its own copies of cpu.c, cpu_adapter.c, m68kcpu.c
 * and m68kops.c and is never linked into the runtime, the installed SDK or a
 * release artifact. Evidence class: Musashi-derived comparison; agreement
 * locates disagreements and is not hardware truth.
 */
#include "cpu.h"
#include "cpu_adapter.h"

#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define PROGRAM_ADDRESS UINT32_C(0x1000)
#define PROGRAM_WORDS 8u
#define DATA_ADDRESS UINT32_C(0x1100)
#define DATA_WORDS 128u
#define STACK_ADDRESS UINT32_C(0x1ff0)
#define STACK_WORDS 8u
#define VECTOR_WORDS 4u
#define RAM_EXTRA_WORDS 64u
#define RAM_CAPACITY (VECTOR_WORDS + PROGRAM_WORDS + DATA_WORDS + STACK_WORDS + RAM_EXTRA_WORDS)
#define MAX_EXCLUSIONS 128u
#define MAX_FIELD 16u
#define MAX_REASON 192u
#define EXCLUSION_FILE_LIMIT (256u * 1024u)
#define MAX_REQUIRED_FAMILIES 16u

typedef struct {
    uint32_t address;
    uint16_t value;
} ram_word;

typedef struct {
    ram_word words[RAM_CAPACITY];
    size_t count;
    int full;
} sparse_ram;

typedef struct {
    const char *family;
    uint16_t program[PROGRAM_WORDS];
    size_t program_count;
    uint16_t sr;
    uint32_t data[8];
    uint32_t address[7];
    uint32_t usp;
    uint32_t ssp;
} differential_case;

typedef struct {
    int all;
    uint16_t opcode;
    char field[MAX_FIELD];
    char reason[MAX_REASON];
    unsigned long used;
} exclusion;

typedef struct {
    exclusion entries[MAX_EXCLUSIONS];
    size_t count;
} exclusion_set;

typedef struct {
    const char *name;
    unsigned long compared;
} family_coverage;

typedef struct {
    exclusion_set exclusions;
    family_coverage coverage[MAX_REQUIRED_FAMILIES];
    size_t coverage_count;
    unsigned long cases;
    unsigned long compared;
    unsigned long not_admitted;
    unsigned long exceptions;
    unsigned long mismatches;
    int mutate_owned_sr;
    int mutated;
} run_context;

static const uint32_t data_seeds[8] = {
    UINT32_C(0x00000000), UINT32_C(0xffffffff), UINT32_C(0x80000000),
    UINT32_C(0x00000001), UINT32_C(0x0000ffff), UINT32_C(0x12345678),
    UINT32_C(0x00008000), UINT32_C(0xfffffffe)};

static const uint16_t stack_seed[STACK_WORDS] = {
    UINT16_C(0xaaaa), UINT16_C(0x5555), UINT16_C(0x1234), UINT16_C(0x5678),
    UINT16_C(0x1008), UINT16_C(0x0000), UINT16_C(0x100a), UINT16_C(0x0000)};

static const uint16_t filler_seed[PROGRAM_WORDS] = {
    UINT16_C(0x8000), UINT16_C(0x0001), UINT16_C(0xffff), UINT16_C(0x0000),
    UINT16_C(0x1234), UINT16_C(0x5678), UINT16_C(0x9abc), UINT16_C(0xdef0)};

static const char *const required_families[] = {
    "move_pc_indexed_to_displacement",
    "test_byte_data_alterable_memory",
    "clear_byte_data_alterable_memory",
    "bit_static_to_data_register",
    "move_word_address_register_to_memory",
    "move",
    "add",
    "sub",
    "logic",
    "shift",
    "control_flow",
    "bcd",
    "multiply_divide"};

/* ----------------------------- sparse RAM ----------------------------- */

static ram_word *ram_find(sparse_ram *ram, uint32_t address) {
    for (size_t index = 0u; index < ram->count; ++index) {
        if (ram->words[index].address == address) return &ram->words[index];
    }
    return NULL;
}

static ram_word *ram_ensure(sparse_ram *ram, uint32_t address) {
    ram_word *word = ram_find(ram, address);
    if (word != NULL) return word;
    if (ram->count >= RAM_CAPACITY) {
        ram->full = 1;
        return NULL;
    }
    word = &ram->words[ram->count++];
    word->address = address;
    word->value = 0u;
    return word;
}

static void ram_set(sparse_ram *ram, uint32_t address, uint16_t value) {
    ram_word *word = ram_ensure(ram, address);
    if (word != NULL) word->value = value;
}

static uint16_t ram_get(const sparse_ram *ram, uint32_t address) {
    for (size_t index = 0u; index < ram->count; ++index) {
        if (ram->words[index].address == address) return ram->words[index].value;
    }
    return 0u;
}

static int ram_read16(void *userdata, uint32_t address, uint16_t *value) {
    sparse_ram *ram = userdata;
    if (value == NULL || (address & 1u) != 0u) return 0;
    *value = ram_get(ram, address);
    return 1;
}

static int ram_write16(void *userdata, uint32_t address, uint16_t value) {
    sparse_ram *ram = userdata;
    if ((address & 1u) != 0u) return 0;
    ram_set(ram, address, value);
    return ram->full == 0 ? 1 : 0;
}

static int ram_read8(void *userdata, uint32_t address, uint8_t *value) {
    sparse_ram *ram = userdata;
    if (value == NULL) return 0;
    uint16_t word = ram_get(ram, address & ~UINT32_C(1));
    *value = (address & 1u) != 0u ? (uint8_t)(word & 0xffu)
                                  : (uint8_t)(word >> 8);
    return 1;
}

static int ram_write8(void *userdata, uint32_t address, uint8_t value) {
    sparse_ram *ram = userdata;
    uint32_t aligned = address & ~UINT32_C(1);
    uint16_t word = ram_get(ram, aligned);
    if ((address & 1u) != 0u) {
        word = (uint16_t)((word & UINT16_C(0xff00)) | value);
    } else {
        word = (uint16_t)((word & UINT16_C(0x00ff)) | ((uint16_t)value << 8));
    }
    ram_set(ram, aligned, word);
    return ram->full == 0 ? 1 : 0;
}

static int musashi_read(void *userdata, uint32_t address, unsigned width,
                        uint32_t *value) {
    sparse_ram *ram = userdata;
    if (value == NULL) return 0;
    if (width == 4u) {
        uint16_t high = ram_get(ram, address);
        uint16_t low = ram_get(ram, address + 2u);
        *value = ((uint32_t)high << 16) | (uint32_t)low;
        return 1;
    }
    if (width == 2u) {
        *value = ram_get(ram, address);
        return 1;
    }
    if (width == 1u) {
        uint16_t word = ram_get(ram, address & ~UINT32_C(1));
        *value = (address & 1u) != 0u ? (uint32_t)(word & 0xffu)
                                      : (uint32_t)(word >> 8);
        return 1;
    }
    return 0;
}

static int musashi_write(void *userdata, uint32_t address, unsigned width,
                         uint32_t value) {
    sparse_ram *ram = userdata;
    if (width == 4u) {
        ram_set(ram, address, (uint16_t)(value >> 16));
        ram_set(ram, address + 2u, (uint16_t)(value & 0xffffu));
    } else if (width == 2u) {
        ram_set(ram, address, (uint16_t)value);
    } else if (width == 1u) {
        uint32_t aligned = address & ~UINT32_C(1);
        uint16_t word = ram_get(ram, aligned);
        if ((address & 1u) != 0u) {
            word = (uint16_t)((word & UINT16_C(0xff00)) | (value & 0xffu));
        } else {
            word = (uint16_t)((word & UINT16_C(0x00ff)) |
                              (((uint16_t)value & 0xffu) << 8));
        }
        ram_set(ram, aligned, word);
    } else {
        return 0;
    }
    return ram->full == 0 ? 1 : 0;
}

static void *allocate_memory(void *userdata, size_t bytes) {
    (void)userdata;
    return malloc(bytes);
}

static void release_memory(void *userdata, void *allocation) {
    (void)userdata;
    free(allocation);
}

static uint16_t seeded_word(size_t index) {
    switch (index % 8u) {
        case 0u: return UINT16_C(0x1008);
        case 1u: return UINT16_C(0x0000);
        case 2u: return UINT16_C(0x8000);
        case 3u: return UINT16_C(0x0001);
        case 4u: return UINT16_C(0xffff);
        case 5u: return UINT16_C(0x0000);
        case 6u: return UINT16_C(0x1234);
        default: return (uint16_t)(UINT16_C(0x9e37) + (uint16_t)(index * 257u));
    }
}

static void seed_ram(sparse_ram *ram, const differential_case *input) {
    memset(ram, 0, sizeof(*ram));
    /* Reset vectors: initial SSP 0x2000, initial PC 0x1000. */
    ram_set(ram, UINT32_C(0x0000), UINT16_C(0x0000));
    ram_set(ram, UINT32_C(0x0002), UINT16_C(0x2000));
    ram_set(ram, UINT32_C(0x0004), UINT16_C(0x0000));
    ram_set(ram, UINT32_C(0x0006), UINT16_C(0x1000));
    for (size_t index = 0u; index < PROGRAM_WORDS; ++index) {
        uint16_t word = index < input->program_count ? input->program[index]
                                                     : filler_seed[index];
        ram_set(ram, PROGRAM_ADDRESS + (uint32_t)(index * 2u), word);
    }
    for (size_t index = 0u; index < DATA_WORDS; ++index) {
        ram_set(ram, DATA_ADDRESS + (uint32_t)(index * 2u), seeded_word(index));
    }
    for (size_t index = 0u; index < STACK_WORDS; ++index) {
        ram_set(ram, STACK_ADDRESS + (uint32_t)(index * 2u), stack_seed[index]);
    }
}

/* --------------------------- exclusions --------------------------- */

static const char *find_field(const char *start, const char *end,
                              const char *key, char *out, size_t capacity) {
    const char *found = strstr(start, key);
    if (found == NULL || found >= end) return NULL;
    const char *colon = strchr(found, ':');
    if (colon == NULL || colon >= end) return NULL;
    const char *quote = strchr(colon, '"');
    if (quote == NULL || quote >= end) return NULL;
    const char *close = strchr(quote + 1, '"');
    if (close == NULL || close >= end) return NULL;
    size_t length = (size_t)(close - (quote + 1));
    if (length == 0u || length >= capacity) return NULL;
    memcpy(out, quote + 1, length);
    out[length] = '\0';
    return close + 1;
}

static int exclusion_order(const exclusion *entry) {
    return entry->all ? 0 : 1;
}

static int exclusion_compare(const exclusion *left, const exclusion *right) {
    if (exclusion_order(left) != exclusion_order(right)) {
        return exclusion_order(left) < exclusion_order(right) ? -1 : 1;
    }
    if (!left->all && left->opcode != right->opcode) {
        return left->opcode < right->opcode ? -1 : 1;
    }
    return strcmp(left->field, right->field);
}

static int load_exclusions(const char *path, exclusion_set *set) {
    FILE *file = fopen(path, "rb");
    if (file == NULL) {
        fprintf(stderr, "cannot open exclusions: %s\n", path);
        return 0;
    }
    char *text = malloc(EXCLUSION_FILE_LIMIT + 1u);
    if (text == NULL) {
        fclose(file);
        return 0;
    }
    size_t length = fread(text, 1u, EXCLUSION_FILE_LIMIT + 1u, file);
    fclose(file);
    if (length > EXCLUSION_FILE_LIMIT) {
        fprintf(stderr, "exclusions file exceeds the bounded limit\n");
        free(text);
        return 0;
    }
    text[length] = '\0';
    if (strstr(text, "\"schema\"") == NULL || strstr(text, "\"exclusions\"") == NULL) {
        fprintf(stderr, "exclusions file lacks schema or exclusion list\n");
        free(text);
        return 0;
    }
    const char *cursor = text;
    set->count = 0u;
    for (;;) {
        const char *start = strstr(cursor, "\"opcode\"");
        if (start == NULL) break;
        const char *end = strchr(start, '}');
        if (end == NULL) {
            fprintf(stderr, "malformed exclusion object\n");
            free(text);
            return 0;
        }
        if (set->count >= MAX_EXCLUSIONS) {
            fprintf(stderr, "too many exclusions\n");
            free(text);
            return 0;
        }
        exclusion *entry = &set->entries[set->count];
        memset(entry, 0, sizeof(*entry));
        char opcode[16];
        char field[MAX_FIELD];
        char reason[MAX_REASON];
        if (find_field(start, end, "\"opcode\"", opcode, sizeof(opcode)) == NULL ||
            find_field(start, end, "\"field\"", field, sizeof(field)) == NULL ||
            find_field(start, end, "\"reason\"", reason, sizeof(reason)) == NULL) {
            fprintf(stderr, "malformed exclusion fields\n");
            free(text);
            return 0;
        }
        entry->all = strcmp(opcode, "*") == 0;
        if (!entry->all) {
            unsigned int value = 0u;
            char tail = '\0';
            if (sscanf(opcode, "0x%4x%c", &value, &tail) != 1) {
                fprintf(stderr, "malformed exclusion opcode: %s\n", opcode);
                free(text);
                return 0;
            }
            entry->opcode = (uint16_t)value;
        }
        if (strcmp(field, "registers") != 0 && strcmp(field, "sr") != 0 &&
            strcmp(field, "pc") != 0 && strcmp(field, "ram") != 0 &&
            strcmp(field, "cycles") != 0 &&
            strcmp(field, "undefined_flags") != 0) {
            fprintf(stderr, "unknown exclusion field: %s\n", field);
            free(text);
            return 0;
        }
        memcpy(entry->field, field, strlen(field) + 1u);
        memcpy(entry->reason, reason, strlen(reason) + 1u);
        if (set->count > 0u &&
            exclusion_compare(&set->entries[set->count - 1u], entry) >= 0) {
            fprintf(stderr, "exclusions are not sorted or contain a duplicate\n");
            free(text);
            return 0;
        }
        ++set->count;
        cursor = end + 1;
    }
    free(text);
    return 1;
}

static int is_bcd_opcode(uint16_t opcode) {
    uint16_t family = opcode & UINT16_C(0xf1f0);
    return family == UINT16_C(0xc100) || family == UINT16_C(0x8100);
}

static int excluded(exclusion_set *set, uint16_t opcode, const char *field) {
    for (size_t index = 0u; index < set->count; ++index) {
        exclusion *entry = &set->entries[index];
        if (strcmp(entry->field, field) != 0) continue;
        if (entry->all || entry->opcode == opcode) {
            entry->used += 1u;
            return 1;
        }
    }
    return 0;
}

/* --------------------------- case runner --------------------------- */

static void case_defaults(differential_case *input, const char *family) {
    memset(input, 0, sizeof(*input));
    input->family = family;
    input->sr = UINT16_C(0x2700);
    for (size_t index = 0u; index < 8u; ++index) input->data[index] = data_seeds[index];
    input->address[0] = UINT32_C(0x1100);
    input->address[1] = UINT32_C(0x1110);
    input->address[2] = UINT32_C(0x1120);
    input->address[3] = UINT32_C(0x1130);
    input->address[4] = UINT32_C(0x1140);
    input->address[5] = UINT32_C(0x1150);
    input->address[6] = UINT32_C(0x1160);
    input->usp = UINT32_C(0x2100);
    input->ssp = UINT32_C(0x2000);
}

static void case_word(differential_case *input, uint16_t word) {
    if (input->program_count < PROGRAM_WORDS) {
        input->program[input->program_count++] = word;
    }
}

static void coverage_add(run_context *context, const char *family) {
    for (size_t index = 0u; index < context->coverage_count; ++index) {
        if (strcmp(context->coverage[index].name, family) == 0) {
            context->coverage[index].compared += 1u;
            return;
        }
    }
}

static void report_mismatch(unsigned long index, const char *family,
                            uint16_t opcode, const char *field,
                            uint32_t expected, uint32_t actual) {
    printf("MISMATCH %lu %s opcode=%04x %s expected=%08x actual=%08x\n", index,
           family, (unsigned)opcode, field, (unsigned)expected,
           (unsigned)actual);
}

static void report_ram_mismatch(unsigned long index, const char *family,
                                uint32_t address, uint16_t expected,
                                uint16_t actual) {
    printf("MISMATCH %lu %s ram address=%04x expected=%04x actual=%04x\n",
           index, family, (unsigned)address, (unsigned)expected,
           (unsigned)actual);
}

static int run_case(run_context *context, const differential_case *input) {
    unsigned long index = context->cases++;
    uint16_t opcode = input->program_count > 0u ? input->program[0] : 0u;
    sparse_ram owned_ram;
    sparse_ram musashi_ram;
    seed_ram(&owned_ram, input);
    seed_ram(&musashi_ram, input);

    owned_cpu *owned = NULL;
    owned_cpu_bus owned_bus = {&owned_ram, ram_read16, ram_write16, ram_write8,
                               ram_read8};
    owned_cpu_allocator owned_allocator = {NULL, allocate_memory, release_memory};
    if (owned_cpu_create(OWNED_CPU_MODEL_MC68000, owned_bus, owned_allocator,
                         &owned) != OWNED_CPU_OK ||
        owned_cpu_reset(owned) != OWNED_CPU_OK) {
        fprintf(stderr, "cannot create/reset owned CPU for case %lu\n", index);
        return 0;
    }
    owned_cpu_run_result owned_reset = owned_cpu_run(owned, UINT64_C(1));
    if (owned_reset.reason != OWNED_CPU_BUDGET ||
        owned_reset.elapsed_cycles != UINT64_C(40)) {
        fprintf(stderr, "unexpected owned reset event for case %lu\n", index);
        owned_cpu_destroy(owned);
        return 0;
    }
    owned_cpu_state seed;
    if (owned_cpu_capture_state(owned, &seed) != OWNED_CPU_OK) {
        fprintf(stderr, "cannot capture owned seed state for case %lu\n", index);
        owned_cpu_destroy(owned);
        return 0;
    }
    for (size_t reg = 0u; reg < 8u; ++reg) {
        seed.data_registers[reg] = input->data[reg];
        if (reg < 7u) seed.address_registers[reg] = input->address[reg];
    }
    seed.address_registers[7] = (input->sr & UINT16_C(0x2000)) != 0u
                                    ? input->ssp
                                    : input->usp;
    seed.usp = input->usp;
    seed.ssp = input->ssp;
    seed.sr = input->sr;
    seed.pc = PROGRAM_ADDRESS;
    seed.previous_pc = PROGRAM_ADDRESS;
    seed.fault_pc = 0u;
    seed.instruction_register = 0u;
    seed.stopped = 0u;
    seed.irq_level = 0u;
    seed.irq7_pending = 0u;
    seed.reset_pending = 0u;
    seed.last_exception_vector = 0u;
    seed.instructions = 0u;
    seed.instruction_cycles = 0u;
    seed.reset_cycles = 40u;
    seed.exception_cycles = 0u;
    seed.idle_cycles = 0u;
    seed.total_cycles = 40u;
    seed.reset_signal_events = 0u;
    if (owned_cpu_apply_state(owned, &seed) != OWNED_CPU_OK) {
        fprintf(stderr, "cannot seed owned CPU for case %lu (sr=%04x ssp=%08x)\n",
                index, (unsigned)input->sr, (unsigned)input->ssp);
        owned_cpu_destroy(owned);
        return 0;
    }
    owned_cpu_run_result owned_result = owned_cpu_run(owned, UINT64_C(1));
    if (owned_result.reason == OWNED_CPU_UNSUPPORTED_OPCODE) {
        context->not_admitted += 1u;
        owned_cpu_destroy(owned);
        return 1;
    }
    if (owned_result.reason != OWNED_CPU_BUDGET) {
        context->exceptions += 1u;
        report_mismatch(index, input->family, opcode, "owned_status",
                        (uint32_t)OWNED_CPU_BUDGET,
                        (uint32_t)owned_result.reason);
        context->mismatches += 1u;
        owned_cpu_destroy(owned);
        return 1;
    }
    owned_cpu_observation owned_state;
    if (owned_cpu_observe(owned, &owned_state) != OWNED_CPU_OK) {
        fprintf(stderr, "cannot observe owned CPU for case %lu\n", index);
        owned_cpu_destroy(owned);
        return 0;
    }
    owned_cpu_destroy(owned);

    cpu_instance *musashi = NULL;
    cpu_bus musashi_bus = {&musashi_ram, musashi_read, musashi_write};
    cpu_allocator musashi_allocator = {NULL, allocate_memory, release_memory};
    if (cpu_create(68000u, musashi_bus, musashi_allocator, &musashi) !=
            CPU_STATUS_OK ||
        cpu_reset(musashi) != CPU_STATUS_OK) {
        fprintf(stderr, "cannot create/reset Musashi for case %lu\n", index);
        return 0;
    }
    cpu_run_result musashi_reset = cpu_run(musashi, 1);
    if (musashi_reset.reason != CPU_STATUS_BUDGET ||
        musashi_reset.elapsed != UINT64_C(40)) {
        fprintf(stderr, "unexpected Musashi reset event for case %lu\n", index);
        cpu_destroy(musashi);
        return 0;
    }
    cpu_guest_state guest;
    memset(&guest, 0, sizeof(guest));
    guest.version = CPU_GUEST_STATE_VERSION;
    guest.size = (uint32_t)sizeof(guest);
    guest.model = 68000u;
    for (size_t reg = 0u; reg < 8u; ++reg) {
        guest.dar[reg] = input->data[reg];
        if (reg < 7u) guest.dar[8u + reg] = input->address[reg];
    }
    guest.dar[15] = (input->sr & UINT16_C(0x2000)) != 0u ? input->ssp
                                                        : input->usp;
    guest.sp[0] = input->usp;
    guest.sp[4] = input->ssp;
    guest.sp[6] = input->ssp;
    guest.pc = PROGRAM_ADDRESS;
    guest.ppc = PROGRAM_ADDRESS;
    guest.s_flag = (input->sr & UINT16_C(0x2000)) != 0u ? 4u : 0u;
    guest.int_mask = input->sr & UINT16_C(0x0700);
    guest.x_flag = (input->sr & UINT16_C(0x0010)) != 0u ? 0x100u : 0u;
    guest.n_flag = (input->sr & UINT16_C(0x0008)) != 0u ? 0x80u : 0u;
    guest.not_z_flag = (input->sr & UINT16_C(0x0004)) != 0u ? 0u : 1u;
    guest.v_flag = (input->sr & UINT16_C(0x0002)) != 0u ? 0x80u : 0u;
    guest.c_flag = (input->sr & UINT16_C(0x0001)) != 0u ? 0x100u : 0u;
    guest.pref_addr = PROGRAM_ADDRESS + 2u;
    guest.pref_data = 0u;
    if (cpu_restore(musashi, &guest) != CPU_STATUS_OK) {
        fprintf(stderr, "cannot seed Musashi for case %lu\n", index);
        cpu_destroy(musashi);
        return 0;
    }
    cpu_run_result musashi_result = cpu_run(musashi, 1);
    if (musashi_result.reason != CPU_STATUS_BUDGET) {
        report_mismatch(index, input->family, opcode, "musashi_status",
                        (uint32_t)CPU_STATUS_BUDGET,
                        (uint32_t)musashi_result.reason);
        context->mismatches += 1u;
        cpu_destroy(musashi);
        return 1;
    }
    cpu_observation musashi_state;
    if (cpu_inspect(musashi, &musashi_state) != CPU_STATUS_OK) {
        fprintf(stderr, "cannot inspect Musashi for case %lu\n", index);
        cpu_destroy(musashi);
        return 0;
    }
    cpu_destroy(musashi);

    if (context->mutate_owned_sr != 0 && context->mutated == 0) {
        owned_state.sr ^= UINT16_C(0x0001);
        context->mutated = 1;
    }
    context->compared += 1u;
    coverage_add(context, input->family);
    unsigned long case_mismatches = 0u;
    if (!excluded(&context->exclusions, opcode, "registers")) {
        for (size_t reg = 0u; reg < 8u; ++reg) {
            if (owned_state.data_registers[reg] != musashi_state.registers[reg]) {
                report_mismatch(index, input->family, opcode, "data_register",
                                musashi_state.registers[reg],
                                owned_state.data_registers[reg]);
                ++case_mismatches;
            }
            if (owned_state.address_registers[reg] !=
                musashi_state.registers[8u + reg]) {
                report_mismatch(index, input->family, opcode, "address_register",
                                musashi_state.registers[8u + reg],
                                owned_state.address_registers[reg]);
                ++case_mismatches;
            }
        }
    }
    if (!excluded(&context->exclusions, opcode, "pc") &&
        owned_state.pc != musashi_state.pc) {
        report_mismatch(index, input->family, opcode, "pc", musashi_state.pc,
                        owned_state.pc);
        ++case_mismatches;
    }
    if (!excluded(&context->exclusions, opcode, "sr")) {
        uint16_t sr_mask = UINT16_C(0xffff);
        /* ABCD/SBCD define only X and C; N, Z and V are undefined. */
        if (is_bcd_opcode(opcode) &&
            excluded(&context->exclusions, opcode, "undefined_flags")) {
            sr_mask = UINT16_C(0x0011);
        }
        if ((owned_state.sr & sr_mask) != (musashi_state.sr & sr_mask)) {
            report_mismatch(index, input->family, opcode, "sr",
                            musashi_state.sr, owned_state.sr);
            ++case_mismatches;
        }
    }
    if (!excluded(&context->exclusions, opcode, "ram")) {
        for (size_t word = 0u; word < owned_ram.count; ++word) {
            uint32_t address = owned_ram.words[word].address;
            uint16_t expected = owned_ram.words[word].value;
            uint16_t actual = ram_get(&musashi_ram, address);
            if (expected != actual) {
                report_ram_mismatch(index, input->family, address, expected,
                                    actual);
                ++case_mismatches;
            }
        }
        for (size_t word = 0u; word < musashi_ram.count; ++word) {
            uint32_t address = musashi_ram.words[word].address;
            if (ram_find(&owned_ram, address) == NULL &&
                musashi_ram.words[word].value != 0u) {
                report_ram_mismatch(index, input->family, address, 0u,
                                    musashi_ram.words[word].value);
                ++case_mismatches;
            }
        }
    }
    if (!excluded(&context->exclusions, opcode, "cycles") &&
        owned_result.elapsed_cycles != musashi_result.elapsed) {
        report_mismatch(index, input->family, opcode, "cycles",
                        (uint32_t)musashi_result.elapsed,
                        (uint32_t)owned_result.elapsed_cycles);
        ++case_mismatches;
    }
    if (owned_ram.full != 0 || musashi_ram.full != 0) {
        report_mismatch(index, input->family, opcode, "ram_capacity", 0u, 1u);
        ++case_mismatches;
    }
    context->mismatches += case_mismatches;
    return 1;
}

/* --------------------------- case generation --------------------------- */

static void generate_move_pc_indexed(run_context *context) {
    static const uint16_t sizes[3] = {UINT16_C(0x1000), UINT16_C(0x3000),
                                      UINT16_C(0x2000)};
    for (size_t width = 0u; width < 3u; ++width) {
        for (uint16_t destination = 0u; destination <= 7u; destination += 7u) {
            for (int displacement = 0; displacement <= 1; ++displacement) {
                differential_case input;
                case_defaults(&input, "move_pc_indexed_to_displacement");
                case_word(&input, (uint16_t)(sizes[width] | (destination << 9) |
                                             UINT16_C(0x017b)));
                case_word(&input, UINT16_C(0xa800)); /* A2.L, +4, no displacement */
                case_word(&input, (uint16_t)(displacement == 0 ? 0u : 2u));
                if (destination == 7u) {
                    input.ssp = UINT32_C(0x1100);
                } else {
                    input.address[destination] = UINT32_C(0x1100);
                }
                input.address[2] = UINT32_C(0x0004);
                if (!run_case(context, &input)) return;
            }
            /* Odd byte source through a word index and a negative displacement. */
            differential_case byte_case;
            case_defaults(&byte_case, "move_pc_indexed_to_displacement");
            case_word(&byte_case, (uint16_t)(UINT16_C(0x1000) |
                                             (destination << 9) |
                                             UINT16_C(0x017b)));
            case_word(&byte_case, UINT16_C(0x10ff)); /* D1.W, -1 */
            case_word(&byte_case, UINT16_C(0x0000));
            if (destination == 7u) {
                byte_case.ssp = UINT32_C(0x1100);
            } else {
                byte_case.address[destination] = UINT32_C(0x1100);
            }
            if (!run_case(context, &byte_case)) return;
        }
    }
}

static void generate_tst_clr(run_context *context) {
    static const struct {
        uint16_t base;
        const char *family;
    } operations[2] = {
        {UINT16_C(0x4a10), "test_byte_data_alterable_memory"},
        {UINT16_C(0x4210), "clear_byte_data_alterable_memory"}};
    for (size_t operation = 0u; operation < 2u; ++operation) {
        for (uint16_t base = 0u; base <= 7u; base += 7u) {
            for (int ea = 0; ea < 7; ++ea) {
                /* The absolute forms encode no base register. */
                if (ea >= 5 && base != 0u) continue;
                differential_case input;
                case_defaults(&input, operations[operation].family);
                uint16_t opcode = operations[operation].base;
                uint32_t base_value = UINT32_C(0x1100);
                switch (ea) {
                    case 0: /* (An) */
                        case_word(&input, (uint16_t)(opcode | base));
                        break;
                    case 1: /* (An)+ */
                        case_word(&input, (uint16_t)(opcode | base | 8u));
                        break;
                    case 2: /* -(An) */
                        case_word(&input, (uint16_t)(opcode | base | 16u));
                        base_value = UINT32_C(0x1102);
                        break;
                    case 3: /* d16(An) */
                        case_word(&input, (uint16_t)(opcode | base | 24u));
                        case_word(&input, UINT16_C(0x0000));
                        break;
                    case 4: /* brief d8(An,Xn) */
                        case_word(&input, (uint16_t)(opcode | base | 32u));
                        case_word(&input, UINT16_C(0x1001)); /* D1.W, +1 */
                        input.data[1] = UINT32_C(0x00000001);
                        break;
                    case 5: /* absolute short */
                        case_word(&input, (uint16_t)(opcode | 40u));
                        case_word(&input, UINT16_C(0x1100));
                        break;
                    default: /* absolute long */
                        case_word(&input, (uint16_t)(opcode | 41u));
                        case_word(&input, UINT16_C(0x0000));
                        case_word(&input, UINT16_C(0x1100));
                        break;
                }
                if (ea <= 4) {
                    if (base == 7u) {
                        input.ssp = base_value;
                    } else {
                        input.address[base] = base_value;
                    }
                }
                if (!run_case(context, &input)) return;
                if (ea == 3) {
                    differential_case negative = input;
                    negative.program[1] = UINT16_C(0xffff);
                    if (!run_case(context, &negative)) return;
                }
            }
        }
    }
}

static void generate_static_bit(run_context *context) {
    static const uint16_t operations[4] = {UINT16_C(0x0800), UINT16_C(0x0840),
                                           UINT16_C(0x0880), UINT16_C(0x08c0)};
    static const uint16_t bits[3] = {UINT16_C(0), UINT16_C(7), UINT16_C(31)};
    static const uint32_t values[2] = {UINT32_C(0x00000000),
                                       UINT32_C(0xffffffff)};
    for (size_t operation = 0u; operation < 4u; ++operation) {
        for (uint16_t reg = 0u; reg <= 7u; reg += 7u) {
            for (size_t bit = 0u; bit < 3u; ++bit) {
                for (size_t value = 0u; value < 2u; ++value) {
                    differential_case input;
                    case_defaults(&input, "bit_static_to_data_register");
                    case_word(&input, (uint16_t)(operations[operation] | reg));
                    case_word(&input, bits[bit]);
                    input.data[reg] = values[value];
                    if (!run_case(context, &input)) return;
                }
            }
        }
    }
}

static void generate_move_word_an_memory(run_context *context) {
    static const uint16_t modes[7] = {2u, 3u, 4u, 5u, 6u, 7u, 7u};
    for (uint16_t source = 0u; source <= 7u; source += 7u) {
        for (uint16_t base = 0u; base <= 7u; base += 7u) {
            for (size_t ea = 0u; ea < 7u; ++ea) {
                /* The absolute forms encode no base register. */
                if (ea >= 5u && base != 0u) continue;
                differential_case input;
                case_defaults(&input, "move_word_address_register_to_memory");
                uint16_t destination = ea <= 4u ? base : (ea == 5u ? 0u : 1u);
                uint16_t opcode = (uint16_t)(UINT16_C(0x3000) |
                                             (destination << 9) |
                                             (modes[ea] << 6) |
                                             UINT16_C(0x0008) | source);
                uint32_t base_value = UINT32_C(0x1100);
                case_word(&input, opcode);
                switch (ea) {
                    case 3: /* d16(An) */
                        case_word(&input, UINT16_C(0x0000));
                        break;
                    case 4: /* brief */
                        case_word(&input, UINT16_C(0xa800));
                        input.address[2] = UINT32_C(0x0004);
                        break;
                    case 5: /* absolute short */
                        case_word(&input, UINT16_C(0x1100));
                        break;
                    case 6: /* absolute long */
                        case_word(&input, UINT16_C(0x0000));
                        case_word(&input, UINT16_C(0x1100));
                        break;
                    default:
                        break;
                }
                if (ea == 2) base_value = UINT32_C(0x1102);
                uint32_t source_value =
                    (source == base && ea <= 4) ? base_value : UINT32_C(0xabcd1234);
                if (source == 7u) {
                    input.ssp = source_value;
                } else {
                    input.address[source] = source_value;
                }
                if (ea <= 4) {
                    if (base == 7u) {
                        input.ssp = base_value;
                    } else {
                        input.address[base] = base_value;
                    }
                }
                if (!run_case(context, &input)) return;
                if (ea == 3) {
                    differential_case offset = input;
                    offset.program[1] = UINT16_C(0x0002);
                    if (!run_case(context, &offset)) return;
                }
            }
        }
    }
}

static void generate_move(run_context *context) {
    static const uint16_t sizes[3] = {UINT16_C(0x1000), UINT16_C(0x3000),
                                      UINT16_C(0x2000)};
    for (size_t width = 0u; width < 3u; ++width) {
        for (uint16_t destination = 0u; destination <= 7u; destination += 7u) {
            for (uint16_t source = 0u; source <= 7u; source += 7u) {
                differential_case input;
                case_defaults(&input, "move");
                case_word(&input, (uint16_t)(sizes[width] | (destination << 9) |
                                             source));
                if (!run_case(context, &input)) return;
            }
        }
    }
    for (uint16_t reg = 0u; reg <= 7u; reg += 7u) {
        static const uint16_t immediates[4] = {UINT16_C(0x00), UINT16_C(0x7f),
                                               UINT16_C(0x80), UINT16_C(0xff)};
        for (size_t immediate = 0u; immediate < 4u; ++immediate) {
            differential_case input;
            case_defaults(&input, "move");
            case_word(&input, (uint16_t)(UINT16_C(0x7000) | (reg << 9) |
                                         immediates[immediate]));
            if (!run_case(context, &input)) return;
        }
        differential_case absolute;
        case_defaults(&absolute, "move");
        case_word(&absolute, (uint16_t)(UINT16_C(0x23c0) | reg));
        case_word(&absolute, UINT16_C(0x0000));
        case_word(&absolute, UINT16_C(0x1180));
        if (!run_case(context, &absolute)) return;
    }
}

static void generate_arithmetic(run_context *context, const char *family,
                                uint16_t byte_base, uint16_t word_base,
                                uint16_t long_base) {
    static const uint16_t sr_seeds[2] = {UINT16_C(0x2700), UINT16_C(0x271f)};
    for (uint16_t destination = 0u; destination <= 7u; destination += 7u) {
        for (uint16_t source = 0u; source <= 7u; source += 7u) {
            for (size_t seed = 0u; seed < 2u; ++seed) {
                differential_case input;
                case_defaults(&input, family);
                case_word(&input, (uint16_t)(byte_base | (destination << 9) |
                                             source));
                input.sr = sr_seeds[seed];
                if (!run_case(context, &input)) return;
                differential_case word = input;
                word.program[0] = (uint16_t)(word_base | (destination << 9) |
                                             source);
                if (!run_case(context, &word)) return;
                differential_case long_case = input;
                long_case.program[0] = (uint16_t)(long_base | (destination << 9) |
                                                  source);
                if (!run_case(context, &long_case)) return;
            }
        }
    }
}

static void generate_logic(run_context *context) {
    static const struct {
        uint16_t byte_base;
        uint16_t word_base;
        uint16_t long_base;
        int source_high;
    } operations[3] = {
        {UINT16_C(0xc000), UINT16_C(0xc040), UINT16_C(0xc080), 0},
        {UINT16_C(0x8000), UINT16_C(0x8040), UINT16_C(0x8080), 0},
        {UINT16_C(0xb100), UINT16_C(0xb140), UINT16_C(0xb180), 1}};
    static const uint16_t sr_seeds[2] = {UINT16_C(0x2700), UINT16_C(0x271f)};
    for (size_t operation = 0u; operation < 3u; ++operation) {
        for (uint16_t destination = 0u; destination <= 7u; destination += 7u) {
            for (uint16_t source = 0u; source <= 7u; source += 7u) {
                for (size_t seed = 0u; seed < 2u; ++seed) {
                    differential_case input;
                    case_defaults(&input, "logic");
                    input.sr = sr_seeds[seed];
                    uint16_t opcode;
                    if (operations[operation].source_high != 0) {
                        opcode = (uint16_t)(operations[operation].byte_base |
                                            (source << 9) | destination);
                    } else {
                        opcode = (uint16_t)(operations[operation].byte_base |
                                            (destination << 9) | source);
                    }
                    case_word(&input, opcode);
                    if (!run_case(context, &input)) return;
                    differential_case word = input;
                    if (operations[operation].source_high != 0) {
                        word.program[0] = (uint16_t)(
                            operations[operation].word_base | (source << 9) |
                            destination);
                    } else {
                        word.program[0] = (uint16_t)(
                            operations[operation].word_base | (destination << 9) |
                            source);
                    }
                    if (!run_case(context, &word)) return;
                    differential_case long_case = word;
                    if (operations[operation].source_high != 0) {
                        long_case.program[0] = (uint16_t)(
                            operations[operation].long_base | (source << 9) |
                            destination);
                    } else {
                        long_case.program[0] = (uint16_t)(
                            operations[operation].long_base | (destination << 9) |
                            source);
                    }
                    if (!run_case(context, &long_case)) return;
                }
            }
        }
    }
}

static void generate_shifts(run_context *context) {
    static const uint16_t operations[5] = {UINT16_C(0xe148), UINT16_C(0xe048),
                                           UINT16_C(0xe200), UINT16_C(0xe210),
                                           UINT16_C(0xe188)};
    static const uint16_t sr_seeds[2] = {UINT16_C(0x2700), UINT16_C(0x271f)};
    for (size_t operation = 0u; operation < 5u; ++operation) {
        for (uint16_t reg = 0u; reg <= 7u; reg += 7u) {
            for (size_t seed = 0u; seed < 2u; ++seed) {
                differential_case input;
                case_defaults(&input, "shift");
                case_word(&input, (uint16_t)(operations[operation] | reg));
                input.sr = sr_seeds[seed];
                if (!run_case(context, &input)) return;
            }
        }
    }
}

static void generate_control_flow(run_context *context) {
    {
        differential_case input;
        case_defaults(&input, "control_flow");
        case_word(&input, UINT16_C(0x4e71)); /* NOP */
        if (!run_case(context, &input)) return;
    }
    {
        differential_case input;
        case_defaults(&input, "control_flow");
        case_word(&input, UINT16_C(0x6000)); /* BRA.W */
        case_word(&input, UINT16_C(0x0004));
        if (!run_case(context, &input)) return;
    }
    {
        differential_case input;
        case_defaults(&input, "control_flow");
        case_word(&input, UINT16_C(0x4e90)); /* JSR (A0) */
        input.address[0] = UINT32_C(0x1100);
        if (!run_case(context, &input)) return;
    }
    {
        differential_case input;
        case_defaults(&input, "control_flow");
        case_word(&input, UINT16_C(0x4e75)); /* RTS */
        input.ssp = UINT32_C(0x1ff8);
        if (!run_case(context, &input)) return;
    }
    {
        differential_case input;
        case_defaults(&input, "control_flow");
        case_word(&input, UINT16_C(0x50c8)); /* DBcc.W D0, +2 */
        case_word(&input, UINT16_C(0x0002));
        input.data[0] = UINT32_C(1);
        if (!run_case(context, &input)) return;
    }
    {
        differential_case input;
        case_defaults(&input, "control_flow");
        case_word(&input, UINT16_C(0x50c0)); /* ST D0 */
        input.sr = UINT16_C(0x2704);
        if (!run_case(context, &input)) return;
    }
}

static void generate_bcd(run_context *context) {
    static const uint16_t operations[2] = {UINT16_C(0xc100), UINT16_C(0x8100)};
    static const uint16_t sr_seeds[2] = {UINT16_C(0x2700), UINT16_C(0x2710)};
    for (size_t operation = 0u; operation < 2u; ++operation) {
        for (uint16_t destination = 0u; destination <= 7u; destination += 7u) {
            for (uint16_t source = 0u; source <= 7u; source += 7u) {
                for (size_t seed = 0u; seed < 2u; ++seed) {
                    differential_case input;
                    case_defaults(&input, "bcd");
                    case_word(&input, (uint16_t)(operations[operation] |
                                                 (destination << 9) | source));
                    input.sr = sr_seeds[seed];
                    input.data[destination] = UINT32_C(0x00000045);
                    input.data[source] = UINT32_C(0x00000027);
                    if (!run_case(context, &input)) return;
                }
            }
        }
    }
}

static void generate_multiply_divide(run_context *context) {
    static const uint16_t operations[4] = {UINT16_C(0xc0c0), UINT16_C(0xc1c0),
                                           UINT16_C(0x80c0), UINT16_C(0x81c0)};
    for (size_t operation = 0u; operation < 4u; ++operation) {
        for (uint16_t destination = 0u; destination <= 7u; destination += 7u) {
            for (uint16_t source = 0u; source <= 7u; source += 7u) {
                differential_case input;
                case_defaults(&input, "multiply_divide");
                case_word(&input, (uint16_t)(operations[operation] |
                                             (destination << 9) | source));
                if (operation < 2u) {
                    input.data[destination] = UINT32_C(0x00001234);
                    input.data[source] = UINT32_C(0x00005678);
                } else {
                    input.data[destination] = UINT32_C(0x00010000);
                    input.data[source] = UINT32_C(0x00000002);
                }
                if (!run_case(context, &input)) return;
            }
        }
    }
}

static void generate_cases(run_context *context) {
    generate_move_pc_indexed(context);
    generate_tst_clr(context);
    generate_static_bit(context);
    generate_move_word_an_memory(context);
    generate_move(context);
    generate_arithmetic(context, "add", UINT16_C(0xd000), UINT16_C(0xd040),
                        UINT16_C(0xd080));
    generate_arithmetic(context, "sub", UINT16_C(0x9000), UINT16_C(0x9040),
                        UINT16_C(0x9080));
    generate_logic(context);
    generate_shifts(context);
    generate_control_flow(context);
    generate_bcd(context);
    generate_multiply_divide(context);
}

int main(int argc, char **argv) {
    const char *exclusions_path = NULL;
    int mutate_owned_sr = 0;
    for (int index = 1; index < argc; ++index) {
        if (strcmp(argv[index], "--exclusions") == 0 && index + 1 < argc) {
            exclusions_path = argv[++index];
        } else if (strcmp(argv[index], "--mutate-owned-sr") == 0) {
            mutate_owned_sr = 1;
        } else {
            fprintf(stderr, "usage: %s --exclusions <file> [--mutate-owned-sr]\n",
                    argv[0]);
            return 2;
        }
    }
    if (exclusions_path == NULL) {
        fprintf(stderr, "usage: %s --exclusions <file> [--mutate-owned-sr]\n",
                argv[0]);
        return 2;
    }
    run_context context;
    memset(&context, 0, sizeof(context));
    context.mutate_owned_sr = mutate_owned_sr;
    if (!load_exclusions(exclusions_path, &context.exclusions)) return 2;
    context.coverage_count =
        sizeof(required_families) / sizeof(required_families[0]);
    for (size_t index = 0u; index < context.coverage_count; ++index) {
        context.coverage[index].name = required_families[index];
        context.coverage[index].compared = 0u;
    }
    generate_cases(&context);

    unsigned long unused = 0u;
    for (size_t index = 0u; index < context.exclusions.count; ++index) {
        exclusion *entry = &context.exclusions.entries[index];
        if (entry->used == 0u) {
            ++unused;
            if (entry->all) {
                printf("EXCLUSION_UNUSED * %s\n", entry->field);
            } else {
                printf("EXCLUSION_UNUSED 0x%04x %s\n", (unsigned)entry->opcode,
                       entry->field);
            }
        } else if (entry->all) {
            printf("EXCLUSION_USED * %s %lu\n", entry->field, entry->used);
        } else {
            printf("EXCLUSION_USED 0x%04x %s %lu\n", (unsigned)entry->opcode,
                   entry->field, entry->used);
        }
    }
    unsigned long uncovered = 0u;
    for (size_t index = 0u; index < context.coverage_count; ++index) {
        if (context.coverage[index].compared == 0u) {
            ++uncovered;
            printf("FAMILY_UNCOVERED %s\n", context.coverage[index].name);
        }
    }
    printf("SUMMARY cases=%lu compared=%lu not_admitted=%lu exceptions=%lu "
           "mismatches=%lu uncovered=%lu unused_exclusions=%lu\n",
           context.cases, context.compared, context.not_admitted,
           context.exceptions, context.mismatches, uncovered, unused);
    if (context.cases == 0u || context.compared == 0u) {
        fprintf(stderr, "the differential compared no cases\n");
        return 1;
    }
    return context.mismatches == 0u && uncovered == 0u && unused == 0u ? 0 : 1;
}
