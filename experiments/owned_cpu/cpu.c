/* SPDX-License-Identifier: MIT */
#include "cpu.h"

#include <limits.h>
#include <string.h>

#define CPU_ADDRESS_MASK UINT32_C(0x00ffffff)
#define SR_C UINT16_C(0x0001)
#define SR_V UINT16_C(0x0002)
#define SR_Z UINT16_C(0x0004)
#define SR_N UINT16_C(0x0008)
#define SR_X UINT16_C(0x0010)
#define SR_S UINT16_C(0x2000)
#define SR_T1 UINT16_C(0x8000)
#define SR_INTERRUPT_MASK UINT16_C(0x0700)
#define SR_IMPLEMENTED_MASK UINT16_C(0xa71f)
#define SR_ARITHMETIC_FLAGS (SR_X | SR_N | SR_Z | SR_V | SR_C)
#define SR_MOVE_FLAGS (SR_N | SR_Z | SR_V | SR_C)
/* MC68000 (16-bit bus) reset recovery: M68000 User's Manual Rev. 9.1 Section 8,
 * Table 8-14, printed p. 8-11, RESET 40(6/0). Table 7-15 (64) is the 8-bit-bus
 * (MC68008) table and does not describe the selected processor. */
#define RESET_EVENT_CYCLES UINT64_C(40)
/* MC68000 exception processing, UM Rev. 9.1 Section 8, Table 8-14, printed
 * p. 8-11 (Table 7-15 72/94/62 is the 8-bit-bus table). Only clocks are
 * modeled; the table's read/write bus-cycle counts are not core counters.
 * Table 8-14 interrupt 44(5/3) assumes a 4-clock interrupt acknowledge. */
#define EXCEPTION_IRQ_CYCLES UINT64_C(44)
/* Table 8-14: address error and bus error 50(4/7). */
#define EXCEPTION_ADDRESS_ERROR_CYCLES UINT64_C(50)
/* Table 8-14: illegal instruction, privilege violation, TRAP 34(4/3). */
#define EXCEPTION_INSTRUCTION_CYCLES UINT64_C(34)
#define MINIMUM_COUNTED_INSTRUCTION_CYCLES UINT64_C(4)

typedef enum {
    STEP_INSTRUCTION = 0,
    STEP_INSTRUCTION_EXCEPTION,
    STEP_ADDRESS_EXCEPTION
} step_kind;

_Static_assert(CHAR_BIT == 8, "owned CPU requires 8-bit bytes");
_Static_assert(UINT8_MAX == 0xffu, "owned CPU requires exact uint8_t");
_Static_assert(UINT16_MAX == 0xffffu, "owned CPU requires exact uint16_t");
_Static_assert(UINT32_MAX == 0xffffffffu, "owned CPU requires exact uint32_t");
_Static_assert(UINT64_MAX == UINT64_C(0xffffffffffffffff), "owned CPU requires exact uint64_t");

struct owned_cpu {
    owned_cpu_bus bus;
    owned_cpu_allocator allocator;
    uint32_t data_registers[8];
    uint32_t address_registers[8];
    uint32_t pc;
    uint32_t previous_pc;
    uint32_t usp;
    uint32_t ssp;
    uint32_t fault_pc;
    uint16_t sr;
    uint16_t instruction_register;
    uint8_t stopped;
    uint8_t irq_level;
    uint8_t irq7_pending;
    uint8_t ready;
    uint8_t faulted;
    uint8_t active;
    uint64_t bus_cycles;
    uint8_t reset_pending;
    uint8_t last_exception_vector;
    uint64_t instructions;
    uint64_t instruction_cycles;
    uint64_t reset_cycles;
    uint64_t exception_cycles;
    uint64_t idle_cycles;
    uint64_t total_cycles;
    uint64_t reset_signal_events;
    uint64_t fetch_trace_run_sequence;
    size_t fetch_trace_count;
    size_t fetch_trace_next;
    owned_cpu_fetch_trace_event fetch_trace[OWNED_CPU_FETCH_TRACE_CAPACITY];
};

#ifdef OWNED_CPU_TEST_HOOKS
_Static_assert(_Alignof(owned_cpu) <=
                   _Alignof(owned_cpu_test_allocation_alignment),
               "test allocator alignment must cover the complete owned CPU");
#endif

static uint32_t bus_address(uint32_t address) {
    return address & CPU_ADDRESS_MASK;
}

/* Sign-extend encoded 68000 displacement/index fields using only defined
 * unsigned arithmetic. Converting an out-of-range unsigned value directly to
 * int8_t/int16_t is implementation-defined in C17. */
static uint32_t sign_extend_byte(uint8_t value) {
    return (value & UINT8_C(0x80)) != 0u
        ? UINT32_C(0xffffff00) | (uint32_t)value : (uint32_t)value;
}

static uint32_t sign_extend_word(uint16_t value) {
    return (value & UINT16_C(0x8000)) != 0u
        ? UINT32_C(0xffff0000) | (uint32_t)value : (uint32_t)value;
}

static int32_t sign_extend_word_signed(uint16_t value) {
    return (value & UINT16_C(0x8000)) != 0u
        ? (int32_t)value - INT32_C(0x10000) : (int32_t)value;
}

static owned_cpu_status read_word(owned_cpu *cpu, uint32_t address, uint16_t *value) {
    if ((address & 1u) != 0u) {
        return OWNED_CPU_ADDRESS_ERROR;
    }
    cpu->bus_cycles += UINT64_C(4);
    if (cpu->bus.read16(cpu->bus.userdata, bus_address(address), value) == 0) {
        cpu->faulted = 1u;
        return OWNED_CPU_HOST_FAULT;
    }
    return OWNED_CPU_OK;
}

static owned_cpu_status read_byte(owned_cpu *cpu, uint32_t address, uint8_t *value) {
    cpu->bus_cycles += UINT64_C(4);
    if (cpu->bus.read8 == NULL ||
        cpu->bus.read8(cpu->bus.userdata, bus_address(address), value) == 0) {
        cpu->faulted = 1u;
        return OWNED_CPU_HOST_FAULT;
    }
    return OWNED_CPU_OK;
}

static owned_cpu_status write_word(owned_cpu *cpu, uint32_t address, uint16_t value) {
    if ((address & 1u) != 0u) {
        return OWNED_CPU_ADDRESS_ERROR;
    }
    cpu->bus_cycles += UINT64_C(4);
    if (cpu->bus.write16(cpu->bus.userdata, bus_address(address), value) == 0) {
        cpu->faulted = 1u;
        return OWNED_CPU_HOST_FAULT;
    }
    return OWNED_CPU_OK;
}

static owned_cpu_status write_byte(owned_cpu *cpu, uint32_t address, uint8_t value) {
    cpu->bus_cycles += UINT64_C(4);
    if (cpu->bus.write8 == NULL ||
        cpu->bus.write8(cpu->bus.userdata, bus_address(address), value) == 0) {
        cpu->faulted = 1u;
        return OWNED_CPU_HOST_FAULT;
    }
    return OWNED_CPU_OK;
}

static void set_move_byte_flags(owned_cpu *cpu, uint8_t result) {
    cpu->sr = (uint16_t)(cpu->sr & (uint16_t)~SR_MOVE_FLAGS);
    if (result == 0u) cpu->sr = (uint16_t)(cpu->sr | SR_Z);
    if ((result & UINT8_C(0x80)) != 0u) cpu->sr = (uint16_t)(cpu->sr | SR_N);
}

/* CMPA compares a sign-extended word or full long source against An, changes
 * N/Z/V/C, and preserves X plus both operand registers (68000 PRM, CMPA). */
static void set_cmpa_flags(owned_cpu *cpu, unsigned destination_register,
                           uint32_t source) {
    const uint32_t destination = cpu->address_registers[destination_register];
    const uint32_t difference = destination - source;
    uint16_t flags = (uint16_t)(cpu->sr &
                                (uint16_t)~(SR_N | SR_Z | SR_V | SR_C));
    if (difference == 0u) flags = (uint16_t)(flags | SR_Z);
    if ((difference & UINT32_C(0x80000000)) != 0u)
        flags = (uint16_t)(flags | SR_N);
    if (((destination ^ source) & (destination ^ difference) &
         UINT32_C(0x80000000)) != 0u)
        flags = (uint16_t)(flags | SR_V);
    if (destination < source) flags = (uint16_t)(flags | SR_C);
    cpu->sr = flags;
}

/* ADDQ/SUBQ byte arithmetic shared by register and memory forms. Computes the
 * new byte and the X, N, Z, V, C flags (PRM section 4, ADDQ pp. 4-11 to 4-12
 * and SUBQ); the caller commits `*sr_out` only after its register or memory
 * write succeeds. */
static uint8_t addsubq_byte(uint16_t sr, uint8_t before, unsigned quick,
                            int subtract, uint16_t *sr_out) {
    const uint16_t full_result = subtract
        ? (uint16_t)((uint16_t)before - (uint16_t)quick)
        : (uint16_t)((uint16_t)before + (uint16_t)quick);
    const uint8_t after = (uint8_t)full_result;
    uint16_t flags = (uint16_t)(sr & (uint16_t)~SR_ARITHMETIC_FLAGS);
    if (after == 0u) flags = (uint16_t)(flags | SR_Z);
    if ((after & UINT8_C(0x80)) != 0u) flags = (uint16_t)(flags | SR_N);
    const uint8_t quick_byte = (uint8_t)quick;
    const uint8_t overflow_bits = subtract
        ? (uint8_t)((before ^ quick_byte) & (before ^ after))
        : (uint8_t)(~(before ^ quick_byte) & (before ^ after));
    if ((overflow_bits & UINT8_C(0x80)) != 0u) flags = (uint16_t)(flags | SR_V);
    if ((subtract && before < quick_byte) || (!subtract && full_result > UINT8_MAX))
        flags = (uint16_t)(flags | SR_C | SR_X);
    *sr_out = flags;
    return after;
}

/* SUBQ.W for the guest-observed data-register form. */
static uint16_t subtract_quick_word(uint16_t sr, uint16_t before,
                                    unsigned quick, uint16_t *sr_out) {
    const uint32_t full_result = (uint32_t)before - (uint32_t)quick;
    const uint16_t after = (uint16_t)full_result;
    uint16_t flags = (uint16_t)(sr & (uint16_t)~SR_ARITHMETIC_FLAGS);
    if (after == 0u) flags = (uint16_t)(flags | SR_Z);
    if ((after & UINT16_C(0x8000)) != 0u) flags = (uint16_t)(flags | SR_N);
    if ((((before ^ (uint16_t)quick) & (before ^ after)) &
         UINT16_C(0x8000)) != 0u) flags = (uint16_t)(flags | SR_V);
    if (before < (uint16_t)quick) flags = (uint16_t)(flags | SR_C | SR_X);
    *sr_out = flags;
    return after;
}

static owned_cpu_status fetch_word(owned_cpu *cpu, uint32_t *cursor, uint16_t *word) {
    const uint32_t prefetch_pc = *cursor;
    owned_cpu_status status = read_word(cpu, *cursor, word);
    if (status == OWNED_CPU_OK) {
        /* Keep the 32-bit guest PC; mask only the physical bus transfer. */
        *cursor += UINT32_C(2);
        const size_t slot = cpu->fetch_trace_next;
        cpu->fetch_trace[slot] = (owned_cpu_fetch_trace_event){
            prefetch_pc, *cursor, *word, cpu->fetch_trace_run_sequence,
            cpu->total_cycles};
        cpu->fetch_trace_next = (slot + 1u) % OWNED_CPU_FETCH_TRACE_CAPACITY;
        if (cpu->fetch_trace_count < OWNED_CPU_FETCH_TRACE_CAPACITY)
            ++cpu->fetch_trace_count;
    }
    return status;
}

static void set_supervisor_status(owned_cpu *cpu, uint16_t value) {
    int old_supervisor = (cpu->sr & SR_S) != 0u;
    int new_supervisor = (value & SR_S) != 0u;
    if (old_supervisor != new_supervisor) {
        if (old_supervisor != 0) {
            cpu->ssp = cpu->address_registers[7];
            cpu->address_registers[7] = cpu->usp;
        } else {
            cpu->usp = cpu->address_registers[7];
            cpu->address_registers[7] = cpu->ssp;
        }
    }
    cpu->sr = value;
}

/* Every guest-visible write to an address register goes through here. A7 is
 * the active stack pointer (M68000 PRM section 2: SR.S selects the supervisor
 * or user stack pointer as A7), so a write to A7 also updates the banked
 * pointer of the active mode; the inactive bank is untouched and A0-A6 never
 * change either bank. State restore requires address_registers[7] to equal
 * the active bank, so the two must not drift apart. */
static void write_address_register(owned_cpu *cpu, unsigned index, uint32_t value) {
    cpu->address_registers[index] = value;
    if (index == 7u) {
        if ((cpu->sr & SR_S) != 0u) cpu->ssp = value;
        else cpu->usp = value;
    }
}

typedef struct {
    uint32_t address;
    uint32_t updated_base;
    uint64_t address_cycles;
    unsigned base_register;
    unsigned update_after_read;
    unsigned has_base_update;
} quick_memory_ea;

/* Resolve MC68000 data-alterable memory EAs for ADDQ/SUBQ. Keep address
 * register side effects deferred so the caller can preflight timing and
 * preserve the documented predecrement/postincrement commit boundaries. */
static owned_cpu_status resolve_quick_memory_ea(owned_cpu *cpu,
                                                 uint16_t opcode,
                                                 uint32_t *cursor,
                                                 unsigned width,
                                                 quick_memory_ea *ea) {
    const unsigned mode = (unsigned)((opcode >> 3) & 7u);
    const unsigned reg = (unsigned)(opcode & 7u);
    const unsigned base_step = width == 1u && reg == 7u ? 2u : width;
    const unsigned long_operand = width == 4u;
    memset(ea, 0, sizeof(*ea));

    switch (mode) {
        case 2u:
            ea->address = cpu->address_registers[reg];
            ea->address_cycles = long_operand != 0u ? UINT64_C(8) : UINT64_C(4);
            return OWNED_CPU_OK;
        case 3u:
            ea->address = cpu->address_registers[reg];
            ea->updated_base = ea->address + (uint32_t)base_step;
            ea->base_register = reg;
            ea->has_base_update = 1u;
            ea->update_after_read = 1u;
            ea->address_cycles = long_operand != 0u ? UINT64_C(8) : UINT64_C(4);
            return OWNED_CPU_OK;
        case 4u:
            ea->updated_base = cpu->address_registers[reg] - (uint32_t)base_step;
            ea->address = ea->updated_base;
            ea->base_register = reg;
            ea->has_base_update = 1u;
            ea->address_cycles = long_operand != 0u ? UINT64_C(10) : UINT64_C(6);
            return OWNED_CPU_OK;
        case 5u: {
            uint16_t displacement = 0u;
            owned_cpu_status status = fetch_word(cpu, cursor, &displacement);
            if (status != OWNED_CPU_OK) return status;
            ea->address = cpu->address_registers[reg] + sign_extend_word(displacement);
            ea->address_cycles = long_operand != 0u ? UINT64_C(12) : UINT64_C(8);
            return OWNED_CPU_OK;
        }
        case 6u: {
            uint16_t extension = 0u;
            owned_cpu_status status = fetch_word(cpu, cursor, &extension);
            if (status != OWNED_CPU_OK) return status;
            /* The MC68000 brief extension reserves bits 10..8. Full-format
             * 68020 extensions are outside this CPU subset. */
            if ((extension & UINT16_C(0x0700)) != 0u)
                return OWNED_CPU_UNSUPPORTED_OPCODE;
            const unsigned index_register = (unsigned)((extension >> 12) & 7u);
            uint32_t index = (extension & UINT16_C(0x8000)) != 0u
                ? cpu->address_registers[index_register]
                : cpu->data_registers[index_register];
            if ((extension & UINT16_C(0x0800)) == 0u)
                index = sign_extend_word((uint16_t)index);
            ea->address = cpu->address_registers[reg] + index +
                          sign_extend_byte((uint8_t)extension);
            ea->address_cycles = long_operand != 0u ? UINT64_C(14) : UINT64_C(10);
            return OWNED_CPU_OK;
        }
        case 7u:
            if (reg == 0u) {
                uint16_t absolute = 0u;
                owned_cpu_status status = fetch_word(cpu, cursor, &absolute);
                if (status != OWNED_CPU_OK) return status;
                ea->address = sign_extend_word(absolute);
                ea->address_cycles = long_operand != 0u ? UINT64_C(12) : UINT64_C(8);
                return OWNED_CPU_OK;
            }
            if (reg == 1u) {
                uint16_t high = 0u;
                uint16_t low = 0u;
                owned_cpu_status status = fetch_word(cpu, cursor, &high);
                if (status == OWNED_CPU_OK) status = fetch_word(cpu, cursor, &low);
                if (status != OWNED_CPU_OK) return status;
                ea->address = ((uint32_t)high << 16) | (uint32_t)low;
                ea->address_cycles = long_operand != 0u ? UINT64_C(16) : UINT64_C(12);
                return OWNED_CPU_OK;
            }
            return OWNED_CPU_UNSUPPORTED_OPCODE;
        default:
            return OWNED_CPU_UNSUPPORTED_OPCODE;
    }
}

static uint32_t addsubq_value(uint16_t sr, uint32_t before, unsigned quick,
                              unsigned width, int subtract, uint16_t *sr_out) {
    const uint64_t mask = width == 1u ? UINT64_C(0xff) :
                          width == 2u ? UINT64_C(0xffff) : UINT64_C(0xffffffff);
    const uint32_t sign_bit = width == 1u ? UINT32_C(0x80) :
                              width == 2u ? UINT32_C(0x8000) : UINT32_C(0x80000000);
    before &= (uint32_t)mask;
    const uint32_t operand = (uint32_t)quick;
    const uint64_t sum = (uint64_t)before + (uint64_t)operand;
    const uint32_t after = (uint32_t)((subtract
        ? (uint64_t)((uint32_t)(before - operand)) : sum) & mask);
    uint16_t flags = (uint16_t)(sr & (uint16_t)~SR_ARITHMETIC_FLAGS);
    if (after == 0u) flags = (uint16_t)(flags | SR_Z);
    if ((after & sign_bit) != 0u) flags = (uint16_t)(flags | SR_N);
    const uint32_t overflow = subtract
        ? ((before ^ operand) & (before ^ after))
        : (~(before ^ operand) & (before ^ after));
    if ((overflow & sign_bit) != 0u) flags = (uint16_t)(flags | SR_V);
    if ((subtract != 0 && before < operand) ||
        (subtract == 0 && sum > mask))
        flags = (uint16_t)(flags | SR_C | SR_X);
    *sr_out = flags;
    return after;
}

static int counter_can_add(uint64_t current, uint64_t amount) {
    return current <= UINT64_MAX - amount;
}

static int accounting_can_add(const owned_cpu *cpu, uint64_t instructions,
                              uint64_t instruction_cycles, uint64_t exception_cycles,
                              uint64_t idle_cycles, uint64_t total_cycles,
                              uint64_t reset_signals) {
    return counter_can_add(cpu->instructions, instructions) &&
           counter_can_add(cpu->instruction_cycles, instruction_cycles) &&
           counter_can_add(cpu->exception_cycles, exception_cycles) &&
           counter_can_add(cpu->idle_cycles, idle_cycles) &&
           counter_can_add(cpu->total_cycles, total_cycles) &&
           counter_can_add(cpu->reset_signal_events, reset_signals);
}

static owned_cpu_status preflight_event(const owned_cpu *cpu, step_kind kind,
                                        uint64_t cycles, uint64_t completed_instructions,
                                        uint64_t reset_signals) {
    uint64_t instruction_cycles = kind == STEP_INSTRUCTION ? cycles : 0u;
    uint64_t exception_cycles = kind == STEP_INSTRUCTION ? 0u : cycles;
    return accounting_can_add(cpu, completed_instructions, instruction_cycles,
                              exception_cycles, 0u, cycles, reset_signals)
               ? OWNED_CPU_OK
               : OWNED_CPU_COUNTER_OVERFLOW;
}

static void set_supervisor_stack_pointer(owned_cpu *cpu, uint32_t value) {
    cpu->address_registers[7] = value;
    cpu->ssp = value;
}

static owned_cpu_status push_word(owned_cpu *cpu, uint16_t value) {
    uint32_t stack_pointer = cpu->address_registers[7] - UINT32_C(2);
    write_address_register(cpu, 7u, stack_pointer);
    owned_cpu_status status = write_word(cpu, stack_pointer, value);
    if (status != OWNED_CPU_OK) {
        cpu->faulted = 1u;
        return OWNED_CPU_HOST_FAULT;
    }
    return OWNED_CPU_OK;
}

static owned_cpu_status push_long(owned_cpu *cpu, uint32_t value) {
    uint32_t stack_pointer = cpu->address_registers[7] - UINT32_C(4);
    write_address_register(cpu, 7u, stack_pointer);
    owned_cpu_status status = write_word(cpu, stack_pointer, (uint16_t)(value >> 16));
    if (status == OWNED_CPU_OK) {
        status = write_word(cpu, stack_pointer + UINT32_C(2), (uint16_t)value);
    }
    if (status != OWNED_CPU_OK) {
        cpu->faulted = 1u;
        return OWNED_CPU_HOST_FAULT;
    }
    return OWNED_CPU_OK;
}

static owned_cpu_status fetch_exception_vector(owned_cpu *cpu, unsigned vector,
                                                uint32_t *handler_pc) {
    uint32_t vector_address = (uint32_t)vector * UINT32_C(4);
    uint16_t high = 0u;
    uint16_t low = 0u;
    owned_cpu_status status = read_word(cpu, vector_address, &high);
    if (status == OWNED_CPU_OK) {
        status = read_word(cpu, vector_address + UINT32_C(2), &low);
    }
    if (status != OWNED_CPU_OK) {
        cpu->faulted = 1u;
        return OWNED_CPU_HOST_FAULT;
    }
    *handler_pc = ((uint32_t)high << 16) | (uint32_t)low;
    return OWNED_CPU_OK;
}

static owned_cpu_status enter_short_exception(owned_cpu *cpu, unsigned vector,
                                               uint16_t old_sr, uint32_t saved_pc,
                                               unsigned interrupt_level) {
    uint16_t new_sr = (uint16_t)((old_sr | SR_S) & (uint16_t)~SR_T1);
    if (interrupt_level != 0u) {
        new_sr = (uint16_t)((new_sr & (uint16_t)~SR_INTERRUPT_MASK) |
                            (uint16_t)(interrupt_level << 8));
    }
    set_supervisor_status(cpu, new_sr);

    owned_cpu_status status = push_long(cpu, saved_pc);
    if (status == OWNED_CPU_OK) {
        status = push_word(cpu, old_sr);
    }
    uint32_t handler_pc = 0u;
    if (status == OWNED_CPU_OK) {
        status = fetch_exception_vector(cpu, vector, &handler_pc);
    }
    if (status != OWNED_CPU_OK) {
        cpu->faulted = 1u;
        return OWNED_CPU_HOST_FAULT;
    }

    cpu->pc = handler_pc;
    cpu->previous_pc = saved_pc;
    cpu->last_exception_vector = (uint8_t)vector;
    cpu->stopped = 0u;
    return OWNED_CPU_OK;
}

static owned_cpu_status enter_address_exception(owned_cpu *cpu, uint32_t fault_pc,
                                                  uint16_t instruction_register,
                                                  uint32_t fault_address,
                                                  int instruction_access, int read_access) {
    const uint16_t old_sr = cpu->sr;
    const unsigned function_code = (old_sr & SR_S) != 0u
                                       ? (instruction_access != 0 ? 6u : 5u)
                                       : (instruction_access != 0 ? 2u : 1u);
    const uint16_t status_word = (uint16_t)((read_access != 0 ? UINT16_C(0x0010) : 0u) |
                                            (instruction_access == 0 ? UINT16_C(0x0008) : 0u) |
                                            (uint16_t)function_code);
    const uint16_t new_sr = (uint16_t)((old_sr | SR_S) & (uint16_t)~SR_T1);
    set_supervisor_status(cpu, new_sr);

    owned_cpu_status status = push_long(cpu, fault_pc);
    if (status == OWNED_CPU_OK) {
        status = push_word(cpu, old_sr);
    }
    if (status == OWNED_CPU_OK) {
        status = push_word(cpu, instruction_register);
    }
    if (status == OWNED_CPU_OK) {
        status = push_long(cpu, fault_address);
    }
    if (status == OWNED_CPU_OK) {
        status = push_word(cpu, status_word);
    }
    uint32_t handler_pc = 0u;
    if (status == OWNED_CPU_OK) {
        status = fetch_exception_vector(cpu, 3u, &handler_pc);
    }
    if (status != OWNED_CPU_OK) {
        cpu->faulted = 1u;
        return OWNED_CPU_HOST_FAULT;
    }

    cpu->pc = handler_pc;
    cpu->previous_pc = fault_pc;
    cpu->last_exception_vector = 3u;
    cpu->stopped = 0u;
    return OWNED_CPU_OK;
}

static int condition_true(uint16_t sr, unsigned condition) {
    const int c = (sr & SR_C) != 0u;
    const int v = (sr & SR_V) != 0u;
    const int z = (sr & SR_Z) != 0u;
    const int n = (sr & SR_N) != 0u;
    switch (condition) {
        case 2u: return !c && !z;       /* HI */
        case 3u: return c || z;         /* LS */
        case 4u: return !c;             /* CC */
        case 5u: return c;              /* CS */
        case 6u: return !z;             /* NE */
        case 7u: return z;              /* EQ */
        case 8u: return !v;             /* VC */
        case 9u: return v;              /* VS */
        case 10u: return !n;            /* PL */
        case 11u: return n;             /* MI */
        case 12u: return n == v;         /* GE */
        case 13u: return n != v;         /* LT */
        case 14u: return !z && n == v;   /* GT */
        case 15u: return z || n != v;    /* LE */
        default: return 0;
    }
}

static void set_move_flags(owned_cpu *cpu, uint32_t result) {
    cpu->sr = (uint16_t)(cpu->sr & (uint16_t)~SR_MOVE_FLAGS);
    if (result == 0u) {
        cpu->sr = (uint16_t)(cpu->sr | SR_Z);
    }
    if ((result & UINT32_C(0x80000000)) != 0u) {
        cpu->sr = (uint16_t)(cpu->sr | SR_N);
    }
}

static void set_move_word_flags(owned_cpu *cpu, uint16_t result) {
    cpu->sr = (uint16_t)(cpu->sr & (uint16_t)~SR_MOVE_FLAGS);
    if (result == 0u) cpu->sr = (uint16_t)(cpu->sr | SR_Z);
    if ((result & UINT16_C(0x8000)) != 0u) cpu->sr = (uint16_t)(cpu->sr | SR_N);
}

static void add_quick_long(owned_cpu *cpu, unsigned reg, unsigned quick) {
    uint32_t before = cpu->data_registers[reg];
    uint64_t full_sum = (uint64_t)before + (uint64_t)quick;
    uint32_t after = (uint32_t)full_sum;
    uint16_t flags = (uint16_t)(cpu->sr & (uint16_t)~SR_ARITHMETIC_FLAGS);
    if (after == 0u) {
        flags = (uint16_t)(flags | SR_Z);
    }
    if ((after & UINT32_C(0x80000000)) != 0u) {
        flags = (uint16_t)(flags | SR_N);
    }
    if (((~(before ^ (uint32_t)quick) & (before ^ after)) & UINT32_C(0x80000000)) != 0u) {
        flags = (uint16_t)(flags | SR_V);
    }
    if (full_sum > UINT32_MAX) {
        flags = (uint16_t)(flags | SR_C | SR_X);
    }
    cpu->data_registers[reg] = after;
    cpu->sr = flags;
}

static void subtract_quick_long(owned_cpu *cpu, unsigned reg, unsigned quick) {
    const uint32_t before = cpu->data_registers[reg];
    const uint32_t after = before - (uint32_t)quick;
    uint16_t flags = (uint16_t)(cpu->sr & (uint16_t)~SR_ARITHMETIC_FLAGS);
    if (after == 0u) flags = (uint16_t)(flags | SR_Z);
    if ((after & UINT32_C(0x80000000)) != 0u) flags = (uint16_t)(flags | SR_N);
    if ((((before ^ (uint32_t)quick) & (before ^ after)) &
         UINT32_C(0x80000000)) != 0u) flags = (uint16_t)(flags | SR_V);
    if (before < (uint32_t)quick) flags = (uint16_t)(flags | SR_C | SR_X);
    cpu->data_registers[reg] = after;
    cpu->sr = flags;
}

static void add_quick_word(owned_cpu *cpu, unsigned reg, unsigned quick) {
    const uint16_t before = (uint16_t)cpu->data_registers[reg];
    const uint32_t full_sum = (uint32_t)before + (uint32_t)quick;
    const uint16_t after = (uint16_t)full_sum;
    uint16_t flags = (uint16_t)(cpu->sr & (uint16_t)~SR_ARITHMETIC_FLAGS);
    if (after == 0u) flags = (uint16_t)(flags | SR_Z);
    if ((after & UINT16_C(0x8000)) != 0u) flags = (uint16_t)(flags | SR_N);
    if (((uint16_t)(~(before ^ (uint16_t)quick) & (before ^ after)) &
         UINT16_C(0x8000)) != 0u) flags = (uint16_t)(flags | SR_V);
    if (full_sum > UINT16_MAX) flags = (uint16_t)(flags | SR_C | SR_X);
    cpu->data_registers[reg] =
        (cpu->data_registers[reg] & UINT32_C(0xffff0000)) | after;
    cpu->sr = flags;
}

static void add_quick_byte(owned_cpu *cpu, unsigned reg, unsigned quick) {
    const uint8_t before = (uint8_t)cpu->data_registers[reg];
    const uint16_t full_sum = (uint16_t)before + (uint16_t)quick;
    const uint8_t after = (uint8_t)full_sum;
    uint16_t flags = (uint16_t)(cpu->sr & (uint16_t)~SR_ARITHMETIC_FLAGS);
    if (after == 0u) flags = (uint16_t)(flags | SR_Z);
    if ((after & UINT8_C(0x80)) != 0u) flags = (uint16_t)(flags | SR_N);
    if (((uint8_t)(~(before ^ (uint8_t)quick) & (before ^ after)) & UINT8_C(0x80)) != 0u)
        flags = (uint16_t)(flags | SR_V);
    if (full_sum > UINT8_MAX) flags = (uint16_t)(flags | SR_C | SR_X);
    cpu->data_registers[reg] = (cpu->data_registers[reg] & UINT32_C(0xffffff00)) | after;
    cpu->sr = flags;
}

static void add_long_register(owned_cpu *cpu, unsigned source_reg,
                              unsigned destination_reg) {
    const uint32_t source = cpu->data_registers[source_reg];
    const uint32_t destination = cpu->data_registers[destination_reg];
    const uint64_t full_sum = (uint64_t)source + (uint64_t)destination;
    const uint32_t result = (uint32_t)full_sum;
    uint16_t flags = (uint16_t)(cpu->sr & (uint16_t)~SR_ARITHMETIC_FLAGS);
    if (result == 0u) flags = (uint16_t)(flags | SR_Z);
    if ((result & UINT32_C(0x80000000)) != 0u)
        flags = (uint16_t)(flags | SR_N);
    if (((~(source ^ destination) & (destination ^ result)) &
         UINT32_C(0x80000000)) != 0u)
        flags = (uint16_t)(flags | SR_V);
    if (full_sum > UINT32_MAX) flags = (uint16_t)(flags | SR_C | SR_X);
    cpu->data_registers[destination_reg] = result;
    cpu->sr = flags;
}

static void add_word_register(owned_cpu *cpu, unsigned source_reg, unsigned destination_reg) {
    const uint16_t source = (uint16_t)cpu->data_registers[source_reg];
    const uint16_t destination = (uint16_t)cpu->data_registers[destination_reg];
    const uint32_t full_sum = (uint32_t)source + (uint32_t)destination;
    const uint16_t result = (uint16_t)full_sum;
    uint16_t flags = (uint16_t)(cpu->sr & (uint16_t)~SR_ARITHMETIC_FLAGS);
    if (result == 0u) flags = (uint16_t)(flags | SR_Z);
    if ((result & UINT16_C(0x8000)) != 0u) flags = (uint16_t)(flags | SR_N);
    if (((uint16_t)(~(source ^ destination) & (destination ^ result)) & UINT16_C(0x8000)) != 0u) {
        flags = (uint16_t)(flags | SR_V);
    }
    if (full_sum > UINT16_MAX) flags = (uint16_t)(flags | SR_C | SR_X);
    cpu->data_registers[destination_reg] =
        (cpu->data_registers[destination_reg] & UINT32_C(0xffff0000)) | result;
    cpu->sr = flags;
}

static owned_cpu_status execute_one(owned_cpu *cpu, uint32_t *next_pc, uint16_t *opcode,
                                    uint64_t *cycles, step_kind *kind) {
    const uint32_t instruction_pc = cpu->pc;
    uint32_t cursor = instruction_pc;
    *kind = STEP_INSTRUCTION;
    if ((instruction_pc & 1u) != 0u) {
        cpu->fault_pc = instruction_pc;
        cpu->instruction_register = 0u;
        owned_cpu_status overflow = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                                    EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
        if (overflow != OWNED_CPU_OK) return overflow;
        owned_cpu_status address_status = enter_address_exception(
            cpu, instruction_pc, 0u, instruction_pc, 1, 1);
        if (address_status != OWNED_CPU_OK) return address_status;
        *next_pc = cpu->pc;
        *kind = STEP_ADDRESS_EXCEPTION;
        *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
        return OWNED_CPU_OK;
    }
    owned_cpu_status status = fetch_word(cpu, &cursor, opcode);
    if (status != OWNED_CPU_OK) {
        cpu->fault_pc = instruction_pc;
        cpu->instruction_register = 0u;
        return status;
    }
    cpu->instruction_register = *opcode;

    if (*opcode == UINT16_C(0x4e75)) {
        uint16_t return_high = 0u;
        uint16_t return_low = 0u;
        const uint32_t stack = cpu->address_registers[7];
        status = read_word(cpu, stack, &return_high);
        if (status == OWNED_CPU_OK)
            status = read_word(cpu, stack + UINT32_C(2), &return_low);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        /* M68000 PRM §4 RTS (p. 4-169): (SP)->PC and SP+4->SP.
         * User's Manual Table 8-12: 16 clocks, 4 reads, 0 writes. */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(16), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        write_address_register(cpu, 7u, stack + UINT32_C(4));
        cursor = ((uint32_t)return_high << 16) | (uint32_t)return_low;
        *cycles = UINT64_C(16);
    } else if ((*opcode & UINT16_C(0xfff8)) == UINT16_C(0x4ed0)) {
        /* JMP (An). MC68000 User's Manual Rev. 9.1, Table 8-10
         * (printed p. 8-8): 8(2/0). The target is selected without fetching
         * the instruction at that target. */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(8), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        cursor = cpu->address_registers[(unsigned)(*opcode & 7u)];
        *cycles = UINT64_C(8);
    } else if ((*opcode & UINT16_C(0xfff8)) == UINT16_C(0x4ee8)) {
        uint16_t encoded_displacement = 0u;
        status = fetch_word(cpu, &cursor, &encoded_displacement);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        /* JMP (d16,An): PRM §2.2.6 defines the signed displacement and §4
         * JMP pp. 4-108 to 4-109 admits this control EA and changes PC without
         * changing condition codes. UM Rev. 9.1 Table 8-10 (printed p. 8-8)
         * gives 10(2/0); the no-prefetch core reads opcode and displacement,
         * leaving the target fetch to the next CPU step. An odd target thus
         * raises its address error on that later instruction fetch. */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(10), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        const unsigned base_register = (unsigned)(*opcode & 7u);
        cursor = cpu->address_registers[base_register] +
            sign_extend_word(encoded_displacement);
        *cycles = UINT64_C(10);
    } else if (*opcode == UINT16_C(0x4efa)) {
        uint16_t encoded_displacement = 0u;
        status = fetch_word(cpu, &cursor, &encoded_displacement);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        /* JMP (d16,PC): the signed displacement is added to the address of
         * its extension word (PRM §§2.2.11 and 4 JMP, pp. 2-13 and 4-108).
         * The MC68000 User's Manual Rev. 9.1 Table 8-10 (printed p. 8-8)
         * specifies 10(2/0). The no-prefetch core reads the opcode and
         * extension word; the target instruction is not fetched here. */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(10), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        const uint32_t displacement = (encoded_displacement & UINT16_C(0x8000)) != 0u
            ? (UINT32_C(0xffff0000) | (uint32_t)encoded_displacement)
            : (uint32_t)encoded_displacement;
        cursor = (instruction_pc + UINT32_C(2)) + displacement;
        *cycles = UINT64_C(10);
    } else if (*opcode == UINT16_C(0x4ef8)) {
        uint16_t encoded_address = 0u;
        status = fetch_word(cpu, &cursor, &encoded_address);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        /* JMP (xxx).W: the MC68000 absolute-short EA is sign-extended to the
         * full logical address. UM Rev. 9.1 Table 8-10 (printed p. 8-8) gives
         * 10(2/0); PRM §2.2.10 defines sign extension and §4 JMP p. 4-108
         * changes PC without changing condition codes. This no-prefetch core
         * reads the opcode and address extension only; it does not fetch the
         * jump target. */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(10), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        cursor = (encoded_address & UINT16_C(0x8000)) != 0u
            ? UINT32_C(0xffff0000) | (uint32_t)encoded_address
            : (uint32_t)encoded_address;
        *cycles = UINT64_C(10);
    } else if (*opcode == UINT16_C(0x4ef9)) {
        uint16_t high = 0u;
        uint16_t low = 0u;
        status = fetch_word(cpu, &cursor, &high);
        if (status == OWNED_CPU_OK) status = fetch_word(cpu, &cursor, &low);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        /* Motorola M68000 Family Programmer's Reference Manual, JMP,
         * section 4, p. 4-108: destination effective address becomes PC.
         * The MC68000 User's Manual timing table 9-16 gives 12 clocks for
         * absolute long. Differential semantics; hardware timing may vary. */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(12), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        cursor = ((uint32_t)high << 16) | (uint32_t)low;
        *cycles = UINT64_C(12);
    } else if ((*opcode & UINT16_C(0xfff8)) == UINT16_C(0x51c8)) {
        uint16_t encoded_displacement = 0u;
        status = fetch_word(cpu, &cursor, &encoded_displacement);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const unsigned reg = (unsigned)(*opcode & 7u);
        const uint16_t count = (uint16_t)cpu->data_registers[reg];
        const uint16_t decremented = (uint16_t)(count - UINT16_C(1));
        const int expired = decremented == UINT16_MAX;
        const uint64_t instruction_cycles = expired ? UINT64_C(14) : UINT64_C(10);
        /* Motorola M68000 Family PRM §4 DBcc, pp. 4-90–4-91: DBF always
         * decrements Dn[15:0], preserves the upper word and flags, and branches
         * from opcode address+2 unless the result is -1. User's Manual
         * Table 8-9, p. 8-7: cc false and count not expired 10(2/0), counter
         * expired 14(3/0). (Section 9 is the MC68010.) */
        status = preflight_event(cpu, STEP_INSTRUCTION, instruction_cycles, 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        cpu->data_registers[reg] =
            (cpu->data_registers[reg] & UINT32_C(0xffff0000)) | (uint32_t)decremented;
        if (!expired) {
            uint32_t displacement = (uint32_t)encoded_displacement;
            if ((displacement & UINT32_C(0x8000)) != 0u)
                displacement |= UINT32_C(0xffff0000);
            cursor = instruction_pc + UINT32_C(2) + displacement;
        }
        *cycles = instruction_cycles;
    } else if (*opcode == UINT16_C(0x6000)) {
        uint16_t encoded_displacement = 0u;
        status = fetch_word(cpu, &cursor, &encoded_displacement);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        /* BRA.W uses the word after the opcode and keeps all condition codes
         * unchanged (PRM section 4 BRA, pp. 4-55 to 4-56). The displacement
         * is relative to opcode+2. MC68000 UM Rev. 9.1 Table 8-9 (printed
         * p. 8-7) specifies 10(2/0); no target fetch is modeled. */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(10), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        const uint32_t displacement = (encoded_displacement & UINT16_C(0x8000)) != 0u
            ? (UINT32_C(0xffff0000) | (uint32_t)encoded_displacement)
            : (uint32_t)encoded_displacement;
        cursor = (instruction_pc + UINT32_C(2)) + displacement;
        *cycles = UINT64_C(10);
    } else if ((*opcode & UINT16_C(0xff00)) == UINT16_C(0x6000) &&
               (*opcode & UINT16_C(0x00ff)) != 0u) {
        /* BRA byte (plan 05-20, guest-observed): PC + 2 + sign-extended 8-bit
         * displacement, condition codes unaffected (PRM section 4 BRA,
         * p. 4-55). Displacement byte 0 is the word form (BRA.W); condition
         * 1 is handled by the BSR branch below. User's Manual Rev. 9.1
         * Table 8-9 (p. 8-7): BRA byte 10(2/0), the second read being the
         * target refill. */
        const uint64_t instruction_cycles = UINT64_C(10);
        status = preflight_event(cpu, STEP_INSTRUCTION, instruction_cycles, 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint32_t displacement = (uint32_t)(*opcode & UINT16_C(0x00ff));
        if ((displacement & UINT32_C(0x80)) != 0u)
            displacement |= UINT32_C(0xffffff00);
        cursor = instruction_pc + UINT32_C(2) + displacement;
        *cycles = instruction_cycles;
    } else if ((*opcode & UINT16_C(0xf000)) == UINT16_C(0x6000) &&
               ((*opcode >> 8) & 15u) >= 2u && (*opcode & UINT16_C(0x00ff)) != 0u) {
        const unsigned condition = (unsigned)((*opcode >> 8) & 15u);
        const int taken = condition_true(cpu->sr, condition);
        const uint64_t instruction_cycles = taken ? UINT64_C(10) : UINT64_C(8);
        /* Bcc byte: MC68000 User's Manual Rev. 9.1 Table 8-9 (p. 8-7):
         * 10(2/0) taken, 8(1/0) not taken. */
        status = preflight_event(cpu, STEP_INSTRUCTION, instruction_cycles, 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        if (taken) {
            uint32_t displacement = (uint32_t)(*opcode & UINT16_C(0x00ff));
            if ((displacement & UINT32_C(0x80)) != 0u)
                displacement |= UINT32_C(0xffffff00);
            cursor = instruction_pc + UINT32_C(2) + displacement;
        }
        *cycles = instruction_cycles;
    } else if ((*opcode & UINT16_C(0xf0ff)) == UINT16_C(0x6000) &&
               ((*opcode >> 8) & 15u) >= 2u) {
        uint16_t encoded_displacement = 0u;
        status = fetch_word(cpu, &cursor, &encoded_displacement);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        /* Bcc word: MC68000 User's Manual Rev. 9.1, Table 8-9 (printed
         * p. 8-7): 10(2/0) taken, 12(2/0) not taken. Displacement is
         * relative to the extension-word address. */
        const unsigned condition = (unsigned)((*opcode >> 8) & 15u);
        const int taken = condition_true(cpu->sr, condition);
        const uint64_t instruction_cycles = taken ? UINT64_C(10) : UINT64_C(12);
        status = preflight_event(cpu, STEP_INSTRUCTION, instruction_cycles, 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        if (taken) {
            uint32_t displacement = (uint32_t)encoded_displacement;
            if ((displacement & UINT32_C(0x8000)) != 0u)
                displacement |= UINT32_C(0xffff0000);
            cursor = instruction_pc + UINT32_C(2) + displacement;
        }
        *cycles = instruction_cycles;
    } else if ((*opcode & UINT16_C(0xff00)) == UINT16_C(0x6100) &&
               (*opcode & UINT16_C(0x00ff)) != 0u) {
        /* BSR byte: PC+2 is both the displacement base and pushed return PC.
         * PRM §4 BSR, pp. 4-59–4-60. UM Rev. 9.1 Table 8-9 p. 8-7 gives
         * 18 clocks (2 reads, 2 writes). A word push to an odd active SP is
         * an address error before any stack transfer (UM §6.3.10). */
        const uint32_t destination = cpu->address_registers[7] - UINT32_C(4);
        if ((destination & UINT32_C(1)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             destination, 0, 0);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(18), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        status = push_long(cpu, cursor);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        uint32_t displacement = (uint32_t)(*opcode & UINT16_C(0x00ff));
        if ((displacement & UINT32_C(0x80)) != 0u)
            displacement |= UINT32_C(0xffffff00);
        cursor = instruction_pc + UINT32_C(2) + displacement;
        *cycles = UINT64_C(18);
    } else if (*opcode == UINT16_C(0x6100)) {
        uint16_t encoded_displacement = 0u;
        status = fetch_word(cpu, &cursor, &encoded_displacement);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        uint32_t displacement = (uint32_t)encoded_displacement;
        if ((displacement & UINT32_C(0x8000)) != 0u)
            displacement |= UINT32_C(0xffff0000);
        const uint32_t destination = cpu->address_registers[7] - UINT32_C(4);
        if ((destination & UINT32_C(1)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             destination, 0, 0);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        /* M68000 PRM §4 BSR: push return PC and branch relative to the
         * extension-word address. User's Manual Table 8-9, p. 8-7: word BSR
         * takes 18 clocks (2 reads, 2 writes). */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(18), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        status = push_long(cpu, cursor);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        cursor = (instruction_pc + UINT32_C(2)) + displacement;
        *cycles = UINT64_C(18);
    } else if ((*opcode & UINT16_C(0xf1ff)) == UINT16_C(0x20bc)) {
        uint16_t value_high = 0u;
        uint16_t value_low = 0u;
        status = fetch_word(cpu, &cursor, &value_high);
        if (status == OWNED_CPU_OK) status = fetch_word(cpu, &cursor, &value_low);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const unsigned address_register = (unsigned)((*opcode >> 9) & 7u);
        const uint32_t destination = cpu->address_registers[address_register];
        if ((destination & UINT32_C(1)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION, EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             destination, 0, 0);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        const uint32_t value = ((uint32_t)value_high << 16) | value_low;
        /* MOVE.L #<data>,(An) (plan 05-20, guest-observed). Other sizes and
         * destination modes stay unsupported. PRM section 4 MOVE, pp. 4-116 to
         * 4-118: high word then low word, N/Z from the long value, V/C
         * cleared, X unchanged, An not modified. User's Manual Rev. 9.1
         * Table 8-3 (printed p. 8-3): immediate to (An) 20(3/2). */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(20), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        status = write_word(cpu, destination, value_high);
        if (status == OWNED_CPU_OK)
            status = write_word(cpu, destination + UINT32_C(2), value_low);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        set_move_flags(cpu, value);
        *cycles = UINT64_C(20);
    } else if ((*opcode & UINT16_C(0xf1ff)) == UINT16_C(0x20fc)) {
        uint16_t value_high = 0u;
        uint16_t value_low = 0u;
        status = fetch_word(cpu, &cursor, &value_high);
        if (status == OWNED_CPU_OK) status = fetch_word(cpu, &cursor, &value_low);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const unsigned address_register = (unsigned)((*opcode >> 9) & 7u);
        const uint32_t destination = cpu->address_registers[address_register];
        if ((destination & UINT32_C(1)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION, EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             destination, 0, 0);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        const uint32_t value = ((uint32_t)value_high << 16) | value_low;
        /* MOVE.L #<data>,(An)+: MC68000 User's Manual Rev. 9.1 Table 8-3
         * (printed p. 8-3): 20(3/2). */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(20), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        status = write_word(cpu, destination, value_high);
        if (status == OWNED_CPU_OK)
            status = write_word(cpu, destination + UINT32_C(2), value_low);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        write_address_register(cpu, address_register, destination + UINT32_C(4));
        set_move_flags(cpu, value);
        *cycles = UINT64_C(20);
    } else if ((*opcode & UINT16_C(0xf1ff)) == UINT16_C(0x21fc)) {
        uint16_t value_high = 0u;
        uint16_t value_low = 0u;
        uint16_t address_high = 0u;
        uint16_t address_low = 0u;
        status = fetch_word(cpu, &cursor, &value_high);
        if (status == OWNED_CPU_OK) status = fetch_word(cpu, &cursor, &value_low);
        if (status == OWNED_CPU_OK) status = fetch_word(cpu, &cursor, &address_high);
        if (status == OWNED_CPU_OK) status = fetch_word(cpu, &cursor, &address_low);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint32_t destination = ((uint32_t)address_high << 16) | address_low;
        if ((destination & UINT32_C(1)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION, EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             destination, 0, 0);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        const uint32_t value = ((uint32_t)value_high << 16) | value_low;
        /* MOVE.L #<data>,(xxx).L: MC68000 User's Manual Rev. 9.1 Table 8-3
         * (printed p. 8-3): 28(5/2). */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(28), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        status = write_word(cpu, destination, value_high);
        if (status == OWNED_CPU_OK)
            status = write_word(cpu, destination + UINT32_C(2), value_low);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        set_move_flags(cpu, value);
        *cycles = UINT64_C(28);
    } else if ((*opcode & UINT16_C(0xf1ff)) == UINT16_C(0x217c)) {
        uint16_t value_high = 0u;
        uint16_t value_low = 0u;
        uint16_t encoded_displacement = 0u;
        status = fetch_word(cpu, &cursor, &value_high);
        if (status == OWNED_CPU_OK) status = fetch_word(cpu, &cursor, &value_low);
        if (status == OWNED_CPU_OK) status = fetch_word(cpu, &cursor, &encoded_displacement);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        uint32_t displacement = (uint32_t)encoded_displacement;
        if ((displacement & UINT32_C(0x8000)) != 0u)
            displacement |= UINT32_C(0xffff0000);
        const unsigned address_register = (unsigned)((*opcode >> 9) & 7u);
        const uint32_t destination = cpu->address_registers[address_register] + displacement;
        if ((destination & UINT32_C(1)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION, EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             destination, 0, 0);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        const uint32_t value = ((uint32_t)value_high << 16) | (uint32_t)value_low;
        /* MOVE.L #<data>,(d16,An): MC68000 User's Manual Rev. 9.1 Table 8-3
         * (printed p. 8-3): 24(4/2). */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(24), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        status = write_word(cpu, destination, value_high);
        if (status == OWNED_CPU_OK)
            status = write_word(cpu, destination + UINT32_C(2), value_low);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        set_move_flags(cpu, value);
        *cycles = UINT64_C(24);
    } else if ((*opcode & UINT16_C(0xf1ff)) == UINT16_C(0x203c)) {
        uint16_t high = 0u;
        uint16_t low = 0u;
        status = fetch_word(cpu, &cursor, &high);
        if (status == OWNED_CPU_OK) status = fetch_word(cpu, &cursor, &low);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint32_t value = ((uint32_t)high << 16) | (uint32_t)low;
        /* MOVE.L #<data>,Dn sets N/Z/V/C and preserves X. Motorola/NXP
         * MC68000 User's Manual Rev. 9.1 Table 8-3 (printed p. 8-3):
         * 12(3/0). */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(12), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        cpu->data_registers[(*opcode >> 9) & 7u] = value;
        set_move_flags(cpu, value);
        *cycles = UINT64_C(12);
    } else if ((*opcode & UINT16_C(0xf1ff)) == UINT16_C(0x207c)) {
        uint16_t high = 0u;
        uint16_t low = 0u;
        status = fetch_word(cpu, &cursor, &high);
        if (status == OWNED_CPU_OK) status = fetch_word(cpu, &cursor, &low);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint32_t value = ((uint32_t)high << 16) | (uint32_t)low;
        /* MOVEA.L #<data>,An loads all 32 bits without changing flags.
         * Motorola PRM §4 MOVEA, pp. 4-119–4-120; UM Rev. 9.1 Table 8-3,
         * p. 8-3: immediate long takes 12(3/0). */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(12), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        write_address_register(cpu, (unsigned)((*opcode >> 9) & 7u), value);
        *cycles = UINT64_C(12);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0x2040)) {
        const unsigned source_register = (unsigned)(*opcode & 7u);
        const unsigned destination_register = (unsigned)((*opcode >> 9) & 7u);
        /* MOVEA.L Dn,An copies the full data register without changing flags.
         * Motorola M68000 Family PRM §4 MOVEA, pp. 4-119–4-120; User's Manual
         * Table 8-3, p. 8-3: Dn to An costs 4(1/0). */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(4), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        write_address_register(cpu, destination_register,
                               cpu->data_registers[source_register]);
        *cycles = UINT64_C(4);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0x2048)) {
        const unsigned source_register = (unsigned)(*opcode & 7u);
        const unsigned destination_register = (unsigned)((*opcode >> 9) & 7u);
        const uint32_t value = cpu->address_registers[source_register];
        /* Motorola M68000 User's Manual Table 8-3, p. 8-3: MOVE.L An,An
         * takes 4 clocks (1 read, 0 writes). The address-register destination
         * selects MOVEA semantics, so the full value moves without flag changes. */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(4), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        write_address_register(cpu, destination_register, value);
        *cycles = UINT64_C(4);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0x2140)) {
        /* MOVE.L Dn,(d16,An): admit only data-register source mode 000 and
         * displacement destination mode 101 (guest demanded, plan 05-27). */
        uint16_t displacement = 0u;
        status = fetch_word(cpu, &cursor, &displacement);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const unsigned source_register = (unsigned)(*opcode & 7u);
        const unsigned base_register = (unsigned)((*opcode >> 9) & 7u);
        const uint32_t value = cpu->data_registers[source_register];
        const uint32_t destination = cpu->address_registers[base_register] +
                                     sign_extend_word(displacement);
        if ((destination & 1u) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION, EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             destination, 0, 0);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        /* MOVE sets N/Z from the longword, clears V/C, and preserves X:
         * Motorola M68000 Family PRM MOVE, pp. 4-116 to 4-118. User's Manual
         * Rev. 9.1 Table 8-3 (printed p. 8-3): Dn to (d16,An) is 16(2/2).
         * The source and extension are two word reads; the longword stores
         * high word first, then low word. */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(16), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        status = write_word(cpu, destination, (uint16_t)(value >> 16));
        if (status == OWNED_CPU_OK)
            status = write_word(cpu, destination + UINT32_C(2), (uint16_t)value);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        set_move_flags(cpu, value);
        *cycles = UINT64_C(16);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0x2180)) {
        /* MOVE.L Dn,(d8,An,Xn) (guest demanded, plan 05-27). Admit only the
         * MC68000 brief index extension; bits 10-8 are reserved and remain
         * unsupported. PRM §2.2.7, p. 2-9: An + sign-extended d8 + the
         * word/long index. PRM MOVE, pp. 4-116 to 4-118: N/Z from the
         * longword, V/C cleared, X preserved. User's Manual Rev. 9.1
         * Table 8-3 (p. 8-3): Dn to indexed destination is 18(2/2). */
        uint16_t extension = 0u;
        status = fetch_word(cpu, &cursor, &extension);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        if ((extension & UINT16_C(0x0700)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return OWNED_CPU_UNSUPPORTED_OPCODE;
        }
        const unsigned index_register = (unsigned)((extension >> 12) & 7u);
        const unsigned base_register = (unsigned)((*opcode >> 9) & 7u);
        const unsigned source_register = (unsigned)(*opcode & 7u);
        const uint32_t index_full = (extension & UINT16_C(0x8000)) != 0u
            ? cpu->address_registers[index_register]
            : cpu->data_registers[index_register];
        const uint32_t index = (extension & UINT16_C(0x0800)) != 0u
            ? index_full
            : sign_extend_word(index_full);
        const uint32_t destination = cpu->address_registers[base_register] +
                                     sign_extend_byte(extension) +
                                     index;
        if ((destination & UINT32_C(1)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             destination, 0, 0);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        const uint32_t value = cpu->data_registers[source_register];
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(18), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        status = write_word(cpu, destination, (uint16_t)(value >> 16));
        if (status == OWNED_CPU_OK)
            status = write_word(cpu, destination + UINT32_C(2), (uint16_t)value);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        set_move_flags(cpu, value);
        *cycles = UINT64_C(18);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0x2198)) {
        /* MOVE.L (An)+,(d8,An,Xn) is the next guest-observed transfer. The
         * PRM §2.2.4 p. 2-6 defines the four-byte source postincrement and
         * §2.2.7/§2.4 the MC68000 brief-index destination. The manual does not
         * specify source/destination alias order; matching pinned MAME
         * 31e52312's x2198_move_l_pi_071234fc is differential evidence only.
         * Table 8-3 p. 8-3 gives 26(4/2): opcode, brief extension and two
         * source reads, then two destination writes. UM Figure 2-6 p. 2-7
         * documents generic longword word layout/access order; no instruction-
         * specific partial-store chronology is asserted. */
        uint16_t destination_extension = 0u;
        status = fetch_word(cpu, &cursor, &destination_extension);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        if ((destination_extension & UINT16_C(0x0700)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return OWNED_CPU_UNSUPPORTED_OPCODE;
        }
        const unsigned source_base_register = (unsigned)(*opcode & 7u);
        const unsigned destination_base_register =
            (unsigned)((*opcode >> 9) & 7u);
        const uint32_t source_address = cpu->address_registers[source_base_register];
        if ((source_address & UINT32_C(1)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             source_address, 0, 1);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(26), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint16_t value_high = 0u;
        uint16_t value_low = 0u;
        status = read_word(cpu, source_address, &value_high);
        if (status == OWNED_CPU_OK)
            status = read_word(cpu, source_address + UINT32_C(2), &value_low);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        write_address_register(cpu, source_base_register,
                               source_address + UINT32_C(4));
        const unsigned index_register =
            (unsigned)((destination_extension >> 12) & 7u);
        const uint32_t index_full =
            (destination_extension & UINT16_C(0x8000)) != 0u
                ? cpu->address_registers[index_register]
                : cpu->data_registers[index_register];
        const uint32_t index =
            (destination_extension & UINT16_C(0x0800)) != 0u
                ? index_full
                : sign_extend_word(index_full);
        const uint32_t destination_address =
            cpu->address_registers[destination_base_register] +
            sign_extend_byte(destination_extension) + index;
        if ((destination_address & UINT32_C(1)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             destination_address, 0, 0);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = write_word(cpu, destination_address, value_high);
        if (status == OWNED_CPU_OK)
            status = write_word(cpu, destination_address + UINT32_C(2), value_low);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint32_t value = ((uint32_t)value_high << 16) | value_low;
        set_move_flags(cpu, value);
        *cycles = UINT64_C(26);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0x21b0)) {
        /* MOVE.L (d8,An,Xn),(d8,An,Xn) is one of the bounded guest-observed
         * memory-to-memory forms. Fetch source then destination brief
         * extensions; reject full-format/scaled extensions before data access.
         * PRM §2.2.7 defines signed d8 and word/long indexes. PRM MOVE,
         * pp. 4-116 to 4-118, defines flags and preserved registers. User's
         * Manual Rev. 9.1 Table 8-3 (printed p. 8-3) gives 32(5/2): opcode,
         * two extensions and two source words, followed by two destination
         * word writes. */
        uint16_t source_extension = 0u;
        uint16_t destination_extension = 0u;
        status = fetch_word(cpu, &cursor, &source_extension);
        if (status == OWNED_CPU_OK)
            status = fetch_word(cpu, &cursor, &destination_extension);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        if ((source_extension & UINT16_C(0x0700)) != 0u ||
            (destination_extension & UINT16_C(0x0700)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return OWNED_CPU_UNSUPPORTED_OPCODE;
        }
        const unsigned source_base_register = (unsigned)(*opcode & 7u);
        const unsigned destination_base_register =
            (unsigned)((*opcode >> 9) & 7u);
        const unsigned source_index_register =
            (unsigned)((source_extension >> 12) & 7u);
        const unsigned destination_index_register =
            (unsigned)((destination_extension >> 12) & 7u);
        const uint32_t source_index_full =
            (source_extension & UINT16_C(0x8000)) != 0u
                ? cpu->address_registers[source_index_register]
                : cpu->data_registers[source_index_register];
        const uint32_t destination_index_full =
            (destination_extension & UINT16_C(0x8000)) != 0u
                ? cpu->address_registers[destination_index_register]
                : cpu->data_registers[destination_index_register];
        const uint32_t source_index =
            (source_extension & UINT16_C(0x0800)) != 0u
                ? source_index_full
                : sign_extend_word(source_index_full);
        const uint32_t destination_index =
            (destination_extension & UINT16_C(0x0800)) != 0u
                ? destination_index_full
                : sign_extend_word(destination_index_full);
        const uint32_t source_address =
            cpu->address_registers[source_base_register] +
            sign_extend_byte(source_extension) + source_index;
        const uint32_t destination_address =
            cpu->address_registers[destination_base_register] +
            sign_extend_byte(destination_extension) +
            destination_index;
        if ((source_address & UINT32_C(1)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             source_address, 0, 1);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(32), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint16_t value_high = 0u;
        uint16_t value_low = 0u;
        status = read_word(cpu, source_address, &value_high);
        if (status == OWNED_CPU_OK)
            status = read_word(cpu, source_address + UINT32_C(2), &value_low);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        if ((destination_address & UINT32_C(1)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             destination_address, 0, 0);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = write_word(cpu, destination_address, value_high);
        if (status == OWNED_CPU_OK)
            status = write_word(cpu, destination_address + UINT32_C(2), value_low);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint32_t value = ((uint32_t)value_high << 16) | value_low;
        set_move_flags(cpu, value);
        *cycles = UINT64_C(32);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0x21a8)) {
        /* MOVE.L (d16,An),(d8,An,Xn): consume source displacement then the
         * destination's MC68000 brief index extension. Bits 10-8 are
         * reserved and remain unsupported. PRM §2.2.7 p. 2-9 defines the
         * signed displacement and index. PRM MOVE, pp. 4-116 to 4-118:
         * N/Z reflect the longword, V/C clear and X is preserved. User's
         * Manual Rev. 9.1 Table 8-3 (printed p. 8-3):
         * (d16,An) to (d8,An,Xn) is 30(5/2). */
        uint16_t source_displacement = 0u;
        uint16_t destination_extension = 0u;
        status = fetch_word(cpu, &cursor, &source_displacement);
        if (status == OWNED_CPU_OK)
            status = fetch_word(cpu, &cursor, &destination_extension);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        if ((destination_extension & UINT16_C(0x0700)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return OWNED_CPU_UNSUPPORTED_OPCODE;
        }
        const unsigned source_base_register = (unsigned)(*opcode & 7u);
        const unsigned destination_base_register =
            (unsigned)((*opcode >> 9) & 7u);
        const unsigned index_register =
            (unsigned)((destination_extension >> 12) & 7u);
        const uint32_t index_full =
            (destination_extension & UINT16_C(0x8000)) != 0u
                ? cpu->address_registers[index_register]
                : cpu->data_registers[index_register];
        const uint32_t index =
            (destination_extension & UINT16_C(0x0800)) != 0u
                ? index_full
                : sign_extend_word(index_full);
        const uint32_t source_address =
            cpu->address_registers[source_base_register] +
            sign_extend_word(source_displacement);
        const uint32_t destination_address =
            cpu->address_registers[destination_base_register] +
            sign_extend_byte(destination_extension) + index;
        if ((source_address & UINT32_C(1)) != 0u ||
            (destination_address & UINT32_C(1)) != 0u) {
            const uint32_t fault_address =
                (source_address & UINT32_C(1)) != 0u
                    ? source_address
                    : destination_address;
            const int read_access = (source_address & UINT32_C(1)) != 0u;
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             fault_address, 0, read_access);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(30), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint16_t value_high = 0u;
        uint16_t value_low = 0u;
        status = read_word(cpu, source_address, &value_high);
        if (status == OWNED_CPU_OK)
            status = read_word(cpu, source_address + UINT32_C(2), &value_low);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        status = write_word(cpu, destination_address, value_high);
        if (status == OWNED_CPU_OK)
            status = write_word(cpu, destination_address + UINT32_C(2),
                                value_low);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint32_t value = ((uint32_t)value_high << 16) | value_low;
        set_move_flags(cpu, value);
        *cycles = UINT64_C(30);
    } else if ((*opcode & UINT16_C(0xf1ff)) == UINT16_C(0x31b8)) {
        /* MOVE.W (xxx).W,(d8,An,Xn) (guest demanded). Fetch source address
         * then the destination's MC68000 brief index extension; bits 10-8
         * remain unsupported. PRM §2.2.7 defines the signed index and byte
         * displacement. User's Manual Rev. 9.1 Table 8-2 (printed p. 8-2)
         * gives absolute-short source to indexed destination 22(4/1). */
        uint16_t source_extension = 0u;
        uint16_t destination_extension = 0u;
        status = fetch_word(cpu, &cursor, &source_extension);
        if (status == OWNED_CPU_OK)
            status = fetch_word(cpu, &cursor, &destination_extension);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        if ((destination_extension & UINT16_C(0x0700)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return OWNED_CPU_UNSUPPORTED_OPCODE;
        }
        const uint32_t source_address =
            sign_extend_word(source_extension);
        const unsigned base_register = (unsigned)((*opcode >> 9) & 7u);
        const unsigned index_register =
            (unsigned)((destination_extension >> 12) & 7u);
        const uint32_t index_full =
            (destination_extension & UINT16_C(0x8000)) != 0u
                ? cpu->address_registers[index_register]
                : cpu->data_registers[index_register];
        const uint32_t index =
            (destination_extension & UINT16_C(0x0800)) != 0u
                ? index_full
                : sign_extend_word(index_full);
        const uint32_t destination_address =
            cpu->address_registers[base_register] +
            sign_extend_byte(destination_extension) + index;
        if ((source_address & UINT32_C(1)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             source_address, 0, 1);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(22), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint16_t value = 0u;
        status = read_word(cpu, source_address, &value);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        if ((destination_address & UINT32_C(1)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             destination_address, 0, 0);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = write_word(cpu, destination_address, value);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        set_move_word_flags(cpu, value);
        *cycles = UINT64_C(22);
    } else if ((*opcode & UINT16_C(0xf1ff)) == UINT16_C(0x3179)) {
        /* MOVE.W (xxx).L,(d16,An) (guest demanded). Absolute-long source
         * extensions precede the signed destination displacement, followed
         * by the word operand read and destination write. An odd source
         * faults before its operand read; an odd destination faults after
         * the source read and before writing. PRM §4 MOVE, pp. 4-116–4-118
         * defines word flags (N/Z, V/C cleared, X preserved); UM Rev. 9.1
         * Table 8-2 (printed p. 8-2) gives 24(5/1). */
        uint16_t source_high = 0u;
        uint16_t source_low = 0u;
        uint16_t destination_displacement = 0u;
        status = fetch_word(cpu, &cursor, &source_high);
        if (status == OWNED_CPU_OK)
            status = fetch_word(cpu, &cursor, &source_low);
        if (status == OWNED_CPU_OK)
            status = fetch_word(cpu, &cursor, &destination_displacement);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint32_t source_address =
            ((uint32_t)source_high << 16) | (uint32_t)source_low;
        const unsigned destination_register = (unsigned)((*opcode >> 9) & 7u);
        const uint32_t destination_address =
            cpu->address_registers[destination_register] +
            sign_extend_word(destination_displacement);
        if ((source_address & UINT32_C(1)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             source_address, 0, 1);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(24), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint16_t value = 0u;
        status = read_word(cpu, source_address, &value);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        if ((destination_address & UINT32_C(1)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             destination_address, 0, 0);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = write_word(cpu, destination_address, value);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        set_move_word_flags(cpu, value);
        *cycles = UINT64_C(24);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0x3168)) {
        /* MOVE.W (d16,An),(d16,An) is the next bounded guest-observed form.
         * Fetch the source then destination displacement, read the source
         * word, and only then attempt the destination. Thus an odd source
         * faults before its operand access, while an odd destination retains
         * the completed source read. PRM section 4 MOVE sets N/Z from the
         * word, clears V/C and preserves X; UM Rev. 9.1 Table 8-2, printed
         * p. 8-2, gives 20(4/1). */
        uint16_t source_displacement = 0u;
        uint16_t destination_displacement = 0u;
        status = fetch_word(cpu, &cursor, &source_displacement);
        if (status == OWNED_CPU_OK)
            status = fetch_word(cpu, &cursor, &destination_displacement);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const unsigned source_base_register = (unsigned)(*opcode & 7u);
        const unsigned destination_base_register =
            (unsigned)((*opcode >> 9) & 7u);
        const uint32_t source_address =
            cpu->address_registers[source_base_register] +
            sign_extend_word(source_displacement);
        const uint32_t destination_address =
            cpu->address_registers[destination_base_register] +
            sign_extend_word(destination_displacement);
        if ((source_address & UINT32_C(1)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             source_address, 0, 1);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(20), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint16_t value = 0u;
        status = read_word(cpu, source_address, &value);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        if ((destination_address & UINT32_C(1)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             destination_address, 0, 0);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = write_word(cpu, destination_address, value);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        set_move_word_flags(cpu, value);
        *cycles = UINT64_C(20);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0x3170)) {
        /* MOVE.W (d8,An,Xn),(d16,An) is guest-observed. Fetch the source
         * brief-index extension followed by the destination displacement;
         * the MC68000 reserves extension bits 10-8. The source index is a
         * signed word or full long register, and the d8/d16 displacements
         * are signed. An odd source faults before its operand read; an odd
         * destination retains the successful source read. PRM §2.2.7 p. 2-9
         * defines the brief index and MOVE flags; UM Rev. 9.1 Table 8-2
         * (printed p. 8-2) gives this form 22(4/1).
         */
        uint16_t source_extension = 0u;
        uint16_t destination_displacement = 0u;
        status = fetch_word(cpu, &cursor, &source_extension);
        if (status == OWNED_CPU_OK)
            status = fetch_word(cpu, &cursor, &destination_displacement);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        if ((source_extension & UINT16_C(0x0700)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return OWNED_CPU_UNSUPPORTED_OPCODE;
        }
        const unsigned source_base_register = (unsigned)(*opcode & 7u);
        const unsigned destination_base_register =
            (unsigned)((*opcode >> 9) & 7u);
        const unsigned index_register =
            (unsigned)((source_extension >> 12) & 7u);
        const uint32_t index_full =
            (source_extension & UINT16_C(0x8000)) != 0u
                ? cpu->address_registers[index_register]
                : cpu->data_registers[index_register];
        const uint32_t index =
            (source_extension & UINT16_C(0x0800)) != 0u
                ? index_full
                : sign_extend_word(index_full);
        const uint32_t source_address =
            cpu->address_registers[source_base_register] +
            sign_extend_byte(source_extension) + index;
        const uint32_t destination_address =
            cpu->address_registers[destination_base_register] +
            sign_extend_word(destination_displacement);
        if ((source_address & UINT32_C(1)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             source_address, 0, 1);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(22), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint16_t value = 0u;
        status = read_word(cpu, source_address, &value);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        if ((destination_address & UINT32_C(1)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             destination_address, 0, 0);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = write_word(cpu, destination_address, value);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        set_move_word_flags(cpu, value);
        *cycles = UINT64_C(22);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0x2168)) {
        /* MOVE.L (d16,An),(d16,An): source and destination extension words
         * are fetched in that order. Other memory-to-memory EA combinations
         * remain unsupported. */
        uint16_t source_displacement = 0u;
        uint16_t destination_displacement = 0u;
        status = fetch_word(cpu, &cursor, &source_displacement);
        if (status == OWNED_CPU_OK)
            status = fetch_word(cpu, &cursor, &destination_displacement);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const unsigned source_base_register = (unsigned)(*opcode & 7u);
        const unsigned destination_base_register =
            (unsigned)((*opcode >> 9) & 7u);
        const uint32_t source_address =
            cpu->address_registers[source_base_register] +
            sign_extend_word(source_displacement);
        const uint32_t destination_address =
            cpu->address_registers[destination_base_register] +
            sign_extend_word(destination_displacement);
        if ((source_address & 1u) != 0u ||
            (destination_address & 1u) != 0u) {
            const uint32_t fault_address = (source_address & 1u) != 0u
                                               ? source_address
                                               : destination_address;
            const int read_access = (source_address & 1u) != 0u;
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             fault_address, 0, read_access);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        /* MOVE sets N/Z from the longword, clears V/C, and preserves X:
         * M68000 Family PRM §4 MOVE, pp. 4-116 to 4-118. User's Manual
         * Rev. 9.1 Table 8-3 (printed p. 8-3): (d16,An) to (d16,An) is
         * 28(5/2): opcode, two extensions and two operand reads, then two
         * ordered word writes. */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(28), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint16_t value_high = 0u;
        uint16_t value_low = 0u;
        status = read_word(cpu, source_address, &value_high);
        if (status == OWNED_CPU_OK)
            status = read_word(cpu, source_address + UINT32_C(2), &value_low);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        status = write_word(cpu, destination_address, value_high);
        if (status == OWNED_CPU_OK)
            status = write_word(cpu, destination_address + UINT32_C(2),
                                value_low);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint32_t value = ((uint32_t)value_high << 16) | value_low;
        set_move_flags(cpu, value);
        *cycles = UINT64_C(28);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0x2148)) {
        /* MOVE.L An,(d16,An): source mode 001, destination mode 101 (guest
         * demanded, plan 05-11). Admitted exactly; every other destination
         * mode of An-source MOVE.L stays unsupported. */
        uint16_t displacement = 0u;
        status = fetch_word(cpu, &cursor, &displacement);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const unsigned source_register = (unsigned)(*opcode & 7u);
        const unsigned base_register = (unsigned)((*opcode >> 9) & 7u);
        const uint32_t value = cpu->address_registers[source_register];
        const uint32_t destination = cpu->address_registers[base_register] +
                                     sign_extend_word(displacement);
        if ((destination & 1u) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION, EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             destination, 0, 0);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        /* Operation and condition codes: M68000 Family PRM section 4, MOVE,
         * pp. 4-116 to 4-118 (N/Z from the longword, V and C cleared, X unchanged). Timing:
         * User's Manual Rev. 9.1 Table 8-3 (Move Long, printed p. 8-3):
         * An source to (d16,An) destination is 16(2/2). The high word is
         * written first, matching the other owned MOVE.L stores. */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(16), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        status = write_word(cpu, destination, (uint16_t)(value >> 16));
        if (status == OWNED_CPU_OK)
            status = write_word(cpu, destination + UINT32_C(2), (uint16_t)value);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        set_move_flags(cpu, value);
        *cycles = UINT64_C(16);
    } else if ((*opcode & UINT16_C(0xfff8)) == UINT16_C(0x4228)) {
        /* CLR.B (d16,An): size byte, mode 101 (guest demanded, plan 05-11).
         * Word size and every other mode stay unsupported. */
        uint16_t displacement = 0u;
        status = fetch_word(cpu, &cursor, &displacement);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint32_t destination = cpu->address_registers[*opcode & 7u] +
                                     sign_extend_word(displacement);
        /* Operation and condition codes: M68000 Family PRM section 4, CLR,
         * pp. 4-73 to 4-74 (N=0, Z=1, V=0, C=0, X unchanged). The same page
         * notes that the MC68000 reads the location before clearing it, so a
         * byte read precedes the byte write. Timing: User's Manual Rev. 9.1
         * Table 8-6 (printed p. 8-6) CLR byte memory 8(1/1) plus Table 8-1
         * (printed p. 8-2) (d16,An) byte 8(2/0) = 16 clocks. */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(16), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint8_t discarded = 0u;
        status = read_byte(cpu, destination, &discarded);
        if (status == OWNED_CPU_OK) status = write_byte(cpu, destination, 0u);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        set_move_byte_flags(cpu, 0u);
        *cycles = UINT64_C(16);
    } else if ((*opcode & UINT16_C(0xfff8)) == UINT16_C(0x4230)) {
        /* CLR.B (d8,An,Xn) (guest demanded, plan 05-02). Admit only the
         * MC68000 brief extension form; bits 10-8 remain unsupported. PRM
         * §2.2.7 defines the signed displacement and word/long index; §4 CLR
         * pp. 4-73 to 4-74 requires the MC68000 pre-clear read and clears
         * N/V/C, sets Z, and preserves X. Byte EAs need not be aligned. UM
         * Rev. 9.1 Table 8-6 p. 8-6 gives CLR byte memory 8(1/1); Table 8-1
         * p. 8-2 indexed byte EA adds 10(2/0), totaling 18(3/1). */
        uint16_t extension = 0u;
        status = fetch_word(cpu, &cursor, &extension);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        if ((extension & UINT16_C(0x0700)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return OWNED_CPU_UNSUPPORTED_OPCODE;
        }
        const unsigned index_register = (unsigned)((extension >> 12) & 7u);
        const unsigned base_register = (unsigned)(*opcode & 7u);
        const uint32_t index_full = (extension & UINT16_C(0x8000)) != 0u
            ? cpu->address_registers[index_register]
            : cpu->data_registers[index_register];
        const uint32_t index = (extension & UINT16_C(0x0800)) != 0u
            ? index_full
            : sign_extend_word(index_full);
        const uint32_t destination = cpu->address_registers[base_register] +
            sign_extend_byte(extension) + index;
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(18), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint8_t discarded = 0u;
        status = read_byte(cpu, destination, &discarded);
        if (status == OWNED_CPU_OK) status = write_byte(cpu, destination, 0u);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        set_move_byte_flags(cpu, 0u);
        *cycles = UINT64_C(18);
    } else if ((*opcode & UINT16_C(0xffc0)) == UINT16_C(0x4240)) {
        /* CLR.W memory, data-alterable EA only. The MC68000 CLR entry says
         * memory is read before it is cleared (PRM §4 CLR, pp. 4-73–4-74),
         * and X is preserved while N/V/C clear and Z sets. Keep all admitted
         * word-memory destinations in one path so EA decoding, alignment,
         * read-before-write and flags cannot drift between forms. The PRM does
         * not specify partial address-register state after a failed bus cycle;
         * this core commits predecrement after EA calculation and accounting
         * preflight, before operand access or address-error entry, and commits
         * postincrement after the successful operand read. Table 8-6 p. 8-6 gives 8(1/1)+;
         * Table 8-1 p. 8-2 adds (An)/(An)+ 4, -(An) 6, d16/abs.w 8,
         * brief-index 10, or abs.l 12 clocks. */
        const unsigned mode = (unsigned)((*opcode >> 3) & 7u);
        const unsigned ea_register = (unsigned)(*opcode & 7u);
        uint32_t destination = 0u;
        uint64_t instruction_cycles = 0u;
        int postincrement = 0;
        int predecrement = 0;
        switch (mode) {
        case 2u:
            destination = cpu->address_registers[ea_register];
            instruction_cycles = UINT64_C(12);
            break;
        case 3u:
            destination = cpu->address_registers[ea_register];
            postincrement = 1;
            instruction_cycles = UINT64_C(12);
            break;
        case 4u:
            destination = cpu->address_registers[ea_register] - UINT32_C(2);
            predecrement = 1;
            instruction_cycles = UINT64_C(14);
            break;
        case 5u: {
            uint16_t displacement = 0u;
            status = fetch_word(cpu, &cursor, &displacement);
            if (status != OWNED_CPU_OK) {
                cpu->fault_pc = instruction_pc;
                cpu->instruction_register = *opcode;
                return status;
            }
            destination = cpu->address_registers[ea_register] +
                          sign_extend_word(displacement);
            instruction_cycles = UINT64_C(16);
            break;
        }
        case 6u: {
            uint16_t extension = 0u;
            status = fetch_word(cpu, &cursor, &extension);
            if (status != OWNED_CPU_OK) {
                cpu->fault_pc = instruction_pc;
                cpu->instruction_register = *opcode;
                return status;
            }
            if ((extension & UINT16_C(0x0700)) != 0u) {
                cpu->fault_pc = instruction_pc;
                cpu->instruction_register = *opcode;
                return OWNED_CPU_UNSUPPORTED_OPCODE;
            }
            const unsigned index_register = (unsigned)((extension >> 12) & 7u);
            const uint32_t index_full = (extension & UINT16_C(0x8000)) != 0u
                ? cpu->address_registers[index_register]
                : cpu->data_registers[index_register];
            const uint32_t index = (extension & UINT16_C(0x0800)) != 0u
                ? index_full : sign_extend_word(index_full);
            destination = cpu->address_registers[ea_register] +
                          sign_extend_byte(extension) + index;
            instruction_cycles = UINT64_C(18);
            break;
        }
        case 7u:
            if (ea_register == 0u) {
                uint16_t absolute_short = 0u;
                status = fetch_word(cpu, &cursor, &absolute_short);
                if (status != OWNED_CPU_OK) {
                    cpu->fault_pc = instruction_pc;
                    cpu->instruction_register = *opcode;
                    return status;
                }
                destination = sign_extend_word(absolute_short);
                instruction_cycles = UINT64_C(16);
            } else if (ea_register == 1u) {
                uint16_t high = 0u;
                uint16_t low = 0u;
                status = fetch_word(cpu, &cursor, &high);
                if (status == OWNED_CPU_OK)
                    status = fetch_word(cpu, &cursor, &low);
                if (status != OWNED_CPU_OK) {
                    cpu->fault_pc = instruction_pc;
                    cpu->instruction_register = *opcode;
                    return status;
                }
                destination = ((uint32_t)high << 16) | (uint32_t)low;
                instruction_cycles = UINT64_C(20);
            } else {
                cpu->fault_pc = instruction_pc;
                cpu->instruction_register = *opcode;
                return OWNED_CPU_UNSUPPORTED_OPCODE;
            }
            break;
        default:
            /* Dn and An-direct are intentionally outside this memory-EA
             * extension; CLR.W PC-relative and immediate forms are invalid. */
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return OWNED_CPU_UNSUPPORTED_OPCODE;
        }
        if ((destination & UINT32_C(1)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            if (predecrement != 0)
                write_address_register(cpu, ea_register, destination);
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             destination, 0, 1);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, instruction_cycles,
                                 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        if (predecrement != 0)
            write_address_register(cpu, ea_register, destination);
        uint16_t discarded = 0u;
        status = read_word(cpu, destination, &discarded);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        if (postincrement != 0)
            write_address_register(cpu, ea_register,
                                   destination + UINT32_C(2));
        status = write_word(cpu, destination, 0u);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        set_move_word_flags(cpu, 0u);
        *cycles = instruction_cycles;
    } else if ((*opcode & UINT16_C(0xfff8)) == UINT16_C(0x4290)) {
        /* CLR.L (An) (guest demanded, plan 05-02). PRM §4 CLR pp. 4-73
         * to 4-74 specifies X unchanged, N/V/C cleared, Z set, and the
         * MC68000 read-before-clear behavior. UM Rev. 9.1 Table 8-6 p. 8-6
         * gives CLR long memory 12(1/2)+; Table 8-1 p. 8-2 gives long (An)
         * 8(2/0), totaling 20(3/2). Both operand words are read before
         * either is cleared. */
        const unsigned address_register = (unsigned)(*opcode & 7u);
        const uint32_t destination = cpu->address_registers[address_register];
        if ((destination & UINT32_C(1)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             destination, 0, 1);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(20), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint16_t value_high = 0u;
        uint16_t value_low = 0u;
        status = read_word(cpu, destination, &value_high);
        if (status == OWNED_CPU_OK)
            status = read_word(cpu, destination + UINT32_C(2), &value_low);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        status = write_word(cpu, destination, 0u);
        if (status == OWNED_CPU_OK)
            status = write_word(cpu, destination + UINT32_C(2), 0u);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        set_move_flags(cpu, 0u);
        *cycles = UINT64_C(20);
    } else if ((*opcode & UINT16_C(0xfff8)) == UINT16_C(0x4298)) {
        /* CLR.L (An)+ (guest demanded, plan 05-02). PRM §2.2.4 defines
         * postincrement by operand size; long accesses advance four bytes,
         * including A7. PRM §4 CLR pp. 4-73 to 4-74 specifies X unchanged,
         * N/V/C clear, Z set, and the MC68000 read-before-clear behavior.
         * UM Rev. 9.1 Table 8-6 p. 8-6 gives CLR long memory 12(1/2)+;
         * Table 8-1 p. 8-2 gives the long (An)+ EA 8(2/0), totaling
         * 20(3/2). Both operand words are read before either is cleared. */
        const unsigned address_register = (unsigned)(*opcode & 7u);
        const uint32_t destination = cpu->address_registers[address_register];
        if ((destination & UINT32_C(1)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             destination, 0, 1);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(20), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint16_t value_high = 0u;
        uint16_t value_low = 0u;
        status = read_word(cpu, destination, &value_high);
        if (status == OWNED_CPU_OK)
            status = read_word(cpu, destination + UINT32_C(2), &value_low);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        status = write_word(cpu, destination, 0u);
        if (status == OWNED_CPU_OK)
            status = write_word(cpu, destination + UINT32_C(2), 0u);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        write_address_register(cpu, address_register,
                               destination + UINT32_C(4));
        set_move_flags(cpu, 0u);
        *cycles = UINT64_C(20);
    } else if ((*opcode & UINT16_C(0xfff8)) == UINT16_C(0x42a8)) {
        /* CLR.L (d16,An) (guest demanded, plan 05-27 rerun 41). PRM CLR pp.
         * 4-73 to 4-74 specifies X unchanged, N/V/C cleared, Z set, and a
         * read before clear on the MC68000. UM Rev. 9.1 Table 8-6 p. 8-6
         * 12(1/2)+ plus Table 8-1 p. 8-2 (d16,An) long 12(3/0) = 24(4/2).
         * The long operand is read as two words before either zero word write. */
        uint16_t displacement = 0u;
        status = fetch_word(cpu, &cursor, &displacement);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const unsigned base_register = (unsigned)(*opcode & 7u);
        const uint32_t destination = cpu->address_registers[base_register] +
                                     sign_extend_word(displacement);
        if ((destination & 1u) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                    EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             destination, 0, 1);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(24), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint16_t discarded_high = 0u;
        uint16_t discarded_low = 0u;
        status = read_word(cpu, destination, &discarded_high);
        if (status == OWNED_CPU_OK)
            status = read_word(cpu, destination + UINT32_C(2), &discarded_low);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        status = write_word(cpu, destination, 0u);
        if (status == OWNED_CPU_OK)
            status = write_word(cpu, destination + UINT32_C(2), 0u);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        set_move_flags(cpu, 0u);
        *cycles = UINT64_C(24);
    } else if (*opcode == UINT16_C(0x4239)) {
        /* CLR.B (xxx).L (plan 05-20, guest-observed). CLR.W (xxx).L is
         * separately admitted above; long and other byte modes stay unsupported
         * except the already admitted displacement form. */
        uint16_t high = 0u;
        uint16_t low = 0u;
        status = fetch_word(cpu, &cursor, &high);
        if (status == OWNED_CPU_OK) status = fetch_word(cpu, &cursor, &low);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint32_t destination = ((uint32_t)high << 16) | (uint32_t)low;
        /* PRM section 4 CLR, pp. 4-73 to 4-74: N=0, Z=1, V=0, C=0, X
         * unchanged; the MC68000 reads the location before clearing it.
         * User's Manual Rev. 9.1 Table 8-6 (printed p. 8-6) CLR byte memory
         * 8(1/1) plus Table 8-1 (printed p. 8-2) (xxx).L byte 12(3/0) =
         * 20(4/1). */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(20), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint8_t discarded = 0u;
        status = read_byte(cpu, destination, &discarded);
        if (status == OWNED_CPU_OK) status = write_byte(cpu, destination, 0u);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        set_move_byte_flags(cpu, 0u);
        *cycles = UINT64_C(20);
    } else if ((*opcode & UINT16_C(0xfff8)) == UINT16_C(0x4050)) {
        /* NEGX.W (An) (guest demanded, plan 05-02 task 2). Only the word-size
         * address-indirect form is enabled. PRM section 4 NEGX, p. 4-145:
         * result is 0-destination-X; X=C, N follows the result, V reports
         * signed overflow, and Z is sticky when the result is zero. UM Rev.
         * 9.1 Table 8-6 (printed p. 8-6) gives memory word 8(1/1)+; Table 8-1
         * (printed p. 8-2) adds (An) word 4(1/0), totaling 12 clocks here. */
        const unsigned address_register = (unsigned)(*opcode & 7u);
        const uint32_t address = cpu->address_registers[address_register];
        if ((address & UINT32_C(1)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             address, 0, 1);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(12), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint16_t operand = 0u;
        status = read_word(cpu, address, &operand);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const unsigned extend = (cpu->sr & SR_X) != 0u ? 1u : 0u;
        const int32_t signed_result = -sign_extend_word_signed(operand) - (int32_t)extend;
        const uint16_t result = (uint16_t)(UINT32_C(0) - (uint32_t)operand -
                                           (uint32_t)extend);
        uint16_t flags = (uint16_t)(cpu->sr &
            (uint16_t)~(SR_X | SR_N | SR_V | SR_C));
        if (result != 0u) flags = (uint16_t)(flags & (uint16_t)~SR_Z);
        if ((result & UINT16_C(0x8000)) != 0u) flags = (uint16_t)(flags | SR_N);
        if (signed_result < INT16_MIN || signed_result > INT16_MAX)
            flags = (uint16_t)(flags | SR_V);
        if (operand != 0u || extend != 0u)
            flags = (uint16_t)(flags | SR_X | SR_C);
        status = write_word(cpu, address, result);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        cpu->sr = flags;
        *cycles = UINT64_C(12);
    } else if ((*opcode & UINT16_C(0xfff8)) == UINT16_C(0x4600)) {
        /* NOT.B Dn (guest-observed, plan 05-02). Complement only the low byte
         * of Dn. PRM §4 NOT, p. 4-148: X is unchanged, N/Z follow the result,
         * and V/C clear. UM Rev. 9.1 Table 8-6 p. 8-6 gives register byte
         * timing 4(1/0). Other sizes and EAs remain unsupported. */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(4), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        const unsigned reg = (unsigned)(*opcode & 7u);
        const uint8_t result = (uint8_t)~(uint8_t)cpu->data_registers[reg];
        cpu->data_registers[reg] =
            (cpu->data_registers[reg] & UINT32_C(0xffffff00)) | (uint32_t)result;
        set_move_byte_flags(cpu, result);
        *cycles = UINT64_C(4);
    } else if ((*opcode & UINT16_C(0xfff8)) == UINT16_C(0x4a00)) {
        /* TST.B Dn (guest-demanded, plan 05-02 task 2). The register is read
         * without modification; PRM §4 TST, pp. 4-192 to 4-193, sets N/Z
         * from the byte, clears V/C, and preserves X. UM Rev. 9.1 Table 8-6
         * p. 8-6 gives register timing 4(1/0). Other sizes and EAs remain
         * unsupported. */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(4), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        const unsigned reg = (unsigned)(*opcode & 7u);
        set_move_byte_flags(cpu, (uint8_t)cpu->data_registers[reg]);
        *cycles = UINT64_C(4);
    } else if ((*opcode & UINT16_C(0xfff8)) == UINT16_C(0x4a40)) {
        /* TST.W Dn (bounded no-input continuation after the BIOS predicate).
         * Test only the low word without changing Dn; PRM §4 TST,
         * pp. 4-192 to 4-193, specifies N/Z from that word, V/C clear and X
         * preserved. MC68000 UM Rev. 9.1 Table 8-6 p. 8-6 gives register
         * timing 4(1/0); neighboring sizes and EAs remain unsupported. */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(4), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        const unsigned reg = (unsigned)(*opcode & 7u);
        set_move_word_flags(cpu, (uint16_t)cpu->data_registers[reg]);
        *cycles = UINT64_C(4);
    } else if ((*opcode & UINT16_C(0xfff8)) == UINT16_C(0x4a10)) {
        /* TST.B (An) (guest-observed during plan 05-02 continuation). Byte
         * addressing permits an odd An value. PRM §4 TST pp. 4-192 to 4-193
         * sets N/Z from the byte, clears V/C, and preserves X. UM Rev. 9.1
         * Table 8-6 p. 8-6 gives 4(1/0); Table 8-1 p. 8-2 adds 4(1/0) for
         * (An), totaling 8 clocks. This mode does not update An or memory.
         */
        const unsigned address_register = (unsigned)(*opcode & 7u);
        const uint32_t address = cpu->address_registers[address_register];
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(8), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint8_t value = 0u;
        status = read_byte(cpu, address, &value);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        set_move_byte_flags(cpu, value);
        *cycles = UINT64_C(8);
    } else if ((*opcode & UINT16_C(0xfff8)) == UINT16_C(0x4a50)) {
        /* TST.W (An) (selected guest continuation, plan 05-02 task 2). This
         * admits only the word address-indirect form. PRM section 4 TST,
         * pp. 4-192 to 4-193: N/Z come from the operand, V/C clear and X is
         * unchanged. UM Rev. 9.1 Table 8-6 p. 8-6 gives 4(1/0); Table 8-1
         * p. 8-2 adds 4(1/0) for (An), totaling 8 clocks (two reads, no write). */
        const unsigned address_register = (unsigned)(*opcode & 7u);
        const uint32_t address = cpu->address_registers[address_register];
        if ((address & UINT32_C(1)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             address, 0, 1);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(8), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint16_t value = 0u;
        status = read_word(cpu, address, &value);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        set_move_word_flags(cpu, value);
        *cycles = UINT64_C(8);
    } else if ((*opcode & UINT16_C(0xfff8)) == UINT16_C(0x4a28)) {
        /* TST.B (d16,An) (guest demanded, plan 05-02). Byte accesses permit
         * odd addresses. PRM TST pp. 4-192 to 4-193 defines N/Z from the byte,
         * clears V/C, and preserves X. UM Rev. 9.1 Table 8-6 p. 8-6 gives
         * 4(1/0); Table 8-1 p. 8-2 adds 8(2/0) for byte (d16,An), totaling
         * 12 clocks and two word fetches plus one byte operand read. */
        uint16_t extension = 0u;
        status = fetch_word(cpu, &cursor, &extension);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const unsigned base_register = (unsigned)(*opcode & 7u);
        const uint32_t address = cpu->address_registers[base_register] +
            sign_extend_word(extension);
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(12), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint8_t value = 0u;
        status = read_byte(cpu, address, &value);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        set_move_byte_flags(cpu, value);
        *cycles = UINT64_C(12);
    } else if ((*opcode & UINT16_C(0xfff8)) == UINT16_C(0x4a30)) {
        /* TST.B (d8,An,Xn) (guest-demanded, plan 05-02 task 2). Only the
         * MC68000 brief indexed extension is accepted; bits 10-8 remain
         * unsupported. PRM §2.2.7 defines signed d8 plus a signed word or full
         * long index. TST sets N/Z from the byte, clears V/C, and preserves X
         * (PRM §4 TST, pp. 4-192 to 4-193). Byte operands permit odd addresses.
         * UM Rev. 9.1 Table 8-6 p. 8-6 gives 4(1/0); Table 8-1 p. 8-2 gives
         * indexed EA 10(2/0), totaling 14 clocks. */
        uint16_t extension = 0u;
        status = fetch_word(cpu, &cursor, &extension);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        if ((extension & UINT16_C(0x0700)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return OWNED_CPU_UNSUPPORTED_OPCODE;
        }
        const unsigned base_register = (unsigned)(*opcode & 7u);
        const unsigned index_register = (unsigned)((extension >> 12) & 7u);
        const uint32_t index_full = (extension & UINT16_C(0x8000)) != 0u
            ? cpu->address_registers[index_register]
            : cpu->data_registers[index_register];
        const uint32_t index = (extension & UINT16_C(0x0800)) != 0u
            ? index_full
            : sign_extend_word(index_full);
        const uint32_t source = cpu->address_registers[base_register] +
            sign_extend_byte(extension) + index;
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(14), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint8_t value = 0u;
        status = read_byte(cpu, source, &value);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        set_move_byte_flags(cpu, value);
        *cycles = UINT64_C(14);
    } else if ((*opcode & UINT16_C(0xfff8)) == UINT16_C(0x4a70)) {
        /* TST.W (d8,An,Xn) (guest demanded, plan 05-02). Only the MC68000
         * brief indexed extension is implemented; bits 10-8 remain reserved
         * and unsupported. PRM section 2.2.7 defines signed d8 plus a signed
         * word or full long index. TST sets N/Z from the operand, clears V/C,
         * and preserves X (PRM section 4 TST, pp. 4-192 to 4-193). UM Rev.
         * 9.1 Table 8-6 p. 8-6 gives TST word memory 4(1/0); Table 8-1 p. 8-2
         * gives indexed word EA 10(2/0), totaling 14 clocks (3 word reads,
         * no writes). */
        uint16_t extension = 0u;
        status = fetch_word(cpu, &cursor, &extension);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        if ((extension & UINT16_C(0x0700)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return OWNED_CPU_UNSUPPORTED_OPCODE;
        }
        const unsigned base_register = (unsigned)(*opcode & 7u);
        const unsigned index_register = (unsigned)((extension >> 12) & 7u);
        const uint32_t index_full = (extension & UINT16_C(0x8000)) != 0u
            ? cpu->address_registers[index_register]
            : cpu->data_registers[index_register];
        const uint32_t index = (extension & UINT16_C(0x0800)) != 0u
            ? index_full
            : sign_extend_word(index_full);
        const uint32_t source = cpu->address_registers[base_register] +
            sign_extend_byte(extension) + index;
        if ((source & UINT32_C(1)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             source, 0, 1);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(14), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint16_t value = 0u;
        status = read_word(cpu, source, &value);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        set_move_word_flags(cpu, value);
        *cycles = UINT64_C(14);
    } else if ((*opcode & UINT16_C(0xfff8)) == UINT16_C(0x4a68)) {
        /* TST.W (d16,An) (guest demanded, plan 05-02). The displacement is
         * signed and the operand is read without changing An. PRM TST pp.
         * 4-192 to 4-193 defines N/Z from the word, clears V/C, and preserves
         * X. UM Rev. 9.1 Table 8-6's 4(1/0) plus Table 8-1's d16,An word
         * 8(2/0) gives 12 clocks. */
        uint16_t extension = 0u;
        status = fetch_word(cpu, &cursor, &extension);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const unsigned base_register = (unsigned)(*opcode & 7u);
        const uint32_t source = cpu->address_registers[base_register] +
                                sign_extend_word(extension);
        if ((source & 1u) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             source, 0, 1);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(12), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint16_t value = 0u;
        status = read_word(cpu, source, &value);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        set_move_word_flags(cpu, value);
        *cycles = UINT64_C(12);
    } else if (*opcode == UINT16_C(0x4a38)) {
        /* TST.B (xxx).W (guest demanded, plan 05-02). The absolute-short
         * extension is sign extended and byte accesses permit odd addresses.
         * PRM TST pp. 4-192 to 4-193 defines N/Z from the byte, clears V/C,
         * and preserves X. UM Rev. 9.1 Table 8-6's 4(1/0) plus Table 8-1's
         * absolute-short byte 8(2/0) gives 12 clocks. */
        uint16_t extension = 0u;
        status = fetch_word(cpu, &cursor, &extension);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint32_t source = sign_extend_word(extension);
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(12), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint8_t value = 0u;
        status = read_byte(cpu, source, &value);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        set_move_byte_flags(cpu, value);
        *cycles = UINT64_C(12);
    } else if (*opcode == UINT16_C(0x4a79)) {
        /* TST.W (xxx).L is the observed absolute-long word probe. Both
         * address words are fetched before the aligned operand read. An odd
         * address raises vector 3 without an operand transfer. PRM section 4
         * TST sets N/Z from the word, clears V/C and preserves X; UM Rev. 9.1
         * Table 8-6 (printed p. 8-6) gives 4(1/0), plus the Table 8-1
         * absolute-long word EA 12(3/0), for 16(4/0). */
        uint16_t high = 0u;
        uint16_t low = 0u;
        status = fetch_word(cpu, &cursor, &high);
        if (status == OWNED_CPU_OK) status = fetch_word(cpu, &cursor, &low);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint32_t source = ((uint32_t)high << 16) | (uint32_t)low;
        if ((source & UINT32_C(1)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             source, 0, 1);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(16), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint16_t value = 0u;
        status = read_word(cpu, source, &value);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        set_move_word_flags(cpu, value);
        *cycles = UINT64_C(16);
    } else if (*opcode == UINT16_C(0x4a39)) {
        /* TST.B (xxx).L (guest demanded, plan 05-11). Word and long sizes and
         * every other unimplemented mode stay unsupported. */
        uint16_t high = 0u;
        uint16_t low = 0u;
        status = fetch_word(cpu, &cursor, &high);
        if (status == OWNED_CPU_OK) status = fetch_word(cpu, &cursor, &low);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint32_t source = ((uint32_t)high << 16) | (uint32_t)low;
        /* Operation and condition codes: M68000 Family PRM section 4, TST,
         * pp. 4-192 to 4-193 (N and Z from the operand, V and C cleared, X
         * unchanged). Timing: User's Manual Rev. 9.1 Table 8-6 (printed p.
         * 8-6) TST byte memory 4(1/0) plus Table 8-1 (printed p. 8-2)
         * (xxx).L byte 12(3/0) = 16 clocks. */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(16), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint8_t value = 0u;
        status = read_byte(cpu, source, &value);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        set_move_byte_flags(cpu, value);
        *cycles = UINT64_C(16);
    } else if ((*opcode & UINT16_C(0xf000)) == UINT16_C(0x5000) &&
               ((*opcode >> 6) & 3u) != 3u &&
               ((*opcode >> 3) & 7u) >= 2u &&
               (((*opcode >> 3) & 7u) != 7u || (*opcode & 7u) <= 1u)) {
        /* ADDQ/SUBQ memory destinations share the MC68000 data-alterable EA
         * forms. UM Rev. 9.1 Table 8-5 p. 8-5 gives 8(1/1)+ for byte/word
         * and 12(1/2)+ for long; Table 8-1 p. 8-2 supplies EA time. */
        const unsigned size_code = (unsigned)((*opcode >> 6) & 3u);
        const unsigned width = size_code == 0u ? 1u : size_code == 1u ? 2u : 4u;
        const unsigned subtract = (*opcode & UINT16_C(0x0100)) != 0u;
        unsigned quick = (unsigned)((*opcode >> 9) & 7u);
        if (quick == 0u) quick = 8u;
        quick_memory_ea ea;
        status = resolve_quick_memory_ea(cpu, *opcode, &cursor, width, &ea);
        if (status != OWNED_CPU_OK) {
            if (status != OWNED_CPU_UNSUPPORTED_OPCODE) {
                cpu->fault_pc = instruction_pc;
                cpu->instruction_register = *opcode;
            }
            return status;
        }
        const uint64_t total_cycles =
            (width == 4u ? UINT64_C(12) : UINT64_C(8)) + ea.address_cycles;
        if (width != 1u && (ea.address & UINT32_C(1)) != 0u) {
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            if (ea.has_base_update != 0u && ea.update_after_read == 0u)
                write_address_register(cpu, ea.base_register, ea.updated_base);
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             ea.address, 0, 1);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, total_cycles, 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        if (ea.has_base_update != 0u && ea.update_after_read == 0u)
            write_address_register(cpu, ea.base_register, ea.updated_base);

        uint32_t before = 0u;
        if (width == 1u) {
            uint8_t value = 0u;
            status = read_byte(cpu, ea.address, &value);
            before = value;
        } else if (width == 2u) {
            uint16_t value = 0u;
            status = read_word(cpu, ea.address, &value);
            before = value;
        } else {
            uint16_t high = 0u;
            uint16_t low = 0u;
            status = read_word(cpu, ea.address, &high);
            if (status == OWNED_CPU_OK)
                status = read_word(cpu, ea.address + UINT32_C(2), &low);
            before = ((uint32_t)high << 16) | (uint32_t)low;
        }
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        if (ea.has_base_update != 0u && ea.update_after_read != 0u)
            write_address_register(cpu, ea.base_register, ea.updated_base);

        uint16_t flags = 0u;
        const uint32_t after = addsubq_value(cpu->sr, before, quick, width,
                                             (int)subtract, &flags);
        if (width == 1u) {
            status = write_byte(cpu, ea.address, (uint8_t)after);
        } else if (width == 2u) {
            status = write_word(cpu, ea.address, (uint16_t)after);
        } else {
            status = write_word(cpu, ea.address, (uint16_t)(after >> 16));
            if (status == OWNED_CPU_OK)
                status = write_word(cpu, ea.address + UINT32_C(2), (uint16_t)after);
        }
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        cpu->sr = flags;
        *cycles = total_cycles;
    } else if (*opcode == UINT16_C(0x0c38)) {
        /* CMPI.B #<data>,(xxx).W (guest demanded by bounded continuation).
         * PRM §2.2.16 p. 2-18 sign-extends the absolute-short address and
         * §4 CMPI pp. 4-79 to 4-80 specifies the low immediate byte and
         * destination-minus-immediate flags (X unchanged; no operand write).
         * Byte accesses allow odd addresses. UM Rev. 9.1 Table 8-5 p. 8-5
         * gives 8(2/0)+; Table 8-1 p. 8-2 gives 8(2/0) for byte absolute-short,
         * totaling 16 clocks and four bus reads (opcode, immediate, EA, data). */
        uint16_t immediate_word = 0u;
        uint16_t encoded_address = 0u;
        status = fetch_word(cpu, &cursor, &immediate_word);
        if (status == OWNED_CPU_OK)
            status = fetch_word(cpu, &cursor, &encoded_address);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint32_t address = sign_extend_word(encoded_address);
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(16), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint8_t destination = 0u;
        status = read_byte(cpu, address, &destination);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint8_t immediate = (uint8_t)immediate_word;
        const uint8_t difference = (uint8_t)(destination - immediate);
        uint16_t flags = (uint16_t)(cpu->sr &
            (uint16_t)~(SR_N | SR_Z | SR_V | SR_C));
        if (difference == 0u) flags = (uint16_t)(flags | SR_Z);
        if ((difference & UINT8_C(0x80)) != 0u)
            flags = (uint16_t)(flags | SR_N);
        if (((destination ^ immediate) & (destination ^ difference) &
             UINT8_C(0x80)) != 0u)
            flags = (uint16_t)(flags | SR_V);
        if (destination < immediate) flags = (uint16_t)(flags | SR_C);
        cpu->sr = flags;
        *cycles = UINT64_C(16);
    } else if (*opcode == UINT16_C(0x0c39)) {
        /* CMPI.B #<data>,(xxx).L (guest demanded, plan 05-27 rerun 27). Other
         * sizes and effective addresses stay unsupported. PRM CMPI p. 4-79:
         * destination minus the immediate updates N/Z/V/C; X is unchanged and
         * the destination is not written. UM Rev. 9.1 Table 8-5 (printed p.
         * 8-5) gives 8(2/0)+ and Table 8-1 (printed p. 8-2) absolute-long
         * byte/word EA gives 12(3/0), total 20(5/0). This no-prefetch core
         * reads opcode, immediate, two EA words and one byte operand: five
         * reads, no writes. */
        uint16_t immediate_word = 0u;
        uint16_t address_high = 0u;
        uint16_t address_low = 0u;
        status = fetch_word(cpu, &cursor, &immediate_word);
        if (status == OWNED_CPU_OK) status = fetch_word(cpu, &cursor, &address_high);
        if (status == OWNED_CPU_OK) status = fetch_word(cpu, &cursor, &address_low);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint32_t address = ((uint32_t)address_high << 16) | address_low;
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(20), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint8_t destination = 0u;
        status = read_byte(cpu, address, &destination);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint8_t source = (uint8_t)immediate_word;
        const uint8_t difference = (uint8_t)(destination - source);
        uint16_t flags = (uint16_t)(cpu->sr & (uint16_t)~(SR_N | SR_Z | SR_V | SR_C));
        if (difference == 0u) flags = (uint16_t)(flags | SR_Z);
        if ((difference & UINT8_C(0x80)) != 0u) flags = (uint16_t)(flags | SR_N);
        if (((destination ^ source) & (destination ^ difference) & UINT8_C(0x80)) != 0u)
            flags = (uint16_t)(flags | SR_V);
        if (destination < source) flags = (uint16_t)(flags | SR_C);
        cpu->sr = flags;
        *cycles = UINT64_C(20);
    } else if (*opcode == UINT16_C(0x0c78)) {
        /* CMPI.W #<data>,(xxx).W (guest demanded by bounded continuation).
         * PRM §2.2.16 p. 2-18 sign-extends the absolute-short address and
         * §4 CMPI p. 4-79 defines destination-minus-immediate flags (X stays
         * unchanged; the operand is not written). UM Rev. 9.1 Table 8-5
         * p. 8-5 gives 8(2/0)+ for CMPI.W memory, and Table 8-1 p. 8-2 gives
         * 8(2/0) for a word absolute-short EA: 16 clocks, four word reads. */
        uint16_t immediate = 0u;
        uint16_t encoded_address = 0u;
        status = fetch_word(cpu, &cursor, &immediate);
        if (status == OWNED_CPU_OK)
            status = fetch_word(cpu, &cursor, &encoded_address);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint32_t address = sign_extend_word(encoded_address);
        if ((address & UINT32_C(1)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             address, 0, 1);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(16), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint16_t destination = 0u;
        status = read_word(cpu, address, &destination);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint16_t difference = (uint16_t)(destination - immediate);
        uint16_t flags = (uint16_t)(cpu->sr &
            (uint16_t)~(SR_N | SR_Z | SR_V | SR_C));
        if (difference == 0u) flags = (uint16_t)(flags | SR_Z);
        if ((difference & UINT16_C(0x8000)) != 0u)
            flags = (uint16_t)(flags | SR_N);
        if (((destination ^ immediate) & (destination ^ difference) &
             UINT16_C(0x8000)) != 0u)
            flags = (uint16_t)(flags | SR_V);
        if (destination < immediate) flags = (uint16_t)(flags | SR_C);
        cpu->sr = flags;
        *cycles = UINT64_C(16);
    } else if (*opcode == UINT16_C(0x0cb8)) {
        /* CMPI.L #<data>,(xxx).W (guest demanded by bounded continuation).
         * The absolute-short extension is sign-extended before the ordered
         * longword read. PRM §2.2.16 p. 2-18 and §4 CMPI pp. 4-79 to 4-80
         * define the address and destination-minus-immediate flags (X stays
         * unchanged and memory is not written). UM Rev. 9.1 Table 8-5 p. 8-5
         * gives CMPI.L to memory 12(3/0)+; Table 8-1 p. 8-2 gives (xxx).W
         * long EA 12(3/0), totaling 24 clocks and six word reads. */
        uint16_t immediate_high = 0u;
        uint16_t immediate_low = 0u;
        uint16_t encoded_address = 0u;
        status = fetch_word(cpu, &cursor, &immediate_high);
        if (status == OWNED_CPU_OK)
            status = fetch_word(cpu, &cursor, &immediate_low);
        if (status == OWNED_CPU_OK)
            status = fetch_word(cpu, &cursor, &encoded_address);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint32_t address = sign_extend_word(encoded_address);
        if ((address & UINT32_C(1)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             address, 0, 1);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(24), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint16_t operand_high = 0u;
        uint16_t operand_low = 0u;
        status = read_word(cpu, address, &operand_high);
        if (status == OWNED_CPU_OK)
            status = read_word(cpu, address + UINT32_C(2), &operand_low);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint32_t source = ((uint32_t)immediate_high << 16) |
            (uint32_t)immediate_low;
        const uint32_t destination = ((uint32_t)operand_high << 16) |
            (uint32_t)operand_low;
        const uint32_t difference = destination - source;
        uint16_t flags = (uint16_t)(cpu->sr &
            (uint16_t)~(SR_N | SR_Z | SR_V | SR_C));
        if (difference == 0u) flags = (uint16_t)(flags | SR_Z);
        if ((difference & UINT32_C(0x80000000)) != 0u)
            flags = (uint16_t)(flags | SR_N);
        if (((destination ^ source) & (destination ^ difference) &
             UINT32_C(0x80000000)) != 0u)
            flags = (uint16_t)(flags | SR_V);
        if (destination < source) flags = (uint16_t)(flags | SR_C);
        cpu->sr = flags;
        *cycles = UINT64_C(24);
    } else if (*opcode == UINT16_C(0x0cb9)) {
        /* CMPI.L #<data>,(xxx).L (guest demanded, plan 05-22). Other sizes and
         * effective addresses stay unsupported. Operation and condition
         * codes: PRM section 4 CMPI, pp. 4-79 to 4-80 (operand minus
         * immediate; X unchanged; the operand is not written). Timing: User's
         * Manual Rev. 9.1 Table 8-5 (printed p. 8-5) CMPI long to memory
         * 12(3/0)+ plus Table 8-1 (printed p. 8-2) (xxx).L long 16(4/0) = 28
         * clocks. */
        uint16_t immediate_high = 0u;
        uint16_t immediate_low = 0u;
        uint16_t address_high = 0u;
        uint16_t address_low = 0u;
        status = fetch_word(cpu, &cursor, &immediate_high);
        if (status == OWNED_CPU_OK) status = fetch_word(cpu, &cursor, &immediate_low);
        if (status == OWNED_CPU_OK) status = fetch_word(cpu, &cursor, &address_high);
        if (status == OWNED_CPU_OK) status = fetch_word(cpu, &cursor, &address_low);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint32_t address = ((uint32_t)address_high << 16) | (uint32_t)address_low;
        if ((address & 1u) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION, EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode, address, 0, 1);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(28), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint16_t operand_high = 0u;
        uint16_t operand_low = 0u;
        status = read_word(cpu, address, &operand_high);
        if (status == OWNED_CPU_OK)
            status = read_word(cpu, address + UINT32_C(2), &operand_low);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint32_t source = ((uint32_t)immediate_high << 16) | (uint32_t)immediate_low;
        const uint32_t destination = ((uint32_t)operand_high << 16) | (uint32_t)operand_low;
        const uint32_t difference = destination - source;
        uint16_t flags = (uint16_t)(cpu->sr & (uint16_t)~(SR_N | SR_Z | SR_V | SR_C));
        if (difference == 0u) flags = (uint16_t)(flags | SR_Z);
        if ((difference & UINT32_C(0x80000000)) != 0u) flags = (uint16_t)(flags | SR_N);
        if (((destination ^ source) & (destination ^ difference) &
             UINT32_C(0x80000000)) != 0u) {
            flags = (uint16_t)(flags | SR_V);
        }
        if (destination < source) flags = (uint16_t)(flags | SR_C);
        cpu->sr = flags;
        *cycles = UINT64_C(28);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0xb010)) {
        /* CMP.B (An),Dn (05-27 rerun 38). PRM CMP pp. 4-75 to 4-76:
         * byte subtraction updates N/Z/V/C while preserving X and operands.
         * UM Rev. 9.1 Table 8-4 p. 8-4 4(1/0)+ and Table 8-1 p. 8-2
         * (An) byte 4(1/0) = 8(2/0). One opcode-word and one byte read. */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(8), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        const uint32_t address = cpu->address_registers[*opcode & UINT16_C(7)];
        uint8_t source = 0u;
        status = read_byte(cpu, address, &source);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const unsigned data_register = (*opcode >> 9) & 7u;
        const uint8_t destination = (uint8_t)cpu->data_registers[data_register];
        const uint8_t difference = (uint8_t)(destination - source);
        uint16_t flags = (uint16_t)(cpu->sr & (uint16_t)~(SR_N | SR_Z | SR_V | SR_C));
        if (difference == 0u) flags = (uint16_t)(flags | SR_Z);
        if ((difference & UINT8_C(0x80)) != 0u) flags = (uint16_t)(flags | SR_N);
        if (((destination ^ source) & (destination ^ difference) & UINT8_C(0x80)) != 0u)
            flags = (uint16_t)(flags | SR_V);
        if (destination < source) flags = (uint16_t)(flags | SR_C);
        cpu->sr = flags;
        *cycles = UINT64_C(8);
    } else if ((*opcode & UINT16_C(0xf1ff)) == UINT16_C(0xb039)) {
        /* CMP.B (xxx).L,Dn (05-25). PRM CMP pp. 4-75 to 4-76:
         * byte subtraction for N/Z/V/C; X and both operands unchanged.
         * UM Rev. 9.1 Table 8-4 p. 8-4 4(1/0)+ plus Table 8-1 p. 8-2
         * absolute-long byte 12(3/0) = 16(4/0). Other sizes/EAs stay unsupported. */
        uint16_t address_high = 0u;
        uint16_t address_low = 0u;
        status = fetch_word(cpu, &cursor, &address_high);
        if (status == OWNED_CPU_OK) status = fetch_word(cpu, &cursor, &address_low);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(16), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        const uint32_t address = ((uint32_t)address_high << 16) | address_low;
        uint8_t source = 0u;
        status = read_byte(cpu, address, &source);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint8_t destination = (uint8_t)cpu->data_registers[(*opcode >> 9) & 7u];
        const uint8_t difference = (uint8_t)(destination - source);
        uint16_t flags = (uint16_t)(cpu->sr & (uint16_t)~(SR_N | SR_Z | SR_V | SR_C));
        if (difference == 0u) flags = (uint16_t)(flags | SR_Z);
        if ((difference & UINT8_C(0x80)) != 0u) flags = (uint16_t)(flags | SR_N);
        if (((destination ^ source) & (destination ^ difference) & UINT8_C(0x80)) != 0u)
            flags = (uint16_t)(flags | SR_V);
        if (destination < source) flags = (uint16_t)(flags | SR_C);
        cpu->sr = flags;
        *cycles = UINT64_C(16);
    } else if ((*opcode & UINT16_C(0xf1ff)) == UINT16_C(0xb079)) {
        /* CMP.W (xxx).L,Dn (guest demanded, plan 05-02). Only this
         * absolute-long word-source form is admitted here. PRM section 4 CMP,
         * pp. 4-75 to 4-76, defines Dn minus the source word for N/Z/V/C,
         * with X and both operands unchanged. UM Rev. 9.1 Table 8-4, printed
         * p. 8-4, gives CMP word op<ea>,Dn as 4(1/0); Table 8-1, p. 8-2,
         * gives (xxx).L word as 12(3/0), totaling 16(4/0). */
        uint16_t address_high = 0u;
        uint16_t address_low = 0u;
        status = fetch_word(cpu, &cursor, &address_high);
        if (status == OWNED_CPU_OK) status = fetch_word(cpu, &cursor, &address_low);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint32_t address = ((uint32_t)address_high << 16) | address_low;
        if ((address & UINT32_C(1)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             address, 0, 1);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(16), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint16_t source = 0u;
        status = read_word(cpu, address, &source);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint16_t destination =
            (uint16_t)cpu->data_registers[(*opcode >> 9) & UINT16_C(7)];
        const uint16_t difference = (uint16_t)(destination - source);
        uint16_t flags = (uint16_t)(cpu->sr &
            (uint16_t)~(SR_N | SR_Z | SR_V | SR_C));
        if (difference == 0u) flags = (uint16_t)(flags | SR_Z);
        if ((difference & UINT16_C(0x8000)) != 0u)
            flags = (uint16_t)(flags | SR_N);
        if (((destination ^ source) & (destination ^ difference) &
             UINT16_C(0x8000)) != 0u)
            flags = (uint16_t)(flags | SR_V);
        if (destination < source) flags = (uint16_t)(flags | SR_C);
        cpu->sr = flags;
        *cycles = UINT64_C(16);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0xb1c8)) {
        /* CMPA.L Ay,Ax (guest demanded). Compare the full address-register
         * values for flags only; X and both registers are preserved. Other
         * effective-address modes remain outside this admitted form. The
         * MC68000 Family PRM CMPA operation and condition codes are at
         * pp. 4-77 to 4-78; User's Manual Rev. 9.1 Table 8-4 lists 6(1/0). */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(6), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        const unsigned source_register = (unsigned)(*opcode & 7u);
        const unsigned destination_register = (unsigned)((*opcode >> 9) & 7u);
        const uint32_t source = cpu->address_registers[source_register];
        set_cmpa_flags(cpu, destination_register, source);
        *cycles = UINT64_C(6);
    } else if ((*opcode & UINT16_C(0xf0ff)) == UINT16_C(0xb0fc)) {
        /* CMPA.W/L #imm,An shares one immediate path. The word source is
         * sign-extended; long uses all 32 immediate bits. Table 8-4 gives
         * CMPA 6(1/0)+; Table 8-1 adds 4(1/0) for word or 8(2/0) for long,
         * totaling 10 or 14 clocks (UM Rev. 9.1, printed pp. 8-2, 8-4). */
        const int long_immediate = (*opcode & UINT16_C(0x0100)) != 0u;
        const uint64_t instruction_cycles = long_immediate != 0
            ? UINT64_C(14) : UINT64_C(10);
        const uint64_t instruction_reads = long_immediate != 0
            ? UINT64_C(3) : UINT64_C(2);
        status = preflight_event(cpu, STEP_INSTRUCTION, instruction_cycles,
                                 instruction_reads, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint16_t immediate_high = 0u;
        uint16_t immediate_low = 0u;
        if (long_immediate != 0)
            status = fetch_word(cpu, &cursor, &immediate_high);
        if (status == OWNED_CPU_OK)
            status = fetch_word(cpu, &cursor, &immediate_low);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint32_t source = long_immediate != 0
            ? ((uint32_t)immediate_high << 16) | (uint32_t)immediate_low
            : (uint32_t)(int32_t)(int16_t)immediate_low;
        const unsigned destination_register = (unsigned)((*opcode >> 9) & 7u);
        set_cmpa_flags(cpu, destination_register, source);
        *cycles = instruction_cycles;
    } else if ((*opcode & UINT16_C(0xf1ff)) == UINT16_C(0xb1f9)) {
        /* CMPA.L (xxx).L,An (guest demanded, plan 05-11). CMPA.W absolute-long,
         * CMP.L to Dn and every other unlisted source mode stay unsupported. */
        uint16_t address_high = 0u;
        uint16_t address_low = 0u;
        status = fetch_word(cpu, &cursor, &address_high);
        if (status == OWNED_CPU_OK) status = fetch_word(cpu, &cursor, &address_low);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint32_t address = ((uint32_t)address_high << 16) | (uint32_t)address_low;
        if ((address & 1u) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION, EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode, address, 0, 1);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        /* Timing: User's Manual Rev. 9.1 Table 8-4 (printed p. 8-4) CMP/CMPA
         * long to An 6(1/0) plus Table 8-1 (printed p. 8-2) (xxx).L long
         * 16(4/0) = 22 clocks. Operation and condition codes: PRM section 4
         * CMPA, pp. 4-77 to 4-78 (An minus source; X unchanged; the register
         * is not written). */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(22), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint16_t source_high = 0u;
        uint16_t source_low = 0u;
        status = read_word(cpu, address, &source_high);
        if (status == OWNED_CPU_OK)
            status = read_word(cpu, address + UINT32_C(2), &source_low);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint32_t source = ((uint32_t)source_high << 16) | (uint32_t)source_low;
        set_cmpa_flags(cpu, (unsigned)((*opcode >> 9) & 7u), source);
        *cycles = UINT64_C(22);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0x2008)) {
        /* MOVE.L An,Dn (guest demanded, plan 05-11). The byte size and every
         * other source mode stay unsupported. Operation and condition codes:
         * PRM section 4 MOVE, pp. 4-116 to 4-118 (N/Z from the long, V/C
         * cleared, X unchanged). Timing: User's Manual Rev. 9.1 Table 8-3
         * (printed p. 8-3), An source to Dn destination: 4(1/0). */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(4), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        const uint32_t value = cpu->address_registers[*opcode & 7u];
        cpu->data_registers[(*opcode >> 9) & 7u] = value;
        set_move_flags(cpu, value);
        *cycles = UINT64_C(4);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0x1018)) {
        /* MOVE.B (An)+,Dn (guest demanded, plan 05-11). Other source modes
         * and other destinations stay unsupported; word and long sizes are
         * separately admitted. Operation
         * and condition codes: PRM section 4 MOVE, pp. 4-116 to 4-118 (only
         * Dn's low byte changes; N/Z from the byte, V/C cleared, X
         * unchanged). A7 as the base advances by two for byte operands: PRM
         * section 2.2.4, p. 2-6. Timing: User's Manual Rev. 9.1 Table 8-2
         * (printed p. 8-2), (An)+ source to Dn destination: 8(2/0). */
        const unsigned source_register = (unsigned)(*opcode & 7u);
        const uint32_t address = cpu->address_registers[source_register];
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(8), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint8_t value = 0u;
        status = read_byte(cpu, address, &value);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        write_address_register(cpu, source_register,
                               address + (source_register == 7u ? UINT32_C(2) : UINT32_C(1)));
        const unsigned destination_register = (unsigned)((*opcode >> 9) & 7u);
        cpu->data_registers[destination_register] =
            (cpu->data_registers[destination_register] & UINT32_C(0xffffff00)) |
            (uint32_t)value;
        set_move_byte_flags(cpu, value);
        *cycles = UINT64_C(8);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0xd018)) {
        /* ADD.B (An)+,Dn (guest demanded, plan 05-22). Other sizes, other
         * source modes, the Dn-to-memory direction and ADDA stay unsupported.
         * Operation and condition codes: PRM section 4 ADD, pp. 4-3 to 4-5
         * (the source byte is added to the low byte of Dn, Dn[31:8]
         * preserved; X and C are the carry, N/Z from the byte, V on signed
         * overflow). A7 as the base advances by two for byte operands: PRM
         * section 2.2.4, p. 2-6. Timing: User's Manual Rev. 9.1 Table 8-4
         * (printed p. 8-4) ADD byte <ea>,Dn 4(1/0)+ plus Table 8-1 (printed
         * p. 8-2) (An)+ byte 4(1/0) = 8(2/0). */
        const unsigned source_register = (unsigned)(*opcode & 7u);
        const uint32_t address = cpu->address_registers[source_register];
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(8), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint8_t source = 0u;
        status = read_byte(cpu, address, &source);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        write_address_register(cpu, source_register,
                               address + (source_register == 7u ? UINT32_C(2) : UINT32_C(1)));
        const unsigned destination_register = (unsigned)((*opcode >> 9) & 7u);
        const uint8_t destination = (uint8_t)cpu->data_registers[destination_register];
        const uint16_t full_sum = (uint16_t)((uint16_t)destination + (uint16_t)source);
        const uint8_t result = (uint8_t)full_sum;
        uint16_t flags = (uint16_t)(cpu->sr & (uint16_t)~SR_ARITHMETIC_FLAGS);
        if (result == 0u) flags = (uint16_t)(flags | SR_Z);
        if ((result & UINT8_C(0x80)) != 0u) flags = (uint16_t)(flags | SR_N);
        if (((uint8_t)(~(destination ^ source) & (destination ^ result)) & UINT8_C(0x80)) != 0u)
            flags = (uint16_t)(flags | SR_V);
        if (full_sum > UINT16_C(0xff)) flags = (uint16_t)(flags | SR_C | SR_X);
        cpu->data_registers[destination_register] =
            (cpu->data_registers[destination_register] & UINT32_C(0xffffff00)) | result;
        cpu->sr = flags;
        *cycles = UINT64_C(8);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0xc000)) {
        /* AND.B Dm,Dn (guest demanded, plan 05-22). Word and long sizes,
         * memory sources and the Dn-to-memory direction stay unsupported. PRM
         * section 4 AND, pp. 4-15 to 4-17: the low byte of the destination Dn
         * (bits 11-9) is ANDed with the low byte of Dm (mode 000), Dn[31:8]
         * preserved, N/Z from the byte, V/C cleared, X unchanged. User's
         * Manual Rev. 9.1 Table 8-4 (p. 8-4): AND byte <ea>,Dn with a data
         * register source 4(1/0). */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(4), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        const unsigned source_register = (unsigned)(*opcode & 7u);
        const unsigned destination_register = (unsigned)((*opcode >> 9) & 7u);
        const uint8_t result = (uint8_t)((uint8_t)cpu->data_registers[destination_register] &
                                         (uint8_t)cpu->data_registers[source_register]);
        cpu->data_registers[destination_register] =
            (cpu->data_registers[destination_register] & UINT32_C(0xffffff00)) | result;
        set_move_byte_flags(cpu, result);
        *cycles = UINT64_C(4);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0xc158)) {
        /* AND.W Dn,(An)+ is the exact memory-destination form reached by the
         * bounded no-input continuation. PRM §4 AND defines N/Z from the word,
         * clears V/C and preserves X. UM Rev. 9.1 Table 8-4 p. 8-4 gives
         * Dn-to-memory 8(1/1)+; Table 8-1 p. 8-2 adds word (An)+ 4(1/0), for
         * 12(2/1) in this no-prefetch bus model. The pinned MAME differential
         * uses EA_AY_PI_16 before m68ki_read_16, so An advances by two before
         * an odd-address read error. */
        const unsigned source_register = (unsigned)((*opcode >> 9) & 7u);
        const unsigned address_register = (unsigned)(*opcode & 7u);
        const uint32_t address = cpu->address_registers[address_register];
        if ((address & UINT32_C(1)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            write_address_register(cpu, address_register,
                                   address + UINT32_C(2));
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             address, 0, 1);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(12), 2u, 1u);
        if (status != OWNED_CPU_OK) return status;
        write_address_register(cpu, address_register,
                               address + UINT32_C(2));
        uint16_t destination = 0u;
        status = read_word(cpu, address, &destination);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint16_t result = (uint16_t)(
            (uint16_t)cpu->data_registers[source_register] & destination);
        status = write_word(cpu, address, result);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        uint16_t flags = (uint16_t)(cpu->sr &
            (uint16_t)~(SR_N | SR_Z | SR_V | SR_C));
        if ((result & UINT16_C(0x8000)) != 0u)
            flags = (uint16_t)(flags | SR_N);
        if (result == 0u) flags = (uint16_t)(flags | SR_Z);
        cpu->sr = flags;
        *cycles = UINT64_C(12);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0xb100)) {
        /* EOR.B Dm,Dn (guest demanded, plan 05-22). Word and long sizes and
         * every memory destination stay unsupported. PRM section 4 EOR,
         * pp. 4-99 to 4-100: the low byte of the destination Dn (mode 000) is
         * exclusive-ORed with the low byte of Dm (bits 11-9), Dn[31:8]
         * preserved, N/Z from the byte, V/C cleared, X unchanged. User's
         * Manual Rev. 9.1 Table 8-4 (p. 8-4): EOR byte Dn,<ea> to a data
         * register 4(1/0). */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(4), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        const unsigned source_register = (unsigned)((*opcode >> 9) & 7u);
        const unsigned destination_register = (unsigned)(*opcode & 7u);
        const uint8_t result = (uint8_t)((uint8_t)cpu->data_registers[destination_register] ^
                                         (uint8_t)cpu->data_registers[source_register]);
        cpu->data_registers[destination_register] =
            (cpu->data_registers[destination_register] & UINT32_C(0xffffff00)) | result;
        set_move_byte_flags(cpu, result);
        *cycles = UINT64_C(4);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0xb140)) {
        /* EOR.W Dm,Dn is the guest-observed word register-direct form. The
         * destination's high word is preserved, X is unchanged, N/Z follow
         * the result, and V/C clear (PRM section 4 EOR, pp. 4-99 to 4-100).
         * MC68000 UM Rev. 9.1 Table 8-4 (printed p. 8-4) gives 4(1/0). */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(4), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        const unsigned source_register = (unsigned)((*opcode >> 9) & 7u);
        const unsigned destination_register = (unsigned)(*opcode & 7u);
        const uint16_t source =
            (uint16_t)cpu->data_registers[source_register];
        const uint16_t destination =
            (uint16_t)cpu->data_registers[destination_register];
        const uint16_t result = (uint16_t)(source ^ destination);
        cpu->data_registers[destination_register] =
            (cpu->data_registers[destination_register] & UINT32_C(0xffff0000)) |
            (uint32_t)result;
        uint16_t flags = (uint16_t)(cpu->sr &
            (uint16_t)~(SR_N | SR_Z | SR_V | SR_C));
        if ((result & UINT16_C(0x8000)) != 0u)
            flags = (uint16_t)(flags | SR_N);
        if (result == 0u) flags = (uint16_t)(flags | SR_Z);
        cpu->sr = flags;
        *cycles = UINT64_C(4);
    } else if ((*opcode & UINT16_C(0xf1ff)) == UINT16_C(0xb178)) {
        /* EOR.W Dn,(xxx).W (guest demanded). Only the absolute-short memory
         * destination is admitted: XOR the selected Dn low word into the
         * memory word, preserving Dn and X while updating N/Z and clearing
         * V/C. PRM EOR pp. 4-100 to 4-101; UM Rev. 9.1 Table 7-5 plus the
         * absolute-short word EA cost in Table 7-1 gives 16 clocks. */
        uint16_t extension = 0u;
        status = fetch_word(cpu, &cursor, &extension);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint32_t address = sign_extend_word(extension);
        if ((address & UINT32_C(1)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             address, 0, 1);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(16), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint16_t operand = 0u;
        status = read_word(cpu, address, &operand);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const unsigned source_register = (unsigned)((*opcode >> 9) & 7u);
        const uint16_t source = (uint16_t)cpu->data_registers[source_register];
        const uint16_t result = (uint16_t)(operand ^ source);
        status = write_word(cpu, address, result);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        uint16_t flags = (uint16_t)(cpu->sr &
                                    (uint16_t)~(SR_N | SR_Z | SR_V | SR_C));
        if ((result & UINT16_C(0x8000)) != 0u)
            flags = (uint16_t)(flags | SR_N);
        if (result == 0u) flags = (uint16_t)(flags | SR_Z);
        cpu->sr = flags;
        *cycles = UINT64_C(16);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0xb148)) {
        /* CMPM.W (Ay)+,(Ax)+ (guest demanded). The MC68000 PRM defines
         * destination minus source, updates N/Z/V/C and preserves X; neither
         * operand is written. Source precedes destination, including the
         * same-register case. The UM Rev. 9.1 Table 8-11 lists 12(3/0).
         * Long size and all other direction/mode forms stay unsupported. */
        const unsigned source_register = (unsigned)(*opcode & 7u);
        const unsigned destination_register = (unsigned)((*opcode >> 9) & 7u);
        const uint32_t source_address = cpu->address_registers[source_register];
        if ((source_address & 1u) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             source_address, 0, 1);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(12), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        const uint32_t source_next = source_address + UINT32_C(2);
        const uint32_t destination_address =
            destination_register == source_register
                ? source_next : cpu->address_registers[destination_register];
        uint16_t source = 0u;
        uint16_t destination = 0u;
        status = read_word(cpu, source_address, &source);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        /* The source access completed, so its postincrement is committed
         * before attempting the destination access. This also keeps the
         * source-before-destination order when the address registers match. */
        write_address_register(cpu, source_register, source_next);
        if ((destination_address & 1u) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status == OWNED_CPU_OK)
                status = enter_address_exception(cpu, instruction_pc, *opcode,
                                                 destination_address, 0, 1);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = read_word(cpu, destination_address, &destination);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        write_address_register(cpu, destination_register,
                               destination_address + UINT32_C(2));
        const uint16_t difference = (uint16_t)(destination - source);
        uint16_t flags = (uint16_t)(cpu->sr &
                                    (uint16_t)~(SR_N | SR_Z | SR_V | SR_C));
        if (difference == 0u) flags = (uint16_t)(flags | SR_Z);
        if ((difference & UINT16_C(0x8000)) != 0u)
            flags = (uint16_t)(flags | SR_N);
        if (((destination ^ source) & (destination ^ difference) &
             UINT16_C(0x8000)) != 0u)
            flags = (uint16_t)(flags | SR_V);
        if (destination < source) flags = (uint16_t)(flags | SR_C);
        cpu->sr = flags;
        *cycles = UINT64_C(12);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0xb108)) {
        /* CMPM.B (Ay)+,(Ax)+ (guest demanded, plan 05-21). Word and long
         * sizes stay unsupported. M68000 Family PRM CMPM, pp. 4-80 to 4-81:
         * destination minus source sets N, Z, V and C (C is the borrow); X is
         * unaffected and neither operand is written. The source is read and Ay
         * postincremented before the destination read, so Ax == Ay reads
         * consecutive bytes; byte postincrement is two for A7 (PRM section 2).
         * User's Manual Rev. 9.1 Table 8-11 (printed p. 8-9): CMPM byte is
         * 12(3/0). */
        const unsigned source_register = (unsigned)(*opcode & 7u);
        const unsigned destination_register = (unsigned)((*opcode >> 9) & 7u);
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(12), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        const uint32_t source_address = cpu->address_registers[source_register];
        const uint32_t source_next =
            source_address + (source_register == 7u ? UINT32_C(2) : UINT32_C(1));
        const uint32_t destination_address =
            destination_register == source_register
                ? source_next : cpu->address_registers[destination_register];
        uint8_t source = 0u;
        uint8_t destination = 0u;
        status = read_byte(cpu, source_address, &source);
        if (status == OWNED_CPU_OK)
            status = read_byte(cpu, destination_address, &destination);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        write_address_register(cpu, source_register, source_next);
        write_address_register(
            cpu, destination_register,
            destination_address + (destination_register == 7u ? UINT32_C(2) : UINT32_C(1)));
        const uint8_t difference = (uint8_t)(destination - source);
        uint16_t flags = (uint16_t)(cpu->sr & (uint16_t)~(SR_N | SR_Z | SR_V | SR_C));
        if (difference == 0u) flags = (uint16_t)(flags | SR_Z);
        if ((difference & UINT8_C(0x80)) != 0u) flags = (uint16_t)(flags | SR_N);
        if (((destination ^ source) & (destination ^ difference) & UINT8_C(0x80)) != 0u)
            flags = (uint16_t)(flags | SR_V);
        if (destination < source) flags = (uint16_t)(flags | SR_C);
        cpu->sr = flags;
        *cycles = UINT64_C(12);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0x2090)) {
        /* MOVE.L (Ay),(Ax) is the guest-observed memory-to-memory form. The
         * source longword is read before the destination is checked/written,
         * so an odd destination retains both successful source reads. No
         * address register changes. PRM section 4 MOVE sets N/Z from the
         * longword, clears V/C and preserves X; UM Rev. 9.1 Table 8-3,
         * printed p. 8-3, gives 20(3/2). */
        const unsigned source_register = (unsigned)(*opcode & 7u);
        const unsigned destination_register = (unsigned)((*opcode >> 9) & 7u);
        const uint32_t source_address = cpu->address_registers[source_register];
        if ((source_address & UINT32_C(1)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             source_address, 0, 1);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(20), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint16_t value_high = 0u;
        uint16_t value_low = 0u;
        status = read_word(cpu, source_address, &value_high);
        if (status == OWNED_CPU_OK)
            status = read_word(cpu, source_address + UINT32_C(2), &value_low);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint32_t destination_address =
            cpu->address_registers[destination_register];
        if ((destination_address & UINT32_C(1)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             destination_address, 0, 0);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = write_word(cpu, destination_address, value_high);
        if (status == OWNED_CPU_OK)
            status = write_word(cpu, destination_address + UINT32_C(2), value_low);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        set_move_flags(cpu, ((uint32_t)value_high << 16) | (uint32_t)value_low);
        *cycles = UINT64_C(20);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0x2098)) {
        /* MOVE.L (Ay)+,(Ax), reached by the selected guest. PRM §4 MOVE,
         * pp. 4-116–4-118, defines the long transfer and its N/Z, V/C and X
         * behavior; §2.2.4 p. 2-6 defines four-byte postincrement. UM Rev.
         * 9.1 Table 8-3 p. 8-3 gives 20(3/2). The manual does not state the
         * same-An alias sequence. Match only that corner to pinned MAME
         * 31e52312's x2098_move_l_pi_071234fc (source postincrement before
         * indirect destination EA); this is differential evidence, not a
         * hardware bus-order claim. The table does not establish partial
         * store chronology on host faults. */
        const unsigned source_register = (unsigned)(*opcode & 7u);
        const unsigned destination_register = (unsigned)((*opcode >> 9) & 7u);
        const uint32_t source_address = cpu->address_registers[source_register];
        if ((source_address & UINT32_C(1)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             source_address, 0, 1);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(20), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint16_t value_high = 0u;
        uint16_t value_low = 0u;
        status = read_word(cpu, source_address, &value_high);
        if (status == OWNED_CPU_OK)
            status = read_word(cpu, source_address + UINT32_C(2), &value_low);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        write_address_register(cpu, source_register,
                               source_address + UINT32_C(4));
        const uint32_t destination_address =
            cpu->address_registers[destination_register];
        if ((destination_address & UINT32_C(1)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             destination_address, 0, 0);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = write_word(cpu, destination_address, value_high);
        if (status == OWNED_CPU_OK)
            status = write_word(cpu, destination_address + UINT32_C(2), value_low);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        set_move_flags(cpu, ((uint32_t)value_high << 16) | (uint32_t)value_low);
        *cycles = UINT64_C(20);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0x20d8)) {
        /* MOVE.L (Ay)+,(Ax)+ (guest demanded, plan 05-02). Read and commit
         * the source postincrement before forming the destination address, so
         * Ax == Ay transfers to the next longword. A failed destination write
         * retains the completed source read/increment; destination increment
         * follows both successful word writes. PRM §2.2.4 defines the long
         * postincrement. UM Rev. 9.1 Table 8-3 p. 8-3 gives 20(3/2). */
        const unsigned source_register = (unsigned)(*opcode & 7u);
        const unsigned destination_register = (unsigned)((*opcode >> 9) & 7u);
        const uint32_t source_address = cpu->address_registers[source_register];
        if ((source_address & UINT32_C(1)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             source_address, 0, 1);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(20), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint16_t value_high = 0u;
        uint16_t value_low = 0u;
        status = read_word(cpu, source_address, &value_high);
        if (status == OWNED_CPU_OK)
            status = read_word(cpu, source_address + UINT32_C(2), &value_low);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        write_address_register(cpu, source_register,
                               source_address + UINT32_C(4));
        const uint32_t destination_address =
            cpu->address_registers[destination_register];
        if ((destination_address & UINT32_C(1)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             destination_address, 0, 0);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = write_word(cpu, destination_address, value_high);
        if (status == OWNED_CPU_OK)
            status = write_word(cpu, destination_address + UINT32_C(2), value_low);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        write_address_register(cpu, destination_register,
                               destination_address + UINT32_C(4));
        set_move_flags(cpu, ((uint32_t)value_high << 16) | (uint32_t)value_low);
        *cycles = UINT64_C(20);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0x30d0)) {
        /* MOVE.W (Ay),(Ax)+ (guest-observed continuation). The source is
         * indirect, so it does not update Ay; the destination postincrement
         * uses Ax's original value and applies only after a successful write.
         * An address error at the source precedes all operand effects; an odd
         * destination follows the source read but precedes the write and
         * increment. PRM §4 MOVE, pp. 4-116–4-118: N/Z from the word, V/C
         * cleared, X preserved. PRM §2.2.4 advances word postincrement by 2.
         * UM Rev. 9.1 Table 8-2 (printed p. 8-2) gives 12(2/1). */
        const unsigned source_register = (unsigned)(*opcode & 7u);
        const unsigned destination_register = (unsigned)((*opcode >> 9) & 7u);
        const uint32_t source_address = cpu->address_registers[source_register];
        if ((source_address & UINT32_C(1)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             source_address, 0, 1);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(12), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint16_t value = 0u;
        status = read_word(cpu, source_address, &value);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint32_t destination_address =
            cpu->address_registers[destination_register];
        if ((destination_address & UINT32_C(1)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             destination_address, 0, 0);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = write_word(cpu, destination_address, value);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        write_address_register(cpu, destination_register,
                               destination_address + UINT32_C(2));
        set_move_word_flags(cpu, value);
        *cycles = UINT64_C(12);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0x30d8)) {
        /* MOVE.W (Ay)+,(Ax)+ (guest-observed, plan 05-02). The source word is
         * read and Ay postincremented before the destination address is
         * formed; for Ax == Ay this writes the following word. A source
         * address error precedes all operand effects, while an odd
         * destination preserves the completed source read/increment. MOVE
         * sets N/Z from the word, clears V/C and preserves X (PRM §4 MOVE,
         * pp. 4-116–4-118); word postincrement is two (PRM §2.2.4). User's
         * Manual Rev. 9.1 Table 8-2, printed p. 8-2, gives 12(2/1). */
        const unsigned source_register = (unsigned)(*opcode & 7u);
        const unsigned destination_register = (unsigned)((*opcode >> 9) & 7u);
        const uint32_t source_address = cpu->address_registers[source_register];
        if ((source_address & UINT32_C(1)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             source_address, 0, 1);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(12), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint16_t value = 0u;
        status = read_word(cpu, source_address, &value);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        write_address_register(cpu, source_register,
                               source_address + UINT32_C(2));
        const uint32_t destination_address = cpu->address_registers[destination_register];
        if ((destination_address & UINT32_C(1)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             destination_address, 0, 0);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = write_word(cpu, destination_address, value);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        write_address_register(cpu, destination_register,
                               destination_address + UINT32_C(2));
        set_move_word_flags(cpu, value);
        *cycles = UINT64_C(12);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0x3158)) {
        /* MOVE.W (Ay)+,(d16,Ax) is guest-observed in the selected title.
         * Fetch the destination displacement, then read the source and commit
         * its postincrement before resolving Ax+d16. This ordering is pinned
         * MAME differential evidence, including the Ay == Ax alias case; the
         * manual supplies the instruction timing but not bus chronology.
         * Source alignment faults before the read/increment. An odd
         * destination retains the completed source read and increment. MOVE
         * sets N/Z from the word, clears V/C and preserves X (PRM §4 MOVE,
         * pp. 4-116–4-118); postincrement is two bytes (PRM §2.2.4). UM Rev.
         * 9.1 Table 8-2, printed p. 8-2, gives 16(3/1). */
        uint16_t destination_displacement = 0u;
        status = fetch_word(cpu, &cursor, &destination_displacement);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const unsigned source_register = (unsigned)(*opcode & 7u);
        const unsigned destination_register = (unsigned)((*opcode >> 9) & 7u);
        const uint32_t source_address = cpu->address_registers[source_register];
        if ((source_address & UINT32_C(1)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             source_address, 0, 1);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(16), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint16_t value = 0u;
        status = read_word(cpu, source_address, &value);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        write_address_register(cpu, source_register,
                               source_address + UINT32_C(2));
        const uint32_t destination_address =
            cpu->address_registers[destination_register] +
            sign_extend_word(destination_displacement);
        if ((destination_address & UINT32_C(1)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             destination_address, 0, 0);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = write_word(cpu, destination_address, value);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        set_move_word_flags(cpu, value);
        *cycles = UINT64_C(16);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0x10d8)) {
        /* MOVE.B (Ay)+,(Ax)+ (plan 05-21, guest-observed). Word and long sizes
         * and every other destination mode stay unsupported. M68000 Family PRM
         * MOVE, pp. 4-116 to 4-118: the byte is copied, N/Z from the byte, V/C
         * clear, X unaffected. The source is read and Ay postincremented before
         * the destination address is formed (Ax == Ay writes the next byte);
         * byte postincrement is two for A7 (PRM section 2). User's Manual Rev.
         * 9.1 Table 8-2 (printed p. 8-2): (An)+ to (An)+ byte 12(2/1). */
        const unsigned source_register = (unsigned)(*opcode & 7u);
        const unsigned destination_register = (unsigned)((*opcode >> 9) & 7u);
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(12), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        const uint32_t source_address = cpu->address_registers[source_register];
        uint8_t value = 0u;
        status = read_byte(cpu, source_address, &value);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        write_address_register(cpu, source_register,
                               source_address + (source_register == 7u ? UINT32_C(2) : UINT32_C(1)));
        const uint32_t destination_address = cpu->address_registers[destination_register];
        status = write_byte(cpu, destination_address, value);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        write_address_register(
            cpu, destination_register,
            destination_address + (destination_register == 7u ? UINT32_C(2) : UINT32_C(1)));
        set_move_byte_flags(cpu, value);
        *cycles = UINT64_C(12);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0x1168)) {
        /* MOVE.B (d16,An),(d16,Am) is reached by the bounded no-input
         * continuation after the BIOS request/entry predicate. Fetch the
         * source extension before the destination
         * extension, then read the source byte and write the destination byte;
         * odd byte addresses are valid. PRM §4 MOVE, pp. 4-116 to 4-118,
         * sets N/Z from the byte, clears V/C and preserves X. MC68000 UM
         * Rev. 9.1 Table 8-2 (printed p. 8-2) gives 20(4/1): opcode,
         * two displacement words, and the byte operand are read before one
         * byte write. */
        uint16_t source_displacement = 0u;
        status = fetch_word(cpu, &cursor, &source_displacement);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        uint16_t destination_displacement = 0u;
        status = fetch_word(cpu, &cursor, &destination_displacement);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const unsigned source_base_register = (unsigned)(*opcode & 7u);
        const unsigned destination_base_register =
            (unsigned)((*opcode >> 9) & 7u);
        const uint32_t source_address =
            cpu->address_registers[source_base_register] +
            sign_extend_word(source_displacement);
        const uint32_t destination_address =
            cpu->address_registers[destination_base_register] +
            sign_extend_word(destination_displacement);
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(20), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint8_t value = 0u;
        status = read_byte(cpu, source_address, &value);
        if (status == OWNED_CPU_OK)
            status = write_byte(cpu, destination_address, value);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        set_move_byte_flags(cpu, value);
        *cycles = UINT64_C(20);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0x10a8)) {
        /* MOVE.B (d16,An),(An): only the displacement-source, address-
         * indirect destination form is admitted; other EAs and sizes stay
         * unsupported. */
        uint16_t displacement = 0u;
        status = fetch_word(cpu, &cursor, &displacement);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const unsigned source_base_register = (unsigned)(*opcode & 7u);
        const unsigned destination_base_register =
            (unsigned)((*opcode >> 9) & 7u);
        const uint32_t source_address =
            cpu->address_registers[source_base_register] +
            sign_extend_word(displacement);
        const uint32_t destination_address =
            cpu->address_registers[destination_base_register];
        /* PRM MOVE, pp. 4-116 to 4-118: N/Z from the byte, V/C cleared, X
         * unchanged. User's Manual Rev. 9.1 Table 8-2 (printed p. 8-2):
         * (d16,An) to (An) is 16(3/1), including the opcode, displacement,
         * byte operand read and one byte write. */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(16), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint8_t value = 0u;
        status = read_byte(cpu, source_address, &value);
        if (status == OWNED_CPU_OK)
            status = write_byte(cpu, destination_address, value);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        set_move_byte_flags(cpu, value);
        *cycles = UINT64_C(16);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0x10c0)) {
        /* MOVE.B Dn,(An)+: keep this observed data-register source and
         * postincrement destination form narrow (plan 05-27). */
        const unsigned source_register = (unsigned)(*opcode & 7u);
        const unsigned address_register = (unsigned)((*opcode >> 9) & 7u);
        const uint32_t destination = cpu->address_registers[address_register];
        const uint8_t value = (uint8_t)cpu->data_registers[source_register];
        /* MOVE.B takes 8(1/1): opcode read and one byte write. The PRM MOVE
         * operation sets N/Z, clears V/C, and preserves X; §2.2.4 increments
         * A7 by two for byte postincrement to preserve stack alignment. */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(8), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        status = write_byte(cpu, destination, value);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        write_address_register(
            cpu, address_register,
            destination + (address_register == 7u ? UINT32_C(2) : UINT32_C(1)));
        set_move_byte_flags(cpu, value);
        *cycles = UINT64_C(8);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0x2080)) {
        /* MOVE.L Dn,(An) is the selected guest's long store through an
         * address register. PRM MOVE pp. 4-116 to 4-118 sets N/Z from the
         * long, clears V/C and preserves X. MC68000 UM Rev. 9.1 Table 8-3
         * p. 8-3 gives Dn to (An) 12(1/2): one opcode read and two writes. */
        const unsigned source_register = (unsigned)(*opcode & 7u);
        const unsigned address_register = (unsigned)((*opcode >> 9) & 7u);
        const uint32_t destination = cpu->address_registers[address_register];
        const uint32_t value = cpu->data_registers[source_register];
        if ((destination & UINT32_C(1)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             destination, 0, 0);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(12), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        status = write_word(cpu, destination, (uint16_t)(value >> 16));
        if (status == OWNED_CPU_OK)
            status = write_word(cpu, destination + UINT32_C(2),
                                (uint16_t)value);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        set_move_flags(cpu, value);
        *cycles = UINT64_C(12);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0x2100)) {
        /* MOVE.L Dn,-(An). UM Rev. 9.1 Table 8-3 (printed p. 8-3) gives
         * 12(1/2); PRM §4 MOVE defines the operation/flags but not split-word
         * bus order. Match the selected pinned MAME differential handler
         * x2100_move_l_071234fc (commit 31e5231, m68kops.cpp:18866-18878):
         * low word to destination+2 first, then high word to destination.
         * Update An before writes; keep X, set N/Z, clear V/C. The pinned
         * differential evaluates the predecrement EA before the aligned-write
         * check, so an odd-address exception retains An-4. */
        const unsigned source_register = (unsigned)(*opcode & 7u);
        const unsigned address_register = (unsigned)((*opcode >> 9) & 7u);
        const uint32_t destination =
            cpu->address_registers[address_register] - UINT32_C(4);
        const uint32_t value = cpu->data_registers[source_register];
        if ((destination & UINT32_C(1)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            write_address_register(cpu, address_register, destination);
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             destination, 0, 0);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(12), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        write_address_register(cpu, address_register, destination);
        status = write_word(cpu, destination + UINT32_C(2),
                            (uint16_t)value);
        if (status == OWNED_CPU_OK)
            status = write_word(cpu, destination,
                                (uint16_t)(value >> 16));
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        set_move_flags(cpu, value);
        *cycles = UINT64_C(12);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0x2108)) {
        /* MOVE.L An,-(Am) is reached by the bounded no-input continuation
         * after the BIOS request/entry predicate. Sample the source before
         * changing the destination so the aliased An == Am form stores the
         * original register value. UM Rev. 9.1 Table 8-3 (printed p. 8-3)
         * gives An to -(An) as 12(1/2); PRM §4 MOVE does not specify split-word
         * bus order. Match pinned MAME differential handler
         * x2108_move_l_071234fc (commit 31e5231, m68kops.cpp:18881-18893):
         * low word to destination+2 first, then high word to destination.
         * The pinned differential evaluates the predecrement EA before the
         * aligned-write check, so an odd-address exception retains Am-4.
         * MOVE flags are N/Z from the long, V/C clear and X preserved. */
        const unsigned source_register = (unsigned)(*opcode & 7u);
        const unsigned address_register = (unsigned)((*opcode >> 9) & 7u);
        const uint32_t value = cpu->address_registers[source_register];
        const uint32_t destination =
            cpu->address_registers[address_register] - UINT32_C(4);
        if ((destination & UINT32_C(1)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            write_address_register(cpu, address_register, destination);
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             destination, 0, 0);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(12), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        write_address_register(cpu, address_register, destination);
        status = write_word(cpu, destination + UINT32_C(2),
                            (uint16_t)value);
        if (status == OWNED_CPU_OK)
            status = write_word(cpu, destination,
                                (uint16_t)(value >> 16));
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        set_move_flags(cpu, value);
        *cycles = UINT64_C(12);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0x20c0)) {
        /* MOVE.L Dn,(An)+ (plan 05-21, guest-observed). Other sources and
         * destination modes stay unsupported. M68000 Family PRM MOVE, pp.
         * 4-116 to 4-118: high word then low word, N/Z from the long, V/C
         * clear, X unaffected; the long postincrement is four, also for A7.
         * An odd destination takes the address-error exception with no write,
         * like MOVE.W Dn,(An)+. User's Manual Rev. 9.1 Table 8-3 (printed p.
         * 8-3): Dn to (An)+ long 12(1/2). */
        const unsigned source_register = (unsigned)(*opcode & 7u);
        const unsigned address_register = (unsigned)((*opcode >> 9) & 7u);
        const uint32_t destination = cpu->address_registers[address_register];
        const uint32_t value = cpu->data_registers[source_register];
        if ((destination & UINT32_C(1)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION, EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             destination, 0, 0);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(12), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        status = write_word(cpu, destination, (uint16_t)(value >> 16));
        if (status == OWNED_CPU_OK)
            status = write_word(cpu, destination + UINT32_C(2), (uint16_t)value);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        write_address_register(cpu, address_register, destination + UINT32_C(4));
        set_move_flags(cpu, value);
        *cycles = UINT64_C(12);
    } else if ((*opcode & UINT16_C(0xfff8)) == UINT16_C(0x0400)) {
        /* SUBI.B #<data>,Dn (guest demanded, plan 05-22). Word and long sizes
         * and every memory destination stay unsupported. PRM section 4 SUBI,
         * pp. 4-181 to 4-182: the low byte of the extension word is
         * subtracted from the low byte of Dn, Dn[31:8] preserved; X and C are
         * the borrow, N/Z from the byte, V on signed overflow. User's Manual
         * Rev. 9.1 Table 8-5 (p. 8-5): SUBI byte to Dn 8(2/0). */
        uint16_t extension = 0u;
        status = fetch_word(cpu, &cursor, &extension);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(8), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        const unsigned destination_register = (unsigned)(*opcode & 7u);
        const uint8_t destination = (uint8_t)cpu->data_registers[destination_register];
        const uint8_t source = (uint8_t)extension;
        const uint8_t result = (uint8_t)(destination - source);
        uint16_t flags = (uint16_t)(cpu->sr & (uint16_t)~SR_ARITHMETIC_FLAGS);
        if (result == 0u) flags = (uint16_t)(flags | SR_Z);
        if ((result & UINT8_C(0x80)) != 0u) flags = (uint16_t)(flags | SR_N);
        if (((destination ^ source) & (destination ^ result) & UINT8_C(0x80)) != 0u)
            flags = (uint16_t)(flags | SR_V);
        if (destination < source) flags = (uint16_t)(flags | SR_C | SR_X);
        cpu->data_registers[destination_register] =
            (cpu->data_registers[destination_register] & UINT32_C(0xffffff00)) | result;
        cpu->sr = flags;
        *cycles = UINT64_C(8);
    } else if ((*opcode & UINT16_C(0xfff8)) == UINT16_C(0x0440)) {
        /* SUBI.W #<data>,Dn for the data-register-direct destination only.
         * The MC68000 PRM §4 SUBI pp. 4-179 to 4-180 specifies the full
         * immediate word, word-sized result/flags, X from borrow and
         * preservation of Dn[31:16]. UM Rev. 9.1 Table 8-5 p. 8-5 gives
         * byte/word immediate-to-Dn as 8(2/0), including its immediate fetch. */
        uint16_t immediate = 0u;
        status = fetch_word(cpu, &cursor, &immediate);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(8), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        const unsigned destination_register = (unsigned)(*opcode & 7u);
        const uint32_t destination_full =
            cpu->data_registers[destination_register];
        const uint16_t destination = (uint16_t)destination_full;
        const uint16_t result = (uint16_t)(destination - immediate);
        uint16_t flags =
            (uint16_t)(cpu->sr & (uint16_t)~SR_ARITHMETIC_FLAGS);
        if (result == 0u) flags = (uint16_t)(flags | SR_Z);
        if ((result & UINT16_C(0x8000)) != 0u)
            flags = (uint16_t)(flags | SR_N);
        if (((destination ^ immediate) & (destination ^ result) &
             UINT16_C(0x8000)) != 0u)
            flags = (uint16_t)(flags | SR_V);
        if (destination < immediate)
            flags = (uint16_t)(flags | SR_C | SR_X);
        cpu->data_registers[destination_register] =
            (destination_full & UINT32_C(0xffff0000)) | result;
        cpu->sr = flags;
        *cycles = UINT64_C(8);
    } else if ((*opcode & UINT16_C(0xfff8)) == UINT16_C(0x0680)) {
        /* ADDI.L #<data>,Dn (guest demanded, plan 05-02). PRM §4 ADDI,
         * pp. 4-9 to 4-10 specifies full-width addition, N/Z/V/C, and X as
         * the carry. UM Rev. 9.1 Table 8-5 p. 8-5 gives long immediate to Dn
         * 16(3/0): opcode and two immediate-word reads, no writes. */
        uint16_t immediate_high = 0u;
        uint16_t immediate_low = 0u;
        status = fetch_word(cpu, &cursor, &immediate_high);
        if (status == OWNED_CPU_OK)
            status = fetch_word(cpu, &cursor, &immediate_low);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(16), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        const unsigned destination_register = (unsigned)(*opcode & 7u);
        const uint32_t source = ((uint32_t)immediate_high << 16) |
                                (uint32_t)immediate_low;
        const uint32_t destination = cpu->data_registers[destination_register];
        const uint64_t full_sum = (uint64_t)destination + (uint64_t)source;
        const uint32_t result = (uint32_t)full_sum;
        uint16_t flags = (uint16_t)(cpu->sr & (uint16_t)~SR_ARITHMETIC_FLAGS);
        if (result == 0u) flags = (uint16_t)(flags | SR_Z);
        if ((result & UINT32_C(0x80000000)) != 0u)
            flags = (uint16_t)(flags | SR_N);
        if (((~(destination ^ source) & (destination ^ result)) &
             UINT32_C(0x80000000)) != 0u)
            flags = (uint16_t)(flags | SR_V);
        if (full_sum > UINT32_MAX) flags = (uint16_t)(flags | SR_C | SR_X);
        cpu->data_registers[destination_register] = result;
        cpu->sr = flags;
        *cycles = UINT64_C(16);
    } else if ((*opcode & UINT16_C(0xfff8)) == UINT16_C(0x0640)) {
        /* ADDI.W #<data>,Dn (plan 05-20, guest-observed). Byte and long sizes,
         * SUBI and every memory or An destination stay unsupported. PRM
         * section 4 ADDI, pp. 4-9 to 4-10: the low word is added, Dn[31:16]
         * is preserved, X is set as C, N/Z/V/C from the word add. User's
         * Manual Rev. 9.1 Table 8-5 (p. 8-5): ADDI byte/word to Dn 8(2/0). */
        uint16_t extension = 0u;
        status = fetch_word(cpu, &cursor, &extension);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(8), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        const unsigned destination_register = (unsigned)(*opcode & 7u);
        const uint16_t destination = (uint16_t)cpu->data_registers[destination_register];
        const uint32_t full_sum = (uint32_t)destination + (uint32_t)extension;
        const uint16_t result = (uint16_t)full_sum;
        uint16_t flags = (uint16_t)(cpu->sr & (uint16_t)~SR_ARITHMETIC_FLAGS);
        if (result == 0u) flags = (uint16_t)(flags | SR_Z);
        if ((result & UINT16_C(0x8000)) != 0u) flags = (uint16_t)(flags | SR_N);
        if (((uint16_t)(~(extension ^ destination) & (destination ^ result)) &
             UINT16_C(0x8000)) != 0u) flags = (uint16_t)(flags | SR_V);
        if (full_sum > UINT16_MAX) flags = (uint16_t)(flags | SR_C | SR_X);
        cpu->data_registers[destination_register] =
            (cpu->data_registers[destination_register] & UINT32_C(0xffff0000)) | result;
        cpu->sr = flags;
        *cycles = UINT64_C(8);
    } else if ((*opcode & UINT16_C(0xfff8)) == UINT16_C(0x0000)) {
        /* ORI.B #<data>,Dn (plan 05-21, guest-observed). Memory and CCR
         * destinations and the word and long sizes stay unsupported. PRM
         * section 4 ORI, pp. 4-152 to 4-153: the low byte of Dn is ORed with
         * the low byte of the extension word, Dn[31:8] preserved, N/Z from
         * the byte, V/C cleared, X unchanged. User's Manual Rev. 9.1 Table 8-5
         * (p. 8-5): ORI byte to Dn 8(2/0). */
        uint16_t extension = 0u;
        status = fetch_word(cpu, &cursor, &extension);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(8), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        const unsigned destination_register = (unsigned)(*opcode & 7u);
        const uint8_t result =
            (uint8_t)((uint8_t)cpu->data_registers[destination_register] | (uint8_t)extension);
        cpu->data_registers[destination_register] =
            (cpu->data_registers[destination_register] & UINT32_C(0xffffff00)) | result;
        set_move_byte_flags(cpu, result);
        *cycles = UINT64_C(8);
    } else if ((*opcode & UINT16_C(0xfff8)) == UINT16_C(0x0a00)) {
        /* EORI.B #<data>,Dn (plan 05-22, guest-observed). Memory and CCR
         * destinations and the word and long sizes stay unsupported. PRM
         * section 4 EORI, pp. 4-101 to 4-102: the low byte of Dn is
         * exclusive-ORed with the low byte of the extension word, Dn[31:8]
         * preserved, N/Z from the byte, V/C cleared, X unchanged. User's
         * Manual Rev. 9.1 Table 8-5 (p. 8-5): EORI byte to Dn 8(2/0). */
        uint16_t extension = 0u;
        status = fetch_word(cpu, &cursor, &extension);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(8), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        const unsigned destination_register = (unsigned)(*opcode & 7u);
        const uint8_t result =
            (uint8_t)((uint8_t)cpu->data_registers[destination_register] ^ (uint8_t)extension);
        cpu->data_registers[destination_register] =
            (cpu->data_registers[destination_register] & UINT32_C(0xffffff00)) | result;
        set_move_byte_flags(cpu, result);
        *cycles = UINT64_C(8);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0x0100)) {
        /* BTST Dn,Dn is the observed dynamic, long-register form. The bit
         * number is modulo 32 and only Z changes; the destination is not
         * modified. PRM §4 BTST, pp. 4-60 to 4-63; MC68000 User's Manual
         * Rev. 9.1 Table 8-8 (printed p. 8-7): dynamic long BTST to Dn is
         * 6(1/0). Dynamic memory destinations and other bit operations stay
         * unsupported. */
        const unsigned bit_register = (unsigned)((*opcode >> 9) & 7u);
        const unsigned destination_register = (unsigned)(*opcode & 7u);
        const unsigned bit_number =
            (unsigned)(cpu->data_registers[bit_register] & UINT32_C(0x1f));
        const uint32_t bit_mask = UINT32_C(1) << bit_number;
        const uint32_t destination = cpu->data_registers[destination_register];
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(6), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint16_t flags = (uint16_t)(cpu->sr & (uint16_t)~SR_Z);
        if ((destination & bit_mask) == 0u) flags = (uint16_t)(flags | SR_Z);
        cpu->sr = flags;
        *cycles = UINT64_C(6);
    } else if ((*opcode & UINT16_C(0xfff8)) == UINT16_C(0x0800)) {
        /* BTST #<data>,Dn (guest demanded, plan 05-27). This admits the
         * static-bit, data-register destination form; dynamic memory forms,
         * memory destinations and BCHG/BCLR/BSET remain unsupported unless
         * separately listed. PRM BTST
         * p. 4-60: Dn is long, the immediate bit number is modulo 32, and only
         * Z changes. User's Manual Rev. 9.1 Table 8-4 (p. 8-4): static BTST
         * long to Dn is 10(2/0). The core fetches opcode plus extension word. */
        uint16_t extension = 0u;
        status = fetch_word(cpu, &cursor, &extension);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(10), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        const unsigned destination_register = (unsigned)(*opcode & 7u);
        const unsigned bit_number = (unsigned)(extension & UINT16_C(0x001f));
        const uint32_t mask = UINT32_C(1) << bit_number;
        uint16_t flags = (uint16_t)(cpu->sr & (uint16_t)~SR_Z);
        if ((cpu->data_registers[destination_register] & mask) == 0u) {
            flags = (uint16_t)(flags | SR_Z);
        }
        cpu->sr = flags;
        *cycles = UINT64_C(10);
    } else if ((*opcode & UINT16_C(0xfff8)) == UINT16_C(0x0828)) {
        /* BTST #<data>,(d16,An) is the observed static byte-memory form.
         * Motorola PRM §4 BTST, pp. 4-61–4-63: memory bit numbers wrap
         * modulo eight and only Z changes according to the old bit. UM Rev.
         * 9.1 Table 8-8 p. 8-7 gives 8(2/0)+; Table 8-1 p. 8-2 adds
         * 8(2/0) for (d16,An), totaling 16 clocks. */
        uint16_t bit_extension = 0u;
        uint16_t encoded_displacement = 0u;
        status = fetch_word(cpu, &cursor, &bit_extension);
        if (status == OWNED_CPU_OK)
            status = fetch_word(cpu, &cursor, &encoded_displacement);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const unsigned base_register = (unsigned)(*opcode & 7u);
        const uint32_t address = cpu->address_registers[base_register] +
            sign_extend_word(encoded_displacement);
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(16), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint8_t operand = 0u;
        status = read_byte(cpu, address, &operand);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint8_t bit_mask = (uint8_t)(UINT8_C(1) <<
            (unsigned)(bit_extension & UINT16_C(7)));
        uint16_t flags = (uint16_t)(cpu->sr & (uint16_t)~SR_Z);
        if ((operand & bit_mask) == 0u) flags = (uint16_t)(flags | SR_Z);
        cpu->sr = flags;
        *cycles = UINT64_C(16);
    } else if (*opcode == UINT16_C(0x0839)) {
        /* BTST #<data>,(xxx).L (guest demanded, plan 05-02). This admits only
         * the static bit-test absolute-long byte source. PRM section 4 BTST,
         * pp. 4-61 to 4-63, defines modulo-eight memory bit numbers and says
         * only Z changes. UM Rev. 9.1 Table 8-8 p. 8-7 gives static BTST
         * memory 8(2/0)+; Table 8-1 p. 8-2 adds 12(3/0) for (xxx).L, totaling
         * 20(5/0). Byte access allows odd addresses. */
        uint16_t bit_extension = 0u;
        uint16_t address_high = 0u;
        uint16_t address_low = 0u;
        status = fetch_word(cpu, &cursor, &bit_extension);
        if (status == OWNED_CPU_OK)
            status = fetch_word(cpu, &cursor, &address_high);
        if (status == OWNED_CPU_OK)
            status = fetch_word(cpu, &cursor, &address_low);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint32_t address = ((uint32_t)address_high << 16) | address_low;
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(20), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint8_t operand = 0u;
        status = read_byte(cpu, address, &operand);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint8_t bit_mask = (uint8_t)(UINT8_C(1) <<
            (unsigned)(bit_extension & UINT16_C(7)));
        uint16_t flags = (uint16_t)(cpu->sr & (uint16_t)~SR_Z);
        if ((operand & bit_mask) == 0u)
            flags = (uint16_t)(flags | SR_Z);
        cpu->sr = flags;
        *cycles = UINT64_C(20);
    } else if ((*opcode & UINT16_C(0xfff8)) == UINT16_C(0x08a8)) {
        /* BCLR #<data>,(d16,An) is the guest-observed static byte-memory
         * form. Motorola PRM §4 BCLR, pp. 4-30–4-33: the memory bit number is
         * modulo eight; Z reflects the old bit, and X/N/V/C are unchanged.
         * UM Rev. 9.1 Table 8-8, p. 8-7 gives static BCLR memory 12(2/1)+;
         * Table 8-1, p. 8-2 adds 8(2/0) for d16(An), totaling 20 clocks. */
        uint16_t bit_extension = 0u;
        uint16_t displacement = 0u;
        status = fetch_word(cpu, &cursor, &bit_extension);
        if (status == OWNED_CPU_OK) status = fetch_word(cpu, &cursor, &displacement);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const unsigned base_register = (unsigned)(*opcode & 7u);
        const uint32_t address = cpu->address_registers[base_register] +
                                 sign_extend_word(displacement);
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(20), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint8_t before = 0u;
        status = read_byte(cpu, address, &before);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint8_t bit_mask =
            (uint8_t)(UINT8_C(1) << (unsigned)(bit_extension & UINT16_C(7)));
        const uint8_t after = (uint8_t)(before & (uint8_t)~bit_mask);
        status = write_byte(cpu, address, after);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        uint16_t flags = (uint16_t)(cpu->sr & (uint16_t)~SR_Z);
        if ((before & bit_mask) == 0u) flags = (uint16_t)(flags | SR_Z);
        cpu->sr = flags;
        *cycles = UINT64_C(20);
    } else if (*opcode == UINT16_C(0x08b9)) {
        /* BCLR #<data>,(xxx).L is the guest-observed static byte-memory form.
         * PRM §4 BCLR pp. 4-30–4-33 specifies modulo-eight bit numbering,
         * clearing the bit after testing it, and preserving X/N/V/C. UM Rev.
         * 9.1 Table 8-8 p. 8-7 gives static memory BCLR 12(2/1)+; Table 8-1
         * p. 8-2 adds 12(3/0) for absolute-long byte EA, totaling 24 clocks. */
        uint16_t bit_extension = 0u;
        uint16_t address_high = 0u;
        uint16_t address_low = 0u;
        status = fetch_word(cpu, &cursor, &bit_extension);
        if (status == OWNED_CPU_OK) status = fetch_word(cpu, &cursor, &address_high);
        if (status == OWNED_CPU_OK) status = fetch_word(cpu, &cursor, &address_low);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint32_t address = ((uint32_t)address_high << 16) |
                                 (uint32_t)address_low;
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(24), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint8_t before = 0u;
        status = read_byte(cpu, address, &before);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint8_t bit_mask =
            (uint8_t)(UINT8_C(1) << (unsigned)(bit_extension & UINT16_C(7)));
        const uint8_t after = (uint8_t)(before & (uint8_t)~bit_mask);
        status = write_byte(cpu, address, after);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        uint16_t flags = (uint16_t)(cpu->sr & (uint16_t)~SR_Z);
        if ((before & bit_mask) == 0u) flags = (uint16_t)(flags | SR_Z);
        cpu->sr = flags;
        *cycles = UINT64_C(24);
    } else if (*opcode == UINT16_C(0x0279)) {
        /* ANDI.W #<data>,(xxx).L is the selected guest's word read-modify-
         * write form. Only this absolute-long mode is admitted here; other
         * sizes and effective addresses remain unsupported. The MC68000 PRM
         * ANDI entry, pp. 4-18 to 4-19, defines N/Z from the word result,
         * clears V/C and preserves X. MC68000 UM Rev. 9.1 Table 8-5 p. 8-5
         * gives 12(2/1)+ for word ANDI to memory; Table 8-1 p. 8-2 adds
         * 12(3/0) for absolute-long word EA, totaling 24(5/1). */
        uint16_t immediate = 0u;
        uint16_t address_high = 0u;
        uint16_t address_low = 0u;
        status = fetch_word(cpu, &cursor, &immediate);
        if (status == OWNED_CPU_OK)
            status = fetch_word(cpu, &cursor, &address_high);
        if (status == OWNED_CPU_OK)
            status = fetch_word(cpu, &cursor, &address_low);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint32_t destination = ((uint32_t)address_high << 16) |
                                    (uint32_t)address_low;
        if ((destination & UINT32_C(1)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             destination, 0, 1);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(24), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint16_t before = 0u;
        status = read_word(cpu, destination, &before);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint16_t result = (uint16_t)(before & immediate);
        status = write_word(cpu, destination, result);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        set_move_word_flags(cpu, result);
        *cycles = UINT64_C(24);
    } else if ((*opcode & UINT16_C(0xfff8)) == UINT16_C(0x0228)) {
        /* ANDI.B #<data>,(d16,An) is the next form in the bounded, no-input
         * guest continuation. Only this byte displacement-memory form and
         * the separately admitted Dn form are supported; other memory
         * destinations and CCR/SR forms stay unsupported. The immediate word
         * precedes the signed displacement word. PRM section 4 ANDI,
         * pp. 4-18 to
         * 4-19: AND the immediate low byte with the destination, set N/Z,
         * clear V/C, and preserve X. MC68000 User's Manual Rev. 9.1 Table
         * 8-5 (p. 8-5) gives byte ANDI to memory as 12(2/1)+; Table 8-1
         * (p. 8-2) adds 8(2/0) for byte (d16,An), totaling 20(4/1). */
        uint16_t immediate_extension = 0u;
        uint16_t displacement_extension = 0u;
        status = fetch_word(cpu, &cursor, &immediate_extension);
        if (status == OWNED_CPU_OK)
            status = fetch_word(cpu, &cursor, &displacement_extension);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const unsigned base_register = (unsigned)(*opcode & 7u);
        const uint32_t destination = cpu->address_registers[base_register] +
                                     sign_extend_word(displacement_extension);
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(20), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint8_t before = 0u;
        status = read_byte(cpu, destination, &before);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint8_t result = (uint8_t)(before & (uint8_t)immediate_extension);
        status = write_byte(cpu, destination, result);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        set_move_byte_flags(cpu, result);
        *cycles = UINT64_C(20);
    } else if ((*opcode & UINT16_C(0xfff8)) == UINT16_C(0x0200)) {
        /* ANDI.B #<data>,Dn (plan 05-21, guest-observed). Other memory and
         * CCR destinations stay unsupported. PRM section 4 ANDI, pp. 4-18 to
         * 4-19: the low byte of Dn is ANDed with the low byte of the extension
         * word, Dn[31:8] preserved, N/Z from the byte, V/C cleared, X
         * unchanged. User's Manual Rev. 9.1 Table 8-5 (p. 8-5): ANDI byte to
         * Dn 8(2/0). */
        uint16_t extension = 0u;
        status = fetch_word(cpu, &cursor, &extension);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(8), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        const unsigned destination_register = (unsigned)(*opcode & 7u);
        const uint8_t result =
            (uint8_t)((uint8_t)cpu->data_registers[destination_register] & (uint8_t)extension);
        cpu->data_registers[destination_register] =
            (cpu->data_registers[destination_register] & UINT32_C(0xffffff00)) | result;
        set_move_byte_flags(cpu, result);
        *cycles = UINT64_C(8);
    } else if ((*opcode & UINT16_C(0xfff8)) == UINT16_C(0x0240)) {
        /* ANDI.W #<data>,Dn (plan 05-20, guest-observed). Byte and long sizes,
         * the SR/CCR forms and every memory destination stay unsupported. PRM
         * section 4 ANDI, pp. 4-18 to 4-19: low word ANDed, Dn[31:16]
         * preserved, N/Z from the word, V/C cleared, X unchanged. User's
         * Manual Rev. 9.1 Table 8-5 (p. 8-5): ANDI byte/word to Dn 8(2/0). */
        uint16_t extension = 0u;
        status = fetch_word(cpu, &cursor, &extension);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(8), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        const unsigned destination_register = (unsigned)(*opcode & 7u);
        const uint16_t result =
            (uint16_t)((uint16_t)cpu->data_registers[destination_register] & extension);
        cpu->data_registers[destination_register] =
            (cpu->data_registers[destination_register] & UINT32_C(0xffff0000)) | result;
        set_move_word_flags(cpu, result);
        *cycles = UINT64_C(8);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0x8000)) {
        /* OR.B Dm,Dn (guest demanded, plan 05-27). Only the byte
         * data-register-to-data-register form is admitted; other sizes,
         * directions, and effective addresses remain unsupported. PRM
         * section 4 OR, pp. 4-150 to 4-151: low-byte OR, N/Z from the byte,
         * V/C clear, X unchanged. User's Manual Rev. 9.1 Table 8-4 (p. 8-4):
         * OR byte op<ea>,Dn is 4(1/0)+; Dn effective-address time is zero.
         */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(4), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        const unsigned source_register = (unsigned)(*opcode & 7u);
        const unsigned destination_register = (unsigned)((*opcode >> 9) & 7u);
        const uint8_t result =
            (uint8_t)cpu->data_registers[destination_register] |
            (uint8_t)cpu->data_registers[source_register];
        cpu->data_registers[destination_register] =
            (cpu->data_registers[destination_register] & UINT32_C(0xffffff00)) |
            (uint32_t)result;
        set_move_byte_flags(cpu, result);
        *cycles = UINT64_C(4);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0x8080)) {
        /* OR.L Dm,Dn (plan 05-20, guest-observed). Byte and word sizes, the
         * Dn-to-<ea> direction, memory and immediate sources and DIVU/SBCD
         * stay unsupported. PRM section 4 OR, pp. 4-150 to 4-151 (opmode 010:
         * source OR Dn -> Dn; N/Z from the long result, V/C cleared, X
         * unchanged). User's Manual Rev. 9.1 Table 8-4 (p. 8-4): OR long
         * <ea>,Dn 6(1/0)+**, base raised to 8 for register direct. */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(8), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        const unsigned destination_register = (unsigned)((*opcode >> 9) & 7u);
        const uint32_t result = cpu->data_registers[destination_register] |
                                cpu->data_registers[*opcode & 7u];
        cpu->data_registers[destination_register] = result;
        set_move_flags(cpu, result);
        *cycles = UINT64_C(8);
    } else if ((*opcode & UINT16_C(0xfff8)) == UINT16_C(0x0c10)) {
        /* CMPI.B #<data>,(An) (guest-observed in the current bounded run).
         * Byte memory is read-only and permits an odd address; An and memory
         * remain unchanged. PRM §4 CMPI pp. 4-79 to 4-80 defines destination
         * minus immediate N/Z/V/C with X preserved. UM Rev. 9.1 Table 8-5
         * (p. 8-5) gives 8(2/0)+; Table 8-1 (p. 8-2) adds 4(1/0) for
         * (An), totaling 12 clocks and three ordered reads. Other sizes and
         * addressing modes remain unsupported.
         */
        uint16_t immediate_extension = 0u;
        status = fetch_word(cpu, &cursor, &immediate_extension);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const unsigned base_register = (unsigned)(*opcode & 7u);
        const uint32_t address = cpu->address_registers[base_register];
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(12), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint8_t destination = 0u;
        status = read_byte(cpu, address, &destination);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint8_t source = (uint8_t)immediate_extension;
        const uint8_t difference = (uint8_t)(destination - source);
        uint16_t flags = (uint16_t)(cpu->sr &
            (uint16_t)~(SR_N | SR_Z | SR_V | SR_C));
        if (difference == 0u) flags = (uint16_t)(flags | SR_Z);
        if ((difference & UINT8_C(0x80)) != 0u)
            flags = (uint16_t)(flags | SR_N);
        if (((destination ^ source) & (destination ^ difference) &
             UINT8_C(0x80)) != 0u)
            flags = (uint16_t)(flags | SR_V);
        if (destination < source) flags = (uint16_t)(flags | SR_C);
        cpu->sr = flags;
        *cycles = UINT64_C(12);
    } else if ((*opcode & UINT16_C(0xfff8)) == UINT16_C(0x0c28)) {
        /* CMPI.B #<data>,(d16,An) (guest-observed, plan 05-02). The immediate
         * word precedes the signed displacement word. Byte reads are legal at
         * odd addresses; memory and An are unchanged. PRM §4 CMPI, pp. 4-79
         * to 4-80, defines operand-minus-immediate N/Z/V/C and preserved X.
         * UM Rev. 9.1 Table 8-5 p. 8-5 gives 8(2/0)+; Table 8-1 p. 8-2 adds
         * 8(2/0) for byte (d16,An), totaling 16(4/0). */
        uint16_t immediate_extension = 0u;
        uint16_t displacement_extension = 0u;
        status = fetch_word(cpu, &cursor, &immediate_extension);
        if (status == OWNED_CPU_OK)
            status = fetch_word(cpu, &cursor, &displacement_extension);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const unsigned base_register = (unsigned)(*opcode & 7u);
        const uint32_t displacement =
            sign_extend_word(displacement_extension);
        const uint32_t address = cpu->address_registers[base_register] + displacement;
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(16), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint8_t destination = 0u;
        status = read_byte(cpu, address, &destination);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint8_t source = (uint8_t)immediate_extension;
        const uint8_t difference = (uint8_t)(destination - source);
        uint16_t flags = (uint16_t)(cpu->sr &
            (uint16_t)~(SR_N | SR_Z | SR_V | SR_C));
        if (difference == 0u) flags = (uint16_t)(flags | SR_Z);
        if ((difference & UINT8_C(0x80)) != 0u)
            flags = (uint16_t)(flags | SR_N);
        if (((destination ^ source) & (destination ^ difference) &
             UINT8_C(0x80)) != 0u)
            flags = (uint16_t)(flags | SR_V);
        if (destination < source) flags = (uint16_t)(flags | SR_C);
        cpu->sr = flags;
        *cycles = UINT64_C(16);
    } else if ((*opcode & UINT16_C(0xfff8)) == UINT16_C(0x0ca8)) {
        /* CMPI.L #<data>,(d16,An) (guest-observed continuation). Only this
         * long displacement-memory form is admitted; other long sizes and
         * effective addresses remain unsupported. PRM §4 CMPI, pp. 4-79 to
         * 4-80 defines destination minus immediate, N/Z/V/C updates, X
         * preservation and no destination write. UM Rev. 9.1 Table 8-5
         * (p. 8-5) gives CMPI long memory 12(3/0)+; Table 8-1 (p. 8-2) adds
         * 12(3/0) for a long (d16,An) operand, totaling 24(6/0). */
        uint16_t immediate_high = 0u;
        uint16_t immediate_low = 0u;
        uint16_t displacement_extension = 0u;
        status = fetch_word(cpu, &cursor, &immediate_high);
        if (status == OWNED_CPU_OK)
            status = fetch_word(cpu, &cursor, &immediate_low);
        if (status == OWNED_CPU_OK)
            status = fetch_word(cpu, &cursor, &displacement_extension);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const unsigned base_register = (unsigned)(*opcode & 7u);
        const uint32_t address = cpu->address_registers[base_register] +
                                 sign_extend_word(displacement_extension);
        if ((address & UINT32_C(1)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             address, 0, 1);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(24), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint16_t destination_high = 0u;
        uint16_t destination_low = 0u;
        status = read_word(cpu, address, &destination_high);
        if (status == OWNED_CPU_OK)
            status = read_word(cpu, address + UINT32_C(2), &destination_low);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint32_t source = ((uint32_t)immediate_high << 16) |
                                (uint32_t)immediate_low;
        const uint32_t destination = ((uint32_t)destination_high << 16) |
                                    (uint32_t)destination_low;
        const uint32_t difference = destination - source;
        uint16_t flags = (uint16_t)(cpu->sr &
            (uint16_t)~(SR_N | SR_Z | SR_V | SR_C));
        if (difference == 0u) flags = (uint16_t)(flags | SR_Z);
        if ((difference & UINT32_C(0x80000000)) != 0u)
            flags = (uint16_t)(flags | SR_N);
        if (((destination ^ source) & (destination ^ difference) &
             UINT32_C(0x80000000)) != 0u)
            flags = (uint16_t)(flags | SR_V);
        if (destination < source) flags = (uint16_t)(flags | SR_C);
        cpu->sr = flags;
        *cycles = UINT64_C(24);
    } else if ((*opcode & UINT16_C(0xfff8)) == UINT16_C(0x0c30)) {
        /* CMPI.B #<data>,(d8,An,Xn) (guest demanded, plan 05-02). The
         * immediate extension precedes the MC68000 brief-index extension;
         * scaled and full extensions remain unsupported. PRM section 4 CMPI
         * pp. 4-79 to 4-80 defines operand-minus-immediate flags (X unchanged,
         * memory unchanged). UM Rev. 9.1 Table 8-5 p. 8-5 gives byte CMPI to
         * memory 8(2/0)+ and Table 8-1 p. 8-2 adds 10(2/0) for indexed byte
         * EA: 18 clocks. The byte operand may be at an odd address. */
        uint16_t immediate_extension = 0u;
        uint16_t index_extension = 0u;
        status = fetch_word(cpu, &cursor, &immediate_extension);
        if (status == OWNED_CPU_OK)
            status = fetch_word(cpu, &cursor, &index_extension);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        if ((index_extension & UINT16_C(0x0700)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return OWNED_CPU_UNSUPPORTED_OPCODE;
        }
        const unsigned base_register = (unsigned)(*opcode & 7u);
        const unsigned index_register = (unsigned)((index_extension >> 12) & 7u);
        const uint32_t index_full = (index_extension & UINT16_C(0x8000)) != 0u
            ? cpu->address_registers[index_register]
            : cpu->data_registers[index_register];
        const uint32_t index = (index_extension & UINT16_C(0x0800)) != 0u
            ? index_full
            : sign_extend_word(index_full);
        const uint32_t address = cpu->address_registers[base_register] +
            sign_extend_byte(index_extension) + index;
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(18), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint8_t destination = 0u;
        status = read_byte(cpu, address, &destination);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint8_t source = (uint8_t)immediate_extension;
        const uint8_t difference = (uint8_t)(destination - source);
        uint16_t flags = (uint16_t)(cpu->sr &
            (uint16_t)~(SR_N | SR_Z | SR_V | SR_C));
        if (difference == 0u) flags = (uint16_t)(flags | SR_Z);
        if ((difference & UINT8_C(0x80)) != 0u)
            flags = (uint16_t)(flags | SR_N);
        if (((destination ^ source) & (destination ^ difference) &
             UINT8_C(0x80)) != 0u)
            flags = (uint16_t)(flags | SR_V);
        if (destination < source) flags = (uint16_t)(flags | SR_C);
        cpu->sr = flags;
        *cycles = UINT64_C(18);
    } else if ((*opcode & UINT16_C(0xfff8)) == UINT16_C(0x0c58)) {
        /* CMPI.W #<data>,(An)+ (guest demanded by bounded continuation).
         * The immediate word is fetched before the word operand. MC68000
         * postincrement occurs only after a successful aligned read; the
         * compare leaves memory unchanged and updates N/Z/V/C, preserving X.
         * PRM §2.2.4 and §4 CMPI pp. 2-6, 4-79 to 4-80. UM Rev. 9.1 Table
         * 8-5 p. 8-5 gives CMPI.W to memory 8(2/0)+ and Table 8-1 p. 8-2
         * gives word (An)+ EA 4(1/0): 12 clocks, opcode/immediate/operand
         * word reads, no writes. */
        uint16_t source = 0u;
        status = fetch_word(cpu, &cursor, &source);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const unsigned address_register = (unsigned)(*opcode & 7u);
        const uint32_t address = cpu->address_registers[address_register];
        if ((address & UINT32_C(1)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             address, 0, 1);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(12), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint16_t destination = 0u;
        status = read_word(cpu, address, &destination);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint16_t difference = (uint16_t)(destination - source);
        uint16_t flags = (uint16_t)(cpu->sr &
            (uint16_t)~(SR_N | SR_Z | SR_V | SR_C));
        if (difference == 0u) flags = (uint16_t)(flags | SR_Z);
        if ((difference & UINT16_C(0x8000)) != 0u)
            flags = (uint16_t)(flags | SR_N);
        if (((destination ^ source) & (destination ^ difference) &
             UINT16_C(0x8000)) != 0u)
            flags = (uint16_t)(flags | SR_V);
        if (destination < source) flags = (uint16_t)(flags | SR_C);
        cpu->sr = flags;
        write_address_register(cpu, address_register, address + UINT32_C(2));
        *cycles = UINT64_C(12);
    } else if ((*opcode & UINT16_C(0xfff8)) == UINT16_C(0x0c70)) {
        /* CMPI.W #<data>,(d8,An,Xn) (guest demanded, plan 05-02). The
         * immediate extension precedes the MC68000 brief-index extension;
         * full-format and scaled extensions stay unsupported. PRM §4 CMPI
         * pp. 4-79 to 4-80 defines operand-minus-immediate flags (X unchanged,
         * memory unchanged). UM Rev. 9.1 Table 8-5 p. 8-5 gives 8(2/0)+ and
         * Table 8-1 p. 8-2 adds 10(2/0) for indexed word EA: 18 clocks. */
        uint16_t source = 0u;
        uint16_t index_extension = 0u;
        status = fetch_word(cpu, &cursor, &source);
        if (status == OWNED_CPU_OK)
            status = fetch_word(cpu, &cursor, &index_extension);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        if ((index_extension & UINT16_C(0x0700)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return OWNED_CPU_UNSUPPORTED_OPCODE;
        }
        const unsigned base_register = (unsigned)(*opcode & 7u);
        const unsigned index_register =
            (unsigned)((index_extension >> 12) & 7u);
        const uint32_t index_full =
            (index_extension & UINT16_C(0x8000)) != 0u
                ? cpu->address_registers[index_register]
                : cpu->data_registers[index_register];
        const uint32_t index =
            (index_extension & UINT16_C(0x0800)) != 0u
                ? index_full
                : sign_extend_word(index_full);
        const uint32_t address = cpu->address_registers[base_register] +
            sign_extend_byte(index_extension) + index;
        if ((address & UINT32_C(1)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             address, 0, 1);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(18), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint16_t destination = 0u;
        status = read_word(cpu, address, &destination);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint16_t difference = (uint16_t)(destination - source);
        uint16_t flags = (uint16_t)(cpu->sr &
            (uint16_t)~(SR_N | SR_Z | SR_V | SR_C));
        if (difference == 0u) flags = (uint16_t)(flags | SR_Z);
        if ((difference & UINT16_C(0x8000)) != 0u)
            flags = (uint16_t)(flags | SR_N);
        if (((destination ^ source) & (destination ^ difference) &
             UINT16_C(0x8000)) != 0u)
            flags = (uint16_t)(flags | SR_V);
        if (destination < source) flags = (uint16_t)(flags | SR_C);
        cpu->sr = flags;
        *cycles = UINT64_C(18);
    } else if ((*opcode & UINT16_C(0xfff8)) == UINT16_C(0x0c40)) {
        /* CMPI.W #<data>,Dn (guest demanded, plan 05-02). Long size and
         * memory destinations remain unsupported. PRM §4 CMPI pp. 4-79 to
         * 4-80 specifies low-word Dn minus immediate data, N/Z/V/C updates,
         * X unchanged and Dn not written. UM Rev. 9.1 Table 8-5 p. 8-5 gives
         * 8(2/0): opcode plus immediate extension, with no operand bus access. */
        uint16_t source = 0u;
        status = fetch_word(cpu, &cursor, &source);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(8), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        const unsigned destination_register = (unsigned)(*opcode & 7u);
        const uint16_t destination =
            (uint16_t)cpu->data_registers[destination_register];
        const uint16_t difference = (uint16_t)(destination - source);
        uint16_t flags = (uint16_t)(cpu->sr &
            (uint16_t)~(SR_N | SR_Z | SR_V | SR_C));
        if (difference == 0u) flags = (uint16_t)(flags | SR_Z);
        if ((difference & UINT16_C(0x8000)) != 0u)
            flags = (uint16_t)(flags | SR_N);
        if (((destination ^ source) & (destination ^ difference) &
             UINT16_C(0x8000)) != 0u) flags = (uint16_t)(flags | SR_V);
        if (destination < source) flags = (uint16_t)(flags | SR_C);
        cpu->sr = flags;
        *cycles = UINT64_C(8);
    } else if ((*opcode & UINT16_C(0xfff8)) == UINT16_C(0x0c80)) {
        /* CMPI.L #<data>,Dn (guest-observed). PRM §4 CMPI, pp. 4-79 to
         * 4-80, defines destination minus immediate, N/Z/V/C from the long
         * result, X unchanged, and no destination write. MC68000 UM Rev. 9.1
         * Chapter 8 Table 8-5 p. 8-5 gives 14(3/0): opcode and two immediate
         * word reads. */
        uint16_t immediate_high = 0u;
        uint16_t immediate_low = 0u;
        status = fetch_word(cpu, &cursor, &immediate_high);
        if (status == OWNED_CPU_OK)
            status = fetch_word(cpu, &cursor, &immediate_low);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(14), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        const unsigned destination_register = (unsigned)(*opcode & 7u);
        const uint32_t source = ((uint32_t)immediate_high << 16) |
                                (uint32_t)immediate_low;
        const uint32_t destination =
            cpu->data_registers[destination_register];
        const uint32_t difference = destination - source;
        uint16_t flags = (uint16_t)(cpu->sr &
            (uint16_t)~(SR_N | SR_Z | SR_V | SR_C));
        if (difference == 0u) flags = (uint16_t)(flags | SR_Z);
        if ((difference & UINT32_C(0x80000000)) != 0u)
            flags = (uint16_t)(flags | SR_N);
        if (((destination ^ source) & (destination ^ difference) &
             UINT32_C(0x80000000)) != 0u)
            flags = (uint16_t)(flags | SR_V);
        if (destination < source) flags = (uint16_t)(flags | SR_C);
        cpu->sr = flags;
        *cycles = UINT64_C(14);
    } else if ((*opcode & UINT16_C(0xfff8)) == UINT16_C(0x0c00)) {
        /* CMPI.B #<data>,Dn (guest demanded, plan 05-11). Word and long sizes
         * and every memory destination stay unsupported. The immediate byte is
         * the low byte of the extension word. Operation and condition codes:
         * PRM section 4 CMPI, pp. 4-79 to 4-80 (Dn byte minus data; X
         * unchanged; Dn not written). Timing: User's Manual Rev. 9.1 Table
         * 8-5 (printed p. 8-5) CMPI byte to Dn: 8(2/0). */
        uint16_t extension = 0u;
        status = fetch_word(cpu, &cursor, &extension);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(8), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        const uint8_t source = (uint8_t)extension;
        const uint8_t destination = (uint8_t)cpu->data_registers[*opcode & 7u];
        const uint8_t difference = (uint8_t)(destination - source);
        uint16_t flags = (uint16_t)(cpu->sr & (uint16_t)~(SR_N | SR_Z | SR_V | SR_C));
        if (difference == 0u) flags = (uint16_t)(flags | SR_Z);
        if ((difference & UINT8_C(0x80)) != 0u) flags = (uint16_t)(flags | SR_N);
        if (((destination ^ source) & (destination ^ difference) & UINT8_C(0x80)) != 0u)
            flags = (uint16_t)(flags | SR_V);
        if (destination < source) flags = (uint16_t)(flags | SR_C);
        cpu->sr = flags;
        *cycles = UINT64_C(8);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0xe008)) {
        /* LSR.B #<1..8>,Dn (guest demanded, plan 05-22). Word and long sizes,
         * shifts/rotates not separately implemented, register counts and the
         * memory form stay unsupported. Operation and condition codes: PRM section 4
         * LSL/LSR, pp. 4-113 to 4-115 (zero fill; X and C receive the last
         * bit shifted out; N/Z from the byte; V cleared; Dn[31:8] preserved).
         * Timing: User's Manual Rev. 9.1 Table 8-7 (printed p. 8-6), byte/word
         * register 6+2n(1/0). */
        unsigned count = (unsigned)((*opcode >> 9) & 7u);
        if (count == 0u) count = 8u;
        const uint64_t shift_cycles = UINT64_C(6) + (uint64_t)(2u * count);
        status = preflight_event(cpu, STEP_INSTRUCTION, shift_cycles, 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        const unsigned reg = (unsigned)(*opcode & 7u);
        const uint8_t operand = (uint8_t)cpu->data_registers[reg];
        const uint8_t result = (uint8_t)((uint32_t)operand >> count);
        const unsigned last_out = (unsigned)((operand >> (count - 1u)) & 1u);
        uint16_t flags = (uint16_t)(cpu->sr & (uint16_t)~SR_ARITHMETIC_FLAGS);
        if (last_out != 0u) flags = (uint16_t)(flags | SR_C | SR_X);
        if (result == 0u) flags = (uint16_t)(flags | SR_Z);
        cpu->data_registers[reg] =
            (cpu->data_registers[reg] & UINT32_C(0xffffff00)) | (uint32_t)result;
        cpu->sr = flags;
        *cycles = shift_cycles;
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0xe108)) {
        /* LSL.B #<1..8>,Dn (guest demanded, plan 05-02 task 2). LSL.L,
         * arithmetic/rotate shifts, register counts and memory forms remain
         * unsupported. PRM section 4 LSL, pp. 4-113 to 4-115: zero fill; X
         * and C receive the last shifted bit; N/Z from the byte; V cleared;
         * Dn[31:8] preserved; count field 0 means eight. User's Manual Rev.
         * 9.1 Table 8-7 (printed p. 8-6): byte/word register shifts 6+2n(1/0). */
        unsigned count = (unsigned)((*opcode >> 9) & 7u);
        if (count == 0u) count = 8u;
        const uint64_t shift_cycles = UINT64_C(6) + (uint64_t)(2u * count);
        status = preflight_event(cpu, STEP_INSTRUCTION, shift_cycles, 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        const unsigned reg = (unsigned)(*opcode & 7u);
        const uint8_t operand = (uint8_t)cpu->data_registers[reg];
        const uint8_t result = (uint8_t)((uint32_t)operand << count);
        const unsigned last_out = (unsigned)((operand >> (8u - count)) & 1u);
        uint16_t flags = (uint16_t)(cpu->sr & (uint16_t)~SR_ARITHMETIC_FLAGS);
        if (last_out != 0u) flags = (uint16_t)(flags | SR_C | SR_X);
        if (result == 0u) flags = (uint16_t)(flags | SR_Z);
        if ((result & UINT8_C(0x80)) != 0u) flags = (uint16_t)(flags | SR_N);
        cpu->data_registers[reg] =
            (cpu->data_registers[reg] & UINT32_C(0xffffff00)) | (uint32_t)result;
        cpu->sr = flags;
        *cycles = shift_cycles;
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0xe048)) {
        /* LSR.W #<1..8>,Dn (guest demanded). Byte and long sizes, other
         * shifts/rotates, register counts and memory forms remain unsupported.
         * PRM section 4 LSL/LSR, pp. 4-113 to 4-115: zero fill; X and C get
         * the last shifted bit; N/Z reflect the word; V clears; Dn[31:16] is
         * preserved; count field zero means eight. User's Manual Rev. 9.1
         * Table 8-7 (printed p. 8-6): register byte/word timing 6+2n(1/0). */
        unsigned count = (unsigned)((*opcode >> 9) & 7u);
        if (count == 0u) count = 8u;
        const uint64_t shift_cycles = UINT64_C(6) + (uint64_t)(2u * count);
        status = preflight_event(cpu, STEP_INSTRUCTION, shift_cycles, 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        const unsigned reg = (unsigned)(*opcode & 7u);
        const uint16_t operand = (uint16_t)cpu->data_registers[reg];
        const uint16_t result = (uint16_t)((uint32_t)operand >> count);
        const unsigned last_out =
            (unsigned)((operand >> (count - 1u)) & UINT16_C(1));
        uint16_t flags = (uint16_t)(cpu->sr & (uint16_t)~SR_ARITHMETIC_FLAGS);
        if (last_out != 0u) flags = (uint16_t)(flags | SR_C | SR_X);
        if (result == 0u) flags = (uint16_t)(flags | SR_Z);
        cpu->data_registers[reg] =
            (cpu->data_registers[reg] & UINT32_C(0xffff0000)) | (uint32_t)result;
        cpu->sr = flags;
        *cycles = shift_cycles;
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0xe148)) {
        /* LSL.W #<1..8>,Dn (guest demanded, plan 05-11). Byte and long sizes,
         * LSR, the arithmetic and rotate shifts, register counts and the
         * memory form stay unsupported. Operation and condition codes: PRM
         * section 4 LSL, pp. 4-113 to 4-115 (zero fill; X and C receive the
         * last bit shifted out; N/Z from the word; V cleared). Timing: User's
         * Manual Rev. 9.1 Table 8-7 (printed p. 8-6), byte/word register
         * 6+2n(1/0). */
        unsigned count = (unsigned)((*opcode >> 9) & 7u);
        if (count == 0u) count = 8u;
        const uint64_t shift_cycles = UINT64_C(6) + (uint64_t)(2u * count);
        status = preflight_event(cpu, STEP_INSTRUCTION, shift_cycles, 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        const unsigned reg = (unsigned)(*opcode & 7u);
        const uint16_t operand = (uint16_t)cpu->data_registers[reg];
        const uint16_t result = (uint16_t)((uint32_t)operand << count);
        const unsigned last_out = (unsigned)((operand >> (16u - count)) & 1u);
        uint16_t flags = (uint16_t)(cpu->sr & (uint16_t)~SR_ARITHMETIC_FLAGS);
        if (last_out != 0u) flags = (uint16_t)(flags | SR_C | SR_X);
        if (result == 0u) flags = (uint16_t)(flags | SR_Z);
        if ((result & UINT16_C(0x8000)) != 0u) flags = (uint16_t)(flags | SR_N);
        cpu->data_registers[reg] =
            (cpu->data_registers[reg] & UINT32_C(0xffff0000)) | (uint32_t)result;
        cpu->sr = flags;
        *cycles = shift_cycles;
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0xe198)) {
        /* ROL.L #<1..8>,Dn (guest-observed). Rotate within all 32 bits
         * without X: N/Z follow the result, V clears, C receives the last
         * bit rotated out, and X is unchanged. PRM ROL/ROR pp. 4-161 to
         * 4-162 defines count-field zero as eight and these flags; UM Rev.
         * 9.1 Table 8-7 (printed p. 8-6) gives long register timing 8+2n. */
        unsigned count = (unsigned)((*opcode >> 9) & 7u);
        if (count == 0u) count = 8u;
        const uint64_t rotate_cycles = UINT64_C(8) + (uint64_t)(2u * count);
        status = preflight_event(cpu, STEP_INSTRUCTION, rotate_cycles, 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        const unsigned reg = (unsigned)(*opcode & 7u);
        const uint32_t operand = cpu->data_registers[reg];
        const uint32_t result = (operand << count) |
                                (operand >> (32u - count));
        const unsigned last_out =
            (unsigned)((operand >> (32u - count)) & UINT32_C(1));
        uint16_t flags = (uint16_t)(cpu->sr &
            (uint16_t)~(SR_N | SR_Z | SR_V | SR_C));
        if ((result & UINT32_C(0x80000000)) != 0u)
            flags = (uint16_t)(flags | SR_N);
        if (result == 0u) flags = (uint16_t)(flags | SR_Z);
        if (last_out != 0u) flags = (uint16_t)(flags | SR_C);
        cpu->data_registers[reg] = result;
        cpu->sr = flags;
        *cycles = rotate_cycles;
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0xe058)) {
        /* ROR.W #<1..8>,Dn (guest demanded). The low word rotates right
         * without including X; N/Z reflect the result, V clears, C receives
         * the last bit rotated out, and X is unchanged. The upper word is
         * preserved. PRM ROL/ROR, pp. 4-160 to 4-161 defines the operation,
         * count-field zero as eight, and condition codes. User's Manual Rev.
         * 9.1 Table 8-7 (printed p. 8-6) gives register byte/word timing
         * 6+2n(1/0). Byte/long, other rotations/shifts, register counts and
         * memory forms remain unsupported. */
        unsigned count = (unsigned)((*opcode >> 9) & 7u);
        if (count == 0u) count = 8u;
        const uint64_t rotate_cycles = UINT64_C(6) + (uint64_t)(2u * count);
        status = preflight_event(cpu, STEP_INSTRUCTION, rotate_cycles, 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        const unsigned reg = (unsigned)(*opcode & 7u);
        const uint16_t operand = (uint16_t)cpu->data_registers[reg];
        const uint16_t result = (uint16_t)(
            ((uint32_t)operand >> count) |
            ((uint32_t)operand << (16u - count)));
        const unsigned last_out =
            (unsigned)((operand >> (count - 1u)) & UINT16_C(1));
        uint16_t flags = (uint16_t)(cpu->sr &
            (uint16_t)~(SR_N | SR_Z | SR_V | SR_C));
        if ((result & UINT16_C(0x8000)) != 0u) flags = (uint16_t)(flags | SR_N);
        if (result == 0u) flags = (uint16_t)(flags | SR_Z);
        if (last_out != 0u) flags = (uint16_t)(flags | SR_C);
        cpu->data_registers[reg] =
            (cpu->data_registers[reg] & UINT32_C(0xffff0000)) | (uint32_t)result;
        cpu->sr = flags;
        *cycles = rotate_cycles;
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0x1030)) {
        /* MOVE.B (d8,An,Xn),Dn (guest-observed, plan 05-02). Admit only the
         * MC68000 brief extension, whose bits 10-8 are zero. The address is
         * An + signed d8 + a signed word or full long D/A index (PRM §2.2.7
         * p. 2-9); byte loads allow odd effective addresses. MOVE updates
         * only Dn's low byte, sets N/Z from the byte, clears V/C and
         * preserves X (PRM §4 MOVE pp. 4-116 to 4-118). UM Rev. 9.1 Table
         * 8-2 (printed p. 8-2) gives indexed source to Dn 14(3/0).
         */
        uint16_t extension = 0u;
        status = fetch_word(cpu, &cursor, &extension);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        if ((extension & UINT16_C(0x0700)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return OWNED_CPU_UNSUPPORTED_OPCODE;
        }
        const unsigned index_register = (unsigned)((extension >> 12) & 7u);
        const unsigned base_register = (unsigned)(*opcode & 7u);
        const unsigned destination_register = (unsigned)((*opcode >> 9) & 7u);
        const uint32_t index_full = (extension & UINT16_C(0x8000)) != 0u
            ? cpu->address_registers[index_register]
            : cpu->data_registers[index_register];
        const uint32_t index = (extension & UINT16_C(0x0800)) != 0u
            ? index_full
            : sign_extend_word(index_full);
        const uint32_t address = cpu->address_registers[base_register] +
            sign_extend_byte(extension) + index;
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(14), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint8_t value = 0u;
        status = read_byte(cpu, address, &value);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        cpu->data_registers[destination_register] =
            (cpu->data_registers[destination_register] & UINT32_C(0xffffff00)) |
            (uint32_t)value;
        set_move_byte_flags(cpu, value);
        *cycles = UINT64_C(14);
    } else if ((*opcode & UINT16_C(0xf1ff)) == UINT16_C(0x103b)) {
        /* MOVE.B (d8,PC,Xn),Dn (05-27 rerun 39). PRM §2.2.12 p. 2-14:
         * PC is the extension-word address; the brief displacement and word
         * index are sign extended. PRM MOVE pp. 4-116 to 4-118 sets N/Z from
         * the byte, clears V/C, and preserves X. UM Rev. 9.1 Table 8-2
         * (printed p. 8-2): (d8,PC,Xn) source to Dn is 14(3/0). */
        const uint32_t extension_address = cursor;
        uint16_t extension = 0u;
        status = fetch_word(cpu, &cursor, &extension);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        if ((extension & UINT16_C(0x0700)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return OWNED_CPU_UNSUPPORTED_OPCODE;
        }
        const unsigned index_register = (unsigned)((extension >> 12) & 7u);
        const uint32_t index_full = (extension & UINT16_C(0x8000)) != 0u
            ? cpu->address_registers[index_register]
            : cpu->data_registers[index_register];
        const uint32_t index = (extension & UINT16_C(0x0800)) != 0u
            ? index_full
            : sign_extend_word(index_full);
        const uint32_t address = extension_address +
                                 sign_extend_byte(extension) + index;
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(14), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint8_t value = 0u;
        status = read_byte(cpu, address, &value);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const unsigned data_register = (unsigned)((*opcode >> 9) & 7u);
        cpu->data_registers[data_register] =
            (cpu->data_registers[data_register] & UINT32_C(0xffffff00)) | (uint32_t)value;
        uint16_t flags = (uint16_t)(cpu->sr & (uint16_t)~(SR_N | SR_Z | SR_V | SR_C));
        if (value == 0u) flags = (uint16_t)(flags | SR_Z);
        if ((value & UINT8_C(0x80)) != 0u) flags = (uint16_t)(flags | SR_N);
        cpu->sr = flags;
        *cycles = UINT64_C(14);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0x2068)) {
        /* MOVEA.L (d16,An),An (guest demanded, plan 05-02). The PRM §2.2.5
         * address displacement is signed and added to the old base value;
         * MOVEA §4 loads the full longword without changing condition codes.
         * UM Rev. 9.1 Table 8-3 p. 8-3 gives 16(4/0). */
        uint16_t encoded_displacement = 0u;
        status = fetch_word(cpu, &cursor, &encoded_displacement);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const unsigned source_register = (unsigned)(*opcode & 7u);
        const unsigned destination_register = (unsigned)((*opcode >> 9) & 7u);
        const uint32_t address = cpu->address_registers[source_register] +
            sign_extend_word(encoded_displacement);
        if ((address & UINT32_C(1)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             address, 0, 1);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(16), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint16_t high = 0u;
        uint16_t low = 0u;
        status = read_word(cpu, address, &high);
        if (status == OWNED_CPU_OK)
            status = read_word(cpu, address + UINT32_C(2), &low);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        write_address_register(cpu, destination_register,
                               ((uint32_t)high << 16) | (uint32_t)low);
        *cycles = UINT64_C(16);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0x2050)) {
        /* MOVEA.L (An),An (guest demanded, plan 05-02). PRM §4 MOVEA,
         * pp. 4-119 to 4-120 loads the full longword without changing flags.
         * UM Rev. 9.1 Table 8-3 p. 8-3 gives (An) long source to An 12(3/0).
         * Compute the source before writing An so source/destination aliasing
         * reads the old address register. */
        const unsigned source_register = (unsigned)(*opcode & 7u);
        const uint32_t address = cpu->address_registers[source_register];
        if ((address & UINT32_C(1)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             address, 0, 1);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(12), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint16_t value_high = 0u;
        uint16_t value_low = 0u;
        status = read_word(cpu, address, &value_high);
        if (status == OWNED_CPU_OK)
            status = read_word(cpu, address + UINT32_C(2), &value_low);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        write_address_register(cpu, (unsigned)((*opcode >> 9) & 7u),
                               ((uint32_t)value_high << 16) | (uint32_t)value_low);
        *cycles = UINT64_C(12);
    } else if ((*opcode & UINT16_C(0xf1ff)) == UINT16_C(0x2078)) {
        /* MOVEA.L (xxx).W,An (guest demanded). Only the absolute-short source
         * is admitted here; the longword address is sign-extended, odd source
         * addresses take the MC68000 address-error path, and flags are intact.
         * PRM §2.2.10 absolute short and §4 MOVEA, pp. 4-119–4-120; UM Rev. 9.1
         * Table 8-3 (printed p. 8-3) supplies the MOVE.L absolute-short timing. */
        uint16_t extension = 0u;
        status = fetch_word(cpu, &cursor, &extension);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint32_t address = sign_extend_word(extension);
        if ((address & 1u) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             address, 0, 1);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(16), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint16_t value_high = 0u;
        uint16_t value_low = 0u;
        status = read_word(cpu, address, &value_high);
        if (status == OWNED_CPU_OK)
            status = read_word(cpu, address + UINT32_C(2), &value_low);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        write_address_register(cpu, (*opcode >> 9) & 7u,
                               ((uint32_t)value_high << 16) | (uint32_t)value_low);
        *cycles = UINT64_C(16);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0x2070)) {
        /* MOVEA.L (d8,An,Xn),An (guest demanded, plan 05-02). The PRM
         * §2.2.7 EA is An + sign-extended d8 + the sized, sign-extended
         * index. Only the MC68000 brief extension is admitted; bits 10-8
         * reject scale/full-format variants. MOVEA loads the full longword
         * and leaves flags unchanged (PRM §4 MOVEA, pp. 4-119 to 4-120).
         * UM Rev. 9.1 Table 8-3 p. 8-3 gives indexed-long source to An
         * 18(4/0). */
        uint16_t extension = 0u;
        status = fetch_word(cpu, &cursor, &extension);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        if ((extension & UINT16_C(0x0700)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return OWNED_CPU_UNSUPPORTED_OPCODE;
        }
        const unsigned index_register = (unsigned)((extension >> 12) & 7u);
        const unsigned base_register = (unsigned)(*opcode & 7u);
        const uint32_t index_full = (extension & UINT16_C(0x8000)) != 0u
            ? cpu->address_registers[index_register]
            : cpu->data_registers[index_register];
        const uint32_t index = (extension & UINT16_C(0x0800)) != 0u
            ? index_full
            : sign_extend_word(index_full);
        const uint32_t address = cpu->address_registers[base_register] +
                                 sign_extend_byte(extension) +
                                 index;
        if ((address & UINT32_C(1)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             address, 0, 1);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(18), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint16_t value_high = 0u;
        uint16_t value_low = 0u;
        status = read_word(cpu, address, &value_high);
        if (status == OWNED_CPU_OK)
            status = read_word(cpu, address + UINT32_C(2), &value_low);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        write_address_register(cpu, (*opcode >> 9) & 7u,
                               ((uint32_t)value_high << 16) | (uint32_t)value_low);
        *cycles = UINT64_C(18);
    } else if ((*opcode & UINT16_C(0xf1ff)) == UINT16_C(0x207b)) {
        /* MOVEA.L (d8,PC,Xn),An (guest demanded, plan 05-11). MOVEA.W, other
         * source modes and non-MC68000 extension words stay unsupported.
         * Effective address: PRM section 2.2.12, p. 2-14 (the PC value is the
         * address of the extension word; displacement and index are sign
         * extended). Only the MC68000 brief extension format is admitted:
         * extension bits 10-8 must be zero, so scale and full-format words
         * fail closed. Operation and condition codes: PRM section 4 MOVEA,
         * pp. 4-119 to 4-120 (full longword to An, flags unchanged). Timing:
         * User's Manual Rev. 9.1 Table 8-3 (printed p. 8-3), (d8,PC,Xn)
         * source to An: 18(4/0). */
        const uint32_t extension_address = cursor;
        uint16_t extension = 0u;
        status = fetch_word(cpu, &cursor, &extension);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        if ((extension & UINT16_C(0x0700)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return OWNED_CPU_UNSUPPORTED_OPCODE;
        }
        const unsigned index_register = (unsigned)((extension >> 12) & 7u);
        const uint32_t index_full = (extension & UINT16_C(0x8000)) != 0u
            ? cpu->address_registers[index_register]
            : cpu->data_registers[index_register];
        const uint32_t index = (extension & UINT16_C(0x0800)) != 0u
            ? index_full
            : sign_extend_word(index_full);
        const uint32_t address = extension_address +
                                 sign_extend_byte(extension) + index;
        if ((address & 1u) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION, EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode, address, 0, 1);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(18), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint16_t value_high = 0u;
        uint16_t value_low = 0u;
        status = read_word(cpu, address, &value_high);
        if (status == OWNED_CPU_OK)
            status = read_word(cpu, address + UINT32_C(2), &value_low);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        write_address_register(cpu, (*opcode >> 9) & 7u,
                               ((uint32_t)value_high << 16) | (uint32_t)value_low);
        *cycles = UINT64_C(18);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0x3030)) {
        /* MOVE.W (d8,An,Xn),Dn (guest demanded, plan 05-02). Admit the
         * MC68000 brief extension format only; bits 10-8 must be zero. PRM
         * §2.2.7 p. 2-9 defines An + signed d8 + signed word/full long index.
         * MOVE sets N/Z from the word, clears V/C, and preserves X (PRM §4,
         * pp. 4-116 to 4-118). UM Rev. 9.1 Table 8-2 p. 8-2 gives indexed
         * source to Dn 14(3/0). */
        uint16_t extension = 0u;
        status = fetch_word(cpu, &cursor, &extension);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        if ((extension & UINT16_C(0x0700)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return OWNED_CPU_UNSUPPORTED_OPCODE;
        }
        const unsigned index_register = (unsigned)((extension >> 12) & 7u);
        const unsigned base_register = (unsigned)(*opcode & 7u);
        const unsigned destination_register = (unsigned)((*opcode >> 9) & 7u);
        const uint32_t index_full = (extension & UINT16_C(0x8000)) != 0u
            ? cpu->address_registers[index_register]
            : cpu->data_registers[index_register];
        const uint32_t index = (extension & UINT16_C(0x0800)) != 0u
            ? index_full
            : sign_extend_word(index_full);
        const uint32_t address = cpu->address_registers[base_register] +
                                 sign_extend_byte(extension) +
                                 index;
        if ((address & UINT32_C(1)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             address, 0, 1);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(14), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint16_t value = 0u;
        status = read_word(cpu, address, &value);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        cpu->data_registers[destination_register] =
            (cpu->data_registers[destination_register] & UINT32_C(0xffff0000)) |
            (uint32_t)value;
        set_move_word_flags(cpu, value);
        *cycles = UINT64_C(14);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0x3018)) {
        /* MOVE.W (An)+,Dn (guest demanded, plan 05-11). Other source modes
         * and other destinations stay unsupported; byte and long sizes are
         * separately admitted. Operation and
         * condition codes: PRM section 4 MOVE, pp. 4-116 to 4-118 (only Dn's
         * low word changes; N/Z from the word, V/C cleared, X unchanged);
         * postincrement by two: PRM section 2.2.4, p. 2-6. Timing: User's
         * Manual Rev. 9.1 Table 8-2 (printed p. 8-2), (An)+ source to Dn
         * destination: 8(2/0). */
        const unsigned source_register = (unsigned)(*opcode & 7u);
        const uint32_t address = cpu->address_registers[source_register];
        if ((address & 1u) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION, EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode, address, 0, 1);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(8), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint16_t value = 0u;
        status = read_word(cpu, address, &value);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        write_address_register(cpu, source_register, address + UINT32_C(2));
        const unsigned destination_register = (unsigned)((*opcode >> 9) & 7u);
        cpu->data_registers[destination_register] =
            (cpu->data_registers[destination_register] & UINT32_C(0xffff0000)) |
            (uint32_t)value;
        set_move_word_flags(cpu, value);
        *cycles = UINT64_C(8);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0x2018)) {
        /* MOVE.L (An)+,Dn (guest-observed, plan 05-02 task 2). Only this
         * source mode and Dn destination are admitted; other source modes
         * stay unsupported. PRM section 2.2.4 p. 2-6 defines four-byte
         * postincrement (including A7); section 4 MOVE, pp. 4-116 to 4-118,
         * copies the full longword, sets N/Z from it, clears V/C, and
         * preserves X. UM Rev. 9.1 Table 8-3 p. 8-3 gives (An)+ source to Dn
         * 12(3/0). */
        const unsigned source_register = (unsigned)(*opcode & 7u);
        const uint32_t address = cpu->address_registers[source_register];
        if ((address & UINT32_C(1)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             address, 0, 1);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(12), 2u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint16_t value_high = 0u;
        uint16_t value_low = 0u;
        status = read_word(cpu, address, &value_high);
        if (status == OWNED_CPU_OK)
            status = read_word(cpu, address + UINT32_C(2), &value_low);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint32_t value = ((uint32_t)value_high << 16) | value_low;
        write_address_register(cpu, source_register, address + UINT32_C(4));
        const unsigned destination_register = (unsigned)((*opcode >> 9) & 7u);
        cpu->data_registers[destination_register] = value;
        set_move_flags(cpu, value);
        *cycles = UINT64_C(12);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0x2058)) {
        const unsigned source_register = (unsigned)(*opcode & 7u);
        const unsigned destination_register = (unsigned)((*opcode >> 9) & 7u);
        const uint32_t source = cpu->address_registers[source_register];
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(12), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint16_t high = 0u;
        uint16_t low = 0u;
        status = read_word(cpu, source, &high);
        if (status == OWNED_CPU_OK)
            status = read_word(cpu, source + UINT32_C(2), &low);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint32_t value = ((uint32_t)high << 16) | (uint32_t)low;
        write_address_register(cpu, source_register, source + UINT32_C(4));
        write_address_register(cpu, destination_register, value);
        /* Motorola M68000 Family PRM §4 MOVEA, pp. 4-119–4-120:
         * full longword to An, condition codes unchanged. User's Manual
         * Table 8-3, p. 8-3: MOVE.L (An)+,An is 12(3/0). */
        *cycles = UINT64_C(12);
    } else if ((*opcode & UINT16_C(0xfff8)) == UINT16_C(0x40e0)) {
        /* MOVE SR,-(An), MC68000 only, guest demanded. Only the predecrement
         * word destination is admitted. The 68000 does not privilege MOVE
         * from SR (the UM marks it privileged only for the 68010); reserved
         * SR bits read as zero. PRM §4 MOVE from SR, pp. 4-125–4-126; UM
         * Rev. 9.1 Table 8-12 (printed p. 8-10) gives 8(1/1)+, and Table 8-1
         * (printed p. 8-2) adds 6(1/0) for predecrement, totaling 14 clocks.
         * The bounded core has one opcode read and one word write; it omits
         * the next-instruction prefetch represented in the manual's read count. */
        const unsigned address_register = (unsigned)(*opcode & 7u);
        const uint32_t destination =
            cpu->address_registers[address_register] - UINT32_C(2);
        if ((destination & UINT32_C(1)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             destination, 0, 0);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(14), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        write_address_register(cpu, address_register, destination);
        status = write_word(cpu, destination,
                            (uint16_t)(cpu->sr & SR_IMPLEMENTED_MASK));
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        *cycles = UINT64_C(14);
    } else if ((*opcode & UINT16_C(0xfff8)) == UINT16_C(0x4840)) {
        const unsigned reg = (unsigned)(*opcode & 7u);
        const uint32_t before = cpu->data_registers[reg];
        const uint32_t result = (before << 16) | (before >> 16);
        /* SWAP Dn exchanges the data-register words. PRM §4 SWAP,
         * pp. 4-185 to 4-186: N/Z from the full 32-bit result, V/C clear,
         * X unchanged. User's Manual Rev. 9.1 Table 8-12, p. 8-10: 4(1/0). */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(4), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        cpu->data_registers[reg] = result;
        set_move_flags(cpu, result);
        *cycles = UINT64_C(4);
    } else if (*opcode == UINT16_C(0x487a)) {
        /* PEA (d16,PC) (05-25). PRM PEA p. 4-159: push the address,
         * preserving flags; PC displacement base is the extension word
         * (p. 2-13). UM Rev. 9.1 Table 8-10 p. 8-8 gives 16(2/2).
         * Other PEA forms remain unsupported. */
        uint16_t encoded_displacement = 0u;
        status = fetch_word(cpu, &cursor, &encoded_displacement);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint32_t destination = cpu->address_registers[7] - UINT32_C(4);
        if ((destination & 1u) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION, EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode, destination, 0, 0);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(16), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint32_t displacement = encoded_displacement;
        if ((displacement & UINT32_C(0x8000)) != 0u)
            displacement |= UINT32_C(0xffff0000);
        status = push_long(cpu, instruction_pc + UINT32_C(2) + displacement);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        *cycles = UINT64_C(16);
    } else if ((*opcode & UINT16_C(0xfff8)) == UINT16_C(0x4e90)) {
        /* JSR (An) (guest demanded, plan 05-11). Pushes the address of the next
         * instruction, then continues at An. Other JSR modes stay unsupported
         * unless added separately. PRM section 4 JSR, p. 4-109; User's Manual
         * Rev. 9.1 Table 8-10 (printed p. 8-8): JSR (An) is 16(2/2). */
        const uint32_t target = cpu->address_registers[*opcode & 7u];
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(16), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        status = push_long(cpu, cursor);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        cursor = target;
        *cycles = UINT64_C(16);
    } else if (*opcode == UINT16_C(0x4eb9)) {
        uint16_t high = 0u;
        uint16_t low = 0u;
        status = fetch_word(cpu, &cursor, &high);
        if (status == OWNED_CPU_OK) status = fetch_word(cpu, &cursor, &low);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        /* JSR absolute-long pushes the return PC after both extension words.
         * Motorola M68000 Family PRM §4 JSR, p. 4-109; User's Manual
         * Table 8-10, p. 8-8: JSR (xxx).L is 20(3/2). */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(20), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        status = push_long(cpu, cursor);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        cursor = ((uint32_t)high << 16) | (uint32_t)low;
        *cycles = UINT64_C(20);
    } else if (*opcode == UINT16_C(0x4eba)) {
        uint16_t encoded_displacement = 0u;
        status = fetch_word(cpu, &cursor, &encoded_displacement);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        uint32_t displacement = (uint32_t)encoded_displacement;
        if ((displacement & UINT32_C(0x8000)) != 0u)
            displacement |= UINT32_C(0xffff0000);
        /* Motorola M68000 PRM §4 JSR, p. 4-109: push the address after the
         * instruction and jump to the control EA. PC-relative displacement
         * uses the extension-word address (PRM §2.2.11, p. 2-13). The 68000
         * User's Manual Table 8-10, p. 8-8 gives JSR (d16,PC) 18 clocks
         * (2 reads, 2 writes). Other JSR addressing modes remain unsupported. */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(18), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        status = push_long(cpu, cursor);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        cursor = (instruction_pc + UINT32_C(2)) + displacement;
        *cycles = UINT64_C(18);
    } else if ((*opcode & UINT16_C(0xfff8)) == UINT16_C(0x48e0)) {
        uint16_t register_mask = 0u;
        status = fetch_word(cpu, &cursor, &register_mask);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        unsigned register_count = 0u;
        for (unsigned bit = 0u; bit < 16u; ++bit)
            if ((register_mask & (uint16_t)(UINT16_C(1) << bit)) != 0u)
                ++register_count;
        const unsigned address_register = (unsigned)(*opcode & 7u);
        const uint32_t initial_value = cpu->address_registers[address_register];
        if (register_count != 0u && ((initial_value - UINT32_C(4)) & 1u) != 0u) {
            /* MC68000 User's Manual Rev. 9.1 §6.3.9.1/6.3.10, Fig. 6-7,
             * Table 8-14 p. 8-11: address error, extended frame, 50 clocks.
             * The manuals do not order the two word writes of a long transfer;
             * record this implementation's first candidate write at An-4. */
            const uint32_t fault_address = initial_value - UINT32_C(4);
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             fault_address, 0, 0);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        /* MOVEM.L <list>,-(An) (plan 05-21, guest-observed). Word size and
         * every other destination mode stay unsupported. M68000 Family PRM
         * MOVEM, pp. 4-127 to 4-130: in predecrement mode mask bit 0 is A7 and
         * bit 15 is D0; registers are stored A7 down to A0 then D7 down to D0,
         * An is decremented by four before each long store and ends at the
         * last address written; the MC68000 stores the initial An if it is in
         * the list; condition codes are unaffected. User's Manual Rev. 9.1
         * Table 8-10 (printed p. 8-8): MOVEM R->M long -(An) is 8+8n(2/2n).
         * The manuals do not order the two word writes of one register; the
         * high word goes to the lower address first, as push_long does. */
        const uint64_t instruction_cycles = UINT64_C(8) +
            (uint64_t)register_count * UINT64_C(8);
        status = preflight_event(cpu, STEP_INSTRUCTION, instruction_cycles,
                                 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint32_t address = initial_value;
        for (unsigned bit = 0u; bit < 16u; ++bit) {
            if ((register_mask & (uint16_t)(UINT16_C(1) << bit)) == 0u) continue;
            const uint32_t value =
                bit < 8u ? (bit == 7u - address_register ? initial_value
                                                         : cpu->address_registers[7u - bit])
                         : cpu->data_registers[15u - bit];
            address -= UINT32_C(4);
            status = write_word(cpu, address, (uint16_t)(value >> 16));
            if (status == OWNED_CPU_OK)
                status = write_word(cpu, address + UINT32_C(2), (uint16_t)value);
            if (status != OWNED_CPU_OK) {
                cpu->fault_pc = instruction_pc;
                cpu->instruction_register = *opcode;
                return status;
            }
        }
        write_address_register(cpu, address_register, address);
        *cycles = instruction_cycles;
    } else if ((*opcode & UINT16_C(0xfff8)) == UINT16_C(0x4cd8)) {
        uint16_t register_mask = 0u;
        status = fetch_word(cpu, &cursor, &register_mask);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        unsigned register_count = 0u;
        for (unsigned bit = 0u; bit < 16u; ++bit)
            if ((register_mask & (uint16_t)(UINT16_C(1) << bit)) != 0u)
                ++register_count;
        const unsigned address_register = (unsigned)(*opcode & 7u);
        const uint32_t initial_value = cpu->address_registers[address_register];
        if (register_count != 0u && (initial_value & 1u) != 0u) {
            /* MC68000 User's Manual Rev. 9.1 §6.3.9.1/6.3.10, Fig. 6-7,
             * Table 8-14 p. 8-11: address error, extended frame, 50 clocks. */
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             initial_value, 0, 1);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        const uint64_t instruction_cycles = UINT64_C(12) +
            (uint64_t)register_count * UINT64_C(8);
        const uint64_t reads = UINT64_C(3) +
            (uint64_t)register_count * UINT64_C(2);
        if (instruction_cycles > UINT32_MAX || reads > UINT32_MAX) return OWNED_CPU_COUNTER_OVERFLOW;
        status = preflight_event(cpu, STEP_INSTRUCTION, instruction_cycles,
                                 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint32_t address = cpu->address_registers[address_register];
        for (unsigned bit = 0u; bit < 16u; ++bit) {
            if ((register_mask & (uint16_t)(UINT16_C(1) << bit)) == 0u) continue;
            uint16_t high = 0u;
            uint16_t low = 0u;
            status = read_word(cpu, address, &high);
            if (status == OWNED_CPU_OK)
                status = read_word(cpu, address + UINT32_C(2), &low);
            if (status != OWNED_CPU_OK) {
                cpu->fault_pc = instruction_pc;
                cpu->instruction_register = *opcode;
                return status;
            }
            const uint32_t value = ((uint32_t)high << 16) | (uint32_t)low;
            if (bit < 8u) {
                cpu->data_registers[bit] = value;
            } else if (bit - 8u != address_register) {
                write_address_register(cpu, bit - 8u, value);
            }
            address += UINT32_C(4);
        }
        /* Motorola M68000 Family PRM §4 MOVEM, pp. 4-128–4-129:
         * (An)+ loads the postincremented final address into An even if An
         * appears in the register mask; condition codes are unaffected. */
        write_address_register(cpu, address_register, address);
        /* MC68000 User's Manual Table 8-10, p. 8-8: long memory-to-register
         * MOVEM (An)+ is 12+8n clocks, (3+2n reads, 0 writes). */
        *cycles = UINT64_C(12) + (uint64_t)register_count * UINT64_C(8);
    } else if ((*opcode & UINT16_C(0xf1ff)) == UINT16_C(0x10bc)) {
        /* MOVE.B #imm,(An) (guest demanded). The low immediate byte comes
         * from the extension word; byte transfers are valid at odd addresses.
         * PRM §4 MOVE, pp. 4-116–4-118 defines N/Z from the byte, V/C clear
         * and X preserved. UM Rev. 9.1 Table 8-2 (printed p. 8-2) gives
         * immediate-to-(An) timing 12(2/1). */
        uint16_t immediate = 0u;
        status = fetch_word(cpu, &cursor, &immediate);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(12), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        const unsigned address_register = (unsigned)((*opcode >> 9) & 7u);
        const uint32_t destination = cpu->address_registers[address_register];
        const uint8_t value = (uint8_t)immediate;
        status = write_byte(cpu, destination, value);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        set_move_byte_flags(cpu, value);
        *cycles = UINT64_C(12);
    } else if ((*opcode & UINT16_C(0xf1ff)) == UINT16_C(0x117c)) {
        /* MOVE.B #imm,(d16,An) (05-25). PRM MOVE pp. 4-116 to 4-118:
         * low immediate byte, signed displacement, move flags preserving X.
         * UM Rev. 9.1 Table 8-2 p. 8-2 gives 16(3/1). */
        uint16_t immediate = 0u;
        uint16_t encoded_displacement = 0u;
        status = fetch_word(cpu, &cursor, &immediate);
        if (status == OWNED_CPU_OK) status = fetch_word(cpu, &cursor, &encoded_displacement);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(16), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint32_t displacement = encoded_displacement;
        if ((displacement & UINT32_C(0x8000)) != 0u)
            displacement |= UINT32_C(0xffff0000);
        const uint32_t destination = cpu->address_registers[(*opcode >> 9) & 7u] + displacement;
        const uint8_t value = (uint8_t)immediate;
        status = write_byte(cpu, destination, value);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        set_move_byte_flags(cpu, value);
        *cycles = UINT64_C(16);
    } else if (*opcode == UINT16_C(0x13fc)) {
        uint16_t immediate = 0u;
        uint16_t high = 0u;
        uint16_t low = 0u;
        status = fetch_word(cpu, &cursor, &immediate);
        if (status == OWNED_CPU_OK) status = fetch_word(cpu, &cursor, &high);
        if (status == OWNED_CPU_OK) status = fetch_word(cpu, &cursor, &low);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint32_t destination = ((uint32_t)high << 16) | (uint32_t)low;
        const uint8_t value = (uint8_t)immediate;
        /* M68000 PRM §4 MOVE and MC68000 User's Manual Table 8-2, p. 8-2:
         * immediate byte to absolute-long is 20(4/1). */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(20), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        status = write_byte(cpu, destination, value);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        set_move_byte_flags(cpu, value);
        *cycles = UINT64_C(20);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0x41d0)) {
        const unsigned base_register = (unsigned)(*opcode & 7u);
        const unsigned destination_register = (unsigned)((*opcode >> 9) & 7u);
        const uint32_t effective_address = cpu->address_registers[base_register];
        /* LEA (An),An transfers the address-register value without reading
         * memory or changing condition codes. User's Manual Rev. 9.1
         * Table 8-10 (printed p. 8-8) gives 4(1/0). */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(4), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        write_address_register(cpu, destination_register, effective_address);
        *cycles = UINT64_C(4);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0x41e8)) {
        uint16_t encoded_displacement = 0u;
        status = fetch_word(cpu, &cursor, &encoded_displacement);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        uint32_t displacement = (uint32_t)encoded_displacement;
        if ((displacement & UINT32_C(0x8000)) != 0u)
            displacement |= UINT32_C(0xffff0000);
        const unsigned base_register = (unsigned)(*opcode & 7u);
        const unsigned destination_register = (unsigned)((*opcode >> 9) & 7u);
        /* LEA (d16,An),An does not touch condition codes. User's Manual
         * Rev. 9.1 Table 8-10 (printed p. 8-8): LEA (d16,An) is 8(2/0). */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(8), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        write_address_register(cpu, destination_register,
                               cpu->address_registers[base_register] + displacement);
        *cycles = UINT64_C(8);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0x41f0)) {
        uint16_t index_extension = 0u;
        status = fetch_word(cpu, &cursor, &index_extension);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        if ((index_extension & UINT16_C(0x0700)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return OWNED_CPU_UNSUPPORTED_OPCODE;
        }
        const unsigned base_register = (unsigned)(*opcode & 7u);
        const unsigned destination_register = (unsigned)((*opcode >> 9) & 7u);
        const unsigned index_register = (unsigned)((index_extension >> 12) & 7u);
        const uint32_t index_full =
            (index_extension & UINT16_C(0x8000)) != 0u
                ? cpu->address_registers[index_register]
                : cpu->data_registers[index_register];
        const uint32_t index =
            (index_extension & UINT16_C(0x0800)) != 0u
                ? index_full
                : sign_extend_word(index_full);
        const uint32_t displacement =
            sign_extend_byte(index_extension);
        const uint32_t effective_address =
            cpu->address_registers[base_register] + displacement + index;
        /* LEA (d8,An,Xn),An: PRM §4 LEA p. 4-110 loads the 32-bit effective
         * address into An without changing condition codes; §2.2.7 p. 2-9
         * defines the brief indexed extension. MC68000 User's Manual Rev. 9.1
         * Table 8-10 (printed p. 8-8): LEA indexed is 12(2/0). Reject the
         * later-family full extension; the owned MC68000 subset reads only
         * the opcode and one brief extension word, with no operand access. */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(12), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        write_address_register(cpu, destination_register, effective_address);
        *cycles = UINT64_C(12);
    } else if ((*opcode & UINT16_C(0xf1ff)) == UINT16_C(0x41fa)) {
        uint16_t encoded_displacement = 0u;
        status = fetch_word(cpu, &cursor, &encoded_displacement);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        uint32_t displacement = (uint32_t)encoded_displacement;
        if ((displacement & UINT32_C(0x8000)) != 0u)
            displacement |= UINT32_C(0xffff0000);
        /* LEA (d16,PC),An (guest demanded, plan 05-21). M68000 Family PRM
         * LEA, p. 4-110: the effective address is loaded into all 32 bits of
         * An and condition codes are unaffected. The PC-relative base is the
         * extension-word address (PRM section 2, same rule as JSR (d16,PC)
         * above). User's Manual Rev. 9.1 Table 8-10 (printed p. 8-8): LEA
         * (d16 PC) is 8(2/0). Destination A0-A7 only; (d8,PC,Xn) stays
         * unsupported. */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(8), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        write_address_register(cpu, (unsigned)((*opcode >> 9) & 7u),
                               (instruction_pc + UINT32_C(2)) + displacement);
        *cycles = UINT64_C(8);
    } else if ((*opcode & UINT16_C(0xf1ff)) == UINT16_C(0x41f8)) {
        uint16_t encoded_address = 0u;
        status = fetch_word(cpu, &cursor, &encoded_address);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        uint32_t absolute = (uint32_t)encoded_address;
        if ((absolute & UINT32_C(0x8000)) != 0u) absolute |= UINT32_C(0xffff0000);
        /* LEA (xxx).W,An (guest demanded, plan 05-22). M68000 Family PRM LEA,
         * p. 4-110: the effective address, the sign-extended absolute short
         * address (PRM section 2), is loaded into all 32 bits of An and
         * condition codes are unaffected. User's Manual Rev. 9.1 Table 8-10
         * (printed p. 8-8): LEA (xxx).W is 8(2/0). PEA, JMP and indexed LEA
         * stay unsupported. */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(8), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        write_address_register(cpu, (unsigned)((*opcode >> 9) & 7u), absolute);
        *cycles = UINT64_C(8);
    } else if ((*opcode & UINT16_C(0xf1ff)) == UINT16_C(0x41f9)) {
        uint16_t high = 0u;
        uint16_t low = 0u;
        status = fetch_word(cpu, &cursor, &high);
        if (status == OWNED_CPU_OK) status = fetch_word(cpu, &cursor, &low);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        /* M68000 PRM §4 LEA: effective address -> An. User's Manual
         * Table 8-10, p. 8-8: LEA absolute-long is 12 clocks on the 16-bit bus. */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(12), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        write_address_register(cpu, (*opcode >> 9) & 7u,
                               ((uint32_t)high << 16) | (uint32_t)low);
        *cycles = UINT64_C(12);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0x1180)) {
        uint16_t extension = 0u;
        status = fetch_word(cpu, &cursor, &extension);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        /* MOVE.B Dn,(d8,An,Xn) (guest demanded by the bounded continuation).
         * Admit the MC68000 brief extension only; bits 10-8 are reserved and
         * remain unsupported. The index is signed word or full long plus the
         * signed d8 and An, with no scale. Byte EAs permit odd addresses.
         * PRM §2.2.7 and §4 MOVE define the address and N/Z/V/C/X behavior;
         * MC68000 UM Rev. 9.1 Table 8-2, p. 8-2 gives 14(2/1). */
        if ((extension & UINT16_C(0x0700)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return OWNED_CPU_UNSUPPORTED_OPCODE;
        }
        const unsigned index_register = (unsigned)((extension >> 12) & 7u);
        const unsigned base_register = (unsigned)((*opcode >> 9) & 7u);
        const unsigned source_register = (unsigned)(*opcode & 7u);
        const uint32_t index_full = (extension & UINT16_C(0x8000)) != 0u
            ? cpu->address_registers[index_register]
            : cpu->data_registers[index_register];
        const uint32_t index = (extension & UINT16_C(0x0800)) != 0u
            ? index_full
            : sign_extend_word(index_full);
        const uint32_t destination = cpu->address_registers[base_register] +
            sign_extend_byte(extension) + index;
        const uint8_t value = (uint8_t)cpu->data_registers[source_register];
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(14), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        status = write_byte(cpu, destination, value);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        set_move_byte_flags(cpu, value);
        *cycles = UINT64_C(14);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0x1140)) {
        uint16_t encoded_displacement = 0u;
        status = fetch_word(cpu, &cursor, &encoded_displacement);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        uint32_t displacement = encoded_displacement;
        if ((displacement & UINT32_C(0x8000)) != 0u)
            displacement |= UINT32_C(0xffff0000);
        const unsigned source_register = (unsigned)(*opcode & 7u);
        const unsigned base_register = (unsigned)((*opcode >> 9) & 7u);
        const uint32_t destination = cpu->address_registers[base_register] + displacement;
        const uint8_t value = (uint8_t)cpu->data_registers[source_register];
        /* MOVE.B Dn,(d16,An) (guest demanded, plan 05-27). Only this
         * register-to-displacement byte store is admitted. PRM section 4 MOVE,
         * pp. 4-116 to 4-118: move the low byte, set N/Z, clear V/C, preserve
         * X. User's Manual Rev. 9.1 Table 8-2 (printed p. 8-2): 12(2/1).
         */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(12), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        status = write_byte(cpu, destination, value);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        set_move_byte_flags(cpu, value);
        *cycles = UINT64_C(12);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0x1080)) {
        const unsigned source_register = (unsigned)(*opcode & 7u);
        const unsigned address_register = (unsigned)((*opcode >> 9) & 7u);
        const uint32_t destination = cpu->address_registers[address_register];
        const uint8_t value = (uint8_t)cpu->data_registers[source_register];
        /* Motorola M68000 PRM §4 MOVE and MC68000 User's Manual Table 8-2,
         * p. 8-2: Dn to (An) byte store is 8(1/1). */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(8), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        status = write_byte(cpu, destination, value);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        set_move_byte_flags(cpu, value);
        *cycles = UINT64_C(8);
    } else if ((*opcode & UINT16_C(0xfff8)) == UINT16_C(0x13c0)) {
        uint16_t high = 0u;
        uint16_t low = 0u;
        status = fetch_word(cpu, &cursor, &high);
        if (status == OWNED_CPU_OK) status = fetch_word(cpu, &cursor, &low);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint32_t destination = ((uint32_t)high << 16) | (uint32_t)low;
        const unsigned reg = (unsigned)(*opcode & 7u);
        const uint8_t value = (uint8_t)cpu->data_registers[reg];
        /* M68000 PRM §4 MOVE and MC68000 User's Manual Table 8-2, p. 8-2:
         * Dn to (xxx).L byte move is 16(3/1). Data-register upper bits are
         * unaffected; board timing remains subject to hardware validation. */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(16), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        status = write_byte(cpu, destination, value);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        set_move_byte_flags(cpu, value);
        *cycles = UINT64_C(16);
    } else if ((*opcode & UINT16_C(0xf100)) == UINT16_C(0x7000)) {
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(4), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        unsigned reg = (unsigned)((*opcode >> 9) & 7u);
        uint32_t immediate = (uint32_t)(*opcode & UINT16_C(0x00ff));
        if ((immediate & UINT32_C(0x80)) != 0u) {
            immediate |= UINT32_C(0xffffff00);
        }
        cpu->data_registers[reg] = immediate;
        set_move_flags(cpu, immediate);
        *cycles = UINT64_C(4);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0x5040)) {
        /* ADDQ.W #<quick>,Dn. MC68000 User's Manual Rev. 9.1 Table 8-5
         * (p. 8-5): 4(1/0); update the low word and preserve the upper word. */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(4), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        unsigned quick = (unsigned)((*opcode >> 9) & 7u);
        if (quick == 0u) quick = 8u;
        add_quick_word(cpu, (unsigned)(*opcode & 7u), quick);
        *cycles = UINT64_C(4);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0x5100)) {
        /* SUBQ.B #<1..8>,Dn. PRM SUBQ pp. 4-181 to 4-182: subtraction
         * updates X/N/Z/V/C, with X receiving the borrow. UM Rev. 9.1
         * Table 8-5 p. 8-5 gives byte/word Dn quick arithmetic 4(1/0). */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(4), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        unsigned quick = (unsigned)((*opcode >> 9) & 7u);
        const unsigned reg = (unsigned)(*opcode & 7u);
        if (quick == 0u) quick = 8u;
        uint16_t flags = 0u;
        const uint8_t before = (uint8_t)cpu->data_registers[reg];
        const uint8_t after = addsubq_byte(cpu->sr, before, quick, 1, &flags);
        cpu->data_registers[reg] =
            (cpu->data_registers[reg] & UINT32_C(0xffffff00)) | (uint32_t)after;
        cpu->sr = flags;
        *cycles = UINT64_C(4);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0x5140)) {
        /* SUBQ.W #<1..8>,Dn (guest demanded, plan 05-02). Preserve the high
         * word and update X/N/Z/V/C from the low-word subtraction. UM Rev. 9.1
         * Table 8-5 p. 8-5 gives register-direct word quick arithmetic 4(1/0). */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(4), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        unsigned quick = (unsigned)((*opcode >> 9) & 7u);
        if (quick == 0u) quick = 8u;
        const unsigned reg = (unsigned)(*opcode & 7u);
        uint16_t flags = 0u;
        const uint16_t before = (uint16_t)cpu->data_registers[reg];
        const uint16_t after = subtract_quick_word(cpu->sr, before, quick,
                                                   &flags);
        cpu->data_registers[reg] =
            (cpu->data_registers[reg] & UINT32_C(0xffff0000)) | after;
        cpu->sr = flags;
        *cycles = UINT64_C(4);
    } else if ((*opcode & UINT16_C(0xfff8)) == UINT16_C(0x56c0)) {
        /* Guest-observed SNE.B Dn. PRM section 4 Scc, pp. 4-172 to 4-173:
         * write $ff when NE is true and $00 otherwise; condition codes are
         * not affected. UM Rev. 9.1 Table 8-6 (p. 8-6) gives Scc Dn
         * 4(1/0) when false and 6(1/0) when true. Keep the admitted condition
         * and data-register-direct effective address exact. */
        const unsigned reg = (unsigned)(*opcode & UINT16_C(0x0007));
        const int condition = condition_true(cpu->sr, 6u);
        const uint64_t instruction_cycles = condition != 0
            ? UINT64_C(6) : UINT64_C(4);
        status = preflight_event(cpu, STEP_INSTRUCTION, instruction_cycles,
                                 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        cpu->data_registers[reg] =
            (cpu->data_registers[reg] & UINT32_C(0xffffff00)) |
            (condition != 0 ? UINT32_C(0xff) : UINT32_C(0x00));
        *cycles = instruction_cycles;
    } else if (*opcode == UINT16_C(0x56f9)) {
        /* Guest-observed SNE.B (xxx).L. PRM section 4 Scc, pp. 4-172 to
         * 4-173: write $ff when NE is true and $00 otherwise; condition
         * codes are unchanged, and an MC68000 memory destination is read
         * before it is written. UM Rev. 9.1 Table 8-6 (p. 8-6) gives
         * Scc memory 8(1/1), and Table 8-1 (p. 8-2) adds absolute-long byte
         * addressing 12(3/0), for 20 clocks total. Only this exact observed
         * condition and EA are admitted; other Scc forms remain unsupported. */
        uint16_t address_high = 0u;
        uint16_t address_low = 0u;
        status = fetch_word(cpu, &cursor, &address_high);
        if (status == OWNED_CPU_OK)
            status = fetch_word(cpu, &cursor, &address_low);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint32_t address = ((uint32_t)address_high << 16) |
                                 (uint32_t)address_low;
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(20), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint8_t discarded = 0u;
        status = read_byte(cpu, address, &discarded);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        status = write_byte(cpu, address,
                            condition_true(cpu->sr, 6u) != 0 ?
                                UINT8_C(0xff) : UINT8_C(0x00));
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        *cycles = UINT64_C(20);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0x5000)) {
        /* ADDQ.B #<quick>,Dn. MC68000 User's Manual Rev. 9.1 Table 8-5
         * (p. 8-5): 4(1/0); only the low byte is modified. */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(4), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        unsigned quick = (unsigned)((*opcode >> 9) & 7u);
        if (quick == 0u) quick = 8u;
        add_quick_byte(cpu, (unsigned)(*opcode & 7u), quick);
        *cycles = UINT64_C(4);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0x5180)) {
        /* SUBQ.L #<quick>,Dn. PRM SUBQ, pp. 4-181 to 4-182; MC68000
         * User's Manual Rev. 9.1 Table 8-5 (p. 8-5): 8(1/0). */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(8), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        unsigned quick = (unsigned)((*opcode >> 9) & 7u);
        unsigned reg = (unsigned)(*opcode & 7u);
        if (quick == 0u) quick = 8u;
        subtract_quick_long(cpu, reg, quick);
        *cycles = UINT64_C(8);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0x5080)) {
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(8), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        unsigned quick = (unsigned)((*opcode >> 9) & 7u);
        unsigned reg = (unsigned)(*opcode & 7u);
        if (quick == 0u) {
            quick = 8u;
        }
        add_quick_long(cpu, reg, quick);
        *cycles = UINT64_C(8);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0x30c0)) {
        const unsigned source_register = (unsigned)(*opcode & 7u);
        const unsigned address_register = (unsigned)((*opcode >> 9) & 7u);
        const uint32_t destination = cpu->address_registers[address_register];
        const uint16_t value = (uint16_t)cpu->data_registers[source_register];
        if ((destination & 1u) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION, EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             destination, 0, 0);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        /* Motorola M68000 PRM §4 MOVE: word postincrement advances An by two.
         * MC68000 User's Manual Table 8-2, p. 8-2: Dn to (An)+ is 8(1/1). */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(8), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        status = write_word(cpu, destination, value);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        write_address_register(cpu, address_register, destination + UINT32_C(2));
        set_move_word_flags(cpu, value);
        *cycles = UINT64_C(8);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0x3010)) {
        const unsigned source_register = (unsigned)(*opcode & 7u);
        const unsigned destination_register = (unsigned)((*opcode >> 9) & 7u);
        const uint32_t source = cpu->address_registers[source_register];
        if ((source & 1u) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION, EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             source, 0, 1);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(8), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint16_t value = 0u;
        status = read_word(cpu, source, &value);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        /* Motorola M68000 PRM §4 MOVE: word writes preserve Dn[31:16] and
         * update N/Z/V/C while preserving X. MC68000 User's Manual Table 8-2,
         * p. 8-2: (An) to Dn word is 8(2/0). */
        cpu->data_registers[destination_register] =
            (cpu->data_registers[destination_register] & UINT32_C(0xffff0000)) |
            (uint32_t)value;
        set_move_word_flags(cpu, value);
        *cycles = UINT64_C(8);
    } else if (*opcode == UINT16_C(0x13f9)) {
        uint16_t source_high = 0u;
        uint16_t source_low = 0u;
        uint16_t destination_high = 0u;
        uint16_t destination_low = 0u;
        status = fetch_word(cpu, &cursor, &source_high);
        if (status == OWNED_CPU_OK)
            status = fetch_word(cpu, &cursor, &source_low);
        if (status == OWNED_CPU_OK)
            status = fetch_word(cpu, &cursor, &destination_high);
        if (status == OWNED_CPU_OK)
            status = fetch_word(cpu, &cursor, &destination_low);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint32_t source = ((uint32_t)source_high << 16) |
                                (uint32_t)source_low;
        const uint32_t destination = ((uint32_t)destination_high << 16) |
                                     (uint32_t)destination_low;
        /* MOVE.B (xxx).L,(xxx).L is a guest-observed absolute-to-absolute
         * continuation. Motorola PRM section 4 MOVE, pp. 4-116 to 4-118,
         * defines source-to-destination transfer and X-preserving N/Z flags;
         * MC68000 User's Manual Rev. 9.1 Table 8-2, p. 8-2, gives 28(6/1). */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(28), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint8_t value = 0u;
        status = read_byte(cpu, source, &value);
        if (status == OWNED_CPU_OK)
            status = write_byte(cpu, destination, value);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        set_move_byte_flags(cpu, value);
        *cycles = UINT64_C(28);
    } else if ((*opcode & UINT16_C(0xf1ff)) == UINT16_C(0x1039)) {
        uint16_t high = 0u;
        uint16_t low = 0u;
        status = fetch_word(cpu, &cursor, &high);
        if (status == OWNED_CPU_OK) status = fetch_word(cpu, &cursor, &low);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint32_t source = ((uint32_t)high << 16) | (uint32_t)low;
        /* MOVE.B (xxx).L,Dn. MC68000 User's Manual Rev. 9.1 Table 8-2 (p. 8-2):
         * 16(4/0). Byte callback preserves bus access width. */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(16), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint8_t value = 0u;
        status = read_byte(cpu, source, &value);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const unsigned reg = (unsigned)((*opcode >> 9) & 7u);
        cpu->data_registers[reg] = (cpu->data_registers[reg] & UINT32_C(0xffffff00)) |
                                   (uint32_t)value;
        set_move_byte_flags(cpu, value);
        *cycles = UINT64_C(16);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0x3080)) {
        const unsigned address_register = (unsigned)((*opcode >> 9) & 7u);
        const unsigned data_register = (unsigned)(*opcode & 7u);
        const uint32_t destination = cpu->address_registers[address_register];
        if ((destination & 1u) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION, EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             destination, 0, 0);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        /* MOVE.W Dn,(An). MC68000 User's Manual Rev. 9.1 Table 8-2 (p. 8-2):
         * 8(1/1). */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(8), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        const uint16_t value = (uint16_t)cpu->data_registers[data_register];
        status = write_word(cpu, destination, value);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        set_move_word_flags(cpu, value);
        *cycles = UINT64_C(8);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0x3140)) {
        uint16_t displacement = 0u;
        status = fetch_word(cpu, &cursor, &displacement);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const unsigned address_register = (unsigned)((*opcode >> 9) & 7u);
        const unsigned data_register = (unsigned)(*opcode & 7u);
        const uint32_t destination = cpu->address_registers[address_register] +
                                     sign_extend_word(displacement);
        if ((destination & 1u) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION, EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             destination, 0, 0);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        /* MOVE.W Dn,(d16,An). MC68000 User's Manual Rev. 9.1 Table 8-2
         * (p. 8-2): 12(2/1). */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(12), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        const uint16_t value = (uint16_t)cpu->data_registers[data_register];
        status = write_word(cpu, destination, value);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        set_move_word_flags(cpu, value);
        *cycles = UINT64_C(12);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0x3180)) {
        /* MOVE.W Dn,(d8,An,Xn) (guest demanded, plan 05-02). Admit the
         * MC68000 brief extension only; its reserved bits 10-8 must be zero.
         * PRM §2.2.7 defines signed d8 plus the signed word or full long index.
         * A word write to an odd EA enters vector 3 before operand access.
         * The value comes from Dn's low word, N/Z follow that word, V/C clear,
         * and X is preserved (PRM §4 MOVE, pp. 4-116 to 4-118). UM Rev. 9.1
         * Table 8-2, p. 8-2: Dn to indexed destination is 14(2/1). */
        uint16_t extension = 0u;
        status = fetch_word(cpu, &cursor, &extension);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        if ((extension & UINT16_C(0x0700)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return OWNED_CPU_UNSUPPORTED_OPCODE;
        }
        const unsigned index_register = (unsigned)((extension >> 12) & 7u);
        const unsigned base_register = (unsigned)((*opcode >> 9) & 7u);
        const unsigned source_register = (unsigned)(*opcode & 7u);
        const uint32_t index_full = (extension & UINT16_C(0x8000)) != 0u
            ? cpu->address_registers[index_register]
            : cpu->data_registers[index_register];
        const uint32_t index = (extension & UINT16_C(0x0800)) != 0u
            ? index_full
            : sign_extend_word(index_full);
        const uint32_t destination = cpu->address_registers[base_register] +
            sign_extend_byte(extension) + index;
        if ((destination & UINT32_C(1)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             destination, 0, 0);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(14), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        const uint16_t value = (uint16_t)cpu->data_registers[source_register];
        status = write_word(cpu, destination, value);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        set_move_word_flags(cpu, value);
        *cycles = UINT64_C(14);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0x3008)) {
        const unsigned source_register = (unsigned)(*opcode & 7u);
        const unsigned destination_register = (unsigned)((*opcode >> 9) & 7u);
        const uint16_t value = (uint16_t)cpu->address_registers[source_register];
        /* MOVE.W An,Dn. MC68000 User's Manual Rev. 9.1 Table 8-2 (p. 8-2):
         * 4(1/0); only Dn's low word is replaced. */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(4), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        cpu->data_registers[destination_register] =
            (cpu->data_registers[destination_register] & UINT32_C(0xffff0000)) |
            (uint32_t)value;
        set_move_word_flags(cpu, value);
        *cycles = UINT64_C(4);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0x2000)) {
        const unsigned source_register = (unsigned)(*opcode & 7u);
        const unsigned destination_register = (unsigned)((*opcode >> 9) & 7u);
        const uint32_t value = cpu->data_registers[source_register];
        /* MOVE.L Dm,Dn (plan 05-21, guest-observed). PRM section 4 MOVE,
         * pp. 4-116 to 4-118: all 32 bits are copied, N/Z from the long, V/C
         * clear, X preserved. User's Manual Rev. 9.1 Table 8-3 (p. 8-3): Dn to
         * Dn long 4(1/0). Other sources and destinations stay unsupported. */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(4), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        cpu->data_registers[destination_register] = value;
        set_move_flags(cpu, value);
        *cycles = UINT64_C(4);
    } else if ((*opcode & UINT16_C(0xf1ff)) == UINT16_C(0x103c)) {
        /* MOVE.B #<data>,Dn (guest demanded, plan 05-22). Other destinations
         * and sources of byte moves stay unsupported. PRM section 4 MOVE,
         * pp. 4-116 to 4-118: the low byte of Dn is replaced by the low byte
         * of the extension word, Dn[31:8] preserved, N/Z from the byte, V/C
         * cleared, X unchanged. User's Manual Rev. 9.1 Table 8-2 (p. 8-2):
         * immediate to Dn byte 8(2/0). */
        uint16_t extension = 0u;
        status = fetch_word(cpu, &cursor, &extension);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(8), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        const unsigned destination_register = (unsigned)((*opcode >> 9) & 7u);
        const uint8_t value = (uint8_t)extension;
        cpu->data_registers[destination_register] =
            (cpu->data_registers[destination_register] & UINT32_C(0xffffff00)) |
            (uint32_t)value;
        set_move_byte_flags(cpu, value);
        *cycles = UINT64_C(8);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0x1028)) {
        uint16_t encoded_displacement = 0u;
        status = fetch_word(cpu, &cursor, &encoded_displacement);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const unsigned source_register = (unsigned)(*opcode & 7u);
        const unsigned destination_register = (unsigned)((*opcode >> 9) & 7u);
        const uint32_t source = cpu->address_registers[source_register] +
                                sign_extend_word(encoded_displacement);
        uint8_t value = 0u;
        status = read_byte(cpu, source, &value);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        /* MOVE.B (d16,An),Dn (guest demanded, plan 05-27). PRM section 4
         * MOVE, pp. 4-116 to 4-118: replace only Dn[7:0], set N/Z, clear V/C
         * and preserve X. User's Manual Rev. 9.1 Table 8-2 (p. 8-2):
         * (d16,An) to Dn is 12(3/0). Other source and destination forms stay
         * unsupported. */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(12), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        cpu->data_registers[destination_register] =
            (cpu->data_registers[destination_register] & UINT32_C(0xffffff00)) |
            (uint32_t)value;
        set_move_byte_flags(cpu, value);
        *cycles = UINT64_C(12);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0x1000)) {
        const unsigned source_register = (unsigned)(*opcode & 7u);
        const unsigned destination_register = (unsigned)((*opcode >> 9) & 7u);
        const uint8_t value = (uint8_t)cpu->data_registers[source_register];
        /* MOVE.B Dn,Dn (plan 05-20, guest-observed). PRM section 4 MOVE,
         * pp. 4-116 to 4-118: byte write keeps Dn[31:8], N/Z from the byte,
         * V/C clear, X preserved. User's Manual Rev. 9.1 Table 8-2 (p. 8-2):
         * Dn to Dn byte 4(1/0). Other sources and destinations stay
         * unsupported. */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(4), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        cpu->data_registers[destination_register] =
            (cpu->data_registers[destination_register] & UINT32_C(0xffffff00)) |
            (uint32_t)value;
        set_move_byte_flags(cpu, value);
        *cycles = UINT64_C(4);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0x3028)) {
        /* Guest-observed MOVE.W (d16,An),Dn. PRM section 4 MOVE,
         * pp. 4-116 to 4-118: replace only Dn[15:0], set N/Z, clear V/C
         * and preserve X. UM Rev. 9.1 Table 8-2 (p. 8-2) specifies
         * (d16,An) to Dn as 12(3/0). Other sizes and effective-address
         * forms remain unsupported. */
        uint16_t encoded_displacement = 0u;
        status = fetch_word(cpu, &cursor, &encoded_displacement);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const unsigned source_register = (unsigned)(*opcode & UINT16_C(0x0007));
        const unsigned destination_register =
            (unsigned)((*opcode >> 9) & UINT16_C(0x0007));
        const uint32_t source_address =
            cpu->address_registers[source_register] +
            sign_extend_word(encoded_displacement);
        if ((source_address & UINT32_C(1)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             source_address, 0, 1);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        uint16_t value = 0u;
        status = read_word(cpu, source_address, &value);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(12), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        cpu->data_registers[destination_register] =
            (cpu->data_registers[destination_register] & UINT32_C(0xffff0000)) |
            (uint32_t)value;
        set_move_word_flags(cpu, value);
        *cycles = UINT64_C(12);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0x3000)) {
        const unsigned source_register = (unsigned)(*opcode & 7u);
        const unsigned destination_register = (unsigned)((*opcode >> 9) & 7u);
        const uint16_t value = (uint16_t)cpu->data_registers[source_register];
        /* Motorola M68000 PRM §4 MOVE: word writes preserve Dn[31:16], update
         * N/Z/V/C, and preserve X. MC68000 User's Manual Table 8-2, p. 8-2:
         * Dn to Dn word is 4(1/0). */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(4), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        cpu->data_registers[destination_register] =
            (cpu->data_registers[destination_register] & UINT32_C(0xffff0000)) |
            (uint32_t)value;
        set_move_word_flags(cpu, value);
        *cycles = UINT64_C(4);
    } else if ((*opcode & UINT16_C(0xf1ff)) == UINT16_C(0x317c)) {
        uint16_t immediate = 0u;
        uint16_t displacement = 0u;
        status = fetch_word(cpu, &cursor, &immediate);
        if (status == OWNED_CPU_OK) status = fetch_word(cpu, &cursor, &displacement);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const unsigned address_register = (unsigned)((*opcode >> 9) & 7u);
        const uint32_t destination = cpu->address_registers[address_register] +
                                     sign_extend_word(displacement);
        if ((destination & 1u) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION, EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             destination, 0, 0);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        /* MOVE.W #<data>,(d16,An). MC68000 User's Manual Rev. 9.1 Table 8-2
         * (p. 8-2) specifies 16(3/1). */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(16), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        status = write_word(cpu, destination, immediate);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        set_move_word_flags(cpu, immediate);
        *cycles = UINT64_C(16);
    } else if ((*opcode & UINT16_C(0xf1ff)) == UINT16_C(0x303c)) {
        uint16_t immediate = 0u;
        status = fetch_word(cpu, &cursor, &immediate);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        /* M68000 PRM §4 MOVE: word immediate to Dn replaces only its low
         * word. MC68000 User's Manual Table 8-2, p. 8-2: 8(2/0). */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(8), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        const unsigned reg = (unsigned)((*opcode >> 9) & 7u);
        cpu->data_registers[reg] =
            (cpu->data_registers[reg] & UINT32_C(0xffff0000)) | immediate;
        set_move_word_flags(cpu, immediate);
        *cycles = UINT64_C(8);
    } else if (*opcode == UINT16_C(0x33fc)) {
        uint16_t immediate = 0u;
        uint16_t high = 0u;
        uint16_t low = 0u;
        status = fetch_word(cpu, &cursor, &immediate);
        if (status == OWNED_CPU_OK) status = fetch_word(cpu, &cursor, &high);
        if (status == OWNED_CPU_OK) status = fetch_word(cpu, &cursor, &low);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint32_t destination = ((uint32_t)high << 16) | (uint32_t)low;
        if ((destination & 1u) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION, EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode, destination, 0, 0);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        /* Motorola M68000 PRM §4 MOVE permits immediate source and absolute-long
         * data-alterable destination. MC68000 User's Manual Table 8-2, p. 8-2:
         * MOVE.W #<data>,(xxx).L is 20(4/1). */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(20), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        status = write_word(cpu, destination, immediate);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        set_move_word_flags(cpu, immediate);
        *cycles = UINT64_C(20);
    /* MOVE.L Dn/An,(xxx).L; MC68000 UM Rev. 9.1 Table 8-3 gives
     * 20(3/2) for either direct register source and an absolute-long
     * destination. */
    } else if ((*opcode & UINT16_C(0xfff0)) == UINT16_C(0x23c0)) {
        uint16_t high = 0u;
        uint16_t low = 0u;
        status = fetch_word(cpu, &cursor, &high);
        if (status == OWNED_CPU_OK) {
            status = fetch_word(cpu, &cursor, &low);
        }
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        uint32_t destination = ((uint32_t)high << 16) | (uint32_t)low;
        if ((destination & 1u) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION, EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode, destination, 0, 0);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        unsigned reg = (unsigned)(*opcode & 7u);
        uint32_t value = ((*opcode & UINT16_C(0x0008)) != 0u)
                             ? cpu->address_registers[reg]
                             : cpu->data_registers[reg];
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(20), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        status = write_word(cpu, destination, (uint16_t)(value >> 16));
        if (status == OWNED_CPU_OK) {
            status = write_word(cpu, destination + UINT32_C(2), (uint16_t)value);
        }
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        set_move_flags(cpu, value);
        *cycles = UINT64_C(20);
    } else if (*opcode == UINT16_C(0x4e71)) {
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(4), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        *cycles = UINT64_C(4);
    } else if (*opcode == UINT16_C(0x4e70)) {
        if ((cpu->sr & SR_S) == 0u) {
            status = preflight_event(cpu, STEP_INSTRUCTION_EXCEPTION, EXCEPTION_INSTRUCTION_CYCLES, 1u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_short_exception(cpu, 8u, cpu->sr, instruction_pc, 0u);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_INSTRUCTION_EXCEPTION;
            *cycles = EXCEPTION_INSTRUCTION_CYCLES;
            return OWNED_CPU_OK;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(132), 1u, 1u);
        if (status != OWNED_CPU_OK) return status;
        cpu->reset_signal_events++;
        *cycles = UINT64_C(132);
    } else if (*opcode == UINT16_C(0x4e73)) {
        if ((cpu->sr & SR_S) == 0u) {
            status = preflight_event(cpu, STEP_INSTRUCTION_EXCEPTION, EXCEPTION_INSTRUCTION_CYCLES, 1u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_short_exception(cpu, 8u, cpu->sr, instruction_pc, 0u);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_INSTRUCTION_EXCEPTION;
            *cycles = EXCEPTION_INSTRUCTION_CYCLES;
            return OWNED_CPU_OK;
        }
        if ((cpu->address_registers[7] & 1u) != 0u) {
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION, EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             cpu->address_registers[7], 0, 1);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(20), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint16_t restored_sr = 0u;
        uint16_t pc_high = 0u;
        uint16_t pc_low = 0u;
        status = read_word(cpu, cpu->address_registers[7], &restored_sr);
        if (status == OWNED_CPU_OK) status = read_word(cpu, cpu->address_registers[7] + 2u, &pc_high);
        if (status == OWNED_CPU_OK) status = read_word(cpu, cpu->address_registers[7] + 4u, &pc_low);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        uint32_t restored_pc = ((uint32_t)pc_high << 16) | (uint32_t)pc_low;
        uint32_t restored_sp = cpu->address_registers[7] + UINT32_C(6);
        set_supervisor_stack_pointer(cpu, restored_sp);
        set_supervisor_status(cpu, restored_sr);
        *next_pc = restored_pc;
        *cycles = UINT64_C(20);
    } else if ((*opcode & UINT16_C(0xfff8)) == UINT16_C(0x33c0)) {
        /* MOVE.W Dn,(xxx).L (guest demanded by bounded continuation). The
         * low word is written once; N/Z come from it, V/C clear and X stays.
         * UM Rev. 9.1 Table 8-2 p. 8-2 gives Dn to absolute-long 16(3/1). */
        uint16_t high = 0u;
        uint16_t low = 0u;
        status = fetch_word(cpu, &cursor, &high);
        if (status == OWNED_CPU_OK) status = fetch_word(cpu, &cursor, &low);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint32_t destination = ((uint32_t)high << 16) | (uint32_t)low;
        if ((destination & 1u) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION, EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode, destination, 0, 0);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        const unsigned source_register = (unsigned)(*opcode & 7u);
        const uint16_t value =
            (uint16_t)cpu->data_registers[source_register];
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(16), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        status = write_word(cpu, destination, value);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        cpu->sr = (uint16_t)(cpu->sr & (uint16_t)~SR_MOVE_FLAGS);
        if (value == 0u) cpu->sr = (uint16_t)(cpu->sr | SR_Z);
        if ((value & UINT16_C(0x8000)) != 0u) cpu->sr = (uint16_t)(cpu->sr | SR_N);
        *cycles = UINT64_C(16);
    } else if ((*opcode & UINT16_C(0xf1ff)) == UINT16_C(0x3038)) {
        /* MOVE.W (xxx).W,Dn (guest demanded). The absolute-short address is
         * sign-extended; the memory word replaces only Dn's low word and
         * MOVE word flags preserve X. PRM MOVE pp. 4-116 to 4-118; User's
         * Manual Rev. 9.1 Table 8-2 (printed p. 8-2) lists 12(3/0). */
        uint16_t extension = 0u;
        status = fetch_word(cpu, &cursor, &extension);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint32_t address = sign_extend_word(extension);
        if ((address & UINT32_C(1)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             address, 0, 1);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(12), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint16_t value = 0u;
        status = read_word(cpu, address, &value);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const unsigned destination_register = (unsigned)((*opcode >> 9) & 7u);
        cpu->data_registers[destination_register] =
            (cpu->data_registers[destination_register] & UINT32_C(0xffff0000)) |
            (uint32_t)value;
        set_move_word_flags(cpu, value);
        *cycles = UINT64_C(12);
    } else if ((*opcode & UINT16_C(0xf1ff)) == UINT16_C(0x3039)) {
        uint16_t high = 0u;
        uint16_t low = 0u;
        status = fetch_word(cpu, &cursor, &high);
        if (status == OWNED_CPU_OK) status = fetch_word(cpu, &cursor, &low);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        uint32_t source = ((uint32_t)high << 16) | (uint32_t)low;
        if ((source & 1u) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION, EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode, source, 0, 1);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(16), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint16_t value = 0u;
        status = read_word(cpu, source, &value);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        unsigned reg = (unsigned)((*opcode >> 9) & 7u);
        cpu->data_registers[reg] = (cpu->data_registers[reg] & UINT32_C(0xffff0000)) | value;
        cpu->sr = (uint16_t)(cpu->sr & (uint16_t)~SR_MOVE_FLAGS);
        if (value == 0u) cpu->sr = (uint16_t)(cpu->sr | SR_Z);
        if ((value & UINT16_C(0x8000)) != 0u) cpu->sr = (uint16_t)(cpu->sr | SR_N);
        *cycles = UINT64_C(16);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0x5088)) {
        /* ADDQ.L #<quick>,An. MC68000 User's Manual Rev. 9.1,
         * Table 8-5 (printed p. 8-5): ADDQ.L to An is 8(1/0).
         * Address-register quick arithmetic does not affect condition codes. */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(8), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        unsigned quick = (unsigned)((*opcode >> 9) & 7u);
        if (quick == 0u) quick = 8u;
        const unsigned reg = (unsigned)(*opcode & 7u);
        write_address_register(cpu, reg, cpu->address_registers[reg] + (uint32_t)quick);
        *cycles = UINT64_C(8);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0xb000)) {
        /* CMP.B Dm,Dn (guest demanded). The direct-register encoding is
         * restricted to this byte opmode; compare Dn's low byte minus Dm's,
         * update N/Z/V/C, and preserve X and both registers. PRM CMP pp. 4-75
         * to 4-76 defines the compare flags; UM Rev. 9.1 Table 8-4 (printed
         * p. 8-4) gives 4(1/0) for byte op<ea>,Dn plus zero Dn EA clocks. */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(4), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        const unsigned source_reg = (unsigned)(*opcode & 7u);
        const unsigned destination_reg = (unsigned)((*opcode >> 9) & 7u);
        const uint8_t source = (uint8_t)cpu->data_registers[source_reg];
        const uint8_t destination = (uint8_t)cpu->data_registers[destination_reg];
        const uint8_t difference = (uint8_t)(destination - source);
        uint16_t flags = (uint16_t)(cpu->sr & (uint16_t)~(SR_N | SR_Z | SR_V | SR_C));
        if (difference == 0u) flags = (uint16_t)(flags | SR_Z);
        if ((difference & UINT8_C(0x80)) != 0u) flags = (uint16_t)(flags | SR_N);
        if (((destination ^ source) & (destination ^ difference) & UINT8_C(0x80)) != 0u)
            flags = (uint16_t)(flags | SR_V);
        if (destination < source) flags = (uint16_t)(flags | SR_C);
        cpu->sr = flags;
        *cycles = UINT64_C(4);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0xb028)) {
        /* CMP.B (d16,An),Dn (guest demanded, plan 05-02). The source byte is
         * compared with Dn's low byte; X is preserved and neither operand is
         * changed (PRM section 4 CMP, pp. 4-75 to 4-76). UM Rev. 9.1
         * Table 8-4 p. 8-4 gives CMP byte op<ea>,Dn 4(1/0)+; Table 8-1
         * p. 8-2 gives byte (d16,An) 8(2/0), totaling 12(3/0). Byte accesses
         * are legal at odd effective addresses. */
        uint16_t extension = 0u;
        status = fetch_word(cpu, &cursor, &extension);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const unsigned base_register = (unsigned)(*opcode & 7u);
        const unsigned destination_register = (unsigned)((*opcode >> 9) & 7u);
        const uint32_t address = cpu->address_registers[base_register] +
                                 sign_extend_word(extension);
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(12), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint8_t source = 0u;
        status = read_byte(cpu, address, &source);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint8_t destination =
            (uint8_t)cpu->data_registers[destination_register];
        const uint8_t difference = (uint8_t)(destination - source);
        uint16_t flags = (uint16_t)(cpu->sr &
            (uint16_t)~(SR_N | SR_Z | SR_V | SR_C));
        if (difference == 0u) flags = (uint16_t)(flags | SR_Z);
        if ((difference & UINT8_C(0x80)) != 0u)
            flags = (uint16_t)(flags | SR_N);
        if (((destination ^ source) & (destination ^ difference) &
             UINT8_C(0x80)) != 0u)
            flags = (uint16_t)(flags | SR_V);
        if (destination < source) flags = (uint16_t)(flags | SR_C);
        cpu->sr = flags;
        *cycles = UINT64_C(12);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0xb030)) {
        /* CMP.B (d8,An,Xn),Dn (guest demanded, plan 05-02). Admit only the
         * MC68000 brief extension; its index is a signed word or full long,
         * and byte operands have no odd-address exception. CMP byte op<ea>,Dn
         * is 4(1/0)+ and indexed byte source EA is 10(2/0), totaling 14(3/0)
         * (UM Rev. 9.1 Tables 8-4 and 8-1). PRM §2.2.7 defines the brief EA;
         * CMP sets N/Z/V/C from low-byte Dn minus source, preserves X, and
         * leaves both operands unchanged (PRM §4 CMP, pp. 4-75 to 4-76). */
        uint16_t extension = 0u;
        status = fetch_word(cpu, &cursor, &extension);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        if ((extension & UINT16_C(0x0700)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return OWNED_CPU_UNSUPPORTED_OPCODE;
        }
        const unsigned index_register = (unsigned)((extension >> 12) & 7u);
        const unsigned base_register = (unsigned)(*opcode & 7u);
        const unsigned destination_register = (unsigned)((*opcode >> 9) & 7u);
        const uint32_t index_full = (extension & UINT16_C(0x8000)) != 0u
            ? cpu->address_registers[index_register]
            : cpu->data_registers[index_register];
        const uint32_t index = (extension & UINT16_C(0x0800)) != 0u
            ? index_full
            : sign_extend_word(index_full);
        const uint32_t address = cpu->address_registers[base_register] +
                                 sign_extend_byte(extension) +
                                 index;
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(14), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint8_t source = 0u;
        status = read_byte(cpu, address, &source);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint8_t destination =
            (uint8_t)cpu->data_registers[destination_register];
        const uint8_t difference = (uint8_t)(destination - source);
        uint16_t flags = (uint16_t)(cpu->sr &
            (uint16_t)~(SR_N | SR_Z | SR_V | SR_C));
        if (difference == 0u) flags = (uint16_t)(flags | SR_Z);
        if ((difference & UINT8_C(0x80)) != 0u)
            flags = (uint16_t)(flags | SR_N);
        if (((destination ^ source) & (destination ^ difference) &
             UINT8_C(0x80)) != 0u)
            flags = (uint16_t)(flags | SR_V);
        if (destination < source) flags = (uint16_t)(flags | SR_C);
        cpu->sr = flags;
        *cycles = UINT64_C(14);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0xb070)) {
        /* CMP.W (d8,An,Xn),Dn (guest demanded, plan 05-02). Admit only the
         * MC68000 brief extension form; bits 10-8 are reserved in this
         * profile. The indexed source EA adds 10(2/0) clocks to CMP.W's
         * 4(1/0), for 14(3/0) total (UM Rev. 9.1 Tables 8-1 and 8-4).
         * PRM §2.2.7 defines signed d8 plus word/long index. CMP updates
         * N/Z/V/C from low-word Dn minus the fetched word, preserves X, and
         * leaves both registers unchanged (PRM §4 CMP, pp. 4-75 to 4-76). */
        uint16_t extension = 0u;
        status = fetch_word(cpu, &cursor, &extension);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        if ((extension & UINT16_C(0x0700)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return OWNED_CPU_UNSUPPORTED_OPCODE;
        }
        const unsigned index_register = (unsigned)((extension >> 12) & 7u);
        const unsigned base_register = (unsigned)(*opcode & 7u);
        const unsigned destination_register = (unsigned)((*opcode >> 9) & 7u);
        const uint32_t index_full = (extension & UINT16_C(0x8000)) != 0u
            ? cpu->address_registers[index_register]
            : cpu->data_registers[index_register];
        const uint32_t index = (extension & UINT16_C(0x0800)) != 0u
            ? index_full
            : sign_extend_word(index_full);
        const uint32_t address = cpu->address_registers[base_register] +
                                 sign_extend_byte(extension) +
                                 index;
        if ((address & UINT32_C(1)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             address, 0, 1);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(14), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint16_t source = 0u;
        status = read_word(cpu, address, &source);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint16_t destination =
            (uint16_t)cpu->data_registers[destination_register];
        const uint16_t difference = (uint16_t)(destination - source);
        uint16_t flags = (uint16_t)(cpu->sr &
            (uint16_t)~(SR_N | SR_Z | SR_V | SR_C));
        if (difference == 0u) flags = (uint16_t)(flags | SR_Z);
        if ((difference & UINT16_C(0x8000)) != 0u)
            flags = (uint16_t)(flags | SR_N);
        if (((destination ^ source) & (destination ^ difference) &
             UINT16_C(0x8000)) != 0u) flags = (uint16_t)(flags | SR_V);
        if (destination < source) flags = (uint16_t)(flags | SR_C);
        cpu->sr = flags;
        *cycles = UINT64_C(14);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0xb040)) {
        /* CMP.W Dn,Dn: Motorola/NXP M68000 User's Manual Rev. 9.1,
         * Table 8-4 (printed p. 8-4), CMP word op<ea>,Dn with Dn direct: 4(1/0).
         * CMP subtracts for flags and never writes the destination. */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(4), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        const unsigned source_reg = (unsigned)(*opcode & 7u);
        const unsigned destination_reg = (unsigned)((*opcode >> 9) & 7u);
        const uint16_t source = (uint16_t)cpu->data_registers[source_reg];
        const uint16_t destination = (uint16_t)cpu->data_registers[destination_reg];
        const uint16_t difference = (uint16_t)(destination - source);
        uint16_t flags = (uint16_t)(cpu->sr & (uint16_t)~(SR_N | SR_Z | SR_V | SR_C));
        if (difference == 0u) flags = (uint16_t)(flags | SR_Z);
        if ((difference & UINT16_C(0x8000)) != 0u) flags = (uint16_t)(flags | SR_N);
        if (((destination ^ source) & (destination ^ difference) & UINT16_C(0x8000)) != 0u) {
            flags = (uint16_t)(flags | SR_V);
        }
        if (destination < source) flags = (uint16_t)(flags | SR_C);
        cpu->sr = flags;
        *cycles = UINT64_C(4);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0xd148)) {
        /* ADDX.W -(Ay),-(Ax) is a guest-observed memory-to-memory form. The
         * MC68000 PRM ADDX operation uses X as carry-in and makes Z sticky;
         * UM Rev. 9.1 Table 8-11 (printed p. 8-9) specifies 18(3/1). Keep
         * byte, long, and register-direct ADDX encodings unsupported. */
        const unsigned source_register = (unsigned)(*opcode & UINT16_C(7));
        const unsigned destination_register =
            (unsigned)((*opcode >> 9) & UINT16_C(7));
        const uint32_t source_address =
            cpu->address_registers[source_register] - UINT32_C(2);
        if ((source_address & UINT32_C(1)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             source_address, 0, 1);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(18), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        write_address_register(cpu, source_register, source_address);
        uint16_t source = 0u;
        status = read_word(cpu, source_address, &source);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint32_t destination_address =
            cpu->address_registers[destination_register] - UINT32_C(2);
        if ((destination_address & UINT32_C(1)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             destination_address, 0, 0);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        write_address_register(cpu, destination_register, destination_address);
        uint16_t destination = 0u;
        status = read_word(cpu, destination_address, &destination);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint32_t full_sum = (uint32_t)source + (uint32_t)destination +
            ((cpu->sr & SR_X) != 0u ? UINT32_C(1) : UINT32_C(0));
        const uint16_t result = (uint16_t)full_sum;
        uint16_t flags = (uint16_t)(cpu->sr & (uint16_t)~SR_ARITHMETIC_FLAGS);
        if (result == 0u && (cpu->sr & SR_Z) != 0u)
            flags = (uint16_t)(flags | SR_Z);
        if ((result & UINT16_C(0x8000)) != 0u)
            flags = (uint16_t)(flags | SR_N);
        if (((~(source ^ destination) & (destination ^ result)) &
             UINT16_C(0x8000)) != 0u)
            flags = (uint16_t)(flags | SR_V);
        if (full_sum > UINT16_MAX)
            flags = (uint16_t)(flags | SR_C | SR_X);
        status = write_word(cpu, destination_address, result);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        cpu->sr = flags;
        *cycles = UINT64_C(18);
    } else if ((*opcode & UINT16_C(0xf1ff)) == UINT16_C(0xd179)) {
        /* ADD.W Dn,(xxx).L is the next bounded selected-guest memory form.
         * UM Rev. 9.1 Table 8-4 gives Dn-to-memory word ADD 8(1/1)+; Table
         * 8-1 adds 12(3/0) for absolute-long word addressing, for 20(4/1).
         * The destination is read before the word result is written. */
        uint16_t address_high = 0u;
        uint16_t address_low = 0u;
        status = fetch_word(cpu, &cursor, &address_high);
        if (status == OWNED_CPU_OK)
            status = fetch_word(cpu, &cursor, &address_low);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint32_t destination_address =
            ((uint32_t)address_high << 16) | (uint32_t)address_low;
        if ((destination_address & UINT32_C(1)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             destination_address, 0, 1);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(20), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint16_t destination = 0u;
        status = read_word(cpu, destination_address, &destination);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const unsigned source_register =
            (unsigned)((*opcode >> 9) & UINT16_C(7));
        const uint16_t source = (uint16_t)cpu->data_registers[source_register];
        const uint32_t full_sum = (uint32_t)destination + (uint32_t)source;
        const uint16_t result = (uint16_t)full_sum;
        uint16_t flags = (uint16_t)(cpu->sr & (uint16_t)~SR_ARITHMETIC_FLAGS);
        if (result == 0u) flags = (uint16_t)(flags | SR_Z);
        if ((result & UINT16_C(0x8000)) != 0u)
            flags = (uint16_t)(flags | SR_N);
        if (((~(destination ^ source) & (destination ^ result)) &
             UINT16_C(0x8000)) != 0u)
            flags = (uint16_t)(flags | SR_V);
        if (full_sum > UINT16_MAX)
            flags = (uint16_t)(flags | SR_C | SR_X);
        status = write_word(cpu, destination_address, result);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        cpu->sr = flags;
        *cycles = UINT64_C(20);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0x9000)) {
        /* SUB.B Dm,Dn in the bounded selected guest path. This accepts only
         * byte-sized data-register-direct source and destination operands.
         * PRM §4 SUB p. 4-174 specifies destination minus source, X/N/Z/V/C,
         * and borrow behavior. MC68000 UM Rev. 9.1 Table 8-4 p. 8-4 gives
         * SUB byte op<ea>,Dn 4(1/0)+; Dn-direct source adds no EA clocks. */
        const unsigned source_register = (unsigned)(*opcode & UINT16_C(7));
        const unsigned destination_register =
            (unsigned)((*opcode >> 9) & UINT16_C(7));
        const uint8_t source = (uint8_t)cpu->data_registers[source_register];
        const uint32_t destination_full =
            cpu->data_registers[destination_register];
        const uint8_t destination = (uint8_t)destination_full;
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(4), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        const uint8_t result = (uint8_t)((uint16_t)destination -
                                         (uint16_t)source);
        uint16_t flags =
            (uint16_t)(cpu->sr & (uint16_t)~SR_ARITHMETIC_FLAGS);
        if (result == 0u) flags = (uint16_t)(flags | SR_Z);
        if ((result & UINT8_C(0x80)) != 0u)
            flags = (uint16_t)(flags | SR_N);
        if (((destination ^ source) & (destination ^ result) &
             UINT8_C(0x80)) != 0u)
            flags = (uint16_t)(flags | SR_V);
        if (source > destination)
            flags = (uint16_t)(flags | SR_C | SR_X);
        cpu->data_registers[destination_register] =
            (destination_full & UINT32_C(0xffffff00)) | result;
        cpu->sr = flags;
        *cycles = UINT64_C(4);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0x9040)) {
        /* SUB.W Dm,Dn for data-register-direct operands only. Word results
         * replace Dn[15:0] and preserve Dn[31:16]. The MC68000 UM Rev. 9.1
         * Table 8-4 p. 8-4 gives 4(1/0)+; Table 8-1 p. 8-2 adds no clocks
         * for the Dn-direct source EA. */
        const unsigned source_register = (unsigned)(*opcode & UINT16_C(7));
        const unsigned destination_register =
            (unsigned)((*opcode >> 9) & UINT16_C(7));
        const uint16_t source =
            (uint16_t)cpu->data_registers[source_register];
        const uint32_t destination_full =
            cpu->data_registers[destination_register];
        const uint16_t destination = (uint16_t)destination_full;
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(4), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        const uint16_t result = (uint16_t)(destination - source);
        uint16_t flags =
            (uint16_t)(cpu->sr & (uint16_t)~SR_ARITHMETIC_FLAGS);
        if (result == 0u) flags = (uint16_t)(flags | SR_Z);
        if ((result & UINT16_C(0x8000)) != 0u)
            flags = (uint16_t)(flags | SR_N);
        if (((destination ^ source) & (destination ^ result) &
             UINT16_C(0x8000)) != 0u)
            flags = (uint16_t)(flags | SR_V);
        if (source > destination)
            flags = (uint16_t)(flags | SR_C | SR_X);
        cpu->data_registers[destination_register] =
            (destination_full & UINT32_C(0xffff0000)) | result;
        cpu->sr = flags;
        *cycles = UINT64_C(4);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0x9010)) {
        /* SUB.B (An),Dn in the bounded selected guest path. The byte EA may
         * be odd; the result replaces only Dn[7:0], with X/N/Z/V/C updated.
         * PRM §4 SUB p. 4-174 defines destination minus source and borrow
         * flags. MC68000 UM Rev. 9.1 Table 8-4 p. 8-4 gives SUB byte EA-to-Dn
         * 4(1/0)+, and Table 8-1 p. 8-2 adds (An) byte EA 4(1/0), totaling
         * 8(2/0): opcode fetch and one byte operand read. */
        const unsigned source_register = (unsigned)(*opcode & UINT16_C(7));
        const unsigned destination_register =
            (unsigned)((*opcode >> 9) & UINT16_C(7));
        const uint32_t source_address =
            cpu->address_registers[source_register];
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(8), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint8_t source = 0u;
        status = read_byte(cpu, source_address, &source);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const uint32_t destination_full =
            cpu->data_registers[destination_register];
        const uint8_t destination = (uint8_t)destination_full;
        const uint16_t full_difference =
            (uint16_t)((uint16_t)destination - (uint16_t)source);
        const uint8_t result = (uint8_t)full_difference;
        uint16_t flags =
            (uint16_t)(cpu->sr & (uint16_t)~SR_ARITHMETIC_FLAGS);
        if (result == 0u) flags = (uint16_t)(flags | SR_Z);
        if ((result & UINT8_C(0x80)) != 0u)
            flags = (uint16_t)(flags | SR_N);
        if (((destination ^ source) & (destination ^ result) &
             UINT8_C(0x80)) != 0u)
            flags = (uint16_t)(flags | SR_V);
        if (source > destination)
            flags = (uint16_t)(flags | SR_C | SR_X);
        cpu->data_registers[destination_register] =
            (destination_full & UINT32_C(0xffffff00)) | result;
        cpu->sr = flags;
        *cycles = UINT64_C(8);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0xd1b0)) {
        /* ADD.L Dn,(d8,An,Xn) in the bounded selected guest path. This admits
         * only the MC68000 brief extension: bits 10-8 are reserved here and
         * full extensions remain unsupported before operand access. PRM
         * §2.2.7 defines signed d8 plus a word-sign-extended or full-long Dn/An
         * index without scaling; PRM §4 ADD pp. 4-3 to 4-5 defines X/N/Z/V/C.
         * MC68000 UM Rev. 9.1 Table 8-4 p. 8-4 gives ADD.L Dn-to-memory
         * 12(1/2)+; Table 8-1 p. 8-2 adds indexed-long 14(3/0), totaling
         * 26(4/2): opcode, extension and two operand reads, then two writes. */
        uint16_t extension = 0u;
        status = fetch_word(cpu, &cursor, &extension);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        if ((extension & UINT16_C(0x0700)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return OWNED_CPU_UNSUPPORTED_OPCODE;
        }
        const unsigned index_register =
            (unsigned)((extension >> 12) & UINT16_C(7));
        const unsigned base_register = (unsigned)(*opcode & UINT16_C(7));
        const uint32_t index_full = (extension & UINT16_C(0x8000)) != 0u
            ? cpu->address_registers[index_register]
            : cpu->data_registers[index_register];
        const uint32_t index = (extension & UINT16_C(0x0800)) != 0u
            ? index_full
            : sign_extend_word(index_full);
        const uint32_t destination_address =
            cpu->address_registers[base_register] +
            sign_extend_byte((uint8_t)extension) + index;
        if ((destination_address & UINT32_C(1)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             destination_address, 0, 0);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(26), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint16_t destination_high = 0u;
        uint16_t destination_low = 0u;
        status = read_word(cpu, destination_address, &destination_high);
        if (status == OWNED_CPU_OK)
            status = read_word(cpu, destination_address + UINT32_C(2),
                               &destination_low);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const unsigned source_register =
            (unsigned)((*opcode >> 9) & UINT16_C(7));
        const uint32_t destination =
            ((uint32_t)destination_high << 16) | destination_low;
        const uint32_t source = cpu->data_registers[source_register];
        const uint64_t full_sum = (uint64_t)destination + source;
        const uint32_t result = (uint32_t)full_sum;
        uint16_t flags =
            (uint16_t)(cpu->sr & (uint16_t)~SR_ARITHMETIC_FLAGS);
        if (result == 0u) flags = (uint16_t)(flags | SR_Z);
        if ((result & UINT32_C(0x80000000)) != 0u)
            flags = (uint16_t)(flags | SR_N);
        if (((~(destination ^ source) & (destination ^ result)) &
             UINT32_C(0x80000000)) != 0u)
            flags = (uint16_t)(flags | SR_V);
        if (full_sum > UINT32_MAX)
            flags = (uint16_t)(flags | SR_C | SR_X);
        status = write_word(cpu, destination_address,
                            (uint16_t)(result >> 16));
        if (status == OWNED_CPU_OK)
            status = write_word(cpu, destination_address + UINT32_C(2),
                                (uint16_t)result);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        cpu->sr = flags;
        *cycles = UINT64_C(26);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0xd130)) {
        /* ADD.B Dn,(d8,An,Xn), observed in the selected bounded guest path.
         * Accept only the MC68000 brief index extension; bits 10-8 stay
         * reserved and reject full extensions before any operand access.
         * PRM §2.2.7 defines signed d8 plus a sign-extended word or full-long
         * Dn/An index, without scaling; PRM §4 ADD pp. 4-3 to 4-5 defines
         * flags. MC68000 UM Rev. 9.1 Table 8-4 p. 8-4 gives 8(1/1)+ and
         * Table 8-1 p. 8-2 adds indexed-byte 10(2/0), totaling 18(3/1). */
        uint16_t extension = 0u;
        status = fetch_word(cpu, &cursor, &extension);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        if ((extension & UINT16_C(0x0700)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return OWNED_CPU_UNSUPPORTED_OPCODE;
        }
        const unsigned index_register =
            (unsigned)((extension >> 12) & UINT16_C(7));
        const unsigned base_register =
            (unsigned)(*opcode & UINT16_C(7));
        const uint32_t index_full = (extension & UINT16_C(0x8000)) != 0u
            ? cpu->address_registers[index_register]
            : cpu->data_registers[index_register];
        const uint32_t index = (extension & UINT16_C(0x0800)) != 0u
            ? index_full
            : sign_extend_word((uint16_t)index_full);
        const uint32_t destination_address =
            cpu->address_registers[base_register] +
            sign_extend_byte((uint8_t)extension) + index;
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(18), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint8_t destination = 0u;
        status = read_byte(cpu, destination_address, &destination);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        const unsigned source_register =
            (unsigned)((*opcode >> 9) & UINT16_C(7));
        const uint8_t source =
            (uint8_t)cpu->data_registers[source_register];
        const uint16_t full_sum =
            (uint16_t)destination + (uint16_t)source;
        const uint8_t result = (uint8_t)full_sum;
        uint16_t flags =
            (uint16_t)(cpu->sr & (uint16_t)~SR_ARITHMETIC_FLAGS);
        if (result == 0u) flags = (uint16_t)(flags | SR_Z);
        if ((result & UINT8_C(0x80)) != 0u)
            flags = (uint16_t)(flags | SR_N);
        if (((uint8_t)~(destination ^ source) &
             (destination ^ result) & UINT8_C(0x80)) != 0u)
            flags = (uint16_t)(flags | SR_V);
        if (full_sum > UINT8_MAX)
            flags = (uint16_t)(flags | SR_C | SR_X);
        status = write_byte(cpu, destination_address, result);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        cpu->sr = flags;
        *cycles = UINT64_C(18);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0xd080)) {
        /* ADD.L Dm,Dn: opmode 010 admits only a data-register direct source
         * and destination. PRM §4 ADD, pp. 4-4 to 4-6, defines the full-width
         * sum and arithmetic flags; MC68000 UM Rev. 9.1 Table 8-4 p. 8-4
         * gives 6(1/0)+ with footnote ** adding 2 for register direct:
         * 8(1/0). */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(8), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        const unsigned source_reg = (unsigned)(*opcode & 7u);
        const unsigned destination_reg = (unsigned)((*opcode >> 9) & 7u);
        add_long_register(cpu, source_reg, destination_reg);
        *cycles = UINT64_C(8);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0xd040)) {
        /* ADD.W Dm,Dn (guest demanded). This admits word opmode 001 with
         * data-register direct source/destination only. The shared helper
         * preserves Dn's high word and updates X/N/Z/V/C from the low-word
         * sum. PRM ADD pp. 4-4 to 4-6 defines the operation and flags; UM
         * Rev. 9.1 Table 8-4 (printed p. 8-4) gives 4(1/0). */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(4), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        const unsigned source_reg = (unsigned)(*opcode & 7u);
        const unsigned destination_reg = (unsigned)((*opcode >> 9) & 7u);
        add_word_register(cpu, source_reg, destination_reg);
        *cycles = UINT64_C(4);
    } else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0xd1c0)) {
        /* ADDA.L Dm,An (guest demanded): opmode 111, data-register direct
         * source only. The full 32-bit sum replaces An without changing SR.
         * PRM section 4 ADDA, pp. 4-7 to 4-8; UM Rev. 9.1 Table 8-4
         * (printed p. 8-4), footnote **, gives register-direct 8(1/0). */
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(8), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        const unsigned source_reg = (unsigned)(*opcode & 7u);
        const unsigned destination_reg = (unsigned)((*opcode >> 9) & 7u);
        write_address_register(cpu, destination_reg,
            cpu->address_registers[destination_reg] +
            cpu->data_registers[source_reg]);
        *cycles = UINT64_C(8);
    } else if ((*opcode & UINT16_C(0xf1ff)) == UINT16_C(0xd0fc)) {
        /* ADDA.W #<data>,An for the word-immediate source only. The source
         * word is sign-extended before addition to all 32 bits of An; ADDA
         * leaves SR unchanged. PRM §4 ADDA pp. 4-7 to 4-8 specifies the
         * operation and immediate EA. UM Rev. 9.1 Table 8-4 p. 8-4 gives
         * word op<ea>,An as 8(1/0)+; Table 8-1 p. 8-2 adds 4(1/0) for the
         * immediate word, totaling 12(2/0). The ** adjustment is not marked
         * on this row. */
        uint16_t immediate = 0u;
        status = fetch_word(cpu, &cursor, &immediate);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(12), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        const unsigned destination_reg = (unsigned)((*opcode >> 9) & 7u);
        write_address_register(cpu, destination_reg,
            cpu->address_registers[destination_reg] +
            sign_extend_word(immediate));
        *cycles = UINT64_C(12);
    } else if ((*opcode & UINT16_C(0xf1ff)) == UINT16_C(0x90fc)) {
        /* SUBA.W #<data>,An for the word-immediate source only. The source
         * word is sign-extended before subtraction from all 32 bits of An;
         * SUBA leaves SR unchanged. PRM §4 SUBA pp. 4-177 to 4-178 specifies
         * the operation and immediate EA. UM Rev. 9.1 Table 8-4 p. 8-4 gives
         * the SUB byte/word op<ea>,An base as 8(1/0)+; Table 8-1 p. 8-2 adds
         * 4(1/0) for the immediate word, totaling 12(2/0). No ** adjustment
         * is marked on this byte/word row. */
        uint16_t immediate = 0u;
        status = fetch_word(cpu, &cursor, &immediate);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(12), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        const unsigned destination_reg = (unsigned)((*opcode >> 9) & 7u);
        write_address_register(cpu, destination_reg,
            cpu->address_registers[destination_reg] -
            sign_extend_word(immediate));
        *cycles = UINT64_C(12);
    } else if (*opcode == UINT16_C(0x4afc)) {
        /* P01-C-14: candidate capability boundary, not silicon behavior.
         * Successful fetch rejects before exception preflight or bus effects. */
        cpu->fault_pc = instruction_pc;
        cpu->instruction_register = *opcode;
        return OWNED_CPU_UNSUPPORTED_OPCODE;
    } else if (*opcode == UINT16_C(0x4e40)) {
        status = preflight_event(cpu, STEP_INSTRUCTION_EXCEPTION, EXCEPTION_INSTRUCTION_CYCLES, 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        status = enter_short_exception(cpu, 32u, cpu->sr, cursor, 0u);
        if (status != OWNED_CPU_OK) return status;
        *next_pc = cpu->pc;
        *kind = STEP_INSTRUCTION_EXCEPTION;
        *cycles = EXCEPTION_INSTRUCTION_CYCLES;
        return OWNED_CPU_OK;
    } else if ((*opcode & UINT16_C(0xfff8)) == UINT16_C(0x46d8)) {
        /* MOVE.W (An)+,SR (guest-observed, plan 05-02 task 2). On MC68000
         * this operation is privileged; user mode takes vector 8 before EA
         * access or postincrement. In supervisor mode the word is read before
         * An advances by two, then its implemented SR bits take effect (PRM
         * MOVE to SR, section 6, p. 6-19; section 2.2.4, p. 2-6). UM Rev. 9.1
         * Table 8-12 p. 8-10 gives 12(2/0)+, and Table 8-1 p. 8-2 adds 4
         * clocks for postincrement. The core omits the manual's prefetch read,
         * so its bus count is opcode plus operand word. */
        if ((cpu->sr & SR_S) == 0u) {
            status = preflight_event(cpu, STEP_INSTRUCTION_EXCEPTION,
                                     EXCEPTION_INSTRUCTION_CYCLES, 1u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_short_exception(cpu, 8u, cpu->sr,
                                           instruction_pc, 0u);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_INSTRUCTION_EXCEPTION;
            *cycles = EXCEPTION_INSTRUCTION_CYCLES;
            return OWNED_CPU_OK;
        }
        const unsigned source_register = (unsigned)(*opcode & 7u);
        const uint32_t address = cpu->address_registers[source_register];
        if ((address & UINT32_C(1)) != 0u) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            status = preflight_event(cpu, STEP_ADDRESS_EXCEPTION,
                                     EXCEPTION_ADDRESS_ERROR_CYCLES, 0u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_address_exception(cpu, instruction_pc, *opcode,
                                             address, 0, 1);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_ADDRESS_EXCEPTION;
            *cycles = EXCEPTION_ADDRESS_ERROR_CYCLES;
            return OWNED_CPU_OK;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(16), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint16_t source_status = 0u;
        status = read_word(cpu, address, &source_status);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        write_address_register(cpu, source_register, address + UINT32_C(2));
        set_supervisor_status(cpu,
                              (uint16_t)(source_status & SR_IMPLEMENTED_MASK));
        *cycles = UINT64_C(16);
    } else if (*opcode == UINT16_C(0x46fc)) {
        if ((cpu->sr & SR_S) == 0u) {
            status = preflight_event(cpu, STEP_INSTRUCTION_EXCEPTION, EXCEPTION_INSTRUCTION_CYCLES, 1u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_short_exception(cpu, 8u, cpu->sr, instruction_pc, 0u);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_INSTRUCTION_EXCEPTION;
            *cycles = EXCEPTION_INSTRUCTION_CYCLES;
            return OWNED_CPU_OK;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(12), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint16_t immediate_sr = 0u;
        status = fetch_word(cpu, &cursor, &immediate_sr);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        set_supervisor_status(cpu, immediate_sr);
        *cycles = UINT64_C(12);
    } else if (*opcode == UINT16_C(0x4e72)) {
        if ((cpu->sr & SR_S) == 0u) {
            status = preflight_event(cpu, STEP_INSTRUCTION_EXCEPTION, EXCEPTION_INSTRUCTION_CYCLES, 1u, 0u);
            if (status != OWNED_CPU_OK) return status;
            status = enter_short_exception(cpu, 8u, cpu->sr, instruction_pc, 0u);
            if (status != OWNED_CPU_OK) return status;
            *next_pc = cpu->pc;
            *kind = STEP_INSTRUCTION_EXCEPTION;
            *cycles = EXCEPTION_INSTRUCTION_CYCLES;
            return OWNED_CPU_OK;
        }
        status = preflight_event(cpu, STEP_INSTRUCTION, UINT64_C(4), 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        uint16_t immediate_sr = 0u;
        status = fetch_word(cpu, &cursor, &immediate_sr);
        if (status != OWNED_CPU_OK) {
            cpu->fault_pc = instruction_pc;
            cpu->instruction_register = *opcode;
            return status;
        }
        set_supervisor_status(cpu, immediate_sr);
        cpu->stopped = 1u;
        *cycles = UINT64_C(4);
    } else if (((*opcode & UINT16_C(0xffc0)) == UINT16_C(0x0a00) ||
                (*opcode & UINT16_C(0xffc0)) == UINT16_C(0x0a80)) &&
               ((*opcode >> 3) & 7u) == 7u && (*opcode & 7u) >= 5u) {
        /* These observed EORI.B/EORI.L destination encodings are invalid on MC68000:
         * User's Manual Rev. 9.1 §6.3.6 selects illegal-instruction vector 4;
         * Table 6-2 (p. 6-7) places it at offset 0x10. The group-1 short frame
         * stores the unexecuted instruction PC and old SR on SSP (§§6.2.4-5).
         * Table 8-14 (p. 8-11) gives 34(4/3). Other
         * unsupported encodings remain fail-closed until classified. */
        status = preflight_event(cpu, STEP_INSTRUCTION_EXCEPTION, EXCEPTION_INSTRUCTION_CYCLES, 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        status = enter_short_exception(cpu, 4u, cpu->sr, instruction_pc, 0u);
        if (status != OWNED_CPU_OK) return status;
        *next_pc = cpu->pc;
        *kind = STEP_INSTRUCTION_EXCEPTION;
        *cycles = EXCEPTION_INSTRUCTION_CYCLES;
        return OWNED_CPU_OK;
    } else if ((*opcode & UINT16_C(0xf000)) == UINT16_C(0xa000)) {
        /* The MC68000 reserves the A-line range for unimplemented instructions
         * and enters the distinct Line 1010 Emulator vector. NXP PRM Table B-1
         * p. B-2 assigns vector 10 / offset $28; UM Rev. 9.1 §6.3.6 p. 6-15
         * describes the range and separate vector. The group-1 short frame
         * and 34-clock timing follow the illegal-instruction exception path
         * (UM §§6.2.4–6.2.5 and Table 8-14 p. 8-11); the manual does not list
         * Line-A timing separately, so this timing is an explicit inference. */
        status = preflight_event(cpu, STEP_INSTRUCTION_EXCEPTION,
                                 EXCEPTION_INSTRUCTION_CYCLES, 1u, 0u);
        if (status != OWNED_CPU_OK) return status;
        status = enter_short_exception(cpu, 10u, cpu->sr,
                                       instruction_pc, 0u);
        if (status != OWNED_CPU_OK) return status;
        *next_pc = cpu->pc;
        *kind = STEP_INSTRUCTION_EXCEPTION;
        *cycles = EXCEPTION_INSTRUCTION_CYCLES;
        return OWNED_CPU_OK;
    } else {
        cpu->fault_pc = instruction_pc;
        cpu->instruction_register = *opcode;
        return OWNED_CPU_UNSUPPORTED_OPCODE;
    }

    if (*opcode != UINT16_C(0x4e73)) *next_pc = cursor;
    cpu->fault_pc = 0u;
    cpu->instruction_register = *opcode;
    return OWNED_CPU_OK;
}

owned_cpu_status owned_cpu_create(uint32_t model, owned_cpu_bus bus,
                                  owned_cpu_allocator allocator, owned_cpu **out_cpu) {
    if (out_cpu == NULL) {
        return OWNED_CPU_INVALID_ARGUMENT;
    }
    *out_cpu = NULL;
    if (model != OWNED_CPU_MODEL_MC68000) {
        return OWNED_CPU_UNSUPPORTED_MODEL;
    }
    if (bus.read16 == NULL || bus.write16 == NULL || allocator.allocate == NULL ||
        allocator.release == NULL) {
        return OWNED_CPU_INVALID_ARGUMENT;
    }
    owned_cpu *cpu = allocator.allocate(allocator.userdata, sizeof(*cpu));
    if (cpu == NULL) {
        return OWNED_CPU_ALLOCATION_FAILURE;
    }
    memset(cpu, 0, sizeof(*cpu));
    cpu->bus = bus;
    cpu->allocator = allocator;
    *out_cpu = cpu;
    return OWNED_CPU_OK;
}

void owned_cpu_destroy(owned_cpu *cpu) {
    if (cpu != NULL && cpu->active == 0u) {
        owned_cpu_allocator allocator = cpu->allocator;
        allocator.release(allocator.userdata, cpu);
    }
}

owned_cpu_status owned_cpu_reset(owned_cpu *cpu) {
    if (cpu == NULL || cpu->active != 0u) {
        return OWNED_CPU_INVALID_ARGUMENT;
    }
    cpu->ready = 0u;
    cpu->faulted = 0u;
    memset(cpu->data_registers, 0, sizeof(cpu->data_registers));
    memset(cpu->address_registers, 0, sizeof(cpu->address_registers));
    cpu->pc = 0u;
    cpu->previous_pc = 0u;
    cpu->usp = 0u;
    cpu->ssp = 0u;
    cpu->fault_pc = 0u;
    cpu->sr = 0u;
    cpu->instruction_register = 0u;
    cpu->stopped = 0u;
    cpu->irq_level = 0u;
    cpu->irq7_pending = 0u;
    cpu->instructions = 0u;
    cpu->instruction_cycles = 0u;
    cpu->reset_cycles = 0u;
    cpu->exception_cycles = 0u;
    cpu->idle_cycles = 0u;
    cpu->total_cycles = 0u;
    cpu->reset_signal_events = 0u;
    cpu->last_exception_vector = 0u;
    cpu->reset_pending = 0u;

    uint16_t vectors[4] = {0u, 0u, 0u, 0u};
    cpu->active = 1u;
    owned_cpu_status status = OWNED_CPU_OK;
    for (unsigned index = 0u; index < 4u; ++index) {
        status = read_word(cpu, index * UINT32_C(2), &vectors[index]);
        if (status != OWNED_CPU_OK) {
            break;
        }
    }
    cpu->active = 0u;
    if (status != OWNED_CPU_OK) {
        return status;
    }

    cpu->ssp = ((uint32_t)vectors[0] << 16) | (uint32_t)vectors[1];
    cpu->address_registers[7] = cpu->ssp;
    cpu->pc = ((uint32_t)vectors[2] << 16) | (uint32_t)vectors[3];
    cpu->previous_pc = cpu->pc;
    cpu->sr = UINT16_C(0x2700);
    cpu->reset_cycles = RESET_EVENT_CYCLES;
    if ((cpu->ssp & 1u) != 0u || (cpu->pc & 1u) != 0u) {
        return OWNED_CPU_ADDRESS_ERROR;
    }
    cpu->ready = 1u;
    cpu->reset_pending = 1u;
    return OWNED_CPU_OK;
}

owned_cpu_run_result owned_cpu_run(owned_cpu *cpu, uint64_t cycle_budget) {
    owned_cpu_run_result result;
    memset(&result, 0, sizeof(result));
    result.reason = OWNED_CPU_INVALID_ARGUMENT;
    result.requested_cycles = cycle_budget;
    if (cpu == NULL || cpu->active != 0u || cycle_budget > OWNED_CPU_MAX_CYCLE_BUDGET) {
        return result;
    }
    result.pc = cpu->pc;
    if (cpu->faulted != 0u) {
        result.reason = OWNED_CPU_HOST_FAULT;
        return result;
    }
    if (cpu->ready == 0u) {
        return result;
    }
    if (cpu->fetch_trace_run_sequence != UINT64_MAX)
        ++cpu->fetch_trace_run_sequence;
    if (cycle_budget == 0u) {
        result.reason = OWNED_CPU_BUDGET;
        return result;
    }
    result.reason = OWNED_CPU_BUDGET;
    cpu->active = 1u;
    if (cpu->reset_pending != 0u) {
        if (!accounting_can_add(cpu, 0u, 0u, 0u, 0u, RESET_EVENT_CYCLES, 0u)) {
            result.reason = OWNED_CPU_COUNTER_OVERFLOW;
            cpu->active = 0u;
            return result;
        }
        cpu->reset_pending = 0u;
        result.elapsed_cycles = RESET_EVENT_CYCLES;
        cpu->total_cycles += RESET_EVENT_CYCLES;
    }
    while (result.elapsed_cycles < cycle_budget) {
        cpu->bus_cycles = 0u;
        unsigned level = cpu->irq_level;
        unsigned mask = (unsigned)((cpu->sr & SR_INTERRUPT_MASK) >> 8);
        int irq7 = cpu->irq7_pending != 0u || (level == 7u && mask < 7u);
        if (irq7 != 0 || (level >= 1u && level <= 6u && level > mask)) {
            unsigned accepted_level = irq7 != 0 ? 7u : level;
            uint64_t irq_cycles = EXCEPTION_IRQ_CYCLES;
            if (!accounting_can_add(cpu, 0u, 0u, irq_cycles, 0u, irq_cycles, 0u)) {
                result.reason = OWNED_CPU_COUNTER_OVERFLOW;
                break;
            }
            uint16_t old_sr = cpu->sr;
            uint32_t saved_pc = cpu->pc;
            owned_cpu_status irq_status = enter_short_exception(
                cpu, 24u + accepted_level, old_sr, saved_pc, accepted_level);
            if (irq_status != OWNED_CPU_OK) {
                result.reason = irq_status;
                break;
            }
            if (accepted_level == 7u) cpu->irq7_pending = 0u;
            cpu->exception_cycles += irq_cycles;
            cpu->total_cycles += irq_cycles;
            result.elapsed_cycles += irq_cycles;
            result.pc = cpu->pc;
            result.reason = OWNED_CPU_BUDGET;
            continue;
        }
        if (cpu->stopped != 0u) {
            uint64_t idle = cycle_budget - result.elapsed_cycles;
            if (!accounting_can_add(cpu, 0u, 0u, 0u, idle, idle, 0u)) {
                result.reason = OWNED_CPU_COUNTER_OVERFLOW;
                break;
            }
            cpu->idle_cycles += idle;
            cpu->total_cycles += idle;
            result.elapsed_cycles += idle;
            result.reason = OWNED_CPU_STOPPED;
            break;
        }
        uint64_t step_cycles = 0u;
        uint32_t next_pc = cpu->pc;
        uint16_t opcode = 0u;
        step_kind kind = STEP_INSTRUCTION;
        owned_cpu_status status = execute_one(cpu, &next_pc, &opcode, &step_cycles, &kind);
        if (status != OWNED_CPU_OK) {
            result.reason = status;
            result.fault_pc = cpu->fault_pc;
            result.instruction_register = cpu->instruction_register;
            break;
        }
        uint32_t old_pc = cpu->pc;
        if (kind == STEP_INSTRUCTION) cpu->previous_pc = old_pc;
        cpu->pc = next_pc;
        if (kind != STEP_ADDRESS_EXCEPTION) {
            cpu->instructions++;
            result.instructions++;
        }
        if (kind == STEP_INSTRUCTION) cpu->instruction_cycles += step_cycles;
        else cpu->exception_cycles += step_cycles;
        cpu->total_cycles += step_cycles;
        result.elapsed_cycles += step_cycles;
        result.pc = cpu->pc;
        result.instruction_register = opcode;
        if (kind == STEP_ADDRESS_EXCEPTION) result.fault_pc = cpu->fault_pc;
        result.reason = cpu->stopped != 0u ? OWNED_CPU_STOPPED : OWNED_CPU_BUDGET;
    }
    cpu->active = 0u;
    result.pc = cpu->pc;
    if (result.elapsed_cycles > cycle_budget) {
        result.overshoot_cycles = result.elapsed_cycles - cycle_budget;
    }
    return result;
}

uint64_t owned_cpu_current_bus_cycles(const owned_cpu *cpu) {
    return cpu != NULL && cpu->active != 0u ? cpu->bus_cycles : 0u;
}

owned_cpu_status owned_cpu_set_irq(owned_cpu *cpu, unsigned level) {
    if (cpu == NULL || cpu->active != 0u || level > 7u) {
        return OWNED_CPU_INVALID_ARGUMENT;
    }
    if (cpu->faulted != 0u) {
        return OWNED_CPU_HOST_FAULT;
    }
    if (cpu->ready == 0u) {
        return OWNED_CPU_INVALID_ARGUMENT;
    }
    if (cpu->irq_level < 7u && level == 7u) {
        cpu->irq7_pending = 1u;
    }
    cpu->irq_level = (uint8_t)level;
    return OWNED_CPU_OK;
}

uint32_t owned_cpu_current_instruction_pc(const owned_cpu *cpu) {
    if (cpu == NULL || cpu->ready == 0u) {
        return 0u;
    }
    /* While executing, cpu->pc still holds the instruction start: the run loop
     * assigns next_pc only after execute_one returns and moves the old value to
     * previous_pc. */
    return cpu->active != 0u ? cpu->pc : cpu->previous_pc;
}

owned_cpu_status owned_cpu_observe(const owned_cpu *cpu, owned_cpu_observation *out) {
    if (cpu == NULL || out == NULL || cpu->active != 0u) {
        return OWNED_CPU_INVALID_ARGUMENT;
    }
    if (cpu->faulted != 0u) {
        return OWNED_CPU_HOST_FAULT;
    }
    if (cpu->ready == 0u) {
        return OWNED_CPU_INVALID_ARGUMENT;
    }
    memset(out, 0, sizeof(*out));
    memcpy(out->data_registers, cpu->data_registers, sizeof(out->data_registers));
    memcpy(out->address_registers, cpu->address_registers, sizeof(out->address_registers));
    out->pc = cpu->pc;
    out->previous_pc = cpu->previous_pc;
    out->usp = cpu->usp;
    out->ssp = cpu->ssp;
    out->sr = cpu->sr;
    out->stopped = cpu->stopped;
    out->irq_level = cpu->irq_level;
    out->irq7_pending = cpu->irq7_pending;
    out->reset_pending = cpu->reset_pending;
    out->last_exception_vector = cpu->last_exception_vector;
    out->instructions = cpu->instructions;
    out->instruction_cycles = cpu->instruction_cycles;
    out->reset_cycles = cpu->reset_cycles;
    out->exception_cycles = cpu->exception_cycles;
    out->idle_cycles = cpu->idle_cycles;
    out->total_cycles = cpu->total_cycles;
    out->reset_signal_events = cpu->reset_signal_events;
    return OWNED_CPU_OK;
}

owned_cpu_status owned_cpu_copy_fetch_trace(
    const owned_cpu *cpu, owned_cpu_fetch_trace_event *events,
    size_t capacity, size_t *out_count) {
    if (cpu == NULL || out_count == NULL || (capacity != 0u && events == NULL) ||
        cpu->active != 0u || capacity < cpu->fetch_trace_count) {
        return OWNED_CPU_INVALID_ARGUMENT;
    }
    const size_t oldest = (cpu->fetch_trace_next + OWNED_CPU_FETCH_TRACE_CAPACITY -
                           cpu->fetch_trace_count) % OWNED_CPU_FETCH_TRACE_CAPACITY;
    for (size_t index = 0u; index < cpu->fetch_trace_count; ++index) {
        events[index] = cpu->fetch_trace[(oldest + index) %
                                         OWNED_CPU_FETCH_TRACE_CAPACITY];
    }
    *out_count = cpu->fetch_trace_count;
    return OWNED_CPU_OK;
}

#ifdef OWNED_CPU_TEST_HOOKS
_Static_assert(sizeof(owned_cpu_state) <= UINT32_MAX,
               "private state record size must fit its fixed header");
_Static_assert(sizeof(OWNED_CPU_STATE_CORE_IDENTITY_SHA256) == 65u,
               "private state identity must be one full SHA-256 hex digest");

static void state_from_cpu(const owned_cpu *cpu, owned_cpu_state *state) {
    state->size = (uint32_t)sizeof(*state);
    state->version = OWNED_CPU_STATE_VERSION;
    memcpy(state->core_identity, OWNED_CPU_STATE_CORE_IDENTITY_SHA256,
           sizeof(state->core_identity));
    state->present_fields = OWNED_CPU_STATE_REQUIRED_FIELDS;
    for (unsigned index = 0u; index < 8u; ++index) {
        state->data_registers[index] = cpu->data_registers[index];
        state->address_registers[index] = cpu->address_registers[index];
    }
    state->pc = cpu->pc;
    state->previous_pc = cpu->previous_pc;
    state->usp = cpu->usp;
    state->ssp = cpu->ssp;
    state->fault_pc = cpu->fault_pc;
    state->sr = cpu->sr;
    state->instruction_register = cpu->instruction_register;
    state->stopped = cpu->stopped;
    state->irq_level = cpu->irq_level;
    state->irq7_pending = cpu->irq7_pending;
    state->reset_pending = cpu->reset_pending;
    state->last_exception_vector = cpu->last_exception_vector;
    state->instructions = cpu->instructions;
    state->instruction_cycles = cpu->instruction_cycles;
    state->reset_cycles = cpu->reset_cycles;
    state->exception_cycles = cpu->exception_cycles;
    state->idle_cycles = cpu->idle_cycles;
    state->total_cycles = cpu->total_cycles;
    state->reset_signal_events = cpu->reset_signal_events;
}

static void state_copy_named(const owned_cpu_state *source, owned_cpu_state *target) {
    target->size = source->size;
    target->version = source->version;
    memcpy(target->core_identity, source->core_identity, sizeof(target->core_identity));
    target->present_fields = source->present_fields;
    for (unsigned index = 0u; index < 8u; ++index) {
        target->data_registers[index] = source->data_registers[index];
        target->address_registers[index] = source->address_registers[index];
    }
    target->pc = source->pc;
    target->previous_pc = source->previous_pc;
    target->usp = source->usp;
    target->ssp = source->ssp;
    target->fault_pc = source->fault_pc;
    target->sr = source->sr;
    target->instruction_register = source->instruction_register;
    target->stopped = source->stopped;
    target->irq_level = source->irq_level;
    target->irq7_pending = source->irq7_pending;
    target->reset_pending = source->reset_pending;
    target->last_exception_vector = source->last_exception_vector;
    target->instructions = source->instructions;
    target->instruction_cycles = source->instruction_cycles;
    target->reset_cycles = source->reset_cycles;
    target->exception_cycles = source->exception_cycles;
    target->idle_cycles = source->idle_cycles;
    target->total_cycles = source->total_cycles;
    target->reset_signal_events = source->reset_signal_events;
}

static int state_counter_sum(const owned_cpu_state *state, uint64_t *sum) {
    uint64_t value = state->reset_pending != 0u ? 0u : RESET_EVENT_CYCLES;
    const uint64_t counters[] = {
        state->instruction_cycles, state->exception_cycles, state->idle_cycles};
    for (size_t index = 0u; index < sizeof(counters) / sizeof(counters[0]); ++index) {
        if (value > UINT64_MAX - counters[index]) return 0;
        value += counters[index];
    }
    *sum = value;
    return 1;
}

static int state_instruction_count_valid(const owned_cpu_state *state) {
    if (state->instruction_cycles != 0u && state->instructions == 0u) return 0;
    if (state->instruction_cycles > UINT64_MAX - state->exception_cycles) return 0;
    uint64_t counted_instruction_cycles =
        state->instruction_cycles + state->exception_cycles;
    return state->instructions <=
           counted_instruction_cycles / MINIMUM_COUNTED_INSTRUCTION_CYCLES;
}

static int state_valid(const owned_cpu_state *state) {
    if (state->size != (uint32_t)sizeof(*state) ||
        state->version != OWNED_CPU_STATE_VERSION ||
        memcmp(state->core_identity, OWNED_CPU_STATE_CORE_IDENTITY_SHA256,
               sizeof(state->core_identity)) != 0 ||
        state->present_fields != OWNED_CPU_STATE_REQUIRED_FIELDS) {
        return 0;
    }
    if (state->stopped > 1u || state->irq7_pending > 1u ||
        state->reset_pending > 1u || state->irq_level > 7u ||
        state->reset_cycles != RESET_EVENT_CYCLES) {
        return 0;
    }
    uint32_t active_stack = (state->sr & SR_S) != 0u ? state->ssp : state->usp;
    /* Preserve guest-reachable odd addresses; execution reports deferred faults. */
    if (state->address_registers[7] != active_stack) {
        return 0;
    }
    uint64_t expected_total = 0u;
    if (!state_counter_sum(state, &expected_total) ||
        state->total_cycles != expected_total) {
        return 0;
    }
    if (!state_instruction_count_valid(state)) return 0;
    if (state->reset_pending != 0u &&
        (state->instructions != 0u || state->instruction_cycles != 0u ||
         state->exception_cycles != 0u || state->idle_cycles != 0u ||
         state->total_cycles != 0u || state->reset_signal_events != 0u)) {
        return 0;
    }
    return 1;
}

owned_cpu_status owned_cpu_capture_state(const owned_cpu *cpu, owned_cpu_state *out_state) {
    if (cpu == NULL || out_state == NULL || cpu->active != 0u) {
        return OWNED_CPU_INVALID_ARGUMENT;
    }
    if (cpu->faulted != 0u) return OWNED_CPU_HOST_FAULT;
    if (cpu->ready == 0u) return OWNED_CPU_INVALID_ARGUMENT;
    owned_cpu_state candidate;
    state_from_cpu(cpu, &candidate);
    if (!state_valid(&candidate)) return OWNED_CPU_INVALID_ARGUMENT;
    state_copy_named(&candidate, out_state);
    return OWNED_CPU_OK;
}

owned_cpu_status owned_cpu_restore_state(owned_cpu *cpu, const owned_cpu_state *state) {
    if (cpu == NULL || state == NULL || cpu->active != 0u) {
        return OWNED_CPU_INVALID_ARGUMENT;
    }
    if (cpu->faulted != 0u) return OWNED_CPU_HOST_FAULT;

    /* Read the fixed header first, then stage every member by name. The record
     * is an in-process fixed-size object; size/version reject incompatible
     * instances but do not make an arbitrary byte buffer safe to parse. */
    if (state->size != (uint32_t)sizeof(*state)) return OWNED_CPU_INVALID_ARGUMENT;
    owned_cpu_state candidate;
    state_copy_named(state, &candidate);
    if (!state_valid(&candidate)) return OWNED_CPU_INVALID_ARGUMENT;

    for (unsigned index = 0u; index < 8u; ++index) {
        cpu->data_registers[index] = candidate.data_registers[index];
        cpu->address_registers[index] = candidate.address_registers[index];
    }
    cpu->pc = candidate.pc;
    cpu->previous_pc = candidate.previous_pc;
    cpu->usp = candidate.usp;
    cpu->ssp = candidate.ssp;
    cpu->fault_pc = candidate.fault_pc;
    cpu->sr = candidate.sr;
    cpu->instruction_register = candidate.instruction_register;
    cpu->stopped = candidate.stopped;
    cpu->irq_level = candidate.irq_level;
    cpu->irq7_pending = candidate.irq7_pending;
    cpu->reset_pending = candidate.reset_pending;
    cpu->last_exception_vector = candidate.last_exception_vector;
    cpu->instructions = candidate.instructions;
    cpu->instruction_cycles = candidate.instruction_cycles;
    cpu->reset_cycles = candidate.reset_cycles;
    cpu->exception_cycles = candidate.exception_cycles;
    cpu->idle_cycles = candidate.idle_cycles;
    cpu->total_cycles = candidate.total_cycles;
    cpu->reset_signal_events = candidate.reset_signal_events;
    cpu->ready = 1u;
    return OWNED_CPU_OK;
}

owned_cpu_status owned_cpu_test_seed_data_register(owned_cpu *cpu, unsigned reg,
                                                    uint32_t value) {
    if (cpu == NULL || cpu->active != 0u || cpu->ready == 0u || reg > 7u) {
        return OWNED_CPU_INVALID_ARGUMENT;
    }
    if (cpu->faulted != 0u) {
        return OWNED_CPU_HOST_FAULT;
    }
    cpu->data_registers[reg] = value;
    return OWNED_CPU_OK;
}

owned_cpu_status owned_cpu_test_seed_execution_state(owned_cpu *cpu, uint16_t sr,
                                                      uint32_t usp, uint32_t ssp,
                                                      uint32_t pc) {
    if (cpu == NULL || cpu->active != 0u || cpu->ready == 0u) {
        return OWNED_CPU_INVALID_ARGUMENT;
    }
    if (cpu->faulted != 0u) return OWNED_CPU_HOST_FAULT;
    cpu->sr = sr;
    cpu->usp = usp;
    cpu->ssp = ssp;
    cpu->address_registers[7] = (sr & SR_S) != 0u ? ssp : usp;
    cpu->pc = pc;
    cpu->previous_pc = pc;
    cpu->stopped = 0u;
    return OWNED_CPU_OK;
}

owned_cpu_status owned_cpu_test_seed_counters(owned_cpu *cpu, uint64_t instructions,
                                               uint64_t instruction_cycles,
                                               uint64_t exception_cycles,
                                               uint64_t idle_cycles,
                                               uint64_t total_cycles) {
    if (cpu == NULL || cpu->active != 0u || cpu->ready == 0u) {
        return OWNED_CPU_INVALID_ARGUMENT;
    }
    if (cpu->faulted != 0u) return OWNED_CPU_HOST_FAULT;
    cpu->instructions = instructions;
    cpu->instruction_cycles = instruction_cycles;
    cpu->exception_cycles = exception_cycles;
    cpu->idle_cycles = idle_cycles;
    cpu->total_cycles = total_cycles;
    return OWNED_CPU_OK;
}
#endif
