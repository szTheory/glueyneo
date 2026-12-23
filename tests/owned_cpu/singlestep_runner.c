/* SPDX-License-Identifier: MIT */
/* Test-only SingleStepTests comparison runner.
 *
 * Reads a compact vector file written by tools/owned_cpu/singlestep.py and an
 * exclusion allowlist, runs exactly one owned-CPU instruction per case over a
 * sparse RAM bus, and prints one line per differing architectural field or
 * clock. It links only the owned-CPU test library and Unity; it is never part
 * of the runtime, installed SDK or release archive.
 *
 * Evidence class: the corpus is MAME-derived. Agreement locates disagreements
 * with that model and is not physical hardware truth.
 */
#include "cpu.h"

#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define VECTOR_MAGIC "SINGLESTEP-VECTOR 1"
#define MAX_FIELD_NAME 24u
#define MAX_EXCLUSIONS 256u
#define LINE_CAPACITY 4096u
#define RESET_CYCLES 40u

typedef struct {
    uint32_t address;
    uint16_t value;
} ram_word;

typedef struct {
    ram_word *words;
    size_t count;
    size_t capacity;
    int strict;
    int unmapped;
    uint32_t unmapped_address;
} sparse_bus;

typedef struct {
    uint32_t data[8];
    uint32_t address[7];
    uint32_t usp;
    uint32_t ssp;
    uint16_t sr;
    uint32_t pc;
    uint32_t cycles;
    ram_word *ram;
    size_t ram_count;
} case_state;

typedef struct {
    int all;
    uint16_t opcode;
    char field[MAX_FIELD_NAME];
    const char *reason;
    unsigned long used;
} exclusion;

static int parse_hex_line(const char *line, unsigned int *values, size_t count) {
    const char *cursor = line;
    for (size_t index = 0u; index < count; ++index) {
        unsigned int value = 0u;
        int consumed = 0;
        if (sscanf(cursor, "%x%n", &value, &consumed) != 1 || consumed <= 0) {
            return 0;
        }
        values[index] = value;
        cursor += consumed;
    }
    return 1;
}

static int read_line(FILE *file, char *buffer) {
    if (fgets(buffer, (int)LINE_CAPACITY, file) == NULL) {
        return 0;
    }
    size_t length = strlen(buffer);
    if (length > 0u && buffer[length - 1u] == '\n') {
        buffer[length - 1u] = '\0';
    }
    return 1;
}

static int bus_reserve(sparse_bus *bus, size_t capacity) {
    if (capacity <= bus->capacity) {
        return 1;
    }
    size_t next = bus->capacity == 0u ? 16u : bus->capacity;
    while (next < capacity) {
        if (next > SIZE_MAX / 2u) {
            return 0;
        }
        next *= 2u;
    }
    ram_word *words = realloc(bus->words, next * sizeof(*words));
    if (words == NULL) {
        return 0;
    }
    bus->words = words;
    bus->capacity = next;
    return 1;
}

static ram_word *bus_find(sparse_bus *bus, uint32_t address) {
    for (size_t index = 0u; index < bus->count; ++index) {
        if (bus->words[index].address == address) {
            return &bus->words[index];
        }
    }
    return NULL;
}

static ram_word *bus_ensure(sparse_bus *bus, uint32_t address) {
    ram_word *word = bus_find(bus, address);
    if (word != NULL) {
        return word;
    }
    if (!bus_reserve(bus, bus->count + 1u)) {
        return NULL;
    }
    word = &bus->words[bus->count++];
    word->address = address;
    word->value = 0u;
    return word;
}

static int bus_read16(void *userdata, uint32_t address, uint16_t *value) {
    sparse_bus *bus = userdata;
    if (value == NULL) {
        return 0;
    }
    ram_word *word = bus_find(bus, address);
    if (word == NULL) {
        if (bus->strict != 0) {
            bus->unmapped = 1;
            bus->unmapped_address = address;
        }
        *value = 0u;
        return bus->strict != 0 ? 0 : 1;
    }
    *value = word->value;
    return 1;
}

static int bus_write16(void *userdata, uint32_t address, uint16_t value) {
    sparse_bus *bus = userdata;
    ram_word *word = bus_ensure(bus, address);
    if (word == NULL) {
        return 0;
    }
    word->value = value;
    return 1;
}

static int bus_read8(void *userdata, uint32_t address, uint8_t *value) {
    sparse_bus *bus = userdata;
    if (value == NULL) {
        return 0;
    }
    ram_word *word = bus_find(bus, address & ~UINT32_C(1));
    if (word == NULL) {
        if (bus->strict != 0) {
            bus->unmapped = 1;
            bus->unmapped_address = address;
        }
        *value = 0u;
        return bus->strict != 0 ? 0 : 1;
    }
    *value = (address & 1u) != 0u ? (uint8_t)(word->value & 0xffu)
                                  : (uint8_t)(word->value >> 8);
    return 1;
}

static int bus_write8(void *userdata, uint32_t address, uint8_t value) {
    sparse_bus *bus = userdata;
    ram_word *word = bus_ensure(bus, address & ~UINT32_C(1));
    if (word == NULL) {
        return 0;
    }
    if ((address & 1u) != 0u) {
        word->value = (uint16_t)((word->value & UINT16_C(0xff00)) | value);
    } else {
        word->value = (uint16_t)((word->value & UINT16_C(0x00ff)) |
                                 ((uint16_t)value << 8));
    }
    return 1;
}

static void *allocate_memory(void *userdata, size_t bytes) {
    (void)userdata;
    return malloc(bytes);
}

static void release_memory(void *userdata, void *allocation) {
    (void)userdata;
    free(allocation);
}

static int load_exclusions(const char *path, exclusion *entries, size_t *count) {
    FILE *file = fopen(path, "r");
    if (file == NULL) {
        fprintf(stderr, "cannot open exclusions: %s\n", path);
        return 0;
    }
    char line[LINE_CAPACITY];
    size_t used = 0u;
    while (read_line(file, line)) {
        if (line[0] == '\0' || line[0] == '#') {
            continue;
        }
        char opcode[16];
        char field[MAX_FIELD_NAME];
        char reason[512];
        if (sscanf(line, "%15s %23s %511[^\n]", opcode, field, reason) < 2) {
            fprintf(stderr, "malformed exclusion line: %s\n", line);
            fclose(file);
            return 0;
        }
        if (used >= MAX_EXCLUSIONS) {
            fprintf(stderr, "too many exclusions\n");
            fclose(file);
            return 0;
        }
        exclusion *entry = &entries[used++];
        memset(entry, 0, sizeof(*entry));
        entry->all = strcmp(opcode, "*") == 0;
        if (!entry->all) {
            unsigned int value = 0u;
            if (sscanf(opcode, "%x", &value) != 1) {
                fprintf(stderr, "malformed exclusion opcode: %s\n", opcode);
                fclose(file);
                return 0;
            }
            entry->opcode = (uint16_t)value;
        }
        size_t field_length = strlen(field);
        if (field_length >= sizeof(entry->field)) {
            field_length = sizeof(entry->field) - 1u;
        }
        memcpy(entry->field, field, field_length);
        entry->field[field_length] = '\0';
        entry->reason = NULL;
        entry->used = 0u;
    }
    fclose(file);
    *count = used;
    return 1;
}

static int excluded(exclusion *entries, size_t count, uint16_t opcode,
                    const char *field) {
    for (size_t index = 0u; index < count; ++index) {
        exclusion *entry = &entries[index];
        if (strcmp(entry->field, field) != 0) {
            continue;
        }
        if (entry->all || entry->opcode == opcode) {
            entry->used += 1u;
            return 1;
        }
    }
    return 0;
}

static void free_case(case_state *state) {
    free(state->ram);
    state->ram = NULL;
    state->ram_count = 0u;
}

static const char *skip_token(const char *line) {
    while (*line != '\0' && *line != ' ' && *line != '\t') {
        ++line;
    }
    while (*line == ' ' || *line == '\t') {
        ++line;
    }
    return line;
}

static int read_registers(const char *line, case_state *state) {
    unsigned int values[19];
    if (!parse_hex_line(skip_token(line), values, 19u)) {
        return 0;
    }
    for (size_t index = 0u; index < 8u; ++index) {
        state->data[index] = values[index];
    }
    for (size_t index = 0u; index < 7u; ++index) {
        state->address[index] = values[8u + index];
    }
    state->usp = values[15];
    state->ssp = values[16];
    state->sr = (uint16_t)values[17];
    state->pc = values[18];
    return 1;
}

static int read_ram(FILE *file, ram_word **words, size_t *count) {
    char line[LINE_CAPACITY];
    if (!read_line(file, line)) {
        return 0;
    }
    unsigned int values[1];
    if (!parse_hex_line(skip_token(line), values, 1u)) {
        return 0;
    }
    size_t total = values[0];
    ram_word *ram = NULL;
    if (total > 0u) {
        ram = calloc(total, sizeof(*ram));
        if (ram == NULL) {
            return 0;
        }
    }
    for (size_t index = 0u; index < total; ++index) {
        if (!read_line(file, line)) {
            free(ram);
            return 0;
        }
        unsigned int pair[2];
        if (!parse_hex_line(line, pair, 2u)) {
            free(ram);
            return 0;
        }
        ram[index].address = pair[0];
        ram[index].value = (uint16_t)pair[1];
    }
    *words = ram;
    *count = total;
    return 1;
}

static uint16_t opcode_for(const case_state *state) {
    uint32_t opcode_address = state->pc >= 4u ? state->pc - 4u : state->pc;
    for (size_t index = 0u; index < state->ram_count; ++index) {
        if (state->ram[index].address == opcode_address) {
            return state->ram[index].value;
        }
    }
    return UINT16_MAX;
}

static void report_mismatch(uint32_t index, const char *field,
                            uint32_t expected, uint32_t actual) {
    printf("MISMATCH %u %s expected=%x actual=%x\n", index, field,
           expected, actual);
}

static void report_ram_mismatch(uint32_t index, uint32_t address,
                                uint16_t expected, uint16_t actual) {
    printf("MISMATCH %u ram expected=%x actual=%x address=%x\n", index,
           (unsigned)expected, (unsigned)actual, (unsigned)address);
}

int main(int argc, char **argv) {
    int list_admitted = 0;
    if (argc == 4 && strcmp(argv[3], "--admitted") == 0) {
        list_admitted = 1;
    } else if (argc != 3) {
        fprintf(stderr, "usage: %s <vector-file> <exclusions-file> [--admitted]\n",
                argv[0]);
        return 2;
    }
    exclusion entries[MAX_EXCLUSIONS];
    size_t exclusion_count = 0u;
    if (!load_exclusions(argv[2], entries, &exclusion_count)) {
        return 2;
    }
    FILE *file = fopen(argv[1], "r");
    if (file == NULL) {
        fprintf(stderr, "cannot open vector: %s\n", argv[1]);
        return 2;
    }
    char line[LINE_CAPACITY];
    if (!read_line(file, line) || strcmp(line, VECTOR_MAGIC) != 0) {
        fprintf(stderr, "bad vector header\n");
        fclose(file);
        return 2;
    }
    if (!read_line(file, line)) {
        fclose(file);
        return 2;
    }
    unsigned int case_count = 0u;
    if (sscanf(line, "CASES %x", &case_count) != 1) {
        fprintf(stderr, "bad case count\n");
        fclose(file);
        return 2;
    }

    unsigned long admitted = 0u;
    unsigned long not_admitted = 0u;
    unsigned long compared = 0u;
    unsigned long exceptions = 0u;
    unsigned long mismatches = 0u;
    unsigned long bus_faults = 0u;

    for (unsigned int case_index = 0u; case_index < case_count; ++case_index) {
        if (!read_line(file, line)) {
            fclose(file);
            return 2;
        }
        unsigned int index = 0u;
        unsigned int fixture_cycles = 0u;
        unsigned int fixture_exception = 0u;
        if (sscanf(line, "CASE %x %x %x", &index, &fixture_cycles,
                   &fixture_exception) != 3) {
            fprintf(stderr, "bad case header\n");
            fclose(file);
            return 2;
        }
        case_state state;
        memset(&state, 0, sizeof(state));
        if (!read_line(file, line) || !read_registers(line, &state)) {
            fprintf(stderr, "bad initial registers for case %u\n", index);
            fclose(file);
            return 2;
        }
        if (!read_ram(file, &state.ram, &state.ram_count)) {
            fprintf(stderr, "bad initial RAM for case %u\n", index);
            fclose(file);
            return 2;
        }
        case_state final_state;
        memset(&final_state, 0, sizeof(final_state));
        if (!read_line(file, line) || !read_registers(line, &final_state)) {
            fprintf(stderr, "bad final registers for case %u\n", index);
            free_case(&state);
            fclose(file);
            return 2;
        }
        if (!read_ram(file, &final_state.ram, &final_state.ram_count)) {
            fprintf(stderr, "bad final RAM for case %u\n", index);
            free_case(&state);
            fclose(file);
            return 2;
        }
        final_state.cycles = fixture_cycles;
        uint16_t opcode = opcode_for(&state);
        if (opcode == UINT16_MAX) {
            fprintf(stderr, "case %u has no opcode word at PC\n", index);
            free_case(&state);
            free_case(&final_state);
            fclose(file);
            return 2;
        }

        sparse_bus bus;
        memset(&bus, 0, sizeof(bus));
        for (size_t word = 0u; word < state.ram_count; ++word) {
            ram_word *slot = bus_ensure(&bus, state.ram[word].address);
            if (slot == NULL) {
                free(bus.words);
                free_case(&state);
                free_case(&final_state);
                fclose(file);
                return 2;
            }
            slot->value = state.ram[word].value;
        }

        owned_cpu *cpu = NULL;
        owned_cpu_bus callbacks = {&bus, bus_read16, bus_write16, bus_write8,
                                   bus_read8};
        owned_cpu_allocator allocator = {NULL, allocate_memory, release_memory};
        if (owned_cpu_create(OWNED_CPU_MODEL_MC68000, callbacks, allocator,
                             &cpu) != OWNED_CPU_OK ||
            owned_cpu_reset(cpu) != OWNED_CPU_OK) {
            fprintf(stderr, "cannot create/reset owned CPU\n");
            free(bus.words);
            free_case(&state);
            free_case(&final_state);
            fclose(file);
            return 2;
        }
        /* Consume reset debt before seeding the fixture state. */
        owned_cpu_run_result reset_event = owned_cpu_run(cpu, UINT64_C(1));
        if (reset_event.reason != OWNED_CPU_BUDGET ||
            reset_event.elapsed_cycles != (uint64_t)RESET_CYCLES) {
            fprintf(stderr, "unexpected reset event\n");
            owned_cpu_destroy(cpu);
            free(bus.words);
            free_case(&state);
            free_case(&final_state);
            fclose(file);
            return 2;
        }
        bus.strict = 1;
        bus.unmapped = 0;

        owned_cpu_state seed;
        if (owned_cpu_capture_state(cpu, &seed) != OWNED_CPU_OK) {
            fprintf(stderr, "cannot capture seed state\n");
            owned_cpu_destroy(cpu);
            free(bus.words);
            free_case(&state);
            free_case(&final_state);
            fclose(file);
            return 2;
        }
        for (size_t index8 = 0u; index8 < 8u; ++index8) {
            seed.data_registers[index8] = state.data[index8];
        }
        for (size_t index7 = 0u; index7 < 7u; ++index7) {
            seed.address_registers[index7] = state.address[index7];
        }
        seed.usp = state.usp;
        seed.ssp = state.ssp;
        seed.sr = state.sr;
        /* The fixture PC points four bytes past the instruction because two
         * words are prefetched. The owned core has no prefetch queue, so start
         * at the opcode address and re-add the offset when comparing PC. */
        seed.pc = state.pc >= 4u ? state.pc - 4u : state.pc;
        seed.previous_pc = seed.pc;
        seed.address_registers[7] =
            (state.sr & UINT16_C(0x2000)) != 0u ? state.ssp : state.usp;
        seed.instruction_register = 0u;
        seed.fault_pc = 0u;
        seed.stopped = 0u;
        seed.irq_level = 0u;
        seed.irq7_pending = 0u;
        seed.reset_pending = 0u;
        seed.last_exception_vector = 0u;
        seed.instructions = 0u;
        seed.instruction_cycles = 0u;
        seed.reset_cycles = RESET_CYCLES;
        seed.exception_cycles = 0u;
        seed.idle_cycles = 0u;
        seed.total_cycles = RESET_CYCLES;
        seed.reset_signal_events = 0u;
        if (owned_cpu_apply_state(cpu, &seed) != OWNED_CPU_OK) {
            fprintf(stderr,
                    "cannot seed case %u (sr=%x usp=%x ssp=%x a7=%x total=%llu "
                    "reset=%llu ic=%llu ec=%llu n=%llu)\n",
                    index, state.sr, state.usp, state.ssp,
                    seed.address_registers[7],
                    (unsigned long long)seed.total_cycles,
                    (unsigned long long)seed.reset_cycles,
                    (unsigned long long)seed.instruction_cycles,
                    (unsigned long long)seed.exception_cycles,
                    (unsigned long long)seed.instructions);
            owned_cpu_destroy(cpu);
            free(bus.words);
            free_case(&state);
            free_case(&final_state);
            fclose(file);
            return 2;
        }

        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(1));
        if (result.reason == OWNED_CPU_UNSUPPORTED_OPCODE) {
            not_admitted += 1u;
            owned_cpu_destroy(cpu);
            free(bus.words);
            free_case(&state);
            free_case(&final_state);
            continue;
        }
        admitted += 1u;
        if (list_admitted != 0) {
            printf("ADMITTED %u\n", index);
        }
        if (result.reason == OWNED_CPU_HOST_FAULT ||
            result.reason == OWNED_CPU_COUNTER_OVERFLOW ||
            bus.unmapped != 0) {
            bus_faults += 1u;
            printf("MISMATCH %u bus expected=0 actual=%x address=%x\n", index,
                   (unsigned)result.reason, bus.unmapped_address);
            mismatches += 1u;
            owned_cpu_destroy(cpu);
            free(bus.words);
            free_case(&state);
            free_case(&final_state);
            continue;
        }

        owned_cpu_observation observation;
        if (owned_cpu_observe(cpu, &observation) != OWNED_CPU_OK) {
            fprintf(stderr, "cannot observe case %u\n", index);
            owned_cpu_destroy(cpu);
            free(bus.words);
            free_case(&state);
            free_case(&final_state);
            fclose(file);
            return 2;
        }
        if (observation.exception_cycles > 0u) {
            if (fixture_exception == 0u) {
                /* The fixture records no address-error transaction, so this
                 * admitted instruction must not raise. Reclassifying it as an
                 * "exception" would hide a spurious owned-core regression. */
                printf("MISMATCH %u exception expected=0 actual=1\n", index);
                mismatches += 1u;
                owned_cpu_destroy(cpu);
                free(bus.words);
                free_case(&state);
                free_case(&final_state);
                continue;
            }
            /* The owned address-error/privilege frame (SSW/IR encoding) and its
             * Table 8-14 clock are its own contract, not the fixture's MAME
             * frame encoding. Count these cases explicitly and do not compare
             * their frame fields or clocks. */
            exceptions += 1u;
            (void)excluded(entries, exclusion_count, opcode, "exception_frame");
            owned_cpu_destroy(cpu);
            free(bus.words);
            free_case(&state);
            free_case(&final_state);
            continue;
        }
        if (fixture_exception != 0u) {
            /* The fixture records an address-error transaction that the owned
             * core did not raise; that is a named failure, not a pass. */
            printf("MISMATCH %u exception expected=1 actual=0\n", index);
            mismatches += 1u;
            owned_cpu_destroy(cpu);
            free(bus.words);
            free_case(&state);
            free_case(&final_state);
            continue;
        }
        compared += 1u;
        unsigned long case_mismatches = 0u;
        static const char *const data_names[8] = {"d0", "d1", "d2", "d3",
                                                  "d4", "d5", "d6", "d7"};
        static const char *const address_names[7] = {"a0", "a1", "a2", "a3",
                                                     "a4", "a5", "a6"};
        if (!excluded(entries, exclusion_count, opcode, "registers")) {
            for (size_t register_index = 0u; register_index < 8u;
                 ++register_index) {
                if (observation.data_registers[register_index] !=
                    final_state.data[register_index]) {
                    report_mismatch(index, data_names[register_index],
                                    final_state.data[register_index],
                                    observation.data_registers[register_index]);
                    case_mismatches += 1u;
                }
            }
            for (size_t register_index = 0u; register_index < 7u;
                 ++register_index) {
                if (observation.address_registers[register_index] !=
                    final_state.address[register_index]) {
                    report_mismatch(index, address_names[register_index],
                                    final_state.address[register_index],
                                    observation.address_registers[register_index]);
                    case_mismatches += 1u;
                }
            }
            if (observation.usp != final_state.usp) {
                report_mismatch(index, "usp", final_state.usp, observation.usp);
                case_mismatches += 1u;
            }
            if (observation.ssp != final_state.ssp) {
                report_mismatch(index, "ssp", final_state.ssp, observation.ssp);
                case_mismatches += 1u;
            }
        }
        if (!excluded(entries, exclusion_count, opcode, "sr") &&
            observation.sr != final_state.sr) {
            report_mismatch(index, "sr", final_state.sr, observation.sr);
            case_mismatches += 1u;
        }
        if (!excluded(entries, exclusion_count, opcode, "pc") &&
            observation.pc + 4u != final_state.pc) {
            report_mismatch(index, "pc", final_state.pc, observation.pc + 4u);
            case_mismatches += 1u;
        }
        if (!excluded(entries, exclusion_count, opcode, "ram")) {
            for (size_t word = 0u; word < final_state.ram_count; ++word) {
                ram_word *actual =
                    bus_find(&bus, final_state.ram[word].address);
                uint16_t value = actual == NULL ? 0u : actual->value;
                if (value != final_state.ram[word].value) {
                    report_ram_mismatch(index, final_state.ram[word].address,
                                        final_state.ram[word].value, value);
                    case_mismatches += 1u;
                }
            }
        }
        if (!excluded(entries, exclusion_count, opcode, "cycles")) {
            uint64_t event_cycles = observation.total_cycles - RESET_CYCLES;
            if (event_cycles != (uint64_t)fixture_cycles) {
                report_mismatch(index, "cycles", fixture_cycles,
                                (uint32_t)event_cycles);
                case_mismatches += 1u;
            }
        }
        /* These fields are never modelled by the owned core; record that the
         * explicit global exclusions were consumed for every compared case. */
        (void)excluded(entries, exclusion_count, opcode, "prefetch");
        (void)excluded(entries, exclusion_count, opcode, "uds_lds");
        (void)excluded(entries, exclusion_count, opcode, "function_code");
        (void)excluded(entries, exclusion_count, opcode, "bus_sequence");
        mismatches += case_mismatches;

        owned_cpu_destroy(cpu);
        free(bus.words);
        free_case(&state);
        free_case(&final_state);
    }
    fclose(file);

    unsigned long unused_exclusions = 0u;
    for (size_t index = 0u; index < exclusion_count; ++index) {
        if (entries[index].used == 0u) {
            unused_exclusions += 1u;
            if (entries[index].all) {
                printf("EXCLUSION_UNUSED * %s\n", entries[index].field);
            } else {
                printf("EXCLUSION_UNUSED 0x%04x %s\n",
                       (unsigned)entries[index].opcode, entries[index].field);
            }
        } else if (entries[index].all) {
            printf("EXCLUSION_USED * %s %lu\n", entries[index].field,
                   entries[index].used);
        } else {
            printf("EXCLUSION_USED 0x%04x %s %lu\n",
                   (unsigned)entries[index].opcode, entries[index].field,
                   entries[index].used);
        }
    }
    printf("SUMMARY cases=%u admitted=%lu not_admitted=%lu exceptions=%lu "
           "compared=%lu mismatches=%lu bus_faults=%lu\n",
           case_count, admitted, not_admitted, exceptions, compared, mismatches,
           bus_faults);
    if (compared == 0u) {
        fprintf(stderr, "no admitted cases were compared\n");
        return 1;
    }
    return mismatches == 0u && unused_exclusions == 0u ? 0 : 1;
}
