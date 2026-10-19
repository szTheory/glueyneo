/* SPDX-License-Identifier: MIT */
#include "cpu.h"
#include "unity.h"

#include <limits.h>
#include <stddef.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

_Static_assert(CHAR_BIT == 8, "owned CPU tests require 8-bit bytes");
_Static_assert(UINT8_MAX == 0xffu, "uint8_t must be exactly 8 bits");
_Static_assert(UINT16_MAX == 0xffffu, "uint16_t must be exactly 16 bits");
_Static_assert(UINT32_MAX == 0xffffffffu, "uint32_t must be exactly 32 bits");
_Static_assert(UINT64_MAX == UINT64_C(0xffffffffffffffff), "uint64_t must be exactly 64 bits");

enum { ROM_SIZE = 512, MAX_WRITES = 32 };

typedef struct {
    uint8_t rom[ROM_SIZE];
    uint32_t write_addresses[MAX_WRITES];
    uint16_t write_values[MAX_WRITES];
    uint32_t byte_write_addresses[MAX_WRITES];
    uint8_t byte_write_values[MAX_WRITES];
    uint32_t write_callback_pcs[MAX_WRITES];
    uint32_t read_addresses[ROM_SIZE];
    uint32_t byte_read_addresses[MAX_WRITES];
    size_t byte_reads;
    size_t write_attempts;
    size_t successful_writes;
    size_t reads;
    size_t fail_read_on;
    size_t fail_write_on;
} memory_bus;

static memory_bus memory;
static owned_cpu *cpu;
static owned_cpu_status reset_with_program(const uint8_t *program, size_t length);
static void emit_word(uint8_t *program, size_t *length, uint16_t word);
static void assert_unobserved_encoding_has_no_side_effect(const uint8_t *program, size_t length);

static uint32_t expected_sign_extend_word(uint16_t value) {
    return (value & UINT16_C(0x8000)) != 0u
        ? UINT32_C(0xffff0000) | (uint32_t)value
        : (uint32_t)value;
}

static void *allocate_memory(void *userdata, size_t bytes) {
    (void)userdata;
    return malloc(bytes);
}

static void release_memory(void *userdata, void *allocation) {
    (void)userdata;
    free(allocation);
}

static void *fail_allocate(void *userdata, size_t bytes) {
    (void)userdata;
    (void)bytes;
    return NULL;
}

static int read_guest_word(void *userdata, uint32_t address, uint16_t *value) {
    memory_bus *bus = userdata;
    if (bus == NULL || value == NULL || (address & 1u) != 0u) {
        return 0;
    }
    size_t attempt = bus->reads++;
    if (attempt < ROM_SIZE) bus->read_addresses[attempt] = address;
    if (bus->fail_read_on != 0u && bus->reads == bus->fail_read_on) {
        return 0;
    }
    if (address >= ROM_SIZE || address + 1u >= ROM_SIZE) {
        return 0;
    }
    *value = (uint16_t)(((uint16_t)bus->rom[address] << 8) | bus->rom[address + 1u]);
    return 1;
}

static int read_guest_byte(void *userdata, uint32_t address, uint8_t *value) {
    memory_bus *bus = userdata;
    if (bus == NULL || value == NULL || address >= ROM_SIZE) return 0;
    size_t attempt = bus->byte_reads++;
    if (attempt < MAX_WRITES) bus->byte_read_addresses[attempt] = address;
    *value = bus->rom[address];
    return 1;
}

static int write_guest_word(void *userdata, uint32_t address, uint16_t value) {
    memory_bus *bus = userdata;
    if (bus == NULL || (address & 1u) != 0u) {
        return 0;
    }
    size_t attempt = bus->write_attempts++;
    if (attempt < MAX_WRITES) {
        bus->write_addresses[attempt] = address;
        bus->write_values[attempt] = value;
    }
    if (bus->fail_write_on != 0u && bus->write_attempts == bus->fail_write_on) {
        return 0;
    }
    bus->successful_writes++;
    return 1;
}

static int write_guest_byte(void *userdata, uint32_t address, uint8_t value) {
    memory_bus *bus = userdata;
    if (bus == NULL) return 0;
    size_t attempt = bus->write_attempts++;
    if (attempt < MAX_WRITES) {
        bus->byte_write_addresses[attempt] = address;
        bus->byte_write_values[attempt] = value;
        bus->write_callback_pcs[attempt] = owned_cpu_current_instruction_pc(cpu);
    }
    if (bus->fail_write_on != 0u && bus->write_attempts == bus->fail_write_on) return 0;
    if (address < ROM_SIZE) bus->rom[address] = value;
    bus->successful_writes++;
    return 1;
}

void setUp(void) {
    memset(&memory, 0, sizeof(memory));
    cpu = NULL;
}

void tearDown(void) {
    owned_cpu_destroy(cpu);
    cpu = NULL;
}

static void set_vector(uint32_t address, uint32_t value) {
    memory.rom[address] = (uint8_t)(value >> 24);
    memory.rom[address + 1u] = (uint8_t)(value >> 16);
    memory.rom[address + 2u] = (uint8_t)(value >> 8);
    memory.rom[address + 3u] = (uint8_t)value;
}

static void create_cpu(void) {
    set_vector(0u, UINT32_C(0x2000));
    set_vector(4u, UINT32_C(0x100));
    owned_cpu_bus bus = {&memory, read_guest_word, write_guest_word, write_guest_byte, read_guest_byte};
    owned_cpu_allocator allocator = {NULL, allocate_memory, release_memory};
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      owned_cpu_create(OWNED_CPU_MODEL_MC68000, bus, allocator, &cpu));
    TEST_ASSERT_NOT_NULL(cpu);
}

static void bsr_word_pushes_return_pc_and_branches_in_18_cycles(void) {
    create_cpu();
    const uint8_t program[] = {0x61u, 0x00u, 0x00u, 0x04u, 0x4eu, 0x71u};
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(18));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(18u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(2u, memory.write_attempts);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1ffc), memory.write_addresses[0]);
    TEST_ASSERT_EQUAL_HEX16(0u, memory.write_values[0]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1ffe), memory.write_addresses[1]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x0104), memory.write_values[1]);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x106), observation.pc);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1ffc), observation.address_registers[7]);
    TEST_ASSERT_EQUAL_HEX16(0u, (uint16_t)(observation.sr & UINT16_C(0x000f)));
}

static void bsr_byte_pushes_return_pc_and_branches_for_signed_offsets(void) {
    static const struct {
        uint8_t displacement;
        uint32_t target;
    } cases[] = {
        {UINT8_C(0x80), UINT32_C(0x082)},
        {UINT8_C(0xfe), UINT32_C(0x100)},
        {UINT8_C(0xff), UINT32_C(0x101)},
        {UINT8_C(0x01), UINT32_C(0x103)},
        {UINT8_C(0x7f), UINT32_C(0x181)},
    };

    create_cpu();
    for (unsigned user_mode = 0u; user_mode < 2u; ++user_mode) {
        for (size_t index = 0u; index < sizeof(cases) / sizeof(cases[0]);
             ++index) {
            const uint8_t program[] = {UINT8_C(0x61), cases[index].displacement};
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              reset_with_program(program, sizeof(program)));
            owned_cpu_state before;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_capture_state(cpu, &before));
            for (unsigned reg = 0u; reg < 8u; ++reg) {
                before.data_registers[reg] = UINT32_C(0x12340000) + reg;
                if (reg < 7u)
                    before.address_registers[reg] =
                        UINT32_C(0x40) + reg * UINT32_C(4);
            }
            before.ssp = UINT32_C(0x180);
            before.usp = UINT32_C(0x1a0);
            const uint32_t active_stack = user_mode != 0u
                ? before.usp : before.ssp;
            before.address_registers[7] = active_stack;
            before.sr = user_mode != 0u
                ? UINT16_C(0x001f) : UINT16_C(0x271f);
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_restore_state(cpu, &before));

            const size_t reads_before = memory.reads;
            const size_t writes_before = memory.write_attempts;
            const owned_cpu_run_result result =
                owned_cpu_run(cpu, UINT64_C(18));
            TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
            TEST_ASSERT_EQUAL_UINT64(18u, result.elapsed_cycles);
            TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
            TEST_ASSERT_EQUAL_UINT(reads_before + 1u, memory.reads);
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100),
                                    memory.read_addresses[reads_before]);
            TEST_ASSERT_EQUAL_UINT(writes_before + 2u,
                                   memory.write_attempts);
            const uint32_t pushed_at = active_stack - UINT32_C(4);
            TEST_ASSERT_EQUAL_HEX32(pushed_at,
                memory.write_addresses[writes_before]);
            TEST_ASSERT_EQUAL_HEX16(0u,
                memory.write_values[writes_before]);
            TEST_ASSERT_EQUAL_HEX32(pushed_at + UINT32_C(2),
                memory.write_addresses[writes_before + 1u]);
            TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x0102),
                memory.write_values[writes_before + 1u]);

            owned_cpu_state after;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_capture_state(cpu, &after));
            TEST_ASSERT_EQUAL_HEX32(cases[index].target, after.pc);
            TEST_ASSERT_EQUAL_HEX16(before.sr, after.sr);
            TEST_ASSERT_EQUAL_HEX32(pushed_at, after.address_registers[7]);
            TEST_ASSERT_EQUAL_HEX32(user_mode != 0u ? UINT32_C(0x180) : pushed_at,
                                    after.ssp);
            TEST_ASSERT_EQUAL_HEX32(user_mode != 0u ? pushed_at : UINT32_C(0x1a0),
                                    after.usp);
            for (unsigned reg = 0u; reg < 8u; ++reg) {
                TEST_ASSERT_EQUAL_HEX32(before.data_registers[reg],
                                        after.data_registers[reg]);
                if (reg < 7u)
                    TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg],
                                            after.address_registers[reg]);
            }
        }
    }
}

static void bsr_short_forms_on_odd_user_stack_enter_address_error(void) {
    static const struct {
        uint8_t program[4];
        size_t program_length;
        size_t instruction_reads;
    } cases[] = {
        {{UINT8_C(0x61), 0u, 0u, UINT8_C(0x04)}, 4u, 2u},
        {{UINT8_C(0x61), UINT8_C(0x02), 0u, 0u}, 2u, 1u},
    };

    create_cpu();
    for (size_t index = 0u; index < sizeof(cases) / sizeof(cases[0]); ++index) {
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          reset_with_program(cases[index].program,
                                             cases[index].program_length));
        set_vector(12u, UINT32_C(0x140));
        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_capture_state(cpu, &before));
        before.sr = UINT16_C(0x001f);
        before.ssp = UINT32_C(0x2000);
        before.usp = UINT32_C(0x1f1);
        before.address_registers[7] = before.usp;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_restore_state(cpu, &before));

        const size_t reads_before = memory.reads;
        const size_t writes_before = memory.write_attempts;
        const owned_cpu_run_result result =
            owned_cpu_run(cpu, UINT64_C(50));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(50u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(0u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(cases[index].instruction_reads + 2u,
                               memory.reads - reads_before);
        TEST_ASSERT_EQUAL_UINT(writes_before + 7u,
                               memory.write_attempts);
        for (size_t write = writes_before; write < memory.write_attempts; ++write)
            TEST_ASSERT_NOT_EQUAL(UINT32_C(0x1ed),
                                  memory.write_addresses[write]);

        owned_cpu_state after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_capture_state(cpu, &after));
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x140), after.pc);
        TEST_ASSERT_EQUAL_UINT8(3u, after.last_exception_vector);
        TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x201f), after.sr);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1f1), after.usp);
        TEST_ASSERT_EQUAL_HEX32(after.ssp, after.address_registers[7]);
    }
}

static void rts_restores_return_pc_and_stack_in_16_cycles(void) {
    create_cpu();
    memory.rom[0] = 0x00u;
    memory.rom[1] = 0x00u;
    memory.rom[2] = 0x01u;
    memory.rom[3] = 0xf0u;
    const uint8_t program[] = {0x4eu, 0x75u};
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    memory.rom[0x1f0] = 0x00u;
    memory.rom[0x1f1] = 0x00u;
    memory.rom[0x1f2] = 0x01u;
    memory.rom[0x1f3] = 0x20u;
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(16));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(16u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x120), observation.pc);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1f4), observation.address_registers[7]);
}

static void jsr_pc_displacement_pushes_return_pc_in_18_cycles(void) {
    create_cpu();
    const uint8_t program[] = {
        0x4eu, 0xbau, 0x00u, 0x10u, /* JSR d16(PC), PC base is extension word */
        0x4eu, 0x71u};
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(18));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(18u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(2u, memory.write_attempts);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1ffc), memory.write_addresses[0]);
    TEST_ASSERT_EQUAL_HEX16(0u, memory.write_values[0]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1ffe), memory.write_addresses[1]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x0104), memory.write_values[1]);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x112), observation.pc);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1ffc), observation.address_registers[7]);

    const uint8_t unsupported_absolute_short[] = {
        0x4eu, 0xb8u, 0x01u, 0x20u}; /* JSR absolute-short remains unsupported. */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(
        unsupported_absolute_short, sizeof(unsupported_absolute_short)));
    result = owned_cpu_run(cpu, UINT64_C(30));
    TEST_ASSERT_EQUAL(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x4eb8), result.instruction_register);
}

static void addq_byte_displacement_address_updates_one_byte_in_16_cycles(void) {
    create_cpu();
    const uint8_t program[] = {
        0x52, 0x28, 0, 4, /* ADDQ.B #1,(d16,A0) */
        0x52, 0x08}; /* ADDQ.B #1,(A0) remains unsupported. */
    memory.rom[0x184] = 0x7fu;
    memory.rom[0x185] = 0x42u;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.address_registers[0] = UINT32_C(0x180);
    state.sr = UINT16_C(0x2710);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(16));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(16u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(1u, memory.byte_reads);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x184), memory.byte_read_addresses[0]);
    TEST_ASSERT_EQUAL_UINT(1u, memory.write_attempts);
    TEST_ASSERT_EQUAL_UINT(1u, memory.successful_writes);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x184), memory.byte_write_addresses[0]);
    TEST_ASSERT_EQUAL_HEX8(0x80u, memory.byte_write_values[0]);
    TEST_ASSERT_EQUAL_HEX8(0x80u, memory.rom[0x184]);
    TEST_ASSERT_EQUAL_HEX8(0x42u, memory.rom[0x185]);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x270a), observation.sr);
    result = owned_cpu_run(cpu, UINT64_C(16));
    TEST_ASSERT_EQUAL(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason);
}

static void addq_long_displacement_updates_all_bases_and_flags_in_20_cycles(void) {
    static const uint32_t values[] = {
        UINT32_C(0x7fffffff), UINT32_C(0xfffffffe), UINT32_C(0x7ffffff8),
        UINT32_C(0xffffffff), UINT32_C(0x80000000), UINT32_C(0xfffffff8),
        UINT32_C(0x12345678), UINT32_C(0xfffffff8),
    };
    for (unsigned reg = 0u; reg < 8u; ++reg) {
        setUp();
        create_cpu();
        const unsigned quick = reg + 1u;
        const int16_t displacement = (reg & 1u) == 0u ? INT16_C(32) : INT16_C(-32);
        const uint32_t target = UINT32_C(0x0180) + reg * 4u;
        const uint32_t base = displacement > 0
            ? target - (uint32_t)displacement : target + (uint32_t)(-displacement);
        const uint16_t opcode = (uint16_t)(UINT16_C(0x50a8) |
            (uint16_t)((quick & 7u) << 9) | (uint16_t)reg);
        uint8_t program[4];
        size_t length = 0u;
        emit_word(program, &length, opcode);
        emit_word(program, &length, (uint16_t)displacement);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, length));
        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
        before.address_registers[reg] = base;
        before.ssp = before.address_registers[7];
        before.sr = UINT16_C(0x271f);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));

        const uint32_t old_value = values[reg];
        const uint64_t full_sum = (uint64_t)old_value + (uint64_t)quick;
        const uint32_t result_value = (uint32_t)full_sum;
        memory.rom[target] = (uint8_t)(old_value >> 24);
        memory.rom[target + 1u] = (uint8_t)(old_value >> 16);
        memory.rom[target + 2u] = (uint8_t)(old_value >> 8);
        memory.rom[target + 3u] = (uint8_t)old_value;
        const size_t reads_before = memory.reads;
        const size_t writes_before = memory.write_attempts;
        const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(20));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(20u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(4u, memory.reads - reads_before);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100), memory.read_addresses[reads_before]);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102), memory.read_addresses[reads_before + 1u]);
        TEST_ASSERT_EQUAL_HEX32(target, memory.read_addresses[reads_before + 2u]);
        TEST_ASSERT_EQUAL_HEX32(target + UINT32_C(2), memory.read_addresses[reads_before + 3u]);
        TEST_ASSERT_EQUAL_UINT(writes_before + 2u, memory.write_attempts);
        TEST_ASSERT_EQUAL_HEX32(target, memory.write_addresses[writes_before]);
        TEST_ASSERT_EQUAL_HEX16((uint16_t)(result_value >> 16),
                                memory.write_values[writes_before]);
        TEST_ASSERT_EQUAL_HEX32(target + UINT32_C(2), memory.write_addresses[writes_before + 1u]);
        TEST_ASSERT_EQUAL_HEX16((uint16_t)result_value,
                                memory.write_values[writes_before + 1u]);

        uint16_t expected_sr = UINT16_C(0x2700);
        if (result_value == 0u) expected_sr |= UINT16_C(0x0004);
        if ((result_value & UINT32_C(0x80000000)) != 0u)
            expected_sr |= UINT16_C(0x0008);
        if (((~(old_value ^ (uint32_t)quick) & (old_value ^ result_value)) &
             UINT32_C(0x80000000)) != 0u)
            expected_sr |= UINT16_C(0x0002);
        if (full_sum > UINT32_MAX) expected_sr |= UINT16_C(0x0011);
        owned_cpu_state after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &after));
        TEST_ASSERT_EQUAL_HEX16(expected_sr, after.sr);
        for (unsigned address_register = 0u; address_register < 8u; ++address_register)
            TEST_ASSERT_EQUAL_HEX32(before.address_registers[address_register],
                                    after.address_registers[address_register]);
        TEST_ASSERT_EQUAL_HEX32(before.ssp, after.ssp);
        tearDown();
    }
}

static void addq_long_displacement_odd_address_takes_vector_three_before_operand_access(void) {
    setUp();
    set_vector(12u, UINT32_C(0x140));
    create_cpu();
    const uint8_t program[] = {0x52u, 0xa8u, 0x00u, 0x01u}; /* ADDQ.L #1,(1,A0) */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_state before;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
    before.address_registers[0] = UINT32_C(0x0180);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));
    const size_t reads_before = memory.reads;
    (void)owned_cpu_run(cpu, UINT64_C(50));
    owned_cpu_observation after;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
    TEST_ASSERT_EQUAL_UINT8(3u, after.last_exception_vector);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x0180), after.address_registers[0]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100), memory.read_addresses[reads_before]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102), memory.read_addresses[reads_before + 1u]);
    for (size_t i = reads_before; i < memory.reads && i < ROM_SIZE; ++i) {
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x0181), memory.read_addresses[i]);
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x0182), memory.read_addresses[i]);
    }
    for (size_t i = 0u; i < memory.write_attempts && i < MAX_WRITES; ++i) {
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x0181), memory.write_addresses[i]);
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x0182), memory.write_addresses[i]);
    }
    tearDown();
}

static void addq_long_displacement_neighbors_stay_unsupported(void) {
    static const uint16_t opcodes[] = {
        UINT16_C(0x5290), /* ADDQ.L #1,(A0) */
        UINT16_C(0x5268), /* ADDQ.W #1,(d16,A0) */
        UINT16_C(0x53a8), /* SUBQ.L #1,(d16,A0) */
    };
    for (size_t i = 0u; i < sizeof(opcodes) / sizeof(opcodes[0]); ++i) {
        setUp();
        create_cpu();
        uint8_t program[4];
        size_t length = 0u;
        emit_word(program, &length, opcodes[i]);
        emit_word(program, &length, UINT16_C(0x0010));
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, length));
        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
        const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(32));
        TEST_ASSERT_EQUAL(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason);
        TEST_ASSERT_EQUAL_UINT64(0u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(0u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        owned_cpu_state after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &after));
        TEST_ASSERT_EQUAL_HEX16(before.sr, after.sr);
        for (unsigned reg = 0u; reg < 8u; ++reg)
            TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg], after.address_registers[reg]);
        tearDown();
    }
}

static void jsr_absolute_long_pushes_return_pc_in_20_cycles(void) {
    create_cpu();
    const uint8_t program[] = {
        0x4e, 0xb9, 0x00, 0x00, 0x01, 0x20, /* JSR absolute-long */
        0x4e, 0x71};
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(20));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(20u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(2u, memory.write_attempts);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1ffc), memory.write_addresses[0]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1ffe), memory.write_addresses[1]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x0106), memory.write_values[1]);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x120), observation.pc);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1ffc), observation.address_registers[7]);
}

static void movem_long_postincrement_loads_registers_and_updates_base(void) {
    create_cpu();
    const uint8_t program[] = {
        0x41u, 0xf9u, 0x00u, 0x00u, 0x01u, 0x80u, /* LEA $180,A0 */
        0x4cu, 0xd8u, 0x02u, 0x03u}; /* MOVEM.L (A0)+,D0/D1/A1 */
    const uint32_t values[] = {
        UINT32_C(0x11223344), UINT32_C(0x55667788), UINT32_C(0x99aabbcc)};
    for (size_t i = 0u; i < 3u; ++i) {
        const uint32_t address = UINT32_C(0x180) + (uint32_t)i * UINT32_C(4);
        memory.rom[address] = (uint8_t)(values[i] >> 24);
        memory.rom[address + 1u] = (uint8_t)(values[i] >> 16);
        memory.rom[address + 2u] = (uint8_t)(values[i] >> 8);
        memory.rom[address + 3u] = (uint8_t)values[i];
    }
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(48));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(48u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(2u, result.instructions);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(values[0], observation.data_registers[0]);
    TEST_ASSERT_EQUAL_HEX32(values[1], observation.data_registers[1]);
    TEST_ASSERT_EQUAL_HEX32(values[2], observation.address_registers[1]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x18c), observation.address_registers[0]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x10a), observation.pc);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2700), observation.sr);

    const uint8_t base_register_in_mask[] = {
        0x41u, 0xf9u, 0x00u, 0x00u, 0x01u, 0x80u,
        0x4cu, 0xd8u, 0x01u, 0x01u}; /* MOVEM.L (A0)+,D0/A0 */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(
        base_register_in_mask, sizeof(base_register_in_mask)));
    result = owned_cpu_run(cpu, UINT64_C(40));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(40u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(values[0], observation.data_registers[0]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x188), observation.address_registers[0]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2700), observation.sr);

    const uint8_t unsupported_indirect[] = {
        0x4cu, 0xd0u, 0x00u, 0x01u}; /* MOVEM.L (A0),D0 remains unsupported. */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(
        unsupported_indirect, sizeof(unsupported_indirect)));
    result = owned_cpu_run(cpu, UINT64_C(30));
    TEST_ASSERT_EQUAL(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x4cd0), result.instruction_register);
}

/* M68000 Family Programmer's Reference Manual MOVEM, pp. 4-127 to 4-130;
 * MC68000 User's Manual Rev. 9.1 Sections 6.3.9.1 and 6.3.10, Fig. 6-7, and
 * Table 8-14 printed p. 8-11 (address error: 50 clocks). */
static void movem_long_postincrement_odd_address_enters_address_error(void) {
    create_cpu();
    const uint8_t program[] = {0x4cu, 0xd9u, 0x00u, 0x03u}; /* (A1)+ -> D0/D1 */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    set_vector(12u, UINT32_C(0x140));
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.address_registers[1] = UINT32_C(0x1e1);
    state.data_registers[0] = UINT32_C(0x11223344);
    state.data_registers[1] = UINT32_C(0x55667788);
    state.sr = UINT16_C(0x271f);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));

    const size_t reads_before = memory.reads;
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(50));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(50u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(0u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(reads_before + 4u, memory.reads); /* opcode, mask, vector */
    TEST_ASSERT_EQUAL_UINT(7u, memory.write_attempts); /* exception frame only */

    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_UINT8(3u, observation.last_exception_vector);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x140), observation.pc);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1e1), observation.address_registers[1]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x11223344), observation.data_registers[0]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x55667788), observation.data_registers[1]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1ff4), memory.write_addresses[4]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x0000), memory.write_values[4]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1ff6), memory.write_addresses[5]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x01e1), memory.write_values[5]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1ff2), memory.write_addresses[6]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x001d), memory.write_values[6]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x4cd9), memory.write_values[3]);
}

static void movea_long_postincrement_loads_address_register_in_12_cycles(void) {
    create_cpu();
    const uint8_t program[] = {
        0x41u, 0xf9u, 0x00u, 0x00u, 0x01u, 0x80u, /* LEA $180,A0 */
        0x22u, 0x58u}; /* MOVEA.L (A0)+,A1 */
    const uint32_t value = UINT32_C(0x89abcdef);
    memory.rom[0x180] = (uint8_t)(value >> 24);
    memory.rom[0x181] = (uint8_t)(value >> 16);
    memory.rom[0x182] = (uint8_t)(value >> 8);
    memory.rom[0x183] = (uint8_t)value;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    /* MC68000 UM Rev. 9.1 Table 8-10 (p. 8-8) LEA (xxx).L 12(3/0) plus
     * Table 8-3 (p. 8-3) MOVE.L (An)+,An 12(3/0): 24 clocks, 6 reads, 0 writes. */
    const size_t reads_before = memory.reads;
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(24));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(24u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(2u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(6u, memory.reads - reads_before);
    TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
    TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(value, observation.address_registers[1]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x184), observation.address_registers[0]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2700), observation.sr);

    const uint8_t unsupported_predecrement[] = {
        0x22u, 0x60u}; /* MOVEA.L -(A0),A1 remains unsupported. */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(
        unsupported_predecrement, sizeof(unsupported_predecrement)));
    result = owned_cpu_run(cpu, UINT64_C(24));
    TEST_ASSERT_EQUAL(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2260), result.instruction_register);
}

static void movea_long_address_register_to_address_register_uses_4_cycles(void) {
    create_cpu();
    const uint8_t program[] = {
        0x26, 0x4a, /* MOVEA.L A2,A3 */
        0x24, 0x4a}; /* MOVEA.L A2,A2 */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.address_registers[2] = UINT32_C(0x12345678);
    state.sr = UINT16_C(0x271f);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(4));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(4u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x12345678), observation.address_registers[3]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x271f), observation.sr);
    result = owned_cpu_run(cpu, UINT64_C(4));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(4u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x12345678), observation.address_registers[2]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x271f), observation.sr);

    /* A neighboring MOVE.L (An),Dn encoding is outside this MOVEA-only slice.
     * (MOVE.L An,Dn itself was admitted in plan 05-11; this control moved to
     * the still-unsupported (An) source.) */
    const uint8_t wrong_destination[] = {0x24, 0x12};
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      reset_with_program(wrong_destination, sizeof(wrong_destination)));
    result = owned_cpu_run(cpu, UINT64_C(4));
    TEST_ASSERT_EQUAL(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason);
}

/* Guest-observed encoding (05-11): MOVE.L An,(d16,An). The MOVEA.L An,An
 * decode mask once ignored the destination mode, so this store ran as a
 * register copy, overwrote the base register and desynchronized the PC. */
static void move_long_address_register_to_displacement_stores_in_16_cycles(void) {
    create_cpu();
    const uint8_t program[] = {
        0x2b, 0x4b, 0x00, 0x20,  /* MOVE.L A3,(32,A5) */
        0x2b, 0x4b, 0xff, 0xf0,  /* MOVE.L A3,(-16,A5) */
        0x2b, 0x4b, 0x00, 0x21}; /* MOVE.L A3,(33,A5): odd destination */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.address_registers[3] = UINT32_C(0x89abcdef);
    state.address_registers[5] = UINT32_C(0x1f0);
    state.sr = UINT16_C(0x271f); /* X N Z V C all set beforehand */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    const size_t reads_before = memory.reads;
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(16));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(16u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(2u, memory.reads - reads_before);
    TEST_ASSERT_EQUAL_UINT(2u, memory.write_attempts);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x210), memory.write_addresses[0]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x89ab), memory.write_values[0]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x212), memory.write_addresses[1]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0xcdef), memory.write_values[1]);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104), observation.pc);
    /* Source and base are unchanged (the defect clobbered the base). */
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x89abcdef), observation.address_registers[3]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1f0), observation.address_registers[5]);
    /* N set from bit 31, Z/V/C cleared, X preserved. */
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2718), observation.sr);

    /* Negative displacement is sign extended; zero value sets Z and clears N. */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.address_registers[3] = 0u;
    state.sr = UINT16_C(0x2713); /* X set, V and C set, N and Z clear */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    result = owned_cpu_run(cpu, UINT64_C(16));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(16u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT(4u, memory.write_attempts);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1e0), memory.write_addresses[2]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1e2), memory.write_addresses[3]);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2714), observation.sr);

    /* An odd destination enters the address-error path with no operand write.
     * The exception charge itself is not asserted here (see ORACLE.md
     * "Interrupt and exception entry table selection"). */
    set_vector(12u, UINT32_C(0x140));
    result = owned_cpu_run(cpu, UINT64_C(200));
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_UINT8(3u, observation.last_exception_vector);
    for (size_t index = 4u; index < memory.write_attempts && index < MAX_WRITES; ++index)
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x211), memory.write_addresses[index]);
}

/* Guest-observed no-input attract continuation: MOVE.L An,-(Am). The address
 * register source is sampled before the destination register is decremented;
 * the full long is written high word first, flags follow MOVE, and only the
 * destination address register changes. */
static void move_long_address_register_to_predecrement_stores_in_12_cycles(void) {
    for (unsigned source_register = 0u; source_register < 8u; ++source_register) {
        for (unsigned destination_register = 0u; destination_register < 8u;
             ++destination_register) {
            memset(&memory, 0, sizeof(memory));
            create_cpu();
            const uint16_t opcode = (uint16_t)(UINT16_C(0x2108) |
                (uint16_t)(destination_register << 9) |
                (uint16_t)source_register);
            const uint8_t program[] = {
                (uint8_t)(opcode >> 8), (uint8_t)opcode};
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              reset_with_program(program, sizeof(program)));

            owned_cpu_state before;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_capture_state(cpu, &before));
            for (unsigned reg = 0u; reg < 8u; ++reg)
                before.address_registers[reg] =
                    UINT32_C(0x400) + (uint32_t)(reg * 0x20u);
            uint32_t source_value = UINT32_C(0x89abcdef) ^
                ((uint32_t)source_register * UINT32_C(0x01010101));
            if (source_register == 0u) source_value = 0u;
            if (source_register == 1u) source_value = UINT32_C(0x80000000);
            before.address_registers[source_register] = source_value;
            const uint32_t destination_before =
                UINT32_C(0x400) + (uint32_t)(destination_register * 0x20u);
            before.address_registers[destination_register] = destination_before;
            source_value = before.address_registers[source_register];
            before.sr = UINT16_C(0x271f);
            before.ssp = before.address_registers[7];
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_restore_state(cpu, &before));

            const size_t reads_before = memory.reads;
            const size_t writes_before = memory.write_attempts;
            const owned_cpu_run_result result =
                owned_cpu_run(cpu, UINT64_C(12));
            TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
            TEST_ASSERT_EQUAL_UINT64(UINT64_C(12), result.elapsed_cycles);
            TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
            TEST_ASSERT_EQUAL_UINT(reads_before + 1u, memory.reads);
            TEST_ASSERT_EQUAL_UINT(writes_before + 2u, memory.write_attempts);

            const uint32_t destination = destination_before - UINT32_C(4);
            TEST_ASSERT_EQUAL_HEX32(destination,
                                    memory.write_addresses[writes_before]);
            TEST_ASSERT_EQUAL_HEX16((uint16_t)(source_value >> 16),
                                    memory.write_values[writes_before]);
            TEST_ASSERT_EQUAL_HEX32(destination + UINT32_C(2),
                                    memory.write_addresses[writes_before + 1u]);
            TEST_ASSERT_EQUAL_HEX16((uint16_t)source_value,
                                    memory.write_values[writes_before + 1u]);

            owned_cpu_observation after;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_observe(cpu, &after));
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102), after.pc);
            for (unsigned reg = 0u; reg < 8u; ++reg) {
                const uint32_t expected = reg == destination_register
                    ? destination : before.address_registers[reg];
                TEST_ASSERT_EQUAL_HEX32(expected,
                                        after.address_registers[reg]);
            }
            uint16_t expected_sr = UINT16_C(0x2710);
            if (source_value == 0u)
                expected_sr = (uint16_t)(expected_sr | UINT16_C(0x0004));
            if ((source_value & UINT32_C(0x80000000)) != 0u)
                expected_sr = (uint16_t)(expected_sr | UINT16_C(0x0008));
            TEST_ASSERT_EQUAL_HEX16(expected_sr, after.sr);
            owned_cpu_destroy(cpu);
            cpu = NULL;
        }
    }
}

/* Guest-observed encoding (05-27): MOVE.L Dn,(d16,An). The source data
 * register is written as two words; the displacement is signed and flags
 * follow MOVE semantics while X is preserved. */
static void move_long_data_register_to_displacement_stores_in_16_cycles(void) {
    create_cpu();
    const uint8_t program[] = {
        0x2b, 0x43, 0x00, 0x20,  /* MOVE.L D3,(32,A5) */
        0x2b, 0x43, 0xff, 0xf0,  /* MOVE.L D3,(-16,A5) */
        0x2b, 0x43, 0x00, 0x21}; /* MOVE.L D3,(33,A5): odd destination */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.data_registers[3] = UINT32_C(0x89abcdef);
    state.address_registers[5] = UINT32_C(0x1f0);
    state.sr = UINT16_C(0x271f); /* X N Z V C all set beforehand */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    const size_t reads_before = memory.reads;
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(16));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(16u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(2u, memory.reads - reads_before);
    TEST_ASSERT_EQUAL_UINT(2u, memory.write_attempts);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x210), memory.write_addresses[0]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x89ab), memory.write_values[0]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x212), memory.write_addresses[1]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0xcdef), memory.write_values[1]);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104), observation.pc);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x89abcdef), observation.data_registers[3]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1f0), observation.address_registers[5]);
    /* N set from bit 31, Z/V/C cleared, X preserved. */
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2718), observation.sr);

    /* Negative displacement is sign extended; zero value sets Z and clears N. */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.data_registers[3] = 0u;
    state.sr = UINT16_C(0x2713); /* X set, V and C set, N and Z clear */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    result = owned_cpu_run(cpu, UINT64_C(16));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(16u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT(4u, memory.write_attempts);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1e0), memory.write_addresses[2]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1e2), memory.write_addresses[3]);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2714), observation.sr);

    /* An odd destination enters the address-error path without a target write. */
    set_vector(12u, UINT32_C(0x140));
    result = owned_cpu_run(cpu, UINT64_C(200));
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_UINT8(3u, observation.last_exception_vector);
    for (size_t index = 4u; index < memory.write_attempts && index < MAX_WRITES; ++index)
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x211), memory.write_addresses[index]);
}

/* Guest-observed encoding (05-27): MOVE.L Dn,(d8,An,Xn). PRM section 2.2.7
 * p. 2-9 defines the signed byte displacement and brief index extension;
 * bits 10-8 are reserved on MC68000. PRM MOVE pp. 4-116 to 4-118 supplies
 * longword/flag semantics. User's Manual Rev. 9.1 Table 8-3 (p. 8-3):
 * Dn to indexed destination is 18(2/2). */
static void move_long_data_register_to_indexed_displacement_uses_18_cycles(void) {
    create_cpu();
    const uint8_t program[] = {
        0x2b, 0x83, 0x20, 0x08, /* MOVE.L D3,(8,A5,D2.W) */
        0x2b, 0x83, 0xc8, 0xfc, /* MOVE.L D3,(-4,A5,A4.L) */
        0x2b, 0x83, 0x20, 0x09  /* MOVE.L D3,(9,A5,D2.W): odd target */
    };
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    set_vector(12u, UINT32_C(0x140));
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.data_registers[2] = UINT32_C(0x1234fff0); /* word index is -16 */
    state.data_registers[3] = UINT32_C(0x89abcdef);
    state.address_registers[4] = UINT32_C(0x20);   /* long address-register index */
    state.address_registers[5] = UINT32_C(0x200);
    state.sr = UINT16_C(0x271f); /* X N Z V C all set beforehand */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));

    size_t reads_before = memory.reads;
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(18));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(18u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(2u, memory.reads - reads_before);
    TEST_ASSERT_EQUAL_UINT(2u, memory.write_attempts);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1f8), memory.write_addresses[0]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x89ab), memory.write_values[0]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1fa), memory.write_addresses[1]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0xcdef), memory.write_values[1]);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104), observation.pc);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x200), observation.address_registers[5]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x20), observation.address_registers[4]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x89abcdef), observation.data_registers[3]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2718), observation.sr);

    /* Long address-register index and signed negative byte displacement. */
    reads_before = memory.reads;
    result = owned_cpu_run(cpu, UINT64_C(18));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(18u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(2u, memory.reads - reads_before);
    TEST_ASSERT_EQUAL_UINT(4u, memory.write_attempts);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x21c), memory.write_addresses[2]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x89ab), memory.write_values[2]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x21e), memory.write_addresses[3]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0xcdef), memory.write_values[3]);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x108), observation.pc);

    /* An odd indexed longword destination takes the address-error path and
     * does not write either word of the target operand. */
    const size_t writes_before_exception = memory.write_attempts;
    (void)owned_cpu_run(cpu, UINT64_C(200));
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_UINT8(3u, observation.last_exception_vector);
    for (size_t index = writes_before_exception;
         index < memory.write_attempts && index < MAX_WRITES; ++index) {
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x1f9), memory.write_addresses[index]);
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x1fb), memory.write_addresses[index]);
    }
}

static void move_long_data_register_to_indexed_displacement_neighbors_stay_unsupported(void) {
    static const struct {
        uint8_t program[4];
        const char *name;
    } neighbors[] = {
        {{0x2b, 0x93, 0x20, 0x08}, "MOVE.L (A3),(d8,A5,D2.W)"},
        {{0x2b, 0x83, 0x27, 0x08}, "MOVE.L D3,unsupported full extension"},
    };
    for (size_t index = 0u; index < sizeof(neighbors) / sizeof(neighbors[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(neighbors[index].program, 4u));
        owned_cpu_state state;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
        state.data_registers[2] = UINT32_C(0x1234fff0);
        state.data_registers[3] = UINT32_C(0x89abcdef);
        state.address_registers[3] = UINT32_C(0x180);
        state.address_registers[5] = UINT32_C(0x200);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
        owned_cpu_observation before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &before));
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(32));
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason,
                                  neighbors[index].name);
        owned_cpu_observation after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
        TEST_ASSERT_EQUAL_HEX32_MESSAGE(before.pc, after.pc, neighbors[index].name);
        TEST_ASSERT_EQUAL_HEX32_MESSAGE(UINT32_C(0x89abcdef), after.data_registers[3],
                                        neighbors[index].name);
        TEST_ASSERT_EQUAL_HEX32_MESSAGE(UINT32_C(0x180), after.address_registers[3],
                                        neighbors[index].name);
        TEST_ASSERT_EQUAL_HEX32_MESSAGE(UINT32_C(0x200), after.address_registers[5],
                                        neighbors[index].name);
        TEST_ASSERT_EQUAL_UINT_MESSAGE(0u, memory.write_attempts, neighbors[index].name);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* Guest-observed encoding (05-27): MOVE.L (d16,An),(d16,An). Each
 * displacement is signed; the longword transfers as two big-endian words.
 * PRM MOVE, pp. 4-116 to 4-118: X is preserved, N/Z reflect the result, V/C
 * clear. User's Manual Rev. 9.1 Table 8-3 (printed p. 8-3): 28(5/2). */
static void move_long_displacement_to_displacement_uses_28_cycles(void) {
    create_cpu();
    const uint8_t program[] = {
        0x23, 0x68, 0x00, 0x20, 0xff, 0xf0, /* MOVE.L (32,A0),(-16,A1) */
        0x23, 0x68, 0x00, 0x24, 0x00, 0x10  /* MOVE.L (36,A0),(16,A1) */
    };
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    memory.rom[0x1a0] = 0x89u;
    memory.rom[0x1a1] = 0xabu;
    memory.rom[0x1a2] = 0xcdu;
    memory.rom[0x1a3] = 0xefu;
    memory.rom[0x1a4] = 0u;
    memory.rom[0x1a5] = 0u;
    memory.rom[0x1a6] = 0u;
    memory.rom[0x1a7] = 0u;
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.address_registers[0] = UINT32_C(0x180);
    state.address_registers[1] = UINT32_C(0x220);
    state.sr = UINT16_C(0x271f); /* X N Z V C set before negative result */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));

    size_t reads_before = memory.reads;
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(28));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(28u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(5u, memory.reads - reads_before);
    TEST_ASSERT_EQUAL_UINT(2u, memory.write_attempts);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x210), memory.write_addresses[0]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x89ab), memory.write_values[0]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x212), memory.write_addresses[1]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0xcdef), memory.write_values[1]);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x106), observation.pc);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x180), observation.address_registers[0]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x220), observation.address_registers[1]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2718), observation.sr);

    /* A zero longword sets Z, clears N/V/C and still preserves X. */
    reads_before = memory.reads;
    result = owned_cpu_run(cpu, UINT64_C(28));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(28u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(5u, memory.reads - reads_before);
    TEST_ASSERT_EQUAL_UINT(4u, memory.write_attempts);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x230), memory.write_addresses[2]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x0000), memory.write_values[2]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x232), memory.write_addresses[3]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x0000), memory.write_values[3]);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x10c), observation.pc);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2714), observation.sr);
}

/* Guest-observed encoding (05-27): MOVE.L (d16,An),(d8,An,Xn). The
 * destination uses the MC68000 brief index extension; bits 10-8 remain
 * reserved. PRM §2.2.7 p. 2-9 defines the signed displacements and index;
 * PRM MOVE pp. 4-116 to 4-118 defines flags and transfer behavior. User's
 * Manual Rev. 9.1 Table 8-3 (printed p. 8-3): (d16,An) to indexed is
 * 30(5/2). */
static void move_long_displacement_to_indexed_displacement_uses_30_cycles(void) {
    create_cpu();
    const uint8_t program[] = {
        0x21, 0xac, 0x00, 0x06, 0x20, 0x14, /* MOVE.L (6,A4),(20,A0,D2.W) */
        0x21, 0xac, 0xff, 0xf8, 0xc8, 0xfc  /* MOVE.L (-8,A4),(-4,A0,A4.L) */
    };
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    memory.rom[0x186] = 0x89u;
    memory.rom[0x187] = 0xabu;
    memory.rom[0x188] = 0xcdu;
    memory.rom[0x189] = 0xefu;
    memory.rom[0x178] = 0u;
    memory.rom[0x179] = 0u;
    memory.rom[0x17a] = 0u;
    memory.rom[0x17b] = 0u;
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.data_registers[2] = UINT32_C(0x1234fff0); /* D2.W = -16 */
    state.address_registers[0] = UINT32_C(0x220);
    state.address_registers[4] = UINT32_C(0x180);
    state.sr = UINT16_C(0x271f); /* X N Z V C set before negative result */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));

    size_t reads_before = memory.reads;
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(30));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(30u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(5u, memory.reads - reads_before);
    TEST_ASSERT_EQUAL_UINT(2u, memory.write_attempts);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x224), memory.write_addresses[0]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x89ab), memory.write_values[0]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x226), memory.write_addresses[1]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0xcdef), memory.write_values[1]);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x106), observation.pc);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x220), observation.address_registers[0]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x180), observation.address_registers[4]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2718), observation.sr);

    reads_before = memory.reads;
    result = owned_cpu_run(cpu, UINT64_C(30));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(30u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(5u, memory.reads - reads_before);
    TEST_ASSERT_EQUAL_UINT(4u, memory.write_attempts);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x39c), memory.write_addresses[2]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x0000), memory.write_values[2]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x39e), memory.write_addresses[3]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x0000), memory.write_values[3]);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x10c), observation.pc);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2714), observation.sr);
}

static void move_long_displacement_to_indexed_displacement_neighbors_stay_unsupported(void) {
    static const struct {
        uint8_t program[6];
        const char *name;
    } neighbors[] = {
        {{0x11, 0xac, 0x00, 0x06, 0x20, 0x14}, "MOVE.B (d16,A4),(d8,A0,D2.W)"},
        {{0x31, 0xac, 0x00, 0x06, 0x20, 0x14}, "MOVE.W (d16,A4),(d8,A0,D2.W)"},
        {{0x21, 0xac, 0x00, 0x06, 0x27, 0x08},
         "MOVE.L (d16,A4),unsupported full destination extension"},
    };
    for (size_t index = 0u; index < sizeof(neighbors) / sizeof(neighbors[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          reset_with_program(neighbors[index].program,
                                             sizeof(neighbors[index].program)));
        owned_cpu_state state;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
        state.data_registers[2] = UINT32_C(4);
        state.address_registers[0] = UINT32_C(0x220);
        state.address_registers[4] = UINT32_C(0x180);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
        owned_cpu_observation before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &before));
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(40));
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason,
                                  neighbors[index].name);
        owned_cpu_observation after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
        TEST_ASSERT_EQUAL_HEX32_MESSAGE(before.pc, after.pc, neighbors[index].name);
        TEST_ASSERT_EQUAL_HEX32_MESSAGE(UINT32_C(4), after.data_registers[2],
                                        neighbors[index].name);
        TEST_ASSERT_EQUAL_HEX32_MESSAGE(UINT32_C(0x220), after.address_registers[0],
                                        neighbors[index].name);
        TEST_ASSERT_EQUAL_HEX32_MESSAGE(UINT32_C(0x180), after.address_registers[4],
                                        neighbors[index].name);
        TEST_ASSERT_EQUAL_UINT_MESSAGE(0u, memory.write_attempts, neighbors[index].name);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* Unobserved neighbors of MOVE.L An,(d16,An) must stay unsupported and must
 * not run as MOVEA.L An,An (the former mask defect). */
static void move_long_address_register_neighbors_stay_unsupported(void) {
    static const struct {
        uint8_t program[4];
        const char *name;
    } neighbors[] = {
        {{0x2a, 0x8b, 0x00, 0x00}, "MOVE.L A3,(A5)"},
        {{0x2a, 0xcb, 0x00, 0x00}, "MOVE.L A3,(A5)+"},
        {{0x2b, 0x8b, 0x00, 0x00}, "MOVE.L A3,(d8,A5,Xn)"},
        {{0x2b, 0xcb, 0x00, 0x20}, "MOVE.L A3,(xxx).W"},
        {{0x3b, 0x4b, 0x00, 0x20}, "MOVE.W A3,(d16,A5)"},
        {{0x2b, 0x93, 0x00, 0x00}, "MOVE.L (A3),(d8,A5,Xn)"},
        {{0x2b, 0x53, 0x00, 0x20}, "MOVE.L (A3),(d16,A5)"},
    };
    for (size_t index = 0u; index < sizeof(neighbors) / sizeof(neighbors[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(neighbors[index].program, 4u));
        owned_cpu_state state;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
        state.address_registers[3] = UINT32_C(0x12345678);
        state.address_registers[5] = UINT32_C(0x1f0);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(32));
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason,
                                  neighbors[index].name);
        owned_cpu_observation observation;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
        TEST_ASSERT_EQUAL_HEX32_MESSAGE(UINT32_C(0x1f0), observation.address_registers[5],
                                        neighbors[index].name);
        TEST_ASSERT_EQUAL_UINT_MESSAGE(0u, memory.write_attempts, neighbors[index].name);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* Guest-observed encoding (05-11): CLR.B (d16,An). The 68000 reads the byte
 * before clearing it (PRM CLR note, p. 4-74), so one byte read precedes the
 * single byte write. */
static void clr_byte_displacement_reads_then_clears_in_16_cycles(void) {
    create_cpu();
    const uint8_t program[] = {
        0x42, 0x2d, 0x00, 0x20,  /* CLR.B (32,A5) */
        0x42, 0x2d, 0xff, 0xf0,  /* CLR.B (-16,A5) */
        0x42, 0x2d, 0x00, 0x21}; /* CLR.B (33,A5): odd byte address is legal */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    memory.rom[0x1e0] = 0xaau;
    memory.rom[0x1b0] = 0x55u;
    memory.rom[0x1e1] = 0x77u;
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.address_registers[5] = UINT32_C(0x1c0);
    state.sr = UINT16_C(0x271b); /* X N V C set beforehand, Z clear */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    const size_t reads_before = memory.reads;
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(16));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(16u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    /* Opcode and displacement word fetches, then one byte read and one write. */
    TEST_ASSERT_EQUAL_UINT(2u, memory.reads - reads_before);
    TEST_ASSERT_EQUAL_UINT(1u, memory.byte_reads);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1e0), memory.byte_read_addresses[0]);
    TEST_ASSERT_EQUAL_UINT(1u, memory.write_attempts);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1e0), memory.byte_write_addresses[0]);
    TEST_ASSERT_EQUAL_HEX8(0x00u, memory.byte_write_values[0]);
    TEST_ASSERT_EQUAL_HEX8(0x00u, memory.rom[0x1e0]);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104), observation.pc);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1c0), observation.address_registers[5]);
    /* N, V, C cleared; Z set; X preserved. */
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2714), observation.sr);

    /* Negative displacement is sign extended and the next instruction runs. */
    result = owned_cpu_run(cpu, UINT64_C(16));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(16u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_HEX8(0x00u, memory.rom[0x1b0]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1b0), memory.byte_write_addresses[1]);
    /* A byte access at an odd address is not an address error. */
    result = owned_cpu_run(cpu, UINT64_C(16));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(16u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_HEX8(0x00u, memory.rom[0x1e1]);
    TEST_ASSERT_EQUAL_UINT(3u, memory.byte_reads);

    /* A failing destination read is a host fault with no write and no commit. */
    memory.write_attempts = 0u;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, 4u));
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.address_registers[5] = UINT32_C(0x1000); /* beyond the test ROM */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    result = owned_cpu_run(cpu, UINT64_C(16));
    TEST_ASSERT_EQUAL(OWNED_CPU_HOST_FAULT, result.reason);
    TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
}

/* Guest-observed (05-02 task 2): CLR.B (d8,An,Xn). The MC68000 reads the
 * byte before clearing it; byte destinations may be odd. UM Rev. 9.1
 * Tables 8-6 and 8-1 give 8(1/1)+10(2/0)=18(3/1). */
static void clr_byte_indexed_reads_then_clears_for_all_base_registers(void) {
    static const uint32_t index_values[8] = {
        UINT32_C(0x00000002), UINT32_C(0xfffffffc), UINT32_C(0x00010003),
        UINT32_C(0xffff0005), UINT32_C(0x7fff0000), UINT32_C(0x80000004),
        UINT32_C(0x12340007), UINT32_C(0xfffffff9)};
    static const int8_t displacements[4] = {-128, -1, 0, 127};
    for (unsigned base_reg = 0u; base_reg < 8u; ++base_reg) {
        for (unsigned index_variant = 0u; index_variant < 4u;
             ++index_variant) {
            const unsigned case_index = base_reg * 4u + index_variant;
            const int index_is_address = (index_variant & 1u) != 0u;
            const int index_is_long = (index_variant & 2u) != 0u;
            const unsigned index_reg = index_variant == 1u
                ? base_reg : (base_reg + index_variant + 1u) & 7u;
            const int aliased_address_index = index_is_address != 0 &&
                                               index_reg == base_reg;
            const int8_t displacement = aliased_address_index != 0
                ? 0 : displacements[case_index & 3u];
            const uint32_t target = UINT32_C(0x140) +
                (case_index % 32u) * 2u +
                (case_index % 2u != 0u && aliased_address_index == 0 ? 1u : 0u);
            const uint16_t opcode = (uint16_t)(UINT16_C(0x4230) | base_reg);
            const uint16_t extension = (uint16_t)(
                (index_is_address != 0 ? UINT16_C(0x8000) : 0u) |
                (index_reg << 12) |
                (index_is_long != 0 ? UINT16_C(0x0800) : 0u) |
                (uint8_t)displacement);
            const uint8_t program[] = {
                (uint8_t)(opcode >> 8), (uint8_t)opcode,
                (uint8_t)(extension >> 8), (uint8_t)extension};
            memset(&memory, 0, sizeof(memory));
            create_cpu();
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              reset_with_program(program, sizeof(program)));
            owned_cpu_state before;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_capture_state(cpu, &before));
            for (unsigned reg = 0u; reg < 8u; ++reg) {
                before.data_registers[reg] = UINT32_C(0xa5a50000) | reg;
                before.address_registers[reg] =
                    UINT32_C(0x0100) + reg * 2u;
            }
            uint32_t index_full = 0u;
            if (index_is_address != 0) {
                if (aliased_address_index != 0)
                    before.address_registers[base_reg] = target / 2u;
                else
                    before.address_registers[index_reg] =
                        index_values[index_reg];
                index_full = before.address_registers[index_reg];
            } else {
                before.data_registers[index_reg] = index_values[index_reg];
                index_full = before.data_registers[index_reg];
            }
            const uint32_t effective_index = index_is_long != 0
                ? index_full
                : expected_sign_extend_word((uint16_t)index_full);
            if (aliased_address_index == 0)
                before.address_registers[base_reg] = target -
                    (uint32_t)(int32_t)displacement - effective_index;
            before.sr = UINT16_C(0x271b);
            before.ssp = before.address_registers[7];
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_restore_state(cpu, &before));
            memory.rom[target] = (uint8_t)(UINT8_C(0x80) | case_index);

            const size_t reads_before = memory.reads;
            const size_t byte_reads_before = memory.byte_reads;
            const size_t writes_before = memory.write_attempts;
            const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(18));
            TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
            TEST_ASSERT_EQUAL_UINT64(18u, result.elapsed_cycles);
            TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
            TEST_ASSERT_EQUAL_UINT(2u, memory.reads - reads_before);
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100),
                                    memory.read_addresses[reads_before]);
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102),
                                    memory.read_addresses[reads_before + 1u]);
            TEST_ASSERT_EQUAL_UINT(1u, memory.byte_reads - byte_reads_before);
            TEST_ASSERT_EQUAL_HEX32(target,
                memory.byte_read_addresses[byte_reads_before]);
            TEST_ASSERT_EQUAL_UINT(1u,
                                   memory.write_attempts - writes_before);
            TEST_ASSERT_EQUAL_HEX32(target,
                memory.byte_write_addresses[writes_before]);
            TEST_ASSERT_EQUAL_HEX8(0u,
                memory.byte_write_values[writes_before]);
            TEST_ASSERT_EQUAL_HEX8(0u, memory.rom[target]);
            owned_cpu_observation after;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
            TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2714), after.sr);
            for (unsigned reg = 0u; reg < 8u; ++reg) {
                TEST_ASSERT_EQUAL_HEX32(before.data_registers[reg],
                                        after.data_registers[reg]);
                TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg],
                                        after.address_registers[reg]);
            }
            owned_cpu_destroy(cpu);
            cpu = NULL;
        }
    }
}

static void clr_byte_indexed_reserved_extension_stays_unsupported(void) {
    const uint8_t program[] = {0x42u, 0x30u, 0x01u, 0x00u};
    memset(&memory, 0, sizeof(memory));
    create_cpu();
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      reset_with_program(program, sizeof(program)));
    const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(40));
    TEST_ASSERT_EQUAL(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason);
    TEST_ASSERT_EQUAL_UINT64(0u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(0u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
    TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
}

/* Unobserved neighbors of CLR.B (d16,An) must stay unsupported. */
static void clr_neighbors_stay_unsupported(void) {
    static const struct {
        uint8_t program[4];
        const char *name;
    } neighbors[] = {
        {{0x42, 0x6d, 0x00, 0x20}, "CLR.W (d16,A5)"},
        {{0x42, 0x15, 0x00, 0x00}, "CLR.B (A5)"},
        {{0x42, 0x00, 0x00, 0x00}, "CLR.B D0"},
        {{0x42, 0x38, 0x00, 0x00}, "CLR.B (xxx).W"},
        {{0x42, 0x25, 0x00, 0x00}, "CLR.B -(A5)"},
        {{0x42, 0x1d, 0x00, 0x00}, "CLR.B (A5)+"},
    };
    for (size_t index = 0u; index < sizeof(neighbors) / sizeof(neighbors[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(neighbors[index].program, 4u));
        owned_cpu_state state;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
        state.address_registers[5] = UINT32_C(0x1f0);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(32));
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason,
                                  neighbors[index].name);
        TEST_ASSERT_EQUAL_UINT_MESSAGE(0u, memory.write_attempts, neighbors[index].name);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* Guest-observed encoding (05-02 task 2): TST.B Dn. */
static void tst_byte_data_register_updates_flags_for_all_registers(void) {
    static const uint8_t operand_bytes[3] = {0u, UINT8_C(0x80), 1u};
    static const uint16_t expected_sr[3] = {
        UINT16_C(0x2714), UINT16_C(0x2718), UINT16_C(0x2710)};

    create_cpu();
    for (unsigned data_register = 0u; data_register < 8u; ++data_register) {
        for (size_t case_index = 0u;
             case_index < sizeof(operand_bytes) / sizeof(operand_bytes[0]);
             ++case_index) {
            const uint8_t program[] = {UINT8_C(0x4a), (uint8_t)data_register};
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              reset_with_program(program, sizeof(program)));

            owned_cpu_state before;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_capture_state(cpu, &before));
            const uint32_t original = UINT32_C(0x12345600) |
                                      (uint32_t)operand_bytes[case_index];
            before.data_registers[data_register] = original;
            before.sr = UINT16_C(0x2717); /* X/N/Z/V/C begin set. */
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_restore_state(cpu, &before));

            const size_t reads_before = memory.reads;
            const size_t writes_before = memory.write_attempts;
            const owned_cpu_run_result result =
                owned_cpu_run(cpu, UINT64_C(4));
            TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
            TEST_ASSERT_EQUAL_UINT64(4u, result.elapsed_cycles);
            TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
            TEST_ASSERT_EQUAL_UINT(reads_before + 1u, memory.reads);
            TEST_ASSERT_EQUAL_UINT(writes_before, memory.write_attempts);

            owned_cpu_state after;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_capture_state(cpu, &after));
            TEST_ASSERT_EQUAL_HEX32(original,
                                    after.data_registers[data_register]);
            TEST_ASSERT_EQUAL_HEX16(expected_sr[case_index], after.sr);
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102), after.pc);
        }
    }
    owned_cpu_destroy(cpu);
    cpu = NULL;
}

static void tst_byte_data_register_neighbors_stay_unsupported(void) {
    static const struct {
        const char *name;
        uint8_t program[2];
    } neighbors[] = {
        {"TST.W Dn", {UINT8_C(0x4a), UINT8_C(0x40)}},
        {"TST.L Dn", {UINT8_C(0x4a), UINT8_C(0x80)}},
        {"TST.B An", {UINT8_C(0x4a), UINT8_C(0x08)}}};

    create_cpu();
    for (size_t index = 0u; index < sizeof(neighbors) / sizeof(neighbors[0]);
         ++index) {
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          reset_with_program(neighbors[index].program,
                                             sizeof(neighbors[index].program)));
        const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(4));
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason,
                                  neighbors[index].name);
        TEST_ASSERT_EQUAL_UINT_MESSAGE(0u, memory.write_attempts,
                                       neighbors[index].name);
    }
    owned_cpu_destroy(cpu);
    cpu = NULL;
}

/* Guest-observed encoding (05-11): TST.B (xxx).L. */
static void tst_byte_absolute_long_reads_and_sets_flags_in_16_cycles(void) {
    create_cpu();
    const uint8_t program[] = {
        0x4a, 0x39, 0x00, 0x00, 0x01, 0xe0,  /* TST.B ($0001e0).L */
        0x4a, 0x39, 0x00, 0x00, 0x01, 0xe2,  /* TST.B ($0001e2).L */
        0x4a, 0x39, 0x00, 0x00, 0x01, 0xe3}; /* TST.B ($0001e3).L */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    memory.rom[0x1e0] = 0x80u;
    memory.rom[0x1e2] = 0x00u;
    memory.rom[0x1e3] = 0x01u;
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.sr = UINT16_C(0x2713); /* X V C set beforehand */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    const size_t reads_before = memory.reads;
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(16));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(16u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    /* Opcode and two address words, one operand byte read, no write. */
    TEST_ASSERT_EQUAL_UINT(3u, memory.reads - reads_before);
    TEST_ASSERT_EQUAL_UINT(1u, memory.byte_reads);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1e0), memory.byte_read_addresses[0]);
    TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x106), observation.pc);
    /* Negative byte: N set; V and C cleared; X preserved. */
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2718), observation.sr);

    result = owned_cpu_run(cpu, UINT64_C(16));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2714), observation.sr); /* Z set, N clear */

    result = owned_cpu_run(cpu, UINT64_C(16));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2710), observation.sr); /* only X remains */
    TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);

    /* A failed operand read is a host fault and commits nothing. */
    const uint8_t outside[] = {0x4a, 0x39, 0x00, 0x00, 0x10, 0x00};
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(outside, sizeof(outside)));
    result = owned_cpu_run(cpu, UINT64_C(16));
    TEST_ASSERT_EQUAL(OWNED_CPU_HOST_FAULT, result.reason);
}

/* Guest-observed encoding (05-02): MOVE.W (d8,An,Xn),Dn. */
static void move_word_address_index_to_data_register_covers_registers_and_index_sizes(void) {
    static const int8_t displacements[4] = {-128, -1, 0, 127};
    static const uint32_t indexes[8] = {
        UINT32_C(0x00000002), UINT32_C(0x0000fffc), UINT32_C(0x00010001),
        UINT32_C(0xffff0003), UINT32_C(0x7fff0000), UINT32_C(0x80000000),
        UINT32_C(0x1234007f), UINT32_C(0xffffff81)};
    static const uint16_t source_values[4] = {
        UINT16_C(0x8000), UINT16_C(0x0000), UINT16_C(0x7fff), UINT16_C(0x1234)};
    for (unsigned destination_reg = 0u; destination_reg < 8u; ++destination_reg) {
        for (unsigned base_reg = 0u; base_reg < 8u; ++base_reg) {
            for (unsigned index_reg = 0u; index_reg < 8u; ++index_reg) {
                for (unsigned index_is_address = 0u; index_is_address < 2u;
                     ++index_is_address) {
                    for (unsigned index_is_long = 0u; index_is_long < 2u;
                         ++index_is_long) {
                        if (index_is_address != 0u && index_reg == base_reg) continue;
                        memset(&memory, 0, sizeof(memory));
                        create_cpu();
                        uint8_t program[4];
                        size_t length = 0u;
                        const int8_t displacement = displacements[
                            (destination_reg + base_reg + index_reg +
                             index_is_address + index_is_long) % 4u];
                        const uint16_t opcode = (uint16_t)(
                            UINT16_C(0x3030) | (destination_reg << 9) | base_reg);
                        const uint16_t extension = (uint16_t)(
                            (index_is_address != 0u ? UINT16_C(0x8000) : 0u) |
                            (index_reg << 12) |
                            (index_is_long != 0u ? UINT16_C(0x0800) : 0u) |
                            (uint8_t)displacement);
                        emit_word(program, &length, opcode);
                        emit_word(program, &length, extension);
                        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                          reset_with_program(program, length));
                        owned_cpu_state state;
                        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                          owned_cpu_capture_state(cpu, &state));
                        for (unsigned i = 0u; i < 8u; ++i)
                            state.data_registers[i] = UINT32_C(0xa55a0000) | i;
                        const uint32_t index_value = indexes[index_reg];
                        const uint32_t effective_index = index_is_long != 0u
                            ? index_value
                            : expected_sign_extend_word((uint16_t)index_value);
                        if (index_is_address != 0u)
                            state.address_registers[index_reg] = index_value;
                        else
                            state.data_registers[index_reg] = index_value;
                        const uint32_t target = UINT32_C(0x1e0);
                        const uint32_t base = target -
                            (uint32_t)(int32_t)displacement - effective_index;
                        state.address_registers[base_reg] = base;
                        state.ssp = state.address_registers[7];
                        state.sr = UINT16_C(0x271f);
                        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                          owned_cpu_restore_state(cpu, &state));
                        const size_t reads_before = memory.reads;
                        const size_t writes_before = memory.write_attempts;
                        const uint16_t source_value =
                            source_values[(destination_reg + index_reg) % 4u];
                        memory.rom[target] = (uint8_t)(source_value >> 8);
                        memory.rom[target + 1u] = (uint8_t)source_value;

                        owned_cpu_run_result result =
                            owned_cpu_run(cpu, UINT64_C(14));
                        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
                        TEST_ASSERT_EQUAL_UINT64(14u, result.elapsed_cycles);
                        TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
                        TEST_ASSERT_EQUAL_UINT(3u, memory.reads - reads_before);
                        TEST_ASSERT_EQUAL_HEX32(target,
                            memory.read_addresses[reads_before + 2u]);
                        TEST_ASSERT_EQUAL_UINT(writes_before,
                                               memory.write_attempts);
                        owned_cpu_observation observation;
                        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                          owned_cpu_observe(cpu, &observation));
                        uint16_t expected_flags = UINT16_C(0x2710);
                        if (source_value == 0u)
                            expected_flags |= UINT16_C(0x0004);
                        if ((source_value & UINT16_C(0x8000)) != 0u)
                            expected_flags |= UINT16_C(0x0008);
                        TEST_ASSERT_EQUAL_HEX16(expected_flags, observation.sr);
                        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104), observation.pc);
                        for (unsigned i = 0u; i < 8u; ++i) {
                            const uint32_t expected = i == destination_reg
                                ? ((state.data_registers[i] & UINT32_C(0xffff0000)) |
                                   source_value)
                                : state.data_registers[i];
                            TEST_ASSERT_EQUAL_HEX32(expected,
                                                    observation.data_registers[i]);
                            TEST_ASSERT_EQUAL_HEX32(state.address_registers[i],
                                                    observation.address_registers[i]);
                        }
                        owned_cpu_destroy(cpu);
                        cpu = NULL;
                    }
                }
            }
        }
    }
}

static void move_word_address_index_aliases_base_register_without_scaling(void) {
    for (unsigned reg = 0u; reg < 8u; ++reg) {
        for (unsigned destination_reg = 0u; destination_reg < 8u;
             ++destination_reg) {
            for (unsigned index_is_long = 0u; index_is_long < 2u;
                 ++index_is_long) {
                memset(&memory, 0, sizeof(memory));
                create_cpu();
                uint8_t program[4];
                size_t length = 0u;
                emit_word(program, &length, (uint16_t)(
                    UINT16_C(0x3030) | (destination_reg << 9) | reg));
                emit_word(program, &length, (uint16_t)(
                    UINT16_C(0x8000) | (reg << 12) |
                    (index_is_long != 0u ? UINT16_C(0x0800) : 0u) |
                    UINT16_C(0x00fc))); /* Areg + Areg - 4 = target */
                TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                  reset_with_program(program, length));
                owned_cpu_state state;
                TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                  owned_cpu_capture_state(cpu, &state));
                for (unsigned i = 0u; i < 8u; ++i)
                    state.data_registers[i] = UINT32_C(0x5aa50000) | i;
                state.address_registers[reg] = UINT32_C(0x00f2);
                state.ssp = state.address_registers[7];
                state.sr = UINT16_C(0x271f);
                TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                  owned_cpu_restore_state(cpu, &state));
                const uint32_t target = UINT32_C(0x1e0);
                const size_t reads_before = memory.reads;
                const size_t writes_before = memory.write_attempts;
                memory.rom[target] = 0x80u;
                memory.rom[target + 1u] = 0x01u;
                owned_cpu_run_result result =
                    owned_cpu_run(cpu, UINT64_C(14));
                TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
                TEST_ASSERT_EQUAL_UINT64(14u, result.elapsed_cycles);
                TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
                TEST_ASSERT_EQUAL_UINT(3u, memory.reads - reads_before);
                TEST_ASSERT_EQUAL_UINT(writes_before,
                                       memory.write_attempts);
                owned_cpu_observation observation;
                TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                  owned_cpu_observe(cpu, &observation));
                TEST_ASSERT_EQUAL_HEX32(target,
                    memory.read_addresses[reads_before + 2u]);
                TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x5aa58001),
                    observation.data_registers[destination_reg]);
                owned_cpu_destroy(cpu);
                cpu = NULL;
            }
        }
    }
}

static void move_word_address_index_odd_address_takes_vector_three_before_operand_read(void) {
    const uint8_t program[] = {0x30, 0x30, 0x18, 0x01};
    create_cpu();
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    set_vector(12u, UINT32_C(0x140));
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.address_registers[0] = UINT32_C(0x1e0);
    state.data_registers[1] = 0u;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    const size_t reads_before = memory.reads;
    const size_t writes_before = memory.write_attempts;
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(50));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(50u, result.elapsed_cycles);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_UINT8(3u, observation.last_exception_vector);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x140), observation.pc);
    for (size_t i = reads_before; i < memory.reads && i < ROM_SIZE; ++i)
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x1e1), memory.read_addresses[i]);
    for (size_t i = writes_before; i < memory.write_attempts && i < MAX_WRITES; ++i)
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x1e1), memory.write_addresses[i]);
}

static void move_word_address_index_neighbors_stay_unsupported(void) {
    static const struct { uint8_t program[4]; const char *name; } neighbors[] = {
        {{0x20, 0x30, 0x00, 0x00}, "MOVE.L (d8,An,Xn),Dn"},
        {{0x30, 0x3b, 0x00, 0x00}, "MOVE.W (d8,PC,Xn),Dn"},
        {{0x30, 0xb0, 0x00, 0x00}, "MOVE.W (d8,An,Xn),(A0)"},
    };
    for (size_t i = 0u; i < sizeof(neighbors) / sizeof(neighbors[0]); ++i) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          reset_with_program(neighbors[i].program, 4u));
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(32));
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason,
                                  neighbors[i].name);
        TEST_ASSERT_EQUAL_UINT64_MESSAGE(0u, result.elapsed_cycles,
                                         neighbors[i].name);
        TEST_ASSERT_EQUAL_UINT64_MESSAGE(0u, result.instructions,
                                         neighbors[i].name);
        TEST_ASSERT_EQUAL_UINT_MESSAGE(0u, memory.write_attempts,
                                       neighbors[i].name);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* Guest-observed encoding (05-02): MOVE.L (d8,An,Xn),(d8,An,Xn). */
/* Guest-observed MOVE.L (An),(An): every source/destination pair copies the
 * longword, updates MOVE flags, and preserves both address registers. */
static void move_long_address_indirect_to_address_indirect_covers_all_register_pairs_in_20_cycles(void) {
    for (unsigned source_reg = 0u; source_reg < 8u; ++source_reg) {
        for (unsigned destination_reg = 0u; destination_reg < 8u; ++destination_reg) {
            memset(&memory, 0, sizeof(memory));
            create_cpu();
            const uint16_t opcode = (uint16_t)(UINT16_C(0x2090) |
                (uint16_t)(destination_reg << 9) | (uint16_t)source_reg);
            const uint8_t program[] = {(uint8_t)(opcode >> 8), (uint8_t)opcode};
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              reset_with_program(program, sizeof(program)));
            owned_cpu_state before;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
            for (unsigned reg = 0u; reg < 8u; ++reg) {
                before.data_registers[reg] = UINT32_C(0xa5c30000) | reg;
                before.address_registers[reg] =
                    UINT32_C(0x140) + (uint32_t)reg * UINT32_C(0x10);
            }
            before.ssp = before.address_registers[7];
            before.sr = UINT16_C(0x271f);
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));
            const uint32_t source_address = before.address_registers[source_reg];
            const uint32_t destination_address =
                before.address_registers[destination_reg];
            const unsigned case_index = source_reg * 8u + destination_reg;
            const uint32_t value = case_index % 4u == 0u ? UINT32_C(0x00000000) :
                case_index % 4u == 1u ? UINT32_C(0x80000001) | case_index :
                case_index % 4u == 2u ? UINT32_C(0x7fffffff) :
                                        UINT32_C(0x12345678) ^ case_index;
            memory.rom[source_address] = (uint8_t)(value >> 24);
            memory.rom[source_address + 1u] = (uint8_t)(value >> 16);
            memory.rom[source_address + 2u] = (uint8_t)(value >> 8);
            memory.rom[source_address + 3u] = (uint8_t)value;
            const size_t reads_before = memory.reads;
            const size_t writes_before = memory.write_attempts;
            const owned_cpu_run_result result =
                owned_cpu_run(cpu, UINT64_C(20));
            TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
            TEST_ASSERT_EQUAL_UINT64(20u, result.elapsed_cycles);
            TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
            TEST_ASSERT_EQUAL_UINT(3u, memory.reads - reads_before);
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100),
                                    memory.read_addresses[reads_before]);
            TEST_ASSERT_EQUAL_HEX32(source_address,
                                    memory.read_addresses[reads_before + 1u]);
            TEST_ASSERT_EQUAL_HEX32(source_address + 2u,
                                    memory.read_addresses[reads_before + 2u]);
            TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
            TEST_ASSERT_EQUAL_UINT(writes_before + 2u, memory.write_attempts);
            TEST_ASSERT_EQUAL_HEX32(destination_address,
                                    memory.write_addresses[writes_before]);
            TEST_ASSERT_EQUAL_HEX16((uint16_t)(value >> 16),
                                    memory.write_values[writes_before]);
            TEST_ASSERT_EQUAL_HEX32(destination_address + 2u,
                                    memory.write_addresses[writes_before + 1u]);
            TEST_ASSERT_EQUAL_HEX16((uint16_t)value,
                                    memory.write_values[writes_before + 1u]);
            owned_cpu_state after;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &after));
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102), after.pc);
            uint16_t expected_sr = UINT16_C(0x2710);
            if (value == 0u) expected_sr |= UINT16_C(0x0004);
            if ((value & UINT32_C(0x80000000)) != 0u)
                expected_sr |= UINT16_C(0x0008);
            TEST_ASSERT_EQUAL_HEX16(expected_sr, after.sr);
            for (unsigned reg = 0u; reg < 8u; ++reg) {
                TEST_ASSERT_EQUAL_HEX32(before.data_registers[reg],
                                        after.data_registers[reg]);
                TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg],
                                        after.address_registers[reg]);
            }
            TEST_ASSERT_EQUAL_HEX32(before.ssp, after.ssp);
            owned_cpu_destroy(cpu);
            cpu = NULL;
        }
    }
}

/* Guest-observed continuation: MOVE.W (An),(Am)+. */
static void move_word_address_indirect_to_postincrement_covers_all_register_pairs(void) {
    static const uint16_t values[] = {
        UINT16_C(0x0000), UINT16_C(0x8000),
        UINT16_C(0x7fff), UINT16_C(0xffff)};
    for (unsigned source_reg = 0u; source_reg < 8u; ++source_reg) {
        for (unsigned destination_reg = 0u; destination_reg < 8u;
             ++destination_reg) {
            for (size_t value_index = 0u;
                 value_index < sizeof(values) / sizeof(values[0]);
                 ++value_index) {
                memset(&memory, 0, sizeof(memory));
                create_cpu();
                const uint16_t opcode = (uint16_t)(UINT16_C(0x30d0) |
                    (uint16_t)(destination_reg << 9) | (uint16_t)source_reg);
                const uint8_t program[] = {
                    (uint8_t)(opcode >> 8), (uint8_t)opcode};
                TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                  reset_with_program(program, sizeof(program)));
                owned_cpu_state before;
                TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                  owned_cpu_capture_state(cpu, &before));
                for (unsigned reg = 0u; reg < 8u; ++reg) {
                    before.data_registers[reg] = UINT32_C(0xa5000000) | reg;
                    before.address_registers[reg] =
                        UINT32_C(0x0180) + (uint32_t)reg * UINT32_C(8);
                }
                before.ssp = before.address_registers[7];
                before.sr = UINT16_C(0x271f);
                TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                  owned_cpu_restore_state(cpu, &before));

                const uint32_t source_address =
                    before.address_registers[source_reg];
                const uint32_t destination_address =
                    before.address_registers[destination_reg];
                memory.rom[source_address] = (uint8_t)(values[value_index] >> 8);
                memory.rom[source_address + 1u] = (uint8_t)values[value_index];
                const size_t reads_before = memory.reads;
                const size_t writes_before = memory.write_attempts;
                const owned_cpu_run_result result =
                    owned_cpu_run(cpu, UINT64_C(12));
                TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
                TEST_ASSERT_EQUAL_UINT64(12u, result.elapsed_cycles);
                TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
                TEST_ASSERT_EQUAL_UINT(reads_before + 2u, memory.reads);
                TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100),
                    memory.read_addresses[reads_before]);
                TEST_ASSERT_EQUAL_HEX32(source_address,
                    memory.read_addresses[reads_before + 1u]);
                TEST_ASSERT_EQUAL_UINT(writes_before + 1u,
                                       memory.write_attempts);
                TEST_ASSERT_EQUAL_UINT(writes_before + 1u,
                                       memory.successful_writes);
                TEST_ASSERT_EQUAL_HEX32(destination_address,
                    memory.write_addresses[writes_before]);
                TEST_ASSERT_EQUAL_HEX16(values[value_index],
                    memory.write_values[writes_before]);

                owned_cpu_state after;
                TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                  owned_cpu_capture_state(cpu, &after));
                TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102), after.pc);
                const uint16_t expected_sr = (uint16_t)(
                    (before.sr & UINT16_C(0xfff0)) |
                    (values[value_index] == 0u ? UINT16_C(0x0004) : 0u) |
                    ((values[value_index] & UINT16_C(0x8000)) != 0u
                        ? UINT16_C(0x0008) : 0u));
                TEST_ASSERT_EQUAL_HEX16(expected_sr, after.sr);
                for (unsigned reg = 0u; reg < 8u; ++reg) {
                    TEST_ASSERT_EQUAL_HEX32(before.data_registers[reg],
                                            after.data_registers[reg]);
                    const uint32_t expected_address =
                        before.address_registers[reg] +
                        (reg == destination_reg ? UINT32_C(2) : UINT32_C(0));
                    TEST_ASSERT_EQUAL_HEX32(expected_address,
                                            after.address_registers[reg]);
                }
                TEST_ASSERT_EQUAL_HEX32(before.ssp +
                    (destination_reg == 7u ? UINT32_C(2) : UINT32_C(0)),
                    after.ssp);
                owned_cpu_destroy(cpu);
                cpu = NULL;
            }
        }
    }
}

static void move_word_address_indirect_to_postincrement_alignment_errors_preserve_order(void) {
    for (unsigned test_case = 0u; test_case < 2u; ++test_case) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        set_vector(12u, UINT32_C(0x140));
        const uint16_t opcode = UINT16_C(0x32d0);
        const uint8_t program[] = {
            (uint8_t)(opcode >> 8), (uint8_t)opcode};
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          reset_with_program(program, sizeof(program)));
        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
        before.address_registers[0] = test_case == 0u
            ? UINT32_C(0x0181) : UINT32_C(0x0180);
        before.address_registers[1] = test_case == 0u
            ? UINT32_C(0x01a0) : UINT32_C(0x01a1);
        before.ssp = before.address_registers[7];
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));
        const size_t reads_before = memory.reads;
        const size_t writes_before = memory.write_attempts;
        const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(50));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        owned_cpu_observation after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
        TEST_ASSERT_EQUAL_UINT8(3u, after.last_exception_vector);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x140), after.pc);
        TEST_ASSERT_EQUAL_HEX32(before.address_registers[0],
                                after.address_registers[0]);
        TEST_ASSERT_EQUAL_HEX32(before.address_registers[1],
                                after.address_registers[1]);
        const uint32_t fault_operand = test_case == 0u
            ? before.address_registers[0] : before.address_registers[1];
        unsigned source_reads = 0u;
        unsigned fault_operand_reads = 0u;
        unsigned operand_writes = 0u;
        for (size_t i = reads_before; i < memory.reads; ++i) {
            if (memory.read_addresses[i] == before.address_registers[0])
                ++source_reads;
            if (memory.read_addresses[i] == fault_operand)
                ++fault_operand_reads;
        }
        for (size_t i = writes_before; i < memory.write_attempts; ++i)
            if (memory.write_addresses[i] == fault_operand) ++operand_writes;
        TEST_ASSERT_EQUAL_UINT(test_case == 0u ? 0u : 1u, source_reads);
        TEST_ASSERT_EQUAL_UINT(0u, fault_operand_reads);
        TEST_ASSERT_EQUAL_UINT(0u, operand_writes);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

static void move_word_address_indirect_to_postincrement_neighbors_stay_unsupported(void) {
    static const uint8_t neighbors[][2] = {
        {0x10u, 0xd0u}, /* MOVE.B (An),(An)+ */
        {0x20u, 0xd0u}, /* MOVE.L (An),(An)+ */
        {0x31u, 0x10u}, /* MOVE.W (An),-(An) */
        {0x30u, 0x90u}, /* MOVE.W (An),(An) */
    };
    for (size_t i = 0u; i < sizeof(neighbors) / sizeof(neighbors[0]); ++i)
        assert_unobserved_encoding_has_no_side_effect(neighbors[i], 2u);
}

static void move_long_address_indirect_to_address_indirect_neighbors_stay_unsupported(void) {
    static const uint8_t neighbors[][2] = {
        {0x10u, 0x90u}, /* MOVE.B (An),(An) */
        {0x30u, 0x90u}, /* MOVE.W (An),(An) */
        {0x20u, 0xa0u}, /* MOVE.L -(An),(An) */
        {0x20u, 0x98u}, /* MOVE.L (An)+,(An) */
    };
    for (size_t i = 0u; i < sizeof(neighbors) / sizeof(neighbors[0]); ++i)
        assert_unobserved_encoding_has_no_side_effect(neighbors[i], 2u);
}

static void move_long_address_indirect_alignment_errors_order_source_reads(void) {
    static const uint8_t program[] = {0x22u, 0x90u}; /* MOVE.L (A0),(A1) */
    for (unsigned test_case = 0u; test_case < 2u; ++test_case) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        set_vector(12u, UINT32_C(0x140));
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          reset_with_program(program, sizeof(program)));
        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
        before.address_registers[0] = test_case == 0u
            ? UINT32_C(0x181) : UINT32_C(0x180);
        before.address_registers[1] = test_case == 0u
            ? UINT32_C(0x190) : UINT32_C(0x191);
        before.ssp = before.address_registers[7];
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));
        memory.rom[0x180u] = 0x12u;
        memory.rom[0x181u] = 0x34u;
        memory.rom[0x182u] = 0x56u;
        memory.rom[0x183u] = 0x78u;
        const size_t reads_before = memory.reads;
        const size_t writes_before = memory.write_attempts;
        const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(50));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(50u, result.elapsed_cycles);
        owned_cpu_observation after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
        TEST_ASSERT_EQUAL_UINT8(3u, after.last_exception_vector);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x140), after.pc);
        if (test_case == 0u) {
            for (size_t i = reads_before; i < memory.reads && i < ROM_SIZE; ++i) {
                TEST_ASSERT_NOT_EQUAL(UINT32_C(0x181), memory.read_addresses[i]);
                TEST_ASSERT_NOT_EQUAL(UINT32_C(0x183), memory.read_addresses[i]);
            }
        } else {
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x180),
                                    memory.read_addresses[reads_before + 1u]);
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x182),
                                    memory.read_addresses[reads_before + 2u]);
        }
        for (size_t i = writes_before; i < memory.write_attempts && i < MAX_WRITES; ++i) {
            TEST_ASSERT_NOT_EQUAL(UINT32_C(0x191), memory.write_addresses[i]);
            TEST_ASSERT_NOT_EQUAL(UINT32_C(0x193), memory.write_addresses[i]);
        }
        TEST_ASSERT_EQUAL_HEX32(before.address_registers[0], after.address_registers[0]);
        TEST_ASSERT_EQUAL_HEX32(before.address_registers[1], after.address_registers[1]);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

static void move_word_displacement_to_displacement_covers_all_register_pairs_in_20_cycles(void) {
    static const uint16_t values[] = {
        UINT16_C(0x0000), UINT16_C(0x8001), UINT16_C(0x7fff), UINT16_C(0x0001)};
    for (unsigned source_reg = 0u; source_reg < 8u; ++source_reg) {
        for (unsigned destination_reg = 0u; destination_reg < 8u; ++destination_reg) {
            memset(&memory, 0, sizeof(memory));
            create_cpu();
            uint8_t program[6];
            size_t length = 0u;
            const uint16_t opcode = (uint16_t)(UINT16_C(0x3168) |
                (uint16_t)(destination_reg << 9) | (uint16_t)source_reg);
            emit_word(program, &length, opcode);
            const int16_t source_displacement =
                (int16_t)((int)(source_reg % 4u) * 2 - 2);
            const int16_t destination_displacement =
                (int16_t)(4 - (int)(destination_reg % 4u) * 2);
            emit_word(program, &length, (uint16_t)source_displacement);
            emit_word(program, &length, (uint16_t)destination_displacement);
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              reset_with_program(program, length));
            owned_cpu_state before;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
            for (unsigned reg = 0u; reg < 8u; ++reg)
                before.address_registers[reg] =
                    UINT32_C(0x140) + (uint32_t)reg * UINT32_C(0x10);
            before.ssp = before.address_registers[7];
            before.sr = UINT16_C(0x271f);
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));
            const uint32_t source_address =
                before.address_registers[source_reg] +
                (uint32_t)(int32_t)source_displacement;
            const uint32_t destination_address =
                before.address_registers[destination_reg] +
                (uint32_t)(int32_t)destination_displacement;
            const uint16_t value = values[(source_reg * 8u + destination_reg) % 4u];
            memory.rom[source_address] = (uint8_t)(value >> 8);
            memory.rom[source_address + 1u] = (uint8_t)value;
            const size_t reads_before = memory.reads;
            const size_t writes_before = memory.write_attempts;
            const owned_cpu_run_result result =
                owned_cpu_run(cpu, UINT64_C(20));
            TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
            TEST_ASSERT_EQUAL_UINT64(20u, result.elapsed_cycles);
            TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
            TEST_ASSERT_EQUAL_UINT(4u, memory.reads - reads_before);
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100),
                                    memory.read_addresses[reads_before]);
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102),
                                    memory.read_addresses[reads_before + 1u]);
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104),
                                    memory.read_addresses[reads_before + 2u]);
            TEST_ASSERT_EQUAL_HEX32(source_address,
                                    memory.read_addresses[reads_before + 3u]);
            TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
            TEST_ASSERT_EQUAL_UINT(writes_before + 1u, memory.write_attempts);
            TEST_ASSERT_EQUAL_HEX32(destination_address,
                                    memory.write_addresses[writes_before]);
            TEST_ASSERT_EQUAL_HEX16(value,
                                    memory.write_values[writes_before]);
            owned_cpu_state after;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &after));
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x106), after.pc);
            uint16_t expected_sr = UINT16_C(0x2710);
            if (value == 0u) expected_sr |= UINT16_C(0x0004);
            if ((value & UINT16_C(0x8000)) != 0u)
                expected_sr |= UINT16_C(0x0008);
            TEST_ASSERT_EQUAL_HEX16(expected_sr, after.sr);
            for (unsigned reg = 0u; reg < 8u; ++reg)
                TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg],
                                        after.address_registers[reg]);
            owned_cpu_destroy(cpu);
            cpu = NULL;
        }
    }
}

static void move_word_displacement_to_displacement_alignment_errors_preserve_bus_order(void) {
    static const uint8_t odd_source[] = {
        0x33u, 0x68u, 0x00u, 0x00u, 0x00u, 0x00u}; /* MOVE.W (d16,A0),(d16,A1) */
    static const uint8_t odd_destination[] = {
        0x33u, 0x68u, 0x00u, 0x00u, 0x00u, 0x00u};
    for (unsigned test_case = 0u; test_case < 2u; ++test_case) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        set_vector(12u, UINT32_C(0x140));
        const uint8_t *program = test_case == 0u ? odd_source : odd_destination;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          reset_with_program(program, sizeof(odd_source)));
        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
        before.address_registers[0] = test_case == 0u
            ? UINT32_C(0x181) : UINT32_C(0x180);
        before.address_registers[1] = test_case == 0u
            ? UINT32_C(0x190) : UINT32_C(0x191);
        before.ssp = before.address_registers[7];
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));
        memory.rom[0x180u] = 0x12u;
        memory.rom[0x181u] = 0x34u;
        const size_t reads_before = memory.reads;
        const size_t writes_before = memory.write_attempts;
        const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(50));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(50u, result.elapsed_cycles);
        owned_cpu_observation after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
        TEST_ASSERT_EQUAL_UINT8(3u, after.last_exception_vector);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x140), after.pc);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102),
                                memory.read_addresses[reads_before + 1u]);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104),
                                memory.read_addresses[reads_before + 2u]);
        if (test_case == 0u) {
            for (size_t i = reads_before; i < memory.reads && i < ROM_SIZE; ++i)
                TEST_ASSERT_NOT_EQUAL(UINT32_C(0x181), memory.read_addresses[i]);
        } else {
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x180),
                                    memory.read_addresses[reads_before + 3u]);
        }
        for (size_t i = writes_before; i < memory.write_attempts && i < MAX_WRITES; ++i) {
            TEST_ASSERT_NOT_EQUAL(UINT32_C(0x191), memory.write_addresses[i]);
        }
        TEST_ASSERT_EQUAL_HEX32(before.address_registers[0], after.address_registers[0]);
        TEST_ASSERT_EQUAL_HEX32(before.address_registers[1], after.address_registers[1]);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

static void move_word_displacement_to_displacement_neighbors_stay_unsupported(void) {
    static const uint8_t neighbors[][6] = {
        {0x13u, 0x68u, 0x00u, 0x00u, 0x00u, 0x00u}, /* MOVE.B (d16,An),(d16,An) */
    };
    for (size_t i = 0u; i < sizeof(neighbors) / sizeof(neighbors[0]); ++i)
        assert_unobserved_encoding_has_no_side_effect(neighbors[i], 6u);
}

/* Guest-observed plan 05-02 task 2: MOVE.W (d8,An,Xn),(d16,An). UM Rev.
 * 9.1 Table 8-2 p. 8-2 gives 22(4/1). */
static void move_word_indexed_to_displacement_covers_all_base_and_index_variants_in_22_cycles(void) {
    static const uint16_t values[4] = {
        UINT16_C(0x0000), UINT16_C(0x0001),
        UINT16_C(0x7fff), UINT16_C(0x8000)};
    static const uint32_t index_values[8] = {
        UINT32_C(0x00000000), UINT32_C(0x00000002),
        UINT32_C(0x00000004), UINT32_C(0x00000006),
        UINT32_C(0x00000008), UINT32_C(0x0000000a),
        UINT32_C(0x0000000c), UINT32_C(0x0000000e)};
    for (unsigned source_base = 0u; source_base < 8u; ++source_base) {
        for (unsigned destination_base = 0u; destination_base < 8u;
             ++destination_base) {
            for (unsigned index_variant = 0u; index_variant < 4u;
                 ++index_variant) {
                const unsigned case_index = source_base * 32u +
                    destination_base * 4u + index_variant;
                const unsigned index_register =
                    (source_base + index_variant + 1u) & 7u;
                const int index_is_address = (index_variant & 1u) != 0u;
                const int index_is_long = (index_variant & 2u) != 0u;
                const int8_t source_displacement = (int8_t)(index_variant * 2u);
                const int16_t destination_displacement =
                    (int16_t)((destination_base + index_variant) * 2u);
                const uint16_t opcode = (uint16_t)(UINT16_C(0x3170) |
                    (uint16_t)(destination_base << 9) | (uint16_t)source_base);
                const uint16_t source_extension = (uint16_t)(
                    (index_is_address != 0 ? UINT16_C(0x8000) : 0u) |
                    (uint16_t)(index_register << 12) |
                    (index_is_long != 0 ? UINT16_C(0x0800) : 0u) |
                    (uint8_t)source_displacement);
                uint8_t program[6];
                size_t length = 0u;
                emit_word(program, &length, opcode);
                emit_word(program, &length, source_extension);
                emit_word(program, &length,
                          (uint16_t)destination_displacement);
                memset(&memory, 0, sizeof(memory));
                create_cpu();
                TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                  reset_with_program(program, length));
                owned_cpu_state before;
                TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                  owned_cpu_capture_state(cpu, &before));
                for (unsigned reg = 0u; reg < 8u; ++reg) {
                    before.data_registers[reg] = UINT32_C(0xa5a50000) | reg;
                    before.address_registers[reg] =
                        UINT32_C(0x0120) + reg * UINT32_C(0x0008);
                }
                if (index_is_address != 0)
                    before.address_registers[index_register] =
                        UINT32_C(0x0080) + index_register * UINT32_C(2);
                else
                    before.data_registers[index_register] =
                        index_values[index_register];
                before.ssp = before.address_registers[7];
                before.sr = UINT16_C(0x271f);
                TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                  owned_cpu_restore_state(cpu, &before));
                const uint32_t index_full = index_is_address != 0
                    ? before.address_registers[index_register]
                    : before.data_registers[index_register];
                const uint32_t index_value = index_is_long != 0
                    ? index_full
                    : expected_sign_extend_word((uint16_t)index_full);
                const uint32_t source_address =
                    before.address_registers[source_base] +
                    (uint32_t)(int32_t)source_displacement + index_value;
                const uint32_t destination_address =
                    before.address_registers[destination_base] +
                    (uint32_t)(int32_t)destination_displacement;
                const uint16_t value = values[case_index & 3u];
                memory.rom[source_address] = (uint8_t)(value >> 8);
                memory.rom[source_address + 1u] = (uint8_t)value;

                const size_t reads_before = memory.reads;
                const size_t writes_before = memory.write_attempts;
                const owned_cpu_run_result result =
                    owned_cpu_run(cpu, UINT64_C(22));
                TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
                TEST_ASSERT_EQUAL_UINT64(22u, result.elapsed_cycles);
                TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
                TEST_ASSERT_EQUAL_UINT(4u, memory.reads - reads_before);
                TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100),
                                        memory.read_addresses[reads_before]);
                TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102),
                                        memory.read_addresses[reads_before + 1u]);
                TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104),
                                        memory.read_addresses[reads_before + 2u]);
                TEST_ASSERT_EQUAL_HEX32(source_address,
                                        memory.read_addresses[reads_before + 3u]);
                TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
                TEST_ASSERT_EQUAL_UINT(writes_before + 1u,
                                       memory.write_attempts);
                TEST_ASSERT_EQUAL_HEX32(destination_address,
                                        memory.write_addresses[writes_before]);
                TEST_ASSERT_EQUAL_HEX16(value,
                                        memory.write_values[writes_before]);

                owned_cpu_state after;
                TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                  owned_cpu_capture_state(cpu, &after));
                uint16_t expected_sr = UINT16_C(0x2710);
                if (value == 0u) expected_sr |= UINT16_C(0x0004);
                if ((value & UINT16_C(0x8000)) != 0u)
                    expected_sr |= UINT16_C(0x0008);
                TEST_ASSERT_EQUAL_HEX16(expected_sr, after.sr);
                TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x106), after.pc);
                for (unsigned reg = 0u; reg < 8u; ++reg) {
                    TEST_ASSERT_EQUAL_HEX32(before.data_registers[reg],
                                            after.data_registers[reg]);
                    TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg],
                                            after.address_registers[reg]);
                }
                owned_cpu_destroy(cpu);
                cpu = NULL;
            }
        }
    }
}

static void move_word_indexed_to_displacement_distinguishes_word_and_long_indexes(void) {
    static const unsigned index_long[2] = {0u, 1u};
    for (unsigned variant = 0u; variant < 2u; ++variant) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        const uint16_t opcode = UINT16_C(0x3370);
        const uint16_t source_extension = (uint16_t)(
            (index_long[variant] != 0u ? UINT16_C(0x0800) : 0u) |
            UINT16_C(0x00ff)); /* D0 index, signed d8 = -1 */
        uint8_t program[6];
        size_t length = 0u;
        emit_word(program, &length, opcode);
        emit_word(program, &length, source_extension);
        emit_word(program, &length, UINT16_C(0xfffc));
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          reset_with_program(program, length));
        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_capture_state(cpu, &before));
        const uint32_t source_address = UINT32_C(0x180);
        const uint32_t index_full = UINT32_C(0x00010002);
        const uint32_t index_value = index_long[variant] != 0u
            ? index_full
            : expected_sign_extend_word((uint16_t)index_full);
        before.address_registers[0] = source_address - UINT32_C(0xffffffff) -
                                      index_value;
        before.address_registers[1] = UINT32_C(0x1c0);
        before.address_registers[7] = UINT32_C(0x1e0);
        before.ssp = before.address_registers[7];
        before.data_registers[0] = index_full;
        before.sr = UINT16_C(0x271f);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_restore_state(cpu, &before));
        const uint32_t destination_address =
            before.address_registers[1] - UINT32_C(4);
        const uint16_t value = variant == 0u
            ? UINT16_C(0x8001) : UINT16_C(0x0000);
        memory.rom[source_address] = (uint8_t)(value >> 8);
        memory.rom[source_address + 1u] = (uint8_t)value;
        const size_t reads_before = memory.reads;
        const size_t writes_before = memory.write_attempts;
        const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(22));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(22u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT(4u, memory.reads - reads_before);
        TEST_ASSERT_EQUAL_HEX32(source_address,
                                memory.read_addresses[reads_before + 3u]);
        TEST_ASSERT_EQUAL_UINT(writes_before + 1u, memory.write_attempts);
        TEST_ASSERT_EQUAL_HEX32(destination_address,
                                memory.write_addresses[writes_before]);
        TEST_ASSERT_EQUAL_HEX16(value, memory.write_values[writes_before]);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

static void move_word_indexed_to_displacement_alignment_errors_preserve_bus_order(void) {
    for (unsigned test_case = 0u; test_case < 2u; ++test_case) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        set_vector(12u, UINT32_C(0x140));
        const uint8_t program[] = {
            UINT8_C(0x33), UINT8_C(0x70),
            UINT8_C(0x00), (uint8_t)(test_case == 0u ? 1u : 0u),
            UINT8_C(0x00), (uint8_t)(test_case == 0u ? 0u : 1u)};
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          reset_with_program(program, sizeof(program)));
        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_capture_state(cpu, &before));
        before.address_registers[0] = UINT32_C(0x180);
        before.address_registers[1] = UINT32_C(0x1c0);
        before.data_registers[0] = 0u;
        before.ssp = before.address_registers[7];
        before.sr = UINT16_C(0x271f);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_restore_state(cpu, &before));
        memory.rom[UINT32_C(0x180)] = UINT8_C(0x12);
        memory.rom[UINT32_C(0x181)] = UINT8_C(0x34);
        const uint32_t source_address = test_case == 0u
            ? UINT32_C(0x181) : UINT32_C(0x180);
        const uint32_t destination_address = test_case == 0u
            ? UINT32_C(0x1c0) : UINT32_C(0x1c1);
        const size_t reads_before = memory.reads;
        const size_t writes_before = memory.write_attempts;
        const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(50));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(50u, result.elapsed_cycles);
        owned_cpu_observation after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
        TEST_ASSERT_EQUAL_UINT8(3u, after.last_exception_vector);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x140), after.pc);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102),
                                memory.read_addresses[reads_before + 1u]);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104),
                                memory.read_addresses[reads_before + 2u]);
        if (test_case == 0u) {
            for (size_t read = reads_before; read < memory.reads && read < ROM_SIZE;
                 ++read)
                TEST_ASSERT_NOT_EQUAL(source_address,
                                      memory.read_addresses[read]);
        } else {
            TEST_ASSERT_EQUAL_HEX32(source_address,
                                    memory.read_addresses[reads_before + 3u]);
        }
        for (size_t write = writes_before;
             write < memory.write_attempts && write < MAX_WRITES; ++write)
            TEST_ASSERT_NOT_EQUAL(destination_address,
                                  memory.write_addresses[write]);
        TEST_ASSERT_EQUAL_HEX32(before.address_registers[0],
                                after.address_registers[0]);
        TEST_ASSERT_EQUAL_HEX32(before.address_registers[1],
                                after.address_registers[1]);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

static void move_word_indexed_to_displacement_rejects_nonbrief_extensions(void) {
    for (unsigned invalid_extension = 0u; invalid_extension < 2u;
         ++invalid_extension) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        const uint16_t source_extension = invalid_extension == 0u
            ? UINT16_C(0x0100) : UINT16_C(0x0400);
        uint8_t program[6];
        size_t length = 0u;
        emit_word(program, &length, UINT16_C(0x3370));
        emit_word(program, &length, source_extension);
        emit_word(program, &length, 0u);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          reset_with_program(program, length));
        const size_t reads_before = memory.reads;
        const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(22));
        TEST_ASSERT_EQUAL(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason);
        TEST_ASSERT_EQUAL_UINT64(0u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(0u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(3u, memory.reads - reads_before);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

static void move_word_indexed_to_displacement_neighbors_stay_unsupported(void) {
    static const uint8_t neighbors[][2] = {
        {UINT8_C(0x13), UINT8_C(0x70)}, /* MOVE.B indexed source to displacement */
        {UINT8_C(0x30), UINT8_C(0xb0)}, /* MOVE.W indexed source to (An) */
        {UINT8_C(0x31), UINT8_C(0xb0)}, /* MOVE.W indexed source to indexed */
    };
    for (size_t index = 0u;
         index < sizeof(neighbors) / sizeof(neighbors[0]); ++index)
        assert_unobserved_encoding_has_no_side_effect(neighbors[index], 2u);
}

static void move_long_indexed_to_indexed_reads_source_then_writes_destination_in_32_cycles(void) {
    static const uint32_t values[4] = {
        UINT32_C(0x12345678), UINT32_C(0x00000000),
        UINT32_C(0x80000001), UINT32_C(0x00000001)};
    for (unsigned test_case = 0u; test_case < 16u; ++test_case) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        const unsigned source_base = test_case & 7u;
        const unsigned destination_base = (source_base + 4u) & 7u;
        const unsigned source_index_is_address = test_case & 1u;
        const unsigned destination_index_is_address = (test_case >> 1) & 1u;
        const unsigned source_index_is_long = (test_case >> 2) & 1u;
        const unsigned destination_index_is_long = (test_case >> 3) & 1u;
        const unsigned source_index = source_index_is_address != 0u
            ? (source_base + 2u) & 7u : (test_case + 1u) & 7u;
        const unsigned destination_index = destination_index_is_address != 0u
            ? (source_base + 6u) & 7u : (test_case + 3u) & 7u;
        const int8_t source_displacement = (int8_t)((int)(test_case % 4u) * 2 - 4);
        const int8_t destination_displacement = (int8_t)(4 - (int)(test_case % 4u) * 2);
        uint8_t program[6];
        size_t length = 0u;
        emit_word(program, &length, (uint16_t)(UINT16_C(0x2000) |
            (destination_base << 9) | UINT16_C(0x0180) |
            UINT16_C(0x0030) | source_base));
        emit_word(program, &length, (uint16_t)(
            (source_index_is_address != 0u ? UINT16_C(0x8000) : 0u) |
            (source_index << 12) |
            (source_index_is_long != 0u ? UINT16_C(0x0800) : 0u) |
            (uint8_t)source_displacement));
        emit_word(program, &length, (uint16_t)(
            (destination_index_is_address != 0u ? UINT16_C(0x8000) : 0u) |
            (destination_index << 12) |
            (destination_index_is_long != 0u ? UINT16_C(0x0800) : 0u) |
            (uint8_t)destination_displacement));
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          reset_with_program(program, length));
        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_capture_state(cpu, &before));
        for (unsigned reg = 0u; reg < 8u; ++reg)
            before.data_registers[reg] = UINT32_C(0xa55a0000) + reg;
        const uint32_t source_index_value =
            UINT32_C(0x10) + (uint32_t)test_case * UINT32_C(2);
        const uint32_t destination_index_value =
            UINT32_C(0x20) + (uint32_t)test_case * UINT32_C(2);
        if (source_index_is_address != 0u)
            before.address_registers[source_index] = source_index_value;
        else
            before.data_registers[source_index] = source_index_value;
        if (destination_index_is_address != 0u)
            before.address_registers[destination_index] = destination_index_value;
        else
            before.data_registers[destination_index] = destination_index_value;
        const uint32_t source_base_value =
            UINT32_C(0x80) + (uint32_t)test_case * UINT32_C(2);
        const uint32_t destination_base_value =
            UINT32_C(0x140) + (uint32_t)test_case * UINT32_C(2);
        before.address_registers[source_base] = source_base_value;
        before.address_registers[destination_base] = destination_base_value;
        before.ssp = before.address_registers[7];
        before.sr = UINT16_C(0x271f);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_restore_state(cpu, &before));
        const uint32_t source_address = source_base_value +
            source_index_value + (uint32_t)(int32_t)source_displacement;
        const uint32_t destination_address = destination_base_value +
            destination_index_value + (uint32_t)(int32_t)destination_displacement;
        const uint32_t value = values[test_case % 4u];
        memory.rom[source_address] = (uint8_t)(value >> 24);
        memory.rom[source_address + 1u] = (uint8_t)(value >> 16);
        memory.rom[source_address + 2u] = (uint8_t)(value >> 8);
        memory.rom[source_address + 3u] = (uint8_t)value;
        const size_t reads_before = memory.reads;
        const size_t writes_before = memory.write_attempts;
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(32));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(32u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(5u, memory.reads - reads_before);
        TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
        TEST_ASSERT_EQUAL_HEX32(source_address,
            memory.read_addresses[reads_before + 3u]);
        TEST_ASSERT_EQUAL_HEX32(source_address + 2u,
            memory.read_addresses[reads_before + 4u]);
        TEST_ASSERT_EQUAL_UINT(writes_before + 2u, memory.write_attempts);
        TEST_ASSERT_EQUAL_HEX32(destination_address,
            memory.write_addresses[writes_before]);
        TEST_ASSERT_EQUAL_HEX16((uint16_t)(value >> 16),
            memory.write_values[writes_before]);
        TEST_ASSERT_EQUAL_HEX32(destination_address + 2u,
            memory.write_addresses[writes_before + 1u]);
        TEST_ASSERT_EQUAL_HEX16((uint16_t)value,
            memory.write_values[writes_before + 1u]);
        owned_cpu_observation after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_observe(cpu, &after));
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x106), after.pc);
        uint16_t expected_sr = UINT16_C(0x2710);
        if (value == 0u) expected_sr = (uint16_t)(expected_sr | UINT16_C(0x0004));
        if ((value & UINT32_C(0x80000000)) != 0u)
            expected_sr = (uint16_t)(expected_sr | UINT16_C(0x0008));
        TEST_ASSERT_EQUAL_HEX16(expected_sr, after.sr);
        for (unsigned reg = 0u; reg < 8u; ++reg) {
            TEST_ASSERT_EQUAL_HEX32(before.data_registers[reg],
                                    after.data_registers[reg]);
            TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg],
                                    after.address_registers[reg]);
        }
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

static void move_long_indexed_to_indexed_source_and_destination_alignment_errors(void) {
    static const uint8_t odd_source[] = {
        0x23u, 0xb0u, 0x00u, 0x01u, 0x10u, 0x00u};
    static const uint8_t odd_destination[] = {
        0x23u, 0xb0u, 0x00u, 0x00u, 0x10u, 0x01u};
    for (unsigned test_case = 0u; test_case < 2u; ++test_case) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        set_vector(12u, UINT32_C(0x140));
        const uint8_t *program = test_case == 0u ? odd_source : odd_destination;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          reset_with_program(program, sizeof(odd_source)));
        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_capture_state(cpu, &before));
        before.address_registers[0] = UINT32_C(0x180);
        before.address_registers[1] = UINT32_C(0x190);
        before.data_registers[0] = 0u;
        before.data_registers[1] = 0u;
        before.ssp = before.address_registers[7];
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_restore_state(cpu, &before));
        memory.rom[0x180u] = 0x12u;
        memory.rom[0x181u] = 0x34u;
        memory.rom[0x182u] = 0x56u;
        memory.rom[0x183u] = 0x78u;
        const size_t reads_before = memory.reads;
        const size_t writes_before = memory.write_attempts;
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(50));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(50u, result.elapsed_cycles);
        owned_cpu_observation after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_observe(cpu, &after));
        TEST_ASSERT_EQUAL_UINT8(3u, after.last_exception_vector);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x140), after.pc);
        if (test_case == 0u) {
            for (size_t i = reads_before; i < memory.reads && i < ROM_SIZE; ++i)
                TEST_ASSERT_NOT_EQUAL(UINT32_C(0x181), memory.read_addresses[i]);
        } else {
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x180),
                memory.read_addresses[reads_before + 3u]);
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x182),
                memory.read_addresses[reads_before + 4u]);
        }
        for (size_t i = writes_before; i < memory.write_attempts && i < MAX_WRITES; ++i) {
            TEST_ASSERT_NOT_EQUAL(UINT32_C(0x190), memory.write_addresses[i]);
            TEST_ASSERT_NOT_EQUAL(UINT32_C(0x192), memory.write_addresses[i]);
        }
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x180), after.address_registers[0]);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x190), after.address_registers[1]);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

static void move_long_indexed_to_indexed_neighbors_stay_unsupported(void) {
    static const uint8_t neighbors[][6] = {
        {0x13u, 0xb0u, 0u, 0u, 0u, 0u}, /* MOVE.W indexed to indexed */
        {0x11u, 0xb0u, 0u, 0u, 0u, 0u}, /* MOVE.B indexed to indexed */
        {0x21u, 0xbbu, 0u, 0u, 0u, 0u}, /* MOVE.L PC-indexed to indexed */
        {0x21u, 0x70u, 0u, 0u, 0u, 0u}, /* MOVE.L indexed to d16 destination */
    };
    for (size_t i = 0u; i < sizeof(neighbors) / sizeof(neighbors[0]); ++i)
        assert_unobserved_encoding_has_no_side_effect(neighbors[i], 6u);
}

/* Guest-observed encoding (05-02): MOVE.L (An)+,(d8,An,Xn). */
static void move_long_postincrement_to_indexed_covers_registers_and_index_sizes(void) {
    static const uint32_t values[4] = {
        UINT32_C(0x12345678), UINT32_C(0x00000000),
        UINT32_C(0x80000001), UINT32_C(0x00000001)};
    for (unsigned test_case = 0u; test_case < 16u; ++test_case) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        const unsigned source_base = test_case & 7u;
        const unsigned destination_base = (source_base + 4u) & 7u;
        const unsigned index_is_address = test_case & 1u;
        const unsigned index_is_long = (test_case >> 1) & 1u;
        const unsigned index_register = index_is_address != 0u
            ? (source_base + 2u) & 7u : (test_case + 1u) & 7u;
        const int8_t displacement = (int8_t)((int)(test_case % 4u) * 2 - 4);
        uint8_t program[4];
        size_t length = 0u;
        emit_word(program, &length, (uint16_t)(UINT16_C(0x2000) |
            (destination_base << 9) | UINT16_C(0x0180) |
            UINT16_C(0x0018) | source_base));
        emit_word(program, &length, (uint16_t)(
            (index_is_address != 0u ? UINT16_C(0x8000) : 0u) |
            (index_register << 12) |
            (index_is_long != 0u ? UINT16_C(0x0800) : 0u) |
            (uint8_t)displacement));
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, length));
        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
        for (unsigned reg = 0u; reg < 8u; ++reg) {
            before.data_registers[reg] = UINT32_C(0xa55a0000) + reg;
            before.address_registers[reg] = UINT32_C(0x40) + reg * UINT32_C(2);
        }
        const uint32_t source_address =
            UINT32_C(0x80) + (uint32_t)test_case * UINT32_C(2);
        const uint32_t destination_base_value =
            UINT32_C(0x140) + (uint32_t)test_case * UINT32_C(2);
        const uint32_t index_value = index_is_long == 0u && test_case % 4u == 0u
            ? UINT32_C(0xfffffffc)
            : UINT32_C(0x20) + (uint32_t)test_case * UINT32_C(2);
        before.address_registers[source_base] = source_address;
        before.address_registers[destination_base] = destination_base_value;
        if (index_is_address != 0u)
            before.address_registers[index_register] = index_value;
        else
            before.data_registers[index_register] = index_value;
        before.ssp = before.address_registers[7];
        before.sr = UINT16_C(0x271f);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));
        const uint32_t destination_address = destination_base_value +
            index_value + (uint32_t)(int32_t)displacement;
        const uint32_t value = values[test_case % 4u];
        memory.rom[source_address] = (uint8_t)(value >> 24);
        memory.rom[source_address + 1u] = (uint8_t)(value >> 16);
        memory.rom[source_address + 2u] = (uint8_t)(value >> 8);
        memory.rom[source_address + 3u] = (uint8_t)value;
        const size_t reads_before = memory.reads;
        const size_t writes_before = memory.write_attempts;
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(26));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(26u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(4u, memory.reads - reads_before);
        TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
        TEST_ASSERT_EQUAL_HEX32(source_address,
            memory.read_addresses[reads_before + 2u]);
        TEST_ASSERT_EQUAL_HEX32(source_address + 2u,
            memory.read_addresses[reads_before + 3u]);
        TEST_ASSERT_EQUAL_UINT(writes_before + 2u, memory.write_attempts);
        TEST_ASSERT_EQUAL_HEX32(destination_address,
            memory.write_addresses[writes_before]);
        TEST_ASSERT_EQUAL_HEX16((uint16_t)(value >> 16),
            memory.write_values[writes_before]);
        TEST_ASSERT_EQUAL_HEX32(destination_address + 2u,
            memory.write_addresses[writes_before + 1u]);
        TEST_ASSERT_EQUAL_HEX16((uint16_t)value,
            memory.write_values[writes_before + 1u]);
        owned_cpu_state after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &after));
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104), after.pc);
        uint16_t expected_sr = UINT16_C(0x2710);
        if (value == 0u) expected_sr |= UINT16_C(0x0004);
        if ((value & UINT32_C(0x80000000)) != 0u)
            expected_sr |= UINT16_C(0x0008);
        TEST_ASSERT_EQUAL_HEX16(expected_sr, after.sr);
        for (unsigned reg = 0u; reg < 8u; ++reg) {
            TEST_ASSERT_EQUAL_HEX32(before.data_registers[reg],
                                    after.data_registers[reg]);
            const uint32_t expected_address = before.address_registers[reg] +
                (reg == source_base ? UINT32_C(4) : UINT32_C(0));
            TEST_ASSERT_EQUAL_HEX32(expected_address,
                                    after.address_registers[reg]);
        }
        if (source_base == 7u)
            TEST_ASSERT_EQUAL_HEX32(before.ssp + UINT32_C(4), after.ssp);
        else
            TEST_ASSERT_EQUAL_HEX32(before.ssp, after.ssp);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

static void move_long_postincrement_to_indexed_alignment_errors_order_source_effects(void) {
    static const uint8_t odd_source[] = {0x23u, 0x98u, 0x00u, 0x00u};
    static const uint8_t odd_destination[] = {0x23u, 0x98u, 0x00u, 0x01u};
    for (unsigned test_case = 0u; test_case < 2u; ++test_case) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        set_vector(12u, UINT32_C(0x140));
        const uint8_t *program = test_case == 0u ? odd_source : odd_destination;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          reset_with_program(program, sizeof(odd_source)));
        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
        before.address_registers[0] = test_case == 0u
            ? UINT32_C(0x181) : UINT32_C(0x180);
        before.address_registers[1] = UINT32_C(0x190);
        before.ssp = before.address_registers[7];
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));
        memory.rom[0x180u] = 0x12u;
        memory.rom[0x181u] = 0x34u;
        memory.rom[0x182u] = 0x56u;
        memory.rom[0x183u] = 0x78u;
        const size_t reads_before = memory.reads;
        const size_t writes_before = memory.write_attempts;
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(50));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(50u, result.elapsed_cycles);
        owned_cpu_observation after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
        TEST_ASSERT_EQUAL_UINT8(3u, after.last_exception_vector);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x140), after.pc);
        if (test_case == 0u) {
            for (size_t i = reads_before; i < memory.reads && i < ROM_SIZE; ++i)
                TEST_ASSERT_NOT_EQUAL(UINT32_C(0x181), memory.read_addresses[i]);
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x181), after.address_registers[0]);
        } else {
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x180),
                memory.read_addresses[reads_before + 2u]);
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x182),
                memory.read_addresses[reads_before + 3u]);
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x184), after.address_registers[0]);
        }
        for (size_t i = writes_before; i < memory.write_attempts && i < MAX_WRITES; ++i) {
            TEST_ASSERT_NOT_EQUAL(UINT32_C(0x190), memory.write_addresses[i]);
            TEST_ASSERT_NOT_EQUAL(UINT32_C(0x192), memory.write_addresses[i]);
        }
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x190), after.address_registers[1]);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

static void move_long_postincrement_to_indexed_neighbors_stay_unsupported(void) {
    static const uint8_t neighbors[][4] = {
        {0x11u, 0x98u, 0x00u, 0x00u}, /* MOVE.B (An)+ to indexed */
        {0x31u, 0x98u, 0x00u, 0x00u}, /* MOVE.W (An)+ to indexed */
        {0x21u, 0x58u, 0x00u, 0x00u}, /* MOVE.L (An)+ to d16(An) */
        {0x21u, 0xd8u, 0x00u, 0x00u}, /* MOVE.L (An)+ to PC-indexed */
    };
    for (size_t i = 0u; i < sizeof(neighbors) / sizeof(neighbors[0]); ++i)
        assert_unobserved_encoding_has_no_side_effect(neighbors[i], 4u);
}

static void move_long_postincrement_to_indexed_uses_updated_alias_registers(void) {
    static const uint8_t program[] = {0x25u, 0x9au, 0xa8u, 0x04u};
    memset(&memory, 0, sizeof(memory));
    create_cpu();
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_state before;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
    before.address_registers[2] = UINT32_C(0x00c0);
    before.ssp = before.address_registers[7];
    before.sr = UINT16_C(0x271f);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));
    memory.rom[0x00c0u] = 0x12u;
    memory.rom[0x00c1u] = 0x34u;
    memory.rom[0x00c2u] = 0x56u;
    memory.rom[0x00c3u] = 0x78u;
    const size_t writes_before = memory.write_attempts;
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(26));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(26u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(writes_before + 2u, memory.write_attempts);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x18c),
                            memory.write_addresses[writes_before]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x1234),
                            memory.write_values[writes_before]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x18e),
                            memory.write_addresses[writes_before + 1u]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x5678),
                            memory.write_values[writes_before + 1u]);
    owned_cpu_state after;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &after));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104), after.pc);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x00c4), after.address_registers[2]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2710), after.sr);
    for (unsigned reg = 0u; reg < 8u; ++reg) {
        TEST_ASSERT_EQUAL_HEX32(before.data_registers[reg],
                                after.data_registers[reg]);
        if (reg != 2u)
            TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg],
                                    after.address_registers[reg]);
    }
    owned_cpu_destroy(cpu);
    cpu = NULL;
}

static void tst_word_absolute_long_reads_and_sets_flags_in_16_cycles(void) {
    static const uint16_t values[] = {
        UINT16_C(0x0000), UINT16_C(0x8001), UINT16_C(0x7fff), UINT16_C(0x0001)};
    for (unsigned test_case = 0u; test_case < 4u; ++test_case) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        const uint32_t address = UINT32_C(0x180) + (uint32_t)test_case * 2u;
        const uint8_t program[] = {
            0x4au, 0x79u,
            (uint8_t)(address >> 24), (uint8_t)(address >> 16),
            (uint8_t)(address >> 8), (uint8_t)address};
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          reset_with_program(program, sizeof(program)));
        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
        for (unsigned reg = 0u; reg < 8u; ++reg) {
            before.data_registers[reg] = UINT32_C(0xa5c30000) | reg;
            before.address_registers[reg] = UINT32_C(0x300) + reg * 4u;
        }
        before.ssp = before.address_registers[7];
        before.sr = UINT16_C(0x271f);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));
        memory.rom[address] = (uint8_t)(values[test_case] >> 8);
        memory.rom[address + 1u] = (uint8_t)values[test_case];
        const size_t reads_before = memory.reads;
        const size_t writes_before = memory.write_attempts;
        const owned_cpu_run_result result =
            owned_cpu_run(cpu, UINT64_C(16));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(16u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(4u, memory.reads - reads_before);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100),
                                memory.read_addresses[reads_before]);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102),
                                memory.read_addresses[reads_before + 1u]);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104),
                                memory.read_addresses[reads_before + 2u]);
        TEST_ASSERT_EQUAL_HEX32(address,
                                memory.read_addresses[reads_before + 3u]);
        TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
        TEST_ASSERT_EQUAL_UINT(writes_before, memory.write_attempts);
        owned_cpu_state after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &after));
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x106), after.pc);
        uint16_t expected_sr = UINT16_C(0x2710);
        if (values[test_case] == 0u) expected_sr |= UINT16_C(0x0004);
        if ((values[test_case] & UINT16_C(0x8000)) != 0u)
            expected_sr |= UINT16_C(0x0008);
        TEST_ASSERT_EQUAL_HEX16(expected_sr, after.sr);
        for (unsigned reg = 0u; reg < 8u; ++reg) {
            TEST_ASSERT_EQUAL_HEX32(before.data_registers[reg],
                                    after.data_registers[reg]);
            TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg],
                                    after.address_registers[reg]);
        }
        TEST_ASSERT_EQUAL_HEX32(before.ssp, after.ssp);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

static void tst_word_absolute_long_odd_address_takes_vector_three_before_read(void) {
    static const uint8_t program[] = {
        0x4au, 0x79u, 0x00u, 0x00u, 0x01u, 0x81u};
    memset(&memory, 0, sizeof(memory));
    create_cpu();
    set_vector(12u, UINT32_C(0x140));
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      reset_with_program(program, sizeof(program)));
    const size_t reads_before = memory.reads;
    const size_t writes_before = memory.write_attempts;
    const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(50));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(50u, result.elapsed_cycles);
    owned_cpu_observation after;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
    TEST_ASSERT_EQUAL_UINT8(3u, after.last_exception_vector);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x140), after.pc);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102),
                            memory.read_addresses[reads_before + 1u]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104),
                            memory.read_addresses[reads_before + 2u]);
    for (size_t i = reads_before; i < memory.reads && i < ROM_SIZE; ++i)
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x181), memory.read_addresses[i]);
    for (size_t i = writes_before; i < memory.write_attempts && i < MAX_WRITES; ++i)
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x181), memory.write_addresses[i]);
    TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
    owned_cpu_destroy(cpu);
    cpu = NULL;
}

static void move_long_postincrement_to_indexed_rejects_full_extension_without_access(void) {
    static const uint8_t program[] = {0x21u, 0x98u, 0x07u, 0x00u};
    memset(&memory, 0, sizeof(memory));
    create_cpu();
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_state before;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
    before.address_registers[0] = UINT32_C(0x180);
    before.ssp = before.address_registers[7];
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));
    const size_t reads_before = memory.reads;
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(40));
    TEST_ASSERT_EQUAL(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason);
    TEST_ASSERT_EQUAL_UINT64(0u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(0u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(reads_before + 2u, memory.reads);
    TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
    owned_cpu_state after;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &after));
    TEST_ASSERT_EQUAL_HEX32(before.pc, after.pc);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x180), after.address_registers[0]);
    TEST_ASSERT_EQUAL_HEX16(before.sr, after.sr);
    owned_cpu_destroy(cpu);
    cpu = NULL;
}

static uint16_t expected_compare_word_flags(uint16_t sr, uint16_t destination,
                                            uint16_t source) {
    const uint16_t difference = (uint16_t)(destination - source);
    uint16_t flags = (uint16_t)(sr & UINT16_C(0xfff0));
    if (difference == 0u) flags |= UINT16_C(0x0004);
    if ((difference & UINT16_C(0x8000)) != 0u) flags |= UINT16_C(0x0008);
    if (((destination ^ source) & (destination ^ difference) &
         UINT16_C(0x8000)) != 0u) flags |= UINT16_C(0x0002);
    if (destination < source) flags |= UINT16_C(0x0001);
    return flags;
}

static uint16_t expected_compare_byte_flags(uint16_t sr, uint8_t destination,
                                            uint8_t source) {
    const uint8_t difference = (uint8_t)(destination - source);
    uint16_t flags = (uint16_t)(sr & UINT16_C(0xfff0));
    if (difference == 0u) flags |= UINT16_C(0x0004);
    if ((difference & UINT8_C(0x80)) != 0u) flags |= UINT16_C(0x0008);
    if (((destination ^ source) & (destination ^ difference) & UINT8_C(0x80)) != 0u)
        flags |= UINT16_C(0x0002);
    if (destination < source) flags |= UINT16_C(0x0001);
    return flags;
}

static uint16_t expected_compare_long_flags(uint16_t sr, uint32_t destination,
                                            uint32_t source) {
    const uint32_t difference = destination - source;
    uint16_t flags = (uint16_t)(sr & UINT16_C(0xfff0));
    if (difference == 0u) flags |= UINT16_C(0x0004);
    if ((difference & UINT32_C(0x80000000)) != 0u) flags |= UINT16_C(0x0008);
    if (((destination ^ source) & (destination ^ difference) &
         UINT32_C(0x80000000)) != 0u) flags |= UINT16_C(0x0002);
    if (destination < source) flags |= UINT16_C(0x0001);
    return flags;
}

/* Guest-observed encoding (05-02): CMP.W (d8,An,Xn),Dn. */
static void cmp_word_address_index_to_data_register_covers_registers_and_index_sizes(void) {
    static const int8_t displacements[4] = {-128, -1, 0, 127};
    static const uint32_t indexes[8] = {
        UINT32_C(0x00000002), UINT32_C(0x0000fffc), UINT32_C(0x00010001),
        UINT32_C(0xffff0003), UINT32_C(0x7fff0000), UINT32_C(0x80000000),
        UINT32_C(0x1234007f), UINT32_C(0xffffff81)};
    static const uint16_t source_values[4] = {
        UINT16_C(0x8000), UINT16_C(0x0000), UINT16_C(0x7fff), UINT16_C(0x0001)};
    static const uint16_t destination_values[4] = {
        UINT16_C(0x7fff), UINT16_C(0x8000), UINT16_C(0x0000), UINT16_C(0x0001)};
    for (unsigned destination_reg = 0u; destination_reg < 8u; ++destination_reg) {
        for (unsigned base_reg = 0u; base_reg < 8u; ++base_reg) {
            for (unsigned index_reg = 0u; index_reg < 8u; ++index_reg) {
                for (unsigned index_is_address = 0u; index_is_address < 2u;
                     ++index_is_address) {
                    for (unsigned index_is_long = 0u; index_is_long < 2u;
                         ++index_is_long) {
                        if (index_is_address != 0u && index_reg == base_reg) continue;
                        memset(&memory, 0, sizeof(memory));
                        create_cpu();
                        uint8_t program[4];
                        size_t length = 0u;
                        const int8_t displacement = displacements[
                            (destination_reg + base_reg + index_reg +
                             index_is_address + index_is_long) % 4u];
                        emit_word(program, &length, (uint16_t)(
                            UINT16_C(0xb070) | (destination_reg << 9) | base_reg));
                        emit_word(program, &length, (uint16_t)(
                            (index_is_address != 0u ? UINT16_C(0x8000) : 0u) |
                            (index_reg << 12) |
                            (index_is_long != 0u ? UINT16_C(0x0800) : 0u) |
                            (uint8_t)displacement));
                        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                          reset_with_program(program, length));
                        owned_cpu_state state;
                        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                          owned_cpu_capture_state(cpu, &state));
                        for (unsigned i = 0u; i < 8u; ++i)
                            state.data_registers[i] = UINT32_C(0xa55a0000) |
                                destination_values[(i + base_reg) % 4u];
                        const uint32_t index_value = indexes[index_reg];
                        const uint32_t effective_index = index_is_long != 0u
                            ? index_value
                            : expected_sign_extend_word((uint16_t)index_value);
                        if (index_is_address != 0u)
                            state.address_registers[index_reg] = index_value;
                        else
                            state.data_registers[index_reg] = index_value;
                        const uint32_t target = UINT32_C(0x1e0);
                        state.address_registers[base_reg] = target -
                            (uint32_t)(int32_t)displacement - effective_index;
                        state.ssp = state.address_registers[7];
                        state.sr = (uint16_t)(UINT16_C(0x270f) |
                            (((destination_reg + index_reg) & 1u) != 0u
                                ? UINT16_C(0x0010) : 0u));
                        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                          owned_cpu_restore_state(cpu, &state));
                        const size_t reads_before = memory.reads;
                        const size_t writes_before = memory.write_attempts;
                        const uint16_t source = source_values[
                            (destination_reg + index_reg + base_reg) % 4u];
                        memory.rom[target] = (uint8_t)(source >> 8);
                        memory.rom[target + 1u] = (uint8_t)source;
                        const uint16_t destination =
                            (uint16_t)state.data_registers[destination_reg];

                        owned_cpu_run_result result =
                            owned_cpu_run(cpu, UINT64_C(14));
                        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
                        TEST_ASSERT_EQUAL_UINT64(14u, result.elapsed_cycles);
                        TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
                        TEST_ASSERT_EQUAL_UINT(3u, memory.reads - reads_before);
                        TEST_ASSERT_EQUAL_HEX32(target,
                            memory.read_addresses[reads_before + 2u]);
                        TEST_ASSERT_EQUAL_UINT(writes_before,
                                               memory.write_attempts);
                        owned_cpu_observation observation;
                        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                          owned_cpu_observe(cpu, &observation));
                        TEST_ASSERT_EQUAL_HEX16(
                            expected_compare_word_flags(state.sr, destination, source),
                            observation.sr);
                        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104), observation.pc);
                        for (unsigned i = 0u; i < 8u; ++i)
                            TEST_ASSERT_EQUAL_HEX32(state.data_registers[i],
                                                    observation.data_registers[i]);
                        for (unsigned i = 0u; i < 8u; ++i)
                            TEST_ASSERT_EQUAL_HEX32(state.address_registers[i],
                                                    observation.address_registers[i]);
                        owned_cpu_destroy(cpu);
                        cpu = NULL;
                    }
                }
            }
        }
    }
}

static void cmp_word_address_index_aliases_base_register_without_scaling(void) {
    for (unsigned reg = 0u; reg < 8u; ++reg) {
        for (unsigned destination_reg = 0u; destination_reg < 8u;
             ++destination_reg) {
            for (unsigned index_is_long = 0u; index_is_long < 2u;
                 ++index_is_long) {
                memset(&memory, 0, sizeof(memory));
                create_cpu();
                uint8_t program[4];
                size_t length = 0u;
                emit_word(program, &length, (uint16_t)(
                    UINT16_C(0xb070) | (destination_reg << 9) | reg));
                emit_word(program, &length, (uint16_t)(
                    UINT16_C(0x8000) | (reg << 12) |
                    (index_is_long != 0u ? UINT16_C(0x0800) : 0u) |
                    UINT16_C(0x00fc)));
                TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                  reset_with_program(program, length));
                owned_cpu_state state;
                TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                  owned_cpu_capture_state(cpu, &state));
                for (unsigned i = 0u; i < 8u; ++i)
                    state.data_registers[i] = UINT32_C(0x5aa50000) |
                        ((i & 1u) != 0u ? UINT32_C(0x8001) : UINT32_C(0x7fff));
                state.address_registers[reg] = UINT32_C(0x00f2);
                state.ssp = state.address_registers[7];
                state.sr = UINT16_C(0x271f);
                TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                  owned_cpu_restore_state(cpu, &state));
                const uint32_t target = UINT32_C(0x1e0);
                const size_t reads_before = memory.reads;
                memory.rom[target] = 0x80u;
                memory.rom[target + 1u] = 0x00u;
                const uint16_t destination =
                    (uint16_t)state.data_registers[destination_reg];
                const uint16_t source = UINT16_C(0x8000);
                owned_cpu_run_result result =
                    owned_cpu_run(cpu, UINT64_C(14));
                TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
                TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
                TEST_ASSERT_EQUAL_UINT(3u, memory.reads - reads_before);
                TEST_ASSERT_EQUAL_HEX32(target,
                    memory.read_addresses[reads_before + 2u]);
                owned_cpu_observation observation;
                TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                  owned_cpu_observe(cpu, &observation));
                TEST_ASSERT_EQUAL_HEX16(
                    expected_compare_word_flags(state.sr, destination, source),
                    observation.sr);
                owned_cpu_destroy(cpu);
                cpu = NULL;
            }
        }
    }
}

static void cmp_word_address_index_odd_address_takes_vector_three_before_operand_read(void) {
    const uint8_t program[] = {0xb0, 0x70, 0x18, 0x01};
    create_cpu();
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    set_vector(12u, UINT32_C(0x140));
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.address_registers[0] = UINT32_C(0x1e0);
    state.data_registers[1] = 0u;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    const size_t reads_before = memory.reads;
    const size_t writes_before = memory.write_attempts;
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(50));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(50u, result.elapsed_cycles);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_UINT8(3u, observation.last_exception_vector);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x140), observation.pc);
    for (size_t i = reads_before; i < memory.reads && i < ROM_SIZE; ++i)
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x1e1), memory.read_addresses[i]);
    for (size_t i = writes_before; i < memory.write_attempts && i < MAX_WRITES; ++i)
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x1e1), memory.write_addresses[i]);
}

static void cmp_word_address_index_neighbors_stay_unsupported(void) {
    static const struct { uint8_t program[4]; const char *name; } neighbors[] = {
        {{0xb0, 0x30, 0x01, 0x00}, "CMP.B indexed reserved extension bits"},
        {{0xb0, 0xb0, 0x00, 0x00}, "CMP.L (d8,An,Xn),Dn"},
        {{0xb0, 0x7b, 0x00, 0x00}, "CMP.W (d8,PC,Xn),Dn"},
        {{0xb0, 0xf0, 0x00, 0x00}, "CMPA.W (d8,An,Xn),An"},
    };
    for (size_t i = 0u; i < sizeof(neighbors) / sizeof(neighbors[0]); ++i) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          reset_with_program(neighbors[i].program, 4u));
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(32));
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason,
                                  neighbors[i].name);
        TEST_ASSERT_EQUAL_UINT64_MESSAGE(0u, result.elapsed_cycles,
                                         neighbors[i].name);
        TEST_ASSERT_EQUAL_UINT64_MESSAGE(0u, result.instructions,
                                         neighbors[i].name);
        TEST_ASSERT_EQUAL_UINT_MESSAGE(0u, memory.write_attempts,
                                       neighbors[i].name);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* Guest-observed (05-02 task 2): CMP.W (xxx).L,Dn. */
static void cmp_word_absolute_long_to_data_register_compares_all_destinations(void) {
    static const uint16_t destinations[5] = {
        UINT16_C(0x0000), UINT16_C(0x7fff), UINT16_C(0x8000),
        UINT16_C(0x0000), UINT16_C(0x7ffe)};
    static const uint16_t sources[5] = {
        UINT16_C(0x0000), UINT16_C(0xffff), UINT16_C(0x0001),
        UINT16_C(0x0001), UINT16_C(0x0001)};
    const uint32_t target = UINT32_C(0x1e0);

    for (unsigned destination_reg = 0u; destination_reg < 8u;
         ++destination_reg) {
        for (unsigned case_index = 0u; case_index < 5u; ++case_index) {
            memset(&memory, 0, sizeof(memory));
            create_cpu();
            uint8_t program[6];
            size_t length = 0u;
            emit_word(program, &length, (uint16_t)(UINT16_C(0xb079) |
                                                    (destination_reg << 9)));
            emit_word(program, &length, (uint16_t)(target >> 16));
            emit_word(program, &length, (uint16_t)target);
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              reset_with_program(program, length));

            owned_cpu_state before;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_capture_state(cpu, &before));
            for (unsigned reg = 0u; reg < 8u; ++reg)
                before.data_registers[reg] = UINT32_C(0xa55a0000) | reg;
            before.data_registers[destination_reg] = UINT32_C(0xa55a0000) |
                destinations[case_index];
            before.sr = UINT16_C(0x271f);
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_restore_state(cpu, &before));
            memory.rom[target] = (uint8_t)(sources[case_index] >> 8);
            memory.rom[target + 1u] = (uint8_t)sources[case_index];

            const size_t reads_before = memory.reads;
            const size_t writes_before = memory.write_attempts;
            owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(16));
            TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
            TEST_ASSERT_EQUAL_UINT64(16u, result.elapsed_cycles);
            TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
            TEST_ASSERT_EQUAL_UINT(4u, memory.reads - reads_before);
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100),
                                    memory.read_addresses[reads_before]);
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102),
                                    memory.read_addresses[reads_before + 1u]);
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104),
                                    memory.read_addresses[reads_before + 2u]);
            TEST_ASSERT_EQUAL_HEX32(target,
                                    memory.read_addresses[reads_before + 3u]);
            TEST_ASSERT_EQUAL_UINT(writes_before, memory.write_attempts);

            owned_cpu_observation after;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_observe(cpu, &after));
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x106), after.pc);
            TEST_ASSERT_EQUAL_HEX16(expected_compare_word_flags(
                before.sr, destinations[case_index], sources[case_index]),
                after.sr);
            for (unsigned reg = 0u; reg < 8u; ++reg)
                TEST_ASSERT_EQUAL_HEX32(before.data_registers[reg],
                                        after.data_registers[reg]);
            for (unsigned reg = 0u; reg < 8u; ++reg)
                TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg],
                                        after.address_registers[reg]);
            owned_cpu_destroy(cpu);
            cpu = NULL;
        }
    }
}

static void cmp_word_absolute_long_odd_address_takes_vector_three_before_read(void) {
    static const uint8_t program[] = {0xb0u, 0x79u, 0x00u, 0x00u, 0x01u, 0x81u};
    memset(&memory, 0, sizeof(memory));
    create_cpu();
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      reset_with_program(program, sizeof(program)));
    set_vector(12u, UINT32_C(0x140)); /* vector 3 table byte offset */
    const size_t reads_before = memory.reads;
    const size_t writes_before = memory.write_attempts;
    (void)owned_cpu_run(cpu, UINT64_C(50));
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_UINT8(3u, observation.last_exception_vector);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x140), observation.pc);
    for (size_t i = reads_before; i < memory.reads && i < ROM_SIZE; ++i)
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x181), memory.read_addresses[i]);
    for (size_t i = writes_before;
         i < memory.write_attempts && i < MAX_WRITES; ++i)
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x181), memory.write_addresses[i]);
    owned_cpu_destroy(cpu);
    cpu = NULL;
}

static void cmp_word_absolute_long_neighbors_stay_unsupported(void) {
    static const struct { uint8_t program[6]; size_t length; } neighbors[] = {
        {{0xb0u, 0x78u, 0x01u, 0xe0u, 0x00u, 0x00u}, 4u}, /* CMP.W abs.w,D0 */
        {{0xb0u, 0xb9u, 0x00u, 0x00u, 0x01u, 0xe0u}, 6u}, /* CMP.L abs.l,D0 */
        {{0xb0u, 0xf9u, 0x00u, 0x00u, 0x01u, 0xe0u}, 6u}, /* CMPA.W abs.l,A0 */
    };
    for (size_t index = 0u;
         index < sizeof(neighbors) / sizeof(neighbors[0]); ++index) {
        assert_unobserved_encoding_has_no_side_effect(neighbors[index].program,
                                                       neighbors[index].length);
    }
}

/* Guest-observed encoding (05-02): TST.B (xxx).W. */
static void tst_byte_absolute_short_reads_and_sets_flags_in_12_cycles(void) {
    create_cpu();
    const uint8_t program[] = {
        0x4a, 0x38, 0x01, 0xe1, /* TST.B ($01e1).W: odd byte address */
        0x4a, 0x38, 0x01, 0xe2,
        0x4a, 0x38, 0x01, 0xe3};
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    memory.rom[0x1e1] = 0x80u;
    memory.rom[0x1e2] = 0x00u;
    memory.rom[0x1e3] = 0x01u;
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.sr = UINT16_C(0x2713); /* X V C set beforehand */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    const uint16_t expected_flags[] = {
        UINT16_C(0x2718), UINT16_C(0x2714), UINT16_C(0x2710)};
    const uint32_t expected_addresses[] = {
        UINT32_C(0x1e1), UINT32_C(0x1e2), UINT32_C(0x1e3)};
    owned_cpu_observation observation;
    for (size_t index = 0u; index < 3u; ++index) {
        const size_t reads_before = memory.reads;
        const size_t byte_reads_before = memory.byte_reads;
        const size_t writes_before = memory.write_attempts;
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(12));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(12u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
        /* Opcode and extension words; the byte operand has its own counter. */
        TEST_ASSERT_EQUAL_UINT(2u, memory.reads - reads_before);
        TEST_ASSERT_EQUAL_UINT(1u, memory.byte_reads - byte_reads_before);
        TEST_ASSERT_EQUAL_HEX32(expected_addresses[index],
                                memory.byte_read_addresses[byte_reads_before]);
        TEST_ASSERT_EQUAL_UINT(writes_before, memory.write_attempts);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104) + (uint32_t)(index * 4u),
                                observation.pc);
        TEST_ASSERT_EQUAL_HEX16(expected_flags[index], observation.sr);
    }
}

/* Guest-observed (05-02 task 2): NOT.B Dn complements only Dn[7:0]. */
static void not_byte_data_register_complements_all_registers(void) {
    static const uint8_t values[8] = {
        UINT8_C(0x00), UINT8_C(0xff), UINT8_C(0x80), UINT8_C(0x7f),
        UINT8_C(0x01), UINT8_C(0x55), UINT8_C(0xaa), UINT8_C(0xfe),
    };
    for (unsigned reg = 0u; reg < 8u; ++reg) {
        setUp();
        create_cpu();
        const uint8_t program[] = {0x46u, (uint8_t)reg};
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
        for (unsigned i = 0u; i < 8u; ++i)
            before.data_registers[i] = UINT32_C(0x12340000) + i * UINT32_C(0x100);
        before.data_registers[reg] |= values[reg];
        before.sr = UINT16_C(0x271f);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));
        const uint8_t result_byte = (uint8_t)~values[reg];
        const size_t reads_before = memory.reads;
        const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(4));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(4u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(1u, memory.reads - reads_before);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100), memory.read_addresses[reads_before]);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        owned_cpu_state after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &after));
        for (unsigned i = 0u; i < 8u; ++i) {
            const uint32_t expected = i == reg
                ? (before.data_registers[i] & UINT32_C(0xffffff00)) | result_byte
                : before.data_registers[i];
            TEST_ASSERT_EQUAL_HEX32(expected, after.data_registers[i]);
            TEST_ASSERT_EQUAL_HEX32(before.address_registers[i], after.address_registers[i]);
        }
        uint16_t expected_sr = UINT16_C(0x2710); /* preserve X; clear V/C */
        if (result_byte == 0u) expected_sr |= UINT16_C(0x0004);
        if ((result_byte & UINT8_C(0x80)) != 0u) expected_sr |= UINT16_C(0x0008);
        TEST_ASSERT_EQUAL_HEX16(expected_sr, after.sr);
        tearDown();
    }
}

static void not_byte_data_register_neighbors_stay_unsupported(void) {
    static const uint16_t opcodes[] = {
        UINT16_C(0x4640), /* NOT.W D0 */
        UINT16_C(0x4680), /* NOT.L D0 */
        UINT16_C(0x4610), /* NOT.B (A0) */
    };
    for (size_t i = 0u; i < sizeof(opcodes) / sizeof(opcodes[0]); ++i) {
        setUp();
        create_cpu();
        uint8_t program[2];
        size_t length = 0u;
        emit_word(program, &length, opcodes[i]);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, length));
        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
        const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(16));
        TEST_ASSERT_EQUAL(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason);
        TEST_ASSERT_EQUAL_UINT64(0u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(0u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        owned_cpu_state after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &after));
        TEST_ASSERT_EQUAL_HEX16(before.sr, after.sr);
        for (unsigned reg = 0u; reg < 8u; ++reg)
            TEST_ASSERT_EQUAL_HEX32(before.data_registers[reg], after.data_registers[reg]);
        tearDown();
    }
}

/* Guest-observed encoding (05-02): TST.W (d16,An). */
static void tst_word_displacement_addressing_covers_all_address_registers(void) {
    static const uint16_t values[8] = {
        UINT16_C(0x8000), UINT16_C(0x0000), UINT16_C(0x0001), UINT16_C(0x7fff),
        UINT16_C(0xffff), UINT16_C(0x7fff), UINT16_C(0x8000), UINT16_C(0x0000)};
    uint8_t program[32];
    size_t length = 0u;
    for (unsigned reg = 0u; reg < 8u; ++reg) {
        emit_word(program, &length, (uint16_t)(UINT16_C(0x4a68) | reg));
        emit_word(program, &length, UINT16_C(0xfffc)); /* signed -4 */
    }
    create_cpu();
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, length));
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    for (unsigned reg = 0u; reg < 8u; ++reg) {
        const uint32_t target = UINT32_C(0x1e0) + (uint32_t)(reg * 4u);
        state.address_registers[reg] = target + UINT32_C(4);
        memory.rom[target] = (uint8_t)(values[reg] >> 8);
        memory.rom[target + 1u] = (uint8_t)values[reg];
    }
    state.ssp = state.address_registers[7]; /* supervisor A7 bank stays coherent */
    state.sr = UINT16_C(0x271f); /* N/Z/V/C/X set before each TST */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));

    owned_cpu_observation observation;
    for (unsigned reg = 0u; reg < 8u; ++reg) {
        const size_t reads_before = memory.reads;
        const size_t writes_before = memory.write_attempts;
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(12));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(12u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(3u, memory.reads - reads_before);
        TEST_ASSERT_EQUAL_UINT(writes_before, memory.write_attempts);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1e0) + (uint32_t)(reg * 4u),
                                memory.read_addresses[reads_before + 2u]);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104) + (uint32_t)(reg * 4u),
                                observation.pc);
        uint16_t expected_flags = UINT16_C(0x2710); /* X preserved; V/C cleared */
        if (values[reg] == 0u) expected_flags |= UINT16_C(0x0004);
        if ((values[reg] & UINT16_C(0x8000)) != 0u)
            expected_flags |= UINT16_C(0x0008);
        TEST_ASSERT_EQUAL_HEX16(expected_flags, observation.sr);
        for (unsigned i = 0u; i < 8u; ++i)
            TEST_ASSERT_EQUAL_HEX32(state.address_registers[i],
                                    observation.address_registers[i]);
    }
}

static void tst_word_displacement_odd_address_takes_vector_three_without_operand_read(void) {
    const uint8_t program[] = {0x4a, 0x6c, 0x00, 0x01}; /* TST.W (1,A4) */
    create_cpu();
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    set_vector(12u, UINT32_C(0x140)); /* vector 3 table offset */
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.address_registers[4] = UINT32_C(0x1e0);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));

    const size_t reads_before = memory.reads;
    const size_t writes_before = memory.write_attempts;
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(50));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(50u, result.elapsed_cycles);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_UINT8(3u, observation.last_exception_vector);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x140), observation.pc);
    for (size_t index = reads_before; index < memory.reads && index < ROM_SIZE; ++index)
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x1e1), memory.read_addresses[index]);
    for (size_t index = writes_before; index < memory.write_attempts && index < MAX_WRITES;
         ++index)
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x1e1), memory.write_addresses[index]);
}

static void tst_word_displacement_neighbors_stay_unsupported(void) {
    static const struct { uint8_t program[6]; const char *name; } neighbors[] = {
        {{0x4a, 0xa8, 0x00, 0x00, 0x00, 0x00}, "TST.L (d16,A0)"},
        {{0x4a, 0x7a, 0x00, 0x00, 0x00, 0x00}, "TST.W (d16,PC)"},
    };
    for (size_t index = 0u; index < sizeof(neighbors) / sizeof(neighbors[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          reset_with_program(neighbors[index].program, 6u));
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(32));
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason,
                                  neighbors[index].name);
        TEST_ASSERT_EQUAL_UINT_MESSAGE(0u, memory.write_attempts,
                                       neighbors[index].name);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* Guest-observed TST.W (An). PRM section 4 TST, pp. 4-192 to 4-193,
 * requires N/Z from the word, V/C cleared and X preserved. UM Rev. 9.1
 * Table 8-6 (printed p. 8-6) gives 4(1/0); Table 8-1 (printed p. 8-2)
 * adds 4(1/0) for (An), totaling 8 clocks and two word reads, no writes. */
static void tst_word_address_indirect_register_variants_use_8_cycles(void) {
    static const uint16_t values[8] = {
        0x0000u, 0x8000u, 0x0001u, 0x7fffu,
        0xffffu, 0x0000u, 0x4000u, 0x8001u};
    for (unsigned reg = 0u; reg < 8u; ++reg) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        const uint16_t opcode = (uint16_t)(UINT16_C(0x4a50) | reg);
        const uint8_t program[] = {(uint8_t)(opcode >> 8), (uint8_t)opcode};
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
        const uint32_t address = UINT32_C(0x180) + (uint32_t)reg * UINT32_C(2);
        memory.rom[address] = (uint8_t)(values[reg] >> 8);
        memory.rom[address + 1u] = (uint8_t)values[reg];
        owned_cpu_state state;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
        for (unsigned data_reg = 0u; data_reg < 8u; ++data_reg)
            state.data_registers[data_reg] = UINT32_C(0xa5c30000) | data_reg;
        state.address_registers[reg] = address;
        if (reg == 7u) state.ssp = address;
        state.sr = UINT16_C(0x271f); /* all condition bits set before TST */
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));

        const size_t reads_before = memory.reads;
        const size_t writes_before = memory.write_attempts;
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(8));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(8u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(2u, memory.reads - reads_before);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100),
                                memory.read_addresses[reads_before]);
        TEST_ASSERT_EQUAL_HEX32(address,
                                memory.read_addresses[reads_before + 1u]);
        TEST_ASSERT_EQUAL_UINT(writes_before, memory.write_attempts);
        owned_cpu_observation observation;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102), observation.pc);
        uint16_t expected_sr = UINT16_C(0x2710); /* X preserved; V/C cleared */
        if (values[reg] == 0u) expected_sr |= UINT16_C(0x0004);
        if ((values[reg] & UINT16_C(0x8000)) != 0u)
            expected_sr |= UINT16_C(0x0008);
        TEST_ASSERT_EQUAL_HEX16(expected_sr, observation.sr);
        TEST_ASSERT_EQUAL_HEX32(address, observation.address_registers[reg]);
        for (unsigned data_reg = 0u; data_reg < 8u; ++data_reg)
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0xa5c30000) | data_reg,
                                    observation.data_registers[data_reg]);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* Guest-observed TST.B (An). Byte operands may be odd; only N/Z are derived
 * from the byte, V/C clear and X is preserved. */
static void tst_byte_address_indirect_reads_all_bases_and_allows_odd_addresses(void) {
    static const uint8_t values[8] = {
        0x00u, 0x80u, 0x01u, 0xffu, 0x7fu, 0x81u, 0x00u, 0x55u};
    for (unsigned reg = 0u; reg < 8u; ++reg) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        const uint16_t opcode = (uint16_t)(UINT16_C(0x4a10) | reg);
        const uint8_t program[] = {(uint8_t)(opcode >> 8), (uint8_t)opcode};
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
        const uint32_t address = UINT32_C(0x181) + (uint32_t)reg * UINT32_C(2);
        TEST_ASSERT_EQUAL_UINT(1u, address & 1u);
        memory.rom[address] = values[reg];
        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
        for (unsigned i = 0u; i < 8u; ++i) {
            before.data_registers[i] = UINT32_C(0xa5c30000) | i;
            before.address_registers[i] = UINT32_C(0x180) + i * UINT32_C(2);
        }
        before.address_registers[reg] = address;
        before.ssp = before.address_registers[7];
        before.sr = (uint16_t)(UINT16_C(0x270f) |
            ((reg & 1u) != 0u ? UINT16_C(0x0010) : UINT16_C(0x0000)));
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));

        const size_t reads_before = memory.reads;
        const size_t byte_reads_before = memory.byte_reads;
        const size_t writes_before = memory.write_attempts;
        const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(8));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(8u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(1u, memory.reads - reads_before);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100), memory.read_addresses[reads_before]);
        TEST_ASSERT_EQUAL_UINT(1u, memory.byte_reads - byte_reads_before);
        TEST_ASSERT_EQUAL_HEX32(address, memory.byte_read_addresses[byte_reads_before]);
        TEST_ASSERT_EQUAL_UINT(writes_before, memory.write_attempts);
        TEST_ASSERT_EQUAL_HEX8(values[reg], memory.rom[address]);

        owned_cpu_state after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &after));
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102), after.pc);
        uint16_t expected_sr = (uint16_t)(before.sr & (uint16_t)~UINT16_C(0x000f));
        if (values[reg] == 0u) expected_sr |= UINT16_C(0x0004);
        if ((values[reg] & UINT8_C(0x80)) != 0u) expected_sr |= UINT16_C(0x0008);
        TEST_ASSERT_EQUAL_HEX16(expected_sr, after.sr);
        for (unsigned i = 0u; i < 8u; ++i) {
            TEST_ASSERT_EQUAL_HEX32(before.data_registers[i], after.data_registers[i]);
            TEST_ASSERT_EQUAL_HEX32(before.address_registers[i], after.address_registers[i]);
        }
        TEST_ASSERT_EQUAL_HEX32(before.ssp, after.ssp);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

static void tst_word_address_indirect_odd_address_takes_vector_three_before_read(void) {
    const uint8_t program[] = {0x4au, 0x50u}; /* TST.W (A0) */
    memset(&memory, 0, sizeof(memory));
    create_cpu();
    set_vector(12u, UINT32_C(0x140)); /* vector 3 table offset */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.address_registers[0] = UINT32_C(0x181);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    const size_t reads_before = memory.reads;
    const size_t writes_before = memory.write_attempts;
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(50));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(50u, result.elapsed_cycles);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_UINT8(3u, observation.last_exception_vector);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x140), observation.pc);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x181), observation.address_registers[0]);
    for (size_t i = reads_before; i < memory.reads && i < ROM_SIZE; ++i)
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x181), memory.read_addresses[i]);
    for (size_t i = writes_before; i < memory.write_attempts && i < MAX_WRITES; ++i)
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x181), memory.write_addresses[i]);
}

static void tst_word_address_indirect_neighbors_stay_unsupported(void) {
    static const struct { uint8_t program[6]; const char *name; } neighbors[] = {
        {{0x4a, 0x90, 0x00, 0x00, 0x00, 0x00}, "TST.L (A0)"},
        {{0x4a, 0x40, 0x00, 0x00, 0x00, 0x00}, "TST.W D0"},
        {{0x4a, 0x58, 0x00, 0x00, 0x00, 0x00}, "TST.W (A0)+"},
        {{0x4a, 0x60, 0x00, 0x00, 0x00, 0x00}, "TST.W -(A0)"},
        {{0x4a, 0x7a, 0x00, 0x00, 0x00, 0x00}, "TST.W (d16,PC)"},
    };
    for (size_t index = 0u; index < sizeof(neighbors) / sizeof(neighbors[0]); ++index)
        assert_unobserved_encoding_has_no_side_effect(neighbors[index].program, 6u);
}

/* Guest-observed encoding (05-02): TST.B (d16,An). */
static void tst_byte_displacement_reads_all_address_registers_and_allows_odd_addresses(void) {
    static const int16_t displacements[8] = {-8, -3, 0, 5, -2, 1, 6, -1};
    static const uint8_t values[8] = {
        0x00u, 0x80u, 0xffu, 0x01u, 0x7fu, 0x81u, 0x00u, 0x55u};
    for (unsigned reg = 0u; reg < 8u; ++reg) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        uint8_t program[4];
        size_t length = 0u;
        emit_word(program, &length,
                  (uint16_t)(UINT16_C(0x4a28) | reg));
        emit_word(program, &length, (uint16_t)displacements[reg]);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, length));
        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
        for (unsigned index = 0u; index < 8u; ++index) {
            before.data_registers[index] = UINT32_C(0x55aa0000) + index;
            before.address_registers[index] = UINT32_C(0x40) + index * UINT32_C(2);
        }
        const uint32_t base = UINT32_C(0x80) + (uint32_t)reg * UINT32_C(2);
        before.address_registers[reg] = base;
        before.ssp = before.address_registers[7];
        before.sr = (reg & 1u) != 0u ? UINT16_C(0x271f) : UINT16_C(0x2700);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));
        const uint32_t address =
            base + (uint32_t)(int32_t)displacements[reg];
        memory.rom[address] = values[reg];
        const size_t reads_before = memory.reads;
        const size_t byte_reads_before = memory.byte_reads;
        const size_t writes_before = memory.write_attempts;
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(12));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(12u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(2u, memory.reads - reads_before);
        TEST_ASSERT_EQUAL_UINT(byte_reads_before + 1u, memory.byte_reads);
        TEST_ASSERT_EQUAL_HEX32(address,
            memory.byte_read_addresses[byte_reads_before]);
        TEST_ASSERT_EQUAL_UINT(writes_before, memory.write_attempts);
        owned_cpu_state after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &after));
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104), after.pc);
        uint16_t expected_sr = (uint16_t)(before.sr & UINT16_C(0xfff0));
        if (values[reg] == 0u) expected_sr |= UINT16_C(0x0004);
        if ((values[reg] & UINT8_C(0x80)) != 0u)
            expected_sr |= UINT16_C(0x0008);
        TEST_ASSERT_EQUAL_HEX16(expected_sr, after.sr);
        for (unsigned index = 0u; index < 8u; ++index) {
            TEST_ASSERT_EQUAL_HEX32(before.data_registers[index],
                                    after.data_registers[index]);
            TEST_ASSERT_EQUAL_HEX32(before.address_registers[index],
                                    after.address_registers[index]);
        }
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* Guest-observed encoding (05-02): TST.W (d8,An,Xn). */
static void tst_word_address_index_covers_registers_and_index_sizes(void) {
    static const uint16_t values[8] = {
        UINT16_C(0x8000), UINT16_C(0x0000), UINT16_C(0x0001), UINT16_C(0x7fff),
        UINT16_C(0xffff), UINT16_C(0x8001), UINT16_C(0x55aa), UINT16_C(0x0000)};
    for (unsigned test_case = 0u; test_case < 16u; ++test_case) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        const unsigned base_register = test_case & 7u;
        const unsigned index_is_address = test_case & 1u;
        const unsigned index_is_long = (test_case >> 1) & 1u;
        const unsigned index_register = index_is_address != 0u
            ? (base_register + 2u) & 7u : (test_case + 1u) & 7u;
        const int8_t displacement = (int8_t)((int)(test_case % 4u) * 2 - 4);
        uint8_t program[4];
        size_t length = 0u;
        emit_word(program, &length,
                  (uint16_t)(UINT16_C(0x4a70) | base_register));
        uint32_t index_value;
        if (index_is_long != 0u)
            index_value = test_case % 4u == 1u
                ? UINT32_C(0xfffffff8)
                : UINT32_C(0x20) + (uint32_t)test_case * UINT32_C(2);
        else
            index_value = test_case % 4u == 0u
                ? UINT32_C(0xfffffffc)
                : UINT32_C(0x20) + (uint32_t)test_case * UINT32_C(2);
        emit_word(program, &length, (uint16_t)(
            (index_is_address != 0u ? UINT16_C(0x8000) : 0u) |
            (index_register << 12) |
            (index_is_long != 0u ? UINT16_C(0x0800) : 0u) |
            (uint8_t)displacement));
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, length));
        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
        for (unsigned reg = 0u; reg < 8u; ++reg) {
            before.data_registers[reg] = UINT32_C(0x55aa0000) + reg;
            before.address_registers[reg] = UINT32_C(0x40) + reg * UINT32_C(2);
        }
        const uint32_t base = UINT32_C(0x80) +
            (uint32_t)test_case * UINT32_C(2);
        before.address_registers[base_register] = base;
        if (index_is_address != 0u)
            before.address_registers[index_register] = index_value;
        else
            before.data_registers[index_register] = index_value;
        before.ssp = before.address_registers[7];
        before.sr = (test_case & 1u) != 0u
            ? UINT16_C(0x271f) : UINT16_C(0x2700);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));
        const uint32_t address = base + index_value +
            (uint32_t)(int32_t)displacement;
        memory.rom[address] = (uint8_t)(values[test_case % 8u] >> 8);
        memory.rom[address + 1u] = (uint8_t)values[test_case % 8u];
        const size_t reads_before = memory.reads;
        const size_t writes_before = memory.write_attempts;
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(14));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(14u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(3u, memory.reads - reads_before);
        TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
        TEST_ASSERT_EQUAL_HEX32(address, memory.read_addresses[reads_before + 2u]);
        TEST_ASSERT_EQUAL_UINT(writes_before, memory.write_attempts);
        owned_cpu_state after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &after));
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104), after.pc);
        uint16_t expected_sr = (uint16_t)(before.sr & UINT16_C(0xfff0));
        if (values[test_case % 8u] == 0u) expected_sr |= UINT16_C(0x0004);
        if ((values[test_case % 8u] & UINT16_C(0x8000)) != 0u)
            expected_sr |= UINT16_C(0x0008);
        TEST_ASSERT_EQUAL_HEX16(expected_sr, after.sr);
        for (unsigned reg = 0u; reg < 8u; ++reg) {
            TEST_ASSERT_EQUAL_HEX32(before.data_registers[reg],
                                    after.data_registers[reg]);
            TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg],
                                    after.address_registers[reg]);
        }
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

static void tst_word_address_index_odd_effective_address_takes_vector_three_before_read(void) {
    static const uint8_t program[] = {0x4au, 0x70u, 0x00u, 0x01u};
    memset(&memory, 0, sizeof(memory));
    create_cpu();
    set_vector(12u, UINT32_C(0x140));
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_state before;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
    before.address_registers[0] = UINT32_C(0x180);
    before.data_registers[0] = 0u;
    before.ssp = before.address_registers[7];
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));
    const size_t reads_before = memory.reads;
    const size_t writes_before = memory.write_attempts;
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(50));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(50u, result.elapsed_cycles);
    owned_cpu_observation after;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
    TEST_ASSERT_EQUAL_UINT8(3u, after.last_exception_vector);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x140), after.pc);
    for (size_t i = reads_before; i < memory.reads && i < ROM_SIZE; ++i)
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x181), memory.read_addresses[i]);
    for (size_t i = writes_before; i < memory.write_attempts && i < MAX_WRITES; ++i)
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x180), memory.write_addresses[i]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x180), after.address_registers[0]);
    owned_cpu_destroy(cpu);
    cpu = NULL;
}

static void tst_word_address_index_neighbors_stay_unsupported(void) {
    static const uint8_t neighbors[][4] = {
        {0x4au, 0xb0u, 0u, 0u}, /* TST.L indexed */
        {0x4au, 0x7bu, 0u, 0u}, /* TST.W PC-indexed */
    };
    for (size_t i = 0u; i < sizeof(neighbors) / sizeof(neighbors[0]); ++i)
        assert_unobserved_encoding_has_no_side_effect(neighbors[i], 4u);
}

/* Guest-observed encoding (05-02 task 2): TST.B (d8,An,Xn). */
static void tst_byte_address_index_covers_all_registers_and_index_sizes(void) {
    static const int8_t index_values[8] = {-4, -2, -1, 0, 1, 2, 3, 4};
    static const int8_t displacements[4] = {-128, -1, 0, 127};
    static const uint8_t operands[4] = {0u, UINT8_C(0x80), 1u, UINT8_C(0xff)};
    unsigned case_index = 0u;

    for (unsigned base_register = 0u; base_register < 8u; ++base_register) {
        for (unsigned index_register = 0u; index_register < 8u;
             ++index_register) {
            for (unsigned index_is_address = 0u; index_is_address < 2u;
                 ++index_is_address) {
                for (unsigned index_is_long = 0u; index_is_long < 2u;
                     ++index_is_long, ++case_index) {
                    memset(&memory, 0, sizeof(memory));
                    create_cpu();
                    const int8_t displacement =
                        displacements[case_index % 4u];
                    uint8_t program[4];
                    size_t length = 0u;
                    emit_word(program, &length, (uint16_t)(
                        UINT16_C(0x4a30) | base_register));
                    emit_word(program, &length, (uint16_t)(
                        (index_is_address != 0u ? UINT16_C(0x8000) : 0u) |
                        (index_register << 12) |
                        (index_is_long != 0u ? UINT16_C(0x0800) : 0u) |
                        (uint8_t)displacement));
                    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                      reset_with_program(program, length));

                    owned_cpu_state before;
                    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                      owned_cpu_capture_state(cpu, &before));
                    for (unsigned reg = 0u; reg < 8u; ++reg) {
                        before.data_registers[reg] =
                            UINT32_C(0x55aa0000) + reg;
                        before.address_registers[reg] =
                            UINT32_C(0x400) + reg * UINT32_C(0x20);
                    }
                    const uint32_t base = UINT32_C(0x90) +
                        base_register * UINT32_C(4);
                    before.address_registers[base_register] = base;
                    const int8_t index_value =
                        index_values[(base_register + index_register) % 8u];
                    const uint32_t full_index = index_is_long != 0u
                        ? (uint32_t)(int32_t)index_value
                        : UINT32_C(0x12340000) |
                            (uint32_t)(uint16_t)(int16_t)index_value;
                    if (index_is_address != 0u) {
                        if (index_register != base_register)
                            before.address_registers[index_register] = full_index;
                    } else {
                        before.data_registers[index_register] = full_index;
                    }
                    before.ssp = before.address_registers[7];
                    before.sr = UINT16_C(0x271f);
                    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                      owned_cpu_restore_state(cpu, &before));

                    const uint32_t selected_index = index_is_address != 0u
                        ? before.address_registers[index_register]
                        : before.data_registers[index_register];
                    const uint32_t effective_index = index_is_long != 0u
                        ? selected_index
                        : expected_sign_extend_word((uint16_t)selected_index);
                    const uint32_t address = base +
                        (uint32_t)(int32_t)displacement + effective_index;
                    TEST_ASSERT_TRUE(address < ROM_SIZE);
                    const uint8_t operand = operands[case_index % 4u];
                    memory.rom[address] = operand;

                    const size_t reads_before = memory.reads;
                    const size_t byte_reads_before = memory.byte_reads;
                    const size_t writes_before = memory.write_attempts;
                    const owned_cpu_run_result result =
                        owned_cpu_run(cpu, UINT64_C(14));
                    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
                    TEST_ASSERT_EQUAL_UINT64(14u, result.elapsed_cycles);
                    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
                    TEST_ASSERT_EQUAL_UINT(2u, memory.reads - reads_before);
                    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100),
                        memory.read_addresses[reads_before]);
                    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102),
                        memory.read_addresses[reads_before + 1u]);
                    TEST_ASSERT_EQUAL_UINT(byte_reads_before + 1u,
                                           memory.byte_reads);
                    TEST_ASSERT_EQUAL_HEX32(address,
                        memory.byte_read_addresses[byte_reads_before]);
                    TEST_ASSERT_EQUAL_UINT(writes_before,
                                           memory.write_attempts);

                    owned_cpu_state after;
                    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                      owned_cpu_capture_state(cpu, &after));
                    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104), after.pc);
                    uint16_t expected_sr =
                        (uint16_t)(before.sr & UINT16_C(0xfff0));
                    if (operand == 0u) expected_sr |= UINT16_C(0x0004);
                    if ((operand & UINT8_C(0x80)) != 0u)
                        expected_sr |= UINT16_C(0x0008);
                    TEST_ASSERT_EQUAL_HEX16(expected_sr, after.sr);
                    for (unsigned reg = 0u; reg < 8u; ++reg) {
                        TEST_ASSERT_EQUAL_HEX32(before.data_registers[reg],
                                                after.data_registers[reg]);
                        TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg],
                                                after.address_registers[reg]);
                    }
                    owned_cpu_destroy(cpu);
                    cpu = NULL;
                }
            }
        }
    }
}

static void tst_byte_address_index_neighbors_stay_unsupported(void) {
    static const uint8_t neighbors[][4] = {
        {0x4au, 0xb0u, 0x00u, 0x00u}, /* TST.L (d8,An,Xn) */
        {0x4au, 0x3bu, 0x00u, 0x00u}, /* TST.B (d8,PC,Xn) */
    };
    for (size_t i = 0u; i < sizeof(neighbors) / sizeof(neighbors[0]); ++i)
        assert_unobserved_encoding_has_no_side_effect(neighbors[i], 4u);

    const uint8_t reserved_extension[] =
        {0x4au, 0x30u, 0x01u, 0x00u};
    memset(&memory, 0, sizeof(memory));
    create_cpu();
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      reset_with_program(reserved_extension,
                                         sizeof(reserved_extension)));
    owned_cpu_observation before, after;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &before));
    const size_t reads_before = memory.reads;
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(40));
    TEST_ASSERT_EQUAL(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason);
    TEST_ASSERT_EQUAL_UINT64(0u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(0u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(reads_before + 2u, memory.reads);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100),
                            memory.read_addresses[reads_before]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102),
                            memory.read_addresses[reads_before + 1u]);
    TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
    TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
    TEST_ASSERT_EQUAL_HEX32(before.pc, after.pc);
    TEST_ASSERT_EQUAL_HEX16(before.sr, after.sr);
    for (unsigned reg = 0u; reg < 8u; ++reg) {
        TEST_ASSERT_EQUAL_HEX32(before.data_registers[reg],
                                after.data_registers[reg]);
        TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg],
                                after.address_registers[reg]);
    }
    owned_cpu_destroy(cpu);
    cpu = NULL;
}

/* Unobserved neighbors of TST.B (xxx).L must stay unsupported. */
static void tst_neighbors_stay_unsupported(void) {
    static const struct {
        uint8_t program[6];
        const char *name;
    } neighbors[] = {
        {{0x4a, 0xb9, 0x00, 0x00, 0x01, 0xe0}, "TST.L (xxx).L"},
        {{0x4a, 0x78, 0x01, 0xe0, 0x00, 0x00}, "TST.W (xxx).W"},
    };
    for (size_t index = 0u; index < sizeof(neighbors) / sizeof(neighbors[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(neighbors[index].program, 6u));
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(32));
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason,
                                  neighbors[index].name);
        TEST_ASSERT_EQUAL_UINT_MESSAGE(0u, memory.byte_reads, neighbors[index].name);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* Guest-observed encoding (05-11): ADDQ.B #<data>,(xxx).L. */
static void addq_byte_absolute_long_read_modify_write_in_20_cycles(void) {
    create_cpu();
    const uint8_t program[] = {
        0x52, 0x39, 0x00, 0x00, 0x01, 0xe0,  /* ADDQ.B #1,($0001e0).L */
        0x52, 0x39, 0x00, 0x00, 0x01, 0xe2,  /* ADDQ.B #1,($0001e2).L */
        0x50, 0x39, 0x00, 0x00, 0x01, 0xe3}; /* ADDQ.B #8,($0001e3).L */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    memory.rom[0x1e0] = 0xffu;
    memory.rom[0x1e2] = 0x7fu;
    memory.rom[0x1e3] = 0x01u;
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.sr = UINT16_C(0x2700);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    const size_t reads_before = memory.reads;
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(20));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(20u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    /* Opcode and two address words, one operand byte read, one byte write. */
    TEST_ASSERT_EQUAL_UINT(3u, memory.reads - reads_before);
    TEST_ASSERT_EQUAL_UINT(1u, memory.byte_reads);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1e0), memory.byte_read_addresses[0]);
    TEST_ASSERT_EQUAL_UINT(1u, memory.write_attempts);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1e0), memory.byte_write_addresses[0]);
    TEST_ASSERT_EQUAL_HEX8(0x00u, memory.byte_write_values[0]);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x106), observation.pc);
    /* $ff + 1 = $00: Z, carry and extend set; N and V clear. */
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2715), observation.sr);

    result = owned_cpu_run(cpu, UINT64_C(20));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_HEX8(0x80u, memory.rom[0x1e2]);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    /* $7f + 1 = $80: N and V set; X, Z and C cleared (X follows carry). */
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x270a), observation.sr);

    result = owned_cpu_run(cpu, UINT64_C(20));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_HEX8(0x09u, memory.rom[0x1e3]); /* data field 0 means 8 */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2700), observation.sr);

    /* A failed operand read is a host fault with no write and no commit. */
    const uint8_t outside[] = {0x52, 0x39, 0x00, 0x00, 0x10, 0x00};
    memory.write_attempts = 0u;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(outside, sizeof(outside)));
    result = owned_cpu_run(cpu, UINT64_C(20));
    TEST_ASSERT_EQUAL(OWNED_CPU_HOST_FAULT, result.reason);
    TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
}

/* Unobserved neighbors of ADDQ.B #n,(xxx).L must stay unsupported. */
static void addq_absolute_long_neighbors_stay_unsupported(void) {
    static const struct {
        uint8_t program[6];
        const char *name;
    } neighbors[] = {
        {{0x53, 0x39, 0x00, 0x00, 0x01, 0xe0}, "SUBQ.B #1,(xxx).L"},
        {{0x52, 0x79, 0x00, 0x00, 0x01, 0xe0}, "ADDQ.W #1,(xxx).L"},
        {{0x52, 0xb9, 0x00, 0x00, 0x01, 0xe0}, "ADDQ.L #1,(xxx).L"},
        {{0x52, 0x38, 0x01, 0xe0, 0x00, 0x00}, "ADDQ.B #1,(xxx).W"},
        {{0x52, 0x15, 0x00, 0x00, 0x00, 0x00}, "ADDQ.B #1,(A5)"},
    };
    for (size_t index = 0u; index < sizeof(neighbors) / sizeof(neighbors[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(neighbors[index].program, 6u));
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(32));
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason,
                                  neighbors[index].name);
        TEST_ASSERT_EQUAL_UINT_MESSAGE(0u, memory.write_attempts, neighbors[index].name);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* Guest-observed post-attract display continuation: SNE.B (xxx).L. */
static void sne_byte_absolute_long_writes_condition_and_preserves_flags(void) {
    const uint8_t program[] = {0x56u, 0xf9u, 0x00u, 0x00u, 0x01u, 0xe0u};
    const uint16_t initial_flags[] = {UINT16_C(0x271f), UINT16_C(0x271b)};
    const uint8_t expected[] = {0x00u, 0xffu};
    for (size_t condition = 0u; condition < 2u; ++condition) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
        memory.rom[0x1e0u] = 0x5au;
        memory.rom[0x1e1u] = 0xa5u;
        owned_cpu_state state;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
        state.sr = initial_flags[condition];
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
        const size_t reads_before = memory.reads;
        const size_t byte_reads_before = memory.byte_reads;
        const size_t writes_before = memory.write_attempts;
        const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(20));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(20u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(3u, memory.reads - reads_before);
        TEST_ASSERT_EQUAL_UINT(1u, memory.byte_reads - byte_reads_before);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1e0),
                                memory.byte_read_addresses[byte_reads_before]);
        TEST_ASSERT_EQUAL_UINT(1u, memory.write_attempts - writes_before);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1e0),
                                memory.byte_write_addresses[writes_before]);
        TEST_ASSERT_EQUAL_HEX8(expected[condition],
                               memory.byte_write_values[writes_before]);
        TEST_ASSERT_EQUAL_HEX8(expected[condition], memory.rom[0x1e0u]);
        TEST_ASSERT_EQUAL_HEX8(0xa5u, memory.rom[0x1e1u]);
        owned_cpu_observation observation;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
        TEST_ASSERT_EQUAL_HEX16(initial_flags[condition], observation.sr);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x106), observation.pc);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* Guest-observed bounded continuation (05-03): SNE.B Dn. */
static void sne_byte_data_register_sets_low_byte_and_preserves_flags(void) {
    const uint16_t initial_flags[] = {UINT16_C(0x271f), UINT16_C(0x271b)};
    const uint64_t expected_cycles[] = {UINT64_C(4), UINT64_C(6)};
    const uint8_t expected_byte[] = {0x00u, 0xffu};
    for (unsigned condition = 0u; condition < 2u; ++condition) {
        for (unsigned reg = 0u; reg < 8u; ++reg) {
            const uint8_t program[] = {
                0x56u, (uint8_t)(0xc0u | (uint8_t)reg)};
            memset(&memory, 0, sizeof(memory));
            create_cpu();
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              reset_with_program(program, sizeof(program)));
            owned_cpu_state before;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_capture_state(cpu, &before));
            for (unsigned data = 0u; data < 8u; ++data)
                before.data_registers[data] = UINT32_C(0x13579b00) | data;
            before.sr = initial_flags[condition];
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_restore_state(cpu, &before));

            const size_t reads_before = memory.reads;
            const size_t writes_before = memory.write_attempts;
            const owned_cpu_run_result result =
                owned_cpu_run(cpu, expected_cycles[condition]);
            TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
            TEST_ASSERT_EQUAL_UINT64(expected_cycles[condition],
                                     result.elapsed_cycles);
            TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
            TEST_ASSERT_EQUAL_UINT(1u, memory.reads - reads_before);
            TEST_ASSERT_EQUAL_UINT(writes_before, memory.write_attempts);

            owned_cpu_observation after;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_observe(cpu, &after));
            TEST_ASSERT_EQUAL_HEX16(initial_flags[condition], after.sr);
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102), after.pc);
            for (unsigned data = 0u; data < 8u; ++data) {
                uint32_t expected = before.data_registers[data];
                if (data == reg)
                    expected = (expected & UINT32_C(0xffffff00)) |
                               expected_byte[condition];
                TEST_ASSERT_EQUAL_HEX32(expected, after.data_registers[data]);
            }
            for (unsigned address = 0u; address < 8u; ++address)
                TEST_ASSERT_EQUAL_HEX32(before.address_registers[address],
                                        after.address_registers[address]);
            TEST_ASSERT_EQUAL_HEX32(before.ssp, after.ssp);
            owned_cpu_destroy(cpu);
            cpu = NULL;
        }
    }
}

static void sne_absolute_long_neighbors_stay_unsupported(void) {
    static const uint8_t neighbors[][6] = {
        {0x57u, 0xf9u, 0x00u, 0x00u, 0x01u, 0xe0u}, /* SEQ.B (xxx).L */
        {0x56u, 0xf8u, 0x01u, 0xe0u, 0x00u, 0x00u}, /* SNE.B (xxx).W */
        {0x56u, 0xd0u, 0x00u, 0x00u, 0x00u, 0x00u}, /* SNE.B (A0) */
    };
    for (size_t index = 0u; index < sizeof(neighbors) / sizeof(neighbors[0]); ++index)
        assert_unobserved_encoding_has_no_side_effect(neighbors[index], 6u);
}

/* Guest-observed encoding (05-11): CMPA.L (xxx).L,An. */
static void cmpa_long_absolute_long_compares_without_writing_in_22_cycles(void) {
    create_cpu();
    const uint8_t program[] = {
        0xb1, 0xf9, 0x00, 0x00, 0x01, 0xe0,  /* CMPA.L ($0001e0).L,A0 */
        0xb7, 0xf9, 0x00, 0x00, 0x01, 0xe4,  /* CMPA.L ($0001e4).L,A3 */
        0xb1, 0xf9, 0x00, 0x00, 0x01, 0xe8}; /* CMPA.L ($0001e8).L,A0 */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    memcpy(memory.rom + 0x1e0, (const uint8_t[]){0x00, 0x00, 0x00, 0x10}, 4u);
    memcpy(memory.rom + 0x1e4, (const uint8_t[]){0x00, 0x00, 0x00, 0x01}, 4u);
    memcpy(memory.rom + 0x1e8, (const uint8_t[]){0x00, 0x00, 0x00, 0x02}, 4u);
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.address_registers[0] = UINT32_C(0x00000010);
    state.address_registers[3] = UINT32_C(0x80000000);
    state.sr = UINT16_C(0x2710); /* X set beforehand */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    const size_t reads_before = memory.reads;
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(22));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(22u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    /* Opcode, two address words and a two-word operand read; no write. */
    TEST_ASSERT_EQUAL_UINT(5u, memory.reads - reads_before);
    TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x106), observation.pc);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x10), observation.address_registers[0]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2714), observation.sr); /* equal: Z only */

    result = owned_cpu_run(cpu, UINT64_C(22));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x80000000), observation.address_registers[3]);
    /* $80000000 - 1 = $7fffffff: signed overflow, no borrow, X kept. */
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2712), observation.sr);

    result = owned_cpu_run(cpu, UINT64_C(22));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    /* $10 - 2 = $0e: no flags set; X kept. */
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2710), observation.sr);
    TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
}

/* Borrow and negative result with a separate program so each flag is seen. */
static void cmpa_long_absolute_long_sets_negative_and_borrow(void) {
    create_cpu();
    const uint8_t program[] = {0xb1, 0xf9, 0x00, 0x00, 0x01, 0xe0};
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    memcpy(memory.rom + 0x1e0, (const uint8_t[]){0x00, 0x00, 0x00, 0x02}, 4u);
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.address_registers[0] = 1u;
    state.sr = UINT16_C(0x2700);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(22));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    /* 1 - 2 = $ffffffff: N and C set; Z, V clear; X untouched (clear). */
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2709), observation.sr);

    /* An odd operand address is a word-access address error, not a read. */
    const uint8_t odd[] = {0xb1, 0xf9, 0x00, 0x00, 0x01, 0xe1};
    set_vector(12u, UINT32_C(0x140));
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(odd, sizeof(odd)));
    const size_t reads_before = memory.reads;
    result = owned_cpu_run(cpu, UINT64_C(22));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_UINT8(3u, observation.last_exception_vector);
    TEST_ASSERT_GREATER_OR_EQUAL_UINT(3u, memory.reads - reads_before);
}

/* Unobserved neighbors of CMPA.L (xxx).L,An must stay unsupported. */
static void eor_word_data_to_absolute_short_updates_word_in_16_cycles(void) {
    static const uint16_t sources[] = {
        UINT16_C(0x0001), UINT16_C(0x8001), UINT16_C(0x8000), UINT16_C(0x0000),
        UINT16_C(0x7fff), UINT16_C(0x0001), UINT16_C(0x8001), UINT16_C(0xffff),
    };
    const uint16_t initial = UINT16_C(0x8001);
    for (unsigned source_register = 0u; source_register < 8u; ++source_register) {
        setUp();
        create_cpu();
        uint8_t program[4];
        size_t program_size = 0u;
        emit_word(program, &program_size,
                  (uint16_t)(UINT16_C(0xb178) |
                             (uint16_t)(source_register << 9)));
        emit_word(program, &program_size, UINT16_C(0x0180));
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          reset_with_program(program, program_size));
        memory.rom[0x180] = (uint8_t)(initial >> 8);
        memory.rom[0x181] = (uint8_t)initial;
        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_capture_state(cpu, &before));
        const uint32_t original_data =
            UINT32_C(0x12340000) | (uint32_t)sources[source_register];
        before.data_registers[source_register] = original_data;
        before.sr = UINT16_C(0x271f);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_restore_state(cpu, &before));

        const size_t reads_before = memory.reads;
        const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(16));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(16u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(3u, (unsigned)(memory.reads - reads_before));
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100),
                                memory.read_addresses[reads_before]);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102),
                                memory.read_addresses[reads_before + 1u]);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x180),
                                memory.read_addresses[reads_before + 2u]);
        TEST_ASSERT_EQUAL_UINT(0u, (unsigned)memory.byte_reads);
        TEST_ASSERT_EQUAL_UINT(1u, (unsigned)memory.write_attempts);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x180), memory.write_addresses[0]);
        const uint16_t value = (uint16_t)(initial ^ sources[source_register]);
        TEST_ASSERT_EQUAL_HEX16(value, memory.write_values[0]);

        owned_cpu_state after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_capture_state(cpu, &after));
        TEST_ASSERT_EQUAL_HEX32(original_data,
                                after.data_registers[source_register]);
        uint16_t expected_sr = UINT16_C(0x2710);
        if ((value & UINT16_C(0x8000)) != 0u)
            expected_sr = (uint16_t)(expected_sr | UINT16_C(0x0008));
        if (value == 0u)
            expected_sr = (uint16_t)(expected_sr | UINT16_C(0x0004));
        TEST_ASSERT_EQUAL_HEX16(expected_sr, after.sr);
        tearDown();
    }
}

static void eor_word_absolute_short_odd_destination_enters_address_error(void) {
    setUp();
    create_cpu();
    const uint8_t program[] = {0xb1u, 0x78u, 0x01u, 0x81u};
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      reset_with_program(program, sizeof(program)));
    set_vector(12u, UINT32_C(0x140));
    owned_cpu_state before;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      owned_cpu_capture_state(cpu, &before));
    before.data_registers[0] = UINT32_C(0x00001234);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      owned_cpu_restore_state(cpu, &before));
    const size_t reads_before = memory.reads;
    const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(50));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(0u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(4u, (unsigned)(memory.reads - reads_before));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100), memory.read_addresses[reads_before]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102), memory.read_addresses[reads_before + 1u]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(12), memory.read_addresses[reads_before + 2u]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(14), memory.read_addresses[reads_before + 3u]);
    TEST_ASSERT_EQUAL_UINT(7u, (unsigned)memory.write_attempts);
    owned_cpu_state after;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &after));
    TEST_ASSERT_EQUAL_UINT8(3u, after.last_exception_vector);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x140), after.pc);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x00001234), after.data_registers[0]);
    tearDown();
}

static void eor_word_absolute_short_neighbors_stay_unsupported(void) {
    static const struct {
        uint16_t opcode;
        uint16_t extension;
    } neighbors[] = {
        {UINT16_C(0xb138), UINT16_C(0x0180)}, /* EOR.B D0,(xxx).W */
        {UINT16_C(0xb1b8), UINT16_C(0x0180)}, /* EOR.L D0,(xxx).W */
        {UINT16_C(0xb179), UINT16_C(0x0000)}, /* EOR.W D0,(xxx).L */
        {UINT16_C(0xb181), UINT16_C(0x0000)}, /* EOR.L D0,D1 */
    };
    for (size_t index = 0u; index < sizeof(neighbors) / sizeof(neighbors[0]);
         ++index) {
        setUp();
        create_cpu();
        uint8_t program[4];
        size_t length = 0u;
        emit_word(program, &length, neighbors[index].opcode);
        emit_word(program, &length, neighbors[index].extension);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          reset_with_program(program, length));
        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_capture_state(cpu, &before));
        before.sr = UINT16_C(0x271f);
        before.data_registers[0] = UINT32_C(0x12345678);
        before.data_registers[1] = UINT32_C(0x87654321);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_restore_state(cpu, &before));
        const owned_cpu_state initial = before;
        const size_t writes_before = memory.write_attempts;
        const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(32));
        TEST_ASSERT_EQUAL(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason);
        TEST_ASSERT_EQUAL_UINT(writes_before, memory.write_attempts);
        owned_cpu_state after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_capture_state(cpu, &after));
        TEST_ASSERT_EQUAL_HEX32(initial.data_registers[0],
                                after.data_registers[0]);
        TEST_ASSERT_EQUAL_HEX32(initial.data_registers[1],
                                after.data_registers[1]);
        TEST_ASSERT_EQUAL_HEX16(initial.sr, after.sr);
        tearDown();
    }
}

/* Unobserved neighbors of CMPA.L (xxx).L,An must stay unsupported. */
static void cmpa_neighbors_stay_unsupported(void) {
    static const struct {
        uint8_t program[6];
        const char *name;
    } neighbors[] = {
        {{0xb0, 0xf9, 0x00, 0x00, 0x01, 0xe0}, "CMPA.W (xxx).L,A0"},
        {{0xb1, 0xf8, 0x01, 0xe0, 0x00, 0x00}, "CMPA.L (xxx).W,A0"},
        {{0xb1, 0xd5, 0x00, 0x00, 0x00, 0x00}, "CMPA.L (A5),A0"},
        {{0xb1, 0xfc, 0x00, 0x00, 0x00, 0x01}, "CMPA.L #imm,A0"},
        {{0xb0, 0xc8, 0x00, 0x00, 0x00, 0x00}, "CMPA.W A0,A0"},
        {{0xb1, 0xc0, 0x00, 0x00, 0x00, 0x00}, "CMPA.L D0,A0"},
        {{0xb0, 0xb9, 0x00, 0x00, 0x01, 0xe0}, "CMP.L (xxx).L,D0"},
    };
    for (size_t index = 0u; index < sizeof(neighbors) / sizeof(neighbors[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(neighbors[index].program, 6u));
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(32));
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason,
                                  neighbors[index].name);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* Guest-observed encoding (05-11): MOVE.L An,Dn. */
static void move_long_address_register_to_data_register_uses_4_cycles(void) {
    create_cpu();
    const uint8_t program[] = {
        0x28, 0x09,  /* MOVE.L A1,D4 */
        0x28, 0x09,  /* MOVE.L A1,D4 */
        0x2a, 0x0f}; /* MOVE.L A7,D5 */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.address_registers[1] = UINT32_C(0x80000001);
    state.data_registers[4] = UINT32_C(0x11111111);
    state.sr = UINT16_C(0x271f); /* X N Z V C all set beforehand */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    const size_t reads_before = memory.reads;
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(4));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(4u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(1u, memory.reads - reads_before);
    TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x80000001), observation.data_registers[4]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x80000001), observation.address_registers[1]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2718), observation.sr); /* N set; Z V C clear; X kept */

    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.address_registers[1] = 0u;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    result = owned_cpu_run(cpu, UINT64_C(4));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(0u, observation.data_registers[4]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2714), observation.sr); /* Z set; X kept */

    /* A7 is the active stack pointer register and moves like any An. */
    result = owned_cpu_run(cpu, UINT64_C(4));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x2000), observation.data_registers[5]);
}

/* Unobserved neighbors of MOVE.L An,Dn must stay unsupported. */
static void move_long_address_register_to_data_register_neighbors_stay_unsupported(void) {
    static const struct {
        uint8_t program[2];
        const char *name;
    } neighbors[] = {
        {{0x18, 0x09}, "MOVE.B A1,D4"},
        {{0x28, 0x11}, "MOVE.L (A1),D4"},
        /* The data-register source form is now admitted independently. */
        {{0x28, 0x8c}, "MOVE.L A4,(A4)"},
        {{0x28, 0x39}, "MOVE.L (xxx).L,D4"},
    };
    for (size_t index = 0u; index < sizeof(neighbors) / sizeof(neighbors[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(neighbors[index].program, 2u));
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(32));
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason,
                                  neighbors[index].name);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* Guest-observed encoding (05-11): MOVE.B (An)+,Dn. */
static void move_byte_postincrement_to_data_register_uses_8_cycles(void) {
    create_cpu();
    set_vector(0u, UINT32_C(0x1f0)); /* reset loads A7 = SSP = $1f0 */
    const uint8_t program[] = {
        0x12, 0x19,  /* MOVE.B (A1)+,D1 */
        0x12, 0x19,  /* MOVE.B (A1)+,D1 */
        0x14, 0x1f}; /* MOVE.B (A7)+,D2: byte step on A7 is two */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    memory.rom[0x1e0] = 0x80u;
    memory.rom[0x1e1] = 0x00u;
    memory.rom[0x1f0] = 0x7fu;
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.address_registers[1] = UINT32_C(0x1e0);
    state.data_registers[1] = UINT32_C(0x12345678);
    state.data_registers[2] = UINT32_C(0xaabbccdd);
    state.sr = UINT16_C(0x271f); /* X N Z V C all set beforehand */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    const size_t reads_before = memory.reads;
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(8));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(8u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    /* One opcode fetch and one operand byte read; no write. */
    TEST_ASSERT_EQUAL_UINT(1u, memory.reads - reads_before);
    TEST_ASSERT_EQUAL_UINT(1u, memory.byte_reads);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1e0), memory.byte_read_addresses[0]);
    TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x12345680), observation.data_registers[1]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1e1), observation.address_registers[1]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2718), observation.sr); /* N set; Z V C clear; X kept */

    result = owned_cpu_run(cpu, UINT64_C(8));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x12345600), observation.data_registers[1]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1e2), observation.address_registers[1]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2714), observation.sr); /* Z set; X kept */

    result = owned_cpu_run(cpu, UINT64_C(8));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0xaabbcc7f), observation.data_registers[2]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1f2), observation.address_registers[7]);

    /* A failed operand read is a host fault with no write. */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, 2u));
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.address_registers[1] = UINT32_C(0x1000); /* beyond the test ROM */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    result = owned_cpu_run(cpu, UINT64_C(8));
    TEST_ASSERT_EQUAL(OWNED_CPU_HOST_FAULT, result.reason);
    TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
}

/* Unobserved neighbors of MOVE.B (An)+,Dn must stay unsupported. */
static void move_byte_postincrement_neighbors_stay_unsupported(void) {
    static const struct {
        uint8_t program[2];
        const char *name;
    } neighbors[] = {
        {{0x12, 0x11}, "MOVE.B (A1),D1"},
        {{0x12, 0x21}, "MOVE.B -(A1),D1"},
        {{0x14, 0x99}, "MOVE.B (A1)+,(A2)"},
        {{0x12, 0x59}, "MOVEA.B (A1)+,A1 (illegal size for An)"},
    };
    for (size_t index = 0u; index < sizeof(neighbors) / sizeof(neighbors[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(neighbors[index].program, 2u));
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(32));
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason,
                                  neighbors[index].name);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* Guest-observed (05-02 task 2): MOVE.L (Ay)+,Dn. */
static void move_long_postincrement_to_data_register_covers_all_register_pairs(void) {
    static const uint32_t values[8] = {
        UINT32_C(0x00000000), UINT32_C(0x00000001),
        UINT32_C(0x7fffffff), UINT32_C(0x80000000),
        UINT32_C(0xffffffff), UINT32_C(0x80000001),
        UINT32_C(0x7ffffffe), UINT32_C(0x12345678)};
    for (unsigned source_register = 0u; source_register < 8u;
         ++source_register) {
        for (unsigned destination_register = 0u; destination_register < 8u;
             ++destination_register) {
            const uint32_t value = values[(source_register +
                                           destination_register) & 7u];
            const uint32_t source_address = UINT32_C(0x180) +
                source_register * UINT32_C(4);
            memset(&memory, 0, sizeof(memory));
            create_cpu();
            uint8_t program[2];
            size_t length = 0u;
            emit_word(program, &length, (uint16_t)(UINT16_C(0x2018) |
                (uint16_t)(destination_register << 9) | source_register));
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              reset_with_program(program, length));
            owned_cpu_state before;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_capture_state(cpu, &before));
            for (unsigned reg = 0u; reg < 8u; ++reg) {
                before.data_registers[reg] = UINT32_C(0xaabbcc00) | reg;
                before.address_registers[reg] = UINT32_C(0x0200) +
                    reg * UINT32_C(4);
            }
            before.address_registers[source_register] = source_address;
            before.ssp = before.address_registers[7];
            before.sr = ((source_register + destination_register) & 1u) != 0u
                ? UINT16_C(0x271f) : UINT16_C(0x2700);
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_restore_state(cpu, &before));
            memory.rom[source_address] = (uint8_t)(value >> 24);
            memory.rom[source_address + 1u] = (uint8_t)(value >> 16);
            memory.rom[source_address + 2u] = (uint8_t)(value >> 8);
            memory.rom[source_address + 3u] = (uint8_t)value;

            const size_t reads_before = memory.reads;
            const size_t byte_reads_before = memory.byte_reads;
            const size_t writes_before = memory.write_attempts;
            const owned_cpu_run_result result = owned_cpu_run(cpu, 12u);
            TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
            TEST_ASSERT_EQUAL_UINT64(12u, result.elapsed_cycles);
            TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
            TEST_ASSERT_EQUAL_UINT(3u, memory.reads - reads_before);
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100),
                                    memory.read_addresses[reads_before]);
            TEST_ASSERT_EQUAL_HEX32(source_address,
                                    memory.read_addresses[reads_before + 1u]);
            TEST_ASSERT_EQUAL_HEX32(source_address + UINT32_C(2),
                                    memory.read_addresses[reads_before + 2u]);
            TEST_ASSERT_EQUAL_UINT(byte_reads_before, memory.byte_reads);
            TEST_ASSERT_EQUAL_UINT(writes_before, memory.write_attempts);

            owned_cpu_observation after;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_observe(cpu, &after));
            uint16_t expected_sr = (uint16_t)(before.sr & UINT16_C(0xfff0));
            if (value == 0u) expected_sr |= UINT16_C(0x0004);
            if ((value & UINT32_C(0x80000000)) != 0u)
                expected_sr |= UINT16_C(0x0008);
            TEST_ASSERT_EQUAL_HEX16(expected_sr, after.sr);
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102), after.pc);
            for (unsigned reg = 0u; reg < 8u; ++reg) {
                const uint32_t expected_data = reg == destination_register
                    ? value : before.data_registers[reg];
                const uint32_t expected_address =
                    before.address_registers[reg] +
                    (reg == source_register ? UINT32_C(4) : UINT32_C(0));
                TEST_ASSERT_EQUAL_HEX32(expected_data,
                                        after.data_registers[reg]);
                TEST_ASSERT_EQUAL_HEX32(expected_address,
                                        after.address_registers[reg]);
            }
            TEST_ASSERT_EQUAL_HEX32(before.ssp +
                (source_register == 7u ? UINT32_C(4) : UINT32_C(0)), after.ssp);
            owned_cpu_destroy(cpu);
            cpu = NULL;
        }
    }
}

static void move_long_postincrement_to_data_register_odd_source_enters_vector_three(void) {
    static const uint8_t program[] = {0x20u, 0x18u}; /* MOVE.L (A0)+,D0 */
    memset(&memory, 0, sizeof(memory));
    create_cpu();
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      reset_with_program(program, sizeof(program)));
    set_vector(12u, UINT32_C(0x140)); /* vector 3 table byte offset */
    owned_cpu_state before;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      owned_cpu_capture_state(cpu, &before));
    before.address_registers[0] = UINT32_C(0x181);
    before.ssp = before.address_registers[7];
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      owned_cpu_restore_state(cpu, &before));
    const size_t reads_before = memory.reads;
    const size_t writes_before = memory.write_attempts;
    (void)owned_cpu_run(cpu, UINT64_C(50));
    owned_cpu_observation after;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
    TEST_ASSERT_EQUAL_UINT8(3u, after.last_exception_vector);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x140), after.pc);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x181), after.address_registers[0]);
    for (size_t i = reads_before; i < memory.reads && i < ROM_SIZE; ++i) {
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x181), memory.read_addresses[i]);
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x183), memory.read_addresses[i]);
    }
    for (size_t i = writes_before;
         i < memory.write_attempts && i < MAX_WRITES; ++i) {
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x181), memory.write_addresses[i]);
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x183), memory.write_addresses[i]);
    }
    owned_cpu_destroy(cpu);
    cpu = NULL;
}

static void move_long_postincrement_to_data_register_neighbors_stay_unsupported(void) {
    static const uint8_t neighbors[][2] = {
        {0x20u, 0x10u}, /* MOVE.L (A0),D0 */
    };
    for (size_t index = 0u;
         index < sizeof(neighbors) / sizeof(neighbors[0]); ++index)
        assert_unobserved_encoding_has_no_side_effect(neighbors[index], 2u);
}

/* Guest-observed encoding (05-11): CMPI.B #<data>,Dn. */
static void cmpi_byte_immediate_to_data_register_compares_in_8_cycles(void) {
    create_cpu();
    const uint8_t program[] = {
        0x0c, 0x00, 0x00, 0x10,  /* CMPI.B #$10,D0 */
        0x0c, 0x00, 0x00, 0x01,  /* CMPI.B #$01,D0 */
        0x0c, 0x03, 0x00, 0x01}; /* CMPI.B #$01,D3 */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.data_registers[0] = UINT32_C(0x12345610); /* upper bits are ignored */
    state.data_registers[3] = UINT32_C(0xffffff00);
    state.sr = UINT16_C(0x2710); /* X set beforehand */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    const size_t reads_before = memory.reads;
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(8));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(8u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(2u, memory.reads - reads_before);
    TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104), observation.pc);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x12345610), observation.data_registers[0]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2714), observation.sr); /* equal: Z; X kept */

    /* $10 - $01 = $0f: no flags. */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    result = owned_cpu_run(cpu, UINT64_C(8));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2710), observation.sr);

    /* $00 - $01 = $ff: N and C; X unchanged. */
    result = owned_cpu_run(cpu, UINT64_C(8));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2719), observation.sr);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0xffffff00), observation.data_registers[3]);

    /* $80 - $01 = $7f: signed overflow only (V), no borrow. */
    const uint8_t overflow[] = {0x0c, 0x01, 0x00, 0x01}; /* CMPI.B #$01,D1 */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(overflow, sizeof(overflow)));
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.data_registers[1] = UINT32_C(0x00000080);
    state.sr = UINT16_C(0x2700);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    result = owned_cpu_run(cpu, UINT64_C(8));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2702), observation.sr);
}

/* Unobserved size and EA neighbors of the admitted CMPI.B forms stay unsupported. */
static void cmpi_neighbors_stay_unsupported(void) {
    static const struct {
        uint8_t program[6];
        const char *name;
    } neighbors[] = {
        {{0x0c, 0x88, 0x00, 0x00, 0x00, 0x01}, "CMPI.L #imm,A0"},
        {{0x0c, 0x50, 0x00, 0x01}, "CMPI.W #imm,(A0)"},
        {{0x0c, 0x90, 0x00, 0x00, 0x00, 0x01}, "CMPI.L #imm,(A0)"},
        {{0x0c, 0x20, 0x00, 0x01}, "CMPI.B #imm,-(A0)"},
        {{0x0c, 0xb0, 0x00, 0x00, 0x00, 0x00}, "CMPI.L #imm,(d8,A0,D0.W)"},
        {{0x0c, 0x7b, 0x00, 0x01, 0x00, 0x00}, "CMPI.W #imm,(d8,PC,D0.W)"},
    };
    for (size_t index = 0u; index < sizeof(neighbors) / sizeof(neighbors[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          reset_with_program(neighbors[index].program, 6u));
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(32));
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason,
                                  neighbors[index].name);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* Guest-observed encoding (05-02): CMPI.B #<data>,(d8,An,Xn). */
static void cmpi_byte_immediate_to_indexed_memory_compares_register_and_index_variants(void) {
    static const uint8_t destinations[8] = {
        UINT8_C(0x10), UINT8_C(0x00), UINT8_C(0x7f), UINT8_C(0x80),
        UINT8_C(0x80), UINT8_C(0x01), UINT8_C(0x00), UINT8_C(0xff)};
    static const uint8_t immediates[8] = {
        UINT8_C(0x10), UINT8_C(0x01), UINT8_C(0xff), UINT8_C(0x01),
        UINT8_C(0x7f), UINT8_C(0x02), UINT8_C(0x00), UINT8_C(0x01)};
    for (unsigned test_case = 0u; test_case < 16u; ++test_case) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        const unsigned base_register = test_case & 7u;
        const unsigned index_is_address = test_case & 1u;
        const unsigned index_is_long = (test_case >> 1) & 1u;
        const unsigned index_register = index_is_address != 0u
            ? (base_register + 2u) & 7u : (test_case + 1u) & 7u;
        const int8_t displacement = (int8_t)((int)(test_case % 4u) * 2 - 3);
        const uint8_t destination = destinations[test_case % 8u];
        const uint8_t immediate = immediates[test_case % 8u];
        uint8_t program[6];
        size_t length = 0u;
        emit_word(program, &length,
                  (uint16_t)(UINT16_C(0x0c30) | base_register));
        emit_word(program, &length,
                  (uint16_t)(UINT16_C(0xa500) | immediate));
        uint32_t index_value;
        if (index_is_long != 0u)
            index_value = test_case % 4u == 1u
                ? UINT32_C(0xfffffff8)
                : UINT32_C(0x20) + (uint32_t)test_case * UINT32_C(2);
        else
            index_value = test_case % 4u == 0u
                ? UINT32_C(0xfffffffc)
                : UINT32_C(0x20) + (uint32_t)test_case * UINT32_C(2);
        emit_word(program, &length, (uint16_t)(
            (index_is_address != 0u ? UINT16_C(0x8000) : 0u) |
            (index_register << 12) |
            (index_is_long != 0u ? UINT16_C(0x0800) : 0u) |
            (uint8_t)displacement));
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, length));
        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
        for (unsigned reg = 0u; reg < 8u; ++reg) {
            before.data_registers[reg] = UINT32_C(0x55000000) + reg;
            before.address_registers[reg] = UINT32_C(0x40) + reg * UINT32_C(2);
        }
        const uint32_t base_value =
            UINT32_C(0x180) + (uint32_t)test_case * UINT32_C(2);
        before.address_registers[base_register] = base_value;
        if (index_is_address != 0u)
            before.address_registers[index_register] = index_value;
        else
            before.data_registers[index_register] = index_value;
        before.ssp = before.address_registers[7];
        before.sr = (test_case & 1u) != 0u
            ? UINT16_C(0x271f) : UINT16_C(0x2700);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));
        const uint32_t address = base_value + index_value +
            (uint32_t)(int32_t)displacement;
        TEST_ASSERT_EQUAL_UINT(1u, address & 1u);
        memory.rom[address] = destination;
        const size_t reads_before = memory.reads;
        const size_t byte_reads_before = memory.byte_reads;
        const size_t writes_before = memory.write_attempts;
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(18));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(18u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(3u, memory.reads - reads_before);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100),
                                memory.read_addresses[reads_before]);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102),
                                memory.read_addresses[reads_before + 1u]);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104),
                                memory.read_addresses[reads_before + 2u]);
        TEST_ASSERT_EQUAL_UINT(1u, memory.byte_reads - byte_reads_before);
        TEST_ASSERT_EQUAL_HEX32(address,
            memory.byte_read_addresses[byte_reads_before]);
        TEST_ASSERT_EQUAL_UINT(writes_before, memory.write_attempts);
        owned_cpu_state after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &after));
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x106), after.pc);
        TEST_ASSERT_EQUAL_HEX16(expected_compare_byte_flags(
            before.sr, destination, immediate), after.sr);
        for (unsigned reg = 0u; reg < 8u; ++reg) {
            TEST_ASSERT_EQUAL_HEX32(before.data_registers[reg],
                                    after.data_registers[reg]);
            TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg],
                                    after.address_registers[reg]);
        }
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* Guest-observed (05-02 task 2): CMPI.B #imm,(d16,An). The byte is compared
 * with immediate-minus-destination subtraction flags, without writing memory
 * or the base register. Byte accesses may use odd effective addresses. */
static void cmpi_byte_displacement_memory_compares_all_bases(void) {
    static const struct { uint8_t destination; uint8_t immediate; } cases[8] = {
        {UINT8_C(0x80), UINT8_C(0x01)}, {UINT8_C(0x00), UINT8_C(0x01)},
        {UINT8_C(0x7f), UINT8_C(0xff)}, {UINT8_C(0x44), UINT8_C(0x44)},
        {UINT8_C(0xff), UINT8_C(0x7f)}, {UINT8_C(0x01), UINT8_C(0x02)},
        {UINT8_C(0x80), UINT8_C(0x80)}, {UINT8_C(0x00), UINT8_C(0x00)},
    };
    for (unsigned reg = 0u; reg < 8u; ++reg) {
        setUp();
        create_cpu();
        const int16_t displacement = (reg & 1u) == 0u ? INT16_C(32) : INT16_C(-32);
        const uint32_t address = UINT32_C(0x0181) + reg * 4u;
        const uint32_t base = displacement > 0
            ? address - (uint32_t)displacement : address + (uint32_t)(-displacement);
        uint8_t program[6];
        size_t length = 0u;
        emit_word(program, &length, (uint16_t)(UINT16_C(0x0c28) | (uint16_t)reg));
        emit_word(program, &length, (uint16_t)(UINT16_C(0xa500) | cases[reg].immediate));
        emit_word(program, &length, (uint16_t)displacement);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, length));
        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
        for (unsigned i = 0u; i < 8u; ++i) {
            before.data_registers[i] = UINT32_C(0x55000000) + i;
            before.address_registers[i] = UINT32_C(0x80) + i * UINT32_C(2);
        }
        before.address_registers[reg] = base;
        before.ssp = before.address_registers[7];
        before.sr = (reg & 1u) != 0u ? UINT16_C(0x271f) : UINT16_C(0x2700);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));
        TEST_ASSERT_EQUAL_UINT(1u, address & 1u);
        memory.rom[address] = cases[reg].destination;
        const size_t reads_before = memory.reads;
        const size_t byte_reads_before = memory.byte_reads;
        const size_t writes_before = memory.write_attempts;
        const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(16));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(16u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(3u, memory.reads - reads_before);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100), memory.read_addresses[reads_before]);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102), memory.read_addresses[reads_before + 1u]);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104), memory.read_addresses[reads_before + 2u]);
        TEST_ASSERT_EQUAL_UINT(1u, memory.byte_reads - byte_reads_before);
        TEST_ASSERT_EQUAL_HEX32(address, memory.byte_read_addresses[byte_reads_before]);
        TEST_ASSERT_EQUAL_UINT(writes_before, memory.write_attempts);
        TEST_ASSERT_EQUAL_HEX8(cases[reg].destination, memory.rom[address]);
        owned_cpu_state after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &after));
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x106), after.pc);
        TEST_ASSERT_EQUAL_HEX16(expected_compare_byte_flags(
            before.sr, cases[reg].destination, cases[reg].immediate), after.sr);
        for (unsigned i = 0u; i < 8u; ++i) {
            TEST_ASSERT_EQUAL_HEX32(before.data_registers[i], after.data_registers[i]);
            TEST_ASSERT_EQUAL_HEX32(before.address_registers[i], after.address_registers[i]);
        }
        TEST_ASSERT_EQUAL_HEX32(before.ssp, after.ssp);
        tearDown();
    }
}

/* Guest-observed: CMPI.B #imm,(An). MC68000 byte reads permit odd addresses;
 * this read-only compare leaves both the address register and operand intact. */
static void cmpi_byte_address_indirect_compares_all_bases_in_12_cycles(void) {
    static const struct { uint8_t destination; uint8_t immediate; } cases[8] = {
        {UINT8_C(0x80), UINT8_C(0x01)}, {UINT8_C(0x00), UINT8_C(0x01)},
        {UINT8_C(0x7f), UINT8_C(0xff)}, {UINT8_C(0x44), UINT8_C(0x44)},
        {UINT8_C(0xff), UINT8_C(0x7f)}, {UINT8_C(0x01), UINT8_C(0x02)},
        {UINT8_C(0x80), UINT8_C(0x80)}, {UINT8_C(0x00), UINT8_C(0x00)},
    };
    for (unsigned reg = 0u; reg < 8u; ++reg) {
        setUp();
        create_cpu();
        uint8_t program[4];
        size_t length = 0u;
        emit_word(program, &length, (uint16_t)(UINT16_C(0x0c10) | reg));
        emit_word(program, &length, (uint16_t)(UINT16_C(0xb600) | cases[reg].immediate));
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, length));
        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
        for (unsigned i = 0u; i < 8u; ++i) {
            before.data_registers[i] = UINT32_C(0x55000000) + i;
            before.address_registers[i] = UINT32_C(0x80) + i * UINT32_C(2);
        }
        const uint32_t address = UINT32_C(0x0181); /* byte access may be odd */
        before.address_registers[reg] = address;
        before.ssp = before.address_registers[7];
        before.sr = (reg & 1u) != 0u ? UINT16_C(0x271f) : UINT16_C(0x2700);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));
        memory.rom[address] = cases[reg].destination;
        const size_t reads_before = memory.reads;
        const size_t byte_reads_before = memory.byte_reads;
        const size_t writes_before = memory.write_attempts;
        const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(12));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(12u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(2u, memory.reads - reads_before);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100), memory.read_addresses[reads_before]);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102), memory.read_addresses[reads_before + 1u]);
        TEST_ASSERT_EQUAL_UINT(1u, memory.byte_reads - byte_reads_before);
        TEST_ASSERT_EQUAL_HEX32(address, memory.byte_read_addresses[byte_reads_before]);
        TEST_ASSERT_EQUAL_UINT(writes_before, memory.write_attempts);
        TEST_ASSERT_EQUAL_HEX8(cases[reg].destination, memory.rom[address]);
        owned_cpu_state after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &after));
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104), after.pc);
        TEST_ASSERT_EQUAL_HEX16(expected_compare_byte_flags(
            before.sr, cases[reg].destination, cases[reg].immediate), after.sr);
        for (unsigned i = 0u; i < 8u; ++i) {
            TEST_ASSERT_EQUAL_HEX32(before.data_registers[i], after.data_registers[i]);
            TEST_ASSERT_EQUAL_HEX32(before.address_registers[i], after.address_registers[i]);
        }
        TEST_ASSERT_EQUAL_HEX32(before.ssp, after.ssp);
        tearDown();
    }
}

/* A failed immediate fetch must not reach the later operand-read callback. */
static void cmpi_byte_address_indirect_extension_fault_precedes_operand_read(void) {
    setUp();
    create_cpu();
    const uint8_t program[] = {0x0c, 0x10, 0xa5, 0x5a};
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    const size_t reads_before = memory.reads;
    memory.fail_read_on = reads_before + 2u; /* the immediate extension */
    const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(12));
    TEST_ASSERT_EQUAL(OWNED_CPU_HOST_FAULT, result.reason);
    TEST_ASSERT_EQUAL_UINT64(0u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(2u, memory.reads - reads_before);
    TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
    TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
    tearDown();
}

static void cmpi_byte_displacement_memory_neighbors_stay_unsupported(void) {
    static const uint16_t opcodes[] = {
        UINT16_C(0x0c20), /* CMPI.B #imm,-(A0) */
        UINT16_C(0x0c68), /* CMPI.W #imm,(d16,A0) */
    };
    for (size_t i = 0u; i < sizeof(opcodes) / sizeof(opcodes[0]); ++i) {
        setUp();
        create_cpu();
        uint8_t program[6];
        size_t length = 0u;
        emit_word(program, &length, opcodes[i]);
        emit_word(program, &length, UINT16_C(0x0001));
        emit_word(program, &length, UINT16_C(0x0010));
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, length));
        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
        const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(32));
        TEST_ASSERT_EQUAL(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason);
        TEST_ASSERT_EQUAL_UINT64(0u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(0u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        owned_cpu_state after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &after));
        TEST_ASSERT_EQUAL_HEX16(before.sr, after.sr);
        for (unsigned reg = 0u; reg < 8u; ++reg)
            TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg], after.address_registers[reg]);
        tearDown();
    }
}

static void cmpi_byte_indexed_rejects_scaled_and_unobserved_neighbors(void) {
    static const uint8_t neighbors[][6] = {
        {0x0cu, 0xb0u, 0x00u, 0x00u, 0x00u, 0x00u}, /* CMPI.L An-indexed */
        {0x0cu, 0x3bu, 0x00u, 0x00u, 0x00u, 0x00u}, /* CMPI.B PC-indexed */
        {0x0cu, 0x7bu, 0x00u, 0x00u, 0x00u, 0x00u}, /* CMPI.W PC-indexed */
    };
    for (size_t index = 0u;
         index < sizeof(neighbors) / sizeof(neighbors[0]); ++index)
        assert_unobserved_encoding_has_no_side_effect(neighbors[index], 6u);
}

static void cmpi_byte_indexed_rejects_scaled_and_full_extensions_without_operand_read(void) {
    static const uint16_t invalid_extensions[] = {
        UINT16_C(0x0100), UINT16_C(0x0400)};
    for (size_t index = 0u;
         index < sizeof(invalid_extensions) / sizeof(invalid_extensions[0]);
         ++index) {
        uint8_t program[] = {
            0x0cu, 0x30u, 0xa5u, 0x5au,
            (uint8_t)(invalid_extensions[index] >> 8),
            (uint8_t)invalid_extensions[index]};
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          reset_with_program(program, sizeof(program)));
        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
        before.address_registers[0] = UINT32_C(0x180);
        before.ssp = before.address_registers[7];
        before.sr = UINT16_C(0x271f);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));
        const size_t reads_before = memory.reads;
        const size_t byte_reads_before = memory.byte_reads;
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(18));
        TEST_ASSERT_EQUAL(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason);
        TEST_ASSERT_EQUAL_UINT64(0u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(0u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(reads_before + 3u, memory.reads);
        TEST_ASSERT_EQUAL_UINT(byte_reads_before, memory.byte_reads);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        owned_cpu_state after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &after));
        TEST_ASSERT_EQUAL_HEX32(before.pc, after.pc);
        TEST_ASSERT_EQUAL_HEX16(before.sr, after.sr);
        TEST_ASSERT_EQUAL_HEX32(before.address_registers[0],
                                after.address_registers[0]);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* Guest-observed CMPI.L #<data>,Dn. PRM §4 CMPI, pp. 4-79 to 4-80,
 * specifies destination minus immediate, N/Z/V/C from the long result, X
 * unchanged, and no destination write. The MC68000 UM Rev. 9.1 Chapter 8
 * Table 8-5 p. 8-5 gives 14(3/0): opcode and two immediate-word reads, no
 * writes. This uses the MC68000 table, not the MC68010 Chapter 9 timing. */
static void cmpi_long_immediate_to_data_register_compares_all_registers_in_14_cycles(void) {
    static const struct {
        uint32_t destination;
        uint32_t immediate;
        uint16_t initial_sr;
    } cases[8] = {
        {UINT32_C(0x00000000), UINT32_C(0x00000000), UINT16_C(0x271f)},
        {UINT32_C(0x7fffffff), UINT32_C(0xffffffff), UINT16_C(0x2710)},
        {UINT32_C(0x80000000), UINT32_C(0x00000001), UINT16_C(0x2704)},
        {UINT32_C(0x00000000), UINT32_C(0x00000001), UINT16_C(0x2700)},
        {UINT32_C(0x12345678), UINT32_C(0x12345678), UINT16_C(0x2710)},
        {UINT32_C(0xffffffff), UINT32_C(0x7fffffff), UINT16_C(0x270f)},
        {UINT32_C(0x00000001), UINT32_C(0xffffffff), UINT16_C(0x2710)},
        {UINT32_C(0x80000001), UINT32_C(0x80000000), UINT16_C(0x2700)},
    };
    for (unsigned reg = 0u; reg < 8u; ++reg) {
        setUp();
        create_cpu();
        const uint8_t program[] = {
            0x0cu, (uint8_t)(0x80u | reg),
            (uint8_t)(cases[reg].immediate >> 24),
            (uint8_t)(cases[reg].immediate >> 16),
            (uint8_t)(cases[reg].immediate >> 8),
            (uint8_t)cases[reg].immediate};
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          reset_with_program(program, sizeof(program)));
        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_capture_state(cpu, &before));
        for (unsigned i = 0u; i < 8u; ++i)
            before.data_registers[i] = UINT32_C(0xa55a0000) | i;
        before.data_registers[reg] = cases[reg].destination;
        before.sr = cases[reg].initial_sr;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_restore_state(cpu, &before));

        const size_t reads_before = memory.reads;
        const owned_cpu_run_result result =
            owned_cpu_run(cpu, UINT64_C(14));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(14u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(reads_before + 3u, memory.reads);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100),
                                memory.read_addresses[reads_before]);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102),
                                memory.read_addresses[reads_before + 1u]);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104),
                                memory.read_addresses[reads_before + 2u]);
        TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);

        owned_cpu_observation after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_observe(cpu, &after));
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x106), after.pc);
        TEST_ASSERT_EQUAL_HEX16(
            expected_compare_long_flags(before.sr, cases[reg].destination,
                                        cases[reg].immediate),
            after.sr);
        for (unsigned i = 0u; i < 8u; ++i)
            TEST_ASSERT_EQUAL_HEX32(before.data_registers[i],
                                    after.data_registers[i]);
        for (unsigned i = 0u; i < 8u; ++i)
            TEST_ASSERT_EQUAL_HEX32(before.address_registers[i],
                                    after.address_registers[i]);
        tearDown();
    }
}

/* Guest-observed encoding (05-02): CMPI.W #<data>,Dn. */
static void cmpi_word_immediate_to_data_register_compares_all_registers(void) {
    static const struct { uint16_t destination; uint16_t immediate; uint16_t sr; } cases[8] = {
        {UINT16_C(0x0000), UINT16_C(0x0000), UINT16_C(0x271f)},
        {UINT16_C(0x7fff), UINT16_C(0xffff), UINT16_C(0x2710)},
        {UINT16_C(0x8000), UINT16_C(0x0001), UINT16_C(0x2700)},
        {UINT16_C(0x0000), UINT16_C(0x0001), UINT16_C(0x2710)},
        {UINT16_C(0xffff), UINT16_C(0x7fff), UINT16_C(0x270f)},
        {UINT16_C(0x1234), UINT16_C(0x1234), UINT16_C(0x2704)},
        {UINT16_C(0xfffe), UINT16_C(0xffff), UINT16_C(0x2710)},
        {UINT16_C(0x0001), UINT16_C(0xffff), UINT16_C(0x2700)},
    };
    for (unsigned reg = 0u; reg < 8u; ++reg) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        const uint8_t program[] = {
            0x0cu, (uint8_t)(0x40u | reg),
            (uint8_t)(cases[reg].immediate >> 8),
            (uint8_t)cases[reg].immediate};
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          reset_with_program(program, sizeof(program)));
        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_capture_state(cpu, &before));
        for (unsigned i = 0u; i < 8u; ++i)
            before.data_registers[i] = UINT32_C(0xa55a0000) |
                                       (uint32_t)(UINT16_C(0x1100) + i);
        before.data_registers[reg] = UINT32_C(0x5aa50000) |
                                     cases[reg].destination;
        before.sr = cases[reg].sr;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_restore_state(cpu, &before));
        const size_t reads_before = memory.reads;
        owned_cpu_run_result result =
            owned_cpu_run(cpu, UINT64_C(8));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(8u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(2u, memory.reads - reads_before);
        TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        owned_cpu_observation after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_observe(cpu, &after));
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104), after.pc);
        TEST_ASSERT_EQUAL_HEX16(expected_compare_word_flags(
            before.sr, cases[reg].destination, cases[reg].immediate), after.sr);
        for (unsigned i = 0u; i < 8u; ++i)
            TEST_ASSERT_EQUAL_HEX32(before.data_registers[i],
                                    after.data_registers[i]);
        for (unsigned i = 0u; i < 8u; ++i)
            TEST_ASSERT_EQUAL_HEX32(before.address_registers[i],
                                    after.address_registers[i]);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* Guest-observed continuation form: CMPI.W #imm,(An)+. The compare reads
 * before postincrement, never writes the operand, and increments A7 through
 * the active stack-bank path. */
static void cmpi_word_postincrement_compares_flags_and_advances_all_bases(void) {
    static const struct {
        uint16_t destination;
        uint16_t immediate;
        uint16_t sr;
    } cases[] = {
        {UINT16_C(0x0000), UINT16_C(0x0000), UINT16_C(0x271f)},
        {UINT16_C(0x7fff), UINT16_C(0xffff), UINT16_C(0x2710)},
        {UINT16_C(0x8000), UINT16_C(0x0001), UINT16_C(0x2700)},
        {UINT16_C(0x0000), UINT16_C(0x0001), UINT16_C(0x270f)},
    };

    for (unsigned reg = 0u; reg < 8u; ++reg) {
        for (size_t case_index = 0u;
             case_index < sizeof(cases) / sizeof(cases[0]); ++case_index) {
            memset(&memory, 0, sizeof(memory));
            create_cpu();
            const uint8_t program[] = {
                0x0cu, (uint8_t)(0x58u | reg),
                (uint8_t)(cases[case_index].immediate >> 8),
                (uint8_t)cases[case_index].immediate};
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              reset_with_program(program, sizeof(program)));

            owned_cpu_state before;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_capture_state(cpu, &before));
            for (unsigned address_register = 0u;
                 address_register < 8u; ++address_register) {
                before.address_registers[address_register] =
                    UINT32_C(0x0180) + (uint32_t)address_register * 4u;
                before.data_registers[address_register] =
                    UINT32_C(0xa5000000) + address_register;
            }
            before.ssp = before.address_registers[7];
            before.sr = cases[case_index].sr;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_restore_state(cpu, &before));

            const uint32_t address = before.address_registers[reg];
            memory.rom[address] =
                (uint8_t)(cases[case_index].destination >> 8);
            memory.rom[address + 1u] =
                (uint8_t)cases[case_index].destination;
            const size_t reads_before = memory.reads;
            const size_t writes_before = memory.write_attempts;
            const owned_cpu_run_result result =
                owned_cpu_run(cpu, UINT64_C(12));
            TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
            TEST_ASSERT_EQUAL_UINT64(12u, result.elapsed_cycles);
            TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
            TEST_ASSERT_EQUAL_UINT(reads_before + 3u, memory.reads);
            TEST_ASSERT_EQUAL_UINT(writes_before, memory.write_attempts);
            TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100),
                                    memory.read_addresses[reads_before]);
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102),
                                    memory.read_addresses[reads_before + 1u]);
            TEST_ASSERT_EQUAL_HEX32(address,
                                    memory.read_addresses[reads_before + 2u]);

            owned_cpu_state after;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_capture_state(cpu, &after));
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104), after.pc);
            TEST_ASSERT_EQUAL_HEX16(expected_compare_word_flags(
                before.sr, cases[case_index].destination,
                cases[case_index].immediate), after.sr);
            for (unsigned address_register = 0u;
                 address_register < 8u; ++address_register) {
                const uint32_t expected =
                    before.address_registers[address_register] +
                    (address_register == reg ? UINT32_C(2) : UINT32_C(0));
                TEST_ASSERT_EQUAL_HEX32(expected,
                    after.address_registers[address_register]);
                TEST_ASSERT_EQUAL_HEX32(before.data_registers[address_register],
                    after.data_registers[address_register]);
            }
            TEST_ASSERT_EQUAL_HEX32(before.ssp + (reg == 7u ? 2u : 0u),
                                    after.ssp);
            TEST_ASSERT_EQUAL_HEX16(cases[case_index].destination,
                (uint16_t)(((uint16_t)memory.rom[address] << 8) |
                           memory.rom[address + 1u]));
            owned_cpu_destroy(cpu);
            cpu = NULL;
        }
    }
}

static void cmpi_word_postincrement_odd_address_traps_before_read_or_increment(void) {
    static const uint8_t program[] = {
        0x0cu, 0x58u, 0x12u, 0x34u}; /* CMPI.W #$1234,(A0)+ */
    memset(&memory, 0, sizeof(memory));
    create_cpu();
    set_vector(12u, UINT32_C(0x140)); /* vector 3 table byte offset */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      reset_with_program(program, sizeof(program)));
    owned_cpu_state before;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
    before.address_registers[0] = UINT32_C(0x0181);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));

    const size_t reads_before = memory.reads;
    const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(50));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    owned_cpu_observation after;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
    TEST_ASSERT_EQUAL_UINT8(3u, after.last_exception_vector);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x140), after.pc);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x0181), after.address_registers[0]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100),
                            memory.read_addresses[reads_before]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102),
                            memory.read_addresses[reads_before + 1u]);
    for (size_t read = reads_before; read < memory.reads; ++read) {
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x0181), memory.read_addresses[read]);
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x0180), memory.read_addresses[read]);
    }
    owned_cpu_destroy(cpu);
    cpu = NULL;
}

static void cmpi_word_postincrement_neighbors_stay_unsupported(void) {
    static const struct {
        uint8_t program[4];
        const char *name;
    } neighbors[] = {
        {{0x0cu, 0x18u, 0x00u, 0x01u}, "CMPI.B #imm,(An)+"},
        {{0x0cu, 0x98u, 0x00u, 0x00u}, "CMPI.L #imm,(An)+"},
        {{0x0cu, 0x50u, 0x00u, 0x01u}, "CMPI.W #imm,(An)"},
        {{0x0cu, 0x60u, 0x00u, 0x01u}, "CMPI.W #imm,-(An)"},
    };
    for (size_t index = 0u;
         index < sizeof(neighbors) / sizeof(neighbors[0]); ++index) {
        assert_unobserved_encoding_has_no_side_effect(neighbors[index].program,
                                                       sizeof(neighbors[index].program));
    }
}

/* Guest-observed encoding (05-02): CMPI.W #<data>,(d8,An,Xn). */
static void cmpi_word_immediate_to_indexed_memory_compares_register_and_index_variants(void) {
    static const uint16_t destinations[8] = {
        UINT16_C(0x0000), UINT16_C(0x7fff), UINT16_C(0x8000), UINT16_C(0xffff),
        UINT16_C(0x0001), UINT16_C(0xfffe), UINT16_C(0x1234), UINT16_C(0x8001)};
    static const uint16_t immediates[8] = {
        UINT16_C(0x0000), UINT16_C(0xffff), UINT16_C(0x0001), UINT16_C(0x7fff),
        UINT16_C(0xffff), UINT16_C(0x0001), UINT16_C(0x1234), UINT16_C(0x7fff)};
    for (unsigned test_case = 0u; test_case < 16u; ++test_case) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        const unsigned base_register = test_case & 7u;
        const unsigned index_is_address = test_case & 1u;
        const unsigned index_is_long = (test_case >> 1) & 1u;
        const unsigned index_register = index_is_address != 0u
            ? (base_register + 2u) & 7u : (test_case + 1u) & 7u;
        const int8_t displacement = (int8_t)((int)(test_case % 4u) * 2 - 4);
        const uint16_t destination = destinations[test_case % 8u];
        const uint16_t immediate = immediates[test_case % 8u];
        uint8_t program[6];
        size_t length = 0u;
        emit_word(program, &length,
                  (uint16_t)(UINT16_C(0x0c70) | base_register));
        emit_word(program, &length, immediate);
        uint32_t index_value;
        if (index_is_long != 0u) {
            index_value = test_case % 4u == 1u
                ? UINT32_C(0xfffffff8)
                : UINT32_C(0x20) + (uint32_t)test_case * UINT32_C(2);
        } else {
            index_value = test_case % 4u == 0u
                ? UINT32_C(0xfffffffc)
                : UINT32_C(0x20) + (uint32_t)test_case * UINT32_C(2);
        }
        emit_word(program, &length, (uint16_t)(
            (index_is_address != 0u ? UINT16_C(0x8000) : 0u) |
            (index_register << 12) |
            (index_is_long != 0u ? UINT16_C(0x0800) : 0u) |
            (uint8_t)displacement));
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, length));
        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
        for (unsigned reg = 0u; reg < 8u; ++reg) {
            before.data_registers[reg] = UINT32_C(0x55000000) + reg;
            before.address_registers[reg] = UINT32_C(0x40) + reg * UINT32_C(2);
        }
        const uint32_t base_value =
            UINT32_C(0x80) + (uint32_t)test_case * UINT32_C(2);
        before.address_registers[base_register] = base_value;
        if (index_is_address != 0u)
            before.address_registers[index_register] = index_value;
        else
            before.data_registers[index_register] = index_value;
        before.ssp = before.address_registers[7];
        before.sr = (test_case & 1u) != 0u
            ? UINT16_C(0x271f) : UINT16_C(0x2700);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));
        const uint32_t operand_address = base_value + index_value +
            (uint32_t)(int32_t)displacement;
        memory.rom[operand_address] = (uint8_t)(destination >> 8);
        memory.rom[operand_address + 1u] = (uint8_t)destination;
        const size_t reads_before = memory.reads;
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(18));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(18u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(4u, memory.reads - reads_before);
        TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100),
                                memory.read_addresses[reads_before]);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102),
                                memory.read_addresses[reads_before + 1u]);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104),
                                memory.read_addresses[reads_before + 2u]);
        TEST_ASSERT_EQUAL_HEX32(operand_address,
                                memory.read_addresses[reads_before + 3u]);
        owned_cpu_state after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &after));
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x106), after.pc);
        TEST_ASSERT_EQUAL_HEX16(expected_compare_word_flags(
            before.sr, destination, immediate), after.sr);
        for (unsigned reg = 0u; reg < 8u; ++reg) {
            TEST_ASSERT_EQUAL_HEX32(before.data_registers[reg],
                                    after.data_registers[reg]);
            TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg],
                                    after.address_registers[reg]);
        }
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* Source-supported continuation form: CMPI.L #imm,(d16,An). */
static void cmpi_long_immediate_to_displacement_memory_compares_all_bases_in_24_cycles(void) {
    static const uint32_t destinations[] = {
        UINT32_C(0x12345678), UINT32_C(0x80000000),
        UINT32_C(0x00000000), UINT32_C(0x7fffffff)};
    static const uint32_t immediates[] = {
        UINT32_C(0x12345678), UINT32_C(0x00000001),
        UINT32_C(0x00000001), UINT32_C(0xffffffff)};
    static const uint16_t displacements[] = {
        UINT16_C(0xfff8), UINT16_C(0x0004),
        UINT16_C(0xfffe), UINT16_C(0x0008)};
    static const uint16_t initial_status[] = {
        UINT16_C(0x2710), UINT16_C(0x271f),
        UINT16_C(0x2705), UINT16_C(0x2712)};

    for (unsigned test_case = 0u; test_case < 16u; ++test_case) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        const unsigned base_register = test_case & 7u;
        const unsigned value_case = test_case & 3u;
        uint8_t program[8];
        size_t length = 0u;
        emit_word(program, &length,
                  (uint16_t)(UINT16_C(0x0ca8) | base_register));
        emit_word(program, &length,
                  (uint16_t)(immediates[value_case] >> 16));
        emit_word(program, &length, (uint16_t)immediates[value_case]);
        emit_word(program, &length, displacements[value_case]);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, length));

        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
        for (unsigned reg = 0u; reg < 8u; ++reg) {
            before.data_registers[reg] = UINT32_C(0xa5000000) | reg;
            before.address_registers[reg] =
                UINT32_C(0x0160) + (uint32_t)reg * UINT32_C(2);
        }
        const uint32_t base = UINT32_C(0x0180) + (uint32_t)base_register * 2u;
        before.address_registers[base_register] = base;
        before.ssp = before.address_registers[7];
        before.sr = initial_status[value_case];
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));

        const uint32_t address = base + expected_sign_extend_word(
            displacements[value_case]);
        memory.rom[address] = (uint8_t)(destinations[value_case] >> 24);
        memory.rom[address + 1u] = (uint8_t)(destinations[value_case] >> 16);
        memory.rom[address + 2u] = (uint8_t)(destinations[value_case] >> 8);
        memory.rom[address + 3u] = (uint8_t)destinations[value_case];
        const size_t reads_before = memory.reads;
        const size_t byte_reads_before = memory.byte_reads;
        const size_t writes_before = memory.write_attempts;
        const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(24));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(24u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(reads_before + 6u, memory.reads);
        TEST_ASSERT_EQUAL_UINT(byte_reads_before, memory.byte_reads);
        TEST_ASSERT_EQUAL_UINT(writes_before, memory.write_attempts);
        const uint32_t expected_reads[] = {
            UINT32_C(0x100), UINT32_C(0x102), UINT32_C(0x104),
            UINT32_C(0x106), address, address + UINT32_C(2)};
        for (size_t read = 0u; read < sizeof(expected_reads) / sizeof(expected_reads[0]);
             ++read) {
            TEST_ASSERT_EQUAL_HEX32(expected_reads[read],
                                    memory.read_addresses[reads_before + read]);
        }

        owned_cpu_observation after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x108), after.pc);
        TEST_ASSERT_EQUAL_HEX16(expected_compare_long_flags(
            before.sr, destinations[value_case], immediates[value_case]), after.sr);
        TEST_ASSERT_EQUAL_HEX32(destinations[value_case],
            ((uint32_t)memory.rom[address] << 24) |
            ((uint32_t)memory.rom[address + 1u] << 16) |
            ((uint32_t)memory.rom[address + 2u] << 8) |
            (uint32_t)memory.rom[address + 3u]);
        for (unsigned reg = 0u; reg < 8u; ++reg) {
            TEST_ASSERT_EQUAL_HEX32(before.data_registers[reg],
                                    after.data_registers[reg]);
            TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg],
                                    after.address_registers[reg]);
        }
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

static void cmpi_long_displacement_odd_address_takes_vector_three_before_operand_read(void) {
    uint8_t program[8];
    size_t length = 0u;
    emit_word(program, &length, UINT16_C(0x0ca8));
    emit_word(program, &length, UINT16_C(0x1234));
    emit_word(program, &length, UINT16_C(0x5678));
    emit_word(program, &length, UINT16_C(0x0000));
    memset(&memory, 0, sizeof(memory));
    create_cpu();
    set_vector(12u, UINT32_C(0x140));
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, length));
    owned_cpu_state before;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
    before.address_registers[0] = UINT32_C(0x0181);
    before.ssp = before.address_registers[7];
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));
    const size_t reads_before = memory.reads;
    const size_t writes_before = memory.write_attempts;
    const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(50));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    owned_cpu_observation after;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
    TEST_ASSERT_EQUAL_UINT8(3u, after.last_exception_vector);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x140), after.pc);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x0181), after.address_registers[0]);
    TEST_ASSERT_EQUAL_UINT(reads_before + 4u + 2u, memory.reads);
    for (size_t read = reads_before; read < memory.reads; ++read) {
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x0181), memory.read_addresses[read]);
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x0180), memory.read_addresses[read]);
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x0182), memory.read_addresses[read]);
    }
    TEST_ASSERT_EQUAL_UINT(writes_before + 7u, memory.write_attempts);
    for (size_t write = writes_before; write < memory.write_attempts; ++write) {
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x0181), memory.write_addresses[write]);
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x0183), memory.write_addresses[write]);
    }
    owned_cpu_destroy(cpu);
    cpu = NULL;
}

static void cmpi_long_displacement_rejects_unobserved_neighbors(void) {
    static const struct {
        uint8_t program[8];
        const char *name;
    } neighbors[] = {
        {{0x0c, 0xa0, 0x00, 0x00, 0x00, 0x01, 0x00, 0x00}, "CMPI.L #imm,(An)+"},
        {{0x0c, 0xb0, 0x00, 0x00, 0x00, 0x01, 0x00, 0x00}, "CMPI.L #imm,indexed"},
        {{0x0c, 0x68, 0x00, 0x01, 0x00, 0x00, 0x00, 0x00}, "CMPI.W #imm,(d16,An)"},
    };
    for (size_t index = 0u; index < sizeof(neighbors) / sizeof(neighbors[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          reset_with_program(neighbors[index].program,
                                             sizeof(neighbors[index].program)));
        const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(32));
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason,
                                  neighbors[index].name);
        TEST_ASSERT_EQUAL_UINT64(0u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(0u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

static void cmpi_word_immediate_to_indexed_memory_odd_address_takes_vector_three_before_operand_read(void) {
    static const uint8_t program[] = {
        0x0cu, 0x70u, 0x12u, 0x34u, 0x00u, 0x01u};
    memset(&memory, 0, sizeof(memory));
    create_cpu();
    set_vector(12u, UINT32_C(0x140));
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_state before;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
    before.address_registers[0] = UINT32_C(0x180);
    before.ssp = before.address_registers[7];
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));
    const size_t reads_before = memory.reads;
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(50));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(50u, result.elapsed_cycles);
    owned_cpu_observation after;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
    TEST_ASSERT_EQUAL_UINT8(3u, after.last_exception_vector);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x140), after.pc);
    for (size_t i = reads_before; i < memory.reads && i < ROM_SIZE; ++i)
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x181), memory.read_addresses[i]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x180), after.address_registers[0]);
    TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
    owned_cpu_destroy(cpu);
    cpu = NULL;
}

static void cmpi_word_indexed_rejects_scaled_or_full_extension_without_operand_read(void) {
    static const uint16_t invalid_extensions[] = {
        UINT16_C(0x0100), UINT16_C(0x0400)};
    for (size_t index = 0u;
         index < sizeof(invalid_extensions) / sizeof(invalid_extensions[0]);
         ++index) {
        uint8_t program[] = {
            0x0cu, 0x70u, 0x12u, 0x34u,
            (uint8_t)(invalid_extensions[index] >> 8),
            (uint8_t)invalid_extensions[index]};
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          reset_with_program(program, sizeof(program)));
        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
        before.address_registers[0] = UINT32_C(0x180);
        before.ssp = before.address_registers[7];
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));
        const size_t reads_before = memory.reads;
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(18));
        TEST_ASSERT_EQUAL(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason);
        TEST_ASSERT_EQUAL_UINT64(0u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(0u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(reads_before + 3u, memory.reads);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        owned_cpu_state after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &after));
        TEST_ASSERT_EQUAL_HEX32(before.pc, after.pc);
        TEST_ASSERT_EQUAL_HEX16(before.sr, after.sr);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x180), after.address_registers[0]);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* Guest-observed encoding (05-11): LSL.W #<count>,Dn. */
static void lsl_word_immediate_count_shifts_in_6_plus_2n_cycles(void) {
    create_cpu();
    const uint8_t program[] = {
        0xe5, 0x48,  /* LSL.W #2,D0 */
        0xe1, 0x49,  /* LSL.W #8,D1: count field 0 means 8 */
        0xe3, 0x4a}; /* LSL.W #1,D2 */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.data_registers[0] = UINT32_C(0x1234c001);
    state.data_registers[1] = UINT32_C(0xabcd00ff);
    state.data_registers[2] = UINT32_C(0x55558000);
    state.sr = UINT16_C(0x2700);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    const size_t reads_before = memory.reads;
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(10));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(10u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(1u, memory.reads - reads_before);
    TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x12340004), observation.data_registers[0]);
    /* Carry and extend receive the last bit shifted out; N, Z and V are clear. */
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2711), observation.sr);

    result = owned_cpu_run(cpu, UINT64_C(22));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(22u, result.elapsed_cycles); /* 6 + 2 * 8 */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0xabcdff00), observation.data_registers[1]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2708), observation.sr); /* N set; X and C clear */

    result = owned_cpu_run(cpu, UINT64_C(8));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(8u, result.elapsed_cycles); /* 6 + 2 * 1 */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x55550000), observation.data_registers[2]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2715), observation.sr); /* Z set; X and C set */
}

/* Unobserved neighbors of LSL.W #n,Dn must stay unsupported. */
static void lsl_neighbors_stay_unsupported(void) {
    static const struct {
        uint8_t program[2];
        const char *name;
    } neighbors[] = {
        {{0xe5, 0x88}, "LSL.L #2,D0"},
        {{0xe1, 0x68}, "LSL.W D0,D0"},
        {{0xe5, 0x40}, "ASL.W #2,D0"},
        {{0xe3, 0xd0}, "LSL.W (A0)"},
        {{0xe5, 0x58}, "ROL.W #2,D0"},
    };
    for (size_t index = 0u; index < sizeof(neighbors) / sizeof(neighbors[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(neighbors[index].program, 2u));
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(32));
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason,
                                  neighbors[index].name);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* Guest-observed LSL.B #<1..8>,Dn. The low byte shifts left with zero fill;
 * Dn[31:8] is preserved; X and C receive the last bit shifted out; N/Z come
 * from the byte result and V clears. The count field zero means eight. The
 * table cases cover all Dn, each count, N, Z, carry/extend, and preserved
 * upper bits. PRM section 4 LSL, pp. 4-113 to 4-115; UM Rev. 9.1 Table 8-7,
 * printed p. 8-6, register shift timing 6+2n(1/0). */
static void lsl_byte_immediate_count_shifts_in_6_plus_2n_cycles(void) {
    static const uint8_t input_bytes[8] = {
        0x40, 0x21, 0x10, 0x09, 0x05, 0x03, 0x03, 0x01};
    static const uint8_t expected_bytes[8] = {
        0x80, 0x84, 0x80, 0x90, 0xa0, 0xc0, 0x80, 0x00};
    static const uint16_t expected_sr[8] = {
        0x2708, 0x2708, 0x2708, 0x2708, 0x2708, 0x2708, 0x2719, 0x2715};
    uint8_t program[16];
    for (unsigned reg = 0u; reg < 8u; ++reg) {
        const unsigned count_field = (reg + 1u) & 7u;
        const uint16_t opcode = (uint16_t)(UINT16_C(0xe108) |
            (uint16_t)(count_field << 9) | (uint16_t)reg);
        program[reg * 2u] = (uint8_t)(opcode >> 8);
        program[reg * 2u + 1u] = (uint8_t)opcode;
    }
    create_cpu();
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    for (unsigned reg = 0u; reg < 8u; ++reg) {
        state.data_registers[reg] =
            UINT32_C(0xa5c30000) | ((uint32_t)reg << 8) | input_bytes[reg];
    }
    state.sr = UINT16_C(0x2712); /* X and V set before every shift. */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));

    size_t reads_before = memory.reads;
    owned_cpu_observation observation;
    for (unsigned reg = 0u; reg < 8u; ++reg) {
        const unsigned count = reg + 1u;
        const uint64_t expected_cycles = UINT64_C(6) + UINT64_C(2) * count;
        owned_cpu_run_result result = owned_cpu_run(cpu, expected_cycles);
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(expected_cycles, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(1u, memory.reads - reads_before);
        TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
        TEST_ASSERT_EQUAL_HEX32(
            UINT32_C(0xa5c30000) | ((uint32_t)reg << 8) | expected_bytes[reg],
            observation.data_registers[reg]);
        TEST_ASSERT_EQUAL_HEX16(expected_sr[reg], observation.sr);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100) + (reg + 1u) * 2u, observation.pc);
        reads_before = memory.reads;
    }
}

/* Only the guest-observed byte, immediate-count, register-destination form is
 * enabled. Other sizes, count sources, arithmetic shifts and memory forms
 * still reject before a data write. */
static void lsl_byte_immediate_neighbors_stay_unsupported(void) {
    static const struct {
        uint8_t program[2];
        const char *name;
    } neighbors[] = {
        {{0xe1, 0x88}, "LSL.L #8,D0"},
        {{0xe1, 0x28}, "LSL.B D0,D0"},
        {{0xe3, 0x00}, "ASL.B #2,D0"},
        {{0xe3, 0xd0}, "LSL.W (A0)"},
    };
    for (size_t index = 0u; index < sizeof(neighbors) / sizeof(neighbors[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(neighbors[index].program, 2u));
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(32));
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason,
                                  neighbors[index].name);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* Guest-observed NEGX.W (An). Table cases cover every address register,
 * extend input, sticky-Z behavior, signed overflow, and ordinary negative
 * results. PRM section 4 NEGX p. 4-145 defines 0-Destination-X, X=C, and Z
 * sticky on a zero result. UM Rev. 9.1 Table 8-6 gives memory word 8(1/1)+;
 * Table 8-1 adds (An) word 4(1/0), totaling 12 clocks in this no-prefetch
 * core: opcode read, operand read, and one operand write. */
static void negx_word_address_indirect_register_variants_use_12_cycles(void) {
    static const uint16_t operands[8] = {
        0x0000, 0x0000, 0x0001, 0x7fff, 0x8000, 0x8000, 0x0000, 0x0001};
    static const uint8_t extend_inputs[8] = {0u, 1u, 0u, 1u, 0u, 1u, 0u, 1u};
    static const uint8_t initial_zero[8] = {1u, 1u, 0u, 1u, 0u, 0u, 0u, 1u};
    static const uint16_t results[8] = {
        0x0000, 0xffff, 0xffff, 0x8000, 0x8000, 0x7fff, 0x0000, 0xfffe};
    static const uint16_t expected_sr[8] = {
        0x2704, 0x2719, 0x2719, 0x2719, 0x271b, 0x2711, 0x2700, 0x2719};
    for (unsigned reg = 0u; reg < 8u; ++reg) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        const uint16_t opcode = (uint16_t)(UINT16_C(0x4050) | reg);
        const uint8_t program[] = {(uint8_t)(opcode >> 8), (uint8_t)opcode};
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
        const uint32_t address = UINT32_C(0x180) + (uint32_t)reg * UINT32_C(2);
        memory.rom[address] = (uint8_t)(operands[reg] >> 8);
        memory.rom[address + 1u] = (uint8_t)operands[reg];
        owned_cpu_state state;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
        for (unsigned data_reg = 0u; data_reg < 8u; ++data_reg)
            state.data_registers[data_reg] = UINT32_C(0xa5c30000) | data_reg;
        state.address_registers[reg] = address;
        if (reg == 7u) state.ssp = address;
        state.sr = (uint16_t)(UINT16_C(0x2702) |
            (extend_inputs[reg] != 0u ? UINT16_C(0x0010) : 0u) |
            (initial_zero[reg] != 0u ? UINT16_C(0x0004) : 0u));
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));

        const size_t reads_before = memory.reads;
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(12));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(12u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(2u, memory.reads - reads_before);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100), memory.read_addresses[reads_before]);
        TEST_ASSERT_EQUAL_HEX32(address, memory.read_addresses[reads_before + 1u]);
        TEST_ASSERT_EQUAL_UINT(1u, memory.write_attempts);
        TEST_ASSERT_EQUAL_UINT(1u, memory.successful_writes);
        TEST_ASSERT_EQUAL_HEX32(address, memory.write_addresses[0]);
        TEST_ASSERT_EQUAL_HEX16(results[reg], memory.write_values[0]);
        owned_cpu_observation observation;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
        TEST_ASSERT_EQUAL_HEX16(expected_sr[reg], observation.sr);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102), observation.pc);
        TEST_ASSERT_EQUAL_HEX32(address, observation.address_registers[reg]);
        for (unsigned data_reg = 0u; data_reg < 8u; ++data_reg)
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0xa5c30000) | data_reg,
                                    observation.data_registers[data_reg]);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

static void negx_word_address_indirect_odd_address_takes_vector_three_before_operand_read(void) {
    const uint8_t program[] = {0x40u, 0x50u}; /* NEGX.W (A0) */
    memset(&memory, 0, sizeof(memory));
    create_cpu();
    set_vector(12u, UINT32_C(0x140));
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.address_registers[0] = UINT32_C(0x181);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    const size_t reads_before = memory.reads;
    const size_t writes_before = memory.write_attempts;
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(50));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(50u, result.elapsed_cycles);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_UINT8(3u, observation.last_exception_vector);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x140), observation.pc);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x181), observation.address_registers[0]);
    for (size_t i = reads_before; i < memory.reads && i < ROM_SIZE; ++i)
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x181), memory.read_addresses[i]);
    for (size_t i = writes_before; i < memory.write_attempts && i < MAX_WRITES; ++i) {
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x181), memory.write_addresses[i]);
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x180), memory.write_addresses[i]);
    }
}

static void negx_word_address_indirect_neighbors_stay_unsupported(void) {
    static const uint8_t neighbors[][2] = {
        {0x40u, 0x10u}, /* NEGX.B (A0) */
        {0x40u, 0x90u}, /* NEGX.L (A0) */
        {0x40u, 0x40u}, /* NEGX.W D0 */
        {0x44u, 0x50u}, /* NEG.W (A0) */
    };
    for (size_t index = 0u; index < sizeof(neighbors) / sizeof(neighbors[0]); ++index)
        assert_unobserved_encoding_has_no_side_effect(neighbors[index], 2u);
}

/* LSR.B #<1..8>,Dn (guest demanded, plan 05-22 rerun 11). Semantics: M68000
 * Family Programmer's Reference Manual LSL/LSR, pp. 4-113 to 4-115 (the low
 * byte of Dn is shifted right with zero fill, Dn[31:8] preserved; X and C
 * receive the last bit shifted out; N and Z from the byte; V cleared; count
 * field 0 means 8). Timing: MC68000 User's Manual Rev. 9.1 Table 8-7 (printed
 * p. 8-6), byte/word register shift 6+2n(1/0). Bus-tally reconciliation: the
 * no-prefetch core reads only the opcode word (1 read, 0 writes), equal to
 * Section 8 with no refill read. */
static void lsr_byte_immediate_count_shifts_in_6_plus_2n_cycles(void) {
    create_cpu();
    const uint8_t program[] = {
        0xe2, 0x08,  /* LSR.B #1,D0 */
        0xe0, 0x09,  /* LSR.B #8,D1: count field 0 means 8 */
        0xe6, 0x0a}; /* LSR.B #3,D2 */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.data_registers[0] = UINT32_C(0x1234c003);
    state.data_registers[1] = UINT32_C(0xabcd00ff);
    state.data_registers[2] = UINT32_C(0x5555008a);
    state.sr = UINT16_C(0x2702);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    const size_t reads_before = memory.reads;
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(8));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(8u, result.elapsed_cycles); /* 6 + 2 * 1 */
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(1u, memory.reads - reads_before);
    TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
    TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1234c001), observation.data_registers[0]);
    /* X and C receive bit 0; N and Z clear; V (set before) cleared. */
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2711), observation.sr);

    result = owned_cpu_run(cpu, UINT64_C(22));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(22u, result.elapsed_cycles); /* 6 + 2 * 8 */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0xabcd0000), observation.data_registers[1]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2715), observation.sr); /* Z set; X and C get bit 7 */

    result = owned_cpu_run(cpu, UINT64_C(12));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(12u, result.elapsed_cycles); /* 6 + 2 * 3 */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x55550011), observation.data_registers[2]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2700), observation.sr); /* last bit out is 0: X, C, Z clear */
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x106), observation.pc);
}

/* Unobserved neighbors of LSR.B #n,Dn stay unsupported with no side effect:
 * LSR.L #n,Dn; LSR.B Dm,Dn; ASR.B #n,Dn; ROXR.B #n,Dn;
 * ROR.B #n,Dn; LSR.W (An). */
static void lsr_byte_immediate_neighbors_stay_unsupported(void) {
    static const struct {
        uint8_t program[2];
        const char *name;
    } neighbors[] = {
        {{0xe2, 0x88}, "LSR.L #1,D0"},
        {{0xe0, 0x28}, "LSR.B D0,D0"},
        {{0xe2, 0x00}, "ASR.B #1,D0"},
        {{0xe2, 0x10}, "ROXR.B #1,D0"},
        {{0xe2, 0x18}, "ROR.B #1,D0"},
        {{0xe2, 0xd0}, "LSR.W (A0)"},
    };
    for (size_t index = 0u; index < sizeof(neighbors) / sizeof(neighbors[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(neighbors[index].program, 2u));
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(32));
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason,
                                  neighbors[index].name);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* Guest-observed encoding: LSR.W #<1..8>,Dn. The low word shifts right with
 * zero fill; the last shifted bit becomes X and C, V clears, N is clear, Z
 * reflects the word, and Dn[31:16] is preserved. UM Rev. 9.1 Table 8-7 gives
 * 6+2n clocks (1/0); PRM LSL/LSR describes operation and flags. */
static void lsr_word_immediate_count_shifts_in_6_plus_2n_cycles(void) {
    create_cpu();
    const uint8_t program[] = {
        0xe2, 0x48,  /* LSR.W #1,D0 */
        0xe0, 0x49,  /* LSR.W #8,D1: count field 0 means 8 */
        0xe6, 0x4a}; /* LSR.W #3,D2 */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.data_registers[0] = UINT32_C(0x1234c003);
    state.data_registers[1] = UINT32_C(0xabcd00ff);
    state.data_registers[2] = UINT32_C(0x5555008a);
    state.sr = UINT16_C(0x2702);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));

    size_t reads_before = memory.reads;
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(8));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(8u, result.elapsed_cycles); /* 6 + 2 * 1 */
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(1u, memory.reads - reads_before);
    TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
    TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x12346001), observation.data_registers[0]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2711), observation.sr);

    reads_before = memory.reads;
    result = owned_cpu_run(cpu, UINT64_C(22));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(22u, result.elapsed_cycles); /* 6 + 2 * 8 */
    TEST_ASSERT_EQUAL_UINT(1u, memory.reads - reads_before);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0xabcd0000), observation.data_registers[1]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2715), observation.sr);

    reads_before = memory.reads;
    result = owned_cpu_run(cpu, UINT64_C(12));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(12u, result.elapsed_cycles); /* 6 + 2 * 3 */
    TEST_ASSERT_EQUAL_UINT(1u, memory.reads - reads_before);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x55550011), observation.data_registers[2]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2700), observation.sr);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x106), observation.pc);
}

/* Guest-observed ROR.W #<1..8>,Dn. ROR circulates through the word without
 * involving X; N/Z follow the result, V clears, C is the last bit rotated
 * out, and X is preserved. UM Rev. 9.1 Table 8-7 gives 6+2n clocks (1/0);
 * PRM ROL/ROR pp. 4-160 to 4-161 defines the operation and flags. */
static void ror_word_immediate_count_rotates_in_6_plus_2n_cycles(void) {
    create_cpu();
    const uint8_t program[] = {
        0xe2, 0x58,  /* ROR.W #1,D0 */
        0xe0, 0x59,  /* ROR.W #8,D1: count field 0 means 8 */
        0xe6, 0x5a}; /* ROR.W #3,D2 */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.data_registers[0] = UINT32_C(0xa5c38001);
    state.data_registers[1] = UINT32_C(0x5a6b00b2);
    state.data_registers[2] = UINT32_C(0xcafe0000);
    state.sr = UINT16_C(0x271f);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));

    size_t reads_before = memory.reads;
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(8));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(8u, result.elapsed_cycles); /* 6 + 2 * 1 */
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(1u, memory.reads - reads_before);
    TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
    TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100), memory.read_addresses[reads_before]);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0xa5c3c000), observation.data_registers[0]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2719), observation.sr);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102), observation.pc);

    reads_before = memory.reads;
    result = owned_cpu_run(cpu, UINT64_C(22));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(22u, result.elapsed_cycles); /* 6 + 2 * 8 */
    TEST_ASSERT_EQUAL_UINT(1u, memory.reads - reads_before);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102), memory.read_addresses[reads_before]);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x5a6bb200), observation.data_registers[1]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2719), observation.sr);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104), observation.pc);

    reads_before = memory.reads;
    result = owned_cpu_run(cpu, UINT64_C(12));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(12u, result.elapsed_cycles); /* 6 + 2 * 3 */
    TEST_ASSERT_EQUAL_UINT(1u, memory.reads - reads_before);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104), memory.read_addresses[reads_before]);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0xcafe0000), observation.data_registers[2]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2714), observation.sr); /* X preserved, Z set */
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x106), observation.pc);
    owned_cpu_destroy(cpu);
    cpu = NULL;
}

static void ror_word_immediate_neighbors_stay_unsupported(void) {
    static const struct {
        uint8_t program[2];
        const char *name;
    } neighbors[] = {
        {{0xe0, 0x18}, "ROR.B #1,D0"},
        {{0xe0, 0x98}, "ROR.L #1,D0"},
        {{0xe1, 0x58}, "ROL.W #1,D0"},
        {{0xe0, 0x50}, "ROXR.W #1,D0"},
        {{0xe0, 0x78}, "ROR.W D0,D0"},
    };
    for (size_t index = 0u; index < sizeof(neighbors) / sizeof(neighbors[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(neighbors[index].program, 2u));
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(32));
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason,
                                  neighbors[index].name);
        TEST_ASSERT_EQUAL_UINT64_MESSAGE(0u, result.elapsed_cycles,
                                         neighbors[index].name);
        TEST_ASSERT_EQUAL_UINT_MESSAGE(0u, result.instructions,
                                       neighbors[index].name);
        TEST_ASSERT_EQUAL_UINT_MESSAGE(0u, memory.write_attempts,
                                       neighbors[index].name);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* Guest-observed ROL.L #1..8,Dn. MC68000 PRM ROL/ROR pp. 4-161 to 4-162
 * defines rotate-without-extend flags; UM Rev. 9.1 Table 8-7 p. 8-6 gives
 * long register timing 8+2n clocks. */
static void rol_long_immediate_count_rotates_in_8_plus_2n_cycles(void) {
    static const uint32_t operands[] = {
        UINT32_C(0x80000000), UINT32_C(0x40000000), UINT32_C(0x00000001),
        UINT32_C(0x00000000),
    };
    for (unsigned count = 1u; count <= 8u; ++count) {
        const unsigned count_field = count & 7u;
        for (unsigned reg = 0u; reg < 8u; ++reg) {
            for (size_t operand_index = 0u;
                 operand_index < sizeof(operands) / sizeof(operands[0]);
                 ++operand_index) {
                for (unsigned extend = 0u; extend < 2u; ++extend) {
                    setUp();
                    create_cpu();
                    const uint16_t opcode = (uint16_t)(UINT16_C(0xe198) |
                        (uint16_t)(count_field << 9) | (uint16_t)reg);
                    uint8_t program[2];
                    size_t length = 0u;
                    emit_word(program, &length, opcode);
                    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                      reset_with_program(program, length));
                    owned_cpu_state before;
                    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                      owned_cpu_capture_state(cpu, &before));
                    for (unsigned other = 0u; other < 8u; ++other)
                        before.data_registers[other] =
                            UINT32_C(0xa5a50000) | (uint32_t)other;
                    before.data_registers[reg] = operands[operand_index];
                    before.sr = extend != 0u ? UINT16_C(0x271f)
                                             : UINT16_C(0x270f);
                    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                      owned_cpu_restore_state(cpu, &before));

                    const uint64_t cycles = UINT64_C(8) +
                                            (uint64_t)(2u * count);
                    const size_t reads_before = memory.reads;
                    const owned_cpu_run_result result =
                        owned_cpu_run(cpu, cycles);
                    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
                    TEST_ASSERT_EQUAL_UINT64(cycles, result.elapsed_cycles);
                    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
                    TEST_ASSERT_EQUAL_UINT(reads_before + 1u, memory.reads);
                    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100),
                                            memory.read_addresses[reads_before]);
                    TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
                    const uint32_t operand = operands[operand_index];
                    const uint32_t rotated = (operand << count) |
                                             (operand >> (32u - count));
                    const unsigned last_out =
                        (unsigned)((operand >> (32u - count)) & UINT32_C(1));
                    uint16_t expected_sr = (uint16_t)(before.sr &
                        (uint16_t)~(UINT16_C(0x0008) | UINT16_C(0x0004) |
                                    UINT16_C(0x0002) | UINT16_C(0x0001)));
                    if ((rotated & UINT32_C(0x80000000)) != 0u)
                        expected_sr = (uint16_t)(expected_sr | UINT16_C(0x0008));
                    if (rotated == 0u)
                        expected_sr = (uint16_t)(expected_sr | UINT16_C(0x0004));
                    if (last_out != 0u)
                        expected_sr = (uint16_t)(expected_sr | UINT16_C(0x0001));
                    owned_cpu_observation after;
                    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                      owned_cpu_observe(cpu, &after));
                    TEST_ASSERT_EQUAL_HEX16(expected_sr, after.sr);
                    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102), after.pc);
                    for (unsigned other = 0u; other < 8u; ++other) {
                        const uint32_t expected_data = other == reg
                            ? rotated : UINT32_C(0xa5a50000) | (uint32_t)other;
                        TEST_ASSERT_EQUAL_HEX32(expected_data,
                                                after.data_registers[other]);
                        TEST_ASSERT_EQUAL_HEX32(before.address_registers[other],
                                                after.address_registers[other]);
                    }
                    tearDown();
                }
            }
        }
    }
}

static void rol_long_immediate_neighbors_stay_unsupported(void) {
    static const uint8_t neighbors[][2] = {
        {0xe2u, 0x98u}, /* ROR.L #1,D0 */
        {0xe1u, 0xb8u}, /* ROL.L D0,D0 */
        {0xe3u, 0x58u}, /* ROL.W #1,D0 */
        {0xe3u, 0x88u}, /* LSL.L #1,D0 */
    };
    for (size_t index = 0u;
         index < sizeof(neighbors) / sizeof(neighbors[0]); ++index) {
        setUp();
        assert_unobserved_encoding_has_no_side_effect(neighbors[index], 2u);
        tearDown();
    }
}

/* Similar encodings retain the narrow admission boundary. */
static void lsr_word_immediate_neighbors_stay_unsupported(void) {
    static const struct {
        uint8_t program[2];
        const char *name;
    } neighbors[] = {
        {{0xe2, 0x88}, "LSR.L #1,D0"},
        {{0xe0, 0x68}, "LSR.W D0,D0"},
        {{0xe2, 0x40}, "ASR.W #1,D0"},
        {{0xe2, 0xd0}, "LSR.W (A0)"},
    };
    for (size_t index = 0u; index < sizeof(neighbors) / sizeof(neighbors[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(neighbors[index].program, 2u));
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(32));
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason,
                                  neighbors[index].name);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* MOVE.B #<data>,Dn (guest demanded, plan 05-22 rerun 12). Semantics: M68000
 * Family Programmer's Reference Manual MOVE, pp. 4-116 to 4-118 (the low byte
 * of Dn is replaced by the low byte of the extension word, Dn[31:8]
 * preserved; N and Z from the byte, V and C cleared, X unaffected). Timing:
 * MC68000 User's Manual Rev. 9.1 Table 8-2 (printed p. 8-2), immediate to Dn
 * byte 8(2/0). Bus-tally reconciliation: the no-prefetch core reads the
 * opcode and the immediate word (2 reads, 0 writes), equal to Section 8 with
 * no refill read. */
static void move_byte_immediate_to_data_register_loads_in_8_cycles(void) {
    static const struct {
        uint8_t program[4];
        unsigned destination;
        uint32_t before;
        uint16_t sr_before;
        uint32_t after;
        uint16_t sr_after;
    } cases[] = {
        {{0x10, 0x3c, 0x00, 0x7f}, 0u, UINT32_C(0x1234abcd), UINT16_C(0x2713),
         UINT32_C(0x1234ab7f), UINT16_C(0x2710)},
        {{0x16, 0x3c, 0x12, 0x80}, 3u, UINT32_C(0xaaaaaaaa), UINT16_C(0x2700),
         UINT32_C(0xaaaaaa80), UINT16_C(0x2708)},
        {{0x1e, 0x3c, 0x00, 0x00}, 7u, UINT32_C(0xffffffff), UINT16_C(0x271f),
         UINT32_C(0xffffff00), UINT16_C(0x2714)},
        {{0x12, 0x3c, 0x00, 0xff}, 1u, UINT32_C(0xdead0001), UINT16_C(0x2700),
         UINT32_C(0xdead00ff), UINT16_C(0x2708)},
    };
    for (size_t index = 0u; index < sizeof(cases) / sizeof(cases[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(cases[index].program, 4u));
        owned_cpu_state state;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
        state.data_registers[cases[index].destination] = cases[index].before;
        state.sr = cases[index].sr_before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
        const size_t reads_before = memory.reads;
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(8));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(8u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(2u, memory.reads - reads_before);
        TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        owned_cpu_observation observation;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
        TEST_ASSERT_EQUAL_HEX32(cases[index].after,
                                observation.data_registers[cases[index].destination]);
        TEST_ASSERT_EQUAL_HEX16(cases[index].sr_after, observation.sr);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104), observation.pc);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* Unobserved neighbors of MOVE.B #imm,Dn stay unsupported with no side
 * effect: MOVE.B #imm,(An)+; MOVE.B #imm,-(An); MOVE.W #imm,(An);
 * MOVE.B #imm,An (illegal size for An); MOVE.B (d16,PC),Dn. */
static void move_byte_immediate_to_data_register_neighbors_stay_unsupported(void) {
    static const struct {
        uint8_t program[4];
        const char *name;
    } neighbors[] = {
        {{0x10, 0xfc, 0x00, 0x01}, "MOVE.B #1,(A0)+"},
        {{0x11, 0x3c, 0x00, 0x01}, "MOVE.B #1,-(A0)"},
        /* Control moved from MOVE.B #imm,(d16,An): plan 05-25 rerun 24. */
        {{0x30, 0xbc, 0x00, 0x01}, "MOVE.W #1,(A0)"},
        {{0x10, 0x7c, 0x00, 0x01}, "MOVEA.B #1,A0 (illegal size for An)"},
        {{0x10, 0x3a, 0x00, 0x01}, "MOVE.B (d16,PC),D0"},
    };
    for (size_t index = 0u; index < sizeof(neighbors) / sizeof(neighbors[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(neighbors[index].program, 4u));
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(32));
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason,
                                  neighbors[index].name);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* Guest-demanded MOVE.B #imm,(An). The immediate byte occupies the low byte
 * of its extension word; byte destinations may be odd. */
static void move_byte_immediate_to_address_indirect_writes_for_all_registers(void) {
    static const uint8_t values[8] = {
        0u, 1u, 0x80u, 0x7fu, 0xffu, 0x34u, 0x81u, 0u,
    };
    for (unsigned address_register = 0u; address_register < 8u;
         ++address_register) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        uint8_t program[4];
        size_t program_size = 0u;
        emit_word(program, &program_size,
                  (uint16_t)(UINT16_C(0x10bc) |
                             (uint16_t)(address_register << 9)));
        emit_word(program, &program_size,
                  (uint16_t)(UINT16_C(0xa500) | values[address_register]));
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          reset_with_program(program, program_size));

        const uint32_t destination = UINT32_C(0x0181) +
                                     (uint32_t)(address_register * 3u);
        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_capture_state(cpu, &before));
        before.address_registers[address_register] = destination;
        if (address_register == 7u) before.ssp = destination;
        before.sr = UINT16_C(0x271f);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_restore_state(cpu, &before));

        const size_t reads_before = memory.reads;
        const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(12));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(12u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(2u,
                              (unsigned)(memory.reads - reads_before));
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100),
                                memory.read_addresses[reads_before]);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102),
                                memory.read_addresses[reads_before + 1u]);
        TEST_ASSERT_EQUAL_UINT(0u, (unsigned)memory.byte_reads);
        TEST_ASSERT_EQUAL_UINT(1u, (unsigned)memory.write_attempts);
        TEST_ASSERT_EQUAL_UINT(1u, (unsigned)memory.successful_writes);
        TEST_ASSERT_EQUAL_HEX32(destination, memory.byte_write_addresses[0]);
        TEST_ASSERT_EQUAL_UINT8(values[address_register],
                                memory.byte_write_values[0]);
        TEST_ASSERT_EQUAL_UINT8(values[address_register],
                                memory.rom[destination]);

        owned_cpu_state after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_capture_state(cpu, &after));
        uint16_t expected_sr = UINT16_C(0x2710);
        if (values[address_register] == 0u)
            expected_sr = (uint16_t)(expected_sr | UINT16_C(0x0004));
        if ((values[address_register] & UINT8_C(0x80)) != 0u)
            expected_sr = (uint16_t)(expected_sr | UINT16_C(0x0008));
        TEST_ASSERT_EQUAL_HEX16(expected_sr, after.sr);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104), after.pc);
        for (unsigned reg = 0u; reg < 8u; ++reg) {
            TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg],
                                    after.address_registers[reg]);
            TEST_ASSERT_EQUAL_HEX32(before.data_registers[reg],
                                    after.data_registers[reg]);
        }
        tearDown();
    }
}

static void move_byte_immediate_to_address_indirect_allows_odd_destination(void) {
    memset(&memory, 0, sizeof(memory));
    create_cpu();
    const uint8_t program[] = {0x10u, 0xbcu, 0x00u, 0x80u};
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      reset_with_program(program, sizeof(program)));
    owned_cpu_state before;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      owned_cpu_capture_state(cpu, &before));
    before.address_registers[0] = UINT32_C(0x0181);
    before.sr = UINT16_C(0x2710);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      owned_cpu_restore_state(cpu, &before));
    const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(12));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(12u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(0u, (unsigned)memory.byte_reads);
    TEST_ASSERT_EQUAL_UINT(1u, (unsigned)memory.write_attempts);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x0181), memory.byte_write_addresses[0]);
    TEST_ASSERT_EQUAL_UINT8(0x80u, memory.byte_write_values[0]);
    owned_cpu_state after;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      owned_cpu_capture_state(cpu, &after));
    TEST_ASSERT_EQUAL_UINT8(0u, after.last_exception_vector);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2718), after.sr);
    tearDown();
}

static void move_byte_immediate_to_address_indirect_neighbors_stay_unsupported(void) {
    static const uint8_t neighbors[][4] = {
        {0x10u, 0xfcu, 0x00u, 0x01u}, /* MOVE.B #imm,(An)+ */
        {0x11u, 0x3cu, 0x00u, 0x01u}, /* MOVE.B #imm,-(An) */
        {0x30u, 0xbcu, 0x00u, 0x01u}, /* MOVE.W #imm,(An) */
        {0x11u, 0xfcu, 0x00u, 0x01u}, /* MOVE.B #imm,(xxx).W */
    };
    for (size_t index = 0u;
         index < sizeof(neighbors) / sizeof(neighbors[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          reset_with_program(neighbors[index], 4u));
        const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(32));
        TEST_ASSERT_EQUAL(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason);
        TEST_ASSERT_EQUAL_UINT(0u, (unsigned)memory.write_attempts);
        tearDown();
    }
}

/* EOR.B Dm,Dn (guest demanded, plan 05-22 rerun 14). Semantics: M68000 Family
 * Programmer's Reference Manual EOR, pp. 4-99 to 4-100 (the low byte of the
 * destination Dn, effective-address field mode 000, is exclusive-ORed with
 * the low byte of the source Dm in bits 11-9; Dn[31:8] preserved; N and Z
 * from the byte, V and C cleared, X unaffected). Timing: MC68000 User's
 * Manual Rev. 9.1 Table 8-4 (printed p. 8-4), EOR byte Dn,<ea> with <ea> a
 * data register 4(1/0). Bus-tally reconciliation: the no-prefetch core reads
 * only the opcode word (1 read, 0 writes), equal to Section 8 with no refill
 * read. */
static void eor_byte_data_register_to_data_register_xors_in_4_cycles(void) {
    static const struct {
        uint8_t program[2];
        unsigned source;
        unsigned destination;
        uint32_t source_value;
        uint32_t before;
        uint16_t sr_before;
        uint32_t after;
        uint16_t sr_after;
    } cases[] = {
        {{0xb3, 0x02}, 1u, 2u, UINT32_C(0x000000f0), UINT32_C(0x1234ab0f), UINT16_C(0x2713),
         UINT32_C(0x1234abff), UINT16_C(0x2718)},
        {{0xb1, 0x00}, 0u, 0u, UINT32_C(0xaabbcc5a), UINT32_C(0xaabbcc5a), UINT16_C(0x271f),
         UINT32_C(0xaabbcc00), UINT16_C(0x2714)},
        {{0xbf, 0x03}, 7u, 3u, UINT32_C(0xffffff01), UINT32_C(0xdeadbe00), UINT16_C(0x2700),
         UINT32_C(0xdeadbe01), UINT16_C(0x2700)},
        {{0xb9, 0x05}, 4u, 5u, UINT32_C(0x12340080), UINT32_C(0x00000000), UINT16_C(0x2700),
         UINT32_C(0x00000080), UINT16_C(0x2708)},
    };
    for (size_t index = 0u; index < sizeof(cases) / sizeof(cases[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(cases[index].program, 2u));
        owned_cpu_state state;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
        state.data_registers[cases[index].destination] = cases[index].before;
        state.data_registers[cases[index].source] = cases[index].source_value;
        if (cases[index].source == cases[index].destination)
            state.data_registers[cases[index].destination] = cases[index].before;
        state.sr = cases[index].sr_before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
        const size_t reads_before = memory.reads;
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(4));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(4u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(1u, memory.reads - reads_before);
        TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        owned_cpu_observation observation;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
        TEST_ASSERT_EQUAL_HEX32(cases[index].after,
                                observation.data_registers[cases[index].destination]);
        if (cases[index].source != cases[index].destination)
            TEST_ASSERT_EQUAL_HEX32(cases[index].source_value,
                                    observation.data_registers[cases[index].source]);
        TEST_ASSERT_EQUAL_HEX16(cases[index].sr_after, observation.sr);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102), observation.pc);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* Other sizes/destinations stay closed around the admitted EOR.W Dm,Dn:
 * EOR.L Dm,Dn; EOR.W Dm,(An)/(xxx).L; EOR.B Dm,(An)/(An)+. */
static void eor_byte_data_register_to_data_register_neighbors_stay_unsupported(void) {
    static const struct {
        uint8_t program[2];
        const char *name;
    } neighbors[] = {
        {{0xb3, 0x82}, "EOR.L D1,D2"},
        {{0xb3, 0x52}, "EOR.W D1,(A2)"},
        {{0xb3, 0x79}, "EOR.W D1,(xxx).L"},
        {{0xb3, 0x12}, "EOR.B D1,(A2)"},
        {{0xb3, 0x1a}, "EOR.B D1,(A2)+"},
    };
    for (size_t index = 0u; index < sizeof(neighbors) / sizeof(neighbors[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(neighbors[index].program, 2u));
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(32));
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason,
                                  neighbors[index].name);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* EOR.W Dm,Dn: the low word is XORed, Dn's upper word and all of Dm are
 * preserved; N/Z follow the word, V/C clear and X remains unchanged. */
static void eor_word_data_register_to_data_register_xors_in_4_cycles(void) {
    static const struct {
        uint16_t source;
        uint16_t destination;
        uint16_t initial_sr;
    } cases[] = {
        {UINT16_C(0x0000), UINT16_C(0x0000), UINT16_C(0x271f)},
        {UINT16_C(0x8001), UINT16_C(0x7fff), UINT16_C(0x2710)},
        {UINT16_C(0xffff), UINT16_C(0xffff), UINT16_C(0x270f)},
        {UINT16_C(0x1234), UINT16_C(0x0010), UINT16_C(0x2700)},
    };
    for (unsigned source_register = 0u; source_register < 8u;
         ++source_register) {
        for (unsigned destination_register = 0u; destination_register < 8u;
             ++destination_register) {
            for (size_t case_index = 0u;
                 case_index < sizeof(cases) / sizeof(cases[0]); ++case_index) {
                setUp();
                create_cpu();
                const uint16_t opcode = (uint16_t)(UINT16_C(0xb140) |
                    (uint16_t)(source_register << 9) |
                    (uint16_t)destination_register);
                uint8_t program[2];
                size_t length = 0u;
                emit_word(program, &length, opcode);
                TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                  reset_with_program(program, length));

                owned_cpu_state before;
                TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                  owned_cpu_capture_state(cpu, &before));
                for (unsigned reg = 0u; reg < 8u; ++reg)
                    before.data_registers[reg] =
                        UINT32_C(0xa5a50000) | (uint32_t)reg;
                const uint16_t source = cases[case_index].source;
                const uint16_t destination = source_register == destination_register
                    ? source : cases[case_index].destination;
                before.data_registers[source_register] =
                    UINT32_C(0xface0000) | source;
                before.data_registers[destination_register] =
                    (before.data_registers[destination_register] &
                     UINT32_C(0xffff0000)) | destination;
                before.sr = cases[case_index].initial_sr;
                TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                  owned_cpu_restore_state(cpu, &before));

                const size_t reads_before = memory.reads;
                const owned_cpu_run_result result =
                    owned_cpu_run(cpu, UINT64_C(4));
                TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
                TEST_ASSERT_EQUAL_UINT64(UINT64_C(4), result.elapsed_cycles);
                TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
                TEST_ASSERT_EQUAL_UINT(reads_before + 1u, memory.reads);
                TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100),
                                        memory.read_addresses[reads_before]);
                TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);

                const uint16_t value = (uint16_t)(source ^ destination);
                uint16_t expected_sr = (uint16_t)(before.sr &
                    (uint16_t)~UINT16_C(0x000f));
                if (value == 0u)
                    expected_sr = (uint16_t)(expected_sr | UINT16_C(0x0004));
                if ((value & UINT16_C(0x8000)) != 0u)
                    expected_sr = (uint16_t)(expected_sr | UINT16_C(0x0008));
                owned_cpu_observation after;
                TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                  owned_cpu_observe(cpu, &after));
                TEST_ASSERT_EQUAL_HEX16(expected_sr, after.sr);
                TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102), after.pc);
                for (unsigned reg = 0u; reg < 8u; ++reg) {
                    uint32_t expected_data = before.data_registers[reg];
                    if (reg == destination_register)
                        expected_data = (expected_data & UINT32_C(0xffff0000)) |
                                        (uint32_t)value;
                    TEST_ASSERT_EQUAL_HEX32(expected_data,
                                            after.data_registers[reg]);
                    TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg],
                                            after.address_registers[reg]);
                }
                tearDown();
            }
        }
    }
}

/* AND.B Dm,Dn (guest demanded, plan 05-22 rerun 15). Semantics: M68000 Family
 * Programmer's Reference Manual AND, pp. 4-15 to 4-17 (the low byte of the
 * destination Dn in bits 11-9 is ANDed with the low byte of the source Dm,
 * effective-address field mode 000; Dn[31:8] preserved; N and Z from the
 * byte, V and C cleared, X unaffected). Timing: MC68000 User's Manual Rev.
 * 9.1 Table 8-4 (printed p. 8-4), AND byte <ea>,Dn with a data-register source
 * 4(1/0). Bus-tally reconciliation: the no-prefetch core reads only the
 * opcode word (1 read, 0 writes), equal to Section 8 with no refill read. */
static void and_byte_data_register_to_data_register_ands_in_4_cycles(void) {
    static const struct {
        uint8_t program[2];
        unsigned source;
        unsigned destination;
        uint32_t source_value;
        uint32_t before;
        uint16_t sr_before;
        uint32_t after;
        uint16_t sr_after;
    } cases[] = {
        {{0xc4, 0x01}, 1u, 2u, UINT32_C(0x000000f0), UINT32_C(0x1234ab3c), UINT16_C(0x2713),
         UINT32_C(0x1234ab30), UINT16_C(0x2710)},
        {{0xc0, 0x00}, 0u, 0u, UINT32_C(0xaabbcc80), UINT32_C(0xaabbcc80), UINT16_C(0x271f),
         UINT32_C(0xaabbcc80), UINT16_C(0x2718)},
        {{0xc6, 0x07}, 7u, 3u, UINT32_C(0xffffff0f), UINT32_C(0xdeadbef0), UINT16_C(0x2700),
         UINT32_C(0xdeadbe00), UINT16_C(0x2704)},
        {{0xca, 0x04}, 4u, 5u, UINT32_C(0x12340080), UINT32_C(0xffffffff), UINT16_C(0x2702),
         UINT32_C(0xffffff80), UINT16_C(0x2708)},
    };
    for (size_t index = 0u; index < sizeof(cases) / sizeof(cases[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(cases[index].program, 2u));
        owned_cpu_state state;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
        state.data_registers[cases[index].source] = cases[index].source_value;
        state.data_registers[cases[index].destination] = cases[index].before;
        state.sr = cases[index].sr_before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
        const size_t reads_before = memory.reads;
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(4));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(4u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(1u, memory.reads - reads_before);
        TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        owned_cpu_observation observation;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
        TEST_ASSERT_EQUAL_HEX32(cases[index].after,
                                observation.data_registers[cases[index].destination]);
        if (cases[index].source != cases[index].destination)
            TEST_ASSERT_EQUAL_HEX32(cases[index].source_value,
                                    observation.data_registers[cases[index].source]);
        TEST_ASSERT_EQUAL_HEX16(cases[index].sr_after, observation.sr);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102), observation.pc);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* Unobserved neighbors of AND.B Dm,Dn stay unsupported with no side effect:
 * AND.W Dm,Dn; AND.L Dm,Dn; AND.B (An),Dn; AND.B (An)+,Dn; AND.B Dm,(An);
 * MULU.W Dm,Dn; ABCD Dm,Dn. */
static void and_byte_data_register_to_data_register_neighbors_stay_unsupported(void) {
    static const struct {
        uint8_t program[2];
        const char *name;
    } neighbors[] = {
        {{0xc4, 0x41}, "AND.W D1,D2"},
        {{0xc4, 0x81}, "AND.L D1,D2"},
        {{0xc4, 0x11}, "AND.B (A1),D2"},
        {{0xc4, 0x19}, "AND.B (A1)+,D2"},
        {{0xc5, 0x11}, "AND.B D2,(A1)"},
        {{0xc4, 0xc1}, "MULU.W D1,D2"},
        {{0xc5, 0x01}, "ABCD D1,D2"},
    };
    for (size_t index = 0u; index < sizeof(neighbors) / sizeof(neighbors[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(neighbors[index].program, 2u));
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(32));
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason,
                                  neighbors[index].name);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* SUBI.B #<data>,Dn (guest demanded, plan 05-22 rerun 16). Semantics: M68000
 * Family Programmer's Reference Manual SUBI, pp. 4-181 to 4-182 (the
 * immediate byte, taken from the low byte of the extension word, is
 * subtracted from the low byte of Dn; Dn[31:8] preserved; X and C are the
 * borrow, N and Z from the byte, V on signed overflow). Timing: MC68000
 * User's Manual Rev. 9.1 Table 8-5 (printed p. 8-5), SUBI byte to Dn 8(2/0).
 * Bus-tally reconciliation: the no-prefetch core reads the opcode and the
 * immediate word (2 reads, 0 writes), equal to Section 8 with no refill read. */
static void subi_byte_immediate_to_data_register_subtracts_in_8_cycles(void) {
    static const struct {
        uint8_t program[4];
        unsigned destination;
        uint32_t before;
        uint16_t sr_before;
        uint32_t after;
        uint16_t sr_after;
    } cases[] = {
        {{0x04, 0x00, 0x00, 0x01}, 0u, UINT32_C(0x1234ab05), UINT16_C(0x2713),
         UINT32_C(0x1234ab04), UINT16_C(0x2700)},
        {{0x04, 0x03, 0x12, 0x20}, 3u, UINT32_C(0xaaaa0010), UINT16_C(0x2700),
         UINT32_C(0xaaaa00f0), UINT16_C(0x2719)},
        {{0x04, 0x07, 0x00, 0x80}, 7u, UINT32_C(0xffffff00), UINT16_C(0x2700),
         UINT32_C(0xffffff80), UINT16_C(0x271b)},
        {{0x04, 0x01, 0x00, 0xff}, 1u, UINT32_C(0xdead00ff), UINT16_C(0x271f),
         UINT32_C(0xdead0000), UINT16_C(0x2704)},
        {{0x04, 0x02, 0x00, 0x7f}, 2u, UINT32_C(0x00000080), UINT16_C(0x2700),
         UINT32_C(0x00000001), UINT16_C(0x2702)},
    };
    for (size_t index = 0u; index < sizeof(cases) / sizeof(cases[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(cases[index].program, 4u));
        owned_cpu_state state;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
        state.data_registers[cases[index].destination] = cases[index].before;
        state.sr = cases[index].sr_before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
        const size_t reads_before = memory.reads;
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(8));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(8u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(2u, memory.reads - reads_before);
        TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        owned_cpu_observation observation;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
        TEST_ASSERT_EQUAL_HEX32(cases[index].after,
                                observation.data_registers[cases[index].destination]);
        TEST_ASSERT_EQUAL_HEX16(cases[index].sr_after, observation.sr);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104), observation.pc);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* Unobserved neighbors of SUBI.B #imm,Dn stay unsupported with no side
 * effect: SUBI.B #imm,(An); SUBI.B #imm,(An)+; SUBI.W #imm,Dn; SUBI.L #imm,Dn. */
static void subi_byte_immediate_neighbors_stay_unsupported(void) {
    static const struct {
        uint8_t program[4];
        const char *name;
    } neighbors[] = {
        {{0x04, 0x10, 0x00, 0x01}, "SUBI.B #1,(A0)"},
        {{0x04, 0x18, 0x00, 0x01}, "SUBI.B #1,(A0)+"},
        {{0x04, 0x40, 0x00, 0x01}, "SUBI.W #1,D0"},
        {{0x04, 0x80, 0x00, 0x00}, "SUBI.L #imm,D0"},
    };
    for (size_t index = 0u; index < sizeof(neighbors) / sizeof(neighbors[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(neighbors[index].program, 4u));
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(32));
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason,
                                  neighbors[index].name);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* CMPI.L #<data>,(xxx).L (guest demanded, plan 05-22 rerun 17). Semantics:
 * M68000 Family Programmer's Reference Manual CMPI, pp. 4-79 to 4-80 (the
 * long operand at the absolute address minus the immediate; N, Z, V and C from
 * the subtraction; X unaffected; the operand is not written). Timing:
 * MC68000 User's Manual Rev. 9.1 Table 8-5 (printed p. 8-5) CMPI long to
 * memory 12(3/0)+ plus Table 8-1 (printed p. 8-2) (xxx).L long 16(4/0) = 28
 * clocks. Bus-tally reconciliation: opcode, two immediate words, two address
 * words and a two-word operand read = 7 reads, 0 writes, equal to 28(7/0). */
static void cmpi_long_absolute_long_compares_without_writing_in_28_cycles(void) {
    static const struct {
        uint32_t immediate;
        uint32_t operand;
        uint16_t sr_before;
        uint16_t sr_after;
    } cases[] = {
        {UINT32_C(0x00000010), UINT32_C(0x00000010), UINT16_C(0x2710), UINT16_C(0x2714)},
        {UINT32_C(0x00000001), UINT32_C(0x80000000), UINT16_C(0x2700), UINT16_C(0x2702)},
        {UINT32_C(0x00000002), UINT32_C(0x00000001), UINT16_C(0x2700), UINT16_C(0x2709)},
        {UINT32_C(0xfffffff0), UINT32_C(0x00000010), UINT16_C(0x2710), UINT16_C(0x2711)},
    };
    for (size_t index = 0u; index < sizeof(cases) / sizeof(cases[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        const uint8_t program[] = {
            0x0c, 0xb9,
            (uint8_t)(cases[index].immediate >> 24), (uint8_t)(cases[index].immediate >> 16),
            (uint8_t)(cases[index].immediate >> 8), (uint8_t)cases[index].immediate,
            0x00, 0x00, 0x01, 0xe0}; /* CMPI.L #imm,($0001e0).L */
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
        const uint8_t operand[] = {
            (uint8_t)(cases[index].operand >> 24), (uint8_t)(cases[index].operand >> 16),
            (uint8_t)(cases[index].operand >> 8), (uint8_t)cases[index].operand};
        memcpy(memory.rom + 0x1e0, operand, sizeof(operand));
        owned_cpu_state state;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
        state.sr = cases[index].sr_before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
        const size_t reads_before = memory.reads;
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(28));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(28u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(7u, memory.reads - reads_before);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        owned_cpu_observation observation;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x10a), observation.pc);
        TEST_ASSERT_EQUAL_HEX16(cases[index].sr_after, observation.sr);
        TEST_ASSERT_EQUAL_HEX8_ARRAY(operand, memory.rom + 0x1e0, sizeof(operand));
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }

    /* An odd operand address is a word-access address error, not a read. */
    memset(&memory, 0, sizeof(memory));
    create_cpu();
    const uint8_t odd[] = {0x0c, 0xb9, 0x00, 0x00, 0x00, 0x01, 0x00, 0x00, 0x01, 0xe1};
    set_vector(12u, UINT32_C(0x140));
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(odd, sizeof(odd)));
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(28));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_UINT8(3u, observation.last_exception_vector);
    owned_cpu_destroy(cpu);
    cpu = NULL;
}

/* Guest-observed continuation form: CMPI.L #imm,(xxx).W. The absolute-short
 * address is sign-extended before the ordered longword read. */
static void cmpi_long_absolute_short_compares_without_writing_in_24_cycles(void) {
    static const struct {
        uint32_t immediate;
        uint32_t operand;
        uint16_t sr_before;
    } cases[] = {
        {UINT32_C(0x00000010), UINT32_C(0x00000010), UINT16_C(0x2710)},
        {UINT32_C(0x00000001), UINT32_C(0x80000000), UINT16_C(0x2700)},
        {UINT32_C(0x00000002), UINT32_C(0x00000001), UINT16_C(0x2710)},
        {UINT32_C(0xfffffff0), UINT32_C(0x00000010), UINT16_C(0x2700)},
    };
    for (size_t index = 0u; index < sizeof(cases) / sizeof(cases[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        const uint32_t address = UINT32_C(0x01e0) + (uint32_t)index * 4u;
        const uint8_t program[] = {
            0x0cu, 0xb8u,
            (uint8_t)(cases[index].immediate >> 24),
            (uint8_t)(cases[index].immediate >> 16),
            (uint8_t)(cases[index].immediate >> 8),
            (uint8_t)cases[index].immediate,
            (uint8_t)(address >> 8), (uint8_t)address};
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          reset_with_program(program, sizeof(program)));
        const uint8_t operand[] = {
            (uint8_t)(cases[index].operand >> 24),
            (uint8_t)(cases[index].operand >> 16),
            (uint8_t)(cases[index].operand >> 8),
            (uint8_t)cases[index].operand};
        memcpy(memory.rom + address, operand, sizeof(operand));
        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_capture_state(cpu, &before));
        before.sr = cases[index].sr_before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_restore_state(cpu, &before));

        const size_t reads_before = memory.reads;
        const size_t writes_before = memory.write_attempts;
        const owned_cpu_run_result result =
            owned_cpu_run(cpu, UINT64_C(24));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(24u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(reads_before + 6u, memory.reads);
        TEST_ASSERT_EQUAL_UINT(writes_before, memory.write_attempts);
        TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
        const uint32_t expected_reads[] = {
            UINT32_C(0x100), UINT32_C(0x102), UINT32_C(0x104),
            UINT32_C(0x106), address, address + UINT32_C(2)};
        for (size_t read = 0u;
             read < sizeof(expected_reads) / sizeof(expected_reads[0]); ++read)
            TEST_ASSERT_EQUAL_HEX32(expected_reads[read],
                memory.read_addresses[reads_before + read]);

        owned_cpu_state after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_capture_state(cpu, &after));
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x108), after.pc);
        TEST_ASSERT_EQUAL_HEX16(expected_compare_long_flags(
            before.sr, cases[index].operand, cases[index].immediate), after.sr);
        TEST_ASSERT_EQUAL_HEX8_ARRAY(operand, memory.rom + address,
                                     sizeof(operand));
        for (unsigned reg = 0u; reg < 8u; ++reg) {
            TEST_ASSERT_EQUAL_HEX32(before.data_registers[reg],
                                    after.data_registers[reg]);
            TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg],
                                    after.address_registers[reg]);
        }
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

static void cmpi_long_absolute_short_sign_extends_and_traps_before_odd_operand_read(void) {
    static const uint8_t program[] = {
        0x0cu, 0xb8u, 0x00u, 0x00u, 0x00u, 0x01u, 0x80u, 0x01u};
    memset(&memory, 0, sizeof(memory));
    create_cpu();
    set_vector(12u, UINT32_C(0x140)); /* vector 3 table byte offset */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      reset_with_program(program, sizeof(program)));
    const size_t reads_before = memory.reads;
    const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(50));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    owned_cpu_observation after;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
    TEST_ASSERT_EQUAL_UINT8(3u, after.last_exception_vector);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x140), after.pc);
    const uint32_t instruction_reads[] = {
        UINT32_C(0x100), UINT32_C(0x102), UINT32_C(0x104), UINT32_C(0x106)};
    for (size_t index = 0u;
         index < sizeof(instruction_reads) / sizeof(instruction_reads[0]);
         ++index)
        TEST_ASSERT_EQUAL_HEX32(instruction_reads[index],
                                memory.read_addresses[reads_before + index]);
    for (size_t read = reads_before; read < memory.reads; ++read) {
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x00ff8001),
                              memory.read_addresses[read]);
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x00ff8000),
                              memory.read_addresses[read]);
    }
    /* The address-error frame stores the sign-extended logical fault address. */
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1ff4), memory.write_addresses[4]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0xffff), memory.write_values[4]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1ff6), memory.write_addresses[5]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x8001), memory.write_values[5]);
    owned_cpu_destroy(cpu);
    cpu = NULL;
}

/* Guest-observed continuation form: CMPI.W #imm,(xxx).W. */
static void cmpi_word_absolute_short_compares_without_writing_in_16_cycles(void) {
    static const struct {
        uint16_t immediate;
        uint16_t operand;
        uint16_t sr_before;
    } cases[] = {
        {UINT16_C(0x0010), UINT16_C(0x0010), UINT16_C(0x2710)},
        {UINT16_C(0x0001), UINT16_C(0x8000), UINT16_C(0x2700)},
        {UINT16_C(0x0002), UINT16_C(0x0001), UINT16_C(0x2710)},
        {UINT16_C(0xffff), UINT16_C(0x0000), UINT16_C(0x2700)},
    };
    for (size_t index = 0u; index < sizeof(cases) / sizeof(cases[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        const uint32_t address = UINT32_C(0x01e0) + (uint32_t)index * 2u;
        const uint8_t program[] = {
            0x0cu, 0x78u,
            (uint8_t)(cases[index].immediate >> 8),
            (uint8_t)cases[index].immediate,
            (uint8_t)(address >> 8), (uint8_t)address};
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          reset_with_program(program, sizeof(program)));
        memory.rom[address] = (uint8_t)(cases[index].operand >> 8);
        memory.rom[address + 1u] = (uint8_t)cases[index].operand;
        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_capture_state(cpu, &before));
        before.sr = cases[index].sr_before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_restore_state(cpu, &before));

        const size_t reads_before = memory.reads;
        const size_t writes_before = memory.write_attempts;
        const owned_cpu_run_result result =
            owned_cpu_run(cpu, UINT64_C(16));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(16u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(reads_before + 4u, memory.reads);
        TEST_ASSERT_EQUAL_UINT(writes_before, memory.write_attempts);
        TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
        const uint32_t expected_reads[] = {
            UINT32_C(0x100), UINT32_C(0x102), UINT32_C(0x104), address};
        for (size_t read = 0u;
             read < sizeof(expected_reads) / sizeof(expected_reads[0]); ++read)
            TEST_ASSERT_EQUAL_HEX32(expected_reads[read],
                memory.read_addresses[reads_before + read]);

        owned_cpu_state after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_capture_state(cpu, &after));
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x106), after.pc);
        TEST_ASSERT_EQUAL_HEX16(expected_compare_word_flags(
            before.sr, cases[index].operand, cases[index].immediate), after.sr);
        for (unsigned reg = 0u; reg < 8u; ++reg) {
            TEST_ASSERT_EQUAL_HEX32(before.data_registers[reg],
                                    after.data_registers[reg]);
            TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg],
                                    after.address_registers[reg]);
        }
        TEST_ASSERT_EQUAL_HEX16(cases[index].operand,
            (uint16_t)(((uint16_t)memory.rom[address] << 8) |
                       memory.rom[address + 1u]));
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

static void cmpi_word_absolute_short_sign_extends_and_traps_before_odd_read(void) {
    static const uint8_t program[] = {
        0x0cu, 0x78u, 0x12u, 0x34u, 0x80u, 0x01u};
    memset(&memory, 0, sizeof(memory));
    create_cpu();
    set_vector(12u, UINT32_C(0x140)); /* vector 3 table byte offset */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      reset_with_program(program, sizeof(program)));
    const size_t reads_before = memory.reads;
    const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(50));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    owned_cpu_observation after;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
    TEST_ASSERT_EQUAL_UINT8(3u, after.last_exception_vector);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x140), after.pc);
    const uint32_t instruction_reads[] = {
        UINT32_C(0x100), UINT32_C(0x102), UINT32_C(0x104)};
    for (size_t index = 0u;
         index < sizeof(instruction_reads) / sizeof(instruction_reads[0]);
         ++index)
        TEST_ASSERT_EQUAL_HEX32(instruction_reads[index],
                                memory.read_addresses[reads_before + index]);
    for (size_t read = reads_before; read < memory.reads; ++read) {
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x00ff8001),
                              memory.read_addresses[read]);
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x00ff8000),
                              memory.read_addresses[read]);
    }
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1ff4), memory.write_addresses[4]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0xffff), memory.write_values[4]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1ff6), memory.write_addresses[5]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x8001), memory.write_values[5]);
    owned_cpu_destroy(cpu);
    cpu = NULL;
}

static void cmpi_long_absolute_short_neighbors_stay_unsupported(void) {
    static const struct {
        uint8_t program[10];
        size_t length;
        const char *name;
    } neighbors[] = {
        {{0x0c, 0x90, 0x00, 0x00, 0x00, 0x01, 0x00, 0x00}, 8u,
         "CMPI.L #imm,(An)"},
        {{0x0c, 0xa0, 0x00, 0x00, 0x00, 0x01, 0x00, 0x00}, 8u,
         "CMPI.L #imm,(An)+"},
    };
    for (size_t index = 0u;
         index < sizeof(neighbors) / sizeof(neighbors[0]); ++index) {
        assert_unobserved_encoding_has_no_side_effect(neighbors[index].program,
                                                       neighbors[index].length);
    }
}

static void cmpi_word_absolute_short_neighbors_stay_unsupported(void) {
    static const struct {
        uint8_t program[8];
        size_t length;
        const char *name;
    } neighbors[] = {
        {{0x0c, 0x79, 0x00, 0x01, 0x00, 0x00, 0x01, 0xe0}, 8u,
         "CMPI.W #imm,(xxx).L"},
        {{0x0c, 0x7a, 0x00, 0x01, 0x00, 0x00}, 6u,
         "CMPI.W #imm,(d16,PC)"},
        {{0x0c, 0x7b, 0x00, 0x01, 0x00, 0x00}, 6u,
         "CMPI.W #imm,(d8,PC,Xn)"},
    };
    for (size_t index = 0u;
         index < sizeof(neighbors) / sizeof(neighbors[0]); ++index)
        assert_unobserved_encoding_has_no_side_effect(neighbors[index].program,
                                                       neighbors[index].length);
}

/* Unobserved neighbors of CMPI.L #imm,(xxx).L stay unsupported with no side
 * effect; absolute-short is tested separately as a supported family member. */
/* Guest-observed continuation form: CMPI.B #imm,(xxx).W. The byte immediate
 * is the low byte of its extension word, and odd byte addresses are valid. */
static void cmpi_byte_absolute_short_compares_without_writing_in_16_cycles(void) {
    static const struct {
        uint16_t immediate_word;
        uint8_t destination;
        uint16_t sr_before;
    } cases[] = {
        {UINT16_C(0x3410), UINT8_C(0x10), UINT16_C(0x2710)},
        {UINT16_C(0xab01), UINT8_C(0x80), UINT16_C(0x2700)},
        {UINT16_C(0xff02), UINT8_C(0x01), UINT16_C(0x2710)},
        {UINT16_C(0x9900), UINT8_C(0x7f), UINT16_C(0x2700)},
    };
    for (size_t index = 0u; index < sizeof(cases) / sizeof(cases[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        const uint8_t program[] = {
            0x0cu, 0x38u,
            (uint8_t)(cases[index].immediate_word >> 8),
            (uint8_t)cases[index].immediate_word,
            0x01u, 0xe1u};
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          reset_with_program(program, sizeof(program)));
        memory.rom[0x01e1u] = cases[index].destination;
        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_capture_state(cpu, &before));
        before.sr = cases[index].sr_before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_restore_state(cpu, &before));

        const size_t reads_before = memory.reads;
        const size_t byte_reads_before = memory.byte_reads;
        const size_t writes_before = memory.write_attempts;
        const owned_cpu_run_result result =
            owned_cpu_run(cpu, UINT64_C(16));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(16u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(reads_before + 3u, memory.reads);
        TEST_ASSERT_EQUAL_UINT(byte_reads_before + 1u, memory.byte_reads);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x01e1),
            memory.byte_read_addresses[byte_reads_before]);
        TEST_ASSERT_EQUAL_UINT(writes_before, memory.write_attempts);
        const uint32_t expected_reads[] = {
            UINT32_C(0x100), UINT32_C(0x102), UINT32_C(0x104)};
        for (size_t read = 0u;
             read < sizeof(expected_reads) / sizeof(expected_reads[0]); ++read)
            TEST_ASSERT_EQUAL_HEX32(expected_reads[read],
                memory.read_addresses[reads_before + read]);

        owned_cpu_state after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_capture_state(cpu, &after));
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x106), after.pc);
        TEST_ASSERT_EQUAL_HEX16(expected_compare_byte_flags(
            before.sr, cases[index].destination,
            (uint8_t)cases[index].immediate_word), after.sr);
        TEST_ASSERT_EQUAL_HEX8(cases[index].destination, memory.rom[0x01e1u]);
        for (unsigned reg = 0u; reg < 8u; ++reg) {
            TEST_ASSERT_EQUAL_HEX32(before.data_registers[reg],
                                    after.data_registers[reg]);
            TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg],
                                    after.address_registers[reg]);
        }
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

static void cmpi_long_absolute_long_neighbors_stay_unsupported(void) {
    static const struct {
        uint8_t program[10];
        const char *name;
    } neighbors[] = {
        {{0x0c, 0x90, 0x00, 0x00, 0x00, 0x01, 0x00, 0x00, 0x00, 0x00}, "CMPI.L #1,(A0)"},
        {{0x0c, 0x79, 0x00, 0x01, 0x00, 0x00, 0x01, 0xe0, 0x00, 0x00}, "CMPI.W #1,(xxx).L"},
        {{0x0c, 0x88, 0x00, 0x00, 0x00, 0x01, 0x00, 0x00, 0x00, 0x00}, "CMPI.L #1,A0"},
    };
    for (size_t index = 0u; index < sizeof(neighbors) / sizeof(neighbors[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(neighbors[index].program, 10u));
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(32));
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason,
                                  neighbors[index].name);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* LEA (xxx).W,An (guest demanded, plan 05-22 rerun 18). Semantics: M68000
 * Family Programmer's Reference Manual LEA, p. 4-110 (effective address to An,
 * all 32 bits, condition codes unaffected); the absolute short address is the
 * sign-extended extension word (PRM section 2, absolute short addressing).
 * Timing: MC68000 User's Manual Rev. 9.1 Table 8-10 (printed p. 8-8), LEA
 * (xxx).W is 8(2/0). Bus-tally reconciliation: the no-prefetch core reads the
 * opcode word and the extension word (2 reads, 0 writes, 0 byte reads), equal
 * to Section 8 with no refill read. */
static void lea_absolute_short_address_to_register_uses_8_cycles(void) {
    static const struct {
        uint16_t opcode;
        uint16_t address_word;
        unsigned destination;
        uint32_t expected;
    } cases[] = {
        {0x41f8u, 0x0124u, 0u, UINT32_C(0x00000124)},
        {0x41f8u, 0xfffeu, 0u, UINT32_C(0xfffffffe)},
        {0x47f8u, 0x7fffu, 3u, UINT32_C(0x00007fff)},
        {0x4ff8u, 0x8000u, 7u, UINT32_C(0xffff8000)},
    };
    static const uint16_t sr_values[] = {UINT16_C(0x2700), UINT16_C(0x271f)};
    for (size_t index = 0u; index < sizeof(cases) / sizeof(cases[0]); ++index) {
        for (size_t flags = 0u; flags < 2u; ++flags) {
            setUp();
            create_cpu();
            uint8_t program[4];
            size_t length = 0u;
            emit_word(program, &length, cases[index].opcode);
            emit_word(program, &length, cases[index].address_word);
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, length));
            owned_cpu_state state;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
            state.sr = sr_values[flags];
            state.address_registers[0] = UINT32_C(0xdeadbeef);
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
            const size_t reads_before = memory.reads;
            owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(8));
            TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
            TEST_ASSERT_EQUAL_UINT64(8u, result.elapsed_cycles);
            TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
            TEST_ASSERT_EQUAL_UINT(2u, (unsigned)(memory.reads - reads_before));
            TEST_ASSERT_EQUAL_UINT(0u, (unsigned)memory.write_attempts);
            TEST_ASSERT_EQUAL_UINT(0u, (unsigned)memory.byte_reads);
            owned_cpu_state after;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &after));
            TEST_ASSERT_EQUAL_HEX32(cases[index].expected,
                                    after.address_registers[cases[index].destination]);
            TEST_ASSERT_EQUAL_HEX16(sr_values[flags], after.sr);
            if (cases[index].destination == 7u) {
                TEST_ASSERT_EQUAL_HEX32(cases[index].expected, after.ssp);
                TEST_ASSERT_EQUAL_HEX32(UINT32_C(0xdeadbeef), after.address_registers[0]);
            } else if (cases[index].destination != 0u) {
                TEST_ASSERT_EQUAL_HEX32(UINT32_C(0xdeadbeef), after.address_registers[0]);
            }
            owned_cpu_observation observation;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104), observation.pc);
            tearDown();
        }
    }
}

/* LEA (d8,An,Xn),An (guest demanded, plan 05-27 rerun 37). M68000 Family
 * Programmer's Reference Manual LEA, p. 4-110: the effective address is
 * loaded into all 32 bits of An and condition codes are unaffected. PRM
 * §2.2.7, printed p. 2-9, defines the single extension word, sign-extended
 * 8-bit displacement and sign-extended index. User's Manual Rev. 9.1 Table
 * 8-10, printed p. 8-8: LEA (d8,An,Xn) is 12(2/0). The no-prefetch core reads
 * the opcode and extension words (2 reads, 0 writes); it never reads the
 * effective address. Only the brief MC68000 extension is admitted. */
static void lea_address_register_indexed_to_register_uses_12_cycles(void) {
    static const struct {
        uint16_t opcode;
        uint16_t extension;
        uint32_t base;
        uint32_t expected;
        unsigned destination;
    } cases[] = {
        {0x41f0u, 0x20fdu, UINT32_C(0x00001000), UINT32_C(0x00000ffb), 0u},
        {0x43f0u, 0xc805u, UINT32_C(0xfffffff0), UINT32_C(0x7ffffff9), 1u},
        {0x4ff0u, 0x10ffu, UINT32_C(0x00002000), UINT32_C(0x00001ffe), 7u},
    };
    static const uint16_t sr_values[] = {UINT16_C(0x271f), UINT16_C(0x2700)};
    for (size_t index = 0u; index < sizeof(cases) / sizeof(cases[0]); ++index) {
        for (size_t flags = 0u; flags < sizeof(sr_values) / sizeof(sr_values[0]);
             ++flags) {
            setUp();
            create_cpu();
            uint8_t program[4];
            size_t length = 0u;
            emit_word(program, &length, cases[index].opcode);
            emit_word(program, &length, cases[index].extension);
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, length));
            owned_cpu_state state;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
            state.sr = sr_values[flags];
            state.address_registers[0] = cases[index].base;
            state.address_registers[4] = UINT32_C(0x80000004);
            state.address_registers[7] = UINT32_C(0x00002400);
            state.ssp = UINT32_C(0x00002400);
            state.data_registers[1] = UINT32_C(0x1234ffff);
            state.data_registers[2] = UINT32_C(0xabcdfffe);
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
            const size_t reads_before = memory.reads;
            owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(12));
            TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
            TEST_ASSERT_EQUAL_UINT64(12u, result.elapsed_cycles);
            TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
            TEST_ASSERT_EQUAL_UINT(2u, (unsigned)(memory.reads - reads_before));
            TEST_ASSERT_EQUAL_UINT(0u, (unsigned)memory.write_attempts);
            TEST_ASSERT_EQUAL_UINT(0u, (unsigned)memory.byte_reads);
            owned_cpu_state after;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &after));
            TEST_ASSERT_EQUAL_HEX32(cases[index].expected,
                                    after.address_registers[cases[index].destination]);
            TEST_ASSERT_EQUAL_HEX16(sr_values[flags], after.sr);
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x80000004), after.address_registers[4]);
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1234ffff), after.data_registers[1]);
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0xabcdfffe), after.data_registers[2]);
            if (cases[index].destination == 7u) {
                TEST_ASSERT_EQUAL_HEX32(cases[index].expected, after.ssp);
            } else {
                TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x00002400), after.ssp);
            }
            owned_cpu_observation observation;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104), observation.pc);
            tearDown();
        }
    }
}

/* A full-format extension is not this core's brief MC68000 indexed form. */
static void lea_address_register_indexed_full_extension_stays_unsupported(void) {
    create_cpu();
    const uint8_t program[] = {0x41u, 0xf0u, 0x01u, 0x04u};
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_state before;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(20));
    TEST_ASSERT_EQUAL(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x41f0), result.instruction_register);
    TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
    owned_cpu_state after;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &after));
    TEST_ASSERT_EQUAL_HEX32(before.pc, after.pc);
    TEST_ASSERT_EQUAL_HEX16(before.sr, after.sr);
    for (unsigned reg = 0u; reg < 8u; ++reg) {
        TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg],
                                after.address_registers[reg]);
        TEST_ASSERT_EQUAL_HEX32(before.data_registers[reg],
                                after.data_registers[reg]);
    }
    tearDown();
}

// Unobserved LEA neighbors stay unsupported: PEA (xxx).W and PEA (d16,A0);
// UM Rev. 9.1 Table 8-10 p. 8-8 gives PEA (d16,An) 16(2/2).
static void lea_absolute_short_neighbors_stay_unsupported(void) {
    static const uint16_t opcodes[] = {0x4878u, 0x4868u};
    for (size_t index = 0u; index < sizeof(opcodes) / sizeof(opcodes[0]); ++index) {
        setUp();
        create_cpu();
        uint8_t program[4];
        size_t length = 0u;
        emit_word(program, &length, opcodes[index]);
        emit_word(program, &length, 0x0124u);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, length));
        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(20));
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason, "neighbor");
        TEST_ASSERT_EQUAL_HEX16(opcodes[index], result.instruction_register);
        TEST_ASSERT_EQUAL_UINT(0u, (unsigned)memory.write_attempts);
        owned_cpu_state after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &after));
        TEST_ASSERT_EQUAL_HEX32(before.pc, after.pc);
        TEST_ASSERT_EQUAL_HEX16(before.sr, after.sr);
        for (unsigned reg = 0u; reg < 8u; ++reg) {
            TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg], after.address_registers[reg]);
            TEST_ASSERT_EQUAL_HEX32(before.data_registers[reg], after.data_registers[reg]);
        }
        tearDown();
    }
}

/* ADD.B (An)+,Dn (guest demanded, plan 05-22 rerun 19). Semantics: M68000
 * Family Programmer's Reference Manual ADD, pp. 4-3 to 4-5 (the source byte
 * read at (An) is added to the low byte of Dn, Dn[31:8] preserved; An
 * advances by 1, or by 2 for A7 to keep the stack word aligned, PRM section
 * 2.2.4 p. 2-6; X and C are the carry, N and Z from the byte, V on signed
 * overflow). Timing: MC68000 User's Manual Rev. 9.1 Table 8-4 (printed p.
 * 8-4) ADD byte <ea>,Dn 4(1/0)+ plus Table 8-1 (printed p. 8-2) (An)+ byte
 * 4(1/0) = 8(2/0). Bus-tally reconciliation: one opcode word read and one
 * byte read at the source address (2 reads, 0 writes), equal to Section 8. */
static void add_byte_postincrement_to_data_register_adds_in_8_cycles(void) {
    static const struct {
        uint8_t program[2];
        unsigned source;
        uint32_t pointer;
        uint8_t operand;
        unsigned destination;
        uint32_t before;
        uint16_t sr_before;
        uint32_t after;
        uint16_t sr_after;
        uint32_t pointer_after;
    } cases[] = {
        {{0xd0, 0x18}, 0u, UINT32_C(0x1e0), 0x7fu, 0u, UINT32_C(0x1234ab01), UINT16_C(0x2700),
         UINT32_C(0x1234ab80), UINT16_C(0x270a), UINT32_C(0x1e1)},
        {{0xd4, 0x19}, 1u, UINT32_C(0x1e1), 0xffu, 2u, UINT32_C(0xdead0001), UINT16_C(0x2700),
         UINT32_C(0xdead0000), UINT16_C(0x2715), UINT32_C(0x1e2)},
        {{0xd6, 0x1f}, 7u, UINT32_C(0x1e0), 0x10u, 3u, UINT32_C(0x00000010), UINT16_C(0x271f),
         UINT32_C(0x00000020), UINT16_C(0x2700), UINT32_C(0x1e2)},
    };
    for (size_t index = 0u; index < sizeof(cases) / sizeof(cases[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(cases[index].program, 2u));
        memory.rom[cases[index].pointer] = cases[index].operand;
        owned_cpu_state state;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
        state.address_registers[cases[index].source] = cases[index].pointer;
        if (cases[index].source == 7u) state.ssp = cases[index].pointer;
        state.data_registers[cases[index].destination] = cases[index].before;
        state.sr = cases[index].sr_before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
        const size_t reads_before = memory.reads;
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(8));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(8u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(1u, memory.reads - reads_before);
        TEST_ASSERT_EQUAL_UINT(1u, memory.byte_reads);
        TEST_ASSERT_EQUAL_HEX32(cases[index].pointer, memory.byte_read_addresses[0]);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        owned_cpu_observation observation;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
        TEST_ASSERT_EQUAL_HEX32(cases[index].after,
                                observation.data_registers[cases[index].destination]);
        TEST_ASSERT_EQUAL_HEX16(cases[index].sr_after, observation.sr);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102), observation.pc);
        TEST_ASSERT_EQUAL_HEX32(cases[index].pointer_after,
                                observation.address_registers[cases[index].source]);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* Unobserved neighbors of ADD.B (An)+,Dn stay unsupported with no side
 * effect: ADD.W (An)+,Dn; ADD.L (An)+,Dn; ADD.B (An),Dn; ADD.B -(An),Dn;
 * ADD.B Dn,(An)+; ADDA.W (An)+,An. */
static void add_byte_postincrement_neighbors_stay_unsupported(void) {
    static const struct {
        uint8_t program[2];
        const char *name;
    } neighbors[] = {
        {{0xd0, 0x58}, "ADD.W (A0)+,D0"},
        {{0xd0, 0x98}, "ADD.L (A0)+,D0"},
        {{0xd0, 0x10}, "ADD.B (A0),D0"},
        {{0xd0, 0x20}, "ADD.B -(A0),D0"},
        {{0xd1, 0x18}, "ADD.B D0,(A0)+"},
        {{0xd0, 0xd8}, "ADDA.W (A0)+,A0"},
    };
    for (size_t index = 0u; index < sizeof(neighbors) / sizeof(neighbors[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(neighbors[index].program, 2u));
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(32));
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason,
                                  neighbors[index].name);
        TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* Guest-observed ADD.B Dn,(d8,An,Xn). PRM §4 ADD, pp. 4-3 to 4-5, defines
 * byte addition and X/C/N/Z/V flags. MC68000 UM Rev. 9.1 Table 8-4 p. 8-4
 * gives ADD.B Dn to memory 8(1/1)+; Table 8-1 p. 8-2 adds 10(2/0) for a
 * brief indexed byte EA, totaling 18(3/1). Odd byte addresses are valid. */
static void add_byte_data_register_to_indexed_memory_covers_all_registers_and_index_forms(void) {
    static const uint8_t sources[8] = {
        UINT8_C(0x00), UINT8_C(0x01), UINT8_C(0x7f), UINT8_C(0x80),
        UINT8_C(0xff), UINT8_C(0xfe), UINT8_C(0x55), UINT8_C(0xaa)};
    static const uint8_t destinations[8] = {
        UINT8_C(0x00), UINT8_C(0x01), UINT8_C(0x7f), UINT8_C(0x80),
        UINT8_C(0xff), UINT8_C(0xfe), UINT8_C(0x55), UINT8_C(0xaa)};
    static const uint32_t index_values[8] = {
        UINT32_C(0x00000000), UINT32_C(0x0000007f), UINT32_C(0x00000080),
        UINT32_C(0x0000ffff), UINT32_C(0x00010001), UINT32_C(0x80000000),
        UINT32_C(0xffff0001), UINT32_C(0x1234ff81)};
    static const int8_t displacements[4] = {-128, -1, 0, 127};
    size_t case_index = 0u;
    for (unsigned source_register = 0u; source_register < 8u;
         ++source_register) {
        for (unsigned base_register = 0u; base_register < 8u;
             ++base_register) {
            for (unsigned index_register = 0u; index_register < 8u;
                 ++index_register) {
                for (unsigned index_is_address = 0u; index_is_address < 2u;
                     ++index_is_address) {
                    if (index_is_address != 0u &&
                        index_register == base_register)
                        continue;
                    for (unsigned index_is_long = 0u; index_is_long < 2u;
                         ++index_is_long) {
                        setUp();
                        create_cpu();
                        const int8_t displacement =
                            displacements[case_index % 4u];
                        const uint8_t encoded_index = (uint8_t)displacement;
                        const uint16_t extension = (uint16_t)(
                            (index_is_address != 0u ? UINT16_C(0x8000) : 0u) |
                            (uint16_t)(index_register << 12) |
                            (index_is_long != 0u ? UINT16_C(0x0800) : 0u) |
                            encoded_index);
                        uint8_t program[4];
                        size_t length = 0u;
                        emit_word(program, &length, (uint16_t)(
                            UINT16_C(0xd130) |
                            (uint16_t)(source_register << 9) |
                            base_register));
                        emit_word(program, &length, extension);
                        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                          reset_with_program(program, length));

                        owned_cpu_state before;
                        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                          owned_cpu_capture_state(cpu,
                                                                  &before));
                        for (unsigned reg = 0u; reg < 8u; ++reg) {
                            before.data_registers[reg] =
                                UINT32_C(0xa5c30000) | reg;
                            before.address_registers[reg] =
                                UINT32_C(0x0300) + (uint32_t)reg *
                                                       UINT32_C(0x20);
                        }
                        if (index_is_address != 0u)
                            before.address_registers[index_register] =
                                index_values[index_register];
                        else
                            before.data_registers[index_register] =
                                index_values[index_register];
                        before.data_registers[source_register] =
                            UINT32_C(0xface0000) | sources[source_register];
                        const uint32_t index_full = index_is_address != 0u
                            ? before.address_registers[index_register]
                            : before.data_registers[index_register];
                        const uint32_t index_value = index_is_long != 0u
                            ? index_full
                            : expected_sign_extend_word(
                                  (uint16_t)index_full);
                        const uint32_t target = case_index == 0u
                            ? UINT32_C(0x0181)
                            : UINT32_C(0x0180) +
                                  (uint32_t)(case_index % 127u);
                        before.address_registers[base_register] = target -
                            (uint32_t)(int32_t)displacement - index_value;
                        before.ssp = before.address_registers[7];
                        const uint16_t initial_flags = (uint16_t)(
                            UINT16_C(0x2700) | (uint16_t)(case_index & 0x1fu));
                        before.sr = initial_flags;
                        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                          owned_cpu_restore_state(cpu,
                                                                  &before));

                        const uint8_t destination =
                            destinations[case_index % 8u];
                        memory.rom[target] = destination;
                        if (target > 0u)
                            memory.rom[target - 1u] = UINT8_C(0x5a);
                        memory.rom[target + 1u] = UINT8_C(0xa5);
                        const uint8_t source = sources[source_register];
                        const uint16_t full_result =
                            (uint16_t)destination + (uint16_t)source;
                        const uint8_t result = (uint8_t)full_result;
                        uint16_t expected_sr =
                            (uint16_t)(initial_flags & UINT16_C(0xffe0));
                        if (result == 0u)
                            expected_sr = (uint16_t)(expected_sr |
                                                     UINT16_C(0x0004));
                        if ((result & UINT8_C(0x80)) != 0u)
                            expected_sr = (uint16_t)(expected_sr |
                                                     UINT16_C(0x0008));
                        if (((uint8_t)~(destination ^ source) &
                             (destination ^ result) & UINT8_C(0x80)) != 0u)
                            expected_sr = (uint16_t)(expected_sr |
                                                     UINT16_C(0x0002));
                        if (full_result > UINT8_MAX)
                            expected_sr = (uint16_t)(expected_sr |
                                                     UINT16_C(0x0011));

                        const size_t reads_before = memory.reads;
                        const size_t byte_reads_before = memory.byte_reads;
                        const owned_cpu_run_result run =
                            owned_cpu_run(cpu, UINT64_C(18));
                        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, run.reason);
                        TEST_ASSERT_EQUAL_UINT64(18u, run.elapsed_cycles);
                        TEST_ASSERT_EQUAL_UINT64(1u, run.instructions);
                        TEST_ASSERT_EQUAL_UINT(reads_before + 2u,
                                               memory.reads);
                        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100),
                            memory.read_addresses[reads_before]);
                        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102),
                            memory.read_addresses[reads_before + 1u]);
                        TEST_ASSERT_EQUAL_UINT(byte_reads_before + 1u,
                                               memory.byte_reads);
                        TEST_ASSERT_EQUAL_HEX32(target,
                            memory.byte_read_addresses[byte_reads_before]);
                        TEST_ASSERT_EQUAL_UINT(1u, memory.write_attempts);
                        TEST_ASSERT_EQUAL_UINT(1u, memory.successful_writes);
                        TEST_ASSERT_EQUAL_HEX32(target,
                                                memory.byte_write_addresses[0]);
                        TEST_ASSERT_EQUAL_HEX8(result,
                                               memory.byte_write_values[0]);
                        TEST_ASSERT_EQUAL_HEX8(result, memory.rom[target]);
                        TEST_ASSERT_EQUAL_HEX8(UINT8_C(0xa5),
                                               memory.rom[target + 1u]);
                        if (target > 0u)
                            TEST_ASSERT_EQUAL_HEX8(UINT8_C(0x5a),
                                                   memory.rom[target - 1u]);

                        owned_cpu_observation after;
                        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                          owned_cpu_observe(cpu, &after));
                        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104), after.pc);
                        TEST_ASSERT_EQUAL_HEX16(expected_sr, after.sr);
                        for (unsigned reg = 0u; reg < 8u; ++reg) {
                            TEST_ASSERT_EQUAL_HEX32(
                                before.data_registers[reg],
                                after.data_registers[reg]);
                            TEST_ASSERT_EQUAL_HEX32(
                                before.address_registers[reg],
                                after.address_registers[reg]);
                        }
                        TEST_ASSERT_EQUAL_HEX32(before.ssp, after.ssp);
                        tearDown();
                        ++case_index;
                    }
                }
            }
        }
    }
}

static void add_byte_data_register_to_indexed_memory_rejects_full_extension(void) {
    setUp();
    create_cpu();
    const uint8_t program[] = {0xd3u, 0x36u, 0x01u, 0x00u};
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      reset_with_program(program, sizeof(program)));
    owned_cpu_state before;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      owned_cpu_capture_state(cpu, &before));
    before.address_registers[6] = UINT32_C(0x0180);
    before.sr = UINT16_C(0x271f);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      owned_cpu_restore_state(cpu, &before));
    const size_t reads_before = memory.reads;
    const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(18));
    TEST_ASSERT_EQUAL(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason);
    TEST_ASSERT_EQUAL_UINT64(0u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(0u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(reads_before + 2u, memory.reads);
    TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
    TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
    owned_cpu_observation after;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      owned_cpu_observe(cpu, &after));
    TEST_ASSERT_EQUAL_HEX32(before.pc, after.pc);
    TEST_ASSERT_EQUAL_HEX16(before.sr, after.sr);
    for (unsigned reg = 0u; reg < 8u; ++reg) {
        TEST_ASSERT_EQUAL_HEX32(before.data_registers[reg],
                                after.data_registers[reg]);
        TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg],
                                after.address_registers[reg]);
    }
    tearDown();
}

static void add_byte_data_register_to_indexed_memory_neighbors_stay_unsupported(void) {
    static const uint8_t neighbors[][2] = {
        {0xd1u, 0x10u}, /* ADD.B D0,(A0) */
        {0xd1u, 0x28u}, /* ADD.B D0,(d16,A0) */
        {0xd1u, 0x70u}, /* ADD.W D0,(d8,A0,Xn) */
        {0x91u, 0x30u}, /* SUB.B D0,(d8,A0,Xn) */
    };
    for (size_t index = 0u;
         index < sizeof(neighbors) / sizeof(neighbors[0]); ++index) {
        setUp();
        assert_unobserved_encoding_has_no_side_effect(neighbors[index], 2u);
        tearDown();
    }
}

/* Selected guest-path extension: MC68000 ADD.L Dn,(d8,An,Xn). The brief
 * indexed destination contributes 14 clocks and ADD.L Dn-to-memory contributes
 * 12, per User's Manual Rev. 9.1 Tables 8-1 and 8-4 (pp. 8-2, 8-4): 26 clocks. */
static void add_long_data_register_to_indexed_memory_covers_all_registers_and_index_forms(void) {
    static const uint32_t values[8] = {
        UINT32_C(0x00000000), UINT32_C(0x00000001), UINT32_C(0x7fffffff),
        UINT32_C(0x80000000), UINT32_C(0xffffffff), UINT32_C(0xfffffffe),
        UINT32_C(0x55555555), UINT32_C(0xaaaaaaaa)};
    static const int8_t displacements[4] = {-128, -1, 0, 127};
    size_t case_index = 0u;
    for (unsigned source_register = 0u; source_register < 8u;
         ++source_register) {
        for (unsigned base_register = 0u; base_register < 8u;
             ++base_register) {
            for (unsigned index_register = 0u; index_register < 8u;
                 ++index_register) {
                for (unsigned index_is_address = 0u; index_is_address < 2u;
                     ++index_is_address) {
                    if (index_is_address != 0u &&
                        index_register == base_register)
                        continue;
                    for (unsigned index_is_long = 0u; index_is_long < 2u;
                         ++index_is_long) {
                        setUp();
                        create_cpu();
                        const int8_t displacement =
                            displacements[case_index % 4u];
                        const uint16_t extension = (uint16_t)(
                            (index_is_address != 0u ? UINT16_C(0x8000) : 0u) |
                            (uint16_t)(index_register << 12) |
                            (index_is_long != 0u ? UINT16_C(0x0800) : 0u) |
                            (uint8_t)displacement);
                        uint8_t program[4];
                        size_t length = 0u;
                        emit_word(program, &length, (uint16_t)(
                            UINT16_C(0xd1b0) |
                            (uint16_t)(source_register << 9) | base_register));
                        emit_word(program, &length, extension);
                        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                          reset_with_program(program, length));

                        owned_cpu_state before;
                        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                          owned_cpu_capture_state(cpu, &before));
                        for (unsigned reg = 0u; reg < 8u; ++reg) {
                            before.data_registers[reg] = values[reg];
                            before.address_registers[reg] =
                                UINT32_C(0x0300) + (uint32_t)reg * UINT32_C(0x20);
                        }
                        const uint32_t target = UINT32_C(0x0180) +
                            (uint32_t)(case_index % 60u) * UINT32_C(2);
                        before.address_registers[base_register] = target -
                            (uint32_t)(int32_t)displacement;
                        if (index_is_address != 0u)
                            before.address_registers[index_register] =
                                values[(index_register + 3u) % 8u];
                        else
                            before.data_registers[index_register] =
                                values[(index_register + 3u) % 8u];
                        const uint32_t index_full = index_is_address != 0u
                            ? before.address_registers[index_register]
                            : before.data_registers[index_register];
                        const uint32_t index_value = index_is_long != 0u
                            ? index_full
                            : expected_sign_extend_word((uint16_t)index_full);
                        before.address_registers[base_register] -= index_value;
                        before.ssp = before.address_registers[7];
                        const uint16_t initial_flags = (uint16_t)(
                            UINT16_C(0x2700) | (uint16_t)(case_index & 0x1fu));
                        before.sr = initial_flags;
                        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                          owned_cpu_restore_state(cpu, &before));

                        const uint32_t source = before.data_registers[source_register];
                        /* Make the arithmetic independent of zero-filled RAM. */
                        const uint32_t destination_pattern = values[(case_index + 5u) % 8u];
                        memory.rom[target] = (uint8_t)(destination_pattern >> 24);
                        memory.rom[target + 1u] = (uint8_t)(destination_pattern >> 16);
                        memory.rom[target + 2u] = (uint8_t)(destination_pattern >> 8);
                        memory.rom[target + 3u] = (uint8_t)destination_pattern;
                        const uint64_t full_sum =
                            (uint64_t)destination_pattern + source;
                        const uint32_t result = (uint32_t)full_sum;
                        uint16_t expected_sr = (uint16_t)(
                            initial_flags & UINT16_C(0xffe0));
                        if (result == 0u)
                            expected_sr = (uint16_t)(expected_sr | UINT16_C(0x0004));
                        if ((result & UINT32_C(0x80000000)) != 0u)
                            expected_sr = (uint16_t)(expected_sr | UINT16_C(0x0008));
                        if (((~(destination_pattern ^ source) &
                              (destination_pattern ^ result)) &
                             UINT32_C(0x80000000)) != 0u)
                            expected_sr = (uint16_t)(expected_sr | UINT16_C(0x0002));
                        if (full_sum > UINT32_MAX)
                            expected_sr = (uint16_t)(expected_sr | UINT16_C(0x0011));

                        const size_t reads_before = memory.reads;
                        const owned_cpu_run_result run =
                            owned_cpu_run(cpu, UINT64_C(26));
                        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, run.reason);
                        TEST_ASSERT_EQUAL_UINT64(26u, run.elapsed_cycles);
                        TEST_ASSERT_EQUAL_UINT64(1u, run.instructions);
                        TEST_ASSERT_EQUAL_UINT(reads_before + 4u, memory.reads);
                        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100),
                            memory.read_addresses[reads_before]);
                        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102),
                            memory.read_addresses[reads_before + 1u]);
                        TEST_ASSERT_EQUAL_HEX32(target,
                            memory.read_addresses[reads_before + 2u]);
                        TEST_ASSERT_EQUAL_HEX32(target + UINT32_C(2),
                            memory.read_addresses[reads_before + 3u]);
                        TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
                        TEST_ASSERT_EQUAL_UINT(2u, memory.write_attempts);
                        TEST_ASSERT_EQUAL_UINT(2u, memory.successful_writes);
                        TEST_ASSERT_EQUAL_HEX32(target, memory.write_addresses[0]);
                        TEST_ASSERT_EQUAL_HEX32(target + UINT32_C(2),
                                                memory.write_addresses[1]);
                        TEST_ASSERT_EQUAL_HEX16((uint16_t)(result >> 16),
                                                memory.write_values[0]);
                        TEST_ASSERT_EQUAL_HEX16((uint16_t)result,
                                                memory.write_values[1]);

                        owned_cpu_observation after;
                        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                          owned_cpu_observe(cpu, &after));
                        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104), after.pc);
                        TEST_ASSERT_EQUAL_HEX16(expected_sr, after.sr);
                        for (unsigned reg = 0u; reg < 8u; ++reg) {
                            TEST_ASSERT_EQUAL_HEX32(before.data_registers[reg],
                                                    after.data_registers[reg]);
                            TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg],
                                                    after.address_registers[reg]);
                        }
                        TEST_ASSERT_EQUAL_HEX32(before.ssp, after.ssp);
                        tearDown();
                        ++case_index;
                    }
                }
            }
        }
    }
}

static void add_long_data_register_to_indexed_memory_odd_address_takes_vector_three_before_operand_read(void) {
    const uint8_t program[] = {0xd1, 0xb0, 0x00, 0x01};
    setUp();
    create_cpu();
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      reset_with_program(program, sizeof(program)));
    set_vector(12u, UINT32_C(0x0140));
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.address_registers[0] = UINT32_C(0x0180);
    state.address_registers[7] = UINT32_C(0x01f0);
    state.ssp = UINT32_C(0x01f0);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    const size_t reads_before = memory.reads;
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(50));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(50u, result.elapsed_cycles);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_UINT8(3u, observation.last_exception_vector);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x0140), observation.pc);
    for (size_t i = reads_before; i < memory.reads && i < ROM_SIZE; ++i) {
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x0181), memory.read_addresses[i]);
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x0182), memory.read_addresses[i]);
    }
    tearDown();
}

static void add_long_data_register_to_indexed_memory_full_extension_and_neighbors_stay_unsupported(void) {
    static const uint8_t full_extension[] = {0xd1, 0xb0, 0x01, 0x00};
    static const uint8_t neighbors[][4] = {
        {0xd1, 0x90, 0x00, 0x00}, /* ADD.L D0,(A0) */
        {0xd1, 0xa8, 0x00, 0x00}, /* ADD.L D0,(d16,A0) */
        {0xd1, 0x70, 0x00, 0x00}, /* ADD.W D0,(d8,A0,Xn) */
        {0x91, 0xb0, 0x00, 0x00}, /* SUB.L D0,(d8,A0,Xn) */
    };
    setUp();
    create_cpu();
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      reset_with_program(full_extension, sizeof(full_extension)));
    const size_t reads_before = memory.reads;
    const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(26));
    TEST_ASSERT_EQUAL(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason);
    TEST_ASSERT_EQUAL_UINT64(0u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(0u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(reads_before + 2u, memory.reads);
    TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
    TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
    tearDown();
    for (size_t index = 0u;
         index < sizeof(neighbors) / sizeof(neighbors[0]); ++index) {
        setUp();
        assert_unobserved_encoding_has_no_side_effect(neighbors[index], 4u);
        tearDown();
    }
}

/* SUB.B (An),Dn subtracts the byte source and preserves Dn[31:8]. The MC68000
 * UM Rev. 9.1 Table 8-4 p. 8-4 gives 4(1/0)+; Table 8-1 p. 8-2 adds 4(1/0)
 * for (An), totaling 8 clocks and one byte operand read. */
static void sub_byte_address_indirect_to_data_register_covers_registers_and_odd_addresses(void) {
    static const uint8_t values[8] = {
        UINT8_C(0x00), UINT8_C(0x01), UINT8_C(0x7f), UINT8_C(0x80),
        UINT8_C(0xff), UINT8_C(0xfe), UINT8_C(0x55), UINT8_C(0xaa)};
    size_t case_index = 0u;
    for (unsigned source_register = 0u; source_register < 8u;
         ++source_register) {
        for (unsigned destination_register = 0u; destination_register < 8u;
             ++destination_register) {
            setUp();
            create_cpu();
            uint8_t program[2];
            size_t length = 0u;
            emit_word(program, &length, (uint16_t)(
                UINT16_C(0x9010) | (uint16_t)(destination_register << 9) |
                source_register));
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              reset_with_program(program, length));
            owned_cpu_state before;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_capture_state(cpu, &before));
            for (unsigned reg = 0u; reg < 8u; ++reg) {
                before.data_registers[reg] = UINT32_C(0xa5c30000) | reg;
                before.address_registers[reg] =
                    UINT32_C(0x0300) + (uint32_t)reg * UINT32_C(0x20);
            }
            const uint32_t target = UINT32_C(0x0181) +
                (uint32_t)(case_index % 64u);
            before.address_registers[source_register] = target;
            before.ssp = before.address_registers[7];
            const uint8_t destination = values[(case_index + 3u) % 8u];
            const uint8_t source = values[case_index % 8u];
            before.data_registers[destination_register] =
                UINT32_C(0xface0000) | ((uint32_t)destination << 8) | destination;
            const uint16_t initial_flags = (uint16_t)(
                UINT16_C(0x2700) | (uint16_t)(case_index & 0x1fu));
            before.sr = initial_flags;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_restore_state(cpu, &before));
            memory.rom[target] = source;
            const uint16_t full_difference =
                (uint16_t)destination - (uint16_t)source;
            const uint8_t result = (uint8_t)full_difference;
            uint16_t expected_sr = (uint16_t)(
                initial_flags & UINT16_C(0xffe0));
            if (result == 0u)
                expected_sr = (uint16_t)(expected_sr | UINT16_C(0x0004));
            if ((result & UINT8_C(0x80)) != 0u)
                expected_sr = (uint16_t)(expected_sr | UINT16_C(0x0008));
            if (((destination ^ source) & (destination ^ result) &
                 UINT8_C(0x80)) != 0u)
                expected_sr = (uint16_t)(expected_sr | UINT16_C(0x0002));
            if (source > destination)
                expected_sr = (uint16_t)(expected_sr | UINT16_C(0x0011));

            const size_t reads_before = memory.reads;
            const size_t byte_reads_before = memory.byte_reads;
            const owned_cpu_run_result run = owned_cpu_run(cpu, UINT64_C(8));
            TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, run.reason);
            TEST_ASSERT_EQUAL_UINT64(8u, run.elapsed_cycles);
            TEST_ASSERT_EQUAL_UINT64(1u, run.instructions);
            TEST_ASSERT_EQUAL_UINT(reads_before + 1u, memory.reads);
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100),
                                    memory.read_addresses[reads_before]);
            TEST_ASSERT_EQUAL_UINT(byte_reads_before + 1u, memory.byte_reads);
            TEST_ASSERT_EQUAL_HEX32(target,
                                    memory.byte_read_addresses[byte_reads_before]);
            TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
            owned_cpu_observation after;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102), after.pc);
            TEST_ASSERT_EQUAL_HEX16(expected_sr, after.sr);
            for (unsigned reg = 0u; reg < 8u; ++reg) {
                const uint32_t expected_data = reg == destination_register
                    ? ((before.data_registers[reg] & UINT32_C(0xffffff00)) |
                       result)
                    : before.data_registers[reg];
                TEST_ASSERT_EQUAL_HEX32(expected_data, after.data_registers[reg]);
                TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg],
                                        after.address_registers[reg]);
            }
            TEST_ASSERT_EQUAL_HEX32(before.ssp, after.ssp);
            tearDown();
            ++case_index;
        }
    }
}

/* SUB.B Dm,Dn is the Dn-destination form with data-register direct source.
 * MC68000 UM Rev. 9.1 Table 8-4 p. 8-4 gives 4(1/0)+; Dn source EA adds no
 * clocks. PRM §4 SUB p. 4-174 defines destination minus source and flags. */
static void sub_byte_data_register_to_data_register_covers_registers_and_flags(void) {
    static const uint8_t values[8] = {
        UINT8_C(0x00), UINT8_C(0x01), UINT8_C(0x7f), UINT8_C(0x80),
        UINT8_C(0xff), UINT8_C(0xfe), UINT8_C(0x55), UINT8_C(0xaa)};
    size_t case_index = 0u;
    for (unsigned source_register = 0u; source_register < 8u;
         ++source_register) {
        for (unsigned destination_register = 0u; destination_register < 8u;
             ++destination_register) {
            setUp();
            create_cpu();
            uint8_t program[2];
            size_t length = 0u;
            emit_word(program, &length, (uint16_t)(
                UINT16_C(0x9000) | (uint16_t)(destination_register << 9) |
                source_register));
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              reset_with_program(program, length));
            owned_cpu_state before;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_capture_state(cpu, &before));
            for (unsigned reg = 0u; reg < 8u; ++reg)
                before.data_registers[reg] = UINT32_C(0xface0000) | reg;
            const uint8_t source = values[case_index % 8u];
            const uint8_t destination = source_register == destination_register
                ? source : values[(case_index + 3u) % 8u];
            before.data_registers[source_register] =
                (before.data_registers[source_register] & UINT32_C(0xffffff00)) |
                source;
            before.data_registers[destination_register] =
                (before.data_registers[destination_register] & UINT32_C(0xffffff00)) |
                destination;
            const uint16_t initial_flags = (uint16_t)(
                UINT16_C(0x2700) | (uint16_t)(case_index & 0x1fu));
            before.sr = initial_flags;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_restore_state(cpu, &before));
            const uint8_t result = (uint8_t)((uint16_t)destination -
                                             (uint16_t)source);
            uint16_t expected_sr = (uint16_t)(
                initial_flags & UINT16_C(0xffe0));
            if (result == 0u)
                expected_sr = (uint16_t)(expected_sr | UINT16_C(0x0004));
            if ((result & UINT8_C(0x80)) != 0u)
                expected_sr = (uint16_t)(expected_sr | UINT16_C(0x0008));
            if (((destination ^ source) & (destination ^ result) &
                 UINT8_C(0x80)) != 0u)
                expected_sr = (uint16_t)(expected_sr | UINT16_C(0x0002));
            if (source > destination)
                expected_sr = (uint16_t)(expected_sr | UINT16_C(0x0011));

            const size_t reads_before = memory.reads;
            const size_t byte_reads_before = memory.byte_reads;
            const size_t writes_before = memory.write_attempts;
            const owned_cpu_run_result run = owned_cpu_run(cpu, UINT64_C(4));
            TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, run.reason);
            TEST_ASSERT_EQUAL_UINT64(4u, run.elapsed_cycles);
            TEST_ASSERT_EQUAL_UINT64(1u, run.instructions);
            TEST_ASSERT_EQUAL_UINT(reads_before + 1u, memory.reads);
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100),
                                    memory.read_addresses[reads_before]);
            TEST_ASSERT_EQUAL_UINT(byte_reads_before, memory.byte_reads);
            TEST_ASSERT_EQUAL_UINT(writes_before, memory.write_attempts);
            owned_cpu_observation after;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102), after.pc);
            TEST_ASSERT_EQUAL_HEX16(expected_sr, after.sr);
            for (unsigned reg = 0u; reg < 8u; ++reg) {
                const uint32_t expected_data = reg == destination_register
                    ? ((before.data_registers[reg] & UINT32_C(0xffffff00)) |
                       result)
                    : before.data_registers[reg];
                TEST_ASSERT_EQUAL_HEX32(expected_data,
                                        after.data_registers[reg]);
                TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg],
                                        after.address_registers[reg]);
            }
            TEST_ASSERT_EQUAL_HEX32(before.ssp, after.ssp);
            tearDown();
            ++case_index;
        }
    }
}

static void sub_byte_data_register_to_data_register_neighbors_stay_unsupported(void) {
    static const uint8_t neighbors[][2] = {
        {0x90u, 0x40u}, /* SUB.W D0,D0 */
        {0x90u, 0x80u}, /* SUB.L D0,D0 */
    };
    for (size_t index = 0u;
         index < sizeof(neighbors) / sizeof(neighbors[0]); ++index) {
        setUp();
        assert_unobserved_encoding_has_no_side_effect(neighbors[index], 2u);
        tearDown();
    }
}

static void sub_byte_address_indirect_neighbors_stay_unsupported(void) {
    static const uint8_t neighbors[][2] = {
        {0x90, 0x40}, /* SUB.W (An),Dn */
        {0x90, 0x80}, /* SUB.L (An),Dn */
        {0x90, 0x18}, /* SUB.B (An)+,Dn */
        {0x90, 0x20}, /* SUB.B -(An),Dn */
        {0x90, 0x28}, /* SUB.B (d16,An),Dn */
        {0x90, 0x30}, /* SUB.B (d8,An,Xn),Dn */
        {0x91, 0x10}, /* SUB.B Dn,(An) */
    };
    for (size_t index = 0u;
         index < sizeof(neighbors) / sizeof(neighbors[0]); ++index) {
        setUp();
        assert_unobserved_encoding_has_no_side_effect(neighbors[index], 2u);
        tearDown();
    }
}

/* Guest-observed encoding (05-11): MOVEA.L (d8,PC,Xn),An. */
/* Guest-observed encoding: MOVEA.L (xxx).W,An. The absolute-short extension
 * is sign-extended; long reads are high word then low word; flags are intact.
 * UM Rev. 9.1 Table 8-3 (printed p. 8-3) gives the long move timing. */
static void movea_long_absolute_short_loads_all_address_registers(void) {
    create_cpu();
    uint8_t program[32];
    size_t program_size = 0u;
    for (unsigned reg = 0u; reg < 8u; ++reg) {
        emit_word(program, &program_size,
                  (uint16_t)(UINT16_C(0x2078) | (uint16_t)(reg << 9)));
        emit_word(program, &program_size, UINT16_C(0x0180));
    }
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, program_size));
    const uint32_t value = UINT32_C(0x89abcdef);
    memcpy(memory.rom + 0x180, (const uint8_t[]){0x89, 0xab, 0xcd, 0xef}, 4u);
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.sr = UINT16_C(0x271f);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));

    const size_t reads_before = memory.reads;
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(128));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(128u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(8u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(32u, memory.reads - reads_before);
    TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
    TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
    for (unsigned reg = 0u; reg < 8u; ++reg) {
        const size_t first_read = reads_before + reg * 4u;
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100) + reg * 4u,
                                memory.read_addresses[first_read]);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102) + reg * 4u,
                                memory.read_addresses[first_read + 1u]);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x180),
                                memory.read_addresses[first_read + 2u]);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x182),
                                memory.read_addresses[first_read + 3u]);
    }
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    for (unsigned reg = 0u; reg < 8u; ++reg)
        TEST_ASSERT_EQUAL_HEX32(value, observation.address_registers[reg]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x271f), observation.sr);

    /* An odd longword EA enters vector 3 before reading its operand. */
    const uint8_t odd_program[] = {0x20, 0x78, 0x01, 0x81};
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      reset_with_program(odd_program, sizeof(odd_program)));
    set_vector(12u, UINT32_C(0x140));
    TEST_ASSERT_EQUAL_HEX8(UINT8_C(0x00), memory.rom[12u]);
    TEST_ASSERT_EQUAL_HEX8(UINT8_C(0x00), memory.rom[13u]);
    TEST_ASSERT_EQUAL_HEX8(UINT8_C(0x01), memory.rom[14u]);
    TEST_ASSERT_EQUAL_HEX8(UINT8_C(0x40), memory.rom[15u]);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.address_registers[0] = UINT32_C(0x12345678);
    state.sr = UINT16_C(0x271f);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    const size_t odd_reads_before = memory.reads;
    result = owned_cpu_run(cpu, UINT64_C(50));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(50u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(0u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(4u, memory.reads - odd_reads_before);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(12),
                            memory.read_addresses[odd_reads_before + 2u]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(14),
                            memory.read_addresses[odd_reads_before + 3u]);
    TEST_ASSERT_EQUAL_UINT(7u, memory.write_attempts);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_UINT8(3u, observation.last_exception_vector);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x140), observation.pc);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x12345678), observation.address_registers[0]);

    /* Absolute-short addresses with bit 15 set sign-extend before the read. */
    const uint8_t negative_program[] = {0x20, 0x78, 0xff, 0x80};
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(
        negative_program, sizeof(negative_program)));
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.address_registers[0] = UINT32_C(0x12345678);
    state.sr = UINT16_C(0x271f);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    const size_t negative_reads_before = memory.reads;
    result = owned_cpu_run(cpu, UINT64_C(16));
    TEST_ASSERT_EQUAL(OWNED_CPU_HOST_FAULT, result.reason);
    TEST_ASSERT_EQUAL_UINT(3u, memory.reads - negative_reads_before);
    /* The logical EA sign-extends to $ffffff80; the MC68000 bus presents
     * only its low 24 address bits to the callback. */
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x00ffff80),
                            memory.read_addresses[negative_reads_before + 2u]);
    /* The unmapped high address makes the instance terminal; observation is
     * deliberately unavailable after a host callback fault. */
    TEST_ASSERT_EQUAL(OWNED_CPU_HOST_FAULT, owned_cpu_observe(cpu, &observation));
}

static void movea_absolute_short_neighbors_stay_unsupported(void) {
    static const struct {
        uint8_t program[6];
        const char *name;
    } neighbors[] = {
        {{0x30, 0x78, 0x01, 0x80, 0x00, 0x00}, "MOVEA.W (xxx).W,A0"},
        {{0x20, 0x79, 0x00, 0x00, 0x01, 0x80}, "MOVEA.L (xxx).L,A0"},
        {{0x20, 0x38, 0x01, 0x80, 0x00, 0x00}, "MOVE.L (xxx).W,D0"},
    };
    for (size_t index = 0u; index < sizeof(neighbors) / sizeof(neighbors[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          reset_with_program(neighbors[index].program, 6u));
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(32));
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason,
                                  neighbors[index].name);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* Guest-observed (05-02 task 2): MOVEA.L (d8,An,Xn),An. UM Rev. 9.1
 * Table 8-3 p. 8-3 gives 18(4/0); PRM §2.2.7 defines the brief indexed EA. */
static void movea_long_address_index_loads_every_base_and_destination(void) {
    for (unsigned base_register = 0u; base_register < 8u; ++base_register) {
        for (unsigned destination_register = 0u; destination_register < 8u;
             ++destination_register) {
            memset(&memory, 0, sizeof(memory));
            create_cpu();
            uint8_t program[4];
            size_t length = 0u;
            emit_word(program, &length,
                      (uint16_t)(UINT16_C(0x2070) |
                          (uint16_t)(destination_register << 9) |
                          (uint16_t)base_register));
            emit_word(program, &length, UINT16_C(0x00fc)); /* D0.W - 4 */
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              reset_with_program(program, length));
            owned_cpu_state before;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_capture_state(cpu, &before));
            before.address_registers[base_register] =
                UINT32_C(0x0140) + (uint32_t)(base_register * 0x08u);
            before.ssp = before.address_registers[7];
            before.data_registers[0] = UINT32_C(0x10);
            before.sr = UINT16_C(0x271f);
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_restore_state(cpu, &before));
            const uint32_t address = before.address_registers[base_register] +
                                     UINT32_C(0x10) - UINT32_C(4);
            const uint32_t value = UINT32_C(0x89abcdef);
            memory.rom[address] = (uint8_t)(value >> 24);
            memory.rom[address + 1u] = (uint8_t)(value >> 16);
            memory.rom[address + 2u] = (uint8_t)(value >> 8);
            memory.rom[address + 3u] = (uint8_t)value;
            const size_t reads_before = memory.reads;
            const owned_cpu_run_result result = owned_cpu_run(cpu, 18u);
            TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
            TEST_ASSERT_EQUAL_UINT64(18u, result.elapsed_cycles);
            TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
            TEST_ASSERT_EQUAL_UINT(4u, memory.reads - reads_before);
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100),
                                    memory.read_addresses[reads_before]);
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102),
                                    memory.read_addresses[reads_before + 1u]);
            TEST_ASSERT_EQUAL_HEX32(address,
                                    memory.read_addresses[reads_before + 2u]);
            TEST_ASSERT_EQUAL_HEX32(address + 2u,
                                    memory.read_addresses[reads_before + 3u]);
            TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
            owned_cpu_observation after;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_observe(cpu, &after));
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104), after.pc);
            TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x271f), after.sr);
            for (unsigned reg = 0u; reg < 8u; ++reg) {
                TEST_ASSERT_EQUAL_HEX32(
                    reg == destination_register ? value :
                    before.address_registers[reg], after.address_registers[reg]);
                TEST_ASSERT_EQUAL_HEX32(before.data_registers[reg],
                                        after.data_registers[reg]);
            }
            if (destination_register == 7u)
                TEST_ASSERT_EQUAL_HEX32(value, after.ssp);
            else
                TEST_ASSERT_EQUAL_HEX32(before.ssp, after.ssp);
            owned_cpu_destroy(cpu);
            cpu = NULL;
        }
    }
}

static void movea_long_address_index_sign_extends_and_selects_index_size(void) {
    static const struct {
        uint8_t base_register;
        uint8_t destination_register;
        uint8_t index_register;
        uint16_t index_flags;
        uint8_t displacement;
        uint32_t base_value;
        uint32_t index_value;
    } cases[] = {
        {0u, 3u, 0u, 0u, 0xfcu, UINT32_C(0x0140), UINT32_C(0x0000fff0)},
        {1u, 1u, 1u, UINT16_C(0x1800), 0x08u, UINT32_C(0x0160), UINT32_C(0x20)},
        {2u, 4u, 4u, UINT16_C(0xc000), 0x04u, UINT32_C(0x0180), UINT32_C(0x1234fff0)},
        {3u, 5u, 5u, UINT16_C(0xd800), 0xfcu, UINT32_C(0x01a0), UINT32_C(0x20)},
    };
    for (size_t index = 0u; index < sizeof(cases) / sizeof(cases[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        uint8_t program[4];
        size_t length = 0u;
        emit_word(program, &length,
                  (uint16_t)(UINT16_C(0x2070) |
                      (uint16_t)(cases[index].destination_register << 9) |
                      (uint16_t)cases[index].base_register));
        emit_word(program, &length,
                  (uint16_t)(cases[index].index_flags |
                             cases[index].displacement));
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, length));
        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
        before.address_registers[cases[index].base_register] = cases[index].base_value;
        if ((cases[index].index_flags & UINT16_C(0x8000)) != 0u)
            before.address_registers[cases[index].index_register] = cases[index].index_value;
        else
            before.data_registers[cases[index].index_register] = cases[index].index_value;
        before.sr = UINT16_C(0x271f);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));
        const uint32_t full_index = cases[index].index_value;
        const uint32_t selected_index =
            (cases[index].index_flags & UINT16_C(0x0800)) != 0u
                ? full_index
                : expected_sign_extend_word((uint16_t)full_index);
        const uint32_t address = cases[index].base_value + selected_index +
                                 (uint32_t)(int32_t)(int8_t)cases[index].displacement;
        const uint32_t value = UINT32_C(0x76543210) + (uint32_t)index;
        memory.rom[address] = (uint8_t)(value >> 24);
        memory.rom[address + 1u] = (uint8_t)(value >> 16);
        memory.rom[address + 2u] = (uint8_t)(value >> 8);
        memory.rom[address + 3u] = (uint8_t)value;
        const size_t reads_before = memory.reads;
        const owned_cpu_run_result result = owned_cpu_run(cpu, 18u);
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(18u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(4u, memory.reads - reads_before);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        owned_cpu_observation after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
        TEST_ASSERT_EQUAL_HEX32(value,
            after.address_registers[cases[index].destination_register]);
        TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x271f), after.sr);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

static void movea_long_address_index_odd_address_enters_vector_three(void) {
    create_cpu();
    const uint8_t program[] = {0x26u, 0x70u, 0x00u, 0x00u};
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    set_vector(12u, UINT32_C(0x140));
    owned_cpu_state before;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
    before.address_registers[0] = UINT32_C(0x401);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));
    const size_t reads_before = memory.reads;
    const owned_cpu_run_result result = owned_cpu_run(cpu, 50u);
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    owned_cpu_observation after;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
    TEST_ASSERT_EQUAL_UINT8(3u, after.last_exception_vector);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x140), after.pc);
    for (size_t i = reads_before; i < memory.reads && i < ROM_SIZE; ++i) {
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x401), memory.read_addresses[i]);
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x403), memory.read_addresses[i]);
    }
}

static void movea_long_address_index_neighbors_stay_unsupported(void) {
    static const uint8_t programs[][4] = {
        {0x36u, 0x70u, 0x00u, 0x00u}, /* MOVEA.W (d8,A0,Xn),A3 */
        {0x26u, 0x30u, 0x00u, 0x00u}, /* MOVE.L (d8,A0,Xn),D3 */
        {0x26u, 0x70u, 0x07u, 0x00u}, /* reserved/full-format extension bits */
    };
    for (size_t i = 0u; i < sizeof(programs) / sizeof(programs[0]); ++i) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          reset_with_program(programs[i], sizeof(programs[i])));
        const owned_cpu_run_result result = owned_cpu_run(cpu, 32u);
        TEST_ASSERT_EQUAL(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason);
        TEST_ASSERT_EQUAL_UINT64(0u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(0u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* Guest-observed (05-02 task 2): MOVEA.L (An),An. UM Rev. 9.1 Table 8-3
 * p. 8-3 gives (An) long source to An 12(3/0); flags are unchanged. */
static void movea_long_address_indirect_loads_all_registers(void) {
    for (unsigned source_register = 0u; source_register < 8u; ++source_register) {
        for (unsigned destination_register = 0u; destination_register < 8u;
             ++destination_register) {
            memset(&memory, 0, sizeof(memory));
            create_cpu();
            const uint16_t opcode = (uint16_t)(UINT16_C(0x2050) |
                (uint16_t)(destination_register << 9) | (uint16_t)source_register);
            const uint8_t program[] = {
                (uint8_t)(opcode >> 8), (uint8_t)opcode};
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              reset_with_program(program, sizeof(program)));
            owned_cpu_state before;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_capture_state(cpu, &before));
            before.address_registers[source_register] =
                UINT32_C(0x0140) + (uint32_t)(source_register * 0x08u);
            before.ssp = before.address_registers[7];
            before.sr = UINT16_C(0x271f);
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_restore_state(cpu, &before));
            const uint32_t address = before.address_registers[source_register];
            const uint32_t value = UINT32_C(0x89abcdef);
            memory.rom[address] = (uint8_t)(value >> 24);
            memory.rom[address + 1u] = (uint8_t)(value >> 16);
            memory.rom[address + 2u] = (uint8_t)(value >> 8);
            memory.rom[address + 3u] = (uint8_t)value;
            const size_t reads_before = memory.reads;
            const owned_cpu_run_result result = owned_cpu_run(cpu, 12u);
            TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
            TEST_ASSERT_EQUAL_UINT64(12u, result.elapsed_cycles);
            TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
            TEST_ASSERT_EQUAL_UINT(3u, memory.reads - reads_before);
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100),
                                    memory.read_addresses[reads_before]);
            TEST_ASSERT_EQUAL_HEX32(address,
                                    memory.read_addresses[reads_before + 1u]);
            TEST_ASSERT_EQUAL_HEX32(address + 2u,
                                    memory.read_addresses[reads_before + 2u]);
            TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
            owned_cpu_observation after;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_observe(cpu, &after));
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102), after.pc);
            TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x271f), after.sr);
            for (unsigned reg = 0u; reg < 8u; ++reg) {
                TEST_ASSERT_EQUAL_HEX32(
                    reg == destination_register ? value :
                    before.address_registers[reg], after.address_registers[reg]);
                TEST_ASSERT_EQUAL_HEX32(before.data_registers[reg],
                                        after.data_registers[reg]);
            }
            if (destination_register == 7u)
                TEST_ASSERT_EQUAL_HEX32(value, after.ssp);
            else
                TEST_ASSERT_EQUAL_HEX32(before.ssp, after.ssp);
            owned_cpu_destroy(cpu);
            cpu = NULL;
        }
    }
}

static void movea_long_address_indirect_odd_address_enters_vector_three(void) {
    create_cpu();
    const uint8_t program[] = {0x20u, 0x50u}; /* MOVEA.L (A0),A0 */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      reset_with_program(program, sizeof(program)));
    set_vector(12u, UINT32_C(0x140));
    owned_cpu_state before;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
    before.address_registers[0] = UINT32_C(0x141);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));
    const size_t reads_before = memory.reads;
    const owned_cpu_run_result result = owned_cpu_run(cpu, 50u);
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    owned_cpu_observation after;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
    TEST_ASSERT_EQUAL_UINT8(3u, after.last_exception_vector);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x140), after.pc);
    for (size_t i = reads_before; i < memory.reads && i < ROM_SIZE; ++i) {
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x141), memory.read_addresses[i]);
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x143), memory.read_addresses[i]);
    }
}

static void movea_long_address_indirect_neighbors_stay_unsupported(void) {
    static const uint8_t programs[][2] = {
        {0x30u, 0x50u}, /* MOVEA.W (A0),A0 */
        {0x20u, 0x10u}, /* MOVE.L (A0),D0 */
        {0x20u, 0x60u}, /* MOVEA.L -(A0),A0 */
    };
    for (size_t i = 0u; i < sizeof(programs) / sizeof(programs[0]); ++i) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          reset_with_program(programs[i], sizeof(programs[i])));
        const owned_cpu_run_result result = owned_cpu_run(cpu, 32u);
        TEST_ASSERT_EQUAL(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason);
        TEST_ASSERT_EQUAL_UINT64(0u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* Guest-observed (05-02 task 2): MOVEA.L (d16,An),An. Motorola PRM §2.2.5
 * defines signed displacement from the base register; §4 MOVEA, pp. 4-119–
 * 4-120 preserves condition codes. UM Rev. 9.1 Table 8-3 p. 8-3 gives
 * 16(4/0), including opcode/extension and two operand-word reads. */
static void movea_long_displacement_loads_every_base_and_destination(void) {
    for (unsigned source_register = 0u; source_register < 8u; ++source_register) {
        for (unsigned destination_register = 0u; destination_register < 8u;
             ++destination_register) {
            memset(&memory, 0, sizeof(memory));
            create_cpu();
            uint8_t program[4];
            size_t length = 0u;
            emit_word(program, &length,
                      (uint16_t)(UINT16_C(0x2068) |
                          (uint16_t)(destination_register << 9) |
                          (uint16_t)source_register));
            const int16_t displacement =
                ((source_register + destination_register) & 1u) == 0u
                    ? INT16_C(32) : INT16_C(-32);
            emit_word(program, &length, (uint16_t)displacement);
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              reset_with_program(program, length));

            owned_cpu_state before;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_capture_state(cpu, &before));
            for (unsigned reg = 0u; reg < 8u; ++reg) {
                before.address_registers[reg] =
                    UINT32_C(0x500) + (uint32_t)(reg * 0x20u);
                before.data_registers[reg] =
                    UINT32_C(0x10203040) + (uint32_t)reg;
            }
            const uint32_t target = UINT32_C(0x180) +
                (uint32_t)(source_register * 8u + destination_register * 4u);
            before.address_registers[source_register] =
                target - (uint32_t)(int32_t)displacement;
            before.ssp = before.address_registers[7];
            before.sr = UINT16_C(0x271f);
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_restore_state(cpu, &before));

            const uint32_t value = UINT32_C(0x80000000) |
                (uint32_t)(source_register << 24) |
                (uint32_t)(destination_register << 16) | UINT32_C(0x1234);
            memory.rom[target] = (uint8_t)(value >> 24);
            memory.rom[target + 1u] = (uint8_t)(value >> 16);
            memory.rom[target + 2u] = (uint8_t)(value >> 8);
            memory.rom[target + 3u] = (uint8_t)value;

            const size_t reads_before = memory.reads;
            const owned_cpu_run_result result = owned_cpu_run(cpu, 16u);
            TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
            TEST_ASSERT_EQUAL_UINT64(16u, result.elapsed_cycles);
            TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
            TEST_ASSERT_EQUAL_UINT(4u, memory.reads - reads_before);
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100),
                                    memory.read_addresses[reads_before]);
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102),
                                    memory.read_addresses[reads_before + 1u]);
            TEST_ASSERT_EQUAL_HEX32(target,
                                    memory.read_addresses[reads_before + 2u]);
            TEST_ASSERT_EQUAL_HEX32(target + 2u,
                                    memory.read_addresses[reads_before + 3u]);
            TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);

            owned_cpu_observation after;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_observe(cpu, &after));
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104), after.pc);
            TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x271f), after.sr);
            for (unsigned reg = 0u; reg < 8u; ++reg) {
                TEST_ASSERT_EQUAL_HEX32(
                    reg == destination_register ? value :
                    before.address_registers[reg], after.address_registers[reg]);
                TEST_ASSERT_EQUAL_HEX32(before.data_registers[reg],
                                        after.data_registers[reg]);
            }
            if (destination_register == 7u)
                TEST_ASSERT_EQUAL_HEX32(value, after.ssp);
            else
                TEST_ASSERT_EQUAL_HEX32(before.ssp, after.ssp);
            owned_cpu_destroy(cpu);
            cpu = NULL;
        }
    }
}

static void movea_long_displacement_odd_source_enters_vector_three_before_operand_read(void) {
    create_cpu();
    const uint8_t program[] = {
        0x22u, 0x68u, 0x00u, 0x01u}; /* MOVEA.L (1,A0),A1 */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    set_vector(12u, UINT32_C(0x140)); /* vector 3 table byte offset */
    owned_cpu_state before;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
    before.address_registers[0] = UINT32_C(0x180);
    before.address_registers[1] = UINT32_C(0x777);
    before.ssp = before.address_registers[7];
    before.sr = UINT16_C(0x271f);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));

    const size_t reads_before = memory.reads;
    const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(50));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(50u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(0u, result.instructions);
    owned_cpu_observation after;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
    TEST_ASSERT_EQUAL_UINT8(3u, after.last_exception_vector);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x140), after.pc);
    TEST_ASSERT_EQUAL_HEX32(before.address_registers[0],
                            after.address_registers[0]);
    TEST_ASSERT_EQUAL_HEX32(before.address_registers[1],
                            after.address_registers[1]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x271f), after.sr);
    for (size_t i = reads_before; i < memory.reads; ++i) {
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x181), memory.read_addresses[i]);
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x183), memory.read_addresses[i]);
    }
}

static void movea_long_displacement_neighbors_stay_unsupported(void) {
    static const uint8_t programs[][4] = {
        {0x32u, 0x68u, 0x00u, 0x00u}, /* MOVEA.W (d16,A0),A1 */
        {0x22u, 0x60u, 0x00u, 0x00u}, /* MOVEA.L -(A0),A1 */
    };
    for (size_t i = 0u; i < sizeof(programs) / sizeof(programs[0]); ++i) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          reset_with_program(programs[i], sizeof(programs[i])));
        const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(32));
        TEST_ASSERT_EQUAL(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason);
        TEST_ASSERT_EQUAL_UINT64(0u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(0u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

static void movea_long_pc_index_loads_address_register_in_18_cycles(void) {
    create_cpu();
    const uint8_t program[] = {
        0x26, 0x7b, 0x18, 0x20,  /* MOVEA.L (32,PC,D1.L),A3 : extension word at $102 */
        0x26, 0x7b, 0xa0, 0xfc,  /* MOVEA.L (-4,PC,A2.W),A3 : extension word at $106 */
        0x26, 0x7b, 0x08, 0x21}; /* MOVEA.L (33,PC,D0.L),A3 : odd address */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    memcpy(memory.rom + 0x132, (const uint8_t[]){0xde, 0xad, 0xbe, 0xef}, 4u);
    memcpy(memory.rom + 0xf2, (const uint8_t[]){0x00, 0x11, 0x22, 0x33}, 4u);
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.data_registers[1] = UINT32_C(0x00000010);
    state.address_registers[2] = UINT32_C(0x1234fff0); /* word index is -16 */
    state.address_registers[3] = UINT32_C(0x55555555);
    state.sr = UINT16_C(0x271f); /* every flag set: MOVEA must not touch them */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    const size_t reads_before = memory.reads;
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(18));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(18u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    /* Opcode, extension word and a two-word operand read; no write. */
    TEST_ASSERT_EQUAL_UINT(4u, memory.reads - reads_before);
    TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104), observation.pc);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0xdeadbeef), observation.address_registers[3]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x271f), observation.sr);

    result = owned_cpu_run(cpu, UINT64_C(18));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(18u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x00112233), observation.address_registers[3]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1234fff0), observation.address_registers[2]);

    /* An odd effective address is a word-access address error. */
    set_vector(12u, UINT32_C(0x140));
    result = owned_cpu_run(cpu, UINT64_C(18));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_UINT8(3u, observation.last_exception_vector);
}

/* Unobserved neighbors of MOVEA.L (d8,PC,Xn),An must stay unsupported. */
static void movea_pc_index_neighbors_stay_unsupported(void) {
    static const struct {
        uint8_t program[4];
        const char *name;
    } neighbors[] = {
        {{0x36, 0x7b, 0x18, 0x20}, "MOVEA.W (d8,PC,Xn),A3"},
        {{0x26, 0x7a, 0x00, 0x20}, "MOVEA.L (d16,PC),A3"},
        {{0x26, 0x3b, 0x18, 0x20}, "MOVE.L (d8,PC,Xn),D3"},
        {{0x26, 0x7b, 0x19, 0x20}, "MOVEA.L (bd,PC,Xn),A3 with extension bit 8 set"},
        {{0x26, 0x7b, 0x1a, 0x20}, "MOVEA.L (d8,PC,Xn*scale),A3 with scale bits set"},
    };
    for (size_t index = 0u; index < sizeof(neighbors) / sizeof(neighbors[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(neighbors[index].program, 4u));
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(32));
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason,
                                  neighbors[index].name);
        TEST_ASSERT_EQUAL_UINT_MESSAGE(0u, memory.write_attempts, neighbors[index].name);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* MOVE.B (d8,PC,Xn),Dn (05-27 rerun 39). PRM section 2.2.12 p. 2-14:
 * PC is the extension-word address; the brief displacement and word index are
 * sign extended. PRM MOVE pp. 4-116 to 4-118 sets N/Z from the byte, clears
 * V/C, and preserves X. UM Rev. 9.1 Table 8-2 p. 8-2 gives 14(3/0). Bus
 * tally: opcode word, brief extension word, one byte read, no writes. */
static void move_byte_pc_indexed_to_data_register_loads_in_14_cycles(void) {
    static const struct {
        uint8_t displacement;
        int32_t index;
        uint8_t value;
        uint16_t flags;
    } cases[] = {
        {0x00u, -33, 0x80u, 0x0008u}, {0x20u, -65, 0x00u, 0x0004u},
        {0xe0u, -1, 0x01u, 0u}, {0x01u, -34, 0xffu, 0x0008u},
        {0x7fu, -160, 0x7fu, 0u},
    };
    for (unsigned data_reg = 0u; data_reg < 8u; ++data_reg) {
        for (unsigned index_reg = 0u; index_reg < 8u; ++index_reg) {
            for (unsigned index_kind = 0u; index_kind < 2u; ++index_kind) {
                for (unsigned index_size = 0u; index_size < 2u; ++index_size) {
                    for (unsigned x = 0u; x < 2u; ++x) {
                        for (size_t c = 0u; c < sizeof(cases) / sizeof(cases[0]); ++c) {
                            memset(&memory, 0, sizeof(memory));
                            create_cpu();
                            const uint32_t source_address = 0x00e1u;
                            const uint32_t index_value = index_size == 0u
                                ? (UINT32_C(0x12340000) | (uint16_t)cases[c].index)
                                : (uint32_t)cases[c].index;
                            const uint16_t extension = (uint16_t)(
                                (index_kind != 0u ? UINT16_C(0x8000) : 0u) |
                                (index_reg << 12) |
                                (index_size != 0u ? UINT16_C(0x0800) : 0u) |
                                cases[c].displacement);
                            uint8_t program[4];
                            size_t length = 0u;
                            emit_word(program, &length,
                                      (uint16_t)(UINT16_C(0x103b) | (data_reg << 9)));
                            emit_word(program, &length, extension);
                            TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, length));
                            memory.rom[source_address] = cases[c].value;
                            owned_cpu_state before;
                            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                              owned_cpu_capture_state(cpu, &before));
                            for (unsigned i = 0u; i < 8u; ++i) {
                                before.data_registers[i] = UINT32_C(0xaabbcc00) | i;
                                before.address_registers[i] = UINT32_C(0x11223000) | (i * 2u);
                            }
                            if (index_kind == 0u) before.data_registers[index_reg] = index_value;
                            else before.address_registers[index_reg] = index_value;
                            before.sr = (uint16_t)(0x270fu | (x << 4));
                            before.ssp = before.address_registers[7];
                            const uint32_t expected_destination =
                                (before.data_registers[data_reg] & UINT32_C(0xffffff00)) |
                                cases[c].value;
                            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                              owned_cpu_restore_state(cpu, &before));
                            const size_t reads_before = memory.reads;
                            owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(14));
                            TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
                            TEST_ASSERT_EQUAL_UINT64(14u, result.elapsed_cycles);
                            TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
                            TEST_ASSERT_EQUAL_UINT(2u, memory.reads - reads_before);
                            TEST_ASSERT_EQUAL_UINT(1u, memory.byte_reads);
                            TEST_ASSERT_EQUAL_HEX32(source_address,
                                                    memory.byte_read_addresses[0]);
                            TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
                            TEST_ASSERT_EQUAL_HEX8(cases[c].value, memory.rom[source_address]);
                            owned_cpu_observation observation;
                            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                              owned_cpu_observe(cpu, &observation));
                            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104), observation.pc);
                            TEST_ASSERT_EQUAL_HEX16(
                                (uint16_t)(0x2700u | (x << 4) | cases[c].flags),
                                observation.sr);
                            for (unsigned i = 0u; i < 8u; ++i) {
                                const uint32_t expected = i == data_reg
                                    ? expected_destination : before.data_registers[i];
                                TEST_ASSERT_EQUAL_HEX32(expected, observation.data_registers[i]);
                                TEST_ASSERT_EQUAL_HEX32(before.address_registers[i],
                                                        observation.address_registers[i]);
                            }
                            owned_cpu_destroy(cpu);
                            cpu = NULL;
                        }
                    }
                }
            }
        }
    }
}

static void move_byte_pc_indexed_neighbors_stay_unsupported(void) {
    static const struct { uint8_t program[4]; const char *name; } neighbors[] = {
        {{0x30u, 0x3bu, 0u, 0u}, "MOVE.W (d8,PC,Xn),D0"},
        {{0x20u, 0x3bu, 0u, 0u}, "MOVE.L (d8,PC,Xn),D0"},
        {{0x10u, 0x3bu, 0x01u, 0u}, "MOVE.B full-format (bd,PC,Xn),D0"},
        {{0x10u, 0x3bu, 0x02u, 0u}, "MOVE.B scaled (d8,PC,Xn),D0"},
    };
    for (size_t i = 0u; i < sizeof(neighbors) / sizeof(neighbors[0]); ++i) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(neighbors[i].program, 4u));
        owned_cpu_observation before, after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &before));
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(32));
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason,
                                  neighbors[i].name);
        TEST_ASSERT_EQUAL_UINT64(0u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(0u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
        TEST_ASSERT_EQUAL_HEX32(before.pc, after.pc);
        TEST_ASSERT_EQUAL_HEX16(before.sr, after.sr);
        for (unsigned r = 0u; r < 8u; ++r) {
            TEST_ASSERT_EQUAL_HEX32(before.data_registers[r], after.data_registers[r]);
            TEST_ASSERT_EQUAL_HEX32(before.address_registers[r], after.address_registers[r]);
        }
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* MOVE.B (d8,An,Xn),Dn is guest-observed; timing from UM Rev. 9.1
 * Table 8-2 p. 8-2 is 14(3/0). */
static void move_byte_address_index_to_data_register_loads_in_14_cycles(void) {
    static const struct {
        uint8_t displacement;
        uint32_t word_index;
        uint32_t long_index;
        uint8_t value;
        uint16_t flags;
    } cases[] = {
        {0x80u, UINT32_C(0x1234ff80), UINT32_C(0xfffffff0), 0x80u, 0x0008u},
        {0xffu, UINT32_C(0x5678ffff), UINT32_C(0x00000002), 0x00u, 0x0004u},
        {0x01u, UINT32_C(0x9abc7fff), UINT32_C(0x00007fff), 0x7fu, 0x0000u},
        {0x7fu, UINT32_C(0xdefe8000), UINT32_C(0xffff8000), 0xffu, 0x0008u},
    };
    for (unsigned source_base = 0u; source_base < 8u; ++source_base) {
        for (unsigned destination_reg = 0u; destination_reg < 8u;
             ++destination_reg) {
            for (unsigned index_kind = 0u; index_kind < 2u; ++index_kind) {
                for (unsigned index_size = 0u; index_size < 2u; ++index_size) {
                    const size_t case_index =
                        (source_base + destination_reg + index_kind + index_size) %
                        (sizeof(cases) / sizeof(cases[0]));
                    const unsigned index_reg =
                        ((source_base + destination_reg + 1u) & 7u) == source_base
                            ? (source_base + destination_reg + 2u) & 7u
                            : (source_base + destination_reg + 1u) & 7u;
                    const uint32_t index_full = index_size != 0u
                        ? cases[case_index].long_index
                        : cases[case_index].word_index;
                    const uint32_t index_value = index_size != 0u
                        ? index_full
                        : expected_sign_extend_word((uint16_t)index_full);
                    const uint32_t source_address = UINT32_C(0x00e1);
                    const uint16_t extension = (uint16_t)(
                        (index_kind != 0u ? UINT16_C(0x8000) : 0u) |
                        (uint16_t)(index_reg << 12) |
                        (index_size != 0u ? UINT16_C(0x0800) : 0u) |
                        cases[case_index].displacement);
                    uint8_t program[4];
                    size_t length = 0u;
                    emit_word(program, &length,
                              (uint16_t)(UINT16_C(0x1030) |
                                         (uint16_t)(destination_reg << 9) |
                                         (uint16_t)source_base));
                    emit_word(program, &length, extension);
                    memset(&memory, 0, sizeof(memory));
                    create_cpu();
                    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                      reset_with_program(program, length));
                    owned_cpu_state before;
                    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                      owned_cpu_capture_state(cpu, &before));
                    for (unsigned reg = 0u; reg < 8u; ++reg) {
                        before.data_registers[reg] =
                            UINT32_C(0xaabbcc00) | reg;
                        before.address_registers[reg] =
                            UINT32_C(0x11223000) + reg * UINT32_C(2);
                    }
                    if (index_kind == 0u)
                        before.data_registers[index_reg] = index_full;
                    else
                        before.address_registers[index_reg] = index_full;
                    before.address_registers[source_base] =
                        source_address -
                        (uint32_t)(int32_t)(int8_t)cases[case_index].displacement -
                        index_value;
                    before.ssp = before.address_registers[7];
                    const uint16_t x = (uint16_t)((case_index & 1u) != 0u
                        ? UINT16_C(0x0010) : 0u);
                    before.sr = (uint16_t)(UINT16_C(0x270f) | x);
                    const uint32_t expected_destination =
                        (before.data_registers[destination_reg] &
                         UINT32_C(0xffffff00)) | cases[case_index].value;
                    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                      owned_cpu_restore_state(cpu, &before));
                    memory.rom[source_address] = cases[case_index].value;
                    const size_t reads_before = memory.reads;
                    const owned_cpu_run_result result =
                        owned_cpu_run(cpu, UINT64_C(14));
                    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
                    TEST_ASSERT_EQUAL_UINT64(14u, result.elapsed_cycles);
                    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
                    TEST_ASSERT_EQUAL_UINT(2u, memory.reads - reads_before);
                    TEST_ASSERT_EQUAL_UINT(1u, memory.byte_reads);
                    TEST_ASSERT_EQUAL_HEX32(source_address,
                                            memory.byte_read_addresses[0]);
                    TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
                    owned_cpu_observation after;
                    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                      owned_cpu_observe(cpu, &after));
                    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104), after.pc);
                    TEST_ASSERT_EQUAL_HEX16(
                        (uint16_t)(UINT16_C(0x2700) | x |
                                   cases[case_index].flags),
                        after.sr);
                    for (unsigned reg = 0u; reg < 8u; ++reg) {
                        const uint32_t expected = reg == destination_reg
                            ? expected_destination : before.data_registers[reg];
                        TEST_ASSERT_EQUAL_HEX32(expected,
                                                after.data_registers[reg]);
                        TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg],
                                                after.address_registers[reg]);
                    }
                    owned_cpu_destroy(cpu);
                    cpu = NULL;
                }
            }
        }
    }
}

static void move_byte_address_index_rejects_nonbrief_extensions(void) {
    static const uint16_t extensions[] = {UINT16_C(0x0100), UINT16_C(0x0400)};
    for (size_t index = 0u;
         index < sizeof(extensions) / sizeof(extensions[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        uint8_t program[4];
        size_t length = 0u;
        emit_word(program, &length, UINT16_C(0x1030));
        emit_word(program, &length, extensions[index]);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          reset_with_program(program, length));
        const owned_cpu_run_result result =
            owned_cpu_run(cpu, UINT64_C(14));
        TEST_ASSERT_EQUAL(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason);
        TEST_ASSERT_EQUAL_UINT64(0u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(0u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

static void move_byte_address_index_neighbors_stay_unsupported(void) {
    static const struct { uint8_t program[4]; const char *name; } neighbors[] = {
        {{0x20u, 0x30u, 0u, 0u}, "MOVE.L (d8,A0,Xn),D0"},
        {{0x11u, 0x70u, 0u, 0u}, "MOVE.B (d8,A0,Xn),(d16,A0)"},
    };
    for (size_t i = 0u; i < sizeof(neighbors) / sizeof(neighbors[0]); ++i) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          reset_with_program(neighbors[i].program, 4u));
        owned_cpu_observation before, after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &before));
        const owned_cpu_run_result result =
            owned_cpu_run(cpu, UINT64_C(32));
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason,
                                  neighbors[i].name);
        TEST_ASSERT_EQUAL_UINT64(0u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(0u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
        TEST_ASSERT_EQUAL_HEX32(before.pc, after.pc);
        TEST_ASSERT_EQUAL_HEX16(before.sr, after.sr);
        for (unsigned reg = 0u; reg < 8u; ++reg) {
            TEST_ASSERT_EQUAL_HEX32(before.data_registers[reg],
                                    after.data_registers[reg]);
            TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg],
                                    after.address_registers[reg]);
        }
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* Guest-observed encoding (05-11): JSR (An). */
static void jsr_address_register_indirect_pushes_return_pc_in_16_cycles(void) {
    create_cpu();
    const uint8_t program[] = {0x4e, 0x93, 0x4e, 0x71}; /* JSR (A3); NOP */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.address_registers[3] = UINT32_C(0x120);
    state.sr = UINT16_C(0x271f);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    const size_t reads_before = memory.reads;
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(16));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(16u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(1u, memory.reads - reads_before);
    TEST_ASSERT_EQUAL_UINT(2u, memory.write_attempts);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1ffc), memory.write_addresses[0]);
    TEST_ASSERT_EQUAL_HEX16(0u, memory.write_values[0]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1ffe), memory.write_addresses[1]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x0102), memory.write_values[1]);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x120), observation.pc);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1ffc), observation.address_registers[7]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x120), observation.address_registers[3]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x271f), observation.sr);
}

/* Unobserved neighbors of JSR (An) must stay unsupported. */
static void jsr_address_register_indirect_neighbors_stay_unsupported(void) {
    static const struct {
        uint8_t program[4];
        const char *name;
    } neighbors[] = {
        {{0x4e, 0x98, 0x00, 0x00}, "JSR (A0)+"},
        {{0x4e, 0xa0, 0x00, 0x00}, "JSR -(A0)"},
        {{0x4e, 0xa8, 0x00, 0x10}, "JSR (d16,A0)"},
        {{0x4e, 0xb0, 0x08, 0x10}, "JSR (d8,A0,Xn)"},
        {{0x4e, 0x80, 0x00, 0x00}, "JSR D0 (illegal mode)"},
    };
    for (size_t index = 0u; index < sizeof(neighbors) / sizeof(neighbors[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(neighbors[index].program, 4u));
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(32));
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason,
                                  neighbors[index].name);
        TEST_ASSERT_EQUAL_UINT_MESSAGE(0u, memory.write_attempts, neighbors[index].name);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* Guest-observed encoding (05-11): MOVE.W (An)+,Dn. */
static void move_word_postincrement_to_data_register_uses_8_cycles(void) {
    create_cpu();
    const uint8_t program[] = {
        0x3c, 0x19,  /* MOVE.W (A1)+,D6 */
        0x3c, 0x19,  /* MOVE.W (A1)+,D6 */
        0x3c, 0x19}; /* MOVE.W (A1)+,D6: odd address */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    memcpy(memory.rom + 0x1e0, (const uint8_t[]){0x80, 0x01, 0x00, 0x00}, 4u);
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.address_registers[1] = UINT32_C(0x1e0);
    state.data_registers[6] = UINT32_C(0xaabbccdd);
    state.sr = UINT16_C(0x271f); /* X N Z V C all set beforehand */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    const size_t reads_before = memory.reads;
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(8));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(8u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(2u, memory.reads - reads_before);
    TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0xaabb8001), observation.data_registers[6]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1e2), observation.address_registers[1]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2718), observation.sr); /* N set; Z V C clear; X kept */

    result = owned_cpu_run(cpu, UINT64_C(8));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0xaabb0000), observation.data_registers[6]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1e4), observation.address_registers[1]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2714), observation.sr); /* Z set; X kept */

    /* An odd source address is an address error with no increment. */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.address_registers[1] = UINT32_C(0x1e1);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    set_vector(12u, UINT32_C(0x140));
    result = owned_cpu_run(cpu, UINT64_C(8));
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_UINT8(3u, observation.last_exception_vector);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1e1), observation.address_registers[1]);
}

/* Unobserved neighbors of MOVE.W (An)+,Dn must stay unsupported. */
static void move_word_postincrement_neighbors_stay_unsupported(void) {
    static const struct {
        uint8_t program[2];
        const char *name;
    } neighbors[] = {
        {{0x34, 0x99}, "MOVE.W (A1)+,(A2)"},
        {{0x3c, 0x21}, "MOVE.W -(A1),D6"},
        {{0x3c, 0x59}, "MOVEA.W (A1)+,A6"},
    };
    for (size_t index = 0u; index < sizeof(neighbors) / sizeof(neighbors[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(neighbors[index].program, 2u));
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(32));
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason,
                                  neighbors[index].name);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

static void move_long_immediate_to_data_register_uses_12_cycles(void) {
    create_cpu();
    const uint8_t program[] = {
        0x26, 0x3c, 0x89, 0xab, 0xcd, 0xef, /* MOVE.L #$89abcdef,D3 */
        0x26, 0x12}; /* MOVE.L (A2),D3 remains unsupported. */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.data_registers[3] = UINT32_C(0x12345678);
    state.address_registers[2] = UINT32_C(0x2000);
    state.sr = UINT16_C(0x271f);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(12));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(12u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x89abcdef), observation.data_registers[3]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2718), observation.sr);
    result = owned_cpu_run(cpu, UINT64_C(12));
    TEST_ASSERT_EQUAL(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason);
}

/* Guest-observed encoding (05-02 task 2): MOVEA.L #<data>,An. Motorola PRM
 * §4 MOVEA, pp. 4-119–4-120: all 32 source bits load An and flags are
 * unchanged. UM Rev. 9.1 Table 8-3, p. 8-3: immediate long takes 12 clocks. */
static void movea_long_immediate_to_all_address_registers_uses_12_cycles(void) {
    static const uint32_t values[8] = {
        UINT32_C(0x00000000), UINT32_C(0xffffffff),
        UINT32_C(0x80000000), UINT32_C(0x7fffffff),
        UINT32_C(0x12345678), UINT32_C(0x89abcdef),
        UINT32_C(0x0000ffff), UINT32_C(0xfedcba98)};
    uint8_t program[8u * 6u];
    for (unsigned reg = 0u; reg < 8u; ++reg) {
        const size_t offset = (size_t)reg * 6u;
        const uint16_t opcode = (uint16_t)(UINT16_C(0x207c) | (reg << 9));
        program[offset] = (uint8_t)(opcode >> 8);
        program[offset + 1u] = (uint8_t)opcode;
        program[offset + 2u] = (uint8_t)(values[reg] >> 24);
        program[offset + 3u] = (uint8_t)(values[reg] >> 16);
        program[offset + 4u] = (uint8_t)(values[reg] >> 8);
        program[offset + 5u] = (uint8_t)values[reg];
    }

    create_cpu();
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.data_registers[0] = UINT32_C(0x13579bdf);
    state.sr = UINT16_C(0x271f); /* MOVEA preserves all condition codes. */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));

    for (unsigned reg = 0u; reg < 8u; ++reg) {
        const size_t reads_before = memory.reads;
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(12));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT_MESSAGE(1u, result.instructions,
                                       "each MOVEA.L immediate is one instruction");
        TEST_ASSERT_EQUAL_UINT64(12u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT(3u, memory.reads - reads_before);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        owned_cpu_observation observation;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
        TEST_ASSERT_EQUAL_HEX32(values[reg], observation.address_registers[reg]);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x13579bdf), observation.data_registers[0]);
        TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x271f), observation.sr);
    }
}

static void addq_word_to_data_register_updates_word_flags_in_4_cycles(void) {
    create_cpu();
    const uint8_t program[] = {
        0x52, 0x42, /* ADDQ.W #1,D2 */
        0x52, 0x50}; /* ADDQ.W #1,(A0) remains unsupported. */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.data_registers[2] = UINT32_C(0x1234ffff);
    state.sr = UINT16_C(0x2710);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(4));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(4u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x12340000), observation.data_registers[2]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2715), observation.sr);
    result = owned_cpu_run(cpu, UINT64_C(4));
    TEST_ASSERT_EQUAL(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason);
}

static void movea_long_data_register_to_address_register_uses_4_cycles(void) {
    create_cpu();
    const uint8_t program[] = {
        0x26, 0x42, /* MOVEA.L D2,A3 */
        0x36, 0x7c, 0, 0, 0, 1}; /* MOVEA.W #1,A3 remains unsupported. */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.data_registers[2] = UINT32_C(0x89abcdef);
    state.address_registers[3] = UINT32_C(0x10203040);
    state.sr = UINT16_C(0x271f);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(4));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(4u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x89abcdef), observation.address_registers[3]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x89abcdef), observation.data_registers[2]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x271f), observation.sr);
    result = owned_cpu_run(cpu, UINT64_C(4));
    TEST_ASSERT_EQUAL(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason);
}

static void move_word_data_register_to_data_register_uses_4_cycles(void) {
    create_cpu();
    const uint8_t program[] = {
        0x3a, 0x02, /* MOVE.W D2,D5 */
        0x34, 0x02}; /* MOVE.W D2,D2 */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.data_registers[2] = UINT32_C(0x12348001);
    state.data_registers[5] = UINT32_C(0xabcd7654);
    state.sr = UINT16_C(0x271f);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(4));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(4u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x12348001), observation.data_registers[2]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0xabcd8001), observation.data_registers[5]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2718), observation.sr);
    result = owned_cpu_run(cpu, UINT64_C(4));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(4u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x12348001), observation.data_registers[2]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2718), observation.sr);

    const uint8_t unsupported_byte[] = {0x15, 0x02}; /* MOVE.B D2,-(A2): still unsupported */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      reset_with_program(unsupported_byte, sizeof(unsupported_byte)));
    result = owned_cpu_run(cpu, UINT64_C(4));
    TEST_ASSERT_EQUAL(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason);
}

/* Guest-observed encoding (05-20): MOVE.B Dn,Dn. PRM section 4 MOVE, pp. 4-116
 * to 4-118 (byte write keeps Dn[31:8]; N/Z from the byte, V/C clear, X
 * preserved); UM Rev. 9.1 Table 8-2 (p. 8-2): Dn to Dn byte 4(1/0). */
static void move_byte_data_register_to_data_register_uses_4_cycles(void) {
    static const struct {
        uint8_t program[2];
        unsigned source;
        unsigned destination;
        uint32_t source_value;
        uint32_t destination_value;
        uint32_t expected_destination;
        uint16_t sr_before;
        uint16_t sr_after;
    } cases[] = {
        {{0x14, 0x01}, 1u, 2u, UINT32_C(0xaabbcc7f), UINT32_C(0x12345678), UINT32_C(0x1234567f),
         UINT16_C(0x271f), UINT16_C(0x2710)},
        {{0x14, 0x01}, 1u, 2u, UINT32_C(0xaabbcc00), UINT32_C(0x12345678), UINT32_C(0x12345600),
         UINT16_C(0x271f), UINT16_C(0x2714)},
        {{0x16, 0x05}, 5u, 3u, UINT32_C(0x00000080), UINT32_C(0xffffff01), UINT32_C(0xffffff80),
         UINT16_C(0x2700), UINT16_C(0x2708)},
        {{0x14, 0x02}, 2u, 2u, UINT32_C(0x1234fe55), UINT32_C(0x1234fe55), UINT32_C(0x1234fe55),
         UINT16_C(0x2713), UINT16_C(0x2710)},
    };
    for (size_t index = 0u; index < sizeof(cases) / sizeof(cases[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(cases[index].program, 2u));
        owned_cpu_state state;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
        state.data_registers[cases[index].destination] = cases[index].destination_value;
        state.data_registers[cases[index].source] = cases[index].source_value;
        state.sr = cases[index].sr_before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
        /* Fixture tallies equal Section 8 (1 read, 0 writes): no refill read. */
        const size_t reads_before = memory.reads;
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(4));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(4u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(1u, memory.reads - reads_before);
        TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        owned_cpu_observation observation;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
        TEST_ASSERT_EQUAL_HEX32(cases[index].expected_destination,
                                observation.data_registers[cases[index].destination]);
        TEST_ASSERT_EQUAL_HEX32(cases[index].source == cases[index].destination
                                    ? cases[index].expected_destination
                                    : cases[index].source_value,
                                observation.data_registers[cases[index].source]);
        TEST_ASSERT_EQUAL_HEX16(cases[index].sr_after, observation.sr);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102), observation.pc);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

static void move_byte_data_register_to_data_register_neighbors_stay_unsupported(void) {
    static const struct {
        uint8_t program[2];
        const char *name;
    } neighbors[] = {
        {{0x14, 0x09}, "MOVE.B A1,D2 (An source is illegal for bytes)"},
        {{0x15, 0x01}, "MOVE.B D1,-(A2)"},
        {{0x14, 0x41}, "MOVEA.B D1,A2 (illegal size for An)"},
        {{0x1f, 0x01}, "MOVE.B D1,-(A7)"},
    };
    for (size_t index = 0u; index < sizeof(neighbors) / sizeof(neighbors[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(neighbors[index].program, 2u));
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(32));
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason,
                                  neighbors[index].name);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* OR.B Dn,Dn (guest demanded, plan 05-27). The low byte is ORed into the
 * destination; upper bits and X are preserved, N/Z follow the byte result,
 * and V/C clear (M68000 Family PRM OR, pp. 4-150 to 4-151). Timing: MC68000
 * User's Manual Rev. 9.1 Table 8-4 (printed p. 8-4), OR byte op<ea>,Dn is
 * 4(1/0)+; Dn effective-address time is zero (Table 8-1). */
static void or_byte_data_register_to_data_register_uses_4_cycles(void) {
    setUp();
    create_cpu();
    const uint8_t program[] = {0x84u, 0x01u, 0x86u, 0x03u};
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.data_registers[1] = UINT32_C(0x12345680);
    state.data_registers[2] = UINT32_C(0xabcdef41);
    state.data_registers[3] = UINT32_C(0x55aaee00);
    state.sr = UINT16_C(0x271f);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    size_t reads_before = memory.reads;
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(4));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(4u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(1u, (unsigned)(memory.reads - reads_before));
    TEST_ASSERT_EQUAL_UINT(0u, (unsigned)memory.write_attempts);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x12345680), observation.data_registers[1]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0xabcdefc1), observation.data_registers[2]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102), observation.pc);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2718), observation.sr);

    /* Aliased source/destination produces the same register and sets Z. */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.sr = UINT16_C(0x2713);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    reads_before = memory.reads;
    result = owned_cpu_run(cpu, UINT64_C(4));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(4u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT(1u, (unsigned)(memory.reads - reads_before));
    TEST_ASSERT_EQUAL_UINT(0u, (unsigned)memory.write_attempts);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x55aaee00), observation.data_registers[3]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104), observation.pc);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2714), observation.sr);
    tearDown();
}

static void or_byte_data_register_to_data_register_neighbors_stay_unsupported(void) {
    const uint8_t program[] = {0x84u, 0x41u}; /* OR.W D1,D2 remains outside this byte slice. */
    create_cpu();
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_state before;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(32));
    TEST_ASSERT_EQUAL(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason);
    TEST_ASSERT_EQUAL_UINT(0u, (unsigned)memory.write_attempts);
    owned_cpu_state after;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &after));
    TEST_ASSERT_EQUAL_HEX32(before.pc, after.pc);
    TEST_ASSERT_EQUAL_HEX32(before.data_registers[1], after.data_registers[1]);
    TEST_ASSERT_EQUAL_HEX32(before.data_registers[2], after.data_registers[2]);
}

/* Guest-observed encoding (plan 05-21 rerun 3): MOVE.L Dm,Dn. Semantics: PRM
 * section 4 MOVE, pp. 4-116 to 4-118 (all 32 bits copied, N/Z from the long,
 * V/C cleared, X unaffected). Timing: MC68000 User's Manual Rev. 9.1 Table
 * 8-3 (printed p. 8-3), Dn to Dn long 4(1/0). Bus-tally reconciliation: the
 * no-prefetch core reads only the opcode word (1 read, 0 writes), equal to
 * Section 8 with no refill read. */
static void move_long_data_register_to_data_register_uses_4_cycles(void) {
    static const struct {
        uint8_t program[2];
        unsigned source;
        unsigned destination;
        uint32_t source_value;
        uint32_t destination_value;
        uint16_t sr_before;
        uint16_t sr_after;
    } cases[] = {
        {{0x22, 0x00}, 0u, 1u, UINT32_C(0x12345678), UINT32_C(0xffffffff),
         UINT16_C(0x271f), UINT16_C(0x2710)},
        {{0x22, 0x00}, 0u, 1u, UINT32_C(0x00000000), UINT32_C(0xffffffff),
         UINT16_C(0x271f), UINT16_C(0x2714)},
        {{0x26, 0x05}, 5u, 3u, UINT32_C(0x80000000), UINT32_C(0x00000001),
         UINT16_C(0x2700), UINT16_C(0x2708)},
        {{0x24, 0x02}, 2u, 2u, UINT32_C(0xfedcba98), UINT32_C(0xfedcba98),
         UINT16_C(0x2713), UINT16_C(0x2718)},
        {{0x2e, 0x07}, 7u, 7u, UINT32_C(0x00ff00ff), UINT32_C(0x00ff00ff),
         UINT16_C(0x2710), UINT16_C(0x2710)},
    };
    for (size_t index = 0u; index < sizeof(cases) / sizeof(cases[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(cases[index].program, 2u));
        owned_cpu_state state;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
        state.data_registers[cases[index].destination] = cases[index].destination_value;
        state.data_registers[cases[index].source] = cases[index].source_value;
        state.sr = cases[index].sr_before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
        const size_t reads_before = memory.reads;
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(4));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(4u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(1u, (unsigned)(memory.reads - reads_before));
        TEST_ASSERT_EQUAL_UINT(0u, (unsigned)memory.byte_reads);
        TEST_ASSERT_EQUAL_UINT(0u, (unsigned)memory.write_attempts);
        owned_cpu_observation observation;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
        TEST_ASSERT_EQUAL_HEX32(cases[index].source_value,
                                observation.data_registers[cases[index].destination]);
        TEST_ASSERT_EQUAL_HEX32(cases[index].source_value,
                                observation.data_registers[cases[index].source]);
        TEST_ASSERT_EQUAL_HEX16(cases[index].sr_after, observation.sr);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102), observation.pc);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

static void move_long_data_register_to_data_register_neighbors_stay_unsupported(void) {
    static const struct {
        uint8_t program[2];
        const char *name;
    } neighbors[] = {
        {{0x24, 0x8a}, "MOVE.L A2,(A2)"},
        /* Control moved from MOVE.L D1,(A2)+ (admitted by plan 05-21). */
        {{0x21, 0xc1}, "MOVE.L D1,(xxx).W"},
    };
    for (size_t index = 0u; index < sizeof(neighbors) / sizeof(neighbors[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(neighbors[index].program, 2u));
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(32));
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason,
                                  neighbors[index].name);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* Guest-observed encoding (05-20): ADDI.W #<data>,Dn. PRM section 4 ADDI,
 * pp. 4-9 to 4-10 (low word added, Dn[31:16] preserved; X=C, N, Z, V, C all
 * set from the add); UM Rev. 9.1 Table 8-5 (p. 8-5): ADDI byte/word to Dn
 * 8(2/0), both reads (opcode and immediate word) seen by the fixture. */
/* Guest-observed (05-02 task 2): ADDI.L #<data>,Dn. The 32-bit immediate
 * produces a 32-bit add; UM Rev. 9.1 Table 8-5 p. 8-5 gives 16(3/0). */
static void addi_long_immediate_to_data_register_adds_all_registers_in_16_cycles(void) {
    static const struct {
        uint32_t before;
        uint32_t immediate;
        uint32_t after;
        uint16_t result_flags;
    } cases[] = {
        {UINT32_C(0x00000001), UINT32_C(0x00000002), UINT32_C(0x00000003), 0u},
        {UINT32_C(0x7fffffff), UINT32_C(0x00000001), UINT32_C(0x80000000), UINT16_C(0x000a)},
        {UINT32_C(0xffffffff), UINT32_C(0x00000001), UINT32_C(0x00000000), UINT16_C(0x0015)},
        {UINT32_C(0x80000000), UINT32_C(0xffffffff), UINT32_C(0x7fffffff), UINT16_C(0x0013)},
        {UINT32_C(0x00000000), UINT32_C(0x80000000), UINT32_C(0x80000000), UINT16_C(0x0008)},
        {UINT32_C(0x7fffffff), UINT32_C(0x7fffffff), UINT32_C(0xfffffffe), UINT16_C(0x000a)},
        {UINT32_C(0xffffffff), UINT32_C(0xffffffff), UINT32_C(0xfffffffe), UINT16_C(0x0019)},
        {UINT32_C(0x00000000), UINT32_C(0x00000000), UINT32_C(0x00000000), UINT16_C(0x0004)},
    };
    for (unsigned destination = 0u; destination < 8u; ++destination) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        uint8_t program[6];
        size_t length = 0u;
        emit_word(program, &length,
                  (uint16_t)(UINT16_C(0x0680) | (uint16_t)destination));
        emit_word(program, &length, (uint16_t)(cases[destination].immediate >> 16));
        emit_word(program, &length, (uint16_t)cases[destination].immediate);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, length));
        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
        for (unsigned reg = 0u; reg < 8u; ++reg)
            before.data_registers[reg] = UINT32_C(0x12340000) + reg;
        before.data_registers[destination] = cases[destination].before;
        before.sr = UINT16_C(0x271f);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));
        const size_t reads_before = memory.reads;
        const owned_cpu_run_result result = owned_cpu_run(cpu, 16u);
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(16u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(3u, memory.reads - reads_before);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100), memory.read_addresses[reads_before]);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102), memory.read_addresses[reads_before + 1u]);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104), memory.read_addresses[reads_before + 2u]);
        TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        owned_cpu_observation after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x106), after.pc);
        TEST_ASSERT_EQUAL_HEX16((uint16_t)(UINT16_C(0x2700) |
                                            cases[destination].result_flags), after.sr);
        for (unsigned reg = 0u; reg < 8u; ++reg) {
            const uint32_t expected = reg == destination
                ? cases[destination].after : before.data_registers[reg];
            TEST_ASSERT_EQUAL_HEX32(expected, after.data_registers[reg]);
            TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg],
                                    after.address_registers[reg]);
        }
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

static void addi_long_immediate_neighbors_stay_unsupported(void) {
    static const struct {
        uint8_t program[6];
        const char *name;
    } neighbors[] = {
        {{0x06, 0x02, 0x00, 0x01}, "ADDI.B #1,D2"},
        {{0x06, 0x92, 0x00, 0x00}, "ADDI.L #imm,(A2)"},
        {{0x06, 0x8a, 0x00, 0x00}, "ADDI.L #imm,A2 (illegal)"},
        {{0x04, 0x82, 0x00, 0x00}, "SUBI.L #imm,D2"},
    };
    for (size_t i = 0u; i < sizeof(neighbors) / sizeof(neighbors[0]); ++i) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          reset_with_program(neighbors[i].program, 6u));
        const owned_cpu_run_result result = owned_cpu_run(cpu, 32u);
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason,
                                  neighbors[i].name);
        TEST_ASSERT_EQUAL_UINT64(0u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

static void addi_word_immediate_to_data_register_adds_in_8_cycles(void) {
    static const struct {
        uint8_t program[4];
        unsigned destination;
        uint32_t before;
        uint16_t sr_before;
        uint32_t after;
        uint16_t sr_after;
    } cases[] = {
        {{0x06, 0x42, 0x00, 0x02}, 2u, UINT32_C(0x12340001), UINT16_C(0x2700),
         UINT32_C(0x12340003), UINT16_C(0x2700)},
        {{0x06, 0x45, 0x00, 0x01}, 5u, UINT32_C(0xabcdffff), UINT16_C(0x2700),
         UINT32_C(0xabcd0000), UINT16_C(0x2715)},
        {{0x06, 0x40, 0x00, 0x01}, 0u, UINT32_C(0x55557fff), UINT16_C(0x2700),
         UINT32_C(0x55558000), UINT16_C(0x270a)},
        {{0x06, 0x47, 0x00, 0x01}, 7u, UINT32_C(0x00000001), UINT16_C(0x2710),
         UINT32_C(0x00000002), UINT16_C(0x2700)},
        {{0x06, 0x41, 0x80, 0x00}, 1u, UINT32_C(0xffff8000), UINT16_C(0x2700),
         UINT32_C(0xffff0000), UINT16_C(0x2717)},
    };
    for (size_t index = 0u; index < sizeof(cases) / sizeof(cases[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(cases[index].program, 4u));
        owned_cpu_state state;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
        state.data_registers[cases[index].destination] = cases[index].before;
        state.sr = cases[index].sr_before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
        const size_t reads_before = memory.reads;
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(8));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(8u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(2u, memory.reads - reads_before);
        TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        owned_cpu_observation observation;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
        TEST_ASSERT_EQUAL_HEX32(cases[index].after,
                                observation.data_registers[cases[index].destination]);
        TEST_ASSERT_EQUAL_HEX16(cases[index].sr_after, observation.sr);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104), observation.pc);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

static void addi_word_immediate_neighbors_stay_unsupported(void) {
    static const struct {
        uint8_t program[4];
        const char *name;
    } neighbors[] = {
        {{0x06, 0x02, 0x00, 0x01}, "ADDI.B #1,D2"},
        {{0x06, 0x52, 0x00, 0x01}, "ADDI.W #1,(A2)"},
        {{0x06, 0x4a, 0x00, 0x01}, "ADDI.W #1,A2 (illegal)"},
        {{0x04, 0x42, 0x00, 0x01}, "SUBI.W #1,D2"},
    };
    for (size_t index = 0u; index < sizeof(neighbors) / sizeof(neighbors[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(neighbors[index].program, 4u));
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(32));
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason,
                                  neighbors[index].name);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* Guest-observed encoding (05-20): ANDI.W #<data>,Dn. PRM section 4 ANDI,
 * pp. 4-18 to 4-19 (low word ANDed, Dn[31:16] preserved; N/Z from the word,
 * V/C clear, X preserved); UM Rev. 9.1 Table 8-5 (p. 8-5): ANDI byte/word to
 * Dn 8(2/0), both reads (opcode and immediate word) seen by the fixture. */
static void andi_word_immediate_to_data_register_ands_in_8_cycles(void) {
    static const struct {
        uint8_t program[4];
        unsigned destination;
        uint32_t before;
        uint16_t sr_before;
        uint32_t after;
        uint16_t sr_after;
    } cases[] = {
        {{0x02, 0x40, 0x00, 0xf0}, 0u, UINT32_C(0x1234abcd), UINT16_C(0x2700),
         UINT32_C(0x123400c0), UINT16_C(0x2700)},
        {{0x02, 0x43, 0xff, 0x00}, 3u, UINT32_C(0xaaaa00ff), UINT16_C(0x271f),
         UINT32_C(0xaaaa0000), UINT16_C(0x2714)},
        {{0x02, 0x47, 0x80, 0x00}, 7u, UINT32_C(0x0000ffff), UINT16_C(0x2713),
         UINT32_C(0x00008000), UINT16_C(0x2718)},
        {{0x02, 0x41, 0xff, 0xff}, 1u, UINT32_C(0xdeadbeef), UINT16_C(0x2710),
         UINT32_C(0xdeadbeef), UINT16_C(0x2718)},
    };
    for (size_t index = 0u; index < sizeof(cases) / sizeof(cases[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(cases[index].program, 4u));
        owned_cpu_state state;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
        state.data_registers[cases[index].destination] = cases[index].before;
        state.sr = cases[index].sr_before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
        const size_t reads_before = memory.reads;
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(8));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(8u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(2u, memory.reads - reads_before);
        TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        owned_cpu_observation observation;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
        TEST_ASSERT_EQUAL_HEX32(cases[index].after,
                                observation.data_registers[cases[index].destination]);
        TEST_ASSERT_EQUAL_HEX16(cases[index].sr_after, observation.sr);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104), observation.pc);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

static void andi_word_immediate_neighbors_stay_unsupported(void) {
    static const struct {
        uint8_t program[4];
        const char *name;
    } neighbors[] = {
        /* Control moved from ANDI.B #1,D0 (admitted by plan 05-21). */
        {{0x02, 0x10, 0x00, 0x01}, "ANDI.B #1,(A0)"},
        {{0x02, 0x80, 0x00, 0x00}, "ANDI.L #imm,D0"},
        {{0x02, 0x50, 0x00, 0x01}, "ANDI.W #1,(A0)"},
        {{0x02, 0x7c, 0x00, 0x01}, "ANDI.W #1,SR"},
        {{0x00, 0x40, 0x00, 0x01}, "ORI.W #1,D0"},
    };
    for (size_t index = 0u; index < sizeof(neighbors) / sizeof(neighbors[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(neighbors[index].program, 4u));
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(32));
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason,
                                  neighbors[index].name);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* ANDI.B #<data>,Dn (guest demanded, plan 05-21 rerun 7). Semantics: M68000
 * Family Programmer's Reference Manual ANDI, pp. 4-18 to 4-19 (the low byte of
 * Dn is ANDed with the immediate byte, taken from the low byte of the
 * extension word; Dn[31:8] preserved; N and Z from the byte, V and C cleared,
 * X unaffected). Timing: MC68000 User's Manual Rev. 9.1 Table 8-5 (printed p.
 * 8-5), ANDI byte to Dn 8(2/0). Bus-tally reconciliation: the no-prefetch core
 * reads the opcode and the immediate word (2 reads, 0 writes), equal to
 * Section 8 with no refill read. */
static void andi_byte_immediate_to_data_register_ands_in_8_cycles(void) {
    static const struct {
        uint8_t program[4];
        unsigned destination;
        uint32_t before;
        uint16_t sr_before;
        uint32_t after;
        uint16_t sr_after;
    } cases[] = {
        {{0x02, 0x00, 0x00, 0xf0}, 0u, UINT32_C(0x1234abcd), UINT16_C(0x2700),
         UINT32_C(0x1234abc0), UINT16_C(0x2708)},
        {{0x02, 0x03, 0x12, 0xff}, 3u, UINT32_C(0xaaaa0000), UINT16_C(0x271f),
         UINT32_C(0xaaaa0000), UINT16_C(0x2714)},
        {{0x02, 0x07, 0x00, 0x0f}, 7u, UINT32_C(0xffffff7f), UINT16_C(0x2713),
         UINT32_C(0xffffff0f), UINT16_C(0x2710)},
        {{0x02, 0x01, 0x00, 0xff}, 1u, UINT32_C(0xdeadbe80), UINT16_C(0x2700),
         UINT32_C(0xdeadbe80), UINT16_C(0x2708)},
    };
    for (size_t index = 0u; index < sizeof(cases) / sizeof(cases[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(cases[index].program, 4u));
        owned_cpu_state state;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
        state.data_registers[cases[index].destination] = cases[index].before;
        state.sr = cases[index].sr_before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
        const size_t reads_before = memory.reads;
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(8));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(8u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(2u, memory.reads - reads_before);
        TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        owned_cpu_observation observation;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
        TEST_ASSERT_EQUAL_HEX32(cases[index].after,
                                observation.data_registers[cases[index].destination]);
        TEST_ASSERT_EQUAL_HEX16(cases[index].sr_after, observation.sr);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104), observation.pc);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* Unobserved neighbors of ANDI.B #imm,Dn stay unsupported with no side
 * effect: ANDI.B #imm,(An); ANDI.B #imm,CCR; ORI.B #imm,Dn; EORI.B #imm,Dn. */
static void andi_byte_immediate_neighbors_stay_unsupported(void) {
    static const struct {
        uint8_t program[4];
        const char *name;
    } neighbors[] = {
        {{0x02, 0x10, 0x00, 0x01}, "ANDI.B #1,(A0)"},
        {{0x02, 0x3c, 0x00, 0x01}, "ANDI.B #1,CCR"},
        /* Control moved from ORI.B #1,D0 (admitted by plan 05-21). */
        {{0x00, 0x50, 0x00, 0x01}, "ORI.W #1,(A0)"},
        /* Control moved from EORI.B #1,D0 (admitted by plan 05-22 rerun 10). */
        {{0x0a, 0x50, 0x00, 0x01}, "EORI.W #1,(A0)"},
    };
    for (size_t index = 0u; index < sizeof(neighbors) / sizeof(neighbors[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(neighbors[index].program, 4u));
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(32));
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason,
                                  neighbors[index].name);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* ORI.B #<data>,Dn (guest demanded, plan 05-21 rerun 9). Semantics: M68000
 * Family Programmer's Reference Manual ORI, pp. 4-152 to 4-153 (the low byte of
 * Dn is ORed with the immediate byte, taken from the low byte of the extension
 * word; Dn[31:8] preserved; N and Z from the byte, V and C cleared, X
 * unaffected). Timing: MC68000 User's Manual Rev. 9.1 Table 8-5 (printed p.
 * 8-5), ORI byte to Dn 8(2/0). Bus-tally reconciliation: the no-prefetch core
 * reads the opcode and the immediate word (2 reads, 0 writes), equal to
 * Section 8 with no refill read. */
static void ori_byte_immediate_to_data_register_ors_in_8_cycles(void) {
    static const struct {
        uint8_t program[4];
        unsigned destination;
        uint32_t before;
        uint16_t sr_before;
        uint32_t after;
        uint16_t sr_after;
    } cases[] = {
        {{0x00, 0x00, 0x00, 0x0f}, 0u, UINT32_C(0x1234ab00), UINT16_C(0x2700),
         UINT32_C(0x1234ab0f), UINT16_C(0x2700)},
        {{0x00, 0x03, 0x12, 0x00}, 3u, UINT32_C(0xaaaa0000), UINT16_C(0x271f),
         UINT32_C(0xaaaa0000), UINT16_C(0x2714)},
        {{0x00, 0x07, 0x00, 0x80}, 7u, UINT32_C(0xffffff01), UINT16_C(0x2713),
         UINT32_C(0xffffff81), UINT16_C(0x2718)},
        {{0x00, 0x01, 0x00, 0xff}, 1u, UINT32_C(0xdead0000), UINT16_C(0x2700),
         UINT32_C(0xdead00ff), UINT16_C(0x2708)},
    };
    for (size_t index = 0u; index < sizeof(cases) / sizeof(cases[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(cases[index].program, 4u));
        owned_cpu_state state;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
        state.data_registers[cases[index].destination] = cases[index].before;
        state.sr = cases[index].sr_before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
        const size_t reads_before = memory.reads;
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(8));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(8u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(2u, memory.reads - reads_before);
        TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        owned_cpu_observation observation;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
        TEST_ASSERT_EQUAL_HEX32(cases[index].after,
                                observation.data_registers[cases[index].destination]);
        TEST_ASSERT_EQUAL_HEX16(cases[index].sr_after, observation.sr);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104), observation.pc);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* Unobserved neighbors of ORI.B #imm,Dn stay unsupported with no side effect:
 * ORI.B #imm,(An); ORI.B #imm,CCR; ORI.L #imm,Dn; EORI.B #imm,Dn. */
static void ori_byte_immediate_neighbors_stay_unsupported(void) {
    static const struct {
        uint8_t program[4];
        const char *name;
    } neighbors[] = {
        {{0x00, 0x10, 0x00, 0x01}, "ORI.B #1,(A0)"},
        {{0x00, 0x3c, 0x00, 0x01}, "ORI.B #1,CCR"},
        {{0x00, 0x80, 0x00, 0x01}, "ORI.L #imm,D0"},
        /* Control moved from EORI.B #1,D0 (admitted by plan 05-22 rerun 10). */
        {{0x0a, 0x50, 0x00, 0x01}, "EORI.W #1,(A0)"},
    };
    for (size_t index = 0u; index < sizeof(neighbors) / sizeof(neighbors[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(neighbors[index].program, 4u));
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(32));
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason,
                                  neighbors[index].name);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* EORI.B #<data>,Dn (guest demanded, plan 05-22 rerun 10). Semantics: M68000
 * Family Programmer's Reference Manual EORI, pp. 4-101 to 4-102 (the low byte
 * of Dn is exclusive-ORed with the immediate byte, taken from the low byte of
 * the extension word; Dn[31:8] preserved; N and Z from the byte, V and C
 * cleared, X unaffected). Timing: MC68000 User's Manual Rev. 9.1 Table 8-5
 * (printed p. 8-5), EORI byte to Dn 8(2/0). Bus-tally reconciliation: the
 * no-prefetch core reads the opcode and the immediate word (2 reads, 0
 * writes), equal to Section 8 with no refill read. */
static void eori_byte_immediate_to_data_register_xors_in_8_cycles(void) {
    static const struct {
        uint8_t program[4];
        unsigned destination;
        uint32_t before;
        uint16_t sr_before;
        uint32_t after;
        uint16_t sr_after;
    } cases[] = {
        {{0x0a, 0x00, 0x00, 0x0f}, 0u, UINT32_C(0x1234ab5a), UINT16_C(0x2700),
         UINT32_C(0x1234ab55), UINT16_C(0x2700)},
        {{0x0a, 0x03, 0x12, 0xa5}, 3u, UINT32_C(0xaaaa00a5), UINT16_C(0x271f),
         UINT32_C(0xaaaa0000), UINT16_C(0x2714)},
        {{0x0a, 0x07, 0x00, 0x80}, 7u, UINT32_C(0xffffff01), UINT16_C(0x2713),
         UINT32_C(0xffffff81), UINT16_C(0x2718)},
        {{0x0a, 0x01, 0x00, 0xff}, 1u, UINT32_C(0xdead00ff), UINT16_C(0x2700),
         UINT32_C(0xdead0000), UINT16_C(0x2704)},
    };
    for (size_t index = 0u; index < sizeof(cases) / sizeof(cases[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(cases[index].program, 4u));
        owned_cpu_state state;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
        state.data_registers[cases[index].destination] = cases[index].before;
        state.sr = cases[index].sr_before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
        const size_t reads_before = memory.reads;
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(8));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(8u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(2u, memory.reads - reads_before);
        TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        owned_cpu_observation observation;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
        TEST_ASSERT_EQUAL_HEX32(cases[index].after,
                                observation.data_registers[cases[index].destination]);
        TEST_ASSERT_EQUAL_HEX16(cases[index].sr_after, observation.sr);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104), observation.pc);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* Unobserved neighbors of EORI.B #imm,Dn stay unsupported with no side effect:
 * EORI.B #imm,(An); EORI.B #imm,(An)+; EORI.B #imm,CCR; EORI.W #imm,Dn;
 * EORI.L #imm,Dn; SUBI.W #imm,Dn (formerly SUBI.B, moved by rerun 16). */
static void eori_byte_immediate_neighbors_stay_unsupported(void) {
    static const struct {
        uint8_t program[4];
        const char *name;
    } neighbors[] = {
        {{0x0a, 0x10, 0x00, 0x01}, "EORI.B #1,(A0)"},
        {{0x0a, 0x18, 0x00, 0x01}, "EORI.B #1,(A0)+"},
        {{0x0a, 0x3c, 0x00, 0x01}, "EORI.B #1,CCR"},
        {{0x0a, 0x40, 0x00, 0x01}, "EORI.W #1,D0"},
        {{0x0a, 0x80, 0x00, 0x00}, "EORI.L #imm,D0"},
        /* Control moved from SUBI.B #1,D0 (admitted by plan 05-22 rerun 16). */
        {{0x04, 0x40, 0x00, 0x01}, "SUBI.W #1,D0"},
    };
    for (size_t index = 0u; index < sizeof(neighbors) / sizeof(neighbors[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(neighbors[index].program, 4u));
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(32));
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason,
                                  neighbors[index].name);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* Guest-observed encoding (05-20): OR.L Dm,Dn. PRM section 4 OR, pp. 4-150 to
 * 4-151 (opmode 010: <ea> OR Dn -> Dn; N/Z from the long result, V/C clear,
 * X preserved); UM Rev. 9.1 Table 8-4 (p. 8-4): OR long <ea>,Dn 6(1/0)+**
 * where footnote ** raises the base time to 8 for register direct, so 8(1/0). */
static void or_long_data_register_to_data_register_uses_8_cycles(void) {
    static const struct {
        uint8_t program[2];
        unsigned source;
        unsigned destination;
        uint32_t source_value;
        uint32_t destination_value;
        uint32_t expected;
        uint16_t sr_before;
        uint16_t sr_after;
    } cases[] = {
        {{0x88, 0x84}, 4u, 4u, UINT32_C(0x00000000), UINT32_C(0x00000000), UINT32_C(0x00000000),
         UINT16_C(0x271f), UINT16_C(0x2714)},
        {{0x88, 0x84}, 4u, 4u, UINT32_C(0x80000001), UINT32_C(0x80000001), UINT32_C(0x80000001),
         UINT16_C(0x2700), UINT16_C(0x2708)},
        {{0x84, 0x81}, 1u, 2u, UINT32_C(0x0000ff00), UINT32_C(0x12340056), UINT32_C(0x1234ff56),
         UINT16_C(0x2713), UINT16_C(0x2710)},
        {{0x8e, 0x83}, 3u, 7u, UINT32_C(0x00ff0000), UINT32_C(0x80000000), UINT32_C(0x80ff0000),
         UINT16_C(0x2700), UINT16_C(0x2708)},
    };
    for (size_t index = 0u; index < sizeof(cases) / sizeof(cases[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(cases[index].program, 2u));
        owned_cpu_state state;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
        state.data_registers[cases[index].destination] = cases[index].destination_value;
        state.data_registers[cases[index].source] = cases[index].source_value;
        state.sr = cases[index].sr_before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
        const size_t reads_before = memory.reads;
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(8));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(8u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(1u, memory.reads - reads_before);
        TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        owned_cpu_observation observation;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
        TEST_ASSERT_EQUAL_HEX32(cases[index].expected,
                                observation.data_registers[cases[index].destination]);
        if (cases[index].source != cases[index].destination)
            TEST_ASSERT_EQUAL_HEX32(cases[index].source_value,
                                    observation.data_registers[cases[index].source]);
        TEST_ASSERT_EQUAL_HEX16(cases[index].sr_after, observation.sr);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102), observation.pc);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

static void or_long_data_register_neighbors_stay_unsupported(void) {
    static const struct {
        uint8_t program[2];
        const char *name;
    } neighbors[] = {
        {{0x84, 0x10}, "OR.B (A0),D2 (memory source excluded from this slice)"},
        {{0x84, 0x41}, "OR.W D1,D2"},
        {{0x84, 0x91}, "OR.L (A1),D2"},
        {{0x85, 0x91}, "OR.L D2,(A1)"},
        {{0x84, 0xc1}, "DIVU D1,D2"},
    };
    for (size_t index = 0u; index < sizeof(neighbors) / sizeof(neighbors[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(neighbors[index].program, 2u));
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(32));
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason,
                                  neighbors[index].name);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* Guest-observed encoding (05-20): MOVE.L #<data>,(An). PRM section 4 MOVE,
 * pp. 4-116 to 4-118 (high word then low word; N/Z from the long value, V/C
 * clear, X preserved, An unchanged); UM Rev. 9.1 Table 8-3 (p. 8-3): immediate
 * source to (An) destination 20(3/2): the fixture sees opcode plus two
 * immediate words (3 reads) and two word writes. */
static void move_long_immediate_to_address_indirect_writes_two_words_in_20_cycles(void) {
    static const struct {
        uint8_t program[6];
        unsigned address_register;
        uint32_t address;
        uint16_t sr_before;
        uint16_t sr_after;
    } cases[] = {
        {{0x2e, 0xbc, 0x89, 0xab, 0xcd, 0xef}, 7u, UINT32_C(0x1c0), UINT16_C(0x271f),
         UINT16_C(0x2718)},
        {{0x20, 0xbc, 0x00, 0x00, 0x00, 0x00}, 0u, UINT32_C(0x180), UINT16_C(0x2710),
         UINT16_C(0x2714)},
        {{0x24, 0xbc, 0x12, 0x34, 0x56, 0x78}, 2u, UINT32_C(0x1a0), UINT16_C(0x2703),
         UINT16_C(0x2700)},
    };
    for (size_t index = 0u; index < sizeof(cases) / sizeof(cases[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(cases[index].program, 6u));
        owned_cpu_state state;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
        state.address_registers[cases[index].address_register] = cases[index].address;
        if (cases[index].address_register == 7u) state.ssp = cases[index].address;
        state.sr = cases[index].sr_before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
        const size_t reads_before = memory.reads;
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(20));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(20u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(3u, memory.reads - reads_before);
        TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
        TEST_ASSERT_EQUAL_UINT(2u, memory.write_attempts);
        TEST_ASSERT_EQUAL_HEX32(cases[index].address, memory.write_addresses[0]);
        TEST_ASSERT_EQUAL_HEX32(cases[index].address + 2u, memory.write_addresses[1]);
        TEST_ASSERT_EQUAL_HEX16(((uint16_t)cases[index].program[2] << 8) | cases[index].program[3],
                                memory.write_values[0]);
        TEST_ASSERT_EQUAL_HEX16(((uint16_t)cases[index].program[4] << 8) | cases[index].program[5],
                                memory.write_values[1]);
        owned_cpu_observation observation;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
        TEST_ASSERT_EQUAL_HEX32(cases[index].address,
                                observation.address_registers[cases[index].address_register]);
        TEST_ASSERT_EQUAL_HEX16(cases[index].sr_after, observation.sr);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x106), observation.pc);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

static void move_long_immediate_to_address_indirect_neighbors_stay_unsupported(void) {
    static const struct {
        uint8_t program[6];
        const char *name;
    } neighbors[] = {
        {{0x30, 0xbc, 0x00, 0x01, 0x00, 0x00}, "MOVE.W #imm,(A0)"},
        {{0x21, 0x3c, 0x00, 0x01, 0x00, 0x00}, "MOVE.L #imm,-(A0)"},
        {{0x20, 0xb8, 0x00, 0x01, 0x00, 0x00}, "MOVE.L (xxx).W,(A0)"},
        {{0x20, 0x9c, 0x00, 0x01, 0x00, 0x00}, "MOVE.L (A4)+,(A0)"},
    };
    for (size_t index = 0u; index < sizeof(neighbors) / sizeof(neighbors[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(neighbors[index].program, 6u));
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(32));
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason,
                                  neighbors[index].name);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* Guest-observed encoding (05-20): CLR.B (xxx).L. PRM section 4 CLR, pp. 4-73
 * to 4-74 (the MC68000 reads the byte before clearing it; N=0, Z=1, V=0, C=0,
 * X unchanged); UM Rev. 9.1 Table 8-6 (p. 8-6) CLR byte memory 8(1/1) plus
 * Table 8-1 (p. 8-2) (xxx).L byte 12(3/0) = 20(4/1): the fixture sees three
 * word reads (opcode, two address words), one operand byte read and one write. */
static void clr_byte_absolute_long_reads_then_clears_in_20_cycles(void) {
    create_cpu();
    const uint8_t program[] = {0x42, 0x39, 0x00, 0x00, 0x01, 0xe0}; /* CLR.B ($0001e0).L */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    memory.rom[0x1e0] = 0x5au;
    memory.rom[0x1e1] = 0xa5u;
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.sr = UINT16_C(0x271f); /* X N Z V C beforehand -> N, V, C cleared; Z set */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    const size_t reads_before = memory.reads;
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(20));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(20u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(3u, memory.reads - reads_before);
    TEST_ASSERT_EQUAL_UINT(1u, memory.byte_reads);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1e0), memory.byte_read_addresses[0]);
    TEST_ASSERT_EQUAL_UINT(1u, memory.write_attempts);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1e0), memory.byte_write_addresses[0]);
    TEST_ASSERT_EQUAL_HEX8(0x00u, memory.byte_write_values[0]);
    TEST_ASSERT_EQUAL_HEX8(0x00u, memory.rom[0x1e0]);
    TEST_ASSERT_EQUAL_HEX8(0xa5u, memory.rom[0x1e1]);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x106), observation.pc);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2714), observation.sr);

    /* A write that is rejected after the read is a host fault. */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    memory.fail_write_on = memory.write_attempts + 1u;
    result = owned_cpu_run(cpu, UINT64_C(20));
    TEST_ASSERT_EQUAL(OWNED_CPU_HOST_FAULT, result.reason);
}

static void clr_byte_absolute_long_neighbors_stay_unsupported(void) {
    static const struct {
        uint8_t program[6];
        const char *name;
    } neighbors[] = {
        /* Control moved from CLR.W (xxx).L: plan 05-25 rerun 22 admits it. */
        {{0x42, 0x78, 0x01, 0xe0, 0x00, 0x00}, "CLR.W (xxx).W"},
        {{0x42, 0xb9, 0x00, 0x00, 0x01, 0xe0}, "CLR.L (xxx).L"},
        {{0x42, 0x38, 0x01, 0xe0, 0x00, 0x00}, "CLR.B (xxx).W"},
        {{0x42, 0x15, 0x00, 0x00, 0x00, 0x00}, "CLR.B (A5)"},
        {{0x42, 0x00, 0x00, 0x00, 0x00, 0x00}, "CLR.B D0"},
    };
    for (size_t index = 0u; index < sizeof(neighbors) / sizeof(neighbors[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(neighbors[index].program, 6u));
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(32));
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason,
                                  neighbors[index].name);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

static void move_byte_data_register_to_address_indirect_writes_one_byte(void) {
    create_cpu();
    const uint8_t program[] = {0x18, 0x83}; /* MOVE.B D3,(A4) */
    memory.rom[0x180] = 0x5au;
    memory.rom[0x181] = 0x5au;
    memory.rom[0x182] = 0x5au;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.address_registers[4] = UINT32_C(0x181);
    state.data_registers[3] = UINT32_C(0x12345681);
    state.sr = UINT16_C(0x271f);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(8));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(8u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(1u, memory.write_attempts);
    TEST_ASSERT_EQUAL_UINT(1u, memory.successful_writes);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x181), memory.byte_write_addresses[0]);
    TEST_ASSERT_EQUAL_HEX8(0x81u, memory.byte_write_values[0]);
    TEST_ASSERT_EQUAL_HEX8(0x5au, memory.rom[0x180]);
    TEST_ASSERT_EQUAL_HEX8(0x81u, memory.rom[0x181]);
    TEST_ASSERT_EQUAL_HEX8(0x5au, memory.rom[0x182]);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x12345681), observation.data_registers[3]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2718), observation.sr);

    const uint8_t unsupported_predecrement[] = {0x19, 0x03};
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(
        unsupported_predecrement, sizeof(unsupported_predecrement)));
    result = owned_cpu_run(cpu, UINT64_C(8));
    TEST_ASSERT_EQUAL(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason);
}

/* Guest-observed encoding (05-27): MOVE.B (d16,An),(An). The source
 * displacement is signed, byte reads and writes allow odd addresses, and
 * MOVE updates N/Z/V/C while preserving X. PRM section 4 MOVE, pp. 4-116 to
 * 4-118; User's Manual Rev. 9.1 Table 8-2 (printed p. 8-2): (d16,An) to
 * (An) is 16(3/1). */
static void move_byte_displacement_to_address_indirect_uses_16_cycles(void) {
    create_cpu();
    const uint8_t program[] = {
        0x1a, 0xac, 0xff, 0xfc, /* MOVE.B (-4,A4),(A5) */
        0x1c, 0xab, 0x00, 0x00  /* MOVE.B (0,A3),(A6) */
    };
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    memory.rom[0x17d] = 0x80u;
    memory.rom[0x180] = 0x5au;
    memory.rom[0x181] = 0x5au;
    memory.rom[0x182] = 0x5au;
    memory.rom[0x183] = 0x5au;
    memory.rom[0x190] = 0u;
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.address_registers[3] = UINT32_C(0x190);
    state.address_registers[4] = UINT32_C(0x181);
    state.address_registers[5] = UINT32_C(0x181);
    state.address_registers[6] = UINT32_C(0x182);
    state.data_registers[3] = UINT32_C(0x12345678);
    state.sr = UINT16_C(0x271f); /* X N Z V C set before negative byte */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));

    size_t reads_before = memory.reads;
    size_t byte_reads_before = memory.byte_reads;
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(16));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(16u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(2u, memory.reads - reads_before);
    TEST_ASSERT_EQUAL_UINT(1u, memory.byte_reads - byte_reads_before);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x17d), memory.byte_read_addresses[byte_reads_before]);
    TEST_ASSERT_EQUAL_UINT(1u, memory.write_attempts);
    TEST_ASSERT_EQUAL_UINT(1u, memory.successful_writes);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x181), memory.byte_write_addresses[0]);
    TEST_ASSERT_EQUAL_HEX8(UINT8_C(0x80), memory.byte_write_values[0]);
    TEST_ASSERT_EQUAL_HEX8(UINT8_C(0x5a), memory.rom[0x180]);
    TEST_ASSERT_EQUAL_HEX8(UINT8_C(0x80), memory.rom[0x181]);
    TEST_ASSERT_EQUAL_HEX8(UINT8_C(0x5a), memory.rom[0x182]);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104), observation.pc);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x181), observation.address_registers[4]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x181), observation.address_registers[5]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x12345678), observation.data_registers[3]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2718), observation.sr);

    /* A zero source sets Z, clears N/V/C and still preserves X. */
    reads_before = memory.reads;
    byte_reads_before = memory.byte_reads;
    result = owned_cpu_run(cpu, UINT64_C(16));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(16u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(2u, memory.reads - reads_before);
    TEST_ASSERT_EQUAL_UINT(1u, memory.byte_reads - byte_reads_before);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x190), memory.byte_read_addresses[byte_reads_before]);
    TEST_ASSERT_EQUAL_UINT(2u, memory.write_attempts);
    TEST_ASSERT_EQUAL_UINT(2u, memory.successful_writes);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x182), memory.byte_write_addresses[1]);
    TEST_ASSERT_EQUAL_HEX8(UINT8_C(0x00), memory.byte_write_values[1]);
    TEST_ASSERT_EQUAL_HEX8(UINT8_C(0x00), memory.rom[0x182]);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x108), observation.pc);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x190), observation.address_registers[3]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x182), observation.address_registers[6]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2714), observation.sr);
}

static void move_byte_displacement_to_address_indirect_neighbors_stay_unsupported(void) {
    static const struct {
        uint8_t program[4];
        const char *name;
    } neighbors[] = {
        {{0x1b, 0xac, 0x00, 0x00}, "MOVE.B (d16,A4),(d8,A5,Xn)"},
        {{0x3a, 0xac, 0x00, 0x00}, "MOVE.W (d16,A4),(A5)"},
        {{0x1a, 0x94, 0x00, 0x00}, "MOVE.B (A4),(A5)"},
    };
    for (size_t index = 0u; index < sizeof(neighbors) / sizeof(neighbors[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(neighbors[index].program, 4u));
        owned_cpu_state state;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
        state.address_registers[4] = UINT32_C(0x180);
        state.address_registers[5] = UINT32_C(0x190);
        state.data_registers[3] = UINT32_C(0x12345678);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(32));
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason,
                                  neighbors[index].name);
        owned_cpu_observation observation;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
        TEST_ASSERT_EQUAL_HEX32_MESSAGE(UINT32_C(0x180), observation.address_registers[4],
                                        neighbors[index].name);
        TEST_ASSERT_EQUAL_HEX32_MESSAGE(UINT32_C(0x190), observation.address_registers[5],
                                        neighbors[index].name);
        TEST_ASSERT_EQUAL_UINT_MESSAGE(0u, memory.write_attempts, neighbors[index].name);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* Guest-observed no-input attract continuation: MOVE.B (d16,An),(d16,Am).
 * Both displacements are signed and fetched source-first; byte data can be at
 * odd addresses. MOVE sets N/Z from the copied byte, clears V/C and preserves
 * X. MC68000 User's Manual Rev. 9.1 Table 8-2 (printed p. 8-2): displacement
 * source to displacement destination is 20(3/1). */
static void move_byte_displacement_to_displacement_covers_all_register_pairs_in_20_cycles(void) {
    static const uint8_t values[] = {0u, 0x80u, 0x7fu, 0xffu};
    for (unsigned source_reg = 0u; source_reg < 8u; ++source_reg) {
        for (unsigned destination_reg = 0u; destination_reg < 8u;
             ++destination_reg) {
            memset(&memory, 0, sizeof(memory));
            create_cpu();
            uint8_t program[6];
            size_t length = 0u;
            const uint16_t opcode = (uint16_t)(UINT16_C(0x1168) |
                (uint16_t)(destination_reg << 9) | (uint16_t)source_reg);
            const int16_t source_displacement =
                (int16_t)((int)source_reg * 2 - 6);
            const int16_t destination_displacement =
                (int16_t)(6 - (int)destination_reg * 2);
            emit_word(program, &length, opcode);
            emit_word(program, &length, (uint16_t)source_displacement);
            emit_word(program, &length, (uint16_t)destination_displacement);
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              reset_with_program(program, length));

            owned_cpu_state before;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_capture_state(cpu, &before));
            for (unsigned reg = 0u; reg < 8u; ++reg)
                before.address_registers[reg] =
                    UINT32_C(0x180) + (uint32_t)reg * UINT32_C(0x20);
            before.ssp = before.address_registers[7];
            before.sr = UINT16_C(0x271f);
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_restore_state(cpu, &before));

            const uint32_t source_address = before.address_registers[source_reg] +
                (uint32_t)(int32_t)source_displacement;
            const uint32_t destination_address =
                before.address_registers[destination_reg] +
                (uint32_t)(int32_t)destination_displacement;
            const uint8_t value = values[(source_reg * 8u + destination_reg) %
                                         (sizeof(values) / sizeof(values[0]))];
            memory.rom[destination_address] = UINT8_C(0x5a);
            memory.rom[source_address] = value;

            const size_t reads_before = memory.reads;
            const size_t byte_reads_before = memory.byte_reads;
            const size_t writes_before = memory.write_attempts;
            const owned_cpu_run_result result =
                owned_cpu_run(cpu, UINT64_C(20));
            TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
            TEST_ASSERT_EQUAL_UINT64(UINT64_C(20), result.elapsed_cycles);
            TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
            TEST_ASSERT_EQUAL_UINT(reads_before + 3u, memory.reads);
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100),
                                    memory.read_addresses[reads_before]);
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102),
                                    memory.read_addresses[reads_before + 1u]);
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104),
                                    memory.read_addresses[reads_before + 2u]);
            TEST_ASSERT_EQUAL_UINT(byte_reads_before + 1u, memory.byte_reads);
            TEST_ASSERT_EQUAL_HEX32(source_address,
                                    memory.byte_read_addresses[byte_reads_before]);
            TEST_ASSERT_EQUAL_UINT(writes_before + 1u, memory.write_attempts);
            TEST_ASSERT_EQUAL_HEX32(destination_address,
                                    memory.byte_write_addresses[writes_before]);
            TEST_ASSERT_EQUAL_HEX8(value,
                                   memory.byte_write_values[writes_before]);
            TEST_ASSERT_EQUAL_HEX8(value, memory.rom[destination_address]);

            owned_cpu_state after;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_capture_state(cpu, &after));
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x106), after.pc);
            for (unsigned reg = 0u; reg < 8u; ++reg)
                TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg],
                                        after.address_registers[reg]);
            TEST_ASSERT_EQUAL_HEX32(before.ssp, after.ssp);
            uint16_t expected_sr = UINT16_C(0x2710);
            if (value == 0u)
                expected_sr = (uint16_t)(expected_sr | UINT16_C(0x0004));
            if ((value & UINT8_C(0x80)) != 0u)
                expected_sr = (uint16_t)(expected_sr | UINT16_C(0x0008));
            TEST_ASSERT_EQUAL_HEX16(expected_sr, after.sr);
            owned_cpu_destroy(cpu);
            cpu = NULL;
        }
    }
}

/* Guest-observed encoding (05-27): MOVE.B (d16,An),Dn. The signed
 * displacement can produce an odd byte address; only Dn's low byte changes.
 * MOVE sets N/Z from the source byte, clears V/C and preserves X. PRM MOVE,
 * pp. 4-116 to 4-118; User's Manual Rev. 9.1 Table 8-2 (printed p. 8-2):
 * (d16,An) to Dn is 12(3/0). */
static void move_byte_displacement_to_data_register_uses_12_cycles(void) {
    create_cpu();
    const uint8_t program[] = {
        0x14, 0x2c, 0xff, 0xfc, /* MOVE.B (-4,A4),D2 */
        0x14, 0x2c, 0x00, 0x00  /* MOVE.B (0,A4),D2 */
    };
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    memory.rom[0x17d] = 0x80u;
    memory.rom[0x181] = 0u;
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.address_registers[4] = UINT32_C(0x181);
    state.data_registers[2] = UINT32_C(0x1234567f);
    state.sr = UINT16_C(0x271f); /* X N Z V C set before negative byte */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));

    size_t reads_before = memory.reads;
    size_t byte_reads_before = memory.byte_reads;
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(12));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(12u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(2u, memory.reads - reads_before);
    TEST_ASSERT_EQUAL_UINT(1u, memory.byte_reads - byte_reads_before);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x17d), memory.byte_read_addresses[byte_reads_before]);
    TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104), observation.pc);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x181), observation.address_registers[4]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x12345680), observation.data_registers[2]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2718), observation.sr);

    /* A zero source sets Z, clears N/V/C and still preserves X. */
    reads_before = memory.reads;
    byte_reads_before = memory.byte_reads;
    result = owned_cpu_run(cpu, UINT64_C(12));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(12u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(2u, memory.reads - reads_before);
    TEST_ASSERT_EQUAL_UINT(1u, memory.byte_reads - byte_reads_before);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x181), memory.byte_read_addresses[byte_reads_before]);
    TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x108), observation.pc);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x181), observation.address_registers[4]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x12345600), observation.data_registers[2]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2714), observation.sr);
}

static void move_byte_displacement_to_data_register_neighbors_stay_unsupported(void) {
    static const struct {
        uint8_t program[4];
        const char *name;
    } neighbors[] = {
        {{0x34, 0x6c, 0x00, 0x00}, "MOVEA.W (d16,A4),A2"},
        {{0x14, 0x6c, 0x00, 0x00}, "MOVE.B (d16,A4),A2"},
        {{0x14, 0x14, 0x00, 0x00}, "MOVE.B (A4),D2"},
    };
    for (size_t index = 0u; index < sizeof(neighbors) / sizeof(neighbors[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(neighbors[index].program, 4u));
        owned_cpu_state state;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
        state.address_registers[4] = UINT32_C(0x180);
        state.address_registers[2] = UINT32_C(0x190);
        state.data_registers[2] = UINT32_C(0x12345678);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
        owned_cpu_observation before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &before));
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(32));
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason,
                                  neighbors[index].name);
        owned_cpu_observation after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
        TEST_ASSERT_EQUAL_HEX32_MESSAGE(before.pc, after.pc, neighbors[index].name);
        TEST_ASSERT_EQUAL_HEX32_MESSAGE(UINT32_C(0x180), after.address_registers[4],
                                        neighbors[index].name);
        TEST_ASSERT_EQUAL_HEX32_MESSAGE(UINT32_C(0x12345678), after.data_registers[2],
                                        neighbors[index].name);
        TEST_ASSERT_EQUAL_UINT_MESSAGE(0u, memory.byte_reads, neighbors[index].name);
        TEST_ASSERT_EQUAL_UINT_MESSAGE(0u, memory.write_attempts, neighbors[index].name);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* MOVE.B Dn,(d16,An) (guest demanded, plan 05-27). PRM section 4 MOVE,
 * pp. 4-116 to 4-118: move the low byte, set N/Z, clear V/C, preserve X.
 * User's Manual Rev. 9.1 Table 8-2 (printed p. 8-2): Dn to (d16,An) is
 * 12(2/1), including the extension-word read and byte store. */
/* Bounded selected continuation: MOVE.W (d16,An),Dn. */
static void move_word_displacement_to_data_register_uses_12_cycles(void) {
    static const uint16_t values[] = {
        UINT16_C(0x8001), UINT16_C(0x0000), UINT16_C(0x7fff)};
    static const uint16_t initial_sr[] = {
        UINT16_C(0x271f), UINT16_C(0x2700), UINT16_C(0x271f)};
    static const uint16_t expected_sr[] = {
        UINT16_C(0x2718), UINT16_C(0x2704), UINT16_C(0x2710)};
    for (unsigned base = 0u; base < 8u; ++base) {
        for (unsigned destination = 0u; destination < 8u; ++destination) {
            for (unsigned value_index = 0u; value_index < 3u; ++value_index) {
                memset(&memory, 0, sizeof(memory));
                create_cpu();
                uint8_t program[4];
                size_t length = 0u;
                const uint16_t opcode = (uint16_t)(UINT16_C(0x3028) |
                    (uint16_t)(destination << 9) | (uint16_t)base);
                emit_word(program, &length, opcode);
                emit_word(program, &length, UINT16_C(0xfffe));
                TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                  reset_with_program(program, length));

                const uint32_t base_address =
                    UINT32_C(0x190) + (uint32_t)base * UINT32_C(8);
                const uint32_t source_address = base_address - UINT32_C(2);
                memory.rom[source_address] =
                    (uint8_t)(values[value_index] >> 8);
                memory.rom[source_address + UINT32_C(1)] =
                    (uint8_t)values[value_index];
                owned_cpu_state before;
                TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                  owned_cpu_capture_state(cpu, &before));
                for (unsigned reg = 0u; reg < 8u; ++reg)
                    before.data_registers[reg] = UINT32_C(0xa5a50000) | reg;
                before.data_registers[destination] =
                    (before.data_registers[destination] & UINT32_C(0xffff0000)) |
                    UINT32_C(0x1234);
                before.address_registers[base] = base_address;
                if (base == 7u) before.ssp = base_address;
                before.sr = initial_sr[value_index];
                TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                  owned_cpu_restore_state(cpu, &before));

                const size_t reads_before = memory.reads;
                const size_t byte_reads_before = memory.byte_reads;
                const size_t writes_before = memory.write_attempts;
                const owned_cpu_run_result result =
                    owned_cpu_run(cpu, UINT64_C(12));
                TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
                TEST_ASSERT_EQUAL_UINT64(UINT64_C(12), result.elapsed_cycles);
                TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
                TEST_ASSERT_EQUAL_UINT(3u, memory.reads - reads_before);
                TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100),
                    memory.read_addresses[reads_before]);
                TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102),
                    memory.read_addresses[reads_before + 1u]);
                TEST_ASSERT_EQUAL_HEX32(source_address,
                    memory.read_addresses[reads_before + 2u]);
                TEST_ASSERT_EQUAL_UINT(byte_reads_before, memory.byte_reads);
                TEST_ASSERT_EQUAL_UINT(writes_before, memory.write_attempts);

                owned_cpu_observation after;
                TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                  owned_cpu_observe(cpu, &after));
                TEST_ASSERT_EQUAL_HEX16(expected_sr[value_index], after.sr);
                TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104), after.pc);
                for (unsigned reg = 0u; reg < 8u; ++reg) {
                    const uint32_t expected = reg == destination
                        ? (before.data_registers[reg] & UINT32_C(0xffff0000)) |
                          values[value_index]
                        : before.data_registers[reg];
                    TEST_ASSERT_EQUAL_HEX32(expected, after.data_registers[reg]);
                }
                for (unsigned reg = 0u; reg < 8u; ++reg) {
                    const uint32_t expected = reg == base ? base_address
                        : before.address_registers[reg];
                    TEST_ASSERT_EQUAL_HEX32(expected, after.address_registers[reg]);
                }
                TEST_ASSERT_EQUAL_HEX32(before.ssp, after.ssp);
                owned_cpu_destroy(cpu);
                cpu = NULL;
            }
        }
    }
}

static void move_word_displacement_odd_source_enters_vector_three_before_read(void) {
    setUp();
    create_cpu();
    const uint8_t program[] = {0x34u, 0x2cu, 0x00u, 0x00u};
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      reset_with_program(program, sizeof(program)));
    set_vector(12u, UINT32_C(0x140));
    owned_cpu_state before;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
    before.address_registers[4] = UINT32_C(0x181);
    before.data_registers[2] = UINT32_C(0xfacebeef);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      owned_cpu_restore_state(cpu, &before));
    const size_t reads_before = memory.reads;
    const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(50));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(UINT64_C(50), result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(0u, result.instructions);
    owned_cpu_observation after;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
    TEST_ASSERT_EQUAL_UINT8(3u, after.last_exception_vector);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x140), after.pc);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x181), after.address_registers[4]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0xfacebeef), after.data_registers[2]);
    for (size_t i = reads_before; i < memory.reads && i < ROM_SIZE; ++i)
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x181), memory.read_addresses[i]);
    tearDown();
}

/* Guest-observed ADDX.W -(Ay),-(Ax). PRM section 4 ADDX, pp. 4-13 to 4-15,
 * defines memory-to-memory predecrement, carry-in from X, and sticky Z.
 * MC68000 UM Rev. 9.1 Table 8-11 (printed p. 8-9) gives 18(3/1), including the
 * opcode and two operand reads plus one result write. */
static void addx_word_predecrement_memory_to_memory_uses_18_cycles(void) {
    static const struct {
        uint16_t source;
        uint16_t destination;
        uint16_t initial_flags;
        uint16_t expected_result;
        uint16_t expected_flags;
    } cases[] = {
        {UINT16_C(0x0000), UINT16_C(0x0000), UINT16_C(0x000f),
         UINT16_C(0x0000), UINT16_C(0x0004)},
        {UINT16_C(0xffff), UINT16_C(0x0000), UINT16_C(0x001f),
         UINT16_C(0x0000), UINT16_C(0x0015)},
        {UINT16_C(0x7fff), UINT16_C(0x0000), UINT16_C(0x0014),
         UINT16_C(0x8000), UINT16_C(0x000a)},
        {UINT16_C(0x8000), UINT16_C(0x8000), UINT16_C(0x0004),
         UINT16_C(0x0000), UINT16_C(0x0017)},
    };
    for (unsigned source_register = 0u; source_register < 8u; ++source_register) {
        for (unsigned destination_register = 0u; destination_register < 8u;
             ++destination_register) {
            for (size_t case_index = 0u;
                 case_index < sizeof(cases) / sizeof(cases[0]); ++case_index) {
                setUp();
                create_cpu();
                uint8_t program[2];
                size_t length = 0u;
                const uint16_t opcode = (uint16_t)(UINT16_C(0xd148) |
                    (uint16_t)(destination_register << 9) |
                    (uint16_t)source_register);
                emit_word(program, &length, opcode);
                TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                  reset_with_program(program, length));

                owned_cpu_state before;
                TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                  owned_cpu_capture_state(cpu, &before));
                uint32_t initial_addresses[8];
                for (unsigned reg = 0u; reg < 8u; ++reg) {
                    initial_addresses[reg] = UINT32_C(0x0120) +
                                             (uint32_t)reg * UINT32_C(0x20);
                    before.address_registers[reg] = initial_addresses[reg];
                }
                before.ssp = initial_addresses[7];
                before.sr = (uint16_t)(UINT16_C(0x2700) |
                                       cases[case_index].initial_flags);
                TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                  owned_cpu_restore_state(cpu, &before));

                const uint32_t source_address =
                    initial_addresses[source_register] - UINT32_C(2);
                const uint32_t destination_address =
                    initial_addresses[destination_register] -
                    (source_register == destination_register
                         ? UINT32_C(4) : UINT32_C(2));
                memory.rom[source_address] =
                    (uint8_t)(cases[case_index].source >> 8);
                memory.rom[source_address + 1u] =
                    (uint8_t)cases[case_index].source;
                memory.rom[destination_address] =
                    (uint8_t)(cases[case_index].destination >> 8);
                memory.rom[destination_address + 1u] =
                    (uint8_t)cases[case_index].destination;

                const size_t reads_before = memory.reads;
                const owned_cpu_run_result result =
                    owned_cpu_run(cpu, UINT64_C(18));
                TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
                TEST_ASSERT_EQUAL_UINT64(UINT64_C(18), result.elapsed_cycles);
                TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
                TEST_ASSERT_EQUAL_UINT(reads_before + 3u, memory.reads);
                TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100),
                                        memory.read_addresses[reads_before]);
                TEST_ASSERT_EQUAL_HEX32(source_address,
                                        memory.read_addresses[reads_before + 1u]);
                TEST_ASSERT_EQUAL_HEX32(destination_address,
                                        memory.read_addresses[reads_before + 2u]);
                TEST_ASSERT_EQUAL_UINT(1u, memory.write_attempts);
                TEST_ASSERT_EQUAL_UINT(1u, memory.successful_writes);
                TEST_ASSERT_EQUAL_HEX32(destination_address,
                                        memory.write_addresses[0]);
                TEST_ASSERT_EQUAL_HEX16(cases[case_index].expected_result,
                                        memory.write_values[0]);

                owned_cpu_observation after;
                TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                  owned_cpu_observe(cpu, &after));
                TEST_ASSERT_EQUAL_HEX16(
                    (uint16_t)(UINT16_C(0x2700) |
                               cases[case_index].expected_flags), after.sr);
                for (unsigned reg = 0u; reg < 8u; ++reg) {
                    uint32_t expected_address = initial_addresses[reg];
                    if (reg == source_register && reg == destination_register)
                        expected_address -= UINT32_C(4);
                    else if (reg == source_register || reg == destination_register)
                        expected_address -= UINT32_C(2);
                    TEST_ASSERT_EQUAL_HEX32(expected_address,
                                            after.address_registers[reg]);
                    TEST_ASSERT_EQUAL_HEX32(before.data_registers[reg],
                                            after.data_registers[reg]);
                }
                tearDown();
            }
        }
    }
}

static void addx_word_predecrement_odd_addresses_enter_vector_three(void) {
    for (unsigned odd_destination = 0u; odd_destination < 2u;
         ++odd_destination) {
        setUp();
        create_cpu();
        const uint8_t program[] = {0xd3u, 0x48u}; /* ADDX.W -(A0),-(A1) */
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          reset_with_program(program, sizeof(program)));
        set_vector(12u, UINT32_C(0x140));
        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_capture_state(cpu, &before));
        before.address_registers[0] = odd_destination != 0u
            ? UINT32_C(0x182) : UINT32_C(0x181);
        before.address_registers[1] = odd_destination != 0u
            ? UINT32_C(0x181) : UINT32_C(0x300);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_restore_state(cpu, &before));
        const uint32_t source_address = before.address_registers[0] - 2u;
        const uint32_t destination_address = before.address_registers[1] - 2u;
        memory.rom[source_address] = 0x12u;
        memory.rom[source_address + 1u] = 0x34u;
        const size_t reads_before = memory.reads;
        const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(50));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(UINT64_C(50), result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(0u, result.instructions);
        owned_cpu_observation after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
        TEST_ASSERT_EQUAL_UINT8(3u, after.last_exception_vector);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x140), after.pc);
        for (size_t read_index = reads_before;
             read_index < memory.reads && read_index < ROM_SIZE;
             ++read_index) {
            TEST_ASSERT_NOT_EQUAL(destination_address,
                                  memory.read_addresses[read_index]);
            if (odd_destination == 0u)
                TEST_ASSERT_NOT_EQUAL(source_address,
                                      memory.read_addresses[read_index]);
        }
        if (odd_destination != 0u) {
            int saw_source = 0;
            for (size_t read_index = reads_before;
                 read_index < memory.reads && read_index < ROM_SIZE;
                 ++read_index)
                saw_source |= memory.read_addresses[read_index] == source_address;
            TEST_ASSERT_EQUAL(1, saw_source);
        }
        tearDown();
    }
}

static void addx_word_neighbors_stay_unsupported(void) {
    static const uint8_t neighbors[][2] = {
        {0xd3u, 0x08u}, /* ADDX.B -(A0),-(A1) */
        {0xd3u, 0x88u}, /* ADDX.L -(A0),-(A1) */
        {0xd1u, 0x40u}, /* ADDX.W D0,D0 */
    };
    for (size_t index = 0u;
         index < sizeof(neighbors) / sizeof(neighbors[0]); ++index) {
        setUp();
        assert_unobserved_encoding_has_no_side_effect(neighbors[index], 2u);
        tearDown();
    }
}

/* MC68000 UM Rev. 9.1 Table 8-4 gives Dn-to-memory word ADD 8(1/1)+;
 * Table 8-1 adds 12(3/0) for an absolute-long word effective address. */
static void add_word_data_register_to_absolute_long_updates_memory_in_20_cycles(void) {
    static const struct {
        uint16_t source;
        uint16_t destination;
        uint16_t initial_flags;
        uint16_t expected_result;
        uint16_t expected_flags;
    } cases[] = {
        {UINT16_C(0x0001), UINT16_C(0xffff), UINT16_C(0x0010),
         UINT16_C(0x0000), UINT16_C(0x0015)},
        {UINT16_C(0x0001), UINT16_C(0x7fff), UINT16_C(0x0000),
         UINT16_C(0x8000), UINT16_C(0x000a)},
        {UINT16_C(0x8000), UINT16_C(0x8000), UINT16_C(0x0000),
         UINT16_C(0x0000), UINT16_C(0x0017)},
        {UINT16_C(0x0001), UINT16_C(0x0001), UINT16_C(0x001f),
         UINT16_C(0x0002), UINT16_C(0x0000)},
    };
    for (unsigned source_register = 0u; source_register < 8u;
         ++source_register) {
        for (size_t case_index = 0u;
             case_index < sizeof(cases) / sizeof(cases[0]); ++case_index) {
            setUp();
            create_cpu();
            const uint32_t bus_destination_address =
                UINT32_C(0x0180) + (uint32_t)source_register * UINT32_C(4);
            const uint32_t destination_address = source_register == 7u
                ? UINT32_C(0x0100019c) : bus_destination_address;
            uint8_t program[6];
            size_t length = 0u;
            emit_word(program, &length,
                (uint16_t)(UINT16_C(0xd179) |
                           (uint16_t)(source_register << 9)));
            emit_word(program, &length, (uint16_t)(destination_address >> 16));
            emit_word(program, &length, (uint16_t)destination_address);
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              reset_with_program(program, length));
            memory.rom[bus_destination_address] =
                (uint8_t)(cases[case_index].destination >> 8);
            memory.rom[bus_destination_address + 1u] =
                (uint8_t)cases[case_index].destination;
            owned_cpu_state before;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_capture_state(cpu, &before));
            for (unsigned reg = 0u; reg < 8u; ++reg)
                before.data_registers[reg] = UINT32_C(0xa5a50000) | reg;
            before.data_registers[source_register] =
                UINT32_C(0xface0000) | cases[case_index].source;
            before.sr = (uint16_t)(UINT16_C(0x2700) |
                                   cases[case_index].initial_flags);
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_restore_state(cpu, &before));

            const size_t reads_before = memory.reads;
            const owned_cpu_run_result result =
                owned_cpu_run(cpu, UINT64_C(20));
            TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
            TEST_ASSERT_EQUAL_UINT64(UINT64_C(20), result.elapsed_cycles);
            TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
            TEST_ASSERT_EQUAL_UINT(reads_before + 4u, memory.reads);
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100),
                                    memory.read_addresses[reads_before]);
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102),
                                    memory.read_addresses[reads_before + 1u]);
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104),
                                    memory.read_addresses[reads_before + 2u]);
            TEST_ASSERT_EQUAL_HEX32(bus_destination_address,
                                    memory.read_addresses[reads_before + 3u]);
            TEST_ASSERT_EQUAL_UINT(1u, memory.write_attempts);
            TEST_ASSERT_EQUAL_UINT(1u, memory.successful_writes);
            TEST_ASSERT_EQUAL_HEX32(bus_destination_address,
                                    memory.write_addresses[0]);
            TEST_ASSERT_EQUAL_HEX16(cases[case_index].expected_result,
                                    memory.write_values[0]);

            owned_cpu_observation after;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_observe(cpu, &after));
            TEST_ASSERT_EQUAL_HEX16(
                (uint16_t)(UINT16_C(0x2700) |
                           cases[case_index].expected_flags), after.sr);
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x106), after.pc);
            for (unsigned reg = 0u; reg < 8u; ++reg) {
                const uint32_t expected_data = reg == source_register
                    ? UINT32_C(0xface0000) | cases[case_index].source
                    : UINT32_C(0xa5a50000) | reg;
                TEST_ASSERT_EQUAL_HEX32(expected_data,
                                        after.data_registers[reg]);
                TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg],
                                        after.address_registers[reg]);
            }
            tearDown();
        }
    }
}

static void add_word_data_register_to_absolute_long_odd_target_takes_vector_three(void) {
    setUp();
    create_cpu();
    uint8_t program[] = {
        0xd1u, 0x79u, /* ADD.W D0,(xxx).L */
        0x00u, 0x00u, 0x01u, 0x81u};
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      reset_with_program(program, sizeof(program)));
    set_vector(12u, UINT32_C(0x140));
    const size_t reads_before = memory.reads;
    const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(50));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(UINT64_C(50), result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(0u, result.instructions);
    owned_cpu_observation after;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
    TEST_ASSERT_EQUAL_UINT8(3u, after.last_exception_vector);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x140), after.pc);
    for (size_t read_index = reads_before;
         read_index < memory.reads && read_index < ROM_SIZE; ++read_index)
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x181),
                              memory.read_addresses[read_index]);
    for (size_t write_index = 0u;
         write_index < memory.write_attempts && write_index < MAX_WRITES;
         ++write_index)
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x181),
                              memory.write_addresses[write_index]);
    tearDown();
}

static void add_word_data_register_to_absolute_long_neighbors_stay_unsupported(void) {
    static const uint8_t neighbors[][2] = {
        {0xd1u, 0x39u}, /* ADD.B D0,(xxx).L */
        {0xd1u, 0xb9u}, /* ADD.L D0,(xxx).L */
        {0xd1u, 0x78u}, /* ADD.W D0,(xxx).W */
        {0xd1u, 0x50u}, /* ADD.W D0,(A0) */
        {0xd1u, 0x60u}, /* ADD.W D0,-(A0) */
    };
    for (size_t index = 0u;
         index < sizeof(neighbors) / sizeof(neighbors[0]); ++index) {
        setUp();
        assert_unobserved_encoding_has_no_side_effect(neighbors[index], 2u);
        tearDown();
    }
}

/* Guest-observed ANDI.W #<data>,(xxx).L. The PRM ANDI entry (pp. 4-18 to
 * 4-19) specifies word AND, N/Z from the result, V/C clear, and X unchanged.
 * MC68000 UM Rev. 9.1 Table 8-5 p. 8-5 gives 12(2/1)+ for ANDI byte/word to
 * memory; Table 8-1 p. 8-2 adds 12(3/0) for an absolute-long word EA, totaling
 * 24(5/1), including the opcode, immediate, two address words, operand read,
 * and one operand write. These are the MC68000 tables, not MC68010 timing. */
static void andi_word_immediate_to_absolute_long_ands_in_24_cycles(void) {
    static const struct {
        uint16_t destination;
        uint16_t immediate;
        uint16_t initial_flags;
        uint16_t expected_result;
        uint16_t expected_flags;
    } cases[] = {
        {UINT16_C(0xffff), UINT16_C(0x0f0f), UINT16_C(0x001f),
         UINT16_C(0x0f0f), UINT16_C(0x0010)},
        {UINT16_C(0x8001), UINT16_C(0xf001), UINT16_C(0x0017),
         UINT16_C(0x8001), UINT16_C(0x0018)},
        {UINT16_C(0x00f0), UINT16_C(0x0f0f), UINT16_C(0x0007),
         UINT16_C(0x0000), UINT16_C(0x0004)},
    };
    for (size_t case_index = 0u;
         case_index < sizeof(cases) / sizeof(cases[0]); ++case_index) {
        setUp();
        create_cpu();
        const uint32_t bus_destination_address =
            UINT32_C(0x01c0) + (uint32_t)case_index * UINT32_C(4);
        const uint32_t destination_address = case_index == 2u
            ? UINT32_C(0x010001c8) : bus_destination_address;
        uint8_t program[8];
        size_t length = 0u;
        emit_word(program, &length, UINT16_C(0x0279)); /* ANDI.W #imm,(xxx).L */
        emit_word(program, &length, cases[case_index].immediate);
        emit_word(program, &length, (uint16_t)(destination_address >> 16));
        emit_word(program, &length, (uint16_t)destination_address);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          reset_with_program(program, length));
        memory.rom[bus_destination_address] =
            (uint8_t)(cases[case_index].destination >> 8);
        memory.rom[bus_destination_address + 1u] =
            (uint8_t)cases[case_index].destination;

        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_capture_state(cpu, &before));
        before.sr = (uint16_t)(UINT16_C(0x2700) |
                               cases[case_index].initial_flags);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_restore_state(cpu, &before));

        const size_t reads_before = memory.reads;
        const owned_cpu_run_result result =
            owned_cpu_run(cpu, UINT64_C(24));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(24u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(reads_before + 5u, memory.reads);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100),
                                memory.read_addresses[reads_before]);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102),
                                memory.read_addresses[reads_before + 1u]);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104),
                                memory.read_addresses[reads_before + 2u]);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x106),
                                memory.read_addresses[reads_before + 3u]);
        TEST_ASSERT_EQUAL_HEX32(bus_destination_address,
                                memory.read_addresses[reads_before + 4u]);
        TEST_ASSERT_EQUAL_UINT(1u, memory.write_attempts);
        TEST_ASSERT_EQUAL_UINT(1u, memory.successful_writes);
        TEST_ASSERT_EQUAL_HEX32(bus_destination_address,
                                memory.write_addresses[0]);
        TEST_ASSERT_EQUAL_HEX16(cases[case_index].expected_result,
                                memory.write_values[0]);

        owned_cpu_observation after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_observe(cpu, &after));
        TEST_ASSERT_EQUAL_HEX16(
            (uint16_t)(UINT16_C(0x2700) |
                       cases[case_index].expected_flags), after.sr);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x108), after.pc);
        for (unsigned reg = 0u; reg < 8u; ++reg) {
            TEST_ASSERT_EQUAL_HEX32(before.data_registers[reg],
                                    after.data_registers[reg]);
            TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg],
                                    after.address_registers[reg]);
        }
        TEST_ASSERT_EQUAL_HEX32(before.ssp, after.ssp);
        tearDown();
    }
}

static void andi_word_immediate_to_absolute_long_odd_target_takes_vector_three(void) {
    setUp();
    create_cpu();
    uint8_t program[] = {
        0x02u, 0x79u, /* ANDI.W #imm,(xxx).L */
        0x00u, 0x01u, 0x00u, 0x00u, 0x01u, 0x81u};
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      reset_with_program(program, sizeof(program)));
    set_vector(12u, UINT32_C(0x140));
    const size_t reads_before = memory.reads;
    const size_t writes_before = memory.write_attempts;
    const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(50));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(50u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(0u, result.instructions);
    owned_cpu_observation after;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
    TEST_ASSERT_EQUAL_UINT8(3u, after.last_exception_vector);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x140), after.pc);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102),
                            memory.read_addresses[reads_before + 1u]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104),
                            memory.read_addresses[reads_before + 2u]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x106),
                            memory.read_addresses[reads_before + 3u]);
    for (size_t read_index = reads_before;
         read_index < memory.reads && read_index < ROM_SIZE; ++read_index)
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x181),
                              memory.read_addresses[read_index]);
    for (size_t write_index = writes_before;
         write_index < memory.write_attempts && write_index < MAX_WRITES;
         ++write_index)
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x181),
                              memory.write_addresses[write_index]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2700), after.sr);
    tearDown();
}

static void andi_word_immediate_to_absolute_long_neighbors_stay_unsupported(void) {
    static const uint8_t neighbors[][2] = {
        {0x02u, 0x39u}, /* ANDI.B #imm,(xxx).L */
        {0x02u, 0xb9u}, /* ANDI.L #imm,(xxx).L */
        {0x02u, 0x78u}, /* ANDI.W #imm,(xxx).W */
        {0x02u, 0x50u}, /* ANDI.W #imm,(A0) */
        {0x02u, 0x7cu}, /* ANDI.W #imm,SR */
        {0x00u, 0x79u}, /* ORI.W #imm,(xxx).L */
        {0x0au, 0x79u}, /* EORI.W #imm,(xxx).L */
    };
    for (size_t index = 0u;
         index < sizeof(neighbors) / sizeof(neighbors[0]); ++index) {
        setUp();
        assert_unobserved_encoding_has_no_side_effect(neighbors[index], 2u);
        tearDown();
    }
}

/* Guest-observed CLR.W (An). MC68000 PRM CLR pp. 4-73 to 4-74 explicitly
 * requires a memory read before clearing. UM Rev. 9.1 Table 8-6 p. 8-6 gives
 * memory CLR word 8(1/1)+; Table 8-1 p. 8-2 adds 4(1/0) for (An), totaling
 * 12(2/1), including one operand read and one word write. */
static void clr_word_address_indirect_reads_then_clears_all_bases_in_12_cycles(void) {
    for (unsigned base_register = 0u; base_register < 8u; ++base_register) {
        setUp();
        create_cpu();
        uint8_t program[] = {0x42u, (uint8_t)(0x50u | base_register)};
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          reset_with_program(program, sizeof(program)));
        const uint32_t destination =
            UINT32_C(0x0180) + (uint32_t)base_register * UINT32_C(4);
        memory.rom[destination] = UINT8_C(0x8a);
        memory.rom[destination + 1u] = UINT8_C(0x5f);
        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_capture_state(cpu, &before));
        before.address_registers[base_register] = destination;
        if (base_register == 7u) before.ssp = destination;
        before.sr = UINT16_C(0x271f);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_restore_state(cpu, &before));

        const size_t reads_before = memory.reads;
        const owned_cpu_run_result result =
            owned_cpu_run(cpu, UINT64_C(12));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(12u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(reads_before + 2u, memory.reads);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100),
                                memory.read_addresses[reads_before]);
        TEST_ASSERT_EQUAL_HEX32(destination,
                                memory.read_addresses[reads_before + 1u]);
        TEST_ASSERT_EQUAL_UINT(1u, memory.write_attempts);
        TEST_ASSERT_EQUAL_UINT(1u, memory.successful_writes);
        TEST_ASSERT_EQUAL_HEX32(destination, memory.write_addresses[0]);
        TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x0000), memory.write_values[0]);

        owned_cpu_observation after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_observe(cpu, &after));
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102), after.pc);
        TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2714), after.sr);
        for (unsigned reg = 0u; reg < 8u; ++reg)
            TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg],
                                    after.address_registers[reg]);
        TEST_ASSERT_EQUAL_HEX32(before.ssp, after.ssp);
        tearDown();
    }
}

static void clr_word_address_indirect_odd_address_enters_vector_three_before_operand_access(void) {
    setUp();
    create_cpu();
    const uint8_t program[] = {0x42u, 0x50u}; /* CLR.W (A0) */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      reset_with_program(program, sizeof(program)));
    set_vector(12u, UINT32_C(0x140));
    owned_cpu_state before;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      owned_cpu_capture_state(cpu, &before));
    before.address_registers[0] = UINT32_C(0x0181);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      owned_cpu_restore_state(cpu, &before));
    const size_t reads_before = memory.reads;
    const size_t writes_before = memory.write_attempts;
    const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(50));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(50u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(0u, result.instructions);
    owned_cpu_observation after;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      owned_cpu_observe(cpu, &after));
    TEST_ASSERT_EQUAL_UINT8(3u, after.last_exception_vector);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x140), after.pc);
    for (size_t read_index = reads_before;
         read_index < memory.reads && read_index < ROM_SIZE; ++read_index)
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x181),
                              memory.read_addresses[read_index]);
    for (size_t write_index = writes_before;
         write_index < memory.write_attempts && write_index < MAX_WRITES;
         ++write_index)
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x181),
                              memory.write_addresses[write_index]);
    TEST_ASSERT_EQUAL_HEX16(before.sr, after.sr);
    tearDown();
}

static void clr_word_address_indirect_neighbors_stay_unsupported(void) {
    static const uint8_t neighbors[][2] = {
        {0x42u, 0x10u}, /* CLR.B (A0) */
        {0x42u, 0x58u}, /* CLR.W (A0)+ */
        {0x42u, 0x60u}, /* CLR.W -(A0) */
        {0x42u, 0x68u}, /* CLR.W (d16,A0) */
        {0x42u, 0x78u}, /* CLR.W (xxx).W */
        {0x44u, 0x50u}, /* NEG.W (A0) */
    };
    for (size_t index = 0u;
         index < sizeof(neighbors) / sizeof(neighbors[0]); ++index) {
        setUp();
        assert_unobserved_encoding_has_no_side_effect(neighbors[index], 2u);
        tearDown();
    }
}

static void move_byte_data_register_to_displacement_writes_one_byte_in_12_cycles(void) {
    setUp();
    create_cpu();
    const uint8_t program[] = {0x19u, 0x43u, 0xffu, 0xfcu};
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    memory.rom[0x17cu] = 0x5au;
    memory.rom[0x17du] = 0x5au;
    memory.rom[0x17eu] = 0x5au;
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.address_registers[4] = UINT32_C(0x181);
    state.data_registers[3] = UINT32_C(0x12345680);
    state.sr = UINT16_C(0x271f);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    size_t reads_before = memory.reads;
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(12));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(12u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(2u, (unsigned)(memory.reads - reads_before));
    TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
    TEST_ASSERT_EQUAL_UINT(1u, memory.write_attempts);
    TEST_ASSERT_EQUAL_UINT(1u, memory.successful_writes);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x17d), memory.byte_write_addresses[0]);
    TEST_ASSERT_EQUAL_HEX8(UINT8_C(0x80), memory.byte_write_values[0]);
    TEST_ASSERT_EQUAL_HEX8(UINT8_C(0x5a), memory.rom[0x17c]);
    TEST_ASSERT_EQUAL_HEX8(UINT8_C(0x80), memory.rom[0x17d]);
    TEST_ASSERT_EQUAL_HEX8(UINT8_C(0x5a), memory.rom[0x17e]);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104), observation.pc);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x181), observation.address_registers[4]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x12345680), observation.data_registers[3]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2718), observation.sr);
    tearDown();
}

static void move_byte_data_register_to_indexed_displacement_writes_one_byte_in_14_cycles(void) {
    setUp();
    create_cpu();
    const uint8_t program[] = {
        0x19u, 0x83u, 0x20u, 0x0au /* MOVE.B D3,(d8,A4,D2.W) */
    };
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    memory.rom[0x184u] = 0x5au;
    memory.rom[0x185u] = 0x5au;
    memory.rom[0x186u] = 0x5au;
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.address_registers[4] = UINT32_C(0x180);
    state.data_registers[2] = UINT32_C(0xfffffffb); /* D2.W = -5 */
    state.data_registers[3] = UINT32_C(0x12345680);
    state.sr = UINT16_C(0x271f);
    state.ssp = state.address_registers[7];
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    const size_t reads_before = memory.reads;
    const size_t writes_before = memory.write_attempts;
    const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(14));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(14u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(2u, (unsigned)(memory.reads - reads_before));
    TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
    TEST_ASSERT_EQUAL_UINT(1u, (unsigned)(memory.write_attempts - writes_before));
    TEST_ASSERT_EQUAL_UINT(1u, memory.successful_writes);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x185), memory.byte_write_addresses[0]);
    TEST_ASSERT_EQUAL_HEX8(UINT8_C(0x80), memory.byte_write_values[0]);
    TEST_ASSERT_EQUAL_HEX8(UINT8_C(0x5a), memory.rom[0x184u]);
    TEST_ASSERT_EQUAL_HEX8(UINT8_C(0x80), memory.rom[0x185u]);
    TEST_ASSERT_EQUAL_HEX8(UINT8_C(0x5a), memory.rom[0x186u]);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104), observation.pc);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x180), observation.address_registers[4]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0xfffffffb), observation.data_registers[2]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x12345680), observation.data_registers[3]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2718), observation.sr);
    tearDown();
}

static void move_byte_data_register_to_indexed_displacement_uses_full_long_index(void) {
    setUp();
    create_cpu();
    const uint8_t program[] = {
        0x19u, 0x83u, 0xe8u, 0x05u /* MOVE.B D3,(d8,A4,A6.L) */
    };
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    memory.rom[0x008u] = 0x5au;
    memory.rom[0x009u] = 0x5au;
    memory.rom[0x00au] = 0x5au;
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.address_registers[4] = UINT32_C(0xffff0000);
    state.data_registers[3] = UINT32_C(0x000000a5);
    state.address_registers[6] = UINT32_C(0x00010004);
    state.sr = UINT16_C(0x2700);
    state.ssp = state.address_registers[7];
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(14));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(14u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(1u, memory.write_attempts);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x00000009), memory.byte_write_addresses[0]);
    TEST_ASSERT_EQUAL_HEX8(UINT8_C(0xa5), memory.byte_write_values[0]);
    TEST_ASSERT_EQUAL_HEX8(UINT8_C(0x5a), memory.rom[0x008u]);
    TEST_ASSERT_EQUAL_HEX8(UINT8_C(0xa5), memory.rom[0x009u]);
    TEST_ASSERT_EQUAL_HEX8(UINT8_C(0x5a), memory.rom[0x00au]);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0xffff0000), observation.address_registers[4]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x00010004), observation.address_registers[6]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2708), observation.sr);
    tearDown();
}

static void move_byte_data_register_to_indexed_displacement_neighbors_stay_unsupported(void) {
    static const struct { uint8_t program[4]; const char *name; } neighbors[] = {
        {{0x19u, 0x88u, 0x20u, 0x00u}, "MOVE.B An,(d8,An,Xn)"},
        {{0x17u, 0xc3u, 0x20u, 0x00u}, "MOVE.B D3,(d8,PC,Xn)"},
        {{0x19u, 0x83u, 0x21u, 0x00u}, "MOVE.B reserved brief extension"},
    };
    for (size_t index = 0u;
         index < sizeof(neighbors) / sizeof(neighbors[0]); ++index) {
        setUp();
        create_cpu();
        TEST_ASSERT_EQUAL_MESSAGE(
            OWNED_CPU_OK,
            reset_with_program(neighbors[index].program,
                               sizeof(neighbors[index].program)),
            neighbors[index].name);
        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
        const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(32));
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason,
                                 neighbors[index].name);
        TEST_ASSERT_EQUAL_UINT64(0u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        owned_cpu_state after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &after));
        TEST_ASSERT_EQUAL_HEX32(before.pc, after.pc);
        TEST_ASSERT_EQUAL_HEX16(before.sr, after.sr);
        tearDown();
    }
}

static void move_word_data_register_to_postincrement_writes_and_increments(void) {
    create_cpu();
    const uint8_t program[] = {0x38, 0xc3}; /* MOVE.W D3,(A4)+ */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.address_registers[4] = UINT32_C(0x180);
    state.data_registers[3] = UINT32_C(0x12348001);
    state.sr = UINT16_C(0x271f);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(8));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(8u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(1u, memory.write_attempts);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x180), memory.write_addresses[0]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x8001), memory.write_values[0]);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x182), observation.address_registers[4]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x12348001), observation.data_registers[3]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2718), observation.sr);

    const uint8_t unsupported_indirect[] = {0x38, 0x93};
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(
        unsupported_indirect, sizeof(unsupported_indirect)));
    result = owned_cpu_run(cpu, UINT64_C(8));
    TEST_ASSERT_EQUAL(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason);

    set_vector(12u, UINT32_C(0x140));
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.address_registers[4] = UINT32_C(0x181);
    state.data_registers[3] = UINT32_C(0x12348001);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    result = owned_cpu_run(cpu, UINT64_C(50));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(50u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_UINT8(3u, observation.last_exception_vector);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x181), observation.address_registers[4]);
    for (size_t i = 0; i < memory.write_attempts && i < MAX_WRITES; ++i)
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x181), memory.write_addresses[i]);
}

static void dbf_word_decrements_and_branches_or_expires_with_exact_timing(void) {
    create_cpu();
    const uint8_t program[] = {0x51, 0xcb, 0xff, 0xfc}; /* DBF D3,-4 */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.data_registers[3] = UINT32_C(0x12340002);
    state.sr = UINT16_C(0x271f);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    /* MC68000 UM Rev. 9.1 Table 8-9 (p. 8-7): DBcc cc false, count not
     * expired 10(2/0); counter expired 14(3/0). The core has no prefetch
     * queue, so the fixture sees opcode + displacement only (2 reads). */
    size_t reads_before = memory.reads;
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(10));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(10u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(2u, memory.reads - reads_before);
    TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x12340001), observation.data_registers[3]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x0fe), observation.pc);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x271f), observation.sr);

    const uint8_t expire[] = {0x51, 0xcb, 0x00, 0x04};
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(expire, sizeof(expire)));
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.data_registers[3] = UINT32_C(0xabcd0000);
    state.sr = UINT16_C(0x271f);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    reads_before = memory.reads;
    result = owned_cpu_run(cpu, UINT64_C(14));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(14u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(2u, memory.reads - reads_before); /* 3rd Section 8 read is the unmodeled refill */
    TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0xabcdffff), observation.data_registers[3]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104), observation.pc);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x271f), observation.sr);

    const uint8_t unsupported_condition[] = {0x56, 0xcb, 0xff, 0xfc};
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(
        unsupported_condition, sizeof(unsupported_condition)));
    result = owned_cpu_run(cpu, UINT64_C(10));
    TEST_ASSERT_EQUAL(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason);
}

static void move_word_address_indirect_to_data_register_uses_8_cycles(void) {
    create_cpu();
    const uint8_t program[] = {0x36, 0x14}; /* MOVE.W (A4),D3 */
    memory.rom[0x180] = 0x80u;
    memory.rom[0x181] = 0x01u;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.address_registers[4] = UINT32_C(0x180);
    state.data_registers[3] = UINT32_C(0xabcd7654);
    state.sr = UINT16_C(0x271f);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    const size_t reads_before = memory.reads;
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(8));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(8u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(reads_before + 2u, memory.reads);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0xabcd8001), observation.data_registers[3]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x180), observation.address_registers[4]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2718), observation.sr);

    /* MOVE.W (A4)+,D3 was admitted in plan 05-11; this control moved to the
     * still-unsupported predecrement source. */
    const uint8_t unsupported_predecrement[] = {0x36, 0x24};
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(
        unsupported_predecrement, sizeof(unsupported_predecrement)));
    result = owned_cpu_run(cpu, UINT64_C(8));
    TEST_ASSERT_EQUAL(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason);

    set_vector(12u, UINT32_C(0x140));
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.address_registers[4] = UINT32_C(0x181);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    result = owned_cpu_run(cpu, UINT64_C(50));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(50u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_UINT8(3u, observation.last_exception_vector);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x181), observation.address_registers[4]);
}

static void cmp_word_data_registers_sets_flags_without_changing_operands(void) {
    create_cpu();
    const uint8_t program[] = {
        0xba, 0x42, /* CMP.W D2,D5 */
        0xb4, 0x42}; /* CMP.W D2,D2 */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.data_registers[2] = UINT32_C(0x12348001);
    state.data_registers[5] = UINT32_C(0xabcd0001);
    state.sr = UINT16_C(0x2710);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(4));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(4u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x12348001), observation.data_registers[2]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0xabcd0001), observation.data_registers[5]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x271b), observation.sr);
    result = owned_cpu_run(cpu, UINT64_C(4));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(4u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x12348001), observation.data_registers[2]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0xabcd0001), observation.data_registers[5]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2714), observation.sr);
    TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);

    const uint8_t unsupported_memory[] = {0xba, 0x54};
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(
        unsupported_memory, sizeof(unsupported_memory)));
    result = owned_cpu_run(cpu, UINT64_C(4));
    TEST_ASSERT_EQUAL(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason);
}

static void bcc_word_uses_condition_flags_and_exact_timing(void) {
    create_cpu();
    const uint8_t program[] = {
        0x66u, 0x00u, 0x00u, 0x04u, /* BNE.w +4, taken when Z clear. */
        0x70u, 0x01u,
        0x70u, 0x02u,
        0x70u, 0x03u};
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.sr = UINT16_C(0x2710); /* X set, Z clear. */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    /* MC68000 UM Rev. 9.1 Table 8-9 (p. 8-7): Bcc word taken 10(2/0), not
     * taken 12(2/0); the fixture sees opcode + displacement (2 reads). */
    size_t reads_before = memory.reads;
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(10));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(10u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(2u, memory.reads - reads_before);
    TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x106), observation.pc);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2710), observation.sr);

    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.sr = UINT16_C(0x2714); /* Z set: BNE not taken. */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    reads_before = memory.reads;
    result = owned_cpu_run(cpu, UINT64_C(12));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(12u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(2u, memory.reads - reads_before);
    TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104), observation.pc);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2714), observation.sr);

}

static void bcc_byte_uses_taken_and_not_taken_timing(void) {
    create_cpu();
    const uint8_t program[] = {0x66u, 0x04u}; /* BNE.s +4 */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.sr = UINT16_C(0x2710);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    /* MC68000 UM Rev. 9.1 Table 8-9 (p. 8-7): Bcc byte taken 10(2/0), not
     * taken 8(1/0). Taken: the second Section 8 read is the target refill
     * the no-prefetch core does not perform (fixture: opcode only). */
    size_t reads_before = memory.reads;
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(10));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(10u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(1u, memory.reads - reads_before);
    TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x106), observation.pc);

    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.sr = UINT16_C(0x2714);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    reads_before = memory.reads;
    result = owned_cpu_run(cpu, UINT64_C(8));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(8u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(1u, memory.reads - reads_before);
    TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102), observation.pc);
}

static void bra_byte_branches_unconditionally_in_10_cycles_and_leaves_flags(void) {
    create_cpu();
    /* PRM section 4 BRA: PC + 2 + sign-extended 8-bit displacement, condition
     * codes unaffected. MC68000 UM Rev. 9.1 Table 8-9 (p. 8-7): BRA byte
     * 10(2/0); the second read is the target refill the no-prefetch core does
     * not perform, so the fixture sees the opcode word read only. */
    static const struct {
        uint8_t displacement;
        uint32_t target;
    } cases[] = {{0x02u, UINT32_C(0x104)}, {0x7fu, UINT32_C(0x181)}, {0xfeu, UINT32_C(0x100)},
                 {0x80u, UINT32_C(0x082)}};
    static const uint16_t flags[] = {UINT16_C(0x2700), UINT16_C(0x271f), UINT16_C(0x2715)};
    for (size_t index = 0u; index < sizeof(cases) / sizeof(cases[0]); index++) {
        for (size_t flag = 0u; flag < sizeof(flags) / sizeof(flags[0]); flag++) {
            const uint8_t program[] = {0x60u, cases[index].displacement};
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
            owned_cpu_state state;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
            state.sr = flags[flag];
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
            const size_t reads_before = memory.reads;
            owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(10));
            TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
            TEST_ASSERT_EQUAL_UINT64(10u, result.elapsed_cycles);
            TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
            TEST_ASSERT_EQUAL_UINT(1u, memory.reads - reads_before);
            TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
            TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
            owned_cpu_observation observation;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
            TEST_ASSERT_EQUAL_HEX32(cases[index].target, observation.pc);
            TEST_ASSERT_EQUAL_HEX16(flags[flag], observation.sr);
        }
    }
}

static void bra_word_uses_signed_extension_and_10_cycles(void) {
    static const struct {
        uint16_t displacement;
        uint32_t target;
    } cases[] = {
        {UINT16_C(0x0008), UINT32_C(0x10a)},
        {UINT16_C(0xfffc), UINT32_C(0x0fe)},
    };
    static const uint16_t flags[] = {
        UINT16_C(0x2700), UINT16_C(0x271f), UINT16_C(0x2715)};
    create_cpu();
    for (size_t index = 0u; index < sizeof(cases) / sizeof(cases[0]); ++index) {
        for (size_t flag = 0u; flag < sizeof(flags) / sizeof(flags[0]); ++flag) {
            const uint8_t program[] = {
                0x60u, 0x00u, /* BRA.W */
                (uint8_t)(cases[index].displacement >> 8),
                (uint8_t)cases[index].displacement};
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
            owned_cpu_state before;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
            before.sr = flags[flag];
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));

            const size_t reads_before = memory.reads;
            const size_t writes_before = memory.write_attempts;
            const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(10));
            TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
            TEST_ASSERT_EQUAL_UINT64(10u, result.elapsed_cycles);
            TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
            TEST_ASSERT_EQUAL_UINT(2u, memory.reads - reads_before);
            TEST_ASSERT_EQUAL_UINT(writes_before, memory.write_attempts);

            owned_cpu_observation after;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
            TEST_ASSERT_EQUAL_HEX32(cases[index].target, after.pc);
            TEST_ASSERT_EQUAL_HEX16(flags[flag], after.sr);
            for (unsigned reg = 0u; reg < 8u; ++reg) {
                TEST_ASSERT_EQUAL_HEX32(before.data_registers[reg], after.data_registers[reg]);
                TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg], after.address_registers[reg]);
            }
        }
    }
}

static void addq_long_to_address_register_preserves_flags(void) {
    create_cpu();
    const uint8_t program[] = {0x56u, 0x89u}; /* ADDQ.L #3,A1 */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.address_registers[1] = UINT32_C(0xfffffffe);
    state.address_registers[2] = UINT32_C(0x12345678);
    state.sr = UINT16_C(0x271f);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(8));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(8u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x00000001), observation.address_registers[1]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x12345678), observation.address_registers[2]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x271f), observation.sr);

    const uint8_t unsupported_memory[] = {0x56u, 0x90u}; /* ADDQ.L #3,(A0) */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(
        unsupported_memory, sizeof(unsupported_memory)));
    result = owned_cpu_run(cpu, UINT64_C(8));
    TEST_ASSERT_EQUAL(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason);
}

static void move_word_address_register_to_data_register_preserves_upper_word(void) {
    create_cpu();
    const uint8_t program[] = {0x38u, 0x0bu}; /* MOVE.W A3,D4 */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.address_registers[3] = UINT32_C(0x12348001);
    state.data_registers[4] = UINT32_C(0xabcdffff);
    state.sr = UINT16_C(0x2718);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(4));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(4u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x12348001), observation.address_registers[3]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0xabcd8001), observation.data_registers[4]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2718), observation.sr);

    const uint8_t unsupported_memory_destination[] = {0x30u, 0x88u};
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(
        unsupported_memory_destination, sizeof(unsupported_memory_destination)));
    result = owned_cpu_run(cpu, UINT64_C(4));
    TEST_ASSERT_EQUAL(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason);
}

static void jmp_address_indirect_uses_8_cycles_without_target_fetch(void) {
    create_cpu();
    const uint8_t program[] = {0x4eu, 0xd0u}; /* JMP (A0) */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.address_registers[0] = UINT32_C(0x120);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    const size_t reads_before = memory.reads;
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(8));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(8u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL(reads_before + 1u, memory.reads);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x120), observation.pc);

    const uint8_t unsupported_register_direct[] = {0x4eu, 0xc0u}; /* JMP D0 */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(
        unsupported_register_direct, sizeof(unsupported_register_direct)));
    result = owned_cpu_run(cpu, UINT64_C(8));
    TEST_ASSERT_EQUAL(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason);
}

static void jmp_absolute_short_sign_extends_target_in_10_cycles(void) {
    create_cpu();
    const uint8_t program[] = {0x4eu, 0xf8u, 0x80u, 0x20u}; /* JMP (xxx).W */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_state before;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
    before.sr = UINT16_C(0x271f);
    before.data_registers[2] = UINT32_C(0x12345678);
    before.address_registers[3] = UINT32_C(0x87654321);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));

    const size_t reads_before = memory.reads;
    const size_t writes_before = memory.write_attempts;
    const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(10));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(10u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(reads_before + 2u, memory.reads);
    TEST_ASSERT_EQUAL_HEX32(0x100u, memory.read_addresses[reads_before]);
    TEST_ASSERT_EQUAL_HEX32(0x102u, memory.read_addresses[reads_before + 1u]);
    TEST_ASSERT_EQUAL_UINT(writes_before, memory.write_attempts);

    owned_cpu_observation after;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0xffff8020), after.pc);
    TEST_ASSERT_EQUAL_HEX16(before.sr, after.sr);
    for (unsigned reg = 0u; reg < 8u; ++reg) {
        TEST_ASSERT_EQUAL_HEX32(before.data_registers[reg], after.data_registers[reg]);
        TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg], after.address_registers[reg]);
    }
}

/* Guest-observed continuation form: JMP (d16,An). The displacement is relative
 * to An, condition codes and address registers stay unchanged, and the target
 * instruction is fetched only by a later CPU step. */
static void jmp_address_displacement_sets_pc_for_all_bases_in_10_cycles(void) {
    static const uint16_t displacements[] = {
        UINT16_C(0x0008), UINT16_C(0xfffc),
        UINT16_C(0x8000), UINT16_C(0x7fff)};
    for (unsigned reg = 0u; reg < 8u; ++reg) {
        for (size_t index = 0u;
             index < sizeof(displacements) / sizeof(displacements[0]); ++index) {
            memset(&memory, 0, sizeof(memory));
            create_cpu();
            const uint8_t program[] = {
                0x4eu, (uint8_t)(0xe8u | reg),
                (uint8_t)(displacements[index] >> 8),
                (uint8_t)displacements[index]};
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              reset_with_program(program, sizeof(program)));
            owned_cpu_state before;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_capture_state(cpu, &before));
            for (unsigned address_register = 0u;
                 address_register < 8u; ++address_register) {
                before.address_registers[address_register] =
                    UINT32_C(0x0200) + (uint32_t)address_register * 16u;
                before.data_registers[address_register] =
                    UINT32_C(0xa5000000) + address_register;
            }
            before.ssp = before.address_registers[7];
            before.sr = UINT16_C(0x271f);
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_restore_state(cpu, &before));

            const uint32_t expected_target =
                before.address_registers[reg] +
                expected_sign_extend_word(displacements[index]);
            const size_t reads_before = memory.reads;
            const size_t writes_before = memory.write_attempts;
            const owned_cpu_run_result result =
                owned_cpu_run(cpu, UINT64_C(10));
            TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
            TEST_ASSERT_EQUAL_UINT64(10u, result.elapsed_cycles);
            TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
            TEST_ASSERT_EQUAL_UINT(reads_before + 2u, memory.reads);
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100),
                                    memory.read_addresses[reads_before]);
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102),
                                    memory.read_addresses[reads_before + 1u]);
            TEST_ASSERT_EQUAL_UINT(writes_before, memory.write_attempts);

            owned_cpu_state after;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_capture_state(cpu, &after));
            TEST_ASSERT_EQUAL_HEX32(expected_target, after.pc);
            TEST_ASSERT_EQUAL_HEX16(before.sr, after.sr);
            TEST_ASSERT_EQUAL_HEX32(before.ssp, after.ssp);
            for (unsigned address_register = 0u;
                 address_register < 8u; ++address_register) {
                TEST_ASSERT_EQUAL_HEX32(before.address_registers[address_register],
                    after.address_registers[address_register]);
                TEST_ASSERT_EQUAL_HEX32(before.data_registers[address_register],
                    after.data_registers[address_register]);
            }
            owned_cpu_destroy(cpu);
            cpu = NULL;
        }
    }
}

static void jmp_address_displacement_defers_odd_target_error_to_next_fetch(void) {
    static const uint8_t program[] = {
        0x4eu, 0xedu, 0x00u, 0x00u}; /* JMP (d16,A5) */
    memset(&memory, 0, sizeof(memory));
    create_cpu();
    set_vector(12u, UINT32_C(0x140)); /* vector 3 table byte offset */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      reset_with_program(program, sizeof(program)));
    owned_cpu_state before;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
    before.address_registers[5] = UINT32_C(0x0181);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));

    const size_t reads_before = memory.reads;
    const size_t writes_before = memory.write_attempts;
    const owned_cpu_run_result jump = owned_cpu_run(cpu, UINT64_C(10));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, jump.reason);
    TEST_ASSERT_EQUAL_UINT64(10u, jump.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, jump.instructions);
    TEST_ASSERT_EQUAL_UINT(reads_before + 2u, memory.reads);
    TEST_ASSERT_EQUAL_UINT(writes_before, memory.write_attempts);
    owned_cpu_observation after_jump;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after_jump));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x0181), after_jump.pc);

    (void)owned_cpu_run(cpu, UINT64_C(50));
    owned_cpu_observation after_fetch;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after_fetch));
    TEST_ASSERT_EQUAL_UINT8(3u, after_fetch.last_exception_vector);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x140), after_fetch.pc);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x0181), after_fetch.address_registers[5]);
    owned_cpu_destroy(cpu);
    cpu = NULL;
}

static void jmp_pc_displacement_uses_extension_word_base_and_10_cycles(void) {
    static const struct {
        uint16_t displacement;
        uint32_t expected_pc;
    } cases[] = {
        {UINT16_C(0x0008), UINT32_C(0x10a)},
        {UINT16_C(0xfffc), UINT32_C(0x0fe)},
    };
    for (size_t index = 0u; index < sizeof(cases) / sizeof(cases[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        const uint8_t program[] = {
            0x4eu, 0xfau, /* JMP (d16,PC) */
            (uint8_t)(cases[index].displacement >> 8),
            (uint8_t)cases[index].displacement};
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));

        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
        before.sr = UINT16_C(0x271f);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));

        const size_t reads_before = memory.reads;
        const size_t writes_before = memory.write_attempts;
        const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(10));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(10u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(2u, memory.reads - reads_before);
        TEST_ASSERT_EQUAL_UINT(writes_before, memory.write_attempts);

        owned_cpu_observation after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
        TEST_ASSERT_EQUAL_HEX32(cases[index].expected_pc, after.pc);
        TEST_ASSERT_EQUAL_HEX16(before.sr, after.sr);
        for (unsigned reg = 0u; reg < 8u; ++reg) {
            TEST_ASSERT_EQUAL_HEX32(before.data_registers[reg], after.data_registers[reg]);
            TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg], after.address_registers[reg]);
        }
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }

    static const struct {
        uint8_t program[4];
        size_t length;
    } unsupported_neighbors[] = {
        {{0x4eu, 0xd8u, 0x00u, 0x02u}, 4u}, /* JMP (A0)+ */
        {{0x4eu, 0xe0u, 0x00u, 0x02u}, 4u}, /* JMP -(A0) */
        {{0x4eu, 0xfbu, 0x00u, 0x00u}, 4u}, /* JMP (d8,PC,Xn) */
    };
    for (size_t index = 0u;
         index < sizeof(unsupported_neighbors) / sizeof(unsupported_neighbors[0]);
         ++index) {
        assert_unobserved_encoding_has_no_side_effect(unsupported_neighbors[index].program,
                                                      unsupported_neighbors[index].length);
    }
}

static void swap_data_registers_exchanges_words_and_sets_long_flags(void) {
    static const struct {
        uint32_t value;
        uint32_t expected;
        uint16_t result_flags;
    } cases[] = {
        {UINT32_C(0x00000000), UINT32_C(0x00000000), UINT16_C(0x0004)},
        {UINT32_C(0x00008000), UINT32_C(0x80000000), UINT16_C(0x0008)},
        {UINT32_C(0x80000001), UINT32_C(0x00018000), UINT16_C(0x0000)},
        {UINT32_C(0x12345678), UINT32_C(0x56781234), UINT16_C(0x0000)},
    };
    static const uint16_t initial_flags[] = {
        UINT16_C(0x2700), UINT16_C(0x271f), UINT16_C(0x2715)};
    create_cpu();
    for (unsigned destination = 0u; destination < 8u; ++destination) {
        for (size_t item = 0u; item < sizeof(cases) / sizeof(cases[0]); ++item) {
            for (size_t flag = 0u;
                 flag < sizeof(initial_flags) / sizeof(initial_flags[0]); ++flag) {
                const uint8_t program[] = {0x48u, (uint8_t)(0x40u + destination)};
                TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                  reset_with_program(program, sizeof(program)));
                owned_cpu_state before;
                TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
                for (unsigned reg = 0u; reg < 8u; ++reg)
                    before.data_registers[reg] = UINT32_C(0x13570000) + reg;
                before.data_registers[destination] = cases[item].value;
                before.sr = initial_flags[flag];
                TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));

                const size_t reads_before = memory.reads;
                const size_t writes_before = memory.write_attempts;
                const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(4));
                TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
                TEST_ASSERT_EQUAL_UINT64(4u, result.elapsed_cycles);
                TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
                TEST_ASSERT_EQUAL_UINT(1u, memory.reads - reads_before);
                TEST_ASSERT_EQUAL_UINT(writes_before, memory.write_attempts);

                owned_cpu_observation after;
                TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
                TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102), after.pc);
                TEST_ASSERT_EQUAL_HEX16(
                    (uint16_t)((initial_flags[flag] & UINT16_C(0x0010)) |
                               UINT16_C(0x2700) | cases[item].result_flags), after.sr);
                for (unsigned reg = 0u; reg < 8u; ++reg) {
                    const uint32_t expected = reg == destination
                        ? cases[item].expected : before.data_registers[reg];
                    TEST_ASSERT_EQUAL_HEX32(expected, after.data_registers[reg]);
                    TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg],
                                            after.address_registers[reg]);
                }
            }
        }
    }

    const uint8_t unsupported_pea_address_indirect[] = {0x48u, 0x50u};
    assert_unobserved_encoding_has_no_side_effect(unsupported_pea_address_indirect,
                                                  sizeof(unsupported_pea_address_indirect));
}

static void addq_byte_to_data_register_preserves_upper_bits_and_sets_flags(void) {
    create_cpu();
    const uint8_t program[] = {0x52u, 0x04u}; /* ADDQ.B #1,D4 */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.data_registers[4] = UINT32_C(0x1234567f);
    state.sr = UINT16_C(0x2714);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(4));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(4u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x12345680), observation.data_registers[4]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x270a), observation.sr);

    const uint8_t unsupported_memory[] = {0x52u, 0x10u}; /* ADDQ.B #1,(A0) */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(
        unsupported_memory, sizeof(unsupported_memory)));
    result = owned_cpu_run(cpu, UINT64_C(4));
    TEST_ASSERT_EQUAL(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason);
}

static void move_byte_absolute_long_to_data_register_uses_byte_read(void) {
    create_cpu();
    const uint8_t program[] = {0x10u, 0x39u, 0x00u, 0x00u, 0x01u, 0x21u};
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    memory.rom[0x121u] = 0x80u;
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.data_registers[0] = UINT32_C(0xabcd0011);
    state.sr = UINT16_C(0x2710);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(16));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(16u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(1u, memory.byte_reads);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x121), memory.byte_read_addresses[0]);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0xabcd0080), observation.data_registers[0]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2718), observation.sr);
}

static void move_byte_absolute_long_to_absolute_long_uses_byte_read_and_write(void) {
    create_cpu();
    const uint8_t program[] = {
        0x13u, 0xf9u, /* MOVE.B (xxx).L,(xxx).L */
        0x00u, 0x00u, 0x01u, 0x80u,
        0x00u, 0x00u, 0x01u, 0x81u};
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    memory.rom[0x180u] = UINT8_C(0x80);
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.sr = UINT16_C(0x2710);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));

    const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(28));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(28u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(1u, memory.byte_reads);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x180), memory.byte_read_addresses[0]);
    TEST_ASSERT_EQUAL_UINT(1u, memory.write_attempts);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x181), memory.byte_write_addresses[0]);
    TEST_ASSERT_EQUAL_HEX8(UINT8_C(0x80), memory.byte_write_values[0]);
    TEST_ASSERT_EQUAL_HEX8(UINT8_C(0x80), memory.rom[0x181u]);

    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2718), observation.sr);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x10a), observation.pc);
}

static void move_word_immediate_to_data_register_uses_8_cycles(void) {
    create_cpu();
    const uint8_t program[] = {
        0x70u, 0xffu,             /* MOVEQ #-1,D0 */
        0x46u, 0xfcu, 0x27u, 0x10u, /* MOVE #$2710,SR: set X */
        0x30u, 0x3cu, 0x80u, 0x01u}; /* MOVE.W #$8001,D0 */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(24));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(24u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(3u, result.instructions);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0xffff8001), observation.data_registers[0]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2718), observation.sr);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x10a), observation.pc);

    const uint8_t unsupported_absolute_short[] = {
        0x31u, 0xfcu, 0x12u, 0x34u, 0x01u, 0x00u};
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(
        unsupported_absolute_short, sizeof(unsupported_absolute_short)));
    result = owned_cpu_run(cpu, UINT64_C(20));
    TEST_ASSERT_EQUAL(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x31fc), result.instruction_register);

    const uint8_t address_register_control[] = {
        0x30u, 0x7cu, 0x12u, 0x34u}; /* MOVEA.W #$1234,A0 is unsupported. */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(
        address_register_control, sizeof(address_register_control)));
    result = owned_cpu_run(cpu, UINT64_C(20));
    TEST_ASSERT_EQUAL(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x307c), result.instruction_register);

    const uint8_t selected_register[] = {
        0x72u, 0xffu,             /* MOVEQ #-1,D1 */
        0x32u, 0x3cu, 0x12u, 0x34u}; /* MOVE.W #$1234,D1 */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(
        selected_register, sizeof(selected_register)));
    result = owned_cpu_run(cpu, UINT64_C(12));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(12u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(2u, result.instructions);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0xffff1234), observation.data_registers[1]);
    TEST_ASSERT_EQUAL_HEX32(0u, observation.data_registers[0]);
}

static void move_word_immediate_to_displacement_memory_uses_16_cycles(void) {
    create_cpu();
    const uint8_t program[] = {
        0x31u, 0x7cu, 0xabu, 0xcdu, 0x00u, 0x04u};
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_observation before;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &before));
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.address_registers[0] = UINT32_C(0x120);
    state.sr = UINT16_C(0x2710);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(16));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(16u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(1u, memory.write_attempts);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x124), memory.write_addresses[0]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0xabcd), memory.write_values[0]);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &before));
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2718), before.sr);

    const uint8_t unsupported_control[] = {
        0x31u, 0xfcu, 0x12u, 0x34u, 0x01u, 0x00u};
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(
        unsupported_control, sizeof(unsupported_control)));
    result = owned_cpu_run(cpu, UINT64_C(16));
    TEST_ASSERT_EQUAL(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason);
}

static void move_long_immediate_to_postincrement_memory_uses_20_cycles(void) {
    create_cpu();
    const uint8_t program[] = {
        0x20u, 0xfcu, 0x89u, 0xabu, 0xcdu, 0xefu,
        0x20u, 0xa0u}; /* MOVE.L -(A0),(A0) remains unsupported. */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.address_registers[0] = UINT32_C(0x180);
    state.sr = UINT16_C(0x271f);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(20));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(20u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(2u, memory.write_attempts);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x180), memory.write_addresses[0]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x89ab), memory.write_values[0]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x182), memory.write_addresses[1]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0xcdef), memory.write_values[1]);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x184), observation.address_registers[0]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2718), observation.sr);
    result = owned_cpu_run(cpu, UINT64_C(20));
    TEST_ASSERT_EQUAL(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason);
}

static void lea_displacement_address_to_register_uses_8_cycles(void) {
    create_cpu();
    const uint8_t program[] = {
        0x43u, 0xe8u, 0x00u, 0x04u, /* LEA 4(A0),A1 */
        0x4eu, 0xf0u, 0x00u, 0x04u}; /* JMP (d8,A0,Xn) remains unsupported. */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.address_registers[0] = UINT32_C(0x180);
    state.sr = UINT16_C(0x271f);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(8));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(8u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x184), observation.address_registers[1]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x271f), observation.sr);
    result = owned_cpu_run(cpu, UINT64_C(8));
    TEST_ASSERT_EQUAL(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason);
}

/* LEA (An),An does not read the operand, alter condition codes, or change the
 * source register unless it is also the destination. The M68000 Family PRM
 * section 4 LEA (p. 4-110) defines the address transfer; the MC68000 User's
 * Manual Rev. 9.1 Table 8-10 (printed p. 8-8) specifies 4(1/0): one
 * instruction-word read and no writes. */
static void lea_address_register_indirect_to_register_uses_4_cycles(void) {
    static const uint16_t sr_values[] = {UINT16_C(0x2700), UINT16_C(0x271f)};
    for (unsigned base = 0u; base < 8u; ++base) {
        for (unsigned destination = 0u; destination < 8u; ++destination) {
            for (size_t flags = 0u; flags < sizeof(sr_values) / sizeof(sr_values[0]);
                 ++flags) {
                setUp();
                create_cpu();
                const uint16_t opcode = (uint16_t)(UINT16_C(0x41d0) |
                    (uint16_t)(destination << 9) | (uint16_t)base);
                uint8_t program[2];
                size_t length = 0u;
                emit_word(program, &length, opcode);
                TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, length));

                owned_cpu_state state;
                TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
                for (unsigned reg = 0u; reg < 8u; ++reg)
                    state.address_registers[reg] = UINT32_C(0x100) + reg * UINT32_C(0x20);
                state.ssp = state.address_registers[7];
                state.sr = sr_values[flags];
                TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));

                const size_t reads_before = memory.reads;
                const unsigned writes_before = memory.write_attempts;
                const size_t byte_reads_before = memory.byte_reads;
                const uint32_t effective_address = state.address_registers[base];
                owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(4));
                TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
                TEST_ASSERT_EQUAL_UINT64(4u, result.elapsed_cycles);
                TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
                TEST_ASSERT_EQUAL_UINT(1u, (unsigned)(memory.reads - reads_before));
                TEST_ASSERT_EQUAL_UINT(writes_before, memory.write_attempts);
                TEST_ASSERT_EQUAL_UINT(byte_reads_before, (unsigned)memory.byte_reads);

                owned_cpu_state after;
                TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &after));
                TEST_ASSERT_EQUAL_HEX16(sr_values[flags], after.sr);
                if (destination == 7u) {
                    TEST_ASSERT_EQUAL_HEX32(effective_address, after.ssp);
                } else {
                    TEST_ASSERT_EQUAL_HEX32(effective_address,
                                            after.address_registers[destination]);
                }
                for (unsigned reg = 0u; reg < 8u; ++reg) {
                    const uint32_t expected = reg == destination
                        ? effective_address : state.address_registers[reg];
                    TEST_ASSERT_EQUAL_HEX32(expected, after.address_registers[reg]);
                }
                tearDown();
            }
        }
    }
}

static void lea_address_register_indirect_neighbors_stay_unsupported(void) {
    static const uint16_t opcodes[] = {UINT16_C(0x41d8), UINT16_C(0x41e0)};
    for (size_t index = 0u; index < sizeof(opcodes) / sizeof(opcodes[0]); ++index) {
        setUp();
        create_cpu();
        uint8_t program[2];
        size_t length = 0u;
        emit_word(program, &length, opcodes[index]);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, length));
        const size_t reads_before = memory.reads;
        const unsigned writes_before = memory.write_attempts;
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(4));
        TEST_ASSERT_EQUAL(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason);
        TEST_ASSERT_EQUAL_UINT64(0u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(1u, (unsigned)(memory.reads - reads_before));
        TEST_ASSERT_EQUAL_UINT(writes_before, memory.write_attempts);
        tearDown();
    }
}

/* LEA (d16,PC),An (guest demanded, plan 05-21 rerun 1). Semantics: M68000
 * Family Programmer's Reference Manual LEA, p. 4-110 (effective address to An,
 * all 32 bits, condition codes unaffected); PC-relative base is the extension
 * word address (PRM section 2, PC relative addressing). Timing: MC68000 User's
 * Manual Rev. 9.1 Table 8-10 (printed p. 8-8), LEA (d16 PC) is 8(2/0).
 * Bus-tally reconciliation: the no-prefetch core reads the opcode word and the
 * extension word (2 word reads); Section 8 counts the extension read plus the
 * next-instruction prefetch (also 2), so the tallies are equal with 0 writes
 * and 0 byte reads. */
static void lea_pc_displacement_address_to_register_uses_8_cycles(void) {
    static const struct {
        uint16_t opcode;
        uint16_t displacement;
        unsigned destination;
        uint32_t expected;
    } cases[] = {
        {0x41fau, 0x0002u, 0u, UINT32_C(0x104)},
        {0x41fau, 0xfffeu, 0u, UINT32_C(0x100)},
        {0x4ffau, 0x0002u, 7u, UINT32_C(0x104)},
        {0x4ffau, 0xfffeu, 7u, UINT32_C(0x100)},
    };
    static const uint16_t sr_values[] = {UINT16_C(0x2700), UINT16_C(0x271f)};
    for (size_t index = 0u; index < sizeof(cases) / sizeof(cases[0]); ++index) {
        for (size_t flags = 0u; flags < 2u; ++flags) {
            setUp();
            create_cpu();
            uint8_t program[4];
            size_t length = 0u;
            emit_word(program, &length, cases[index].opcode);
            emit_word(program, &length, cases[index].displacement);
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, length));
            owned_cpu_state state;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
            state.sr = sr_values[flags];
            state.address_registers[0] = UINT32_C(0xdeadbeef);
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
            const size_t reads_before = memory.reads;
            owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(8));
            TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
            TEST_ASSERT_EQUAL_UINT64(8u, result.elapsed_cycles);
            TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
            TEST_ASSERT_EQUAL_UINT(2u, (unsigned)(memory.reads - reads_before));
            TEST_ASSERT_EQUAL_UINT(0u, (unsigned)memory.write_attempts);
            TEST_ASSERT_EQUAL_UINT(0u, (unsigned)memory.byte_reads);
            owned_cpu_state after;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &after));
            TEST_ASSERT_EQUAL_HEX32(cases[index].expected,
                                    after.address_registers[cases[index].destination]);
            TEST_ASSERT_EQUAL_HEX16(sr_values[flags], after.sr);
            if (cases[index].destination == 7u) {
                TEST_ASSERT_EQUAL_HEX32(cases[index].expected, after.ssp);
                TEST_ASSERT_EQUAL_HEX32(UINT32_C(0xdeadbeef), after.address_registers[0]);
            } else {
                TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x2000), after.address_registers[7]);
            }
            owned_cpu_observation observation;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104), observation.pc);
            tearDown();
        }
    }
}

// Unobserved LEA neighbors stay unsupported: LEA (d8,PC,Xn),An, PEA (xxx).W
// and PEA (d8,An,Xn); UM Rev. 9.1 Table 8-10 p. 8-8 gives indexed PEA 20(2/2).
static void lea_pc_displacement_neighbors_stay_unsupported(void) {
    /* Control moved from PEA (d16,PC): plan 05-25 rerun 23 admits it. */
    static const uint16_t opcodes[] = {0x41fbu, 0x4878u, 0x4870u};
    for (size_t index = 0u; index < sizeof(opcodes) / sizeof(opcodes[0]); ++index) {
        setUp();
        create_cpu();
        uint8_t program[4];
        size_t length = 0u;
        emit_word(program, &length, opcodes[index]);
        emit_word(program, &length, 0x0002u);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, length));
        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(20));
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason, "neighbor");
        TEST_ASSERT_EQUAL_HEX16(opcodes[index], result.instruction_register);
        TEST_ASSERT_EQUAL_UINT(0u, (unsigned)memory.write_attempts);
        owned_cpu_state after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &after));
        TEST_ASSERT_EQUAL_HEX32(before.pc, after.pc);
        TEST_ASSERT_EQUAL_HEX16(before.sr, after.sr);
        for (unsigned reg = 0u; reg < 8u; ++reg) {
            TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg], after.address_registers[reg]);
            TEST_ASSERT_EQUAL_HEX32(before.data_registers[reg], after.data_registers[reg]);
        }
        tearDown();
    }
}

/* CMPM.B (Ay)+,(Ax)+ (guest demanded, plan 05-21 rerun 2). Semantics: M68000
 * Family Programmer's Reference Manual CMPM, pp. 4-80 to 4-81 (destination
 * minus source, operands in memory, neither written; X unaffected, N Z V C
 * from the byte subtraction, C is the borrow); the byte postincrement is one,
 * two for A7 (PRM section 2, postincrement addressing). Timing: MC68000
 * User's Manual Rev. 9.1 Table 8-11 (printed p. 8-9), CMPM byte 12(3/0).
 * Bus-tally reconciliation: the no-prefetch core performs the opcode word
 * read plus the two operand byte reads (3 reads, 0 writes); Section 8 counts
 * 3 reads for the same instruction (two operands plus one fetch), so the
 * tallies are equal. */
static void cmpm_byte_postincrement_compares_memory_in_12_cycles(void) {
    static const struct {
        uint8_t destination;
        uint8_t source;
        uint16_t flags;
    } cases[] = {
        {0x80u, 0x01u, 0x0002u},  /* 0x7f: V set, N Z C clear */
        {0x00u, 0x01u, 0x0009u},  /* 0xff: N and C set */
        {0x55u, 0x55u, 0x0004u},  /* zero: Z set */
        {0x7fu, 0xffu, 0x000bu},  /* 0x80: N V C set */
        {0x90u, 0x10u, 0x0008u},  /* 0x80: N set, signed no overflow */
    };
    static const uint16_t sr_base[] = {UINT16_C(0x2700), UINT16_C(0x2710)};
    for (size_t index = 0u; index < sizeof(cases) / sizeof(cases[0]); ++index) {
        for (size_t base = 0u; base < 2u; ++base) {
            setUp();
            create_cpu();
            memory.rom[0x180] = cases[index].source;
            memory.rom[0x190] = cases[index].destination;
            const uint8_t program[] = {0xb5u, 0x09u}; /* CMPM.B (A1)+,(A2)+ */
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
            owned_cpu_state state;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
            state.address_registers[1] = UINT32_C(0x180);
            state.address_registers[2] = UINT32_C(0x190);
            state.sr = (uint16_t)(sr_base[base] | UINT16_C(0x000f));
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
            const size_t reads_before = memory.reads;
            owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(12));
            TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
            TEST_ASSERT_EQUAL_UINT64(12u, result.elapsed_cycles);
            TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
            TEST_ASSERT_EQUAL_UINT(1u, (unsigned)(memory.reads - reads_before));
            TEST_ASSERT_EQUAL_UINT(2u, (unsigned)memory.byte_reads);
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x180), memory.byte_read_addresses[0]);
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x190), memory.byte_read_addresses[1]);
            TEST_ASSERT_EQUAL_UINT(0u, (unsigned)memory.write_attempts);
            owned_cpu_state after;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &after));
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x181), after.address_registers[1]);
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x191), after.address_registers[2]);
            TEST_ASSERT_EQUAL_HEX16((uint16_t)((sr_base[base] & ~UINT16_C(0x000f)) |
                                               cases[index].flags), after.sr);
            TEST_ASSERT_EQUAL_HEX8(cases[index].destination, memory.rom[0x190]);
            tearDown();
        }
    }

    /* Same register for both operands: the destination read sees the
     * already-incremented Ay (PRM postincrement order), and A7 steps by two. */
    setUp();
    create_cpu();
    memory.rom[0x180] = 0x20u;
    memory.rom[0x181] = 0x20u;
    memory.rom[0x182] = 0x20u;
    memory.rom[0x183] = 0x20u;
    const uint8_t same_register[] = {0xb1u, 0x08u}; /* CMPM.B (A0)+,(A0)+ */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(same_register, sizeof(same_register)));
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.address_registers[0] = UINT32_C(0x180);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(12));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x180), memory.byte_read_addresses[0]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x181), memory.byte_read_addresses[1]);
    owned_cpu_state after;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &after));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x182), after.address_registers[0]);
    tearDown();
}

/* CMPM.W (Ay)+,(Ax)+ covers all legal source/destination address registers.
 * The 68000 manual lists 12 clocks and 3 reads; the original byte path already
 * establishes source-before-destination postincrement ordering. */
static void move_word_data_register_to_absolute_long_covers_all_registers(void) {
    static const uint16_t values[8] = {
        UINT16_C(0x0000), UINT16_C(0x0001), UINT16_C(0x7fff), UINT16_C(0x8000),
        UINT16_C(0xffff), UINT16_C(0x1234), UINT16_C(0x8001), UINT16_C(0x00ff),
    };
    for (unsigned source_register = 0u; source_register < 8u;
         ++source_register) {
        setUp();
        create_cpu();
        uint8_t program[6];
        size_t program_size = 0u;
        emit_word(program, &program_size,
                  (uint16_t)(UINT16_C(0x33c0) | (uint16_t)source_register));
        emit_word(program, &program_size, UINT16_C(0x0000));
        emit_word(program, &program_size, UINT16_C(0x01f0));
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          reset_with_program(program, program_size));
        memory.rom[0x01f0u] = 0xa5u;
        memory.rom[0x01f1u] = 0x5au;
        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_capture_state(cpu, &before));
        for (unsigned reg = 0u; reg < 8u; ++reg)
            before.data_registers[reg] =
                UINT32_C(0x5a5a0000) | values[reg];
        before.sr = UINT16_C(0x271f);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_restore_state(cpu, &before));

        const size_t reads_before = memory.reads;
        const owned_cpu_run_result result =
            owned_cpu_run(cpu, UINT64_C(16));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(16u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(reads_before + 3u, memory.reads);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100),
                                memory.read_addresses[reads_before]);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102),
                                memory.read_addresses[reads_before + 1u]);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104),
                                memory.read_addresses[reads_before + 2u]);
        TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
        TEST_ASSERT_EQUAL_UINT(1u, memory.write_attempts);
        TEST_ASSERT_EQUAL_UINT(1u, memory.successful_writes);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x01f0), memory.write_addresses[0]);
        TEST_ASSERT_EQUAL_HEX16(values[source_register], memory.write_values[0]);
        TEST_ASSERT_EQUAL_HEX8(UINT8_C(0xa5), memory.rom[0x01f0u]);
        TEST_ASSERT_EQUAL_HEX8(UINT8_C(0x5a), memory.rom[0x01f1u]);

        owned_cpu_state after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_capture_state(cpu, &after));
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x106), after.pc);
        uint16_t expected_sr = UINT16_C(0x2710);
        if (values[source_register] == 0u)
            expected_sr = (uint16_t)(expected_sr | UINT16_C(0x0004));
        if ((values[source_register] & UINT16_C(0x8000)) != 0u)
            expected_sr = (uint16_t)(expected_sr | UINT16_C(0x0008));
        TEST_ASSERT_EQUAL_HEX16(expected_sr, after.sr);
        for (unsigned reg = 0u; reg < 8u; ++reg) {
            TEST_ASSERT_EQUAL_HEX32(before.data_registers[reg],
                                    after.data_registers[reg]);
            TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg],
                                    after.address_registers[reg]);
        }
        tearDown();
    }
}

static void move_word_data_register_to_absolute_long_odd_destination_traps_before_write(void) {
    setUp();
    create_cpu();
    const uint8_t program[] = {
        0x33u, 0xc0u, 0x00u, 0x00u, 0x01u, 0xf1u};
    set_vector(12u, UINT32_C(0x140));
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      reset_with_program(program, sizeof(program)));
    const size_t reads_before = memory.reads;
    const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(50));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    owned_cpu_observation after;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
    TEST_ASSERT_EQUAL_UINT8(3u, after.last_exception_vector);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x140), after.pc);
    TEST_ASSERT_EQUAL_UINT(5u, memory.reads - reads_before);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100), memory.read_addresses[reads_before]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102), memory.read_addresses[reads_before + 1u]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104), memory.read_addresses[reads_before + 2u]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(12), memory.read_addresses[reads_before + 3u]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(14), memory.read_addresses[reads_before + 4u]);
    for (size_t write = 0u; write < memory.write_attempts && write < MAX_WRITES; ++write)
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x01f1), memory.write_addresses[write]);
    tearDown();
}

static void move_word_data_register_to_absolute_long_neighbors_stay_unsupported(void) {
    static const struct {
        uint8_t program[6];
        size_t length;
        const char *name;
    } neighbors[] = {
        {{0x31u, 0xc0u, 0x00u, 0x00u}, 4u, "MOVE.W D0,(xxx).W"},
        {{0x31u, 0x00u}, 2u, "MOVE.W D0,-(An)"},
    };
    for (size_t index = 0u;
         index < sizeof(neighbors) / sizeof(neighbors[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          reset_with_program(neighbors[index].program,
                                             neighbors[index].length));
        owned_cpu_observation before, after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &before));
        const size_t reads_before = memory.reads;
        const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(40));
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason,
                                  neighbors[index].name);
        TEST_ASSERT_EQUAL_UINT64(0u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(0u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(1u, memory.reads - reads_before);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
        TEST_ASSERT_EQUAL_HEX32(before.pc, after.pc);
        TEST_ASSERT_EQUAL_HEX16(before.sr, after.sr);
        for (unsigned reg = 0u; reg < 8u; ++reg) {
            TEST_ASSERT_EQUAL_HEX32(before.data_registers[reg],
                                    after.data_registers[reg]);
            TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg],
                                    after.address_registers[reg]);
        }
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

static void move_word_absolute_short_to_data_register_uses_12_cycles(void) {
    static const uint16_t values[] = {
        UINT16_C(0x0000), UINT16_C(0x0001), UINT16_C(0x7fff), UINT16_C(0x8000),
        UINT16_C(0xffff), UINT16_C(0x1234), UINT16_C(0x8001), UINT16_C(0x00ff),
    };
    for (unsigned destination_register = 0u; destination_register < 8u;
         ++destination_register) {
        setUp();
        create_cpu();
        uint8_t program[4];
        size_t program_size = 0u;
        emit_word(program, &program_size,
                  (uint16_t)(UINT16_C(0x3038) |
                             (uint16_t)(destination_register << 9)));
        emit_word(program, &program_size, UINT16_C(0x0180));
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          reset_with_program(program, program_size));
        memory.rom[0x180] = (uint8_t)(values[destination_register] >> 8);
        memory.rom[0x181] = (uint8_t)values[destination_register];
        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_capture_state(cpu, &before));
        const uint32_t original =
            UINT32_C(0xa5a50000) | (uint32_t)(destination_register + 1u);
        before.data_registers[destination_register] = original;
        before.sr = UINT16_C(0x271f);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_restore_state(cpu, &before));

        const size_t reads_before = memory.reads;
        const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(12));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(12u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(3u, (unsigned)(memory.reads - reads_before));
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100),
                                memory.read_addresses[reads_before]);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102),
                                memory.read_addresses[reads_before + 1u]);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x180),
                                memory.read_addresses[reads_before + 2u]);
        TEST_ASSERT_EQUAL_UINT(0u, (unsigned)memory.byte_reads);
        TEST_ASSERT_EQUAL_UINT(0u, (unsigned)memory.write_attempts);
        owned_cpu_state after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_capture_state(cpu, &after));
        TEST_ASSERT_EQUAL_HEX32(
            (original & UINT32_C(0xffff0000)) | (uint32_t)values[destination_register],
            after.data_registers[destination_register]);
        uint16_t expected_sr = UINT16_C(0x2710);
        if ((values[destination_register] & UINT16_C(0x8000)) != 0u)
            expected_sr = (uint16_t)(expected_sr | UINT16_C(0x0008));
        if (values[destination_register] == 0u)
            expected_sr = (uint16_t)(expected_sr | UINT16_C(0x0004));
        TEST_ASSERT_EQUAL_HEX16(expected_sr, after.sr);
        tearDown();
    }
}

static void move_word_absolute_short_to_data_register_odd_source_enters_address_error(void) {
    setUp();
    create_cpu();
    const uint8_t program[] = {0x30u, 0x38u, 0x01u, 0x81u};
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      reset_with_program(program, sizeof(program)));
    set_vector(12u, UINT32_C(0x140));
    const size_t reads_before = memory.reads;
    const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(50));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(0u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(4u, (unsigned)(memory.reads - reads_before));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100), memory.read_addresses[reads_before]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102), memory.read_addresses[reads_before + 1u]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(12), memory.read_addresses[reads_before + 2u]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(14), memory.read_addresses[reads_before + 3u]);
    TEST_ASSERT_EQUAL_UINT(7u, (unsigned)memory.write_attempts);
    owned_cpu_state after;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &after));
    TEST_ASSERT_EQUAL_UINT8(3u, after.last_exception_vector);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x140), after.pc);
    tearDown();
}

static void move_word_absolute_short_to_data_register_neighbors_stay_unsupported(void) {
    static const struct {
        uint8_t program[4];
        size_t size;
        const char *name;
    } neighbors[] = {
        {{0x10u, 0x38u, 0x01u, 0x80u}, 4u, "MOVE.B (xxx).W,D0"},
        {{0x20u, 0x38u, 0x01u, 0x80u}, 4u, "MOVE.L (xxx).W,D0"},
        {{0x30u, 0x78u, 0x01u, 0x80u}, 4u, "MOVEA.W (xxx).W,A0"},
    };
    for (size_t index = 0u; index < sizeof(neighbors) / sizeof(neighbors[0]);
         ++index) {
        setUp();
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          reset_with_program(neighbors[index].program,
                                             neighbors[index].size));
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(32));
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason,
                                  neighbors[index].name);
        TEST_ASSERT_EQUAL_UINT(0u, (unsigned)memory.write_attempts);
        tearDown();
    }
}

static void move_word_absolute_short_to_indexed_memory_uses_22_cycles(void) {
    static const struct {
        unsigned base_register;
        unsigned index_register;
        int address_index;
        uint32_t index_value;
        uint16_t index_extension;
        uint16_t source_value;
        uint32_t destination_address;
    } cases[] = {
        {0u, 1u, 0, UINT32_C(4), UINT16_C(0x1006), UINT16_C(0x1234),
         UINT32_C(0x16a)},
        {2u, 3u, 1, UINT32_C(0xfffffffe), UINT16_C(0xb808), UINT16_C(0x8000),
         UINT32_C(0x166)},
        {4u, 5u, 0, UINT32_C(0xfffffff8), UINT16_C(0x5004), UINT16_C(0),
         UINT32_C(0x15c)},
        {6u, 7u, 1, UINT32_C(6), UINT16_C(0xf8fa), UINT16_C(0xffff),
         UINT32_C(0x160)},
    };

    for (size_t index = 0u; index < sizeof(cases) / sizeof(cases[0]); ++index) {
        setUp();
        create_cpu();
        uint8_t program[6];
        size_t program_size = 0u;
        const uint16_t opcode = (uint16_t)(UINT16_C(0x31b8) |
                                            (uint16_t)(cases[index].base_register << 9));
        emit_word(program, &program_size, opcode);
        emit_word(program, &program_size, UINT16_C(0x0180));
        emit_word(program, &program_size, cases[index].index_extension);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          reset_with_program(program, program_size));
        memory.rom[0x180] = (uint8_t)(cases[index].source_value >> 8);
        memory.rom[0x181] = (uint8_t)cases[index].source_value;
        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_capture_state(cpu, &before));
        before.address_registers[cases[index].base_register] = UINT32_C(0x160);
        if (cases[index].base_register == 7u) before.ssp = UINT32_C(0x160);
        if (cases[index].address_index != 0) {
            before.address_registers[cases[index].index_register] =
                cases[index].index_value;
            if (cases[index].index_register == 7u)
                before.ssp = cases[index].index_value;
        } else {
            before.data_registers[cases[index].index_register] =
                cases[index].index_value;
        }
        before.sr = UINT16_C(0x271f);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_restore_state(cpu, &before));

        const size_t reads_before = memory.reads;
        const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(22));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(22u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(4u, (unsigned)(memory.reads - reads_before));
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100),
                                memory.read_addresses[reads_before]);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102),
                                memory.read_addresses[reads_before + 1u]);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104),
                                memory.read_addresses[reads_before + 2u]);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x180),
                                memory.read_addresses[reads_before + 3u]);
        TEST_ASSERT_EQUAL_UINT(0u, (unsigned)memory.byte_reads);
        TEST_ASSERT_EQUAL_UINT(1u, (unsigned)memory.write_attempts);
        TEST_ASSERT_EQUAL_HEX32(cases[index].destination_address,
                                memory.write_addresses[0]);
        TEST_ASSERT_EQUAL_HEX16(cases[index].source_value,
                                memory.write_values[0]);
        owned_cpu_state after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_capture_state(cpu, &after));
        uint16_t expected_sr = UINT16_C(0x2710);
        if ((cases[index].source_value & UINT16_C(0x8000)) != 0u)
            expected_sr = (uint16_t)(expected_sr | UINT16_C(0x0008));
        if (cases[index].source_value == 0u)
            expected_sr = (uint16_t)(expected_sr | UINT16_C(0x0004));
        TEST_ASSERT_EQUAL_HEX16(expected_sr, after.sr);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x160),
                                after.address_registers[cases[index].base_register]);
        tearDown();
    }
}

static void move_word_absolute_short_to_indexed_odd_source_enters_address_error(void) {
    setUp();
    create_cpu();
    const uint8_t program[] = {0x31u, 0xb8u, 0x01u, 0x81u, 0x10u, 0x00u};
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      reset_with_program(program, sizeof(program)));
    set_vector(12u, UINT32_C(0x140));
    owned_cpu_state before;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      owned_cpu_capture_state(cpu, &before));
    before.address_registers[0] = UINT32_C(0x160);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      owned_cpu_restore_state(cpu, &before));
    const size_t reads_before = memory.reads;
    const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(50));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(0u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(5u, (unsigned)(memory.reads - reads_before));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100), memory.read_addresses[reads_before]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102), memory.read_addresses[reads_before + 1u]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104), memory.read_addresses[reads_before + 2u]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(12), memory.read_addresses[reads_before + 3u]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(14), memory.read_addresses[reads_before + 4u]);
    TEST_ASSERT_EQUAL_UINT(7u, (unsigned)memory.write_attempts);
    owned_cpu_state after;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &after));
    TEST_ASSERT_EQUAL_UINT8(3u, after.last_exception_vector);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x140), after.pc);
    tearDown();
}

static void move_word_absolute_short_to_indexed_odd_destination_enters_address_error(void) {
    setUp();
    create_cpu();
    const uint8_t program[] = {0x31u, 0xb8u, 0x01u, 0x80u, 0x10u, 0x01u};
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      reset_with_program(program, sizeof(program)));
    set_vector(12u, UINT32_C(0x140));
    memory.rom[0x180] = 0x12u;
    memory.rom[0x181] = 0x34u;
    owned_cpu_state before;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      owned_cpu_capture_state(cpu, &before));
    before.address_registers[0] = UINT32_C(0x160);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      owned_cpu_restore_state(cpu, &before));
    const size_t reads_before = memory.reads;
    const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(50));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(0u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(6u, (unsigned)(memory.reads - reads_before));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100), memory.read_addresses[reads_before]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102), memory.read_addresses[reads_before + 1u]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104), memory.read_addresses[reads_before + 2u]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x180), memory.read_addresses[reads_before + 3u]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(12), memory.read_addresses[reads_before + 4u]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(14), memory.read_addresses[reads_before + 5u]);
    TEST_ASSERT_EQUAL_UINT(7u, (unsigned)memory.write_attempts);
    owned_cpu_state after;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &after));
    TEST_ASSERT_EQUAL_UINT8(3u, after.last_exception_vector);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x140), after.pc);
    tearDown();
}

static void move_word_absolute_short_to_indexed_neighbors_stay_unsupported(void) {
    static const struct {
        uint8_t program[6];
        size_t size;
    } neighbors[] = {
        {{0x11u, 0xb8u, 0x01u, 0x80u, 0x10u, 0x00u}, 6u}, /* MOVE.B */
        {{0x21u, 0xb8u, 0x01u, 0x80u, 0x10u, 0x00u}, 6u}, /* MOVE.L */
        {{0x31u, 0xb9u, 0x00u, 0x00u, 0x01u, 0x80u}, 6u}, /* source abs.L */
        {{0x31u, 0x78u, 0x01u, 0x80u, 0x00u, 0x00u}, 6u}, /* destination d16(An) */
    };
    for (size_t index = 0u; index < sizeof(neighbors) / sizeof(neighbors[0]);
         ++index) {
        setUp();
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          reset_with_program(neighbors[index].program,
                                             neighbors[index].size));
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(32));
        TEST_ASSERT_EQUAL(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason);
        TEST_ASSERT_EQUAL_UINT(0u, (unsigned)memory.write_attempts);
        tearDown();
    }
}

static void move_word_absolute_long_to_displacement_memory_uses_24_cycles(void) {
    static const uint16_t values[8] = {
        UINT16_C(0x0000), UINT16_C(0x0001), UINT16_C(0x8000),
        UINT16_C(0x7fff), UINT16_C(0xffff), UINT16_C(0x1234),
        UINT16_C(0x8001), UINT16_C(0x00ff),
    };
    static const uint16_t displacements[8] = {
        UINT16_C(0xfff0), UINT16_C(0xfff8), UINT16_C(0x0000),
        UINT16_C(0x0002), UINT16_C(0x0004), UINT16_C(0x0008),
        UINT16_C(0x000c), UINT16_C(0x0010),
    };

    for (unsigned address_register = 0u; address_register < 8u;
         ++address_register) {
        setUp();
        create_cpu();
        uint8_t program[8];
        size_t program_size = 0u;
        emit_word(program, &program_size,
                  (uint16_t)(UINT16_C(0x3179) |
                             (uint16_t)(address_register << 9)));
        emit_word(program, &program_size, UINT16_C(0x0000));
        emit_word(program, &program_size, UINT16_C(0x0180));
        emit_word(program, &program_size, displacements[address_register]);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          reset_with_program(program, program_size));
        memory.rom[0x180u] = (uint8_t)(values[address_register] >> 8);
        memory.rom[0x181u] = (uint8_t)values[address_register];

        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_capture_state(cpu, &before));
        for (unsigned reg = 0u; reg < 8u; ++reg) {
            before.data_registers[reg] = UINT32_C(0xa5a50000) + reg;
        }
        const uint32_t base = UINT32_C(0x01c0);
        before.address_registers[address_register] = base;
        if (address_register == 7u) before.ssp = base;
        before.sr = UINT16_C(0x271f);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_restore_state(cpu, &before));

        const uint32_t destination = base +
            expected_sign_extend_word(displacements[address_register]);
        const size_t reads_before = memory.reads;
        const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(24));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(24u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(5u,
                              (unsigned)(memory.reads - reads_before));
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100),
                                memory.read_addresses[reads_before]);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102),
                                memory.read_addresses[reads_before + 1u]);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104),
                                memory.read_addresses[reads_before + 2u]);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x106),
                                memory.read_addresses[reads_before + 3u]);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x180),
                                memory.read_addresses[reads_before + 4u]);
        TEST_ASSERT_EQUAL_UINT(0u, (unsigned)memory.byte_reads);
        TEST_ASSERT_EQUAL_UINT(1u, (unsigned)memory.write_attempts);
        TEST_ASSERT_EQUAL_HEX32(destination, memory.write_addresses[0]);
        TEST_ASSERT_EQUAL_HEX16(values[address_register],
                                memory.write_values[0]);

        owned_cpu_state after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_capture_state(cpu, &after));
        uint16_t expected_sr = (uint16_t)(before.sr &
            (uint16_t)~UINT16_C(0x000f));
        if (values[address_register] == 0u)
            expected_sr = (uint16_t)(expected_sr | UINT16_C(0x0004));
        if ((values[address_register] & UINT16_C(0x8000)) != 0u)
            expected_sr = (uint16_t)(expected_sr | UINT16_C(0x0008));
        TEST_ASSERT_EQUAL_HEX16(expected_sr, after.sr);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x108), after.pc);
        for (unsigned reg = 0u; reg < 8u; ++reg) {
            TEST_ASSERT_EQUAL_HEX32(before.data_registers[reg],
                                    after.data_registers[reg]);
            TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg],
                                    after.address_registers[reg]);
        }
        tearDown();
    }
}

static void move_word_absolute_long_to_displacement_rejects_odd_operands(void) {
    static const uint8_t odd_source[] = {
        0x31u, 0x79u, 0x00u, 0x00u, 0x01u, 0x81u, 0x00u, 0x02u,
    };
    static const uint8_t odd_destination[] = {
        0x31u, 0x79u, 0x00u, 0x00u, 0x01u, 0x80u, 0x00u, 0x01u,
    };

    for (unsigned odd_case = 0u; odd_case < 2u; ++odd_case) {
        setUp();
        create_cpu();
        set_vector(12u, UINT32_C(0x140));
        const uint8_t *program = odd_case == 0u ? odd_source : odd_destination;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          reset_with_program(program, sizeof(odd_source)));
        memory.rom[0x180u] = 0x12u;
        memory.rom[0x181u] = 0x34u;
        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_capture_state(cpu, &before));
        before.address_registers[0] = UINT32_C(0x01c0);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_restore_state(cpu, &before));

        const uint32_t operand_address = odd_case == 0u
            ? UINT32_C(0x181) : UINT32_C(0x180);
        const uint32_t destination = UINT32_C(0x01c0) +
            (odd_case == 0u ? UINT32_C(2) : UINT32_C(1));
        const size_t reads_before = memory.reads;
        const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(50));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(0u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(odd_case == 0u ? 6u : 7u,
                              (unsigned)(memory.reads - reads_before));
        int operand_read = 0;
        for (size_t read = reads_before; read < memory.reads; ++read) {
            if (memory.read_addresses[read] == operand_address)
                operand_read = 1;
        }
        TEST_ASSERT_EQUAL(odd_case == 0u ? 0 : 1, operand_read);
        int destination_written = 0;
        for (size_t write = 0u;
             write < memory.write_attempts && write < MAX_WRITES; ++write) {
            if (memory.write_addresses[write] == destination)
                destination_written = 1;
        }
        TEST_ASSERT_EQUAL(0, destination_written);
        owned_cpu_state after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_capture_state(cpu, &after));
        TEST_ASSERT_EQUAL_UINT8(3u, after.last_exception_vector);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x140), after.pc);
        tearDown();
    }
}

static void move_word_absolute_long_to_displacement_neighbors_stay_unsupported(void) {
    static const uint16_t unsupported_opcodes[] = {
        UINT16_C(0x1179), /* byte source to displacement destination */
        UINT16_C(0x2179), /* long source to displacement destination */
        UINT16_C(0x3178), /* absolute-short source */
        UINT16_C(0x31b9), /* indexed destination */
    };
    for (size_t index = 0u;
         index < sizeof(unsupported_opcodes) / sizeof(unsupported_opcodes[0]);
         ++index) {
        setUp();
        create_cpu();
        uint8_t program[8];
        size_t program_size = 0u;
        emit_word(program, &program_size, unsupported_opcodes[index]);
        emit_word(program, &program_size, UINT16_C(0x0000));
        emit_word(program, &program_size, UINT16_C(0x0180));
        emit_word(program, &program_size, UINT16_C(0x0002));
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          reset_with_program(program, program_size));
        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_capture_state(cpu, &before));
        const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(24));
        TEST_ASSERT_EQUAL(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason);
        TEST_ASSERT_EQUAL_UINT(0u, (unsigned)memory.write_attempts);
        owned_cpu_state after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_capture_state(cpu, &after));
        for (unsigned reg = 0u; reg < 8u; ++reg) {
            TEST_ASSERT_EQUAL_HEX32(before.data_registers[reg],
                                    after.data_registers[reg]);
            TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg],
                                    after.address_registers[reg]);
        }
        tearDown();
    }
}

static void cmpa_long_address_registers_compares_all_register_pairs_in_6_cycles(void) {
    static const struct {
        uint32_t source;
        uint32_t destination;
        uint16_t flags;
    } cases[] = {
        {UINT32_C(1), UINT32_C(0x80000000), UINT16_C(0x0002)}, /* V */
        {UINT32_C(1), UINT32_C(0), UINT16_C(0x0009)}, /* N,C */
        {UINT32_C(0x12345678), UINT32_C(0x12345678), UINT16_C(0x0004)}, /* Z */
        {UINT32_C(0xffffffff), UINT32_C(0x7fffffff), UINT16_C(0x000b)}, /* N,V,C */
    };

    for (unsigned source_register = 0u; source_register < 8u; ++source_register) {
        for (unsigned destination_register = 0u; destination_register < 8u;
             ++destination_register) {
            const size_t case_index =
                (size_t)(source_register + destination_register) %
                (sizeof(cases) / sizeof(cases[0]));
            const int same_register = source_register == destination_register;
            const uint32_t source = cases[case_index].source;
            const uint32_t destination = same_register ? source :
                                                         cases[case_index].destination;
            const uint16_t expected_flags =
                same_register ? UINT16_C(0x0004) : cases[case_index].flags;
            setUp();
            create_cpu();
            uint8_t program[2];
            size_t program_size = 0u;
            emit_word(program, &program_size,
                      (uint16_t)(UINT16_C(0xb1c8) |
                                 (uint16_t)(destination_register << 9) |
                                 (uint16_t)source_register));
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              reset_with_program(program, program_size));
            owned_cpu_state before;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_capture_state(cpu, &before));
            before.address_registers[source_register] = source;
            before.address_registers[destination_register] = destination;
            if (destination_register == 7u) before.ssp = destination;
            else if (source_register == 7u) before.ssp = source;
            const uint16_t extend =
                (uint16_t)((source_register + destination_register) & 1u
                               ? UINT16_C(0x0010) : 0u);
            before.sr = (uint16_t)(UINT16_C(0x270f) | extend);
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_restore_state(cpu, &before));

            const size_t reads_before = memory.reads;
            const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(6));
            TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
            TEST_ASSERT_EQUAL_UINT64(6u, result.elapsed_cycles);
            TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
            TEST_ASSERT_EQUAL_UINT(1u, (unsigned)(memory.reads - reads_before));
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100),
                                    memory.read_addresses[reads_before]);
            TEST_ASSERT_EQUAL_UINT(0u, (unsigned)memory.byte_reads);
            TEST_ASSERT_EQUAL_UINT(0u, (unsigned)memory.write_attempts);

            owned_cpu_state after;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &after));
            TEST_ASSERT_EQUAL_HEX32(source,
                                    after.address_registers[source_register]);
            TEST_ASSERT_EQUAL_HEX32(destination,
                                    after.address_registers[destination_register]);
            TEST_ASSERT_EQUAL_HEX16(
                (uint16_t)(UINT16_C(0x2700) | extend | expected_flags),
                after.sr);
            tearDown();
        }
    }
}

static void cmpm_word_postincrement_compares_all_register_pairs_in_12_cycles(void) {
    static const struct {
        uint16_t source;
        uint16_t destination;
        uint16_t flags;
    } cases[] = {
        {UINT16_C(0x0001), UINT16_C(0x8000), UINT16_C(0x0002)}, /* V */
        {UINT16_C(0x0001), UINT16_C(0x0000), UINT16_C(0x0009)}, /* N,C */
        {UINT16_C(0x55aa), UINT16_C(0x55aa), UINT16_C(0x0004)}, /* Z */
        {UINT16_C(0xffff), UINT16_C(0x7fff), UINT16_C(0x000b)}, /* N,V,C */
    };

    for (unsigned source_register = 0u; source_register < 8u; ++source_register) {
        for (unsigned destination_register = 0u; destination_register < 8u;
             ++destination_register) {
            const size_t case_index =
                (size_t)(source_register + destination_register) %
                (sizeof(cases) / sizeof(cases[0]));
            const uint32_t source_address = UINT32_C(0x180) + source_register * 8u;
            const uint32_t destination_address = source_register == destination_register
                                                     ? source_address + UINT32_C(2)
                                                     : UINT32_C(0x1c0) +
                                                           destination_register * 8u;
            setUp();
            create_cpu();
            memory.rom[source_address] = (uint8_t)(cases[case_index].source >> 8);
            memory.rom[source_address + 1u] = (uint8_t)cases[case_index].source;
            memory.rom[destination_address] =
                (uint8_t)(cases[case_index].destination >> 8);
            memory.rom[destination_address + 1u] =
                (uint8_t)cases[case_index].destination;

            uint8_t program[2];
            size_t program_size = 0u;
            emit_word(program, &program_size,
                      (uint16_t)(UINT16_C(0xb148) |
                                 (uint16_t)(destination_register << 9) |
                                 (uint16_t)source_register));
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              reset_with_program(program, program_size));
            owned_cpu_state before;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_capture_state(cpu, &before));
            before.address_registers[source_register] = source_address;
            if (source_register == 7u) before.ssp = source_address;
            if (destination_register != source_register) {
                before.address_registers[destination_register] = destination_address;
                if (destination_register == 7u) before.ssp = destination_address;
            }
            const uint16_t extend =
                (uint16_t)((source_register + destination_register) & 1u ? 0x0010u : 0u);
            before.sr = (uint16_t)(UINT16_C(0x270f) | extend);
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));

            const size_t reads_before = memory.reads;
            const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(12));
            TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
            TEST_ASSERT_EQUAL_UINT64(12u, result.elapsed_cycles);
            TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
            TEST_ASSERT_EQUAL_UINT(3u, (unsigned)(memory.reads - reads_before));
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100),
                                    memory.read_addresses[reads_before]);
            TEST_ASSERT_EQUAL_HEX32(source_address,
                                    memory.read_addresses[reads_before + 1u]);
            TEST_ASSERT_EQUAL_HEX32(destination_address,
                                    memory.read_addresses[reads_before + 2u]);
            TEST_ASSERT_EQUAL_UINT(0u, (unsigned)memory.byte_reads);
            TEST_ASSERT_EQUAL_UINT(0u, (unsigned)memory.write_attempts);

            owned_cpu_state after;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &after));
            if (destination_register == source_register) {
                TEST_ASSERT_EQUAL_HEX32(source_address + UINT32_C(4),
                                        after.address_registers[destination_register]);
            } else {
                TEST_ASSERT_EQUAL_HEX32(source_address + UINT32_C(2),
                                        after.address_registers[source_register]);
                TEST_ASSERT_EQUAL_HEX32(destination_address + UINT32_C(2),
                                        after.address_registers[destination_register]);
            }
            TEST_ASSERT_EQUAL_HEX16(
                (uint16_t)(UINT16_C(0x2700) | extend | cases[case_index].flags),
                after.sr);
            tearDown();
        }
    }

    /* A misaligned source raises vector 3 before either operand read or
     * postincrement. */
    setUp();
    create_cpu();
    uint8_t program[2];
    size_t program_size = 0u;
    emit_word(program, &program_size, UINT16_C(0xb549)); /* CMPM.W (A1)+,(A2)+ */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, program_size));
    set_vector(12u, UINT32_C(0x140));
    owned_cpu_state before;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
    before.address_registers[1] = UINT32_C(0x181);
    before.address_registers[2] = UINT32_C(0x190);
    before.sr = UINT16_C(0x270f);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));
    const size_t reads_before = memory.reads;
    const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(50));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(50u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(0u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(3u, (unsigned)(memory.reads - reads_before));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100), memory.read_addresses[reads_before]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(12), memory.read_addresses[reads_before + 1u]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(14), memory.read_addresses[reads_before + 2u]);
    TEST_ASSERT_EQUAL_UINT(7u, (unsigned)memory.write_attempts);
    owned_cpu_state after;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &after));
    TEST_ASSERT_EQUAL_UINT8(3u, after.last_exception_vector);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x140), after.pc);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x181), after.address_registers[1]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x190), after.address_registers[2]);
    tearDown();

    /* An odd destination is detected after the source word access and its
     * postincrement, but before any destination operand read. */
    setUp();
    create_cpu();
    program_size = 0u;
    emit_word(program, &program_size, UINT16_C(0xb549));
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, program_size));
    set_vector(12u, UINT32_C(0x140));
    memory.rom[0x180] = 0x12u;
    memory.rom[0x181] = 0x34u;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
    before.address_registers[1] = UINT32_C(0x180);
    before.address_registers[2] = UINT32_C(0x191);
    before.sr = UINT16_C(0x270f);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));
    const size_t destination_reads_before = memory.reads;
    const owned_cpu_run_result destination_result =
        owned_cpu_run(cpu, UINT64_C(50));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, destination_result.reason);
    TEST_ASSERT_EQUAL_UINT64(0u, destination_result.instructions);
    TEST_ASSERT_EQUAL_UINT(4u,
                           (unsigned)(memory.reads - destination_reads_before));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100),
                            memory.read_addresses[destination_reads_before]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x180),
                            memory.read_addresses[destination_reads_before + 1u]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(12),
                            memory.read_addresses[destination_reads_before + 2u]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(14),
                            memory.read_addresses[destination_reads_before + 3u]);
    TEST_ASSERT_EQUAL_UINT(7u, (unsigned)memory.write_attempts);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &after));
    TEST_ASSERT_EQUAL_UINT8(3u, after.last_exception_vector);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x140), after.pc);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x182), after.address_registers[1]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x191), after.address_registers[2]);
    tearDown();
}

/* Unobserved size/direction neighbors remain unsupported without side effects. */
static void cmpm_byte_neighbors_stay_unsupported(void) {
    static const uint16_t opcodes[] = {0xb389u, 0xb118u};
    for (size_t index = 0u; index < sizeof(opcodes) / sizeof(opcodes[0]); ++index) {
        setUp();
        create_cpu();
        uint8_t program[2];
        size_t length = 0u;
        emit_word(program, &length, opcodes[index]);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, length));
        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(20));
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason, "neighbor");
        TEST_ASSERT_EQUAL_HEX16(opcodes[index], result.instruction_register);
        TEST_ASSERT_EQUAL_UINT(0u, (unsigned)memory.write_attempts);
        TEST_ASSERT_EQUAL_UINT(0u, (unsigned)memory.byte_reads);
        owned_cpu_state after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &after));
        TEST_ASSERT_EQUAL_HEX32(before.pc, after.pc);
        TEST_ASSERT_EQUAL_HEX16(before.sr, after.sr);
        for (unsigned reg = 0u; reg < 8u; ++reg) {
            TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg], after.address_registers[reg]);
            TEST_ASSERT_EQUAL_HEX32(before.data_registers[reg], after.data_registers[reg]);
        }
        tearDown();
    }
}

static void cmpm_word_neighbors_stay_unsupported(void) {
    static const uint16_t opcodes[] = {0xb189u, 0xb158u};
    for (size_t index = 0u; index < sizeof(opcodes) / sizeof(opcodes[0]); ++index) {
        setUp();
        create_cpu();
        uint8_t program[2];
        size_t length = 0u;
        emit_word(program, &length, opcodes[index]);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, length));
        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(20));
        TEST_ASSERT_EQUAL(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason);
        TEST_ASSERT_EQUAL_HEX16(opcodes[index], result.instruction_register);
        TEST_ASSERT_EQUAL_UINT(0u, (unsigned)memory.write_attempts);
        TEST_ASSERT_EQUAL_UINT(0u, (unsigned)memory.byte_reads);
        owned_cpu_state after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &after));
        TEST_ASSERT_EQUAL_HEX32(before.pc, after.pc);
        TEST_ASSERT_EQUAL_HEX16(before.sr, after.sr);
        for (unsigned reg = 0u; reg < 8u; ++reg) {
            TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg],
                                    after.address_registers[reg]);
            TEST_ASSERT_EQUAL_HEX32(before.data_registers[reg],
                                    after.data_registers[reg]);
        }
        tearDown();
    }
}

/* MOVEM.L <list>,-(An) (guest demanded, plan 05-21 rerun 4). Semantics: M68000
 * Family Programmer's Reference Manual MOVEM, pp. 4-127 to 4-130: registers are
 * stored from A7 down to A0 then D7 down to D0 (mask bit 0 = A7 ... bit 15 =
 * D0 in predecrement mode), An is decremented by 4 before each long store and
 * ends at the last address written; the MC68000 writes the initial value if An
 * is in the list; condition codes are unaffected. Timing: MC68000 User's
 * Manual Rev. 9.1 Table 8-10 (printed p. 8-8), MOVEM R->M long -(An)
 * 8+8n(2/2n). Bus-tally reconciliation: the no-prefetch core reads the opcode
 * word and the mask word (2 reads) and writes 2n words, equal to Section 8
 * with no refill read. The manuals do not order the two word writes of one
 * register; the core writes the high word at the lower address first, as
 * JSR/BSR pushes already do. */
static void movem_long_registers_to_predecrement_stores_downward_in_8_plus_8n_cycles(void) {
    static const struct {
        uint16_t mask;
        unsigned count;
    } cases[] = {{0xc081u, 4u}, {0x8020u, 2u}, {0x0000u, 0u}};
    for (size_t index = 0u; index < sizeof(cases) / sizeof(cases[0]); ++index) {
        setUp();
        create_cpu();
        uint8_t program[4];
        size_t length = 0u;
        emit_word(program, &length, 0x48e2u); /* MOVEM.L <list>,-(A2) */
        emit_word(program, &length, cases[index].mask);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, length));
        owned_cpu_state state;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
        state.data_registers[0] = UINT32_C(0x11223344);
        state.data_registers[1] = UINT32_C(0x55667788);
        state.address_registers[0] = UINT32_C(0x99aabbcc);
        state.address_registers[2] = UINT32_C(0x1c0);
        state.address_registers[7] = UINT32_C(0xddeeff00);
        state.ssp = UINT32_C(0xddeeff00);
        state.sr = UINT16_C(0x271f);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
        const size_t reads_before = memory.reads;
        const uint64_t expected_cycles = UINT64_C(8) + UINT64_C(8) * cases[index].count;
        owned_cpu_run_result result = owned_cpu_run(cpu, expected_cycles);
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(expected_cycles, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(2u, (unsigned)(memory.reads - reads_before));
        TEST_ASSERT_EQUAL_UINT(0u, (unsigned)memory.byte_reads);
        TEST_ASSERT_EQUAL_UINT(2u * cases[index].count, (unsigned)memory.write_attempts);
        owned_cpu_state after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &after));
        TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x271f), after.sr);
        if (index == 0u) {
            /* A7 first at 0x1bc, then A0, D1, D0 downward. */
            static const uint32_t expected_address[] = {0x1bc, 0x1b8, 0x1b4, 0x1b0};
            static const uint32_t expected_value[] = {
                0xddeeff00u, 0x99aabbccu, 0x55667788u, 0x11223344u};
            for (size_t slot = 0u; slot < 4u; ++slot) {
                TEST_ASSERT_EQUAL_HEX32(expected_address[slot],
                                        memory.write_addresses[2u * slot]);
                TEST_ASSERT_EQUAL_HEX32(expected_address[slot] + 2u,
                                        memory.write_addresses[2u * slot + 1u]);
                TEST_ASSERT_EQUAL_HEX16((uint16_t)(expected_value[slot] >> 16),
                                        memory.write_values[2u * slot]);
                TEST_ASSERT_EQUAL_HEX16((uint16_t)expected_value[slot],
                                        memory.write_values[2u * slot + 1u]);
            }
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1b0), after.address_registers[2]);
        } else if (index == 1u) {
            /* An in the list: the MC68000 stores the initial An. */
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1bc), memory.write_addresses[0]);
            TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x0000), memory.write_values[0]);
            TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x01c0), memory.write_values[1]);
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1b8), memory.write_addresses[2]);
            TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x1122), memory.write_values[2]);
            TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x3344), memory.write_values[3]);
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1b8), after.address_registers[2]);
        } else {
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1c0), after.address_registers[2]);
        }
        tearDown();
    }
}

/* Same primary citations as the postincrement case above. The manuals do not
 * establish the order of the two word writes in a long predecrement transfer;
 * the candidate's first write is at An-4, and this is the recorded fault address. */
static void movem_long_predecrement_odd_address_enters_address_error(void) {
    create_cpu();
    uint8_t program[4];
    size_t length = 0u;
    emit_word(program, &length, UINT16_C(0x48e2)); /* D0/D1 -> -(A2) */
    emit_word(program, &length, UINT16_C(0xc000)); /* reversed predecrement mask */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, length));
    set_vector(12u, UINT32_C(0x140));
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.address_registers[2] = UINT32_C(0x1c1);
    state.data_registers[0] = UINT32_C(0x11223344);
    state.data_registers[1] = UINT32_C(0x55667788);
    state.sr = UINT16_C(0x271f);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));

    const size_t reads_before = memory.reads;
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(50));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(50u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(0u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(reads_before + 4u, memory.reads); /* opcode, mask, vector */
    TEST_ASSERT_EQUAL_UINT(7u, memory.write_attempts); /* exception frame only */

    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_UINT8(3u, observation.last_exception_vector);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x140), observation.pc);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1c1), observation.address_registers[2]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x11223344), observation.data_registers[0]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x55667788), observation.data_registers[1]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1ff4), memory.write_addresses[4]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x0000), memory.write_values[4]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1ff6), memory.write_addresses[5]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x01bd), memory.write_values[5]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1ff2), memory.write_addresses[6]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x000d), memory.write_values[6]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x48e2), memory.write_values[3]);
    for (size_t i = 0u; i < memory.write_attempts; ++i)
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x1bd), memory.write_addresses[i]);
}

/* Unobserved neighbors of MOVEM.L <list>,-(An) stay unsupported with no side
 * effect: MOVEM.W <list>,-(An); MOVEM.L <list>,(An); MOVEM.L <list>,(d16,An);
 * MOVEM.L <list>,(xxx).L; MOVEM.W (An)+,<list>. */
static void movem_register_to_memory_neighbors_stay_unsupported(void) {
    static const uint16_t opcodes[] = {0x48a2u, 0x48d2u, 0x48eau, 0x48f9u, 0x4c9au};
    for (size_t index = 0u; index < sizeof(opcodes) / sizeof(opcodes[0]); ++index) {
        setUp();
        create_cpu();
        uint8_t program[8];
        size_t length = 0u;
        emit_word(program, &length, opcodes[index]);
        emit_word(program, &length, 0x8001u);
        emit_word(program, &length, 0x0000u);
        emit_word(program, &length, 0x0100u);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, length));
        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(80));
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason, "neighbor");
        TEST_ASSERT_EQUAL_HEX16(opcodes[index], result.instruction_register);
        TEST_ASSERT_EQUAL_UINT(0u, (unsigned)memory.write_attempts);
        owned_cpu_state after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &after));
        TEST_ASSERT_EQUAL_HEX32(before.pc, after.pc);
        TEST_ASSERT_EQUAL_HEX16(before.sr, after.sr);
        for (unsigned reg = 0u; reg < 8u; ++reg) {
            TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg], after.address_registers[reg]);
            TEST_ASSERT_EQUAL_HEX32(before.data_registers[reg], after.data_registers[reg]);
        }
        tearDown();
    }
}

/* MOVE.B (Ay)+,(Ax)+ (guest demanded, plan 05-21 rerun 5). Semantics: M68000
 * Family Programmer's Reference Manual MOVE, pp. 4-116 to 4-118 (byte copied
 * memory to memory; N and Z from the byte, V and C cleared, X unaffected); the
 * byte postincrement is one, two for A7 (PRM section 2). The source is read
 * and Ay postincremented before the destination address is formed, so Ax ==
 * Ay writes to the next byte. Timing: MC68000 User's Manual Rev. 9.1 Table
 * 8-2 (printed p. 8-2), (An)+ to (An)+ byte 12(2/1). Bus-tally
 * reconciliation: the no-prefetch core reads the opcode word and the source
 * byte (2 reads) and writes one byte, equal to Section 8 with no refill read. */
static void move_byte_postincrement_to_postincrement_uses_12_cycles(void) {
    static const struct {
        uint8_t source;
        uint16_t sr_after;
    } cases[] = {{0x7fu, 0x2710u}, {0x00u, 0x2714u}, {0x80u, 0x2718u}};
    for (size_t index = 0u; index < sizeof(cases) / sizeof(cases[0]); ++index) {
        setUp();
        create_cpu();
        memory.rom[0x180] = cases[index].source;
        const uint8_t program[] = {0x14u, 0xd9u}; /* MOVE.B (A1)+,(A2)+ */
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
        owned_cpu_state state;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
        state.address_registers[1] = UINT32_C(0x180);
        state.address_registers[2] = UINT32_C(0x190);
        state.sr = UINT16_C(0x271f);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
        const size_t reads_before = memory.reads;
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(12));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(12u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(1u, (unsigned)(memory.reads - reads_before));
        TEST_ASSERT_EQUAL_UINT(1u, (unsigned)memory.byte_reads);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x180), memory.byte_read_addresses[0]);
        TEST_ASSERT_EQUAL_UINT(1u, (unsigned)memory.write_attempts);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x190), memory.byte_write_addresses[0]);
        TEST_ASSERT_EQUAL_HEX8(cases[index].source, memory.byte_write_values[0]);
        owned_cpu_state after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &after));
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x181), after.address_registers[1]);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x191), after.address_registers[2]);
        TEST_ASSERT_EQUAL_HEX16(cases[index].sr_after, after.sr);
        tearDown();
    }

    /* Same register: the destination is the byte after the source. */
    setUp();
    create_cpu();
    memory.rom[0x180] = 0x5au;
    const uint8_t same_register[] = {0x10u, 0xd8u}; /* MOVE.B (A0)+,(A0)+ */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(same_register, sizeof(same_register)));
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.address_registers[0] = UINT32_C(0x180);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(12));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x181), memory.byte_write_addresses[0]);
    TEST_ASSERT_EQUAL_HEX8(0x5au, memory.rom[0x181]);
    owned_cpu_state after;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &after));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x182), after.address_registers[0]);
    tearDown();
}

/* Unobserved neighbors of MOVE.B (Ay)+,(Ax)+ stay unsupported with no side
 * effect: MOVE.B (Ay)+,(Ax) and MOVE.B (Ay)+,-(Ax). */
static void move_byte_postincrement_to_postincrement_neighbors_stay_unsupported(void) {
    static const uint16_t opcodes[] = {0x1498u, 0x1518u};
    for (size_t index = 0u; index < sizeof(opcodes) / sizeof(opcodes[0]); ++index) {
        setUp();
        create_cpu();
        uint8_t program[2];
        size_t length = 0u;
        emit_word(program, &length, opcodes[index]);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, length));
        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(32));
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason, "neighbor");
        TEST_ASSERT_EQUAL_HEX16(opcodes[index], result.instruction_register);
        TEST_ASSERT_EQUAL_UINT(0u, (unsigned)memory.write_attempts);
        TEST_ASSERT_EQUAL_UINT(0u, (unsigned)memory.byte_reads);
        owned_cpu_state after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &after));
        TEST_ASSERT_EQUAL_HEX32(before.pc, after.pc);
        for (unsigned reg = 0u; reg < 8u; ++reg) {
            TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg], after.address_registers[reg]);
        }
        tearDown();
    }
}

/* Guest-observed (05-02 task 2): MOVE.W (Ay)+,(Ax)+. MOVE copies the source
 * word, sets N/Z, clears V/C and preserves X. Both address registers advance
 * by two; when Ax == Ay, source postincrement precedes destination EA
 * formation, so the word is written one word after the read. */
static void move_word_postincrement_to_postincrement_covers_registers(void) {
    static const uint16_t values[] = {UINT16_C(0x8001), UINT16_C(0x0000), UINT16_C(0x1234)};
    for (unsigned source_register = 0u; source_register < 8u; ++source_register) {
        for (unsigned destination_register = 0u; destination_register < 8u;
             ++destination_register) {
            memset(&memory, 0, sizeof(memory));
            create_cpu();
            const uint16_t opcode = (uint16_t)(UINT16_C(0x30d8) |
                (uint16_t)(destination_register << 9) | (uint16_t)source_register);
            uint8_t program[2];
            size_t length = 0u;
            emit_word(program, &length, opcode);
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, length));
            owned_cpu_state before;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
            for (unsigned reg = 0u; reg < 8u; ++reg)
                before.address_registers[reg] = UINT32_C(0x60) + reg * 2u;
            const uint32_t source_address = source_register == destination_register
                ? UINT32_C(0x0180) + source_register * 4u
                : UINT32_C(0x0120) + source_register * 4u;
            const uint32_t destination_address = source_register == destination_register
                ? source_address : UINT32_C(0x0160) + destination_register * 4u;
            before.address_registers[source_register] = source_address;
            before.address_registers[destination_register] = destination_address;
            before.ssp = before.address_registers[7];
            before.sr = UINT16_C(0x271f);
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));

            const uint16_t value = values[(source_register + destination_register * 2u) % 3u];
            memory.rom[source_address] = (uint8_t)(value >> 8);
            memory.rom[source_address + 1u] = (uint8_t)value;
            const uint32_t actual_destination = source_register == destination_register
                ? source_address + UINT32_C(2) : destination_address;
            const size_t reads_before = memory.reads;
            const size_t writes_before = memory.write_attempts;
            const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(12));
            TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
            TEST_ASSERT_EQUAL_UINT64(12u, result.elapsed_cycles);
            TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
            TEST_ASSERT_EQUAL_UINT(2u, memory.reads - reads_before);
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100), memory.read_addresses[reads_before]);
            TEST_ASSERT_EQUAL_HEX32(source_address, memory.read_addresses[reads_before + 1u]);
            TEST_ASSERT_EQUAL_UINT(writes_before + 1u, memory.write_attempts);
            TEST_ASSERT_EQUAL_HEX32(actual_destination, memory.write_addresses[writes_before]);
            TEST_ASSERT_EQUAL_HEX16(value, memory.write_values[writes_before]);

            owned_cpu_state after;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &after));
            uint16_t expected_sr = UINT16_C(0x2710); /* preserve X, clear V/C */
            if ((value & UINT16_C(0x8000)) != 0u) expected_sr |= UINT16_C(0x0008);
            if (value == 0u) expected_sr |= UINT16_C(0x0004);
            TEST_ASSERT_EQUAL_HEX16(expected_sr, after.sr);
            for (unsigned reg = 0u; reg < 8u; ++reg) {
                uint32_t expected = before.address_registers[reg];
                if (reg == source_register) expected += UINT32_C(2);
                if (reg == destination_register) expected += UINT32_C(2);
                TEST_ASSERT_EQUAL_HEX32(expected, after.address_registers[reg]);
            }
            if (source_register == 7u && destination_register == 7u)
                TEST_ASSERT_EQUAL_HEX32(before.ssp + UINT32_C(4), after.ssp);
            else if (source_register == 7u || destination_register == 7u)
                TEST_ASSERT_EQUAL_HEX32(before.ssp + UINT32_C(2), after.ssp);
            else
                TEST_ASSERT_EQUAL_HEX32(before.ssp, after.ssp);
            tearDown();
        }
    }
}

static void move_word_postincrement_to_postincrement_alignment_errors_are_ordered(void) {
    const uint8_t program[] = {0x34u, 0xd9u}; /* MOVE.W (A1)+,(A2)+ */
    set_vector(12u, UINT32_C(0x140));
    create_cpu();
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_state before;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
    before.address_registers[1] = UINT32_C(0x0181);
    before.address_registers[2] = UINT32_C(0x0190);
    before.ssp = before.address_registers[7];
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));
    const size_t odd_source_reads = memory.reads;
    (void)owned_cpu_run(cpu, UINT64_C(50));
    owned_cpu_observation observed;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observed));
    TEST_ASSERT_EQUAL_UINT8(3u, observed.last_exception_vector);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x0181), observed.address_registers[1]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x0190), observed.address_registers[2]);
    for (size_t i = odd_source_reads; i < memory.reads && i < ROM_SIZE; ++i)
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x0181), memory.read_addresses[i]);
    tearDown();

    setUp();
    set_vector(12u, UINT32_C(0x140));
    create_cpu();
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
    before.address_registers[1] = UINT32_C(0x0180);
    before.address_registers[2] = UINT32_C(0x0191);
    before.ssp = before.address_registers[7];
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));
    const size_t odd_destination_reads = memory.reads;
    const size_t odd_destination_writes = memory.write_attempts;
    (void)owned_cpu_run(cpu, UINT64_C(50));
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observed));
    TEST_ASSERT_EQUAL_UINT8(3u, observed.last_exception_vector);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x0182), observed.address_registers[1]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x0191), observed.address_registers[2]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x0180), memory.read_addresses[odd_destination_reads + 1u]);
    for (size_t i = odd_destination_writes; i < memory.write_attempts && i < MAX_WRITES; ++i)
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x0191), memory.write_addresses[i]);
    tearDown();
}

static void move_word_postincrement_to_postincrement_neighbors_stay_unsupported(void) {
    static const uint16_t opcodes[] = {
        UINT16_C(0x3298), /* MOVE.W (A0)+,(A1) */
        UINT16_C(0x3318), /* MOVE.W (A0)+,-(A1) */
    };
    for (size_t i = 0u; i < sizeof(opcodes) / sizeof(opcodes[0]); ++i) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        uint8_t program[2];
        size_t length = 0u;
        emit_word(program, &length, opcodes[i]);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, length));
        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
        const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(32));
        TEST_ASSERT_EQUAL(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason);
        TEST_ASSERT_EQUAL_UINT64(0u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(0u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        owned_cpu_state after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &after));
        for (unsigned reg = 0u; reg < 8u; ++reg)
            TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg], after.address_registers[reg]);
        tearDown();
    }
}

/* Guest-observed (05-02 task 2): MOVE.L (Ay)+,(Ax)+. The source increments
 * before destination EA formation; an alias writes to the next longword. */
static void move_long_postincrement_to_postincrement_loads_then_stores(void) {
    for (unsigned source_register = 0u; source_register < 8u; ++source_register) {
        for (unsigned destination_register = 0u; destination_register < 8u;
             ++destination_register) {
            memset(&memory, 0, sizeof(memory));
            create_cpu();
            const uint16_t opcode = (uint16_t)(UINT16_C(0x20d8) |
                (uint16_t)(destination_register << 9) | (uint16_t)source_register);
            uint8_t program[2];
            size_t length = 0u;
            emit_word(program, &length, opcode);
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              reset_with_program(program, length));
            owned_cpu_state before;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_capture_state(cpu, &before));
            for (unsigned reg = 0u; reg < 8u; ++reg)
                before.address_registers[reg] = UINT32_C(0x80) + reg * 2u;
            const uint32_t source_address = source_register == destination_register
                ? UINT32_C(0x0150) + source_register * 4u
                : UINT32_C(0x0120) + source_register * 4u;
            const uint32_t destination_address = source_register == destination_register
                ? source_address : UINT32_C(0x0170) + destination_register * 4u;
            before.address_registers[source_register] = source_address;
            before.address_registers[destination_register] = destination_address;
            before.ssp = before.address_registers[7];
            before.sr = UINT16_C(0x271f);
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_restore_state(cpu, &before));
            const uint32_t value = UINT32_C(0x89abcdef);
            memory.rom[source_address] = (uint8_t)(value >> 24);
            memory.rom[source_address + 1u] = (uint8_t)(value >> 16);
            memory.rom[source_address + 2u] = (uint8_t)(value >> 8);
            memory.rom[source_address + 3u] = (uint8_t)value;
            const uint32_t actual_destination = source_register == destination_register
                ? source_address + UINT32_C(4) : destination_address;
            const size_t reads_before = memory.reads;
            const size_t writes_before = memory.write_attempts;
            const owned_cpu_run_result result = owned_cpu_run(cpu, 20u);
            TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
            TEST_ASSERT_EQUAL_UINT64(20u, result.elapsed_cycles);
            TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
            TEST_ASSERT_EQUAL_UINT(3u, memory.reads - reads_before);
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100),
                                    memory.read_addresses[reads_before]);
            TEST_ASSERT_EQUAL_HEX32(source_address,
                                    memory.read_addresses[reads_before + 1u]);
            TEST_ASSERT_EQUAL_HEX32(source_address + 2u,
                                    memory.read_addresses[reads_before + 2u]);
            TEST_ASSERT_EQUAL_UINT(writes_before + 2u, memory.write_attempts);
            TEST_ASSERT_EQUAL_HEX32(actual_destination,
                                    memory.write_addresses[writes_before]);
            TEST_ASSERT_EQUAL_HEX16((uint16_t)(value >> 16),
                                    memory.write_values[writes_before]);
            TEST_ASSERT_EQUAL_HEX32(actual_destination + 2u,
                                    memory.write_addresses[writes_before + 1u]);
            TEST_ASSERT_EQUAL_HEX16((uint16_t)value,
                                    memory.write_values[writes_before + 1u]);
            owned_cpu_observation after;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102), after.pc);
            TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2718), after.sr);
            for (unsigned reg = 0u; reg < 8u; ++reg) {
                uint32_t expected = before.address_registers[reg];
                if (reg == source_register) expected += UINT32_C(4);
                if (reg == destination_register) expected += UINT32_C(4);
                TEST_ASSERT_EQUAL_HEX32(expected, after.address_registers[reg]);
                TEST_ASSERT_EQUAL_HEX32(before.data_registers[reg],
                                        after.data_registers[reg]);
            }
            if (source_register == 7u && destination_register == 7u)
                TEST_ASSERT_EQUAL_HEX32(before.ssp + UINT32_C(8), after.ssp);
            else if (source_register == 7u || destination_register == 7u)
                TEST_ASSERT_EQUAL_HEX32(before.ssp + UINT32_C(4), after.ssp);
            else
                TEST_ASSERT_EQUAL_HEX32(before.ssp, after.ssp);
            owned_cpu_destroy(cpu);
            cpu = NULL;
        }
    }
}

static void move_long_postincrement_to_postincrement_order_and_alignment(void) {
    const uint8_t program[] = {0x22u, 0xd9u}; /* MOVE.L (A1)+,(A1)+ */
    create_cpu();
    set_vector(12u, UINT32_C(0x140));
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      reset_with_program(program, sizeof(program)));
    owned_cpu_state before;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
    before.address_registers[1] = UINT32_C(0x0180);
    before.ssp = before.address_registers[7];
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));
    memory.rom[0x0180u] = 0x12u;
    memory.rom[0x0181u] = 0x34u;
    memory.rom[0x0182u] = 0x56u;
    memory.rom[0x0183u] = 0x78u;
    const size_t writes_before = memory.write_attempts;
    const owned_cpu_run_result success = owned_cpu_run(cpu, 20u);
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, success.reason);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x0184), memory.write_addresses[writes_before]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x0186), memory.write_addresses[writes_before + 1u]);
    owned_cpu_observation after;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x0188), after.address_registers[1]);

    const uint8_t odd_source_program[] = {0x22u, 0xd9u};
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      reset_with_program(odd_source_program, sizeof(odd_source_program)));
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
    before.address_registers[1] = UINT32_C(0x0181);
    before.ssp = before.address_registers[7];
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));
    const size_t odd_reads_before = memory.reads;
    const size_t odd_writes_before = memory.write_attempts;
    const owned_cpu_run_result odd_source = owned_cpu_run(cpu, 50u);
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, odd_source.reason);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
    TEST_ASSERT_EQUAL_UINT8(3u, after.last_exception_vector);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x0181), after.address_registers[1]);
    for (size_t i = odd_reads_before; i < memory.reads && i < ROM_SIZE; ++i)
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x0181), memory.read_addresses[i]);
    for (size_t i = odd_writes_before; i < memory.write_attempts && i < MAX_WRITES; ++i)
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x0181), memory.write_addresses[i]);

    const uint8_t odd_destination_program[] = {0x24u, 0xd9u}; /* A1 source, A2 destination */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      reset_with_program(odd_destination_program, sizeof(odd_destination_program)));
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
    before.address_registers[1] = UINT32_C(0x0180);
    before.address_registers[2] = UINT32_C(0x0191);
    before.ssp = before.address_registers[7];
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));
    memory.rom[0x0180u] = 0x12u;
    memory.rom[0x0181u] = 0x34u;
    memory.rom[0x0182u] = 0x56u;
    memory.rom[0x0183u] = 0x78u;
    const size_t destination_reads_before = memory.reads;
    const size_t destination_writes_before = memory.write_attempts;
    const owned_cpu_run_result odd_destination = owned_cpu_run(cpu, 50u);
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, odd_destination.reason);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x0180),
                            memory.read_addresses[destination_reads_before + 1u]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x0182),
                            memory.read_addresses[destination_reads_before + 2u]);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
    TEST_ASSERT_EQUAL_UINT8(3u, after.last_exception_vector);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x0184), after.address_registers[1]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x0191), after.address_registers[2]);
    for (size_t i = destination_writes_before; i < memory.write_attempts && i < MAX_WRITES; ++i) {
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x0191), memory.write_addresses[i]);
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x0193), memory.write_addresses[i]);
    }
    owned_cpu_destroy(cpu);
    cpu = NULL;
}

static void move_long_postincrement_to_postincrement_neighbors_stay_unsupported(void) {
    static const uint16_t opcodes[] = {
        UINT16_C(0x2499), /* MOVE.L (A1)+,(A2) */
        UINT16_C(0x2519), /* MOVE.L (A1)+,-(A2) */
    };
    for (size_t i = 0u; i < sizeof(opcodes) / sizeof(opcodes[0]); ++i) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        uint8_t program[2];
        size_t length = 0u;
        emit_word(program, &length, opcodes[i]);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, length));
        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
        const owned_cpu_run_result result = owned_cpu_run(cpu, 32u);
        TEST_ASSERT_EQUAL(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason);
        TEST_ASSERT_EQUAL_UINT64(0u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(0u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        owned_cpu_state after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &after));
        for (unsigned reg = 0u; reg < 8u; ++reg)
            TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg],
                                    after.address_registers[reg]);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* MOVE.L Dn,(An)+ (guest demanded, plan 05-21 rerun 6). Semantics: M68000
 * Family Programmer's Reference Manual MOVE, pp. 4-116 to 4-118 (long stored
 * as high word then low word; N and Z from the long, V and C cleared, X
 * unaffected); the long postincrement is four, also for A7 (PRM section 2);
 * an odd destination takes the address-error exception with no write, as the
 * MOVE.W Dn,(An)+ and MOVE.L #imm,(An)+ forms do. Timing: MC68000 User's
 * Manual Rev. 9.1 Table 8-3 (printed p. 8-3), Dn to (An)+ long 12(1/2).
 * Bus-tally reconciliation: the no-prefetch core reads the opcode word (1
 * read) and writes two words, equal to Section 8 with no refill read. */
/* Guest-observed MOVE.L Dn,(An). The MC68000 PRM MOVE entry, pp. 4-116 to
 * 4-118, sets N/Z from the long, clears V/C, and preserves X. UM Rev. 9.1
 * Table 8-3 p. 8-3 gives Dn to (An) 12(1/2): one opcode read and high-word
 * then low-word writes. */
static void move_long_data_register_to_address_indirect_writes_two_words_in_12_cycles(void) {
    static const uint32_t values[8] = {
        UINT32_C(0x00000000), UINT32_C(0x00000001), UINT32_C(0x80000000),
        UINT32_C(0xffffffff), UINT32_C(0x7fffffff), UINT32_C(0x12345678),
        UINT32_C(0x00008000), UINT32_C(0x80000001)};
    for (unsigned source_register = 0u; source_register < 8u;
         ++source_register) {
        for (unsigned address_register = 0u; address_register < 8u;
             ++address_register) {
            setUp();
            create_cpu();
            const uint32_t bus_destination = UINT32_C(0x0180) +
                (uint32_t)address_register * UINT32_C(16) +
                (uint32_t)source_register * UINT32_C(4);
            const uint32_t destination =
                source_register == 7u && address_register == 4u
                    ? UINT32_C(0x010001dc) : bus_destination;
            uint8_t program[2];
            size_t length = 0u;
            emit_word(program, &length, (uint16_t)(UINT16_C(0x2080) |
                (uint16_t)(address_register << 9) | source_register));
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              reset_with_program(program, length));
            owned_cpu_state before;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_capture_state(cpu, &before));
            for (unsigned reg = 0u; reg < 8u; ++reg)
                before.data_registers[reg] = UINT32_C(0xa5a50000) | reg;
            before.data_registers[source_register] = values[source_register];
            before.address_registers[address_register] = destination;
            if (address_register == 7u) before.ssp = destination;
            before.sr = UINT16_C(0x271f);
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_restore_state(cpu, &before));

            const size_t reads_before = memory.reads;
            const owned_cpu_run_result result =
                owned_cpu_run(cpu, UINT64_C(12));
            TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
            TEST_ASSERT_EQUAL_UINT64(12u, result.elapsed_cycles);
            TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
            TEST_ASSERT_EQUAL_UINT(reads_before + 1u, memory.reads);
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100),
                                    memory.read_addresses[reads_before]);
            TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
            TEST_ASSERT_EQUAL_UINT(2u, memory.write_attempts);
            TEST_ASSERT_EQUAL_UINT(2u, memory.successful_writes);
            TEST_ASSERT_EQUAL_HEX32(bus_destination,
                                    memory.write_addresses[0]);
            TEST_ASSERT_EQUAL_HEX32(bus_destination + UINT32_C(2),
                                    memory.write_addresses[1]);
            TEST_ASSERT_EQUAL_HEX16((uint16_t)(values[source_register] >> 16),
                                    memory.write_values[0]);
            TEST_ASSERT_EQUAL_HEX16((uint16_t)values[source_register],
                                    memory.write_values[1]);

            owned_cpu_observation after;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_observe(cpu, &after));
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102), after.pc);
            const uint16_t expected_sr = values[source_register] == 0u
                ? UINT16_C(0x2714)
                : (values[source_register] & UINT32_C(0x80000000)) != 0u
                    ? UINT16_C(0x2718) : UINT16_C(0x2710);
            TEST_ASSERT_EQUAL_HEX16(expected_sr, after.sr);
            for (unsigned reg = 0u; reg < 8u; ++reg)
                TEST_ASSERT_EQUAL_HEX32(before.data_registers[reg],
                                        after.data_registers[reg]);
            for (unsigned reg = 0u; reg < 8u; ++reg)
                TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg],
                                        after.address_registers[reg]);
            TEST_ASSERT_EQUAL_HEX32(before.ssp, after.ssp);
            tearDown();
        }
    }
}

static void move_long_data_register_to_address_indirect_odd_address_enters_vector_three(void) {
    setUp();
    create_cpu();
    uint8_t program[2];
    size_t length = 0u;
    emit_word(program, &length, UINT16_C(0x2080)); /* MOVE.L D0,(A0) */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      reset_with_program(program, length));
    set_vector(12u, UINT32_C(0x140));
    owned_cpu_state before;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      owned_cpu_capture_state(cpu, &before));
    before.address_registers[0] = UINT32_C(0x0181);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      owned_cpu_restore_state(cpu, &before));
    const size_t reads_before = memory.reads;
    const size_t writes_before = memory.write_attempts;
    const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(50));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(50u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(0u, result.instructions);
    owned_cpu_observation after;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      owned_cpu_observe(cpu, &after));
    TEST_ASSERT_EQUAL_UINT8(3u, after.last_exception_vector);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x140), after.pc);
    for (size_t read_index = reads_before;
         read_index < memory.reads && read_index < ROM_SIZE; ++read_index) {
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x181),
                              memory.read_addresses[read_index]);
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x183),
                              memory.read_addresses[read_index]);
    }
    for (size_t write_index = writes_before;
         write_index < memory.write_attempts && write_index < MAX_WRITES;
         ++write_index) {
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x181),
                              memory.write_addresses[write_index]);
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x183),
                              memory.write_addresses[write_index]);
    }
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x0181), after.address_registers[0]);
    TEST_ASSERT_EQUAL_HEX16(before.sr, after.sr);
    tearDown();
}

static void move_long_data_register_to_address_indirect_neighbors_stay_unsupported(void) {
    static const uint8_t neighbors[][2] = {
        {0x20u, 0x88u}, /* MOVE.L A0,(A0) */
        {0x20u, 0xc8u}, /* MOVE.L A0,(A0)+ */
    };
    for (size_t index = 0u;
         index < sizeof(neighbors) / sizeof(neighbors[0]); ++index) {
        setUp();
        assert_unobserved_encoding_has_no_side_effect(neighbors[index], 2u);
        tearDown();
    }
}

static void move_long_data_register_to_postincrement_writes_and_increments(void) {
    static const struct {
        uint32_t value;
        uint16_t sr_after;
    } cases[] = {{0x80000001u, 0x2718u}, {0x00000000u, 0x2714u}, {0x12345678u, 0x2710u}};
    for (size_t index = 0u; index < sizeof(cases) / sizeof(cases[0]); ++index) {
        setUp();
        create_cpu();
        const uint8_t program[] = {0x28u, 0xc3u}; /* MOVE.L D3,(A4)+ */
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
        owned_cpu_state state;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
        state.address_registers[4] = UINT32_C(0x180);
        state.data_registers[3] = cases[index].value;
        state.sr = UINT16_C(0x271f);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
        const size_t reads_before = memory.reads;
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(12));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(12u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(1u, (unsigned)(memory.reads - reads_before));
        TEST_ASSERT_EQUAL_UINT(0u, (unsigned)memory.byte_reads);
        TEST_ASSERT_EQUAL_UINT(2u, (unsigned)memory.write_attempts);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x180), memory.write_addresses[0]);
        TEST_ASSERT_EQUAL_HEX16((uint16_t)(cases[index].value >> 16), memory.write_values[0]);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x182), memory.write_addresses[1]);
        TEST_ASSERT_EQUAL_HEX16((uint16_t)cases[index].value, memory.write_values[1]);
        owned_cpu_state after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &after));
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x184), after.address_registers[4]);
        TEST_ASSERT_EQUAL_HEX32(cases[index].value, after.data_registers[3]);
        TEST_ASSERT_EQUAL_HEX16(cases[index].sr_after, after.sr);
        tearDown();
    }

    /* Odd destination: address error (vector 3), no write, An unchanged. */
    setUp();
    create_cpu();
    set_vector(12u, UINT32_C(0x140));
    const uint8_t program[] = {0x28u, 0xc3u};
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.address_registers[4] = UINT32_C(0x181);
    state.data_registers[3] = UINT32_C(0x12345678);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(50));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_UINT8(3u, observation.last_exception_vector);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x181), observation.address_registers[4]);
    for (size_t i = 0; i < memory.write_attempts && i < MAX_WRITES; ++i)
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x181), memory.write_addresses[i]);
    tearDown();
}

/* MOVE.B Dn,(An)+ (guest demanded, plan 05-27). MOVE sets N/Z from the low
 * byte, clears V/C, and preserves X (M68000 Family PRM MOVE, pp. 4-116 to
 * 4-118). Byte postincrement is one except for A7, which advances by two to
 * preserve stack alignment (PRM §2.2.4). Timing: MC68000 User's Manual Rev.
 * 9.1 Table 8-2 (printed p. 8-2), Dn to (An)+ byte 8(1/1). */
static void move_byte_data_register_to_postincrement_writes_and_increments(void) {
    setUp();
    create_cpu();
    const uint8_t program[] = {0x1au, 0xc3u, 0x1eu, 0xc3u};
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.address_registers[5] = UINT32_C(0x181);
    state.address_registers[7] = UINT32_C(0x220);
    state.ssp = UINT32_C(0x220);
    state.data_registers[3] = UINT32_C(0x12345680);
    state.sr = UINT16_C(0x271f);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    size_t reads_before = memory.reads;
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(8));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(8u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(1u, (unsigned)(memory.reads - reads_before));
    TEST_ASSERT_EQUAL_UINT(1u, (unsigned)memory.write_attempts);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x181), memory.byte_write_addresses[0]);
    TEST_ASSERT_EQUAL_HEX8(UINT8_C(0x80), memory.byte_write_values[0]);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102), observation.pc);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x182), observation.address_registers[5]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x220), observation.address_registers[7]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x12345680), observation.data_registers[3]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2718), observation.sr);

    /* A7 uses a two-byte byte-postincrement; a zero low byte sets Z. */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.data_registers[3] = UINT32_C(0x12345600);
    state.sr = UINT16_C(0x2713);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    reads_before = memory.reads;
    result = owned_cpu_run(cpu, UINT64_C(8));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(8u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT(1u, (unsigned)(memory.reads - reads_before));
    TEST_ASSERT_EQUAL_UINT(2u, (unsigned)memory.write_attempts);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x220), memory.byte_write_addresses[1]);
    TEST_ASSERT_EQUAL_HEX8(UINT8_C(0x00), memory.byte_write_values[1]);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104), observation.pc);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x182), observation.address_registers[5]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x222), observation.address_registers[7]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x12345600), observation.data_registers[3]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2714), observation.sr);
    tearDown();
}

static void move_byte_data_register_to_postincrement_neighbors_stay_unsupported(void) {
    static const struct {
        uint8_t program[2];
        const char *name;
    } neighbors[] = {
        {{0x1b, 0x03}, "MOVE.B D3,-(A5)"},
        {{0x1a, 0xd3}, "MOVE.B (A3),(A5)+"},
    };
    for (size_t index = 0u; index < sizeof(neighbors) / sizeof(neighbors[0]); ++index) {
        setUp();
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(neighbors[index].program, 2u));
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(32));
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason,
                                  neighbors[index].name);
        TEST_ASSERT_EQUAL_UINT(0u, (unsigned)memory.write_attempts);
        TEST_ASSERT_EQUAL_UINT(0u, (unsigned)memory.byte_reads);
        tearDown();
    }
}

/* Unobserved neighbors of MOVE.L Dn,(An)+ stay unsupported with no side
 * effect: MOVE.L An,(An); MOVE.W Dn,-(An); MOVE.L An,(An)+;
 * MOVE.L (An),(An)+. MOVE.L Dn,-(An) is separately admitted below. */
static void move_long_data_register_to_postincrement_neighbors_stay_unsupported(void) {
    static const uint16_t opcodes[] = {0x288bu, 0x3103u, 0x28cbu, 0x28d3u};
    for (size_t index = 0u; index < sizeof(opcodes) / sizeof(opcodes[0]); ++index) {
        setUp();
        create_cpu();
        uint8_t program[2];
        size_t length = 0u;
        emit_word(program, &length, opcodes[index]);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, length));
        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(32));
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason, "neighbor");
        TEST_ASSERT_EQUAL_HEX16(opcodes[index], result.instruction_register);
        TEST_ASSERT_EQUAL_UINT(0u, (unsigned)memory.write_attempts);
        TEST_ASSERT_EQUAL_UINT(0u, (unsigned)memory.byte_reads);
        owned_cpu_state after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &after));
        TEST_ASSERT_EQUAL_HEX32(before.pc, after.pc);
        for (unsigned reg = 0u; reg < 8u; ++reg) {
            TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg], after.address_registers[reg]);
        }
        tearDown();
    }
}

/* MOVE.L Dn,-(An): two ordered word writes to An-4 and An-2, then the
 * address register reflects the decremented address. The longword value sets
 * N/Z, clears V/C, and preserves X. */
static void move_long_data_register_to_predecrement_covers_all_register_pairs(void) {
    static const uint32_t data_values[8] = {
        UINT32_C(0x80000000), UINT32_C(0x00000000), UINT32_C(0x00000001),
        UINT32_C(0xffffffff), UINT32_C(0x12345678), UINT32_C(0x7fffffff),
        UINT32_C(0xf0f0f0f0), UINT32_C(0x5555aaaa)};
    for (unsigned destination_base = 0u; destination_base < 8u;
         destination_base += 2u) {
        memset(&memory, 0, sizeof(memory));
        uint8_t program[32];
        size_t length = 0u;
        for (unsigned destination = destination_base;
             destination < destination_base + 2u; ++destination) {
            for (unsigned source = 0u; source < 8u; ++source) {
                const uint16_t opcode = (uint16_t)(UINT16_C(0x2100) |
                    (uint16_t)(destination << 9) | (uint16_t)source);
                emit_word(program, &length, opcode);
            }
        }
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, length));
        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_capture_state(cpu, &before));
        uint32_t expected_addresses[8];
        for (unsigned reg = 0u; reg < 8u; ++reg) {
            expected_addresses[reg] = UINT32_C(0x700) +
                                      (uint32_t)(reg * 0x100u);
            before.address_registers[reg] = expected_addresses[reg];
            before.data_registers[reg] = data_values[reg];
        }
        before.sr = UINT16_C(0x271f);
        before.ssp = before.address_registers[7];
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_restore_state(cpu, &before));

        size_t instruction = 0u;
        for (unsigned destination = destination_base;
             destination < destination_base + 2u; ++destination) {
            for (unsigned source = 0u; source < 8u; ++source, ++instruction) {
            const uint32_t value = data_values[source];
            expected_addresses[destination] -= UINT32_C(4);
            const size_t reads_before = memory.reads;
            const size_t writes_before = memory.write_attempts;
            const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(12));
            TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
            TEST_ASSERT_EQUAL_UINT64(12u, result.elapsed_cycles);
            TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
            TEST_ASSERT_EQUAL_UINT(1u, memory.reads - reads_before);
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100) +
                                    (uint32_t)(instruction * 2u),
                                    memory.read_addresses[reads_before]);
            TEST_ASSERT_EQUAL_UINT(2u, memory.write_attempts - writes_before);
            TEST_ASSERT_EQUAL_HEX32(expected_addresses[destination],
                                    memory.write_addresses[writes_before]);
            TEST_ASSERT_EQUAL_HEX16((uint16_t)(value >> 16),
                                    memory.write_values[writes_before]);
            TEST_ASSERT_EQUAL_HEX32(expected_addresses[destination] + 2u,
                                    memory.write_addresses[writes_before + 1u]);
            TEST_ASSERT_EQUAL_HEX16((uint16_t)value,
                                    memory.write_values[writes_before + 1u]);

            owned_cpu_state after;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &after));
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102) +
                                    (uint32_t)(instruction * 2u), after.pc);
            uint16_t expected_sr = UINT16_C(0x2710);
            if (value == 0u) expected_sr |= UINT16_C(0x0004);
            if ((value & UINT32_C(0x80000000)) != 0u)
                expected_sr |= UINT16_C(0x0008);
            TEST_ASSERT_EQUAL_HEX16(expected_sr, after.sr);
            for (unsigned reg = 0u; reg < 8u; ++reg) {
                TEST_ASSERT_EQUAL_HEX32(data_values[reg], after.data_registers[reg]);
                TEST_ASSERT_EQUAL_HEX32(expected_addresses[reg],
                                        after.address_registers[reg]);
            }
            TEST_ASSERT_EQUAL_HEX32(expected_addresses[7], after.ssp);
            }
        }
        TEST_ASSERT_EQUAL_UINT(16u, instruction);
        TEST_ASSERT_EQUAL_UINT(32u, memory.write_attempts);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

static void move_long_data_register_to_predecrement_odd_address_enters_address_error(void) {
    create_cpu();
    const uint8_t program[] = {0x21u, 0x00u}; /* MOVE.L D0,-(A0) */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      reset_with_program(program, sizeof(program)));
    set_vector(12u, UINT32_C(0x140));
    owned_cpu_state before;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      owned_cpu_capture_state(cpu, &before));
    before.address_registers[0] = UINT32_C(0x201);
    before.data_registers[0] = UINT32_C(0x12345678);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      owned_cpu_restore_state(cpu, &before));

    const size_t writes_before = memory.write_attempts;
    const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(50));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(50u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(0u, result.instructions);
    owned_cpu_observation after;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
    TEST_ASSERT_EQUAL_UINT8(3u, after.last_exception_vector);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x140), after.pc);
    for (size_t write = writes_before; write < memory.write_attempts; ++write) {
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x1fd), memory.write_addresses[write]);
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x1ff), memory.write_addresses[write]);
    }
    tearDown();
}

static void move_long_immediate_to_absolute_long_uses_28_cycles(void) {
    create_cpu();
    const uint8_t program[] = {
        0x23u, 0xfcu, 0x89u, 0xabu, 0xcdu, 0xefu,
        0x00u, 0x00u, 0x01u, 0x80u};
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(28));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(28u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(2u, memory.write_attempts);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x180), memory.write_addresses[0]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x89ab), memory.write_values[0]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x182), memory.write_addresses[1]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0xcdef), memory.write_values[1]);

    const uint8_t unsupported_absolute_short[] = {
        0x23u, 0xf8u, 0x01u, 0x80u};
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(
        unsupported_absolute_short, sizeof(unsupported_absolute_short)));
    result = owned_cpu_run(cpu, UINT64_C(28));
    TEST_ASSERT_EQUAL(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason);
}

static void subq_byte_displacement_address_updates_one_byte_in_16_cycles(void) {
    create_cpu();
    const uint8_t program[] = {
        0x53, 0x28, 0, 4, /* SUBQ.B #1,(d16,A0) */
        0x53, 0x08}; /* SUBQ.B #1,(A0) remains unsupported. */
    memory.rom[0x184] = 0x80u;
    memory.rom[0x185] = 0x42u;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.address_registers[0] = UINT32_C(0x180);
    state.sr = UINT16_C(0x2710);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(16));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(16u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(1u, memory.byte_reads);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x184), memory.byte_read_addresses[0]);
    TEST_ASSERT_EQUAL_UINT(1u, memory.write_attempts);
    TEST_ASSERT_EQUAL_HEX8(0x7fu, memory.byte_write_values[0]);
    TEST_ASSERT_EQUAL_HEX8(0x42u, memory.rom[0x185]);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2702), observation.sr);
    result = owned_cpu_run(cpu, UINT64_C(16));
    TEST_ASSERT_EQUAL(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason);
}

static void move_long_immediate_to_displacement_memory_uses_24_cycles(void) {
    create_cpu();
    const uint8_t program[] = {
        0x21u, 0x7cu, 0x89u, 0xabu, 0xcdu, 0xefu, 0x00u, 0x04u};
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.address_registers[0] = UINT32_C(0x120);
    state.sr = UINT16_C(0x271f);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(24));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(24u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(2u, memory.write_attempts);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x124), memory.write_addresses[0]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x89ab), memory.write_values[0]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x126), memory.write_addresses[1]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0xcdef), memory.write_values[1]);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2718), observation.sr);

    const uint8_t unsupported_control[] = {0x20u, 0x90u};
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(
        unsupported_control, sizeof(unsupported_control)));
    result = owned_cpu_run(cpu, UINT64_C(24));
    TEST_ASSERT_EQUAL(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason);
}

static void move_word_data_register_to_displacement_memory_uses_12_cycles(void) {
    create_cpu();
    const uint8_t program[] = {
        0x31u, 0x40u, 0x00u, 0x04u}; /* MOVE.W D0,4(A0) */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.address_registers[0] = UINT32_C(0x120);
    state.data_registers[0] = UINT32_C(0x1234abcd);
    state.sr = UINT16_C(0x2710);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(12));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(12u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(1u, memory.write_attempts);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x124), memory.write_addresses[0]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0xabcd), memory.write_values[0]);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2718), observation.sr);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1234abcd), observation.data_registers[0]);

    const uint8_t unsupported_absolute_short[] = {
        0x31u, 0xc0u}; /* MOVE.W D0,(xxx).W remains unsupported. */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(
        unsupported_absolute_short, sizeof(unsupported_absolute_short)));
    result = owned_cpu_run(cpu, UINT64_C(12));
    TEST_ASSERT_EQUAL(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason);
}

/* Guest-observed (05-02 task 2): MOVE.W Dn,(d8,An,Xn). The selected destination
 * uses only the MC68000 brief extension; all index classes/sizes and signed
 * displacements are covered. UM Rev. 9.1 Table 8-2, p. 8-2: 14(2/1). */
static void move_word_data_register_to_indexed_memory_covers_registers_and_index_forms(void) {
    static const uint32_t data_values[8] = {
        UINT32_C(0x12340000), UINT32_C(0x98760001), UINT32_C(0xaaaa7fff),
        UINT32_C(0x55558000), UINT32_C(0x0000ffff), UINT32_C(0x11110000),
        UINT32_C(0x22220002), UINT32_C(0x3333fffe)};
    static const uint32_t index_values[8] = {
        UINT32_C(0x00000002), UINT32_C(0xfffffffc), UINT32_C(0x00010003),
        UINT32_C(0xffff0005), UINT32_C(0x7fff0000), UINT32_C(0x80000004),
        UINT32_C(0x12340007), UINT32_C(0xfffffff9)};
    static const int8_t displacements[4] = {-128, -1, 0, 127};

    for (unsigned base_reg = 0u; base_reg < 8u; ++base_reg) {
        for (unsigned source_reg = 0u; source_reg < 8u; ++source_reg) {
            for (unsigned index_variant = 0u; index_variant < 4u;
                 ++index_variant) {
                const unsigned case_index = base_reg * 32u +
                    source_reg * 4u + index_variant;
                const unsigned index_reg = (source_reg + 1u) & 7u;
                const int index_is_address = (index_variant & 1u) != 0u;
                const int index_is_long = (index_variant & 2u) != 0u;
                const int aliased_address_index = index_is_address != 0 &&
                                                   index_reg == base_reg;
                const int8_t displacement = aliased_address_index != 0
                    ? 0 : displacements[case_index & 3u];
                const uint32_t target = UINT32_C(0x140) +
                    (case_index % 64u) * 2u;
                const uint16_t opcode = (uint16_t)(UINT16_C(0x3180) |
                    (base_reg << 9) | source_reg);
                const uint16_t extension = (uint16_t)(
                    (index_is_address != 0 ? UINT16_C(0x8000) : 0u) |
                    (index_reg << 12) |
                    (index_is_long != 0 ? UINT16_C(0x0800) : 0u) |
                    (uint8_t)displacement);
                const uint8_t program[] = {
                    (uint8_t)(opcode >> 8), (uint8_t)opcode,
                    (uint8_t)(extension >> 8), (uint8_t)extension};
                memset(&memory, 0, sizeof(memory));
                create_cpu();
                TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                  reset_with_program(program, sizeof(program)));
                owned_cpu_state before;
                TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                  owned_cpu_capture_state(cpu, &before));
                for (unsigned reg = 0u; reg < 8u; ++reg) {
                    before.data_registers[reg] = UINT32_C(0xa5a50000) | reg;
                    before.address_registers[reg] =
                        UINT32_C(0x0100) + reg * 2u;
                }
                before.data_registers[source_reg] = data_values[case_index & 7u];
                uint32_t index_full = 0u;
                if (index_is_address != 0) {
                    index_full = index_values[index_reg];
                    if (index_reg == base_reg) {
                        /* Aliased An is both terms in EA = An + d8 + Xn. */
                        before.address_registers[base_reg] = target / 2u;
                        index_full = before.address_registers[base_reg];
                    } else {
                        before.address_registers[index_reg] = index_full;
                    }
                } else {
                    index_full = before.data_registers[index_reg];
                    if (index_reg != source_reg)
                        before.data_registers[index_reg] =
                            index_values[index_reg];
                    index_full = before.data_registers[index_reg];
                }
                const uint32_t effective_index = index_is_long != 0
                    ? index_full
                    : expected_sign_extend_word((uint16_t)index_full);
                if (aliased_address_index == 0) {
                    before.address_registers[base_reg] = target -
                        (uint32_t)(int32_t)displacement - effective_index;
                }
                before.sr = UINT16_C(0x271f);
                before.ssp = before.address_registers[7];
                TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                  owned_cpu_restore_state(cpu, &before));

                const size_t reads_before = memory.reads;
                const size_t writes_before = memory.write_attempts;
                owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(14));
                TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
                TEST_ASSERT_EQUAL_UINT64(14u, result.elapsed_cycles);
                TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
                TEST_ASSERT_EQUAL_UINT(2u, memory.reads - reads_before);
                TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100),
                                        memory.read_addresses[reads_before]);
                TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102),
                                        memory.read_addresses[reads_before + 1u]);
                TEST_ASSERT_EQUAL_UINT(1u, memory.write_attempts - writes_before);
                TEST_ASSERT_EQUAL_HEX32(target,
                                        memory.write_addresses[writes_before]);
                const uint16_t value = (uint16_t)before.data_registers[source_reg];
                TEST_ASSERT_EQUAL_HEX16(value,
                                        memory.write_values[writes_before]);
                owned_cpu_observation after;
                TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
                uint16_t expected_sr = (uint16_t)(before.sr &
                    (uint16_t)~UINT16_C(0x000f));
                if ((value & UINT16_C(0x8000)) != 0u)
                    expected_sr = (uint16_t)(expected_sr | UINT16_C(0x0008));
                if (value == 0u)
                    expected_sr = (uint16_t)(expected_sr | UINT16_C(0x0004));
                TEST_ASSERT_EQUAL_HEX16(expected_sr, after.sr);
                for (unsigned reg = 0u; reg < 8u; ++reg) {
                    TEST_ASSERT_EQUAL_HEX32(before.data_registers[reg],
                                            after.data_registers[reg]);
                    TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg],
                                            after.address_registers[reg]);
                }
                owned_cpu_destroy(cpu);
                cpu = NULL;
            }
        }
    }
}

static void move_word_data_register_to_indexed_odd_destination_enters_address_error(void) {
    create_cpu();
    const uint8_t program[] = {0x31u, 0x80u, 0x10u, 0x01u};
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      reset_with_program(program, sizeof(program)));
    set_vector(12u, UINT32_C(0x140));
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.address_registers[0] = UINT32_C(0x1e0);
    state.data_registers[0] = UINT32_C(0x1234abcd);
    state.data_registers[1] = 0u;
    state.ssp = state.address_registers[7];
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    const size_t writes_before = memory.write_attempts;
    const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(50));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    owned_cpu_observation after;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
    TEST_ASSERT_EQUAL_UINT8(3u, after.last_exception_vector);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x140), after.pc);
    for (size_t i = writes_before; i < memory.write_attempts && i < MAX_WRITES; ++i)
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x1e1), memory.write_addresses[i]);
}

static void move_word_data_register_to_indexed_neighbors_stay_unsupported(void) {
    static const struct { uint8_t program[4]; const char *name; } neighbors[] = {
        {{0x31u, 0x88u, 0u, 0u}, "MOVE.W An,(d8,An,Xn)"},
        {{0x37u, 0xc0u, 0u, 0u}, "MOVE.W D0,(d8,PC,Xn)"},
        {{0x31u, 0x80u, 0x01u, 0x00u}, "MOVE.W reserved brief extension"},
        {{0x21u, 0x80u, 0x01u, 0x00u}, "MOVE.L reserved brief extension"},
    };
    for (size_t i = 0u; i < sizeof(neighbors) / sizeof(neighbors[0]); ++i) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          reset_with_program(neighbors[i].program,
                                             sizeof(neighbors[i].program)));
        const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(40));
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason,
                                 neighbors[i].name);
        TEST_ASSERT_EQUAL_UINT64(0u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(0u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

static void move_word_data_register_to_address_indirect_uses_8_cycles(void) {
    create_cpu();
    const uint8_t program[] = {0x30u, 0x80u}; /* MOVE.W D0,(A0) */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.address_registers[0] = UINT32_C(0x120);
    state.data_registers[0] = UINT32_C(0x1234abcd);
    state.sr = UINT16_C(0x2710);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(8));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(8u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(1u, memory.write_attempts);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x120), memory.write_addresses[0]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0xabcd), memory.write_values[0]);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1234abcd), observation.data_registers[0]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2718), observation.sr);

    set_vector(12u, UINT32_C(0x140));
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.address_registers[0] = UINT32_C(0x121);
    state.data_registers[0] = UINT32_C(0x5678);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    result = owned_cpu_run(cpu, UINT64_C(50));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(50u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_UINT8(3u, observation.last_exception_vector);
    for (size_t index = 0u; index < memory.write_attempts && index < MAX_WRITES; ++index)
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x121), memory.write_addresses[index]);

    const uint8_t unsupported_absolute_short[] = {0x31u, 0xc0u};
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(
        unsupported_absolute_short, sizeof(unsupported_absolute_short)));
    result = owned_cpu_run(cpu, UINT64_C(8));
    TEST_ASSERT_EQUAL(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason);
}

static void move_byte_immediate_to_absolute_long_writes_byte_in_20_cycles(void) {
    create_cpu();
    const uint8_t program[] = {
        0x13u, 0xfcu, 0x00u, 0x80u, 0x00u, 0x00u, 0x01u, 0x21u};
    memory.rom[0x120u] = 0xaau;
    memory.rom[0x121u] = 0xbbu;
    memory.rom[0x122u] = 0xccu;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(20));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(20u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(1u, memory.write_attempts);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x121), memory.byte_write_addresses[0]);
    TEST_ASSERT_EQUAL_HEX8(0x80u, memory.byte_write_values[0]);
    TEST_ASSERT_EQUAL_HEX8(0xaau, memory.rom[0x120u]);
    TEST_ASSERT_EQUAL_HEX8(0x80u, memory.rom[0x121u]);
    TEST_ASSERT_EQUAL_HEX8(0xccu, memory.rom[0x122u]);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x108), observation.pc);
    TEST_ASSERT((observation.sr & UINT16_C(0x0008)) != 0u);
    TEST_ASSERT((observation.sr & UINT16_C(0x0004)) == 0u);
}

static void current_instruction_pc_is_visible_to_write_callbacks_without_state_change(void) {
    create_cpu();
    /* Two MOVE.B #imm,(xxx).L instructions at 0x100 and 0x108. */
    const uint8_t program[] = {
        0x13u, 0xfcu, 0x00u, 0x80u, 0x00u, 0x00u, 0x01u, 0x21u,
        0x13u, 0xfcu, 0x00u, 0x81u, 0x00u, 0x00u, 0x01u, 0x22u};
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100), owned_cpu_current_instruction_pc(cpu));
    TEST_ASSERT_EQUAL_HEX32(0u, owned_cpu_current_instruction_pc(NULL));
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(40));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(2u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(2u, memory.write_attempts);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x121), memory.byte_write_addresses[0]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x122), memory.byte_write_addresses[1]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100), memory.write_callback_pcs[0]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x108), memory.write_callback_pcs[1]);
    /* Outside a run it reports the last started instruction. */
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x108), owned_cpu_current_instruction_pc(cpu));
    owned_cpu_observation before;
    owned_cpu_observation after;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &before));
    (void)owned_cpu_current_instruction_pc(cpu);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
    TEST_ASSERT_EQUAL_MEMORY(&before, &after, sizeof(before));
}

static void lea_absolute_long_loads_address_register_in_12_cycles(void) {
    create_cpu();
    const uint8_t program[] = {
        0x41u, 0xf9u, 0x00u, 0x00u, 0x01u, 0x24u};
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(12));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(12u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x124), observation.address_registers[0]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x106), observation.pc);
    TEST_ASSERT_EQUAL_HEX16(0u, (uint16_t)(observation.sr & UINT16_C(0x000f)));
}

static void move_word_immediate_to_absolute_long_writes_word_in_20_cycles(void) {
    create_cpu();
    const uint8_t program[] = {
        0x33u, 0xfcu, 0x12u, 0x34u, 0x00u, 0x00u, 0x01u, 0x22u};
    memory.rom[0x122u] = 0xaau;
    memory.rom[0x123u] = 0xbbu;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(20));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(20u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(1u, memory.write_attempts);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x122), memory.write_addresses[0]);
    TEST_ASSERT_EQUAL_HEX16(0x1234u, memory.write_values[0]);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x108), observation.pc);
    TEST_ASSERT_EQUAL_HEX16(0u, (uint16_t)(observation.sr & UINT16_C(0x000f)));
}

static void move_byte_data_register_to_absolute_long_writes_one_byte(void) {
    create_cpu();
    const uint8_t program[] = {
        0x70u, 0x7fu,             /* MOVEQ #127,D0 */
        0x52u, 0x80u,             /* ADDQ.L #1,D0: sets X, result $80 */
        0x13u, 0xc0u, 0x00u, 0x00u, 0x01u, 0x21u}; /* MOVE.B D0,$121 */
    memory.rom[0x120u] = 0xaau;
    memory.rom[0x121u] = 0xbbu;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    /* MC68000 UM Rev. 9.1 Table 8-5 MOVEQ 4(1/0), ADDQ.L Dn 8(1/0); Table 8-2
     * (p. 8-2) MOVE.B Dn,(xxx).L 16(3/1): 28 clocks, 5 reads, 1 write. */
    const size_t reads_before = memory.reads;
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(28));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(28u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(3u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(5u, memory.reads - reads_before);
    TEST_ASSERT_EQUAL_UINT(1u, memory.write_attempts);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x121), memory.byte_write_addresses[0]);
    TEST_ASSERT_EQUAL_HEX8(0x80u, memory.byte_write_values[0]);
    TEST_ASSERT_EQUAL_HEX8(0xaau, memory.rom[0x120u]);
    TEST_ASSERT_EQUAL_HEX8(0x80u, memory.rom[0x121u]);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x00000080), observation.data_registers[0]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x10a), observation.pc);
    TEST_ASSERT((observation.sr & UINT16_C(0x0008)) != 0u);
    TEST_ASSERT((observation.sr & UINT16_C(0x0004)) == 0u);
    TEST_ASSERT((observation.sr & UINT16_C(0x0010)) == 0u);
}

static owned_cpu_status reset_with_program(const uint8_t *program, size_t length) {
    if (program == NULL || length > ROM_SIZE - 0x100u) {
        return OWNED_CPU_INVALID_ARGUMENT;
    }
    memcpy(memory.rom + 0x100u, program, length);
    owned_cpu_status status = owned_cpu_reset(cpu);
    if (status != OWNED_CPU_OK) return status;
    owned_cpu_run_result reset_event = owned_cpu_run(cpu, UINT64_C(1));
    if (reset_event.reason != OWNED_CPU_BUDGET || reset_event.elapsed_cycles != 40u ||
        reset_event.instructions != 0u) {
        return OWNED_CPU_HOST_FAULT;
    }
    return OWNED_CPU_OK;
}

static void emit_word(uint8_t *program, size_t *length, uint16_t word) {
    program[*length] = (uint8_t)(word >> 8);
    program[*length + 1u] = (uint8_t)word;
    *length += 2u;
}

static void reset_host_fault_stays_terminal_until_reset(void) {
    create_cpu();
    memory.fail_read_on = 1u;
    TEST_ASSERT_EQUAL(OWNED_CPU_HOST_FAULT, owned_cpu_reset(cpu));

    size_t reads_after_fault = memory.reads;
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(4));
    TEST_ASSERT_EQUAL(OWNED_CPU_HOST_FAULT, result.reason);
    TEST_ASSERT_EQUAL_UINT(reads_after_fault, memory.reads);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_HOST_FAULT, owned_cpu_observe(cpu, &observation));

    memory.fail_read_on = 0u;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_reset(cpu));
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(0x100u, observation.pc);
}

static void cycle_budgets_and_opcode_errors_are_explicit(void) {
    create_cpu();
    const uint8_t program[] = {0xff, 0xff}; /* Reserved encoding remains unsupported. */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_run_result result = owned_cpu_run(cpu, OWNED_CPU_MAX_CYCLE_BUDGET + UINT64_C(1));
    TEST_ASSERT_EQUAL(OWNED_CPU_INVALID_ARGUMENT, result.reason);
    result = owned_cpu_run(cpu, UINT64_C(4));
    TEST_ASSERT_EQUAL(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason);
    TEST_ASSERT_EQUAL_HEX32(0x100u, result.pc);
    TEST_ASSERT_EQUAL_HEX32(0x100u, result.fault_pc);
    TEST_ASSERT_EQUAL_HEX16(0xffffu, result.instruction_register);
    TEST_ASSERT_EQUAL_UINT64(0u, result.instructions);
    TEST_ASSERT_EQUAL_UINT64(0u, result.elapsed_cycles);
}

static void sub_instruction_budget_makes_bounded_progress_and_reports_overshoot(void) {
    create_cpu();
    const uint8_t program[] = {0x70, 0x01, 0x72, 0x02};
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(1));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(1u, result.requested_cycles);
    TEST_ASSERT_EQUAL_UINT64(4u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(3u, result.overshoot_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL_HEX32(0x102u, result.pc);
}

static void moveq_selects_all_registers_and_sign_extends(void) {
    create_cpu();
    const uint8_t program[] = {
        0x70, 0x01, 0x72, 0x02, 0x74, 0x03, 0x76, 0x04,
        0x78, 0x05, 0x7a, 0x06, 0x7c, 0x07, 0x7e, 0x08,
    };
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(32));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(8u, result.instructions);
    TEST_ASSERT_EQUAL_UINT64(32u, result.elapsed_cycles);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    for (unsigned reg = 0u; reg < 8u; ++reg) {
        TEST_ASSERT_EQUAL_UINT32(reg + 1u, observation.data_registers[reg]);
    }

    const uint8_t signed_program[] = {0x70, 0x80, 0x72, 0x00};
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(signed_program, sizeof(signed_program)));
    result = owned_cpu_run(cpu, UINT64_C(4));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0xffffff80), observation.data_registers[0]);
    TEST_ASSERT_BITS_HIGH(0x0008u, observation.sr);
    TEST_ASSERT_BITS_LOW(0x0007u, observation.sr);
    result = owned_cpu_run(cpu, UINT64_C(4));
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(0u, observation.data_registers[1]);
    TEST_ASSERT_BITS_HIGH(0x0004u, observation.sr);
    TEST_ASSERT_BITS_LOW(0x000au, observation.sr);
}

static void addq_long_uses_eight_for_zero_and_sets_extend_flags(void) {
    create_cpu();
    const uint8_t program[] = {
        0x70, 0xff, /* MOVEQ #-1,D0 */
        0x52, 0x80, /* ADDQ.L #1,D0 */
        0x72, 0x00, /* MOVEQ #0,D1 preserves X and clears C/V */
        0x50, 0x82, /* ADDQ.L #8,D2: encoded quick value zero */
    };
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(12));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(12u, result.elapsed_cycles);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(0u, observation.data_registers[0]);
    TEST_ASSERT_BITS_HIGH(0x0015u, observation.sr);
    TEST_ASSERT_BITS_LOW(0x000au, observation.sr);

    result = owned_cpu_run(cpu, UINT64_C(4));
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(0u, observation.data_registers[1]);
    TEST_ASSERT_BITS_HIGH(0x0014u, observation.sr);
    TEST_ASSERT_BITS_LOW(0x0003u, observation.sr);

    result = owned_cpu_run(cpu, UINT64_C(8));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(8u, observation.data_registers[2]);
    TEST_ASSERT_BITS_LOW(0x001fu, observation.sr);
}

/* CMP.B (xxx).L,Dn (guest demanded, plan 05-25 rerun 21). PRM CMP,
 * pp. 4-75 to 4-76; UM Rev. 9.1 Table 8-4 p. 8-4 4(1/0)+ and
 * Table 8-1 p. 8-2 absolute-long byte 12(3/0) = 16(4/0).
 * Bus tally: opcode and two extension-word reads, one byte read, no writes. */
static void cmp_byte_absolute_long_preserves_operands_and_sets_flags_in_16_cycles(void) {
    static const struct { uint8_t destination, source; uint16_t flags; } cases[] = {
        {0x44u, 0x44u, 0x0004u}, {0x00u, 0x01u, 0x0009u},
        {0x80u, 0x01u, 0x0002u}, {0x7fu, 0xffu, 0x000bu},
        {0x03u, 0x01u, 0x0000u},
    };
    for (unsigned reg = 0u; reg < 8u; ++reg) {
        for (unsigned x = 0u; x < 2u; ++x) {
            for (size_t c = 0u; c < sizeof(cases) / sizeof(cases[0]); ++c) {
                memset(&memory, 0, sizeof(memory));
                create_cpu();
                uint8_t program[6];
                size_t length = 0u;
                emit_word(program, &length, (uint16_t)(0xb039u | (reg << 9)));
                emit_word(program, &length, 0u);
                emit_word(program, &length, 0x01e1u); /* odd byte address is valid */
                TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, length));
                memory.rom[0x1e1u] = cases[c].source;
                owned_cpu_state before;
                TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
                for (unsigned i = 0u; i < 8u; ++i)
                    before.data_registers[i] = UINT32_C(0xaabbcc00) | i;
                before.data_registers[reg] = UINT32_C(0xaabbcc00) | cases[c].destination;
                before.sr = (uint16_t)(0x270fu | (x << 4));
                TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));
                const size_t reads = memory.reads;
                owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(16));
                TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
                TEST_ASSERT_EQUAL_UINT64(16u, result.elapsed_cycles);
                TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
                TEST_ASSERT_EQUAL_UINT(3u, memory.reads - reads);
                TEST_ASSERT_EQUAL_UINT(1u, memory.byte_reads);
                TEST_ASSERT_EQUAL_HEX32(0x1e1u, memory.byte_read_addresses[0]);
                TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
                TEST_ASSERT_EQUAL_HEX8(cases[c].source, memory.rom[0x1e1u]);
                owned_cpu_observation observation;
                TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
                TEST_ASSERT_EQUAL_HEX32(0x106u, observation.pc);
                TEST_ASSERT_EQUAL_HEX16((uint16_t)(0x2700u | (x << 4) | cases[c].flags), observation.sr);
                for (unsigned i = 0u; i < 8u; ++i) {
                    TEST_ASSERT_EQUAL_HEX32(before.data_registers[i], observation.data_registers[i]);
                    TEST_ASSERT_EQUAL_HEX32(before.address_registers[i], observation.address_registers[i]);
                }
                owned_cpu_destroy(cpu);
                cpu = NULL;
            }
        }
    }
}

/* CMP.B (An),Dn (05-27 rerun 38). PRM CMP pp. 4-75 to 4-76: byte
 * subtraction sets N/Z/V/C; X and both operands remain unchanged. UM Rev. 9.1
 * Table 8-4 p. 8-4 gives 4(1/0)+ and Table 8-1 p. 8-2 gives (An) byte
 * 4(1/0), total 8(2/0). No-prefetch bus tally: opcode word + source byte,
 * no writes. Byte access permits the odd source address used below. */
static void cmp_byte_address_indirect_to_data_register_compares_in_8_cycles(void) {
    static const struct { uint8_t destination, source; uint16_t flags; } cases[] = {
        {0x44u, 0x44u, 0x0004u}, {0x00u, 0x01u, 0x0009u},
        {0x80u, 0x01u, 0x0002u}, {0x7fu, 0xffu, 0x000bu},
        {0x03u, 0x01u, 0x0000u},
    };
    for (unsigned address_reg = 0u; address_reg < 8u; ++address_reg) {
        for (unsigned data_reg = 0u; data_reg < 8u; ++data_reg) {
            for (unsigned x = 0u; x < 2u; ++x) {
                for (size_t c = 0u; c < sizeof(cases) / sizeof(cases[0]); ++c) {
                    memset(&memory, 0, sizeof(memory));
                    create_cpu();
                    const uint32_t source_address = address_reg == 7u ? 0x1e0u : 0x1e1u;
                    uint8_t program[2];
                    size_t length = 0u;
                    emit_word(program, &length,
                              (uint16_t)(0xb010u | (data_reg << 9) | address_reg));
                    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, length));
                    memory.rom[source_address] = cases[c].source;
                    owned_cpu_state before;
                    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
                    for (unsigned i = 0u; i < 8u; ++i) {
                        before.data_registers[i] = UINT32_C(0xaabbcc00) | i;
                        before.address_registers[i] = UINT32_C(0x11223000) | (i * 2u);
                    }
                    before.data_registers[data_reg] =
                        UINT32_C(0xaabbcc00) | cases[c].destination;
                    before.address_registers[address_reg] = source_address;
                    before.sr = (uint16_t)(0x270fu | (x << 4));
                    before.ssp = before.address_registers[7];
                    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));
                    const size_t reads = memory.reads;
                    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(8));
                    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
                    TEST_ASSERT_EQUAL_UINT64(8u, result.elapsed_cycles);
                    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
                    TEST_ASSERT_EQUAL_UINT(1u, memory.reads - reads);
                    TEST_ASSERT_EQUAL_UINT(1u, memory.byte_reads);
                    TEST_ASSERT_EQUAL_HEX32(source_address, memory.byte_read_addresses[0]);
                    TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
                    TEST_ASSERT_EQUAL_HEX8(cases[c].source, memory.rom[source_address]);
                    owned_cpu_observation observation;
                    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
                    TEST_ASSERT_EQUAL_HEX32(0x102u, observation.pc);
                    TEST_ASSERT_EQUAL_HEX16(
                        (uint16_t)(0x2700u | (x << 4) | cases[c].flags), observation.sr);
                    for (unsigned i = 0u; i < 8u; ++i) {
                        TEST_ASSERT_EQUAL_HEX32(before.data_registers[i],
                                                observation.data_registers[i]);
                        TEST_ASSERT_EQUAL_HEX32(before.address_registers[i],
                                                observation.address_registers[i]);
                    }
                    owned_cpu_destroy(cpu);
                    cpu = NULL;
                }
            }
        }
    }
}

/* Guest-observed encoding (05-02): CMP.B (d16,An),Dn. */
static void cmp_byte_displacement_to_data_register_compares_all_register_pairs(void) {
    static const int8_t displacements[4] = {-64, -3, 2, 63};
    static const uint8_t destinations[8] = {
        0x10u, 0x00u, 0x7fu, 0x80u, 0x80u, 0x01u, 0x00u, 0xffu};
    static const uint8_t sources[8] = {
        0x10u, 0x01u, 0xffu, 0x01u, 0x7fu, 0x02u, 0x00u, 0x01u};
    for (unsigned address_reg = 0u; address_reg < 8u; ++address_reg) {
        for (unsigned data_reg = 0u; data_reg < 8u; ++data_reg) {
            const unsigned test_case = address_reg * 8u + data_reg;
            const int8_t displacement = displacements[test_case % 4u];
            const uint8_t destination = destinations[test_case % 8u];
            const uint8_t source = sources[test_case % 8u];
            memset(&memory, 0, sizeof(memory));
            create_cpu();
            uint8_t program[4];
            size_t length = 0u;
            emit_word(program, &length, (uint16_t)(UINT16_C(0xb028) |
                (data_reg << 9) | address_reg));
            emit_word(program, &length, (uint16_t)displacement);
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, length));
            owned_cpu_state before;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
            for (unsigned reg = 0u; reg < 8u; ++reg) {
                before.data_registers[reg] = UINT32_C(0xaabbcc00) | reg;
                before.address_registers[reg] =
                    UINT32_C(0x100) + reg * UINT32_C(2);
            }
            before.data_registers[data_reg] =
                UINT32_C(0x55aa0000) | destination;
            const uint32_t base = UINT32_C(0x180) + address_reg * UINT32_C(2);
            before.address_registers[address_reg] = base;
            before.ssp = before.address_registers[7];
            before.sr = (test_case & 1u) != 0u
                ? UINT16_C(0x271f) : UINT16_C(0x2700);
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));
            const uint32_t source_address = base + (uint32_t)(int32_t)displacement;
            memory.rom[source_address] = source;
            const size_t reads_before = memory.reads;
            const size_t byte_reads_before = memory.byte_reads;
            const size_t writes_before = memory.write_attempts;
            owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(12));
            TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
            TEST_ASSERT_EQUAL_UINT64(12u, result.elapsed_cycles);
            TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
            TEST_ASSERT_EQUAL_UINT(2u, memory.reads - reads_before);
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100),
                                    memory.read_addresses[reads_before]);
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102),
                                    memory.read_addresses[reads_before + 1u]);
            TEST_ASSERT_EQUAL_UINT(1u, memory.byte_reads - byte_reads_before);
            TEST_ASSERT_EQUAL_HEX32(source_address,
                memory.byte_read_addresses[byte_reads_before]);
            TEST_ASSERT_EQUAL_UINT(writes_before, memory.write_attempts);
            owned_cpu_state after;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &after));
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104), after.pc);
            TEST_ASSERT_EQUAL_HEX16(expected_compare_byte_flags(
                before.sr, destination, source), after.sr);
            for (unsigned reg = 0u; reg < 8u; ++reg) {
                TEST_ASSERT_EQUAL_HEX32(before.data_registers[reg],
                                        after.data_registers[reg]);
                TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg],
                                        after.address_registers[reg]);
            }
            owned_cpu_destroy(cpu);
            cpu = NULL;
        }
    }
}

/* Guest-observed (05-02 task 2): CMP.B (d8,An,Xn),Dn. The brief extension
 * selects D/A index, word/long size, and signed d8; byte reads permit odd EAs.
 * PRM §§2.2.7 and 4 CMP; UM Rev. 9.1 Tables 8-1 and 8-4 give 10+4=14 clocks. */
static void cmp_byte_indexed_to_data_register_compares_all_register_variants(void) {
    static const uint8_t destination_bytes[8] = {
        0x00u, 0x01u, 0x7fu, 0x80u, 0xffu, 0x55u, 0xaau, 0x10u};
    static const uint8_t source_bytes[8] = {
        0x00u, 0x02u, 0xffu, 0x01u, 0x00u, 0x55u, 0x80u, 0x20u};
    static const int8_t displacements[8] = {
        0, 2, -2, 126, -126, 4, -4, 0};
    for (unsigned destination_reg = 0u; destination_reg < 8u; ++destination_reg) {
        for (unsigned index_variant = 0u; index_variant < 4u; ++index_variant) {
            const unsigned case_index = destination_reg * 4u + index_variant;
            const unsigned base_reg = (destination_reg + 2u) & 7u;
            const unsigned index_reg = (destination_reg + 1u) & 7u;
            const int index_is_address = (index_variant & 1u) != 0u;
            const int index_is_long = (index_variant & 2u) != 0u;
            const int negative_index = (case_index & 1u) != 0u;
            const uint32_t index_value = negative_index
                ? UINT32_C(0xfffffffe) : UINT32_C(2);
            int8_t displacement = displacements[case_index & 7u];
            const uint32_t target = UINT32_C(0x180) + case_index * 2u +
                (case_index == 23u ? 1u : 0u);
            if (case_index == 23u) displacement = -1;
            const uint32_t index_effective = index_is_long != 0
                ? index_value
                : expected_sign_extend_word((uint16_t)index_value);
            const uint32_t base_value = target -
                (uint32_t)(int32_t)displacement - index_effective;
            const uint16_t opcode = (uint16_t)(UINT16_C(0xb030) |
                (destination_reg << 9) | base_reg);
            const uint16_t extension = (uint16_t)(
                (index_is_address != 0 ? UINT16_C(0x8000) : 0u) |
                (index_reg << 12) |
                (index_is_long != 0 ? UINT16_C(0x0800) : 0u) |
                (uint8_t)displacement);
            const uint8_t program[] = {
                (uint8_t)(opcode >> 8), (uint8_t)opcode,
                (uint8_t)(extension >> 8), (uint8_t)extension};

            memset(&memory, 0, sizeof(memory));
            create_cpu();
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              reset_with_program(program, sizeof(program)));
            owned_cpu_state before;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
            for (unsigned reg = 0u; reg < 8u; ++reg) {
                before.data_registers[reg] = UINT32_C(0xaabbcc00) | reg;
                before.address_registers[reg] = UINT32_C(0x0100) + reg * 2u;
            }
            before.data_registers[destination_reg] =
                UINT32_C(0x12345600) | destination_bytes[destination_reg];
            before.address_registers[base_reg] = base_value;
            if (index_is_address != 0)
                before.address_registers[index_reg] = index_value;
            else
                before.data_registers[index_reg] = index_value;
            before.sr = UINT16_C(0x271f);
            before.ssp = before.address_registers[7];
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));
            memory.rom[target] = source_bytes[destination_reg];

            const size_t reads_before = memory.reads;
            const size_t byte_reads_before = memory.byte_reads;
            const size_t writes_before = memory.write_attempts;
            owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(14));
            TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
            TEST_ASSERT_EQUAL_UINT64(14u, result.elapsed_cycles);
            TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
            TEST_ASSERT_EQUAL_UINT(2u, memory.reads - reads_before);
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100),
                                    memory.read_addresses[reads_before]);
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102),
                                    memory.read_addresses[reads_before + 1u]);
            TEST_ASSERT_EQUAL_UINT(1u, memory.byte_reads - byte_reads_before);
            TEST_ASSERT_EQUAL_HEX32(target,
                                    memory.byte_read_addresses[byte_reads_before]);
            TEST_ASSERT_EQUAL_UINT(writes_before, memory.write_attempts);
            owned_cpu_observation after;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
            TEST_ASSERT_EQUAL_HEX16(expected_compare_byte_flags(
                before.sr, destination_bytes[destination_reg],
                source_bytes[destination_reg]), after.sr);
            for (unsigned reg = 0u; reg < 8u; ++reg) {
                TEST_ASSERT_EQUAL_HEX32(before.data_registers[reg],
                                        after.data_registers[reg]);
                TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg],
                                        after.address_registers[reg]);
            }
            owned_cpu_destroy(cpu);
            cpu = NULL;
        }
    }
}

static void cmp_byte_displacement_neighbors_stay_unsupported(void) {
    static const uint8_t neighbors[][4] = {
        {0xb0u, 0x68u, 0x00u, 0x00u}, /* CMP.W (d16,A0),D0 */
        {0xb0u, 0xa8u, 0x00u, 0x00u}, /* CMP.L (d16,A0),D0 */
        {0xb0u, 0x3au, 0x00u, 0x00u}, /* CMP.B (d16,PC),D0 */
    };
    for (size_t index = 0u;
         index < sizeof(neighbors) / sizeof(neighbors[0]); ++index)
        assert_unobserved_encoding_has_no_side_effect(neighbors[index], 4u);
}

/* Guest-observed encoding (05-02): CMP.B Dn,Dn. */
static void cmp_byte_data_register_to_data_register_compares_all_pairs_in_4_cycles(void) {
    static const uint8_t values[8] = {
        0x00u, 0x01u, 0x7fu, 0x80u, 0xffu, 0xfeu, 0x55u, 0xaau};
    uint8_t program[128];
    size_t length = 0u;
    for (unsigned destination = 0u; destination < 8u; ++destination) {
        for (unsigned source = 0u; source < 8u; ++source) {
            const uint16_t opcode = (uint16_t)(UINT16_C(0xb000) |
                                               (destination << 9) | source);
            emit_word(program, &length, opcode);
        }
    }
    create_cpu();
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, length));
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    for (unsigned reg = 0u; reg < 8u; ++reg)
        state.data_registers[reg] = UINT32_C(0xaabbcc00) | values[reg];
    state.sr = UINT16_C(0x271f); /* all arithmetic flags set; preserve X */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));

    owned_cpu_observation observation;
    size_t instruction = 0u;
    for (unsigned destination_register = 0u; destination_register < 8u;
         ++destination_register) {
        for (unsigned source_register = 0u; source_register < 8u;
             ++source_register, ++instruction) {
            const uint8_t destination = values[destination_register];
            const uint8_t source = values[source_register];
            const uint8_t difference = (uint8_t)(destination - source);
            uint16_t expected_flags = UINT16_C(0x2710); /* X preserved */
            if (difference == 0u) expected_flags |= UINT16_C(0x0004);
            if ((difference & UINT8_C(0x80)) != 0u)
                expected_flags |= UINT16_C(0x0008);
            if (((destination ^ source) & (destination ^ difference) &
                 UINT8_C(0x80)) != 0u)
                expected_flags |= UINT16_C(0x0002);
            if (destination < source) expected_flags |= UINT16_C(0x0001);

            const size_t reads_before = memory.reads;
            owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(4));
            TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
            TEST_ASSERT_EQUAL_UINT64(4u, result.elapsed_cycles);
            TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
            TEST_ASSERT_EQUAL_UINT(1u, memory.reads - reads_before);
            TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
            TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_observe(cpu, &observation));
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102) +
                                        (uint32_t)(instruction * 2u),
                                    observation.pc);
            TEST_ASSERT_EQUAL_HEX16(expected_flags, observation.sr);
            for (unsigned reg = 0u; reg < 8u; ++reg)
                TEST_ASSERT_EQUAL_HEX32(UINT32_C(0xaabbcc00) | values[reg],
                                        observation.data_registers[reg]);
        }
    }
}

static void cmp_byte_data_register_neighbors_stay_unsupported(void) {
    static const struct { uint8_t program[2]; const char *name; } neighbors[] = {
        {{0xb0u, 0x80u}, "CMP.L D0,D0"},
        {{0xb1u, 0x80u}, "EOR.L D0,D0"},
    };
    for (size_t index = 0u; index < sizeof(neighbors) / sizeof(neighbors[0]);
         ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          reset_with_program(neighbors[index].program, 2u));
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(8));
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason,
                                  neighbors[index].name);
        TEST_ASSERT_EQUAL_UINT64(0u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(0u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* Guest-observed ADDA.L Dm,An. The full long source is added to all 32 bits
 * of An, condition codes stay unchanged, and only the instruction word is
 * fetched. PRM section 4 ADDA, pp. 4-7 to 4-8; UM Rev. 9.1 Table 8-4 (printed
 * p. 8-4) gives 6+EA clocks, with the register-direct base raised to 8. */
static void adda_long_data_register_to_address_register_covers_all_pairs_in_8_cycles(void) {
    static const uint32_t data_values[8] = {
        UINT32_C(0x00000001), UINT32_C(0x00000005), UINT32_C(0x80000000),
        UINT32_C(0x7fffffff), UINT32_C(0xffffffff), UINT32_C(0x01020304),
        UINT32_C(0x80000001), UINT32_C(0x22222222)};
    static const uint32_t address_values[8] = {
        UINT32_C(0x7fffffff), UINT32_C(0xfffffffe), UINT32_C(0x80000000),
        UINT32_C(0x12345678), UINT32_C(0x01020304), UINT32_C(0x00000000),
        UINT32_C(0xfffffff0), UINT32_C(0x00002000)};
    uint8_t program[128];
    size_t length = 0u;
    for (unsigned source = 0u; source < 8u; ++source) {
        for (unsigned destination = 0u; destination < 8u; ++destination) {
            const uint16_t opcode = (uint16_t)(UINT16_C(0xd1c0) |
                (uint16_t)(destination << 9) | (uint16_t)source);
            emit_word(program, &length, opcode);
        }
    }
    create_cpu();
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, length));
    owned_cpu_state before;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
    for (unsigned reg = 0u; reg < 8u; ++reg) {
        before.data_registers[reg] = data_values[reg];
        before.address_registers[reg] = address_values[reg];
    }
    before.sr = UINT16_C(0x271f);
    before.ssp = before.address_registers[7];
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));

    uint32_t expected_addresses[8];
    memcpy(expected_addresses, address_values, sizeof(expected_addresses));
    const size_t reads_start = memory.reads;
    const size_t writes_start = memory.write_attempts;
    size_t instruction = 0u;
    for (unsigned source = 0u; source < 8u; ++source) {
        for (unsigned destination = 0u; destination < 8u;
             ++destination, ++instruction) {
            expected_addresses[destination] += data_values[source];
            const size_t read_index = reads_start + instruction;
            owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(8));
            TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
            TEST_ASSERT_EQUAL_UINT64(8u, result.elapsed_cycles);
            TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
            TEST_ASSERT_EQUAL_UINT(1u, memory.reads - read_index);
            TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
            TEST_ASSERT_EQUAL_UINT(writes_start, memory.write_attempts);
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100) +
                                    (uint32_t)(instruction * 2u),
                                    memory.read_addresses[read_index]);

            owned_cpu_state after;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &after));
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102) +
                                    (uint32_t)(instruction * 2u), after.pc);
            TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x271f), after.sr);
            TEST_ASSERT_EQUAL_HEX32(expected_addresses[7], after.ssp);
            for (unsigned reg = 0u; reg < 8u; ++reg) {
                TEST_ASSERT_EQUAL_HEX32(data_values[reg], after.data_registers[reg]);
                TEST_ASSERT_EQUAL_HEX32(expected_addresses[reg],
                                        after.address_registers[reg]);
            }
        }
    }
    TEST_ASSERT_EQUAL_UINT(64u, instruction);
    TEST_ASSERT_EQUAL_UINT(64u, memory.reads - reads_start);
    owned_cpu_destroy(cpu);
    cpu = NULL;
}

static void adda_long_data_register_to_address_register_neighbors_stay_unsupported(void) {
    static const struct { uint8_t program[2]; const char *name; } neighbors[] = {
        {{0xd0u, 0xc0u}, "ADDA.W D0,A0"},
        {{0xd1u, 0xc8u}, "ADDA.L A0,A0"},
        {{0x91u, 0xc0u}, "SUBA.L D0,A0"},
        {{0xd1u, 0xd0u}, "ADDA.L (A0),A0"},
    };
    for (size_t index = 0u; index < sizeof(neighbors) / sizeof(neighbors[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          reset_with_program(neighbors[index].program, 2u));
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(32));
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason,
                                  neighbors[index].name);
        TEST_ASSERT_EQUAL_UINT64_MESSAGE(0u, result.elapsed_cycles,
                                         neighbors[index].name);
        TEST_ASSERT_EQUAL_UINT_MESSAGE(0u, result.instructions,
                                       neighbors[index].name);
        TEST_ASSERT_EQUAL_UINT_MESSAGE(0u, memory.write_attempts,
                                       neighbors[index].name);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* MOVE SR,-(An) is part of the original MC68000 instruction set in user and
 * supervisor mode. The status word is stored before no flags are changed;
 * predecrement is two bytes for every An, including A7. UM Rev. 9.1 Table
 * 8-12 plus Table 8-1 gives 8 + 6 = 14 clocks for this memory EA. */
static void move_status_register_predecrement_stores_for_all_address_registers(void) {
    static const uint16_t status_values[3] = {
        UINT16_C(0x001f), UINT16_C(0x271f), UINT16_C(0x7fff)};
    static const uint16_t stored_status_values[3] = {
        UINT16_C(0x001f), UINT16_C(0x271f), UINT16_C(0x271f)};
    for (unsigned mode = 0u; mode < 3u; ++mode) {
        for (unsigned reg = 0u; reg < 8u; ++reg) {
            memset(&memory, 0, sizeof(memory));
            create_cpu();
            const uint8_t program[] = {0x40u, (uint8_t)(0xe0u | reg)};
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              reset_with_program(program, sizeof(program)));
            owned_cpu_state before;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_capture_state(cpu, &before));
            const uint32_t initial_address = UINT32_C(0x300) +
                                             (uint32_t)(reg * 0x20u);
            for (unsigned address_reg = 0u; address_reg < 8u; ++address_reg)
                before.address_registers[address_reg] =
                    UINT32_C(0x500) + (uint32_t)(address_reg * 0x20u);
            before.address_registers[reg] = initial_address;
            for (unsigned data_reg = 0u; data_reg < 8u; ++data_reg)
                before.data_registers[data_reg] =
                    UINT32_C(0xa5a50000) | (uint32_t)data_reg;
            before.sr = status_values[mode];
            if ((before.sr & UINT16_C(0x2000)) != 0u)
                before.ssp = before.address_registers[7];
            else
                before.usp = before.address_registers[7];
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_restore_state(cpu, &before));

            const size_t reads_before = memory.reads;
            const size_t writes_before = memory.write_attempts;
            const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(14));
            TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
            TEST_ASSERT_EQUAL_UINT64(14u, result.elapsed_cycles);
            TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
            TEST_ASSERT_EQUAL_UINT(1u, memory.reads - reads_before);
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100),
                                    memory.read_addresses[reads_before]);
            TEST_ASSERT_EQUAL_UINT(1u, memory.write_attempts - writes_before);
            TEST_ASSERT_EQUAL_HEX32(initial_address - UINT32_C(2),
                                    memory.write_addresses[writes_before]);
            TEST_ASSERT_EQUAL_HEX16(stored_status_values[mode],
                                    memory.write_values[writes_before]);
            owned_cpu_state after;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_capture_state(cpu, &after));
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102), after.pc);
            TEST_ASSERT_EQUAL_HEX16(status_values[mode], after.sr);
            for (unsigned address_reg = 0u; address_reg < 8u; ++address_reg) {
                const uint32_t expected = address_reg == reg
                    ? initial_address - UINT32_C(2)
                    : before.address_registers[address_reg];
                TEST_ASSERT_EQUAL_HEX32(expected,
                                        after.address_registers[address_reg]);
            }
            for (unsigned data_reg = 0u; data_reg < 8u; ++data_reg)
                TEST_ASSERT_EQUAL_HEX32(before.data_registers[data_reg],
                                        after.data_registers[data_reg]);
            if ((status_values[mode] & UINT16_C(0x2000)) != 0u) {
                TEST_ASSERT_EQUAL_HEX32(after.address_registers[7], after.ssp);
                TEST_ASSERT_EQUAL_HEX32(before.usp, after.usp);
            } else {
                TEST_ASSERT_EQUAL_HEX32(after.address_registers[7], after.usp);
                TEST_ASSERT_EQUAL_HEX32(before.ssp, after.ssp);
            }
            owned_cpu_destroy(cpu);
            cpu = NULL;
        }
    }
}

static void move_status_register_predecrement_odd_destination_enters_address_error(void) {
    create_cpu();
    const uint8_t program[] = {0x40u, 0xe2u}; /* MOVE SR,-(A2) */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      reset_with_program(program, sizeof(program)));
    set_vector(12u, UINT32_C(0x140));
    owned_cpu_state before;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      owned_cpu_capture_state(cpu, &before));
    before.address_registers[2] = UINT32_C(0x201);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      owned_cpu_restore_state(cpu, &before));

    const size_t writes_before = memory.write_attempts;
    const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(50));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(50u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(0u, result.instructions);
    owned_cpu_observation after;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
    TEST_ASSERT_EQUAL_UINT8(3u, after.last_exception_vector);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x140), after.pc);
    for (size_t write = writes_before; write < memory.write_attempts; ++write)
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x1ff), memory.write_addresses[write]);
    tearDown();
}

static void move_status_register_predecrement_neighbors_stay_unsupported(void) {
    static const struct { uint8_t program[2]; const char *name; } neighbors[] = {
        {{0x40u, 0xc0u}, "MOVE SR,D0"},
        {{0x40u, 0xd0u}, "MOVE SR,(A0)"},
        {{0x40u, 0xe8u}, "MOVE SR,-(A0) variant displacement"},
        {{0x44u, 0xe0u}, "MOVE -(A0),CCR"},
        {{0x46u, 0xe0u}, "MOVE -(A0),SR"},
    };
    for (size_t index = 0u; index < sizeof(neighbors) / sizeof(neighbors[0]);
         ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          reset_with_program(neighbors[index].program, 2u));
        const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(32));
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason,
                                  neighbors[index].name);
        TEST_ASSERT_EQUAL_UINT64_MESSAGE(0u, result.elapsed_cycles,
                                         neighbors[index].name);
        TEST_ASSERT_EQUAL_UINT_MESSAGE(0u, result.instructions,
                                       neighbors[index].name);
        TEST_ASSERT_EQUAL_UINT_MESSAGE(0u, memory.write_attempts,
                                       neighbors[index].name);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* Guest-observed plan 05-02 task 2: MOVE.W (An)+,SR. The instruction is
 * privileged on MC68000, then reads one source word before advancing An and
 * loading the status register. UM Rev. 9.1 Table 8-12 plus Table 8-1 gives
 * 12 + 4 = 16 clocks for a postincrement memory source. */
static void move_status_register_postincrement_loads_word_for_all_address_registers(void) {
    static const uint16_t source_statuses[8] = {
        UINT16_C(0x58e0), UINT16_C(0x271f), UINT16_C(0x2008),
        UINT16_C(0x0710), UINT16_C(0x0005), UINT16_C(0x231f),
        UINT16_C(0x2704), UINT16_C(0x0012)};
    for (unsigned source_register = 0u; source_register < 8u;
         ++source_register) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        const uint8_t program[] = {
            UINT8_C(0x46), (uint8_t)(UINT8_C(0xd8) | source_register)};
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          reset_with_program(program, sizeof(program)));
        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_capture_state(cpu, &before));
        for (unsigned reg = 0u; reg < 7u; ++reg)
            before.address_registers[reg] = UINT32_C(0x180) + reg * 4u;
        before.ssp = UINT32_C(0x1c0);
        before.usp = UINT32_C(0x1e0);
        before.address_registers[7] = before.ssp;
        before.sr = UINT16_C(0x2710);
        const uint32_t source_address = before.address_registers[source_register];
        for (unsigned reg = 0u; reg < 8u; ++reg)
            before.data_registers[reg] = UINT32_C(0xaabbcc00) | reg;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_restore_state(cpu, &before));
        const uint16_t source_status = source_statuses[source_register];
        const uint16_t expected_status =
            (uint16_t)(source_status & UINT16_C(0xa71f));
        memory.rom[source_address] = (uint8_t)(source_status >> 8);
        memory.rom[source_address + 1u] = (uint8_t)source_status;

        const size_t reads_before = memory.reads;
        const size_t byte_reads_before = memory.byte_reads;
        const size_t writes_before = memory.write_attempts;
        const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(16));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(16u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(2u, memory.reads - reads_before);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100),
                                memory.read_addresses[reads_before]);
        TEST_ASSERT_EQUAL_HEX32(source_address,
                                memory.read_addresses[reads_before + 1u]);
        TEST_ASSERT_EQUAL_UINT(byte_reads_before, memory.byte_reads);
        TEST_ASSERT_EQUAL_UINT(writes_before, memory.write_attempts);

        owned_cpu_state after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_capture_state(cpu, &after));
        TEST_ASSERT_EQUAL_HEX16(expected_status, after.sr);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102), after.pc);
        for (unsigned reg = 0u; reg < 8u; ++reg) {
            uint32_t expected_address = before.address_registers[reg];
            if (reg == source_register && reg < 7u)
                expected_address += UINT32_C(2);
            if (reg == 7u) {
                expected_address = (expected_status & UINT16_C(0x2000)) != 0u
                    ? before.ssp + (source_register == 7u ? UINT32_C(2) : 0u)
                    : before.usp;
            }
            TEST_ASSERT_EQUAL_HEX32(expected_address,
                                    after.address_registers[reg]);
            TEST_ASSERT_EQUAL_HEX32(before.data_registers[reg],
                                    after.data_registers[reg]);
        }
        TEST_ASSERT_EQUAL_HEX32(before.ssp +
            (source_register == 7u ? UINT32_C(2) : 0u), after.ssp);
        TEST_ASSERT_EQUAL_HEX32(before.usp, after.usp);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

static void move_status_register_postincrement_odd_source_enters_vector_three(void) {
    memset(&memory, 0, sizeof(memory));
    create_cpu();
    const uint8_t program[] = {UINT8_C(0x46), UINT8_C(0xda)};
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      reset_with_program(program, sizeof(program)));
    set_vector(12u, UINT32_C(0x140));
    owned_cpu_state before;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      owned_cpu_capture_state(cpu, &before));
    before.address_registers[2] = UINT32_C(0x201);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      owned_cpu_restore_state(cpu, &before));
    const size_t reads_before = memory.reads;
    const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(50));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(50u, result.elapsed_cycles);
    owned_cpu_observation after;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
    TEST_ASSERT_EQUAL_UINT8(3u, after.last_exception_vector);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x140), after.pc);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x201), after.address_registers[2]);
    for (size_t read = reads_before;
         read < memory.reads && read < ROM_SIZE; ++read)
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x201), memory.read_addresses[read]);
    owned_cpu_destroy(cpu);
    cpu = NULL;
}

static void move_status_register_postincrement_user_mode_traps_before_operand_access(void) {
    memset(&memory, 0, sizeof(memory));
    create_cpu();
    const uint8_t program[] = {UINT8_C(0x46), UINT8_C(0xda)};
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      reset_with_program(program, sizeof(program)));
    set_vector(32u, UINT32_C(0x160));
    owned_cpu_state before;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      owned_cpu_capture_state(cpu, &before));
    before.ssp = UINT32_C(0x340);
    before.usp = UINT32_C(0x360);
    before.address_registers[7] = before.usp;
    before.address_registers[2] = UINT32_C(0x201);
    before.sr = UINT16_C(0x0015);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      owned_cpu_restore_state(cpu, &before));
    const size_t reads_before = memory.reads;
    const size_t writes_before = memory.write_attempts;
    const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(34));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(34u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    owned_cpu_observation after;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
    TEST_ASSERT_EQUAL_UINT8(8u, after.last_exception_vector);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x160), after.pc);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x201), after.address_registers[2]);
    TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2015), after.sr);
    TEST_ASSERT_EQUAL_HEX32(before.ssp - UINT32_C(6), after.ssp);
    TEST_ASSERT_EQUAL_HEX32(before.usp, after.usp);
    TEST_ASSERT_EQUAL_HEX32(after.ssp, after.address_registers[7]);
    TEST_ASSERT_EQUAL_UINT(3u, memory.write_attempts - writes_before);
    int saved_sr_written = 0;
    for (size_t write = writes_before; write < memory.write_attempts; ++write) {
        if (memory.write_addresses[write] == after.ssp &&
            memory.write_values[write] == before.sr) {
            saved_sr_written = 1;
        }
    }
    TEST_ASSERT_EQUAL(1, saved_sr_written);
    for (size_t read = reads_before;
         read < memory.reads && read < ROM_SIZE; ++read)
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x201), memory.read_addresses[read]);
    owned_cpu_destroy(cpu);
    cpu = NULL;
}

static void move_status_register_postincrement_neighbors_stay_unsupported(void) {
    static const uint8_t neighbors[][2] = {
        {UINT8_C(0x46), UINT8_C(0xd0)}, /* MOVE.W (A0),SR */
        {UINT8_C(0x46), UINT8_C(0xc0)}, /* MOVE.W D0,SR */
        {UINT8_C(0x44), UINT8_C(0xd8)}, /* MOVE.W (A0)+,CCR */
    };
    for (size_t index = 0u;
         index < sizeof(neighbors) / sizeof(neighbors[0]); ++index)
        assert_unobserved_encoding_has_no_side_effect(neighbors[index], 2u);
}

/* Guest-observed encoding (05-02): ADD.W Dm,Dn. */
static void add_word_data_register_to_data_register_adds_all_pairs_in_4_cycles(void) {
    static const uint16_t values[8] = {
        UINT16_C(0x0000), UINT16_C(0x0001), UINT16_C(0x7fff), UINT16_C(0x8000),
        UINT16_C(0xffff), UINT16_C(0xfffe), UINT16_C(0x5555), UINT16_C(0xaaaa)};
    uint8_t program[128];
    size_t length = 0u;
    for (unsigned destination = 0u; destination < 8u; ++destination) {
        for (unsigned source = 0u; source < 8u; ++source) {
            const uint16_t opcode = (uint16_t)(UINT16_C(0xd040) |
                                               (destination << 9) | source);
            emit_word(program, &length, opcode);
        }
    }
    create_cpu();
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, length));
    owned_cpu_observation observation;
    size_t instruction = 0u;
    for (unsigned destination_register = 0u; destination_register < 8u;
         ++destination_register) {
        for (unsigned source_register = 0u; source_register < 8u;
             ++source_register, ++instruction) {
            const uint16_t destination = values[destination_register];
            const uint16_t source = values[source_register];
            const uint32_t full_sum = (uint32_t)destination + (uint32_t)source;
            const uint16_t result = (uint16_t)full_sum;
            uint16_t expected_flags = UINT16_C(0x2700);
            if (result == 0u) expected_flags |= UINT16_C(0x0004);
            if ((result & UINT16_C(0x8000)) != 0u)
                expected_flags |= UINT16_C(0x0008);
            if (((uint16_t)(~(source ^ destination) & (destination ^ result)) &
                 UINT16_C(0x8000)) != 0u)
                expected_flags |= UINT16_C(0x0002);
            if (full_sum > UINT16_MAX)
                expected_flags |= UINT16_C(0x0011); /* C and X */

            /* Each pair begins with the same operands; only PC and counters
             * continue through the sequence of encoded register pairs. */
            owned_cpu_state before;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_capture_state(cpu, &before));
            for (unsigned reg = 0u; reg < 8u; ++reg)
                before.data_registers[reg] =
                    UINT32_C(0x12340000) | values[reg];
            before.sr = UINT16_C(0x271f);
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_restore_state(cpu, &before));
            const size_t reads_before = memory.reads;
            owned_cpu_run_result run = owned_cpu_run(cpu, UINT64_C(4));
            TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, run.reason);
            TEST_ASSERT_EQUAL_UINT64(4u, run.elapsed_cycles);
            TEST_ASSERT_EQUAL_UINT64(1u, run.instructions);
            TEST_ASSERT_EQUAL_UINT(1u, memory.reads - reads_before);
            TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
            TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_observe(cpu, &observation));
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102) +
                                        (uint32_t)(instruction * 2u),
                                    observation.pc);
            TEST_ASSERT_EQUAL_HEX16(expected_flags, observation.sr);
            for (unsigned reg = 0u; reg < 8u; ++reg) {
                const uint32_t expected_value = reg == destination_register
                    ? UINT32_C(0x12340000) | result
                    : UINT32_C(0x12340000) | values[reg];
                TEST_ASSERT_EQUAL_HEX32(expected_value,
                                        observation.data_registers[reg]);
            }
        }
    }
}

static void add_word_data_register_neighbors_stay_unsupported(void) {
    static const struct { uint8_t program[2]; const char *name; } neighbors[] = {
        {{0xd0u, 0x00u}, "ADD.B D0,D0"},
    };
    for (size_t index = 0u; index < sizeof(neighbors) / sizeof(neighbors[0]);
         ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          reset_with_program(neighbors[index].program, 2u));
        owned_cpu_run_result run = owned_cpu_run(cpu, UINT64_C(8));
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, run.reason,
                                  neighbors[index].name);
        TEST_ASSERT_EQUAL_UINT64(0u, run.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(0u, run.instructions);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* Bounded no-input attract continuation reaches ADD.L D4,D7. Exercise the
 * full register-direct ADD family over every source/destination pair. */
static void add_long_data_register_to_data_register_adds_all_pairs_in_8_cycles(void) {
    static const uint32_t values[8] = {
        UINT32_C(0x00000000), UINT32_C(0x00000001),
        UINT32_C(0x7fffffff), UINT32_C(0x80000000),
        UINT32_C(0xffffffff), UINT32_C(0xfffffffe),
        UINT32_C(0x55555555), UINT32_C(0xaaaaaaaa)};
    uint8_t program[128];
    size_t length = 0u;
    for (unsigned destination = 0u; destination < 8u; ++destination) {
        for (unsigned source = 0u; source < 8u; ++source) {
            const uint16_t opcode = (uint16_t)(UINT16_C(0xd080) |
                                               (destination << 9) | source);
            emit_word(program, &length, opcode);
        }
    }
    create_cpu();
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, length));
    owned_cpu_observation observation;
    size_t instruction = 0u;
    for (unsigned destination_register = 0u; destination_register < 8u;
         ++destination_register) {
        for (unsigned source_register = 0u; source_register < 8u;
             ++source_register, ++instruction) {
            const uint32_t destination = values[destination_register];
            const uint32_t source = values[source_register];
            const uint64_t full_sum = (uint64_t)destination + source;
            const uint32_t result = (uint32_t)full_sum;
            uint16_t expected_flags = UINT16_C(0x2700);
            if (result == 0u) expected_flags |= UINT16_C(0x0004);
            if ((result & UINT32_C(0x80000000)) != 0u)
                expected_flags |= UINT16_C(0x0008);
            if (((~(source ^ destination) & (destination ^ result)) &
                 UINT32_C(0x80000000)) != 0u)
                expected_flags |= UINT16_C(0x0002);
            if (full_sum > UINT32_MAX)
                expected_flags |= UINT16_C(0x0011); /* C and X */

            owned_cpu_state before;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_capture_state(cpu, &before));
            for (unsigned reg = 0u; reg < 8u; ++reg)
                before.data_registers[reg] = values[reg];
            before.sr = UINT16_C(0x271f);
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_restore_state(cpu, &before));
            const size_t reads_before = memory.reads;
            owned_cpu_run_result run = owned_cpu_run(cpu, UINT64_C(8));
            TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, run.reason);
            TEST_ASSERT_EQUAL_UINT64(8u, run.elapsed_cycles);
            TEST_ASSERT_EQUAL_UINT64(1u, run.instructions);
            TEST_ASSERT_EQUAL_UINT(1u, memory.reads - reads_before);
            TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
            TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_observe(cpu, &observation));
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102) +
                                        (uint32_t)(instruction * 2u),
                                    observation.pc);
            TEST_ASSERT_EQUAL_HEX16(expected_flags, observation.sr);
            for (unsigned reg = 0u; reg < 8u; ++reg) {
                const uint32_t expected_value = reg == destination_register
                    ? result : values[reg];
                TEST_ASSERT_EQUAL_HEX32(expected_value,
                                        observation.data_registers[reg]);
            }
        }
    }
}

static void add_long_data_register_neighbors_stay_unsupported(void) {
    static const struct { uint8_t program[2]; const char *name; } neighbors[] = {
        {{0xd0u, 0x00u}, "ADD.B D0,D0"},
        {{0xd0u, 0x90u}, "ADD.L (A0),D0"},
        {{0xd1u, 0x90u}, "ADD.L D0,(A0)"},
    };
    for (size_t index = 0u; index < sizeof(neighbors) / sizeof(neighbors[0]);
         ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          reset_with_program(neighbors[index].program, 2u));
        owned_cpu_observation before, after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &before));
        const size_t reads_before = memory.reads;
        owned_cpu_run_result run = owned_cpu_run(cpu, UINT64_C(8));
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, run.reason,
                                  neighbors[index].name);
        TEST_ASSERT_EQUAL_UINT64(0u, run.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(0u, run.instructions);
        TEST_ASSERT_EQUAL_UINT(1u, memory.reads - reads_before);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
        TEST_ASSERT_EQUAL_HEX16(before.sr, after.sr);
        for (unsigned reg = 0u; reg < 8u; ++reg) {
            TEST_ASSERT_EQUAL_HEX32(before.data_registers[reg],
                                    after.data_registers[reg]);
            TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg],
                                    after.address_registers[reg]);
        }
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

static void cmp_byte_address_indirect_neighbors_stay_unsupported(void) {
    static const struct { uint8_t program[6]; const char *name; } neighbors[] = {
        {{0xb0u, 0x18u, 0u, 0u, 0u, 0u}, "CMP.B (A0)+,D0"},
        {{0xb0u, 0x50u, 0u, 0u, 0u, 0u}, "CMP.W (A0),D0"},
        {{0xb0u, 0x90u, 0u, 0u, 0u, 0u}, "CMP.L (A0),D0"},
        {{0xb0u, 0x3au, 0u, 0u, 0u, 0u}, "CMP.B (d16,PC),D0"},
        {{0xb0u, 0x68u, 0u, 0u, 0u, 0u}, "CMP.W (d16,A0),D0"},
        {{0xb0u, 0xa8u, 0u, 0u, 0u, 0u}, "CMP.L (d16,A0),D0"},
    };
    for (size_t i = 0u; i < sizeof(neighbors) / sizeof(neighbors[0]); ++i) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(neighbors[i].program, 6u));
        owned_cpu_observation before, after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &before));
        const size_t reads = memory.reads;
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(8));
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason, neighbors[i].name);
        TEST_ASSERT_EQUAL_UINT64(0u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(0u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(1u, memory.reads - reads);
        TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
        TEST_ASSERT_EQUAL_HEX32(before.pc, after.pc);
        TEST_ASSERT_EQUAL_HEX16(before.sr, after.sr);
        for (unsigned r = 0u; r < 8u; ++r) {
            TEST_ASSERT_EQUAL_HEX32(before.data_registers[r], after.data_registers[r]);
            TEST_ASSERT_EQUAL_HEX32(before.address_registers[r], after.address_registers[r]);
        }
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

static void assert_unobserved_encoding_has_no_side_effect(const uint8_t *program, size_t length) {
    memset(&memory, 0, sizeof(memory));
    create_cpu();
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, length));
    owned_cpu_observation before, after;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &before));
    const size_t reads = memory.reads;
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(40));
    TEST_ASSERT_EQUAL(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason);
    TEST_ASSERT_EQUAL_UINT64(0u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(0u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(1u, memory.reads - reads);
    TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
    TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
    TEST_ASSERT_EQUAL_HEX32(before.pc, after.pc);
    TEST_ASSERT_EQUAL_HEX16(before.sr, after.sr);
    for (unsigned r = 0u; r < 8u; ++r) {
        TEST_ASSERT_EQUAL_HEX32(before.data_registers[r], after.data_registers[r]);
        TEST_ASSERT_EQUAL_HEX32(before.address_registers[r], after.address_registers[r]);
    }
    owned_cpu_destroy(cpu); cpu = NULL;
}

/* MOVE.B #imm,(d16,An) (05-25 rerun 24). PRM MOVE pp. 4-116 to 4-118;
 * UM Rev. 9.1 Table 8-2 p. 8-2 gives 16(3/1): opcode, immediate,
 * displacement word reads, one byte write. Immediate high byte is ignored. */
static void move_byte_immediate_displacement_writes_low_byte_in_16_cycles(void) {
    for (unsigned reg = 0u; reg < 8u; ++reg) {
        for (unsigned negative = 0u; negative < 2u; ++negative) {
            memset(&memory, 0, sizeof(memory)); create_cpu();
            uint8_t program[6]; size_t length = 0u;
            emit_word(program, &length, (uint16_t)(0x117cu | (reg << 9)));
            emit_word(program, &length, negative != 0u ? 0x80feu : 0xaa00u);
            emit_word(program, &length, negative != 0u ? 0xfff1u : 0x0011u);
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, length));
            owned_cpu_state before;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
            before.address_registers[reg] = 0x1c0u;
            if (reg == 7u) before.ssp = 0x1c0u;
            before.sr = (uint16_t)(0x270fu | (negative << 4));
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));
            const uint32_t address = negative != 0u ? 0x1b1u : 0x1d1u;
            memory.rom[address + 1u] = 0x5au;
            const size_t reads = memory.reads;
            owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(16));
            TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
            TEST_ASSERT_EQUAL_UINT64(16u, result.elapsed_cycles);
            TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
            TEST_ASSERT_EQUAL_UINT(3u, memory.reads - reads);
            TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
            TEST_ASSERT_EQUAL_UINT(1u, memory.write_attempts);
            TEST_ASSERT_EQUAL_HEX32(address, memory.byte_write_addresses[0]);
            TEST_ASSERT_EQUAL_HEX8(negative != 0u ? 0xfeu : 0u, memory.rom[address]);
            TEST_ASSERT_EQUAL_HEX8(0x5au, memory.rom[address + 1u]);
            owned_cpu_observation after;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
            TEST_ASSERT_EQUAL_HEX32(0x106u, after.pc);
            TEST_ASSERT_EQUAL_HEX16(negative != 0u ? 0x2718u : 0x2704u, after.sr);
            for (unsigned r = 0u; r < 8u; ++r) {
                TEST_ASSERT_EQUAL_HEX32(before.data_registers[r], after.data_registers[r]);
                TEST_ASSERT_EQUAL_HEX32(before.address_registers[r], after.address_registers[r]);
            }
            owned_cpu_destroy(cpu); cpu = NULL;
        }
    }
}

/* Closeout coverage for the already admitted SUBQ.L register/quick operands.
 * PRM SUBQ pp. 4-181 to 4-182; UM Rev. 9.1 Table 8-5 p. 8-5 8(1/0). */
static void subq_long_selects_every_register_and_every_quick_value(void) {
    const uint32_t expected[] = {7u, 6u, 5u, 4u, 3u, 2u, 1u, 0u};
    for (unsigned reg = 0u; reg < 8u; ++reg) {
        for (unsigned quick = 1u; quick <= 8u; ++quick) {
            memset(&memory, 0, sizeof(memory)); create_cpu();
            uint8_t program[2]; size_t length = 0u;
            emit_word(program, &length, (uint16_t)(0x5180u | ((quick & 7u) << 9) | reg));
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, length));
            owned_cpu_state before;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
            for (unsigned r = 0u; r < 8u; ++r) before.data_registers[r] = 0x100u + r;
            before.data_registers[reg] = 8u; before.sr = 0x271fu;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));
            const size_t reads = memory.reads;
            owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(8));
            TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
            TEST_ASSERT_EQUAL_UINT64(8u, result.elapsed_cycles);
            TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
            TEST_ASSERT_EQUAL_UINT(1u, memory.reads - reads);
            TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
            TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
            owned_cpu_observation after;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
            TEST_ASSERT_EQUAL_HEX32(0x102u, after.pc);
            TEST_ASSERT_EQUAL_HEX16(quick == 8u ? 0x2704u : 0x2700u, after.sr);
            for (unsigned r = 0u; r < 8u; ++r) {
                TEST_ASSERT_EQUAL_HEX32(r == reg ? expected[quick - 1u] : before.data_registers[r], after.data_registers[r]);
                TEST_ASSERT_EQUAL_HEX32(before.address_registers[r], after.address_registers[r]);
            }
            owned_cpu_destroy(cpu); cpu = NULL;
        }
    }
}

/* Guest-observed encoding (05-02): CLR.W (d8,An,Xn). */
/* Guest-observed encoding (05-02): CLR.L (An)+. */
static void clr_long_postincrement_reads_both_words_then_clears_for_all_address_registers(void) {
    for (unsigned address_register = 0u; address_register < 8u;
         ++address_register) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        const uint8_t program[] = {
            0x42u, (uint8_t)(0x98u | address_register)};
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          reset_with_program(program, sizeof(program)));
        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_capture_state(cpu, &before));
        before.address_registers[address_register] = UINT32_C(0x1e0);
        before.ssp = before.address_registers[7];
        before.sr = UINT16_C(0x271b); /* X, N, V, C set; Z clear. */
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_restore_state(cpu, &before));
        memory.rom[0x1e0u] = 0x12u;
        memory.rom[0x1e1u] = 0x34u;
        memory.rom[0x1e2u] = 0x56u;
        memory.rom[0x1e3u] = 0x78u;
        const size_t reads_before = memory.reads;
        const size_t writes_before = memory.write_attempts;
        owned_cpu_run_result result =
            owned_cpu_run(cpu, UINT64_C(20));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(20u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(3u, memory.reads - reads_before);
        TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1e0),
            memory.read_addresses[reads_before + 1u]);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1e2),
            memory.read_addresses[reads_before + 2u]);
        TEST_ASSERT_EQUAL_UINT(writes_before + 2u, memory.write_attempts);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1e0),
            memory.write_addresses[writes_before]);
        TEST_ASSERT_EQUAL_HEX16(0u, memory.write_values[writes_before]);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1e2),
            memory.write_addresses[writes_before + 1u]);
        TEST_ASSERT_EQUAL_HEX16(0u,
            memory.write_values[writes_before + 1u]);
        owned_cpu_observation after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_observe(cpu, &after));
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102), after.pc);
        TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2714), after.sr);
        for (unsigned reg = 0u; reg < 8u; ++reg) {
            const uint32_t expected = reg == address_register
                ? UINT32_C(0x1e4) : before.address_registers[reg];
            TEST_ASSERT_EQUAL_HEX32(expected, after.address_registers[reg]);
            TEST_ASSERT_EQUAL_HEX32(before.data_registers[reg],
                                    after.data_registers[reg]);
        }
        if (address_register == 7u)
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1e4), after.ssp);
        else
            TEST_ASSERT_EQUAL_HEX32(before.ssp, after.ssp);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* Guest-observed (05-02 task 2): CLR.L (An). The MC68000 reads both operand
 * words before writing either; UM Rev. 9.1 Tables 8-6 and 8-1 give
 * 12(1/2)+8(2/0)=20(3/2). */
static void clr_long_address_indirect_reads_then_clears_for_all_registers(void) {
    for (unsigned address_register = 0u; address_register < 8u;
         ++address_register) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        const uint8_t program[] = {
            0x42u, (uint8_t)(0x90u | address_register)};
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          reset_with_program(program, sizeof(program)));
        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_capture_state(cpu, &before));
        before.address_registers[address_register] = UINT32_C(0x1e0);
        before.ssp = before.address_registers[7];
        before.sr = UINT16_C(0x271b);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_restore_state(cpu, &before));
        memory.rom[0x1e0u] = (uint8_t)(0x10u + address_register);
        memory.rom[0x1e1u] = (uint8_t)(0x20u + address_register);
        memory.rom[0x1e2u] = (uint8_t)(0x30u + address_register);
        memory.rom[0x1e3u] = (uint8_t)(0x40u + address_register);
        const size_t reads_before = memory.reads;
        const size_t writes_before = memory.write_attempts;
        const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(20));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(20u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(3u, memory.reads - reads_before);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100),
                                memory.read_addresses[reads_before]);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1e0),
                                memory.read_addresses[reads_before + 1u]);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1e2),
                                memory.read_addresses[reads_before + 2u]);
        TEST_ASSERT_EQUAL_UINT(2u, memory.write_attempts - writes_before);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1e0),
                                memory.write_addresses[writes_before]);
        TEST_ASSERT_EQUAL_HEX16(0u,
                                memory.write_values[writes_before]);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1e2),
                                memory.write_addresses[writes_before + 1u]);
        TEST_ASSERT_EQUAL_HEX16(0u,
                                memory.write_values[writes_before + 1u]);
        owned_cpu_observation after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102), after.pc);
        TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2714), after.sr);
        for (unsigned reg = 0u; reg < 8u; ++reg) {
            TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg],
                                    after.address_registers[reg]);
            TEST_ASSERT_EQUAL_HEX32(before.data_registers[reg],
                                    after.data_registers[reg]);
        }
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

static void clr_long_address_indirect_odd_address_enters_vector_three(void) {
    create_cpu();
    const uint8_t program[] = {0x42u, 0x90u};
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      reset_with_program(program, sizeof(program)));
    set_vector(12u, UINT32_C(0x140));
    owned_cpu_state before;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      owned_cpu_capture_state(cpu, &before));
    before.address_registers[0] = UINT32_C(0x1e1);
    before.ssp = before.address_registers[7];
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      owned_cpu_restore_state(cpu, &before));
    const size_t reads_before = memory.reads;
    const size_t writes_before = memory.write_attempts;
    const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(50));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    owned_cpu_observation after;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
    TEST_ASSERT_EQUAL_UINT8(3u, after.last_exception_vector);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x140), after.pc);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1e1), after.address_registers[0]);
    for (size_t i = reads_before; i < memory.reads && i < ROM_SIZE; ++i) {
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x1e1), memory.read_addresses[i]);
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x1e3), memory.read_addresses[i]);
    }
    for (size_t i = writes_before; i < memory.write_attempts && i < MAX_WRITES;
         ++i) {
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x1e1), memory.write_addresses[i]);
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x1e3), memory.write_addresses[i]);
    }
}

static void clr_long_postincrement_odd_address_takes_vector_three_without_operand_access(void) {
    const uint8_t program[] = {0x42u, 0x9au}; /* CLR.L (A2)+ */
    create_cpu();
    set_vector(12u, UINT32_C(0x140));
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      reset_with_program(program, sizeof(program)));
    owned_cpu_state before;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      owned_cpu_capture_state(cpu, &before));
    before.address_registers[2] = UINT32_C(0x1e1);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));
    const size_t reads_before = memory.reads;
    const size_t writes_before = memory.write_attempts;
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(50));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(50u, result.elapsed_cycles);
    owned_cpu_observation after;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
    TEST_ASSERT_EQUAL_UINT8(3u, after.last_exception_vector);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x140), after.pc);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1e1), after.address_registers[2]);
    for (size_t i = reads_before; i < memory.reads && i < ROM_SIZE; ++i)
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x1e1), memory.read_addresses[i]);
    for (size_t i = writes_before; i < memory.write_attempts && i < MAX_WRITES; ++i)
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x1e1), memory.write_addresses[i]);
}

static void clr_long_postincrement_neighbors_stay_unsupported(void) {
    static const uint8_t programs[][2] = {
        {0x42u, 0x58u}, /* CLR.W (A0)+ */
        {0x42u, 0x18u}, /* CLR.B (A0)+ */
        {0x42u, 0xa0u}, /* CLR.L -(A0) */
    };
    for (size_t i = 0u; i < sizeof(programs) / sizeof(programs[0]); ++i)
        assert_unobserved_encoding_has_no_side_effect(programs[i], 2u);
}

static void clr_word_address_index_reads_then_clears_for_register_and_index_sizes(void) {
    static const uint32_t indexes[8] = {
        UINT32_C(0x00000002), UINT32_C(0x0000fffc), UINT32_C(0x00010001),
        UINT32_C(0xffff0003), UINT32_C(0x7fff0000), UINT32_C(0x80000000),
        UINT32_C(0x1234007f), UINT32_C(0xffffff81)};
    static const int8_t displacements[4] = {-128, -1, 0, 127};
    for (unsigned base_reg = 0u; base_reg < 8u; ++base_reg) {
        for (unsigned index_reg = 0u; index_reg < 8u; ++index_reg) {
            for (unsigned index_is_address = 0u; index_is_address < 2u;
                 ++index_is_address) {
                for (unsigned index_is_long = 0u; index_is_long < 2u;
                     ++index_is_long) {
                    if (index_is_address != 0u && index_reg == base_reg) continue;
                    memset(&memory, 0, sizeof(memory));
                    create_cpu();
                    uint8_t program[4];
                    size_t length = 0u;
                    const int8_t displacement = displacements[
                        (base_reg + index_reg + index_is_address + index_is_long) % 4u];
                    emit_word(program, &length, (uint16_t)(
                        UINT16_C(0x4270) | base_reg));
                    emit_word(program, &length, (uint16_t)(
                        (index_is_address != 0u ? UINT16_C(0x8000) : 0u) |
                        (index_reg << 12) |
                        (index_is_long != 0u ? UINT16_C(0x0800) : 0u) |
                        (uint8_t)displacement));
                    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                      reset_with_program(program, length));
                    owned_cpu_state before;
                    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                      owned_cpu_capture_state(cpu, &before));
                    const uint32_t index_value = indexes[index_reg];
                    const uint32_t effective_index = index_is_long != 0u
                        ? index_value
                        : expected_sign_extend_word((uint16_t)index_value);
                    if (index_is_address != 0u)
                        before.address_registers[index_reg] = index_value;
                    else
                        before.data_registers[index_reg] = index_value;
                    const uint32_t target = UINT32_C(0x1e0);
                    before.address_registers[base_reg] = target -
                        (uint32_t)(int32_t)displacement - effective_index;
                    before.ssp = before.address_registers[7];
                    before.sr = (uint16_t)(UINT16_C(0x270b) |
                        (((base_reg + index_reg) & 1u) != 0u
                            ? UINT16_C(0x0010) : 0u));
                    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                      owned_cpu_restore_state(cpu, &before));
                    memory.rom[target] = 0x5au;
                    memory.rom[target + 1u] = 0xa5u;
                    const size_t reads_before = memory.reads;
                    const size_t writes_before = memory.write_attempts;
                    owned_cpu_run_result result =
                        owned_cpu_run(cpu, UINT64_C(18));
                    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
                    TEST_ASSERT_EQUAL_UINT64(18u, result.elapsed_cycles);
                    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
                    TEST_ASSERT_EQUAL_UINT(3u, memory.reads - reads_before);
                    TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
                    TEST_ASSERT_EQUAL_HEX32(target,
                        memory.read_addresses[reads_before + 2u]);
                    TEST_ASSERT_EQUAL_UINT(writes_before + 1u,
                                           memory.write_attempts);
                    TEST_ASSERT_EQUAL_HEX32(target,
                        memory.write_addresses[writes_before]);
                    TEST_ASSERT_EQUAL_HEX16(0u,
                        memory.write_values[writes_before]);
                    owned_cpu_observation after;
                    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                      owned_cpu_observe(cpu, &after));
                    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104), after.pc);
                    TEST_ASSERT_EQUAL_HEX16(
                        (uint16_t)((before.sr & UINT16_C(0xfff0)) |
                                   UINT16_C(0x0004)), after.sr);
                    for (unsigned reg = 0u; reg < 8u; ++reg) {
                        TEST_ASSERT_EQUAL_HEX32(before.data_registers[reg],
                                                after.data_registers[reg]);
                        TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg],
                                                after.address_registers[reg]);
                    }
                    owned_cpu_destroy(cpu);
                    cpu = NULL;
                }
            }
        }
    }
}

static void clr_word_address_index_aliases_base_register_without_scaling(void) {
    for (unsigned reg = 0u; reg < 8u; ++reg) {
        for (unsigned index_is_long = 0u; index_is_long < 2u; ++index_is_long) {
            memset(&memory, 0, sizeof(memory));
            create_cpu();
            uint8_t program[4];
            size_t length = 0u;
            emit_word(program, &length, (uint16_t)(UINT16_C(0x4270) | reg));
            emit_word(program, &length, (uint16_t)(UINT16_C(0x8000) |
                (reg << 12) | (index_is_long != 0u ? UINT16_C(0x0800) : 0u) |
                UINT16_C(0x00fc)));
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              reset_with_program(program, length));
            owned_cpu_state before;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_capture_state(cpu, &before));
            before.address_registers[reg] = UINT32_C(0x00f2);
            before.ssp = before.address_registers[7];
            before.sr = UINT16_C(0x271b);
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_restore_state(cpu, &before));
            const uint32_t target = UINT32_C(0x1e0);
            memory.rom[target] = 0x12u;
            memory.rom[target + 1u] = 0x34u;
            const size_t reads_before = memory.reads;
            const size_t writes_before = memory.write_attempts;
            owned_cpu_run_result result =
                owned_cpu_run(cpu, UINT64_C(18));
            TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
            TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
            TEST_ASSERT_EQUAL_UINT(3u, memory.reads - reads_before);
            TEST_ASSERT_EQUAL_HEX32(target,
                memory.read_addresses[reads_before + 2u]);
            TEST_ASSERT_EQUAL_UINT(writes_before + 1u, memory.write_attempts);
            TEST_ASSERT_EQUAL_HEX32(target,
                memory.write_addresses[writes_before]);
            owned_cpu_observation after;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_observe(cpu, &after));
            TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2714), after.sr);
            TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg],
                                    after.address_registers[reg]);
            owned_cpu_destroy(cpu);
            cpu = NULL;
        }
    }
}

static void clr_word_address_index_odd_effective_address_takes_vector_three_before_operand_access(void) {
    const uint8_t program[] = {0x42u, 0x70u, 0x00u, 0x01u};
    create_cpu();
    set_vector(12u, UINT32_C(0x140));
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      reset_with_program(program, sizeof(program)));
    owned_cpu_state before;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
    before.address_registers[0] = UINT32_C(0x1e0);
    before.data_registers[0] = 0u;
    before.ssp = before.address_registers[7];
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));
    const size_t reads_before = memory.reads;
    const size_t writes_before = memory.write_attempts;
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(50));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(50u, result.elapsed_cycles);
    owned_cpu_observation after;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
    TEST_ASSERT_EQUAL_UINT8(3u, after.last_exception_vector);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x140), after.pc);
    for (size_t i = reads_before; i < memory.reads && i < ROM_SIZE; ++i)
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x1e1), memory.read_addresses[i]);
    for (size_t i = writes_before; i < memory.write_attempts && i < MAX_WRITES; ++i)
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x1e1), memory.write_addresses[i]);
}

static void clr_word_address_index_neighbors_stay_unsupported(void) {
    static const uint8_t programs[][4] = {
        {0x42u, 0xb0u, 0u, 0u}, /* CLR.L (d8,A0,Xn) */
        {0x42u, 0x7bu, 0u, 0u}, /* CLR.W (d8,PC,Xn) */
        {0x42u, 0x68u, 0u, 0u}, /* CLR.W (d16,A0) */
    };
    for (size_t i = 0u; i < sizeof(programs) / sizeof(programs[0]); ++i)
        assert_unobserved_encoding_has_no_side_effect(programs[i], 4u);
}

static void clr_word_absolute_long_neighbors_stay_unsupported(void) {
    static const uint8_t programs[][6] = {
        {0x42u, 0x78u, 0x01u, 0xe0u, 0u, 0u}, /* CLR.W (xxx).W */
        {0x42u, 0x10u, 0u, 0u, 0u, 0u}, /* CLR.B (A0) */
        {0x42u, 0x40u, 0u, 0u, 0u, 0u}, /* CLR.W D0 */
        {0x42u, 0xb9u, 0u, 0u, 0x01u, 0xe0u}, /* CLR.L (xxx).L */
    };
    for (size_t i = 0u; i < sizeof(programs) / sizeof(programs[0]); ++i)
        assert_unobserved_encoding_has_no_side_effect(programs[i], sizeof(programs[i]));
}

static void move_byte_immediate_displacement_neighbors_stay_unsupported(void) {
    static const uint8_t programs[][6] = {
        {0x10u, 0xfcu, 0u, 1u, 0u, 0u}, /* MOVE.B #imm,(A0)+ */
        {0x11u, 0xbcu, 0u, 1u, 0u, 0x10u}, /* MOVE.B #imm,(d8,A0,D0.W) */
        {0x11u, 0xfcu, 0u, 1u, 0x01u, 0xe0u}, /* MOVE.B #imm,(xxx).W */
        {0x11u, 0x3cu, 0u, 1u, 0u, 0u}, /* MOVE.B #imm,-(A0) */
    };
    for (size_t i = 0u; i < sizeof(programs) / sizeof(programs[0]); ++i)
        assert_unobserved_encoding_has_no_side_effect(programs[i], sizeof(programs[i]));
}

/* PEA (d16,PC) (05-25 rerun 23): PRM PEA p. 4-159 and PC-relative
 * addressing p. 2-13; UM Rev. 9.1 Table 8-10 p. 8-8 16(2/2).
 * Bus tally: opcode and displacement reads, two stack-word writes, no EA read.
 * The fixture checks the existing push helper's high-word-first order, an
 * implementation choice; these manual entries do not establish write order. */
static void pea_pc_displacement_pushes_address_preserving_flags_in_16_cycles(void) {
    const uint16_t displacements[] = {0x0011u, 0xfff0u, 0x8000u, 0x7fffu};
    for (unsigned supervisor = 0u; supervisor < 2u; ++supervisor) {
        for (size_t i = 0u; i < sizeof(displacements) / sizeof(displacements[0]); ++i) {
            memset(&memory, 0, sizeof(memory));
            create_cpu();
            uint8_t program[4]; size_t length = 0u;
            emit_word(program, &length, 0x487au);
            emit_word(program, &length, displacements[i]);
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, length));
            owned_cpu_state before;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
            before.pc = UINT32_C(0xff000100);
            before.sr = (uint16_t)(0x071fu | (supervisor << 13));
            before.address_registers[7] = 0x1f0u;
            if (supervisor != 0u) before.ssp = 0x1f0u;
            else before.usp = 0x1f0u;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));
            uint32_t displacement = displacements[i];
            if ((displacement & 0x8000u) != 0u) displacement |= UINT32_C(0xffff0000);
            const uint32_t expected = before.pc + 2u + displacement;
            const size_t reads = memory.reads;
            owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(16));
            TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
            TEST_ASSERT_EQUAL_UINT64(16u, result.elapsed_cycles);
            TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
            TEST_ASSERT_EQUAL_UINT(2u, memory.reads - reads);
            TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
            TEST_ASSERT_EQUAL_UINT(2u, memory.write_attempts);
            TEST_ASSERT_EQUAL_HEX32(0x1ecu, memory.write_addresses[0]);
            TEST_ASSERT_EQUAL_HEX16((uint16_t)(expected >> 16), memory.write_values[0]);
            TEST_ASSERT_EQUAL_HEX32(0x1eeu, memory.write_addresses[1]);
            TEST_ASSERT_EQUAL_HEX16((uint16_t)expected, memory.write_values[1]);
            owned_cpu_observation after;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
            TEST_ASSERT_EQUAL_HEX32(before.pc + 4u, after.pc);
            TEST_ASSERT_EQUAL_HEX16(before.sr, after.sr);
            TEST_ASSERT_EQUAL_HEX32(0x1ecu, after.address_registers[7]);
            TEST_ASSERT_EQUAL_HEX32(supervisor != 0u ? 0x1ecu : before.ssp, after.ssp);
            TEST_ASSERT_EQUAL_HEX32(supervisor == 0u ? 0x1ecu : before.usp, after.usp);
            for (unsigned reg = 0u; reg < 8u; ++reg) {
                TEST_ASSERT_EQUAL_HEX32(before.data_registers[reg], after.data_registers[reg]);
                if (reg < 7u)
                    TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg], after.address_registers[reg]);
            }
            owned_cpu_destroy(cpu); cpu = NULL;
        }
    }
}

static void pea_pc_displacement_odd_user_stack_takes_address_error_before_push(void) {
    create_cpu();
    const uint8_t program[] = {0x48u, 0x7au, 0u, 0x10u};
    set_vector(12u, 0x140u);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_state before;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
    before.sr = 0x071fu; before.usp = 0x1f1u; before.address_registers[7] = 0x1f1u;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));
    const size_t reads = memory.reads;
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(50));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(50u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(0u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(4u, memory.reads - reads); /* opcode, displacement, vector */
    TEST_ASSERT_EQUAL_UINT(7u, memory.write_attempts);
    for (size_t i = 0u; i < memory.write_attempts; ++i)
        TEST_ASSERT_NOT_EQUAL(0x1edu, memory.write_addresses[i]);
    owned_cpu_observation after;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
    TEST_ASSERT_EQUAL_UINT8(3u, after.last_exception_vector);
    TEST_ASSERT_EQUAL_HEX32(0x140u, after.pc);
    TEST_ASSERT_EQUAL_HEX32(0x1f1u, after.usp);
    TEST_ASSERT_EQUAL_HEX16(0x271fu, after.sr);
}

/* CLR.W (xxx).L (05-25 rerun 22): PRM CLR pp. 4-73 to 4-74,
 * including the MC68000 read-before-clear note. UM Rev. 9.1 Table 8-6
 * p. 8-6 8(1/1)+ plus Table 8-1 p. 8-2 12(3/0) = 20(4/1).
 * Four word reads (opcode, two address words, operand), one word write. */
static void clr_word_absolute_long_reads_before_clearing_in_20_cycles(void) {
    for (unsigned x = 0u; x < 2u; ++x) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        const uint8_t program[] = {0x42u, 0x79u, 0u, 0u, 0x01u, 0xe0u};
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
        memory.rom[0x1e0u] = 0x5au;
        memory.rom[0x1e1u] = 0xa5u;
        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
        before.sr = (uint16_t)(0x270bu | (x << 4));
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));
        const size_t reads = memory.reads;
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(20));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(20u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(4u, memory.reads - reads);
        TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
        TEST_ASSERT_EQUAL_UINT(1u, memory.write_attempts);
        TEST_ASSERT_EQUAL_HEX32(0x1e0u, memory.write_addresses[0]);
        TEST_ASSERT_EQUAL_HEX16(0u, memory.write_values[0]);
        owned_cpu_observation after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
        TEST_ASSERT_EQUAL_HEX32(0x106u, after.pc);
        TEST_ASSERT_EQUAL_HEX16((uint16_t)(0x2704u | (x << 4)), after.sr);
        for (unsigned r = 0u; r < 8u; ++r) {
            TEST_ASSERT_EQUAL_HEX32(before.data_registers[r], after.data_registers[r]);
            TEST_ASSERT_EQUAL_HEX32(before.address_registers[r], after.address_registers[r]);
        }

        /* A failing operand read must prevent the clear and become a host fault. */
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));
        memory.fail_read_on = memory.reads + 4u;
        const size_t writes = memory.write_attempts;
        result = owned_cpu_run(cpu, UINT64_C(20));
        TEST_ASSERT_EQUAL(OWNED_CPU_HOST_FAULT, result.reason);
        TEST_ASSERT_EQUAL_UINT(writes, memory.write_attempts);
        TEST_ASSERT_EQUAL_UINT64(0u, result.instructions);
        TEST_ASSERT_EQUAL_UINT64(0u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL(OWNED_CPU_HOST_FAULT, owned_cpu_observe(cpu, &after));
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

static void clr_word_absolute_long_odd_address_takes_vector_three_without_operand_access(void) {
    create_cpu();
    const uint8_t program[] = {0x42u, 0x79u, 0u, 0u, 0x01u, 0xe1u};
    set_vector(12u, 0x140u);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    const size_t reads = memory.reads;
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(50));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(50u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(0u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(5u, memory.reads - reads); /* three fetches, vector long */
    TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
    TEST_ASSERT_EQUAL_UINT(7u, memory.write_attempts); /* address-error frame only */
    owned_cpu_observation after;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
    TEST_ASSERT_EQUAL_UINT8(3u, after.last_exception_vector);
    TEST_ASSERT_EQUAL_HEX32(0x140u, after.pc);
    for (size_t i = 0u; i < memory.write_attempts; ++i)
        TEST_ASSERT_NOT_EQUAL(0x1e1u, memory.write_addresses[i]);
}

/* Guest-observed encoding (05-27 rerun 41): CLR.L (d16,A0). PRM CLR pp.
 * 4-73 to 4-74 specifies X unchanged, N/V/C cleared, Z set, and a read before
 * clear. UM Rev. 9.1 Table 8-6 p. 8-6 (12(1/2)+) plus Table 8-1 p. 8-2
 * (d16,An) long (12(3/0)) totals 24(4/2): opcode and displacement, two operand
 * word reads, then two word writes. */
static void clr_long_displacement_reads_then_clears_in_24_cycles(void) {
    for (unsigned address_register = 0u; address_register <= 5u; address_register += 5u) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        const uint8_t program[] = {0x42u, (uint8_t)(0xa8u | address_register), 0u, 0x20u};
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
        memory.rom[0x1e0u] = 0x12u;
        memory.rom[0x1e1u] = 0x34u;
        memory.rom[0x1e2u] = 0x56u;
        memory.rom[0x1e3u] = 0x78u;
        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
        before.address_registers[address_register] = UINT32_C(0x1c0);
        before.sr = UINT16_C(0x271b); /* X, N, V and C set; Z clear. */
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));

        const size_t reads = memory.reads;
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(24));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(24u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(4u, memory.reads - reads);
        TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
        TEST_ASSERT_EQUAL_UINT(2u, memory.write_attempts);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1e0), memory.write_addresses[0]);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1e2), memory.write_addresses[1]);
        TEST_ASSERT_EQUAL_HEX16(0u, memory.write_values[0]);
        TEST_ASSERT_EQUAL_HEX16(0u, memory.write_values[1]);
        owned_cpu_observation after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104), after.pc);
        TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x2714), after.sr);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1c0), after.address_registers[address_register]);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }

    /* Failure on the second operand word prevents both writes and commit. */
    memset(&memory, 0, sizeof(memory));
    create_cpu();
    const uint8_t program[] = {0x42u, 0xa8u, 0u, 0x20u};
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_state before;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
    before.address_registers[0] = UINT32_C(0x1c0);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));
    memory.fail_read_on = memory.reads + 4u;
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(24));
    TEST_ASSERT_EQUAL(OWNED_CPU_HOST_FAULT, result.reason);
    TEST_ASSERT_EQUAL_UINT64(0u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(0u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
    owned_cpu_destroy(cpu);
    cpu = NULL;

    /* Odd longword destinations enter vector 3 before any operand access. */
    memset(&memory, 0, sizeof(memory));
    create_cpu();
    const uint8_t odd_program[] = {0x42u, 0xa8u, 0u, 0x20u};
    set_vector(12u, UINT32_C(0x140));
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(odd_program, sizeof(odd_program)));
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
    before.address_registers[0] = UINT32_C(0x1c1);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));
    const size_t reads = memory.reads;
    result = owned_cpu_run(cpu, UINT64_C(50));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(50u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(0u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(4u, memory.reads - reads); /* opcode, displacement, vector */
    TEST_ASSERT_EQUAL_UINT(7u, memory.write_attempts); /* exception frame only */
    for (size_t i = 0u; i < memory.write_attempts; ++i) {
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x1e1), memory.write_addresses[i]);
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x1e3), memory.write_addresses[i]);
    }
    owned_cpu_observation after;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
    TEST_ASSERT_EQUAL_UINT8(3u, after.last_exception_vector);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x140), after.pc);
}

static void cmp_byte_absolute_long_neighbors_stay_unsupported(void) {
    static const struct { uint8_t program[6]; const char *name; } neighbors[] = {
        {{0xb0u, 0x38u, 0x01u, 0xe1u, 0u, 0u}, "CMP.B (xxx).W,D0"},
        {{0xb0u, 0xb9u, 0u, 0u, 0x01u, 0xe0u}, "CMP.L (xxx).L,D0"},
    };
    for (size_t i = 0u; i < sizeof(neighbors) / sizeof(neighbors[0]); ++i) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(neighbors[i].program, 6u));
        owned_cpu_observation before, after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &before));
        const size_t reads = memory.reads;
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(16));
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason, neighbors[i].name);
        TEST_ASSERT_EQUAL_UINT64(0u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(0u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(1u, memory.reads - reads);
        TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
        TEST_ASSERT_EQUAL_HEX32(before.pc, after.pc);
        TEST_ASSERT_EQUAL_HEX16(before.sr, after.sr);
        for (unsigned r = 0u; r < 8u; ++r) {
            TEST_ASSERT_EQUAL_HEX32(before.data_registers[r], after.data_registers[r]);
            TEST_ASSERT_EQUAL_HEX32(before.address_registers[r], after.address_registers[r]);
        }
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* SUBQ.L #<1..8>,Dn (guest demanded, plan 05-25 rerun 20). PRM SUBQ,
 * pp. 4-181 to 4-182; MC68000 User's Manual Rev. 9.1 Table 8-5 (p. 8-5)
 * gives 8(1/0). The no-prefetch bus tally is one opcode read and no writes. */
static void subq_long_data_register_updates_result_flags_and_quick_count(void) {
    create_cpu();
    const uint8_t program[] = {
        0x53u, 0x80u, /* SUBQ.L #1,D0: signed overflow */
        0x70u, 0x00u, /* MOVEQ #0,D0 */
        0x53u, 0x80u, /* SUBQ.L #1,D0: borrow */
        0x70u, 0x08u, /* MOVEQ #8,D0 */
        0x51u, 0x80u}; /* SUBQ.L #8,D0: encoded quick zero */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.data_registers[0] = UINT32_C(0x80000000);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));
    const size_t reads_before = memory.reads;
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(8));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(8u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x7fffffff), observation.data_registers[0]);
    TEST_ASSERT((observation.sr & UINT16_C(0x0010)) == 0u); /* X */
    TEST_ASSERT((observation.sr & UINT16_C(0x0008)) == 0u); /* N */
    TEST_ASSERT((observation.sr & UINT16_C(0x0004)) == 0u); /* Z */
    TEST_ASSERT((observation.sr & UINT16_C(0x0002)) != 0u); /* V */
    TEST_ASSERT((observation.sr & UINT16_C(0x0001)) == 0u); /* C */

    result = owned_cpu_run(cpu, UINT64_C(4));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(0u, observation.data_registers[0]);
    result = owned_cpu_run(cpu, UINT64_C(8));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0xffffffff), observation.data_registers[0]);
    TEST_ASSERT((observation.sr & UINT16_C(0x0010)) != 0u); /* X */
    TEST_ASSERT((observation.sr & UINT16_C(0x0008)) != 0u); /* N */
    TEST_ASSERT((observation.sr & UINT16_C(0x0004)) == 0u); /* Z */
    TEST_ASSERT((observation.sr & UINT16_C(0x0002)) == 0u); /* V */
    TEST_ASSERT((observation.sr & UINT16_C(0x0001)) != 0u); /* C */

    result = owned_cpu_run(cpu, UINT64_C(4));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(8u, observation.data_registers[0]);
    result = owned_cpu_run(cpu, UINT64_C(8));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(5u, memory.reads - reads_before);
    TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(0u, observation.data_registers[0]);
    TEST_ASSERT((observation.sr & UINT16_C(0x0010)) == 0u); /* X */
    TEST_ASSERT((observation.sr & UINT16_C(0x0008)) == 0u); /* N */
    TEST_ASSERT((observation.sr & UINT16_C(0x0004)) != 0u); /* Z */
    TEST_ASSERT((observation.sr & UINT16_C(0x0002)) == 0u); /* V */
    TEST_ASSERT((observation.sr & UINT16_C(0x0001)) == 0u); /* C */

    static const struct {
        uint8_t program[2];
        const char *name;
    } neighbors[] = {
        {{0x53u, 0x90u}, "SUBQ.L #1,(A0)"},
        {{0x53u, 0x88u}, "SUBQ.L #1,A0"},
    };
    for (size_t index = 0u; index < sizeof(neighbors) / sizeof(neighbors[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(neighbors[index].program, 2u));
        result = owned_cpu_run(cpu, UINT64_C(8));
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason,
                                  neighbors[index].name);
        TEST_ASSERT_EQUAL_UINT_MESSAGE(0u, memory.write_attempts, neighbors[index].name);
        TEST_ASSERT_EQUAL_UINT64_MESSAGE(0u, result.instructions, neighbors[index].name);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* SUBQ.B #<1..8>,Dn (05-27 rerun 40). PRM SUBQ pp. 4-181 to 4-182:
 * subtraction sets X/N/Z/V/C, with X receiving the borrow. UM Rev. 9.1
 * Table 8-5 p. 8-5 gives byte/word Dn quick arithmetic 4(1/0). No-prefetch
 * bus tally: one opcode word read and no writes. */
static void subq_byte_data_register_updates_result_and_flags_in_4_cycles(void) {
    static const struct { uint8_t destination, quick, result; uint16_t flags; } cases[] = {
        {1u, 1u, 0u, 0x0004u}, {2u, 2u, 0u, 0x0004u},
        {3u, 3u, 0u, 0x0004u}, {4u, 4u, 0u, 0x0004u},
        {5u, 5u, 0u, 0x0004u}, {6u, 6u, 0u, 0x0004u},
        {7u, 7u, 0u, 0x0004u}, {8u, 8u, 0u, 0x0004u},
        {0x80u, 1u, 0x7fu, 0x0002u}, {0u, 1u, 0xffu, 0x0019u},
        {0u, 8u, 0xf8u, 0x0019u},
    };
    for (unsigned reg = 0u; reg < 8u; ++reg) {
        for (unsigned x = 0u; x < 2u; ++x) {
            for (size_t c = 0u; c < sizeof(cases) / sizeof(cases[0]); ++c) {
                memset(&memory, 0, sizeof(memory));
                create_cpu();
                uint8_t program[2];
                size_t length = 0u;
                const unsigned encoded_quick = cases[c].quick & 7u;
                emit_word(program, &length, (uint16_t)(
                    UINT16_C(0x5100) | (encoded_quick << 9) | reg));
                TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, length));
                owned_cpu_state before;
                TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
                for (unsigned i = 0u; i < 8u; ++i)
                    before.data_registers[i] = UINT32_C(0xaabbcc00) | i;
                before.data_registers[reg] =
                    UINT32_C(0xaabbcc00) | cases[c].destination;
                before.sr = (uint16_t)(0x270fu | (x << 4));
                TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));
                const size_t reads_before = memory.reads;
                owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(4));
                TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
                TEST_ASSERT_EQUAL_UINT64(4u, result.elapsed_cycles);
                TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
                TEST_ASSERT_EQUAL_UINT(1u, memory.reads - reads_before);
                TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
                TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
                owned_cpu_observation observation;
                TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
                TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102), observation.pc);
                TEST_ASSERT_EQUAL_HEX16((uint16_t)(0x2700u | cases[c].flags),
                                        observation.sr);
                for (unsigned i = 0u; i < 8u; ++i) {
                    const uint32_t expected = i == reg
                        ? (UINT32_C(0xaabbcc00) | cases[c].result)
                        : before.data_registers[i];
                    TEST_ASSERT_EQUAL_HEX32(expected, observation.data_registers[i]);
                    TEST_ASSERT_EQUAL_HEX32(before.address_registers[i],
                                            observation.address_registers[i]);
                }
                owned_cpu_destroy(cpu);
                cpu = NULL;
            }
        }
    }
}

static void subq_byte_data_register_neighbors_stay_unsupported(void) {
    static const struct { uint8_t program[2]; const char *name; } neighbors[] = {
        {{0x51u, 0x10u}, "SUBQ.B #1,(A0)"},
        {{0x51u, 0x18u}, "SUBQ.B #1,(A0)+"},
        {{0x51u, 0x08u}, "SUBQ.B #1,A0 (illegal byte size)"},
        {{0x53u, 0x48u}, "SUBQ.W #1,A0"},
    };
    for (size_t i = 0u; i < sizeof(neighbors) / sizeof(neighbors[0]); ++i) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(neighbors[i].program, 2u));
        owned_cpu_observation before, after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &before));
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(8));
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason,
                                  neighbors[i].name);
        TEST_ASSERT_EQUAL_UINT64(0u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(0u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
        TEST_ASSERT_EQUAL_HEX32(before.pc, after.pc);
        TEST_ASSERT_EQUAL_HEX16(before.sr, after.sr);
        for (unsigned r = 0u; r < 8u; ++r) {
            TEST_ASSERT_EQUAL_HEX32(before.data_registers[r], after.data_registers[r]);
            TEST_ASSERT_EQUAL_HEX32(before.address_registers[r], after.address_registers[r]);
        }
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

/* Guest-observed encoding (05-02): SUBQ.W #1..8,Dn. */
static void subq_word_data_register_updates_all_registers_and_flags(void) {
    static const uint16_t values[8] = {
        UINT16_C(0x0000), UINT16_C(0x0001), UINT16_C(0x0008), UINT16_C(0x7fff),
        UINT16_C(0x8000), UINT16_C(0x8001), UINT16_C(0xffff), UINT16_C(0x1234)};
    for (unsigned reg = 0u; reg < 8u; ++reg) {
        for (unsigned quick = 1u; quick <= 8u; ++quick) {
            memset(&memory, 0, sizeof(memory));
            create_cpu();
            uint8_t program[2];
            size_t length = 0u;
            const unsigned encoded_quick = quick & 7u;
            emit_word(program, &length, (uint16_t)(
                UINT16_C(0x5140) | (encoded_quick << 9) | reg));
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, length));
            owned_cpu_state state;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
            for (unsigned i = 0u; i < 8u; ++i)
                state.data_registers[i] = UINT32_C(0xa55a1000) | i;
            const uint16_t destination = values[(reg + quick - 1u) % 8u];
            state.data_registers[reg] = UINT32_C(0xa55a0000) | destination;
            state.sr = UINT16_C(0x271f);
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));

            const size_t reads_before = memory.reads;
            owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(4));
            TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
            TEST_ASSERT_EQUAL_UINT64(4u, result.elapsed_cycles);
            TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
            TEST_ASSERT_EQUAL_UINT(1u, memory.reads - reads_before);
            TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
            TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);

            const uint16_t operand = (uint16_t)quick;
            const uint16_t value = (uint16_t)(destination - operand);
            uint16_t expected_flags = UINT16_C(0x2700);
            if (value == 0u) expected_flags |= UINT16_C(0x0004);
            if ((value & UINT16_C(0x8000)) != 0u) expected_flags |= UINT16_C(0x0008);
            if (((destination ^ operand) & (destination ^ value) &
                 UINT16_C(0x8000)) != 0u) expected_flags |= UINT16_C(0x0002);
            if (destination < operand) expected_flags |= UINT16_C(0x0011);

            owned_cpu_observation observation;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
            TEST_ASSERT_EQUAL_HEX16(expected_flags, observation.sr);
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102), observation.pc);
            for (unsigned i = 0u; i < 8u; ++i) {
                const uint32_t expected = i == reg
                    ? (UINT32_C(0xa55a0000) | value)
                    : state.data_registers[i];
                TEST_ASSERT_EQUAL_HEX32(expected, observation.data_registers[i]);
                TEST_ASSERT_EQUAL_HEX32(state.address_registers[i],
                                        observation.address_registers[i]);
            }
            owned_cpu_destroy(cpu);
            cpu = NULL;
        }
    }
}

static void subq_word_data_register_neighbors_stay_unsupported(void) {
    static const struct { uint8_t program[2]; const char *name; } neighbors[] = {
        {{0x53u, 0x10u}, "SUBQ.B #1,(A0)"},
        {{0x53u, 0x50u}, "SUBQ.W #1,(A0)"},
        {{0x53u, 0x88u}, "SUBQ.L #1,A0"},
    };
    for (size_t i = 0u; i < sizeof(neighbors) / sizeof(neighbors[0]); ++i) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          reset_with_program(neighbors[i].program, 2u));
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(8));
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason,
                                  neighbors[i].name);
        TEST_ASSERT_EQUAL_UINT_MESSAGE(0u, memory.write_attempts,
                                       neighbors[i].name);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

static void addq_long_selects_each_data_register(void) {
    create_cpu();
    uint8_t program[8u * 4u];
    size_t length = 0u;
    for (unsigned reg = 0u; reg < 8u; ++reg) {
        emit_word(program, &length, (uint16_t)(UINT16_C(0x7000) | (uint16_t)(reg << 9)));
    }
    for (unsigned reg = 0u; reg < 8u; ++reg) {
        emit_word(program, &length, (uint16_t)(UINT16_C(0x5280) | (uint16_t)reg));
    }
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, length));
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(96));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(16u, result.instructions);
    TEST_ASSERT_EQUAL_UINT64(96u, result.elapsed_cycles);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    for (unsigned reg = 0u; reg < 8u; ++reg) {
        TEST_ASSERT_EQUAL_UINT32(1u, observation.data_registers[reg]);
    }
}

static void sampled_words_add_into_marker_and_store_with_word_semantics(void) {
    create_cpu();
    memory.rom[0x1f0] = 0xff;
    memory.rom[0x1f1] = 0xf0;
    memory.rom[0x1f2] = 0x00;
    memory.rom[0x1f3] = 0x20;
    const uint8_t program[] = {
        0x70, 0xff,                         /* MOVEQ #-1,D0 */
        0x72, 0xff,                         /* MOVEQ #-1,D1 */
        0x30, 0x39, 0x00, 0x00, 0x01, 0xf0, /* MOVE.W ($1f0).L,D0 */
        0x32, 0x39, 0x00, 0x00, 0x01, 0xf2, /* MOVE.W ($1f2).L,D1 */
        0xd2, 0x40,                         /* ADD.W D0,D1 */
        0x33, 0xc1, 0x00, 0x00, 0x01, 0xf4, /* MOVE.W D1,($1f4).L */
    };
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(44));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(44u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(5u, result.instructions);

    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0xffffffF0), observation.data_registers[0]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0xffff0010), observation.data_registers[1]);
    TEST_ASSERT_BITS_HIGH(0x0011u, observation.sr); /* carry also sets extend */
    TEST_ASSERT_BITS_LOW(0x000eu, observation.sr);
    result = owned_cpu_run(cpu, UINT64_C(16));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(16u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_BITS_HIGH(0x0010u, observation.sr); /* MOVE.W preserves X */
    TEST_ASSERT_BITS_LOW(0x000fu, observation.sr);
    TEST_ASSERT_EQUAL_UINT(1u, memory.write_attempts);
    TEST_ASSERT_EQUAL_HEX32(0x1f4u, memory.write_addresses[0]);
    TEST_ASSERT_EQUAL_UINT16(0x0010u, memory.write_values[0]);
}

static void addq_long_reports_signed_positive_overflow(void) {
    create_cpu();
    const uint8_t program[] = {0x52, 0x80}; /* ADDQ.L #1,D0 */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      owned_cpu_test_seed_data_register(cpu, 0u, UINT32_C(0x7fffffff)));
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(8));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(8u, result.elapsed_cycles);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x80000000), observation.data_registers[0]);
    TEST_ASSERT_BITS_HIGH(0x000au, observation.sr);
    TEST_ASSERT_BITS_LOW(0x0015u, observation.sr);
}

static void move_long_uses_each_data_register_and_ordered_words(void) {
    create_cpu();
    uint8_t program[8u * 2u + 8u * 6u];
    size_t length = 0u;
    for (unsigned reg = 0u; reg < 8u; ++reg) {
        emit_word(program, &length, (uint16_t)(UINT16_C(0x7000) | (uint16_t)(reg << 9) |
                                               (uint16_t)(reg + 1u)));
    }
    for (unsigned reg = 0u; reg < 8u; ++reg) {
        emit_word(program, &length, (uint16_t)(UINT16_C(0x23c0) | (uint16_t)reg));
        uint32_t destination = UINT32_C(0x1000) + (uint32_t)(reg * 4u);
        emit_word(program, &length, (uint16_t)(destination >> 16));
        emit_word(program, &length, (uint16_t)destination);
    }
    TEST_ASSERT_EQUAL_UINT(sizeof(program), length);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, length));
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(192));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(16u, result.instructions);
    TEST_ASSERT_EQUAL_UINT64(192u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT(16u, memory.successful_writes);
    for (unsigned reg = 0u; reg < 8u; ++reg) {
        uint32_t destination = UINT32_C(0x1000) + (uint32_t)(reg * 4u);
        size_t event = (size_t)(reg * 2u);
        TEST_ASSERT_EQUAL_HEX32(destination, memory.write_addresses[event]);
        TEST_ASSERT_EQUAL_UINT16(0u, memory.write_values[event]);
        TEST_ASSERT_EQUAL_HEX32(destination + 2u, memory.write_addresses[event + 1u]);
        TEST_ASSERT_EQUAL_UINT16((uint16_t)(reg + 1u), memory.write_values[event + 1u]);
    }
}

/* MOVE.L An,(xxx).L is guest-observed. The MC68000 UM Rev. 9.1 Table 8-3
 * gives 20(3/2), matching three instruction/address reads and two writes. */
static void move_long_address_register_to_absolute_long_writes_two_words(void) {
    static const uint32_t values[8] = {
        UINT32_C(0x80000000), UINT32_C(0x00000000), UINT32_C(0x00000001),
        UINT32_C(0xffffffff), UINT32_C(0x12345678), UINT32_C(0x7fffffff),
        UINT32_C(0xf0f0f0f0), UINT32_C(0x5555aaaa)};
    create_cpu();
    uint8_t program[8u * 6u];
    size_t length = 0u;
    for (unsigned reg = 0u; reg < 8u; ++reg) {
        emit_word(program, &length,
                  (uint16_t)(UINT16_C(0x23c8) | (uint16_t)reg));
        const uint32_t destination = UINT32_C(0x180) + (uint32_t)(reg * 4u);
        emit_word(program, &length, (uint16_t)(destination >> 16));
        emit_word(program, &length, (uint16_t)destination);
    }
    TEST_ASSERT_EQUAL_UINT(sizeof(program), length);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, length));

    owned_cpu_state seeded;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &seeded));
    for (unsigned reg = 0u; reg < 8u; ++reg) {
        seeded.address_registers[reg] = values[reg];
    }
    seeded.ssp = values[7];
    seeded.sr = UINT16_C(0x2710);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &seeded));

    for (unsigned reg = 0u; reg < 8u; ++reg) {
        const size_t reads_before = memory.reads;
        const size_t writes_before = memory.write_attempts;
        const uint32_t instruction_address = UINT32_C(0x100) + (uint32_t)(reg * 6u);
        const uint32_t destination = UINT32_C(0x180) + (uint32_t)(reg * 4u);
        const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(20));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(20u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(3u, memory.reads - reads_before);
        TEST_ASSERT_EQUAL_HEX32(instruction_address,
                                memory.read_addresses[reads_before]);
        TEST_ASSERT_EQUAL_HEX32(instruction_address + 2u,
                                memory.read_addresses[reads_before + 1u]);
        TEST_ASSERT_EQUAL_HEX32(instruction_address + 4u,
                                memory.read_addresses[reads_before + 2u]);
        TEST_ASSERT_EQUAL_UINT(2u, memory.write_attempts - writes_before);
        TEST_ASSERT_EQUAL_HEX32(destination, memory.write_addresses[writes_before]);
        TEST_ASSERT_EQUAL_UINT16((uint16_t)(values[reg] >> 16),
                                 memory.write_values[writes_before]);
        TEST_ASSERT_EQUAL_HEX32(destination + 2u,
                                memory.write_addresses[writes_before + 1u]);
        TEST_ASSERT_EQUAL_UINT16((uint16_t)values[reg],
                                 memory.write_values[writes_before + 1u]);

        owned_cpu_observation observation;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
        TEST_ASSERT_EQUAL_HEX32(values[reg], observation.address_registers[reg]);
        TEST_ASSERT_EQUAL_HEX32(values[7], observation.ssp);
        TEST_ASSERT_BITS_HIGH(0x0010u, observation.sr); /* X is preserved. */
        TEST_ASSERT_BITS_LOW(0x0003u, observation.sr); /* V/C are cleared. */
        if ((values[reg] & UINT32_C(0x80000000)) != 0u) {
            TEST_ASSERT_BITS_HIGH(0x0008u, observation.sr);
            TEST_ASSERT_BITS_LOW(0x0004u, observation.sr);
        } else if (values[reg] == 0u) {
            TEST_ASSERT_BITS_HIGH(0x0004u, observation.sr);
            TEST_ASSERT_BITS_LOW(0x0008u, observation.sr);
        } else {
            TEST_ASSERT_BITS_LOW(0x000cu, observation.sr);
        }
    }
}

static void move_long_address_register_to_absolute_long_alignment_and_neighbors(void) {
    setUp();
    create_cpu();
    set_vector(12u, UINT32_C(0x140));
    const uint8_t odd_destination[] = {
        0x23u, 0xcfu, 0x00u, 0x00u, 0x01u, 0xf1u}; /* MOVE.L A7,$1f1 */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      reset_with_program(odd_destination, sizeof(odd_destination)));
    const size_t reads_before = memory.reads;
    const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(50));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    owned_cpu_observation after;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
    TEST_ASSERT_EQUAL_UINT8(3u, after.last_exception_vector);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x140), after.pc);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1ff2), after.address_registers[7]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1ff2), after.ssp);
    TEST_ASSERT_EQUAL_UINT(5u, memory.reads - reads_before);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100), memory.read_addresses[reads_before]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102), memory.read_addresses[reads_before + 1u]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104), memory.read_addresses[reads_before + 2u]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(12), memory.read_addresses[reads_before + 3u]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(14), memory.read_addresses[reads_before + 4u]);
    for (size_t write = 0u; write < memory.write_attempts && write < MAX_WRITES; ++write) {
        TEST_ASSERT_NOT_EQUAL(UINT32_C(0x01f1), memory.write_addresses[write]);
    }
    tearDown();

    static const uint16_t neighbors[] = {
        UINT16_C(0x23d0), /* MOVE.L An,(An) */
        UINT16_C(0x21c8), /* MOVE.L An,(xxx).W */
    };
    for (size_t index = 0u; index < sizeof(neighbors) / sizeof(neighbors[0]); ++index) {
        setUp();
        create_cpu();
        uint8_t program[2];
        size_t length = 0u;
        emit_word(program, &length, neighbors[index]);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, length));
        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
        const owned_cpu_run_result unsupported = owned_cpu_run(cpu, UINT64_C(32));
        TEST_ASSERT_EQUAL(OWNED_CPU_UNSUPPORTED_OPCODE, unsupported.reason);
        TEST_ASSERT_EQUAL_HEX16(neighbors[index], unsupported.instruction_register);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        owned_cpu_state unchanged;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &unchanged));
        for (unsigned reg = 0u; reg < 8u; ++reg) {
            TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg],
                                    unchanged.address_registers[reg]);
        }
        tearDown();
    }
}

static void move_long_clears_nzvc_and_preserves_x(void) {
    create_cpu();
    const uint8_t program[] = {
        0x70, 0xff,             /* MOVEQ #-1,D0 sets N. */
        0x52, 0x80,             /* ADDQ.L #1,D0 sets X, C and Z. */
        0x23, 0xc0, 0x00, 0x00, 0x10, 0x00,
    };
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(32));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(3u, result.instructions);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(0u, observation.data_registers[0]);
    TEST_ASSERT_BITS_HIGH(0x0014u, observation.sr);
    TEST_ASSERT_BITS_LOW(0x000bu, observation.sr);
    TEST_ASSERT_EQUAL_UINT(2u, memory.successful_writes);
}

static void stop_loads_sr_and_switches_to_the_selected_stack_bank(void) {
    create_cpu();
    const uint8_t program[] = {0x4e, 0x72, 0x00, 0x00};
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(4));
    TEST_ASSERT_EQUAL(OWNED_CPU_STOPPED, result.reason);
    TEST_ASSERT_EQUAL_UINT64(4u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL_HEX32(0x104u, result.pc);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX16(0u, observation.sr);
    TEST_ASSERT_EQUAL_HEX32(0x2000u, observation.ssp);
    TEST_ASSERT_EQUAL_HEX32(0u, observation.address_registers[7]);
    TEST_ASSERT_EQUAL_UINT8(1u, observation.stopped);
}

static void unsupported_modes_and_illegal_word_report_pc_and_ir(void) {
    create_cpu();
    const uint8_t unsupported_move[] = {
        0x2b, 0x83, 0x27, 0x08 /* MOVE.L D3,(d8,A5,Xn) with reserved extension bits */
    };
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(unsupported_move, sizeof(unsupported_move)));
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(4));
    TEST_ASSERT_EQUAL(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason);
    TEST_ASSERT_EQUAL_HEX32(0x100u, result.fault_pc);
    TEST_ASSERT_EQUAL_HEX16(0x2b83u, result.instruction_register);

    const uint8_t unsupported_rtr[] = {0x4e, 0x77};
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      reset_with_program(unsupported_rtr, sizeof(unsupported_rtr)));
    result = owned_cpu_run(cpu, UINT64_C(20));
    TEST_ASSERT_EQUAL(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason);
    TEST_ASSERT_EQUAL_HEX16(0x4e77u, result.instruction_register);

    /* Control moved from LEA (d16,PC),An (admitted by plan 05-21) to the
     * still-unsupported LEA (d8,PC,Xn),An. */
    const uint8_t unsupported_lea_mode[] = {0x41, 0xfb, 0x00, 0x04};
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      reset_with_program(unsupported_lea_mode, sizeof(unsupported_lea_mode)));
    result = owned_cpu_run(cpu, UINT64_C(12));
    TEST_ASSERT_EQUAL(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason);
    TEST_ASSERT_EQUAL_HEX16(0x41fbu, result.instruction_register);

    const uint8_t unsupported_move_byte_absolute_word[] = {
        0x13, 0xf8, 0x01, 0x20};
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(
        unsupported_move_byte_absolute_word, sizeof(unsupported_move_byte_absolute_word)));
    result = owned_cpu_run(cpu, UINT64_C(20));
    TEST_ASSERT_EQUAL(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason);
    TEST_ASSERT_EQUAL_HEX16(0x13f8u, result.instruction_register);

    const uint8_t guest_illegal[] = {0x4a, 0xfc};
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(guest_illegal, sizeof(guest_illegal)));
    result = owned_cpu_run(cpu, UINT64_C(4));
    TEST_ASSERT_EQUAL(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason);
    TEST_ASSERT_EQUAL_UINT64(0u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(0u, result.instructions);
    TEST_ASSERT_EQUAL_HEX32(0x100u, result.pc);
    TEST_ASSERT_EQUAL_HEX32(0x100u, result.fault_pc);
    TEST_ASSERT_EQUAL_HEX16(0x4afcu, result.instruction_register);
    TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
    owned_cpu_observation rejected;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &rejected));
    TEST_ASSERT_EQUAL_UINT8(0u, rejected.last_exception_vector);
    TEST_ASSERT_EQUAL_UINT64(0u, rejected.exception_cycles);
    TEST_ASSERT_EQUAL_HEX32(0x2000u, rejected.address_registers[7]);

    const uint8_t unsupported_moveq[] = {0x71, 0x00};
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(unsupported_moveq, sizeof(unsupported_moveq)));
    result = owned_cpu_run(cpu, UINT64_C(4));
    TEST_ASSERT_EQUAL(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason);
    TEST_ASSERT_EQUAL_HEX32(0x100u, result.fault_pc);
    TEST_ASSERT_EQUAL_HEX16(0x7100u, result.instruction_register);
}

static void odd_reset_vectors_and_odd_store_are_explicit(void) {
    create_cpu();
    set_vector(4u, UINT32_C(0x101));
    TEST_ASSERT_EQUAL(OWNED_CPU_ADDRESS_ERROR, owned_cpu_reset(cpu));
    set_vector(4u, UINT32_C(0x100));
    set_vector(0u, UINT32_C(0x2001));
    TEST_ASSERT_EQUAL(OWNED_CPU_ADDRESS_ERROR, owned_cpu_reset(cpu));

    set_vector(0u, UINT32_C(0x2000));
    const uint8_t odd_store[] = {0x70, 0x01, 0x23, 0xc0, 0x00, 0x00, 0x10, 0x01};
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(odd_store, sizeof(odd_store)));
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(54));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(54u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL_HEX32(0x102u, result.fault_pc);
    TEST_ASSERT_EQUAL_HEX16(0x23c0u, result.instruction_register);
    TEST_ASSERT_EQUAL_UINT(7u, memory.write_attempts);
    TEST_ASSERT_EQUAL_HEX32(0x1ffcu, memory.write_addresses[0]);
    TEST_ASSERT_EQUAL_HEX32(0x1ffeu, memory.write_addresses[1]);
    TEST_ASSERT_EQUAL_HEX32(0x1ffau, memory.write_addresses[2]);
    TEST_ASSERT_EQUAL_HEX32(0x1ff8u, memory.write_addresses[3]);
    TEST_ASSERT_EQUAL_HEX32(0x1ff4u, memory.write_addresses[4]);
    TEST_ASSERT_EQUAL_HEX32(0x1ff6u, memory.write_addresses[5]);
    TEST_ASSERT_EQUAL_HEX32(0x1ff2u, memory.write_addresses[6]);

    memory.write_attempts = 0u;
    const uint8_t odd_immediate_store[] = {
        0x33, 0xfc, 0x12, 0x34, 0x00, 0x00, 0x10, 0x01};
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      reset_with_program(odd_immediate_store, sizeof(odd_immediate_store)));
    result = owned_cpu_run(cpu, UINT64_C(50));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(50u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(0u, result.instructions);
    TEST_ASSERT_EQUAL_HEX32(0x100u, result.fault_pc);
    TEST_ASSERT_EQUAL_HEX16(0x33fcu, result.instruction_register);
    TEST_ASSERT_EQUAL_UINT(7u, memory.write_attempts);
    TEST_ASSERT_NOT_EQUAL(UINT32_C(0x1001), memory.write_addresses[0]);
}

static void incomplete_extension_fetch_becomes_terminal_host_fault(void) {
    create_cpu();
    set_vector(4u, UINT32_C(0x1fc));
    memory.rom[0x1fcu] = 0x23;
    memory.rom[0x1fdu] = 0xc0;
    memory.rom[0x1feu] = 0x00;
    memory.rom[0x1ffu] = 0x00;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_reset(cpu));
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(100));
    TEST_ASSERT_EQUAL(OWNED_CPU_HOST_FAULT, result.reason);
    TEST_ASSERT_EQUAL_HEX32(0x1fcu, result.fault_pc);
    TEST_ASSERT_EQUAL_HEX16(0x23c0u, result.instruction_register);
    size_t reads_after_fault = memory.reads;
    result = owned_cpu_run(cpu, UINT64_C(100));
    TEST_ASSERT_EQUAL(OWNED_CPU_HOST_FAULT, result.reason);
    TEST_ASSERT_EQUAL_UINT(reads_after_fault, memory.reads);
}

static void write_fault_keeps_the_successful_first_word(void) {
    create_cpu();
    const uint8_t program[] = {0x70, 0x01, 0x23, 0xc0, 0x00, 0x00, 0x10, 0x00};
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    memory.fail_write_on = 2u;
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(100));
    TEST_ASSERT_EQUAL(OWNED_CPU_HOST_FAULT, result.reason);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL_UINT64(4u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT(2u, memory.write_attempts);
    TEST_ASSERT_EQUAL_UINT(1u, memory.successful_writes);
    TEST_ASSERT_EQUAL_HEX32(0x1000u, memory.write_addresses[0]);
    TEST_ASSERT_EQUAL_HEX32(0x1002u, memory.write_addresses[1]);
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_HOST_FAULT, owned_cpu_observe(cpu, &observation));
}

static void absolute_long_second_word_wraps_in_defined_unsigned_space(void) {
    create_cpu();
    const uint8_t program[] = {
        0x70, 0x01,
        0x23, 0xc0, 0xff, 0xff, 0xff, 0xfe,
    };
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(24));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(2u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(2u, memory.successful_writes);
    TEST_ASSERT_EQUAL_HEX32(0x00fffffeu, memory.write_addresses[0]);
    TEST_ASSERT_EQUAL_HEX32(0u, memory.write_addresses[1]);
    TEST_ASSERT_EQUAL_UINT16(0u, memory.write_values[0]);
    TEST_ASSERT_EQUAL_UINT16(1u, memory.write_values[1]);
}

static void jmp_absolute_long_sets_next_pc_without_fetching_target(void) {
    create_cpu();
    const uint8_t program[] = {0x4e, 0xf9, 0x00, 0x00, 0x01, 0x20};
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    const size_t reads_after_reset = memory.reads;
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(12));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(12u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
    TEST_ASSERT_EQUAL_HEX32(0x120u, result.pc);
    TEST_ASSERT_EQUAL_UINT(reads_after_reset + 3u, memory.reads);
}

static void program_counter_keeps_logical_high_byte_while_bus_masks_to_24_bits(void) {
    create_cpu();
    const uint8_t program[] = {0x70, 0x01};
    set_vector(4u, UINT32_C(0x12000100));
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_observation observation;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_HEX32(0x12000100u, observation.pc);
    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(4));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_HEX32(0x12000102u, result.pc);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &observation));
    TEST_ASSERT_EQUAL_UINT32(1u, observation.data_registers[0]);
}

static void model_allocator_irq_and_invalid_budget_reject_without_side_effects(void) {
    create_cpu();
    const uint8_t program[] = {0x70, 0x01};
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_observation before;
    owned_cpu_observation after;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &before));
    size_t reads_before = memory.reads;
    size_t writes_before = memory.write_attempts;
    owned_cpu_run_result result = owned_cpu_run(cpu, OWNED_CPU_MAX_CYCLE_BUDGET + UINT64_C(1));
    TEST_ASSERT_EQUAL(OWNED_CPU_INVALID_ARGUMENT, result.reason);
    TEST_ASSERT_EQUAL(OWNED_CPU_INVALID_ARGUMENT, owned_cpu_set_irq(cpu, 8u));
    TEST_ASSERT_EQUAL_UINT(reads_before, memory.reads);
    TEST_ASSERT_EQUAL_UINT(writes_before, memory.write_attempts);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
    TEST_ASSERT_EQUAL_INT(0, memcmp(&before, &after, sizeof(before)));

    owned_cpu *rejected = cpu;
    owned_cpu_bus bus = {&memory, read_guest_word, write_guest_word, write_guest_byte, read_guest_byte};
    owned_cpu_allocator allocator = {NULL, allocate_memory, release_memory};
    TEST_ASSERT_EQUAL(OWNED_CPU_UNSUPPORTED_MODEL,
                      owned_cpu_create(UINT32_C(68010), bus, allocator, &rejected));
    TEST_ASSERT_NULL(rejected);
    rejected = cpu;
    allocator.allocate = fail_allocate;
    TEST_ASSERT_EQUAL(OWNED_CPU_ALLOCATION_FAILURE,
                      owned_cpu_create(OWNED_CPU_MODEL_MC68000, bus, allocator, &rejected));
    TEST_ASSERT_NULL(rejected);
    rejected = cpu;
    bus.write16 = NULL;
    allocator.allocate = allocate_memory;
    TEST_ASSERT_EQUAL(OWNED_CPU_INVALID_ARGUMENT,
                      owned_cpu_create(OWNED_CPU_MODEL_MC68000, bus, allocator, &rejected));
    TEST_ASSERT_NULL(rejected);

    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_set_irq(cpu, 3u));
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
    TEST_ASSERT_EQUAL_UINT8(3u, after.irq_level);
    TEST_ASSERT_EQUAL_UINT8(0u, after.irq7_pending);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_set_irq(cpu, 7u));
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
    TEST_ASSERT_EQUAL_UINT8(1u, after.irq7_pending);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_set_irq(cpu, 7u));
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_set_irq(cpu, 0u));
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
    TEST_ASSERT_EQUAL_UINT8(1u, after.irq7_pending);
}

/* Plan 05-19 stack-bank regressions. M68000 PRM section 2: A7 is the active
 * stack pointer (SR.S selects the supervisor or user pointer). Every
 * admitted instruction that writes an address register must keep the active
 * banked pointer equal to A7, leave the inactive bank alone, and never touch
 * either bank when it writes A0-A6. JSR/BSR pushes and RTS pops use the
 * active (user or supervisor) stack; only exception frames force the
 * supervisor stack. Clocks and bus counts are covered by the cases above. */
typedef struct {
    const char *name;
    uint16_t opcode;
    int register_shift;      /* position of the tested An field, or -1 */
    uint16_t extension[2];
    size_t extension_count;
    int mask_from_register;  /* MOVEM list selects the tested An */
    uint32_t expected_a7;    /* result when the tested register is A7 */
    uint32_t expected_a3;    /* result when the tested register is A3 */
    int stack_based;         /* RTS/JSR/BSR: no register field */
} a7_case;

enum {
    A7_START = 0x140,
    A7_ACTIVE_CONTROL = 0x1e0,
    A7_INACTIVE = 0x1f0
};

static void a7_case_run(const a7_case *item, unsigned reg, int user_mode) {
    create_cpu();
    memory.rom[0x112 + 0] = 0x00; memory.rom[0x112 + 1] = 0x00;
    memory.rom[0x112 + 2] = 0x01; memory.rom[0x112 + 3] = 0x50;
    memory.rom[A7_START + 0] = 0x00; memory.rom[A7_START + 1] = 0x00;
    memory.rom[A7_START + 2] = 0x01; memory.rom[A7_START + 3] = 0x50;
    uint16_t words[4];
    size_t count = 0u;
    uint16_t opcode = item->opcode;
    if (item->register_shift >= 0) opcode |= (uint16_t)(reg << item->register_shift);
    words[count++] = opcode;
    for (size_t index = 0u; index < item->extension_count; ++index) {
        words[count++] = item->extension[index];
    }
    if (item->mask_from_register) words[1] = (uint16_t)(1u << (8u + reg));
    uint8_t program[8];
    size_t length = 0u;
    for (size_t index = 0u; index < count; ++index) emit_word(program, &length, words[index]);
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, length));

    owned_cpu_state state;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &state));
    state.address_registers[0] = UINT32_C(0x150);
    state.address_registers[1] = UINT32_C(0x140);
    state.address_registers[2] = UINT32_C(0x1a0);
    state.address_registers[3] = UINT32_C(0x1c0);
    state.address_registers[4] = UINT32_C(0x1c4);
    state.address_registers[5] = UINT32_C(0x1c8);
    state.address_registers[6] = UINT32_C(0x1cc);
    const uint32_t active_start = reg == 7u || item->stack_based ? (uint32_t)A7_START
                                                                 : (uint32_t)A7_ACTIVE_CONTROL;
    if (reg != 7u && !item->stack_based) state.address_registers[reg] = (uint32_t)A7_START;
    state.sr = user_mode ? UINT16_C(0x0000) : UINT16_C(0x2700);
    if (user_mode) {
        state.usp = active_start;
        state.ssp = (uint32_t)A7_INACTIVE;
    } else {
        state.ssp = active_start;
        state.usp = (uint32_t)A7_INACTIVE;
    }
    state.address_registers[7] = active_start;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &state));

    owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(1));
    TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_BUDGET, result.reason, item->name);
    TEST_ASSERT_EQUAL_UINT64_MESSAGE(1u, result.instructions, item->name);

    owned_cpu_state after;
    TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &after),
                              item->name);
    const uint32_t active_after = user_mode ? after.usp : after.ssp;
    const uint32_t inactive_after = user_mode ? after.ssp : after.usp;
    TEST_ASSERT_EQUAL_HEX32_MESSAGE(active_after, after.address_registers[7], item->name);
    if (item->stack_based) {
        const uint32_t expected = item->opcode == 0x4e75u ? active_start + 4u
                                                          : active_start - 4u;
        TEST_ASSERT_EQUAL_HEX32_MESSAGE(expected, active_after, item->name);
        TEST_ASSERT_EQUAL_HEX32_MESSAGE(A7_INACTIVE, inactive_after, item->name);
        TEST_ASSERT_EQUAL_HEX32_MESSAGE(0x1c0, after.address_registers[3], item->name);
    } else if (reg == 7u) {
        TEST_ASSERT_EQUAL_HEX32_MESSAGE(item->expected_a7, active_after, item->name);
        TEST_ASSERT_EQUAL_HEX32_MESSAGE(A7_INACTIVE, inactive_after, item->name);
    } else {
        TEST_ASSERT_EQUAL_HEX32_MESSAGE(item->expected_a3, after.address_registers[3],
                                        item->name);
        TEST_ASSERT_EQUAL_HEX32_MESSAGE(A7_ACTIVE_CONTROL, active_after, item->name);
        TEST_ASSERT_EQUAL_HEX32_MESSAGE(A7_INACTIVE, inactive_after, item->name);
    }
    /* A state captured after the instruction must restore into a fresh owner. */
    owned_cpu_destroy(cpu);
    cpu = NULL;
    create_cpu();
    TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &after), item->name);
}

static void address_register_writes_keep_the_active_stack_bank_consistent(void) {
    static const a7_case cases[] = {
        {"MOVE.L #imm,(An)+", 0x20fc, 9, {0xdead, 0xbeef}, 2, 0, 0x144, 0x144, 0},
        {"MOVEA.L A0,An", 0x2048, 9, {0}, 0, 0, 0x150, 0x150, 0},
        {"MOVEA.L Dn,An", 0x2040, 9, {0}, 0, 0, 0x0, 0x0, 0},
        {"MOVE.B (An)+,D0", 0x1018, 0, {0}, 0, 0, 0x142, 0x141, 0},
        {"MOVE.W (An)+,D0", 0x3018, 0, {0}, 0, 0, 0x142, 0x142, 0},
        {"MOVEA.L (An)+,A2", 0x2458, 0, {0}, 0, 0, 0x144, 0x144, 0},
        {"MOVEA.L (A1)+,An", 0x2059, 9, {0}, 0, 0, 0x150, 0x150, 0},
        {"MOVEA.L (d8,PC,D0.W),An", 0x207b, 9, {0x0010}, 1, 0, 0x150, 0x150, 0},
        {"MOVEM.L (An)+,D0", 0x4cd8, 0, {0x0001}, 1, 0, 0x144, 0x144, 0},
        {"MOVEM.L (A1)+,An", 0x4cd9, -1, {0}, 1, 1, 0x150, 0x150, 0},
        {"LEA (d16,A0),An", 0x41e8, 9, {0x0010}, 1, 0, 0x160, 0x160, 0},
        {"LEA abs.l,An", 0x41f9, 9, {0x0000, 0x0124}, 2, 0, 0x124, 0x124, 0},
        {"LEA (d16,PC),An", 0x41fa, 9, {0x0010}, 1, 0, 0x112, 0x112, 0},
        {"CMPM.B (An)+,(A1)+", 0xb308, 0, {0}, 0, 0, 0x142, 0x141, 0},
        {"CMPM.B (A0)+,(An)+", 0xb108, 9, {0}, 0, 0, 0x142, 0x141, 0},
        {"MOVEM.L D0,-(An)", 0x48e0, 0, {0x8000}, 1, 0, 0x13c, 0x13c, 0},
        {"MOVE.B (An)+,(A1)+", 0x12d8, 0, {0}, 0, 0, 0x142, 0x141, 0},
        {"MOVE.B (A0)+,(An)+", 0x10d8, 9, {0}, 0, 0, 0x142, 0x141, 0},
        {"MOVE.L D0,(An)+", 0x20c0, 9, {0}, 0, 0, 0x144, 0x144, 0},
        {"MOVE.W D0,(An)+", 0x30c0, 9, {0}, 0, 0, 0x142, 0x142, 0},
        {"ADDQ.L #4,An", 0x5888, 0, {0}, 0, 0, 0x144, 0x144, 0},
        {"RTS", 0x4e75, -1, {0}, 0, 0, 0, 0, 1},
        {"BSR.W", 0x6100, -1, {0x0010}, 1, 0, 0, 0, 1},
        {"JSR (A3)", 0x4e93, -1, {0}, 0, 0, 0, 0, 1},
        {"JSR abs.l", 0x4eb9, -1, {0x0000, 0x0150}, 2, 0, 0, 0, 1},
        {"JSR (d16,PC)", 0x4eba, -1, {0x0010}, 1, 0, 0, 0, 1},
    };
    for (size_t index = 0u; index < sizeof(cases) / sizeof(cases[0]); ++index) {
        for (int user_mode = 0; user_mode <= 1; ++user_mode) {
            setUp();
            a7_case_run(&cases[index], 7u, user_mode);
            tearDown();
            if (cases[index].stack_based) continue;
            setUp();
            a7_case_run(&cases[index], 3u, user_mode);
            tearDown();
        }
    }
}

/* CMPI.B #imm,(xxx).L (guest-demanded, plan 05-27 rerun 27). PRM CMPI
 * p. 4-79: destination minus immediate updates N/Z/V/C and preserves X; the
 * destination is unchanged. UM Rev. 9.1 Table 8-5 p. 8-5 gives 8(2/0)+ and
 * Table 8-1 p. 8-2 gives absolute-long byte/word EA 12(3/0), total 20(5/0).
 * This no-prefetch core reads opcode, immediate, two absolute-long extension
 * words, and one byte operand: five reads total, no writes. */
static void cmpi_byte_absolute_long_preserves_operand_and_sets_flags_in_20_cycles(void) {
    static const struct { uint8_t destination, immediate; uint16_t flags; } cases[] = {
        {0x44u, 0x44u, 0x0004u}, {0x00u, 0x01u, 0x0009u},
        {0x80u, 0x01u, 0x0002u}, {0x7fu, 0xffu, 0x000bu},
        {0x03u, 0x01u, 0x0000u},
    };
    for (unsigned x = 0u; x < 2u; ++x) {
        for (size_t index = 0u; index < sizeof(cases) / sizeof(cases[0]); ++index) {
            memset(&memory, 0, sizeof(memory));
            create_cpu();
            uint8_t program[8];
            size_t length = 0u;
            emit_word(program, &length, 0x0c39u); /* CMPI.B #imm,(xxx).L */
            emit_word(program, &length, (uint16_t)(0xaa00u | cases[index].immediate));
            emit_word(program, &length, 0x0000u);
            emit_word(program, &length, 0x01e1u); /* odd byte address is valid */
            memory.rom[0x1e1u] = cases[index].destination;
            memory.rom[0x1e2u] = 0x5au;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, length));
            owned_cpu_state before;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
            before.sr = (uint16_t)(0x270fu | (x << 4));
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));
            const size_t reads = memory.reads;
            owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(20));
            TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
            TEST_ASSERT_EQUAL_UINT64(20u, result.elapsed_cycles);
            TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
            TEST_ASSERT_EQUAL_UINT(4u, memory.reads - reads);
            TEST_ASSERT_EQUAL_UINT(1u, memory.byte_reads);
            TEST_ASSERT_EQUAL_HEX32(0x1e1u, memory.byte_read_addresses[0]);
            TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
            TEST_ASSERT_EQUAL_HEX8(cases[index].destination, memory.rom[0x1e1u]);
            TEST_ASSERT_EQUAL_HEX8(0x5au, memory.rom[0x1e2u]);
            owned_cpu_observation after;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
            TEST_ASSERT_EQUAL_HEX32(0x108u, after.pc);
            TEST_ASSERT_EQUAL_HEX16((uint16_t)(0x2700u | (x << 4) | cases[index].flags), after.sr);
            for (unsigned reg = 0u; reg < 8u; ++reg) {
                TEST_ASSERT_EQUAL_HEX32(before.data_registers[reg], after.data_registers[reg]);
                TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg], after.address_registers[reg]);
            }
            owned_cpu_destroy(cpu);
            cpu = NULL;
        }
    }
}

static void cmpi_byte_absolute_long_neighbors_stay_unsupported(void) {
    static const struct {
        uint8_t program[12];
        size_t length;
        const char *name;
    } neighbors[] = {
        {{0x0cu, 0x79u, 0x00u, 0x01u, 0x00u, 0x00u, 0x01u, 0xe0u}, 8u,
         "CMPI.W #imm,(xxx).L"},
        {{0x0cu, 0x50u, 0x00u, 0x01u}, 4u, "CMPI.W #imm,(A0)"},
    };
    for (size_t index = 0u; index < sizeof(neighbors) / sizeof(neighbors[0]); ++index) {
        assert_unobserved_encoding_has_no_side_effect(neighbors[index].program,
                                                      neighbors[index].length);
    }
}

/* Guest-observed BTST #imm,Dn. Motorola M68000 PRM BTST, p. 4-60: Dn is
 * tested as a 32-bit operand, the immediate bit number is modulo 32, and only
 * Z changes. MC68000 User's Manual Rev. 9.1 Table 8-4 (printed p. 8-4) gives
 * static BTST long-to-register 10(2/0). The no-prefetch core reads the opcode
 * and immediate extension (2 reads, 0 writes), matching the cited bus tally. */
static void btst_static_immediate_to_data_register_sets_only_zero_in_10_cycles(void) {
    static const struct {
        uint8_t bit_number;
        unsigned data_register;
        uint32_t initial_value;
        uint16_t expected_sr;
    } cases[] = {
        {0u, 0u, UINT32_C(0x00000000), UINT16_C(0x271f)},
        {33u, 3u, UINT32_C(0x40000002), UINT16_C(0x271b)},
        {63u, 5u, UINT32_C(0x7fffffff), UINT16_C(0x271f)},
    };

    for (size_t index = 0u; index < sizeof(cases) / sizeof(cases[0]); ++index) {
        uint16_t opcode = (uint16_t)(UINT16_C(0x0800) | cases[index].data_register);
        uint8_t program[] = {
            (uint8_t)(opcode >> 8), (uint8_t)opcode, 0u, cases[index].bit_number
        };
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));

        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
        before.data_registers[cases[index].data_register] = cases[index].initial_value;
        before.sr = UINT16_C(0x271b); /* N/V/C/X set; Z clear before every case. */
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));

        const size_t reads_before = memory.reads;
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(10));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(10u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);

        owned_cpu_state after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &after));
        TEST_ASSERT_EQUAL_HEX16(cases[index].expected_sr, after.sr);
        TEST_ASSERT_EQUAL_HEX32(cases[index].initial_value,
                                after.data_registers[cases[index].data_register]);
        TEST_ASSERT_EQUAL_UINT(2u, memory.reads - reads_before);
        TEST_ASSERT_EQUAL_UINT(0u, memory.byte_reads);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        TEST_ASSERT_EQUAL_HEX32(0x104u, after.pc);
    }
}

/* Dynamic BTST Dn,Dn uses a modulo-32 bit number and only modifies Z. The
 * M68000 Family PRM BTST, pp. 4-60 to 4-63, defines the operation and flags;
 * MC68000 User's Manual Rev. 9.1 Table 8-8 (printed p. 8-7) gives 6(1/0). */
static void btst_dynamic_data_register_sets_only_zero_in_6_cycles(void) {
    static const uint8_t bit_numbers[] = {0u, 1u, 31u, 32u, 33u, 63u, 255u};
    static const uint16_t sr_values[] = {UINT16_C(0x271f), UINT16_C(0x271b)};
    for (unsigned bit_register = 0u; bit_register < 8u; ++bit_register) {
        for (unsigned destination = 0u; destination < 8u; ++destination) {
            for (size_t sample = 0u;
                 sample < sizeof(bit_numbers) / sizeof(bit_numbers[0]); ++sample) {
                for (size_t flags = 0u; flags < sizeof(sr_values) / sizeof(sr_values[0]);
                     ++flags) {
                    setUp();
                    create_cpu();
                    const uint16_t opcode = (uint16_t)(UINT16_C(0x0100) |
                        (uint16_t)(bit_register << 9) | (uint16_t)destination);
                    uint8_t program[2];
                    size_t length = 0u;
                    emit_word(program, &length, opcode);
                    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                      reset_with_program(program, length));

                    owned_cpu_state before;
                    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                      owned_cpu_capture_state(cpu, &before));
                    for (unsigned reg = 0u; reg < 8u; ++reg)
                        before.data_registers[reg] =
                            UINT32_C(0x13579bdf) ^ (reg * UINT32_C(0x11111111));
                    before.data_registers[bit_register] = bit_numbers[sample];
                    if (destination != bit_register) {
                        const unsigned bit = (unsigned)(bit_numbers[sample] & 31u);
                        const uint32_t mask = UINT32_C(1) << bit;
                        if (((bit_register + destination + (unsigned)sample) & 1u) != 0u)
                            before.data_registers[destination] |= mask;
                        else
                            before.data_registers[destination] &= ~mask;
                    }
                    before.sr = sr_values[flags];
                    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));

                    const uint32_t destination_value = before.data_registers[destination];
                    const unsigned selected_bit =
                        (unsigned)(before.data_registers[bit_register] & 31u);
                    const size_t reads_before = memory.reads;
                    const unsigned writes_before = memory.write_attempts;
                    const size_t byte_reads_before = memory.byte_reads;
                    const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(6));
                    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
                    TEST_ASSERT_EQUAL_UINT64(6u, result.elapsed_cycles);
                    TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
                    TEST_ASSERT_EQUAL_UINT(1u, (unsigned)(memory.reads - reads_before));
                    TEST_ASSERT_EQUAL_UINT(writes_before, memory.write_attempts);
                    TEST_ASSERT_EQUAL_UINT(byte_reads_before, memory.byte_reads);

                    owned_cpu_state after;
                    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                                      owned_cpu_capture_state(cpu, &after));
                    uint16_t expected_sr =
                        (uint16_t)(before.sr & (uint16_t)~UINT16_C(0x0004));
                    if ((destination_value & (UINT32_C(1) << selected_bit)) == 0u)
                        expected_sr = (uint16_t)(expected_sr | UINT16_C(0x0004));
                    TEST_ASSERT_EQUAL_HEX16(expected_sr, after.sr);
                    for (unsigned reg = 0u; reg < 8u; ++reg)
                        TEST_ASSERT_EQUAL_HEX32(before.data_registers[reg],
                                                after.data_registers[reg]);
                    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102), after.pc);
                    tearDown();
                }
            }
        }
    }
}

/* Guest-observed (05-02 task 2): static BTST on a byte at (d16,An). Motorola
 * PRM §4 BTST, pp. 4-61–4-63: memory bits are modulo eight and only Z changes.
 * UM Rev. 9.1 Table 8-8 p. 8-7 gives 8(2/0)+; Table 8-1 p. 8-2 adds
 * 8(2/0) for (d16,An), for 16 cycles and four word reads total. */
static void btst_static_immediate_displacement_tests_byte_for_all_bases(void) {
    static const uint8_t bit_numbers[] = {0u, 1u, 7u, 8u, 15u, 16u, 23u, 255u};
    for (unsigned base_register = 0u; base_register < 8u; ++base_register) {
        for (size_t index = 0u;
             index < sizeof(bit_numbers) / sizeof(bit_numbers[0]); ++index) {
            const unsigned bit = (unsigned)(bit_numbers[index] & 7u);
            const uint8_t mask = (uint8_t)(UINT8_C(1) << bit);
            const uint8_t operand = (index & 1u) == 0u
                ? mask : (uint8_t)~mask;
            const int16_t displacement =
                ((base_register + index) & 1u) == 0u
                    ? INT16_C(32) : INT16_C(-32);
            const uint32_t target = UINT32_C(0x180) +
                (uint32_t)(base_register * 2u) + (uint32_t)(index & 1u);
            uint8_t program[6];
            size_t length = 0u;
            emit_word(program, &length,
                      (uint16_t)(UINT16_C(0x0828) | (uint16_t)base_register));
            emit_word(program, &length, bit_numbers[index]);
            emit_word(program, &length, (uint16_t)displacement);
            memset(&memory, 0, sizeof(memory));
            create_cpu();
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              reset_with_program(program, length));

            owned_cpu_state before;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_capture_state(cpu, &before));
            before.address_registers[base_register] =
                target - (uint32_t)(int32_t)displacement;
            before.ssp = before.address_registers[7];
            before.sr = (index & 2u) != 0u
                ? UINT16_C(0x271f) : UINT16_C(0x271b);
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_restore_state(cpu, &before));
            memory.rom[target] = operand;

            const size_t reads_before = memory.reads;
            const size_t byte_reads_before = memory.byte_reads;
            const owned_cpu_run_result result = owned_cpu_run(cpu, 16u);
            TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
            TEST_ASSERT_EQUAL_UINT64(16u, result.elapsed_cycles);
            TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
            TEST_ASSERT_EQUAL_UINT(3u, memory.reads - reads_before);
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100),
                                    memory.read_addresses[reads_before]);
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102),
                                    memory.read_addresses[reads_before + 1u]);
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104),
                                    memory.read_addresses[reads_before + 2u]);
            TEST_ASSERT_EQUAL_UINT(1u, memory.byte_reads - byte_reads_before);
            TEST_ASSERT_EQUAL_HEX32(target,
                                    memory.byte_read_addresses[byte_reads_before]);
            TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);

            owned_cpu_observation after;
            TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                              owned_cpu_observe(cpu, &after));
            uint16_t expected_sr = (uint16_t)(before.sr & (uint16_t)~UINT16_C(0x0004));
            if ((operand & mask) == 0u)
                expected_sr = (uint16_t)(expected_sr | UINT16_C(0x0004));
            TEST_ASSERT_EQUAL_HEX16(expected_sr, after.sr);
            TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x106), after.pc);
            for (unsigned reg = 0u; reg < 8u; ++reg) {
                TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg],
                                        after.address_registers[reg]);
                TEST_ASSERT_EQUAL_HEX32(before.data_registers[reg],
                                        after.data_registers[reg]);
            }
            TEST_ASSERT_EQUAL_HEX32(before.ssp, after.ssp);
            owned_cpu_destroy(cpu);
            cpu = NULL;
        }
    }
}

/* Guest-observed (05-02 task 2): static BTST on an absolute-long byte. */
static void btst_static_immediate_absolute_long_tests_modulo_eight_and_odd_bytes(void) {
    const uint32_t target_base = UINT32_C(0x180);
    for (unsigned case_index = 0u; case_index < 16u; ++case_index) {
        const uint8_t bit_number = (uint8_t)case_index;
        const unsigned bit = (unsigned)(bit_number & 7u);
        const uint8_t mask = (uint8_t)(UINT8_C(1) << bit);
        const int bit_is_set = (case_index & 1u) != 0u;
        const uint8_t operand = bit_is_set ? mask : 0u;
        const uint32_t target = target_base + case_index;
        uint8_t program[8];
        size_t length = 0u;
        emit_word(program, &length, UINT16_C(0x0839));
        emit_word(program, &length, bit_number);
        emit_word(program, &length, (uint16_t)(target >> 16));
        emit_word(program, &length, (uint16_t)target);

        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          reset_with_program(program, length));
        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_capture_state(cpu, &before));
        before.sr = (case_index & 2u) != 0u
            ? UINT16_C(0x271f) : UINT16_C(0x271b);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_restore_state(cpu, &before));
        memory.rom[target] = operand;

        const size_t reads_before = memory.reads;
        const size_t byte_reads_before = memory.byte_reads;
        const size_t writes_before = memory.write_attempts;
        const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(20));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(20u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(4u, memory.reads - reads_before);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100),
                                memory.read_addresses[reads_before]);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102),
                                memory.read_addresses[reads_before + 1u]);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104),
                                memory.read_addresses[reads_before + 2u]);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x106),
                                memory.read_addresses[reads_before + 3u]);
        TEST_ASSERT_EQUAL_UINT(1u, memory.byte_reads - byte_reads_before);
        TEST_ASSERT_EQUAL_HEX32(target,
            memory.byte_read_addresses[byte_reads_before]);
        TEST_ASSERT_EQUAL_UINT(writes_before, memory.write_attempts);

        owned_cpu_observation after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          owned_cpu_observe(cpu, &after));
        uint16_t expected_sr = (uint16_t)(before.sr &
            (uint16_t)~UINT16_C(0x0004));
        if (!bit_is_set) expected_sr |= UINT16_C(0x0004);
        TEST_ASSERT_EQUAL_HEX16(expected_sr, after.sr);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x108), after.pc);
        for (unsigned reg = 0u; reg < 8u; ++reg) {
            TEST_ASSERT_EQUAL_HEX32(before.data_registers[reg],
                                    after.data_registers[reg]);
            TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg],
                                    after.address_registers[reg]);
        }
        TEST_ASSERT_EQUAL_HEX32(before.ssp, after.ssp);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

static void btst_static_displacement_neighbors_stay_unsupported(void) {
    static const struct {
        uint8_t program[6];
        size_t length;
    } neighbors[] = {
        {{0x08u, 0x10u, 0x00u, 0x00u}, 4u}, /* BTST #0,(A0) */
        {{0x08u, 0x30u, 0x00u, 0x00u, 0x00u, 0x00u}, 6u}, /* indexed BTST */
    };
    for (size_t index = 0u; index < sizeof(neighbors) / sizeof(neighbors[0]); ++index)
        assert_unobserved_encoding_has_no_side_effect(neighbors[index].program,
                                                       neighbors[index].length);
}

/* Guest-observed (05-02 task 2): all unimplemented A-line opcode words enter
 * the Line 1010 Emulator exception. NXP PRM Table B-1 p. B-2 assigns vector
 * 10 at offset $28; UM Rev. 9.1 §6.3.6 p. 6-15 identifies the A-line range as
 * unimplemented, with a distinct emulation vector. The 34-cycle timing uses
 * Table 8-14 p. 8-11's illegal-instruction entry as the group-1 analogue;
 * that equivalence is an inference because Line-A is not listed separately. */
static void line_a_unimplemented_opcodes_enter_vector_ten(void) {
    static const uint16_t opcodes[] = {UINT16_C(0xa000), UINT16_C(0xafff)};
    for (size_t index = 0u; index < sizeof(opcodes) / sizeof(opcodes[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        const uint8_t program[] = {
            (uint8_t)(opcodes[index] >> 8), (uint8_t)opcodes[index]};
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          reset_with_program(program, sizeof(program)));
        set_vector(40u, UINT32_C(0x140)); /* vector 10 table byte offset */
        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
        before.sr = UINT16_C(0x271f);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));

        const size_t reads_before = memory.reads;
        const size_t writes_before = memory.write_attempts;
        const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(34));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(34u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(3u, memory.reads - reads_before);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100),
                                memory.read_addresses[reads_before]);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(40),
                                memory.read_addresses[reads_before + 1u]);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(42),
                                memory.read_addresses[reads_before + 2u]);
        TEST_ASSERT_EQUAL_UINT(3u, memory.write_attempts - writes_before);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1ffc),
                                memory.write_addresses[writes_before]);
        TEST_ASSERT_EQUAL_HEX16(UINT16_C(0),
                                memory.write_values[writes_before]);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1ffe),
                                memory.write_addresses[writes_before + 1u]);
        TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x0100),
                                memory.write_values[writes_before + 1u]);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1ffa),
                                memory.write_addresses[writes_before + 2u]);
        TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x271f),
                                memory.write_values[writes_before + 2u]);

        owned_cpu_observation after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
        TEST_ASSERT_EQUAL_UINT8(10u, after.last_exception_vector);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x140), after.pc);
        TEST_ASSERT_EQUAL_HEX16(UINT16_C(0x271f), after.sr);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1ffa), after.address_registers[7]);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x1ffa), after.ssp);
        for (unsigned reg = 0u; reg < 7u; ++reg) {
            TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg],
                                    after.address_registers[reg]);
            TEST_ASSERT_EQUAL_HEX32(before.data_registers[reg],
                                    after.data_registers[reg]);
        }
    }
}

static void unimplemented_line_f_neighbor_stays_unsupported(void) {
    const uint8_t program[] = {0xf0u, 0x00u};
    memset(&memory, 0, sizeof(memory));
    create_cpu();
    TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                      reset_with_program(program, sizeof(program)));
    const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(34));
    TEST_ASSERT_EQUAL(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason);
    TEST_ASSERT_EQUAL_UINT64(0u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT64(0u, result.instructions);
    TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
}

/* Guest-observed (05-02 task 2): static BCLR byte at (d16,An). Motorola PRM
 * §4 BCLR pp. 4-30–4-33 defines modulo-8 memory bits and Z from the old bit,
 * preserving X/N/V/C. UM Rev. 9.1 Tables 8-8 and 8-1, pp. 8-7 and 8-2:
 * 12(2/1)+8(2/0) = 20 clocks for (d16,An). */
static void bclr_static_immediate_displacement_clears_byte_for_all_address_registers(void) {
    static const uint8_t bit_numbers[8] = {0u, 1u, 7u, 8u, 15u, 16u, 23u, 255u};
    static const uint16_t displacements[8] = {
        0x20u, 0x20u, 0x20u, 0x20u, 0x20u, 0x20u, 0x20u, 0x21u};
    uint8_t program[8u * 6u];
    uint32_t targets[8];
    uint8_t initial_values[8];
    for (unsigned reg = 0u; reg < 8u; ++reg) {
        const size_t offset = (size_t)reg * 6u;
        const uint16_t opcode = (uint16_t)(UINT16_C(0x08a8) | reg);
        const uint16_t displacement = displacements[reg];
        const unsigned bit = (unsigned)(bit_numbers[reg] & 7u);
        const uint8_t bit_mask = (uint8_t)(UINT8_C(1) << bit);
        targets[reg] = UINT32_C(0x180) + reg * 2u + (reg == 7u ? 1u : 0u);
        initial_values[reg] = (reg & 1u) != 0u
            ? (uint8_t)(UINT8_C(0xa5) | bit_mask)
            : (uint8_t)(UINT8_C(0x5a) & (uint8_t)~bit_mask);
        program[offset] = (uint8_t)(opcode >> 8);
        program[offset + 1u] = (uint8_t)opcode;
        program[offset + 2u] = 0u;
        program[offset + 3u] = bit_numbers[reg];
        program[offset + 4u] = (uint8_t)(displacement >> 8);
        program[offset + 5u] = (uint8_t)displacement;
    }

    create_cpu();
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    owned_cpu_state before;
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
    before.sr = UINT16_C(0x271b); /* X/N/V/C set, Z clear. */
    for (unsigned reg = 0u; reg < 8u; ++reg)
        before.address_registers[reg] = targets[reg] - displacements[reg];
    before.ssp = before.address_registers[7];
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));
    for (unsigned reg = 0u; reg < 8u; ++reg)
        memory.rom[targets[reg]] = initial_values[reg];

    for (unsigned reg = 0u; reg < 8u; ++reg) {
        const size_t reads_before = memory.reads;
        const size_t byte_reads_before = memory.byte_reads;
        const size_t writes_before = memory.write_attempts;
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(20));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(20u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(3u, memory.reads - reads_before);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100) + reg * 6u,
                                memory.read_addresses[reads_before]);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102) + reg * 6u,
                                memory.read_addresses[reads_before + 1u]);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104) + reg * 6u,
                                memory.read_addresses[reads_before + 2u]);
        TEST_ASSERT_EQUAL_UINT(1u, memory.byte_reads - byte_reads_before);
        TEST_ASSERT_EQUAL_HEX32(targets[reg],
                                memory.byte_read_addresses[byte_reads_before]);
        TEST_ASSERT_EQUAL_UINT(1u, memory.write_attempts - writes_before);
        TEST_ASSERT_EQUAL_HEX32(targets[reg], memory.byte_write_addresses[writes_before]);
        const unsigned bit = (unsigned)(bit_numbers[reg] & 7u);
        const uint8_t bit_mask = (uint8_t)(UINT8_C(1) << bit);
        const int bit_was_set = (initial_values[reg] & bit_mask) != 0u;
        TEST_ASSERT_EQUAL_HEX8((uint8_t)(initial_values[reg] & (uint8_t)~bit_mask),
                               memory.byte_write_values[writes_before]);
        owned_cpu_observation after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
        TEST_ASSERT_EQUAL_HEX16(bit_was_set ? UINT16_C(0x271b) : UINT16_C(0x271f),
                                after.sr);
        TEST_ASSERT_EQUAL_HEX32(targets[reg] - displacements[reg],
                                after.address_registers[reg]);
    }
}

static void bclr_static_immediate_displacement_neighbors_stay_unsupported(void) {
    static const struct {
        uint8_t program[8];
        size_t length;
    } neighbors[] = {
        {{0x08u, 0x90u, 0x00u, 0x00u, 0x00u, 0x00u}, 4u}, /* BCLR #0,(A0) */
        {{0x08u, 0xb0u, 0x00u, 0x00u, 0x00u, 0x00u}, 6u}, /* BCLR #0,indexed */
        {{0x08u, 0x68u, 0x00u, 0x00u, 0x00u, 0x00u}, 6u}, /* BCHG #0,(d16,A0) */
        {{0x08u, 0xe8u, 0x00u, 0x00u, 0x00u, 0x00u}, 6u}, /* BSET #0,(d16,A0) */
        {{0x08u, 0xb8u, 0x00u, 0x00u}, 4u}, /* BCLR #0,(xxx).W */
        {{0x08u, 0x38u, 0x00u, 0x00u, 0x01u, 0xe0u}, 6u}, /* BTST #0,(xxx).W */
        {{0x08u, 0x79u, 0x00u, 0x00u, 0x00u, 0x00u}, 8u}, /* BCHG #0,(xxx).L */
        {{0x08u, 0xf9u, 0x00u, 0x00u, 0x00u, 0x00u}, 8u}, /* BSET #0,(xxx).L */
    };
    for (size_t index = 0u; index < sizeof(neighbors) / sizeof(neighbors[0]); ++index)
        assert_unobserved_encoding_has_no_side_effect(neighbors[index].program,
                                                       neighbors[index].length);
}

static void bclr_static_immediate_absolute_long_clears_byte_and_uses_24_cycles(void) {
    static const uint8_t bit_numbers[] = {0u, 1u, 7u, 8u, 15u, 23u, 255u};
    for (size_t index = 0u; index < sizeof(bit_numbers) / sizeof(bit_numbers[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        const uint8_t program[] = {
            0x08u, 0xb9u, 0x00u, bit_numbers[index],
            0x00u, 0x00u, 0x01u, 0x80u}; /* BCLR #imm,($180).L */
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
        before.sr = (index & 1u) != 0u ? UINT16_C(0x271f) : UINT16_C(0x271b);
        before.data_registers[2] = UINT32_C(0x12345678);
        before.address_registers[3] = UINT32_C(0x87654321);
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_restore_state(cpu, &before));

        const unsigned bit = (unsigned)(bit_numbers[index] & 7u);
        const uint8_t bit_mask = (uint8_t)(UINT8_C(1) << bit);
        uint8_t original = UINT8_C(0xa5);
        if ((index & 1u) == 0u)
            original = (uint8_t)(original & (uint8_t)~bit_mask);
        else
            original = (uint8_t)(original | bit_mask);
        memory.rom[UINT32_C(0x180)] = original;

        const size_t reads_before = memory.reads;
        const size_t byte_reads_before = memory.byte_reads;
        const size_t writes_before = memory.write_attempts;
        const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(24));
        TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
        TEST_ASSERT_EQUAL_UINT64(24u, result.elapsed_cycles);
        TEST_ASSERT_EQUAL_UINT64(1u, result.instructions);
        TEST_ASSERT_EQUAL_UINT(4u, memory.reads - reads_before);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100), memory.read_addresses[reads_before]);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102), memory.read_addresses[reads_before + 1u]);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x104), memory.read_addresses[reads_before + 2u]);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x106), memory.read_addresses[reads_before + 3u]);
        TEST_ASSERT_EQUAL_UINT(1u, memory.byte_reads - byte_reads_before);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x180),
                                memory.byte_read_addresses[byte_reads_before]);
        TEST_ASSERT_EQUAL_UINT(1u, memory.write_attempts - writes_before);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x180), memory.byte_write_addresses[writes_before]);
        const uint8_t cleared = (uint8_t)(original & (uint8_t)~bit_mask);
        TEST_ASSERT_EQUAL_HEX8(cleared, memory.byte_write_values[writes_before]);
        TEST_ASSERT_EQUAL_HEX8(cleared, memory.rom[UINT32_C(0x180)]);

        owned_cpu_observation after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_observe(cpu, &after));
        uint16_t expected_sr = (uint16_t)(before.sr & (uint16_t)~UINT16_C(0x0004));
        if ((original & bit_mask) == 0u)
            expected_sr = (uint16_t)(expected_sr | UINT16_C(0x0004));
        TEST_ASSERT_EQUAL_HEX16(expected_sr, after.sr);
        TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x108), after.pc);
        for (unsigned reg = 0u; reg < 8u; ++reg) {
            TEST_ASSERT_EQUAL_HEX32(before.data_registers[reg], after.data_registers[reg]);
            TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg], after.address_registers[reg]);
        }
        TEST_ASSERT_EQUAL_HEX32(before.ssp, after.ssp);
        owned_cpu_destroy(cpu);
        cpu = NULL;
    }
}

static void btst_static_data_register_slice_neighbors_stay_unsupported(void) {
    static const struct {
        uint8_t program[4];
        size_t length;
        const char *name;
    } neighbors[] = {
        {{0x08u, 0x10u, 0x00u, 0x00u}, 4u, "BTST #0,(A0)"},
        {{0x03u, 0x10u, 0x00u, 0x00u}, 2u, "BTST D1,(A0)"},
        {{0x08u, 0xc0u, 0x00u, 0x00u}, 4u, "BSET #0,D0"},
        {{0x08u, 0x40u, 0x00u, 0x00u}, 4u, "BCHG #0,D0"},
        {{0x08u, 0x80u, 0x00u, 0x00u}, 4u, "BCLR #0,D0"},
    };

    for (size_t index = 0u; index < sizeof(neighbors) / sizeof(neighbors[0]); ++index) {
        memset(&memory, 0, sizeof(memory));
        create_cpu();
        TEST_ASSERT_EQUAL(OWNED_CPU_OK,
                          reset_with_program(neighbors[index].program, neighbors[index].length));
        owned_cpu_state before;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &before));
        owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(32));
        TEST_ASSERT_EQUAL_MESSAGE(OWNED_CPU_UNSUPPORTED_OPCODE, result.reason,
                                  neighbors[index].name);
        TEST_ASSERT_EQUAL_UINT(0u, memory.write_attempts);
        owned_cpu_state after;
        TEST_ASSERT_EQUAL(OWNED_CPU_OK, owned_cpu_capture_state(cpu, &after));
        TEST_ASSERT_EQUAL_HEX32(before.pc, after.pc);
        TEST_ASSERT_EQUAL_HEX16(before.sr, after.sr);
        for (size_t reg = 0u; reg < 8u; ++reg) {
            TEST_ASSERT_EQUAL_HEX32(before.data_registers[reg], after.data_registers[reg]);
            TEST_ASSERT_EQUAL_HEX32(before.address_registers[reg], after.address_registers[reg]);
        }
    }
}

int main(void) {
    UNITY_BEGIN();
    RUN_TEST(reset_host_fault_stays_terminal_until_reset);
    RUN_TEST(cycle_budgets_and_opcode_errors_are_explicit);
    RUN_TEST(sub_instruction_budget_makes_bounded_progress_and_reports_overshoot);
    RUN_TEST(moveq_selects_all_registers_and_sign_extends);
    RUN_TEST(addq_long_uses_eight_for_zero_and_sets_extend_flags);
    RUN_TEST(subq_long_selects_every_register_and_every_quick_value);
    RUN_TEST(clr_long_postincrement_reads_both_words_then_clears_for_all_address_registers);
    RUN_TEST(clr_long_postincrement_odd_address_takes_vector_three_without_operand_access);
    RUN_TEST(clr_long_postincrement_neighbors_stay_unsupported);
    RUN_TEST(clr_long_address_indirect_reads_then_clears_for_all_registers);
    RUN_TEST(clr_long_address_indirect_odd_address_enters_vector_three);
    RUN_TEST(clr_word_address_index_reads_then_clears_for_register_and_index_sizes);
    RUN_TEST(clr_word_address_index_aliases_base_register_without_scaling);
    RUN_TEST(clr_word_address_index_odd_effective_address_takes_vector_three_before_operand_access);
    RUN_TEST(clr_word_address_index_neighbors_stay_unsupported);
    RUN_TEST(clr_word_absolute_long_neighbors_stay_unsupported);
    RUN_TEST(move_byte_immediate_displacement_writes_low_byte_in_16_cycles);
    RUN_TEST(move_byte_immediate_displacement_neighbors_stay_unsupported);
    RUN_TEST(pea_pc_displacement_pushes_address_preserving_flags_in_16_cycles);
    RUN_TEST(pea_pc_displacement_odd_user_stack_takes_address_error_before_push);
    RUN_TEST(clr_word_absolute_long_reads_before_clearing_in_20_cycles);
    RUN_TEST(clr_word_absolute_long_odd_address_takes_vector_three_without_operand_access);
    RUN_TEST(clr_long_displacement_reads_then_clears_in_24_cycles);
    RUN_TEST(cmp_byte_absolute_long_preserves_operands_and_sets_flags_in_16_cycles);
    RUN_TEST(cmp_byte_address_indirect_to_data_register_compares_in_8_cycles);
    RUN_TEST(cmp_byte_displacement_to_data_register_compares_all_register_pairs);
    RUN_TEST(cmp_byte_displacement_neighbors_stay_unsupported);
    RUN_TEST(cmp_byte_data_register_to_data_register_compares_all_pairs_in_4_cycles);
    RUN_TEST(cmp_byte_data_register_neighbors_stay_unsupported);
    RUN_TEST(add_word_data_register_to_data_register_adds_all_pairs_in_4_cycles);
    RUN_TEST(add_word_data_register_neighbors_stay_unsupported);
    RUN_TEST(add_long_data_register_to_data_register_adds_all_pairs_in_8_cycles);
    RUN_TEST(add_long_data_register_neighbors_stay_unsupported);
    RUN_TEST(adda_long_data_register_to_address_register_covers_all_pairs_in_8_cycles);
    RUN_TEST(adda_long_data_register_to_address_register_neighbors_stay_unsupported);
    RUN_TEST(move_status_register_predecrement_stores_for_all_address_registers);
    RUN_TEST(move_status_register_predecrement_odd_destination_enters_address_error);
    RUN_TEST(move_status_register_predecrement_neighbors_stay_unsupported);
    RUN_TEST(move_status_register_postincrement_loads_word_for_all_address_registers);
    RUN_TEST(move_status_register_postincrement_odd_source_enters_vector_three);
    RUN_TEST(move_status_register_postincrement_user_mode_traps_before_operand_access);
    RUN_TEST(move_status_register_postincrement_neighbors_stay_unsupported);
    RUN_TEST(jmp_address_displacement_sets_pc_for_all_bases_in_10_cycles);
    RUN_TEST(jmp_address_displacement_defers_odd_target_error_to_next_fetch);
    RUN_TEST(move_word_data_register_to_absolute_long_covers_all_registers);
    RUN_TEST(move_word_data_register_to_absolute_long_odd_destination_traps_before_write);
    RUN_TEST(move_word_data_register_to_absolute_long_neighbors_stay_unsupported);
    RUN_TEST(cmp_byte_address_indirect_neighbors_stay_unsupported);
    RUN_TEST(cmp_byte_absolute_long_neighbors_stay_unsupported);
    RUN_TEST(cmpi_byte_absolute_long_preserves_operand_and_sets_flags_in_20_cycles);
    RUN_TEST(cmpi_byte_absolute_long_neighbors_stay_unsupported);
    RUN_TEST(cmpi_byte_absolute_short_compares_without_writing_in_16_cycles);
    RUN_TEST(subq_long_data_register_updates_result_flags_and_quick_count);
    RUN_TEST(subq_byte_data_register_updates_result_and_flags_in_4_cycles);
    RUN_TEST(subq_byte_data_register_neighbors_stay_unsupported);
    RUN_TEST(subq_word_data_register_updates_all_registers_and_flags);
    RUN_TEST(subq_word_data_register_neighbors_stay_unsupported);
    RUN_TEST(addq_long_selects_each_data_register);
    RUN_TEST(sampled_words_add_into_marker_and_store_with_word_semantics);
    RUN_TEST(addq_long_reports_signed_positive_overflow);
    RUN_TEST(move_long_uses_each_data_register_and_ordered_words);
    RUN_TEST(move_long_address_register_to_absolute_long_writes_two_words);
    RUN_TEST(move_long_address_register_to_absolute_long_alignment_and_neighbors);
    RUN_TEST(move_long_clears_nzvc_and_preserves_x);
    RUN_TEST(stop_loads_sr_and_switches_to_the_selected_stack_bank);
    RUN_TEST(unsupported_modes_and_illegal_word_report_pc_and_ir);
    RUN_TEST(odd_reset_vectors_and_odd_store_are_explicit);
    RUN_TEST(incomplete_extension_fetch_becomes_terminal_host_fault);
    RUN_TEST(write_fault_keeps_the_successful_first_word);
    RUN_TEST(absolute_long_second_word_wraps_in_defined_unsigned_space);
    RUN_TEST(jmp_absolute_long_sets_next_pc_without_fetching_target);
    RUN_TEST(bsr_word_pushes_return_pc_and_branches_in_18_cycles);
    RUN_TEST(bsr_byte_pushes_return_pc_and_branches_for_signed_offsets);
    RUN_TEST(bsr_short_forms_on_odd_user_stack_enter_address_error);
    RUN_TEST(rts_restores_return_pc_and_stack_in_16_cycles);
    RUN_TEST(jsr_pc_displacement_pushes_return_pc_in_18_cycles);
    RUN_TEST(jsr_absolute_long_pushes_return_pc_in_20_cycles);
    RUN_TEST(addq_byte_displacement_address_updates_one_byte_in_16_cycles);
    RUN_TEST(addq_long_displacement_updates_all_bases_and_flags_in_20_cycles);
    RUN_TEST(addq_long_displacement_odd_address_takes_vector_three_before_operand_access);
    RUN_TEST(addq_long_displacement_neighbors_stay_unsupported);
    RUN_TEST(movem_long_postincrement_loads_registers_and_updates_base);
    RUN_TEST(movem_long_postincrement_odd_address_enters_address_error);
    RUN_TEST(movea_long_postincrement_loads_address_register_in_12_cycles);
    RUN_TEST(movea_long_address_register_to_address_register_uses_4_cycles);
    RUN_TEST(move_long_address_register_to_displacement_stores_in_16_cycles);
    RUN_TEST(move_long_address_register_to_predecrement_stores_in_12_cycles);
    RUN_TEST(move_long_data_register_to_displacement_stores_in_16_cycles);
    RUN_TEST(move_long_data_register_to_indexed_displacement_uses_18_cycles);
    RUN_TEST(move_long_data_register_to_indexed_displacement_neighbors_stay_unsupported);
    RUN_TEST(move_long_displacement_to_displacement_uses_28_cycles);
    RUN_TEST(move_long_displacement_to_indexed_displacement_uses_30_cycles);
    RUN_TEST(move_long_displacement_to_indexed_displacement_neighbors_stay_unsupported);
    RUN_TEST(move_long_address_register_neighbors_stay_unsupported);
    RUN_TEST(clr_byte_displacement_reads_then_clears_in_16_cycles);
    RUN_TEST(clr_byte_indexed_reads_then_clears_for_all_base_registers);
    RUN_TEST(clr_byte_indexed_reserved_extension_stays_unsupported);
    RUN_TEST(clr_neighbors_stay_unsupported);
    RUN_TEST(move_word_address_index_to_data_register_covers_registers_and_index_sizes);
    RUN_TEST(move_word_address_index_aliases_base_register_without_scaling);
    RUN_TEST(move_word_address_index_odd_address_takes_vector_three_before_operand_read);
    RUN_TEST(move_word_address_index_neighbors_stay_unsupported);
    RUN_TEST(move_word_address_indirect_to_postincrement_covers_all_register_pairs);
    RUN_TEST(move_word_address_indirect_to_postincrement_alignment_errors_preserve_order);
    RUN_TEST(move_word_address_indirect_to_postincrement_neighbors_stay_unsupported);
    RUN_TEST(move_long_address_indirect_to_address_indirect_covers_all_register_pairs_in_20_cycles);
    RUN_TEST(move_long_address_indirect_to_address_indirect_neighbors_stay_unsupported);
    RUN_TEST(move_long_address_indirect_alignment_errors_order_source_reads);
    RUN_TEST(move_word_displacement_to_displacement_covers_all_register_pairs_in_20_cycles);
    RUN_TEST(move_word_displacement_to_displacement_alignment_errors_preserve_bus_order);
    RUN_TEST(move_word_displacement_to_displacement_neighbors_stay_unsupported);
    RUN_TEST(move_word_indexed_to_displacement_covers_all_base_and_index_variants_in_22_cycles);
    RUN_TEST(move_word_indexed_to_displacement_distinguishes_word_and_long_indexes);
    RUN_TEST(move_word_indexed_to_displacement_alignment_errors_preserve_bus_order);
    RUN_TEST(move_word_indexed_to_displacement_rejects_nonbrief_extensions);
    RUN_TEST(move_word_indexed_to_displacement_neighbors_stay_unsupported);
    RUN_TEST(move_long_indexed_to_indexed_reads_source_then_writes_destination_in_32_cycles);
    RUN_TEST(move_long_indexed_to_indexed_source_and_destination_alignment_errors);
    RUN_TEST(move_long_indexed_to_indexed_neighbors_stay_unsupported);
    RUN_TEST(move_long_postincrement_to_indexed_covers_registers_and_index_sizes);
    RUN_TEST(move_long_postincrement_to_indexed_alignment_errors_order_source_effects);
    RUN_TEST(move_long_postincrement_to_indexed_neighbors_stay_unsupported);
    RUN_TEST(move_long_postincrement_to_indexed_uses_updated_alias_registers);
    RUN_TEST(move_long_postincrement_to_indexed_rejects_full_extension_without_access);
    RUN_TEST(cmp_word_address_index_to_data_register_covers_registers_and_index_sizes);
    RUN_TEST(cmp_word_address_index_aliases_base_register_without_scaling);
    RUN_TEST(cmp_word_address_index_odd_address_takes_vector_three_before_operand_read);
    RUN_TEST(cmp_byte_indexed_to_data_register_compares_all_register_variants);
    RUN_TEST(cmp_word_address_index_neighbors_stay_unsupported);
    RUN_TEST(cmp_word_absolute_long_to_data_register_compares_all_destinations);
    RUN_TEST(cmp_word_absolute_long_odd_address_takes_vector_three_before_read);
    RUN_TEST(cmp_word_absolute_long_neighbors_stay_unsupported);
    RUN_TEST(tst_byte_data_register_updates_flags_for_all_registers);
    RUN_TEST(tst_byte_data_register_neighbors_stay_unsupported);
    RUN_TEST(tst_byte_absolute_long_reads_and_sets_flags_in_16_cycles);
    RUN_TEST(tst_word_absolute_long_reads_and_sets_flags_in_16_cycles);
    RUN_TEST(tst_word_absolute_long_odd_address_takes_vector_three_before_read);
    RUN_TEST(tst_byte_absolute_short_reads_and_sets_flags_in_12_cycles);
    RUN_TEST(not_byte_data_register_complements_all_registers);
    RUN_TEST(not_byte_data_register_neighbors_stay_unsupported);
    RUN_TEST(tst_byte_displacement_reads_all_address_registers_and_allows_odd_addresses);
    RUN_TEST(tst_word_displacement_addressing_covers_all_address_registers);
    RUN_TEST(tst_word_displacement_odd_address_takes_vector_three_without_operand_read);
    RUN_TEST(tst_word_displacement_neighbors_stay_unsupported);
    RUN_TEST(tst_word_address_indirect_register_variants_use_8_cycles);
    RUN_TEST(tst_byte_address_indirect_reads_all_bases_and_allows_odd_addresses);
    RUN_TEST(tst_word_address_indirect_odd_address_takes_vector_three_before_read);
    RUN_TEST(tst_word_address_indirect_neighbors_stay_unsupported);
    RUN_TEST(tst_word_address_index_covers_registers_and_index_sizes);
    RUN_TEST(tst_word_address_index_odd_effective_address_takes_vector_three_before_read);
    RUN_TEST(tst_word_address_index_neighbors_stay_unsupported);
    RUN_TEST(tst_byte_address_index_covers_all_registers_and_index_sizes);
    RUN_TEST(tst_byte_address_index_neighbors_stay_unsupported);
    RUN_TEST(tst_neighbors_stay_unsupported);
    RUN_TEST(addq_byte_absolute_long_read_modify_write_in_20_cycles);
    RUN_TEST(addq_absolute_long_neighbors_stay_unsupported);
    RUN_TEST(sne_byte_absolute_long_writes_condition_and_preserves_flags);
    RUN_TEST(sne_byte_data_register_sets_low_byte_and_preserves_flags);
    RUN_TEST(sne_absolute_long_neighbors_stay_unsupported);
    RUN_TEST(cmpa_long_absolute_long_compares_without_writing_in_22_cycles);
    RUN_TEST(cmpa_long_absolute_long_sets_negative_and_borrow);
    RUN_TEST(cmpa_neighbors_stay_unsupported);
    RUN_TEST(move_word_absolute_short_to_data_register_uses_12_cycles);
    RUN_TEST(move_word_absolute_short_to_data_register_odd_source_enters_address_error);
    RUN_TEST(move_word_absolute_short_to_data_register_neighbors_stay_unsupported);
    RUN_TEST(move_word_absolute_short_to_indexed_memory_uses_22_cycles);
    RUN_TEST(move_word_absolute_short_to_indexed_odd_source_enters_address_error);
    RUN_TEST(move_word_absolute_short_to_indexed_odd_destination_enters_address_error);
    RUN_TEST(move_word_absolute_short_to_indexed_neighbors_stay_unsupported);
    RUN_TEST(move_word_absolute_long_to_displacement_memory_uses_24_cycles);
    RUN_TEST(move_word_absolute_long_to_displacement_rejects_odd_operands);
    RUN_TEST(move_word_absolute_long_to_displacement_neighbors_stay_unsupported);
    RUN_TEST(eor_word_data_to_absolute_short_updates_word_in_16_cycles);
    RUN_TEST(eor_word_absolute_short_odd_destination_enters_address_error);
    RUN_TEST(eor_word_absolute_short_neighbors_stay_unsupported);
    RUN_TEST(move_long_address_register_to_data_register_uses_4_cycles);
    RUN_TEST(move_long_address_register_to_data_register_neighbors_stay_unsupported);
    RUN_TEST(move_byte_postincrement_to_data_register_uses_8_cycles);
    RUN_TEST(move_byte_postincrement_neighbors_stay_unsupported);
    RUN_TEST(move_long_postincrement_to_data_register_covers_all_register_pairs);
    RUN_TEST(move_long_postincrement_to_data_register_odd_source_enters_vector_three);
    RUN_TEST(move_long_postincrement_to_data_register_neighbors_stay_unsupported);
    RUN_TEST(cmpi_byte_immediate_to_data_register_compares_in_8_cycles);
    RUN_TEST(cmpi_byte_immediate_to_indexed_memory_compares_register_and_index_variants);
    RUN_TEST(cmpi_byte_displacement_memory_compares_all_bases);
    RUN_TEST(cmpi_byte_address_indirect_compares_all_bases_in_12_cycles);
    RUN_TEST(cmpi_byte_address_indirect_extension_fault_precedes_operand_read);
    RUN_TEST(cmpi_byte_displacement_memory_neighbors_stay_unsupported);
    RUN_TEST(cmpi_byte_indexed_rejects_scaled_and_unobserved_neighbors);
    RUN_TEST(cmpi_byte_indexed_rejects_scaled_and_full_extensions_without_operand_read);
    RUN_TEST(cmpi_word_immediate_to_data_register_compares_all_registers);
    RUN_TEST(cmpi_long_immediate_to_data_register_compares_all_registers_in_14_cycles);
    RUN_TEST(cmpi_word_postincrement_compares_flags_and_advances_all_bases);
    RUN_TEST(cmpi_word_postincrement_odd_address_traps_before_read_or_increment);
    RUN_TEST(cmpi_word_postincrement_neighbors_stay_unsupported);
    RUN_TEST(cmpi_word_immediate_to_indexed_memory_compares_register_and_index_variants);
    RUN_TEST(cmpi_word_immediate_to_indexed_memory_odd_address_takes_vector_three_before_operand_read);
    RUN_TEST(cmpi_word_indexed_rejects_scaled_or_full_extension_without_operand_read);
    RUN_TEST(cmpi_long_immediate_to_displacement_memory_compares_all_bases_in_24_cycles);
    RUN_TEST(cmpi_long_displacement_odd_address_takes_vector_three_before_operand_read);
    RUN_TEST(cmpi_long_displacement_rejects_unobserved_neighbors);
    RUN_TEST(cmpi_neighbors_stay_unsupported);
    RUN_TEST(lsl_word_immediate_count_shifts_in_6_plus_2n_cycles);
    RUN_TEST(lsl_neighbors_stay_unsupported);
    RUN_TEST(lsl_byte_immediate_count_shifts_in_6_plus_2n_cycles);
    RUN_TEST(lsl_byte_immediate_neighbors_stay_unsupported);
    RUN_TEST(negx_word_address_indirect_register_variants_use_12_cycles);
    RUN_TEST(negx_word_address_indirect_odd_address_takes_vector_three_before_operand_read);
    RUN_TEST(negx_word_address_indirect_neighbors_stay_unsupported);
    RUN_TEST(lsr_byte_immediate_count_shifts_in_6_plus_2n_cycles);
    RUN_TEST(lsr_byte_immediate_neighbors_stay_unsupported);
    RUN_TEST(lsr_word_immediate_count_shifts_in_6_plus_2n_cycles);
    RUN_TEST(lsr_word_immediate_neighbors_stay_unsupported);
    RUN_TEST(ror_word_immediate_count_rotates_in_6_plus_2n_cycles);
    RUN_TEST(ror_word_immediate_neighbors_stay_unsupported);
    RUN_TEST(rol_long_immediate_count_rotates_in_8_plus_2n_cycles);
    RUN_TEST(rol_long_immediate_neighbors_stay_unsupported);
    RUN_TEST(move_byte_immediate_to_data_register_loads_in_8_cycles);
    RUN_TEST(move_byte_immediate_to_data_register_neighbors_stay_unsupported);
    RUN_TEST(move_byte_immediate_to_address_indirect_writes_for_all_registers);
    RUN_TEST(move_byte_immediate_to_address_indirect_allows_odd_destination);
    RUN_TEST(move_byte_immediate_to_address_indirect_neighbors_stay_unsupported);
    RUN_TEST(eor_byte_data_register_to_data_register_xors_in_4_cycles);
    RUN_TEST(eor_byte_data_register_to_data_register_neighbors_stay_unsupported);
    RUN_TEST(eor_word_data_register_to_data_register_xors_in_4_cycles);
    RUN_TEST(and_byte_data_register_to_data_register_ands_in_4_cycles);
    RUN_TEST(and_byte_data_register_to_data_register_neighbors_stay_unsupported);
    RUN_TEST(subi_byte_immediate_to_data_register_subtracts_in_8_cycles);
    RUN_TEST(subi_byte_immediate_neighbors_stay_unsupported);
    RUN_TEST(cmpi_long_absolute_long_compares_without_writing_in_28_cycles);
    RUN_TEST(cmpi_long_absolute_short_compares_without_writing_in_24_cycles);
    RUN_TEST(cmpi_long_absolute_short_sign_extends_and_traps_before_odd_operand_read);
    RUN_TEST(cmpi_long_absolute_short_neighbors_stay_unsupported);
    RUN_TEST(cmpi_word_absolute_short_compares_without_writing_in_16_cycles);
    RUN_TEST(cmpi_word_absolute_short_sign_extends_and_traps_before_odd_read);
    RUN_TEST(cmpi_word_absolute_short_neighbors_stay_unsupported);
    RUN_TEST(cmpi_long_absolute_long_neighbors_stay_unsupported);
    RUN_TEST(lea_absolute_short_address_to_register_uses_8_cycles);
    RUN_TEST(lea_address_register_indexed_to_register_uses_12_cycles);
    RUN_TEST(lea_address_register_indexed_full_extension_stays_unsupported);
    RUN_TEST(lea_absolute_short_neighbors_stay_unsupported);
    RUN_TEST(lea_address_register_indirect_to_register_uses_4_cycles);
    RUN_TEST(lea_address_register_indirect_neighbors_stay_unsupported);
    RUN_TEST(add_byte_postincrement_to_data_register_adds_in_8_cycles);
    RUN_TEST(add_byte_postincrement_neighbors_stay_unsupported);
    RUN_TEST(add_byte_data_register_to_indexed_memory_covers_all_registers_and_index_forms);
    RUN_TEST(add_byte_data_register_to_indexed_memory_rejects_full_extension);
    RUN_TEST(add_byte_data_register_to_indexed_memory_neighbors_stay_unsupported);
    RUN_TEST(add_long_data_register_to_indexed_memory_covers_all_registers_and_index_forms);
    RUN_TEST(add_long_data_register_to_indexed_memory_odd_address_takes_vector_three_before_operand_read);
    RUN_TEST(add_long_data_register_to_indexed_memory_full_extension_and_neighbors_stay_unsupported);
    RUN_TEST(sub_byte_address_indirect_to_data_register_covers_registers_and_odd_addresses);
    RUN_TEST(sub_byte_address_indirect_neighbors_stay_unsupported);
    RUN_TEST(sub_byte_data_register_to_data_register_covers_registers_and_flags);
    RUN_TEST(sub_byte_data_register_to_data_register_neighbors_stay_unsupported);
    RUN_TEST(move_byte_pc_indexed_to_data_register_loads_in_14_cycles);
    RUN_TEST(move_byte_pc_indexed_neighbors_stay_unsupported);
    RUN_TEST(move_byte_address_index_to_data_register_loads_in_14_cycles);
    RUN_TEST(move_byte_address_index_rejects_nonbrief_extensions);
    RUN_TEST(move_byte_address_index_neighbors_stay_unsupported);
    RUN_TEST(movea_long_absolute_short_loads_all_address_registers);
    RUN_TEST(movea_absolute_short_neighbors_stay_unsupported);
    RUN_TEST(movea_long_address_indirect_loads_all_registers);
    RUN_TEST(movea_long_address_indirect_odd_address_enters_vector_three);
    RUN_TEST(movea_long_address_indirect_neighbors_stay_unsupported);
    RUN_TEST(movea_long_displacement_loads_every_base_and_destination);
    RUN_TEST(movea_long_displacement_odd_source_enters_vector_three_before_operand_read);
    RUN_TEST(movea_long_displacement_neighbors_stay_unsupported);
    RUN_TEST(movea_long_pc_index_loads_address_register_in_18_cycles);
    RUN_TEST(movea_pc_index_neighbors_stay_unsupported);
    RUN_TEST(movea_long_address_index_loads_every_base_and_destination);
    RUN_TEST(movea_long_address_index_sign_extends_and_selects_index_size);
    RUN_TEST(movea_long_address_index_odd_address_enters_vector_three);
    RUN_TEST(movea_long_address_index_neighbors_stay_unsupported);
    RUN_TEST(jsr_address_register_indirect_pushes_return_pc_in_16_cycles);
    RUN_TEST(jsr_address_register_indirect_neighbors_stay_unsupported);
    RUN_TEST(move_word_postincrement_to_data_register_uses_8_cycles);
    RUN_TEST(move_word_postincrement_neighbors_stay_unsupported);
    RUN_TEST(movea_long_data_register_to_address_register_uses_4_cycles);
    RUN_TEST(move_long_immediate_to_data_register_uses_12_cycles);
    RUN_TEST(movea_long_immediate_to_all_address_registers_uses_12_cycles);
    RUN_TEST(addq_word_to_data_register_updates_word_flags_in_4_cycles);
    RUN_TEST(move_word_data_register_to_data_register_uses_4_cycles);
    RUN_TEST(move_byte_data_register_to_address_indirect_writes_one_byte);
    RUN_TEST(move_byte_displacement_to_address_indirect_uses_16_cycles);
    RUN_TEST(move_byte_displacement_to_address_indirect_neighbors_stay_unsupported);
    RUN_TEST(move_byte_displacement_to_displacement_covers_all_register_pairs_in_20_cycles);
    RUN_TEST(move_byte_displacement_to_data_register_uses_12_cycles);
    RUN_TEST(move_byte_displacement_to_data_register_neighbors_stay_unsupported);
    RUN_TEST(move_word_displacement_to_data_register_uses_12_cycles);
    RUN_TEST(move_word_displacement_odd_source_enters_vector_three_before_read);
    RUN_TEST(addx_word_predecrement_memory_to_memory_uses_18_cycles);
    RUN_TEST(addx_word_predecrement_odd_addresses_enter_vector_three);
    RUN_TEST(addx_word_neighbors_stay_unsupported);
    RUN_TEST(add_word_data_register_to_absolute_long_updates_memory_in_20_cycles);
    RUN_TEST(add_word_data_register_to_absolute_long_odd_target_takes_vector_three);
    RUN_TEST(add_word_data_register_to_absolute_long_neighbors_stay_unsupported);
    RUN_TEST(andi_word_immediate_to_absolute_long_ands_in_24_cycles);
    RUN_TEST(andi_word_immediate_to_absolute_long_odd_target_takes_vector_three);
    RUN_TEST(andi_word_immediate_to_absolute_long_neighbors_stay_unsupported);
    RUN_TEST(clr_word_address_indirect_reads_then_clears_all_bases_in_12_cycles);
    RUN_TEST(clr_word_address_indirect_odd_address_enters_vector_three_before_operand_access);
    RUN_TEST(clr_word_address_indirect_neighbors_stay_unsupported);
    RUN_TEST(move_byte_data_register_to_displacement_writes_one_byte_in_12_cycles);
    RUN_TEST(move_byte_data_register_to_indexed_displacement_writes_one_byte_in_14_cycles);
    RUN_TEST(move_byte_data_register_to_indexed_displacement_uses_full_long_index);
    RUN_TEST(move_byte_data_register_to_indexed_displacement_neighbors_stay_unsupported);
    RUN_TEST(move_word_data_register_to_postincrement_writes_and_increments);
    RUN_TEST(dbf_word_decrements_and_branches_or_expires_with_exact_timing);
    RUN_TEST(move_word_address_indirect_to_data_register_uses_8_cycles);
    RUN_TEST(cmp_word_data_registers_sets_flags_without_changing_operands);
    RUN_TEST(bcc_word_uses_condition_flags_and_exact_timing);
    RUN_TEST(addq_long_to_address_register_preserves_flags);
    RUN_TEST(bcc_byte_uses_taken_and_not_taken_timing);
    RUN_TEST(bra_byte_branches_unconditionally_in_10_cycles_and_leaves_flags);
    RUN_TEST(bra_word_uses_signed_extension_and_10_cycles);
    RUN_TEST(move_byte_data_register_to_data_register_uses_4_cycles);
    RUN_TEST(move_byte_data_register_to_data_register_neighbors_stay_unsupported);
    RUN_TEST(move_long_data_register_to_data_register_uses_4_cycles);
    RUN_TEST(move_long_data_register_to_data_register_neighbors_stay_unsupported);
    RUN_TEST(addi_long_immediate_to_data_register_adds_all_registers_in_16_cycles);
    RUN_TEST(addi_long_immediate_neighbors_stay_unsupported);
    RUN_TEST(addi_word_immediate_to_data_register_adds_in_8_cycles);
    RUN_TEST(addi_word_immediate_neighbors_stay_unsupported);
    RUN_TEST(andi_word_immediate_to_data_register_ands_in_8_cycles);
    RUN_TEST(andi_word_immediate_neighbors_stay_unsupported);
    RUN_TEST(andi_byte_immediate_to_data_register_ands_in_8_cycles);
    RUN_TEST(andi_byte_immediate_neighbors_stay_unsupported);
    RUN_TEST(ori_byte_immediate_to_data_register_ors_in_8_cycles);
    RUN_TEST(ori_byte_immediate_neighbors_stay_unsupported);
    RUN_TEST(eori_byte_immediate_to_data_register_xors_in_8_cycles);
    RUN_TEST(eori_byte_immediate_neighbors_stay_unsupported);
    RUN_TEST(or_byte_data_register_to_data_register_uses_4_cycles);
    RUN_TEST(or_byte_data_register_to_data_register_neighbors_stay_unsupported);
    RUN_TEST(or_long_data_register_to_data_register_uses_8_cycles);
    RUN_TEST(or_long_data_register_neighbors_stay_unsupported);
    RUN_TEST(move_long_immediate_to_address_indirect_writes_two_words_in_20_cycles);
    RUN_TEST(move_long_immediate_to_address_indirect_neighbors_stay_unsupported);
    RUN_TEST(clr_byte_absolute_long_reads_then_clears_in_20_cycles);
    RUN_TEST(clr_byte_absolute_long_neighbors_stay_unsupported);
    RUN_TEST(move_word_address_register_to_data_register_preserves_upper_word);
    RUN_TEST(jmp_pc_displacement_uses_extension_word_base_and_10_cycles);
    RUN_TEST(jmp_absolute_short_sign_extends_target_in_10_cycles);
    RUN_TEST(swap_data_registers_exchanges_words_and_sets_long_flags);
    RUN_TEST(jmp_address_indirect_uses_8_cycles_without_target_fetch);
    RUN_TEST(addq_byte_to_data_register_preserves_upper_bits_and_sets_flags);
    RUN_TEST(move_byte_absolute_long_to_data_register_uses_byte_read);
    RUN_TEST(move_byte_absolute_long_to_absolute_long_uses_byte_read_and_write);
    RUN_TEST(move_word_immediate_to_data_register_uses_8_cycles);
    RUN_TEST(move_word_immediate_to_displacement_memory_uses_16_cycles);
    RUN_TEST(move_long_immediate_to_displacement_memory_uses_24_cycles);
    RUN_TEST(subq_byte_displacement_address_updates_one_byte_in_16_cycles);
    RUN_TEST(move_long_immediate_to_absolute_long_uses_28_cycles);
    RUN_TEST(lea_displacement_address_to_register_uses_8_cycles);
    RUN_TEST(lea_pc_displacement_address_to_register_uses_8_cycles);
    RUN_TEST(lea_pc_displacement_neighbors_stay_unsupported);
    RUN_TEST(cmpm_byte_postincrement_compares_memory_in_12_cycles);
    RUN_TEST(cmpa_long_address_registers_compares_all_register_pairs_in_6_cycles);
    RUN_TEST(cmpm_word_postincrement_compares_all_register_pairs_in_12_cycles);
    RUN_TEST(cmpm_byte_neighbors_stay_unsupported);
    RUN_TEST(cmpm_word_neighbors_stay_unsupported);
    RUN_TEST(movem_long_registers_to_predecrement_stores_downward_in_8_plus_8n_cycles);
    RUN_TEST(movem_long_predecrement_odd_address_enters_address_error);
    RUN_TEST(movem_register_to_memory_neighbors_stay_unsupported);
    RUN_TEST(move_byte_postincrement_to_postincrement_uses_12_cycles);
    RUN_TEST(move_byte_postincrement_to_postincrement_neighbors_stay_unsupported);
    RUN_TEST(move_word_postincrement_to_postincrement_covers_registers);
    RUN_TEST(move_word_postincrement_to_postincrement_alignment_errors_are_ordered);
    RUN_TEST(move_word_postincrement_to_postincrement_neighbors_stay_unsupported);
    RUN_TEST(move_long_postincrement_to_postincrement_loads_then_stores);
    RUN_TEST(move_long_postincrement_to_postincrement_order_and_alignment);
    RUN_TEST(move_long_postincrement_to_postincrement_neighbors_stay_unsupported);
    RUN_TEST(move_long_data_register_to_address_indirect_writes_two_words_in_12_cycles);
    RUN_TEST(move_long_data_register_to_address_indirect_odd_address_enters_vector_three);
    RUN_TEST(move_long_data_register_to_address_indirect_neighbors_stay_unsupported);
    RUN_TEST(move_long_data_register_to_postincrement_writes_and_increments);
    RUN_TEST(move_long_data_register_to_predecrement_covers_all_register_pairs);
    RUN_TEST(move_long_data_register_to_predecrement_odd_address_enters_address_error);
    RUN_TEST(move_byte_data_register_to_postincrement_writes_and_increments);
    RUN_TEST(move_byte_data_register_to_postincrement_neighbors_stay_unsupported);
    RUN_TEST(move_long_data_register_to_postincrement_neighbors_stay_unsupported);
    RUN_TEST(move_long_immediate_to_postincrement_memory_uses_20_cycles);
    RUN_TEST(move_word_data_register_to_indexed_memory_covers_registers_and_index_forms);
    RUN_TEST(move_word_data_register_to_indexed_odd_destination_enters_address_error);
    RUN_TEST(move_word_data_register_to_indexed_neighbors_stay_unsupported);
    RUN_TEST(move_word_data_register_to_displacement_memory_uses_12_cycles);
    RUN_TEST(move_word_data_register_to_address_indirect_uses_8_cycles);
    RUN_TEST(move_byte_immediate_to_absolute_long_writes_byte_in_20_cycles);
    RUN_TEST(current_instruction_pc_is_visible_to_write_callbacks_without_state_change);
    RUN_TEST(lea_absolute_long_loads_address_register_in_12_cycles);
    RUN_TEST(move_word_immediate_to_absolute_long_writes_word_in_20_cycles);
    RUN_TEST(move_byte_data_register_to_absolute_long_writes_one_byte);
    RUN_TEST(program_counter_keeps_logical_high_byte_while_bus_masks_to_24_bits);
    RUN_TEST(model_allocator_irq_and_invalid_budget_reject_without_side_effects);
    RUN_TEST(address_register_writes_keep_the_active_stack_bank_consistent);
    RUN_TEST(btst_static_immediate_to_data_register_sets_only_zero_in_10_cycles);
    RUN_TEST(btst_dynamic_data_register_sets_only_zero_in_6_cycles);
    RUN_TEST(btst_static_immediate_displacement_tests_byte_for_all_bases);
    RUN_TEST(btst_static_immediate_absolute_long_tests_modulo_eight_and_odd_bytes);
    RUN_TEST(btst_static_displacement_neighbors_stay_unsupported);
    RUN_TEST(line_a_unimplemented_opcodes_enter_vector_ten);
    RUN_TEST(unimplemented_line_f_neighbor_stays_unsupported);
    RUN_TEST(bclr_static_immediate_displacement_clears_byte_for_all_address_registers);
    RUN_TEST(bclr_static_immediate_displacement_neighbors_stay_unsupported);
    RUN_TEST(bclr_static_immediate_absolute_long_clears_byte_and_uses_24_cycles);
    RUN_TEST(btst_static_data_register_slice_neighbors_stay_unsupported);
    return UNITY_END();
}
