# Phase 14: CPU and board coverage for the new titles - Pattern Map

**Mapped:** 2026-12-15
**Files analyzed:** 12 (10 tracked, 2 generated/private)
**Analogs found:** 11 / 12 (one partial gap: native-JSON-to-ledger appender)

All analog paths below are git-tracked source. Verified with
`git ls-files -- <path>`; no `.gsd/capabilities/` mirror paths are used.

## File Classification

| New/Modified File | Role | Data Flow | Closest Analog | Match Quality |
|---|---|---|---|---|
| `experiments/owned_cpu/cpu.c` | core / service (decode + execute) | request-response (per-instruction dispatch, register/memory mutation) | `cpu.c:1014-1053` `move_long_memory_to_memory_cycles` + `cpu.c:1765-1864` `execute_move_long_memory_to_memory` (the already-admitted PC-indexed-source MOVE.L path); secondary `cpu.c:667-670` + `cpu.c:8015-8060` OR.W PC-indexed (Phase 13 exact-form precedent) | exact (role + flow) |
| `tests/owned_cpu/test_semantics.c` | test | request-response (unit, deterministic bus trace) | `tests/owned_cpu/test_semantics.c:35312-35500` MOVE.L PC-indexed positive/neighbor; `:19023-19260` OR.W PC-indexed positive/neighbor/odd/atomic | exact |
| `experiments/owned_cpu/CMakeLists.txt` | config (build/test registration) | batch | `CMakeLists.txt:211-234` `owned_cpu_or_word_pc_indexed_*`; `:133-150` `owned_cpu_suba_*` | exact |
| `experiments/owned_cpu/SUBSET.md` | documentation | transform (manual table row) | `SUBSET.md:178` `MOVE.L (d8,PC,Xn),d16(An)`; `:290` `OR.W (d8,PC,Xn),Dn`; `:180` `MOVE.W <readable memory>,Dn` | role-match |
| `tests/owned_cpu/ORACLE.md` | documentation | transform (timing/access oracle row) | `ORACLE.md:537` MOVE.B/W memory-to-memory matrix (source brief index / dest abs.L = 26); `:521-523` indexed-source rows; `:589` MOVEA.W regression row | exact |
| `experiments/owned_cpu/cpu.h` | generated config (identity macro) | batch | `cpu.h:127-129` `OWNED_CPU_STATE_CORE_IDENTITY_SHA256`, rewritten by `tools/owned_cpu/inventory.py:258-282` | exact (generated) |
| `experiments/owned_cpu/state-inventory.json` | generated inventory | batch | itself; written by `inventory.py refresh-state-inventory` (`:258-282`) | exact (generated) |
| `experiments/owned_cpu/source-manifest.json` | generated inventory | batch | itself; written by `inventory.py refresh-manifest` (`:603-608`) | exact (generated) |
| `tests/fixture/rights-manifest.json` | metadata (rights) | batch | Phase 13 cascade pattern (`13-03-SUMMARY.md:127,151`); row format at `docs/rights-inventory.md:122` | role-match |
| `docs/rights-inventory.md` | documentation (embedded JSON rights rows) | batch | `docs/rights-inventory.md:146` `tests/owned_cpu/ORACLE.md` row; `:122` manifest self-row | exact |
| New `tools/mvs/qualify_local_lastblad.py` (recommended) or private wrapper under `local/qualification/phase14/` | tool / service | file-I/O + batch (prepare schedule, parse receipts, append ledger) | `tools/mvs/qualify_local_neobomberman.py:1-160, 433-457, 460-511, 686-710` | exact (role), partial (native-JSON input) |
| `build/phase14/` receipts + `first-fault-ledger.json` | evidence (private, ignored) | file-I/O | `build/phase13/first-fault-ledger.json` shape via `record_replay_fault` (`qualify_local_neobomberman.py:473-511`) | exact (private, not source) |

**No new `tools/mvs/mvs_qualify.c` change is expected.** The existing
`--input-script`, `--active-frames` and `--frame-inputs` path already emits the
first-fault JSON (`tools/mvs/mvs_qualify.c:24-33, 482-507, 598-613, 1653-1690`).
Only extend it if a receipt proves an option gap; that would be a new admission,
not a pattern copy.

---

## Pattern Assignments

### `experiments/owned_cpu/cpu.c` (core, request-response)

**Primary analog:** the already-admitted `MOVE.L (d8,PC,Xn),<dest>` path. Phase
14's observed form is the **word sibling** `MOVE.W (d8,PC,Xn),(xxx).L`, opcode
`0x33FB`. The long path already proves every seam: PC-index resolver, exact-form
cycles special case, preflight-before-fetch, source-before-destination ordering,
and fail-closed neighbors.

**Exact opcode (pin this, do not loosen it):**
`0x33FB` = `0011 001 111 111 011` → MOVE.W, destination `mode 7 reg 1` = abs.L,
source `mode 7 reg 3` = brief `(d8,PC,Xn)`.

> Pitfall: RESEARCH.md's illustrative predicate
> `(opcode & 0xf1ff) == 0x31fb` leaves destination-register bits 11-9 unmasked.
> It therefore also matches `0x31FB` (abs.W) and `0x35FB`/`0x37FB` (invalid
> destination registers). Use exact `opcode == UINT16_C(0x33fb)` (or a mask that
> fixes bits 11-9 = `001`). This is the D-02 exact-form requirement.

**Cycles predicate analog** (`cpu.c:1014-1053`) — copy the special-case shape:

```c
static uint64_t move_long_memory_to_memory_cycles(uint16_t opcode) {
    /* ... Table 8-3 ... plus the admitted 26-clock PC-indexed-source to (An)
     * and 30-clock source to d16(An) forms below. */
    static const uint8_t cycles[7][7] = { /* ... */ };
    if ((opcode & UINT16_C(0xf000)) != UINT16_C(0x2000)) return 0u;
    const uint16_t source_ea = (uint16_t)(opcode & UINT16_C(0x003f));
    const uint16_t destination_ea = (uint16_t)(
        (((opcode >> 6) & 7u) << 3) | ((opcode >> 9) & 7u));
    if (is_data_alterable_memory_ea(destination_ea) == 0) return 0u;
    /* ... */
    if (source_mode == 7u && source_register == 3u) {
        const unsigned destination_mode =
            (unsigned)((destination_ea >> 3) & 7u);
        if (destination_mode == 2u) return UINT64_C(26);
        if (destination_mode == 5u) return UINT64_C(30);
        return 0u;
    }
    if (is_data_alterable_memory_ea(source_ea) == 0) return 0u;
    /* ... */
}
```

The word matrix already encodes the required number in
`move_byte_word_memory_to_data_alterable_memory_cycles` (`cpu.c:987-1012`):
source brief-index row (slot 4) × destination abs.L column (slot 6) = **26**.

```c
static const uint8_t cycles[7][7] = {
    {12u, 12u, 12u, 16u, 18u, 16u, 20u},
    {12u, 12u, 12u, 16u, 18u, 16u, 20u},
    {14u, 14u, 14u, 18u, 20u, 18u, 22u},
    {16u, 16u, 16u, 20u, 22u, 20u, 24u},
    {18u, 18u, 18u, 22u, 24u, 22u, 26u},   /* brief index source */
    {16u, 16u, 16u, 20u, 22u, 20u, 24u},
    {20u, 20u, 20u, 24u, 26u, 24u, 28u},
};
```

**Source resolver to reuse unchanged** (`cpu.c:908-942`) — it already applies the
extension-word PC base, signed d8, word/long index selection and the MC68000
brief-format guard:

```c
static owned_cpu_status resolve_memory_to_register_source_ea(
    owned_cpu *cpu, uint16_t opcode, uint32_t *cursor, unsigned width,
    data_alterable_memory_ea *ea) {
    const unsigned mode = (unsigned)((opcode >> 3) & 7u);
    const unsigned reg = (unsigned)(opcode & 7u);
    if (mode != 7u || reg < 2u)
        return resolve_data_alterable_memory_ea(cpu, opcode, cursor, width, ea);
    memset(ea, 0, sizeof(*ea));
    const uint32_t extension_address = *cursor;
    uint16_t extension = 0u;
    owned_cpu_status status = fetch_word(cpu, cursor, &extension);
    if (status != OWNED_CPU_OK) return status;
    if (reg == 2u) { /* d16(PC) ... */ }
    if ((extension & UINT16_C(0x0700)) != 0u)
        return OWNED_CPU_UNSUPPORTED_OPCODE;   /* full/scaled 68020 format */
    /* index = An or Dn, sign-extended to word when bit 11 is clear */
    ea->address = extension_address + index + sign_extend_byte((uint8_t)extension);
    ea->address_cycles = width == 4u ? UINT64_C(14) : UINT64_C(10);
    return OWNED_CPU_OK;
}
```

**Destination resolver to reuse unchanged** (`cpu.c:827-906`) —
`resolve_data_alterable_memory_ea` owns the abs.L two-word extension read,
alignment contract and address-error sequencing.

**Executor ordering analog** (`cpu.c:1765-1864`) — this is the sequence the
ORACLE row for PC-indexed memory-to-memory MOVE pins:

```c
static owned_cpu_status execute_move_long_memory_to_memory(
    owned_cpu *cpu, uint32_t instruction_pc, uint16_t opcode,
    uint32_t *cursor, uint32_t *next_pc, uint64_t *cycles,
    step_kind *kind) {
    const uint64_t instruction_cycles =
        move_long_memory_to_memory_cycles(opcode);
    /* ... */
    owned_cpu_status status = preflight_event(
        cpu, STEP_INSTRUCTION, instruction_cycles, 1u, 0u);
    if (status != OWNED_CPU_OK) return status;

    status = resolve_memory_to_register_source_ea(cpu, opcode, cursor, 4u,
                                                   &source);
    if (status != OWNED_CPU_OK) { /* record fault_pc + opcode */ }
    if ((source.address & UINT32_C(1)) != 0u) { /* vector 3 before read */ }
    /* read source, commit postincrement */
    status = resolve_data_alterable_memory_ea(cpu, destination_ea, cursor,
                                               4u, &destination);
    if (status != OWNED_CPU_OK) { /* record fault_pc + opcode */ }
    if ((destination.address & UINT32_C(1)) != 0u) { /* vector 3 before write */ }
    /* write destination, set flags */
    set_move_flags(cpu, value);
    *cycles = instruction_cycles;
    return OWNED_CPU_OK;
}
```

**Dispatch insertion points:** the word family is dispatched at
`cpu.c:4293-4298`; the long PC-indexed family at `cpu.c:11296-11301`. A
dedicated word predicate checked beside `move_byte_word_memory_to_data_alterable_memory_cycles`
keeps the new form explicit (the OR.W precedent at `cpu.c:8015`), or the word
cycles predicate can special-case the PC-indexed source exactly like the long
one and the executor can switch its source resolver to
`resolve_memory_to_register_source_ea` (behavior-preserving for every currently
admitted mode because the resolver falls back to the data-alterable resolver for
mode < 7 / reg < 2). Do **not** widen `is_data_alterable_memory_ea`
(`cpu.c:361-370`) — that would silently admit PC modes to unrelated
instructions (RESEARCH Pitfall 2).

**Expected contract:** 26 clocks, 5 ordered word reads (opcode, source brief
extension, source operand, destination address high, destination address low),
1 word write, N/Z from the word, V/C clear, X preserved, no register writes.
Mark the 26-clock derivation for confirmation against UM Rev. 9.1 Table 8-2
when writing the ORACLE row (RESEARCH A2).

---

### `tests/owned_cpu/test_semantics.c` (test, request-response)

**Analog A — positive parameterized form** (`test_semantics.c:35364-35468`,
`move_long_pc_indexed_source_to_displacement_uses_30_cycles`). Copy this loop
shape for all index classes (Dn/An × word/long), signed d8, PC base = extension
address, exact cycles and ordered reads:

```c
for (size_t index_case = 0u; index_case < ...; ++index_case) {
    setUp(); create_cpu();
    const uint16_t opcode = (uint16_t)(UINT16_C(0x2000) |
        (destination << 9) | (UINT16_C(5) << 6) | UINT16_C(0x3b));
    /* extension word carries Xn select, word/long, signed d8 */
    TEST_ASSERT_EQUAL(OWNED_CPU_OK, reset_with_program(program, sizeof(program)));
    /* capture/restore registers, set SR = 0x271f, seed ROM */
    const size_t reads_before = memory.reads;
    const size_t writes_before = memory.write_attempts;
    const owned_cpu_run_result result = owned_cpu_run(cpu, UINT64_C(30));
    TEST_ASSERT_EQUAL(OWNED_CPU_BUDGET, result.reason);
    TEST_ASSERT_EQUAL_UINT64(30u, result.elapsed_cycles);
    TEST_ASSERT_EQUAL_UINT(reads_before + 5u, memory.reads);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x100), memory.read_addresses[reads_before]);
    TEST_ASSERT_EQUAL_HEX32(UINT32_C(0x102), memory.read_addresses[reads_before + 1u]);
    /* source, source+2, then destination extension words */
    TEST_ASSERT_EQUAL_UINT(writes_before + 2u, memory.write_attempts);
    /* flags + unchanged registers */
}
```

For the word form the read order is: opcode `0x100`, source brief extension
`0x102`, source word, destination abs.L high, destination abs.L low; one write
at the destination address. Assert `run.instructions == 1`,
`after.pc == 0x108` (opcode + 1 source extension + 2 dest extensions = 8 bytes
past `0x100`), and flags `0x2710` / `0x2714` / `0x2718` for normal / zero /
negative results (see `test_semantics.c:35356, 35458`).

**Analog B — neighbor closure** (`test_semantics.c:35470-35487`). The existing
test already closes `MOVE.L (d8,PC,Xn),(xxx).L` (`0x23fb`) and indexed
destination; mirror it and add the word siblings:

```c
static const uint8_t pc_indexed_to_absolute_long[] = {
    0x23u, 0xfbu, 0x08u, 0x06u, 0x00u, 0x00u, 0x02u, 0x00u
};
assert_unobserved_encoding_has_no_side_effect(
    pc_indexed_to_absolute_long, sizeof(pc_indexed_to_absolute_long));
```

New neighbors to keep closed: `MOVE.B (d8,PC,Xn),(xxx).L` (`0x13fb`),
`MOVE.W (d16,PC),(xxx).L` (`0x33fa`), `MOVE.W (d8,PC,Xn),(xxx).W` (`0x31fb`),
`MOVE.W (d8,PC,Xn),(A0)` (`0x30bb`), `MOVE.W (d8,PC,Xn),d16(An)` (`0x317b`),
and a full-format/scaled extension (`extension & 0x0700 != 0`) — all must return
`OWNED_CPU_UNSUPPORTED_OPCODE` with zero cycles, zero writes, unchanged
PC/SR/registers (helper at `test_semantics.c:39948-39980`).

**Analog C — boundary/atomicity** (`test_semantics.c:19197-19260`):
odd source enters vector 3 before the operand read; extension-fetch failure is
terminal with `fault_pc`/`instruction_register` preserved; counter-overflow
preflight is atomic. For this form also add an odd **destination** case: vector
3 after the source read, before the write, destination register unchanged.

**Registration (two places, both required):**
1. `argv[2]` dispatch branch (`test_semantics.c:44494-44501`):
```c
else if (strcmp(argv[2],
                "move_word_pc_indexed_source_to_absolute_long_uses_26_cycles") == 0)
    RUN_TEST(move_word_pc_indexed_source_to_absolute_long_uses_26_cycles);
```
2. Full-suite `RUN_TEST(...)` block (`test_semantics.c:45423-45425`).

**Regression controls (D-03):** leave the existing `suba_*`, `movea_*` and
`ori_long_*` tests untouched. `suba_*` and `ori_long_*` are named CTests in
`CMakeLists.txt:133-210`; the `movea_*` functions are `RUN_TEST` entries inside
the `owned_cpu_semantics` CTest and have no individually named CTest.

---

### `experiments/owned_cpu/CMakeLists.txt` (config, batch)

Copy one block per new test from `CMakeLists.txt:211-234`:

```cmake
add_test(NAME owned_cpu_move_word_pc_indexed_to_absolute_long
  COMMAND owned_cpu_semantics --test
          move_word_pc_indexed_source_to_absolute_long_uses_26_cycles)
set_tests_properties(owned_cpu_move_word_pc_indexed_to_absolute_long PROPERTIES
  LABELS "owned-cpu;owned-diagnostic"
  TIMEOUT 30)
```

Add four blocks (positive, neighbors, odd-source, extension/counter atomicity).
The suite currently has 51 `add_test(NAME ...)` entries; each new test follows
the same `COMMAND owned_cpu_semantics --test <function>` + `LABELS` + `TIMEOUT`
triplet. Do not rename or remove existing entries.

---

### `experiments/owned_cpu/SUBSET.md` (documentation, transform)

**Analog rows:** `SUBSET.md:178` (MOVE.L PC-indexed source), `:290` (OR.W
PC-indexed, Phase 13), `:180` (MOVE.W readable-memory family). A new row belongs
next to the MOVE word/long rows and must state: exact opcode/EA pair, PC base =
extension-word address, brief extension only (bits 10-8 zero), signed d8 and
signed word/long Dn/An index, result/flags, 26(5/1), regressions by name, and
the explicit closed-neighbor list. Follow the established row voice:

> `OR.W (d8,PC,Xn),Dn` — "Exact `OR <ea>,Dn` word source with PC-index EA
> `111011`; brief extension only, with the extension-word address as PC base,
> signed d8 and signed word or long Dn/An index (unscaled)... UM Rev. 9.1 Table
> 8-4 p. 8-4 gives 4 clocks ... plus Table 8-1 p. 8-2's 10-clock PC-indexed EA,
> totaling 14(3/0). `or_word_pc_indexed_source_to_data_register_ors_in_14_cycles`
> checks ...; `or_word_pc_indexed_source_neighbors_stay_unsupported` keeps ...
> closed"

For the new row cite ORACLE row 537's source brief-index × destination abs.L
cell (26) plus PRM §§2.2.11/2.2.12 and §4 MOVE pp. 4-116 to 4-118.

---

### `tests/owned_cpu/ORACLE.md` (documentation, transform)

**Analog:** row 537 already contains the exact number:

> `MOVE.B/W <data-alterable memory>,<data-alterable memory>` ... source brief
> index `18/18/18/22/24/22/26` in destination order
> `(An)/(An)+/-(An)/d16/index/abs.W/abs.L`.

Add one new row (not a table edit) of the established form:

| Form | Expected | Source |
|---|---|---|
| `MOVE.W (d8,PC,Xn),(xxx).L` (Phase 14, The Last Blade boot fault PC `0x2D1E`) | 26 (5 word reads: opcode, brief extension, source word, destination address high, destination address low; 1 word write) | UM Rev. 9.1 Table 8-2 p. 8-2 source brief-index to abs.L = 26; PRM §§2.2.11-2.2.12 and §4 MOVE pp. 4-116 to 4-118; regressions `move_word_pc_indexed_source_to_absolute_long_uses_26_cycles`, `..._neighbors_stay_unsupported`, `..._odd_source_takes_vector_three`, `..._extension_fault_and_preflight_are_atomic` |

Also mirror the `MOVEA.W d16(An),An` row style (`ORACLE.md:589`) for the
"reached by the bounded Phase 14 route" provenance wording. Record the timing as
a manual derivation until confirmed (RESEARCH A2/Tertiary).

---

### `experiments/owned_cpu/cpu.h`, `state-inventory.json`, `source-manifest.json` (generated, batch)

Do not hand-edit. Run the refresh in this exact order (RESEARCH Pitfall 4;
`tools/owned_cpu/inventory.py:258-282` and `:603-610`):

```bash
python3 tools/owned_cpu/inventory.py refresh-state-inventory
python3 tools/owned_cpu/inventory.py refresh-manifest
ctest --test-dir build/owned-debug-isolated -R '^owned_cpu_inventory' \
      --output-on-failure --no-tests=error
```

`refresh-state-inventory` rewrites the `OWNED_CPU_STATE_CORE_IDENTITY_SHA256`
string in `cpu.h:127-129` and both identity fields in
`state-inventory.json`; `refresh-manifest` then hashes the final bytes of
`cpu.c` and `test_semantics.c` into `source-manifest.json`. Running the manifest
refresh first leaves stale `cpu.h` hashes and `owned_cpu_inventory_check` fails.

---

### `tests/fixture/rights-manifest.json` + `docs/rights-inventory.md` (metadata/docs, batch)

**What is actually rights-bound:** `tools/public_content.py:445-451` treats
`tests/` paths as candidates unless listed in `TEST_SOURCE_PATHS`.
`tests/owned_cpu/test_semantics.c` is excluded (`public_content.py:64`), so the
new tests do not need a new row. `tests/owned_cpu/ORACLE.md` **is** bound
(`docs/rights-inventory.md:146`), and the manifest itself is bound by the
"manifest self-row" (`docs/rights-inventory.md:122`). `experiments/owned_cpu/*`
is not a rights candidate.

**Cascade order (Phase 13 precedent, `13-03-SUMMARY.md:127,151`):**
1. Commit the ORACLE change, then rebind the `tests/owned_cpu/ORACLE.md` row in
   `docs/rights-inventory.md` to the committed digest/byte count/revision.
2. Rebind the manifest self-row (`tests/fixture/rights-manifest.json` row in
   `docs/rights-inventory.md`) to the fixture-rebind commit.
3. Gate:
```bash
python3 -I -c 'import sys; sys.path.insert(0,"tools"); import public_content; r=public_content.validate_repository_inventory(); assert r["passed"] is True; print("rights inventory ok", r["items"])'
python3 -I -c 'import sys; sys.path.insert(0,"tools"); from pathlib import Path; import verify_playable as v; e=v.fixture_source_identity_errors(Path("."), Path("."), "HEAD"); assert not e, e; print("fixture identities ok")'
```

If the planner adds a new tracked file under `tests/`, it must add an
affirmative MIT row (Phase 13 did this for its new test). A new file under
`tools/` does not need a rights row.

---

### New bounded discovery/ledger tooling (tool, file-I/O + batch)

**Recommended file:** `tools/mvs/qualify_local_lastblad.py`, modeled directly on
`tools/mvs/qualify_local_neobomberman.py`. The Neo Bomberman driver already
declares its parser title-agnostic and names the Phase 14 ledger in its
docstring (`:65-71`), so import rather than reimplement:

```python
from tools.mvs.qualify_local_neobomberman import (
    parse_first_fault_line, record_replay_fault, MAX_ACTIVE_FRAMES)
```

**Module/docstring pattern** (`qualify_local_neobomberman.py:1-10`) — private,
path-free, ignored output:

```python
"""Bounded private <title> actual-route driver.

`prepare` writes a deterministic input schedule and a path-free plan without
launching any frontend. ...
All output is private and ignored under build/phase14/ and
local/qualification/phase14/; receipts carry hashes and counters only, never
absolute paths, private media names or media bytes.
"""
```

**Finite-token error pattern** (`:90-97`):

```python
class LastBladeError(ValueError):
    """Finite failure token; never include private paths or media bytes."""

def _require(condition: bool, token: str) -> None:
    if not condition:
        raise LastBladeError(token)
```

**Schedule preparation pattern** (`:433-457`) — reuse `replay_route.write_schedule`
and emit a path-free plan:

```python
def prepare(manifest_path: Path, output: Path) -> dict[str, object]:
    masks = build_route_masks(manifest["active_frames"])
    schedule_sha256 = replay_route.write_schedule(
        output / "lastblad-schedule.json", masks)
    plan = {"schema": 1, "status": "prepared", "launch_authorized": False,
            "active_frames": manifest["active_frames"],
            "schedule_sha256": schedule_sha256}
    (output / "lastblad-plan.json").write_text(
        json.dumps(plan, indent=2, sort_keys=True) + "\n")
    return plan
```

**Ledger append pattern** (`:460-511`) — bounded JSON reads, `sites` list,
path-free write, `source` + digest per site:

```python
def record_replay_fault(replay_path: Path, ledger_path: Path) -> dict[str, object]:
    receipt = _read_bounded_json(
        replay_path, MAX_REPLAY_RECEIPT_BYTES, "replay receipt is missing",
        "invalid replay receipt JSON", "replay receipt is not a bounded regular file")
    _require(receipt.get("stop_reason") == "fault", "replay receipt is not a fault")
    fault_line = receipt.get("fault_line")
    site = parse_first_fault_line(fault_line, receipt["frames_executed"])
    site["source"] = "replay"
    site["fault_line_sha256"] = hashlib.sha256(fault_line.encode()).hexdigest()
    ledger = {"sites": []}
    if Path(ledger_path).exists():
        existing = _read_bounded_json(ledger_path, MAX_LEDGER_BYTES, ...)
        ledger = existing
        ledger["sites"] = existing.get("sites", [])
    ledger["sites"].append(site)
    Path(ledger_path).parent.mkdir(parents=True, exist_ok=True)
    Path(ledger_path).write_text(json.dumps(ledger, indent=2, sort_keys=True) + "\n")
    return site
```

**CLI pattern** (`:686-710`): `argparse` subparsers, `prepare` / `record-fault`,
JSON-only stdout with the six ledger fields and the digest.

**Native-receipt gap (partial analog):** `mvs_qualify` emits `native_failure`
and `first_unsupported_event` JSON, not the `MVS first fault:` log line that
`parse_first_fault_line` consumes. Add a small `record_native_fault(receipt_path,
ledger_path)` that validates the receipt with the `safe_native_failure` shape
(`tools/mvs/qualify_local_boot.py:801-830`) and maps
`component/stage/reason/pc/opcode/active_frames_completed` into the same site
schema. This is the one pattern with no exact existing analog; keep the mapping
in the new driver rather than inventing a second ledger vocabulary.

**Private alternative:** if the planner prefers no new tracked tool, put the same
script under `local/qualification/phase14/` (ignored). Then the evidence path is
not reviewable in Git, so the tracked driver is the stronger default.

---

## Shared Patterns

### Fault context and fail-closed decode
**Source:** `experiments/owned_cpu/cpu.c:1673-1683` and `:1775-1785`.
**Apply to:** the new executor and every neighbor test.
Every status path that is not `OWNED_CPU_OK` sets `fault_pc = instruction_pc`
and `instruction_register = opcode` before returning; unsupported forms return
`OWNED_CPU_UNSUPPORTED_OPCODE` with zero cycles, zero instructions and no
architectural side effects.

### Counter preflight atomicity
**Source:** `cpu.c:1080-1105` (`counter_can_add`, `preflight_event`).
**Apply to:** the new form and its atomicity test.
Preflight the 26-clock instruction event before mutating state; a
`OWNED_CPU_COUNTER_OVERFLOW` must leave PC, SR, registers and memory untouched.
Match the MOVE family (preflight before source fetch), not the OR.W path
(`cpu.c:8015` resolves extensions first) unless the test pins the other order.

### EA resolution and alignment
**Source:** `cpu.c:827-906` (data-alterable/abs.L) and `:908-942` (PC-relative/brief index).
**Apply to:** source and destination of the new form.
Resolve source first (fetching its brief extension), read the source word,
then resolve the abs.L destination (two extension words), then write. Odd
source → vector 3 before the operand read; odd destination → vector 3 after the
source read and before the write.

### Path-free private receipts
**Source:** `tools/mvs/qualify_local_neobomberman.py:1-10, 460-511`;
`tools/mvs/replay_route.py:325-375`.
**Apply to:** every `build/phase14/` receipt and the ledger.
Receipts carry schema, hashes (`core_sha256`, `content_sha256`,
`schedule_sha256`), `stop_reason`, `fault_line`, counters and frame counts only;
never absolute paths, media names or media bytes. Preserve failed runs.

### Native schedule contract
**Source:** `tools/mvs/mvs_qualify.c:24-33, 482-507, 598-613, 1653-1690`.
**Apply to:** The Last Blade discovery and final all-title receipts.
`--active-frames` requires `--input-script coin@<n>,start@<m>` with `n < m` and
`m <= 1200`; `--frame-inputs` is a strictly increasing `frame:0xmask` list,
`< active_frames`, at most 64 events, masks within `GN_MVS_INPUT_SUPPORTED_MASK`;
`MAX_ACTIVE_FRAMES` is 3600. A pre-start fault correctly reports
`start_observed: false` and `active_frames_completed: 0`.

### Inventory then rights cascade
**Source:** `tools/owned_cpu/inventory.py:258-282, 603-610`;
`docs/rights-inventory.md:122,146`; `tools/public_content.py:445-484`.
**Apply to:** every tracked `cpu.c`/`test_semantics.c`/ORACLE change.
Refresh state inventory first, manifest second, then run the inventory CTests;
rebind the fixture rights rows after the source commits and run both rights
gates. Never relax or remove an admitted row (D-03).

---

## No Analog Found

| File | Role | Data Flow | Reason |
|---|---|---|---|
| `record_native_fault` (inside the new `tools/mvs/qualify_local_lastblad.py`) | tool function | file-I/O / transform | No existing function converts a native `mvs_qualify` JSON receipt (`native_failure` + `first_unsupported_event`) into the ledger site schema. Closest partials: `parse_first_fault_line` (log-line format) and `safe_native_failure` (JSON schema validation). Keep the mapping local to the new driver and unit-test it. |

Everything else has a concrete tracked analog above.

## Metadata

**Analog search scope:** `experiments/owned_cpu/`, `tests/owned_cpu/`,
`tests/fixture/`, `tools/mvs/`, `tools/owned_cpu/`, `docs/`, root rights tooling.
**Files scanned (read):** `cpu.c` (targeted ranges), `cpu.h`, `test_semantics.c`
(targeted ranges), `CMakeLists.txt`, `SUBSET.md`, `ORACLE.md`,
`qualify_local_neobomberman.py`, `replay_route.py`, `mvs_qualify.c` (targeted),
`inventory.py`, `public_content.py`, `verify_playable.py`,
`qualify_local_boot.py` (targeted), `rights-manifest.json`,
`rights-inventory.md`, Phase 13 summaries.
**Tracking check:** all named analog paths pass `git ls-files -- <path>`.
**Pattern extraction date:** 2026-12-15
