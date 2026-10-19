# Owned MC68000 implemented subset

## Exception-entry baseline correction — 2026-10-12

Plan 05-18 sets the exception-entry clocks to the MC68000 16-bit-bus values of
Motorola/NXP M68000 User's Manual Rev. 9.1 Section 8, Table 8-14 (printed
p. 8-11): reset 40, autovector interrupt 44 (the table assumes a 4-clock
interrupt acknowledge), address/bus error 50, and illegal instruction,
privilege violation and TRAP 34 clocks. Section 7 / Table 7-15 (64, 72, 94,
62) is the 8-bit-bus table and was the wrong attribution in the section
below. This is an intentional baseline change under AGENTS.md; the changed
expectations are listed in [`ORACLE.md`](../../tests/owned_cpu/ORACLE.md).
Only clocks are modeled; the table's read/write bus-cycle counts are not core
counters. The subset, admitted encodings and fail-closed behavior are
unchanged, and the cycle figures stated elsewhere in this document are the
Table 8-14 values.

## MC68000 exception timing correction — 2026-10-09 (superseded 2026-10-12, see above)

Superseded: the Table 7-15 values in this paragraph are the 8-bit-bus numbers.
Preserved as provenance only.

For the MC68000 contract, use the MC68000 column in the Motorola/NXP User's
Manual Rev. 9.1 Table 7-15 (printed p. 7-11): reset 64 clocks, autovector IRQ
72, address/bus error 94, and illegal instruction, privilege violation, and
TRAP 62 clocks. Table 8 timing values refer to a different processor variant
and do not define this MC68000 contract. The explicit vector-4 subset handles
only the observed reserved byte and long EORI destination encodings reached by
the selected fixture; other unsupported instructions remain fail-closed. See
[`ORACLE.md`](../../tests/owned_cpu/ORACLE.md) for the focused vectors.

Status: **admitted for the bounded Phase 01 diagnostic subset**.
This is a private authored C17 experiment for a narrow, manual-derived set of
MC68000 behaviors. It is not a complete CPU implementation or a Neo Geo timing
model.

Phase 01 admission is recorded in the CPU/bus workstream's
`01-VERIFICATION.md`. The Phase 04 public fixture adds only the two exact
opcode/addressing pairs listed below; it does not broaden that admission to
full ISA, BIOS, game or physical-hardware compatibility. The current private
state source identity and distribution hashes are checked against exact
tracked bytes by `tools/owned_cpu/inventory.py`; prior dated receipts remain
historical evidence. Compile checks apply to the owned experiment's CMake
targets, including owned Unity and tests, rather than unrelated SDK/C++ rows.

## Instance and reset behavior

The opaque per-instance state owns registers, status, user/supervisor stack
banks, counters, stopped state, IRQ inputs, reset debt, and terminal host-fault
state. Bus and allocator callbacks plus userdata are bound per instance and
must outlive it. Calls on one instance must not overlap or reenter. Separate
instances have no mutable runtime globals. Test-only state/counter hooks are
compiled into the private experiment targets and are not product API.

A7 is the active stack pointer (PRM section 2): `write_address_register()`
makes every instruction that writes an address register also update the banked
pointer of the active mode (SSP when SR.S is set, USP otherwise) when the
register is A7, leaves the inactive bank alone, and never changes either bank
for A0-A6 (plan 05-19). JSR, BSR and RTS therefore move USP in user mode;
exception frames are pushed after SR.S is set and use the supervisor stack.
Every instruction-timing citation in this subset names a MC68000 Section 8
table and printed page of UM Rev. 9.1; the plan 05-19 audit is recorded in
`tests/owned_cpu/ORACLE.md`.

`owned_cpu_current_instruction_pc` is the one call permitted from a bus callback
while the CPU is running (plan 05-07). It is a single field read: no bus access,
no state change, and no effect on the continuation record. It returns the PC
latched at the start of the executing instruction (the run loop only assigns the
next PC after the instruction completes), and outside a run the PC of the last
started instruction. It lets a host classify which code region performed a guest
write; it does not widen the supported instruction subset.

Reset reads the initial SSP and PC as four ordered big-endian 16-bit transfers
from vector bytes 0 through 7. It sets supervisor SR to `0x2700`, retains a
single 40-cycle reset event for the next positive run request, and initializes
other registers to zero as deterministic test state. This does not claim those
registers have those values on physical reset. An odd initial SSP or PC returns
`OWNED_CPU_ADDRESS_ERROR`; reset does not build an exception frame.

The experiment now has a private same-build continuation record under
`OWNED_CPU_TEST_HOOKS`. It lists guest registers, status, IRQ edge/input state,
reset debt, diagnostics and event counters by field, with a fixed size, format
version, mandatory field mask and the full SHA-256 identity of `cpu.c`. Capture
requires a ready, idle, nonterminal instance. Restore validates into a temporary
named representation before changing the destination; it makes no bus calls
and keeps the destination's bus and allocator bindings. The caller must copy
guest memory separately. `ready` is reconstructed on success; `active` and
terminal `faulted` state are not stored. The full field disposition is in
[`state-inventory.json`](state-inventory.json).

Historical profile `owned-p01-c14-1` retains thirteen checkpoints and 78
continuation calls, including its prior ILLEGAL checkpoint as historical
evidence. The current profile `owned-p01-c14-continuation-2` has fifteen
checkpoints and 90 calls. It adds guest-reachable `RTE_odd_PC` and
`SR_switch_odd_USP` boundaries. Both are captured at a ready boundary, restored
into a separately bound owner with cloned guest memory, then continued after
the source owner is destroyed and overwritten. The comparator checks each of
six run results, architectural/private fields, all guest-memory bytes, ordered
callbacks, elapsed/overshoot cycles and stop reasons against an uninterrupted
baseline.

At `RTE_odd_PC`, the next event is the local vector-3 odd-fetch frame: writes
SSW/address/IR/SR/PC in the implementation's descending stack sequence, then
reads vector 3; the increasing-address frame is SSW `$0016`, fault address
`$101`, IR `$0000`, SR `$2700`, saved PC `$101`. The result is handler PC
`$180`, 50 clocks and zero completed instructions. The saved PC is a local
deterministic fixture value, not a silicon restart guarantee.

At `SR_switch_odd_USP`, the checkpoint has user SR `$0000`, selected USP/A7
`$2801`, supervisor SSP `$3000`, and PC `$104`. The actual next operation is a
privileged MOVE-to-SR; vector-8 entry uses the even SSP, records old SR `$0000`
and PC `$104` at `$2ffa`, and preserves the odd USP. It completes the exception
event in 34 clocks and returns handler PC `$180`. This path does not exercise
the odd inactive USP as an address-error stack. These project-owned continuation
expectations preserve guest-reachable state and subsequent behavior; they do
not establish original-silicon fault restart details. P01-C-13 keeps original
silicon saved PC unknown, and P01-C-14 continues to exclude only exact `0x4afc`
from candidate support.

The private restore validator accepts reachable odd PC/selected-stack values
and still rejects malformed size/version/source identity/presence masks,
unknown field bits, invalid boolean/IRQ ranges, inconsistent active A7/S-bank
state and invalid event-counter invariants before mutation. Null inputs reject;
rejections are atomic and issue no bus callbacks. The state object remains a
fixed, named-field C record for the exact compiled `cpu.c` identity, not an
arbitrary-byte parser. It is private and same-build only; guest memory remains
caller-cloned, destination callbacks/allocator remain destination-owned, and no
public ABI, cross-build snapshot, replay, or durable save format is provided.

This record is an in-process fixed C object. Its size check does not make an
arbitrary byte buffer safe to parse. Compatibility is limited to the exact
compiled core source identity. It does not define a public ABI, cross-build
compatibility, emulator snapshot, replay, durable save or guest-memory format.

## Supported operations

| Operation | Accepted encoding and effect | Cycles |
|---|---|---:|
| `TST.W (xxx).L` | Exact opcode `0x4a79` plus a 32-bit absolute address; one aligned word read; N/Z from the word, V/C clear, X preserved; no write; odd addresses enter vector 3 before operand access. Added in plan 05-02 after the bounded guest reached it; byte and long absolute-long sizes remain explicit neighbors (PRM section 4 TST pp. 4-192 to 4-193; UM Rev. 9.1 §6.3.10 and Table 8-1/8-6) | 16 |
| `MOVEQ #imm8,Dn` | All D0–D7; sign-extend to 32 bits; N/Z from result, V/C clear, X preserved | 4 |
| `ADDQ.L #1..8,Dn` | All D0–D7 direct; encoded zero means 8; modulo-2^32 result and N/Z/V/C/X | 8 |
| `MOVE.L Dn,(abs.L)` | All D0–D7 sources; high word then low word; N/Z from long value, V/C clear, X preserved | 20 |
| `ADD.W Dm,Dn` | Opcode family `0xd040` (destination Dn in bits 11–9, source Dm in bits 2–0); low-word binary sum, preserves Dn high word, sets N/Z/V/C/X from the word result. Added in plan 05-02 task 2 because the selected guest executes it; byte/long sizes and memory/address-register forms remain unsupported (PRM section 4 ADD pp. 4-4 to 4-6; UM Table 8-4 p. 8-4) | 4 |
| `ADD.W Dn,(xxx).L` | Exact word Dn-to-memory absolute-long form; read-modify-write of one aligned word, updates N/Z/V/C/X, preserves Dn. Added in plan 05-03 from the bounded guest continuation; byte/long, absolute-short and other effective-address forms remain unsupported (PRM section 4 ADD pp. 4-4 to 4-6; MC68000 UM Rev. 9.1 Tables 8-4 and 8-1 pp. 8-4, 8-2) | 20 |
| `ADD.B Dn,(d8,An,Xn)` | All D0–D7 sources and A0–A7 bases; brief MC68000 index only, Dn/An word or long with signed 8-bit displacement and no scaling; byte read-modify-write, X/N/Z/V/C from the result, odd byte EAs allowed. Added after the bounded selected guest reached it; nonbrief extensions, other sizes/EAs and unlisted SUB.B forms remain outside this owned subset (PRM §2.2.7, §2.4 and §4 ADD; MC68000 UM Rev. 9.1 Tables 8-4 and 8-1 pp. 8-4, 8-2) | 18 |
| `ADD.L Dn,(d8,An,Xn)` | All D0–D7 sources and A0–A7 bases; brief MC68000 index only, Dn/An word or long with signed 8-bit displacement and no scaling; aligned longword read-modify-write, X/N/Z/V/C from the result, odd effective addresses enter vector 3 before operand access. Added after the bounded selected guest reached it; nonbrief extensions, other sizes/EAs and SUB.L remain outside this owned subset (PRM §2.2.7, §2.4 and §4 ADD; MC68000 UM Rev. 9.1 Tables 8-4 and 8-1 pp. 8-4, 8-2) | 26 |
| `SUB.B (An),Dn` | All A0–A7 byte sources and D0–D7 destinations; odd byte addresses allowed; subtracts from Dn[7:0] while preserving Dn[31:8], with X/N/Z/V/C from the byte result. Added after the bounded selected guest reached it; other SUB sizes/addressing forms remain unsupported (PRM §4 SUB p. 4-174; MC68000 UM Rev. 9.1 Tables 8-4 and 8-1 pp. 8-4, 8-2) | 8 |
| `SUB.B Dm,Dn` | All D0–D7 source/destination pairs; subtracts Dm[7:0] from Dn[7:0], preserves Dn[31:8], and updates X/N/Z/V/C including X on borrow. Added after the bounded selected guest reached it; other SUB sizes and unlisted EA forms remain unsupported (PRM §4 SUB p. 4-174; MC68000 UM Rev. 9.1 Table 8-4 p. 8-4) | 4 |
| `ADDX.W -(Ay),-(Ax)` | Opcode family `0xd148` (Ax in bits 11–9, Ay in bits 2–0); predecrement source read precedes destination predecrement/read/write, including aliasing; adds X, sets N/V/C/X and sticky Z. Added in plan 05-03 from a bounded guest continuation; byte/long and register-direct ADDX remain unsupported (PRM section 4 ADDX pp. 4-13 to 4-15; MC68000 UM Rev. 9.1 Table 8-11 p. 8-9) | 18 |
| `MOVE.W D1,(abs.L)` | Exact opcode `0x33c1`; one aligned word write from D1 low word; N/Z from the word, V/C clear, X preserved | 16 |
| `NOP` | Exact opcode `0x4e71`; no register or SR change | 4 |
| `RESET` | Exact opcode `0x4e70`; supervisor only; records one external-reset-signal event, with no device callback | 132 |
| `RTE` | Exact opcode `0x4e73`; supervisor only; restores SR/PC from a six-byte short frame and switches USP/SSP when S changes | 20 |
| `TRAP #0` | Exact opcode `0x4e40`; vector 32; saves next PC and old SR on supervisor stack | 34 |
| Exact `0x4afc` candidate exclusion | `OWNED_CPU_UNSUPPORTED_OPCODE`; retains logical opcode PC and fetched IR, without vector-4 reads or frame writes | 0 |
| `MOVE.W #imm16,SR` | Exact opcode `0x46fc`; supervisor only; replaces SR and switches stack banks when S changes | 12 |
| `MOVE.W (abs.L),Dn` | D0–D7 destination; replaces only low word; N/Z from 16-bit result, V/C clear, X preserved | 16 |
| `STOP #imm16` | Exact opcode `0x4e72`; supervisor only; loads SR and enters stopped state | 4 |
| `MOVE.L An,(d16,An)` | Source mode 001, destination mode 101, all A0–A7 pairs; sign-extended 16-bit displacement; high word then low word; N/Z from the long value, V/C clear, X preserved; odd destination enters the address-error path with no operand write. Added in plan 05-11 because the selected guest executes it; every other destination mode, `MOVE.W An,<ea>` and non-An sources of this family stay unsupported (PRM section 4 MOVE pp. 4-116 to 4-118; UM Table 8-3 p. 8-3) | 16 |
| `MOVE.L (d8,An,Xn),(d8,An,Xn)` | Opcode family `0x21b0` with all base, index, and register choices; source then destination MC68000 brief extensions, signed 8-bit displacements, word indexes sign-extended, long indexes used whole, no scaling; reads the source longword high word then low word, writes destination high word then low word; N/Z from long value, V/C clear, X preserved; source odd address faults before operand read, destination odd address faults after both source reads and before either destination write. Added in plan 05-02 task 2 after the bounded guest reached it; other sizes, PC-indexed source and other destination modes stay unsupported (PRM §2.2.7 p. 2-9 and section 4 MOVE pp. 4-116 to 4-118; [UM Rev. 9.1 Table 8-3 p. 8-3](https://www.nxp.com/docs/en/reference-manual/MC68000UM.pdf)) | 32 |
| `MOVE.L (An)+,(d8,An,Xn)` | Opcode family `0x2198` with all source/destination bases and index variants; reads both source words before advancing An by four (also A7), then computes the MC68000 brief-index destination using the updated registers, writes high then low word; N/Z from long value, V/C clear, X preserved; odd source faults before read/update, while odd destination follows the source read/update and faults before either write. Added in plan 05-02 task 2 after the bounded guest reached it; byte/word sizes, PC-indexed destination and other destination modes stay unsupported (PRM §2.2.4 p. 2-6, §2.2.7 p. 2-9, section 4 MOVE pp. 4-116 to 4-118; [UM Rev. 9.1 Table 8-3 p. 8-3](https://www.nxp.com/docs/en/reference-manual/MC68000UM.pdf)) | 26 |
| `MOVE.L (An),(An)` | Opcode family `0x2090`, all A0–A7 source/destination pairs; two ordered source word reads then high/low destination word writes; address registers unchanged; N/Z from long value, V/C clear, X preserved; odd source faults before operand access and odd destination after source reads but before writes. Added in plan 05-02 after bounded guest observation; byte/word, predecrement and postincrement forms remain unsupported (PRM section 4 MOVE pp. 4-116 to 4-118; [UM Rev. 9.1 Table 8-3 p. 8-3](https://www.nxp.com/docs/en/reference-manual/MC68000UM.pdf)) | 20 |
| `MOVE.W (d16,An),(d16,An)` | Opcode family `0x3168`, all A0–A7 base-register pairs; sign-extended source and destination displacement words are fetched in order, followed by one word source read and one word destination write; address registers unchanged; N/Z from word, V/C clear, X preserved. Odd source faults before the operand read; odd destination faults after the source read and before the write. Added in plan 05-02 after bounded guest observation; byte size and other memory-to-memory modes remain unsupported (PRM section 4 MOVE pp. 4-116 to 4-118; UM Rev. 9.1 §6.3.10 and Table 8-2 p. 8-2) | 20 |
| `MOVE.W (d16,An),Dn` | Opcode family `0x3028` across all A0–A7 source bases and D0–D7 destinations; sign-extends the displacement, reads one aligned word, preserves Dn high word, sets N/Z, clears V/C and preserves X; odd effective addresses enter vector 3 before operand access. Added in plan 05-03 after the bounded selected continuation reached it; byte/long sizes, MOVEA and other effective-address forms remain unsupported (PRM section 4 MOVE pp. 4-116 to 4-118; UM Rev. 9.1 Table 8-2 p. 8-2, [official NXP manual](https://www.nxp.com/docs/en/reference-manual/MC68000UM.pdf)) | 12 |
| `CLR.B (d16,An)` | Opcode `0x4228` plus register 0–7; sign-extended 16-bit displacement; one byte read of the destination, then one byte write of zero (the MC68000 reads before clearing); N clear, Z set, V/C clear, X preserved; odd byte addresses are legal. Added in plan 05-11 because the selected guest executes it; `CLR.W`, `CLR.L` and every other effective-address mode stay unsupported (PRM section 4 CLR pp. 4-73 to 4-74; UM Table 8-6 p. 8-6 plus Table 8-1 p. 8-2) | 16 |
| `CLR.W (d8,An,Xn)` | Opcode family `0x4270` plus A0–A7; only the MC68000 brief extension form is admitted; index may be a sign-extended word or full long, with signed 8-bit displacement and no scaling; one word read followed by one word write of zero; N/V/C clear, Z set, X preserved; odd effective addresses enter vector 3 before operand access. Added in plan 05-02 after the bounded guest reached it; byte/long sizes, PC-indexed and other effective-address modes stay unsupported (PRM §2.2.7 p. 2-9 and section 4 CLR pp. 4-73 to 4-74; UM Tables 8-1 and 8-6 pp. 8-2, 8-6) | 18 |
| `CLR.L (An)+` | Opcode family `0x4298` plus A0–A7; reads both longword halves before writing two zero words, then advances An by four (also A7); N/V/C clear, Z set, X preserved; odd address enters vector 3 before operand access and leaves An unchanged. Added in plan 05-02 after the bounded guest reached it; other sizes and postincrement/unlisted effective-address forms stay unsupported except separately listed instructions (PRM §2.2.4 p. 2-6 and section 4 CLR pp. 4-73 to 4-74; UM Tables 8-1 and 8-6 pp. 8-2, 8-6) | 20 |
| `TST.W (d8,An,Xn)` | Opcode family `0x4a70` plus A0–A7 and MC68000 brief index extensions only (signed 8-bit displacement, Dn/An signed word or long index; extension bits 10–8 stay unsupported); one word read; N/Z from the word, V/C clear, X preserved; no write; odd effective addresses enter vector 3 before operand access. Added in plan 05-02 after the bounded guest reached it; byte/long sizes and other effective-address modes stay unsupported. Regressions cover all base registers, both index-register classes and sizes, negative indexes/displacements, flags, read count/order, alignment and neighbors (PRM §2.2.7 and §4 TST pp. 4-192 to 4-193; UM Rev. 9.1 Table 8-6 p. 8-6 plus Table 8-1 p. 8-2) | 14 |
| `TST.W (d16,An)` | Opcode family `0x4a68` plus A0–A7 and a sign-extended 16-bit displacement; one word read; N/Z from the word, V/C clear, X preserved; no write; odd effective addresses enter vector 3 before operand access. Added in plan 05-02 after the bounded guest reached it; byte/long sizes and other effective-address modes stay unsupported (PRM section 4 TST pp. 4-192 to 4-193; UM Table 8-6 p. 8-6 plus Table 8-1 p. 8-2) | 12 |
| `TST.B (An)` | Address-indirect byte form across A0–A7; one byte read including at odd addresses; N/Z from the byte, V/C clear, X preserved; no write and An unchanged. Added in plan 05-02 after guest continuation reached it; long size and other unlisted effective-address modes stay unsupported (PRM section 4 TST pp. 4-192 to 4-193; UM Rev. 9.1 Tables 8-1 and 8-6 pp. 8-2, 8-6) | 8 |
| `TST.W (An)` | Address-indirect word form across A0–A7; one word operand read, N/Z from that word, V/C cleared, X preserved, no write; odd addresses enter vector 3 before operand access. Added in plan 05-02 task 2 after continued guest execution reached it; byte/long sizes, register-direct, postincrement, predecrement, displacement and other unimplemented modes remain unsupported (PRM section 4 TST pp. 4-192 to 4-193; UM Rev. 9.1 Tables 8-1 and 8-6, pp. 8-2 and 8-6) | 8 |
| `JMP (d16,PC)` | Signed 16-bit displacement added to the address of its extension word; changes PC only, does not alter flags or registers, reads opcode and extension only, and does not fetch the target; the MC68000 brief form is admitted. Added in plan 05-02 task 2 after the bounded guest reached it; PC-indexed and other unimplemented JMP modes remain unsupported; address-register displacement is separately listed (PRM §2.2.11 p. 2-13 and §4 JMP p. 4-108; UM Rev. 9.1 Table 8-10 p. 8-8) | 10 |
| `JMP (xxx).W` | Sign-extends the 16-bit absolute-short address to the logical 32-bit PC; changes PC only, preserves flags/registers, reads opcode and address extension only, and does not fetch the target. Added in plan 05-02 task 2 because the bounded guest executes it; other unlisted JMP modes remain unsupported (PRM §2.2.10 and §4 JMP p. 4-108; UM Rev. 9.1 Table 8-10 p. 8-8 gives 10(2/0)) | 10 |
| `JMP (d16,An)` | Opcode family `0x4ee8` plus A0–A7; adds the sign-extended displacement to An, changes PC only and preserves flags/registers; reads opcode and extension only and does not fetch the target until the next CPU step. Added in plan 05-02 continuation after the bounded guest reached it; odd target handling is the next instruction-fetch address error; other unlisted JMP modes remain unsupported (PRM §2.2.6 and §4 JMP pp. 2-9, 4-108; UM Rev. 9.1 Table 8-10 p. 8-8) | 10 |
| `BRA.W` | Signed 16-bit displacement is added to opcode+2; PC changes, condition codes and registers do not; only opcode and displacement are read, with no write or target fetch. Added in plan 05-02 task 2 after the bounded guest reached it; byte BRA remains separately supported and other branch modes remain explicit (PRM §4 BRA pp. 4-55 to 4-56; UM Rev. 9.1 Table 8-9 p. 8-7) | 10 |
| `SWAP Dn` | All D0–D7; exchanges the register's high and low words, sets N/Z from the full 32-bit result, clears V/C and preserves X; one opcode read, no writes. Added in plan 05-02 task 2 after the bounded guest reached it; memory-form PEA and other unsupported effective-address forms remain fail-closed (PRM §4 SWAP pp. 4-185 to 4-186; UM Rev. 9.1 Table 8-12 p. 8-10) | 4 |
| `TST.B (d16,An)` | Opcode family `0x4a28` plus A0–A7 and a sign-extended 16-bit displacement; one byte read, including at odd addresses; N/Z from the byte, V/C clear, X preserved; no write. Added in plan 05-02 task 2 after the bounded guest reached it; other sizes and effective-address modes stay unsupported (PRM section 4 TST pp. 4-192 to 4-193; [UM Rev. 9.1 Tables 8-1 and 8-6 pp. 8-2, 8-6](https://www.nxp.com/docs/en/reference-manual/MC68000UM.pdf)) | 12 |
| `MOVE.B (d8,An,Xn),Dn` | Opcode family `0x1030` plus all A0–A7 base and D0–D7 destination/index register choices; only the MC68000 brief extension is admitted; index may be a sign-extended word or full long with signed d8 and no scaling. Reads one byte (odd addresses are valid), replaces only Dn's low byte, sets N/Z from the byte, clears V/C, preserves X; extension bits 10–8 must be zero. Added in plan 05-02 task 2 because the selected guest executes it; other sizes and unlisted source/destination modes remain unsupported (PRM §2.2.7 p. 2-9 and section 4 MOVE pp. 4-116 to 4-118; UM Rev. 9.1 Table 8-2 p. 8-2) | 14 |
| `MOVE.B Dn,(d8,An,Xn)` | Opcode family `0x1180` plus D0–D7 byte sources and A0–A7 bases; admit the MC68000 brief extension only, with signed d8 and signed word/full-long D/A index without scaling; one byte write (odd addresses are valid), N/Z from the low source byte, V/C clear and X preserved. Added after the bounded selected-guest continuation reached it; byte stores to PC-indexed and other unlisted destinations remain unsupported (PRM §2.2.7 and section 4 MOVE pp. 4-116 to 4-118; UM Rev. 9.1 Table 8-2 p. 8-2) | 14 |
| `MOVE.B (d8,PC,Xn),Dn` | Opcode family `0x103b` plus all D0–D7 destinations and D/A word/long indexes; only the MC68000 brief extension is admitted; EA = extension-word address + signed d8 + index, with no scaling. Reads one byte (odd addresses valid), replaces Dn's low byte, sets N/Z, clears V/C and preserves X; extension bits 10–8 must be zero. Other byte sizes and unlisted source/destination modes remain unsupported (PRM §2.2.12 p. 2-14, §2.4 p. 2-21 and section 4 MOVE pp. 4-116 to 4-118; UM Rev. 9.1 Table 8-2 p. 8-2) | 14 |
| `MOVE.W (d8,An,Xn),Dn` | Opcode family `0x3030` plus all base, index, and destination register choices; only the MC68000 brief extension form is admitted; index may be a sign-extended word or full long, with signed 8-bit displacement and no scaling; one word read; destination high word preserved, N/Z from the word, V/C clear, X preserved; odd effective addresses enter vector 3 before operand access. Added in plan 05-02 after the bounded guest reached it; long size, PC-indexed source, and other destinations stay unsupported (PRM section 2.2.7 p. 2-9, brief format §2.4 p. 2-21; section 4 MOVE pp. 4-116 to 4-118; UM Table 8-2 p. 8-2) | 14 |
| `TST.B (xxx).W` | Exact opcode `0x4a38` plus a sign-extended 16-bit address; one byte read, including at odd addresses; N and Z from the byte, V/C clear, X preserved; no write. Added in plan 05-02 after the bounded guest reached it; `TST.W`, `TST.L` and other unimplemented effective-address modes stay unsupported (PRM section 4 TST pp. 4-192 to 4-193; UM Table 8-6 p. 8-6 plus Table 8-1 p. 8-2) | 12 |
| `SUBQ.W #1..8,Dn` | Opcode family `0x5140` plus D0–D7; zero quick field means eight; subtracts from the low word and preserves the high word; X/N/Z/V/C from the subtraction, with X and C set on borrow. Added in plan 05-02 after the bounded guest reached it; every other size or effective-address mode stays unsupported except separately listed forms (PRM section 4 SUBQ pp. 4-181 to 4-182; UM Table 8-5 p. 8-5) | 4 |
| `TST.B (xxx).L` | Exact opcode `0x4a39` plus a 32-bit address; one byte read; N and Z from the byte, V/C clear, X preserved; no write. Added in plan 05-11 because the selected guest executes it; other sizes and unimplemented effective-address modes stay unsupported (PRM section 4 TST pp. 4-192 to 4-193; UM Table 8-6 p. 8-6 plus Table 8-1 p. 8-2) | 16 |
| `BCLR #imm,(d16,An)` | Opcode family `0x08a8` plus A0–A7; bit number is modulo eight, the selected memory byte is read then written with that bit cleared; Z reflects the old bit and X/N/V/C are preserved. Added in plan 05-02 task 2 after the guest reached it; unlisted sizes and destination modes remain unsupported (PRM §4 BCLR pp. 4-30 to 4-33; UM Rev. 9.1 Tables 8-8 and 8-1 pp. 8-7 and 8-2) | 20 |
| `BCLR #imm,(xxx).L` | Exact opcode `0x08b9` plus a 32-bit absolute byte address; bit number is modulo eight, the selected byte is read then written with that bit cleared; Z reflects the old bit and X/N/V/C are preserved. Added in plan 05-02 task 2 because the bounded guest executes it; other BCLR destinations and neighboring BCHG/BSET absolute-long forms remain unsupported (PRM §4 BCLR pp. 4-30 to 4-33; UM Rev. 9.1 Table 8-8 p. 8-7 plus Table 8-1 p. 8-2) | 24 |
| `BTST #imm,Dn` | Static immediate bit number tested against a 32-bit Dn; the low five bit-number bits select the bit, only Z changes, and the destination is unchanged. Added in plan 05-27 (PRM §4 BTST pp. 4-60 to 4-63; UM Rev. 9.1 Table 8-8 p. 8-7) | 10 |
| `BTST Dm,Dn` | Dynamic bit number from Dm, modulo 32, tested against a 32-bit Dn; only Z changes and no data register is modified. Added in plan 05-03 because a bounded selected continuation reaches it; dynamic memory destinations and BCHG/BCLR/BSET remain unsupported (PRM §4 BTST pp. 4-60 to 4-63; UM Rev. 9.1 Table 8-8 p. 8-7, [official manual](https://www.nxp.com/docs/en/reference-manual/MC68000UM.pdf)) | 6 |
| `BTST #imm,(xxx).L` | Exact opcode `0x0839` plus an immediate bit-number word and 32-bit absolute byte address; low three bit-number bits select the memory bit; one byte is read (odd addresses allowed), no write occurs, and only Z changes according to the old bit. Added in plan 05-02 after the guest reached it; other BTST destinations and dynamic bit tests not listed, plus BCHG/BCLR/BSET neighbors, remain unsupported (PRM §4 BTST pp. 4-61 to 4-63; UM Rev. 9.1 Tables 8-8 and 8-1 pp. 8-7, 8-2) | 20 |
| `ADDQ.B #1..8,(xxx).L` | Opcode `0x5039` with quick-data field 0–7 (0 means 8) plus a 32-bit address; one byte read then one byte write of the sum; X, N, Z, V, C from the byte add. Added in plan 05-11 because the selected guest executes it; `SUBQ`, `ADDQ.W`, `ADDQ.L` and every other effective-address mode except the earlier `(d16,An)` byte form stay unsupported (PRM section 4 ADDQ pp. 4-11 to 4-12; UM Table 8-5 p. 8-5 plus Table 8-1 p. 8-2) | 20 |
| `SNE.B (xxx).L` | Exact SNE condition with a 32-bit absolute address; read the destination byte before writing `$ff` when Z=0 or `$00` when Z=1; condition codes unchanged. Added in plan 05-03 after bounded post-entry guest continuation reached this form; other Scc conditions and effective-address modes remain unsupported except the separately listed `SNE.B Dn` form (PRM section 4 Scc pp. 4-172 to 4-173; UM Rev. 9.1 Tables 8-6 and 8-1 pp. 8-6, 8-2) | 20 |
| `SNE.B Dn` | SNE condition writes `$ff` when Z=0 or `$00` when Z=1 to only the low byte of D0–D7; upper register bits and all condition codes remain unchanged. Added in plan 05-03 after the bounded selected continuation reached it; other Scc conditions and effective-address modes remain unsupported except separately listed `SNE.B (xxx).L` (PRM section 4 Scc pp. 4-172 to 4-173; UM Rev. 9.1 Table 8-6 p. 8-6, [official NXP manual](https://www.nxp.com/docs/en/reference-manual/MC68000UM.pdf)) | 4 / 6 |
| `MOVE.B (xxx).L,(xxx).L` | Exact opcode `0x13f9`; fetch source then destination absolute-long addresses, read one source byte, then write one destination byte; N/Z from the byte, V/C clear, X preserved. Added in plan 05-03 after the bounded guest reached it; other MOVE byte source/destination modes remain separately unsupported (PRM section 4 MOVE pp. 4-116 to 4-118; UM Rev. 9.1 Table 8-2 p. 8-2) | 28 |
| `CMPA.L (xxx).L,An` | Opcode family `0xb1f9` (An in bits 11–9) plus a 32-bit even address; two-word operand read; An minus source sets N, Z, V and C, X preserved, An not written; an odd address enters the address-error path. Added in plan 05-11 because the selected guest executes it; `CMPA.W`, `CMP.L` to Dn and every other source mode stay unsupported (PRM section 4 CMPA pp. 4-77 to 4-78; UM Table 8-4 p. 8-4 plus Table 8-1 p. 8-2) | 22 |
| `CMP.B Dm,Dn` | Opcode family `0xb000` (destination Dn in bits 11–9, source Dm in bits 2–0); low-byte Dn minus Dm sets N, Z, V and C, X preserved, neither register written. Added in plan 05-02 task 2 because the selected guest executes it; `CMP.L Dm,Dn` and unlisted modes stay unsupported, while the already admitted `CMP.W Dm,Dn` remains separate (PRM section 4 CMP pp. 4-75 to 4-76; UM Table 8-4 p. 8-4) | 4 |
| `CMP.W (xxx).L,Dn` | Opcode family `0xb079` plus D0–D7 and a 32-bit absolute address; one even word read; low-word Dn minus source sets N/Z/V/C, X and both operands remain unchanged; an odd source enters vector 3 before the operand read. Added in plan 05-02 after the guest reached it; `CMP.W (xxx).W,Dn`, CMP byte/long absolute-long and CMPA word absolute-long remain unsupported (PRM §4 CMP pp. 4-75 to 4-76; UM Rev. 9.1 Tables 8-1 and 8-4 pp. 8-2, 8-4) | 16 |
| `CMP.B (d16,An),Dn` | Opcode family `0xb028` plus An A0–A7 and Dn D0–D7; sign-extended 16-bit displacement, one byte read including odd addresses; Dn low byte minus memory source sets N/Z/V/C, X preserved, both operands unchanged. Added in plan 05-02 task 2 after the bounded guest reached it; word/long sizes, PC-relative and other source modes stay unsupported (PRM section 4 CMP pp. 4-75 to 4-76; UM Rev. 9.1 Table 8-4 p. 8-4 plus Table 8-1 p. 8-2) | 12 |
| `CMP.W (d8,An,Xn),Dn` | Opcode family `0xb070` plus all base and destination registers; only the MC68000 brief extension form is admitted; index may be a sign-extended word or full long, with signed 8-bit displacement and no scaling; one word read; N/Z/V/C from low-word Dn minus operand, X preserved, neither register written; odd effective addresses enter vector 3 before operand access. Added in plan 05-02 after the bounded guest reached it; other sizes, PC-indexed source, address-register destination, and brief-extension neighbors stay unsupported (PRM §2.2.7 p. 2-9; section 4 CMP pp. 4-75 to 4-76; UM Tables 8-1, 8-4 pp. 8-2, 8-4) | 14 |
| `CMPA.L Ay,Ax` | Opcode family `0xb1c8` (Ax in bits 11–9, Ay in bits 2–0); full 32-bit address-register destination minus source sets N, Z, V and C, X preserved, neither register written. Added in plan 05-02 task 2 because the selected guest executes it; word size, data-register source and every other effective-address mode stay unsupported (PRM section 4 CMPA pp. 4-77 to 4-78; UM Table 8-4 p. 8-4) | 6 |
| `MOVE.L An,Dn` | Opcode family `0x2008` (Dn in bits 11–9, An in bits 2–0); full longword copy; N/Z from the long value, V/C clear, X preserved. Added in plan 05-11 because the selected guest executes it; the byte size and every other source mode of a Dn destination stay unsupported (PRM section 4 MOVE pp. 4-116 to 4-118; UM Table 8-3 p. 8-3) | 4 |
| `MOVE.B (An)+,Dn` | Opcode family `0x1018` (Dn in bits 11–9, An in bits 2–0); one byte read, then An advances by 1 (by 2 for A7, mirrored to the active stack bank); only the low byte of Dn is replaced; N/Z from the byte, V/C clear, X preserved. Added in plan 05-11 because the selected guest executes it; other source modes and other destinations stay unsupported; word and long sizes are separately listed (PRM section 4 MOVE pp. 4-116 to 4-118 and section 2.2.4 p. 2-6; UM Table 8-2 p. 8-2) | 8 |
| `CMPI.B #imm,Dn` | Opcode family `0x0c00` (Dn in bits 2–0) plus one extension word whose low byte is the datum; Dn byte minus datum sets N, Z, V and C, X preserved, Dn not written. Added in plan 05-11 because the selected guest executes it; `CMPI.W` and `CMPI.L` to Dn remain unsupported. Admitted memory forms are listed separately below: byte indirect/indexed/displacement/absolute-long; word postincrement/indexed/displacement; and long displacement/absolute-long (PRM section 4 CMPI pp. 4-79 to 4-80; UM Table 8-5 p. 8-5) | 8 |
| `CMPI.B #imm,(An)` | Opcode family `0x0c10` plus A0–A7; one immediate word fetch followed by one byte read at An, including odd addresses; memory byte minus immediate low byte sets N/Z/V/C and preserves X, without changing An or memory. Added in plan 05-02 after the bounded guest reached it; other unlisted size/mode combinations stay unsupported; byte displacement/absolute-long, word brief-index and long displacement/absolute-long are listed separately (PRM section 4 CMPI pp. 4-79 to 4-80; UM Rev. 9.1 Tables 8-5 and 8-1 pp. 8-5, 8-2) | 12 |
| `CMPI.W #imm,Dn` | Opcode family `0x0c40` (Dn in bits 2–0) plus one immediate word; Dn low word minus immediate sets N, Z, V and C, X preserved, Dn not written. Added in plan 05-02 after the bounded guest reached it; long to Dn and unlisted word memory forms stay unsupported; postincrement and brief-index memory forms are listed separately; byte and long memory forms remain limited to their listed modes (PRM section 4 CMPI pp. 4-79 to 4-80; UM Table 8-5 p. 8-5) | 8 |
| `CMPI.W #imm,(An)+` | Opcode family `0x0c58` plus A0–A7; immediate fetch precedes one aligned word operand read; memory is unchanged and An increments by two only after a successful read (A7 updates the active stack bank). Operand minus immediate sets N/Z/V/C and preserves X; odd addresses enter vector 3 without operand read or postincrement. Added in plan 05-02 continuation after the bounded guest reached it; byte/long postincrement and other unlisted word memory forms remain unsupported (PRM §2.2.4 p. 2-6 and section 4 CMPI pp. 4-79 to 4-80; UM Rev. 9.1 Tables 8-1 and 8-5 pp. 8-2, 8-5) | 12 |
| `CMPI.B #imm,(d8,An,Xn)` | Opcode family `0x0c30` plus A0–A7; immediate extension precedes the MC68000 brief-index extension, whose index may be a sign-extended word or full long with signed d8 and no scaling; one byte operand read, including at odd addresses, no write; memory byte minus immediate low byte sets N/Z/V/C and preserves X. Scaled and full extensions stay unsupported. Added in plan 05-02 task 2 after the bounded guest reached it; the indexed word form is listed separately; indexed long and other unlisted forms stay unsupported (PRM §2.2.7 p. 2-9 and section 4 CMPI pp. 4-79 to 4-80; UM Rev. 9.1 Tables 8-1 and 8-5 pp. 8-2, 8-5) | 18 |
| `CMPI.W #imm,(d8,An,Xn)` | Opcode family `0x0c70` plus A0–A7; immediate extension precedes the MC68000 brief-index extension, whose index may be a sign-extended word or full long with signed d8 and no scaling; one word operand read, no write; memory word minus immediate sets N/Z/V/C and preserves X; odd addresses enter vector 3 before operand read. Added in plan 05-02 task 2 after the bounded guest reached it; byte/long indexed forms, PC-indexed and unlisted memory modes stay unsupported; long displacement and absolute-long forms are separately listed (PRM §2.2.7 p. 2-9 and section 4 CMPI pp. 4-79 to 4-80; [UM Rev. 9.1 Tables 8-1 and 8-5 pp. 8-2, 8-5](https://www.nxp.com/docs/en/reference-manual/MC68000UM.pdf)) | 18 |
| `LSL.W #1..8,Dn` | Opcode family `0xe148` (count in bits 11–9, 0 means 8; Dn in bits 2–0); low word shifted left with zero fill, upper word preserved; X and C receive the last bit shifted out, N/Z from the word, V clear. Added in plan 05-11 because the selected guest executes it; long size, `LSR`, `ASL`, rotates, register counts and the memory form stay unsupported (`LSL.B #1..8,Dn` is separately listed below) (PRM section 4 LSL pp. 4-113 to 4-115; UM Table 8-7 p. 8-6) | 6+2n |
| `LSR.W #1..8,Dn` | Opcode family `0xe048` (count in bits 11–9, 0 means 8; Dn in bits 2–0); low word shifts right with zero fill, upper word preserved; X and C receive the last bit shifted out, N/Z from the word, V clear. Added in plan 05-02 task 2 because the selected guest executes it; long size, other shifts/rotates, register counts and the memory form stay unsupported (`LSR.B #1..8,Dn` is separately listed below) (PRM section 4 LSL/LSR pp. 4-113 to 4-115; UM Table 8-7 p. 8-6) | 6+2n |
| `ROR.W #1..8,Dn` | Opcode family `0xe058` (count in bits 11–9, 0 means 8; Dn in bits 2–0); low word rotates right without X, upper word preserved; X is unchanged, N/Z from the result, V clear, C from the last bit rotated out. Added in plan 05-02 task 2 because the selected guest executes it; byte/long sizes, other rotations/shifts, register counts and memory form stay unsupported (PRM section 4 ROL/ROR pp. 4-160 to 4-161; UM Rev. 9.1 Table 8-7 p. 8-6) | 6+2n |
| `ROL.L #1..8,Dn` | Opcode family `0xe198` (immediate count in bits 11–9, 0 means 8; Dn in bits 2–0); full long rotates left without X; X is unchanged, N/Z from the result, V clear, C from the last bit rotated out. Added in plan 05-03 after the bounded guest continuation reached this form; other sizes, directions, shift/extend variants, register counts and memory forms remain unsupported (PRM section 4 ROL/ROR pp. 4-161 to 4-162; MC68000 UM Rev. 9.1 Table 8-7 p. 8-6) | 8+2n |
| `ADDA.L Dm,An` | Opcode family `0xd1c0` (An in bits 11–9, Dn in bits 2–0); full 32-bit Dn is added to all 32 bits of An, with condition codes unchanged; A7 writes keep the active stack pointer bank consistent. Added in plan 05-02 task 2 because the selected guest executes it; word size, address-register source and every other effective-address mode stay unsupported (PRM section 4 ADDA pp. 4-7 to 4-8; UM Rev. 9.1 Table 8-4 p. 8-4, footnote **) | 8 |
| `MOVE SR,-(An)` | Opcode family `0x40e0` plus A0–A7; stores the implemented SR word at An-2, decrements An by two, and leaves SR unchanged; valid in user and supervisor mode on MC68000, with reserved SR bits read as zero; odd destinations enter vector 3 before the write. Added in plan 05-02 task 2 because the selected guest executes it; other MOVE-from-SR effective-address modes and MOVE-to-SR/CCR stay unsupported (PRM section 4 MOVE from SR pp. 4-125 to 4-126; UM Rev. 9.1 Table 8-12 p. 8-10 plus Table 8-1 p. 8-2; UM §6.3.7 marks the form privileged only on 68010) | 14 |
| `MOVE.W (An)+,SR` | Opcode family `0x46d8` (An in bits 2–0); privileged on MC68000, so user mode takes vector 8 before operand access or postincrement; supervisor mode reads one word, then advances An by two before loading the implemented SR bits. For A7, the increment updates SSP before a source SR.S transition switches active stack banks. Odd supervisor-mode source addresses take vector 3 without read or increment; other source modes and `MOVE` to CCR stay unsupported. Added in plan 05-02 task 2 because the selected guest executes it (PRM MOVE to SR p. 6-19 and §2.2.4 p. 2-6; UM Rev. 9.1 Table 8-12 p. 8-10 plus Table 8-1 p. 8-2) | 16 |
| `MOVEA.L (d8,PC,Xn),An` | Opcode family `0x207b` (An in bits 11–9) plus one brief extension word (Xn = D/A bit 15, register bits 14–12, word/long bit 11, d8 in bits 7–0); EA = address of the extension word + sign-extended d8 + sized sign-extended index; extension bits 10–8 must be zero (scale and full-format words fail closed as unsupported); two-word operand read to An, flags untouched; an odd EA enters the address-error path. Added in plan 05-11 because the selected guest executes it; `MOVEA.W`, other source modes and `MOVE` to Dn stay unsupported (PRM section 4 MOVEA pp. 4-119 to 4-120, section 2.2.12 p. 2-14; UM Table 8-3 p. 8-3) | 18 |
| `MOVEA.L (xxx).W,An` | Opcode family `0x2078` (An in bits 11–9) plus one absolute-short address word; sign-extended address is read as two ordered words into all 32 bits of An; flags are unaffected; odd address takes vector 3 before operand access. Added in plan 05-02 task 2 because the selected guest executes it; other source modes, sizes, destinations and neighbors stay unsupported (PRM sections 2.2.10 and 4 MOVEA pp. 4-119 to 4-120; UM Table 8-3 p. 8-3) | 16 |
| `JSR (An)` | Opcode family `0x4e90` (An in bits 2–0); pushes the address of the next instruction (high word then low word) and continues at An; flags untouched. Added in plan 05-11 because the selected guest executes it; other JSR modes beyond the earlier absolute-long and PC-displacement forms stay unsupported (PRM section 4 JSR p. 4-109; UM Table 8-10 p. 8-8) | 16 |
| `MOVE.W (An),(Am)+` | Opcode family `0x30d0` (Am in bits 11–9, An in bits 2–0); read one source word at An, then write that value to the original Am address and advance Am by two only after a successful write; A7 postincrement updates SSP. N/Z from the word, V/C clear, X preserved; an odd source takes vector 3 before operand access, while an odd destination takes vector 3 after the source read and before write/increment. Added in plan 05-02 continuation because the bounded guest executes it; byte/long same-mode pairs, word `(An),-(Am)` and `(An),(Am)` remain unsupported (PRM section 4 MOVE pp. 4-116 to 4-118 and §2.2.4 p. 2-6; UM Rev. 9.1 Table 8-2 p. 8-2) | 12 |
| `MOVE.W (An)+,Dn` | Opcode family `0x3018` (Dn in bits 11–9, An in bits 2–0); one word read, then An advances by 2 (mirrored to the active stack bank for A7); only the low word of Dn is replaced; N/Z from the word, V/C clear, X preserved; an odd source address enters the address-error path. Added in plan 05-11 because the selected guest executes it; other source modes and other destinations stay unsupported; byte and long sizes are separately listed (PRM section 4 MOVE pp. 4-116 to 4-118 and section 2.2.4 p. 2-6; UM Table 8-2 p. 8-2) | 8 |
| `MOVE.L (An)+,Dn` | Opcode family `0x2018` (Dn in bits 11–9, An in bits 2–0); two ordered word reads, then An advances by 4 (mirrored to the active stack bank for A7); the full longword replaces Dn; N/Z from the long value, V/C clear, X preserved; an odd source enters the address-error path before operand reads or postincrement. Added in plan 05-02 task 2 because the selected guest executes it; other source modes and other destinations stay unsupported (PRM section 4 MOVE pp. 4-116 to 4-118 and section 2.2.4 p. 2-6; UM Rev. 9.1 Table 8-3 p. 8-3) | 12 |
| `BRA.B` | Opcode `0x60dd` with a nonzero 8-bit displacement `dd`; target is opcode address + 2 + sign-extended displacement; condition codes untouched; no bus access beyond the opcode word. Added in plan 05-20 because the selected guest executes it; `BRA.W` (displacement byte 0) and `BSR.B` (condition 1) stay unsupported; displacement byte `0xff` is -1 as for the existing Bcc byte form (the 32-bit form belongs to later family members, PRM p. 4-55) (PRM section 4 BRA p. 4-55; UM Table 8-9 p. 8-7) | 10 |
| `MOVE.B Dn,Dn` | Opcode family `0x1000` (destination Dn in bits 11–9, source Dn in bits 2–0); only the low byte of the destination is replaced; N/Z from the byte, V/C clear, X preserved. Added in plan 05-20 because the selected guest executes it; byte moves with An sources, An destinations and every memory destination or source other than the earlier admitted forms stay unsupported (PRM section 4 MOVE pp. 4-116 to 4-118; UM Table 8-2 p. 8-2) | 4 |
| `ADDI.W #imm,Dn` | Opcode family `0x0640` (Dn in bits 2–0) plus one immediate word; low word of Dn plus the immediate, upper word preserved; X (as C), N, Z, V, C from the word add. Added in plan 05-20 because the selected guest executes it; `ADDI.B`, `ADDI.L`, `SUBI` and every memory or An destination stay unsupported (PRM section 4 ADDI pp. 4-9 to 4-10; UM Table 8-5 p. 8-5) | 8 |
| `ANDI.W #imm,Dn` | Opcode family `0x0240` (Dn in bits 2–0) plus one immediate word; low word ANDed, upper word preserved; N/Z from the word, V/C clear, X preserved. Added in plan 05-20 because the selected guest executes it; `ANDI.B`, `ANDI.L`, the SR/CCR forms, `ORI`/`EORI` and every memory destination stay unsupported (PRM section 4 ANDI pp. 4-18 to 4-19; UM Table 8-5 p. 8-5) | 8 |
| `OR.L Dm,Dn` | Opcode family `0x8080` (destination Dn in bits 11–9, source Dn in bits 2–0); full longword OR; N/Z from the long result, V/C clear, X preserved. Added in plan 05-20 because the selected guest executes it; `OR.B`, `OR.W`, memory and immediate sources, the Dn-to-memory direction, `DIVU` and `SBCD` stay unsupported (PRM section 4 OR pp. 4-150 to 4-151; UM Table 8-4 p. 8-4 with footnote **) | 8 |
| `MOVE.L #imm,(An)` | Opcode family `0x20bc` (An in bits 11–9, A0–A7) plus a 32-bit immediate; high word then low word written at An and An+2; An unchanged; N/Z from the long value, V/C clear, X preserved; an odd An enters the address-error path with no write. Added in plan 05-20 because the selected guest executes it; `MOVE.B`/`MOVE.W` immediate to `(An)`, `-(An)` and every other destination mode not already admitted stay unsupported (PRM section 4 MOVE pp. 4-116 to 4-118; UM Table 8-3 p. 8-3) | 20 |
| `CLR.B (xxx).L` | Exact opcode `0x4239` plus a 32-bit address; one byte read of the destination, then one byte write of zero (the MC68000 reads before clearing); N clear, Z set, V/C clear, X preserved. Added in plan 05-20 because the selected guest executes it; `CLR.W`, `CLR.L`, `(xxx).W` and every other effective-address mode not already admitted stay unsupported (PRM section 4 CLR pp. 4-73 to 4-74; UM Table 8-6 p. 8-6 plus Table 8-1 p. 8-2) | 20 |
| `LEA (d16,PC),An` | Opcode family `0x41fa` (An in bits 11-9, A0-A7); sign-extended 16-bit displacement in one extension word; EA = extension-word address + displacement loaded into all 32 bits of An; condition codes unaffected. Added in plan 05-21 rerun 1 because the selected guest executes it; every size, effective-address mode and register form not listed here stays unsupported with no side effect (PRM and UM Section 8 citations: see the matching row in [`ORACLE.md`](../../tests/owned_cpu/ORACLE.md)) | 8 |
| `LEA (An),An` | Opcode family `0x41d0` (base An in bits 2–0, destination An in bits 11–9; all A0–A7); copies the full 32-bit source address to the destination without operand access or flag changes; A7 writes keep the active stack-pointer bank consistent. Added in plan 05-03 because a bounded selected continuation reaches it; postincrement, predecrement and all other unlisted forms stay unsupported (PRM §4 LEA p. 4-110; UM Rev. 9.1 Table 8-10 p. 8-8, [official manual](https://www.nxp.com/docs/en/reference-manual/MC68000UM.pdf)) | 4 |
| `CMPM.B (Ay)+,(Ax)+` | Opcode family `0xb108` (Ax in bits 11-9, Ay in bits 2-0); byte size only; Ay read first, then Ax; both advance by 1 (2 for A7); destination minus source sets N, Z, V and C, X preserved, nothing written. Added in plan 05-21 rerun 2 because the selected guest executes it; every size, effective-address mode and register form not listed here stays unsupported with no side effect (PRM and UM Section 8 citations: see the matching row in [`ORACLE.md`](../../tests/owned_cpu/ORACLE.md)) | 12 |
| `CMPM.W (Ay)+,(Ax)+` | Opcode family `0xb148` (Ax in bits 11-9, Ay in bits 2-0); word size only; Ay word is read first and advances by 2, then Ax word is read and advances by 2; same-register use reads consecutive words and advances by 4 total; destination minus source sets N, Z, V and C, X preserved, nothing written. Odd source takes vector 3 before either operand read; odd destination takes vector 3 after the source read and source postincrement. The latter partial-exception state follows the successful source access and postincrement rule; the manuals do not describe CMPM-specific partial state on an address error. Added in plan 05-02 task 2 because the selected guest executes it; CMPM.B/long and every direction/mode not listed here stay unsupported (PRM and UM Section 8 citations: see the matching row in [`ORACLE.md`](../../tests/owned_cpu/ORACLE.md)) | 12 |
| `MOVE.W (xxx).W,Dn` | Opcode family `0x3038` (Dn in bits 11–9) plus one sign-extended absolute-short address word; source word replaces only Dn's low word; N/Z from the word, V/C clear, X preserved; odd address takes vector 3 before operand access. Added in plan 05-02 task 2 because the selected guest executes it; other sizes and source/destination modes stay unsupported (PRM MOVE pp. 4-116 to 4-118; UM Table 8-2 p. 8-2) | 12 |
| `MOVE.W (xxx).W,(d8,An,Xn)` | Opcode family `0x31b8` (destination base An in bits 11–9); fetch the sign-extended absolute-short source address followed by the MC68000 brief indexed extension; destination = An + signed d8 + word- or long-sized D/A index; extension bits 10–8 must be zero. Source word is written to destination; N/Z from the word, V/C clear, X preserved; odd source errors before operand access, odd destination errors after source read and before write. Added in plan 05-02 task 2 because the selected guest executes it; other sizes, source/destination modes and brief-extension neighbors stay unsupported (PRM MOVE pp. 4-116 to 4-118, indexed addressing §2.2.7; UM Table 8-2 p. 8-2) | 22 |
| `MOVE.W (d8,An,Xn),(d16,An)` | Opcode family `0x3170` plus all source/destination base registers and D/A word/long index forms; source EA = An + signed d8 + unscaled word- or long-sized index, destination EA = An + signed d16; MC68000 brief extension bits 10–8 must be zero. One source word read then one destination word write; N/Z from the word, V/C clear, X preserved; an odd source takes vector 3 before operand access, while an odd destination takes vector 3 after the source read and before writing. Added in plan 05-02 task 2 because the selected guest executes it; byte/long sizes and other source/destination modes remain unsupported (PRM §2.2.7 p. 2-9, §2.4 p. 2-21 and MOVE pp. 4-116 to 4-118; UM Rev. 9.1 Table 8-2 p. 8-2) | 22 |
| `MOVE.L Dm to Dn (register direct)` | Opcode family `0x2000` (destination Dn in bits 11–9, source Dm in bits 2–0, mode 000 both); full longword copy; N/Z from the long value, V/C clear, X preserved. Added in plan 05-21 rerun 3 because the selected guest executes it; every size, effective-address mode and register form not listed here stays unsupported with no side effect (PRM and UM Section 8 citations: see the matching row in [`ORACLE.md`](../../tests/owned_cpu/ORACLE.md)) | 4 |
| `MOVEM.L <list>,-(An)` | Opcode family `0x48e0` (An in bits 2-0) plus one register-mask word; long size only; predecrement order A7 down to A0 then D7 down to D0; An decremented by 4 before each store; initial An stored if listed; condition codes unaffected. Added in plan 05-21 rerun 4 because the selected guest executes it; every size, effective-address mode and register form not listed here stays unsupported with no side effect (PRM and UM Section 8 citations: see the matching row in [`ORACLE.md`](../../tests/owned_cpu/ORACLE.md)) | 8+8n |
| `MOVE.B (Ay)+,(Ax)+` | Opcode family `0x10d8` (Ax in bits 11-9, Ay in bits 2-0); byte size only; source read and Ay incremented before the destination address is formed; byte increment 2 for A7; N/Z from the byte, V/C clear, X preserved. Added in plan 05-21 rerun 5 because the selected guest executes it; every size, effective-address mode and register form not listed here stays unsupported with no side effect (PRM and UM Section 8 citations: see the matching row in [`ORACLE.md`](../../tests/owned_cpu/ORACLE.md)) | 12 |
| `MOVE.L Dn,(An)+` | Opcode family `0x20c0` (An in bits 11-9, Dn in bits 2-0); high word then low word; An advances by 4 (also A7); odd destination enters the address-error path with no write; N/Z from the long, V/C clear, X preserved. Added in plan 05-21 rerun 6 because the selected guest executes it; every size, effective-address mode and register form not listed here stays unsupported with no side effect (PRM and UM Section 8 citations: see the matching row in [`ORACLE.md`](../../tests/owned_cpu/ORACLE.md)) | 12 |
| `MOVE.L Dn,-(An)` | Opcode family `0x2100` (An in bits 11-9, Dn in bits 2-0); An decrements by four; high word then low word is stored at An and An+2; odd destination enters vector 3 before either write; N/Z from the long, V/C clear, X preserved. Added in plan 05-02 task 2 because the selected guest executes it; other sizes and effective-address modes stay unsupported (PRM section 4 MOVE pp. 4-116 to 4-118; UM Rev. 9.1 Table 8-3 p. 8-3) | 12 |
| `ANDI.B #imm,Dn` | Opcode family `0x0200` (Dn in bits 2-0, D0-D7) plus one extension word whose low byte is the datum; low byte ANDed, Dn[31:8] preserved; N/Z from the byte, V/C clear, X preserved. Added in plan 05-21 rerun 7 because the selected guest executes it; every size, effective-address mode and register form not listed here stays unsupported with no side effect (PRM and UM Section 8 citations: see the matching row in [`ORACLE.md`](../../tests/owned_cpu/ORACLE.md)) | 8 |
| `ORI.B #imm,Dn` | Opcode family `0x0000` (Dn in bits 2-0, D0-D7) plus one extension word whose low byte is the datum; low byte ORed, Dn[31:8] preserved; N/Z from the byte, V/C clear, X preserved. Added in plan 05-21 rerun 9 because the selected guest executes it; every size, effective-address mode and register form not listed here stays unsupported with no side effect (PRM and UM Section 8 citations: see the matching row in [`ORACLE.md`](../../tests/owned_cpu/ORACLE.md)) | 8 |
| `EORI.B #imm,Dn (also moved three controls to still-unsupported neighbors: the valid_but_unimplemented array of illegal_eori_byte_reserved_ea_enters_vector_four in tests/owned_cpu/test_timing.c and the EORI.B #1,D0 entries of the ANDI.B and ORI.B neighbor tables, each to an EORI memory-destination or word form)` | Opcode family `0x0a00` (Dn in bits 2-0, D0-D7) plus one extension word whose low byte is the datum; low byte exclusive-ORed, Dn[31:8] preserved; N/Z from the byte, V/C clear, X preserved.. Added in plan 05-22 rerun 10 because the selected guest executes it; every size, effective-address mode and register form not listed here stays unsupported with no side effect (PRM and UM Section 8 citations: see the matching row in [`ORACLE.md`](../../tests/owned_cpu/ORACLE.md)) | 8 |
| `LSR.B #n,Dn (count field 1-8)` | Opcode family `0xe008` (count in bits 11-9, 0 means 8; Dn in bits 2-0); byte size, logical shift right with zero fill, Dn[31:8] preserved; X and C receive the last bit shifted out, N/Z from the byte, V clear. Added in plan 05-22 rerun 11 because the selected guest executes it; every size, effective-address mode and register form not listed here stays unsupported with no side effect (PRM and UM Section 8 citations: see the matching row in [`ORACLE.md`](../../tests/owned_cpu/ORACLE.md)) | 6+2n |
| `LSL.B #n,Dn (count field 1-8)` | Opcode family `0xe108` (count in bits 11–9, 0 means 8; Dn in bits 2–0); low byte shifted left with zero fill, Dn[31:8] preserved; X and C receive the last bit shifted out, N/Z from the byte, V clear. Added in plan 05-02 task 2 because the selected guest executes it; long size, arithmetic/rotate shifts, register counts and memory forms stay unsupported (PRM section 4 LSL pp. 4-113 to 4-115; UM Table 8-7 p. 8-6; see matching [`ORACLE.md`](../../tests/owned_cpu/ORACLE.md) row) | 6+2n |
| `NEGX.W (An)` | Opcode family `0x4050` (An in bits 2–0); subtracts the low word and X from zero, writes the word result, leaves An and all Dn unchanged; X equals borrow/C, N from result, V on signed overflow, and Z clears for nonzero but stays unchanged for zero. Added in plan 05-02 task 2 because the selected guest executes it; odd addresses raise vector 3 before operand access; byte/long sizes, Dn and every other EA mode remain unsupported (PRM section 4 NEGX p. 4-145; UM Tables 8-1 and 8-6; matching [`ORACLE.md`](../../tests/owned_cpu/ORACLE.md) row) | 12 |
| `MOVE.B #imm,Dn` | Opcode family `0x103c` (Dn in bits 11-9, D0-D7) plus one extension word whose low byte is the datum; only the low byte of Dn is replaced; N/Z from the byte, V/C clear, X preserved. Added in plan 05-22 rerun 12 because the selected guest executes it; every size, effective-address mode and register form not listed here stays unsupported with no side effect (PRM and UM Section 8 citations: see the matching row in [`ORACLE.md`](../../tests/owned_cpu/ORACLE.md)) | 8 |
| `EOR.B Dm,Dn` | Opcode family `0xb100` (source Dm in bits 11-9, destination Dn in bits 2-0, mode 000); low byte exclusive-ORed, Dn[31:8] preserved; N/Z from the byte, V/C clear, X preserved. Added in plan 05-22 rerun 14 because the selected guest executes it; every size, effective-address mode and register form not listed here stays unsupported with no side effect (PRM and UM Section 8 citations: see the matching row in [`ORACLE.md`](../../tests/owned_cpu/ORACLE.md)) | 4 |
| `EOR.W Dm,Dn` | Opcode family `0xb140` (source Dm in bits 11–9, destination Dn in bits 2–0, mode 000); low words XOR, Dn[31:16] preserved; N/Z from the word, V/C clear, X preserved. Added in plan 05-03 after the bounded guest continuation reached this form; long size and all other EOR destination/source modes remain unsupported except the separately listed absolute-short word destination (PRM section 4 EOR pp. 4-99 to 4-100; MC68000 UM Rev. 9.1 Table 8-4 p. 8-4) | 4 |
| `EOR.W Dn,(xxx).W` | Opcode family `0xb178` (source Dn in bits 11–9) plus one absolute-short address word; destination word is read, XORed with Dn's low word, and written back; Dn and X are preserved, N/Z reflect the result, V/C clear; odd address takes vector 3 before operand access. Added in plan 05-02 task 2 because the selected guest executes it; byte/long sizes and every other destination/source mode stay unsupported (PRM section 4 EOR pp. 4-100 to 4-101; UM Rev. 9.1 Section 7 Tables 7-1 and 7-5) | 16 |
| `AND.B Dm,Dn` | Opcode family `0xc000` (destination Dn in bits 11-9, source Dm in bits 2-0, mode 000); low byte ANDed, Dn[31:8] preserved; N/Z from the byte, V/C clear, X preserved. Added in plan 05-22 rerun 15 because the selected guest executes it; every size, effective-address mode and register form not listed here stays unsupported with no side effect (PRM and UM Section 8 citations: see the matching row in [`ORACLE.md`](../../tests/owned_cpu/ORACLE.md)) | 4 |
| `SUBI.B #imm,Dn (also moved the SUBI.B #1,D0 entry of the EORI.B neighbor table to SUBI.W #1,D0, still unsupported)` | Opcode family `0x0400` (Dn in bits 2-0, D0-D7) plus one extension word whose low byte is the datum; low byte of Dn minus datum, Dn[31:8] preserved; X and C are the borrow, N/Z from the byte, V on signed overflow. Added in plan 05-22 rerun 16 because the selected guest executes it; every size, effective-address mode and register form not listed here stays unsupported with no side effect (PRM and UM Section 8 citations: see the matching row in [`ORACLE.md`](../../tests/owned_cpu/ORACLE.md)) | 8 |
| `CMPI.L #imm,(xxx).L` | Exact opcode `0x0cb9` plus a 32-bit immediate and a 32-bit even address; two-word operand read; operand minus immediate sets N, Z, V and C, X preserved, operand not written; an odd address enters the address-error path. Added in plan 05-22 rerun 17 because the selected guest executes it; every size, effective-address mode and register form not listed here stays unsupported with no side effect (PRM and UM Section 8 citations: see the matching row in [`ORACLE.md`](../../tests/owned_cpu/ORACLE.md)) | 28 |
| `CMPI.L #imm,(d16,An)` | Opcode family `0x0ca8` plus A0–A7; immediate high/low words precede the signed displacement word, followed by two ordered operand word reads; destination minus immediate sets N/Z/V/C and preserves X without changing memory or An. Odd effective addresses enter vector 3 before operand access. Added in plan 05-02 after native continuation reached this form; other long effective-address forms remain unsupported except the separately listed absolute-long form (PRM section 4 CMPI pp. 4-79 to 4-80; UM Rev. 9.1 Tables 8-1 and 8-5 pp. 8-2 and 8-5) | 24 |
| `LEA (xxx).W,An` | Opcode family `0x41f8` (An in bits 11-9, A0-A7) plus one sign-extended absolute short address word, loaded into all 32 bits of An; condition codes unaffected. Added in plan 05-22 rerun 18 because the selected guest executes it; every size, effective-address mode and register form not listed here stays unsupported with no side effect (PRM and UM Section 8 citations: see the matching row in [`ORACLE.md`](../../tests/owned_cpu/ORACLE.md)) | 8 |
| `ADD.B (An)+,Dn` | Opcode family `0xd018` (Dn in bits 11–9, An in bits 2–0); one byte read, then An advances by 1 (2 for A7); low byte of Dn plus the byte, Dn[31:8] preserved; X and C are the carry, N/Z from the byte, V on signed overflow. Added in plan 05-22 rerun 19 because the selected guest executes it; every size, effective-address mode and register form not listed here stays unsupported with no side effect (PRM and UM Section 8 citations: see the matching row in [`ORACLE.md`](../../tests/owned_cpu/ORACLE.md)) | 8 |
| `CMPI.B #imm,(xxx).W` | Exact opcode `0x0c38` plus an immediate word and sign-extended absolute-short address; reads one byte operand (odd addresses are valid), does not write memory, and sets N/Z/V/C from operand byte minus immediate low byte while preserving X. Added in plan 05-02 task 2 after the bounded guest reached it; other unlisted destination modes remain unsupported (PRM section 4 CMPI pp. 4-79 to 4-80; UM Rev. 9.1 Tables 8-1 and 8-5 pp. 8-2, 8-5) | 16 |
| `CMPI.W #imm,(xxx).W` | Exact opcode `0x0c78` plus immediate and absolute-short address words; address is sign-extended; one aligned word operand read, no write, operand minus immediate sets N/Z/V/C and preserves X. Odd addresses enter vector 3 before the operand read. Added in plan 05-02 task 2 after the bounded guest reached it; other unlisted destination modes remain unsupported (PRM section 4 CMPI pp. 4-79 to 4-80; UM Rev. 9.1 Tables 8-1 and 8-5 pp. 8-2, 8-5) | 16 |
| `MOVE.W Dn,(xxx).L` | Opcode family `0x33c0` plus D0–D7 and a 32-bit even destination; writes the low word of Dn, leaves registers unchanged, sets N/Z from that word, clears V/C and preserves X. Odd destinations enter vector 3 before the write. Added in plan 05-02 task 2 after the bounded guest reached it; absolute-short and predecrement destinations stay unsupported; the separately admitted `(An)` destination remains listed with its own timing (PRM section 4 MOVE pp. 4-116 to 4-118; UM Rev. 9.1 Table 8-2 p. 8-2) | 16 |
| `MOVE.L An,(xxx).L` | Opcode family `0x23c8` plus A0–A7 and a 32-bit even destination; writes the address-register long high word then low word, leaves An unchanged, sets N/Z from the long value, clears V/C and preserves X. Odd destinations enter vector 3 before either write. Added in plan 05-02 task 2 after the bounded guest reached it; absolute-short and other destination modes stay unsupported (PRM section 4 MOVE pp. 4-116 to 4-118; UM Rev. 9.1 Table 8-3 p. 8-3) | 20 |

User execution of `STOP`, `RESET`, `RTE`, or `MOVE.W #imm16,SR` raises vector 8
before the privileged operation takes effect. These instruction-triggered
exceptions count one completed dispatch and charge their 34 clocks to the
exception counter, not the ordinary instruction-cycle counter. Other valid
but unsupported encodings return `OWNED_CPU_UNSUPPORTED_OPCODE`; they are not
aliased to guest exception entry. P01-C-14 excludes only exact canonical
`0x4afc` from candidate support. A successful opcode fetch reports its logical
PC and IR with no completed dispatch, register/SR/stack/vector-marker/memory
change or guest-cycle charge; repeated calls may fetch and reject it again.
Reset recovery, IRQ entry or instructions completed earlier in a request retain
their separate charges. Fetch failure remains a terminal host fault; odd fetch
retains address-error handling. Software deliberately using ILLEGAL is unsupported.

This candidate boundary supersedes the former local fault-PC/vector-4 row,
preserved in Git. Original MC68000 ILLEGAL encoding and vector semantics remain
hardware facts; its saved-PC selection remains unknown under P01-C-13. No
silicon PC value is selected. The frozen CONTRACT plus the P01-C-14 amendment
in `illegal-reconciliation.json` defines the admitted bounded diagnostic scope.

## Interrupts, frames, and bus effects

Level 1–6 is accepted at an instruction boundary when its level is greater
than the SR interrupt mask. Level 7 is accepted for a remembered low-to-7
transition regardless of mask; a held level 7 is also accepted when software
lowers the mask below 7. Deassertion does not cancel a pending level-7 edge.
The selected autovector is `24 + level`; acceptance saves the current next PC
and old SR, sets supervisor mode, clears T1, sets the interrupt mask, and
enters a stopped handler if one is not already stopped. IRQ entry is a separate
44-cycle event with zero completed instructions. The functional bus callbacks
show frame writes and vector reads; they do not model the interrupt-acknowledge
pin cycle.

Group-1/2 short frames contain SR16 then PC32 at increasing stack addresses.
Exception entry writes the PC high word, PC low word, then SR, and reads vector
high then low. The selected address-error frame is SSW16, fault-address32,
IR16, SR16, PC32 at increasing stack addresses. The SSW retains read/write,
instruction/data, and function-code fields. This implementation uses saved
faulting PC for its named address-error cases; Motorola describes that saved PC
as unpredictable, so it is not a restart guarantee.

Guest word accesses use ordered 16-bit callbacks and big-endian bytes. Logical
addresses remain 32-bit and callbacks receive the low 24 bits. Odd word/long
data accesses and odd instruction fetches are detected before an odd callback.
Address errors enter vector 3 and cost 50 clocks. A data/fetch dispatch that
enters an address-error frame counts zero completed instructions. A host
callback failure during normal work or exception entry is terminal until
reset/destruction; already completed bus writes remain visible. A failed or
odd exception stack/vector access never recursively attempts another guest
exception.

## Run and counter policy

`owned_cpu_run` accepts requests from 0 through 1,000,000 cycles. Zero and
out-of-range requests cause no callback or state change. For positive requests
the run processes one whole event at a time: pending reset40, eligible IRQ44,
one instruction/its exception, or stopped idle. It returns after an event
meets or exceeds the request. It never splits an instruction or exception and
does not combine IRQ entry with handler execution as one indivisible event.
If more requested cycles remain after a stopped CPU has no eligible IRQ, idle
time consumes exactly the remainder with no bus access.

The 64-bit counters are checked before event side effects and return
`OWNED_CPU_COUNTER_OVERFLOW` rather than wrapping. An instruction's opcode
fetch can already have occurred before its exact cycle counter preflight;
the architectural PC/registers and event counters remain uncommitted on that
overflow. `instructions` counts ordinary completed dispatches and
instruction-triggered TRAP/ILLEGAL/privilege exceptions. It excludes reset,
IRQ, idle, and address-error events. `instruction_cycles` counts ordinary
instruction clocks, including RESET; `exception_cycles` counts instruction
exceptions, IRQ entry, and address-error entry; `idle_cycles` counts stopped
time; and `total_cycles` includes reset debt, instruction, exception, and idle
events. `reset_cycles` records the fixed 40-cycle reset measurement separately.
The private continuation validator requires nonzero ordinary instruction
clocks to have at least one completed dispatch, and conservatively limits the
completed instruction count to one dispatch per four counted instruction or
exception clocks. Four clocks is the minimum in this exact supported subset;
exception clocks also include IRQ and address-error events, so this bound may
allow fewer historical details than the other captured fields establish. It
rejects counter combinations that cannot describe even a minimum-cost
completed dispatch, without using the validator as a timing oracle.
An ordinary instruction can overshoot by at most 131 clocks; larger named
events have their own fixed bounds. No arbitrary partition-equivalence claim
is made.

## Evidence and exclusions

[`tests/owned_cpu/ORACLE.md`](../../tests/owned_cpu/ORACLE.md) records the exact
fixture expectations, separate architectural/bus/cycle claims, primary manual
references, and uncertainty. The earlier diagnostic remains byte-for-byte
unchanged: scenario A stores 10 at `0x1000`, scenario B stores 16 at `0x1004`,
then both stop at PC `0x10e` after 36 instruction clocks; reset40 is separate.

Not implemented or established: trace exception processing, guest bus-error
input, prefetch fidelity, wait states, arbitrary mid-instruction suspension,
physical interrupt acknowledge, external RESET device behavior, full ISA or
later CPU models, public or durable snapshots, BIOS/games, and Neo Geo board
timing. No prefetch or buffered guest state exists in this implementation.
An emulator's output is a comparison lead, not hardware truth. Phase 01's
independent review and admission cover the documented diagnostic subset only;
later public fixture instruction additions and changed source identities do
not establish any of the excluded capabilities above.
